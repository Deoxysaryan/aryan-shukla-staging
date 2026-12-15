'use strict';

const nav = document.getElementById('globalNav');
const menu = document.getElementById('mobileMenuBtn');
const drawer = document.getElementById('mobileDrawer');
const closeButton = document.getElementById('mobileCloseBtn');
const mobileServices = document.getElementById('mobileServices');
const mobileServicesTrigger = drawer.querySelector('.mobile-services-toggle');
const desktopServices = document.getElementById('desktopServices');
const desktopServicesTrigger = nav.querySelector('.services-trigger');
const desktopServicesMenu = desktopServices.closest('.services-menu');
const obscuredContent = [nav, document.getElementById('app'), document.querySelector('footer')];

function setDesktopServices(open) {
    desktopServicesMenu.classList.toggle('open', open);
    desktopServicesTrigger.setAttribute('aria-expanded', String(open));
    desktopServices.inert = !open;
}

function setMobileServices(open) {
    mobileServices.classList.toggle('open', open);
    mobileServicesTrigger.setAttribute('aria-expanded', String(open));
    mobileServices.hidden = !open;
    mobileServices.inert = !open;
}

function setDrawer(open, restoreFocus = false) {
    if (open === drawer.classList.contains('open')) return;
    obscuredContent.forEach(element => { element.inert = open; });
    drawer.inert = !open;
    drawer.classList.toggle('open', open);
    drawer.setAttribute('aria-hidden', String(!open));
    menu.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('mobile-navigation-open', open);
    if (open) {
        const focusClose = () => {
            if (!drawer.inert && !drawer.contains(document.activeElement)) closeButton.focus();
        };
        requestAnimationFrame(() => requestAnimationFrame(focusClose));
        setTimeout(focusClose, 350);
    } else {
        setMobileServices(false);
        if (restoreFocus) menu.focus();
    }
}

desktopServicesTrigger.addEventListener('click', () => setDesktopServices(desktopServices.inert));
desktopServicesMenu.addEventListener('focusout', event => {
    if (event.relatedTarget && !desktopServicesMenu.contains(event.relatedTarget)) setDesktopServices(false);
});
mobileServicesTrigger.addEventListener('click', () => setMobileServices(mobileServices.hidden));
menu.addEventListener('click', () => setDrawer(true));
closeButton.addEventListener('click', () => setDrawer(false, true));
drawer.addEventListener('click', event => {
    if (event.target === drawer || event.target.closest('a')) setDrawer(false);
});
document.addEventListener('click', event => {
    if (!desktopServicesMenu.contains(event.target)) setDesktopServices(false);
});
document.addEventListener('keydown', event => {
    const drawerOpen = !drawer.inert;
    if (event.key === 'Escape') {
        if (drawerOpen) setDrawer(false, true);
        else if (!desktopServices.inert) {
            setDesktopServices(false);
            desktopServicesTrigger.focus();
        }
    } else if (event.key === 'Tab' && drawerOpen) {
        const controls = [...drawer.querySelectorAll('a[href], button:not([disabled])')]
            .filter(element => !element.closest('[hidden], [inert]'));
        const first = controls[0];
        const last = controls.at(-1);
        const movingPastLast = !event.shiftKey && document.activeElement === last;
        const movingBeforeFirst = event.shiftKey && document.activeElement === first;
        if (movingPastLast || movingBeforeFirst) {
            event.preventDefault();
            (movingBeforeFirst ? last : first).focus();
        }
    }
});

