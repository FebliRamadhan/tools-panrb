/* Verifikasi Esign: kirim satu PDF, tampilkan Hasil Verifikasi yang dirender server.
   Zona unggah dan daftar berkas memakai fungsi dari main.js (selectedFiles). */
(function () {
    const form = document.getElementById("esign-form");
    if (!form) return;

    const submitBtn = document.getElementById("submit-btn");
    const btnText = form.querySelector(".btn-text");
    const btnLoad = form.querySelector(".btn-loading");
    const errorBox = document.getElementById("esign-error");
    const errorMsg = document.getElementById("esign-error-message");
    const resultBox = document.getElementById("esign-result");
    const maxBytes = 20 * 1024 * 1024;

    function fail(msg) {
        resultBox.hidden = true;
        errorMsg.textContent = msg;
        errorBox.hidden = false;
        if (typeof announce === "function") announce("Tidak bisa diperiksa. " + msg);
    }

    form.addEventListener("submit", async e => {
        e.preventDefault();
        errorBox.hidden = true;

        if (selectedFiles.length === 0) return fail("Pilih satu berkas PDF terlebih dahulu.");
        const file = selectedFiles[0];
        if (file.size > maxBytes) return fail("Berkas terlalu besar. Ukuran maksimum 20 MB.");

        btnText.style.display = "none";
        btnLoad.style.display = "inline-flex";
        submitBtn.disabled = true;
        resultBox.hidden = true;

        const body = new FormData();
        body.append("files", file);

        try {
            const resp = await fetch(form.dataset.endpoint, { method: "POST", body });
            let json = null;
            try { json = await resp.json(); } catch (_) { /* jawaban bukan JSON */ }
            if (!resp.ok || !json || json.error) {
                return fail((json && json.error) || "Pemeriksaan gagal. Coba lagi.");
            }
            resultBox.innerHTML = json.html;
            resultBox.hidden = false;
            const title = document.getElementById("esign-summary-title");
            if (title) {
                title.focus({ preventScroll: true });
                resultBox.scrollIntoView({ block: "nearest" });
            }
        } catch (err) {
            fail("Gangguan jaringan: " + err.message);
        } finally {
            btnText.style.display = "";
            btnLoad.style.display = "none";
            submitBtn.disabled = false;
        }
    });
})();
