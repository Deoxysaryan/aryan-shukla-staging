(() => {
    const strip = document.querySelector('.gp-home-clients');
    if (!strip) return;

    const group = strip.querySelector('.gp-home-client-list');
    const toggle = strip.querySelector('.gp-home-client-toggle');
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const duplicate = group.cloneNode(true);
    duplicate.setAttribute('aria-hidden', 'true');
    group.after(duplicate);

    function setMotion() {
        const enabled = !reducedMotion.matches;
        strip.classList.toggle('has-logo-motion', enabled);
        toggle.hidden = !enabled;
    }

    toggle.addEventListener('click', () => {
        const paused = strip.classList.toggle('logos-paused');
        toggle.textContent = paused ? 'Resume logos' : 'Pause logos';
    });
    reducedMotion.addEventListener('change', setMotion);

    if ('IntersectionObserver' in window) {
        new IntersectionObserver(([entry]) => {
            strip.classList.toggle('is-logo-visible', entry.isIntersecting);
        }).observe(strip.querySelector('.gp-home-client-window'));
    } else {
        strip.classList.add('is-logo-visible');
    }

    setMotion();
})();
