(() => {
    const key = 'greener-pastures-appearance';
    const system = window.matchMedia('(prefers-color-scheme: dark)');
    const root = document.documentElement;
    const normalize = value => ['light', 'dark'].includes(value) ? value : 'system';
    function read() {
        try { return normalize(localStorage.getItem(key)); }
        catch { return 'system'; }
    }
    let choice = read();
    function render() {
        const mode = choice === 'system' ? (system.matches ? 'dark' : 'light') : choice;
        root.dataset.appearance = mode;
        document.querySelector('meta[name="theme-color"]').content = mode === 'dark' ? '#34372c' : '#fefae0';
        document.querySelectorAll('[data-appearance-choice]').forEach(control => { control.value = choice; });
    }
    render();
    document.addEventListener('DOMContentLoaded', render);
    system.addEventListener('change', render);
    window.addEventListener('pageshow', render);
    window.addEventListener('storage', event => {
        if (event.key === key || event.key === null) { choice = read(); render(); }
    });
    document.addEventListener('change', event => {
        if (!event.target.matches('[data-appearance-choice]')) return;
        choice = normalize(event.target.value);
        try { localStorage.setItem(key, choice); } catch { /* Apply for this visit. */ }
        render();
    });
})();
