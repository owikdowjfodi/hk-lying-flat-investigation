# Real-World Live-Action Shooting Guide & Shot-by-Shot Storyboard (00:00 – 08:00)
## Documentary Title: *Opting Out in a Hyper-Dense City: Hong Kong's "Lying Flat" Generation*
**Prepared By:** `Gemini 4 Neon (High)` | **Language:** English  
**Purpose:** Provides a complete field-production manual so the creator can shoot authentic Hong Kong documentary footage on a zero/low-budget kit (smartphone/mirrorless + gimbal + lavalier) and seamlessly drop real video clips into `video/film.html` (OpenFilm) to replace or layer over the included digital visuals.

---

## 1. Zero-Budget Field Kit & Visual Grammar

- **Camera / Phone Settings:** Shoot 4K (or 1080p) at **24fps** (1/48s or 1/50s shutter) for cinematic documentary cadence; 60fps only for deliberate slow-motion commuter/crowd B-roll (conformed to 24fps in edit).
- **Color Profile & Look:** Shoot neutral/flat (Log or Standard with lowered saturation/contrast). Grade toward our unified **Hong Kong Broadsheet & Documentary Palette** (`docs/design_tokens.json`): deep slate shadows (`#111317`), restrained jade-teal architectural midtones (`#1E6B64`), warm tungsten interiors (`#C98A2E`), and selective vermilion accents (`#C83E2B`) from traffic lights, taxis, or signage.
- **Audio Capture (Crucial for Realism):** Record 30 seconds of pure ambient room tone / city soundscape at every location (MTR door chime & rail hum, Sham Shui Po street murmur, Central rain/footsteps, Victoria Harbour ferry horn & water lap).
- **Legal & Ethical Protocol in Hong Kong Public Spaces:**
  - Filming general public streetscapes without obstructing pedestrian flow does not require a commercial Film Services Office permit for small handheld/non-tripod documentary crews, *however* private malls, MTR stations (paid areas), and Housing Authority estate interiors require prior permission — shoot MTR exteriors/footbridges and public roads unless cleared.
  - Obtain written/recorded informed consent before filming identifiable interviewees or residential interiors (especially subdivided flats). Offer silhouette/back-lit framing or voice-only anonymity when discussing PRH eligibility or workplace quiet quitting.

---

## 2. Six Core Hong Kong Filming Locations & Time Windows

| Loc ID | Hong Kong Location | Best Lighting Window | Narrative Role | Key Visual Motifs |
| :--- | :--- | :--- | :--- | :--- |
| **LOC-1** | **West Kowloon Art Park / TST Promenade** | 17:45–18:45 (Blue Hour Dusk) | Act I Hook & Act VI Reflection | Solitary young figure in foreground against illuminated Hong Kong Island towers across calm water. |
| **LOC-2** | **Sham Shui Po (Fuk Wa St / Pei Ho St) & Mong Kok** | 16:30–19:30 (Late Afternoon → Dusk) | Act II Housing Compression | Old *tong lau* stairwells, rows of stacked electricity meters, glowing cramped upper-floor windows, bustling affordable street stalls. |
| **LOC-3** | **Choi Hung Estate / Wah Fu Estate / Oi Man Estate** | 07:30–09:30 (Soft Morning) or 16:00–17:30 | Act II & VI Public Housing Safety Net | Geometric pastel concrete symmetry, rooftop basketball court, elderly residents resting on podium benches, redevelopment notices. |
| **LOC-4** | **Central (Connaught Rd / Pedder St / Mid-Levels Escalator)** | 17:45–19:00 (Exact 6:00 PM Knock-Off) | Act IV Overwork vs. Quiet Quitting | Glass towers still glowing with late-shift desks while young staff walk steadily out onto wet pavement at 6:00 PM sharp. |
| **LOC-5** | **Kwun Tong / Kowloon Bay Industrial Buildings (*Gung Haa*)** | 11:00–15:00 (Daylight Interior) | Act IV Slashers & Alternative Work | Freight elevators, concrete factory hallways opening into minimalist coffee roasteries, design studios, freelance desks. |
| **LOC-6** | **East Rail Line Footbridges / Lo Wu Approach / Cross-Harbour Overpasses** | Fri 18:30–20:30 or Sat 09:00–11:00 | Act IV Cross-Border Decompression & Crossroads | Weekday rush compression contrasted with relaxed weekend crowds pulling foldable carts northward toward Shenzhen. |

---

## 3. Proposed 30-Shot Live-Action Storyboard & OpenFilm Integration Map

