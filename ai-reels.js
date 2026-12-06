document.querySelectorAll('.ai-watch').forEach(panel => {
  panel.hidden = false;
  panel.addEventListener('toggle', () => {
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
