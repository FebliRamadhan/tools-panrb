/* ── Sidebar ──────────────────────────────────── */
function toggleCategory(btn) {
    const open = btn.classList.toggle("open");
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    const items = btn.nextElementSibling;
    items.classList.toggle("open", open);
}

function openSidebar() {
    document.getElementById("sidebar").classList.add("open");
    document.getElementById("overlay").classList.add("open");
}

function closeSidebar() {
    document.getElementById("sidebar").classList.remove("open");
    document.getElementById("overlay").classList.remove("open");
}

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

function addFiles(fileList) {
    const input = document.getElementById("file-input");
    const isMultiple = input && input.hasAttribute("multiple");

    if (isMultiple) {
        selectedFiles.push(...Array.from(fileList));
    } else {
        selectedFiles = [fileList[0]];
    }
    renderFileList();
}

function removeFile(idx) {
    selectedFiles.splice(idx, 1);
    renderFileList();
}

function renderFileList() {
    const list = document.getElementById("file-list");
    const prompt = document.getElementById("upload-prompt");
    if (!list) return;

    if (selectedFiles.length === 0) {
        list.innerHTML = "";
        if (prompt) prompt.style.display = "";
        return;
    }
    if (prompt) prompt.style.display = "none";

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
        remove.setAttribute("aria-label", `Remove ${f.name}`);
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
            showError("Please select a file first.");
            return;
        }
        if (textInput && !textInput.value.trim()) {
            showError("Please enter some text.");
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
                let msg = "Processing failed.";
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
            showError("Network error: " + err.message);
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
    announce("Error: " + msg);
}

function showFileResult(url, filename, isImage) {
    const area = document.getElementById("result-area");
    area.style.display = "block";
    document.getElementById("result-error").style.display = "none";
    document.getElementById("result-text")?.style.setProperty("display", "none");

    const success = document.getElementById("result-success");
    success.style.display = "flex";
    document.getElementById("result-message").textContent = "File ready!";

    const btn = document.getElementById("download-btn");
    btn.href = url;
    btn.download = filename;
    const icon = document.createElement("i");
    icon.className = "bi bi-download";
    icon.setAttribute("aria-hidden", "true");
    btn.replaceChildren(icon, " Download " + filename);
    announce("File ready: " + filename);

    const preview = document.getElementById("result-preview");
    if (isImage) {
        preview.style.display = "block";
        preview.innerHTML = `<img src="${url}" alt="Preview">`;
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
        announce("Result ready.");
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
        showToast("Nothing to copy yet.", "error");
        return false;
    }
    try {
        await navigator.clipboard.writeText(text);
    } catch (err) {
        showToast("Could not copy to clipboard.", "error");
        return false;
    }
    showToast("Copied to clipboard");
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
