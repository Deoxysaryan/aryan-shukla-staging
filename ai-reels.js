document.querySelectorAll('.ai-watch').forEach(panel => {
  const card = panel.closest('article');
  const cover = card.querySelector('.reel-cover');
  const summary = panel.querySelector('summary');
  const title = card.querySelector('h3').textContent;
  cover.replaceWith(panel);
  summary.replaceChildren(...cover.childNodes);
  summary.classList.add('reel-cover');
  const close = document.createElement('span');
  close.className = 'close-reel';
  close.textContent = 'Close player';
  summary.append(close);
  panel.hidden = false;
  panel.addEventListener('toggle', () => {
    summary.setAttribute('aria-label', (panel.open ? 'Close player: ' : 'Load Instagram reel: ') + title);
    const player = panel.querySelector('iframe');
    if (!panel.open) { player?.remove(); return; }
    if (player) return;
    document.querySelectorAll('.ai-watch[open]').forEach(other => {
      if (other !== panel) other.open = false;
    });
    const frame = document.createElement('iframe');
    frame.title = panel.parentElement.querySelector('h3').textContent;
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.allow = 'fullscreen; encrypted-media';
    frame.src = 'https://www.instagram.com/reel/' + panel.dataset.reel + '/embed/';
    panel.append(frame);
  });
});
