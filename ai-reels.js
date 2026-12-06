const viewer = document.querySelector('.reel-viewer');
if (viewer && typeof viewer.showModal === 'function') {
  const fallback = viewer.querySelector('.viewer-direct');
  const title = viewer.querySelector('h2');
  for (const cover of document.querySelectorAll('a.reel-cover')) {
    cover.setAttribute('aria-haspopup', 'dialog');
    const label = cover.closest('article').querySelector('h3').textContent;
    cover.setAttribute('aria-label', 'Open Instagram player: ' + label);
    cover.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const id = new URL(cover.href).pathname.match(/\/reel\/([\w-]+)\//)?.[1];
      if (!id) return;
      event.preventDefault();
      title.textContent = label;
      fallback.href = cover.href;
      const frame = document.createElement('iframe');
      frame.title = label + ' on Instagram';
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.allow = 'fullscreen; encrypted-media';
      frame.allowFullscreen = true;
      frame.src = 'https://www.instagram.com/reel/' + id + '/embed/';
      viewer.append(frame);
      viewer.showModal();
    });
  }
  viewer.addEventListener('close', () => viewer.querySelector('iframe')?.remove());
}
