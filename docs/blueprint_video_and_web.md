# Stage 2 Blueprint: 8-Minute Video Essay & Editorial News Feature Website
**Author:** `Gemini 4 Neon (High)` | **Aligned With:** `data/master_data.json`, `docs/master_brief.md`, `docs/design_tokens.json`

---

## Part A: 8-Minute YouTube Video Essay & Interactive Documentary (`video/`)

### 1. Format & Dual Delivery Architecture
- **Style:** Prestige YouTube Video Essay / Interactive Documentary (inspired by *Vox*, *Financial Times Film*, *The Economist Films*, and *Johnny Harris* data storytelling).
- **Target Duration:** ~8:00 (480 seconds) divided into 6 narrative chapters.
- **Narration & Subtitles (100% Free Local Pipeline):**
  - Generated via `edge-tts` (`en-GB-RyanNeural`, rate `-4%`) with exact word/sentence timing exported to `video/assets/narration_en.mp3`, `video/assets/narration_en.srt`, and `video/assets/narration_en.vtt`.
  - Subtle, warm documentary ambient bed synthesized locally via Python (`numpy` + `wave`) at `-26 dB` under narration (`video/assets/ambient_bed.wav`) — zero third-party fees or copyright risks.
- **Dual Visual Delivery:**
  1. **OpenFilm Project (`video/film.html` + `video/pages/*.html`)**: Follows the native OpenFilm declarative timeline specification (`1920x1080` viewport, `<section>` tracks for captions, kinetic data pages, editorial documentary visuals, and audio tracks) so it can be opened, scrubbed, edited, and rendered directly in OpenFilm Studio (`npx -y openfilm@latest open video`) AND played directly via our standalone Interactive Documentary Player (`video/player.html`) embedded inside the Editorial Website!
  2. **Live-Action Shooting Guide (`video/SHOOTING_GUIDE_AND_STORYBOARD.md`)**: Maps all 30 shots (00:00–08:00) to real Hong Kong shooting locations (Sham Shui Po, Choi Hung / Wah Fu, Central 6:00 PM, Kwun Tong industrial studios, MTR / Lo Wu crossings, West Kowloon Promenade) with camera/lens/lighting specs and direct clip-swap instructions for `film.html`.

### 2. Six-Chapter 8-Minute Pacing Architecture
| Chapter | Time Window | Duration | Core Thesis & Verified Data Anchor |
| :--- | :--- | :--- | :--- |
| **Ch 1: The Paradox of the Skyline** | 00:00–01:10 | 70s | Hook contrasting Hong Kong's #1 global financial skyline with #1 least affordable housing (16 straight years, 14.1x) and 10-year high mobility pessimism (59.7%). |
| **Ch 2: The Arithmetic of the Cliff** | 01:10–02:45 | 95s | Visualizing the "Reverse Meritocracy" PRH 1-person income cliff (HK$13,230/mo vs. HK$15,800 age 15–24 median wage & HK$16,789 living cost), rising rents (196.7 index), and 118.4 sq ft subdivided flats (37.9% rent burden). |
| **Ch 3: Who Is Actually Lying Flat?** | 02:45–04:15 | 90s | Nuanced prevalence audit: 27.0% secondary students (YWCA), 30.5% PRH-linked (HKPH), 23.0% grassroots (SoCO) — juxtaposed against 59.1%–69% rejecting withdrawal and 80.3% feeling useful. |
| **Ch 4: Burnout & Hong Kong's Dialects of Withdrawal** | 04:15–05:45 | 90s | From *Lion Rock Spirit* (*oi*) to 48% Gen Z/Millennial burnout (Jobsdb 2026), 45% Millennial quiet quitting (Randstad 2025), "Three No's" (36.0% marriage intent, 0.73 TFR), *slashers*, *bak soeng siu fai*, and *runology*. |
| **Ch 5: East Asian Mirror** | 05:45–06:50 | 65s | Rapid comparative matrix: HK vs. Mainland China (*996/neijuan*), Japan (*Satori*), South Korea (*Sampo*), and Western *quiet quitting* — proving why HK's binary housing cliff is unique. |
| **Ch 6: Policy, Counter-Evidence & What Comes Next** | 06:50–08:00 | 70s | Weighing 46% fall in under-30 PRH applications & 4.4-year LPH composite wait against 80,600 single QPS backlog & 8 sq m BHU debates; closing humanist reflection at Victoria Harbour. |

