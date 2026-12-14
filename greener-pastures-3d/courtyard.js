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

const experience = document.querySelector('#courtyardExperience');
const stage = experience.querySelector('.courtyard-sticky');
const canvas = document.getElementById('courtyardCanvas');
const chapterContext = document.getElementById('courtyardChapterContext');
const chapterTitle = document.getElementById('courtyardChapterTitle');
const chapterLead = document.getElementById('courtyardChapterLead');
const controls = [...stage.querySelectorAll('[data-courtyard-step]')];
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const chapters = [
    { id: 'overview', start: 0, stop: 0 },
    {
        id: 'stonework', start: .15, stop: .24, title: 'Set in stone',
        lead: 'Patterned paving and sandstone terraces define the routes through the courtyard.'
    },
    {
        id: 'planting', start: .35, stop: .46, title: 'The planted terraces',
        lead: 'Trees and layered beds soften the stone edges and frame the pool.'
    },
    {
        id: 'scope', start: .57, stop: .68, title: 'Greener Pastures in numbers',
        context: 'From the portfolio'
    },
    {
        id: 'water', start: .80, stop: .96, title: 'Water after dark',
        lead: 'The long pool reflects the illuminated sandstone arcades.'
    }
];
const clamp = value => Math.max(0, Math.min(1, value));

let model;
let loadRevision = 0;
let frame = 0;
let activeChapter = 'overview';
let progress = 0;
let pointer = { x: 0, y: 0 };
let pointerTarget = { x: 0, y: 0 };

function displayChapter(chapter) {
    if (activeChapter === chapter.id) return;
    activeChapter = chapter.id;
    stage.dataset.scene = chapter.id;
    const caption = chapter.context || 'Fort Barwara, Rajasthan';
    chapterContext.textContent = chapter.id === 'water' ? caption : caption + ' · AI-assisted view';
    chapterTitle.textContent = chapter.title || '';
    chapterLead.textContent = chapter.lead || '';
    chapterLead.hidden = !chapter.lead;
    controls.forEach(control => {
        if (control.dataset.courtyardStep === chapter.id) control.setAttribute('aria-current', 'step');
        else control.removeAttribute('aria-current');
    });
}

function getTrackLength() {
    return Math.max(1, experience.offsetHeight - stage.offsetHeight);
}

function readProgress() {
    return clamp(-experience.getBoundingClientRect().top / getTrackLength());
}

function draw() {
    frame = 0;
    if (!model) return;
    const target = readProgress();
    progress += (target - progress) * .24;
    pointer.x += (pointerTarget.x - pointer.x) * .22;
    pointer.y += (pointerTarget.y - pointer.y) * .22;
    const moving = Math.abs(target - progress) > .001 ||
        Math.abs(pointerTarget.x - pointer.x) > .003 || Math.abs(pointerTarget.y - pointer.y) > .003;
    if (!moving) {
        progress = target;
        pointer = { ...pointerTarget };
    }

    try {
        model.draw(progress, pointer.x, pointer.y);
        displayChapter(chapters.findLast(chapter => progress >= chapter.start));
        if (moving) requestDraw();
    } catch {
        usePhoto();
    }
}

function requestDraw() {
    if (model && !frame) frame = requestAnimationFrame(draw);
}

function resize() {
    if (!model || !stage.clientWidth || !stage.clientHeight) return;
    model.resize(stage.clientWidth, stage.clientHeight);
    requestDraw();
}

function usePhoto() {
    loadRevision += 1;
    cancelAnimationFrame(frame);
    frame = 0;
    experience.classList.remove('is-live');
    model?.dispose();
    model = undefined;
    displayChapter(chapters[0]);
}

function photoOptions() {
    const phone = window.matchMedia('(max-width: 680px)').matches;
    const portrait = window.matchMedia('(max-width: 680px) and (orientation: portrait)').matches;
    const fullDetail = new URLSearchParams(location.search).get('detail') === '4k' ||
        (!phone && window.devicePixelRatio * innerWidth > 2700);
    const editedSize = fullDetail ? 3840 : phone ? 1000 : 1920;
    const originalSize = fullDetail ? 3840 : phone ? 800 : 1600;
    const portraitSize = fullDetail ? 3840 : 1600;
    return {
        anchors: [0, .15, .57, .80],
        scenes: [
            {
                image: portrait ? `assets/immersive/balcony-portrait-${portraitSize}.webp` : `assets/immersive/balcony-${editedSize}.webp`,
                depth: portrait ? 'assets/immersive/balcony-portrait-depth.png' : 'assets/immersive/balcony-depth.png',
                focus: portrait ? [.5, .50] : [.52, .66], move: [.15, -.07, .36], nearDepth: 4.3, edgeRatio: 1.40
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
                image: `assets/4k/arcade-${originalSize}.webp`, depth: 'assets/immersive/arcade-depth.png',
                focus: [.66, .73], still: true
            }
        ]
    };
}

async function enableModel() {
    if (reducedMotion.matches || model) return;
    const revision = ++loadRevision;
    try {
        const { makePhotoDepth } = await import('./photo-depth.js?v=photo-study');
        if (revision !== loadRevision || reducedMotion.matches) return;
        const stageWasAbove = experience.getBoundingClientRect().bottom < 0;
        const loaded = await makePhotoDepth(canvas, photoOptions());
        if (revision !== loadRevision || reducedMotion.matches) {
            loaded.dispose();
            return;
        }
        model = loaded;
        experience.classList.add('is-live');
        if (stageWasAbove) window.scrollBy({ top: getTrackLength(), behavior: 'instant' });
        progress = readProgress();
        resize();
    } catch {
        usePhoto();
    }
}

controls.forEach(control => {
    const chapter = chapters.find(item => item.id === control.dataset.courtyardStep);
    control.addEventListener('click', () => {
        window.scrollTo({
            top: window.scrollY + experience.getBoundingClientRect().top + getTrackLength() * chapter.stop,
            behavior: 'smooth'
        });
    });
});
stage.addEventListener('pointermove', event => {
    if (!model || event.pointerType !== 'mouse') return;
    const rect = stage.getBoundingClientRect();
    pointerTarget = {
        x: (event.clientX - rect.left) * 2 / rect.width - 1,
        y: (event.clientY - rect.top) * 2 / rect.height - 1
    };
    requestDraw();
});
stage.addEventListener('pointerleave', () => {
    pointerTarget = { x: 0, y: 0 };
    requestDraw();
});
window.addEventListener('scroll', () => {
    if (model && readProgress() !== progress) requestDraw();
}, { passive: true });
window.addEventListener('resize', resize, { passive: true });
reducedMotion.addEventListener('change', () => {
    if (reducedMotion.matches) usePhoto();
    else enableModel();
});
canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    usePhoto();
});

enableModel();
