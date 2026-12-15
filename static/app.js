/**
 * ContinuousMark Studio — Advanced Frontend Application Controller
 * Handles real-time live preview, deep color/typography customization,
 * height calculation, PDF export, drag-and-drop, and batch conversion.
 */

document.addEventListener("DOMContentLoaded", () => {
  // Main Elements
  const markdownInput = document.getElementById("markdown-input");
  const previewFrame = document.getElementById("preview-frame");
  const previewStage = document.getElementById("preview-stage");
  const previewWidthLabel = document.getElementById("preview-width-label");
  const themeSelect = document.getElementById("theme-select");
  const widthSelect = document.getElementById("width-select");
  
  const metricHeight = document.getElementById("metric-height");
  const metricWords = document.getElementById("metric-words");
  const sampleSelect = document.getElementById("sample-select");
  const fileInput = document.getElementById("file-input");
  const btnOpenFile = document.getElementById("btn-open-file");
  const btnClear = document.getElementById("btn-clear");
  const btnExportPdf = document.getElementById("btn-export-pdf");
  const btnBrowserPrint = document.getElementById("btn-browser-print");
  
  const dropZone = document.getElementById("drop-zone");
  const dropOverlay = document.getElementById("drop-overlay");
  const loadingOverlay = document.getElementById("loading-overlay");
  const loadingStatusTitle = document.getElementById("loading-status-title");
  const loadingStatusDesc = document.getElementById("loading-status-desc");

  // Customizer Drawer Elements
  const btnToggleCustomizer = document.getElementById("btn-toggle-customizer");
  const btnCloseCustomizer = document.getElementById("btn-close-customizer");
  const customizerDrawer = document.getElementById("customizer-drawer");
  const customizerBadge = document.getElementById("customizer-badge");
  const btnApplyCustomizer = document.getElementById("btn-apply-customizer");
  const btnResetCustomizer = document.getElementById("btn-reset-customizer");
  const btnResetAllColors = document.getElementById("btn-reset-all-colors");

  // Customizer Inputs
  const custFontFamily = document.getElementById("cust-font-family");
  const custFontSize = document.getElementById("cust-font-size");
  const valFontSize = document.getElementById("val-font-size");
  const custHeadingScale = document.getElementById("cust-heading-scale");
  const valHeadingScale = document.getElementById("val-heading-scale");
  const custLineHeight = document.getElementById("cust-line-height");
  const valLineHeight = document.getElementById("val-line-height");
  const custCodeFontSize = document.getElementById("cust-code-font-size");
  const valCodeFontSize = document.getElementById("val-code-font-size");

  const custWidth = document.getElementById("cust-width");
  const valWidth = document.getElementById("val-width");
  const custPadding = document.getElementById("cust-padding");
  const valPadding = document.getElementById("val-padding");
  const custBorderRadius = document.getElementById("cust-border-radius");
  const valBorderRadius = document.getElementById("val-border-radius");
  
  const toggleHeader = document.getElementById("toggle-header");
  const toggleFooter = document.getElementById("toggle-footer");
  const toggleLinenums = document.getElementById("toggle-linenums");
  const headerTextGroup = document.getElementById("header-text-group");
  const footerTextGroup = document.getElementById("footer-text-group");
  const custHeaderTitle = document.getElementById("cust-header-title");
  const custFooterText = document.getElementById("cust-footer-text");
  const custCustomCss = document.getElementById("cust-custom-css");

  // Batch Modal Elements
  const btnBatchModal = document.getElementById("btn-batch-modal");
  const batchModal = document.getElementById("batch-modal");
  const btnCloseBatch = document.getElementById("btn-close-batch");
  const btnCancelBatch = document.getElementById("btn-cancel-batch");
  const batchDropzone = document.getElementById("batch-dropzone");
  const batchFileInput = document.getElementById("batch-file-input");
  const batchFileList = document.getElementById("batch-file-list");
  const btnRunBatch = document.getElementById("btn-run-batch");

  // Pane Resizer
  const paneResizer = document.getElementById("pane-resizer");
  const editorPane = document.querySelector(".editor-pane");

  let renderTimeout = null;
  let batchFiles = [];
  let currentDocumentTitle = "Continuous Note";

  // Color Pickers Map
  const colorPickerIds = [
    "col-container-bg",
    "col-page-bg",
    "col-text-color",
    "col-heading-color",
    "col-accent-color",
    "col-link-color",
    "col-border-color",
    "col-code-bg",
    "col-table-th-bg",
    "col-table-zebra-bg"
  ];

  let customColorsState = {};

  // --- 1. Customizer Drawer Tabs & Open/Close ---

  btnToggleCustomizer.addEventListener("click", () => {
    const open = customizerDrawer.classList.toggle("active");
    btnToggleCustomizer.setAttribute("aria-expanded", String(open));
    if (open) setTimeout(() => btnCloseCustomizer.focus(), 50);
  });

  btnCloseCustomizer.addEventListener("click", () => {
    customizerDrawer.classList.remove("active");
    btnToggleCustomizer.setAttribute("aria-expanded", "false");
  });

  btnApplyCustomizer.addEventListener("click", () => {
    customizerDrawer.classList.remove("active");
    btnToggleCustomizer.setAttribute("aria-expanded", "false");
  });

  document.querySelectorAll(".custom-tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".custom-tab-btn").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));
      btn.classList.add("active");
      const targetTab = btn.getAttribute("data-tab");
      document.getElementById(targetTab).classList.add("active");
    });
  });

  // --- 2. Sliders & Live Value Readouts ---

  custFontSize.addEventListener("input", (e) => {
    valFontSize.textContent = `${e.target.value}px`;
    schedulePreviewUpdate(100);
  });

  custHeadingScale.addEventListener("input", (e) => {
    valHeadingScale.textContent = `${parseFloat(e.target.value).toFixed(2)}x`;
    schedulePreviewUpdate(100);
  });

  custLineHeight.addEventListener("input", (e) => {
    valLineHeight.textContent = parseFloat(e.target.value).toFixed(2);
    schedulePreviewUpdate(100);
  });

  custCodeFontSize.addEventListener("input", (e) => {
    valCodeFontSize.textContent = `${parseFloat(e.target.value).toFixed(2)}em`;
    schedulePreviewUpdate(100);
  });

  custWidth.addEventListener("input", (e) => {
    const w = parseInt(e.target.value, 10);
    valWidth.textContent = `${w}px`;
    widthSelect.value = w; // sync topbar select if matched
    schedulePreviewUpdate(100);
  });

  widthSelect.addEventListener("change", (e) => {
    const w = parseInt(e.target.value, 10);
    custWidth.value = w;
    valWidth.textContent = `${w}px`;
    schedulePreviewUpdate(50);
  });

  custPadding.addEventListener("input", (e) => {
    valPadding.textContent = `${e.target.value}px`;
    schedulePreviewUpdate(100);
  });

  custBorderRadius.addEventListener("input", (e) => {
    valBorderRadius.textContent = `${e.target.value}px`;
    schedulePreviewUpdate(100);
  });

  custFontFamily.addEventListener("change", () => schedulePreviewUpdate(50));
  custCustomCss.addEventListener("input", () => schedulePreviewUpdate(300));
  custHeaderTitle.addEventListener("input", () => schedulePreviewUpdate(200));
  custFooterText.addEventListener("input", () => schedulePreviewUpdate(200));

  toggleHeader.addEventListener("change", (e) => {
    headerTextGroup.style.display = e.target.checked ? "block" : "none";
    schedulePreviewUpdate(50);
  });

  toggleFooter.addEventListener("change", (e) => {
    footerTextGroup.style.display = e.target.checked ? "block" : "none";
    schedulePreviewUpdate(50);
  });

  toggleLinenums.addEventListener("change", () => schedulePreviewUpdate(50));

  // --- 3. Color Pickers Management ---

  colorPickerIds.forEach(id => {
    const input = document.getElementById(id);
    const key = id.replace("col-", "").replace(/-/g, "_");
    const hexSpan = document.getElementById(id.replace("col-", "txt-"));

    input.addEventListener("input", (e) => {
      customColorsState[key] = e.target.value;
      if (hexSpan) hexSpan.textContent = e.target.value.toUpperCase();
      checkCustomizerActive();
      schedulePreviewUpdate(100);
    });
  });

  // Clear single color override
  document.querySelectorAll(".btn-clear-color").forEach(btn => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-target");
      const key = targetId.replace("col-", "").replace(/-/g, "_");
      delete customColorsState[key];
      const hexSpan = document.getElementById(targetId.replace("col-", "txt-"));
      if (hexSpan) hexSpan.textContent = "Auto";
      checkCustomizerActive();
      schedulePreviewUpdate(50);
    });
  });

  btnResetAllColors.addEventListener("click", () => {
    customColorsState = {};
    colorPickerIds.forEach(id => {
      const hexSpan = document.getElementById(id.replace("col-", "txt-"));
      if (hexSpan) hexSpan.textContent = "Auto";
    });
    checkCustomizerActive();
    schedulePreviewUpdate(50);
  });

  btnResetCustomizer.addEventListener("click", () => {
    customColorsState = {};
    colorPickerIds.forEach(id => {
      const hexSpan = document.getElementById(id.replace("col-", "txt-"));
      if (hexSpan) hexSpan.textContent = "Auto";
    });
    custFontSize.value = 15;
    valFontSize.textContent = "15px";
    custHeadingScale.value = 1.0;
    valHeadingScale.textContent = "1.0x";
    custLineHeight.value = 1.68;
    valLineHeight.textContent = "1.68";
    custCodeFontSize.value = 0.88;
    valCodeFontSize.textContent = "0.88em";
    custWidth.value = 850;
    valWidth.textContent = "850px";
    widthSelect.value = 850;
    custPadding.value = 40;
    valPadding.textContent = "40px";
    custBorderRadius.value = 8;
    valBorderRadius.textContent = "8px";
    custFontFamily.value = "'Inter', -apple-system, sans-serif";
    custCustomCss.value = "";
    toggleHeader.checked = false;
    toggleFooter.checked = false;
    toggleLinenums.checked = false;
    headerTextGroup.style.display = "none";
    footerTextGroup.style.display = "none";
    checkCustomizerActive();
    schedulePreviewUpdate(50);
  });

  const checkCustomizerActive = () => {
    const hasCustomColors = Object.keys(customColorsState).length > 0;
    const isCustomFont = custFontSize.value !== "15" || custLineHeight.value !== "1.68" || custHeadingScale.value !== "1";
    const hasCustomCss = custCustomCss.value.trim().length > 0;
    if (hasCustomColors || isCustomFont || hasCustomCss) {
      customizerBadge.style.display = "inline-block";
    } else {
      customizerBadge.style.display = "none";
    }
  };

  // --- 4. Live Preview Synchronization ---

  const schedulePreviewUpdate = (delay = 200) => {
    clearTimeout(renderTimeout);
    renderTimeout = setTimeout(updatePreview, delay);
  };

  const updatePreview = async () => {
    const markdown = markdownInput.value;
    const theme = themeSelect.value;
    const width_px = parseInt(custWidth.value, 10);
    const padding_px = parseInt(custPadding.value, 10);
    const show_header = toggleHeader.checked;
    const show_footer = toggleFooter.checked;
    const show_line_numbers = toggleLinenums.checked;

    // Extract title from first H1 if available
    const firstH1Match = markdown.match(/^#\s+(.+)$/m);
    if (firstH1Match) {
      currentDocumentTitle = firstH1Match[1].trim();
    } else {
      currentDocumentTitle = "Continuous Note";
    }

    // Update word count
    const words = markdown.trim().length > 0 ? markdown.trim().split(/\s+/).length : 0;
    metricWords.textContent = `${words.toLocaleString()} words`;

    // Update width preview badge and scale the canvas to fit the pane
    previewStage.style.width = `${width_px}px`;
    fitPreviewToPane();

    try {
      const payload = {
        markdown,
        title: currentDocumentTitle,
        theme,
        width_px,
        padding_px,
        show_header,
        show_footer,
        show_line_numbers,
        custom_colors: customColorsState,
        base_font_size: `${custFontSize.value}px`,
        line_height: parseFloat(custLineHeight.value),
        heading_scale: parseFloat(custHeadingScale.value),
        code_font_size: `${custCodeFontSize.value}em`,
        border_radius: `${custBorderRadius.value}px`,
        font_family: custFontFamily.value,
        header_title: custHeaderTitle.value || currentDocumentTitle,
        footer_text: custFooterText.value || "Generated with ContinuousMark",
        custom_css: custCustomCss.value
      };

      const response = await fetch("/api/render-preview", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!response.ok) throw new Error("Preview generation failed");
      const data = await response.json();

      // Write rendered HTML into iframe
      const doc = previewFrame.contentWindow.document;
      doc.open();
      doc.write(data.html);
      doc.close();

      // Adjust iframe height dynamically after load
      setTimeout(() => {
        try {
          const docElement = doc.documentElement;
          const container = doc.getElementById("continuous-document");
          let measuredHeight = 400;
          if (container) {
            measuredHeight = Math.ceil(container.getBoundingClientRect().height);
          } else if (docElement) {
            measuredHeight = Math.max(docElement.scrollHeight, docElement.offsetHeight);
          }
          previewFrame.style.height = `${measuredHeight + 20}px`;
          metricHeight.textContent = `Height: ${measuredHeight.toLocaleString()} px`;
        } catch (e) {
          console.warn("Could not calculate iframe height", e);
        }
      }, 350);

    } catch (err) {
      console.error("Preview error:", err);
    }
  };

  markdownInput.addEventListener("input", () => schedulePreviewUpdate(200));
  themeSelect.addEventListener("change", () => schedulePreviewUpdate(50));

  // --- 5. Samples Loader ---

  sampleSelect.addEventListener("change", async (e) => {
    const sampleName = e.target.value;
    if (!sampleName) return;
    try {
      const res = await fetch(`/api/samples/${sampleName}`);
      if (res.ok) {
        const data = await res.json();
        await startNewDocument(data.content);
      }
    } catch (err) {
      alert("Failed to load sample: " + err);
    }
  });

  // --- 6. File Open & Drag-and-Drop ---

  btnOpenFile.addEventListener("click", () => openDocumentFromDisk());

  fileInput.addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    loadLocalFile(file);
  });

  // "New" keeps the current file on disk untouched and starts a fresh note.
  btnClear.addEventListener("click", () => startNewDocument(""));

  // Files picked via <input> or drag & drop have no disk path in the webview,
  // so they open as a new note (saved on first edit) instead of overwriting the open file.
  const loadLocalFile = (file) => {
    const reader = new FileReader();
    reader.onload = (event) => {
      startNewDocument(event.target.result);
    };
    reader.readAsText(file);
  };

  // Drag and drop onto editor
  let dragCounter = 0;
  window.addEventListener("dragenter", (e) => {
    e.preventDefault();
    dragCounter++;
    dropOverlay.classList.add("active");
  });

  window.addEventListener("dragleave", (e) => {
    e.preventDefault();
    dragCounter--;
    if (dragCounter <= 0) {
      dropOverlay.classList.remove("active");
    }
  });

  window.addEventListener("dragover", (e) => e.preventDefault());

  window.addEventListener("drop", (e) => {
    e.preventDefault();
    dragCounter = 0;
    dropOverlay.classList.remove("active");
    if (batchModal.classList.contains("active")) return;
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      loadLocalFile(e.dataTransfer.files[0]);
    }
  });

  // --- 7. Quick Formatting Buttons ---

  document.querySelectorAll(".tool-fmt-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const fmt = btn.getAttribute("data-fmt");
      insertFormat(fmt);
    });
  });

  const insertFormat = (type) => {
    const start = markdownInput.selectionStart;
    const end = markdownInput.selectionEnd;
    const selected = markdownInput.value.substring(start, end);
    let snippet = "";

    switch (type) {
      case "h2":
        snippet = `\n## ${selected || "Section Heading"}\n`;
        break;
      case "bold":
        snippet = `**${selected || "bold text"}**`;
        break;
      case "italic":
        snippet = `*${selected || "italic text"}*`;
        break;
      case "code":
        snippet = `\n\`\`\`python\n${selected || "# Insert code here\nprint('Zero-break PDF')\n"}\`\`\`\n`;
        break;
      case "table":
        snippet = `\n| Item | Description | Value |\n| :--- | :--- | :---: |\n| Alpha | Continuous note | 100% |\n| Beta | Zero page break | Verified |\n`;
        break;
      case "callout":
        snippet = `\n> [!NOTE]\n> ${selected || "Crucial note details here without any page breaks."}\n`;
        break;
      case "math":
        snippet = `\n$$ \\int_0^\\infty e^{-x^2} dx = \\frac{\\sqrt{\\pi}}{2} $$\n`;
        break;
      case "checklist":
        snippet = `\n- [ ] ${selected || "Task item 1"}\n- [x] Completed task\n`;
        break;
    }

    markdownInput.setRangeText(snippet, start, end, "end");
    markdownInput.focus();
    schedulePreviewUpdate(100);
  };

  // --- 8. Export Continuous PDF ---

  const extractDocumentTitle = (markdown) => {
    const firstH1Match = markdown.match(/^#\s+(.+)$/m);
    return firstH1Match ? firstH1Match[1].trim() : "Continuous Note";
  };

  const blobToBase64 = (blob) => new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onloadend = () => {
      const dataUrl = reader.result || "";
      const commaIdx = dataUrl.indexOf(",");
      resolve(commaIdx >= 0 ? dataUrl.slice(commaIdx + 1) : "");
    };
    reader.onerror = () => reject(reader.error || new Error("Failed to read exported file data"));
    reader.readAsDataURL(blob);
  });

  const saveExportedBlob = async (blob, filename, fileType) => {
    if (fileType !== "md" && window.pywebview && window.pywebview.api && typeof window.pywebview.api.save_file === "function") {
      const base64Data = await blobToBase64(blob);
      const result = await window.pywebview.api.save_file(base64Data, filename, fileType);
      if (result && result.error) {
        throw new Error(result.error);
      }
      return;
    }

    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => window.URL.revokeObjectURL(url), 60000);
  };

  btnExportPdf.addEventListener("click", async () => {
    const markdown = markdownInput.value;
    if (!markdown.trim()) {
      alert("Please enter some markdown content before exporting.");
      return;
    }

    currentDocumentTitle = extractDocumentTitle(markdown);
    await flushAutosave();

    loadingOverlay.classList.add("active");
    loadingStatusTitle.textContent = "Generating Continuous PDF...";
    loadingStatusDesc.textContent = "Measuring dynamic height with headless Chrome CDP...";

    try {
      const payload = {
        markdown,
        title: currentDocumentTitle,
        theme: themeSelect.value,
        width_px: parseInt(custWidth.value, 10),
        padding_px: parseInt(custPadding.value, 10),
        show_header: toggleHeader.checked,
        show_footer: toggleFooter.checked,
        show_line_numbers: toggleLinenums.checked,
        custom_colors: customColorsState,
        base_font_size: `${custFontSize.value}px`,
        line_height: parseFloat(custLineHeight.value),
        heading_scale: parseFloat(custHeadingScale.value),
        code_font_size: `${custCodeFontSize.value}em`,
        border_radius: `${custBorderRadius.value}px`,
        font_family: custFontFamily.value,
        header_title: custHeaderTitle.value || currentDocumentTitle,
        footer_text: custFooterText.value || "Generated with ContinuousMark",
        custom_css: custCustomCss.value
      };

      const response = await fetch("/api/export-pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || "PDF generation failed");
      }

      const blob = await response.blob();
      const cleanTitle = currentDocumentTitle
        .replace(/[^a-zA-Z0-9_\-]/g, "_")
        .replace(/^_+|_+$/g, "")
        .toLowerCase() || "continuous_note";

      await saveExportedBlob(blob, `${cleanTitle}_continuous.pdf`, "pdf");

    } catch (err) {
      alert("Export failed: " + err.message);
    } finally {
      loadingOverlay.classList.remove("active");
    }
  });

  // --- 9. Native Browser Print ---

  btnBrowserPrint.addEventListener("click", () => {
    try {
      const doc = previewFrame.contentWindow.document;
      const container = doc.getElementById("continuous-document");
      const width = parseInt(custWidth.value, 10);
      let height = container ? Math.ceil(container.getBoundingClientRect().height) : doc.documentElement.scrollHeight;
      height = height + 30; // buffer

      let styleTag = doc.getElementById("dynamic-print-style");
      if (!styleTag) {
        styleTag = doc.createElement("style");
        styleTag.id = "dynamic-print-style";
        doc.head.appendChild(styleTag);
      }
      styleTag.innerHTML = `
        @page {
          size: ${width}px ${height}px;
          margin: 0;
        }
        @media print {
          html, body {
            margin: 0 !important;
            padding: 0 !important;
            width: ${width}px !important;
          }
          #continuous-document {
            width: ${width}px !important;
          }
        }
      `;

      previewFrame.contentWindow.focus();
      previewFrame.contentWindow.print();
    } catch (err) {
      console.error("Browser print failed:", err);
      alert("Browser print error: " + err.message);
    }
  });

  // --- 10. Batch Export Modal ---

  btnBatchModal.addEventListener("click", () => {
    batchModal.classList.add("active");
    setTimeout(() => btnCloseBatch.focus(), 50);
  });

  const closeBatchModal = () => {
    batchModal.classList.remove("active");
    btnBatchModal.focus();
    batchFiles = [];
    renderBatchFileList();
  };

  btnCloseBatch.addEventListener("click", closeBatchModal);
  batchModal.addEventListener("click", (e) => { if (e.target === batchModal) closeBatchModal(); });

  // Escape closes the topmost panel
  window.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    if (batchModal.classList.contains("active")) {
      closeBatchModal();
    } else if (customizerDrawer.classList.contains("active")) {
      customizerDrawer.classList.remove("active");
      btnToggleCustomizer.setAttribute("aria-expanded", "false");
      btnToggleCustomizer.focus();
    }
  });
  btnCancelBatch.addEventListener("click", closeBatchModal);

  batchDropzone.addEventListener("click", () => batchFileInput.click());

  batchFileInput.addEventListener("change", (e) => {
    addBatchFiles(e.target.files);
  });

  batchDropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    batchDropzone.classList.add("dragover");
  });

  batchDropzone.addEventListener("dragleave", () => {
    batchDropzone.classList.remove("dragover");
  });

  batchDropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    e.stopPropagation(); // don't let the editor's window-level drop handler load the file too
    batchDropzone.classList.remove("dragover");
    if (e.dataTransfer.files) {
      addBatchFiles(e.dataTransfer.files);
    }
  });

  const addBatchFiles = (fileList) => {
    for (const f of fileList) {
      if (f.name.endsWith(".md") || f.name.endsWith(".markdown") || f.name.endsWith(".txt")) {
        batchFiles.push(f);
      }
    }
    renderBatchFileList();
  };

  const renderBatchFileList = () => {
    batchFileList.innerHTML = "";
    if (batchFiles.length === 0) {
      btnRunBatch.disabled = true;
      return;
    }
    btnRunBatch.disabled = false;
    btnRunBatch.textContent = `Convert ${batchFiles.length} Notes to Continuous PDFs (ZIP)`;

    batchFiles.forEach((f) => {
      const item = document.createElement("div");
      item.className = "batch-file-item";
      item.innerHTML = `
        <span class="file-name">${f.name}</span>
        <span class="file-size">${(f.size / 1024).toFixed(1)} KB</span>
      `;
      batchFileList.appendChild(item);
    });
  };

  btnRunBatch.addEventListener("click", async () => {
    if (batchFiles.length === 0) return;

    loadingOverlay.classList.add("active");
    loadingStatusTitle.textContent = "Processing Batch Export...";
    loadingStatusDesc.textContent = `Converting ${batchFiles.length} markdown notes to continuous PDFs...`;

    const formData = new FormData();
    batchFiles.forEach(f => formData.append("files", f));
    formData.append("theme", themeSelect.value);
    formData.append("width_px", custWidth.value);
    formData.append("padding_px", custPadding.value);
    formData.append("show_header", toggleHeader.checked);
    formData.append("show_footer", toggleFooter.checked);
    formData.append("show_line_numbers", toggleLinenums.checked);

    try {
      const res = await fetch("/api/batch-export", {
        method: "POST",
        body: formData
      });

      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.detail || "Batch conversion failed");
      }

      const blob = await res.blob();
      await saveExportedBlob(blob, "continuous_notes_bundle.zip", "zip");

      closeBatchModal();
    } catch (err) {
      alert("Batch export failed: " + err.message);
    } finally {
      loadingOverlay.classList.remove("active");
    }
  });

  // --- 11. Split Pane Resizer ---

  let isDragging = false;
  paneResizer.addEventListener("mousedown", () => {
    isDragging = true;
    paneResizer.classList.add("dragging");
    document.body.style.userSelect = "none";
    document.body.style.cursor = "col-resize";
  });

  window.addEventListener("mousemove", (e) => {
    if (!isDragging) return;
    const containerWidth = document.querySelector(".app-workspace").offsetWidth;
    const newEditorWidth = e.clientX;
    const minWidth = 280;
    if (newEditorWidth > minWidth && (containerWidth - newEditorWidth) > minWidth) {
      editorPane.style.flex = "none";
      editorPane.style.width = `${newEditorWidth}px`;
    }
  });

  window.addEventListener("mouseup", () => {
    if (isDragging) {
      isDragging = false;
      paneResizer.classList.remove("dragging");
      document.body.style.userSelect = "";
      document.body.style.cursor = "";
    }
  });

  // --- Preview fit-to-pane (scale down only, never up) ---
  const previewViewport = document.getElementById("preview-viewport");
  function fitPreviewToPane() {
    const canvasWidth = parseInt(previewStage.style.width, 10) || 850;
    const styles = getComputedStyle(previewViewport);
    const available = previewViewport.clientWidth
      - parseFloat(styles.paddingLeft) - parseFloat(styles.paddingRight);
    const scale = Math.max(0.3, Math.min(1, available / canvasWidth));
    previewStage.style.zoom = scale < 0.999 ? String(scale) : "";
    previewWidthLabel.textContent = scale < 0.999
      ? `${canvasWidth}px Canvas · ${Math.round(scale * 100)}%`
      : `${canvasWidth}px Canvas`;
  }
  if (window.ResizeObserver) {
    new ResizeObserver(() => fitPreviewToPane()).observe(previewViewport);
  } else {
    window.addEventListener("resize", fitPreviewToPane);
  }

  // --- Document Autosave (.md) ---
  // Desktop app: every edit is written to a real .md file (the file you opened, or a new
  // note in Documents\ContinuousMark). Browser mode: edits are kept in localStorage.

  const btnSaveAs = document.getElementById("btn-save-as");
  const saveStatus = document.getElementById("save-status");
  const saveStatusText = document.getElementById("save-status-text");
  const WEB_DRAFT_KEY = "continuousmark.draft";
  const AUTOSAVE_DELAY_MS = 500;

  let desktopApi = null;
  let currentDoc = null;      // { path, name, directory } once saved to disk
  let isDirty = false;
  let autosaveTimer = null;
  let savePromise = Promise.resolve();

  const setSaveStatus = (state, text, tooltip) => {
    saveStatus.dataset.state = state;
    saveStatusText.textContent = text;
    saveStatus.title = tooltip || text;
  };

  const describeDoc = () => {
    if (!desktopApi) return "Draft kept in this browser";
    if (!currentDoc || !currentDoc.path) return "New note (not saved yet)";
    return currentDoc.name;
  };

  const writeNow = async () => {
    if (!isDirty) return;
    const text = markdownInput.value;
    isDirty = false;
    if (!desktopApi) {
      try {
        localStorage.setItem(WEB_DRAFT_KEY, text);
        setSaveStatus("saved", "Draft saved", "Draft saved in this browser");
      } catch (e) {
        setSaveStatus("error", "Draft not saved", String(e));
      }
      return;
    }
    setSaveStatus("saving", "Saving…", currentDoc && currentDoc.path);
    try {
      const res = await desktopApi.save_document(text);
      if (!res || !res.ok) throw new Error((res && res.error) || "Unknown error");
      currentDoc = res.document;
      setSaveStatus("saved", `Saved · ${currentDoc.name}`, currentDoc.path);
    } catch (err) {
      isDirty = true;
      setSaveStatus("error", "Not saved — click to retry", String(err.message || err));
    }
  };

  const flushAutosave = () => {
    clearTimeout(autosaveTimer);
    autosaveTimer = null;
    savePromise = savePromise.then(writeNow, writeNow);
    return savePromise;
  };

  const scheduleAutosave = () => {
    isDirty = true;
    setSaveStatus("pending", "Unsaved changes", describeDoc());
    clearTimeout(autosaveTimer);
    autosaveTimer = setTimeout(flushAutosave, AUTOSAVE_DELAY_MS);
  };

  markdownInput.addEventListener("input", scheduleAutosave);
  window.addEventListener("blur", () => { if (isDirty) flushAutosave(); });
  document.addEventListener("visibilitychange", () => { if (isDirty) flushAutosave(); });
  window.addEventListener("beforeunload", () => {
    if (isDirty && !desktopApi) {
      try { localStorage.setItem(WEB_DRAFT_KEY, markdownInput.value); } catch (e) {}
    }
  });
  saveStatus.addEventListener("click", () => {
    if (saveStatus.dataset.state === "error") { isDirty = true; flushAutosave(); }
  });

  const showDocument = (doc, text) => {
    currentDoc = doc && doc.path ? doc : null;
    isDirty = false;
    if (typeof text === "string") markdownInput.value = text;
    currentDocumentTitle = extractDocumentTitle(markdownInput.value);
    setSaveStatus(currentDoc ? "saved" : "idle", currentDoc ? `Saved · ${currentDoc.name}` : describeDoc(),
      currentDoc ? currentDoc.path : "Start typing — the note is saved automatically");
    updatePreview();
  };

  // Starts a fresh, unsaved note. The previously open file keeps its last saved content.
  const startNewDocument = async (text) => {
    await flushAutosave();
    if (desktopApi) {
      try { await desktopApi.new_document(); } catch (e) { console.warn(e); }
    }
    showDocument(null, text);
    if (!desktopApi && text) {
      isDirty = true;
      flushAutosave();
    }
  };

  const openDocumentFromDisk = async () => {
    if (!desktopApi) {
      fileInput.click();
      return;
    }
    await flushAutosave();
    const res = await desktopApi.open_document();
    if (res && res.ok) {
      showDocument(res.document, res.document.text);
    } else if (res && res.error) {
      alert("Could not open file: " + res.error);
    }
  };

  const saveDocumentAs = async () => {
    if (!desktopApi) {
      const blob = new Blob([markdownInput.value], { type: "text/markdown" });
      const name = (extractDocumentTitle(markdownInput.value).replace(/[^\w\- ]+/g, "").trim() || "note") + ".md";
      await saveExportedBlob(blob, name, "md");
      return;
    }
    clearTimeout(autosaveTimer);
    const res = await desktopApi.save_document_as(markdownInput.value);
    if (res && res.ok) {
      currentDoc = res.document;
      isDirty = false;
      setSaveStatus("saved", `Saved · ${currentDoc.name}`, currentDoc.path);
    } else if (res && res.error) {
      alert("Could not save file: " + res.error);
    } else if (isDirty) {
      flushAutosave();
    }
  };

  btnSaveAs.addEventListener("click", saveDocumentAs);

  // Keyboard Shortcuts: Ctrl+S export PDF, Ctrl+Shift+S save .md as, Ctrl+O open, Ctrl+N new
  window.addEventListener("keydown", (e) => {
    if (!(e.ctrlKey || e.metaKey)) return;
    const key = e.key.toLowerCase();
    if (key === "s" && e.shiftKey) {
      e.preventDefault();
      saveDocumentAs();
    } else if (key === "s") {
      e.preventDefault();
      btnExportPdf.click();
    } else if (key === "o") {
      e.preventDefault();
      openDocumentFromDisk();
    } else if (key === "n") {
      e.preventDefault();
      startNewDocument("");
    }
  });

  const waitForDesktopApi = () => new Promise((resolve) => {
    const ready = () => window.pywebview && window.pywebview.api &&
      typeof window.pywebview.api.save_document === "function";
    if (ready()) return resolve(window.pywebview.api);
    let done = false;
    const finish = (value) => { if (!done) { done = true; resolve(value); } };
    window.addEventListener("pywebviewready", () => finish(ready() ? window.pywebview.api : null));
    // In a normal browser there is no pywebview bridge
    setTimeout(() => finish(ready() ? window.pywebview.api : null), 1500);
  });

  // --- Initial Load: file from "Open with", saved draft, or the showcase sample ---
  (async () => {
    desktopApi = await waitForDesktopApi();
    btnOpenFile.title = desktopApi ? "Open Markdown File (Ctrl+O)" : "Open Markdown File";

    if (desktopApi) {
      try {
        const res = await desktopApi.get_startup_document();
        if (res && res.ok && res.document) {
          showDocument(res.document, res.document.text);
          return;
        }
        if (res && res.error) alert("Could not open file: " + res.error);
      } catch (e) {
        console.warn("Startup document unavailable", e);
      }
    } else {
      let draft = null;
      try { draft = localStorage.getItem(WEB_DRAFT_KEY); } catch (e) {}
      if (draft) {
        showDocument(null, draft);
        setSaveStatus("saved", "Draft restored", "Restored from this browser");
        return;
      }
    }

    let initial = "# Welcome to ContinuousMark\n\nType your notes here...";
    try {
      const res = await fetch("/api/samples/comprehensive_notes");
      if (res.ok) initial = (await res.json()).content;
    } catch (e) {}
    showDocument(null, initial);
  })();
});
