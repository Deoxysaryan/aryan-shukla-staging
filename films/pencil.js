import * as T from './three.module.js';
const key=location.search.slice(1),duration=key==='ai-offer'?19:20
const W=1200,H=({'first-brief':1200,'ai-offer':1200,'nng-film':1500,'founder-buyer-journey':1200})[key]||750, paper='#fcfaf4', ink='#19171a', orange='#e84c0b', wine='#620e26';
const clamp=x=>Math.max(0,Math.min(1,x)), smooth=x=>clamp(x)**2*(3-2*clamp(x)), ease=x=>1-(1-clamp(x))**4;
const {sin,cos,PI}=Math;
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(W,H); document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(2*Math.atan(H/2600)*180/PI, W/H,1,6000);
scene.background=new T.Color(0xedeceb);
const sky=new T.HemisphereLight(0xfffdfa,0xdeecff,2.1);
scene.add(sky);
function lamp(x,y,z,n){
 const l=new T.DirectionalLight(0xfffaf5,n);l.position.set(x,y,z);scene.add(l)
}
lamp(-330,510,680,2.2);lamp(150,-450,52,1.3);
const group=(parent)=>{let g=new T.Group();parent.add(g);return g};
const set=(o,x,y,z,a=0)=>{o.position.set(x,-y,z);o.rotation.z=-a;return o};
function obj(parent,geometry,material,x=0,y=0,z=0,a=0){
 const o=new T.Mesh(geometry,material);parent.add(o);return set(o,x,y,z,a)
}
function surface(w,h,scale=1){
 let c=document.createElement("canvas");c.width=w*scale;c.height=h*scale;
 let ctx=c.getContext('2d');ctx.scale(scale,scale);return ctx
}
function texture(c){
 let tx=new T.CanvasTexture(c.canvas);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;return tx
}
function plane(g,w,h,x,y,z,ctx,a=0,alpha=false){
 let mat=new T.MeshBasicMaterial({map:texture(ctx),transparent:alpha,depthWrite:!alpha,side:T.DoubleSide})
 return obj(g,new T.PlaneGeometry(w,h),mat,x,y,z,a)
}
const drops=new Map()
function shadow(g,w,h,x,y,z,blur=30,a=0,density=.33){
 const pad=blur*3,sw=w+2*pad,sh=h+2*pad, key=[sw,sh,density,blur].join(':')
 if(!drops.has(key)){
   let c=surface(sw,sh,.5);c.filter='blur('+blur*.5+'px)';c.fillStyle='rgba(19,12,5,'+density+')'
   c.fillRect(pad,pad,w,h);drops.set(key,c)
 }
 return plane(g,sw,sh,x,y,z,drops.get(key),a,true)
}
const random=(()=>{let s=42;return ()=>((s=Math.imul(s,1664525)+1013904223>>>0)/4294967296)})();
const fiber=surface(400,400),grid=fiber.createImageData(400,400)
for(let i=0;i<grid.data.length;i+=4){
 let v=18+random()*195;grid.data.set([v,v,v,25*random()],i)
}
fiber.putImageData(grid,0,0)
function page(w,h,b=paper){
 let c=surface(w,h,1.5); c.fillStyle=b;c.fillRect(0,0,w,h);
 c.fillStyle=c.createPattern(fiber.canvas,'repeat');c.fillRect(0,0,w,h);return c
}
function type(c,s,x,y,size,color=ink,width=1040,f='Jak',align='left'){
 c.fillStyle=color;c.textAlign=align;c.textBaseline='middle';c.font=size+'px '+f;
 const n=c.measureText(s).width
 if(n>width)c.font=Math.floor(size*width/n)+'px '+f;
 c.fillText(s,x,y)
}
function stroke(c,x,y,X,Y,col,width=2){
 c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.strokeStyle=col;c.lineWidth=width;c.stroke()
}
const photos={}
for(let [name,path] of [['Jak','bold.ttf'],['Body','regular.ttf']]){
 try{let font=new FontFace(name,'url('+path+')');document.fonts.add(await font.load())}catch(e){if(name!='Hand')throw e}
}
for(let n of ['aryan-daylight','nng','dp','dp_box','dp_mark','deuce_label','deuce_bottle','auralis_logo','auralis_site']){
 let a=new Image();a.src=n+'.jpg';await a.decode();photos[n]=a
}
function sheet(g,w,h,x,y,z,a,c){
 let s=set(group(g),x,y,z,a)
 shadow(s,w,h,10,18,-1,22,0,.27)
 plane(s,w,h,0,0,0,c)
 return s
}
const desk=group(scene)
plane(desk,4000,2800,0,0,-40,page(1200,900,'#d5d6d4'))
function model(color,metal=0,rough=.36){
 return new T.MeshStandardMaterial({color,roughness:rough,metalness:metal})
}
const bright=model(0xff6300,0,.21), wood=model(0xebbd86,.02,.6),lead=model(0xce3d04),silver=model(0xb9b8b5,.38,.23),ebony=model(0x141417,.05,.31)
const pen=group(scene)
function tube(lo,hi,r1,r2,material,n=48,parent=pen){
 let m=obj(parent,new T.CylinderGeometry(r2,r1,hi-lo,n),material,(hi+lo)/2)
 m.rotation.z=-PI/2;return m
}
tube(0,25,1.5,8,lead)
tube(25,112,8,31,wood)
for(let i=0;i<84;i++){
 let a=i*2.399, r=9+random()*19, x=25+(r-8)/23*87
 let s=obj(pen,new T.CylinderGeometry(.32,.14,random()*13+3,5),model(i%2?0xb57543:0xffdd9a),x,-r*cos(a),r*sin(a))
 s.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),new T.Vector3(1,.264*cos(a),.264*sin(a)).normalize())
}
tube(112,1172,32,32,bright,12)
tube(1172,1240,32,32,silver)
for(let x of [1174,1178,1182,1229,1233,1237])tube(x,x+2,33,33,ebony)
tube(1240,1303,31,31,ebony);tube(1303,1306,31,28,ebony)
const branding=surface(615,43,3)
type(branding,'Scale with Aryan',301,29,32,ink,522,'Jak','center')
for(let i=0;i<3;i++)stroke(branding,542+i*12,9,531+i*12,34,ink,5)
let print=plane(pen,615,43,666,0,32.1,branding,0,true)
const contact=shadow(scene,1310,43,0,0,36,16,0,.54)
function pencil(x,y,angle,z=50,lift=.15,scale=1){
 set(pen,x,y,z,angle);pen.rotation.order='ZYX';pen.rotation.y=-lift;pen.scale.setScalar(scale)
 let l=652*scale*cos(lift)
 set(contact,x+cos(angle)*l+14,y+sin(angle)*l+28,38,angle)
 contact.scale.set(scale*cos(lift),scale*(1+lift*4),1);contact.material.opacity=clamp(1-(z-46)/360)*.87
}
const drawn=[]
function mark(parent,points){
 let curve=new T.CatmullRomCurve3(points.map(([x,y])=>new T.Vector3(x,-y,3)))
 let geo=new T.TubeGeometry(curve,128,6.4,7,false)
 let line=obj(parent,geo,new T.MeshBasicMaterial({color:0xeb4d0c}))
 drawn.push(line)
 return u=>{
  line.visible=u>0;geo.setDrawRange(0,Math.floor(clamp(u)*128)*42)
  let a=curve.getPoint(clamp(u));parent.localToWorld(a);return [a.x,-a.y]
 }
}
const overlay=surface(W,H)
const screen=plane(scene,W,H,0,0,0,overlay,0,true)
screen.material.depthTest=false;screen.renderOrder=500;screen.frustumCulled=false
function caption(a,b,t){
 let ctx=overlay
 const y=H-26+17*(1-ease(t/.34))
 let gr=ctx.createLinearGradient(0,H-235,0,H)
 gr.addColorStop(0,'#05040800');gr.addColorStop(.45,'#050408db');gr.addColorStop(1,'#050408ff')
 ctx.fillStyle=gr;ctx.fillRect(0,H-268,W,268)
 type(ctx,a,57,y-108,44,'#ffab73')
 type(ctx,b,55,y-39,59,'#ffffff',1095)
}
function view(x,y,dist,tx=0,ty=0,roll=0){
 camera.position.set(x+tx,-y-ty,dist);camera.up.set(0,1,0);camera.lookAt(x,-y,0);camera.rotateZ(roll)
 camera.updateMatrixWorld()
 screen.position.copy(camera.position);screen.quaternion.copy(camera.quaternion);screen.translateZ(-1300)
}
function action(f,t,base,angle=-.51){
 let u=smooth(t),[x,y]=f(u),z=1-sin(PI*u)
 let leave=ease((t-1)/.58),enter=1-ease((t+.54)/.54)
 pencil(x+leave*1480+enter*370,y-leave*550-enter*630,angle+.06*sin(t*2),base+3+leave*185+enter*116,.31+.07*z,.92)
}
// Each spread is a physical surface. Coordinates are local to the paper.
const slate='#122d33', pine='#155441', ocean='#1b43aa', plum='#522441'
const art={
 'founder-buyer-journey':[slate,'#dbebe8'],
 'cohort-session':[ocean,'#e3ebf5'],
 'first-brief':['#9d430d','#ffd16f'],
 'ai-offer':['#22524b','#d0eae3'],
 'service-case':[wine,'#edd1ca'],
 'nng-film':[plum,'#eee4dc'],
 'work-reel':[ink,'#cdd0cf']
}
const [accent,stock]=art[key]||[ink,paper]
const landscape=H===750, tall=H===1500
const height=H-152, center=-95
const collection=[]
const base=group(scene)
function spread(start,heading,copy,style='plain'){
 const g=group(base), bg=style==='dark'?accent:paper
 const pageWidth=1160, left=style==='bound'?116:70
 const ctx=page(pageWidth,height,bg)
 const fg=style==='dark'?paper:ink, color=style==='dark'?'#ffb47d':accent
 const i=collection.length
 const pad=page(1210,height+46,i%2?stock:accent)
 sheet(g,1210,height+46,8,center+16,4,i%2?-.071:.083,pad)
 if(style==='bound'){
  ctx.fillStyle='#bbc6d780'
  for(let x=90;x<1130;x+=25)for(let y=26;y<height;y+=25)ctx.fillRect(x,y,2,2)
 }else if(style==='lined'){
  for(let y=110;y<height;y+=65)stroke(ctx,0,y,1160,y,'#ccd5db',1.8)
  stroke(ctx,46,0,46,height,'#dd9090')
 }
 const board=sheet(g,pageWidth,height,0,center,21,i%2?-.036:.028,ctx)
 if(style==='bound'){
  for(let y=48;y<height-26;y+=68){
   obj(board,new T.CircleGeometry(13,22),ebony,-518,y-height/2,1)
   const ring=obj(board,new T.TorusGeometry(39,6,12,42),silver,-557,y-height/2,8)
   ring.rotation.x=1.44
  }
 }
 const props=[],marks=[]
 function write(s,y,size=80,c=fg,x=left,w=1092-x){
  type(ctx,s,x,y,size,c,w)
  if(ctx.measureText(s).width>w+2)throw Error('Text too wide: '+s)
 }
 function headingLine(s){
  write(s,landscape?92:140,landscape?55:64,color)
  stroke(ctx,left,landscape?154:223,1090,landscape?154:223,color,3)
 }
 function draw(path,at,dur,slope=-.62){
  marks.push({at,dur,slope,run:mark(board,path.map(([x,y])=>[x-580,y-height/2]))})
 }
 function penLine(x,end,y,at=.64,dur=.8){
  draw([[x,y+6],[(x+end)*.5,y-3],[end,y-6]],at,dur)
 }
 function ring(x,y,rx,ry,at=.76,dur=1.26){
  draw(Array.from({length:48},(_,j)=>{
   const a=PI*(.53+2.08*j/47)
   return [x+rx*cos(a),y+ry*sin(a)+cos(a)*9]
  }),at,dur,-.96)
 }
 function tick(x,y,at){
  draw([[x-36,y],[x-6,y+29],[x+54,y-46]],at,.41,-1.12)
 }
 function print(name,x,y,w,h,rect=null,angle=0,at=0){
  const img=photos[name],src=rect||[0,0,img.width,img.height]
  const scale=Math.min((w-24)/src[2],(h-24)/src[3]),a=src[2]*scale,b=src[3]*scale
  const m=page(w,h,'#ffffff')
  m.drawImage(img,...src,(w-a)/2,(h-b)/2,a,b)
  const el=sheet(board,w,h,x-580,y-height/2,12+props.length*6,angle,m)
  props.push({el,at,x:x-580,y:y-height/2,angle})
 }
 const shot={g,ctx,board,start,heading,copy,marks,props,write,headingLine,draw,penLine,ring,tick,print,fg,color}
 collection.push(shot)
 return shot
}
function sign(start,role,headline,sub,call){
 const s=spread(start,'Aryan Shukla',call,'dark')
 if(landscape){
  s.print('aryan-daylight',881,281,448,366,null,.04)
  s.write(role,131,51,s.color,60,565)
  s.write(headline,263,69,paper,60,570)
  s.write(sub,352,70,paper,60,570)
  s.penLine(66,532,431,.32,.56)
 }else{
  const y=tall?413:336
  s.print('aryan-daylight',580,y,tall?759:624,tall?618:505,null,-.039)
  s.write(role,y+(tall?403:349),59,s.color)
  s.write(headline,y+(tall?540:459),93)
  s.write(sub,y+(tall?659:555),87)
 }
}
function edits(start,title,before,after1,after2,role,benefit){
 const s=spread(start,role,benefit,'lined')
 s.headingLine(title)
 s.write(before,382,84,'#605f61')
 s.penLine(63,Math.min(1100,ctxWidth(s,before)+87),380,.45,.67)
 s.write(after1,619,93,s.color)
 s.write(after2,735,90,s.color)
 s.penLine(68,Math.min(1080,ctxWidth(s,after2)+78),829,1.58,.65)
}
function ctxWidth(s,str){return s.ctx.measureText(str).width}

