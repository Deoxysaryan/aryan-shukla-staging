(() => {
  if (location.hostname !== 'scalewitharyan.com') return;
  const id = document.currentScript.dataset.ga;
  const key = 'swa-analytics';
  const choice = document.querySelector('#analytics-choice');
  let enabled;
  try { enabled = localStorage.getItem(key) === 'yes'; }
  catch { return; }
  if (choice) {
    choice.hidden = false;
    const input = choice.querySelector('input');
    input.checked = enabled;
    input.onchange = () => {
      localStorage.setItem(key, input.checked ? 'yes' : 'no');
      location.reload();
    };
  }
  if (!enabled || choice || navigator.globalPrivacyControl) return;
  window.dataLayer = window.dataLayer || [];
  function tag() { window.dataLayer.push(arguments); }
  tag('js', new Date());
  tag('config', id, {
    allow_google_signals:false, allow_ad_personalization_signals:false,
    page_location: location.origin + location.pathname, page_referrer:''
  });
  const script = document.createElement('script');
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
    if (e.target.matches('.enquiry-form')) tag('event','draft_request',
      {channel:e.submitter?.value === 'email' ? 'email' : 'whatsapp'});
  }, true);
  document.addEventListener('play', e => {
    if (e.target.matches('video')) tag('event','film_play');
  }, true);
})();
