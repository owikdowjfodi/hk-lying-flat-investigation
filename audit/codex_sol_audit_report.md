# Independent audit of the Hong Kong Lying Flat English project

**Audit date** 12 December 2026  
**Decision** Hold release. The delivered cut is 66.62 seconds over the advertised runtime, the offline player cannot advance chapter animations in Chrome, the player clips the picture at common widths, and the opening graphic puts a statistic from one survey question under the label of another.

## Critical (Must Fix)

### C1. The advertised 8:00 cut runs 9:06.62

The canonical delivery timeline lasts **546.62 seconds**, **66.62 seconds longer than 480 seconds (+13.88%)**. The player displays 09:06 because it floors seconds. The website nav, heading, iframe title and script link advertise eight minutes. The script and shooting guide end at 08:00, and the deck's companion line promises eight minutes. The chapter button labels inherit the script's target ranges, so the labels disagree with where the buttons actually seek. For instance, Chapter 6 is labeled 06:50–08:00 and seeks to **07:44.99**, already 54.99 seconds behind the listed start. The last scene starts at **08:32.14**. There are **1,388 whitespace-delimited narration words** across 16 scenes, compared with the script's estimate of about 1,160. The script lists a TTS rate of −4%, while the generator is set to +16%. The assets do not record the synthesis rate separately.

**Fix.** Edit and time the voiceover to the eight-minute brief, including the pauses, opening and credits. Generate the film, player labels, captions and storyboard timecodes from the measured cut. If a 9:06.62 cut is approved, relabel and retime the website, script, storyboard, player and deck together.

**Locations.** `web/index.html:23,260,265,273`, `video/SCRIPT_8MIN_EN.md:1–5,10–77`, `video/SHOOTING_GUIDE_AND_STORYBOARD.md:1,34,63–67`, `video/assets/chapter_timings.json:4–5,203–225`, `video/film.html:13–18,35–39`, `video/player.html:103–104,136–138,149–155`, `scripts/generate_video_audio.py:19–20,192–218`, `reports/HK_Lying_Flat_Academic_Exhibition.pptx` slide 18.

| Chapter | Script and storyboard start | Delivered start | Delta |
| --- | ---: | ---: | ---: |
| 1 | 00:00 | 00:02.00 | +2.00 s |
| 2 | 01:10 | 01:24.09 | +14.09 s |
| 3 | 02:45 | 03:15.41 | +30.41 s |
| 4 | 04:15 | 04:51.96 | +36.96 s |
| 5 | 05:45 | 06:40.98 | +55.98 s |
| 6 | 06:50 | 07:44.99 | +54.99 s |

### C2. Double-click playback leaves the motion graphics frozen

Opening `video/player.html` directly in default Chrome produced `SecurityError` on the player's access to `iframe.contentWindow.film`. The parent and chapter documents have opaque file origins. The empty catch hides the failure. Each chapter can set its own initial picture via `frame(0)`; the parent cannot advance it. Opening the exhibition website from disk inherits the same restriction in its embedded player. Audio, time controls and captions can still operate, obscuring the failure.

**Fix.** Use a self-contained player or a parent/child `postMessage` protocol with a chapter-ready handshake and source-window checks. Keep the current frame pending until the requested chapter reports ready. If serving locally is the chosen delivery method, update the launch path and declare that requirement in the package. Retest the direct-file entry point in a default browser if advertised.

**Locations.** `video/player.html:67–70,168–180,266–267`, `web/index.html:265,271`, `scripts/build_openfilm.py:615–628,714–715`.

### C3. Player flex layout crops the documentary and hides mobile controls

The 1920 px `.stage-box` shrinks as a flex item before the player applies its transform. Its fixed 1920 px iframe then extends past the box and is clipped. At **1440 × 720** Chrome measured an iframe width of **1173.3 px** after scaling and a clipping box of **880.0 px**. At **320 × 720** the iframe was **320.1 px** wide and the box retained just **53.3 px**. At 320 and 375 px the Ambient button's right edge was at **537.8 px**. The single-row controls and hidden page overflow prevent the mobile user from reaching all controls.

**Fix.** Keep the inner stage at a true 1920 × 1080 before scaling, then center its scaled bounds. Allow the controls to wrap or use a second row. Test the stage, scrubber, captions and every control at 320, 375, 768 and 1440 px and in the website embed.

**Locations.** `video/player.html:9–13,43–62,84–93,141–147`, `web/index.html:265`, `scripts/build_openfilm.py:457–461,491–510,589–595`.

