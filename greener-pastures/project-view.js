(() => {
  if (!window.HTMLDialogElement || document.querySelector('#gp-offsite-notice')) return;
  const viewer = document.createElement('dialog');
  viewer.className = 'gp-viewer';
  viewer.setAttribute('aria-label', 'Project photography');
  viewer.innerHTML = `<header><span></span><button type="button" aria-label="Close photograph" autofocus><svg aria-hidden="true" width="1em" height="1em" viewBox="0 0 24 24" style="display:inline-block;vertical-align:-.12em;flex:none" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 5l14 14M19 5 5 19"/></svg></button></header>
    <img alt=""><footer><button type="button" aria-label="Previous photograph"><svg aria-hidden="true" width="1em" height="1em" viewBox="0 0 24 24" style="display:inline-block;vertical-align:-.12em;flex:none" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12H3m8-8-8 8 8 8"/></svg></button>
    <p aria-live="polite"></p><button type="button" aria-label="Next photograph"><svg aria-hidden="true" width="1em" height="1em" viewBox="0 0 24 24" style="display:inline-block;vertical-align:-.12em;flex:none" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12h18m-8-8 8 8-8 8"/></svg></button></footer>`;
  document.body.append(viewer);
  const photo = viewer.querySelector('img');
  const [close, prev, next] = viewer.querySelectorAll('button');
  let list, index, start;
  function show(i) {
    index = (i + list.length) % list.length;
    const img = list[index];
    const caption = img.closest('figure')?.querySelector('strong')?.textContent || img.alt;
    photo.alt = img.alt;
    photo.src = img.currentSrc || img.src;
    if (img.dataset.photoMaster) {
      const big = new Image();
      big.onload = () => { if (viewer.open && list[index] === img) photo.src = big.src };
      big.src = img.dataset.photoMaster;
    }
    viewer.querySelector('p').textContent = caption;
    viewer.querySelector('header span').textContent = img.closest('[data-page]').querySelector('h1').innerText.replace(/\s+/g,' ').split(' /')[0] + '   ·   ' + (index+1) + ' / ' + list.length;
    prev.hidden = next.hidden = list.length < 2;
  }
  for (const group of document.querySelectorAll('.gp-case-photo-grid,.gp-original-water-gallery')) {
    const images = [...group.querySelectorAll('img')];
    images.forEach((img,i) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset.cmsIgnore = '';
      button.className = 'gp-enlarge';
      button.setAttribute('aria-label', 'Enlarge photograph. ' + img.alt);
      button.setAttribute('aria-haspopup','dialog');
      button.innerHTML = '<svg aria-hidden="true" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6"/></svg>';
      img.parentElement.classList.add('gp-photo-open');
      const cover = group.closest('[data-page]').querySelector('.gp-hero-archive');
      if (cover && i===0) {
        cover.append(button);
        button.classList.add('gp-cover-open');
        img.closest('figure').hidden=true;
        if(images.length===1) group.hidden=true;
        else group.classList.add('gp-solo');
      } else img.after(button);
      button.onclick = () => { list=images; show(i); viewer.showModal() };
    });
  }
  prev.onclick = () => show(index-1);
  next.onclick = () => show(index+1);
  close.onclick = () => viewer.close();
  viewer.onkeydown = e => {
    // Native modal dialogs can let Tab reach the browser toolbar at either end.
    // Keep Escape and browser shortcuts native, including focus return on close.
    if (e.key === 'Tab' && !e.altKey && !e.ctrlKey && !e.metaKey && !e.defaultPrevented) {
      const controls = [close, prev, next].filter(button => !button.hidden && !button.disabled);
      const current = controls.indexOf(document.activeElement);
      const step = e.shiftKey ? -1 : 1;
      const target = current < 0 ? (e.shiftKey ? controls.length - 1 : 0)
        : (current + step + controls.length) % controls.length;
      e.preventDefault();
      controls[target].focus({preventScroll:true});
      return;
    }
    if(e.key==='ArrowLeft') prev.click();
    if(e.key==='ArrowRight') next.click();
  };
  photo.ontouchstart = e => {start=e.touches.length===1?e.touches[0].clientX:null};
  photo.ontouchend = e => {
    if(start===null || e.touches.length) return;
    const delta=e.changedTouches[0].clientX-start;
    if(Math.abs(delta)>55) show(index-Math.sign(delta));
  };
  window.addEventListener('hashchange',()=>viewer.close());
  viewer.onclose=()=>photo.removeAttribute('src');
})();
