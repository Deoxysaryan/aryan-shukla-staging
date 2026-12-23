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
function initNavigation(){
 var header=$('#nav'),links=$('.site-links',header),toggle=D.createElement('button');
 var compact=matchMedia('(max-width:849px)');
 links.id='main-navigation';
 toggle.type='button';toggle.className='nav-toggle';toggle.textContent='Menu';
 toggle.setAttribute('aria-controls',links.id);
 links.before(toggle);
 function set(open){
  toggle.hidden=!compact.matches;
  toggle.setAttribute('aria-expanded',String(open));
  links.hidden=compact.matches&&!open;
 }
 toggle.onclick=function(){set(links.hidden)};
 links.addEventListener('click',function(e){if(e.target.closest('a'))set(false)});
 D.addEventListener('keydown',function(e){
  if(e.key==='Escape'&&compact.matches&&!links.hidden){set(false);toggle.focus()}
 });
 D.addEventListener('pointerdown',function(e){if(!header.contains(e.target))set(false)});
 header.addEventListener('focusout',function(e){if(e.relatedTarget&&!header.contains(e.relatedTarget))set(false)});
 compact.addEventListener('change',function(){set(false)});
 header.classList.add('has-menu');set(false);
}
initNavigation();
function wa(t){
 var clean=t.replace(/(?:\p{Regional_Indicator}{2}|[0-9#*]\uFE0F?\u20E3|\p{Extended_Pictographic}(?:\uFE0F|\p{Emoji_Modifier})*(?:\u200D\p{Extended_Pictographic}(?:\uFE0F|\p{Emoji_Modifier})*)*)/gu,'');
 return 'https://wa.me/'+WA+'?text='+encodeURIComponent(clean.replace(/ {2,}/g,' ').replace(/ +$/gm,''));
}
$$('[data-wa]').forEach(function(a){a.href=wa(a.getAttribute('data-wa'));a.target='_blank';a.rel='noopener'});
function initPositioningPlayer(controls){
 var frame=controls.previousElementSibling;
 var video=frame&&(frame.matches('video')?frame:$('video',frame));
 if(!video)return;
 if(video.closest('.ai-offer'))video.addEventListener('playing',function(){video.classList.add('started')},{once:true});
 controls.innerHTML=
  '<button type="button" data-film-play aria-label="Play film"><svg viewBox="0 0 24 24" aria-hidden="true"><path data-film-play-icon d="m8 5 12 7-12 7z"/><path data-film-pause-icon d="M9 5v14m6-14v14" hidden/></svg></button>'+
  '<input data-film-progress type="range" aria-label="Film position" min="0" max="20" step="0.1" value="0" disabled>'+
  '<span data-film-time>0:00 / 0:20</span>'+
  '<button type="button" data-film-mute aria-label="Mute film" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4z"/><path data-film-sound d="M15 9a4.2 4.2 0 0 1 0 6m3-9a8.5 8.5 0 0 1 0 12"/><path data-film-silent d="m16 10 5 5m0-5-5 5" hidden/></svg></button>'+
  '<button type="button" data-film-full aria-label="Full screen"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 3H5a2 2 0 0 0-2 2v3m13-5h3a2 2 0 0 1 2 2v3m0 8v3a2 2 0 0 1-2 2h-3M3 16v3a2 2 0 0 0 2 2h3"/></svg></button>';
 var play=$('[data-film-play]',controls),progress=$('[data-film-progress]',controls),
     timer=$('[data-film-time]',controls),mute=$('[data-film-mute]',controls),
     full=$('[data-film-full]',controls);
 if(frame.matches('#enquiry-film .overview-player')){
  var cover=play.cloneNode(true);
  cover.removeAttribute('data-film-play');
  cover.className='cover-play';
  $('svg',cover).setAttribute('width','24');
  $('svg',cover).setAttribute('fill','currentColor');
  cover.onclick=function(){play.focus({preventScroll:true});play.click()};
  video.addEventListener('play',function(){cover.remove()},{once:true});
  video.addEventListener('error',function(){cover.remove()});
  frame.appendChild(cover);
 }
 function clock(seconds){
  var rounded=Math.floor(seconds);
  return Math.floor(rounded/60)+':'+String(rounded%60).padStart(2,'0');
 }
 function update(){
  var active=!video.paused&&!video.ended,duration=Number.isFinite(video.duration)?video.duration:(Number(controls.dataset.duration)||20);
  play.setAttribute('aria-label',active?'Pause film':video.ended?'Replay film':'Play film');
  $('[data-film-play-icon]',play).toggleAttribute('hidden',active);
  $('[data-film-pause-icon]',play).toggleAttribute('hidden',!active);
  progress.disabled=!video.readyState;
  progress.max=duration;
  progress.value=video.currentTime;
  progress.setAttribute('aria-valuetext',clock(video.currentTime)+' of '+clock(duration));
  timer.textContent=clock(video.currentTime)+' / '+clock(duration);
  mute.setAttribute('aria-pressed',String(video.muted));
  $('[data-film-sound]',mute).toggleAttribute('hidden',video.muted);
  $('[data-film-silent]',mute).toggleAttribute('hidden',!video.muted);
 }
 video.controls=false;
 controls.hidden=false;
 var caption=Array.from(video.textTracks).find(function(track){return track.kind==='captions'});
 if(caption){
  var cc=D.createElement('button');
  cc.type='button';cc.textContent='CC';cc.setAttribute('aria-label','English captions');cc.setAttribute('aria-pressed',String(caption.mode==='showing'));
  cc.addEventListener('click',function(){caption.mode=caption.mode==='showing'?'hidden':'showing';cc.setAttribute('aria-pressed',String(caption.mode==='showing'))});
  controls.insertBefore(cc,full);
 }
 video.addEventListener('click',function(){if(!video.controls)play.click()});
 full.hidden=!(video.requestFullscreen||video.webkitEnterFullscreen);
 ['loadedmetadata','timeupdate','play','pause','ended','volumechange','seeked'].forEach(function(event){
  video.addEventListener(event,update);
 });
 play.addEventListener('click',function(){
  if(video.paused||video.ended){
   video.play().catch(function(){video.controls=true;controls.hidden=true;video.focus()});
  }else video.pause();
 });
 progress.addEventListener('input',function(){video.currentTime=Number(progress.value)});
 mute.addEventListener('click',function(){video.muted=!video.muted});
 full.addEventListener('click',function(){
  video.controls=true;
  if(video.requestFullscreen)video.requestFullscreen().catch(function(){video.controls=false});
  else if(video.webkitEnterFullscreen)video.webkitEnterFullscreen();
 });
 D.addEventListener('fullscreenchange',function(){video.controls=D.fullscreenElement===video});
 video.addEventListener('webkitendfullscreen',function(){video.controls=false});
 update();
}
$$('[data-film-controls]').forEach(initPositioningPlayer);
$$('.overview-player, .film, .reel').forEach(function(player){
 var video=$('video',player),play=$('.overview-play,.vpb',player);
 if(!video||!play)return;
 video.controls=false;play.hidden=false;
 play.addEventListener('click',function(){
  video.controls=true;play.hidden=true;
  video.play().catch(function(){});
  video.focus({preventScroll:true});
 });
});

function initHomeProof(){
 var track=$('#home-quotes'),controls=$('.proof-controls');
 if(!track||!controls)return;
 var slides=$$('figure',track),previous=$('[data-proof-prev]',controls),next=$('[data-proof-next]',controls),
     toggle=$('[data-proof-toggle]',controls),counter=$('[data-proof-count]',controls);
 var rotating=false,visible=false,hover=false,focused=false,timer=0;
 function step(){return slides[1].offsetLeft-slides[0].offsetLeft}
 function shown(){return Math.max(1,Math.round(track.clientWidth/step()))}
 function last(){return slides.length-shown()}
 function index(){return Math.max(0,Math.min(last(),Math.round(track.scrollLeft/step())))}
 function update(){
  var i=index(),end=i+shown();
  counter.textContent=(shown()>1?(i+1)+' to '+end:i+1)+' of '+slides.length;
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
var vids=$$('video');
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
/* Scroll progress, mobile actions, and diagram motion. */
var prog=$('#prog'),nav=$('#nav'),bar=$('#bar'),jr=$('#jr'),mo=$('#mo'),cd=$('#cd'),cdu=$('#cd .up'),cds=$('#cd .stl'),tk=false;
var contactSurfaces=$$('#inlineForm,#contact-methods,.footer-contact');
function cl(x){return x<0?0:x>1?1:x}
function onS(){var y=scrollY,H=innerHeight,h=D.documentElement.scrollHeight-H,jb=jr?jr.getBoundingClientRect():null,cb=cd?cd.getBoundingClientRect():null;
 prog.style.transform='scaleX('+(h>0?Math.min(1,y/h):0).toFixed(4)+')';
 nav.classList.toggle('s',y>8);
 bar.classList.toggle('on',innerWidth<700&&y>120&&!mo.classList.contains('on')&&!contactSurfaces.some(function(el){
  var rect=el.getBoundingClientRect();
  return rect.top<H-44&&rect.bottom>nav.offsetHeight+44;
 }));
 if(jr)jr.style.setProperty('--p',RM?1:cl((H*.72-jb.top)/(jb.height||1)).toFixed(3));
 if(cd){var p=RM?1:cl((H*.9-cb.top)/(H*.5));cdu.style.strokeDashoffset=(1.02*(1-cl(p/.6))).toFixed(3);cds.style.strokeDashoffset=(1.02*(1-cl((p-.6)/.4))).toFixed(3);cd.classList.toggle('p1',p>.3);cd.classList.toggle('p2',p>.72);}
 tk=false}
function req(){if(!tk){tk=true;requestAnimationFrame(onS)}}
addEventListener('scroll',req,{passive:true});addEventListener('resize',req);onS();
if('ResizeObserver' in window)new ResizeObserver(req).observe($('#top'));

/* testimonial dots */
var tq=$('#tqs'),td=$('#tqd'),cards=tq&&td?$$('.tq',tq):[];
cards.forEach(function(c,i){var b=D.createElement('button');b.setAttribute('aria-label','Testimonial '+(i+1));b.onclick=function(){c.scrollIntoView({behavior:RM?'auto':'smooth',inline:'center',block:'nearest'})};td.appendChild(b)});
function dots(){var r=tq.getBoundingClientRect(),m=r.left+r.width/2,bi=0,bd=Infinity;cards.forEach(function(c,i){var cr=c.getBoundingClientRect(),d=Math.abs(cr.left+cr.width/2-m);if(d<bd){bd=d;bi=i}});$$('button',td).forEach(function(b,i){b.classList.toggle('on',i===bi);if(i===bi)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current')})}
if(tq&&td){tq.addEventListener('scroll',dots,{passive:true});dots();}
$$('.scr').forEach(function(s){s.addEventListener('keydown',function(e){
 if(e.key!=='ArrowRight'&&e.key!=='ArrowLeft')return;
 if(s.scrollWidth<=s.clientWidth)return;
 e.preventDefault();
 s.scrollBy({left:s.clientWidth*.8*(e.key==='ArrowRight'?1:-1),behavior:RM?'instant':'smooth'});
})});

/* The same enquiry form and choices serve inline and modal entry points. */
var ENQUIRY={
 founder:{label:'Founder or business owner',question:'What is holding the business back?',
  problems:['Our offer is hard to explain','Too few relevant enquiries','Enquiries don’t turn into sales','Ads are costing too much','Low search visibility','Our website or app needs work','Content misses our audience','Our brand identity is unclear','Teams aren’t aligned','I need to understand my sales numbers'],
  offers:['One-to-one founder consultation','Marketing audit','System integrator','Positioning and GTM','SEO and AI search','Paid ads','Website or app','Social and personal branding','Logo and brand identity','Decode Your Business with Data'],
  context:'Business stage',stages:['Idea to first customers','First revenue','Growth','Established business'],org:'Company or startup',offerLabel:'Service'},
 institution:{label:'University or incubator',question:'What are you planning?',
  problems:['Founders need to test offers','Startups need feedback','Students need skills for work','We need a speaker or workshop','We need a training plan','Founders need help reading sales data'],
  offers:['Cohort training for founders','1:1 startup consultations','Skills training for students','Guest session or workshop','Decode Your Business with Data'],
  context:'Audience for the session',stages:['Startup founders','Students or freshers','Founders and students','Faculty or programme team'],org:'Institution',offerLabel:'Training format'},
 fresher:{label:'Student or fresher',question:'What would you like help with?',
  problems:['Finding buyers for an offer','Pitching and following up','Planning and managing projects','Teamwork and handling feedback','Communicating clearly at work','Building a mix of skills'],
  offers:['Paid cohort','One-to-one mentoring','Training through my college','Marketing','Sales','Project management','Soft skills','Communication','Combined skills training'],
  context:'Current stage',stages:['In college or university','Recently graduated','In my first role','Preparing for an internship'],org:'College or company',offerLabel:'Training area'}
};
if(D.body.classList.contains('layout-index'))ENQUIRY.founder.offers.push('360\u00b0 marketing execution');
Object.values(ENQUIRY).forEach(function(group){
 group.offers.push('AI enablement training');
 group.problems.push('Applying AI to real tasks');
});
var FORM_MARKUP=`
<div class="quick-contact"><a href="https://wa.me/918860557250" target="_blank" rel="noopener">WhatsApp Aryan</a><a href="mailto:marketing@scalewitharyan.com">Email Aryan</a></div>
<form class="fm enquiry-form" action="/enquiry.php" method="post">
 <h3>Prepare an enquiry</h3>
 <div class="enquiry-fields">
  <fieldset class="role-choice enquiry-wide"><legend>Which best describes you?</legend>
   ${Object.entries(ENQUIRY).map(([key,item])=>'<label><input type="radio" name="audience" required value="'+key+'"><span>'+item.label+'</span></label>').join('')}
  </fieldset>
  <label class="enquiry-wide"><span>Your name</span><input name="visitor" autocomplete="name" maxlength="90" required></label>
  <label class="enquiry-wide"><span>Reply email (for email enquiries)</span><input name="email" type="email" autocomplete="email" maxlength="254" required></label>
  <input name="company_url" hidden tabindex="-1" autocomplete="off">
 </div>
 <details class="enquiry-more"><summary>Add details <small>(optional)</small></summary>
  <div class="enquiry-fields">
  <fieldset class="role-choice enquiry-wide needs" hidden><legend data-problem-label></legend></fieldset>
   <label class="enquiry-wide" data-offer-field hidden><span data-offer-label>Service</span><select name="offer" disabled></select></label>
   <label data-context-field hidden><span data-context-label>Stage</span><select name="context" disabled></select></label>
   <label><span data-org-label>Organisation</span><input name="org" autocomplete="organization" maxlength="100"></label>
   <label class="enquiry-wide"><span>Anything else Aryan should know?</span><textarea name="notes" rows="3" maxlength="320"></textarea></label>
  </div>
 </details>
 <p class="enquiry-note">Email enquiries go to marketing@scalewitharyan.com. WhatsApp opens a draft for you to review.</p>
 <div class="enquiry-actions">
  <button class="btn bl" type="submit" value="email">Submit enquiry by email</button>
  <button class="btn wa" type="submit" value="whatsapp" formnovalidate>Open WhatsApp draft</button>
 </div>
 <p class="enquiry-status" role="status"></p>
 <div class="enquiry-followup" hidden>
  <a data-enquiry-wa target="_blank" rel="noopener">Open WhatsApp draft</a>
 </div>
</form>`;
function homepageFounderDraft(fields,name){
 if(!D.body.classList.contains('layout-index')||fields.audience.value!=='founder')return '';
 var routes={
  'Marketing audit':["I'd like a paid marketing audit to see where we're losing buyers.","What would you need to audit how we get and follow up with leads?"],
  'System integrator':["I'd like you to build and run our marketing and sales operation with our team.","What would you own, and what would stay with our team?"],
  '360\u00b0 marketing execution':["I'd like your team to handle the marketing work for us.","Which parts of our marketing could your team take on directly?"]
 };
 var offer=fields.offer.value;
 if(!Object.hasOwn(routes,offer))return '';
 var stages={
  'Idea to first customers':"We're working towards our first customers.",
  'First revenue':"We've made our first sales.",
  'Established business':"We've been in business for a while."
 };
 var problems={
  'Our offer is hard to explain':"We're struggling to explain our offer clearly.",
  'Too few relevant enquiries':"We're not getting enough enquiries from the right people.",
  'Enquiries don\u2019t turn into sales':"We get enquiries, but too few turn into sales.",
  'Ads are costing too much':"We're spending more on ads than we'd like.",
  'Low search visibility':"People aren't finding us in search.",
  'Our website or app needs work':"Our website or app needs work.",
  'Content misses our audience':"Our content isn't reaching the right people.",
  'Our brand identity is unclear':"Our brand identity isn't clear yet.",
  'Teams aren\u2019t aligned':"Our teams aren't on the same page.",
  'I need to understand my sales numbers':"I'd like to get a clearer read on our sales numbers.",
  'Applying AI to real tasks':"I'd like to use AI in our day-to-day work.",
  'Not sure / something else':"I'm not sure what needs fixing first."
 };
 var company=fields.org.value.trim(),notes=fields.notes.value.trim();
 var intro="Hi Aryan, I'm "+name+(company?' from '+company:'')+'.';
 var stage=fields.context.value,problem=fields.problem.value;
 var opening=[intro,Object.hasOwn(stages,stage)?stages[stage]:'',Object.hasOwn(problems,problem)?problems[problem]:'',routes[offer][0]].filter(Boolean).join(' ');
 return [opening,notes,routes[offer][1]].filter(Boolean).join('\n\n');
}
function mk(host){
 var template=D.createElement('template');template.innerHTML=FORM_MARKUP.trim();
 var f=template.content.querySelector('form');host.appendChild(template.content);
 var x=f.elements,follow=$('.enquiry-followup',f),status=$('[role="status"]',f),more=$('.enquiry-more',f);
 function clearDraft(){
  follow.hidden=true;
  status.textContent='';
  follow.querySelectorAll('a').forEach(a=>a.removeAttribute('href'));
 }
 function options(select,placeholder,values){
  select.replaceChildren(new Option(placeholder,''));
  values.forEach(function(value){select.add(new Option(value,value))});
 }
 function showOffer(){
  $('summary',more).firstChild.textContent=x.offer.value?x.offer.value+' · Edit details ':'Add details ';
 }
 x.offer.addEventListener('change',showOffer);
 function setAudience(w,pre){
  var group=ENQUIRY[w];
  more.open=false;
  f.querySelectorAll('[name=audience]').forEach(input=>input.checked=!!group&&input.value===w);
  var needs=$('.needs',f);
  needs.hidden=!group;
  needs.querySelectorAll('label').forEach(label=>label.remove());
  if(group)group.problems.concat(['Not sure / something else']).forEach(function(value){
   var choice=D.createElement('label'),input=D.createElement('input'),caption=D.createElement('span');
   input.type='radio';input.name='problem';input.value=value;
   caption.textContent=value==='Communicating clearly at work'?'Clear workplace messages':value;
   choice.append(input,caption);needs.append(choice);
  });
  options(x.offer,'Not sure / no preference',group?group.offers:[]);
  options(x.context,'Select if relevant',group?group.stages:[]);
  x.offer.disabled=x.context.disabled=!group;
  $('[data-offer-field]',f).hidden=$('[data-context-field]',f).hidden=!group;
  $('[data-problem-label]',f).textContent=group?group.question:'What do you need help with?';
  $('[data-context-label]',f).textContent=group?group.context:'Stage';
  $('[data-org-label]',f).textContent=group?group.org:'Organisation';
  $('[data-offer-label]',f).textContent=group?group.offerLabel:'Service';
  if(group&&pre){
   if(group.problems.includes(pre))x.problem.value=pre;
   if(group.offers.includes(pre))x.offer.value=pre;
  }
  showOffer();
  clearDraft();
 }
 f.querySelectorAll('[name=audience]').forEach(function(input){
  input.addEventListener('change',function(){setAudience(input.value,host.dataset.topic||defaultTopic)});
 });
 f.addEventListener('input',function(){clearDraft();x.visitor.setCustomValidity('')});
 f.addEventListener('keydown',function(e){
  if(e.key==='Enter' && e.target.matches('input'))e.preventDefault();
 });
 f.addEventListener('submit',async function(e){
  e.preventDefault();
  if(!e.isTrusted||!e.submitter)return;
  var byEmail=e.submitter.value==='email';
  var group=ENQUIRY[x.audience.value],name=x.visitor.value.trim();
  if(!name){x.visitor.setCustomValidity('Please enter your name.');f.reportValidity();return}
  if(!group){f.querySelector('[name=audience]').reportValidity();return}
  if(byEmail&&!f.reportValidity())return;
  if(byEmail){
   clearDraft();
   if(location.origin!=='https://scalewitharyan.com'){
    status.textContent='Preview only. No email was sent.';return;
   }
   var button=e.submitter;
   if(button.disabled)return;
   button.disabled=true;status.textContent='Submitting enquiry...';
   try{
    var response=await fetch(f.action,{method:'POST',mode:'same-origin',redirect:'error',
     headers:{'Content-Type':'application/json',Accept:'application/json'},
     body:JSON.stringify({email:x.email.value.trim(),visitor:name,audience:x.audience.value,
      problem:x.problem.value,offer:x.offer.value,context:x.context.value,org:x.org.value.trim(),
      notes:x.notes.value.trim(),company_url:x.company_url.value})});
    if(response.status!==202)throw new Error();
    var receipt=await response.json();
    if(receipt?.ok!==true||receipt.code!=='accepted')throw new Error();
    status.textContent='Your enquiry was accepted for email delivery.';
    f.dispatchEvent(new Event('swa:email-enquiry-accepted',{bubbles:true}));
   }catch{
    status.textContent='Email submission could not be confirmed. Try again or open a WhatsApp draft.';
   }finally{button.disabled=false}
   return;
  }
  var body=homepageFounderDraft(x,name);
  if(!body){
   var msg=['Hi Aryan,','Audience: '+group.label,'Name: '+name];
   if(x.problem.value)msg.push('I need help with: '+x.problem.value);
   if(x.offer.value)msg.push('Interested in: '+x.offer.value);
   if(x.context.value)msg.push(group.context+': '+x.context.value);
   if(x.org.value.trim())msg.push(group.org+': '+x.org.value.trim());
   if(x.notes.value.trim())msg.push('Details: '+x.notes.value.trim());
   msg.push('Page: '+D.querySelector('main h1').innerText.replace(/\s+/g,' ').trim());
   body=msg.join('\n');
  }
  var waLink=$('[data-enquiry-wa]',follow);
  waLink.href=wa(body);
  status.textContent='Draft ready. Press Send in WhatsApp to reach Aryan.';
  follow.hidden=false;
  waLink.click();
 });
 setAudience(host.dataset.audience||'',host.dataset.topic);
 var entryKey=null,defaultTopic=null;
 return {start:function(w,pre){
  var nextKey=JSON.stringify([w||'',pre||'']);
  if(entryKey===nextKey)return;
  entryKey=nextKey;defaultTopic=pre;
  more.open=false;x.visitor.setCustomValidity('');setAudience(w,pre);
 }};
}
var mod=mk($('#modalForm')),inlineHost=$('#inlineForm'),last=null;
if(inlineHost&&!inlineHost.closest('.short-close'))mk(inlineHost);
var behind=[$('#nav'),$('#top'),$('footer'),bar,$('.skip-link')].filter(Boolean);
function open(w,n){last=D.activeElement;mod.start(w||(inlineHost&&inlineHost.dataset.audience)||'',n);mo.classList.add('on');D.body.style.overflow='hidden';bar.classList.remove('on');behind.forEach(function(el){el.inert=true});$('#mox').focus()}
function close(){mo.classList.remove('on');D.body.style.overflow='';behind.forEach(function(el){el.inert=false});onS();if(last)last.focus({preventScroll:true})}
$$('[data-open]').forEach(function(b){
 b.setAttribute('aria-haspopup','dialog');
 b.addEventListener('click',function(e){e.preventDefault();open(b.getAttribute('data-open'),b.getAttribute('data-need'))});
});
$('#mox').onclick=close;mo.addEventListener('click',function(e){if(e.target===mo)close()});
addEventListener('keydown',function(e){
 if(!mo.classList.contains('on'))return;
 if(e.key==='Escape'){close();return}
 if(e.key!=='Tab')return;
 var focusable=$$('button:not(:disabled),a[href],summary,input:not(:disabled),select:not(:disabled),textarea:not(:disabled)',mo).filter(function(el){return el.getClientRects().length});
 var first=focusable[0],end=focusable[focusable.length-1],active=D.activeElement;
 if(e.shiftKey&&active===first){e.preventDefault();end.focus()}
 else if(!e.shiftKey&&active===end){e.preventDefault();first.focus()}
});
})();

// Keep the full articles available without scripting and on wider screens.
(() => {
 const phone = matchMedia('(max-width: 700px)');
 const items = [];
 function fold(node, title) {
  const panel = document.createElement('details');
  panel.className = 'phone-detail';
  panel.open = !!node.closest('.story-method li:first-child');
  const summary = document.createElement('summary');
  summary.textContent = title;
  panel.append(summary);
  items.push({panel,node});
 }
 document.querySelectorAll('.story-method li > h3').forEach(h => {
  const p = h.nextElementSibling;
  if (p && p.matches('p')) fold(p, 'How we did it');
 });
 document.querySelectorAll('.service-evidence').forEach(e => {
  const client = e.querySelector('strong');
  fold(e, client ? client.textContent.replace(/:$/, '') + (client.textContent.startsWith('What we check') ? '' : ' example') : 'See an example');
 });
 function layout() {
  for (const {panel,node} of items) {
   if (phone.matches || node.matches(".service-evidence")) {
    if(panel.isConnected)continue;
    node.before(panel);
    panel.append(node);
   } else if (panel.isConnected) panel.replaceWith(node);
  }
 }
 phone.addEventListener('change',layout);
 layout();
})();