### C4. The opening graphic assigns 24.6% to the wrong question

At local chapter time 20 s, the visible **Youth Upward Mobility Pessimism** card displays **24.6%** and later counts up to **59.7%**. The 24.6% is **negative life outlook in 2020**. Its comparable 2025 value is **41.1%**. The **59.7%** is the late-2025 **upward mobility pessimism** result, published October 2026. The animated intermediate values also imply observations that the source does not contain. The adjacent ratio card labels an animated **23.2× to 14.1×** as a global rank, although the rank is **#1**. PowerPoint slide 11 and the workbook correctly separate the survey items.

**Fix.** Reveal 59.7% as its own fixed result. If showing outlook change, plot the observed 24.6%, 32.6% and 41.1% with the dates and separate wording. Label the adjacent value “Median home price-to-income multiple” and display #1 as rank.

**Locations.** `video/pages/ch1_skyline.html:19–28,49–55`, `scripts/build_openfilm.py:195–205,219–224`, `data/master_data.json:42–57,291–299`, `reports/HK_Lying_Flat_Master_Database.xlsx` `4_Youth_Surveys_14!B34:C39`, `reports/HK_Lying_Flat_Academic_Exhibition.pptx` slide 11, `ppt/media/image6.png`.

## Moderate (Should Fix)

### M1. Different survey answers become a single prevalence or rejection claim

The master RQ1 calls **23%–30.5%** “direct self-reported adoption.” SoCO's **23%** is a hypothetical choice, YWCA's **27%** is student self-identification, and HKPH's **30.5%** is consideration of a pay decision linked to PRH. The negative answers mean **69% would not lie flat** in SoCO and **59.1% would not cut pay for PRH** in HKPH. “Rejected full withdrawal,” “endorsement,” and slide 9's headline “declined to lie flat” blur those distinctions. The slide's embedded chart labels the questions more accurately. Workbook C28 and C31 compute unweighted summaries of unlike items (**26.83%** and **47.33%** respectively). The worksheet footnote discloses the calculation, but the named averages have no common survey estimand and invite reuse as headline rates. The ~88,000 secondary students figure is an extrapolation from a non-probability school study. The narration presents it as an estimated headcount without saying how it was obtained.

**Fix.** Correct RQ1 at source. Present the three survey items and the two rejection items by exact question and sampled cohort. Replace the spreadsheet averages with individually labeled values. If retaining ~88,000, show its denominator and extrapolation caveat where the number appears.

**Locations.** `data/master_data.json:15–17,69–75,212–247,518–519`, `web/index.html:216,246,249`, `web/app.js:192–200`, `video/SCRIPT_8MIN_EN.md:38–45`, `video/SHOOTING_GUIDE_AND_STORYBOARD.md:50–54`, `video/pages/ch3_prevalence.html:14–34`, `reports/HK_Lying_Flat_Master_Database.xlsx` `4_Youth_Surveys_14!B28:D32`, `reports/HK_Lying_Flat_Academic_Exhibition.pptx` slides 8–9.

### M2. Survey definitions, periods and cohorts drift in several headlines

- **BOKSS S10.** The canonical 25.9% represents **moderate to extremely severe depressive symptoms**. The web essay, chapter graphic and narration shorten the upper boundary to “severe.” Slide 10 gives the correct depression band but calls **22.0%** simply “anxiety symptoms.” The field notes group the anxiety figure in the same severity band. Apply the instrument wording and keep the BOKSS sample distinct from the YWCA sample. The script and chapter graphic infer a decline in stigma from one YWCA wave, and the script links separate samples to psychological self-protection. Use a description of the observed attitudes and symptoms, or supply comparable waves and individual-level evidence. `data/master_data.json:329–338`, `data/raw_stream1_youth_surveys.md:112–118`, `web/index.html:249`, `video/SCRIPT_8MIN_EN.md:44–45`, `video/pages/ch3_prevalence.html:21–22`, deck slide 10.
- **HKFYG S08.** The website calls the **36.0%** marriage-intention sample an “adult cohort,” although it covers HK youth aged **13–29**. Chapter 4 combines intention and the **0.73** citywide fertility rate in one KPI. Keep the survey age range separate from the population-level fertility series and date both results. `data/master_data.json:96–111,304–312`, `web/index.html:249`, `video/pages/ch4_burnout.html:18`.
- **Jobsdb S11.** The **48%** burnout result is for Gen Z and Millennials. The **47%** workplace-happiness figure and the **n=1,020** survey count refer to the overall HK workforce sample. The script and chapter card bundle 47% into the wording or card for the younger subgroup. The website section lead drops the cohort from 48%. Name both denominators and flag full sample sizes explicitly alongside subgroup figures for Jobsdb and Randstad. `data/master_data.json:87–93,342–364`, `web/index.html:216`, `web/app.js:196–198`, `video/SCRIPT_8MIN_EN.md:51–52`, `video/pages/ch4_burnout.html:16–17`.
- **Kisi.** The **29.9%** and **#2 of 100 cities** are from Kisi's **2022** comparison. Present-tense copy beside 2025–2026 data obscures the period. Add 2022 next to the figures and store the benchmark date in the master. `data/raw_stream2_official_stats.md:111`, `data/master_data.json:183–191`, `web/index.html:239`, `video/SCRIPT_8MIN_EN.md:52`, `video/SHOOTING_GUIDE_AND_STORYBOARD.md:55`, `video/pages/ch4_burnout.html:17`, workbook `3_Wages_Labour_Demographics!B52:D53`, deck slide 11.