The current digital cut in `video/film.html` runs **exactly 08:00 (480.00s)** across **6 chapter tracks** (`Ch 1: 00:00–01:05`, `Ch 2: 01:05–02:44`, `Ch 3: 02:44–04:13`, `Ch 4: 04:13–05:51`, `Ch 5: 05:51–06:46`, `Ch 6: 06:46–08:00`). Below is the proposed 30-shot live-action shooting board aligned to those six chapters.

**How `video/film.html` tracks are structured:**
- **Track 1 (`<section>` 1):** Six `window.film` animated editorial chapters (`pages/ch1_skyline.html` … `pages/ch6_policy.html`) covering `0.00s` to `480.00s` continuously.
- **Track 2 (`<section>` 2):** Sixteen English narration `<audio>` clips (`assets/scenes_audio/scene_X_Y.mp3`, played at `speed="1.05704"` with matching OpenFilm `.vtt` caption sidecars beside every MP3).
- **Track 3 (`<section>` 3):** Zero-cost synthesized ambient underscore (`assets/ambient_bed.wav`).

To composite real-world Hong Kong video footage into OpenFilm, add a dedicated `<section>` track **below Track 1** for your `<video src="assets/shot_XX.mp4#t=...">` clips and hide or remove the `.bg-photo` `<img>` element inside the corresponding `pages/chX_*.html` file so the animated data cards float cleanly over your live footage.

