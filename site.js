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

/* headlines: each word sits in a mask, so every line rises out of it */
$$('.hl').forEach(function(h){var ws=[];h.setAttribute('aria-label',h.textContent.replace(/\s+/g,' ').trim());
 (function walk(n){[].slice.call(n.childNodes).forEach(function(c){
  if(c.nodeType===3){var fr=D.createDocumentFragment();c.textContent.split(/(\s+)/).forEach(function(p){if(!p)return;if(!p.trim()){fr.appendChild(D.createTextNode(' '));return}
   var m=D.createElement('span'),i=D.createElement('span');m.className='m';m.setAttribute('aria-hidden','true');i.textContent=p;m.appendChild(i);fr.appendChild(m);ws.push(m)});n.replaceChild(fr,c)}
  else if(c.nodeType===1)walk(c)})})(h);
 h._w=ws;h.classList.add('sp')});
function lines(h){var top=null,li=-1;h._w.forEach(function(m){var t=m.offsetTop;if(top===null||Math.abs(t-top)>4){li++;top=t}m.firstChild.style.setProperty('--ld',(li*.05).toFixed(2)+'s')})}

/* counters */
function count(el){if(el._d)return;el._d=1;var n=parseFloat(el.getAttribute('data-n')),f=+el.getAttribute('data-f')||0,s=el.getAttribute('data-s')||'',t0=null,T=1400;
 if(RM){el.textContent=n.toFixed(f)+s;return}
 function st(t){if(!t0)t0=t;var p=Math.min(1,(t-t0)/T),e=1-Math.pow(1-p,3);el.textContent=(n*e).toFixed(f)+s;if(p<1)requestAnimationFrame(st)}requestAnimationFrame(st)}
if(!RM)$$('[data-n]').forEach(function(el){el.textContent='0'});
function reveal(t){if(t._w)lines(t);t.classList.add('in');$$('[data-n]',t).forEach(count)}

/* one observer: reveals, counters, loops that run only on screen, and videos that play at 30% visible */
var vids=$$('video.lz');
$$('.journey').forEach(function(d){d.addEventListener('toggle',function(){if(!d.open)$('video',d).pause()})});
function vp(v,on){if(RM||v._u)return;if(on){v.muted=true;var p=v.play();if(p&&p.catch)p.catch(function(){})}else if(!v.paused)v.pause()}
var io=new IntersectionObserver(function(es){es.forEach(function(e){var t=e.target,on=e.isIntersecting;
 if(t._lv)t.classList.toggle('lv',on);
 if(t._vd){vp(t,on&&e.intersectionRatio>=.3);return}
 if(t._rv&&on&&(e.intersectionRatio>=.12||e.intersectionRect.height>innerHeight*.2)){t._rv=0;reveal(t);if(!t._lv)io.unobserve(t)}
})},{threshold:[0,.12,.3],rootMargin:'0px 0px -6% 0px'});
$$('.rv,.hl').forEach(function(el){if(RM)reveal(el);else{el._rv=1;io.observe(el)}});
if(!RM){$$('.loop').forEach(function(el){el._lv=1;io.observe(el)});vids.forEach(function(v){v._vd=1;io.observe(v)})}

/* video pause and play control */
$$('.vpb').forEach(function(b){var v=b.parentNode.querySelector('video');
 function ui(){var on=!v.paused;b.classList.toggle('pz',!on);b.setAttribute('aria-label',on?'Pause video':'Play video')}
 v.addEventListener('play',ui);v.addEventListener('pause',ui);ui();
 b.addEventListener('click',function(){if(v.paused){v._u=0;v.muted=true;var p=v.play();if(p&&p.catch)p.catch(function(){})}else{v._u=1;v.pause()}})});

