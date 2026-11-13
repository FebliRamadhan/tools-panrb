/* ── Sidebar ──────────────────────────────────── */
function toggleCategory(btn) {
    const open = btn.classList.toggle("open");
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    const items = btn.nextElementSibling;
    items.classList.toggle("open", open);
}

function openSidebar() {
    const sidebar = document.getElementById("sidebar");
    sidebar.classList.add("open");
    document.getElementById("overlay").classList.add("open");
    document.body.classList.add("nav-open");
    sidebar.querySelector(".sidebar-close")?.focus();
}

function closeSidebar() {
    const sidebar = document.getElementById("sidebar");
    if (!sidebar || !sidebar.classList.contains("open")) return;
    sidebar.classList.remove("open");
    document.getElementById("overlay").classList.remove("open");
    document.body.classList.remove("nav-open");
    document.getElementById("menu-btn")?.focus();
}

document.addEventListener("keydown", e => {
    if (e.key === "Escape") closeSidebar();
});

// Highlight active nav item & auto-open its category
document.addEventListener("DOMContentLoaded", () => {
    const path = window.location.pathname;
    document.querySelectorAll(".nav-item").forEach(a => {
        if (a.getAttribute("href") === path) {
            a.classList.add("active");
            a.setAttribute("aria-current", "page");
            const items = a.closest(".nav-items");
            if (items) {
                items.classList.add("open");
                const btn = items.previousElementSibling;
                if (btn) {
                    btn.classList.add("open");
                    btn.setAttribute("aria-expanded", "true");
                }
            }
        }
    });

    initUploadZone();
    initToolForm();
    initDependentOptions();
});


/* ── Upload Zone ──────────────────────────────── */
let selectedFiles = [];

function initUploadZone() {
    const zone = document.getElementById("upload-zone");
    const input = document.getElementById("file-input");
    if (!zone || !input) return;

    zone.addEventListener("dragover", e => { e.preventDefault(); zone.classList.add("dragover"); });
    zone.addEventListener("dragleave", () => zone.classList.remove("dragover"));
    zone.addEventListener("drop", e => {
        e.preventDefault();
        zone.classList.remove("dragover");
        addFiles(e.dataTransfer.files);
    });

    input.addEventListener("change", () => {
        addFiles(input.files);
        input.value = "";
    });
}

// Cocokkan berkas dengan atribut accept (".pdf,.docx", "image/*", "image/png").
function matchesAccept(file, accept) {
    const rules = (accept || "").split(",").map(r => r.trim().toLowerCase()).filter(Boolean);
    if (rules.length === 0) return true;
    const name = file.name.toLowerCase();
    const type = (file.type || "").toLowerCase();
    return rules.some(rule => {
        if (rule.startsWith(".")) return name.endsWith(rule);
        if (rule.endsWith("/*")) return type.startsWith(rule.slice(0, -1));
        return type === rule;
    });
}

function addFiles(fileList) {
    const input = document.getElementById("file-input");
    const isMultiple = input && input.hasAttribute("multiple");
    const accept = input ? input.getAttribute("accept") : "";

    const incoming = Array.from(fileList);
    const accepted = incoming.filter(f => matchesAccept(f, accept));
    const rejected = incoming.length - accepted.length;
    if (rejected > 0) {
        showToast(
            rejected === 1 && incoming.length === 1
                ? "Jenis berkas ini tidak didukung Tool ini."
                : rejected + " berkas dilewati karena jenisnya tidak didukung.",
            "error"
        );
    }
    if (accepted.length === 0) return;

    if (isMultiple) {
        selectedFiles.push(...accepted);
    } else {
        selectedFiles = [accepted[0]];
    }
    renderFileList();
}

function removeFile(idx) {
    selectedFiles.splice(idx, 1);
    renderFileList();
}

