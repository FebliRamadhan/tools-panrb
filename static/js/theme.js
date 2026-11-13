/* Pilihan tema terang/gelap. Pilihan disimpan per browser; tanpa pilihan, tema mengikuti perangkat.
   Atribut data-theme dipasang lebih awal oleh skrip kecil di <head> supaya tidak berkedip. */
(function () {
    const root = document.documentElement;
    const media = window.matchMedia("(prefers-color-scheme: dark)");

    function current() {
        const chosen = root.dataset.theme;
        if (chosen === "light" || chosen === "dark") return chosen;
        return media.matches ? "dark" : "light";
    }

    function sync() {
        const dark = current() === "dark";
        document.querySelectorAll("[data-theme-toggle]").forEach(btn => {
            const label = dark ? "Ganti ke tema terang" : "Ganti ke tema gelap";
            btn.setAttribute("aria-label", label);
            btn.title = label;
            const icon = btn.querySelector("i");
            if (icon) icon.className = "bi " + (dark ? "bi-sun-fill" : "bi-moon-stars-fill");
            btn.hidden = false;
        });
    }

    document.addEventListener("click", e => {
        const btn = e.target.closest && e.target.closest("[data-theme-toggle]");
        if (!btn) return;
        const next = current() === "dark" ? "light" : "dark";
        root.dataset.theme = next;
        try { localStorage.setItem("tp-theme", next); } catch (_) { /* penyimpanan diblokir: pilihan berlaku sampai halaman ditutup */ }
        sync();
    });

    if (media.addEventListener) media.addEventListener("change", sync);
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", sync);
    else sync();
})();
