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
    { id: 'stonework', start: .15, stop: .24 },
    { id: 'planting', start: .35, stop: .46 },
    { id: 'scope', start: .57, stop: .68 },
    { id: 'water', start: .81, stop: .95 }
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
    const fade = .019;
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
    const cameraStep = 1 - Math.exp(-elapsed / 68);
    const pointerStep = 1 - Math.exp(-elapsed / 83);
    const remaining = target - progress;
    const stepLimit = .033 * elapsed / 16.67;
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
        model.draw(progress, pointer.x, pointer.y);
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

function photoOptions() {
    const phone = window.matchMedia('(max-width: 680px)').matches;
    const portrait = portraitDisplay.matches;
    const fullDetail = new URLSearchParams(location.search).get('detail') === '4k' ||
        (!phone && window.devicePixelRatio * innerWidth > 2700);
    const editedSize = fullDetail ? 3840 : phone ? 1000 : 1920;
    const originalSize = fullDetail ? 3840 : phone ? 800 : 1600;
    const portraitSize = fullDetail ? 3840 : 1600;
    return {
        anchors: [0, .15, .57, .80],
        dissolves: [.079, .088, .079],
        scenes: [
            {
                image: portrait ? `assets/immersive/balcony-portrait-${portraitSize}.webp` : `assets/immersive/balcony-${editedSize}.webp`,
                depth: portrait ? 'assets/immersive/balcony-portrait-depth.png' : 'assets/immersive/balcony-depth.png',
                focus: portrait ? [.5, .50] : [.52, .66], move: [.085, -.045, .21], nearDepth: 7.4, edgeRatio: 1.51
            },
            {
                image: `assets/immersive/approach-${editedSize}.webp`, depth: 'assets/immersive/approach-depth.png',
                focus: [.68, .58], slide: -.13, move: [-.19, .027, .40], aimDepth: 12, nearDepth: 6.5, edgeRatio: 1.44
            },
            {
                image: `assets/immersive/reverse-${editedSize}.webp`, depth: 'assets/immersive/reverse-depth.png',
                focus: [.54, .60], move: [.095, .025, .23], nearDepth: 6, edgeRatio: 1.46
            },
            {
                image: `assets/4k/arcade-${originalSize}.webp`,
                focus: [.66, .73], still: true
            }
        ]
    };
}

async function enableModel() {
    if (reducedMotion.matches) return;
    const revision = ++loadRevision;
    try {
        const { makePhotoDepth } = await import('./photo-depth.js?v=photo-flow');
        if (revision !== loadRevision || reducedMotion.matches) return;
        const loaded = await makePhotoDepth(canvas, photoOptions());
        if (revision !== loadRevision || reducedMotion.matches) {
            loaded.dispose();
            return;
        }
        model?.dispose();
        model = loaded;
        if (!experience.classList.contains('is-live')) {
            setLive(true);
            progress = target;
        }
        resize();
    } catch {
        if (revision === loadRevision && !model) usePhoto();
    }
}

controls.forEach((control, index) => {
    control.addEventListener('click', () => {
        window.scrollTo({ top: trackTop + trackLength * chapters[index].stop, behavior: 'smooth' });
    });
});
stage.addEventListener('pointermove', event => {
    if (!model || event.pointerType !== 'mouse') return;
    const stageTop = Math.min(0, trackTop + trackLength - window.scrollY);
    pointerTarget = {
        x: clamp(event.clientX / stageWidth) * 2 - 1,
        y: clamp((event.clientY - stageTop) / stageHeight) * 2 - 1
    };
    requestDraw();
});
stage.addEventListener('pointerleave', () => {
    pointerTarget = { x: 0, y: 0 };
    requestDraw();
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
        progress = target;
        requestDraw();
    } else {
        previousTime = 0;
        cancelAnimationFrame(frame);
        frame = 0;
    }
}).observe(stage);
window.addEventListener('resize', resize, { passive: true });
portraitDisplay.addEventListener('change', enableModel);
reducedMotion.addEventListener('change', () => {
    if (reducedMotion.matches) usePhoto();
    else enableModel();
});
canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    usePhoto();
});
canvas.addEventListener('webglcontextrestored', enableModel);

enableModel();