### M3. PRH and LPH comparisons overstate population coverage or policy delivery

**80,600** is the stock of **non-elderly single applicants of all eligible ages** in QPS at Q3 2026. The website and master policy table call them “youth.” The **4.4 years** is a general-applicant composite, covering families **and elderly one-person applicants**. The narration describes it as a family-only measure and says it occurred “by late 2026” in place of Q3. The prior traditional AWT and subsequent CWT have different coverage. The Q3 source shows **5.3 years PRH / 2.8 years LPH**. The **~30,000** figure is LPH programme scale across 13 sites, with no delivered-as-of-Q3 count established by the cited material. The script and chapter card imply the full programme stock was already responsible for the result. **~2,200** is a quota ceiling, not the verified number offered each year. Rounded under-30 endpoints imply a 46.25% decline, consistent with the reported **46%**.

**Fix.** Use the precise population, quarter, definitions and fiscal-year endpoints (2019/20 and 2023/24). Refer to LPH's contribution and the programme target as separate facts. Describe the QPS cap as up to about 2,200 flats per year, subject to its 10% rule. Distinguish exceeding the one-person income test for an applicant from any consequences for existing tenants. The calculator already scopes the result as an income/assets screen.

**Locations.** `data/master_data.json:37,129–141,451–454,520`, `data/raw_stream2_official_stats.md:42–51`, `data/raw_stream4_academic_policy.md:71`, `web/index.html:141–142,313`, `video/SCRIPT_8MIN_EN.md:25–29,74–75`, `video/pages/ch2_cliff.html:14–15`, `video/pages/ch6_policy.html:15–19`, `video/SHOOTING_GUIDE_AND_STORYBOARD.md:63–64`, workbook `2_Housing_PRH_SDU!B26:F41` and `5_East_Asia_and_Policies!E18:F18`, deck slide 15 and its notes.

### M4. Living costs, rent and graduate pay are broader in the copy than in the evidence

HK$16,789 comes from Lingnan/Oxfam's survey of working youth aged 18–29 earning under HK$20,000/month. The script and Chapter 2 graphic read as a benchmark for all young adults in that age range. HK$19,750 is the midpoint of JIJIS's advertised HK$19,500–20,000 band, not an observed earnings median, and it is labeled a median in the master benchmark, on the web chart via that field, in Chapter 2, in narration and in the workbook label. The PPT chart distinguishes midpoint from UGC mean. Chapter 2 juxtaposes the SDU-wide **HK$5,000** median rent with the **37.9%** one-person SDU rent-to-income ratio without identifying the change of population. The narration also upgrades the master estimate of **220,000 residents** to “over 220,000.”

**Fix.** Label the Lingnan cohort and year, JIJIS advertised midpoint and SDU rent denominator explicitly. Use “about 220,000.” Propagate from the master, including to generated narration.

**Locations.** `data/master_data.json:143–153,165–172,277–286`, `web/app.js:145–173`, `video/SCRIPT_8MIN_EN.md:28–32`, `video/pages/ch2_cliff.html:18–26`, workbook `3_Wages_Labour_Demographics!B25:F26` and `2_Housing_PRH_SDU!B47:C56`, deck slides 6–7 and slide 6 notes.

### M5. Unsupported quantities and causal generalizations enter the narration

