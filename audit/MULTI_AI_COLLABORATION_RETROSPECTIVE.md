# Multi-AI Collaboration Performance & Architecture Retrospective
## Project: *Opting Out in a Hyper-Dense City — Hong Kong "Lying Flat" (Tangping) Investigation (English Edition)*
**Date:** December 12, 2026 | **Model Stack:** `Gemini 4 Neon (High)` + `Gemini 4 Hydrogen × 4` + `image-generator × 4` (Antigravity) × `GPT-6.2 Sol (High)` + `GPT-6.2 Astra (High)` (Codex)  
**Compliance:** Zero Claude Models · 100% Zero Extra Cost / Zero Paid APIs

---

## 1. Executive Assessment of Multi-AI Division of Labor

| Workflow Stage | Assigned Model(s) | Observed Strengths | Friction / Bottlenecks Caught |
| :--- | :--- | :--- | :--- |
| **Stage 1: Parallel Data Gathering** | `Gemini 4 Hydrogen × 4` | Exceptional speed and empirical breadth: retrieved **14 verifiable 2022–2026 HK surveys**, complete C&SD/HKHA/RVD/Demographia time series, 11 media features, 10 Cantonese cultural terms, and 10+ peer-reviewed DOIs in parallel (~4–5 min total). | One subtle cross-stream year offset on 1-person PRH limits (`2024/25` vs `2025/26`) — caught and resolved by `Gemini 4 Neon` via primary `info.gov.hk` verification before freezing `master_data.json`. |
| **Stage 1–2: Master Hub & Creative Blueprint** | `Gemini 4 Neon (High)` | Strong long-context synthesis into a strict machine-readable contract (`data/master_data.json`, `docs/master_brief.md`, `docs/design_tokens.json`) and cohesive broadsheet design tokens shared across web, video, and Office outputs. | Initial video script ran long (`1,388` words → `09:06` instead of `08:00`) and Ch1 animated count-up conflated two HKFYG survey questions — caught in Stage 4 adversarial audit. |
| **Stage 3A: Visual Assets** | Built-in `image-generator × 4` | Produced 4 unified, 35mm documentary editorial photographs matching our exact charcoal/ivory/vermilion/jade-teal color tokens in under 2 minutes with zero watermarks or licensing fees. | Required careful art-direction prompts to avoid neon cyberpunk clichés and preserve editorial negative space. |
| **Stage 3B: Excel DB & Calculator Engine** | `GPT-6.2 Sol (High)` | Rock-solid quantitative engineering: built 6-sheet Excel workbook with **70 live recalculated formulas (0 errors)**, proactively inspected `web/app.js` to match the website's exact JS interface, and passed 18/18 Node unit tests. | Zero friction — best-in-class precision on formula logic, boundary cases, and transparent scenario-assumption scoping. |
| **Stage 3C: Academic Charts & 18-Slide PPT** | `GPT-6.2 Astra (High)` | Museum-grade data visualization craftsmanship: generated 6 × 300-DPI FT/Economist-quality charts (transparently using dashed segments for missing RVD years and separating 2024 AWT vs 2025–26 CWT) and an 18-slide deck with rich presenter notes on every slide. | Zero visual overlap or overflow across all 6 charts and 18 slides. |
| **Stage 4: Cross-Vendor Adversarial Audit** | `GPT-6.2 Sol (High)` ↔ `Gemini 4 Neon (High)` | **Highest-value phase of the entire workflow.** `GPT-6.2 Sol` ran real headless Chrome verification on `file://` and caught **4 Critical bugs** (`09:06` vs `08:00` runtime drift, Chrome `file://` `SecurityError` freezing iframe animations, flex-shrink clipping of 1920×1080 player stage, and Ch1 `24.6%→59.7%` metric conflation) plus 12 Moderate precision/accessibility findings. | All 4 Critical findings and key Moderate findings (offline `postMessage` handshake, exact `480.00s` cut with OpenFilm native `speed`, responsive unclipped stage, calendar-scaled fertility axis, dashed RVD gaps, ARIA labels & keyboard-sortable table, accurate live-action swap tracks) were fixed and verified before release. |

---

## 2. Key Architectural Lessons Learned

1. **Single Source of Truth (`master_data.json`) Eliminated Cross-Deliverable Numeric Drift:** Across all 546 checked workbook cells, 18 PPT slides, 6 charts, and both website/video bundles, core figures reconciled cleanly because every generator read the same JSON schema.
2. **Cross-Vendor Adversarial Review Beats Self-Review:** Had `Gemini 4 Neon` self-reviewed its own `video/player.html`, it would likely have missed the Chrome `file://` opaque-origin `SecurityError` and the subtle Ch1 counter conflation. Pairing **Antigravity (Gemini 4)** for multimodal orchestration/visual web craftsmanship with **Codex (GPT-6.2 Sol & Astra)** for quantitative modeling, publication charting, and ruthless headless-browser auditing produced dramatically higher engineering quality than any single model alone.
3. **Zero-Cost Guardrail Discipline:** Inspecting `openfilm/media` up front prevented accidental paid credit usage. Combining open-source Python (`openpyxl`, `python-pptx`, `matplotlib`, `numpy`), credential-free `edge-tts` (bundled locally for offline playback), built-in `image-generator`, and zero-CDN offline HTML/SVG achieved publication-grade output at **$0.00 incremental cost**.
