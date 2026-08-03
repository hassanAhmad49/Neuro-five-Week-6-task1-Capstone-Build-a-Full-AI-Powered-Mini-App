/* =========================================================
   AI Career Assistant — Global + page-specific JavaScript
   ========================================================= */

(function () {
  "use strict";

  // ---------- CSRF helper ----------
  function getCSRFToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute("content") : "";
  }
  window.getCSRFToken = getCSRFToken;

  // ---------- Toast notifications ----------
  function showToast(message, type) {
    type = type || "info";
    const container = document.getElementById("toastContainer");
    if (!container) return;
    const iconMap = { success: "bi-check-circle-fill", danger: "bi-exclamation-triangle-fill", info: "bi-info-circle-fill", warning: "bi-exclamation-circle-fill" };
    const el = document.createElement("div");
    el.className = `toast align-items-center text-bg-${type === "danger" ? "danger" : type} border-0`;
    el.setAttribute("role", "alert");
    el.innerHTML = `
      <div class="d-flex">
        <div class="toast-body"><i class="bi ${iconMap[type] || iconMap.info} me-2"></i>${message}</div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
      </div>`;
    container.appendChild(el);
    const toast = new bootstrap.Toast(el, { delay: 5000 });
    toast.show();
    el.addEventListener("hidden.bs.toast", () => el.remove());
  }
  window.showToast = showToast;

  // ---------- Theme toggle ----------
  function initTheme() {
    const root = document.documentElement;
    const btn = document.getElementById("themeToggle");
    const icon = document.getElementById("themeIcon");
    const saved = localStorage.getItem("aica-theme") || "dark";
    root.setAttribute("data-bs-theme", saved);
    updateIcon(saved);

    function updateIcon(theme) {
      if (!icon) return;
      icon.className = theme === "dark" ? "bi bi-sun-fill" : "bi bi-moon-stars-fill";
    }

    if (btn) {
      btn.addEventListener("click", () => {
        const current = root.getAttribute("data-bs-theme");
        const next = current === "dark" ? "light" : "dark";
        root.setAttribute("data-bs-theme", next);
        localStorage.setItem("aica-theme", next);
        updateIcon(next);
      });
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initDropzone();
    initCharCounter();
    initSampleChips();
    initAnalyzerForm();
    initClearForm();
    initHistoryFilters();
    initCopyShare();
  });

  // ---------- Drag & drop upload ----------
  function initDropzone() {
    const dropzone = document.getElementById("dropzone");
    const fileInput = document.getElementById("resumeInput");
    const fileInfo = document.getElementById("fileInfo");
    if (!dropzone || !fileInput) return;

    function humanFileSize(bytes) {
      if (bytes < 1024) return bytes + " B";
      const units = ["KB", "MB", "GB"];
      let u = -1;
      do { bytes /= 1024; u++; } while (bytes >= 1024 && u < units.length - 1);
      return bytes.toFixed(1) + " " + units[u];
    }

    function displayFile(file) {
      if (!file) return;
      if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
        showToast("Only PDF files are accepted.", "danger");
        fileInput.value = "";
        fileInfo.innerHTML = "";
        return;
      }
      fileInfo.innerHTML = `
        <span class="file-chip">
          <i class="bi bi-file-earmark-pdf-fill text-danger fs-5"></i>
          <span>${file.name}</span>
          <span class="text-muted-soft">(${humanFileSize(file.size)})</span>
          <i class="bi bi-x-circle ms-1" id="removeFileBtn" role="button" title="Remove file"></i>
        </span>`;
      document.getElementById("removeFileBtn").addEventListener("click", (e) => {
        e.stopPropagation();
        fileInput.value = "";
        fileInfo.innerHTML = "";
      });
    }

    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("dragover", (e) => { e.preventDefault(); dropzone.classList.add("dragover"); });
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
      if (e.dataTransfer.files.length) {
        fileInput.files = e.dataTransfer.files;
        displayFile(e.dataTransfer.files[0]);
      }
    });
    fileInput.addEventListener("change", () => displayFile(fileInput.files[0]));
  }

  // ---------- Character counter ----------
  function initCharCounter() {
    const textarea = document.getElementById("jobDescription");
    const counter = document.getElementById("charCounter");
    if (!textarea || !counter) return;
    const max = parseInt(textarea.getAttribute("maxlength") || "6000", 10);

    function update() {
      const len = textarea.value.length;
      counter.textContent = `${len} / ${max} characters`;
      counter.classList.toggle("warn", len > max * 0.85 && len <= max * 0.97);
      counter.classList.toggle("danger", len > max * 0.97);
    }
    textarea.addEventListener("input", update);
    update();
  }

  // ---------- Sample job description chips ----------
  function initSampleChips() {
    const chips = document.querySelectorAll(".sample-chip");
    const textarea = document.getElementById("jobDescription");
    const titleInput = document.getElementById("targetJobTitle");
    if (!chips.length || !textarea) return;
    chips.forEach((chip) => {
      chip.addEventListener("click", () => {
        textarea.value = chip.getAttribute("data-jd");
        if (titleInput && chip.getAttribute("data-title")) {
          titleInput.value = chip.getAttribute("data-title");
        }
        textarea.dispatchEvent(new Event("input"));
        showToast("Sample job description inserted.", "info");
      });
    });
  }

  // ---------- Clear form ----------
  function initClearForm() {
    const clearBtn = document.getElementById("clearFormBtn");
    const form = document.getElementById("analyzerForm");
    if (!clearBtn || !form) return;
    clearBtn.addEventListener("click", () => {
      form.reset();
      const fileInfo = document.getElementById("fileInfo");
      if (fileInfo) fileInfo.innerHTML = "";
      const counter = document.getElementById("charCounter");
      if (counter) counter.textContent = "0 / 6000 characters";
      showToast("Form cleared.", "info");
    });
  }

  // ---------- Analyzer form submission with animated processing ----------
  const PROCESS_STEPS = [
    { id: "step-upload", label: "Resume Uploaded", icon: "bi-cloud-check" },
    { id: "step-extract", label: "Extracting Resume Text", icon: "bi-file-earmark-text" },
    { id: "step-jobreq", label: "Analyzing Job Requirements", icon: "bi-briefcase" },
    { id: "step-compare", label: "Comparing Skills", icon: "bi-shuffle" },
    { id: "step-generate", label: "Generating Structured AI Output", icon: "bi-stars" },
    { id: "step-validate", label: "Validating JSON", icon: "bi-shield-check" },
    { id: "step-prepare", label: "Preparing Results", icon: "bi-clipboard2-data" },
  ];

  function initAnalyzerForm() {
    const form = document.getElementById("analyzerForm");
    if (!form) return;

    form.addEventListener("submit", async (e) => {
      e.preventDefault();

      const fileInput = document.getElementById("resumeInput");
      const titleInput = document.getElementById("targetJobTitle");
      const jdInput = document.getElementById("jobDescription");
      const submitBtn = document.getElementById("analyzeBtn");

      if (!fileInput.files.length) {
        showToast("Please upload a PDF resume before analyzing.", "danger");
        return;
      }
      if (!titleInput.value.trim()) {
        showToast("Please enter a target job title.", "danger");
        return;
      }
      if (jdInput.value.trim().length < 30) {
        showToast("Please paste a fuller job description (at least 30 characters).", "danger");
        return;
      }

      const overlay = document.getElementById("processingOverlay");
      overlay.classList.remove("d-none");
      submitBtn.disabled = true;
      runStepAnimation();

      const formData = new FormData();
      formData.append("resume", fileInput.files[0]);
      formData.append("target_job_title", titleInput.value.trim());
      formData.append("job_description", jdInput.value.trim());

      try {
        const response = await fetch("/analyze", {
          method: "POST",
          headers: { "X-CSRFToken": getCSRFToken() },
          body: formData,
        });
        const data = await response.json();

        if (data.success) {
          markAllStepsDone();
          if (data.used_demo_mode) {
            showToast("No AI API key configured — showing a labeled DEMO result.", "warning");
          }
          setTimeout(() => { window.location.href = data.redirect_url; }, 700);
        } else {
          overlay.classList.add("d-none");
          submitBtn.disabled = false;
          showToast(data.error || "Something went wrong during analysis.", "danger");
          showErrorState(data.stage, data.error);
        }
      } catch (err) {
        overlay.classList.add("d-none");
        submitBtn.disabled = false;
        showToast("Network error: could not reach the server.", "danger");
      }
    });
  }

  let stepTimer = null;

  function runStepAnimation() {
    const container = document.getElementById("processSteps");
    if (!container) return;
    container.innerHTML = PROCESS_STEPS.map((s, i) => `
      <div class="process-step" id="${s.id}">
        <div class="step-icon"><i class="bi ${s.icon}"></i></div>
        <div>
          <div class="fw-semibold">${s.label}</div>
          <small class="text-muted-soft step-status">Waiting...</small>
        </div>
      </div>`).join("");

    let idx = 0;
    const els = PROCESS_STEPS.map((s) => document.getElementById(s.id));

    function activate(i) {
      if (i > 0) {
        els[i - 1].classList.remove("active");
        els[i - 1].classList.add("done");
        els[i - 1].querySelector(".step-status").textContent = "Complete";
        els[i - 1].querySelector(".step-icon i").className = "bi bi-check-lg";
      }
      if (i < els.length) {
        els[i].classList.add("active");
        els[i].querySelector(".step-status").textContent = "In progress...";
      }
    }

    activate(0);
    stepTimer = setInterval(() => {
      idx++;
      if (idx >= els.length) {
        clearInterval(stepTimer);
        return;
      }
      activate(idx);
    }, 900);
  }

  function markAllStepsDone() {
    if (stepTimer) clearInterval(stepTimer);
    document.querySelectorAll(".process-step").forEach((el) => {
      el.classList.remove("active");
      el.classList.add("done");
      el.querySelector(".step-status").textContent = "Complete";
      el.querySelector(".step-icon i").className = "bi bi-check-lg";
    });
  }

  function showErrorState(stage, error) {
    if (stepTimer) clearInterval(stepTimer);
    const container = document.getElementById("processSteps");
    if (!container) return;
    const errBox = document.createElement("div");
    errBox.className = "alert alert-danger mt-3";
    errBox.innerHTML = `<i class="bi bi-exclamation-triangle-fill me-2"></i><strong>Failed at stage: ${stage || "unknown"}</strong><br>${error || "Unknown error"}`;
    container.appendChild(errBox);
  }

  // ---------- History filters (auto-submit) ----------
  function initHistoryFilters() {
    const filterSelect = document.getElementById("jobTitleFilter");
    if (filterSelect) {
      filterSelect.addEventListener("change", () => filterSelect.form.submit());
    }
  }

  // ---------- Copy / Share analysis (report page) ----------
  function initCopyShare() {
    const copyBtn = document.getElementById("copyAnalysisBtn");
    const shareBtn = document.getElementById("shareAnalysisBtn");

    if (copyBtn) {
      copyBtn.addEventListener("click", async () => {
        const text = document.getElementById("reportContent")?.innerText || "";
        try {
          await navigator.clipboard.writeText(text);
          showToast("Analysis copied to clipboard.", "success");
        } catch (e) {
          showToast("Could not copy to clipboard.", "danger");
        }
      });
    }

    if (shareBtn) {
      shareBtn.addEventListener("click", async () => {
        const url = window.location.href;
        if (navigator.share) {
          try {
            await navigator.share({ title: "My Resume Analysis", url });
          } catch (e) { /* user cancelled */ }
        } else {
          try {
            await navigator.clipboard.writeText(url);
            showToast("Link copied to clipboard.", "success");
          } catch (e) {
            showToast("Could not copy link.", "danger");
          }
        }
      });
    }
  }
})();