---

## Part B: Editorial News Feature Website (`web/`)

### 1. Aesthetic & UX Direction (Longform Journalism Special Report)
- **Visual Identity:** Archival broadsheet newsprint (`#F6F4EF`) + deep charcoal ink (`#14171A`) + data signal vermilion (`#C83E2B`) + public housing jade-teal (`#1E6B64`), transitioning smoothly into a dark documentary cinema band (`#111317`) for the 8-Minute Video Essay Theater.
- **Offline-First Architecture:** `scripts/sync_web_data.py` compiles `data/master_data.json` into `web/data_bundle.js` (`window.HK_MASTER_DATA`), ensuring every chart, table, glossary card, and interactive calculator runs identically whether opened directly via `file://` or a local web server — zero CDN dependencies, zero external costs.

### 2. Page Architecture (Information Architecture)
1. **Broadsheet Topbar & Reading Progress Meter:** Publication masthead ("HONG KONG SOCIAL ISSUE SPECIAL INVESTIGATION"), section jump nav, and scroll progress bar.
2. **Feature Hero & 8-KPI Ticker Strip:** Full-bleed editorial headline, deck, byline/methodology badge, `hero_skyline_dusk.png` plate, and interactive 8-KPI broadsheet callout strip.
3. **Chapter I — Interactive Housing & Rent Scrollytelling:** Dual-series animated SVG chart (Demographia Multiple 2019–2025 + RVD Price vs. Rental Index divergence) + `housing_compression.png` visual essay.
4. **Chapter II — The Reverse Meritocracy Income Cliff:** Interactive horizontal bar chart comparing HK$13,230 PRH limit against youth wages, living expenditure (HK$16,789), and graduate salaries — highlighting the dead zone.
5. **Chapter III — Interactive Calculator & Youth Orientation Diagnostic (`web/quiz_engine.js` by `GPT-6.2 Sol`):**
   - Tab 1: Personal Hong Kong Housing & PRH Cliff Calculator (live sliders for monthly salary, rent, savings, weekly hours → instant empirical verdict).
   - Tab 2: 6-Question Youth Adaptation Diagnostic mapping respondents onto 4 research-backed Hong Kong profiles with survey citations.
6. **Chapter IV — Burnout, Quiet Quitting & Demographic Contraction:** Interactive charts for HKFYG Negative Life Outlook (24.6% → 41.1%), Youth Unemployment (11.2%–11.3% vs 2.8%), Fertility (1.20 → 0.73), and `office_burnout_6pm.png`.
7. **Chapter V — 8-Minute Interactive Documentary Theater:** Embedded dark-cinema theater loading `../video/player.html` (synchronized with our real English narration MP3, live animated chapters, captions, and toggleable Director's Live-Action Shooting Notes), plus direct link to `SHOOTING_GUIDE_AND_STORYBOARD.md`.
8. **Chapter VI — Cultural Lexicon & East Asian Comparative Matrix:** Filterable 10-term Cantonese/Sinophone cultural cards (with Jyutping) + interactive 5-region switcher + `crossborder_crossroads.png`.
9. **Chapter VII — Policy Scorecard & Full 14-Survey Academic Explorer:** Searchable/sortable table of all 14 verifiable surveys (`S01`–`S14`), HKSAR policy debate cards, methodological limitations drawer, and direct links to download the Master Excel Database (`.xlsx`), Academic Exhibition PPT (`.pptx`), and `master_data.json`.
