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
    if (open) closeButton.focus();
    else {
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

const story = document.getElementById('courtyardStory');
const hero = story.querySelector('.gp-build-hero');
const stage = document.getElementById('courtyardStage');
const canvas = document.getElementById('courtyardCanvas');
const label = document.getElementById('courtyardLabel');
const photo = document.getElementById('courtyardPhoto');
const chapter = document.getElementById('courtyardChapter');
const steps = [...story.querySelectorAll('[data-build-step]')];
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const connection = navigator.connection;

const phases = [
    { id: 'ground', starts: 0, focus: 0, label: 'Shape the ground', detail: 'The courtyard model starts with the ground levels.' },
    { id: 'stone', starts: .062, focus: .31, label: 'Build the terraces', detail: 'Lay the paving and build the steps and walls that hold each level.' },
    { id: 'planting', starts: .37, focus: .565, label: 'Plant in layers', detail: 'Set trees for shade and plant the beds at each level.' },
    { id: 'water', starts: .59, focus: .83, label: 'Bring in water', detail: 'Connect the basins so water flows down through the courtyard.' },
    { id: 'finished', starts: .89, focus: .985, label: 'The finished courtyard', detail: 'Original Greener Pastures project photograph.' }
];

let model;
let loading = false;
let failed = false;
let frame = 0;
let currentPhase = '';
let lastWidth = 0;
let lastHeight = 0;
let lastProgress = -1;

const clamp = progress => Math.min(1, Math.max(0, progress));

function scrollSpan() {
    return Math.max(0, story.offsetHeight - hero.offsetHeight);
}

function updateChapter(phase) {
    if (currentPhase === phase.id) return;
    currentPhase = phase.id;
    hero.dataset.phase = phase.id;
    label.textContent = phase.label;
    chapter.textContent = phase.detail;
    photo.setAttribute('aria-hidden', String(phase.id !== 'finished'));
    for (const step of steps) {
        if (step.dataset.buildStep === phase.id) step.setAttribute('aria-current', 'step');
        else step.removeAttribute('aria-current');
    }
}

function render() {
    frame = 0;
    if (!model) return;
    const bounds = story.getBoundingClientRect();
    const width = stage.clientWidth;
    const height = stage.clientHeight;
    if (bounds.bottom < 0 || bounds.top > innerHeight || !width || !height) return;
    if (width !== lastWidth || height !== lastHeight) {
        model.resize(width, height);
        lastWidth = width;
        lastHeight = height;
        lastProgress = -1;
    }
    const progress = clamp(-bounds.top / Math.max(scrollSpan(), 1));
    if (progress === lastProgress) return;
    // Freeze the WebGL frame behind the photo once the transition has finished.
    if (progress < .977 || lastProgress < .977) model.draw(progress);
    lastProgress = progress;
    const crossfade = clamp((progress - .855) / .122);
    hero.style.setProperty('--photo-reveal', (crossfade * crossfade * (3 - 2 * crossfade)).toFixed(4));
    hero.style.setProperty('--build-progress', progress.toFixed(4));
    for (let index = phases.length - 1; index >= 0; index--) {
        if (progress < phases[index].starts) continue;
        updateChapter(phases[index]);
        break;
    }
}

function invalidate() {
    if (!frame) frame = requestAnimationFrame(render);
}

function revertToPhoto() {
    cancelAnimationFrame(frame);
    frame = 0;
    model?.destroy();
    model = null;
    lastWidth = 0;
    lastHeight = 0;
    lastProgress = -1;
    story.classList.remove('is-3d');
    hero.style.removeProperty('--photo-reveal');
    hero.style.removeProperty('--build-progress');
    hero.dataset.phase = phases[0].id;
    currentPhase = '';
    label.textContent = 'Greener Pastures courtyard';
    photo.removeAttribute('aria-hidden');
}

async function activate() {
    if (reducedMotion.matches || connection?.saveData) {
        revertToPhoto();
        return;
    }
    if (model || loading || failed) return;

    loading = true;
    try {
        const { createCourtyard } = await import('./scene.js');
        if (reducedMotion.matches || connection?.saveData) return;
        // Capture anchors before inserting the sticky scroll range.
        const anchorTop = story.getBoundingClientRect().top + scrollY;
        const wasBelowHero = scrollY >= anchorTop + story.offsetHeight - 1;
        const previousHeight = story.offsetHeight;
        model = createCourtyard(canvas);
        story.classList.add('is-3d');
        if (wasBelowHero) {
            window.scrollTo({ top: scrollY + story.offsetHeight - previousHeight, behavior: 'instant' });
        }
        render();
    } catch (error) {
        failed = true;
        revertToPhoto();
        console.info('Greener Pastures courtyard photo fallback.', error.message);
    } finally {
        loading = false;
    }
}

for (const step of steps) {
    step.addEventListener('click', event => {
        const phase = phases.find(item => item.id === step.dataset.buildStep);
        if (!model || !phase) return;
        event.preventDefault();
        const top = story.getBoundingClientRect().top + scrollY;
        window.scrollTo({ top: top + phase.focus * scrollSpan(), behavior: 'smooth' });
    });
}

canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    failed = true;
    revertToPhoto();
});
canvas.addEventListener('webglcontextrestored', () => {
    failed = false;
    activate();
});
addEventListener('scroll', invalidate, { passive: true });
addEventListener('resize', invalidate);
const resize = new ResizeObserver(invalidate);
resize.observe(stage);
reducedMotion.addEventListener('change', activate);
connection?.addEventListener?.('change', activate);
activate();