const experience = document.getElementById('courtyardExperience');
const stage = experience.querySelector('.courtyard-sticky');
const canvas = document.getElementById('courtyardCanvas');
const panels = [...stage.querySelectorAll('[data-copy]')];
const courtControls = stage.querySelector('.courtyard-controls');
const controls = [...stage.querySelectorAll('[data-courtyard-step]')];
const cue = stage.querySelector('.courtyard-cue');
const scrim = stage.querySelector('.courtyard-scrim');
const nextSection = experience.nextElementSibling;
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const portraitDisplay = window.matchMedia('(max-width: 680px) and (orientation: portrait)');
const chapters = [
    { id: 'overview', start: 0, stop: 0 },
    { id: 'stonework', start: .15, stop: .19 },
    { id: 'planting', start: .30, stop: .46 },
    { id: 'scope', start: .55, stop: .68 },
    { id: 'water', start: .76, stop: .95 }
];
const clamp = value => Math.max(0, Math.min(1, value));

let model;
let loadRevision = 0;
let frame = 0;
let previousTime = 0;
let progress = 0;
let target = 0;
let trackTop = 0;
let trackLength = 1;
let stageWidth = 1;
let stageHeight = 1;
let onScreen = true;
let displayedProgress = -1;
let activeChapter = -1;
let pointer = { x: 0, y: 0 };
let pointerTarget = { x: 0, y: 0 };

function readTarget() {
    target = clamp((window.scrollY - trackTop) / trackLength);
}

function measure() {
    const top = experience.getBoundingClientRect().top;
    stageWidth = stage.clientWidth;
    stageHeight = stage.clientHeight;
    trackTop = window.scrollY + top;
    trackLength = Math.max(1, experience.offsetHeight - stageHeight);
    readTarget();
}

function setLive(enabled) {
    const sectionTop = nextSection.getBoundingClientRect().top;
    const preservePosition = sectionTop < window.innerHeight && experience.getBoundingClientRect().top < -stage.clientHeight;
    experience.classList.toggle('is-live', enabled);
    if (preservePosition) {
        const delta = nextSection.getBoundingClientRect().top - sectionTop;
        if (Math.abs(delta) > 1) window.scrollBy({ top: delta, behavior: 'instant' });
    }
    measure();
}

function selectChapter(index) {
    if (activeChapter === index) return;
    const former = activeChapter;
    activeChapter = index;
    stage.dataset.scene = chapters[index].id;
    const focusedPanel = former >= 0 && panels[former].contains(document.activeElement);
    controls.forEach((control, number) => {
        if (number === index) control.setAttribute('aria-current', 'step');
        else control.removeAttribute('aria-current');
    });
    if (focusedPanel) controls[index].focus({ preventScroll: true });
    panels.forEach((panel, number) => { panel.inert = number !== index; });
}

function ease(value) {
    const t = clamp(value);
    return t * t * (3 - 2 * t);
}

function drawCopy() {
    if (displayedProgress === progress) return;
    displayedProgress = progress;
    const current = chapters.findLastIndex(chapter => progress >= chapter.start);
    selectChapter(current);
    const fade = .032;
    let introOpacity = 0;
    let numbersOpacity = 0;
    panels.forEach((panel, index) => {
        const enter = chapters[index].start;
        const leave = chapters[index + 1]?.start ?? 2;
        const arriving = index === 0 ? 1 : ease((progress - enter) / fade);
        const departing = 1 - ease((progress - leave + fade) / fade);
        const opacity = Math.min(arriving, departing);
        if (index === 0) introOpacity = opacity;
        if (index === 3) numbersOpacity = opacity;
        panel.style.opacity = opacity.toFixed(3);
        panel.style.visibility = opacity > 0 ? 'visible' : 'hidden';
        panel.style.transform = opacity > 0 && opacity < 1
            ? `translateY(${((1 - arriving) * 10 - (1 - departing) * 8).toFixed(2)}px)`
            : '';
    });
    cue.style.opacity = introOpacity.toFixed(3);
    cue.setAttribute('aria-hidden', String(introOpacity < .15));
    scrim.style.opacity = numbersOpacity.toFixed(3);
}