The master provides no count of **“hundreds of thousands”** of unique weekend Shenzhen shoppers and no measure of how many people chose *runology*. The web's signed **−129,600** is the sum of two 2020–22 net movement windows. It is not a gross emigration count or an estimate of motive. The master lists **+212,000** in the next window, so Chapter 5's open-ended “post-2019 demographic contraction” needs a specified demographic measure and period. The two papers cited for “across East Asia” discuss China or the associations in their own samples and designs. The master provides no comparative causal evidence across the five regions. Demographia's “#1” is a ranking within its surveyed major markets. Some web and narration copy expands it to a claim about all markets. “Decades away” from a private purchase likewise needs stated saving and deposit assumptions.

**Fix.** Keep migration signed and date-bound. Describe cross-border shopping and emigration qualitatively unless unique-person and motive data can be cited. Narrow the claims for the psychology papers to the evidence and qualify the Demographia universe and purchase estimate.

**Locations.** `data/master_data.json:32,203–209,403–406,507–511`, `web/index.html:53,76,141,300`, `video/SCRIPT_8MIN_EN.md:16,29,58,65–68`, `video/pages/ch5_east_asia.html:18`, `video/SHOOTING_GUIDE_AND_STORYBOARD.md:61–62`.

### M6. The website and workbook distort elapsed time or hide missing index years

The web fertility plot spaces seven observations by array index, so **2015–2019** takes the same space as **2024–2025**. The workbook fertility chart uses a categorical `TextAxis` with the same effect. PowerPoint slide 12 places the points by calendar year. The web RVD lines bridge missing years with solid segments. Its normalization and displayed changes (−25.8%, +1.2%) are correct for the supplied endpoints, but a continuous line hides missing observations. PowerPoint slide 5 marks those bridges as dashed. Several formats call the **2019 annual average** a peak. The raw record treats 391.0 as an annual average and distinguishes it from the monthly high.

**Fix.** Use a numeric/date axis for elapsed time. Mark or leave gaps for unavailable values. Say “2019 annual average” or “2019 level” unless a defined annual peak over a stated range is being discussed.

**Locations.** `web/app.js:94–128,212–227`, `web/index.html:68,76`, `scripts/build_excel.py:499–512`, workbook chart on `3_Wages_Labour_Demographics` using `B59:C65`, `video/SCRIPT_8MIN_EN.md:31–32`, `video/pages/ch2_cliff.html:24`, `video/SHOOTING_GUIDE_AND_STORYBOARD.md:48`, `data/raw_stream2_official_stats.md:25–36`, deck slides 5 and 12.

### M7. The player loses sync and handles seek, captions and replay incompletely

A seek during playback advances narration and the UI without repositioning ambient audio. Chrome showed a seek to **03:30** with the bed still around **00:01**. The bed toggle also resumes its old position. The animation clock caps the advance at 250 ms per frame while audio runs independently, so a delayed or backgrounded tab can drift. The single queued animation callback has no cancellation ID. Rapid pause/resume can leave pending callbacks for the new playback state. At end, Play shows again, but pressing it stays at **09:06** instead of starting over. Paused seeking from a cue to 00:00 kept the old caption visible. During chapter switches, the parent can briefly call the departing frame with the incoming chapter's local time. Rejected media starts and frame failures are suppressed.

**Fix.** Use one timeline clock with explicit audio re-sync, one cancellable animation callback and a chapter-ready handshake. Reposition both audio tracks on seek, resume or toggle. Clear captions outside active cues, reset on replay and surface actionable player errors. Test pause/seek, rapid toggles, reopening a background tab, captions on/off and replay from EOF.

**Locations.** `video/player.html:158–180,188–267`, `scripts/build_openfilm.py:606–715`.

### M8. OpenFilm and the player diverge at the opening, credits and captions

The tracks are structurally valid and non-overlapping. The visual track spans **02.00–542.62 s**. There is no picture clip in the first 2 seconds or the last 4 seconds, although the generator calls the final 4 seconds an “end-card hold” and the storyboard calls for a credits slate. The player keeps the last page during those four seconds and omits the clip fades and OpenFilm's ambient volume/envelope settings. It uses the global VTT-derived cues, but `film.html` has no caption track and no matched `scene_*.vtt` sidecars exist next to its 16 MP3s. The OpenFilm play/export timeline consequently has no authored caption source under the documented clip convention. Also, all 16 JSON scene lengths exceed measured media durations by **0.426–0.456 s** due to deliberate timing padding. This is consistent with the pauses, but the schema calls the padded span “duration.” For example, the final MP3 ends at **540.628 s** on the timeline, while its final cue ends at **541.071 s**.

