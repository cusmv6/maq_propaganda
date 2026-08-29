/**
 * app.js
 * ------
 * Lógica principal da interface Máquina de Propaganda Gratuita (Classe A Edition).
 */

document.addEventListener("DOMContentLoaded", () => {
  // Estado Global da Aplicação
  const state = {
    uploadedMedia: null,
    mediaName: "midia_produto_classe_a.jpg",
    currentStep: 1,
    quizData: {},
    scheduleInfo: null,
    generatedMockups: [],
    selectedMockup: null
  };

  // Elementos do DOM
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("file-input");
  const dropzonePlaceholder = document.getElementById("dropzone-placeholder");
  const mediaPreviewBox = document.getElementById("media-preview-box");
  const imagePreview = document.getElementById("image-preview");
  const videoPreview = document.getElementById("video-preview");
  const fileNameLabel = document.getElementById("file-name-label");
  const btnRemoveMedia = document.getElementById("btn-remove-media");

  // Botoes de Navegação
  const btnToStep2 = document.getElementById("btn-to-step-2");
  const btnBackStep1 = document.getElementById("btn-back-step-1");
  const btnRunAnalysis = document.getElementById("btn-run-analysis");
  const btnBackStep2 = document.getElementById("btn-back-step-2");
  const btnToStep4 = document.getElementById("btn-to-step-4");
  const btnBackStep3 = document.getElementById("btn-back-step-3");
  const btnToStep5 = document.getElementById("btn-to-step-5");
  const btnConfirmSchedule = document.getElementById("btn-confirm-schedule");
  const btnResetApp = document.getElementById("btn-reset-app");
  const btnRefreshQueue = document.getElementById("btn-refresh-queue");

  // Stepper Tabs
  const stepTabs = document.querySelectorAll(".step-tab");
  const stepPanels = document.querySelectorAll(".step-panel");

  // =========================================================================
  // NAVEGAÇÃO E STEPPER
  // =========================================================================
  function goToStep(stepNum) {
    state.currentStep = stepNum;

    stepTabs.forEach(tab => {
      const step = parseInt(tab.getAttribute("data-step"));
      tab.classList.toggle("active", step <= stepNum);
    });

    stepPanels.forEach(panel => {
      panel.classList.remove("active");
    });

    const targetPanel = document.getElementById(`step-${stepNum}-content`);
    if (targetPanel) {
      targetPanel.classList.add("active");
    }

    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // =========================================================================
  // ETAPA 1: UPLOAD DE MÍDIA
  // =========================================================================
  dropzone.addEventListener("click", (e) => {
    if (e.target !== btnRemoveMedia) {
      fileInput.click();
    }
  });

  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });

  dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("dragover");
  });

  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelected(e.dataTransfer.files[0]);
    }
  });

  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFileSelected(e.target.files[0]);
    }
  });

  function handleFileSelected(file) {
    state.uploadedMedia = file;
    state.mediaName = file.name;
    fileNameLabel.textContent = file.name;

    const url = URL.createObjectURL(file);

    dropzonePlaceholder.classList.add("hidden");
    mediaPreviewBox.classList.remove("hidden");

    if (file.type.startsWith("image/")) {
      imagePreview.src = url;
      imagePreview.classList.remove("hidden");
      videoPreview.classList.add("hidden");
    } else if (file.type.startsWith("video/")) {
      videoPreview.src = url;
      videoPreview.classList.remove("hidden");
      imagePreview.classList.add("hidden");
    }
  }

  btnRemoveMedia.addEventListener("click", (e) => {
    e.stopPropagation();
    state.uploadedMedia = null;
    fileInput.value = "";
    mediaPreviewBox.classList.add("hidden");
    dropzonePlaceholder.classList.remove("hidden");
  });

  btnToStep2.addEventListener("click", () => {
    goToStep(2);
  });

  // =========================================================================
  // ETAPA 2: QUIZ VISUAL & EXECUÇÃO DA ANÁLISE PREDITIVA E AI
  // =========================================================================
  const btnRunAutoPipeline = document.getElementById("btn-run-auto-pipeline");

  btnBackStep1.addEventListener("click", () => goToStep(1));

  if (btnRunAutoPipeline) {
    btnRunAutoPipeline.addEventListener("click", async () => {
      const nicho = document.getElementById("quiz-nicho").value;
      const estiloRadio = document.querySelector('input[name="quiz-estilo"]:checked');
      const estilo = estiloRadio ? estiloRadio.value : "Quiet Luxury";
      const ancoragem = document.getElementById("quiz-ancoragem").value;
      const regiao = document.getElementById("quiz-regiao").value;

      state.quizData = { nicho, estilo, ancoragem, regiao };

      alert("⚡ Iniciando Pipeline 100% Autônomo: [IA Resiliente] -> [Horário Ótimo] -> [Supabase Staging HTTPS] -> [Meta API] -> [Auto-Purge 0 MB]");

      try {
        const resp = await fetch("/api/run-automated-pipeline", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            quiz: state.quizData,
            business_type: nicho,
            region_key: regiao
          })
        });
        const data = await resp.json();

        if (data.status === "success") {
          const res = data.pipeline_result;
          state.selectedMockup = res.selected_mockup;
          state.scheduleInfo = res.schedule;

          alert(`✨ Pipeline Concluído com Sucesso!\n- Horário Recomendado: ${res.schedule.formatted_datetime}\n- Mockup: ${res.selected_mockup.headline}\n- Supabase Storage Consumido: ${res.storage_consumed}\n- Job Meta ID: ${res.meta_job.job_id}`);
          
          prepareStep5Confirmation();
          goToStep(5);
        }
      } catch (err) {
        console.error("Erro no Pipeline Autônomo:", err);
      }
    });
  }

  btnRunAnalysis.addEventListener("click", async () => {
    // Coleta dados do quiz
    const nicho = document.getElementById("quiz-nicho").value;
    const estiloRadio = document.querySelector('input[name="quiz-estilo"]:checked');
    const estilo = estiloRadio ? estiloRadio.value : "Quiet Luxury";
    const ancoragem = document.getElementById("quiz-ancoragem").value;
    const regiao = document.getElementById("quiz-regiao").value;

    state.quizData = { nicho, estilo, ancoragem, regiao };

    // 1. Executa Algoritmo Preditivo de Horário Ótimo
    await runPredictiveEngine(nicho, regiao);

    // 2. Executa Gerador de Mockups Classe A (Gemini AI)
    runMockupGeneration();

    goToStep(3);
  });

  // =========================================================================
  // ETAPA 3: INTELIGÊNCIA PREDITIVA DE TRÁFEGO LOCAL
  // =========================================================================
  async function runPredictiveEngine(businessType, regionKey) {
    try {
      const resp = await fetch("/api/predict-schedule", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          business_type: businessType,
          region_key: regionKey
        })
      });
      const data = await resp.json();

      if (data.status === "success") {
        state.scheduleInfo = data.schedule;

        document.getElementById("recommended-time-display").textContent = data.schedule.formatted_datetime;
        document.getElementById("confidence-display").textContent = `${data.schedule.confidence_score}%`;
        document.getElementById("noise-status-display").textContent = data.schedule.noise_status;
        document.getElementById("rationale-display").textContent = data.schedule.rationale;

        renderBarChart(data.schedule.hourly_matrix);
      }
    } catch (err) {
      console.error("Erro na API Preditiva:", err);
    }
  }

  function renderBarChart(hourlyMatrix) {
    const container = document.getElementById("bar-chart-container");
    container.innerHTML = "";

    hourlyMatrix.forEach(item => {
      const col = document.createElement("div");
      col.className = `bar-col ${item.is_best ? 'best' : ''}`;

      const fill = document.createElement("div");
      fill.className = "bar-fill";
      fill.style.height = `${item.score}%`;
      fill.title = `Horário: ${item.hour} — Score: ${item.score}/100`;

      const label = document.createElement("span");
      label.className = "bar-label";
      label.textContent = item.hour.split(":")[0];

      col.appendChild(fill);
      col.appendChild(label);
      container.appendChild(col);
    });
  }

  btnBackStep2.addEventListener("click", () => goToStep(2));
  btnToStep4.addEventListener("click", () => goToStep(4));

  // =========================================================================
  // ETAPA 4: GERADOR DE MOCKUPS & SELEÇÃO
  // =========================================================================
  async function runMockupGeneration() {
    const loadingBox = document.getElementById("mockups-loading");
    const gridBox = document.getElementById("mockups-grid");

    loadingBox.classList.remove("hidden");
    gridBox.innerHTML = "";
    btnToStep5.disabled = true;

    try {
      const resp = await fetch("/api/generate-mockups", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          quiz: state.quizData,
          media_filename: state.mediaName
        })
      });
      const data = await resp.json();

      if (data.status === "success") {
        state.generatedMockups = data.mockups;
        renderMockups(data.mockups);
      }
    } catch (err) {
      console.error("Erro na geração de mockups:", err);
    } finally {
      loadingBox.classList.add("hidden");
    }
  }

  function renderMockups(mockups) {
    const gridBox = document.getElementById("mockups-grid");
    gridBox.innerHTML = "";

    mockups.forEach((m, idx) => {
      const card = document.createElement("div");
      card.className = "mockup-card";
      card.setAttribute("data-id", m.id);

      const bgStyle = m.layout ? (m.layout.bg_gradient || "linear-gradient(135deg, #1A1E24 0%, #2A2E36 100%)") : "#1A1E24";
      const accentColor = m.layout ? (m.layout.accent_color || "#D4AF37") : "#D4AF37";

      const paletteHtml = (m.color_palette || ["#F9F8F6", "#D4AF37", "#1A1E24"]).map(hex => 
        `<span class="color-swatch" style="background-color: ${hex};" title="${hex}"></span>`
      ).join("");

      card.innerHTML = `
        <div class="mockup-canvas-preview" style="background: ${bgStyle};">
          <div class="canvas-header">
            <span class="style-badge">${m.style_name}</span>
          </div>
          <div class="canvas-body">
            <h4 style="color: ${accentColor};">${m.headline}</h4>
            <p>${m.visual_concept}</p>
          </div>
        </div>
        <div class="mockup-card-body">
          <div>
            <div class="color-palette-bar">${paletteHtml}</div>
            <div class="typography-info">✨ Tipografia: <strong>${m.typography}</strong></div>
            <div class="caption-box">${m.caption_ig}</div>
          </div>
        </div>
      `;

      card.addEventListener("click", () => {
        document.querySelectorAll(".mockup-card").forEach(c => c.classList.remove("selected"));
        card.classList.add("selected");
        state.selectedMockup = m;
        btnToStep5.disabled = false;
      });

      gridBox.appendChild(card);
    });
  }

  btnBackStep3.addEventListener("click", () => goToStep(3));
  btnToStep4.addEventListener("click", () => goToStep(4));
  btnToStep5.addEventListener("click", () => {
    prepareStep5Confirmation();
    goToStep(5);
  });

  // =========================================================================
  // ETAPA 5: AGENDAMENTO E FILA META GRAPH API
  // =========================================================================
  function prepareStep5Confirmation() {
    if (!state.selectedMockup || !state.scheduleInfo) return;

    document.getElementById("confirm-mockup-title").textContent = state.selectedMockup.headline;
    document.getElementById("confirm-schedule-time").textContent = state.scheduleInfo.formatted_datetime;
    document.getElementById("confirm-region-name").textContent = state.scheduleInfo.region_name;
    document.getElementById("confirm-anchor-name").textContent = state.quizData.ancoragem || "Exclusividade";
    document.getElementById("confirm-caption-text").textContent = state.selectedMockup.caption_ig;

    fetchQueue();
  }

  btnConfirmSchedule.addEventListener("click", async () => {
    if (!state.selectedMockup || !state.scheduleInfo) return;

    try {
      const resp = await fetch("/api/schedule-post", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mockup: state.selectedMockup,
          schedule: state.scheduleInfo
        })
      });
      const data = await resp.json();

      if (data.status === "success") {
        alert(`✨ Agendamento Confirmado para ${state.scheduleInfo.formatted_datetime}! Payload preparado para Meta Graph API.`);
        fetchQueue();
      }
    } catch (err) {
      console.error("Erro ao agendar:", err);
    }
  });

  btnRefreshQueue.addEventListener("click", fetchQueue);

  async function fetchQueue() {
    const queueBox = document.getElementById("queue-list-container");
    try {
      const resp = await fetch("/api/queue");
      const data = await resp.json();

      if (data.status === "success" && data.jobs.length > 0) {
        queueBox.innerHTML = "";
        data.jobs.forEach(job => {
          const item = document.createElement("div");
          item.className = "queue-item";
          item.innerHTML = `
            <div class="queue-item-info">
              <h5>${job.mockup_headline}</h5>
              <p>📅 ${job.schedule.formatted_datetime} &bull; ${job.schedule.region_name}</p>
            </div>
            <span class="queue-badge ${job.status}">${job.status}</span>
          `;
          queueBox.appendChild(item);
        });
      } else {
        queueBox.innerHTML = '<p class="empty-queue">Nenhum agendamento ativo na fila local.</p>';
      }
    } catch (err) {
      queueBox.innerHTML = '<p class="empty-queue">Erro ao carregar fila.</p>';
    }
  }

  btnResetApp.addEventListener("click", () => {
    state.uploadedMedia = null;
    state.selectedMockup = null;
    fileInput.value = "";
    mediaPreviewBox.classList.add("hidden");
    dropzonePlaceholder.classList.remove("hidden");
    goToStep(1);
  });
});