function renderFileList() {
    const list = document.getElementById("file-list");
    const zone = document.getElementById("upload-zone");
    const title = document.getElementById("upload-title");
    const sub = document.getElementById("upload-sub");
    const input = document.getElementById("file-input");
    if (!list) return;

    // Zona tetap terlihat: saat ada berkas ia mengecil menjadi baris "tambah/ganti berkas".
    const hasFiles = selectedFiles.length > 0;
    if (zone) zone.classList.toggle("has-files", hasFiles);
    if (title) title.textContent = hasFiles ? (input?.dataset.labelAdd || "Ganti berkas") : title.dataset.default;
    if (sub) sub.hidden = hasFiles;

    if (!hasFiles) {
        list.replaceChildren();
        return;
    }

    // Built with DOM nodes (not innerHTML) so file names are never parsed as HTML.
    list.replaceChildren(...selectedFiles.map((f, i) => {
        const item = document.createElement("div");
        item.className = "file-item";

        const label = document.createElement("span");
        const icon = document.createElement("i");
        icon.className = "bi bi-file-earmark";
        icon.setAttribute("aria-hidden", "true");
        const size = document.createElement("small");
        size.textContent = `(${formatSize(f.size)})`;
        label.append(icon, ` ${f.name} `, size);

        const remove = document.createElement("button");
        remove.type = "button";
        remove.className = "remove-file";
        remove.setAttribute("aria-label", `Hapus ${f.name}`);
        remove.textContent = "\u00d7";
        remove.addEventListener("click", () => removeFile(i));

        item.append(label, remove);
        return item;
    }));
}

function formatSize(bytes) {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / 1048576).toFixed(1) + " MB";
}


/* ── Form Submission ──────────────────────────── */
function initToolForm() {
    const form = document.getElementById("tool-form");
    if (!form) return;

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const endpoint = form.dataset.endpoint;
        if (!endpoint) return;

        const btnText = document.querySelector(".btn-text");
        const btnLoad = document.querySelector(".btn-loading");
        const submitBtn = document.getElementById("submit-btn");
        const resultArea = document.getElementById("result-area");

        // Validate: either files or text input required
        const textInput = form.querySelector("textarea[name='text']");
        if (!textInput && selectedFiles.length === 0) {
            showError("Pilih berkas terlebih dahulu.");
            return;
        }
        if (textInput && !textInput.value.trim()) {
            showError("Isi teksnya terlebih dahulu.");
            return;
        }

        // Show loading
        if (btnText) btnText.style.display = "none";
        if (btnLoad) btnLoad.style.display = "inline-flex";
        submitBtn.disabled = true;
        resultArea.style.display = "none";

        const formData = new FormData(form);

        // Remove the empty file input and add our tracked files
        formData.delete("files");
        selectedFiles.forEach(f => formData.append("files", f));

        try {
            const resp = await fetch(endpoint, { method: "POST", body: formData });

            if (!resp.ok) {
                let msg = "Pemrosesan gagal.";
                try {
                    const json = await resp.json();
                    msg = json.error || msg;
                } catch (_) {}
                showError(msg);
                return;
            }

            const ct = resp.headers.get("Content-Type") || "";

            if (ct.includes("application/json")) {
                const json = await resp.json();
                if (json.error) {
                    showError(json.error);
                } else if (json.text !== undefined) {
                    showTextResult(json.text);
                } else if (json.data !== undefined) {
                    showTextResult(typeof json.data === "string" ? json.data : JSON.stringify(json.data, null, 2));
                }
            } else {
                // Binary file download
                const blob = await resp.blob();
                const cd = resp.headers.get("Content-Disposition") || "";
                let filename = "download";
                const match = cd.match(/filename="?([^";\n]+)"?/);
                if (match) filename = match[1];

                const url = URL.createObjectURL(blob);

                // If image, show preview
                if (ct.startsWith("image/")) {
                    showFileResult(url, filename, true);
                } else {
                    showFileResult(url, filename, false);
                }
            }
        } catch (err) {
            showError("Gangguan jaringan: " + err.message);
        } finally {
            if (btnText) btnText.style.display = "";
            if (btnLoad) btnLoad.style.display = "none";
            submitBtn.disabled = false;
        }
    });
}

