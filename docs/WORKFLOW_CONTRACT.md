# 香港 Lying Flat 文化大型調查項目 — 多 AI 協作與零額外消費規範（Workflow Contract）

## 1. 鎖定模型分工（零 Claude｜Gemini 4 × GPT-6.2）
- **總籌與資料中樞**：`Gemini 4 Neon (High)`（主控）+ `Gemini 4 Hydrogen × N`（並發資料整理）
- **8 分鐘視頻線**：`Gemini 4 Neon (High)` + `image-generator` + `openfilm`（僅本機 HTML/Canvas）+ `edge-tts`（免費香港粵語配音）
- **震撼級互動網站線**：`Gemini 4 Neon (High)` + `image-generator` + `GPT-6.2 Sol`（互動邏輯與數據校驗）
- **PPT 與 Excel 總結線**：`GPT-6.2 Sol (High)`（統計、公式與架構）+ `GPT-6.2 Astra`（Python 自動化生成 `.xlsx` / `.pptx`）+ `Gemini 4 Neon`（敘事與視覺規範）
- **跨廠商異構質檢**：`GPT-6.2 Sol (High)`（審查 Gemini 產出與全局數據一致性）↔ `Gemini 4 Neon (High)`（審查 GPT 產出之 Excel/PPT 敘事與視覺）

## 2. 嚴格零額外消費守則（Zero-Cost Guardrail）
所有子代理與工作流必須嚴格遵守：
1. **禁止任何付費外部 API、雲端生成額度或訂閱服務**（包括禁止使用 `openfilm media get` 呼叫任何扣點／付費之影片、圖片、音樂或語音服務）。
2. **禁止使用付費素材庫、付費字體或付費託管部署**；所有前端與 Python 套件必須為免費開源授權（MIT / Apache / BSD / LGPL / PSF）。
3. **本機免費工具鏈清單**：
   - Python（專案隔離目錄 `.pylibs`，執行時設定 `PYTHONPATH=.pylibs`）：`openpyxl`、`python-pptx`、`matplotlib`、`pillow`、`pandas`、`edge-tts`。
   - 英語免費配音：`edge-tts`（免費神經網絡英語聲線，支援香港英語 `en-HK` 及英/美紀錄片旁白聲線，自動產出精準 `.srt` 字幕）。
   - 視覺圖像：僅使用內建 `image-generator` 子代理與本機程式碼生成之 SVG / Canvas / Matplotlib 圖表。
   - 音效／背景配樂：僅使用本機程式（Python / Web Audio API）免費合成，零外部費用。

## 3. 已鎖定專案規格（Project Specifications）
- **專案語言**：全英文專案（All deliverables, UI, script, voiceover, subtitles, PPT, Excel, and reports in English）。
- **資料來源**：由 `Gemini 4 Hydrogen` 並發搜集香港 Lying Flat 公開調查、政府統計與媒體報導作為研究底庫。
- **8 分鐘視頻**：YouTube 深度 Video Essay / 互動紀錄片風格（`openfilm` 製作）＋ 完整實拍拍攝指引（Real-World Live-Action Shooting Guide）。
- **互動網站**：新聞專題風（Editorial News Feature / Longform Journalism Style），含動態數據圖表、互動體驗、內嵌 8 分鐘視頻與報告下載。
- **PPT 與 Excel**：面向學術報告／公開展示（Academic Report & Public Exhibition），嚴謹引用、真實 Excel 公式與圖表、高視覺完成度簡報。

## 4. 單一真相源（Single Source of Truth）
- `data/master_data.json`：所有統計數字、受訪摘要與指標定義之唯一來源。
- `docs/master_brief.md`：核心研究問題、立場基調、章節架構與術語表。
- `docs/design_tokens.json`：跨視頻、網站與 PPT 統一色票、字體與視覺規範。