function draw(time) {
    frame = 0;
    if (!model || !onScreen) return;
    const elapsed = previousTime ? Math.min(50, time - previousTime) : 16.67;
    previousTime = time;
    const cameraStep = 1 - Math.exp(-elapsed / 90);
    const pointerStep = 1 - Math.exp(-elapsed / 83);
    const remaining = target - progress;
    const stepLimit = Math.min(.025,elapsed / 1450);
    progress += Math.max(-stepLimit, Math.min(stepLimit, remaining * cameraStep));
    pointer.x += (pointerTarget.x - pointer.x) * pointerStep;
    pointer.y += (pointerTarget.y - pointer.y) * pointerStep;
    const moving = Math.abs(target - progress) > .00045 ||
        Math.abs(pointerTarget.x - pointer.x) > .003 || Math.abs(pointerTarget.y - pointer.y) > .003;
    if (!moving) {
        progress = target;
        pointer = { ...pointerTarget };
        previousTime = 0;
    }

    try {
        if (!model.draw(progress)) {
            progress = displayedProgress < 0 ? 0 : displayedProgress;
            return;
        }
        experience.classList.add('has-frame');
        drawCopy();
        if (moving) requestDraw();
    } catch {
        usePhoto();
    }
}

function requestDraw() {
    if (model && onScreen && !frame) frame = requestAnimationFrame(draw);
}

function resize() {
    measure();
    model?.resize(stageWidth, stageHeight);
    requestDraw();
}

function usePhoto() {
    loadRevision += 1;
    cancelAnimationFrame(frame);
    frame = 0;
    previousTime = 0;
    experience.classList.remove('has-frame');
    const returnFocus = courtControls.contains(document.activeElement);
    selectChapter(0);
    for (const panel of panels) panel.removeAttribute('style');
    cue.removeAttribute('style');
    cue.removeAttribute('aria-hidden');
    scrim.removeAttribute('style');
    displayedProgress = -1;
    if (experience.classList.contains('is-live')) setLive(false);
    if (returnFocus) panels[0].querySelector('a').focus({ preventScroll: true });
    model?.dispose();
    model = undefined;
}