/* one scroll listener on rAF: progress, nav, sticky bar, stage line, problem line, hero parallax, posters */
var prog=$('#prog'),nav=$('#nav'),bar=$('#bar'),jr=$('#jr'),talk=$('#talk'),mo=$('#mo'),cd=$('#cd'),cdu=$('#cd .up'),cds=$('#cd .stl'),pi=$('.hero .pi'),tk=false;
function cl(x){return x<0?0:x>1?1:x}
function onS(){var y=scrollY,H=innerHeight,h=D.documentElement.scrollHeight-H,tr=talk?talk.getBoundingClientRect():null,jb=jr?jr.getBoundingClientRect():null,cb=cd?cd.getBoundingClientRect():null,pb=pi?pi.parentNode.getBoundingClientRect():null,vt=vids.map(function(v){return v._p?0:v.getBoundingClientRect().top});
 vids.forEach(function(v,i){if(!v._p&&vt[i]<H*2.5){v._p=1;v.poster=v.getAttribute('data-poster')}});
 prog.style.transform='scaleX('+(h>0?Math.min(1,y/h):0).toFixed(4)+')';
 nav.classList.toggle('s',y>8);
 bar.classList.toggle('on',y>520&&(!tr||tr.top>H)&&!mo.classList.contains('on'));
 if(jr)jr.style.setProperty('--p',RM?1:cl((H*.72-jb.top)/(jb.height||1)).toFixed(3));
 if(cd){var p=RM?1:cl((H*.9-cb.top)/(H*.5));cdu.style.strokeDashoffset=(1.02*(1-cl(p/.6))).toFixed(3);cds.style.strokeDashoffset=(1.02*(1-cl((p-.6)/.4))).toFixed(3);cd.classList.toggle('p1',p>.3);cd.classList.toggle('p2',p>.72);}
 if(!RM&&pb&&pb.bottom>0&&pb.top<H){var m=pb.height*.065,t=-(pb.top+pb.height/2-H/2)*.08;pi.style.transform='translate3d(0,'+Math.max(-m,Math.min(m,t)).toFixed(1)+'px,0)'}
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

/* form */
var NEEDS={founder:['Positioning and go-to-market','Ads that bring leads','Website or app','SEO and AI visibility','Social media and personal brand','Hiring and managing teams or agencies','Not sure yet, I need a plan'],
 institution:['Cohort training for founders','Digital marketing training for students','1:1 consultation for our startups','A guest session','Something else'],
 fresher:['Career direction','Sales skills','Handling first job stress','Learning digital marketing']};
var Q2={founder:'What do you need help with?',institution:'What are you planning?',fresher:'Where do you want guidance?'};
var OL={founder:'Company or startup',institution:'Institution',fresher:'College or company'};
var WHO={founder:'I run a startup or business',institution:'I am from a university or incubator',fresher:'I am a student or fresher'};
var STAGES=['Idea to first customers','First revenue','Growth'];
var uid=0;
function mk(host){var f=$('#formT').content.firstElementChild.cloneNode(true);host.appendChild(f);var S={who:null,needs:[],stage:''},url='',k=++uid;
 ['name','phone','org'].forEach(function(n){f[n].id='f'+k+'-'+n;$('label[data-for="'+n+'"]',f).htmlFor=f[n].id});
 $('[data-en]',f).id='f'+k+'-en';$('[data-ep]',f).id='f'+k+'-ep';f.name.setAttribute('aria-describedby','f'+k+'-en');f.phone.setAttribute('aria-describedby','f'+k+'-ep');
 function go(n){$$('.fs',f).forEach(function(s){s.classList.toggle('on',s.getAttribute('data-s')==n)});$('.fp i',f).style.width=(Math.min(n,3)/3*100)+'%';if(n==3)setTimeout(function(){try{f.name.focus({preventScroll:true})}catch(e){}},350)}
 function setWho(w,pre){S.who=w;S.needs=pre?[pre]:[];$('[data-q2]',f).textContent=Q2[w];$('[data-ol]',f).textContent=OL[w];var box=$('[data-needs]',f);box.innerHTML='';
  NEEDS[w].forEach(function(n){var b=D.createElement('button');b.type='button';b.textContent=n;b.setAttribute('aria-pressed',S.needs.indexOf(n)>-1);if(S.needs.indexOf(n)>-1)b.className='on';
   b.onclick=function(){var i=S.needs.indexOf(n);if(i>-1)S.needs.splice(i,1);else S.needs.push(n);b.classList.toggle('on');b.setAttribute('aria-pressed',i<0);$('[data-e2]',f).classList.remove('on')};box.appendChild(b)});var sb=$('[data-stages]',f);S.stage='';sb.innerHTML='';$('[data-stage]',f).hidden=w!=='founder';if(w==='founder')STAGES.forEach(function(n){var b=D.createElement('button');b.type='button';b.textContent=n;b.setAttribute('aria-pressed','false');b.onclick=function(){S.stage=S.stage===n?'':n;$$('button',sb).forEach(function(x){var on=x.textContent===S.stage;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)})};sb.appendChild(b)});go(2)}
 $$('[data-who]',f).forEach(function(b){b.onclick=function(){setWho(b.getAttribute('data-who'))}});
 $$('[data-back]',f).forEach(function(b){b.onclick=function(){var c=+$('.fs.on',f).getAttribute('data-s');go(c-1)}});
 $('[data-next]',f).onclick=function(){if(!S.needs.length){$('[data-e2]',f).classList.add('on');return}go(3)};
 function msg(){var l=['Hi Aryan, '+WHO[S.who]+'.'].concat(S.stage?['Stage: '+S.stage+'.']:[],['I need help with: '+S.needs.join(', ')+'.','Name: '+f.name.value.trim(),'Phone: '+f.phone.value.trim()]);if(f.org.value.trim())l.push(OL[S.who]+': '+f.org.value.trim());return l.join('\n')}
 function check(){var ok=true,nm=f.name.value.trim(),ph=f.phone.value.replace(/[^\d]/g,'');
  var bn=nm.length<2;f.name.classList.toggle('bad',bn);f.name.setAttribute('aria-invalid',bn);$('[data-en]',f).classList.toggle('on',bn);if(bn)ok=false;
  var bp=ph.length<10||ph.length>13;f.phone.classList.toggle('bad',bp);f.phone.setAttribute('aria-invalid',bp);$('[data-ep]',f).classList.toggle('on',bp);if(bp)ok=false;
  if(!ok)(bn?f.name:f.phone).focus();return ok}
 function mail(m){return 'mailto:marketing@scalewitharyan.com?subject='+encodeURIComponent('Enquiry from '+f.name.value.trim())+'&body='+encodeURIComponent(m)}
 $('.fs[data-s="3"] [data-mail]',f).addEventListener('click',function(e){if(!check()){e.preventDefault();return}this.href=mail(msg())});
 f.addEventListener('submit',function(e){e.preventDefault();
  if(!check())return;var m=msg();url=wa(m);var ml=mail(m);
  $$('[data-mail]',f).forEach(function(a){a.href=ml});var ag=$('[data-again]',f);ag.href=url;ag.target='_blank';ag.rel='noopener';
  var a=D.createElement('a');a.href=url;a.target='_blank';a.rel='noopener';D.body.appendChild(a);a.click();a.remove();go(4)});
 return {start:function(w,n){if(w&&NEEDS[w])setWho(w,n);else{S.who=null;go(1)}}}}
var inl=$('#inlineForm')?mk($('#inlineForm')):null,mod=mk($('#modalForm')),last=null;
var behind=[$('#nav'),$('#top'),$('footer'),bar];
function open(w,n){last=D.activeElement;mod.start(w,n);mo.classList.add('on');D.body.style.overflow='hidden';bar.classList.remove('on');behind.forEach(function(el){el.inert=true});$('#mox').focus()}
function close(){mo.classList.remove('on');D.body.style.overflow='';behind.forEach(function(el){el.inert=false});if(last)try{last.focus()}catch(e){}onS()}
$$('[data-open]').forEach(function(b){b.addEventListener('click',function(){open(b.getAttribute('data-open'),b.getAttribute('data-need'))})});
$('#mox').onclick=close;mo.addEventListener('click',function(e){if(e.target===mo)close()});addEventListener('keydown',function(e){if(e.key==='Escape'&&mo.classList.contains('on'))close()});
})();
