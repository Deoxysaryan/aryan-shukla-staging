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
const hero = story.querySelector('.gp-photo-hero');
const video = document.querySelector('#courtyardVideo');
const playButton = document.querySelector('#playCourtyard');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const connection = navigator.connection;
const compactScreen = matchMedia('(max-width: 800px)');
const hasVideo = Boolean(video.canPlayType('video/mp4; codecs="avc1.640028"'));

let frameRequest = 0;
let wanted = 0;
let manual = false;
let manualScroll = 0;
let failed = false;

function scrollEnabled() {
    return !reducedMotion.matches && !connection?.saveData;
}

function motionSource() {
    return compactScreen.matches ? video.dataset.srcSmall : video.dataset.src;
}

function usePhoto() {
    hero.classList.remove('is-video-visible');
}

function refreshPlaybackButton() {
    playButton.textContent = manual && !video.paused ? 'Pause motion' : 'Play motion';
}

function lockHero(enabled) {
    const wasLocked = story.classList.contains('is-motion-ready');
    if (wasLocked === enabled) return;
    const wasBelow = story.getBoundingClientRect().bottom <= 0;
    const before = story.offsetHeight;
    story.classList.toggle('is-motion-ready', enabled);
    if (wasBelow) {
        window.scrollTo({ top: scrollY + story.offsetHeight - before, behavior: 'instant' });
    }
}

function prepareVideo() {
    if (!hasVideo || failed) return;
    story.classList.add('can-play-motion');
    if (scrollEnabled()) {
        if (!video.hasAttribute('src')) {
            video.preload = 'auto';
            video.src = motionSource();
            video.load();
        } else if (video.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA) {
            lockHero(true);
            schedule();
        }
    } else {
        lockHero(false);
        if (!manual) {
            video.pause();
            usePhoto();
        }
    }
}

function scrollPosition() {
    const rect = story.getBoundingClientRect();
    const distance = Math.max(1, story.offsetHeight - hero.offsetHeight);
    return Math.max(0, Math.min(1, -rect.top / distance));
}

function updateFromScroll() {
    frameRequest = 0;
    if (!story.classList.contains('is-motion-ready') || !video.duration) return;
    if (manual) {
        if (Math.abs(scrollY - manualScroll) < 5) return;
        manual = false;
        video.pause();
    }
    const progress = scrollPosition();
    wanted = Math.min(Math.round(progress * (video.duration - .05) * 24) / 24, video.duration - .05);
    if (!progress) usePhoto();
    if (!video.seeking && Math.abs(video.currentTime - wanted) > .02) {
        video.currentTime = wanted;
    }
    if (!video.seeking && progress > 0 && video.currentTime > .035) {
        hero.classList.add('is-video-visible');
    }
}

function schedule() {
    if (!frameRequest) frameRequest = requestAnimationFrame(updateFromScroll);
}

video.addEventListener('loadeddata', () => {
    lockHero(scrollEnabled());
    schedule();
});
video.addEventListener('seeked', () => {
    if (manual || (video.currentTime > .035 && wanted > 0)) hero.classList.add('is-video-visible');
    if (!manual && Math.abs(video.currentTime - wanted) > .02) schedule();
});
video.addEventListener('playing', () => {
    if (manual) hero.classList.add('is-video-visible');
    refreshPlaybackButton();
});
video.addEventListener('pause', refreshPlaybackButton);
video.addEventListener('ended', refreshPlaybackButton);
video.addEventListener('error', () => {
    failed = true;
    manual = false;
    lockHero(false);
    usePhoto();
    story.classList.remove('can-play-motion');
});

playButton.addEventListener('click', async () => {
    if (manual && !video.paused) {
        video.pause();
        return;
    }
    manual = true;
    manualScroll = scrollY;
    if (!video.hasAttribute('src')) video.src = motionSource();
    if (video.ended || (video.duration && video.currentTime >= video.duration - .08)) video.currentTime = 0;
    try {
        await video.play();
        refreshPlaybackButton();
    } catch {
        manual = false;
        refreshPlaybackButton();
    }
});

addEventListener('scroll', schedule, { passive: true });
addEventListener('resize', schedule);
reducedMotion.addEventListener('change', prepareVideo);
connection?.addEventListener?.('change', prepareVideo);
prepareVideo();