**Fix.** Author the opening and credits coverage as intended clips with a scene schedule shared by both players. Add supported clip-relative caption tracks or sidecars for OpenFilm while preserving the global accessible transcript. Expose measured media duration and intentional hold separately, then derive caption ends and fades from the approved cut.

**Locations.** `video/film.html:12–40`, `video/player.html:124,164–175,188–208,233–237`, `video/assets/chapter_timings.json:18–20,223–225`, `video/assets/narration_en.vtt:3–4,198–199`, `video/SHOOTING_GUIDE_AND_STORYBOARD.md:38,66–67`, `scripts/generate_video_audio.py:75–80,188–218`, `scripts/build_openfilm.py:393–444`.

### M9. The live-action swap map points to clips and tracks that do not exist

The guide says the 30 shots map one-to-one to current film clip timing and instructs the director to replace a Track 2 `<img>`. Track 2 contains narration MP3s. Background stills are inside chapter HTML, the film has six visual iframe clips, and Track 3 contains the ambient WAV. The same incorrect replacement assumption appears in the bundled notes. Some director-note fields are also rewritten on every animation frame despite being chapter-level content.

**Fix.** Mark the 30-shot board as a proposed live-action edit and map its shots to real positions after the recut. Document how to insert a footage track below a deliberately transparent graphic layer, or restructure the chapter shot as a new editable clip. Generate notes from that mapping and refresh them on chapter changes.

**Locations.** `video/SHOOTING_GUIDE_AND_STORYBOARD.md:32–38,78–81`, `video/film.html:12–39`, `video/pages/ch1_skyline.html:10–11`, `video/player.html:182–186,263`, `video/timings_bundle.js:1` `director_notes`, `scripts/build_openfilm.py:41–83,630–634`.

### M10. Keyboard and assistive-technology users cannot operate or interpret several controls

Chrome found **zero associated labels or aria-labels for all five website sliders** and **five clickable survey headers with tab index −1 and no aria-sort**. Chart tooltips bind mouse events only. The three SVGs have no SVG title, description or per-point keyboard interaction. The mobile website reached **354 px scroll width at a 320 px viewport**, with calculator fields overflowing, and the **330 px** policy-card grid minimum introduces a separate narrow-width constraint. In the player the iframe and scrubber are unlabeled, the click-to-play overlay is a div, and toggle state is conveyed largely through styling. The native Play button provides an alternative.

**Fix.** Give every control a programmatic label, add keyboard-operable buttons inside sortable headers with aria-sort on the active header, and expose equivalent chart values and series labels in text or tables. Give the overlay button semantics and the correct focus behavior, label the player controls and reflect toggle state. Constrain grid tracks and child min-widths to available space at 320 px.

**Locations.** `web/index.html:83–93,109–114,157–191,223–233,320–337`, `web/app.js:275–278,361–365,381–387,475–485`, `web/styles.css:503–516,747–752,788–800,883–891`, `video/player.html:67–93,259–264`.

### M11. Bundled playback needs no paid service, but regenerating the narration needs a network

No project-owned paid API keys, billable API calls, external runtime CDN dependencies or `openfilm media get` invocation were found in `scripts/`, `web/` or `video/`. The HTTPS strings are research citations, including publisher and DOI destinations. The supplied browser entry points made no external requests in the smoke test. The `edge_tts.Communicate(...).stream()` builder, however, uses the Edge online speech service, and a first `npx -y openfilm@latest` invocation can retrieve a package from npm. “Free Local TTS” and “100% free local ... narration” overstate offline reproducibility. The included media plays from local files.

**Fix.** Document playback versus regeneration requirements and describe the current TTS dependency as network-based and credential-free for this project. Pin the OpenFilm version. Use an offline engine if air-gapped regeneration is part of the deliverable.

**Locations.** `scripts/generate_video_audio.py:1–2,12,19–20,61–65`, `video/SCRIPT_8MIN_EN.md:5`, `video/SHOOTING_GUIDE_AND_STORYBOARD.md:79`, `web/index.html:387`, `web/app.js:375–377`, `web/data_bundle.js:456–625,826–871`, `video/data_bundle.js:456–625,826–871`.

### M12. Several claimed source paths do not establish a study's exact version

The packages agree on S01–S14, but many citations are homepages. For example the raw AXA notes include a report-specific release and the master points at the PR Newswire homepage. The searchable web survey table has no survey-specific source links at all. The raw S05 notes place **5.5/10** in the **2022 initial release** and list the **n=820** quantitative publication in 2023. The master and workbook display **2023 / n=820 / 55.0%** together without documenting which phase supplied that figure. October 2026 is a release date for HKFYG S07, while late 2025 is the fieldwork period. The master and workbook distinguish them, but charts and labels often omit one of the dates.

