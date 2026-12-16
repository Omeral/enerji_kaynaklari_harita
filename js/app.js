(() => {
  "use strict";

  const ATLAS = window.TURKEY_ENERGY_ATLAS;
  if (!ATLAS || !ATLAS.provinces) {
    console.error("TURKEY_ENERGY_ATLAS veri seti yüklenemedi.");
    return;
  }

  const SOURCE_META = {
    hydro: { label: "Hidroelektrik (HES)", short: "HES", color: "#0EA5E9" },
    solar: { label: "Güneş (GES)", short: "GES", color: "#F59E0B" },
    wind: { label: "Rüzgâr (RES)", short: "RES", color: "#10B981" },
    geothermal: { label: "Jeotermal (JES)", short: "JES", color: "#F97316" },
    coal: { label: "Termik – Kömür", short: "Kömür", color: "#EF4444" },
    gas: { label: "Termik – Doğal Gaz", short: "Doğal Gaz", color: "#64748B" },
    biomass: { label: "Biyokütle", short: "Biyokütle", color: "#84CC16" },
    nuclear: { label: "Nükleer", short: "Nükleer", color: "#06B6D4" },
  };

  // Harita üzerinde gösterilecek stratejik mega santral odak noktaları
  const MEGA_PINS = [
    { province: "Şanlıurfa", label: "Atatürk HES", mw: "2.405 MW", source: "hydro", dx: -8, dy: 2 },
    { province: "Diyarbakır", label: "Karakaya HES", mw: "1.800 MW", source: "hydro", dx: -10, dy: 0 },
    { province: "Elazığ", label: "Keban HES", mw: "1.330 MW", source: "hydro", dx: -8, dy: -2 },
    { province: "Mardin", label: "Ilısu HES", mw: "1.200 MW", source: "hydro", dx: 12, dy: -2 },
    { province: "Artvin", label: "Deriner & Yusufeli", mw: "1.228 MW", source: "hydro", dx: 0, dy: -2 },
    { province: "Konya", label: "Karapınar YEKA GES", mw: "1.350 MW", source: "solar", dx: 14, dy: 8 },
    { province: "Niğde", label: "Bor YEKA GES", mw: "845 MW", source: "solar", dx: -2, dy: 4 },
    { province: "İzmir", label: "Aliağa & Karaburun RES", mw: "2.150 MW", source: "wind", dx: -6, dy: -4 },
    { province: "Balıkesir", label: "Bandırma & Şamlı RES", mw: "1.720 MW", source: "wind", dx: 2, dy: -4 },
    { province: "Zonguldak", label: "ZETES & ÇATES", mw: "3.105 MW", source: "coal", dx: 0, dy: -2 },
    { province: "Kahramanmaraş", label: "Afşin-Elbistan A/B", mw: "2.795 MW", source: "coal", dx: 6, dy: -8 },
    { province: "Çanakkale", label: "Biga Termik & RES", mw: "4.590 MW", source: "coal", dx: 6, dy: -6 },
    { province: "Adana", label: "Hunutlu & İSKEN", mw: "2.628 MW", source: "coal", dx: 4, dy: 12 },
    { province: "Mersin", label: "Akkuyu NGS (Ünite 1)", mw: "1.200 MW", source: "nuclear", dx: -12, dy: 12 },
    { province: "Aydın", label: "Efeler & Germencik JES", mw: "865 MW", source: "geothermal", dx: -6, dy: 0 },
  ];

  // Etiket çakışmasını azaltmak için varsayılan zoom seviyesinde öncelikli iller
  const PRIORITY_LABELS = new Set([
    "İstanbul", "İzmir", "Ankara", "Konya", "Antalya", "Adana", "Şanlıurfa", "Erzurum",
    "Sivas", "Van", "Diyarbakır", "Trabzon", "Samsun", "Bursa", "Balıkesir", "Çanakkale",
    "Muğla", "Aydın", "Denizli", "Manisa", "Eskişehir", "Kayseri", "Gaziantep", "Hatay",
    "Mersin", "Kahramanmaraş", "Malatya", "Elazığ", "Artvin", "Kars", "Mardin", "Zonguldak",
    "Kastamonu", "Edirne", "Afyonkarahisar", "Niğde", "Hakkari", "Ağrı", "Sinop"
  ]);

  const provinceMap = new Map(ATLAS.provinces.map((p) => [p.name, p]));

  const state = {
    selectedProvince: null,
    activeView: "map",
    activeDomain: "energy",
    panelDomain: "energy",
    compareDomain: "all",
    sourceFilter: "all",
    sectorFilter: "all",
    agriSubMode: "general",
    regionFilter: "all",
    layerMode: "dominant",
    energyLayerMode: "dominant",
    showMegaPins: true,
    compareA: "Konya",
    compareB: "İzmir",
    zoom: 1,
    panX: 0,
    panY: 0,
  };

  // DOM Referansları
  const svgEl = document.getElementById("turkey-svg");
  const viewportEl = document.getElementById("map-viewport");
  const provincesLayer = document.getElementById("provinces-layer");
  const labelsLayer = document.getElementById("labels-layer");
  const pinsLayer = document.getElementById("pins-layer");
  const tooltipEl = document.getElementById("map-tooltip");
  const legendEl = document.getElementById("map-legend");
  const legendItemsEl = document.getElementById("map-legend-items") || legendEl;
  const statusBadgeEl = document.getElementById("map-status-badge");
  const detailPanelEl = document.getElementById("detail-panel");
  const searchInput = document.getElementById("province-search");
  const searchDropdown = document.getElementById("search-results");
  const regionSelect = document.getElementById("region-filter");
  const layerSelect = document.getElementById("map-layer-mode");
  const megaPinsToggle = document.getElementById("toggle-mega-pins");

  // Yardımcı Biçimlendirme
  function fmtNum(val, decimals = 0) {
    return Number(val).toLocaleString("tr-TR", {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    });
  }

  function normalizeTr(str) {
    return str
      .toLocaleLowerCase("tr-TR")
      .replace(/ç/g, "c")
      .replace(/ğ/g, "g")
      .replace(/ı/g, "i")
      .replace(/ö/g, "o")
      .replace(/ş/g, "s")
      .replace(/ü/g, "u");
  }

  function animateValue(el, endVal, { decimals = 0, prefix = "", suffix = "", duration = 520 } = {}) {
    if (!el) return;
    const start = performance.now();
    const from = 0;
    function frame(now) {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      const current = from + (endVal - from) * eased;
      el.textContent = `${prefix}${fmtNum(current, decimals)}${suffix}`;
      if (t < 1) {
        requestAnimationFrame(frame);
      } else {
        el.textContent = `${prefix}${fmtNum(endVal, decimals)}${suffix}`;
      }
    }
    requestAnimationFrame(frame);
  }

  // Renk Hesaplama Fonksiyonları
  function getCapacityColor(mw) {
    if (mw >= 4000) return "#D97706";
    if (mw >= 2200) return "#F59E0B";
    if (mw >= 1000) return "#0EA5E9";
    if (mw >= 350) return "#0284C7";
    return "#1E3A5F";
  }

  function getRenewableColor(pct) {
    if (pct >= 90) return "#059669";
    if (pct >= 70) return "#10B981";
    if (pct >= 50) return "#84CC16";
    if (pct >= 25) return "#F59E0B";
    return "#EF4444";
  }

  function getSustainabilityColor(score) {
    if (score >= 82) return "#059669";
    if (score >= 65) return "#10B981";
    if (score >= 48) return "#F59E0B";
    return "#EF4444";
  }

  function getFilteredSourceColor(src, mw, maxMw) {
    const base = SOURCE_META[src]?.color || "#0EA5E9";
    if (mw <= 0) return "var(--map-muted)";
    const ratio = Math.min(1, Math.sqrt(mw / Math.max(1, maxMw)));
    const alpha = (0.35 + ratio * 0.65).toFixed(2);
    // Hex -> RGBA
    const r = parseInt(base.slice(1, 3), 16);
    const g = parseInt(base.slice(3, 5), 16);
    const b = parseInt(base.slice(5, 7), 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }

  function provinceMatchesFilter(p) {
    if (state.regionFilter !== "all" && p.region !== state.regionFilter) {
      return false;
    }
    if (state.sourceFilter !== "all") {
      return (p.breakdown[state.sourceFilter] || 0) >= 5;
    }
    return true;
  }

  function computeProvinceFill(p, maxFilteredMw) {
    if (!provinceMatchesFilter(p)) {
      return "var(--map-muted)";
    }
    if (state.sourceFilter !== "all") {
      return getFilteredSourceColor(state.sourceFilter, p.breakdown[state.sourceFilter] || 0, maxFilteredMw);
    }
    switch (state.layerMode) {
      case "capacity":
        return getCapacityColor(p.totalMW);
      case "renewable":
        return getRenewableColor(p.renewableShare);
      case "sustainability":
        return getSustainabilityColor(p.sustainabilityScore);
      case "dominant":
      default:
        return SOURCE_META[p.dominantSource]?.color || "#64748B";
    }
  }

  // Harita Çizimi
  function initMap() {
    const fragPaths = document.createDocumentFragment();
    const fragLabels = document.createDocumentFragment();

    ATLAS.provinces.forEach((p) => {
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", p.path);
      path.setAttribute("data-province", p.name);
      path.setAttribute("class", "province-path");
      path.setAttribute("tabindex", "0");
      path.setAttribute("role", "button");
      path.setAttribute("aria-label", `${p.name}, toplam ${fmtNum(p.totalMW)} MW`);
      fragPaths.appendChild(path);

      const label = document.createElementNS("http://www.w3.org/2000/svg", "text");
      label.setAttribute("x", p.cx);
      label.setAttribute("y", p.cy);
      label.setAttribute("data-label", p.name);
      label.setAttribute("class", "province-label");
      label.textContent = p.name;
      fragLabels.appendChild(label);
    });

    provincesLayer.appendChild(fragPaths);
    labelsLayer.appendChild(fragLabels);

    renderMegaPins();
    updateMapVisuals();
    renderNationalBar();
  }

  function renderMegaPins() {
    pinsLayer.innerHTML = "";
    if (!state.showMegaPins) return;

    MEGA_PINS.forEach((pin) => {
      const p = provinceMap.get(pin.province);
      if (!p) return;
      if (state.sourceFilter !== "all" && pin.source !== state.sourceFilter) return;
      if (state.regionFilter !== "all" && p.region !== state.regionFilter) return;

      const x = p.cx + (pin.dx || 0);
      const y = p.cy + (pin.dy || 0);
      const color = SOURCE_META[pin.source].color;

      const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
      g.setAttribute("class", "mega-pin");
      g.setAttribute("transform", `translate(${x}, ${y})`);
      g.setAttribute("data-pin-province", pin.province);

      const ring = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      ring.setAttribute("r", "5.5");
      ring.setAttribute("class", "mega-pin-ring");
      ring.setAttribute("stroke", color);

      const dot = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      dot.setAttribute("r", "3.4");
      dot.setAttribute("fill", color);
      dot.setAttribute("stroke", "#FFFFFF");
      dot.setAttribute("stroke-width", "1.1");

      g.appendChild(ring);
      g.appendChild(dot);

      g.addEventListener("mouseenter", (ev) => showPinTooltip(ev, pin, p));
      g.addEventListener("mousemove", moveTooltip);
      g.addEventListener("mouseleave", hideTooltip);
      g.addEventListener("click", (ev) => {
        ev.stopPropagation();
        selectProvince(pin.province, true);
      });

      pinsLayer.appendChild(g);
    });
  }

  function updateMapVisuals() {
    let maxFilteredMw = 1;
    if (state.sourceFilter !== "all") {
      maxFilteredMw = Math.max(
        1,
        ...ATLAS.provinces.map((p) => p.breakdown[state.sourceFilter] || 0)
      );
    }

    let matchCount = 0;
    ATLAS.provinces.forEach((p) => {
      const match = provinceMatchesFilter(p);
      if (match) matchCount++;

      const path = provincesLayer.querySelector(`[data-province="${CSS.escape(p.name)}"]`);
      const label = labelsLayer.querySelector(`[data-label="${CSS.escape(p.name)}"]`);
      const isSelected = state.selectedProvince === p.name;

      if (path) {
        path.style.fill = computeProvinceFill(p, maxFilteredMw);
        path.classList.toggle("is-dimmed", !match);
        path.classList.toggle("is-selected", isSelected);
        if (isSelected) {
          provincesLayer.appendChild(path); // seçili ili en üste çıkar
        }
      }

      if (label) {
        const showAtCurrentZoom = state.zoom >= 1.6 || PRIORITY_LABELS.has(p.name) || isSelected;
        label.style.display = showAtCurrentZoom ? "block" : "none";
        label.classList.toggle("is-dimmed", !match);
        label.classList.toggle("is-selected", isSelected);
      }
    });

    // Durum rozeti güncelleme
    const parts = [];
    if (state.regionFilter !== "all") parts.push(`${state.regionFilter}`);
    if (state.sourceFilter !== "all") parts.push(`${SOURCE_META[state.sourceFilter].short} tesisli`);
    statusBadgeEl.textContent =
      parts.length > 0
        ? `${matchCount} il (${parts.join(" · ")}) · Detay için ile tıklayın`
        : `81 İl Gösteriliyor · Detay ve santraller için bir ile tıklayın`;

    renderLegend();
    renderMegaPins();
  }

  function renderLegend() {
    if (state.sourceFilter !== "all") {
      const meta = SOURCE_META[state.sourceFilter];
      legendItemsEl.innerHTML = `
        <div class="legend-item"><span class="legend-swatch" style="background:${meta.color}"></span><strong>${meta.label} Kurulu Güç Yoğunluğu</strong> (Koyu/canlı ton = daha yüksek MW)</div>
      `;
      return;
    }

    if (state.layerMode === "dominant") {
      legendItemsEl.innerHTML = Object.entries(SOURCE_META)
        .map(
          ([, m]) =>
            `<div class="legend-item"><span class="legend-swatch" style="background:${m.color}"></span>${m.short}</div>`
        )
        .join("");
    } else if (state.layerMode === "capacity") {
      const stops = [
        { c: "#1E3A5F", t: "< 350 MW" },
        { c: "#0284C7", t: "350–1.000 MW" },
        { c: "#0EA5E9", t: "1.000–2.200 MW" },
        { c: "#F59E0B", t: "2.200–4.000 MW" },
        { c: "#D97706", t: "4.000+ MW" },
      ];
      legendItemsEl.innerHTML = stops
        .map((s) => `<div class="legend-item"><span class="legend-swatch" style="background:${s.c}"></span>${s.t}</div>`)
        .join("");
    } else if (state.layerMode === "renewable") {
      const stops = [
        { c: "#059669", t: "%90–100 Yenilenebilir" },
        { c: "#10B981", t: "%70–90" },
        { c: "#84CC16", t: "%50–70" },
        { c: "#F59E0B", t: "%25–50" },
        { c: "#EF4444", t: "< %25" },
      ];
      legendItemsEl.innerHTML = stops
        .map((s) => `<div class="legend-item"><span class="legend-swatch" style="background:${s.c}"></span>${s.t}</div>`)
        .join("");
    } else if (state.layerMode === "sustainability") {
      const stops = [
        { c: "#059669", t: "82–98 (Çok Yüksek)" },
        { c: "#10B981", t: "65–81 (İyi)" },
        { c: "#F59E0B", t: "48–64 (Geçiş)" },
        { c: "#EF4444", t: "< 48 (Yüksek Fosil)" },
      ];
      legendItemsEl.innerHTML = stops
        .map((s) => `<div class="legend-item"><span class="legend-swatch" style="background:${s.c}"></span>${s.t}</div>`)
        .join("");
    }
  }

  function renderNationalBar() {
    const bar = document.getElementById("national-stacked-bar");
    if (!bar) return;
    const total = ATLAS.nationalStats.officialTotalMW;
    bar.innerHTML = ATLAS.nationalStats.sources
      .map((s) => {
        const meta = SOURCE_META[s.id];
        const w = ((s.mw / total) * 100).toFixed(2);
        return `<div class="stacked-seg" style="width:${w}%;background:${meta.color}" title="${meta.label}: ${fmtNum(s.mw)} MW (%${fmtNum(s.share, 1)})" data-filter-src="${s.id}"></div>`;
      })
      .join("");

    bar.querySelectorAll(".stacked-seg").forEach((seg) => {
      seg.addEventListener("click", () => {
        const src = seg.getAttribute("data-filter-src");
        setSourceFilter(state.sourceFilter === src ? "all" : src);
      });
    });
  }

  // Tooltip İşlemleri
  function showProvinceTooltip(ev, p) {
    const domMeta = SOURCE_META[p.dominantSource];
    const filterLine =
      state.sourceFilter !== "all"
        ? `<div class="tooltip-row"><span>${SOURCE_META[state.sourceFilter].short} Kurulu Gücü</span><strong>${fmtNum(p.breakdown[state.sourceFilter] || 0, 1)} MW</strong></div>`
        : "";
    tooltipEl.innerHTML = `
      <div class="tooltip-head">
        <span class="tooltip-title">${p.name}</span>
        <span class="tooltip-plate">${p.plate} · ${p.region}</span>
      </div>
      <div class="tooltip-rows">
        <div class="tooltip-row"><span>Toplam Kurulu Güç</span><strong>${fmtNum(p.totalMW, 1)} MW</strong></div>
        ${filterLine}
        <div class="tooltip-row"><span>Baskın Kaynak</span><strong style="color:${domMeta.color}">${domMeta.short}</strong></div>
        <div class="tooltip-row"><span>Yenilenebilir Oranı</span><strong>%${fmtNum(p.renewableShare, 1)}</strong></div>
        <div class="tooltip-row"><span>Sürdürülebilirlik</span><strong>${p.sustainabilityScore}/100</strong></div>
      </div>
    `;
    tooltipEl.hidden = false;
    moveTooltip(ev);
  }

  function showPinTooltip(ev, pin, p) {
    const meta = SOURCE_META[pin.source];
    tooltipEl.innerHTML = `
      <div class="tooltip-head">
        <span class="tooltip-title">${pin.label}</span>
        <span class="tooltip-plate" style="color:${meta.color}">${meta.short}</span>
      </div>
      <div class="tooltip-rows">
        <div class="tooltip-row"><span>İl</span><strong>${p.name} (${p.plate})</strong></div>
        <div class="tooltip-row"><span>Kurulu Güç</span><strong>${pin.mw}</strong></div>
      </div>
    `;
    tooltipEl.hidden = false;
    moveTooltip(ev);
  }

  function moveTooltip(ev) {
    const pad = 14;
    let x = ev.clientX + pad;
    let y = ev.clientY + pad;
    const rect = tooltipEl.getBoundingClientRect();
    if (x + rect.width > window.innerWidth - 10) x = ev.clientX - rect.width - pad;
    if (y + rect.height > window.innerHeight - 10) y = ev.clientY - rect.height - pad;
    tooltipEl.style.left = `${x}px`;
    tooltipEl.style.top = `${y}px`;
  }

  function hideTooltip() {
    tooltipEl.hidden = true;
  }

  // Pan & Zoom Motoru
  function applyViewportTransform() {
    viewportEl.style.transition = "transform 220ms cubic-bezier(0.22, 1, 0.36, 1)";
    viewportEl.setAttribute(
      "transform",
      `translate(${state.panX.toFixed(1)}, ${state.panY.toFixed(1)}) scale(${state.zoom.toFixed(3)})`
    );
    updateLabelVisibilityOnZoom();
  }

  function updateLabelVisibilityOnZoom() {
    ATLAS.provinces.forEach((p) => {
      const label = labelsLayer.querySelector(`[data-label="${CSS.escape(p.name)}"]`);
      if (!label) return;
      const isSelected = state.selectedProvince === p.name;
      const show = state.zoom >= 1.55 || PRIORITY_LABELS.has(p.name) || isSelected;
      label.style.display = show ? "block" : "none";
      const baseSize = isSelected ? 9.2 : 7.5;
      label.style.fontSize = `${(baseSize / Math.pow(state.zoom, 0.55)).toFixed(2)}px`;
    });
  }

  function zoomBy(factor, centerX = 500, centerY = 225) {
    const nextZoom = Math.max(1, Math.min(5, state.zoom * factor));
    const actualFactor = nextZoom / state.zoom;
    state.panX = centerX - (centerX - state.panX) * actualFactor;
    state.panY = centerY - (centerY - state.panY) * actualFactor;
    state.zoom = nextZoom;
    if (state.zoom === 1) {
      state.panX = 0;
      state.panY = 0;
    }
    clampPan();
    applyViewportTransform();
  }

  function focusOnProvince(p) {
    const targetZoom = Math.max(state.zoom, 2.05);
    state.zoom = Math.min(3.4, targetZoom);
    state.panX = 500 - p.cx * state.zoom;
    state.panY = 225 - p.cy * state.zoom;
    clampPan();
    applyViewportTransform();
  }

  function clampPan() {
    const minX = 1000 * (1 - state.zoom) - 120;
    const maxX = 120;
    const minY = 450 * (1 - state.zoom) - 70;
    const maxY = 70;
    state.panX = Math.max(minX, Math.min(maxX, state.panX));
    state.panY = Math.max(minY, Math.min(maxY, state.panY));
  }

  function resetMapZoom() {
    state.zoom = 1;
    state.panX = 0;
    state.panY = 0;
    applyViewportTransform();
  }

  // Sağ Detay Panelini Oluşturma
  function renderOverviewPanel() {
    const topByTotal = [...ATLAS.provinces].sort((a, b) => b.totalMW - a.totalMW).slice(0, 6);
    const topBySust = [...ATLAS.provinces]
      .filter((p) => p.totalMW >= 400)
      .sort((a, b) => b.sustainabilityScore - a.sustainabilityScore)
      .slice(0, 4);

    detailPanelEl.innerHTML = `
      <div class="province-header stagger-block stagger-1">
        <div>
          <h2 class="province-name">Türkiye Enerji Coğrafyası</h2>
          <p class="province-region-meta">İncelemek istediğiniz ili haritadan seçin veya arayın</p>
        </div>
      </div>

      <div class="kpi-grid stagger-block stagger-2">
        <div class="kpi-card">
          <span class="kpi-label">Resmi Kurulu Güç (TEİAŞ)</span>
          <strong class="kpi-value" style="color:#F59E0B">128.560 MW</strong>
          <span class="kpi-sub">Kasım 2026 toplamı</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Yenilenebilir Kapasite</span>
          <strong class="kpi-value" style="color:#10B981">81.267 MW</strong>
          <span class="kpi-sub">Toplam gücün %63,2'si</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Güneş (Kurulu Güçte #1)</span>
          <strong class="kpi-value" style="color:#F59E0B">29.422 MW</strong>
          <span class="kpi-sub">43.720 santral (26.076 MW lisanssız)</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Hidroelektrik (HES)</span>
          <strong class="kpi-value" style="color:#0EA5E9">32.301 MW</strong>
          <span class="kpi-sub">148 Barajlı + 629 Akarsu</span>
        </div>
      </div>

      <div class="section-card stagger-block stagger-3">
        <h3 class="section-card-title">
          <span>En Yüksek Kurulu Güce Sahip İller</span>
          <span style="font-size:0.74rem;color:var(--text-muted)">Tıklayarak açın</span>
        </h3>
        <div class="overview-list">
          ${topByTotal
            .map((p, idx) => {
              const dm = SOURCE_META[p.dominantSource];
              return `
                <button type="button" class="overview-rank-btn" data-select-province="${p.name}">
                  <span><strong>${idx + 1}. ${p.name}</strong> <small style="color:var(--text-muted)">(${p.region})</small></span>
                  <span style="display:flex;align-items:center;gap:8px">
                    <span class="dominant-tag" style="color:${dm.color}">${dm.short}</span>
                    <strong style="font-variant-numeric:tabular-nums">${fmtNum(p.totalMW, 0)} MW</strong>
                  </span>
                </button>
              `;
            })
            .join("")}
        </div>
      </div>

      <div class="section-card stagger-block stagger-4">
        <h3 class="section-card-title">Sürdürülebilirlik Skorunda Öncü İller (400+ MW)</h3>
        <div class="overview-list">
          ${topBySust
            .map((p) => {
              return `
                <button type="button" class="overview-rank-btn" data-select-province="${p.name}">
                  <span><strong>${p.name}</strong> <small style="color:var(--text-muted)">%${fmtNum(p.renewableShare, 0)} Yenilenebilir</small></span>
                  <strong style="color:#10B981;font-variant-numeric:tabular-nums">${p.sustainabilityScore}/100</strong>
                </button>
              `;
            })
            .join("")}
        </div>
      </div>

      <div class="note-box stagger-block stagger-5">
        <h4>🧭 Uzman Coğrafyacı Notu</h4>
        <p>Türkiye enerji coğrafyası belirgin bir bölgesel uzmanlaşma gösterir: <strong>Fırat–Dicle ve Çoruh havzaları</strong> dev hidroelektriği (HES), <strong>Kıyı Ege ve Marmara Boğazları</strong> rüzgârı (RES), <strong>Büyük Menderes ve Gediz Grabenleri</strong> jeotermali (JES), <strong>İç ve Güneydoğu Anadolu yüksek platoları</strong> ise güneşi (GES) toplar. Herhangi bir ile tıklayarak o ildeki santralleri ve sürdürülebilirlik analizini görebilirsiniz.</p>
      </div>
    `;

    detailPanelEl.querySelectorAll("[data-select-province]").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectProvince(btn.getAttribute("data-select-province"), true);
      });
    });
  }

  function renderProvinceDetail(p) {
    const domMeta = SOURCE_META[p.dominantSource];
    const sustColor = getSustainabilityColor(p.sustainabilityScore);
    const activeEntries = Object.entries(p.breakdown)
      .filter(([, mw]) => mw > 0)
      .sort((a, b) => b[1] - a[1]);

    // SVG Donut Hesabı (r=46, C = 2 * pi * 46 = 289.0265)
    const R = 46;
    const C = 2 * Math.PI * R;
    let cumulativeOffset = 0;
    const donutSegments = activeEntries.map(([srcId, mw]) => {
      const pct = p.totalMW > 0 ? mw / p.totalMW : 0;
      const len = pct * C;
      const seg = {
        srcId,
        mw,
        pct: pct * 100,
        color: SOURCE_META[srcId].color,
        len,
        offset: -cumulativeOffset,
      };
      cumulativeOffset += len;
      return seg;
    });

    const domSourceData = ATLAS.energySources[p.dominantSource];

    detailPanelEl.innerHTML = `
      <div class="province-header stagger-block stagger-1">
        <div class="province-title-row">
          <div class="plate-badge" title="İl Plaka Kodu">${p.plate}</div>
          <div>
            <h2 class="province-name">${p.name}</h2>
            <div class="province-region-meta">
              <span>${p.region} Bölgesi</span>
              <span class="dominant-tag" style="color:${domMeta.color}">
                <span class="dot" style="width:7px;height:7px;border-radius:50%;background:${domMeta.color};display:inline-block"></span>
                Baskın: ${domMeta.short}
              </span>
            </div>
          </div>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap">
          <button type="button" class="panel-action-btn" id="btn-back-overview" title="Türkiye Özetine Dön">← Özet</button>
          <button type="button" class="panel-action-btn" id="btn-send-compare" title="Karşılaştırma sekmesinde aç">Karşılaştır</button>
          <button type="button" class="panel-action-btn share-link-btn" data-share-url title="Mevcut görünüm bağlantısını panoya kopyala">🔗 Paylaş</button>
        </div>
      </div>

      <div class="kpi-grid stagger-block stagger-2">
        <div class="kpi-card">
          <span class="kpi-label">Toplam Kurulu Güç</span>
          <strong class="kpi-value" id="kpi-total-mw">0 MW</strong>
          <span class="kpi-sub">${activeEntries.length} farklı kaynak türü</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Yenilenebilir Payı</span>
          <strong class="kpi-value" id="kpi-ren-share" style="color:${getRenewableColor(p.renewableShare)}">%0</strong>
          <span class="kpi-sub">${fmtNum(p.renewableMW, 1)} MW temiz kapasite</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Lisanssız GES (EPDK)</span>
          <strong class="kpi-value" id="kpi-unlic-solar" style="color:#F59E0B">0 MW</strong>
          <span class="kpi-sub">Çatı &amp; öz tüketim gücü</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Sürdürülebilirlik Notu</span>
          <strong class="kpi-value" id="kpi-sust-score" style="color:${sustColor}">0/100</strong>
          <span class="kpi-sub">${p.carbonGrade}</span>
        </div>
      </div>

      <div class="section-card stagger-block stagger-3">
        <h3 class="section-card-title">
          <span>Kurulu Güç Kaynak Dağılımı</span>
          <span style="font-size:0.74rem;color:var(--text-muted)">MW &amp; Oran (%)</span>
        </h3>
        <div class="donut-wrap">
          <div class="donut-box">
            <svg class="donut-svg" viewBox="0 0 118 118" aria-label="Kaynak dağılımı grafiği">
              <circle cx="59" cy="59" r="${R}" fill="none" stroke="var(--surface)" stroke-width="14"></circle>
              ${donutSegments
                .map(
                  (s) => `
                  <circle
                    class="donut-segment"
                    cx="59" cy="59" r="${R}"
                    fill="none"
                    stroke="${s.color}"
                    stroke-width="14"
                    stroke-dasharray="0 ${C.toFixed(2)}"
                    stroke-dashoffset="${s.offset.toFixed(2)}"
                    data-target-dash="${s.len.toFixed(2)} ${C.toFixed(2)}"
                  ><title>${SOURCE_META[s.srcId].label}: ${fmtNum(s.mw, 1)} MW (%${fmtNum(s.pct, 1)})</title></circle>
                `
                )
                .join("")}
            </svg>
            <div class="donut-center">
              <strong>${fmtNum(p.totalMW, 0)}</strong>
              <span>MW Toplam</span>
            </div>
          </div>

          <div class="breakdown-list">
            ${donutSegments
              .map(
                (s) => `
              <div class="breakdown-item">
                <div class="breakdown-row">
                  <span class="breakdown-name">
                    <span style="width:8px;height:8px;border-radius:50%;background:${s.color};display:inline-block"></span>
                    ${SOURCE_META[s.srcId].short}
                  </span>
                  <span class="breakdown-val">${fmtNum(s.mw, 1)} MW (%${fmtNum(s.pct, 1)})</span>
                </div>
                <div class="breakdown-track">
                  <div class="breakdown-fill" style="background:${s.color}" data-target-width="${Math.max(2, s.pct).toFixed(1)}%"></div>
                </div>
              </div>
            `
              )
              .join("")}
          </div>
        </div>
      </div>

      <div class="section-card stagger-block stagger-4">
        <h3 class="section-card-title">
          <span>Öne Çıkan Santraller &amp; Tesisler</span>
          <span style="font-size:0.74rem;color:var(--text-muted)">${p.plants.length} ana odak</span>
        </h3>
        <div class="plants-list">
          ${p.plants
            .map((pl) => {
              const pColor = SOURCE_META[pl.type]?.color || "#F59E0B";
              const pShort = SOURCE_META[pl.type]?.short || pl.type;
              return `
                <article class="plant-card" style="--plant-color:${pColor}">
                  <div class="plant-top">
                    <div class="plant-name">${pl.name}</div>
                    <span class="plant-mw">${fmtNum(pl.mw, 0)} MW</span>
                  </div>
                  <div class="plant-meta">${pShort} · 📍 ${pl.loc}</div>
                  <p class="plant-note">${pl.note}</p>
                </article>
              `;
            })
            .join("")}
        </div>
      </div>

      <div class="geo-sust-grid stagger-block stagger-5">
        <div class="note-box">
          <h4>🌍 Fiziki Coğrafya &amp; Kaynak Analizi</h4>
          <p>${p.geographyNote}</p>
        </div>
        <div class="note-box">
          <h4>🌱 Sürdürülebilirlik &amp; Çevresel Etki Notu</h4>
          <p>${p.sustainabilityNote}</p>
        </div>
      </div>

      ${
        domSourceData
          ? `
        <div class="section-card stagger-block stagger-6">
          <h3 class="section-card-title">
            <span>Baskın Kaynak (${domMeta.short}): Avantaj &amp; Dezavantaj</span>
            <button type="button" class="link-btn" id="btn-open-sources-tab">Tümünü Gör →</button>
          </h3>
          <div class="pros-cons-mini">
            <div class="mini-col mini-col--pro">
              <h5>Avantajlar</h5>
              <ul>
                ${domSourceData.advantages.slice(0, 3).map((a) => `<li>${a}</li>`).join("")}
              </ul>
            </div>
            <div class="mini-col mini-col--con">
              <h5>Dezavantajlar</h5>
              <ul>
                ${domSourceData.disadvantages.slice(0, 3).map((d) => `<li>${d}</li>`).join("")}
              </ul>
            </div>
          </div>
        </div>
      `
          : ""
      }
    `;

    // Sayı ve grafik animasyonlarını bir sonraki karede tetikle
    animateValue(document.getElementById("kpi-total-mw"), p.totalMW, { decimals: 1, suffix: " MW" });
    animateValue(document.getElementById("kpi-ren-share"), p.renewableShare, { decimals: 1, prefix: "%" });
    animateValue(document.getElementById("kpi-unlic-solar"), p.unlicensedSolarMW, { decimals: 1, suffix: " MW" });
    animateValue(document.getElementById("kpi-sust-score"), p.sustainabilityScore, { decimals: 0, suffix: "/100" });

    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        detailPanelEl.querySelectorAll(".donut-segment").forEach((seg) => {
          seg.setAttribute("stroke-dasharray", seg.getAttribute("data-target-dash"));
        });
        detailPanelEl.querySelectorAll(".breakdown-fill").forEach((bar) => {
          bar.style.width = bar.getAttribute("data-target-width");
        });
      });
    });

    // Panel İçi Butonlar
    document.getElementById("btn-back-overview")?.addEventListener("click", () => {
      state.selectedProvince = null;
      updateMapVisuals();
      renderOverviewPanel();
      resetMapZoom();
      syncUrlState();
    });

    document.getElementById("btn-send-compare")?.addEventListener("click", () => {
      state.compareA = p.name;
      if (state.compareB === p.name) {
        state.compareB = p.name === "İzmir" ? "Konya" : "İzmir";
      }
      document.getElementById("compare-select-a").value = state.compareA;
      document.getElementById("compare-select-b").value = state.compareB;
      switchView("compare");
    });

    document.getElementById("btn-open-sources-tab")?.addEventListener("click", () => {
      switchView("sources");
    });

    detailPanelEl.scrollTo({ top: 0, behavior: "smooth" });
  }

  function selectProvince(name, shouldFocusMap = false) {
    const p = provinceMap.get(name);
    if (!p) return;
    state._suppressTooltipUntil = Date.now() + 250;
    if (tooltipEl) tooltipEl.hidden = true;
    state.selectedProvince = name;
    updateMapVisuals();
    renderProvinceDetail(p);
    if (shouldFocusMap) {
      focusOnProvince(p);
    }
    if (window.innerWidth <= 1180 && detailPanelEl) {
      detailPanelEl.scrollIntoView({ behavior: "smooth", block: "start" });
    }
    syncUrlState();
  }

  // Filtreler ve Arama
  function setSourceFilter(src) {
    state.sourceFilter = src;
    document.querySelectorAll(".source-pill").forEach((btn) => {
      btn.classList.toggle("is-active", btn.getAttribute("data-source") === src);
    });
    updateMapVisuals();
  }

  function initSearch() {
    searchInput.addEventListener("input", () => {
      const q = normalizeTr(searchInput.value.trim());
      if (!q) {
        searchDropdown.hidden = true;
        searchDropdown.innerHTML = "";
        searchInput.setAttribute("aria-expanded", "false");
        return;
      }

      const matches = [];
      ATLAS.provinces.forEach((p) => {
        const nameMatch = normalizeTr(p.name).includes(q) || p.plate === q;
        const matchedPlant = p.plants.find((pl) => normalizeTr(pl.name).includes(q) || normalizeTr(pl.loc).includes(q));
        if (nameMatch || matchedPlant) {
          matches.push({
            province: p,
            sub: matchedPlant ? `Santral: ${matchedPlant.name} (${fmtNum(matchedPlant.mw, 0)} MW)` : `${p.region} · ${fmtNum(p.totalMW, 0)} MW`,
          });
        }
      });

      if (matches.length === 0) {
        searchDropdown.innerHTML = `<div class="search-item"><span class="search-item-sub">Eşleşen il veya santral bulunamadı.</span></div>`;
        searchDropdown.hidden = false;
        searchInput.setAttribute("aria-expanded", "true");
        return;
      }

      searchDropdown.innerHTML = matches
        .slice(0, 12)
        .map(
          (m) => `
          <button type="button" class="search-item" data-pick="${m.province.name}">
            <span><strong>${m.province.name}</strong> <small style="color:var(--text-muted)">(${m.province.plate})</small></span>
            <span class="search-item-sub">${m.sub}</span>
          </button>
        `
        )
        .join("");
      searchDropdown.hidden = false;
      searchInput.setAttribute("aria-expanded", "true");

      searchDropdown.querySelectorAll("[data-pick]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const name = btn.getAttribute("data-pick");
          searchInput.value = name;
          searchDropdown.hidden = true;
          searchInput.setAttribute("aria-expanded", "false");
          selectProvince(name, true);
        });
      });
    });

    document.addEventListener("click", (ev) => {
      if (!ev.target.closest(".search-wrap")) {
        searchDropdown.hidden = true;
        searchInput.setAttribute("aria-expanded", "false");
      }
    });
  }

  // SEKME 2: Kaynak Avantaj-Dezavantaj Kartları ve Matris
  function renderSourcesView() {
    const grid = document.getElementById("sources-grid");
    const table = document.getElementById("sources-matrix-table");
    if (!grid || !table) return;

    const orderedKeys = ["hydro", "solar", "gas", "coal", "wind", "biomass", "geothermal", "nuclear"];
    grid.innerHTML = orderedKeys
      .map((key) => {
        const s = ATLAS.energySources[key];
        return `
          <article class="source-detail-card" style="--src-color:${s.color}">
            <div class="source-card-top">
              <div>
                <h3>${s.name}</h3>
                <span style="font-size:0.78rem;color:var(--text-muted)">Şebeke Rolü: ${s.gridRole}</span>
              </div>
              <span class="dominant-tag" style="color:${s.color}">%${fmtNum(s.sharePct, 1)} Pay</span>
            </div>

            <div class="source-stats-row">
              <div class="stat-pill">Kurulu Güç: <strong>${fmtNum(s.capacityMW)} MW</strong></div>
              <div class="stat-pill">Santral: <strong>${fmtNum(s.plantCount)}</strong></div>
              <div class="stat-pill">Kapasite Faktörü: <strong>${s.capacityFactor}</strong></div>
              <div class="stat-pill">Emisyon: <strong>${s.lifecycleEmission}</strong></div>
            </div>

            <div class="source-geo-note">
              <strong>Coğrafi Dağılım İlkeleri:</strong> ${s.geographyPrinciples}
            </div>

            <div class="pro-con-columns">
              <div class="pro-list-box">
                <h4>✓ Avantajlar</h4>
                <ul>${s.advantages.map((a) => `<li>${a}</li>`).join("")}</ul>
              </div>
              <div class="con-list-box">
                <h4>⚠ Dezavantajlar &amp; Kısıtlar</h4>
                <ul>${s.disadvantages.map((d) => `<li>${d}</li>`).join("")}</ul>
              </div>
            </div>

            <div class="leader-chips">
              <span style="font-size:0.76rem;color:var(--text-muted);font-weight:600">Öne Çıkan İller:</span>
              ${s.topProvinces
                .map(
                  (prov) =>
                    `<button type="button" class="leader-chip" data-jump-province="${prov}">${prov}</button>`
                )
                .join("")}
            </div>
          </article>
        `;
      })
      .join("");

    grid.querySelectorAll("[data-jump-province]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const prov = btn.getAttribute("data-jump-province");
        switchView("map");
        selectProvince(prov, true);
      });
    });

    table.innerHTML = `
      <thead>
        <tr>
          <th>Enerji Kaynağı</th>
          <th>Kurulu Güç (MW)</th>
          <th>Pay (%)</th>
          <th>Santral Adedi</th>
          <th>Kapasite Faktörü</th>
          <th>Yaşam Döngüsü Emisyonu</th>
          <th>Şebeke Rolü</th>
        </tr>
      </thead>
      <tbody>
        ${orderedKeys
          .map((key) => {
            const s = ATLAS.energySources[key];
            return `
              <tr>
                <td><strong style="color:${s.color}">${s.name}</strong></td>
                <td>${fmtNum(s.capacityMW)} MW</td>
                <td>%${fmtNum(s.sharePct, 1)}</td>
                <td>${fmtNum(s.plantCount)}</td>
                <td>${s.capacityFactor}</td>
                <td>${s.lifecycleEmission}</td>
                <td>${s.gridRole}</td>
              </tr>
            `;
          })
          .join("")}
      </tbody>
    `;
  }

  // SEKME 3: İki İli Karşılaştır
  function initCompareView() {
    const selA = document.getElementById("compare-select-a");
    const selB = document.getElementById("compare-select-b");
    const sortedProvs = [...ATLAS.provinces].sort((a, b) => a.name.localeCompare(b.name, "tr"));

    const opts = sortedProvs
      .map((p) => `<option value="${p.name}">${p.name} (${p.plate}) — ${fmtNum(p.totalMW, 0)} MW</option>`)
      .join("");

    selA.innerHTML = opts;
    selB.innerHTML = opts;
    selA.value = state.compareA;
    selB.value = state.compareB;

    selA.addEventListener("change", () => {
      state.compareA = selA.value;
      renderCompareCards();
      syncUrlState();
    });
    selB.addEventListener("change", () => {
      state.compareB = selB.value;
      renderCompareCards();
      syncUrlState();
    });

    document.querySelectorAll(".preset-btn[data-a]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.compareA = btn.getAttribute("data-a");
        state.compareB = btn.getAttribute("data-b");
        selA.value = state.compareA;
        selB.value = state.compareB;
        renderCompareCards();
        syncUrlState();
      });
    });

    renderCompareCards();
  }

  function renderCompareCards() {
    const container = document.getElementById("compare-results");
    if (!container) return;

    const pA = provinceMap.get(state.compareA);
    const pB = provinceMap.get(state.compareB);
    if (!pA || !pB) return;

    const maxTotal = Math.max(pA.totalMW, pB.totalMW, 1);

    function cardHtml(p, other) {
      const dm = SOURCE_META[p.dominantSource];
      const entries = Object.entries(p.breakdown)
        .filter(([, mw]) => mw > 0)
        .sort((a, b) => b[1] - a[1]);

      const diffMW = p.totalMW - other.totalMW;
      const diffLabel =
        diffMW > 0
          ? `<span style="color:#10B981">+${fmtNum(diffMW, 0)} MW daha yüksek</span>`
          : diffMW < 0
          ? `<span style="color:var(--text-muted)">${fmtNum(Math.abs(diffMW), 0)} MW daha düşük</span>`
          : `Eşit kurulu güç`;

      return `
        <article class="compare-card">
          <div class="province-header">
            <div class="province-title-row">
              <div class="plate-badge">${p.plate}</div>
              <div>
                <h3 class="province-name">${p.name}</h3>
                <div class="province-region-meta">
                  <span>${p.region}</span> · <span style="color:${dm.color};font-weight:700">Baskın: ${dm.short}</span>
                </div>
              </div>
            </div>
            <button type="button" class="panel-action-btn" data-open-on-map="${p.name}">Haritada Göster</button>
          </div>

          <div class="kpi-grid">
            <div class="kpi-card">
              <span class="kpi-label">Toplam Kurulu Güç</span>
              <strong class="kpi-value">${fmtNum(p.totalMW, 1)} MW</strong>
              <span class="kpi-sub">${diffLabel}</span>
            </div>
            <div class="kpi-card">
              <span class="kpi-label">Yenilenebilir Payı</span>
              <strong class="kpi-value" style="color:${getRenewableColor(p.renewableShare)}">%${fmtNum(p.renewableShare, 1)}</strong>
              <span class="kpi-sub">${fmtNum(p.renewableMW, 1)} MW temiz güç</span>
            </div>
            <div class="kpi-card">
              <span class="kpi-label">Sürdürülebilirlik</span>
              <strong class="kpi-value" style="color:${getSustainabilityColor(p.sustainabilityScore)}">${p.sustainabilityScore}/100</strong>
              <span class="kpi-sub">${p.carbonGrade}</span>
            </div>
            <div class="kpi-card">
              <span class="kpi-label">Lisanssız GES</span>
              <strong class="kpi-value" style="color:#F59E0B">${fmtNum(p.unlicensedSolarMW, 1)} MW</strong>
              <span class="kpi-sub">Dağıtık güneş</span>
            </div>
          </div>

          <div class="section-card">
            <h4 class="section-card-title">Kaynak Dağılımı (Ortak Ölçekte)</h4>
            <div class="breakdown-list">
              ${entries
                .map(([srcId, mw]) => {
                  const pctOfMax = (mw / maxTotal) * 100;
                  const pctLocal = (mw / Math.max(1, p.totalMW)) * 100;
                  return `
                    <div class="breakdown-item">
                      <div class="breakdown-row">
                        <span class="breakdown-name">${SOURCE_META[srcId].short}</span>
                        <span class="breakdown-val">${fmtNum(mw, 1)} MW (%${fmtNum(pctLocal, 1)})</span>
                      </div>
                      <div class="breakdown-track">
                        <div class="breakdown-fill" style="width:${Math.max(2, pctOfMax).toFixed(1)}%;background:${SOURCE_META[srcId].color}"></div>
                      </div>
                    </div>
                  `;
                })
                .join("")}
            </div>
          </div>

          <div class="section-card">
            <h4 class="section-card-title">Başlıca Santraller</h4>
            <div class="plants-list">
              ${p.plants
                .slice(0, 3)
                .map(
                  (pl) => `
                <div class="plant-card" style="--plant-color:${SOURCE_META[pl.type]?.color || "#F59E0B"}">
                  <div class="plant-top">
                    <span class="plant-name">${pl.name}</span>
                    <span class="plant-mw">${fmtNum(pl.mw, 0)} MW</span>
                  </div>
                  <div class="plant-meta">${SOURCE_META[pl.type]?.short} · ${pl.loc}</div>
                </div>
              `
                )
                .join("")}
            </div>
          </div>

          <div class="note-box">
            <h4>🌱 Sürdürülebilirlik Değerlendirmesi</h4>
            <p>${p.sustainabilityNote}</p>
          </div>
        </article>
      `;
    }

    container.innerHTML = cardHtml(pA, pB) + cardHtml(pB, pA);

    container.querySelectorAll("[data-open-on-map]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const name = btn.getAttribute("data-open-on-map");
        switchView("map");
        selectProvince(name, true);
      });
    });
  }

  // Sekme Geçişi
  function switchView(view) {
    state.activeView = view;
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      const isActive = btn.getAttribute("data-view") === view;
      btn.classList.toggle("is-active", isActive);
      btn.setAttribute("aria-selected", String(isActive));
    });
    document.getElementById("view-map").hidden = view !== "map";
    document.getElementById("view-sources").hidden = view !== "sources";
    document.getElementById("view-compare").hidden = view !== "compare";
    const headerMetricsEl = document.getElementById("header-metrics");
    if (headerMetricsEl) {
      headerMetricsEl.hidden = view !== "map";
    }
    const dsEl = document.getElementById("view-datasources");
    if (dsEl) {
      dsEl.hidden = view !== "datasources";
      if (view === "datasources" && typeof renderDataSourcesView === "function") {
        renderDataSourcesView();
      }
    }
    const titleEl = document.getElementById("app-title");
    const subEl = document.getElementById("app-subtitle");
    if (titleEl && subEl) {
      if (view === "map") {
        if (typeof updateHeaderForDomain === "function") {
          updateHeaderForDomain(state.activeDomain || "energy");
        }
      } else if (view === "sources") {
        titleEl.textContent = "Türkiye Enerji Kaynakları — Avantaj & Dezavantaj Rehberi";
        subEl.textContent = "Kaynak: T.C. Enerji ve Tabii Kaynaklar Bakanlığı (ETKB), TEİAŞ (Kasım 2026) & EPDK (Eylül 2026)";
      } else if (view === "compare") {
        titleEl.textContent = "Türkiye Coğrafya, Enerji ve Ekonomi Atlası";
        subEl.textContent = "81 İl Çok Sektörlü Karşılaştırma — Enerji, Nüfus, Tarım, Sanayi & Turizm";
      } else if (view === "datasources") {
        titleEl.textContent = "Türkiye Coğrafya, Enerji ve Ekonomi Atlası";
        subEl.textContent = "Resmî Kurum Veri Kaynakları, Güncellik Dönemleri & Bölgesel Veri Platformu (dakaveri.tr)";
      } else {
        titleEl.textContent = "Türkiye Coğrafya, Enerji ve Ekonomi Atlası";
        subEl.textContent = "81 İl · Enerji, Nüfus, Tarım, Sanayi & Turizm — Kaynak: ETKB, TEİAŞ, EPDK, TÜİK, STB (dakaveri.tr), TOB & KTB";
      }
    }
    syncUrlState();
  }

  // Olay Dinleyicileri
  function bindEvents() {
    // Harita il tıklama ve hover olayları (delegation + drag check)
    let isPointerDown = false;
    let didDrag = false;
    let startX = 0;
    let startY = 0;
    let startPanX = 0;
    let startPanY = 0;

    svgEl.addEventListener("pointerdown", (ev) => {
      if (ev.button !== 0) return;
      isPointerDown = true;
      didDrag = false;
      startX = ev.clientX;
      startY = ev.clientY;
      startPanX = state.panX;
      startPanY = state.panY;
      viewportEl.style.transition = "none";
    });

    window.addEventListener("pointermove", (ev) => {
      if (!isPointerDown) return;
      const dx = ev.clientX - startX;
      const dy = ev.clientY - startY;
      if (Math.hypot(dx, dy) > 5) {
        didDrag = true;
      }
      if (didDrag && state.zoom > 1) {
        const svgRect = svgEl.getBoundingClientRect();
        const scaleRatioX = 1000 / Math.max(1, svgRect.width);
        const scaleRatioY = 450 / Math.max(1, svgRect.height);
        state.panX = startPanX + dx * scaleRatioX;
        state.panY = startPanY + dy * scaleRatioY;
        clampPan();
        viewportEl.setAttribute(
          "transform",
          `translate(${state.panX.toFixed(1)}, ${state.panY.toFixed(1)}) scale(${state.zoom.toFixed(3)})`
        );
      }
    });

    window.addEventListener("pointerup", () => {
      isPointerDown = false;
    });

    svgEl.addEventListener(
      "wheel",
      (ev) => {
        ev.preventDefault();
        const rect = svgEl.getBoundingClientRect();
        const svgX = ((ev.clientX - rect.left) / rect.width) * 1000;
        const svgY = ((ev.clientY - rect.top) / rect.height) * 450;
        const factor = ev.deltaY < 0 ? 1.24 : 0.8;
        zoomBy(factor, svgX, svgY);
      },
      { passive: false }
    );

    provincesLayer.addEventListener("click", (ev) => {
      if (didDrag) return;
      const target = ev.target.closest("[data-province]");
      if (!target) return;
      selectProvince(target.getAttribute("data-province"), false);
    });

    provincesLayer.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        const target = ev.target.closest("[data-province]");
        if (!target) return;
        ev.preventDefault();
        selectProvince(target.getAttribute("data-province"), false);
      }
    });

    provincesLayer.addEventListener("mouseover", (ev) => {
      if (state._suppressTooltipUntil && Date.now() < state._suppressTooltipUntil) return;
      const target = ev.target.closest("[data-province]");
      if (!target) return;
      const p = provinceMap.get(target.getAttribute("data-province"));
      if (p) showProvinceTooltip(ev, p);
    });

    provincesLayer.addEventListener("mousemove", (ev) => {
      if (!tooltipEl.hidden) moveTooltip(ev);
    });

    provincesLayer.addEventListener("mouseleave", hideTooltip);

    // Zoom butonları
    document.getElementById("zoom-in").addEventListener("click", () => zoomBy(1.35));
    document.getElementById("zoom-out").addEventListener("click", () => zoomBy(0.74));
    document.getElementById("zoom-reset").addEventListener("click", resetMapZoom);

    // Filtreler (delegated — dinamik alan geçişlerini destekler)
    const sourceFilterStrip = document.getElementById("source-filter-strip");
    if (sourceFilterStrip) {
      sourceFilterStrip.addEventListener("click", (ev) => {
        const btn = ev.target.closest(".source-pill");
        if (!btn) return;
        const val = btn.getAttribute("data-source") || "all";
        if (state.activeDomain === "energy") {
          setSourceFilter(val);
        } else {
          setSectorFilter(val);
        }
      });
    }

    regionSelect.addEventListener("change", () => {
      state.regionFilter = regionSelect.value;
      updateMapVisuals();
      syncUrlState();
    });

    layerSelect.addEventListener("change", () => {
      state.layerMode = layerSelect.value;
      DOMAIN_LAYER_MEMORY[state.activeDomain] = layerSelect.value;
      if (state.activeDomain === "energy") {
        state.energyLayerMode = layerSelect.value;
      } else if (state.activeDomain === "agriculture") {
        syncAgriSubSwitchFromLayer(state.layerMode);
      }
      updateMapVisuals();
      syncUrlState();
    });

    megaPinsToggle.addEventListener("change", () => {
      state.showMegaPins = megaPinsToggle.checked;
      renderMegaPins();
    });

    // Tarım & Hayvancılık 3'lü Alt Geçişi
    const agriSubEl = document.getElementById("agri-subswitch");
    if (agriSubEl) {
      agriSubEl.addEventListener("click", (ev) => {
        const btn = ev.target.closest(".agri-sub-btn");
        if (!btn) return;
        const subMode = btn.getAttribute("data-agri-mode");
        if (subMode) setAgriSubMode(subMode);
      });
    }

    // Hızlı İl Seçimi Butonları (delegated)
    const quickProvincesEl = document.getElementById("quick-provinces");
    if (quickProvincesEl) {
      quickProvincesEl.addEventListener("click", (ev) => {
        const btn = ev.target.closest(".quick-btn");
        if (!btn) return;
        selectProvince(btn.getAttribute("data-province"), true);
      });
    }

    // Tematik Alan (Domain) Navigasyonu
    document.querySelectorAll(".domain-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const domain = btn.getAttribute("data-domain");
        if (domain) switchDomain(domain);
      });
    });

    const compareDomainTabs = document.getElementById("compare-domain-tabs");
    if (compareDomainTabs) {
      compareDomainTabs.addEventListener("click", (ev) => {
        const btn = ev.target.closest(".compare-domain-btn");
        if (!btn) return;
        const cdom = btn.getAttribute("data-cdomain") || "all";
        state.compareDomain = cdom;
        compareDomainTabs.querySelectorAll(".compare-domain-btn").forEach((b) => {
          const active = b.getAttribute("data-cdomain") === cdom;
          b.classList.toggle("is-active", active);
          b.setAttribute("aria-selected", active ? "true" : "false");
        });
        renderCompareCards();
        syncUrlState();
      });
    }

    // Paylaş / Bağlantıyı Kopyala butonları (delegated)
    document.addEventListener("click", (ev) => {
      const shareBtn = ev.target.closest("[data-share-url]");
      if (!shareBtn) return;
      copyCurrentUrl(shareBtn);
    });

    // Sekme Navigasyonu
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => switchView(btn.getAttribute("data-view")));
    });

    // Tema Değiştirici
    const themeToggle = document.getElementById("theme-toggle");
    const themeIcon = document.getElementById("theme-icon");
    const themeColorMeta = document.querySelector('meta[name="theme-color"]');
    themeToggle.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme") || "light";
      const next = current === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      themeIcon.textContent = next === "dark" ? "☀️" : "🌙";
      if (themeColorMeta) {
        themeColorMeta.setAttribute("content", next === "light" ? "#F1F5F9" : "#0B1118");
      }
    });
  }

  /* =====================================================================
     ÇOK SEKTÖRLÜ GENİŞLETME MODÜLÜ (NÜFUS · TARIM · SANAYİ · TURİZM)
     ===================================================================== */
  const SECT = window.TURKEY_SECTORAL_ATLAS || {
    provinces: {},
    dataSources: {},
    nationalSummaries: {},
    taxonomies: {},
  };

  const DOMAIN_LAYER_MEMORY = {
    energy: "dominant",
    population: "pop_density",
    agriculture: "agri_spec",
    industry: "ind_sege",
    tourism: "tour_type",
  };

  const DOMAIN_META = {
    energy: {
      id: "energy",
      short: "Enerji",
      icon: "⚡",
      title: "Türkiye Enerji Kaynakları ve Sürdürülebilirlik Atlası",
      accent: "#F59E0B",
      layers: [
        { value: "dominant", label: "Baskın Enerji Kaynağı" },
        { value: "capacity", label: "Kurulu Güç Yoğunluğu (MW)" },
        { value: "renewable", label: "Yenilenebilir Enerji Payı (%)" },
        { value: "sustainability", label: "Sürdürülebilirlik Skoru (0–100)" },
      ],
      quick: [
        ["İzmir", "İzmir (RES #1)"],
        ["Konya", "Konya (GES #1)"],
        ["Şanlıurfa", "Şanlıurfa (HES #1)"],
        ["Aydın", "Aydın (JES #1)"],
        ["Artvin", "Artvin (Çoruh HES)"],
        ["Zonguldak", "Zonguldak (Termik)"],
        ["Mersin", "Mersin (Akkuyu NGS)"],
        ["Adana", "Adana (Karma)"],
      ],
    },
    population: {
      id: "population",
      short: "Nüfus",
      icon: "👥",
      title: "Türkiye Nüfus, Yoğunluk ve Demografi Atlası",
      accent: "#38BDF8",
      layers: [
        { value: "pop_density", label: "Nüfus Yoğunluğu (kişi/km²)" },
        { value: "pop_total", label: "Toplam İl Nüfusu (2025)" },
        { value: "pop_growth", label: "Yıllık Nüfus Artış Hızı (‰)" },
        { value: "median_age", label: "Ortanca Yaş Profili (Yıl)" },
      ],
      pills: [
        { id: "all", label: "Tüm İller (81)" },
        { id: "mega", label: "1M+ Büyükşehirler", color: "#38BDF8" },
        { id: "growing", label: "Nüfusu Artanlar (‰ > 0)", color: "#22C55E" },
        { id: "young", label: "Genç Demografi (< 32 Yaş)", color: "#06B6D4" },
        { id: "dense", label: "Yüksek Yoğunluk (100+)", color: "#F59E0B" },
      ],
      quick: [
        ["İstanbul", "İstanbul (15,75M)"],
        ["Ankara", "Ankara (5,91M)"],
        ["İzmir", "İzmir (4,50M)"],
        ["Bursa", "Bursa (3,26M)"],
        ["Antalya", "Antalya (2,78M)"],
        ["Konya", "Konya (2,34M)"],
        ["Şanlıurfa", "Şanlıurfa (Ort. Yaş 21,6)"],
        ["Kocaeli", "Kocaeli (600 kişi/km²)"],
      ],
    },
    agriculture: {
      id: "agriculture",
      short: "Tarım",
      icon: "🌾",
      title: "Türkiye Tarım, Bitkisel Üretim ve Hayvancılık Atlası",
      accent: "#22C55E",
      layers: [
        { value: "agri_spec", label: "Tarımsal Uzmanlaşma Profili" },
        { value: "agri_area", label: "Bitkisel Üretim & Tarım Alanı (Hektar)" },
        { value: "agri_livestock", label: "Hayvancılık Yoğunluğu (Büyükbaş + Küçükbaş)" },
        { value: "agri_cattle", label: "Büyükbaş Hayvan Varlığı" },
        { value: "agri_small", label: "Küçükbaş Hayvan Varlığı" },
      ],
      pills: [
        { id: "all", label: "Tüm Tarım İlleri (81)" },
        { id: "grain", label: "Tahıl & Endüstri Bitkileri", color: "#EAB308" },
        { id: "orchard", label: "Meyvecilik & Bağcılık", color: "#84CC16" },
        { id: "greenhouse", label: "Örtü Altı & Turunçgil", color: "#10B981" },
        { id: "hazelnut_tea", label: "Fındık & Çay Kuşağı", color: "#16A34A" },
        { id: "livestock", label: "Mera & Hayvancılık", color: "#F59E0B" },
      ],
      quick: [
        ["Konya", "Konya (Tahıl #1)"],
        ["Şanlıurfa", "Şanlıurfa (GAP Pamuk/Buğday)"],
        ["Antalya", "Antalya (Örtü Altı #1)"],
        ["İzmir", "İzmir (Süt & Meyve)"],
        ["Adana", "Adana (Çukurova)"],
        ["Ordu", "Ordu (Fındık #1)"],
        ["Rize", "Rize (Çay #1)"],
        ["Van", "Van (Küçükbaş #1)"],
      ],
    },
    industry: {
      id: "industry",
      short: "Sanayi",
      icon: "🏭",
      title: "Türkiye Sanayi, OSB, GSYH ve İhracat Atlası",
      accent: "#06B6D4",
      layers: [
        { value: "ind_sege", label: "SEGE-2025 Gelişmişlik Kademesi" },
        { value: "ind_gdp", label: "Kişi Başına İl GSYH ($ · 2025)" },
        { value: "ind_export", label: "İl İhracat Hacmi (Milyon $)" },
        { value: "ind_osb", label: "OSB İstihdamı (Kişi)" },
      ],
      pills: [
        { id: "all", label: "Tüm İller (81)" },
        { id: "tier12", label: "1.–2. Kademe SEGE", color: "#06B6D4" },
        { id: "export1b", label: "1 Milyar $+ İhracatçı", color: "#10B981" },
        { id: "osb5", label: "5+ OSB Bulunan İller", color: "#38BDF8" },
        { id: "hightech", label: "Yüksek/Orta-Yüksek Tek. (%25+)", color: "#F59E0B" },
      ],
      quick: [
        ["İstanbul", "İstanbul (122,9 Milyar $)"],
        ["Kocaeli", "Kocaeli (32,1 Milyar $)"],
        ["Bursa", "Bursa (17 OSB)"],
        ["İzmir", "İzmir (14,1 Milyar $)"],
        ["Ankara", "Ankara (Savunma & Teknopark)"],
        ["Gaziantep", "Gaziantep (10,1 Milyar $)"],
        ["Tekirdağ", "Tekirdağ (11 OSB)"],
        ["Kayseri", "Kayseri (Mobilya & Çelik)"],
      ],
    },
    tourism: {
      id: "tourism",
      short: "Turizm",
      icon: "🏛️",
      title: "Türkiye Turizm, Konaklama ve Kültür Mirası Atlası",
      accent: "#F97316",
      layers: [
        { value: "tour_type", label: "Turizm Tipolojisi" },
        { value: "tour_nights", label: "Toplam Geceleme (2025 KTB)" },
        { value: "tour_foreign", label: "Yabancı Ziyaretçi Payı (%)" },
        { value: "tour_beds", label: "Bakanlık Belgeli Yatak Kapasitesi" },
      ],
      pills: [
        { id: "all", label: "Tüm Turizm İlleri (81)" },
        { id: "coastal", label: "Kıyı & Deniz Turizmi", color: "#0EA5E9" },
        { id: "culture", label: "Kültür, Tarih & UNESCO", color: "#F97316" },
        { id: "thermal", label: "Termal & Sağlık", color: "#10B981" },
        { id: "nature", label: "Doğa, Yayla & Kış", color: "#22C55E" },
        { id: "gastro", label: "Gastronomi & İnanç", color: "#EAB308" },
      ],
      quick: [
        ["Antalya", "Antalya (111,3M Geceleme)"],
        ["İstanbul", "İstanbul (40,1M Geceleme)"],
        ["Muğla", "Muğla (28,5M Geceleme)"],
        ["İzmir", "İzmir (Efes & Çeşme)"],
        ["Nevşehir", "Nevşehir (Kapadokya)"],
        ["Aydın", "Aydın (Kuşadası & Didim)"],
        ["Trabzon", "Trabzon (Uzungöl & Sümela)"],
        ["Şanlıurfa", "Şanlıurfa (Göbeklitepe)"],
      ],
    },
  };

  function esc(str) {
    return String(str == null ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtInt(n) {
    return Math.round(Number(n) || 0).toLocaleString("tr-TR");
  }

  function fmtDec(n, digits) {
    const d = digits == null ? 1 : digits;
    return (Number(n) || 0).toLocaleString("tr-TR", {
      minimumFractionDigits: d,
      maximumFractionDigits: d,
    });
  }

  function fmtSign(n, digits) {
    const val = Number(n) || 0;
    const prefix = val > 0 ? "+" : val < 0 ? "−" : "";
    return prefix + fmtDec(Math.abs(val), digits == null ? 1 : digits);
  }

  function hexToRgb(hex) {
    const h = hex.replace("#", "");
    return [
      parseInt(h.slice(0, 2), 16),
      parseInt(h.slice(2, 4), 16),
      parseInt(h.slice(4, 6), 16),
    ];
  }

  function lerpHex(hexA, hexB, t) {
    const clamped = Math.max(0, Math.min(1, t));
    const a = hexToRgb(hexA);
    const b = hexToRgb(hexB);
    const r = Math.round(a[0] + (b[0] - a[0]) * clamped);
    const g = Math.round(a[1] + (b[1] - a[1]) * clamped);
    const bl = Math.round(a[2] + (b[2] - a[2]) * clamped);
    return "#" + [r, g, bl].map((v) => v.toString(16).padStart(2, "0")).join("");
  }

  function rampColor(val, min, max, stops) {
    const span = max - min || 1;
    const t = Math.max(0, Math.min(1, (val - min) / span));
    const segs = stops.length - 1;
    const pos = t * segs;
    const idx = Math.min(segs - 1, Math.floor(pos));
    return lerpHex(stops[idx], stops[idx + 1], pos - idx);
  }

  function getSectProv(name) {
    return (SECT.provinces && SECT.provinces[name]) || null;
  }

  function matchesSectorFilter(name) {
    if (state.sectorFilter === "all") return true;
    const sp = getSectProv(name);
    if (!sp) return false;
    if (state.activeDomain === "population") {
      const pop = sp.population;
      if (state.sectorFilter === "mega") return pop.totalPopulation >= 1000000;
      if (state.sectorFilter === "growing") return pop.popGrowthRate > 0;
      if (state.sectorFilter === "young") return pop.medianAge < 32;
      if (state.sectorFilter === "dense") return pop.popDensity >= 100;
    } else if (state.activeDomain === "agriculture") {
      return sp.agriculture.specialization === state.sectorFilter;
    } else if (state.activeDomain === "industry") {
      const ind = sp.industry;
      if (state.sectorFilter === "tier12") return ind.segeTier <= 2;
      if (state.sectorFilter === "export1b") return ind.exportMillionUSD >= 1000;
      if (state.sectorFilter === "osb5") return ind.osbCount >= 5;
      if (state.sectorFilter === "hightech") return ind.highMedTechPct >= 25;
    } else if (state.activeDomain === "tourism") {
      return sp.tourism.tourismType === state.sectorFilter;
    }
    return true;
  }

  function getSectorProvinceFill(name) {
    const sp = getSectProv(name);
    if (!sp) return "#334155";
    const mode = state.layerMode;
    if (state.activeDomain === "population") {
      const pop = sp.population;
      if (mode === "pop_density") {
        const logV = Math.log10(Math.max(10, pop.popDensity));
        return rampColor(logV, 1.0, 3.48, ["#0F2942", "#0369A1", "#0EA5E9", "#7DD3FC"]);
      }
      if (mode === "pop_total") {
        const logV = Math.log10(Math.max(80000, pop.totalPopulation));
        return rampColor(logV, 4.9, 7.2, ["#0F2942", "#0284C7", "#38BDF8", "#BAE6FD"]);
      }
      if (mode === "pop_growth") {
        if (pop.popGrowthRate < -5) return "#EA580C";
        if (pop.popGrowthRate < 0) return "#F59E0B";
        if (pop.popGrowthRate < 8) return "#0EA5E9";
        return "#22C55E";
      }
      if (mode === "median_age") {
        if (pop.medianAge < 28) return "#22C55E";
        if (pop.medianAge < 34) return "#06B6D4";
        if (pop.medianAge < 39) return "#38BDF8";
        return "#F59E0B";
      }
    } else if (state.activeDomain === "agriculture") {
      const ag = sp.agriculture;
      if (mode === "agri_spec") {
        const tax = (SECT.taxonomies && SECT.taxonomies.agriSpec) || {};
        return (tax[ag.specialization] && tax[ag.specialization].color) || "#22C55E";
      }
      if (mode === "agri_area") {
        return rampColor(Math.sqrt(Math.max(0, ag.totalAgriAreaHa)), 100, 1356, ["#143322", "#15803D", "#22C55E", "#A3E635"]);
      }
      if (mode === "agri_livestock") {
        const lsu = (ag.cattleCount || 0) + (ag.smallRuminantCount || 0) * 0.1;
        return rampColor(Math.sqrt(Math.max(0, lsu)), 130, 1140, ["#241C12", "#B45309", "#F59E0B", "#FDE047"]);
      }
      if (mode === "agri_cattle") {
        return rampColor(Math.sqrt(Math.max(0, ag.cattleCount)), 70, 980, ["#112B26", "#0D9488", "#10B981", "#86EFAC"]);
      }
      if (mode === "agri_small") {
        return rampColor(Math.sqrt(Math.max(0, ag.smallRuminantCount)), 100, 1850, ["#1F2D18", "#65A30D", "#EAB308", "#FDE047"]);
      }
    } else if (state.activeDomain === "industry") {
      const ind = sp.industry;
      if (mode === "ind_sege") {
        const tiers = {
          1: "#06B6D4",
          2: "#0EA5E9",
          3: "#22C55E",
          4: "#EAB308",
          5: "#F97316",
          6: "#64748B",
        };
        return tiers[ind.segeTier] || "#64748B";
      }
      if (mode === "ind_gdp") {
        return rampColor(ind.gdpPerCapitaUSD, 6500, 29000, ["#1E293B", "#0284C7", "#06B6D4", "#34D399"]);
      }
      if (mode === "ind_export") {
        const logV = Math.log10(Math.max(1, ind.exportMillionUSD));
        return rampColor(logV, 0.5, 5.1, ["#162231", "#0E7490", "#06B6D4", "#67E8F9"]);
      }
      if (mode === "ind_osb") {
        const logV = Math.log10(Math.max(10, ind.osbEmployment + 10));
        return rampColor(logV, 1.0, 5.5, ["#1E293B", "#0284C7", "#22C55E", "#FACC15"]);
      }
    } else if (state.activeDomain === "tourism") {
      const t = sp.tourism;
      if (mode === "tour_type") {
        const tax = (SECT.taxonomies && SECT.taxonomies.tourismType) || {};
        return (tax[t.tourismType] && tax[t.tourismType].color) || "#F97316";
      }
      if (mode === "tour_nights") {
        const logV = Math.log10(Math.max(10000, t.totalNights));
        return rampColor(logV, 4.3, 8.05, ["#2A1C16", "#C2410C", "#F97316", "#FDE047"]);
      }
      if (mode === "tour_foreign") {
        return rampColor(t.foreignSharePct, 0, 85, ["#1E293B", "#0284C7", "#F97316", "#FB7185"]);
      }
      if (mode === "tour_beds") {
        const logV = Math.log10(Math.max(200, t.bedCapacity));
        return rampColor(logV, 2.3, 5.75, ["#261B15", "#EA580C", "#FB923C", "#FDE68A"]);
      }
    }
    return "#334155";
  }

  function renderSectorLegend() {
    if (!legendItemsEl) return;
    const dom = state.activeDomain;
    const mode = state.layerMode;
    let items = [];

    if (dom === "population") {
      if (mode === "pop_growth") {
        items = [
          ["#EA580C", "Azalan (< −‰5)"],
          ["#F59E0B", "Hafif Azalış (−‰5–0)"],
          ["#0EA5E9", "Ilımlı Artış (0–‰8)"],
          ["#22C55E", "Hızlı Artış (> ‰8)"],
        ];
      } else if (mode === "median_age") {
        items = [
          ["#22C55E", "Çok Genç (< 28 yaş)"],
          ["#06B6D4", "Genç-Orta (28–34)"],
          ["#38BDF8", "Olgun (34–39)"],
          ["#F59E0B", "Yaşlı Profil (39+)"],
        ];
      } else {
        items = [
          ["#0F2942", "Düşük"],
          ["#0284C7", "Orta"],
          ["#38BDF8", "Yüksek"],
          ["#BAE6FD", "Çok Yüksek"],
        ];
      }
    } else if (dom === "agriculture") {
      if (mode === "agri_spec") {
        const tax = (SECT.taxonomies && SECT.taxonomies.agriSpec) || {};
        items = Object.values(tax).map((x) => [x.color, x.label]);
      } else if (mode === "agri_livestock") {
        items = [
          ["#241C12", "Düşük Yoğunluk"],
          ["#B45309", "Orta Varlık"],
          ["#F59E0B", "Yüksek Yoğunluk"],
          ["#FDE047", "Hayvancılık Liderleri"],
        ];
      } else if (mode === "agri_cattle") {
        items = [
          ["#112B26", "Düşük Büyükbaş"],
          ["#0D9488", "Orta"],
          ["#10B981", "Yüksek"],
          ["#86EFAC", "Büyükbaş Liderleri"],
        ];
      } else if (mode === "agri_small") {
        items = [
          ["#1F2D18", "Düşük Küçükbaş"],
          ["#65A30D", "Orta"],
          ["#EAB308", "Yüksek"],
          ["#FDE047", "Küçükbaş Liderleri"],
        ];
      } else {
        items = [
          ["#143322", "Düşük Alan"],
          ["#15803D", "Orta Ölçek"],
          ["#22C55E", "Yüksek Üretim"],
          ["#A3E635", "Lider Tarım İlleri"],
        ];
      }
    } else if (dom === "industry") {
      if (mode === "ind_sege") {
        items = [
          ["#06B6D4", "1. Kademe SEGE"],
          ["#0EA5E9", "2. Kademe"],
          ["#22C55E", "3. Kademe"],
          ["#EAB308", "4. Kademe"],
          ["#F97316", "5. Kademe"],
          ["#64748B", "6. Kademe"],
        ];
      } else {
        items = [
          ["#1E293B", "Gelişmekte"],
          ["#0284C7", "Orta Ölçek"],
          ["#06B6D4", "Güçlü Sanayi"],
          ["#34D399", "Zirve Merkezler"],
        ];
      }
    } else if (dom === "tourism") {
      if (mode === "tour_type") {
        const tax = (SECT.taxonomies && SECT.taxonomies.tourismType) || {};
        items = Object.values(tax).map((x) => [x.color, x.label]);
      } else {
        items = [
          ["#2A1C16", "Yerel / Gelişen"],
          ["#C2410C", "Bölgesel Çekim"],
          ["#F97316", "Yüksek Hacim"],
          ["#FDE047", "Turizm Başkentleri"],
        ];
      }
    }

    legendItemsEl.innerHTML = items
      .map(
        ([color, text]) =>
          `<span class="legend-item"><span class="legend-swatch" style="background:${color}"></span>${esc(text)}</span>`
      )
      .join("");
    updateLayerInfoContent();
  }

  // Orijinal Enerji fonksiyonlarını koruyarak Sarmala (Zero-Regression)
  const origUpdateMapVisuals = updateMapVisuals;
  const origRenderLegend = renderLegend;
  const origRenderNationalBar = renderNationalBar;
  const origShowProvinceTooltip = showProvinceTooltip;
  const origRenderOverviewPanel = renderOverviewPanel;
  const origRenderProvinceDetail = renderProvinceDetail;
  const origSelectProvince = selectProvince;
  const origRenderCompareCards = renderCompareCards;

  updateMapVisuals = function () {
    if (state.activeDomain === "energy") {
      document.querySelectorAll("#provinces-layer .province-path").forEach((el) => {
        el.style.removeProperty("fill");
      });
      origUpdateMapVisuals();
      return;
    }

    let visibleCount = 0;
    document.querySelectorAll("#provinces-layer .province-path").forEach((el) => {
      const name = el.getAttribute("data-province");
      const p = provinceMap.get(name);
      const regionOk = state.regionFilter === "all" || (p && p.region === state.regionFilter);
      const filterOk = matchesSectorFilter(name);
      const match = regionOk && filterOk;
      if (match) visibleCount += 1;

      const color = getSectorProvinceFill(name);
      el.setAttribute("fill", color);
      el.style.fill = color;
      el.classList.toggle("is-dimmed", !match);
      el.classList.toggle("is-selected", state.selectedProvince === name);
    });

    document.querySelectorAll("#labels-layer .province-label").forEach((lbl) => {
      const name = lbl.getAttribute("data-province");
      const p = provinceMap.get(name);
      const regionOk = state.regionFilter === "all" || (p && p.region === state.regionFilter);
      const match = regionOk && matchesSectorFilter(name);
      lbl.classList.toggle("is-dimmed", !match);
      lbl.classList.toggle("is-selected", state.selectedProvince === name);
    });

    const badge = document.getElementById("map-status-badge");
    if (badge) {
      const meta = DOMAIN_META[state.activeDomain];
      badge.textContent = `${meta.icon} ${visibleCount} İl Gösteriliyor · ${meta.short} Katmanı`;
    }
    renderSectorLegend();
  };

  renderLegend = function () {
    if (state.activeDomain === "energy") {
      origRenderLegend();
      updateLayerInfoContent();
      return;
    }
    renderSectorLegend();
  };

  renderNationalBar = function () {
    const titleEl = document.getElementById("national-bar-title");
    const subEl = document.getElementById("national-bar-sub");
    const barEl = document.getElementById("national-stacked-bar");
    const quickEl = document.getElementById("quick-provinces");
    const dom = state.activeDomain;

    if (quickEl && DOMAIN_META[dom]) {
      const btns = DOMAIN_META[dom].quick
        .map(([prov, lbl]) => `<button type="button" class="quick-btn" data-province="${esc(prov)}">${esc(lbl)}</button>`)
        .join("");
      quickEl.innerHTML = `<span class="quick-label">Öne Çıkan İller:</span>${btns}`;
    }

    if (dom === "energy") {
      if (titleEl) titleEl.textContent = "Türkiye Elektrik Kurulu Güç Dağılımı — 128.560 MW (TEİAŞ Kasım 2026)";
      if (subEl) subEl.textContent = "2025 Üretim Payı (ETKB): %33,3 Kömür · %22,3 Doğal Gaz · %15,7 Hidrolik · %11,9 Güneş · %10,8 Rüzgâr · %3,1 Jeotermal";
      origRenderNationalBar();
      return;
    }

    const ns = SECT.nationalSummaries || {};
    const allProvs = Object.values(SECT.provinces || {});
    let segments = [];

    if (dom === "population") {
      const pop = ns.population || {};
      if (titleEl) titleEl.textContent = `Türkiye Nüfus Profili — ${fmtInt(pop.totalPopulation || 86092168)} Kişi (TÜİK 2025 ADNKS)`;
      if (subEl) subEl.textContent = `Ortanca Yaş: ${fmtDec(pop.medianAge || 34.9)} · Yıllık Artış: ‰${fmtDec(pop.annualGrowthPerThousand || 5.0)} · Kentsel Nüfus: %${fmtDec(pop.urbanRatePct || 93.6)} · Çalışma Çağı: %${fmtDec(pop.workingAgePct || 68.5)}`;
      let densePop = 0;
      let midPop = 0;
      let ruralPop = 0;
      allProvs.forEach((sp) => {
        const tp = sp.population.totalPopulation;
        densePop += (tp * sp.population.urbanDensePct) / 100;
        midPop += (tp * sp.population.urbanMidPct) / 100;
        ruralPop += (tp * sp.population.ruralPct) / 100;
      });
      const tot = densePop + midPop + ruralPop || 1;
      segments = [
        { label: "Yoğun Kent (%)", pct: (densePop / tot) * 100, color: "#0284C7" },
        { label: "Orta Yoğun Kent (%)", pct: (midPop / tot) * 100, color: "#38BDF8" },
        { label: "Kır & Belde (%)", pct: (ruralPop / tot) * 100, color: "#22C55E" },
      ];
    } else if (dom === "agriculture") {
      const ag = ns.agriculture || {};
      if (titleEl) titleEl.textContent = `Türkiye Tarımsal Yapı — ${fmtInt(ag.totalAgriAreaHa || 23183035)} Hektar İşlenen Alan (TÜİK & TOB 2025)`;
      if (subEl) subEl.textContent = `Büyükbaş: ${fmtInt(ag.totalCattle || 17708985)} · Küçükbaş: ${fmtInt(ag.totalSmallRuminant || 57874318)} · Kaynak: TÜİK Bitkisel/Hayvansal Üretim & Bölgesel Veri`;
      let field = 0;
      let orchard = 0;
      let veg = 0;
      let fallow = 0;
      allProvs.forEach((sp) => {
        field += sp.agriculture.fieldAreaHa;
        orchard += sp.agriculture.orchardAreaHa;
        veg += sp.agriculture.vegetableAreaHa;
        fallow += sp.agriculture.fallowAreaHa;
      });
      const tot = field + orchard + veg + fallow || 1;
      segments = [
        { label: "Tarla Bitkileri", pct: (field / tot) * 100, color: "#EAB308" },
        { label: "Meyve, Zeytin & Bağ", pct: (orchard / tot) * 100, color: "#22C55E" },
        { label: "Sebze & Örtü Altı", pct: (veg / tot) * 100, color: "#10B981" },
        { label: "Nadas Alanı", pct: (fallow / tot) * 100, color: "#64748B" },
      ];
    } else if (dom === "industry") {
      const ind = ns.industry || {};
      if (titleEl) titleEl.textContent = `Türkiye Sanayi & Ekonomi — Kişi Başı ${fmtInt(ind.gdpPerCapitaUSD || 18103)} $ GSYH · ${fmtDec(ind.totalExportBillionUSD || 273.4)} Milyar $ İhracat`;
      if (subEl) subEl.textContent = `81 İlde ${fmtInt(ind.totalOSBCount || 371)} OSB · Kişi Başı GSYH: ${fmtInt(ind.gdpPerCapitaTL || 714682)} TL (TÜİK 2025 İl GSYH, STB & Bölgesel Veri Platformu)`;
      const sorted = allProvs.slice().sort((a, b) => b.industry.exportMillionUSD - a.industry.exportMillionUSD);
      const totExp = sorted.reduce((acc, s) => acc + s.industry.exportMillionUSD, 0) || 1;
      const top5Colors = ["#06B6D4", "#0EA5E9", "#22C55E", "#38BDF8", "#F59E0B"];
      let topSum = 0;
      segments = sorted.slice(0, 5).map((sp, i) => {
        topSum += sp.industry.exportMillionUSD;
        return {
          label: `${sp.name} İhracat Payı`,
          pct: (sp.industry.exportMillionUSD / totExp) * 100,
          color: top5Colors[i],
        };
      });
      segments.push({
        label: "Diğer 76 İl Toplamı",
        pct: ((totExp - topSum) / totExp) * 100,
        color: "#475569",
      });
    } else if (dom === "tourism") {
      const tr = ns.tourism || {};
      if (titleEl) titleEl.textContent = `Türkiye Turizm & Konaklama — ${fmtDec((tr.totalTrackedNights || 252323483) / 1e6)} Milyon Geceleme · 1,94 Milyon Belgeli Yatak`;
      if (subEl) subEl.textContent = "KTB YİGM 2025 Konaklama İstatistikleri, TÜİK & Bölgesel Veri Platformu (dakaveri.tr)";
      let fNights = 0;
      let dNights = 0;
      allProvs.forEach((sp) => {
        fNights += (sp.tourism.totalNights * sp.tourism.foreignSharePct) / 100;
        dNights += (sp.tourism.totalNights * sp.tourism.domesticSharePct) / 100;
      });
      const tot = fNights + dNights || 1;
      segments = [
        { label: "Yabancı Ziyaretçi Gecelemesi", pct: (fNights / tot) * 100, color: "#F97316" },
        { label: "Yerli Ziyaretçi Gecelemesi", pct: (dNights / tot) * 100, color: "#38BDF8" },
      ];
    }

    if (barEl) {
      barEl.innerHTML = segments
        .map(
          (s) =>
            `<div class="stacked-seg" style="width:${s.pct.toFixed(2)}%;background:${s.color}" title="${esc(s.label)}: %${fmtDec(s.pct)}"></div>`
        )
        .join("");
    }
  };

  showProvinceTooltip = function (ev, p) {
    if (state.activeDomain === "energy") {
      origShowProvinceTooltip(ev, p);
      return;
    }
    const sp = getSectProv(p.name);
    if (!sp) return;
    let rowsHtml = "";
    if (state.activeDomain === "population") {
      const pop = sp.population;
      rowsHtml = `
        <div class="tooltip-row"><span>2025 Nüfus:</span><strong>${fmtInt(pop.totalPopulation)}</strong></div>
        <div class="tooltip-row"><span>Yoğunluk:</span><strong>${fmtInt(pop.popDensity)} kişi/km²</strong></div>
        <div class="tooltip-row"><span>Artış / Ort. Yaş:</span><strong>‰${fmtSign(pop.popGrowthRate)} · ${fmtDec(pop.medianAge)}</strong></div>
      `;
    } else if (state.activeDomain === "agriculture") {
      const ag = sp.agriculture;
      const specLabel = (SECT.taxonomies.agriSpec[ag.specialization] || {}).label || "Karma";
      rowsHtml = `
        <div class="tooltip-row"><span>Tarım Alanı:</span><strong>${fmtInt(ag.totalAgriAreaHa)} ha</strong></div>
        <div class="tooltip-row"><span>Büyükbaş / Küçükbaş:</span><strong>${fmtInt(ag.cattleCount)} / ${fmtInt(ag.smallRuminantCount)}</strong></div>
        <div class="tooltip-row"><span>Uzmanlaşma:</span><strong>${esc(specLabel)}</strong></div>
      `;
    } else if (state.activeDomain === "industry") {
      const ind = sp.industry;
      rowsHtml = `
        <div class="tooltip-row"><span>Kişi Başı GSYH:</span><strong>${fmtInt(ind.gdpPerCapitaUSD)} $</strong></div>
        <div class="tooltip-row"><span>İhracat / OSB:</span><strong>${fmtDec(ind.exportMillionUSD)}M $ · ${ind.osbCount} OSB</strong></div>
        <div class="tooltip-row"><span>SEGE-2025:</span><strong>${ind.segeRank}. Sıra (${ind.segeTier}. Kademe)</strong></div>
      `;
    } else if (state.activeDomain === "tourism") {
      const t = sp.tourism;
      const tLabel = (SECT.taxonomies.tourismType[t.tourismType] || {}).label || "Turizm";
      rowsHtml = `
        <div class="tooltip-row"><span>Toplam Geceleme:</span><strong>${fmtInt(t.totalNights)}</strong></div>
        <div class="tooltip-row"><span>Yabancı / Doluluk:</span><strong>%${fmtDec(t.foreignSharePct)} · %${fmtDec(t.occupancyPct)}</strong></div>
        <div class="tooltip-row"><span>Tipoloji:</span><strong>${esc(tLabel)}</strong></div>
      `;
    }

    tooltipEl.innerHTML = `
      <div class="tooltip-head">
        <span class="tooltip-title">${esc(p.name)}</span>
        <span class="tooltip-plate">${esc(p.plate)}</span>
      </div>
      <div class="tooltip-rows">${rowsHtml}</div>
    `;
    tooltipEl.hidden = false;
    moveTooltip(ev);
  };

  function buildCitationCard(domainKey) {
    const ds = (SECT.dataSources && SECT.dataSources[domainKey]) || {};
    const insts = (ds.institutions || []).slice(0, 3).join(" · ");
    return `
      <div class="source-citation-card stagger-block stagger-6">
        <strong>Resmî Veri Kaynağı · ${esc(ds.period || "2025–2026")}</strong>
        <p>${esc(insts || "TÜİK & Sanayi ve Teknoloji Bakanlığı Bölgesel Veri Platformu (dakaveri.tr)")}</p>
      </div>
    `;
  }

  function buildPanelSubtabsHtml() {
    const tabs = [
      ["energy", "⚡ Enerji"],
      ["population", "👥 Nüfus"],
      ["agriculture", "🌾 Tarım"],
      ["industry", "🏭 Sanayi"],
      ["tourism", "🏛️ Turizm"],
    ];
    return `
      <div class="panel-subtabs" role="tablist" aria-label="İl Sektör Sekmeleri">
        ${tabs
          .map(([id, label]) => {
            const active = state.panelDomain === id;
            return `<button type="button" class="panel-subtab-btn${active ? " is-active" : ""}" data-subtab="${id}" role="tab" aria-selected="${active}">${label}</button>`;
          })
          .join("")}
      </div>
    `;
  }

  function bindPanelSubtabs(panelEl, provinceObj) {
    panelEl.querySelectorAll(".panel-subtab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const sub = btn.getAttribute("data-subtab");
        if (sub && sub !== state.panelDomain) {
          state.panelDomain = sub;
          renderProvinceDetail(provinceObj);
          if (typeof renderCrossAnalysisDrawer === "function") {
            renderCrossAnalysisDrawer();
          }
        }
      });
    });
  }

  function buildDonutCardHtml(title, centerBig, centerSub, items) {
    const r = 38;
    const C = 2 * Math.PI * r;
    const total = items.reduce((a, b) => a + Math.max(0, b.val), 0) || 1;
    let offset = 0;

    const circles = items
      .filter((x) => x.val > 0)
      .map((item) => {
        const pct = item.val / total;
        const len = pct * C;
        const seg = `<circle class="donut-segment" cx="50" cy="50" r="${r}" fill="none" stroke="${item.color}" stroke-width="14" stroke-dasharray="0 ${C.toFixed(2)}" data-dash="${len.toFixed(2)} ${C.toFixed(2)}" stroke-dashoffset="${(-offset).toFixed(2)}"></circle>`;
        offset += len;
        return seg;
      })
      .join("");

    const bars = items
      .map((item) => {
        const pct = (item.val / total) * 100;
        return `
          <div class="breakdown-item">
            <div class="breakdown-row">
              <span class="breakdown-name"><span class="legend-swatch" style="background:${item.color}"></span>${esc(item.label)}</span>
              <span class="breakdown-val">${esc(item.display)}</span>
            </div>
            <div class="breakdown-track"><div class="breakdown-fill" data-width="${pct.toFixed(1)}%" style="background:${item.color}"></div></div>
          </div>
        `;
      })
      .join("");

    return `
      <section class="section-card stagger-block stagger-3">
        <h3 class="section-card-title">${esc(title)}</h3>
        <div class="donut-wrap">
          <div class="donut-box">
            <svg class="donut-svg" viewBox="0 0 100 100" aria-hidden="true">
              <circle cx="50" cy="50" r="${r}" fill="none" stroke="rgba(148,163,184,0.16)" stroke-width="14"></circle>
              ${circles}
            </svg>
            <div class="donut-center">
              <strong>${esc(centerBig)}</strong>
              <span>${esc(centerSub)}</span>
            </div>
          </div>
          <div class="breakdown-list">${bars}</div>
        </div>
      </section>
    `;
  }

  function animatePanelCharts(panelEl) {
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        panelEl.querySelectorAll(".donut-segment[data-dash]").forEach((seg) => {
          seg.style.strokeDasharray = seg.getAttribute("data-dash");
        });
        panelEl.querySelectorAll(".breakdown-fill[data-width], .agri-balance-seg[data-width]").forEach((bar) => {
          bar.style.width = bar.getAttribute("data-width");
        });
      });
    });
  }

  function computeAgriBalance(ag) {
    const nsAg = (SECT.nationalSummaries && SECT.nationalSummaries.agriculture) || {};
    const avgArea = (nsAg.totalAgriAreaHa || 23183035) / 81;
    const avgLsu = ((nsAg.totalCattle || 17708985) + (nsAg.totalSmallRuminant || 57874318) * 0.1) / 81;
    const provArea = Math.max(0, Number(ag.totalAgriAreaHa) || 0);
    const provLsu = Math.max(0, (Number(ag.cattleCount) || 0) + (Number(ag.smallRuminantCount) || 0) * 0.1);
    const rCrop = provArea / (avgArea || 1);
    const rLive = provLsu / (avgLsu || 1);
    const denom = rCrop + rLive || 1;
    const cropPct = Math.round((rCrop / denom) * 100);
    return { cropPct, livestockPct: 100 - cropPct };
  }

  function buildAgriBalanceCardHtml(ag) {
    const { cropPct, livestockPct } = computeAgriBalance(ag);
    return `
      <section class="section-card agri-balance-card stagger-block stagger-2" aria-label="Tarım ve Hayvancılık Dengesi">
        <div class="agri-balance-head">
          <h3 class="section-card-title">Tarım–Hayvancılık Dengesi</h3>
          <span class="agri-balance-summary">%${cropPct} Bitkisel Üretim · %${livestockPct} Hayvancılık</span>
        </div>
        <div class="agri-balance-track" role="img" aria-label="%${cropPct} Bitkisel Üretim, %${livestockPct} Hayvancılık">
          <div class="agri-balance-seg agri-balance-seg--crop" data-width="${cropPct}%"></div>
          <div class="agri-balance-seg agri-balance-seg--livestock" data-width="${livestockPct}%"></div>
        </div>
        <div class="agri-balance-foot">
          <span class="agri-balance-legend"><span class="legend-swatch" style="background:#22C55E"></span>Bitkisel (%${cropPct}) · ${fmtInt(ag.totalAgriAreaHa)} ha</span>
          <span class="agri-balance-legend"><span class="legend-swatch" style="background:#F59E0B"></span>Hayvancılık (%${livestockPct}) · ${fmtInt((ag.cattleCount || 0) + (ag.smallRuminantCount || 0))} baş</span>
        </div>
      </section>
    `;
  }

  renderOverviewPanel = function () {
    const panelEl = document.getElementById("detail-panel");
    if (!panelEl) return;
    if (state.activeDomain === "energy") {
      origRenderOverviewPanel();
      if (typeof renderCrossAnalysisDrawer === "function") {
        renderCrossAnalysisDrawer();
      }
      return;
    }

    const dom = state.activeDomain;
    const ns = SECT.nationalSummaries || {};
    const allProvs = Object.values(SECT.provinces || {});
    let headerBadge = "";
    let kpis = [];
    let topList = [];
    let desc = "";

    if (dom === "population") {
      const pop = ns.population || {};
      headerBadge = "Demografi & Yerleşme";
      desc = "Türkiye genelinde 2025 ADNKS nüfus dağılımı, yaş yapısı, doğurganlık ve iç göç dinamikleri.";
      kpis = [
        ["Toplam Nüfus", fmtInt(pop.totalPopulation || 86092168), "2025 ADNKS"],
        ["Ortanca Yaş", `${fmtDec(pop.medianAge || 34.9)} yıl`, "Ulusal ortalama"],
        ["Yıllık Nüfus Artışı", `‰${fmtDec(pop.annualGrowthPerThousand || 5.0)}`, "İl bazlı dinamik"],
        ["Çalışma Çağı (15–64)", `%${fmtDec(pop.workingAgePct || 68.5)}`, "İşgücü potansiyeli"],
      ];
      topList = allProvs
        .slice()
        .sort((a, b) => b.population.totalPopulation - a.population.totalPopulation)
        .slice(0, 8)
        .map((sp) => [sp.name, `${fmtInt(sp.population.totalPopulation)} kişi · Ort. yaş ${fmtDec(sp.population.medianAge)}`]);
    } else if (dom === "agriculture") {
      const ag = ns.agriculture || {};
      headerBadge = "Bitkisel & Hayvansal Üretim";
      desc = "81 ilin ekilen/dikilen tarım alanları, stratejik mahsuller, büyükbaş ve küçükbaş hayvan varlığı.";
      kpis = [
        ["Toplam İşlenen Alan", `${fmtInt(ag.totalAgriAreaHa || 23183035)} ha`, "Tarla + Bağ/Bahçe"],
        ["Büyükbaş Varlığı", fmtInt(ag.totalCattle || 17708985), "TOB & TÜİK 2025"],
        ["Küçükbaş Varlığı", fmtInt(ag.totalSmallRuminant || 57874318), "Koyun & keçi"],
        ["Sektör Odağı", "5 Ana Bölge Kuşağı", "Tahıl·Meyve·Sera·Fındık·Mera"],
      ];
      topList = allProvs
        .slice()
        .sort((a, b) => b.agriculture.totalAgriAreaHa - a.agriculture.totalAgriAreaHa)
        .slice(0, 8)
        .map((sp) => [sp.name, `${fmtInt(sp.agriculture.totalAgriAreaHa)} ha · ${fmtInt(sp.agriculture.cattleCount)} büyükbaş`]);
    } else if (dom === "industry") {
      const ind = ns.industry || {};
      headerBadge = "Sanayi, GSYH & İhracat";
      desc = "SEGE-2025 gelişmişlik sıralaması, kişi başına GSYH, Organize Sanayi Bölgeleri ve ihracat hacimleri.";
      kpis = [
        ["Kişi Başına GSYH", `${fmtInt(ind.gdpPerCapitaUSD || 18103)} $`, `${fmtInt(ind.gdpPerCapitaTL || 714682)} TL (2025)`],
        ["Toplam İhracat", `${fmtDec(ind.totalExportBillionUSD || 273.4)} Milyar $`, "2025 Yıllık Toplam"],
        ["Organize Sanayi (OSB)", `${fmtInt(ind.totalOSBCount || 371)} Bölge`, "OSBÜK & STB"],
        ["İzlenen İl İhracatı", `${fmtDec((ind.trackedExportMillionUSD || 247021) / 1000)} Milyar $`, "TİM & TÜİK Dağılımı"],
      ];
      topList = allProvs
        .slice()
        .sort((a, b) => b.industry.exportMillionUSD - a.industry.exportMillionUSD)
        .slice(0, 8)
        .map((sp) => [sp.name, `${fmtDec(sp.industry.exportMillionUSD)}M $ · ${sp.industry.osbCount} OSB · #${sp.industry.segeRank} SEGE`]);
    } else if (dom === "tourism") {
      const tr = ns.tourism || {};
      headerBadge = "Konaklama & Kültür Mirası";
      desc = "Kültür ve Turizm Bakanlığı 2025 konaklama tesisleri geceleme, doluluk, yabancı payı ve kültür varlıkları.";
      kpis = [
        ["Toplam Geceleme", fmtInt(tr.totalTrackedNights || 252323483), "2025 KTB Tesisleri"],
        ["Belgeli Yatak (81 İl)", fmtInt(tr.totalTrackedBeds || 1365698), "İller bazlı kapasite"],
        ["Ulusal Yatak Stoğu", `${fmtDec(tr.officialLicensedBedsMillion || 1.94, 2)} Milyon`, "Bakanlık belgeli toplam"],
        ["Öne Çıkan Eksenler", "5 Turizm Tipolojisi", "Kıyı·Kültür·Termal·Doğa·Gastro"],
      ];
      topList = allProvs
        .slice()
        .sort((a, b) => b.tourism.totalNights - a.tourism.totalNights)
        .slice(0, 8)
        .map((sp) => [sp.name, `${fmtInt(sp.tourism.totalNights)} geceleme · %${fmtDec(sp.tourism.foreignSharePct)} yabancı`]);
    }

    const meta = DOMAIN_META[dom];
    panelEl.innerHTML = `
      <div class="province-header stagger-block stagger-1">
        <div>
          <span class="dominant-tag" style="border-color:${meta.accent};color:${meta.accent}">${meta.icon} ${esc(headerBadge)}</span>
          <h2 class="province-name" style="margin-top:8px">Türkiye ${esc(meta.short)} Genel Bakış</h2>
          <p class="province-region-meta">${esc(desc)}</p>
        </div>
      </div>

      <div class="kpi-grid stagger-block stagger-2">
        ${kpis
          .map(
            ([lbl, val, sub]) => `
            <div class="kpi-card">
              <span class="kpi-label">${esc(lbl)}</span>
              <strong class="kpi-value">${esc(val)}</strong>
              <span class="kpi-sub">${esc(sub)}</span>
            </div>`
          )
          .join("")}
      </div>

      <section class="section-card stagger-block stagger-3">
        <h3 class="section-card-title">Lider İller (Detay için tıklayın)</h3>
        <div class="overview-list">
          ${topList
            .map(
              ([name, metric], i) => `
              <button type="button" class="overview-rank-btn" data-prov="${esc(name)}">
                <span><strong>#${i + 1} ${esc(name)}</strong></span>
                <span class="breakdown-val">${esc(metric)}</span>
              </button>`
            )
            .join("")}
        </div>
      </section>

      ${buildCitationCard(dom)}
    `;

    panelEl.querySelectorAll(".overview-rank-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectProvince(btn.getAttribute("data-prov"), true);
      });
    });
    if (typeof renderCrossAnalysisDrawer === "function") {
      renderCrossAnalysisDrawer();
    }
  };

  renderProvinceDetail = function (p) {
    const panelEl = document.getElementById("detail-panel");
    if (!panelEl || !p) return;

    if (state.panelDomain === "energy") {
      origRenderProvinceDetail(p);
      const subWrap = document.createElement("div");
      subWrap.innerHTML = buildPanelSubtabsHtml();
      const subtabsEl = subWrap.firstElementChild;
      const headerEl = panelEl.querySelector(".province-header");
      if (headerEl && headerEl.parentNode === panelEl) {
        headerEl.insertAdjacentElement("afterend", subtabsEl);
      } else {
        panelEl.prepend(subtabsEl);
      }
      bindPanelSubtabs(panelEl, p);

      const citWrap = document.createElement("div");
      citWrap.innerHTML = buildCitationCard("energy");
      panelEl.appendChild(citWrap.firstElementChild);
      return;
    }

    const sp = getSectProv(p.name);
    if (!sp) {
      origRenderProvinceDetail(p);
      return;
    }

    const dom = state.panelDomain;
    const meta = DOMAIN_META[dom];
    let badgeText = meta.short;
    let badgeColor = meta.accent;
    let kpis = [];
    let donutHtml = "";
    let noteTitle = "";
    let noteText = "";
    let tagsTitle = "";
    let tags = [];

    if (dom === "population") {
      const pop = sp.population;
      badgeText = pop.popGrowthRate >= 0 ? "Nüfus Artışı Pozitif" : "Net Dış Göç Eğilimi";
      kpis = [
        ["2025 Nüfusu", fmtInt(pop.totalPopulation), `Yoğunluk: ${fmtInt(pop.popDensity)} kişi/km²`],
        ["Yıllık Artış / Net Göç", `‰${fmtSign(pop.popGrowthRate)}`, `Net göç hızı: ‰${fmtSign(pop.netMigrationRate)}`],
        ["Ortanca Yaş", `${fmtDec(pop.medianAge)} yıl`, `Doğum: ‰${fmtDec(pop.birthRate)} · Doğal artış: ‰${fmtSign(pop.naturalGrowthRate)}`],
        ["Ortalama Hanehalkı", `${fmtDec(pop.avgHouseholdSize)} kişi`, `Çocuk: %${fmtDec(pop.childPct)} · Yaşlı bağ.: %${fmtDec(pop.elderlyDepPct)}`],
      ];
      donutHtml = buildDonutCardHtml("Yerleşim Yapısı (TÜİK Kent/Kır)", `%${fmtDec(pop.urbanDensePct)}`, "Yoğun Kent", [
        { label: "Yoğun Kent", val: pop.urbanDensePct, display: `%${fmtDec(pop.urbanDensePct)}`, color: "#0284C7" },
        { label: "Orta Yoğun Kent", val: pop.urbanMidPct, display: `%${fmtDec(pop.urbanMidPct)}`, color: "#38BDF8" },
        { label: "Kır & Belde", val: pop.ruralPct, display: `%${fmtDec(pop.ruralPct)}`, color: "#22C55E" },
      ]);
      noteTitle = "👥 Demografik Yapı & Yerleşme Analizi";
      noteText = sp.notes.popNote;
      tagsTitle = "Demografik Göstergeler";
      tags = [
        `0–17 Çocuk Nüfus: %${fmtDec(pop.childPct)}`,
        `15–24 Genç Nüfus: %${fmtDec(pop.youthPct)}`,
        `Yaşlı Bağımlılık Oranı: %${fmtDec(pop.elderlyDepPct)}`,
        `Nüfus Yoğunluğu: ${fmtInt(pop.popDensity)} kişi/km²`,
      ];
    } else if (dom === "agriculture") {
      const ag = sp.agriculture;
      const specObj = (SECT.taxonomies.agriSpec && SECT.taxonomies.agriSpec[ag.specialization]) || {};
      badgeText = specObj.label || "Tarım & Hayvancılık";
      badgeColor = specObj.color || "#22C55E";
      kpis = [
        ["Toplam Tarım Alanı", `${fmtInt(ag.totalAgriAreaHa)} ha`, `Ekilen alan: ${fmtInt(ag.sownAreaHa)} ha`],
        ["Bitkisel Üretim", `${fmtInt(ag.cropTotalTons)} ton`, `Buğday: ${fmtInt(ag.wheatTons)} ton`],
        ["Büyükbaş Hayvan", fmtInt(ag.cattleCount), `Arıcılık: ${fmtInt(ag.beekeepingEnterprises)} işletme`],
        ["Küçükbaş Hayvan", fmtInt(ag.smallRuminantCount), `Örtü altı: ${fmtInt(ag.greenhouseTons)} ton`],
      ];
      donutHtml = buildDonutCardHtml("Arazi Kullanım Dağılımı (Hektar)", fmtInt(ag.totalAgriAreaHa), "Toplam ha", [
        { label: "Tarla Bitkileri", val: ag.fieldAreaHa, display: `${fmtInt(ag.fieldAreaHa)} ha`, color: "#EAB308" },
        { label: "Meyve / Zeytin / Bağ", val: ag.orchardAreaHa, display: `${fmtInt(ag.orchardAreaHa)} ha`, color: "#22C55E" },
        { label: "Sebze Alanı", val: ag.vegetableAreaHa, display: `${fmtInt(ag.vegetableAreaHa)} ha`, color: "#10B981" },
        { label: "Nadas", val: ag.fallowAreaHa, display: `${fmtInt(ag.fallowAreaHa)} ha`, color: "#64748B" },
      ]);
      noteTitle = "🌾 Tarımsal Ekoloji & Üretim Potansiyeli";
      noteText = sp.notes.agriNote;
      tagsTitle = "Öne Çıkan Tarım Ürünleri ve Hayvancılık";
      tags = ag.keyCrops || [];
    } else if (dom === "industry") {
      const ind = sp.industry;
      badgeText = `SEGE-2025: #${ind.segeRank} (${ind.segeTier}. Kademe)`;
      kpis = [
        ["Kişi Başına GSYH (2025)", `${fmtInt(ind.gdpPerCapitaUSD)} $`, `${fmtInt(ind.gdpPerCapitaTL)} TL`],
        ["2025 İhracat Hacmi", `${fmtDec(ind.exportMillionUSD)} M $`, `Yüksek/Orta-Yük. Tek.: %${fmtDec(ind.highMedTechPct)}`],
        ["OSB & Sanayi İstihdamı", `${fmtInt(ind.osbCount)} OSB`, `${fmtInt(ind.osbEmployment)} OSB · ${fmtInt(ind.industrialSiteEmployment)} KSS çalışan`],
        ["İmalat & Sanayi Elektriği", `${fmtInt(ind.mfgEnterprises)} girişim`, `${fmtInt(Math.round(ind.industrialElecMWh / 1000))} bin MWh sanayi tüketimi`],
      ];
      donutHtml = buildDonutCardHtml("İl GSYH Sektörel Dağılımı (%)", `%${fmtDec(ind.industrySharePct)}`, "Sanayi Payı", [
        { label: "Hizmetler & Ticaret", val: ind.servicesSharePct, display: `%${fmtDec(ind.servicesSharePct)}`, color: "#38BDF8" },
        { label: "İmalat Sanayi", val: ind.manufacturingSharePct, display: `%${fmtDec(ind.manufacturingSharePct)}`, color: "#06B6D4" },
        { label: "Diğer Sanayi/Enerji/İnş.", val: Math.max(0, ind.industrySharePct - ind.manufacturingSharePct), display: `%${fmtDec(Math.max(0, ind.industrySharePct - ind.manufacturingSharePct))}`, color: "#F59E0B" },
        { label: "Tarım GSYH Payı", val: ind.agriGdpSharePct, display: `%${fmtDec(ind.agriGdpSharePct)}`, color: "#22C55E" },
      ]);
      noteTitle = "🏭 Sanayi Altyapısı & İhracat Profili";
      noteText = sp.notes.indNote;
      tagsTitle = "Öne Çıkan Sanayi Kolları & Kümelenmeler";
      tags = ind.keyIndustries || [];
    } else if (dom === "tourism") {
      const t = sp.tourism;
      const tObj = (SECT.taxonomies.tourismType && SECT.taxonomies.tourismType[t.tourismType]) || {};
      badgeText = tObj.label || "Turizm & Kültür";
      badgeColor = tObj.color || "#F97316";
      kpis = [
        ["2025 Toplam Geceleme", fmtInt(t.totalNights), `Doluluk oranı: %${fmtDec(t.occupancyPct)}`],
        ["Yabancı Ziyaretçi Payı", `%${fmtDec(t.foreignSharePct)}`, `Yerli ziyaretçi: %${fmtDec(t.domesticSharePct)}`],
        ["Belgeli Yatak Kapasitesi", fmtInt(t.bedCapacity), "KTB belgeli tesisler"],
        ["Konaklama Geliş (2024)", fmtInt(t.arrivals2024), "Toplam ziyaretçi girişi"],
      ];
      donutHtml = buildDonutCardHtml("Geceleme Profili (Yerli vs Yabancı)", `%${fmtDec(t.foreignSharePct)}`, "Yabancı", [
        { label: "Yabancı Ziyaretçi", val: t.foreignSharePct, display: `%${fmtDec(t.foreignSharePct)}`, color: "#F97316" },
        { label: "Yerli Ziyaretçi", val: t.domesticSharePct, display: `%${fmtDec(t.domesticSharePct)}`, color: "#38BDF8" },
      ]);
      noteTitle = "🏛️ Turizm Coğrafyası & Kültür Mirası";
      noteText = sp.notes.tourNote;
      tagsTitle = "Öne Çıkan Destinasyon & Kültür Noktaları";
      tags = t.highlights || [];
    }

    const balanceHtml = dom === "agriculture" ? buildAgriBalanceCardHtml(sp.agriculture) : "";

    panelEl.innerHTML = `
      <div class="province-header stagger-block stagger-1">
        <div class="province-title-row">
          <div class="plate-badge">${esc(p.plate)}</div>
          <div>
            <h2 class="province-name">${esc(p.name)}</h2>
            <p class="province-region-meta">
              <span>${esc(p.region)}</span>
              <span class="dominant-tag" style="border-color:${badgeColor};color:${badgeColor}">${meta.icon} ${esc(badgeText)}</span>
            </p>
          </div>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap">
          <button type="button" class="panel-action-btn" id="sect-compare-btn" title="Bu ili karşılaştır">⚖️ Karşılaştır</button>
          <button type="button" class="panel-action-btn share-link-btn" data-share-url title="Mevcut görünüm bağlantısını panoya kopyala">🔗 Paylaş</button>
          <button type="button" class="panel-action-btn" id="sect-back-overview">← Özet</button>
        </div>
      </div>

      ${buildPanelSubtabsHtml()}

      <div class="kpi-grid stagger-block stagger-2">
        ${kpis
          .map(
            ([lbl, val, sub]) => `
            <div class="kpi-card">
              <span class="kpi-label">${esc(lbl)}</span>
              <strong class="kpi-value">${esc(val)}</strong>
              <span class="kpi-sub">${esc(sub)}</span>
            </div>`
          )
          .join("")}
      </div>

      ${balanceHtml}

      ${donutHtml}

      <section class="section-card stagger-block stagger-4">
        <h3 class="section-card-title">${esc(tagsTitle)}</h3>
        <div class="feature-tags">
          ${tags.map((tag) => `<span class="feature-tag">${esc(tag)}</span>`).join("")}
        </div>
      </section>

      <div class="geo-sust-grid stagger-block stagger-5">
        <div class="note-box">
          <h4>${esc(noteTitle)}</h4>
          <p>${esc(noteText)}</p>
        </div>
      </div>

      ${buildCitationCard(dom)}
    `;

    bindPanelSubtabs(panelEl, p);
    animatePanelCharts(panelEl);

    const cmpBtn = document.getElementById("sect-compare-btn");
    if (cmpBtn) {
      cmpBtn.addEventListener("click", () => {
        state.compareA = p.name;
        const selA = document.getElementById("compare-select-a");
        if (selA) selA.value = p.name;
        state.compareDomain = state.panelDomain;
        const cTabs = document.getElementById("compare-domain-tabs");
        if (cTabs) {
          cTabs.querySelectorAll(".compare-domain-btn").forEach((b) => {
            const active = b.getAttribute("data-cdomain") === state.compareDomain;
            b.classList.toggle("is-active", active);
            b.setAttribute("aria-selected", active ? "true" : "false");
          });
        }
        switchView("compare");
        renderCompareCards();
      });
    }

    const backBtn = document.getElementById("sect-back-overview");
    if (backBtn) {
      backBtn.addEventListener("click", () => {
        state.selectedProvince = null;
        document.querySelectorAll(".province-path.is-selected, .province-label.is-selected").forEach((el) => {
          el.classList.remove("is-selected");
        });
        renderOverviewPanel();
        syncUrlState();
      });
    }
  };

  selectProvince = function (name, centerOnMap) {
    if (!provinceMap.has(name)) return;
    if (state.selectedProvince !== name && !selectProvince._preservePanelDomain) {
      state.panelDomain = state.activeDomain;
    }
    origSelectProvince(name, centerOnMap);
    if (typeof renderCrossAnalysisDrawer === "function") {
      renderCrossAnalysisDrawer();
    }
  };

  function setSectorFilter(val) {
    state.sectorFilter = val || "all";
    document.querySelectorAll("#source-filter-strip .source-pill").forEach((btn) => {
      btn.classList.toggle("is-active", btn.getAttribute("data-source") === state.sectorFilter);
    });
    updateMapVisuals();
  }

  function updateHeaderForDomain(dom) {
    const titleEl = document.getElementById("app-title");
    const subEl = document.getElementById("app-subtitle");
    const metricsEl = document.getElementById("header-metrics");
    const meta = DOMAIN_META[dom];
    const ds = (SECT.dataSources && SECT.dataSources[dom]) || {};
    const ns = SECT.nationalSummaries || {};

    if (titleEl && meta) titleEl.textContent = meta.title;
    if (subEl && ds.institutions) {
      subEl.textContent = `Kaynak (${ds.period}): ${ds.institutions.slice(0, 2).join(" & ")} + Bölgesel Veri Platformu`;
    }

    if (!metricsEl) return;
    let chips = [];
    if (dom === "energy") {
      chips = [
        ["Toplam Kurulu Güç", "128.560 MW", false],
        ["Toplam Santral", "45.811", false],
        ["Yenilenebilir Payı", "%63,2", true],
      ];
    } else if (dom === "population") {
      const pop = ns.population || {};
      chips = [
        ["2025 Türkiye Nüfusu", fmtInt(pop.totalPopulation || 86092168), false],
        ["Ortanca Yaş", `${fmtDec(pop.medianAge || 34.9)}`, false],
        ["Çalışma Çağı Payı", `%${fmtDec(pop.workingAgePct || 68.5)}`, true],
      ];
    } else if (dom === "agriculture") {
      const ag = ns.agriculture || {};
      chips = [
        ["Tarım Alanı (81 İl)", `${fmtDec((ag.totalAgriAreaHa || 23183035) / 1e6, 2)} M ha`, false],
        ["Büyükbaş Varlığı", `${fmtDec((ag.totalCattle || 17708985) / 1e6, 2)} M`, false],
        ["Küçükbaş Varlığı", `${fmtDec((ag.totalSmallRuminant || 57874318) / 1e6, 2)} M`, true],
      ];
    } else if (dom === "industry") {
      const ind = ns.industry || {};
      chips = [
        ["Kişi Başı GSYH", `${fmtInt(ind.gdpPerCapitaUSD || 18103)} $`, false],
        ["Yıllık İhracat", `${fmtDec(ind.totalExportBillionUSD || 273.4)} Mr $`, false],
        ["Toplam OSB Sayısı", `${fmtInt(ind.totalOSBCount || 371)} OSB`, true],
      ];
    } else if (dom === "tourism") {
      const tr = ns.tourism || {};
      chips = [
        ["Toplam Geceleme", `${fmtDec((tr.totalTrackedNights || 252323483) / 1e6, 1)} M`, false],
        ["İl Bazlı Yatak", `${fmtInt(tr.totalTrackedBeds || 1365698)}`, false],
        ["Bakanlık Yatak Stoğu", `${fmtDec(tr.officialLicensedBedsMillion || 1.94, 2)} M`, true],
      ];
    }

    metricsEl.innerHTML = chips
      .map(
        ([lbl, val, acc]) => `
        <div class="metric-chip${acc ? " metric-chip--accent" : ""}">
          <span class="metric-label">${esc(lbl)}</span>
          <strong class="metric-val">${esc(val)}</strong>
        </div>`
      )
      .join("");
  }

  function syncAgriSubSwitchFromLayer(layerVal) {
    let nextSub = "general";
    if (layerVal === "agri_area") {
      nextSub = "crop";
    } else if (layerVal === "agri_livestock" || layerVal === "agri_cattle" || layerVal === "agri_small") {
      nextSub = "livestock";
    }
    state.agriSubMode = nextSub;
    const agriSubEl = document.getElementById("agri-subswitch");
    if (!agriSubEl) return;
    agriSubEl.querySelectorAll(".agri-sub-btn").forEach((btn) => {
      const active = btn.getAttribute("data-agri-mode") === nextSub;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    });
  }

  function setAgriSubMode(subMode) {
    state.agriSubMode = subMode;
    const layerMap = {
      general: "agri_spec",
      crop: "agri_area",
      livestock: "agri_livestock",
    };
    const nextLayer = layerMap[subMode] || "agri_spec";
    state.layerMode = nextLayer;
    DOMAIN_LAYER_MEMORY.agriculture = nextLayer;
    if (layerSelect) layerSelect.value = nextLayer;
    syncAgriSubSwitchFromLayer(nextLayer);
    updateMapVisuals();
    syncUrlState();
  }

  function switchDomain(domain) {
    if (!DOMAIN_META[domain]) return;
    state.activeDomain = domain;
    state.panelDomain = domain;
    state.sectorFilter = "all";

    document.querySelectorAll(".domain-btn").forEach((btn) => {
      const active = btn.getAttribute("data-domain") === domain;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    });

    updateHeaderForDomain(domain);

    // Katman dropdown güncelle
    const layers = DOMAIN_META[domain].layers;
    layerSelect.innerHTML = layers
      .map((l) => `<option value="${esc(l.value)}">${esc(l.label)}</option>`)
      .join("");
    state.layerMode = DOMAIN_LAYER_MEMORY[domain] || layers[0].value;
    layerSelect.value = state.layerMode;

    // Tarım 3'lü alt geçiş yalnızca Tarım modunda görünür
    const agriSubEl = document.getElementById("agri-subswitch");
    if (agriSubEl) {
      agriSubEl.hidden = domain !== "agriculture";
      if (domain === "agriculture") {
        syncAgriSubSwitchFromLayer(state.layerMode);
      }
    }

    // Mega pins yalnızca Enerji modunda gösterilir
    const pinsWrap = document.getElementById("mega-pins-wrap");
    if (pinsWrap) pinsWrap.hidden = domain !== "energy";
    const pinsLayerEl = document.getElementById("pins-layer");
    if (pinsLayerEl) pinsLayerEl.style.display = domain === "energy" ? "" : "none";
    if (domain === "energy") renderMegaPins();

    // Alt filtre şeridi güncelle
    const strip = document.getElementById("source-filter-strip");
    if (strip) {
      if (domain === "energy") {
        const energyPills = [
          ["all", "Tüm Kaynaklar", null],
          ["hydro", "Hidroelektrik (HES)", "#0EA5E9"],
          ["solar", "Güneş (GES)", "#F59E0B"],
          ["wind", "Rüzgâr (RES)", "#10B981"],
          ["geothermal", "Jeotermal (JES)", "#F97316"],
          ["coal", "Termik – Kömür", "#EF4444"],
          ["gas", "Termik – Doğal Gaz", "#64748B"],
          ["biomass", "Biyokütle", "#84CC16"],
          ["nuclear", "Nükleer", "#06B6D4"],
        ];
        strip.innerHTML = energyPills
          .map(
            ([id, label, color]) =>
              `<button type="button" class="source-pill${state.sourceFilter === id ? " is-active" : ""}" data-source="${id}">${color ? `<span class="dot" style="--c:${color}"></span>` : ""}${esc(label)}</button>`
          )
          .join("");
      } else {
        strip.innerHTML = DOMAIN_META[domain].pills
          .map(
            (p) =>
              `<button type="button" class="source-pill${p.id === "all" ? " is-active" : ""}" data-source="${esc(p.id)}">${p.color ? `<span class="dot" style="--c:${p.color}"></span>` : ""}${esc(p.label)}</button>`
          )
          .join("");
      }
    }

    updateMapVisuals();
    renderNationalBar();

    if (state.selectedProvince && provinceMap.has(state.selectedProvince)) {
      renderProvinceDetail(provinceMap.get(state.selectedProvince));
    } else {
      renderOverviewPanel();
    }
    if (typeof renderCrossAnalysisDrawer === "function") {
      renderCrossAnalysisDrawer();
    }
    syncUrlState();
  }

  function renderDataSourcesView() {
    const gridEl = document.getElementById("datasources-grid");
    if (!gridEl) return;
    const order = [
      ["energy", "⚡", "#F59E0B"],
      ["population", "👥", "#38BDF8"],
      ["agriculture", "🌾", "#22C55E"],
      ["industry", "🏭", "#06B6D4"],
      ["tourism", "🏛️", "#F97316"],
    ];

    const cards = order
      .map(([key, icon, accent]) => {
        const ds = (SECT.dataSources && SECT.dataSources[key]) || {};
        return `
          <article class="datasource-card" style="--ds-accent:${accent}">
            <div class="datasource-card-head">
              <div class="datasource-card-title">
                <span aria-hidden="true" style="font-size:1.35rem">${icon}</span>
                <h3>${esc(ds.title || key)}</h3>
              </div>
              <span class="datasource-period-pill">${esc(ds.period || "2025–2026")}</span>
            </div>
            <ul class="datasource-inst-list">
              ${(ds.institutions || []).map((inst) => `<li>${esc(inst)}</li>`).join("")}
            </ul>
            <p class="datasource-summary">${esc(ds.summary || "")}</p>
          </article>
        `;
      })
      .join("");

    const platformCard = `
      <article class="datasource-card" style="--ds-accent:#10B981">
        <div class="datasource-card-head">
          <div class="datasource-card-title">
            <span aria-hidden="true" style="font-size:1.35rem">🧭</span>
            <h3>Çapraz Doğrulama &amp; Bölgesel Veri Platformu</h3>
          </div>
          <span class="datasource-period-pill">207.720+ Gösterge</span>
        </div>
        <ul class="datasource-inst-list">
          <li>T.C. Sanayi ve Teknoloji Bakanlığı – Kalkınma Ajansları Genel Müdürlüğü Bölgesel Veri Platformu (dakaveri.tr)</li>
          <li>81 il düzeyinde nüfus, SEGE-2025, OSB istihdamı, ihracat, tarımsal alan ve konaklama istatistiklerinin birleşik il kodlaması</li>
          <li>Birincil kurum serileri (ETKB, TEİAŞ, EPDK, TÜİK ADNKS &amp; İl GSYH 2025, NVİGM, TOB, OSBÜK, TİM, KTB YİGM) ile uyum kontrolü</li>
        </ul>
        <p class="datasource-summary">Tüm tematik haritalar il plaka kodları (01–81) üzerinden eşleştirilmiş, güncel 2025–2026 resmî dönemlerine sabitlenmiştir.</p>
      </article>
    `;

    gridEl.innerHTML = cards + platformCard;
  }

  function buildCompareSectorCard(p, dom) {
    const sp = getSectProv(p.name);
    if (!sp) return `<div class="compare-card"><h3>${esc(p.name)}</h3></div>`;
    let kpiRows = [];
    let detailRows = [];
    let tags = [];
    let note = "";

    if (dom === "population") {
      const pop = sp.population;
      kpiRows = [
        ["2025 Nüfusu", fmtInt(pop.totalPopulation)],
        ["Nüfus Yoğunluğu", `${fmtInt(pop.popDensity)} kişi/km²`],
        ["Yıllık Artış Hızı", `‰${fmtSign(pop.popGrowthRate)}`],
        ["Ortanca Yaş", `${fmtDec(pop.medianAge)} yıl`],
      ];
      detailRows = [
        ["Net Göç Hızı", `‰${fmtSign(pop.netMigrationRate)}`],
        ["Doğum / Doğal Artış Hızı", `‰${fmtDec(pop.birthRate)} / ‰${fmtSign(pop.naturalGrowthRate)}`],
        ["Yerleşim (Yoğun / Orta / Kır)", `%${fmtDec(pop.urbanDensePct)} / %${fmtDec(pop.urbanMidPct)} / %${fmtDec(pop.ruralPct)}`],
        ["Çocuk / Yaşlı Bağımlılık", `%${fmtDec(pop.childPct)} / %${fmtDec(pop.elderlyDepPct)}`],
        ["Ortalama Hanehalkı", `${fmtDec(pop.avgHouseholdSize)} kişi`],
      ];
      note = sp.notes.popNote;
    } else if (dom === "agriculture") {
      const ag = sp.agriculture;
      kpiRows = [
        ["Toplam Tarım Alanı", `${fmtInt(ag.totalAgriAreaHa)} ha`],
        ["Bitkisel Üretim", `${fmtInt(ag.cropTotalTons)} ton`],
        ["Büyükbaş Hayvan", fmtInt(ag.cattleCount)],
        ["Küçükbaş Hayvan", fmtInt(ag.smallRuminantCount)],
      ];
      detailRows = [
        ["Ekilen / Tarla Alanı", `${fmtInt(ag.sownAreaHa)} / ${fmtInt(ag.fieldAreaHa)} ha`],
        ["Meyve-Bağ / Sebze Alanı", `${fmtInt(ag.orchardAreaHa)} / ${fmtInt(ag.vegetableAreaHa)} ha`],
        ["Buğday / Örtü Altı Üretimi", `${fmtInt(ag.wheatTons)} / ${fmtInt(ag.greenhouseTons)} ton`],
        ["Arıcılık İşletmesi", fmtInt(ag.beekeepingEnterprises)],
      ];
      tags = ag.keyCrops || [];
      note = sp.notes.agriNote;
    } else if (dom === "industry") {
      const ind = sp.industry;
      kpiRows = [
        ["SEGE-2025 Sırası", `${ind.segeRank}. İl (${ind.segeTier}. Kademe)`],
        ["Kişi Başı GSYH (2025)", `${fmtInt(ind.gdpPerCapitaUSD)} $ (${fmtInt(ind.gdpPerCapitaTL)} TL)`],
        ["2025 İhracat", `${fmtDec(ind.exportMillionUSD)} Milyon $`],
        ["OSB & İstihdam", `${ind.osbCount} OSB · ${fmtInt(ind.osbEmployment)} kişi`],
      ];
      detailRows = [
        ["Sanayi / İmalat GSYH Payı", `%${fmtDec(ind.industrySharePct)} / %${fmtDec(ind.manufacturingSharePct)}`],
        ["Yüksek/Orta-Yük. Tek. Payı", `%${fmtDec(ind.highMedTechPct)}`],
        ["İmalat Girişimi / KSS İstihdamı", `${fmtInt(ind.mfgEnterprises)} / ${fmtInt(ind.industrialSiteEmployment)} kişi`],
        ["Sanayi Elektrik Tüketimi", `${fmtInt(Math.round(ind.industrialElecMWh / 1000))} bin MWh`],
      ];
      tags = ind.keyIndustries || [];
      note = sp.notes.indNote;
    } else if (dom === "tourism") {
      const t = sp.tourism;
      const tLbl = (SECT.taxonomies.tourismType[t.tourismType] || {}).label || "Turizm";
      kpiRows = [
        ["Turizm Tipolojisi", tLbl],
        ["2025 Toplam Geceleme", fmtInt(t.totalNights)],
        ["Yabancı Ziyaretçi Payı", `%${fmtDec(t.foreignSharePct)}`],
        ["Belgeli Yatak Kapasitesi", fmtInt(t.bedCapacity)],
      ];
      detailRows = [
        ["Tesis Doluluk Oranı", `%${fmtDec(t.occupancyPct)}`],
        ["Yerli Ziyaretçi Payı", `%${fmtDec(t.domesticSharePct)}`],
        ["2024 Konaklama Tesisi Girişi", fmtInt(t.arrivals2024)],
      ];
      tags = t.highlights || [];
      note = sp.notes.tourNote;
    }

    const ds = (SECT.dataSources && SECT.dataSources[dom]) || {};
    return `
      <article class="compare-card">
        <div class="province-header">
          <div class="province-title-row">
            <div class="plate-badge">${esc(p.plate)}</div>
            <div>
              <h3 class="province-name">${esc(p.name)}</h3>
              <p class="province-region-meta">${esc(p.region)} · ${esc(DOMAIN_META[dom].short)}</p>
            </div>
          </div>
          <button type="button" class="panel-action-btn" data-open-on-map="${esc(p.name)}">🗺️ Haritada Aç</button>
        </div>
        <div class="kpi-grid">
          ${kpiRows
            .map(
              ([lbl, val]) => `
              <div class="kpi-card">
                <span class="kpi-label">${esc(lbl)}</span>
                <strong class="kpi-value" style="font-size:0.96rem">${esc(val)}</strong>
              </div>`
            )
            .join("")}
        </div>
        <div class="section-card">
          <h4 class="section-card-title">Tamamlayıcı Göstergeler</h4>
          <div class="breakdown-list">
            ${detailRows
              .map(
                ([lbl, val]) => `
                <div class="breakdown-row">
                  <span class="breakdown-name">${esc(lbl)}</span>
                  <span class="breakdown-val"><strong>${esc(val)}</strong></span>
                </div>`
              )
              .join("")}
          </div>
        </div>
        ${tags.length ? `<div class="feature-tags">${tags.map((x) => `<span class="feature-tag">${esc(x)}</span>`).join("")}</div>` : ""}
        <div class="note-box"><h4>Özet</h4><p>${esc(note)}</p></div>
        <div class="source-citation-card"><strong>Kaynak (${esc(ds.period || "2025–2026")})</strong><p>${esc((ds.institutions || []).slice(0, 2).join(" · "))}</p></div>
      </article>
    `;
  }

  function updateCompareHeaderAndSelects(mode) {
    const titleEl = document.getElementById("compare-title");
    const subEl = document.getElementById("compare-subtitle");
    const copy = {
      all: [
        "İl Bazlı Çok Sektörlü & Enerji Karşılaştırması",
        "Farklı coğrafi bölgelerdeki iki ili yan yana getirerek enerji, nüfus, tarım, sanayi ve turizm göstergelerini karşılaştırın.",
      ],
      energy: [
        "İl Bazlı Enerji & Sürdürülebilirlik Karşılaştırması",
        "Kurulu güç (MW), kaynak karması, yenilenebilir enerji payı, lisanssız GES ve sürdürülebilirlik notlarını karşılaştırın.",
      ],
      population: [
        "İl Bazlı Nüfus & Demografi Karşılaştırması",
        "2025 ADNKS nüfusu, yoğunluk, yıllık artış hızı, net göç, ortanca yaş ve kent/kır dağılımlarını kıyaslayın.",
      ],
      agriculture: [
        "İl Bazlı Tarım & Hayvancılık Karşılaştırması",
        "İşlenen tarım alanı, bitkisel üretim tonajı, buğday, örtü altı tarım, büyükbaş, küçükbaş ve arıcılık verilerini karşılaştırın.",
      ],
      industry: [
        "İl Bazlı Sanayi & Ekonomi Karşılaştırması",
        "SEGE-2025 gelişmişlik sırası, kişi başına GSYH, yıllık ihracat, OSB istihdamı ve teknoloji düzeyini kıyaslayın.",
      ],
      tourism: [
        "İl Bazlı Turizm & Kültür Karşılaştırması",
        "2025 toplam konaklama gecelemesi, yabancı ziyaretçi payı, Bakanlık belgeli yatak kapasitesi ve doluluk oranlarını kıyaslayın.",
      ],
    };
    const [t, s] = copy[mode] || copy.all;
    if (titleEl) titleEl.textContent = t;
    if (subEl) subEl.textContent = s;

    const selA = document.getElementById("compare-select-a");
    const selB = document.getElementById("compare-select-b");
    if (!selA || !selB) return;

    const valA = selA.value || state.compareA;
    const valB = selB.value || state.compareB;
    const sorted = Array.from(provinceMap.values()).sort((a, b) => a.name.localeCompare(b.name, "tr"));

    const opts = sorted
      .map((p) => {
        const sp = getSectProv(p.name);
        let metricStr = `${fmtInt(p.totalMW)} MW`;
        if (sp && mode === "population") metricStr = `${fmtInt(sp.population.totalPopulation)} kişi`;
        else if (sp && mode === "agriculture") metricStr = `${fmtInt(sp.agriculture.totalAgriAreaHa)} ha`;
        else if (sp && mode === "industry") metricStr = `${fmtDec(sp.industry.exportMillionUSD)} M $ ihracat`;
        else if (sp && mode === "tourism") metricStr = `${fmtInt(sp.tourism.totalNights)} geceleme`;
        return `<option value="${esc(p.name)}">${esc(p.name)} (${esc(p.plate)}) — ${esc(metricStr)}</option>`;
      })
      .join("");

    selA.innerHTML = opts;
    selB.innerHTML = opts;
    selA.value = valA;
    selB.value = valB;
  }

  renderCompareCards = function () {
    const mode = state.compareDomain || "all";
    updateCompareHeaderAndSelects(mode);

    if (mode === "energy") {
      origRenderCompareCards();
      return;
    }

    const container = document.getElementById("compare-results");
    const selA = document.getElementById("compare-select-a");
    const selB = document.getElementById("compare-select-b");
    if (!container || !selA || !selB) return;

    const pA = provinceMap.get(selA.value || state.compareA);
    const pB = provinceMap.get(selB.value || state.compareB);
    if (!pA || !pB) return;

    if (mode === "all") {
      origRenderCompareCards();
      const cards = container.querySelectorAll(".compare-card");
      [pA, pB].forEach((p, idx) => {
        const card = cards[idx];
        const sp = getSectProv(p.name);
        if (!card || !sp) return;
        const summaryBlock = document.createElement("div");
        summaryBlock.className = "compare-section-block";
        summaryBlock.innerHTML = `
          <h4>Çok Sektörlü İl Özeti (Nüfus · Tarım · Sanayi · Turizm)</h4>
          <div class="breakdown-list">
            <div class="breakdown-row"><span class="breakdown-name">👥 Nüfus (2025)</span><span class="breakdown-val"><strong>${fmtInt(sp.population.totalPopulation)}</strong> (${fmtInt(sp.population.popDensity)} kişi/km²)</span></div>
            <div class="breakdown-row"><span class="breakdown-name">🌾 Tarım &amp; Hayvancılık</span><span class="breakdown-val"><strong>${fmtInt(sp.agriculture.totalAgriAreaHa)} ha</strong> · ${fmtInt(sp.agriculture.cattleCount)} büyükbaş</span></div>
            <div class="breakdown-row"><span class="breakdown-name">🏭 Sanayi &amp; İhracat</span><span class="breakdown-val"><strong>${fmtInt(sp.industry.gdpPerCapitaUSD)} $/kişi</strong> · ${fmtDec(sp.industry.exportMillionUSD)}M $ · ${sp.industry.osbCount} OSB</span></div>
            <div class="breakdown-row"><span class="breakdown-name">🏛️ Turizm (2025)</span><span class="breakdown-val"><strong>${fmtInt(sp.tourism.totalNights)} gec.</strong> · %${fmtDec(sp.tourism.foreignSharePct)} yabancı</span></div>
          </div>
        `;
        card.appendChild(summaryBlock);
      });
      return;
    }

    container.innerHTML = buildCompareSectorCard(pA, mode) + buildCompareSectorCard(pB, mode);
    container.querySelectorAll("[data-open-on-map]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const name = btn.getAttribute("data-open-on-map");
        switchDomain(mode);
        switchView("map");
        selectProvince(name, true);
      });
    });
  };

  function initMultiSearch() {
    const inputEl = document.getElementById("province-search");
    const resultsEl = document.getElementById("search-results");
    if (!inputEl || !resultsEl) return;

    function runSearch() {
      const q = inputEl.value.trim().toLocaleLowerCase("tr-TR");
      if (!q) {
        resultsEl.hidden = true;
        resultsEl.innerHTML = "";
        inputEl.setAttribute("aria-expanded", "false");
        return;
      }

      const matches = [];
      provinceMap.forEach((p) => {
        const sp = getSectProv(p.name);
        const nameLower = p.name.toLocaleLowerCase("tr-TR");
        if (nameLower.includes(q) || p.plate === q || `${parseInt(p.plate, 10)}` === q) {
          matches.push({ name: p.name, sub: `${p.plate} · ${p.region}`, tag: "İl", domain: state.activeDomain });
          return;
        }
        const plantHit = (p.plants || []).find((pl) => pl.name.toLocaleLowerCase("tr-TR").includes(q));
        if (plantHit) {
          matches.push({ name: p.name, sub: plantHit.name, tag: "⚡ Santral", domain: "energy" });
          return;
        }
        if (sp) {
          const cropHit = (sp.agriculture.keyCrops || []).find((c) => c.toLocaleLowerCase("tr-TR").includes(q));
          if (cropHit) {
            matches.push({ name: p.name, sub: cropHit, tag: "🌾 Tarım", domain: "agriculture" });
            return;
          }
          const indHit = (sp.industry.keyIndustries || []).find((c) => c.toLocaleLowerCase("tr-TR").includes(q));
          if (indHit) {
            matches.push({ name: p.name, sub: indHit, tag: "🏭 Sanayi", domain: "industry" });
            return;
          }
          const tourHit = (sp.tourism.highlights || []).find((c) => c.toLocaleLowerCase("tr-TR").includes(q));
          if (tourHit) {
            matches.push({ name: p.name, sub: tourHit, tag: "🏛️ Turizm", domain: "tourism" });
          }
        }
      });

      const top = matches.slice(0, 8);
      if (!top.length) {
        resultsEl.innerHTML = `<div class="multi-search-item"><small>Eşleşen il, santral, ürün veya sektör bulunamadı.</small></div>`;
        resultsEl.hidden = false;
        inputEl.setAttribute("aria-expanded", "true");
        return;
      }

      resultsEl.innerHTML = top
        .map(
          (m) => `
          <button type="button" class="multi-search-item" data-prov="${esc(m.name)}" data-dom="${esc(m.domain)}">
            <div><strong>${esc(m.name)}</strong><br><small>${esc(m.sub)}</small></div>
            <span class="multi-search-tag">${esc(m.tag)}</span>
          </button>`
        )
        .join("");
      resultsEl.hidden = false;
      inputEl.setAttribute("aria-expanded", "true");
    }

    inputEl.addEventListener("input", runSearch);
    inputEl.addEventListener("search", runSearch);
    resultsEl.addEventListener("click", (ev) => {
      const btn = ev.target.closest(".multi-search-item[data-prov]");
      if (!btn) return;
      const name = btn.getAttribute("data-prov");
      const dom = btn.getAttribute("data-dom") || state.activeDomain;
      resultsEl.hidden = true;
      inputEl.setAttribute("aria-expanded", "false");
      inputEl.value = name;
      switchView("map");
      if (dom && DOMAIN_META[dom]) {
        state.panelDomain = dom;
        selectProvince._preservePanelDomain = true;
        selectProvince(name, true);
        selectProvince._preservePanelDomain = false;
      } else {
        selectProvince(name, true);
      }
    });

    document.addEventListener("click", (ev) => {
      if (!ev.target.closest(".search-wrap")) {
        resultsEl.hidden = true;
        inputEl.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* =====================================================================
     HARİTA KATMANI BİLGİLENDİRME BALONU (LAYER INFO POPOVER)
     ===================================================================== */
  const LAYER_INFO_MAP = {
    dominant: {
      title: "Baskın Enerji Kaynağı",
      body: "Her ilde kurulu güç (MW) bakımından en yüksek paya sahip enerji kaynağını gösterir. İllerin doğal kaynak eğilimini (hidro, güneş, rüzgâr, termik veya jeotermal) tek bakışta ortaya koyar.",
    },
    capacity: {
      title: "Kurulu Güç Yoğunluğu (MW)",
      body: "İllerin toplam lisanslı ve lisanssız elektrik kurulu gücünü megavat (MW) cinsinden derecelendirir. Koyu ve kehribar tonlar ulusal şebekeye en yüksek kapasite sağlayan illeri gösterir.",
    },
    renewable: {
      title: "Yenilenebilir Enerji Payı (%)",
      body: "İl toplam kurulu gücü içinde hidroelektrik, güneş, rüzgâr, jeotermal ve biyokütle kaynaklarının yüzdelik payını ölçer. Yeşil tonlar temiz enerji ağırlığını, kırmızıya dönen tonlar fosil yakıt yoğunluğunu ifade eder.",
    },
    sustainability: {
      title: "Sürdürülebilirlik Skoru (0–100)",
      body: "Yenilenebilir enerji payı, düşük yaşam döngüsü karbon salım yoğunluğu ve kaynak çeşitliliği ölçütlerinden türetilen 0–100 arası bileşik sürdürülebilirlik değerlendirme puanıdır.",
    },
    pop_density: {
      title: "Nüfus Yoğunluğu (kişi/km²)",
      body: "TÜİK 2025 ADNKS nüfusunun il yüzölçümüne bölünmesiyle elde edilen km² başına kişi sayısını logaritmik renk ölçeğiyle gösterir.",
    },
    pop_total: {
      title: "Toplam İl Nüfusu (2025)",
      body: "31 Aralık 2025 tarihli Adrese Dayalı Nüfus Kayıt Sistemi (ADNKS) kesin sonuçlarına göre illerin toplam nüfus büyüklüklerini karşılaştırır.",
    },
    pop_growth: {
      title: "Yıllık Nüfus Artış Hızı (‰)",
      body: "İllerin bir önceki yıla göre binde (‰) cinsinden net nüfus artış veya azalış hızını ölçer. Yeşil tonlar hızlı nüfus artışını, turuncu tonlar nüfus kaybını gösterir.",
    },
    median_age: {
      title: "Ortanca Yaş Profili (Yıl)",
      body: "İl nüfusunu yaş sırasına göre tam ikiye bölen ortanca yaşı gösterir; genç ve yaşlı demografik bölgeleri ayırt etmeye yarar.",
    },
    agri_spec: {
      title: "Tarımsal Uzmanlaşma Profili",
      body: "İllerin iklim ve üretim deseni temelinde öne çıkan beş ana tarım kuşağını (Tahıl & Endüstri, Meyvecilik/Bağ, Örtü Altı/Turunçgil, Fındık/Çay ve Mera/Hayvancılık) sınıflandırır.",
    },
    agri_area: {
      title: "Bitkisel Üretim & Tarım Alanı (Hektar)",
      body: "TÜİK ve TOB 2025 verilerine göre ekilen tarla, meyve bahçesi, sebze ve nadas dâhil toplam işlenen tarım alanının (ha) iller arası ölçeğini gösterir.",
    },
    agri_livestock: {
      title: "Hayvancılık Yoğunluğu (Büyükbaş + Küçükbaş)",
      body: "İllerin büyükbaş ve küçükbaş hayvan varlığını Büyükbaş Hayvan Birimi ağırlığıyla (1 büyükbaş + 0,1 küçükbaş) birleştirerek toplam hayvansal üretim yoğunluğunu ölçer.",
    },
    agri_cattle: {
      title: "Büyükbaş Hayvan Varlığı",
      body: "TÜİK 2025 hayvancılık istatistiklerine göre illerdeki sığır ve manda sayısını gösterir; süt ve besi hayvancılığı merkezlerini öne çıkarır.",
    },
    agri_small: {
      title: "Küçükbaş Hayvan Varlığı",
      body: "TÜİK 2025 hayvancılık istatistiklerine göre illerdeki koyun ve keçi varlığını gösterir; yayla ve mera hayvancılığının güçlü olduğu illeri vurgular.",
    },
    ind_sege: {
      title: "SEGE-2025 Gelişmişlik Kademesi",
      body: "T.C. Sanayi ve Teknoloji Bakanlığı Sosyo-Ekonomik Gelişmişlik Sıralaması (SEGE-2025) kapsamında 81 ili 1.'den 6. gelişmişlik kademesine kadar sınıflandırır.",
    },
    ind_gdp: {
      title: "Kişi Başına İl GSYH ($ · 2025)",
      body: "TÜİK 2025 İl Bazında GSYH verilerine göre ilde üretilen toplam ekonomik katma değerin kişi başına ABD doları ($) karşılığını gösterir.",
    },
    ind_export: {
      title: "İl İhracat Hacmi (Milyon $)",
      body: "Ticaret Bakanlığı ve TİM 2025 faaliyet illerine göre ihracat rakamları üzerinden illerin yıllık dış satım büyüklüğünü logaritmik ölçekle kıyaslar.",
    },
    ind_osb: {
      title: "OSB İstihdamı (Kişi)",
      body: "OSBÜK ve Bölgesel Veri Platformu kayıtlarına göre illerdeki Organize Sanayi Bölgelerinde fiilen çalışan toplam istihdam büyüklüğünü gösterir.",
    },
    tour_type: {
      title: "Turizm Tipolojisi",
      body: "İllerin baskın turizm kimliğini (Kıyı & Deniz, Kültür/UNESCO, Termal & Sağlık, Doğa/Yayla/Kış ve Gastronomi & İnanç) kategorize eder.",
    },
    tour_nights: {
      title: "Toplam Geceleme (2025 KTB)",
      body: "Kültür ve Turizm Bakanlığı belgeli konaklama tesislerinde 2025 yılında gerçekleşen toplam yerli ve yabancı geceleme hacmini logaritmik ölçekle gösterir.",
    },
    tour_foreign: {
      title: "Yabancı Ziyaretçi Payı (%)",
      body: "İldeki konaklama tesislerinde gerçekleşen toplam gecelemelerin yüzde kaçının yabancı ziyaretçilerden oluştuğunu ölçer.",
    },
    tour_beds: {
      title: "Bakanlık Belgeli Yatak Kapasitesi",
      body: "KTB Yatırım ve İşletmeler Genel Müdürlüğü verilerine göre illerdeki aktif belgeli konaklama tesislerinin toplam yatak arzını gösterir.",
    },
  };

  function updateLayerInfoContent() {
    const titleEl = document.getElementById("layer-info-title");
    const bodyEl = document.getElementById("layer-info-body");
    if (!titleEl || !bodyEl) return;

    if (state.activeDomain === "energy" && state.sourceFilter !== "all" && SOURCE_META[state.sourceFilter]) {
      const m = SOURCE_META[state.sourceFilter];
      titleEl.textContent = `${m.label} Filtresi`;
      bodyEl.textContent = `Harita şu anda tüm illerde yalnızca ${m.label} kurulu gücünün (MW) göreli yoğunluğunu ve bu kaynağa sahip illeri vurgulamaktadır.`;
      return;
    }

    const info = LAYER_INFO_MAP[state.layerMode] || {
      title: "Harita Katmanı",
      body: "Seçili tematik katman 81 ilin resmî istatistiklere dayalı göreli dağılımını göstermektedir.",
    };
    titleEl.textContent = info.title;
    bodyEl.textContent = info.body;
  }

  function initLayerInfoPopover() {
    const wrapEl = document.getElementById("legend-info-wrap");
    const btnEl = document.getElementById("legend-info-btn");
    const popoverEl = document.getElementById("layer-info-popover");
    const closeEl = document.getElementById("layer-info-close");
    if (!wrapEl || !btnEl || !popoverEl) return;

    let isPinned = false;

    function openPopover(pinned) {
      if (pinned) isPinned = true;
      updateLayerInfoContent();
      popoverEl.hidden = false;
      btnEl.setAttribute("aria-expanded", "true");
      const legendRect = legendEl ? legendEl.getBoundingClientRect() : null;
      popoverEl.classList.toggle("align-left", Boolean(legendRect && legendRect.width < 340));
    }

    function closePopover() {
      isPinned = false;
      popoverEl.hidden = true;
      btnEl.setAttribute("aria-expanded", "false");
    }

    wrapEl.addEventListener("pointerenter", (ev) => {
      if (ev.pointerType === "touch") return;
      if (!isPinned) openPopover(false);
    });

    wrapEl.addEventListener("pointerleave", (ev) => {
      if (ev.pointerType === "touch") return;
      if (!isPinned) closePopover();
    });

    btnEl.addEventListener("click", (ev) => {
      ev.stopPropagation();
      if (isPinned && !popoverEl.hidden) {
        closePopover();
      } else {
        openPopover(true);
      }
    });

    if (closeEl) {
      closeEl.addEventListener("click", (ev) => {
        ev.stopPropagation();
        closePopover();
      });
    }

    document.addEventListener("click", (ev) => {
      if (!popoverEl.hidden && !ev.target.closest("#map-legend")) {
        closePopover();
      }
    });

    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape" && !popoverEl.hidden) {
        closePopover();
      }
    });
  }

  // ============================================================================
  // KENARA İTİLEBİLİR 5 SEKTÖRLÜ ÇAPRAZ ANALİZ MOTORU & ÇEKMECE
  // ============================================================================
  const CROSS_STORAGE_KEY = "tr_atlas_cross_drawer_open";
  const CROSS_DOMAIN_ORDER = ["energy", "population", "agriculture", "industry", "tourism"];
  let crossPercentilesCache = null;

  function computePercentileMap(entries, getter) {
    const valid = entries
      .map((item) => ({ name: item.name, val: Number(getter(item)) }))
      .filter((item) => Number.isFinite(item.val));
    const n = valid.length;
    const out = new Map();
    if (n === 0) return out;
    if (n === 1) {
      out.set(valid[0].name, 50);
      return out;
    }
    valid.sort((a, b) => a.val - b.val);
    let i = 0;
    while (i < n) {
      let j = i;
      while (j + 1 < n && valid[j + 1].val === valid[i].val) {
        j += 1;
      }
      const avgRank = (i + j) / 2;
      const pct = Math.max(0, Math.min(100, Math.round((avgRank / (n - 1)) * 100)));
      for (let k = i; k <= j; k += 1) {
        out.set(valid[k].name, pct);
      }
      i = j + 1;
    }
    return out;
  }

  function getCrossPercentiles() {
    if (crossPercentilesCache) return crossPercentilesCache;

    const entries = ATLAS.provinces.map((p) => ({
      name: p.name,
      p,
      sp: getSectProv(p.name) || {},
    }));

    const pTotalMW = computePercentileMap(entries, (e) => e.p.totalMW || 0);
    const pRenewMW = computePercentileMap(entries, (e) => e.p.renewableMW || 0);
    const pRenewShare = computePercentileMap(entries, (e) => e.p.renewableShare || 0);
    const pFossilMW = computePercentileMap(
      entries,
      (e) => (e.p.breakdown?.coal || 0) + (e.p.breakdown?.gas || 0)
    );
    const pSolarMW = computePercentileMap(entries, (e) => e.p.breakdown?.solar || 0);
    const pHydroMW = computePercentileMap(entries, (e) => e.p.breakdown?.hydro || 0);
    const pGeoMW = computePercentileMap(entries, (e) => e.p.breakdown?.geothermal || 0);
    const pCleanAgriMW = computePercentileMap(
      entries,
      (e) =>
        (e.p.breakdown?.solar || 0) +
        (e.p.breakdown?.hydro || 0) +
        (e.p.breakdown?.geothermal || 0)
    );

    const pPopTotal = computePercentileMap(entries, (e) => e.sp.population?.totalPopulation || 0);
    const pPopDensity = computePercentileMap(entries, (e) => e.sp.population?.popDensity || 0);
    const pPopGrowth = computePercentileMap(entries, (e) => e.sp.population?.popGrowthRate ?? 0);
    const pNetMig = computePercentileMap(entries, (e) => e.sp.population?.netMigrationRate ?? 0);
    const pYouthPct = computePercentileMap(entries, (e) => e.sp.population?.youthPct || 0);

    const pAgriArea = computePercentileMap(entries, (e) => e.sp.agriculture?.totalAgriAreaHa || 0);
    const pCattle = computePercentileMap(entries, (e) => e.sp.agriculture?.cattleCount || 0);
    const pSmallRum = computePercentileMap(entries, (e) => e.sp.agriculture?.smallRuminantCount || 0);

    const pSege = computePercentileMap(entries, (e) => 82 - (e.sp.industry?.segeRank || 81));
    const pGdp = computePercentileMap(entries, (e) => e.sp.industry?.gdpPerCapitaUSD || 0);
    const pExport = computePercentileMap(entries, (e) => e.sp.industry?.exportMillionUSD || 0);
    const pOsbEmp = computePercentileMap(entries, (e) => e.sp.industry?.osbEmployment || 0);
    const pIndShare = computePercentileMap(entries, (e) => e.sp.industry?.industrySharePct || 0);
    const pIndElec = computePercentileMap(entries, (e) => e.sp.industry?.industrialElecMWh || 0);

    const pNights = computePercentileMap(entries, (e) => e.sp.tourism?.totalNights || 0);
    const pBeds = computePercentileMap(entries, (e) => e.sp.tourism?.bedCapacity || 0);
    const pForeignShare = computePercentileMap(entries, (e) => e.sp.tourism?.foreignSharePct || 0);

    const compEnergy = computePercentileMap(
      entries,
      (e) => 0.65 * (pTotalMW.get(e.name) || 0) + 0.35 * (pRenewMW.get(e.name) || 0)
    );
    const compPop = computePercentileMap(
      entries,
      (e) =>
        0.45 * (pPopTotal.get(e.name) || 0) +
        0.35 * (pPopDensity.get(e.name) || 0) +
        0.2 * (pPopGrowth.get(e.name) || 0)
    );
    const compAgri = computePercentileMap(
      entries,
      (e) =>
        0.4 * (pAgriArea.get(e.name) || 0) +
        0.3 * (pCattle.get(e.name) || 0) +
        0.3 * (pSmallRum.get(e.name) || 0)
    );
    const compInd = computePercentileMap(
      entries,
      (e) =>
        0.3 * (pSege.get(e.name) || 0) +
        0.25 * (pExport.get(e.name) || 0) +
        0.25 * (pOsbEmp.get(e.name) || 0) +
        0.2 * (pGdp.get(e.name) || 0)
    );
    const compTour = computePercentileMap(
      entries,
      (e) =>
        0.5 * (pNights.get(e.name) || 0) +
        0.3 * (pBeds.get(e.name) || 0) +
        0.2 * (pForeignShare.get(e.name) || 0)
    );

    const byProvince = new Map();
    entries.forEach(({ name }) => {
      byProvince.set(name, {
        scores: {
          energy: compEnergy.get(name) ?? 0,
          population: compPop.get(name) ?? 0,
          agriculture: compAgri.get(name) ?? 0,
          industry: compInd.get(name) ?? 0,
          tourism: compTour.get(name) ?? 0,
        },
        sub: {
          mw: pTotalMW.get(name) ?? 0,
          renewMW: pRenewMW.get(name) ?? 0,
          renewShare: pRenewShare.get(name) ?? 0,
          fossilMW: pFossilMW.get(name) ?? 0,
          solarMW: pSolarMW.get(name) ?? 0,
          hydroMW: pHydroMW.get(name) ?? 0,
          geoMW: pGeoMW.get(name) ?? 0,
          cleanAgriMW: pCleanAgriMW.get(name) ?? 0,
          popTotal: pPopTotal.get(name) ?? 0,
          popDensity: pPopDensity.get(name) ?? 0,
          popGrowth: pPopGrowth.get(name) ?? 0,
          netMig: pNetMig.get(name) ?? 0,
          youthPct: pYouthPct.get(name) ?? 0,
          agriArea: pAgriArea.get(name) ?? 0,
          cattle: pCattle.get(name) ?? 0,
          smallRum: pSmallRum.get(name) ?? 0,
          sege: pSege.get(name) ?? 0,
          gdp: pGdp.get(name) ?? 0,
          exportUSD: pExport.get(name) ?? 0,
          osbEmp: pOsbEmp.get(name) ?? 0,
          indShare: pIndShare.get(name) ?? 0,
          indElec: pIndElec.get(name) ?? 0,
          nights: pNights.get(name) ?? 0,
          beds: pBeds.get(name) ?? 0,
          foreignShare: pForeignShare.get(name) ?? 0,
        },
      });
    });

    crossPercentilesCache = byProvince;
    return crossPercentilesCache;
  }

  function prioritizeCrossInsights(candidates, focusDomain) {
    const clean = candidates.filter(Boolean);
    clean.sort((a, b) => {
      const aExact = a.sectors[0] === focusDomain ? 2 : a.sectors.includes(focusDomain) ? 1 : 0;
      const bExact = b.sectors[0] === focusDomain ? 2 : b.sectors.includes(focusDomain) ? 1 : 0;
      if (bExact !== aExact) return bExact - aExact;
      return b.strength - a.strength;
    });
    return clean.slice(0, 2);
  }

  function buildProvinceCrossInsights(name, focusDomain) {
    const p = provinceMap.get(name);
    const sp = getSectProv(name);
    const pctData = getCrossPercentiles().get(name);
    if (!p || !sp || !pctData) return [];

    const { scores, sub } = pctData;
    const pop = sp.population || {};
    const agri = sp.agriculture || {};
    const ind = sp.industry || {};
    const tour = sp.tourism || {};

    const coalMW = p.breakdown?.coal || 0;
    const gasMW = p.breakdown?.gas || 0;
    const fossilMW = coalMW + gasMW;
    const solarMW = p.breakdown?.solar || 0;
    const hydroMW = p.breakdown?.hydro || 0;
    const geoMW = p.breakdown?.geothermal || 0;
    const livestockTotal = (agri.cattleCount || 0) + (agri.smallRuminantCount || 0);

    const candidates = [];

    // Eksen (a): Sanayi <-> Nüfus
    if (
      scores.industry >= 64 &&
      ind.osbEmployment >= 3000 &&
      ind.industrySharePct >= 15 &&
      sub.popDensity >= 65 &&
      (sub.popGrowth >= 55 || sub.netMig >= 55)
    ) {
      candidates.push({
        id: "ind_pop",
        sectors: ["industry", "population"],
        axisLabel: "Sanayi ↔ Nüfus",
        axisColor: DOMAIN_META.industry.accent,
        strength: (scores.industry + scores.population) / 2 + 8,
        title: "Sanayi Çekimi Nüfus Yoğunluğunu ve Artışı Besliyor",
        text: `${fmtInt(ind.osbEmployment)} OSB istihdamı ve ${fmtDec(ind.exportMillionUSD, 1)} mn $ ihracat gücü (SEGE #${ind.segeRank}), km²'ye ${fmtInt(pop.popDensity)} kişilik yoğunluk ve ${fmtSign(pop.popGrowthRate, 1)}‰ yıllık artışla işgücü çekimini sürdürüyor.`,
      });
    } else if (sub.youthPct >= 72 && sub.popTotal >= 45 && scores.industry <= 35) {
      candidates.push({
        id: "ind_pop",
        sectors: ["population", "industry"],
        axisLabel: "Nüfus ↔ Sanayi",
        axisColor: DOMAIN_META.population.accent,
        strength: (sub.youthPct + (100 - scores.industry)) / 2 + 4,
        title: "Genç Demografiye Karşın Sanayi Kapasitesi Sınırlı",
        text: `Genç nüfus oranının %${fmtDec(pop.youthPct, 1)} (ortanca yaş ${fmtDec(pop.medianAge, 1)}) düzeyinde seyretmesine karşın ${fmtInt(ind.osbEmployment)} OSB istihdamı ve SEGE #${ind.segeRank} konumu emek yoğun sanayi açığına işaret ediyor.`,
      });
    } else if (scores.industry >= 62 && ind.osbEmployment >= 3000 && (sub.popGrowth <= 28 || sub.youthPct <= 25)) {
      candidates.push({
        id: "ind_pop",
        sectors: ["industry", "population"],
        axisLabel: "Sanayi ↔ Nüfus",
        axisColor: DOMAIN_META.industry.accent,
        strength: (scores.industry + (100 - sub.popGrowth)) / 2,
        title: "Güçlü Sanayide Demografik Yavaşlama ve İşgücü Baskısı",
        text: `İl GSYH içinde %${fmtDec(ind.industrySharePct, 1)} sanayi payı ve ${fmtInt(ind.osbEmployment)} OSB istihdamına rağmen ${fmtSign(pop.popGrowthRate, 1)}‰ nüfus seyri (%${fmtDec(pop.youthPct, 1)} genç) orta vadede nitelikli işgücü kısıtı yaratabilir.`,
      });
    }

    // Eksen (b): Tarım <-> Enerji
    if (scores.agriculture >= 65 && sub.cleanAgriMW >= 65) {
      let cleanNote = "";
      if (geoMW >= 150) {
        cleanNote = `${fmtInt(geoMW)} MW jeotermal (JES) kapasitesi kaskad seracılık ve kurutma fırsatı sunarken re-enjeksiyon disiplini tarım toprakları için kritik önem taşır.`;
      } else if (hydroMW >= 400 && solarMW >= 200) {
        cleanNote = `${fmtInt(hydroMW)} MW HES sulama düzenlemesini, ${fmtInt(solarMW)} MW GES ise marjinal/çatı alanlarda temiz tarımsal elektrik üretimini destekliyor.`;
      } else if (solarMW >= 350) {
        cleanNote = `${fmtInt(solarMW)} MW güneş (GES) kapasitesi yüksek ışınımlı platolarda tarımsal sulama pik yükünü karşılarken verimli tarım alanlarıyla arazi dengesi gözetiliyor.`;
      } else {
        cleanNote = `${fmtInt(hydroMW + solarMW)} MW temiz HES/GES gücü havza su ve arazi kullanımında tarım sektörüyle doğrudan etkileşim içinde çalışıyor.`;
      }
      candidates.push({
        id: "agri_energy",
        sectors: ["agriculture", "energy"],
        axisLabel: "Tarım ↔ Enerji",
        axisColor: DOMAIN_META.agriculture.accent,
        strength: (scores.agriculture + sub.cleanAgriMW) / 2 + 5,
        title: "Tarımsal Üretim ile Temiz Enerji Kaynak Sinerjisi",
        text: `${fmtInt(agri.totalAgriAreaHa)} ha işlenen alan ve ${fmtInt(livestockTotal)} baş hayvan varlığı bulunan ilde, ${cleanNote}`,
      });
    } else if (scores.agriculture >= 75 && sub.cleanAgriMW <= 32 && p.totalMW < 400) {
      candidates.push({
        id: "agri_energy",
        sectors: ["agriculture", "energy"],
        axisLabel: "Tarım ↔ Enerji",
        axisColor: DOMAIN_META.agriculture.accent,
        strength: (scores.agriculture + (100 - sub.cleanAgriMW)) / 2,
        title: "Güçlü Tarım-Hayvancılık Tabanında Atıl Biyogaz ve GES Potansiyeli",
        text: `${fmtInt(agri.totalAgriAreaHa)} ha tarım alanı ve ${fmtInt(livestockTotal)} büyükbaş-küçükbaş varlığına karşın ${fmtInt(solarMW)} MW GES ile toplam ${fmtInt(p.totalMW)} MW kurulu güç, gübre biyogazı ve tarımsal öz tüketim fırsatını öne çıkarıyor.`,
      });
    }

    // Eksen (c): Turizm <-> Sanayi / Enerji
    if (
      scores.tourism >= 68 &&
      (coalMW >= 300 || (fossilMW >= 1000 && scores.industry >= 70 && ind.industrySharePct >= 18))
    ) {
      const fossilDetail =
        coalMW >= 300
          ? `${fmtInt(coalMW)} MW kömür (${fmtInt(fossilMW)} MW toplam fosil)`
          : `${fmtInt(fossilMW)} MW doğalgaz/fosil kurulu güç ve %${fmtDec(ind.industrySharePct, 1)} sanayi payı`;
      candidates.push({
        id: "tour_ind_energy",
        sectors: ["tourism", "industry", "energy"],
        axisLabel: "Turizm ↔ Sanayi / Enerji",
        axisColor: DOMAIN_META.tourism.accent,
        strength: (scores.tourism + Math.max(sub.fossilMW, scores.industry)) / 2 + 4,
        title: "Yoğun Turizm Kapasitesi ile Fosil / Sanayi Arazi Dengesi",
        text: `Yıllık ${fmtInt(tour.totalNights)} geceleme ve ${fmtInt(tour.bedCapacity)} belgeli yatak kapasitesi, ildeki ${fossilDetail} yoğunluğuyla kıyı, hava kalitesi ve arazi paylaşımında ekolojik denge yönetimi gerektiriyor.`,
      });
    } else if (
      scores.tourism >= 68 &&
      coalMW === 0 &&
      (p.renewableShare >= 60 || ind.industrySharePct <= 18)
    ) {
      const indClause =
        ind.industrySharePct <= 18
          ? `%${fmtDec(ind.industrySharePct, 1)} düzeyindeki düşük sanayi ağırlığıyla`
          : `kömürsüz üretimi (%${fmtDec(ind.industrySharePct, 1)} sanayi payı) ile`;
      candidates.push({
        id: "tour_ind_energy",
        sectors: ["tourism", "energy", "industry"],
        axisLabel: "Turizm ↔ Enerji / Sanayi",
        axisColor: DOMAIN_META.tourism.accent,
        strength: (scores.tourism + p.renewableShare) / 2,
        title: "Hizmet & Turizm Odaklı Yapıda Düşük Karbon Uyum Avantajı",
        text: `${fmtInt(tour.totalNights)} geceleme (%${fmtDec(tour.foreignSharePct, 1)} yabancı payı) üreten turizm ekonomisi, %${fmtDec(p.renewableShare, 1)} yenilenebilir enerji payı ve ${indClause} doğal çekiciliğini koruyor.`,
      });
    }

    // Eksen (d): Enerji <-> Sanayi
    if (scores.industry >= 68 && p.totalMW >= 1100 && p.renewableShare >= 48) {
      candidates.push({
        id: "energy_ind",
        sectors: ["energy", "industry"],
        axisLabel: "Enerji ↔ Sanayi",
        axisColor: DOMAIN_META.energy.accent,
        strength: (scores.industry + p.renewableShare) / 2 + 6,
        title: "İhracatçı Sanayiye Yeşil Enerji Rekabetçiliği (SKDM Avantajı)",
        text: `${fmtDec(ind.exportMillionUSD, 1)} mn $ ihracat ve ${fmtInt(ind.industrialElecMWh)} MWh sanayi tüketimi üreten il, ${fmtInt(p.totalMW)} MW kurulu güçte yenilenebilir payını %${fmtDec(p.renewableShare, 1)} seviyesinde tutarak AB Sınırda Karbon uyumunu güçlendiriyor.`,
      });
    } else if ((scores.industry >= 64 || sub.indElec >= 75) && fossilMW >= 700 && p.renewableShare < 42) {
      candidates.push({
        id: "energy_ind",
        sectors: ["energy", "industry"],
        axisLabel: "Enerji ↔ Sanayi",
        axisColor: DOMAIN_META.energy.accent,
        strength: (Math.max(scores.industry, sub.indElec) + (100 - p.renewableShare)) / 2 + 5,
        title: "Yüksek Sanayi Talebinde Fosil Ağırlıklı Şebeke Bağımlılığı",
        text: `${fmtDec(ind.exportMillionUSD, 1)} mn $ ihracat ve ${fmtInt(ind.industrialElecMWh)} MWh sanayi elektrik talebine karşın %${fmtDec(p.renewableShare, 1)} yenilenebilir (${fmtInt(fossilMW)} MW fosil) payı, sanayi çatı GES ve yeşil PPA dönüşümünü stratejik kılıyor.`,
      });
    } else if (scores.industry >= 68 && p.totalMW < 900) {
      candidates.push({
        id: "energy_ind",
        sectors: ["industry", "energy"],
        axisLabel: "Enerji ↔ Sanayi",
        axisColor: DOMAIN_META.energy.accent,
        strength: (scores.industry + (100 - sub.mw)) / 2 + 2,
        title: "Güçlü Sanayi Kümesine Karşın Sınırlı Yerel Üretim Kapasitesi",
        text: `${fmtInt(ind.osbEmployment)} OSB istihdamı ve ${fmtInt(ind.industrialElecMWh)} MWh sanayi talebine rağmen yerel ${fmtInt(p.totalMW)} MW kurulu güç tüketimi tek başına karşılayamıyor; il şebekede net alıcı konumunda.`,
      });
    } else if (p.renewableMW >= 1200 && p.renewableShare >= 85 && scores.industry <= 48) {
      candidates.push({
        id: "energy_ind",
        sectors: ["energy", "industry"],
        axisLabel: "Enerji ↔ Sanayi",
        axisColor: DOMAIN_META.energy.accent,
        strength: (sub.renewMW + (100 - scores.industry)) / 2 + 3,
        title: "Düşük Sanayi Yüküne Karşın Ulusal Şebekeye Temiz Güç İhracı",
        text: `${fmtInt(ind.industrialElecMWh)} MWh düzeyindeki sınırlı sanayi tüketimine karşılık %${fmtDec(p.renewableShare, 1)} yenilenebilir paylı ${fmtInt(p.totalMW)} MW kurulu güç, ili büyük metropol ve OSB havzalarının temiz enerji tedarikçisine dönüştürüyor.`,
      });
    }

    return prioritizeCrossInsights(candidates, focusDomain);
  }

  function buildNationalCrossInsights(focusDomain) {
    const ns = ATLAS.nationalStats || {};
    const popS = SECT.nationalSummaries?.population || {};
    const agriS = SECT.nationalSummaries?.agriculture || {};
    const indS = SECT.nationalSummaries?.industry || {};
    const tourS = SECT.nationalSummaries?.tourism || {};

    const candidates = [
      {
        id: "energy_ind",
        sectors: ["energy", "industry"],
        axisLabel: "Enerji ↔ Sanayi",
        axisColor: DOMAIN_META.energy.accent,
        strength: 95,
        title: "128,6 GW Şebeke Dönüşümü ve 273,4 Mr $ Sanayi İhracatı",
        text: `Ulusal kurulu güçte %${fmtDec(ns.renewableSharePct, 1)} (${fmtInt(ns.renewableTotalMW)} MW) yenilenebilir ve %${fmtDec(ns.domesticSharePct, 1)} yerli payı, ${fmtInt(indS.totalOSBCount)} OSB ve ${fmtDec(indS.totalExportBillionUSD, 1)} milyar $ ihracatın karbon ayak izini düşürme yarışında temel kaldıraçtır.`,
      },
      {
        id: "ind_pop",
        sectors: ["industry", "population"],
        axisLabel: "Sanayi ↔ Nüfus",
        axisColor: DOMAIN_META.industry.accent,
        strength: 93,
        title: "Yüksek Kentleşme ile OSB İstihdamının Bölgesel Kutuplaşması",
        text: `${fmtInt(popS.totalPopulation)} nüfusun %${fmtDec(popS.urbanRatePct, 1)}'inin kentlerde yoğunlaştığı Türkiye'de, kişi başı ${fmtInt(indS.gdpPerCapitaUSD)} $ GSYH ve yüksek teknoloji imalatı Marmara-Ankara-Ege koridorunda demografik çekim yaratmaktadır.`,
      },
      {
        id: "agri_energy",
        sectors: ["agriculture", "energy"],
        axisLabel: "Tarım ↔ Enerji",
        axisColor: DOMAIN_META.agriculture.accent,
        strength: 91,
        title: "23,2 Mn Ha Tarım Havzalarında GES ve HES Sinerjisi",
        text: `${fmtInt(agriS.totalAgriAreaHa)} ha işlenen alan ve 75,6 milyon büyükbaş-küçükbaş varlığı; 29.422 MW GES (26.076 MW lisanssız) ve 32.301 MW HES ile sulama enerjisi ve marjinal arazi yönetiminde doğrudan kesişir.`,
      },
      {
        id: "tour_ind_energy",
        sectors: ["tourism", "industry", "energy"],
        axisLabel: "Turizm ↔ Sanayi / Enerji",
        axisColor: DOMAIN_META.tourism.accent,
        strength: 89,
        title: "1,94 Mn Turizm Yatak Kapasitesi ve Ekolojik Arazi Dengesi",
        text: `Bakanlık belgeli ~1,94 milyon yatak ve 252,3 milyon takip edilen geceleme yoğunluğunun Batı/Güney kıyılarında kümelenmesi; termik santral emisyonları ve ağır sanayiyle kıyı/doğa koruma dengesini zorunlu kılar.`,
      },
    ];

    return prioritizeCrossInsights(candidates, focusDomain);
  }

  function setCrossDrawerOpen(open, persist = true) {
    const drawerEl = document.getElementById("cross-drawer");
    const mapStageEl = document.getElementById("map-stage");
    const tabBtn = document.getElementById("cross-drawer-tab");
    const mobileBar = document.getElementById("cross-drawer-mobile-bar");
    const chevronEl = document.getElementById("cross-mobile-chevron");
    if (!drawerEl) return;

    drawerEl.classList.toggle("is-open", open);
    if (mapStageEl) mapStageEl.classList.toggle("is-cross-open", open);
    if (tabBtn) tabBtn.setAttribute("aria-expanded", open ? "true" : "false");
    if (mobileBar) mobileBar.setAttribute("aria-expanded", open ? "true" : "false");
    if (chevronEl) chevronEl.textContent = open ? "▾" : "▴";

    if (persist) {
      try {
        localStorage.setItem(CROSS_STORAGE_KEY, open ? "1" : "0");
      } catch (_err) {
        // storage kısıtlıysa sessiz geç
      }
    }
  }

  function renderCrossAnalysisDrawer() {
    const bodyEl = document.getElementById("cross-drawer-body");
    const scopeEl = document.getElementById("cross-drawer-scope");
    const mobileScopeEl = document.getElementById("cross-mobile-scope");
    if (!bodyEl) return;

    const focusDomain = state.selectedProvince ? state.panelDomain : state.activeDomain;

    if (state.selectedProvince && provinceMap.has(state.selectedProvince)) {
      const p = provinceMap.get(state.selectedProvince);
      const pctData = getCrossPercentiles().get(p.name);
      if (scopeEl) scopeEl.textContent = `${p.name} (${p.plate}) · ${p.region}`;
      if (mobileScopeEl) mobileScopeEl.textContent = p.name;

      const orderedDomains = [
        focusDomain,
        ...CROSS_DOMAIN_ORDER.filter((d) => d !== focusDomain),
      ];

      const scoresHtml = orderedDomains
        .map((dom) => {
          const meta = DOMAIN_META[dom];
          const val = pctData?.scores?.[dom] ?? 0;
          const isPrimary = dom === focusDomain;
          return `
            <div class="cross-score-row ${isPrimary ? "is-primary" : ""}">
              <div class="cross-score-meta">
                <span>${meta.icon} ${esc(meta.short)}</span>
                <strong>%${val} dilim</strong>
              </div>
              <div class="cross-score-track">
                <div class="cross-score-fill" style="width:${Math.max(4, val)}%;background:${meta.accent}"></div>
              </div>
            </div>
          `;
        })
        .join("");

      const insights = buildProvinceCrossInsights(p.name, focusDomain);
      const insightsHtml = insights.length
        ? `<div class="cross-insights-list">${insights
            .map(
              (ins) => `
                <article class="cross-insight-card" style="--axis-color:${ins.axisColor}">
                  <span class="cross-axis-badge">${esc(ins.axisLabel)}</span>
                  <h4 class="cross-insight-title">${esc(ins.title)}</h4>
                  <p class="cross-insight-text">${esc(ins.text)}</p>
                </article>
              `
            )
            .join("")}</div>`
        : `<div class="cross-empty-note">${esc(p.name)} ili 5 sektörde 81 il geneline göre dengeli/orta yoğunluklu bir profil sergiliyor; belirgin bir sektörler arası kutuplaşma veya yapısal darboğaz tespit edilmedi.</div>`;

      bodyEl.innerHTML = `
        <div class="cross-scores-card">
          <div class="cross-scores-title">
            <span>5 Sektör 81 İl Yüzdeliği</span>
            <span class="cross-scope-pill">${esc(DOMAIN_META[focusDomain].short)} Öncelikli</span>
          </div>
          <div class="cross-scores-list">${scoresHtml}</div>
        </div>
        ${insightsHtml}
      `;
      return;
    }

    // Türkiye geneli özeti
    if (scopeEl) scopeEl.textContent = "Türkiye Geneli · 81 İl";
    if (mobileScopeEl) mobileScopeEl.textContent = "Türkiye Geneli";

    const ns = ATLAS.nationalStats || {};
    const popS = SECT.nationalSummaries?.population || {};
    const agriS = SECT.nationalSummaries?.agriculture || {};
    const indS = SECT.nationalSummaries?.industry || {};
    const tourS = SECT.nationalSummaries?.tourism || {};

    const natRows = {
      energy: { metric: `${fmtInt(ns.officialTotalMW)} MW (%${fmtDec(ns.renewableSharePct, 1)} YEK)`, bar: 86 },
      population: { metric: `${fmtDec((popS.totalPopulation || 0) / 1e6, 2)} Mn · %${fmtDec(popS.urbanRatePct, 1)} Kent`, bar: 84 },
      agriculture: { metric: `${fmtDec((agriS.totalAgriAreaHa || 0) / 1e6, 2)} Mn ha Tarım`, bar: 80 },
      industry: { metric: `${fmtDec(indS.totalExportBillionUSD, 1)} Mr $ · ${fmtInt(indS.totalOSBCount)} OSB`, bar: 88 },
      tourism: { metric: `${fmtDec(tourS.officialLicensedBedsMillion, 2)} Mn Yatak`, bar: 82 },
    };

    const orderedNat = [focusDomain, ...CROSS_DOMAIN_ORDER.filter((d) => d !== focusDomain)];
    const natScoresHtml = orderedNat
      .map((dom) => {
        const meta = DOMAIN_META[dom];
        const info = natRows[dom];
        return `
          <div class="cross-score-row ${dom === focusDomain ? "is-primary" : ""}">
            <div class="cross-score-meta">
              <span>${meta.icon} ${esc(meta.short)}</span>
              <strong>${esc(info.metric)}</strong>
            </div>
            <div class="cross-score-track">
              <div class="cross-score-fill" style="width:${info.bar}%;background:${meta.accent}"></div>
            </div>
          </div>
        `;
      })
      .join("");

    const natInsights = buildNationalCrossInsights(focusDomain);
    bodyEl.innerHTML = `
      <div class="cross-scores-card">
        <div class="cross-scores-title">
          <span>5 Sektör Ulusal Ölçek</span>
          <span class="cross-scope-pill">${esc(DOMAIN_META[focusDomain].short)} Öncelikli</span>
        </div>
        <div class="cross-scores-list">${natScoresHtml}</div>
      </div>
      <div class="cross-insights-list">
        ${natInsights
          .map(
            (ins) => `
              <article class="cross-insight-card" style="--axis-color:${ins.axisColor}">
                <span class="cross-axis-badge">${esc(ins.axisLabel)}</span>
                <h4 class="cross-insight-title">${esc(ins.title)}</h4>
                <p class="cross-insight-text">${esc(ins.text)}</p>
              </article>
            `
          )
          .join("")}
      </div>
    `;
  }

  function initCrossAnalysisDrawer() {
    const drawerEl = document.getElementById("cross-drawer");
    const tabBtn = document.getElementById("cross-drawer-tab");
    const closeBtn = document.getElementById("cross-drawer-close");
    const mobileBar = document.getElementById("cross-drawer-mobile-bar");
    const panelEl = document.getElementById("cross-drawer-panel");
    if (!drawerEl) return;

    let initialOpen = false;
    try {
      initialOpen = localStorage.getItem(CROSS_STORAGE_KEY) === "1";
    } catch (_err) {
      initialOpen = false;
    }

    setCrossDrawerOpen(initialOpen, false);
    renderCrossAnalysisDrawer();

    const toggleDrawer = () => {
      setCrossDrawerOpen(!drawerEl.classList.contains("is-open"), true);
    };

    if (tabBtn) tabBtn.addEventListener("click", toggleDrawer);
    if (mobileBar) mobileBar.addEventListener("click", toggleDrawer);
    if (closeBtn) {
      closeBtn.addEventListener("click", () => setCrossDrawerOpen(false, true));
    }
    if (panelEl) {
      panelEl.addEventListener("wheel", (e) => e.stopPropagation(), { passive: true });
    }
  }

  // Başlat
  initMap();
  initMultiSearch();
  initLayerInfoPopover();
  initCrossAnalysisDrawer();
  updateLayerInfoContent();
  renderOverviewPanel();
  /* =====================================================================
     URL DURUM YÖNETİMİ (DEEP LINKING) & PAYLAŞIM
     ===================================================================== */
  const URL_VIEW_TO_SLUG = {
    map: "harita",
    sources: "kaynaklar",
    compare: "karsilastir",
    datasources: "verikaynaklari",
  };
  const URL_SLUG_TO_VIEW = {
    harita: "map",
    map: "map",
    kaynaklar: "sources",
    sources: "sources",
    karsilastir: "compare",
    compare: "compare",
    verikaynaklari: "datasources",
    datasources: "datasources",
  };
  const URL_DOMAIN_TO_SLUG = {
    energy: "enerji",
    population: "nufus",
    agriculture: "tarim",
    industry: "sanayi",
    tourism: "turizm",
  };
  const URL_SLUG_TO_DOMAIN = {
    enerji: "energy",
    energy: "energy",
    nufus: "population",
    population: "population",
    tarim: "agriculture",
    agriculture: "agriculture",
    sanayi: "industry",
    industry: "industry",
    turizm: "tourism",
    tourism: "tourism",
  };
  const DEFAULT_DOMAIN_LAYER = {
    energy: "dominant",
    population: "pop_density",
    agriculture: "agri_spec",
    industry: "ind_sege",
    tourism: "tour_type",
  };

  let _isRestoringFromUrl = false;

  function findProvinceByPlate(rawPlate) {
    if (!rawPlate) return null;
    const cleaned = String(rawPlate).trim();
    if (!/^\d{1,2}$/.test(cleaned)) return null;
    const padded = cleaned.padStart(2, "0");
    return ATLAS.provinces.find((p) => p.plate === padded) || null;
  }

  function syncUrlState() {
    if (_isRestoringFromUrl) return;
    if (typeof window === "undefined" || !window.history || !window.history.replaceState) return;
    try {
      const params = new URLSearchParams();
      const view = state.activeView || "map";
      if (view !== "map" && URL_VIEW_TO_SLUG[view]) {
        params.set("gorunum", URL_VIEW_TO_SLUG[view]);
      }

      if (view === "compare") {
        const pA = provinceMap.get(state.compareA);
        const pB = provinceMap.get(state.compareB);
        if (pA) params.set("il1", pA.plate);
        if (pB) params.set("il2", pB.plate);
        if (state.compareDomain && state.compareDomain !== "all") {
          params.set("sektor", URL_DOMAIN_TO_SLUG[state.compareDomain] || state.compareDomain);
        }
      } else if (view === "map") {
        const dom = state.activeDomain || "energy";
        if (dom !== "energy" && URL_DOMAIN_TO_SLUG[dom]) {
          params.set("sektor", URL_DOMAIN_TO_SLUG[dom]);
        }
        if (state.selectedProvince) {
          const p = provinceMap.get(state.selectedProvince);
          if (p) params.set("il", p.plate);
        }
        if (state.regionFilter && state.regionFilter !== "all") {
          params.set("bolge", state.regionFilter);
        }
        const defaultLayer = DEFAULT_DOMAIN_LAYER[dom] || "dominant";
        if (state.layerMode && state.layerMode !== defaultLayer) {
          params.set("katman", state.layerMode);
        }
      }

      const qs = params.toString();
      const nextUrl = qs
        ? `${window.location.pathname}?${qs}${window.location.hash}`
        : `${window.location.pathname}${window.location.hash}`;
      window.history.replaceState(null, "", nextUrl);
    } catch (_) {
      // ignore History API restrictions
    }
  }

  function restoreStateFromUrl() {
    if (typeof window === "undefined" || !window.location.search) return;
    _isRestoringFromUrl = true;
    try {
      const params = new URLSearchParams(window.location.search);
      const rawView = (params.get("gorunum") || "").trim().toLowerCase();
      const rawDomain = (params.get("sektor") || "").trim().toLowerCase();
      const rawRegion = (params.get("bolge") || "").trim();
      const rawLayer = (params.get("katman") || "").trim();
      const rawPlate = params.get("il");
      const rawPlate1 = params.get("il1");
      const rawPlate2 = params.get("il2");

      const targetView = URL_SLUG_TO_VIEW[rawView] || "map";
      const targetDomain = URL_SLUG_TO_DOMAIN[rawDomain] || null;

      if (targetView === "compare") {
        const p1 = findProvinceByPlate(rawPlate1);
        const p2 = findProvinceByPlate(rawPlate2);
        const selA = document.getElementById("compare-select-a");
        const selB = document.getElementById("compare-select-b");
        if (p1) {
          state.compareA = p1.name;
          if (selA) selA.value = p1.name;
        }
        if (p2) {
          state.compareB = p2.name;
          if (selB) selB.value = p2.name;
        }
        if (targetDomain) {
          state.compareDomain = targetDomain;
          const cTabs = document.getElementById("compare-domain-tabs");
          if (cTabs) {
            cTabs.querySelectorAll(".compare-domain-btn").forEach((b) => {
              const active = b.getAttribute("data-cdomain") === targetDomain;
              b.classList.toggle("is-active", active);
              b.setAttribute("aria-selected", active ? "true" : "false");
            });
          }
        }
        renderCompareCards();
        switchView("compare");
      } else {
        if (targetDomain && targetDomain !== state.activeDomain) {
          switchDomain(targetDomain);
        }

        const activeDom = state.activeDomain || "energy";
        let needsMapUpdate = false;

        if (rawRegion && regionSelect) {
          const validRegion = Array.from(regionSelect.options).some((o) => o.value === rawRegion);
          if (validRegion) {
            regionSelect.value = rawRegion;
            state.regionFilter = rawRegion;
            needsMapUpdate = true;
          }
        }

        if (rawLayer && DOMAIN_META[activeDom]) {
          const validLayer = DOMAIN_META[activeDom].layers.some((l) => l.value === rawLayer);
          if (validLayer) {
            state.layerMode = rawLayer;
            DOMAIN_LAYER_MEMORY[activeDom] = rawLayer;
            if (activeDom === "energy") state.energyLayerMode = rawLayer;
            if (layerSelect) layerSelect.value = rawLayer;
            if (activeDom === "agriculture") syncAgriSubSwitchFromLayer(rawLayer);
            needsMapUpdate = true;
          }
        }

        if (needsMapUpdate) {
          updateMapVisuals();
        }

        const prov = findProvinceByPlate(rawPlate);
        if (prov) {
          selectProvince(prov.name, true);
        }

        if (targetView !== "map") {
          switchView(targetView);
        }
      }
    } catch (_) {
      // Hatalı parametrelerde sessizce varsayılan görünüme düş
    } finally {
      _isRestoringFromUrl = false;
      syncUrlState();
    }
  }

  function copyCurrentUrl(btn) {
    syncUrlState();
    const url = window.location.href;
    const origText = btn.getAttribute("data-orig-label") || btn.textContent;
    btn.setAttribute("data-orig-label", origText);

    function showFeedback() {
      btn.textContent = "✓ Kopyalandı";
      btn.classList.add("is-copied");
      clearTimeout(btn._copyTimer);
      btn._copyTimer = setTimeout(() => {
        btn.textContent = btn.getAttribute("data-orig-label") || origText;
        btn.classList.remove("is-copied");
      }, 2000);
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard
        .writeText(url)
        .then(showFeedback)
        .catch(() => {
          fallbackCopy(url, showFeedback);
        });
    } else {
      fallbackCopy(url, showFeedback);
    }
  }

  function fallbackCopy(text, onDone) {
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      onDone();
    } catch (_) {
      // ignore clipboard errors
    }
  }

  function initWelcomeModal() {
    const modal = document.getElementById("welcome-modal");
    const closeX = document.getElementById("welcome-close-x");
    const closeBtn = document.getElementById("welcome-close-btn");
    const dontShowBtn = document.getElementById("welcome-dont-show");
    if (!modal) return;

    const STORAGE_KEY = "tr_atlas_welcome_dismissed";
    let dismissed = false;
    try {
      dismissed = window.localStorage.getItem(STORAGE_KEY) === "1";
    } catch (_) {
      dismissed = false;
    }
    if (dismissed) return;

    // Karusel kontrolü
    const carousel = document.getElementById("welcome-carousel");
    const track = document.getElementById("welcome-carousel-track");
    const prevBtn = document.getElementById("welcome-prev");
    const nextBtn = document.getElementById("welcome-next");
    const dots = Array.from(modal.querySelectorAll(".welcome-dot"));
    const slideCount = dots.length || 3;
    let currentSlide = 0;
    let autoTimer = null;

    function goToSlide(idx) {
      currentSlide = (idx + slideCount) % slideCount;
      if (track) {
        track.style.transform = `translateX(-${currentSlide * 100}%)`;
      }
      dots.forEach((dot, i) => {
        const active = i === currentSlide;
        dot.classList.toggle("is-active", active);
        dot.setAttribute("aria-selected", active ? "true" : "false");
      });
    }

    function stopAuto() {
      if (autoTimer) {
        clearInterval(autoTimer);
        autoTimer = null;
      }
    }

    function startAuto() {
      stopAuto();
      if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      autoTimer = setInterval(() => goToSlide(currentSlide + 1), 4500);
    }

    if (prevBtn) {
      prevBtn.addEventListener("click", () => {
        goToSlide(currentSlide - 1);
        startAuto();
      });
    }
    if (nextBtn) {
      nextBtn.addEventListener("click", () => {
        goToSlide(currentSlide + 1);
        startAuto();
      });
    }
    dots.forEach((dot) => {
      dot.addEventListener("click", () => {
        const idx = parseInt(dot.getAttribute("data-slide") || "0", 10);
        goToSlide(idx);
        startAuto();
      });
    });
    if (carousel) {
      carousel.addEventListener("mouseenter", stopAuto);
      carousel.addEventListener("mouseleave", startAuto);
    }

    function closeModal(persist) {
      stopAuto();
      if (persist) {
        try {
          window.localStorage.setItem(STORAGE_KEY, "1");
        } catch (_) {
          // ignore storage quota/privacy errors
        }
      }
      modal.hidden = true;
      document.removeEventListener("keydown", onKeyDown);
    }

    function onKeyDown(ev) {
      if (ev.key === "Escape") closeModal(false);
      else if (ev.key === "ArrowLeft") {
        goToSlide(currentSlide - 1);
        startAuto();
      } else if (ev.key === "ArrowRight") {
        goToSlide(currentSlide + 1);
        startAuto();
      }
    }

    if (closeX) closeX.addEventListener("click", () => closeModal(false));
    if (closeBtn) closeBtn.addEventListener("click", () => closeModal(false));
    if (dontShowBtn) dontShowBtn.addEventListener("click", () => closeModal(true));
    modal.addEventListener("click", (ev) => {
      if (ev.target === modal) closeModal(false);
    });
    document.addEventListener("keydown", onKeyDown);

    goToSlide(0);
    modal.hidden = false;
    startAuto();
    if (closeBtn) closeBtn.focus();
  }

  renderSourcesView();
  renderDataSourcesView();
  initCompareView();
  bindEvents();
  restoreStateFromUrl();
  initWelcomeModal();
})();
