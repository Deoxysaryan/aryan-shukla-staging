(() => {
  const key = 'scale-appearance';
  const system = matchMedia('(prefers-color-scheme: dark)');
  const root = document.documentElement;
  const choices = ['system', 'light', 'dark'];
  let selected = 'system';
  try { selected = localStorage.getItem(key) || selected; } catch {}
  function render() {
    if (!choices.includes(selected)) selected = 'system';
    const theme = selected === 'system' ? (system.matches ? 'dark' : 'light') : selected;
    root.dataset.theme = theme;
    root.style.colorScheme = theme;
    document.querySelector('meta[name=color-scheme]').content = theme;
    document.querySelector('meta[name=theme-color]').content = theme === 'dark' ? '#111111' : '#ffffff';
    document.querySelectorAll('.appearance select').forEach(el => el.value = selected);
  }
  render();
  system.addEventListener('change', render);
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) {
      selected = event.newValue || 'system';
      render();
    }
  });
  window.addEventListener('pageshow', render);
  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.site-links,.legal-links,body > nav').forEach(host => {
      const label = document.createElement('label');
      label.className = 'appearance';
      label.textContent = 'Appearance';
      const select = document.createElement('select');
      for (const value of choices) select.add(new Option(value[0].toUpperCase()+value.slice(1), value));
      select.value = selected;
      select.onchange = () => {
        selected = select.value;
        try { localStorage.setItem(key, selected); } catch {}
        render();
      };
      label.append(select);
      host.append(label);
    });
  });
})();