**Fix.** Record report-level links, fieldwork, release dates and applicable sample bases in the master, then surface them in the survey table, workbook and deck sources. Confirm the S05 denominator from the study before relabeling the number. Give S07 both dates where adjacent series or artifacts use different year conventions.

**Locations.** `data/master_data.json:53–57,263–274,289–300,368–378`, `data/raw_stream1_youth_surveys.md:55–60,79–83,145–152`, `web/app.js:193–196,348–357`, workbook `4_Youth_Surveys_14!B12:L14`, deck slides 2, 11 and 17 with notes.

## Minor (Polish)

- **Use accessible and accurate link text.** “Open Fullscreen Player” opens a separate ordinary tab, and ten academic targets share “Source ↗” as their link name. Label the first action “Open standalone player” or implement fullscreen. Include each study name in its accessible link text. `web/index.html:271`, `web/app.js:375–377`.
- **Align archival references with the linked content.** The PowerPoint closing slide names the companion film and website, but the slide XML has no hyperlink relationships for those items. Add working package-relative links where supported or label the exact companion files for offline readers. The guide's end-credit QR/link is expressly a placeholder. `reports/HK_Lying_Flat_Academic_Exhibition.pptx` slide 18, `video/SHOOTING_GUIDE_AND_STORYBOARD.md:67`.
- **Reduce copy drift from hard-coded values.** The current website RVD endpoints and benchmark values check out, but labels/thresholds in the app and most chapter values are literals even though the export claims shared data coverage. The builder loads timing/captions and emits literal fact copy. Format values from source fields at build time and fail builds when output numbers, periods or scoped labels diverge. `web/index.html:360–363`, `web/app.js:111–128,168–178,192–200,431–450`, `scripts/build_openfilm.py:15–16,186–384`.

## Verified coverage

| Check | Evidence |
| --- | --- |
| Data bundles and four deliverables | Both `data_bundle.js` payloads match the full master JSON and design tokens. The player timing payload matches the timeline JSON. The 16 timeline text blocks match the script after stripping Markdown emphasis. Both report files were inspected. |
| Workbook | Six sheets, 546 reconciled cells across KPI values and metadata, official series, policy and regional tables, all 14 survey records, working-hours benchmarks, citations and glossary. All 70 formulas had cached values and no cached Excel errors were found. Three native charts were inspected through their series, categories and cached data. The dashboard calculates HK$2,570 excess over the PRH cap and a 4.0× unemployment ratio correctly. |
| Deck | All 18 slides and 18 notes inspected via the packaged XML. All 24 bibliography targets on slide 17 match the master URLs. The six embedded data figures were checked visually. The key underlying housing, wage, survey, fertility and policy values match the master at the precision shown. Binary report references use worksheet cells or slide numbers. |
| Relative links and runtime | 54 local HTML `src`/`href` references resolved. All six dynamically loaded chapter pages and all 16 narration paths exist. The four site and six chapter image references loaded in Chrome. The WAV is 548.62 s long and covers its 546.62 s film trim. All project JS bundles checked with Node passed, and the 18 existing calculator/diagnostic tests passed. Chrome exercised the chart modes, regional switcher, calculator presets, completed diagnostic and survey filter without an uncaught website error. |
| Film and frames | Six chapter intervals are contiguous from 2.00 through 542.62 s. The 16 measured MP3s do not overlap on the narration track. The ambient track can overlap the other tracks. All six chapters passed 16 finite timestamp probes in forward, reverse and repeated order for text, computed styles and geometry, with no missing DOM nodes, exceptions or NaN at those probes. |
| Scope | Chrome headless tested the default file origin and a separate diagnostic session with file-origin restrictions relaxed to exercise player logic. Publisher pages were not revalidated live. The audit did not run a full OpenFilm render, resynthesize audio or open the reports in their Office desktop applications. |

## Release sequence

1. Fix the frame transport and responsive stage so the existing documentary can be judged from its actual offline entry point.
2. Lock the approved running time and correct the opening measures. Regenerate the assets and player from the corrected narrative, timeline and caption sources. Check the first two and last four seconds in both playback paths.
3. Correct source definitions and presentation across all four deliverables. Recheck accessibility, caption/seek/replay behavior, link resolution and the network-free playback path in the release package.