function showError(msg) {
    const area = document.getElementById("result-area");
    area.style.display = "block";
    document.getElementById("result-success").style.display = "none";
    document.getElementById("result-text")?.style.setProperty("display", "none");
    const errEl = document.getElementById("result-error");
    errEl.style.display = "flex";
    document.getElementById("error-message").textContent = msg;
    announce("Gagal: " + msg);
}

function showFileResult(url, filename, isImage) {
    const area = document.getElementById("result-area");
    area.style.display = "block";
    document.getElementById("result-error").style.display = "none";
    document.getElementById("result-text")?.style.setProperty("display", "none");

    const success = document.getElementById("result-success");
    success.style.display = "flex";
    document.getElementById("result-message").textContent = "Berkas siap!";

    const btn = document.getElementById("download-btn");
    btn.href = url;
    btn.download = filename;
    const icon = document.createElement("i");
    icon.className = "bi bi-download";
    icon.setAttribute("aria-hidden", "true");
    btn.replaceChildren(icon, " Unduh " + filename);
    announce("Berkas siap: " + filename);

    const preview = document.getElementById("result-preview");
    if (isImage) {
        preview.style.display = "block";
        preview.innerHTML = `<img src="${url}" alt="Pratinjau hasil">`;
    } else {
        preview.style.display = "none";
    }
}

function showTextResult(text) {
    const area = document.getElementById("result-area");
    area.style.display = "block";
    document.getElementById("result-error").style.display = "none";
    document.getElementById("result-success").style.display = "none";

    const textBox = document.getElementById("result-text");
    if (textBox) {
        textBox.style.display = "block";
        document.getElementById("result-text-content").textContent = text;
        announce("Hasil siap.");
    }
}

function copyResult() {
    const text = document.getElementById("result-text-content")?.textContent;
    if (text) copyWithFeedback(text);
}


/* ── Feedback: screen-reader status, toast, copy ─ */
function announce(msg) {
    const el = document.getElementById("sr-status");
    if (!el) return;
    // Clear first so repeating the same message is announced again.
    el.textContent = "";
    setTimeout(() => { el.textContent = msg; }, 50);
}

let toastTimer = null;
function showToast(msg, type) {
    announce(msg);
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.toggle("error", type === "error");
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2000);
}

// Remember which button the user last activated, so copyWithFeedback(text)
// can mark it as copied without every call site passing the button.
let lastActivatedBtn = null;
document.addEventListener("click", e => {
    lastActivatedBtn = e.target.closest ? e.target.closest("button") : null;
}, true);

async function copyWithFeedback(text, btn) {
    btn = btn || lastActivatedBtn;
    if (text === undefined || text === null || text === "") {
        showToast("Belum ada yang bisa disalin.", "error");
        return false;
    }
    try {
        await navigator.clipboard.writeText(text);
    } catch (err) {
        showToast("Tidak bisa menyalin ke papan klip.", "error");
        return false;
    }
    showToast("Tersalin ke papan klip");
    if (btn) {
        const icon = btn.querySelector("i.bi-clipboard, i.bi-check-lg");
        btn.classList.add("is-copied");
        if (icon) icon.className = "bi bi-check-lg";
        clearTimeout(btn._copiedTimer);
        btn._copiedTimer = setTimeout(() => {
            btn.classList.remove("is-copied");
            if (icon) icon.className = "bi bi-clipboard";
        }, 1500);
    }
    return true;
}


/* ── Dependent Options ────────────────────────── */
function initDependentOptions() {
    document.querySelectorAll("[data-depends-on]").forEach(el => {
        const parentName = el.dataset.dependsOn;
        const requiredVal = el.dataset.dependsValue;
        const parentInput = document.querySelector(`[name="${parentName}"]`);
        if (!parentInput) return;

        const check = () => {
            // Support comma-separated values
            const vals = requiredVal.split(",");
            el.style.display = vals.includes(parentInput.value) ? "" : "none";
        };
        parentInput.addEventListener("change", check);
        check();
    });
}
