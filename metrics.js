(() => {
  const source = document.currentScript;
  const id = source.dataset.ga;
  const key = 'swa-analytics';
  const gpc = navigator.globalPrivacyControl;
  const settings = document.getElementById('analytics-choice');
  const live = location.origin === 'https://scalewitharyan.com' && /^G-[A-Z0-9]{10}$/.test(id);
  let choice;
  try { choice = localStorage.getItem(key); } catch {}
  function stop() {
    if (live) window['ga-disable-' + id] = true;
    for (const entry of document.cookie.split(';')) {
      const name = entry.split('=')[0].trim();
      if (/^_ga(?:_|$)/.test(name))
        for (const domain of ['', ';Domain=scalewitharyan.com'])
          document.cookie = name + '=;Max-Age=0;Path=/' + domain;
    }
  }
  if (gpc || choice !== 'yes') stop();
  if (settings || (!gpc && !['yes','no'].includes(choice))) {
    const panel = settings || document.createElement('aside');
    panel.setAttribute('aria-label','Analytics preferences');
    panel.style.cssText = 'background:white;color:#222;padding:14px;font-family:inherit;font-size:15px;line-height:1.45;border:1px solid #ccc;border-radius:8px;box-sizing:border-box';
    if (!settings) {
      panel.style.cssText += ';position:fixed;left:12px;bottom:12px;width:min(360px,calc(100% - 24px));max-height:50vh;overflow:auto;z-index:2147483647';
      document.body.append(panel);
    }
    panel.textContent = gpc ? 'Analytics off: Global Privacy Control is on.' :
      (settings ? 'Preference: ' + (choice === 'yes' ? 'allowed' : 'off') + '. ' : '') +
      (live ? 'Allow Google Analytics cookies to measure visits and interactions on this site? ' :
      'Analytics is off on staging. This choice applies only here, not on the live site. ');
    if (!settings) {
      const link = document.createElement('a');
      link.href = new URL('privacy.html', source.src);
      link.textContent = 'Privacy';
      link.style.cssText = 'color:#a33700;text-decoration:underline';
      panel.append(link);
    }
    panel.append(document.createElement('br'));
    if (!gpc) for (const value of ['no','yes']) {
      const button = document.createElement('button');
      button.textContent = value === 'yes' ? 'Allow' : choice === 'yes' ? 'Withdraw' : 'Decline';
      button.style.cssText = 'font-family:inherit;font-size:15px;font-weight:600;background:white;color:#942f00;border:1px solid;border-radius:5px;margin:8px 8px 0 0;padding:10px 15px;cursor:pointer';
      button.onclick = () => {
        if (value === 'no') stop();
        try { localStorage.setItem(key, value); }
        catch { panel.textContent = 'Cannot save your choice. Analytics is off.'; return; }
        location.reload();
      };
      panel.append(button);
    }
  }
  window.addEventListener('storage', e => {
    if (!e.key || e.key === key) { stop(); location.reload(); }
  });
  const path = location.pathname;
  if (!live || gpc || choice !== 'yes' || settings ||
      !' about.html ai-enablement.html audiences.html auralis.html contact.html destination-pick.html founders.html index.html institutions.html mamabefit.html rido-sports.html services.html students.html the-everyman.html work.html'.split(' ').includes(path.slice(1))) return;
  window.dataLayer = window.dataLayer || [];
  function tag() { window.dataLayer.push(arguments); }
  tag('js', new Date());
  tag('config', id, {
    allow_google_signals:false, allow_ad_personalization_signals:false,
    page_title:path, ignore_referrer:true,
    page_location: location.origin + location.pathname, page_referrer:''
  });
  const script = document.createElement('script');
  script.referrerPolicy = 'no-referrer';
  script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
  document.head.append(script);
  document.addEventListener('click', e => {
    if (e.target.closest('#pixel-launch')) tag('event','guide_click');
    const link = e.target.closest('a');
    if (!link || !e.isTrusted) return;
    if (link.hostname === 'wa.me') tag('event','whatsapp_click');
    if (link.protocol === 'mailto:') tag('event','email_click');
  }, true);
  document.addEventListener('submit', e => {
    if (e.target.matches('.enquiry-form') && e.submitter?.value === 'whatsapp')
      tag('event','draft_request',{channel:'whatsapp'});
  }, true);
  document.addEventListener('swa:email-enquiry-accepted', e => {
    if (id !== 'G-G5MG85MECB' || !e.target.matches('form.enquiry-form') ||
        window['ga-disable-' + id]) return;
    try {
      if (navigator.globalPrivacyControl || localStorage.getItem(key) !== 'yes') return;
    } catch { return; }
    tag('event','email_enquiry_submitted',{send_to:id,page_location:location.origin+path,page_referrer:''});
  });
  document.addEventListener('play', e => {
    if (e.target.matches('video')) tag('event','film_play');
  }, true);
})();