// Decode independent frames ahead of the scroll position in both directions.
async function enableModel() {
    if (reducedMotion.matches || model) return;
    const revision = ++loadRevision;
    const front=document.getElementById('arcadeView');
    const depthReady=import('./photo-depth.js').then(({makePhotoDepth})=>
        makePhotoDepth(front,{scenes:[{
            image:'assets/4k/arcade-3840.webp',depth:'assets/immersive/arcade-depth.png',
            focus:[.35,.52],move:[.09,-.025,.22],nearDepth:7,edgeRatio:1.5
        }]})
    ).catch(()=>null);
    canvas.style.opacity='0';
    const ctx=canvas.getContext('2d',{alpha:false});
    const cache=new Map(), loading=new Set(), sources=[];
    let last=-1, disposed=false, wanted=[], primary=[], waiting=false;
    function paint(image,alpha,focus){
        const w=canvas.width,h=canvas.height;
        const scale=Math.max(w/image.width,h/image.height);
        const x=(w-image.width*scale)*focus,y=(h-image.height*scale)*.5;
        ctx.globalAlpha=alpha;
        ctx.drawImage(image,x,y,image.width*scale,image.height*scale);
    }
    // Each layer contributes its exact weight, even inside a two-shot dissolve.
    function render(layers){
        let total=0;
        for (const [index,weight] of layers) {
            total+=weight;
            paint(cache.get(index),weight/total,index<72?.31:.58);
        }
    }
    function pump(){
        if(disposed || !sources.length)return;
        for(const i of wanted){
            if(loading.size>=3)break;
            if(!sources[i]||cache.has(i)||loading.has(i))continue;
            loading.add(i);
            createImageBitmap(sources[i]).then(img=>{
                if(disposed || !wanted.includes(i)){img.close();return;}
                cache.set(i,img);
                if(waiting && primary.every(k=>cache.has(k)))requestDraw();
            }).catch(()=>{if(!disposed)usePhoto()}).finally(()=>{loading.delete(i);pump()});
        }
    }
    function prepare(layers){
        primary=layers.map(pair=>pair[0]);
        const near=new Set(primary);
        for(let offset=1;offset<=5;offset++)for(const k of primary){
            if(k+offset<144)near.add(k+offset);
            if(k>=offset)near.add(k-offset);
        }
        wanted=[...near].slice(0,16);
        for(const [i,b] of cache)if(!near.has(i)){cache.delete(i);b.close()}
        waiting=primary.some(i=>!cache.has(i));
        pump();
        return !waiting;
    }
    const controller=new AbortController();
    // Consume each length-prefixed JPEG as soon as its bytes arrive.
    fetch('court-frames.bin',{signal:controller.signal}).then(async r=>{
        if(!r.ok)throw Error('Missing frames');
        const reader=r.body.getReader();
        let pending=new Uint8Array();
        while(!disposed){
            const {value,done}=await reader.read();
            if(done)break;
            const bytes=new Uint8Array(pending.length+value.length);
            bytes.set(pending);bytes.set(value,pending.length);
            const view=new DataView(bytes.buffer);
            let pos=0;
            while(pos+4<=bytes.length){
                const length=view.getUint32(pos,true);
                if(!length || length>2000000)throw Error('Invalid frame');
                if(pos+4+length>bytes.length)break;
                pos+=4;
                sources.push(new Blob([bytes.subarray(pos,pos+length)],{type:'image/jpeg'}));
                pos+=length;
            }
            pending=bytes.slice(pos);
            pump();
        }
        if(sources.length!==144)throw Error('Incomplete sequence');
    }).catch(()=>{if(!disposed && revision===loadRevision)usePhoto()});
    const depth=await depthReady;
    if (revision!==loadRevision || reducedMotion.matches) {controller.abort();depth?.dispose();return;}
    front.hidden=!depth;
    model={
        resize(w,h){
            depth?.resize(w,h);last=-1;
            const scale=Math.min(devicePixelRatio||1,Math.max(1280/w,720/h),1.8);
            canvas.width=Math.round(w*scale);canvas.height=Math.round(h*scale);
        },
        draw(p){
            const reveal=ease((p-.245)/.11),night=ease((p-.55)/.105);
            const layers=[];
            function sample(start,t,alpha){
                if(alpha<=0)return;
                const n=start+clamp(t)*71,i=Math.floor(n),u=n-i;
                layers.push([i,alpha*(1-u)]);
                if(u>0)layers.push([i+1,alpha*u]);
            }
            sample(0,(p-.245)/.41,1-night);
            sample(72,(p-.55)/.45,night);
            const ready=prepare(layers);
            if(reveal>0 && !ready)return false;
            const position=Math.min(1,p/.355);
            if(depth && last!==position){depth.draw(position);last=position}
            if(reveal>0)render(layers);
            canvas.style.opacity=String(reveal);
            return true;
        },
        dispose(){
            disposed=true;controller.abort();depth?.dispose();front.hidden=true;
            canvas.style.opacity='0';for(const img of cache.values())img.close();
        }
    };
    setLive(true);
    progress=target;
    resize();
}

controls.forEach((control, index) => {
    control.addEventListener('click', () => {
        window.scrollTo({ top: trackTop + trackLength * chapters[index].stop, behavior: 'smooth' });
    });
});
window.addEventListener('scroll', () => {
    if (!model) return;
    readTarget();
    if (target !== progress) requestDraw();
}, { passive: true });
new ResizeObserver(resize).observe(stage);
new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting === onScreen) return;
    onScreen = entry.isIntersecting;
    if (onScreen) {
        readTarget();
        requestDraw();
    } else {
        previousTime = 0;
        cancelAnimationFrame(frame);
        frame = 0;
    }
}).observe(stage);
window.addEventListener('resize', resize, { passive: true });

reducedMotion.addEventListener('change', () => {
    if (reducedMotion.matches) usePhoto();
    else enableModel();
});
enableModel();