| Shot # | Timecode | Ch. | Framing & Camera Move | Real-World Live-Action Visual & Location | Audio / Ambient Cue | On-Screen Data / Graphic Overlay |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | 00:00–00:12 | 1 | Wide Static → Slow Push-In (50mm) | **LOC-1 (West Kowloon):** Blue-hour skyline of Hong Kong Island shimmering across Victoria Harbour. | Soft harbour water lap + distant Star Ferry horn; ambient bed enters. | None (let image breathe 3s before VO). |
| **02** | 00:12–00:22 | 1 | Medium Over-Shoulder (35mm) | **LOC-1:** Young person seen from behind sitting calmly on waterfront stone ledge, headphones on, unhurried. | Subtle wind + footsteps fading. | Lower-third timestamp: *Victoria Harbour, 18:14 HKT*. |
| **03** | 00:22–00:36 | 1 | Low-Angle Tilt Up (24mm) | **LOC-4 (Central):** Towering glass financial facades rising vertically into twilight sky. | Subtle city traffic hum. | Animated callout: **#1 Least Affordable Housing (16 Years)** — **14.1x** Multiple. |
| **04** | 00:36–00:46 | 1 | Eye-Level Tracking (50mm, 60fps→24fps) | **LOC-4:** Dense stream of young commuters crossing Pedder Street crosswalk. | Muffled pedestrian crossing signal ("tick-tick-tick"). | Stat card: **59.7% Youth Pessimistic on Upward Mobility** *(HKFYG, 10-Yr High)*. |
| **05** | 00:46–00:58 | 1 | Minimalist Graphic Plate / Dark Cut | Dark charcoal screen (`#111317`) over subtle skyline bokeh. | Crisp tonal swell. | Main Title: **OPTING OUT IN A HYPER-DENSE CITY** + *躺平 (Tangping)*. |
| **06** | 00:58–01:10 | 1 | Fast Montage (3 × 4s cuts) | Quick glimpses: Sham Shui Po stairwell → Choi Hung facade → Kwun Tong desk lamp. | Subtle rhythmic pulse. | Subtitle super: *14 Surveys. 10 Years of Official Data. One Broken Equation.* |
| **07** | 01:10–01:26 | 2 | Symmetrical Wide Shot (24mm) | **LOC-3 (Choi Hung / Oi Man):** Geometric expanse of classic Hong Kong public housing balconies. | Birds + distant estate chatter. | Big Number Reveal: **HK$13,230 / month** *(1-Person PRH Limit, 2026/27)*. |
| **08** | 01:26–01:40 | 2 | Tight Detail Cutaway (85mm) | **LOC-3:** Close-up of weathered public housing mailbox bank or estate signage; asset-limit graphic. | Crisp paper/envelope sound design. | Sub-callout: *Net Asset Limit: HK$295,000 (Eff. Apr 1, 2026)*. |
| **09** | 01:40–02:00 | 2 | Full-Screen Animated Chart (OpenFilm Page) | Dark documentary graphic stage *(keep graphic or layer subtle LOC-2 texture at 15% opacity)*. | Clean data-tick cues. | **Income Cliff Bar Chart:** HK$13,230 PRH Cap vs. HK$15,800 (Age 15–24) vs. HK$16,789 Living Cost. |
| **10** | 02:00–02:15 | 2 | Medium Portrait / Silhouette (50mm) | **LOC-4 / LOC-5:** Young office worker checking pay stub or phone calculator on an evening tram/bus window. | Tram bell + soft rain on glass. | Label: *"The Reverse Meritocracy Dead Zone"*. |
| **11** | 02:15–02:30 | 2 | Full-Screen Animated Line Chart | Animated divergence graph: RVD Sale Price Index falling (391.0→290.1) while RVD Rental Index climbs above 2019 peak (**196.7**). | Subtle rising synth tone. | Dual-axis line chart with 2019–2025 callouts. |
| **12** | 02:30–02:45 | 2 | Tight Handheld Interior / Architectural Cut (24mm) | **LOC-2 (Sham Shui Po):** Narrow *tong lau* corridor, stacked electric meters, warm light spilling from a tiny doorway *(or consenting SDU tour)*. | Air-conditioner hum + stairwell echo. | Floorplan graphic: **118.4 sq ft (11 m²)** median SDU • **37.9%** 1P Rent-to-Income. |
| **13** | 02:45–03:05 | 3 | Full-Screen Survey Matrix (OpenFilm Page) | Editorial newsprint-style animated bar comparison on dark stage. | Subtle percussive beat. | **Who Lies Flat?** YWCA **27.0%** (Teens) • HKPH **30.5%** (PRH) • SoCO **23.0%** (Grassroots). |
| **14** | 03:05–03:18 | 3 | Medium Street Candid (50mm) | **LOC-2 / Kowloon Park:** Secondary students in uniform walking slowly home after dusk tutoring. | Distant school bell / city chatter. | Callout: *Extrapolated ~88,000 secondary students (YWCA 2025, n=990)*. |
| **15** | 03:18–03:35 | 3 | Split-Screen Counter-Evidence Visual | Left: Busy young barista/delivery rider working hard (**LOC-2/5**). Right: Animated counter-stat card. | Espresso steam / street motion. | **59.1%–69%** Reject Lying Flat • **80.3%** Feel Useful • **83.5%** Value Learning. |
| **16** | 03:35–03:48 | 3 | Medium Observational Shot (35mm) | **LOC-2:** Young grassroots worker counting coins / checking prices at a Sham Shui Po wet market at dusk. | Market ambience. | Quote card: *"No conditions to truly lie flat" — Lingnan Univ. & Oxfam (2023)*. |
| **17** | 03:48–04:15 | 3 | Animated Trend Card + Soft B-Roll | Quiet public library or evening rooftop overlooking apartment blocks. | Gentle piano / ambient drone. | **41.2%** Teens >1 Yr • **65.2%** Neutral/Positive • **25.9%** Depression Symptoms *(BOKSS)*. |
| **18** | 04:15–04:32 | 4 | Time-Lapse / Locked Wide (24mm) | **LOC-4 (Central):** Office towers transitioning from daylight to 6:15 PM; rows of fluorescent office windows remain lit. | Clock tick → elevator chime. | **#2 Most Overworked City** *(Kisi)* • **29.9%** Work >48 hrs/wk • No Statutory Cap. |
| **19** | 04:32–04:48 | 4 | Full-Screen Burnout Chart (OpenFilm Page) | Animated horizontal bars comparing Jobsdb (48% Gen Z/Millennial burnout), AXA (49%), Randstad (45% Millennial quiet quitting). | Low rhythmic pulse. | Highlight: **47% Happy at Work** — Lowest of 8 APAC Markets *(Jobsdb 2026)*. |
| **20** | 04:48–05:05 | 4 | Archival / Warm Vintage Contrast → Modern Empty Playground | **LOC-3 (Wah Fu / Choi Hung):** Quiet estate playground or empty bridal shop window in Prince Edward. | Soft nostalgic hum fading. | Traditional script: *Oi (捱)* — Job → Flat → Marriage → Kids *(struck through)*. |
| **21** | 05:05–05:18 | 4 | Animated Demographic Curve | Dual chart: Marriage Intention (**36.0%**, lowest of 6 societies) & Total Fertility Rate plunging (**1.20 → 0.73**). | Soft descending chime. | Youth Unemployment (20–24): **11.2%** vs. **2.8%** Citywide *(C&SD 2025)*. |
| **22** | 05:18–05:32 | 4 | Handheld Interior Follow (35mm) | **LOC-5 (Kwun Tong):** Young *slasher* brewing pour-over coffee or editing design work in a sunlit industrial-building studio. | Quiet lo-fi room tone, keyboard clicks. | Lexicon Card: **Slasher (斜槓族)** • **Fat Hai (佛系)** • **Three No's (三不)**. |
| **23** | 05:32–05:45 | 4 | Elevated Wide Shot (35mm) | **LOC-6 (East Rail / Lo Wu Footbridge):** Commuters wheeling foldable shopping carts toward northern rail gates at sunset. | Train whoosh + suitcase wheels. | Lexicon Card: **Bak Soeng Siu Fai (北上消費)** • **Runology (潤學)**. |
| **24** | 05:45–06:20 | 5 | Animated 5-Region East Asian Matrix | Crisp typographic comparison grid sweeping across Hong Kong, Mainland China (*996/Neijuan*), Japan (*Satori*), South Korea (*Sampo*), The West (*Quiet Quitting*). | Clean editorial transition clicks. | Citations: *Zhang et al. (PolyU, 2025)* • *Zheng et al. (BJSP, 2023)*. |
| **25** | 06:20–06:50 | 5 | Structural Highlight Diagram | Animated 4-pillar summary isolating Hong Kong's unique trap: 14.1x Housing + HK$13.23k PRH Cliff + No Hours Cap + No Domestic Hinterland. | Deep bass undertone. | Title: *Why Hong Kong's Equation Is Structurally Unique*. |
| **26** | 06:50–07:10 | 6 | Wide Construction / Modular Estate Exterior | **New Territories / Kai Tak LPH or public housing construction crane silhouette** (filmed from public walkway). | Distant construction / wind. | **Policy Progress:** Under-30 PRH Apps **-46%** • General Wait Cut to **4.4 Years**. |
| **27** | 07:10–07:28 | 6 | Animated Policy Gap Split Card | Contrast graphic: **4.4 yrs** General CWT vs. **80,600** Excluded Non-Elderly Singles (~2,200 flats/yr cap) + **8 m²** BHU minimum floor. | Crisp balance cue. | Note: *Youth Development Blueprint (160+ Measures) & GBA Subsidies*. |
| **28** | 07:28–07:45 | 6 | Slow Gimbal Walk / Return to Harbour (35mm) | **LOC-1 (West Kowloon):** Dusk deepens into night; warm reflections ripple across Victoria Harbour; young friends talking quietly on a bench. | Harbour ambience swells gently; warm ambient chord resolves. | Quote Super: *Neither mass surrender nor passing meme — a quiet renegotiation.* |
| **29** | 07:45–07:55 | 6 | Wide Static Horizon (50mm) | **LOC-1:** Full Hong Kong skyline mirrored in still water; silhouette stands up and walks calmly along promenade. | Voiceover concludes cleanly at 07:53. | Closing Question Super: *"What kind of city makes standing up worth the climb again?"* |
| **30** | 07:55–08:00 | 6 | Clean Broadsheet End Card | Charcoal end slate (`#111317`) with sources (C&SD, HKHA, Demographia, HKFYG, YWCA, Jobsdb, Randstad, PolyU, HKU, CUHK). | Ambient bed fades to 0 over 4s. | Credits + QR/Link placeholder to Interactive Editorial Report & Excel/PPT Archive. |

