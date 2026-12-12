# Opting Out in a Hyper-Dense City

**An Empirical & Cultural Investigation of Hong Kong's "Lying Flat" (*Tangping*) Phenomenon (English Edition, 2015–2026)**

**Live Publication:** <https://owikdowjfodi.github.io/hk-lying-flat-investigation/>

---

## Overview

Contrary to stereotypes that reduce Hong Kong's *"lying flat"* (*tangping* / 躺平) discourse to generational apathy, cross-examining **14 verifiable Hong Kong youth surveys (2022–2026)** alongside official C&SD, HKHA, RVD, and Demographia datasets reveals a pragmatic minority recalculating effort against structural housing arithmetic—while majorities continue striving upward.

Every statistic, chart, slide, spreadsheet formula, and documentary caption across this repository is driven by a single canonical JSON dataset ([`data/master_data.json`](data/master_data.json)).

---

## Core Deliverables

1. **Interactive Broadsheet Editorial Website** — [`web/index.html`](web/index.html)
   - Longform data-journalism feature with interactive SVG charts (Demographia affordability multiples, RVD price-vs-rent divergence, PRH income cliff, burnout, TFR, and youth unemployment).
   - **Housing & PRH Cliff Calculator** and **6-Question Empirical Orientation Diagnostic** (`web/quiz_engine.js`).
   - Filterable, keyboard-sortable **14-Survey Compendium**, 10-term Hong Kong cultural lexicon, East Asian comparative matrix, and direct downloads.
2. **08:00 OpenFilm Interactive Documentary & 30-Shot HK Shooting Guide** — [`video/player.html`](video/player.html)
   - Exact **08:00 (480.0s)** 6-chapter visual essay built with OpenFilm (`video/film.html`, `video/pages/ch1..ch6.html`), responsive `1920×1080` scaling stage, live WebVTT-synced captions, and toggleable **Live-Action Director's Shooting Notes**.
   - Offline-bundled English neural voiceover (16 scene MP3s + VTT sidecars) and synthesized ambient bed (`video/assets/ambient_bed.wav`).
   - Accompanied by [`video/SCRIPT_8MIN_EN.md`](video/SCRIPT_8MIN_EN.md) and [`video/SHOOTING_GUIDE_AND_STORYBOARD.md`](video/SHOOTING_GUIDE_AND_STORYBOARD.md) covering 6 real Hong Kong locations and 30 camera shots.
3. **6-Sheet Live-Formula Excel Master Database** — [`reports/HK_Lying_Flat_Master_Database.xlsx`](reports/HK_Lying_Flat_Master_Database.xlsx)
   - Programmatically built (`scripts/build_excel.py`) with 6 structured worksheets, 70 live recalculated Excel formulas (`0` formula errors), native workbook charts, and full 14-survey registry.
4. **18-Slide Academic Exhibition Presentation** — [`reports/HK_Lying_Flat_Academic_Exhibition.pptx`](reports/HK_Lying_Flat_Academic_Exhibition.pptx)
   - Publication-grade 16:9 presentation (`scripts/build_ppt.py`) featuring 6 × 300-DPI Matplotlib figures (`reports/charts/`), full peer-reviewed DOIs / LegCo citations, methodological caveats, and slide-by-slide presenter notes.

---

## Multi-AI Architecture & $0.00 Zero-Cost Pipeline

This project was produced through cross-vendor multi-AI orchestration (**Gemini 4 Neon & Hydrogen × GPT-6.2 Sol & Astra**, plus built-in **image-generator**) under a strict **$0.00 zero-cost open-source guardrail**:

| Role | Agents | Responsibilities |
| :--- | :--- | :--- |
| **Coordinator & Blueprint** | `Gemini 4 Neon (High)` | Canonical schema (`data/master_data.json`), research brief (`docs/master_brief.md`), design tokens (`docs/design_tokens.json`), broadsheet web & OpenFilm video direction |
| **Parallel Empirical Desk** | `Gemini 4 Hydrogen × 4` | Parallel retrieval of 14 HK surveys, C&SD/HKHA/RVD/Demographia time series, cultural lexicon, peer-reviewed DOIs, and GitHub Pages packaging |
| **Quantitative & Charts** | `GPT-6.2 Sol (High)` & `GPT-6.2 Astra (High)` | 6-sheet live-formula Excel workbook, interactive JS diagnostic logic, 6 × 300-DPI Matplotlib charts, and 18-slide academic PPT |
| **Visuals & Adversarial QA** | `image-generator × 4` & `GPT-6.2 Sol ↔ Gemini 4 Neon` | 4 custom 35mm documentary plates (zero paid stock) and headless-browser cross-vendor audit (`audit/codex_sol_audit_report.md`) |

**Zero-Cost Open-Source Toolchain:** Static HTML5 / CSS3 / Vanilla JS / inline SVG (no CDNs, no external font requests), Python (`openpyxl`, `python-pptx`, `matplotlib`, `pillow`, `numpy`), credential-free `edge-tts` (`en-GB-RyanNeural`), and local Web Audio / Python ambient synthesis.

---

## Quick Local Preview

Clone the repository and serve the root directory with any static HTTP server (Python 3 requires no extra dependencies):

```bash
git clone https://github.com/owikdowjfodi/hk-lying-flat-investigation.git
cd hk-lying-flat-investigation
python -m http.server 8000
```

Then open:
- **Root Entry (redirects to editorial feature):** <http://localhost:8000/>
- **Editorial Feature Direct:** <http://localhost:8000/web/index.html>
- **Standalone 08:00 Documentary Player:** <http://localhost:8000/video/player.html>

---

## Repository Structure

```text
.
├── index.html                  # Root broadsheet redirect to ./web/index.html
├── .nojekyll                   # Static serving on GitHub Pages
├── .gitignore                  # Excludes .pylibs/, .venv/, __pycache__/, *.pyc, OS metadata
├── data/                       # Canonical master_data.json & 4 raw empirical research streams
├── docs/                       # Master brief, design tokens, blueprints, workflow contract
├── web/                        # Interactive editorial website, SVG charts, calculator & quiz
├── video/                      # OpenFilm 08:00 player, 6 animated chapters, audio & shooting guide
├── reports/                    # Excel workbook (.xlsx), 18-slide deck (.pptx), 300-DPI charts
├── scripts/                    # Reproducible Python & Node build/verification scripts
└── audit/                      # Cross-vendor adversarial QA report & collaboration retrospective
```
