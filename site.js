(function(){
var legacySections={
 '#founders':'founders.html#founders','#institutions':'institutions.html#institutions',
 '#freshers':'students.html#freshers','#nng':'work.html#nng','#results':'work.html#results',
 '#work':'work.html#work','#audit-feedback':'work.html#audit-feedback',
 '#intro':'about.html#intro','#record':'about.html#record','#talk':'contact.html#talk'
};
var legacyTarget=legacySections[location.hash];
if(document.querySelector('.hero')&&legacyTarget){
 location.replace(legacyTarget);
 return;
}
var WA='918860557250',D=document,$=function(s,r){return (r||D).querySelector(s)},$$=function(s,r){return [].slice.call((r||D).querySelectorAll(s))};
var RM=!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
function wa(t){
 var clean=t.replace(/(?:\p{Regional_Indicator}{2}|[0-9#*]\uFE0F?\u20E3|\p{Extended_Pictographic}(?:\uFE0F|\p{Emoji_Modifier})*(?:\u200D\p{Extended_Pictographic}(?:\uFE0F|\p{Emoji_Modifier})*)*)/gu,'');
 return 'https://wa.me/'+WA+'?text='+encodeURIComponent(clean.replace(/ {2,}/g,' ').replace(/ +$/gm,''));
}
$$('[data-wa]').forEach(function(a){a.href=wa(a.getAttribute('data-wa'));a.target='_blank';a.rel='noopener'});
$$('.overview-player').forEach(function(player){
 var video=$('video',player),play=$('.overview-play',player);
 video.controls=false;play.hidden=false;
 play.addEventListener('click',function(){
  video.controls=true;play.hidden=true;
  video.play().catch(function(){video.focus()});
  video.focus({preventScroll:true});
 });
});

function initHomeProof(){
 var track=$('#home-quotes'),controls=$('.proof-controls');
 if(!track||!controls)return;
 var slides=$$('figure',track),previous=$('[data-proof-prev]',controls),next=$('[data-proof-next]',controls),
     toggle=$('[data-proof-toggle]',controls),counter=$('[data-proof-count]',controls);
 var rotating=!RM,visible=false,hover=false,focused=false,timer=0;
 function step(){return slides[1].offsetLeft-slides[0].offsetLeft}
 function shown(){return Math.max(1,Math.round(track.clientWidth/step()))}
 function last(){return slides.length-shown()}
 function index(){return Math.max(0,Math.min(last(),Math.round(track.scrollLeft/step())))}
 function update(){
  var i=index(),end=i+shown();
  counter.textContent=(shown()>1?(i+1)+'–'+end:i+1)+' of '+slides.length;
  previous.disabled=i===0;next.disabled=i===last();
 }
 function go(i,instant){track.scrollTo({left:Math.max(0,Math.min(last(),i))*step(),behavior:instant||RM?'instant':'smooth'})}
 function schedule(){
  clearTimeout(timer);
  if(rotating&&visible&&!hover&&!focused&&!D.hidden)timer=setTimeout(function(){
   go(index()===last()?0:index()+1);schedule();
  },7000);
 }
 function setPlaying(on){
  rotating=on;
  toggle.setAttribute('aria-label',on?'Pause rotation':'Play rotation');
  $('[data-proof-pause]',toggle).hidden=!on;
  $('[data-proof-play]',toggle).hidden=on;
  schedule();
 }
 function manual(delta){setPlaying(false);go(index()+delta)}
 function followHash(){
  var target=slides.findIndex(function(slide){return slide.id&&'#'+slide.id===location.hash});
  if(target>=0){setPlaying(false);go(target,true)}
 }
 previous.onclick=function(){manual(-1)};
 next.onclick=function(){manual(1)};
 toggle.onclick=function(){setPlaying(!rotating)};
 track.addEventListener('scroll',update,{passive:true});
 track.addEventListener('pointerdown',function(){setPlaying(false)},{passive:true});
 track.addEventListener('keydown',function(e){
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();manual(e.key==='ArrowLeft'?-1:1)}
 });
 var region=track.closest('section');
 region.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse'){hover=true;schedule()}});
 region.addEventListener('pointerleave',function(){hover=false;schedule()});
 region.addEventListener('focusin',function(){focused=true;schedule()});
 region.addEventListener('focusout',function(e){focused=region.contains(e.relatedTarget);schedule()});
 D.addEventListener('visibilitychange',schedule);
 addEventListener('hashchange',followHash);
 addEventListener('resize',update);
 if('IntersectionObserver' in window)new IntersectionObserver(function(entries){
  visible=entries[0].intersectionRatio>=.5;schedule();
 },{threshold:.5}).observe(track);
 controls.hidden=false;update();setPlaying(rotating);followHash();
}
initHomeProof();

/* Keep copy and metrics readable while illustrations reveal on scroll. */
var vids=$$('video.lz');
$$('.journey').forEach(function(d){d.addEventListener('toggle',function(){if(!d.open)$('video',d).pause()})});
var io=new IntersectionObserver(function(entries){
 entries.forEach(function(e){
  var el=e.target;
  if(el.tagName==='VIDEO'){if(!e.isIntersecting&&!el.paused)el.pause();return}
  if(e.isIntersecting){el.classList.add('in');io.unobserve(el)}
 });
},{threshold:[0,.12]});
$$('.rv').forEach(function(el){if(RM)el.classList.add('in');else io.observe(el)});
vids.forEach(function(v){io.observe(v)});
$$('.vpb').forEach(function(b){
 var v=b.parentNode.querySelector('video');
 function ui(){var on=!v.paused;b.classList.toggle('pz',!on);b.setAttribute('aria-label',on?'Pause video':'Play video')}
 v.addEventListener('play',ui);v.addEventListener('pause',ui);ui();
 b.addEventListener('click',function(){
  if(v.paused){var p=v.play();if(p&&p.catch)p.catch(function(){})}
  else v.pause();
 });
});

/* Scroll progress, mobile actions, diagram motion, and video posters. */
var prog=$('#prog'),nav=$('#nav'),bar=$('#bar'),jr=$('#jr'),talk=$('#talk')||$('#page-enquiry'),footer=$('footer'),mo=$('#mo'),cd=$('#cd'),cdu=$('#cd .up'),cds=$('#cd .stl'),tk=false;
function cl(x){return x<0?0:x>1?1:x}
function onS(){var y=scrollY,H=innerHeight,h=D.documentElement.scrollHeight-H,tr=talk?talk.getBoundingClientRect():null,jb=jr?jr.getBoundingClientRect():null,cb=cd?cd.getBoundingClientRect():null,vt=vids.map(function(v){return v._p?0:v.getBoundingClientRect().top});
 vids.forEach(function(v,i){if(!v._p&&vt[i]<H*2.5){v._p=1;v.poster=v.getAttribute('data-poster')}});
 prog.style.transform='scaleX('+(h>0?Math.min(1,y/h):0).toFixed(4)+')';
 nav.classList.toggle('s',y>8);
 bar.classList.toggle('on',innerWidth<700&&y>520&&(!tr||tr.top>H)&&footer.getBoundingClientRect().top>H&&!mo.classList.contains('on'));
 if(jr)jr.style.setProperty('--p',RM?1:cl((H*.72-jb.top)/(jb.height||1)).toFixed(3));
 if(cd){var p=RM?1:cl((H*.9-cb.top)/(H*.5));cdu.style.strokeDashoffset=(1.02*(1-cl(p/.6))).toFixed(3);cds.style.strokeDashoffset=(1.02*(1-cl((p-.6)/.4))).toFixed(3);cd.classList.toggle('p1',p>.3);cd.classList.toggle('p2',p>.72);}
 tk=false}
function req(){if(!tk){tk=true;requestAnimationFrame(onS)}}
addEventListener('scroll',req,{passive:true});addEventListener('resize',req);onS();
if('ResizeObserver' in window)new ResizeObserver(req).observe($('#top'));

/* marquee duplicate */

/* testimonial dots */
var tq=$('#tqs'),td=$('#tqd'),cards=tq&&td?$$('.tq',tq):[];
cards.forEach(function(c,i){var b=D.createElement('button');b.setAttribute('aria-label','Testimonial '+(i+1));b.onclick=function(){c.scrollIntoView({behavior:RM?'auto':'smooth',inline:'center',block:'nearest'})};td.appendChild(b)});
function dots(){var m=tq.scrollLeft+tq.clientWidth/2,bi=0,bd=1e9;cards.forEach(function(c,i){var d=Math.abs(c.offsetLeft+c.offsetWidth/2-m);if(d<bd){bd=d;bi=i}});$$('button',td).forEach(function(b,i){b.classList.toggle('on',i===bi)})}
if(tq&&td){tq.addEventListener('scroll',dots,{passive:true});dots();}
$$('.scr').forEach(function(s){s.addEventListener('keydown',function(e){if(e.key==='ArrowRight')s.scrollBy({left:s.clientWidth*.8,behavior:'smooth'});if(e.key==='ArrowLeft')s.scrollBy({left:-s.clientWidth*.8,behavior:'smooth'})})});

/* The same enquiry form and choices serve inline and modal entry points. */
var ENQUIRY={
 founder:{label:'Founder or business owner',question:'What is holding the business back?',
  problems:['Our offer is hard to explain','Too few relevant enquiries','Enquiries don’t turn into sales','Ads are costing too much','Low search visibility','Our website or app needs work','Content misses our audience','Our brand identity is unclear','Teams aren’t aligned','Not sure yet, I need a plan'],
  offers:['Marketing audit','Positioning and GTM','Brand management','SEO and AI search','Paid ads','Website or app','Social and personal branding','Logo and brand identity'],
  context:'Business stage',stages:['Idea to first customers','First revenue','Growth','Established business'],org:'Company or startup',offerLabel:'Service'},
 institution:{label:'University or incubator',question:'What are you planning?',
  problems:['Founders need to test offers','Startups need feedback','Students need skills for work','We need a speaker or workshop','We need a training plan'],
  offers:['Cohort training for founders','1:1 startup consultations','Skills training for students','Guest session or workshop'],
  context:'Audience for the session',stages:['Startup founders','Students or freshers','Founders and students','Faculty or programme team'],org:'Institution',offerLabel:'Training format'},
 fresher:{label:'Student or fresher',question:'What would you like help with?',
  problems:['Finding buyers for an offer','Pitching and following up','Planning and managing projects','Teamwork and handling feedback','Communicating clearly at work','Building a mix of skills'],
  offers:['Marketing','Sales','Project management','Soft skills','Communication','Combined skills training'],
  context:'Current stage',stages:['In college or university','Recently graduated','In my first role','Preparing for an internship'],org:'College or company',offerLabel:'Training area'}
};
var FORM_MARKUP=`
<form class="fm enquiry-form">
 <div class="enquiry-fields">
  <label class="enquiry-audience"><span>Which best describes you?</span><select name="audience" required><option value="">Choose your audience</option><option value="founder">Founder or business</option><option value="institution">University or incubator</option><option value="fresher">Student or fresher</option></select></label>
  <label data-context-field hidden><span><span data-context-label>Stage</span> <small>(optional)</small></span><select name="context" disabled></select></label>
  <label class="enquiry-wide"><span data-problem-label>What do you need help with?</span><select name="problem" required disabled></select></label>
  <label class="enquiry-wide" data-offer-field hidden><span><span data-offer-label>Service</span> <small>(optional)</small></span><select name="offer" disabled></select></label>
  <label><span>Your name</span><input name="visitor" autocomplete="name" maxlength="90" required></label>
  <label><span><span data-org-label>Organisation</span> <small>(optional)</small></span><input name="org" autocomplete="organization" maxlength="100"></label>
  <label class="enquiry-wide"><span>Anything else Aryan should know? <small>(optional)</small></span><textarea name="notes" rows="3" maxlength="320"></textarea></label>
 </div>
 <p class="enquiry-note">Review your message in WhatsApp or email before you send it.</p>
 <div class="enquiry-actions">
  <button class="btn wa" type="submit" value="whatsapp">Open WhatsApp draft</button>
  <button class="btn bl" type="submit" value="email">Open email draft</button>
 </div>
 <div class="enquiry-followup" hidden>
  <p role="status"></p>
  <a data-enquiry-wa target="_blank" rel="noopener">Open WhatsApp again</a>
  <a data-enquiry-email>Open email again</a>
 </div>
</form>`;
function mk(host){
 var template=D.createElement('template');template.innerHTML=FORM_MARKUP.trim();
 var f=template.content.firstElementChild;host.appendChild(f);
 var x=f.elements,follow=$('.enquiry-followup',f);
 function options(select,placeholder,values){
  select.replaceChildren(new Option(placeholder,''));
  values.forEach(function(value){select.add(new Option(value,value))});
 }
 function setAudience(w,pre){
  var group=ENQUIRY[w];
  x.audience.value=group?w:'';
  options(x.problem,group?'Choose what fits':'Choose your audience first',group?group.problems.concat(['Not sure / something else']):[]);
  options(x.offer,'Not sure / no preference',group?group.offers:[]);
  options(x.context,'Select if relevant',group?group.stages:[]);
  x.problem.disabled=x.offer.disabled=x.context.disabled=!group;
  $('[data-offer-field]',f).hidden=$('[data-context-field]',f).hidden=!group;
  $('[data-problem-label]',f).textContent=group?group.question:'What do you need help with?';
  $('[data-context-label]',f).textContent=group?group.context:'Stage';
  $('[data-org-label]',f).textContent=group?group.org:'Organisation';
  $('[data-offer-label]',f).textContent=group?group.offerLabel:'Service';
  if(group&&pre){
   if(group.problems.includes(pre))x.problem.value=pre;
   if(group.offers.includes(pre))x.offer.value=pre;
   if(pre==='Not sure yet, I need a plan'&&w==='founder')x.offer.value='Marketing audit';
  }
  follow.hidden=true;
 }
 x.audience.addEventListener('change',function(){setAudience(x.audience.value)});
 f.addEventListener('input',function(){follow.hidden=true;x.visitor.setCustomValidity('')});
 f.addEventListener('submit',function(e){
  e.preventDefault();
  var group=ENQUIRY[x.audience.value],name=x.visitor.value.trim();
  if(!name){x.visitor.setCustomValidity('Please enter your name.');f.reportValidity();return}
  if(!group||!f.reportValidity())return;
  var msg=['Hi Aryan,','Audience: '+group.label,'I need help with: '+x.problem.value,'Name: '+name];
  if(x.offer.value)msg.push('Interested in: '+x.offer.value);
  if(x.context.value)msg.push(group.context+': '+x.context.value);
  if(x.org.value.trim())msg.push(group.org+': '+x.org.value.trim());
  if(x.notes.value.trim())msg.push('Details: '+x.notes.value.trim());
  var body=msg.join('\n');
  var waLink=$('[data-enquiry-wa]',follow),email=$('[data-enquiry-email]',follow);
  waLink.href=wa(body);
  email.href='mailto:marketing@scalewitharyan.com?subject='+encodeURIComponent('Enquiry from '+name)+'&body='+encodeURIComponent(body);
  var byEmail=e.submitter&&e.submitter.value==='email';
  $('[role="status"]',follow).textContent='Your '+(byEmail?'email':'WhatsApp')+' draft is ready. Review it and send when you’re ready.';
  follow.hidden=false;
  (byEmail?email:waLink).click();
 });
 setAudience(host.dataset.audience||'');
 return {start:function(w,pre){f.reset();x.visitor.setCustomValidity('');setAudience(w,pre)}};
}
var mod=mk($('#modalForm')),inlineHost=$('#inlineForm'),last=null;
if(inlineHost)mk(inlineHost);
var behind=[$('#nav'),$('#top'),$('footer'),bar,$('.skip-link')].filter(Boolean);
function open(w,n){last=D.activeElement;mod.start(w||(inlineHost&&inlineHost.dataset.audience)||'',n);mo.classList.add('on');D.body.style.overflow='hidden';bar.classList.remove('on');behind.forEach(function(el){el.inert=true});$('#mox').focus()}
function close(){mo.classList.remove('on');D.body.style.overflow='';behind.forEach(function(el){el.inert=false});onS();if(last)last.focus({preventScroll:true})}
$$('[data-open]').forEach(function(b){b.addEventListener('click',function(){open(b.getAttribute('data-open'),b.getAttribute('data-need'))})});
$('#mox').onclick=close;mo.addEventListener('click',function(e){if(e.target===mo)close()});
addEventListener('keydown',function(e){
 if(!mo.classList.contains('on'))return;
 if(e.key==='Escape'){close();return}
 if(e.key!=='Tab')return;
 var focusable=$$('button:not(:disabled),a[href],input:not(:disabled),select:not(:disabled),textarea:not(:disabled)',mo).filter(function(el){return el.getClientRects().length});
 var first=focusable[0],end=focusable[focusable.length-1],active=D.activeElement;
 if(e.shiftKey&&active===first){e.preventDefault();end.focus()}
 else if(!e.shiftKey&&active===end){e.preventDefault();first.focus()}
});
})();
