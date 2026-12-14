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

const story = document.querySelector('#courtyardStory');
const hero = story.querySelector('.gp-walk-hero');
const intro = story.querySelector('.gp-walk-intro');
const slides = [...story.querySelectorAll('.gp-walk-slide')];
const steps = [...story.querySelectorAll('[data-walk-step]')];
const sceneTitle = document.querySelector('#courtyardSceneTitle');
const sceneDetail = document.querySelector('#courtyardSceneDetail');
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');

if (new URLSearchParams(location.search).get('quality') === '4k') {
    for (const image of story.querySelectorAll('img[data-photo-master]')) {
        image.removeAttribute('srcset');
        image.removeAttribute('sizes');
        image.src = image.dataset.photoMaster;
    }
}

const scenes = slides.map((slide) => {
    const caption = slide.querySelector('figcaption');
    const name = caption.querySelector('strong').textContent;
    return { name, detail: caption.textContent.trim().slice(name.length).trim() };
});

// The short overlaps join separate photographs. Each shot keeps its own perspective.
const cuts = [[.205, .259], [.558, .628]];
const stops = [0, .4, .87];
const cameraMoves = [
    { start: 0, end: .26, panFrom: 1.0, panTo: -.7, zoomFrom: 1.033, zoomTo: 1.108 },
    { start: .205, end: .63, panFrom: -1.4, panTo: 1.7, zoomFrom: 1.037, zoomTo: 1.087 },
    { start: .558, end: 1, panFrom: 1.6, panTo: -2.0, zoomFrom: 1.055, zoomTo: 1.111 },
];

let scheduled = 0;
let activeScene = -1;

function clamp(value) {
    return Math.min(1, Math.max(0, value));
}

function positionAt(progress, start, end) {
    return clamp((progress - start) / (end - start));
}

function dissolve(progress, [start, end]) {
    const amount = positionAt(progress, start, end);
    return amount * amount * (3 - 2 * amount);
}

function scrollDistance() {
    return Math.max(1, story.offsetHeight - hero.offsetHeight);
}

function displayScene(index) {
    if (index === activeScene) return;
    activeScene = index;
    hero.dataset.scene = String(index);
    sceneTitle.textContent = scenes[index].name;
    sceneDetail.textContent = scenes[index].detail;

    for (const [slideIndex, slide] of slides.entries()) {
        const current = slideIndex === index;
        slide.classList.toggle('is-active', current);
        slide.setAttribute('aria-hidden', String(!current));
        if (current) steps[slideIndex].setAttribute('aria-current', 'step');
        else steps[slideIndex].removeAttribute('aria-current');
    }

    // Keep keyboard focus on a visible control when the introductory actions fade.
    if (index !== 0 && intro.contains(document.activeElement)) {
        steps[index].focus({ preventScroll: true });
    }
    intro.inert = index !== 0;
}

function renderScroll() {
    scheduled = 0;
    if (!story.classList.contains('is-walking')) return;

    const progress = clamp(-story.getBoundingClientRect().top / scrollDistance());
    const firstCut = dissolve(progress, cuts[0]);
    const secondCut = dissolve(progress, cuts[1]);

    // The incoming image sits above the outgoing image, so their overlap stays bright.
    const visibility = [firstCut < 1 ? 1 : 0, secondCut < 1 ? firstCut : 0, secondCut];
    for (const [index, slide] of slides.entries()) {
        const move = cameraMoves[index];
        const local = positionAt(progress, move.start, move.end);
        const pan = move.panFrom + (move.panTo - move.panFrom) * local;
        const zoom = move.zoomFrom + (move.zoomTo - move.zoomFrom) * local;
        slide.style.setProperty('--walk-opacity', visibility[index].toFixed(3));
        slide.style.setProperty('--walk-pan', pan.toFixed(2) + '%');
        slide.style.setProperty('--walk-zoom', zoom.toFixed(3));
    }
    displayScene(secondCut >= .5 ? 2 : firstCut >= .5 ? 1 : 0);
}

function scheduleScroll() {
    if (!scheduled) scheduled = requestAnimationFrame(renderScroll);
}

function syncMotion() {
    const shouldAnimate = !reduceMotion.matches;
    const wasBelow = story.getBoundingClientRect().bottom <= 0;
    const priorHeight = story.offsetHeight;
    story.classList.toggle('is-walking', shouldAnimate);
    if (shouldAnimate) {
        renderScroll();
    } else {
        intro.inert = false;
        activeScene = -1;
        for (const slide of slides) slide.removeAttribute('aria-hidden');
    }
    if (wasBelow) {
        window.scrollTo({ top: scrollY + story.offsetHeight - priorHeight, behavior: 'instant' });
    }
}

for (const [index, step] of steps.entries()) {
    step.addEventListener('click', () => {
        if (!story.classList.contains('is-walking')) return;
        const top = scrollY + story.getBoundingClientRect().top;
        window.scrollTo({ top: top + stops[index] * scrollDistance(), behavior: 'smooth' });
    });
}

addEventListener('scroll', scheduleScroll, { passive: true });
addEventListener('resize', scheduleScroll);
const resizeHero = new ResizeObserver(scheduleScroll);
resizeHero.observe(hero);
reduceMotion.addEventListener('change', syncMotion);
syncMotion();
