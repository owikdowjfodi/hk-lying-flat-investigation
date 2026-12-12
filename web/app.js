/* Hong Kong Lying Flat — Editorial Website Interactive Application
 * 100% driven by window.HK_MASTER_DATA (compiled from data/master_data.json)
 * Zero external CDN dependencies, 100% offline-safe
 */
(function () {
  const DATA = window.HK_MASTER_DATA;
  if (!DATA) {
    console.error("HK_MASTER_DATA missing. Run scripts/sync_web_data.py first.");
    return;
  }

  const tooltip = document.getElementById("chart-tooltip");
  function showTip(evt, html) {
    tooltip.innerHTML = html;
    tooltip.style.opacity = "1";
    const x = Math.min(window.innerWidth - 280, evt.clientX + 14);
    const y = Math.max(12, evt.clientY - 12);
    tooltip.style.left = x + "px";
    tooltip.style.top = y + "px";
  }
  function hideTip() {
    tooltip.style.opacity = "0";
  }

  // Reading progress bar
  const progEl = document.getElementById("progress-fill");
  window.addEventListener("scroll", () => {
    const h = document.documentElement;
    const pct = (h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight)) * 100;
    progEl.style.width = Math.min(100, Math.max(0, pct)) + "%";
  }, { passive: true });

  // 1. Render 8-KPI Broadsheet Ticker
  const kpiWrap = document.getElementById("kpi-strip");
  const alertIds = new Set(["kpi_housing_multiple", "kpi_mobility_pessimism", "kpi_workplace_burnout", "kpi_tfr"]);
  const tealIds = new Set(["kpi_prh_income_cap", "kpi_prh_lying_flat"]);
  DATA.headline_kpis.forEach((k) => {
    const cls = alertIds.has(k.id) ? "alert" : (tealIds.has(k.id) ? "teal" : "");
    const formatted = k.unit === "HKD/month"
      ? "HK$" + Number(k.value).toLocaleString()
      : (k.unit === "%" ? k.value.toFixed(1) + "%" : (k.unit.startsWith("x") ? k.value.toFixed(1) + "×" : k.value));
    const unitLabel = (k.unit === "%" || k.unit.startsWith("x") || k.unit === "HKD/month") ? "" : `<span class="kpi-unit">${k.unit}</span>`;
    kpiWrap.insertAdjacentHTML("beforeend", `
      <div class="kpi-card ${cls}">
        <div class="kpi-label">${k.label}</div>
        <div class="kpi-value">${formatted}${unitLabel}</div>
        <div class="kpi-context">${k.context}</div>
        <div class="kpi-source">${k.source} · ${k.period}</div>
      </div>
    `);
  });

  // 2. Chart 1: Housing Affordability Multiple OR RVD Price vs Rental Divergence
  let housingMode = "demographia";
  const housingSvg = document.getElementById("chart-housing");
  function renderHousingChart() {
    const W = 620, H = 310, m = { t: 28, r: 28, b: 42, l: 48 };
    const iw = W - m.l - m.r, ih = H - m.t - m.b;
    const rows = DATA.housing_affordability_series;
    let svg = `<title>Hong Kong Housing Affordability and RVD Price vs. Rental Divergence (2019–2025)</title><desc>Demographia median multiple declined from 23.2x in 2021 to 14.1x in 2025 while RVD rents rose to 196.7, above their 2019 annual average.</desc>`;

    if (housingMode === "demographia") {
      const yMax = 25;
      const xAt = (i) => m.l + (i / (rows.length - 1)) * iw;
      const yAt = (v) => m.t + ih - (v / yMax) * ih;

      [0, 5, 10, 15, 20, 25].forEach((v) => {
        const y = yAt(v);
        svg += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="#E5E0D6" stroke-width="1"/>`;
        svg += `<text x="${m.l - 8}" y="${y + 4}" text-anchor="end" font-family="Consolas" font-size="11" fill="#6E7680">${v}×</text>`;
      });

      const y9 = yAt(9.0);
      svg += `<line x1="${m.l}" y1="${y9}" x2="${W - m.r}" y2="${y9}" stroke="#C98A2E" stroke-dasharray="5,4" stroke-width="1.5"/>`;
      svg += `<text x="${W - m.r}" y="${y9 - 6}" text-anchor="end" font-family="Consolas" font-size="10.5" fill="#9E6817" font-weight="700">9.0× "Impossibly Unaffordable" Threshold</text>`;

      const pts = rows.map((r, i) => [xAt(i), yAt(r.demographia_multiple)]);
      const lineD = pts.map((p, i) => (i === 0 ? "M" : "L") + p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
      const areaD = lineD + ` L${pts[pts.length - 1][0]},${yAt(0)} L${pts[0][0]},${yAt(0)} Z`;
      svg += `<path d="${areaD}" fill="rgba(200,62,43,0.10)"/>`;
      svg += `<path d="${lineD}" fill="none" stroke="#C83E2B" stroke-width="3"/>`;

      rows.forEach((r, i) => {
        const [x, y] = pts[i];
        svg += `<text x="${x}" y="${H - 14}" text-anchor="middle" font-family="Consolas" font-size="11" fill="#4A525A">${r.year}</text>`;
        svg += `<circle cx="${x}" cy="${y}" r="5.5" tabindex="0" role="img" aria-label="${r.year}: ${r.demographia_multiple}x median multiple" fill="#C83E2B" stroke="#FFFFFF" stroke-width="2" class="tip-node" data-tip="<strong>${r.year} (${r.edition})</strong><br>Median Multiple: <b>${r.demographia_multiple}×</b><br>Rank: #${r.global_rank} of 95 surveyed major markets"/>`;
        const dy = r.year === 2021 ? -12 : -10;
        svg += `<text x="${x}" y="${y + dy}" text-anchor="middle" font-family="Consolas" font-size="11.5" font-weight="700" fill="#14171A">${r.demographia_multiple}×</text>`;
      });
    } else {
      // RVD Price vs Rental Index normalized to 2019 annual average = 100; dashed across missing years!
      const validPrice = rows.filter((r) => r.rvd_price_index !== null);
      const validRent = rows.filter((r) => r.rvd_rental_index !== null);
      const years = [2019, 2020, 2021, 2022, 2023, 2024, 2025];
      const xYear = (yr) => m.l + ((yr - 2019) / 6) * iw;
      const yMin = 70, yMax = 106;
      const yAt = (v) => m.t + ih - ((v - yMin) / (yMax - yMin)) * ih;

      [70, 80, 90, 100, 105].forEach((v) => {
        const y = yAt(v);
        svg += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="#E5E0D6" stroke-width="1"/>`;
        svg += `<text x="${m.l - 8}" y="${y + 4}" text-anchor="end" font-family="Consolas" font-size="11" fill="#6E7680">${v}</text>`;
      });
      const y100 = yAt(100);
      svg += `<line x1="${m.l}" y1="${y100}" x2="${W - m.r}" y2="${y100}" stroke="#14171A" stroke-dasharray="4,4" stroke-width="1.2"/>`;
      svg += `<text x="${m.l + 6}" y="${y100 - 6}" font-family="Consolas" font-size="10.5" fill="#4A525A">2019 Annual Average = 100 (dashed = missing index years)</text>`;

      const pPts = validPrice.map((r) => ({ x: xYear(r.year), y: yAt((r.rvd_price_index / 391.0) * 100), r, idx: ((r.rvd_price_index / 391.0) * 100).toFixed(1) }));
      const rPts = validRent.map((r) => ({ x: xYear(r.year), y: yAt((r.rvd_rental_index / 194.4) * 100), r, idx: ((r.rvd_rental_index / 194.4) * 100).toFixed(1) }));

      function drawSegmented(pts, color) {
        let out = "";
        for (let i = 1; i < pts.length; i++) {
          const gap = pts[i].r.year - pts[i - 1].r.year > 1;
          out += `<line x1="${pts[i - 1].x.toFixed(1)}" y1="${pts[i - 1].y.toFixed(1)}" x2="${pts[i].x.toFixed(1)}" y2="${pts[i].y.toFixed(1)}" stroke="${color}" stroke-width="3" ${gap ? 'stroke-dasharray="6,5"' : ''}/>`;
        }
        return out;
      }
      svg += drawSegmented(pPts, "#1E3A5F");
      svg += drawSegmented(rPts, "#C83E2B");

      years.forEach((yr) => {
        svg += `<text x="${xYear(yr)}" y="${H - 14}" text-anchor="middle" font-family="Consolas" font-size="11" fill="#4A525A">${yr}</text>`;
      });
      pPts.forEach((p) => {
        svg += `<circle cx="${p.x}" cy="${p.y}" r="5" tabindex="0" role="img" aria-label="${p.r.year} RVD Sale Price Index ${p.r.rvd_price_index}" fill="#1E3A5F" stroke="#FFF" stroke-width="1.8" class="tip-node" data-tip="<strong>${p.r.year} RVD Sale Price Index</strong><br>Raw (1999=100): <b>${p.r.rvd_price_index}</b><br>vs. 2019 avg: <b>${p.idx}</b>"/>`;
      });
      rPts.forEach((p) => {
        svg += `<circle cx="${p.x}" cy="${p.y}" r="5" tabindex="0" role="img" aria-label="${p.r.year} RVD Rental Index ${p.r.rvd_rental_index}" fill="#C83E2B" stroke="#FFF" stroke-width="1.8" class="tip-node" data-tip="<strong>${p.r.year} RVD Rental Index</strong><br>Raw (1999=100): <b>${p.r.rvd_rental_index}</b><br>vs. 2019 avg: <b>${p.idx}</b>"/>`;
      });
      const lastP = pPts[pPts.length - 1], lastR = rPts[rPts.length - 1];
      svg += `<text x="${lastP.x - 8}" y="${lastP.y + 18}" text-anchor="end" font-family="Consolas" font-size="11" font-weight="700" fill="#1E3A5F">Sale Prices (-25.8%)</text>`;
      svg += `<text x="${lastR.x - 6}" y="${lastR.y - 10}" text-anchor="end" font-family="Consolas" font-size="11" font-weight="700" fill="#C83E2B">Rents (+1.2% vs 2019 Avg)</text>`;
    }

    housingSvg.innerHTML = svg;
    bindTips(housingSvg);
  }

  document.querySelectorAll("[data-housing-mode]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-housing-mode]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      housingMode = btn.dataset.housingMode;
      renderHousingChart();
    });
  });

  // 3. Chart 2: Reverse Meritocracy Income Cliff Horizontal Bar Chart
  function renderIncomeCliff() {
    const el = document.getElementById("chart-cliff");
    const items = DATA.wages_and_labour_series.income_cliff_comparison_2025_2026;
    const W = 680, rowH = 38, m = { t: 24, r: 78, b: 36, l: 255 };
    const H = m.t + m.b + items.length * rowH;
    el.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const iw = W - m.l - m.r;
    const xMax = 30000;
    const xAt = (v) => m.l + (v / xMax) * iw;
    let svg = `<title>Hong Kong Reverse Meritocracy PRH Income Cliff Benchmarks</title><desc>Compares 2026/27 one-person PRH income cap (HK$13,230) against youth wages, living expenditure, and graduate pay benchmarks.</desc>`;

    [0, 10000, 20000, 30000].forEach((v) => {
      const x = xAt(v);
      svg += `<line x1="${x}" y1="${m.t}" x2="${x}" y2="${H - m.b}" stroke="#E5E0D6" stroke-width="1"/>`;
      svg += `<text x="${x}" y="${H - 12}" text-anchor="middle" font-family="Consolas" font-size="10.5" fill="#6E7680">HK$${(v / 1000).toFixed(0)}k</text>`;
    });

    items.forEach((d, i) => {
      const y = m.t + i * rowH + 6;
      const barH = 22;
      const isCap = i === 0;
      const color = isCap ? "#1E6B64" : (d.monthly_hkd <= 20000 ? "#C83E2B" : "#1E3A5F");
      const bw = xAt(d.monthly_hkd) - m.l;
      const delta = d.monthly_hkd - 13230;
      const deltaTxt = isCap ? "Statutory 1-Person Ceiling" : `+HK$${delta.toLocaleString()}/mo above PRH cap`;

      svg += `<text x="${m.l - 10}" y="${y + 15}" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="12" font-weight="${isCap ? 700 : 500}" fill="${isCap ? '#1E6B64' : '#14171A'}">${d.benchmark}</text>`;
      svg += `<rect x="${m.l}" y="${y}" width="${bw.toFixed(1)}" height="${barH}" fill="${color}" rx="2" class="tip-node" data-tip="<strong>${d.benchmark}</strong><br>HK$${d.monthly_hkd.toLocaleString()}/mo<br>${deltaTxt}<br>Source: ${d.source}"/>`;
      svg += `<text x="${m.l + bw + 6}" y="${y + 15}" font-family="Consolas" font-size="11.5" font-weight="700" fill="${color}">HK$${d.monthly_hkd.toLocaleString()}</text>`;
    });

    const xCap = xAt(13230);
    svg += `<line x1="${xCap}" y1="${m.t - 8}" x2="${xCap}" y2="${H - m.b + 4}" stroke="#C83E2B" stroke-width="2" stroke-dasharray="4,3"/>`;
    svg += `<text x="${xCap + 5}" y="${m.t - 10}" font-family="Consolas" font-size="10.5" font-weight="700" fill="#C83E2B">PRH CLIFF: HK$13,230</text>`;

    el.innerHTML = svg;
    bindTips(el);
  }

  // 4. Chart 3: Burnout, Outlook & Demographic Contraction
  let socialMode = "burnout";
  const socialSvg = document.getElementById("chart-social");
  function renderSocialChart() {
    const W = 620, H = 310, m = { t: 30, r: 44, b: 44, l: 54 };
    const iw = W - m.l - m.r, ih = H - m.t - m.b;
    let svg = `<title>Hong Kong Disillusionment, Burnout, Fertility and Youth Unemployment Indicators</title><desc>Interactive view of Hong Kong youth surveys, calendar-scaled total fertility rate (2015–2025), and youth unemployment by age band (2023–2025).</desc>`;

    if (socialMode === "burnout") {
      const bars = [
        { label: "HKFYG Mobility Pessimism (Late 2025)", val: 59.7, color: "#C83E2B", src: "HKFYG (pub. Oct 2026, n=528), 10-year high" },
        { label: "CUHK 'Not Enough' Mobility (2025)", val: 58.7, color: "#C83E2B", src: "CUHK HKIAPS (n=702, adults 18+)" },
        { label: "AXA Workforce Burnout (2024)", val: 49.0, color: "#C98A2E", src: "AXA HK (n=769), up from 22% in 2023" },
        { label: "Jobsdb Gen Z/Millennial Burnout (2026)", val: 48.0, color: "#C98A2E", src: "Jobsdb by SEEK (full sample n=1,020; overall burnout 44%)" },
        { label: "Randstad Millennial Quiet Quit (2025)", val: 45.0, color: "#1E3A5F", src: "Randstad HK (full workforce sample n=750)" },
        { label: "HKPH Consider Pay Cap for PRH (2024)", val: 30.5, color: "#1E6B64", src: "Federation of Public Housing Estates (n=367, ages 18–40)" },
        { label: "YWCA Teens Self-ID Lying Flat (2025)", val: 27.0, color: "#1E6B64", src: "HK YWCA (n=990 Form 1–6 school survey)" }
      ];
      const ml = 258, bwMax = W - ml - 54;
      const rowH = ih / bars.length;
      bars.forEach((b, i) => {
        const y = m.t + i * rowH + 4;
        const bh = Math.max(16, rowH - 12);
        const bw = (b.val / 70) * bwMax;
        svg += `<text x="${ml - 8}" y="${y + bh / 2 + 4}" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="11.5" fill="#14171A">${b.label}</text>`;
        svg += `<rect x="${ml}" y="${y}" width="${bw.toFixed(1)}" height="${bh}" tabindex="0" role="img" aria-label="${b.label}: ${b.val}%" fill="${b.color}" rx="2" class="tip-node" data-tip="<strong>${b.label}</strong><br>Value: <b>${b.val}%</b><br>${b.src}"/>`;
        svg += `<text x="${ml + bw + 6}" y="${y + bh / 2 + 4}" font-family="Consolas" font-size="11.5" font-weight="700" fill="${b.color}">${b.val.toFixed(1)}%</text>`;
      });
    } else if (socialMode === "fertility") {
      // Calendar-year scaled X-axis (2015–2025) so elapsed time is proportional!
      const rows = DATA.demographics_series;
      const xYear = (yr) => m.l + ((yr - 2015) / 10) * iw;
      const yAt = (v) => m.t + ih - ((v - 0.5) / 0.85) * ih;
      [0.6, 0.8, 1.0, 1.2].forEach((v) => {
        const y = yAt(v);
        svg += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="#E5E0D6"/>`;
        svg += `<text x="${m.l - 8}" y="${y + 4}" text-anchor="end" font-family="Consolas" font-size="11" fill="#6E7680">${v.toFixed(2)}</text>`;
      });
      const pts = rows.map((r) => [xYear(r.year), yAt(r.tfr), r]);
      for (let i = 1; i < pts.length; i++) {
        const gap = pts[i][2].year - pts[i - 1][2].year > 1;
        svg += `<line x1="${pts[i - 1][0].toFixed(1)}" y1="${pts[i - 1][1].toFixed(1)}" x2="${pts[i][0].toFixed(1)}" y2="${pts[i][1].toFixed(1)}" stroke="#C83E2B" stroke-width="3" ${gap ? 'stroke-dasharray="6,4"' : ''}/>`;
      }
      [2015, 2017, 2019, 2021, 2023, 2025].forEach((yr) => {
        svg += `<text x="${xYear(yr)}" y="${H - 14}" text-anchor="middle" font-family="Consolas" font-size="11" fill="#4A525A">${yr}</text>`;
      });
      pts.forEach(([x, y, r]) => {
        svg += `<circle cx="${x}" cy="${y}" r="5.5" tabindex="0" role="img" aria-label="${r.year} Total Fertility Rate ${r.tfr.toFixed(2)}" fill="#C83E2B" stroke="#FFF" stroke-width="2" class="tip-node" data-tip="<strong>${r.year} Demographics (C&amp;SD)</strong><br>Total Fertility Rate: <b>${r.tfr.toFixed(2)}</b><br>Median 1st Marriage: M ${r.male_first_marriage_age} / F ${r.female_first_marriage_age}"/>`;
        const dy = r.year === 2022 ? 18 : -10;
        svg += `<text x="${x}" y="${y + dy}" text-anchor="middle" font-family="Consolas" font-size="10.5" font-weight="700" fill="#14171A">${r.tfr.toFixed(2)}</text>`;
      });
    } else {
      // Youth Unemployment 2023-2025 grouped bars
      const rows = DATA.wages_and_labour_series.youth_unemployment_pct.filter((r) => r.age_20_24 !== null);
      const yAt = (v) => m.t + ih - (v / 14) * ih;
      [0, 4, 8, 12].forEach((v) => {
        const y = yAt(v);
        svg += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="#E5E0D6"/>`;
        svg += `<text x="${m.l - 8}" y="${y + 4}" text-anchor="end" font-family="Consolas" font-size="11" fill="#6E7680">${v}%</text>`;
      });
      const grpW = iw / rows.length;
      const series = [
        { key: "age_15_19", label: "Age 15–19", color: "#C83E2B" },
        { key: "age_20_24", label: "Age 20–24", color: "#C98A2E" },
        { key: "age_25_29", label: "Age 25–29", color: "#1E6B64" },
        { key: "overall_15_plus", label: "Overall 15+", color: "#1E3A5F" }
      ];
      rows.forEach((r, gi) => {
        const gx = m.l + gi * grpW + 24;
        const bw = 26;
        series.forEach((s, si) => {
          const val = r[s.key];
          const x = gx + si * (bw + 5);
          const y = yAt(val);
          const h = yAt(0) - y;
          svg += `<rect x="${x}" y="${y}" width="${bw}" height="${h}" fill="${s.color}" rx="2" class="tip-node" data-tip="<strong>${r.year} ${s.label}</strong><br>Unemployment: <b>${val}%</b> (C&amp;SD Table 210-06401)"/>`;
          svg += `<text x="${x + bw / 2}" y="${y - 5}" text-anchor="middle" font-family="Consolas" font-size="10" font-weight="700" fill="${s.color}">${val}%</text>`;
        });
        svg += `<text x="${gx + 60}" y="${H - 14}" text-anchor="middle" font-family="Consolas" font-size="12" font-weight="700" fill="#14171A">${r.year}</text>`;
      });
    }

    socialSvg.innerHTML = svg;
    bindTips(socialSvg);
  }

  document.querySelectorAll("[data-social-mode]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-social-mode]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      socialMode = btn.dataset.socialMode;
      renderSocialChart();
    });
  });

  function bindTips(root) {
    root.querySelectorAll(".tip-node").forEach((n) => {
      n.style.cursor = "pointer";
      n.addEventListener("mouseenter", (e) => showTip(e, n.dataset.tip));
      n.addEventListener("mousemove", (e) => showTip(e, n.dataset.tip));
      n.addEventListener("mouseleave", hideTip);
      n.addEventListener("focus", () => {
        const r = n.getBoundingClientRect();
        showTip({ clientX: r.left + r.width / 2, clientY: r.top }, n.dataset.tip);
      });
      n.addEventListener("blur", hideTip);
    });
  }

  // 5. Cultural Lexicon
  const lexWrap = document.getElementById("lexicon-grid");
  DATA.cultural_glossary.forEach((g) => {
    lexWrap.insertAdjacentHTML("beforeend", `
      <article class="lex-card">
        <div class="lex-head">
          <span class="lex-en">${g.term}</span>
          <span class="lex-zh">${g.chinese}</span>
        </div>
        <div class="lex-pron">${g.pronunciation}</div>
        <p class="lex-def">${g.meaning}</p>
      </article>
    `);
  });

  // 6. Comparative East Asia Switcher
  const regTabs = document.getElementById("region-tabs");
  const regDetail = document.getElementById("region-detail");
  function renderRegion(idx) {
    const r = DATA.comparative_east_asia_matrix[idx];
    regTabs.querySelectorAll(".region-btn").forEach((b, i) => b.classList.toggle("active", i === idx));
    regDetail.innerHTML = `
      <div class="region-field"><h4>Local Phenomenon &amp; Terminology</h4><p><strong>${r.region}</strong> — ${r.local_term}</p></div>
      <div class="region-field"><h4>Primary Structural Trigger</h4><p>${r.primary_trigger}</p></div>
      <div class="region-field"><h4>Core Behavioral Expression</h4><p>${r.core_behavior}</p></div>
      <div class="region-field"><h4>Housing &amp; Welfare Nexus</h4><p>${r.housing_welfare_nexus}</p></div>
      <div class="region-field" style="grid-column: 1 / -1;"><h4>Institutional &amp; Policy Response</h4><p>${r.institutional_response}</p></div>
    `;
  }
  DATA.comparative_east_asia_matrix.forEach((r, idx) => {
    const b = document.createElement("button");
    b.className = "region-btn" + (idx === 0 ? " active" : "");
    b.textContent = r.region;
    b.addEventListener("click", () => renderRegion(idx));
    regTabs.appendChild(b);
  });
  renderRegion(0);

  // 7. Policy Scorecard
  const polWrap = document.getElementById("policy-grid");
  DATA.policy_responses.forEach((p) => {
    polWrap.insertAdjacentHTML("beforeend", `
      <article class="policy-card">
        <div class="policy-meta">${p.agency} · ${p.year}</div>
        <h3>${p.policy}</h3>
        <p>${p.key_measures}</p>
        <div class="policy-critique"><strong>Empirical Assessment:</strong> ${p.empirical_critique}</div>
      </article>
    `);
  });

  // 8. 14-Survey Academic Table (Searchable & Sortable)
  const tbody = document.getElementById("survey-tbody");
  const searchInput = document.getElementById("survey-search");
  let sortKey = "year", sortAsc = false;

  function renderSurveyTable() {
    const q = (searchInput.value || "").toLowerCase().trim();
    const filtered = DATA.youth_surveys_compendium.filter((s) =>
      !q || [s.id, s.organization, s.title, s.target_group, s.key_metric_label, s.secondary_metrics].join(" ").toLowerCase().includes(q)
    );
    filtered.sort((a, b) => {
      const av = a[sortKey], bv = b[sortKey];
      if (typeof av === "number" && typeof bv === "number") return sortAsc ? av - bv : bv - av;
      return sortAsc ? String(av).localeCompare(String(bv)) : String(bv).localeCompare(String(av));
    });
    tbody.innerHTML = filtered.map((s) => `
      <tr>
        <td><code>${s.id}</code></td>
        <td><strong>${s.organization}</strong><br><span style="color:#6E7680;font-size:12px;">${s.title}</span><br><a href="${s.url}" target="_blank" rel="noopener" style="font-size:11.5px;">Source (${s.id} ${s.organization}) ↗</a></td>
        <td><code>${s.year}</code></td>
        <td><code>n=${Number(s.sample_n).toLocaleString()}</code></td>
        <td>${s.target_group}<br><span style="color:#6E7680;font-size:11.5px;">${s.sampling_method}</span></td>
        <td>${s.key_metric_label}: <span class="pct-badge">${s.key_metric_pct.toFixed(1)}%</span></td>
        <td style="font-size:12px;color:#4A525A;">${s.secondary_metrics}</td>
      </tr>
    `).join("");
    document.querySelectorAll("th[data-sort]").forEach((th) => {
      const k = th.dataset.sort;
      th.setAttribute("aria-sort", k === sortKey ? (sortAsc ? "ascending" : "descending") : "none");
    });
  }
  searchInput.addEventListener("input", renderSurveyTable);
  document.querySelectorAll("th[data-sort] .sort-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const k = btn.closest("th").dataset.sort;
      if (sortKey === k) sortAsc = !sortAsc; else { sortKey = k; sortAsc = false; }
      renderSurveyTable();
    });
  });
  renderSurveyTable();

  // 9. Methodological Caveats & Academic References
  const cavWrap = document.getElementById("caveat-list");
  DATA.methodological_limitations.forEach((c) => {
    cavWrap.insertAdjacentHTML("beforeend", `<li>${c}</li>`);
  });
  const citWrap = document.getElementById("citation-list");
  DATA.academic_citations.forEach((a) => {
    citWrap.insertAdjacentHTML("beforeend", `<li><strong>[${a.id}]</strong> ${a.citation} <a href="${a.doi_or_url}" target="_blank" rel="noopener">Open ${a.id} source ↗</a></li>`);
  });

  // 10. Interactive Lab Wiring (Calculator + 6-Question Diagnostic via GPT-6.2 Sol's window.HKLyingFlatEngine)
  document.querySelectorAll(".lab-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".lab-tab").forEach((t) => t.classList.remove("active"));
      document.querySelectorAll(".lab-panel").forEach((p) => p.classList.remove("active"));
      tab.classList.add("active");
      document.getElementById(tab.dataset.panel).classList.add("active");
    });
  });

  function initInteractiveLab() {
    const Engine = window.HKLyingFlatEngine;
    if (!Engine) return;

    const inpIncome = document.getElementById("inp-income");
    const inpRent = document.getElementById("inp-rent");
    const inpSavings = document.getElementById("inp-savings");
    const inpHours = document.getElementById("inp-hours");
    const inpAge = document.getElementById("inp-age");

    function updateCalc() {
      const params = {
        monthlyIncomeHKD: Number(inpIncome.value),
        monthlyRentHKD: Number(inpRent.value),
        currentSavingsHKD: Number(inpSavings.value),
        weeklyHours: Number(inpHours.value),
        age: Number(inpAge.value)
      };
      document.getElementById("val-income").textContent = "HK$" + params.monthlyIncomeHKD.toLocaleString();
      document.getElementById("val-rent").textContent = "HK$" + params.monthlyRentHKD.toLocaleString();
      document.getElementById("val-savings").textContent = "HK$" + params.currentSavingsHKD.toLocaleString();
      document.getElementById("val-hours").textContent = params.weeklyHours + " hrs/wk";
      document.getElementById("val-age").textContent = params.age + " yrs";

      const res = Engine.calculateHousingCliff(params);
      const banner = document.getElementById("calc-verdict");
      const statusCls = res.prhEligibility.inReverseMeritocracyDeadZone
        ? "dead-zone"
        : (res.prhEligibility.eligibleOverall ? "eligible" : "viable");
      banner.className = "verdict-banner " + statusCls;
      banner.innerHTML = `
        <div class="verdict-title">${res.headlineStatus}</div>
        <div style="font-size:13.5px;color:#4A525A;">${res.summary}</div>
      `;

      const gap = res.prhEligibility.incomeDeltaHKD;
      const gapStr = (gap >= 0 ? "+" : "-") + "HK$" + Math.abs(Math.round(gap)).toLocaleString();
      const yrs = res.homeownership.yearsToDownPayment === null
        ? "Unreachable"
        : (res.homeownership.yearsToDownPayment === 0 ? "Ready now" : res.homeownership.yearsToDownPayment.toFixed(1) + " yrs");

      document.getElementById("calc-metrics").innerHTML = `
        <div class="metric-mini">
          <div class="m-lbl">Distance vs. HK$13,230 PRH Cap</div>
          <div class="m-val" style="color:${gap > 0 && res.prhEligibility.inReverseMeritocracyDeadZone ? '#C83E2B' : '#1E6B64'}">${gapStr}</div>
          <div class="m-sub">Income eligible: <strong>${res.prhEligibility.incomeEligible ? "Yes" : "No"}</strong> · Asset limit: HK$295,000 (${res.prhEligibility.assetEligible ? "OK" : "Exceeded"})</div>
        </div>
        <div class="metric-mini">
          <div class="m-lbl">Rent-to-Income Burden</div>
          <div class="m-val">${res.rentBurden.rentToIncomePct === null ? "N/A" : res.rentBurden.rentToIncomePct.toFixed(1) + "%"}</div>
          <div class="m-sub">${res.rentBurden.benchmarkComparison}</div>
        </div>
        <div class="metric-mini">
          <div class="m-lbl">Est. Years to 10% Down Payment</div>
          <div class="m-val">${yrs}</div>
          <div class="m-sub">vs. Lingnan living cost HK$16,789/mo (${res.livingCostGap.statusLabel})</div>
        </div>
        <div class="metric-mini">
          <div class="m-lbl">Work-Hours Strain</div>
          <div class="m-val">${params.weeklyHours} hrs/wk</div>
          <div class="m-sub">${res.overwork.classification} (C&amp;SD median: 40h · ILO excess: &gt;48h)</div>
        </div>
      `;
    }

    [inpIncome, inpRent, inpSavings, inpHours, inpAge].forEach((el) => el.addEventListener("input", updateCalc));
    document.querySelectorAll(".preset-chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        inpIncome.value = chip.dataset.income;
        inpRent.value = chip.dataset.rent;
        inpSavings.value = chip.dataset.savings;
        inpHours.value = chip.dataset.hours;
        inpAge.value = chip.dataset.age;
        updateCalc();
      });
    });
    updateCalc();

    // Render 6-Question Diagnostic
    const qWrap = document.getElementById("quiz-questions");
    const questions = Engine.getDiagnosticQuestions();
    const answers = {};
    questions.forEach((q, qi) => {
      const div = document.createElement("div");
      div.className = "quiz-item";
      div.innerHTML = `<div class="quiz-q">${qi + 1}. ${q.prompt}</div><div class="quiz-opts"></div>`;
      const optsEl = div.querySelector(".quiz-opts");
      q.options.forEach((opt) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "quiz-opt";
        btn.textContent = opt.label;
        btn.addEventListener("click", () => {
          optsEl.querySelectorAll(".quiz-opt").forEach((b) => b.classList.remove("selected"));
          btn.classList.add("selected");
          answers[q.id] = opt.id;
        });
        optsEl.appendChild(btn);
      });
      qWrap.appendChild(div);
    });

    document.getElementById("btn-run-diag").addEventListener("click", () => {
      if (Object.keys(answers).length < questions.length) {
        alert("Please answer all 6 questions to generate your empirical orientation profile.");
        return;
      }
      const res = Engine.scoreDiagnostic(answers);
      const box = document.getElementById("diag-result");
      box.classList.add("visible");
      box.innerHTML = `
        <div style="font-family:Consolas;font-size:11px;text-transform:uppercase;color:#C83E2B;font-weight:700;">Empirical Adaptation Profile</div>
        <h3 style="font-family:Georgia;font-size:1.45rem;margin:6px 0 10px;">${res.primaryProfile.title}</h3>
        <p style="margin:0 0 12px;color:#4A525A;">${res.primaryProfile.summary}</p>
        <p style="margin:0 0 12px;font-size:13.5px;"><strong>Empirical Context:</strong> ${res.primaryProfile.empiricalAnchor}</p>
        <div style="font-family:Consolas;font-size:11.5px;color:#1E6B64;">Citations: ${res.primaryProfile.citations.join(" · ")}</div>
      `;
    });
  }

  renderHousingChart();
  renderIncomeCliff();
  renderSocialChart();
  initInteractiveLab();
})();