if(key==='founder-buyer-journey'){
 let s=spread(0,'Aryan Shukla  /  Marketing leadership','I help founders decide what comes first.')
 s.headingLine('Sales are flat.')
 const choices=['Spend more on ads?','Hire an agency?','Change the offer?']
 choices.forEach((v,i)=>{s.write(v,375+i*171,83,i===2?accent:ink)})
 s.draw([[1020,313],[1058,313],[1058,770],[1020,770]],.64,1.15)
 s=spread(3.35,'Positioning','I clarify why buyers should choose you.','bound')
 s.headingLine('Your offer')
 s.write('Who needs it?',363,93)
 s.write('What changes',561,88)
 s.write('for them?',685,95,accent)
 s.penLine(121,582,771,.75,.87)
 s=spread(7,'Budget  /  Rido Sports','I check lead quality before raising spend.')
 s.headingLine('What Rido sold')
 s.write('Flooring adhesive',340,90)
 s.write('What some callers wanted',558,61,accent)
 s.write('Shoe glue',736,113)
 s.ring(354,743,305,110,.88,1.3)
 s=spread(11,'Team & agencies','I give your team and agencies one plan.','dark')
 s.headingLine('Who owns the work?')
 ;['Staff','Agency','M2M'].forEach((name,j)=>{
   const x=204+j*376
   type(s.ctx,name,x,388,66,paper,296,'Jak','center')
   s.draw([[x,464],[x,525],[580,668]],.35+j*.54,.47)
 })
 type(s.ctx,'One sales goal',580,787,93,paper,1000,'Jak','center')
 s=spread(14.65,'Founder workload','I help you decide what to hand off.','lined')
 s.headingLine('Still doing every job?')
 ;['Delegate to staff','Hire for a gap','Bring in M2M'].forEach((v,i)=>{
   s.write(v,356+i*190,78,ink,185,893)
   s.tick(112,361+i*190,.32+i*.67)
 })
 sign(17.63,'Marketing leadership','Your next hire','or your next fix?','Talk to me before you commit budget.')
}
if(key==='cohort-session'){
 let s=spread(0,'Aryan Shukla  /  Universities & incubators','I coach founders on their own startups.','bound')
 s.headingLine('Founder workshops')
 s.write('A textbook case',253,78,'#676775')
 s.penLine(103,749,257,.44,.64)
 s.write('Your cohort’s startups',411,82,accent)
 s.penLine(121,946,477,1.57,.69)
 s=spread(3.8,'Group coaching','We turn a broad idea into a buyer test.')
 s.headingLine('Who will pay?')
 ;['Buyer','Offer','First test'].forEach((v,j)=>{
  const x=204+j*376
  type(s.ctx,v,x,314,71,ink,332,'Jak','center')
  if(j<2)s.penLine(x+101,x+248,375,.45+.55*j,.48)
 })
 s.ring(946,312,194,87,1.64,.93)
 s=spread(7.6,'Individual mentoring','I review one startup with one founder.','dark')
 s.headingLine('One founder. One sitting.')
 s.write('What blocks the first sale?',255,70)
 s.write('Agree on one action.',406,82,s.color)
 s.penLine(70,861,475,.74,1.11)
 s=spread(11.2,'Optional analytics workshop','I teach founders to spot lost sales.','bound')
 s.headingLine('Your 5 Growth Numbers')
 ;[112,168,71,135,143].forEach((v,i)=>{
  s.ctx.fillStyle=i===2?orange:accent;s.ctx.fillRect(165+i*181,389-v,114,v)
 })
 s.ring(584,353,96,71,.6,1.15)
 s.write('Read the numbers. Choose a fix.',454,54)
 s=spread(14.68,'Student workshops','Students practise working as a team.')
 s.headingLine('Working together')
 ;['Pitch a product','Assign tasks','Present the plan'].forEach((v,i)=>{
  s.write(v,224+110*i,63,ink,198,870)
  s.tick(122,227+110*i,.28+i*.64)
 })
 sign(17.58,'Campus programmes','Bring me your','cohort’s goals.','Plan a session for your students or founders.')
}
if(key==='first-brief'){
 let s=spread(0,'Aryan Shukla  /  Students & freshers','I train you on tasks I hire people to do.','bound')
 s.headingLine('Your first role')
 s.write('Know the theory?',369,90)
 s.write('Now show me',596,95,accent)
 s.write('how you use it.',722,95,accent)
 s.penLine(115,821,808,.63,.83)
 edits(3.2,'Marketing','Reach everyone.','Start with','first-time buyers.','Marketing','I teach you to choose a specific audience.')
 edits(6.5,'Sales','Let me pitch.','What problem','are you solving?','Sales','I coach you to listen before you sell.')
 s=spread(9.85,'Project management','You practise setting deadlines with a team.')
 s.headingLine('Launch plan')
 ;['Draft','Review','Publish'].forEach((v,i)=>{
  s.write(v,350+i*179,64)
  const x=409+i*165,y=308+i*179
  s.ctx.fillStyle=i===2?accent:slate;s.ctx.fillRect(x,y,275,94)
  type(s.ctx,['Mon','Wed','Fri'][i],x+137,y+42,57,paper,242,'Jak','center')
  s.tick(x+9,y+95,.4+i*.64)
 })
 edits(13.2,'Soft skills & communication','You’re wrong.','What would','you change?','Working through disagreement','I help you ask for useful feedback.')
 sign(17,'First-job training','Practise with me.','Get feedback.','Bring the skill you want to improve.')
}
if(key==='ai-offer'){
 let s=spread(0,'Aryan Shukla  /  Hands-on AI training','I train founders and students to check AI.','dark')
 s.headingLine('Would you send this?')
 s.write('“We’ll deliver',415,110)
 s.write('on Friday.”',573,111)
 s.ring(426,581,375,108,.56,1.23)
 s=spread(3.5,'Check the source','The client never confirmed a date.','bound')
 s.headingLine('Call notes')
 s.write('Delivery date',347,86)
 s.write('Not confirmed',478,95,accent)
 s.penLine(114,799,555,.43,.69)
 s.write('AI draft: Friday',736,87)
 s.penLine(516,833,733,1.41,.62)
 s=spread(7.2,'Brief the tool','I teach you to set limits in the prompt.','lined')
 s.headingLine('One rule for the draft')
 s.write('Only use facts',405,99)
 s.write('in my notes.',536,96)
 s.write('Flag missing dates.',744,86,accent)
 s.penLine(67,915,834,.78,.85)
 s=spread(11.1,'Review before sending','Now the reply makes no false promise.')
 s.headingLine('Revised reply')
 s.write('“I’ll check the',407,107)
 s.write('delivery date',548,104,accent)
 s.write('with our team.”',687,103)
 s.tick(990,791,.59)
 sign(15.3,'Practical AI workshops','Bring a task.','Check the output.','Build a repeatable workflow with me.')
}
if(key==='service-case'){
 let s=spread(0,'Aryan Shukla  /  Destination Pick','I led the shift from travel to weddings.')
 s.headingLine('Brand strategy')
 s.write('Travel packages',249,80,'#625252')
 s.penLine(69,705,248,.4,.54)
 s.write('Destination weddings',402,88,wine)
 s.penLine(66,983,481,1.37,.7)
 s=spread(3.34,'Brand identity','I led the rebrand, from logo to packaging concept.','dark')
 s.print('dp_mark',310,270,489,272,[0,0,400,212],-.05)
 s.print('dp_box',853,269,542,354,[88,10,582,359],.053,.41)
 s=spread(6.42,'Website & landing pages','M2M built the site and a page per destination.')
 s.print('dp',572,266,814,510,null,-.018)
 s=spread(10.14,'Meta & Google Ads','We targeted ads by location and interest.','bound')
 s.headingLine('Campaign strategy')
 s.write('Destination interest',248,75)
 s.draw([[166,311],[166,410],[295,410]],.31,.61)
 s.write('Matching landing page',399,75,accent,316,785)
 s=spread(13.48,'Lead automation','We routed enquiries to the team automatically.','dark')
 s.headingLine('From enquiry to follow-up')
 ;['Couple','Enquiry','Sales team'].forEach((v,i)=>{
  let x=192+i*373
  type(s.ctx,v,x,323,61,paper,324,'Jak','center')
  s.tick(x,433,.32+i*.58)
 })
 s=spread(16.54,'Destination Pick  /  Client-reported timeline','I lead the strategy. M2M delivers the work.')
 s.headingLine('From sitemap to launch')
 s.write('6 weeks',314,145,accent)
 s.write('Reported by Stanley Alexander',458,54)
 s.penLine(76,611,405,.36,.73)
}
if(key==='nng-film'){
 let s=spread(0,'Aryan Shukla  /  NNG system integrator','I brought three vendors under one plan.')
 s.headingLine('Who leads the launch?')
 ;['Editing','Ads','Website'].forEach((v,j)=>{
  const y=364+j*190
  s.write(v,y,80)
  s.draw([[443,y],[593,y],[676,552]],.4+j*.64,.51)
 })
 s.write('One plan',545,74,accent,712,381)
 s.print('aryan-daylight',590,983,448,363,null,-.04,.75)
 s=spread(3.8,'Brand leadership','I aligned the ads and content with the site.','dark')
 s.headingLine('The NNG launch')
 s.print('nng',580,559,1072,427,null,-.035)
 s.write('The new consultation',904,84)
 s.write('website went live.',1027,83,s.color)
 s=spread(7.65,'Recruitment','I set up hiring for two in-house roles.','lined')
 s.headingLine('Building the team')
 ;['Sales','Social media'].forEach((v,j)=>{
  s.write(v,450+j*266,103,ink,207,857)
  s.tick(128,460+j*266,.52+j*.8)
 })
 s=spread(11.14,'NNG  /  Meta Ads Manager','The total includes recruitment, not just enquiries.')
 s.headingLine('20 Oct to 30 Nov 2026')
 s.write('673',453,266,accent)
 s.write('Meta lead events',690,91)
 s.write('54 hiring leads',952,92,accent)
 s.ring(494,955,448,105,.86,1.32)
 sign(16.25,'Brand management','Multiple teams.','One lead.','I can coordinate your people and agencies.')
}
if(key==='work-reel'){
 const pairs=[
  ['Destination Pick','I direct the identity, starting with the mark.','dp_mark',[0,0,400,212],'Monogram'],
  ['Destination Pick','See the mark on a packaging concept.','dp_box',[88,10,582,359],'Gift box concept'],
  ['Deuce','We designed a label for the bottle.','deuce_label',null,'Label design'],
  ['Deuce','The name stays legible on the product.','deuce_bottle',null,'Bottle design'],
  ['Auralis','We created a wing mark for the jewellery brand.','auralis_logo',null,'Original identity'],
  ['Auralis','The same mark anchors the online store.','auralis_site',[0,0,760,417],'Online store']
 ]
 pairs.forEach(([brand,copy,file,crop,desc],j)=>{
  const s=spread(j*2.7,j===0?'Aryan Shukla  /  Brand identity':brand,copy,j%2?'plain':'dark')
  s.print(file,729,263,760,479,crop,j%2?.035:-.036)
  const words=desc.split(' ')
  words.forEach((word,i)=>s.write(word,218+i*69,55,s.fg,43,262))
  s.penLine(44,279,words.length*69+186,.35,.51)
 })
 sign(16.2,'Brand identity','One identity,','everywhere.','I lead design from logo to storefront at M2M.')
}

