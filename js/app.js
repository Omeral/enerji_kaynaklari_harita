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
    sourceFilter: "all",
    regionFilter: "all",
    layerMode: "dominant",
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
      legendEl.innerHTML = `
        <div class="legend-item"><span class="legend-swatch" style="background:${meta.color}"></span><strong>${meta.label} Kurulu Güç Yoğunluğu</strong> (Koyu/canlı ton = daha yüksek MW)</div>
      `;
      return;
    }

    if (state.layerMode === "dominant") {
      legendEl.innerHTML = Object.entries(SOURCE_META)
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
      legendEl.innerHTML = stops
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
      legendEl.innerHTML = stops
        .map((s) => `<div class="legend-item"><span class="legend-swatch" style="background:${s.c}"></span>${s.t}</div>`)
        .join("");
    } else if (state.layerMode === "sustainability") {
      const stops = [
        { c: "#059669", t: "82–98 (Çok Yüksek)" },
        { c: "#10B981", t: "65–81 (İyi)" },
        { c: "#F59E0B", t: "48–64 (Geçiş)" },
        { c: "#EF4444", t: "< 48 (Yüksek Fosil)" },
      ];
      legendEl.innerHTML = stops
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
    state.selectedProvince = name;
    updateMapVisuals();
    renderProvinceDetail(p);
    if (shouldFocusMap) {
      focusOnProvince(p);
    }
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

      searchDropdown.querySelectorAll("[data-pick]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const name = btn.getAttribute("data-pick");
          searchInput.value = name;
          searchDropdown.hidden = true;
          selectProvince(name, true);
        });
      });
    });

    document.addEventListener("click", (ev) => {
      if (!ev.target.closest(".search-wrap")) {
        searchDropdown.hidden = true;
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
    });
    selB.addEventListener("change", () => {
      state.compareB = selB.value;
      renderCompareCards();
    });

    document.querySelectorAll(".preset-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.compareA = btn.getAttribute("data-a");
        state.compareB = btn.getAttribute("data-b");
        selA.value = state.compareA;
        selB.value = state.compareB;
        renderCompareCards();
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
      btn.classList.toggle("is-active", btn.getAttribute("data-view") === view);
    });
    document.getElementById("view-map").hidden = view !== "map";
    document.getElementById("view-sources").hidden = view !== "sources";
    document.getElementById("view-compare").hidden = view !== "compare";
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

    // Filtreler
    document.querySelectorAll(".source-pill").forEach((btn) => {
      btn.addEventListener("click", () => setSourceFilter(btn.getAttribute("data-source")));
    });

    regionSelect.addEventListener("change", () => {
      state.regionFilter = regionSelect.value;
      updateMapVisuals();
    });

    layerSelect.addEventListener("change", () => {
      state.layerMode = layerSelect.value;
      updateMapVisuals();
    });

    megaPinsToggle.addEventListener("change", () => {
      state.showMegaPins = megaPinsToggle.checked;
      renderMegaPins();
    });

    // Hızlı İl Seçimi Butonları
    document.querySelectorAll(".quick-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectProvince(btn.getAttribute("data-province"), true);
      });
    });

    // Sekme Navigasyonu
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => switchView(btn.getAttribute("data-view")));
    });

    // Tema Değiştirici
    const themeToggle = document.getElementById("theme-toggle");
    const themeIcon = document.getElementById("theme-icon");
    themeToggle.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme") || "dark";
      const next = current === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      themeIcon.textContent = next === "dark" ? "☀️" : "🌙";
    });
  }

  // Başlat
  initMap();
  initSearch();
  renderOverviewPanel();
  renderSourcesView();
  initCompareView();
  bindEvents();
})();
