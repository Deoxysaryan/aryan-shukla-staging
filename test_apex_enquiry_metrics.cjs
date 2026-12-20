// Browser regression: every request is fulfilled locally or aborted, including mail and GA.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {chromium} = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');
const apex = 'https://scalewitharyan.com';
const id = 'G-G5MG85MECB';
const html = fs.readFileSync(__dirname + '/contact.html','utf8')
  .replace(/<script[^>]*src="[^"]*metrics\.js[^"]*"[^>]*><\/script>/g,'')
  .replace('</body>','<script src="/metrics.js?v=51" data-ga="'+id+'" defer></script></body>');
(async () => {
  const browser = await chromium.launch({channel:'chrome'});
  try {
    for (const [choice,gpc,modal] of [['yes',false,false],['yes',false,true],['no',false,false],['yes',true,false]]) {
      const ctx = await browser.newContext({serviceWorkers:'block'});
      await ctx.addInitScript(({choice,gpc}) => {
        localStorage.setItem('swa-analytics',choice);
        Object.defineProperty(navigator,'globalPrivacyControl',{value:gpc,configurable:true});
      },{choice,gpc});
      let response, posts=0, beforeReceipt;
      await ctx.route('**/*', async r => {
        const u = new URL(r.request().url());
        if (u.origin !== apex) return r.abort();
        if (u.pathname === '/contact.html') return r.fulfill({contentType:'text/html',body:html});
        if (u.pathname === '/enquiry.php') {posts++; if(beforeReceipt) await beforeReceipt(); return r.fulfill(response);}
        if (['/site.js','/metrics.js','/site.css'].includes(u.pathname)) return r.fulfill({path:__dirname+u.pathname});
        return r.abort();
      });
      const p=await ctx.newPage();
      await p.goto(apex+'/contact.html?private=must-not-leak');
      if(modal) await p.locator('.audit-link').click();
      const f=p.locator((modal?'#modalForm':'#inlineForm')+' form');
      await f.locator('[name=audience]').first().check({force:true});
      await f.locator('[name=visitor]').fill('Private Visitor');
      await f.locator('[name=email]').fill('private@example.invalid');
      const events=()=>p.evaluate(()=>Array.from(window.dataLayer||[],a=>Array.from(a)).filter(a=>a[0]==='event'));
      for(const [status,json] of [[503,{ok:true,code:'accepted'}],[200,{ok:true,code:'accepted'}],[202,{ok:true}],[202,{ok:false,code:'accepted'}],[202,{ok:true,code:'other'}],[202,{ok:true,code:'accepted'}]]) {
        response={status,json};
        await f.locator('[value=email]').click();
        await f.getByRole('status').getByText(json.ok && json.code==='accepted' && status===202 ? /accepted for email/ : /could not be confirmed/).waitFor();
        const log=await events();
        assert.equal(log.filter(a=>a[1]==='email_enquiry_submitted').length,
          Number(choice==='yes' && !gpc && json.ok && json.code==='accepted' && status===202));
        assert(!log.some(a=>a[1]==='draft_request'));
      }
      await f.locator('[value=whatsapp]').click();
      assert.equal(posts,6);
      const log=await events(), accepted=log.filter(a=>a[1]==='email_enquiry_submitted');
      assert.equal(accepted.length,Number(choice==='yes'&&!gpc));
      if(accepted.length) assert.deepEqual(accepted[0][2],{send_to:id,page_location:apex+'/contact.html',page_referrer:''});
      assert.equal(log.filter(a=>a[1]==='draft_request').length,Number(choice==='yes'&&!gpc));
      if(choice==='yes'&&!gpc&&!modal){
        for(const mode of ['withdraw','gpc','storage-error']){
          beforeReceipt=()=>p.evaluate(mode=>{
            localStorage.setItem('swa-analytics',mode==='withdraw'?'no':'yes');
            Object.defineProperty(navigator,'globalPrivacyControl',{value:mode==='gpc',configurable:true});
            if(mode==='storage-error') Storage.prototype.getItem=()=>{throw new Error('blocked')};
          },mode);
          await f.locator('[value=email]').click();
          await f.getByText(/accepted for email delivery/).waitFor();
          assert.equal((await events()).filter(a=>a[1]==='email_enquiry_submitted').length,1,mode);
        }
      }
      await ctx.close();
    }
    console.log('Passed: inline, modal, consent denied, GPC, response contract and draft separation.');
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