// Turn on only the current desk. Each printed proof settles independently.
function show(t){
 const i=collection.findLastIndex(s=>t>=s.start)
 const s=collection[i],q=t-s.start,span=(collection[i+1]?.start??duration)-s.start
 const progress=q/span,enter=1-ease(q/.56)
 for(const shot of collection)shot.g.visible=shot===s
 for(const m of drawn)m.visible=false
 pen.visible=contact.visible=false
 s.g.position.x=(i%2?1:-1)*128*enter
 s.g.rotation.z=(i%2?1:-1)*(.045*enter+.018*sin(progress*PI))
 view(0,-8,1498-55*smooth(progress)-94*enter,154*enter,48+152*enter,.048*enter)
 for(const {el,at,x,y,angle} of s.props){
  const move=1-ease((q-at)/.64)
  el.position.x=x+move*(at?896:82)
  el.position.y=-y-42*move
  el.rotation.z=-angle+move*.14+.024*progress
  el.position.z=12+Math.abs(angle)*30+move*33
 }
 const next=s.marks.findIndex(m=>q<m.at-.32)
 const active=next<0?s.marks.length-1:Math.max(0,next-1)
 for(let n=0;n<active;n++)s.marks[n].run(1)
 if(active>=0){
  let m=s.marks[active],u=(q-m.at)/m.dur
  if(u<1.75){
   pen.visible=contact.visible=true
   action(m.run,u,21,m.slope)
  }else m.run(1)
 }else{
  pen.visible=contact.visible=true
  pencil(443+42*sin(q),height*.37,-1.22+.09*progress,84,.09,.76)
 }
 overlay.clearRect(0,0,W,H)
 caption(s.heading,s.copy,q)
 screen.material.map.needsUpdate=true
 renderer.render(scene,camera)
}
window.timing={cuts:collection.map(s=>s.start),marks:collection.flatMap(s=>s.marks.map(m=>[m.at+s.start,m.dur])),duration}
window.frame=t=>{show(t);return renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1]}
window.ready=true