---

## 4. Field Interview Checklist (Optional Upgrade)
If you record 2–3 real Hong Kong youth voices (30–45s soundbites each) to intercut into Chapters 2, 3, and 4:
1. **Suggested Archetypes:** (a) A 24–28 yr-old graduate navigating rent vs. the HK$13,230 PRH cliff; (b) A Kwun Tong *slasher* or *quiet quitter* who left 60-hour corporate overtime; (c) A pragmatic striver who rejects lying flat despite housing pessimism.
2. **Core Non-Leading Interview Prompts:**
   - *"When you hear the phrase 'lying flat' in Hong Kong, what does it actually look like in your circle?"*
   - *"Have you ever calculated whether a promotion or overtime actually moves you closer to having your own place?"*
   - *"What would make you feel that working harder in Hong Kong pays off again?"*
3. **Compositing Real Footage Into `video/film.html`:**
   - Open `video/` in OpenFilm Studio (`npx -y openfilm@latest open video`).
   - Place exported `.mp4` clips in `video/assets/`.
   - Insert a new `<section>` track **below Track 1** (since Track 1 renders on top in OpenFilm) containing `<video src="assets/shot_01.mp4#t=0,12" at="0" muted style="object-fit:cover"></video>`, and set `.bg-photo { display: none; }` (and lower `.scrim` opacity) inside the matching `pages/chX_*.html` page so all Track 1 animated charts, Track 2 narration + `.vtt` sidecars, and Track 3 ambient bed stay 100% synchronized!
