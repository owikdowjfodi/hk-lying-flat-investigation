"""Audit-hardened OpenFilm 8:00 (480.00s exact) Documentary Builder.
Fixes C1 (exact 480.00s cut via OpenFilm native speed), C2 (file:// postMessage handshake),
C3 (unclipped 1920x1080 stage + mobile wrapping controls), C4 (exact Ch1 observed measures),
M2–M5 (scoped data labels), M7 (single-clock sync/seek/replay/captions), M8 (0.00-480.00 continuous visual coverage),
M9 (accurate OpenFilm track swap notes refreshed on chapter change only), and M10 (full a11y controls).
"""
import json
import pathlib
import re

ROOT = pathlib.Path(r"C:\Users\user\OneDrive\桌面\anti\hk-lying-flat-project")
VIDEO_DIR = ROOT / "video"
PAGES_DIR = VIDEO_DIR / "pages"
PAGES_DIR.mkdir(parents=True, exist_ok=True)

TARGET_DURATION = 480.00  # Exact 08:00

raw_timings = json.loads((VIDEO_DIR / "assets" / "chapter_timings.json").read_text(encoding="utf-8"))
vtt_text = (VIDEO_DIR / "assets" / "narration_en.vtt").read_text(encoding="utf-8")

raw_total = raw_timings.get("raw_total_duration_seconds", raw_timings["total_duration_seconds"])
speed_factor = round(raw_total / TARGET_DURATION, 5)  # e.g. ~1.057x (imperceptible +5.7%, OpenFilm native speed)

def scale_t(sec: float) -> float:
    return round(sec / speed_factor, 2)

def fmt_mmss(sec: float) -> str:
    m = int(round(sec)) // 60
    s = int(round(sec)) % 60
    return f"{m:02d}:{s:02d}"

# Build exact 480.00s scaled chapters
scaled_chapters = []
for ci, ch in enumerate(raw_timings["chapters"]):
    raw_st = ch.get("raw_start", ch["start"])
    raw_en = ch.get("raw_end", ch["end"])
    st = 0.0 if ci == 0 else scale_t(raw_st)
    en = TARGET_DURATION if ci == len(raw_timings["chapters"]) - 1 else scale_t(raw_en)
    sc_list = []
    for sc in ch["scenes"]:
        r_st = sc.get("raw_start", sc["start"])
        r_md = sc.get("media_duration", sc.get("duration", 10.0))
        sc_start = scale_t(r_st)
        sc_dur = round(r_md / speed_factor, 2)
        sc_list.append({
            **sc,
            "raw_start": r_st,
            "start": sc_start,
            "played_duration": sc_dur,
            "end": round(sc_start + sc_dur, 2),
        })
    scaled_chapters.append({
        "chapter_index": ch["chapter_index"],
        "title": ch["title"],
        "raw_start": raw_st,
        "raw_end": raw_en,
        "start": st,
        "end": en,
        "time_range_label": f"{fmt_mmss(st)}–{fmt_mmss(en)}",
        "scenes": sc_list
    })

def parse_vtt_scaled(vtt: str):
    cues = []
    blocks = re.split(r"\r?\n\r?\n+", vtt.strip())
    for b in blocks:
        lines = [ln.strip() for ln in b.splitlines() if ln.strip()]
        if len(lines) >= 2 and "-->" in lines[0]:
            ts, txt = lines[0], " ".join(lines[1:])
        elif len(lines) >= 3 and "-->" in lines[1]:
            ts, txt = lines[1], " ".join(lines[2:])
        else:
            continue
        m = re.match(r"(\d+):(\d+):(\d+\.\d+)\s*-->\s*(\d+):(\d+):(\d+\.\d+)", ts)
        if not m:
            continue
        s = (int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3))) / speed_factor
        e = (int(m.group(4))*3600 + int(m.group(5))*60 + float(m.group(6))) / speed_factor
        cues.append({"start": round(s, 3), "end": round(min(TARGET_DURATION, e), 3), "text": txt})
    return cues

cues = parse_vtt_scaled(vtt_text)

# Save updated canonical 480.00s chapter_timings.json
canonical_timings = {
    "voice": raw_timings["voice"],
    "rate": raw_timings["rate"],
    "playback_speed": speed_factor,
    "tts_mode": "Credential-free online edge-tts for generation; 100% local offline playback",
    "raw_total_duration_seconds": raw_total,
    "total_duration_seconds": TARGET_DURATION,
    "total_duration_mmss": "08:00",
    "chapters": scaled_chapters
}
(VIDEO_DIR / "assets" / "chapter_timings.json").write_text(json.dumps(canonical_timings, indent=2), encoding="utf-8")

# Sync exact measured 08:00 chapter headings into SCRIPT_8MIN_EN.md
script_path = VIDEO_DIR / "SCRIPT_8MIN_EN.md"
script_txt = script_path.read_text(encoding="utf-8")
for ch in scaled_chapters:
    pat = rf"(## Chapter {ch['chapter_index']}: [^\(\r\n]+)\([^\)]*\)"
    script_txt = re.sub(pat, rf"\1({ch['time_range_label']})", script_txt, count=1)
script_path.write_text(script_txt, encoding="utf-8")

# Accurate OpenFilm Live-Action Director's Notes (Track 1 = Graphic Chapters, Track 2 = Narration Audio, Track 3 = Ambient Bed)
DIRECTOR_NOTES = {
    "1": {
        "location": "LOC-1: West Kowloon Promenade & LOC-4: Central Financial District",
        "window": "17:45–18:45 HKT (Blue Hour Dusk)",
        "camera": "50mm slow push-in (24fps, 1/48s); 24mm low-angle tilt on Central glass towers; 60fps->24fps Pedder St crosswalk.",
        "ambient": "Victoria Harbour water lap, distant Star Ferry horn, Central pedestrian crossing ticks.",
        "swap_hint": "In film.html, add a new <section> footage track below Track 1 and remove .bg-photo in pages/ch1_skyline.html to composite live video under the data cards."
    },
    "2": {
        "location": "LOC-3: Choi Hung / Oi Man Estate & LOC-2: Sham Shui Po Tenements",
        "window": "07:30–09:30 Soft Morning (Estates) / 16:30–19:30 Dusk (Sham Shui Po)",
        "camera": "24mm symmetrical wide on public housing balconies; 85mm mailbox detail; handheld 24mm in tong lau stairwell.",
        "ambient": "Estate courtyard ambience, tram bell, air-conditioner hum & stairwell echo.",
        "swap_hint": "Composite LOC-2/LOC-3 <video> clips on a lower <section> track in film.html while keeping pages/ch2_cliff.html transparent over the footage."
    },
    "3": {
        "location": "LOC-2: Sham Shui Po Wet Market & Kowloon Park After-School Streets",
        "window": "16:30–19:00 After-School & Dusk Market",
        "camera": "50mm candid street medium shots (obtain consent for identifiable faces; use silhouette/back-lit framing for youth privacy).",
        "ambient": "Distant school bell, espresso steam, wet market murmur.",
        "swap_hint": "Keep Track 1 ch3_prevalence.html data overlay while placing live B-roll on an added background <section> track in film.html."
    },
    "4": {
        "location": "LOC-4: Central 6:00 PM · LOC-5: Kwun Tong Industrial Studios · LOC-6: East Rail / Lo Wu",
        "window": "17:45–19:00 Weekday (Central) · 11:00–15:00 (Kwun Tong) · Fri 18:30 (Lo Wu)",
        "camera": "24mm locked time-lapse of Central office towers at dusk; 35mm handheld inside Kwun Tong studio; elevated East Rail bridge.",
        "ambient": "Elevator chimes, lo-fi studio room tone, East Rail train whoosh & foldable cart wheels.",
        "swap_hint": "Swap pages/ch4_burnout.html background photo for a dedicated live-action <section> below Track 1 in film.html."
    },
    "5": {
        "location": "Editorial Motion-Graphics Data Stage (Optional Subtle Skyline Bokeh Underlay)",
        "window": "Studio / Archival Graphic Chapter",
        "camera": "Retain crisp high-contrast comparative table; optionally place slow dusk bokeh video at 15% opacity beneath Track 1.",
        "ambient": "Restrained documentary pulse + subtle editorial transition ticks.",
        "swap_hint": "Keep pages/ch5_east_asia.html intact on Track 1 for maximum table legibility."
    },
    "6": {
        "location": "New Territories / Kai Tak LPH Construction Exterior & Return to LOC-1 Victoria Harbour",
        "window": "18:00–19:15 Deep Blue Hour to Night",
        "camera": "Wide modular housing exterior from public walkway; slow 35mm gimbal walk returning to calm West Kowloon waterfront.",
        "ambient": "Distant city wind resolving into calm Victoria Harbour water lap.",
        "swap_hint": "Add closing waterfront <video> beneath pages/ch6_policy.html on a lower <section> track in film.html."
    }
}

SHARED_PAGE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1920px; height: 1080px; overflow: hidden;
  background: #111317; color: #F3EFE6;
  font-family: 'Inter', 'Segoe UI', -apple-system, sans-serif;
}
.stage { position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #111317; }
.bg-photo {
  position: absolute; inset: 0; width: 100%; height: 100%;
  object-fit: cover; opacity: 0.42; transform-origin: center center;
}
.scrim {
  position: absolute; inset: 0;
  background: linear-gradient(105deg, rgba(17,19,23,0.92) 0%, rgba(17,19,23,0.68) 55%, rgba(17,19,23,0.86) 100%);
}
.topbar {
  position: absolute; top: 52px; left: 96px; right: 96px;
  display: flex; justify-content: space-between; align-items: center;
  border-bottom: 1px solid rgba(243,239,230,0.22); padding-bottom: 18px;
  font-family: 'Consolas', monospace; font-size: 20px; letter-spacing: 0.12em; text-transform: uppercase;
  color: #B4B9C2;
}
.topbar .ch-tag { color: #C83E2B; font-weight: 700; }
.content {
  position: absolute; top: 138px; left: 96px; right: 96px; bottom: 130px;
  display: flex; flex-direction: column; justify-content: center;
}
.serif { font-family: 'Georgia', 'Times New Roman', serif; }
.mono { font-family: 'Consolas', monospace; }
.crimson { color: #E05642; }
.teal { color: #36A69B; }
.ochre { color: #E2A94B; }
.h1 { font-family: 'Georgia', serif; font-size: 84px; line-height: 1.08; letter-spacing: -0.02em; margin-bottom: 24px; }
.h2 { font-family: 'Georgia', serif; font-size: 54px; line-height: 1.15; margin-bottom: 20px; }
.lead { font-size: 29px; line-height: 1.46; color: #D4D8DF; max-width: 1220px; }
.kpi-row { display: flex; gap: 32px; margin-top: 40px; }
.kpi-box {
  flex: 1; background: rgba(26,30,36,0.90); border: 1px solid rgba(243,239,230,0.16);
  border-top: 5px solid #C83E2B; padding: 28px 30px;
}
.kpi-box.teal-top { border-top-color: #1E6B64; }
.kpi-box.ochre-top { border-top-color: #C98A2E; }
.kpi-num { font-family: 'Georgia', serif; font-size: 72px; font-weight: 700; line-height: 1.05; }
.kpi-lbl { font-family: 'Consolas', monospace; font-size: 18px; text-transform: uppercase; letter-spacing: 0.08em; color: #B4B9C2; margin-bottom: 10px; }
.kpi-sub { font-size: 20px; color: #C5CBD4; margin-top: 10px; line-height: 1.38; }
.bar-row { display: flex; align-items: center; gap: 22px; margin-bottom: 20px; }
.bar-lbl { width: 510px; text-align: right; font-size: 22px; color: #E8E4DC; }
.bar-track { flex: 1; height: 38px; background: rgba(255,255,255,0.07); position: relative; }
.bar-fill { height: 100%; background: #C83E2B; }
.bar-val { width: 175px; font-family: 'Consolas', monospace; font-size: 24px; font-weight: 700; }
.source-foot {
  position: absolute; bottom: 48px; left: 96px; right: 96px;
  font-family: 'Consolas', monospace; font-size: 17.5px; color: #8F97A3;
  display: flex; justify-content: space-between;
}
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 38px; align-items: center; }
.panel { background: rgba(26,30,36,0.92); border: 1px solid rgba(243,239,230,0.16); padding: 30px 34px; }
.pill-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 24px; margin-top: 26px; }
.term-card { background: rgba(26,30,36,0.92); border-left: 5px solid #36A69B; padding: 22px 26px; }
.matrix-table { width: 100%; border-collapse: collapse; margin-top: 20px; font-size: 21.5px; }
.matrix-table th { text-align: left; padding: 15px 18px; background: #1E242D; font-family: 'Consolas', monospace; font-size: 17.5px; text-transform: uppercase; color: #E2A94B; border-bottom: 2px solid #C83E2B; }
.matrix-table td { padding: 15px 18px; border-bottom: 1px solid rgba(243,239,230,0.14); color: #E5E1D8; vertical-align: top; }
.matrix-table tr.hk-row td { background: rgba(200,62,43,0.18); font-weight: 600; }
"""
(PAGES_DIR / "shared.css").write_text(SHARED_PAGE_CSS, encoding="utf-8")

def write_page(filename: str, ch_idx: int, dur: float, body_html: str, frame_js: str):
    # Supports BOTH OpenFilm direct window.film.frame(t) AND file:// postMessage transport (fixes C2!)
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="stylesheet" href="shared.css">
</head>
<body>
<div class="stage">
{body_html}
</div>
<script type="module">
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const ease = (x) => 1 - Math.pow(1 - clamp(x, 0, 1), 3);
window.film = {{
  duration: {dur:.2f},
  frame(t) {{
    const safeT = Number.isFinite(t) ? clamp(t, 0, {dur:.2f}) : 0;
{frame_js}
  }}
}};
window.film.frame(0);
window.addEventListener('message', (ev) => {{
  const d = ev.data;
  if (d && d.type === 'OPENFILM_FRAME' && typeof d.t === 'number') {{
    window.film.frame(d.t);
  }}
}});
if (window.parent && window.parent !== window) {{
  window.parent.postMessage({{ type: 'OPENFILM_READY', chapter: {ch_idx} }}, '*');
}}
</script>
</body>
</html>
"""
    (PAGES_DIR / filename).write_text(html, encoding="utf-8")

chs = scaled_chapters

# Chapter 1 (FIX C4: Separate exact observed figures — NO 24.6%->59.7% conflation, exact label for 14.1x multiple!)
d1 = round(chs[0]["end"] - chs[0]["start"], 2)
write_page("ch1_skyline.html", 1, d1, """
  <img id="bg" class="bg-photo" src="../assets/hero_skyline_dusk.jpg" alt="">
  <div class="scrim"></div>
  <div class="topbar"><span class="ch-tag">CHAPTER 01 / 06 · THE PARADOX OF THE SKYLINE</span><span>HONG KONG SOCIAL ISSUE INVESTIGATION (2015–2026)</span></div>
  <div class="content">
    <div id="beat1">
      <div class="mono ochre" style="font-size:22px;letter-spacing:0.14em;margin-bottom:18px;">VICTORIA HARBOUR · 18:00 HKT</div>
      <div class="h1">Opting Out in a<br>Hyper-Dense City</div>
      <div class="lead">Behind the world's most expensive skyline sits a quiet generational recalculation: <strong style="color:#F3EFE6;">躺平 (Tangping) — Lying Flat in Hong Kong.</strong></div>
    </div>
    <div id="beat2" class="kpi-row" style="opacity:0;">
      <div class="kpi-box">
        <div class="kpi-lbl">Median Home Price-to-Income Multiple</div>
        <div class="kpi-num crimson">14.1×</div>
        <div class="kpi-sub">Rank <strong>#1 least affordable</strong> of 95 surveyed major markets for 16 consecutive years (down from 23.2× in 2021).</div>
      </div>
      <div class="kpi-box ochre-top">
        <div class="kpi-lbl">Youth Upward Mobility Pessimism</div>
        <div class="kpi-num ochre">59.7%</div>
        <div class="kpi-sub">10-year high (late 2025, ages 15–39, n=528). Separate measure — negative life outlook: <strong>24.6% (2020) → 32.6% (2023) → 41.1% (2025)</strong>.</div>
      </div>
      <div class="kpi-box teal-top">
        <div class="kpi-lbl">Evidence Base Audited</div>
        <div class="kpi-num teal">14 Surveys</div>
        <div class="kpi-sub">Cross-checked against C&amp;SD, HKHA, RVD, LegCo, and 10 peer-reviewed &amp; policy studies.</div>
      </div>
    </div>
  </div>
  <div class="source-foot"><span>Sources: Demographia International Housing Affordability (2026 Ed., Q3 2025); HKFYG Youth Value Indicators 2025 (pub. Oct 2026).</span><span>01 / 06</span></div>
""", f"""
    const p = clamp(safeT / {d1:.2f}, 0, 1);
    document.getElementById('bg').style.transform = `scale(${{(1.02 + p * 0.10).toFixed(4)}})`;
    const b2 = ease((safeT - 16) / 2.2);
    document.getElementById('beat2').style.opacity = b2.toFixed(3);
    document.getElementById('beat2').style.transform = `translateY(${{((1 - b2) * 30).toFixed(1)}}px)`;
""")

# Chapter 2 (FIX M3/M4/M6: exact cohort/midpoint/annual-average labels)
d2 = round(chs[1]["end"] - chs[1]["start"], 2)
write_page("ch2_cliff.html", 2, d2, """
  <img id="bg" class="bg-photo" src="../assets/housing_compression.jpg" alt="">
  <div class="scrim"></div>
  <div class="topbar"><span class="ch-tag">CHAPTER 02 / 06 · THE ARITHMETIC OF THE CLIFF</span><span>REVERSE MERITOCRACY &amp; RENTAL DIVERGENCE</span></div>
  <div class="content">
    <div class="h2">The <span class="crimson">HK$13,230</span> Public Housing Income Cliff</div>
    <div class="lead" style="margin-bottom:32px;">Effective April 2026, a non-elderly single applicant earning above HK$13,230/month (net asset cap HK$295,000) exceeds 1-person PRH limits—below median youth pay and low-income living costs.</div>
    <div id="bars">
      <div class="bar-row"><div class="bar-lbl teal" style="font-weight:700;">1-Person PRH Limit (2026/27)</div><div class="bar-track"><div id="b0" class="bar-fill" style="background:#1E6B64;"></div></div><div class="bar-val teal">HK$13,230</div></div>
      <div class="bar-row"><div class="bar-lbl">Median Wage, Ages 15–24 (2025)</div><div class="bar-track"><div id="b1" class="bar-fill"></div></div><div class="bar-val crimson">HK$15,800</div></div>
      <div class="bar-row"><div class="bar-lbl">Low-Income Youth Living Cost (2023)</div><div class="bar-track"><div id="b2" class="bar-fill"></div></div><div class="bar-val crimson">HK$16,789</div></div>
      <div class="bar-row"><div class="bar-lbl">JIJIS Advertised Grad Midpoint</div><div class="bar-track"><div id="b3" class="bar-fill" style="background:#C98A2E;"></div></div><div class="bar-val ochre">HK$19,750</div></div>
      <div class="bar-row"><div class="bar-lbl">Median Wage, Ages 25–34 (2025)</div><div class="bar-track"><div id="b4" class="bar-fill" style="background:#3A6EA5;"></div></div><div class="bar-val">HK$24,500</div></div>
    </div>
    <div id="sdu-strip" class="kpi-row" style="margin-top:24px;opacity:0;">
      <div class="kpi-box"><div class="kpi-lbl">RVD Rental Index (2025)</div><div class="kpi-num crimson">196.7</div><div class="kpi-sub">Surpassed 2019 annual avg (194.4) while annual sale prices fell 25.8% (391.0→290.1).</div></div>
      <div class="kpi-box ochre-top"><div class="kpi-lbl">Subdivided Units (SDUs)</div><div class="kpi-num ochre">118.4 sq ft</div><div class="kpi-sub">Median 11 m² (~110,000 units; about 220,000 residents; ~HK$5,000 SDU-wide median rent).</div></div>
      <div class="kpi-box teal-top"><div class="kpi-lbl">1-Person SDU Rent Burden</div><div class="kpi-num teal">37.9%</div><div class="kpi-sub">Median rent-to-income ratio for 1-person SDU households (32.0% all SDUs).</div></div>
    </div>
  </div>
  <div class="source-foot"><span>Sources: HKHA (2026/27); C&amp;SD Table 210-06314A; Lingnan/Oxfam (2023, ages 18–29 &lt;HK$20k); RVD (2025); 2021 Census.</span><span>02 / 06</span></div>
""", f"""
    const p = clamp(safeT / {d2:.2f}, 0, 1);
    document.getElementById('bg').style.transform = `scale(${{(1.02 + p * 0.08).toFixed(4)}})`;
    const vals = [13230, 15800, 16789, 19750, 24500];
    vals.forEach((v, i) => {{
      const w = ease((safeT - (3 + i * 2.2)) / 2.0) * (v / 28000) * 100;
      document.getElementById('b' + i).style.width = w.toFixed(2) + '%';
    }});
    document.getElementById('sdu-strip').style.opacity = ease((safeT - {d2 * 0.56:.1f}) / 2.2).toFixed(3);
""")

# Chapter 3 (FIX M1/M2: exact survey questions + BOKSS moderate-to-extremely-severe kept distinct)
d3 = round(chs[2]["end"] - chs[2]["start"], 2)
write_page("ch3_prevalence.html", 3, d3, """
  <img id="bg" class="bg-photo" src="../assets/hero_skyline_dusk.jpg" alt="" style="opacity:0.22;">
  <div class="scrim"></div>
  <div class="topbar"><span class="ch-tag">CHAPTER 03 / 06 · WHO IS ACTUALLY LYING FLAT?</span><span>EXACT SURVEY ITEMS VS. MAJORITY RESILIENCE</span></div>
  <div class="content">
    <div class="h2">A Visible Minority Across Cohorts — Not Mass Surrender</div>
    <div class="grid-2" style="margin-top:18px;">
      <div class="panel" style="border-top:5px solid #C83E2B;">
        <div class="kpi-lbl crimson">Distinct Lying-Flat Survey Measures</div>
        <div class="bar-row" style="margin-top:22px;"><div class="bar-lbl" style="width:300px;font-size:20px;">Consider Pay Cap for PRH (HKPH)</div><div class="bar-track"><div id="p0" class="bar-fill"></div></div><div class="bar-val crimson" style="width:105px;">30.5%</div></div>
        <div class="bar-row"><div class="bar-lbl" style="width:300px;font-size:20px;">Teens Self-ID Lying Flat (YWCA)</div><div class="bar-track"><div id="p1" class="bar-fill"></div></div><div class="bar-val crimson" style="width:105px;">27.0%</div></div>
        <div class="bar-row"><div class="bar-lbl" style="width:300px;font-size:20px;">Would Choose to Lie Flat (SoCO)</div><div class="bar-track"><div id="p2" class="bar-fill"></div></div><div class="bar-val crimson" style="width:105px;">23.0%</div></div>
        <div id="teen-note" style="margin-top:22px;padding-top:16px;border-top:1px solid rgba(255,255,255,0.14);font-size:19.5px;color:#D4D8DF;opacity:0;">
          <strong class="ochre">Adolescent Context:</strong> In YWCA (2025, n=990), 65.2% held neutral/positive views and 41.2% of lying-flat teens sustained it &gt;1 yr. Separately, BOKSS (2025, n=1,802) found 25.9% with moderate-to-extremely-severe depressive symptoms.
        </div>
      </div>
      <div class="panel" style="border-top:5px solid #1E6B64;">
        <div class="kpi-lbl teal">Counter-Evidence: Majority Pushback &amp; Agency</div>
        <div class="bar-row" style="margin-top:22px;"><div class="bar-lbl" style="width:300px;font-size:20px;">Value Lifelong Learning (HKFYG)</div><div class="bar-track"><div id="c0" class="bar-fill" style="background:#1E6B64;"></div></div><div class="bar-val teal" style="width:105px;">83.5%</div></div>
        <div class="bar-row"><div class="bar-lbl" style="width:300px;font-size:20px;">Feel "Useful" (HKFYG 2025)</div><div class="bar-track"><div id="c1" class="bar-fill" style="background:#1E6B64;"></div></div><div class="bar-val teal" style="width:105px;">80.3%</div></div>
        <div class="bar-row"><div class="bar-lbl" style="width:300px;font-size:20px;">Would NOT Lie Flat (SoCO)</div><div class="bar-track"><div id="c2" class="bar-fill" style="background:#3A6EA5;"></div></div><div class="bar-val" style="width:105px;">69.0%</div></div>
        <div class="bar-row"><div class="bar-lbl" style="width:300px;font-size:20px;">Would NOT Cut Pay for PRH</div><div class="bar-track"><div id="c3" class="bar-fill" style="background:#3A6EA5;"></div></div><div class="bar-val" style="width:105px;">59.1%</div></div>
      </div>
    </div>
  </div>
  <div class="source-foot"><span>Sources: HKPH (2024, n=367); YWCA (2025, n=990 school survey); SoCO (2022, n=100); HKFYG (2025/26, n=528); BOKSS (2025, n=1,802).</span><span>03 / 06</span></div>
""", f"""
    [30.5, 27.0, 23.0].forEach((v, i) => {{
      const w = ease((safeT - (3 + i * 2.5)) / 2.0) * v;
      document.getElementById('p' + i).style.width = w.toFixed(2) + '%';
    }});
    [83.5, 80.3, 69.0, 59.1].forEach((v, i) => {{
      const w = ease((safeT - ({d3 * 0.34:.1f} + i * 2.2)) / 2.0) * v;
      document.getElementById('c' + i).style.width = w.toFixed(2) + '%';
    }});
    document.getElementById('teen-note').style.opacity = ease((safeT - {d3 * 0.64:.1f}) / 2.0).toFixed(3);
""")

# Chapter 4 (FIX M2: Separate Jobsdb subgroup vs full sample; date Kisi 2022; separate 13-29 marriage intent from citywide TFR)
d4 = round(chs[3]["end"] - chs[3]["start"], 2)
write_page("ch4_burnout.html", 4, d4, """
  <img id="bg" class="bg-photo" src="../assets/office_burnout_6pm.jpg" alt="">
  <div class="scrim"></div>
  <div class="topbar"><span class="ch-tag">CHAPTER 04 / 06 · BURNOUT &amp; HONG KONG'S DIALECTS</span><span>OVERWORK, QUIET QUITTING &amp; THE "THREE NO'S"</span></div>
  <div class="content">
    <div class="h2">From <em>Lion Rock Endurance (Oi)</em> to Quiet Quitting</div>
    <div class="kpi-row" style="margin-top:18px;">
      <div class="kpi-box"><div class="kpi-lbl">Gen Z &amp; Millennial Burnout</div><div class="kpi-num crimson">48.0%</div><div class="kpi-sub">Jobsdb (2026, full sample n=1,020): 44% overall burnout &amp; 47% citywide workplace happiness (lowest of 8 APAC markets).</div></div>
      <div class="kpi-box ochre-top"><div class="kpi-lbl">Millennials Quiet Quitting</div><div class="kpi-num ochre">45.0%</div><div class="kpi-sub">Randstad (2025, full n=750). Kisi (2022): #2 most overworked of 100 cities; 29.9% exceed 48 hrs/wk.</div></div>
      <div class="kpi-box teal-top"><div class="kpi-lbl">Marriage Intent vs. Fertility</div><div class="kpi-num teal">36.0%</div><div class="kpi-sub">Ages 13–29 inclined to marry (HKFYG 2025, n=1,166). Separate C&amp;SD citywide 2025 TFR: <strong>0.73</strong>; Age 20–24 unemp: <strong>11.2%</strong>.</div></div>
    </div>
    <div id="dialects" class="pill-grid" style="opacity:0;">
      <div class="term-card"><div class="serif" style="font-size:27px;font-weight:700;">Gong Uk Tong Ping <span class="crimson">公屋躺平</span></div><div style="font-size:19.5px;color:#C5CBD4;margin-top:6px;">Capping income or declining raises to stay inside the HK$13,230 1-person PRH ceiling.</div></div>
      <div class="term-card" style="border-left-color:#E2A94B;"><div class="serif" style="font-size:27px;font-weight:700;">Slasher &amp; Three No's <span class="ochre">斜槓 / 三不</span></div><div style="font-size:19.5px;color:#C5CBD4;margin-top:6px;">Combining gig/creative roles in Kwun Tong studios; opting out of flat, marriage, and kids.</div></div>
      <div class="term-card" style="border-left-color:#3A6EA5;"><div class="serif" style="font-size:27px;font-weight:700;">Bak Soeng Siu Fai <span style="color:#6FA8DC;">北上消費</span></div><div style="font-size:19.5px;color:#C5CBD4;margin-top:6px;">Weekend cross-border Shenzhen dining, retail, and leisure as cost-of-living relief.</div></div>
      <div class="term-card" style="border-left-color:#C83E2B;"><div class="serif" style="font-size:27px;font-weight:700;">Runology <span class="crimson">潤學</span></div><div style="font-size:19.5px;color:#C5CBD4;margin-top:6px;">Post-2020 emigration pathways (BN(O), Canada, Australia) as an alternative to staying flat.</div></div>
    </div>
  </div>
  <div class="source-foot"><span>Sources: Jobsdb (2026); Randstad (2025); Kisi (2022); HKFYG International Study (2025); C&amp;SD Table 210-06401 &amp; Vital Statistics (2025).</span><span>04 / 06</span></div>
""", f"""
    const p = clamp(safeT / {d4:.2f}, 0, 1);
    document.getElementById('bg').style.transform = `scale(${{(1.02 + p * 0.09).toFixed(4)}})`;
    const dOp = ease((safeT - {d4 * 0.54:.1f}) / 2.2);
    document.getElementById('dialects').style.opacity = dOp.toFixed(3);
    document.getElementById('dialects').style.transform = `translateY(${{((1 - dOp) * 24).toFixed(1)}}px)`;
""")

# Chapter 5 (FIX M5: Precise demographic wording)
d5 = round(chs[4]["end"] - chs[4]["start"], 2)
write_page("ch5_east_asia.html", 5, d5, """
  <img id="bg" class="bg-photo" src="../assets/crossborder_crossroads.jpg" alt="" style="opacity:0.22;">
  <div class="scrim"></div>
  <div class="topbar"><span class="ch-tag">CHAPTER 05 / 06 · THE EAST ASIAN MIRROR</span><span>WHY HONG KONG'S EQUATION IS STRUCTURALLY UNIQUE</span></div>
  <div class="content">
    <div class="h2">Shared Effort–Reward Imbalance, Distinct Urban Trap</div>
    <table class="matrix-table">
      <thead><tr><th>Society</th><th>Local Term</th><th>Primary Structural Trigger</th><th>Housing / Welfare Nexus</th></tr></thead>
      <tbody>
        <tr id="r0" class="hk-row"><td>Hong Kong</td><td class="crimson">Tangping / Gong Uk Tong Ping</td><td>14.1× housing multiple, no universal hours cap, shrinking local 15–39 cohort</td><td>Unique binary cliff: HK$13,230 PRH cap vs. unattainable private flats</td></tr>
        <tr id="r1"><td>Mainland China</td><td>Tangping / Bailan</td><td>"996" tech overwork, involution (<em>neijuan</em>), graduate labour oversupply</td><td>High Tier-1 mortgages, no white-collar municipal PRH income cliff</td></tr>
        <tr id="r2"><td>Japan</td><td>Satori / Low-Desire</td><td>Post-1990s bubble collapse, three Lost Decades, end of lifetime employment</td><td>Relatively affordable Tokyo/Osaka rents cushioned housing panic</td></tr>
        <tr id="r3"><td>South Korea</td><td>Sampo / N-po</td><td>Chaebol dualism, hyper-credentialism, Seoul Jeonse deposit crisis</td><td>Lump-sum deposits block household formation; lowest global fertility</td></tr>
        <tr id="r4"><td>The West</td><td>Quiet Quitting</td><td>Post-pandemic burnout, real-wage stagnation vs. inflation</td><td>Geographic mobility to cheaper domestic cities offers partial outlet</td></tr>
      </tbody>
    </table>
  </div>
  <div class="source-foot"><span>Sources: Zhang et al. (PolyU, Personality &amp; Social Psychology Review 2025); Zheng et al. (BJSP 2023); Lee (2024); LegCo ISSH17/2026.</span><span>05 / 06</span></div>
""", f"""
    const p = clamp(safeT / {d5:.2f}, 0, 1);
    document.getElementById('bg').style.transform = `scale(${{(1.02 + p * 0.08).toFixed(4)}})`;
    for (let i = 0; i < 5; i++) {{
      document.getElementById('r' + i).style.opacity = ease((safeT - (1.8 + i * 2.8)) / 1.8).toFixed(3);
    }}
""")

# Chapter 6 (FIX M3: Precise general-applicant CWT, 2019/20–2023/24 endpoints, LPH target vs Q3 2026 result, non-elderly single QPS all ages)
d6 = round(chs[5]["end"] - chs[5]["start"], 2)
write_page("ch6_policy.html", 6, d6, """
  <img id="bg" class="bg-photo" src="../assets/hero_skyline_dusk.jpg" alt="">
  <div class="scrim"></div>
  <div class="topbar"><span class="ch-tag">CHAPTER 06 / 06 · POLICY, COUNTER-EVIDENCE &amp; FUTURES</span><span>A QUIET RENEGOTIATION OF THE SOCIAL CONTRACT</span></div>
  <div class="content">
    <div id="pol-block">
      <div class="h2">Official Progress Meets the Non-Elderly Single Bottleneck</div>
      <div class="kpi-row" style="margin-top:24px;">
        <div class="kpi-box teal-top"><div class="kpi-lbl">Under-30 PRH Applications</div><div class="kpi-num teal">-46%</div><div class="kpi-sub">Fell from ~16,000 (2019/20) to 8,600 (2023/24) — cited by Housing Bureau against defeatism.</div></div>
        <div class="kpi-box teal-top"><div class="kpi-lbl">General Composite Wait (Q3 2026)</div><div class="kpi-num teal">4.4 Years</div><div class="kpi-sub">General families &amp; elderly singles (5.3y PRH / 2.8y LPH); LPH programme targets ~30,000 modular units.</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Non-Elderly Single QPS Queue</div><div class="kpi-num crimson">80,600</div><div class="kpi-sub">All eligible ages (Q3 2026), excluded from headline CWT; annual quota cap ~2,200 flats (10% rule).</div></div>
      </div>
    </div>
    <div id="closing-block" style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;opacity:0;">
      <div class="mono ochre" style="font-size:22px;letter-spacing:0.14em;margin-bottom:20px;">CLOSING REFLECTION · 08:00</div>
      <div class="h1" style="max-width:1460px;">"The real question is no longer why some young Hongkongers choose to lie flat — it is what kind of city will make standing up worth the climb again."</div>
      <div class="mono" style="font-size:21px;color:#B4B9C2;margin-top:26px;">SOURCES: C&amp;SD · HKHA · RVD · DEMOGRAPHIA · HKFYG · YWCA · CUHK · HKU · POLYU · LINGNAN · JOBSDB · RANDSTAD</div>
    </div>
  </div>
  <div class="source-foot"><span>HKSAR Housing Bureau (Q3 2026); Basic Housing Units Ordinance (Cap. 658); Youth Development Blueprint (2022–2026).</span><span>06 / 06</span></div>
""", f"""
    const p = clamp(safeT / {d6:.2f}, 0, 1);
    document.getElementById('bg').style.transform = `scale(${{(1.02 + p * 0.10).toFixed(4)}})`;
    const cut = {d6 * 0.56:.1f};
    const outP = 1 - ease((safeT - (cut - 1.5)) / 1.5);
    const inC = ease((safeT - cut) / 2.0);
    document.getElementById('pol-block').style.opacity = outP.toFixed(3);
    document.getElementById('closing-block').style.opacity = inC.toFixed(3);
""")

# Native OpenFilm video/film.html (exact 0.00 -> 480.00 continuous visual track, native speed on audio, sidecar VTTs ready!)
page_files = [
    "pages/ch1_skyline.html",
    "pages/ch2_cliff.html",
    "pages/ch3_prevalence.html",
    "pages/ch4_burnout.html",
    "pages/ch5_east_asia.html",
    "pages/ch6_policy.html",
]
track1_clips = []
track2_audio = []
for idx, ch in enumerate(chs):
    st = ch["start"]
    dur = round(ch["end"] - ch["start"], 2)
    track1_clips.append(f'    <iframe id="ch{idx+1}" src="{page_files[idx]}#t=0,{dur:.2f}" at="{st:.2f}" overrides=\'[{{"fade":[0.5,0.5]}}]\'></iframe>')
    for sc in ch["scenes"]:
        track2_audio.append(f'    <audio id="vo_{sc["id"].replace(".","_")}" src="{sc["audio_file"]}" at="{sc["start"]:.2f}" speed="{speed_factor:.5f}" volume="1"></audio>')

film_html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1920, height=1080">
<title>Opting Out in a Hyper-Dense City (08:00) — OpenFilm Documentary</title>
<style>
  body {{ margin: 0; background: #111317; }}
</style>
</head>
<body>
  <section>
{chr(10).join(track1_clips)}
  </section>
  <section>
{chr(10).join(track2_audio)}
  </section>
  <section>
    <audio id="ambient_bed" src="assets/ambient_bed.wav#t=0,{TARGET_DURATION:.2f}" at="0" volume="0.30" overrides='[{{"fade":[2,4]}}]'></audio>
  </section>
</body>
</html>
"""
(VIDEO_DIR / "film.html").write_text(film_html, encoding="utf-8")

# Bundle exact 08:00 player data
player_data = {
    "timings": canonical_timings,
    "cues": cues,
    "pages": page_files,
    "director_notes": DIRECTOR_NOTES
}
(VIDEO_DIR / "timings_bundle.js").write_text(
    "window.HK_PLAYER_DATA = " + json.dumps(player_data, ensure_ascii=False) + ";\n",
    encoding="utf-8"
)

# Audit-hardened Interactive Documentary Player (fixes C2, C3, M7, M9, M10!)
player_html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Interactive Documentary Player (08:00) — Opting Out in a Hyper-Dense City</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { height: 100%; width: 100%; overflow: hidden; background: #0B0D10; color: #F3EFE6; font-family: 'Inter', 'Segoe UI', sans-serif; }
  body { display: flex; flex-direction: column; }
  .viewport-wrap { flex: 1; min-height: 180px; position: relative; background: #000; overflow: hidden; }
  /* C3 FIX: Absolute centered 1920x1080 stage box never shrinks as a flex item before uniform scaling */
  .stage-box {
    position: absolute; left: 50%; top: 50%;
    width: 1920px; height: 1080px;
    margin-left: -960px; margin-top: -540px;
    transform-origin: center center;
    background: #111317; overflow: hidden;
  }
  #page-frame { width: 1920px; height: 1080px; border: none; pointer-events: none; display: block; }
  .caption-bar {
    position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%);
    max-width: 88%; padding: 7px 14px; border-radius: 4px;
    background: rgba(11,13,16,0.86); border: 1px solid rgba(243,239,230,0.16);
    font-size: clamp(12px, 1.8vw, 16px); line-height: 1.4; text-align: center; color: #F7F4EC;
    pointer-events: none; transition: opacity 0.15s; z-index: 12;
  }
  .caption-bar.hidden { opacity: 0; }
  .director-hud {
    position: absolute; top: 12px; right: 12px; width: min(350px, calc(100% - 24px));
    background: rgba(17,19,23,0.95); border: 1px solid #C98A2E; border-left: 4px solid #C83E2B;
    padding: 12px 14px; font-size: 12px; line-height: 1.46; display: none; z-index: 20;
    max-height: calc(100% - 24px); overflow-y: auto;
  }
  .director-hud.visible { display: block; }
  .director-hud h4 { font-family: 'Consolas', monospace; color: #E2A94B; font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 6px; }
  .director-hud p { margin-bottom: 5px; color: #D5D9E0; }
  .director-hud strong { color: #FFFFFF; }
  .play-overlay {
    position: absolute; inset: 0; width: 100%; height: 100%; border: none;
    background: rgba(11,13,16,0.56); color: #F3EFE6;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px;
    padding: 16px; cursor: pointer; z-index: 15; transition: opacity 0.2s; text-align: center;
  }
  .play-overlay.hidden { opacity: 0; pointer-events: none; visibility: hidden; }
  .play-circle {
    width: 72px; height: 72px; border-radius: 50%; background: #C83E2B;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 10px 30px rgba(0,0,0,0.5);
  }
  .play-circle svg { width: 30px; height: 30px; fill: #FFF; margin-left: 4px; }
  .controls {
    background: #14171D; border-top: 1px solid #282E38;
    padding: 8px 12px 10px; display: flex; flex-direction: column; gap: 8px;
  }
  .chapters-row { display: flex; gap: 6px; overflow-x: auto; padding-bottom: 2px; }
  .ch-pill {
    border: 1px solid #2C3340; background: #1B2028; color: #B4B9C2;
    padding: 4px 9px; font-family: 'Consolas', monospace; font-size: 11px;
    cursor: pointer; white-space: nowrap; flex-shrink: 0;
  }
  .ch-pill.active { background: #C83E2B; color: #FFF; border-color: #C83E2B; }
  /* C3 FIX: Responsive wrapping controls so nothing overflows at 320px/375px */
  .scrub-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
  .ctrl-group { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .ctrl-btn {
    border: 1px solid #323A47; background: #1C212A; color: #F3EFE6;
    padding: 5px 10px; font-family: 'Consolas', monospace; font-size: 11px;
    cursor: pointer; white-space: nowrap;
  }
  .ctrl-btn.on { border-color: #E2A94B; color: #E2A94B; }
  .ctrl-btn:focus-visible, .ch-pill:focus-visible, .play-overlay:focus-visible, #scrubber:focus-visible {
    outline: 2px solid #E2A94B; outline-offset: 2px;
  }
  #scrubber { flex: 1 1 120px; min-width: 90px; accent-color: #C83E2B; cursor: pointer; }
  .time-readout { font-family: 'Consolas', monospace; font-size: 11.5px; color: #B4B9C2; white-space: nowrap; }
</style>
</head>
<body>
  <div class="viewport-wrap" id="vwrap">
    <div class="stage-box" id="stage-box">
      <iframe id="page-frame" src="pages/ch1_skyline.html" title="Documentary animated visual stage"></iframe>
    </div>
    <div class="caption-bar" id="caption-bar" aria-live="polite">Press Play to begin the 08:00 English documentary narration &amp; OpenFilm visual essay.</div>
    <aside class="director-hud" id="director-hud" aria-label="Live-Action Director Shooting Notes">
      <h4>Live-Action Director's Shooting Notes</h4>
      <div id="hud-body"></div>
    </aside>
    <button type="button" class="play-overlay" id="play-overlay" aria-label="Play 8-minute documentary">
      <span class="play-circle" aria-hidden="true"><svg viewBox="0 0 24 24"><polygon points="6,4 20,12 6,20"/></svg></span>
      <span style="font-family:Georgia,serif;font-size:clamp(15px,2.4vw,21px);">Play Documentary (08:00) · English Voiceover + OpenFilm Motion Graphics</span>
      <span style="font-family:Consolas,monospace;font-size:11.5px;color:#B4B9C2;">Synced to master_data.json · 100% Offline Playback · Toggle Director's Shooting Notes Anytime</span>
    </button>
  </div>

  <div class="controls" role="region" aria-label="Documentary Playback Controls">
    <div class="chapters-row" id="chapters-row" role="tablist" aria-label="Documentary Chapters"></div>
    <div class="scrub-row">
      <button type="button" class="ctrl-btn" id="btn-play" aria-label="Play or pause documentary">▶ Play</button>
      <input type="range" id="scrubber" aria-label="Documentary timeline position in seconds" min="0" max="480" step="0.1" value="0">
      <span class="time-readout" id="time-readout">00:00 / 08:00</span>
      <div class="ctrl-group">
        <button type="button" class="ctrl-btn on" id="btn-cc" aria-pressed="true">CC On</button>
        <button type="button" class="ctrl-btn" id="btn-notes" aria-pressed="false">Shooting Notes</button>
        <button type="button" class="ctrl-btn on" id="btn-bed" aria-pressed="true">Ambient</button>
      </div>
    </div>
  </div>

  <audio id="vo-audio" preload="auto"></audio>
  <audio id="bed-audio" src="assets/ambient_bed.wav" loop preload="auto"></audio>

  <script src="timings_bundle.js"></script>
  <script>
  (function() {
    const PD = window.HK_PLAYER_DATA;
    const total = PD.timings.total_duration_seconds;
    const playbackSpeed = PD.timings.playback_speed || 1.0;
    const chapters = PD.timings.chapters;
    const allScenes = chapters.flatMap(c => c.scenes);
    const cues = PD.cues;

    const vwrap = document.getElementById('vwrap');
    const stageBox = document.getElementById('stage-box');
    const iframe = document.getElementById('page-frame');
    const capBar = document.getElementById('caption-bar');
    const hud = document.getElementById('director-hud');
    const hudBody = document.getElementById('hud-body');
    const overlay = document.getElementById('play-overlay');
    const btnPlay = document.getElementById('btn-play');
    const scrubber = document.getElementById('scrubber');
    const timeOut = document.getElementById('time-readout');
    const btnCC = document.getElementById('btn-cc');
    const btnNotes = document.getElementById('btn-notes');
    const btnBed = document.getElementById('btn-bed');
    const chRow = document.getElementById('chapters-row');
    const vo = document.getElementById('vo-audio');
    const bed = document.getElementById('bed-audio');
    bed.volume = 0.24;

    scrubber.max = total.toFixed(1);

    let playing = false;
    let currentTime = 0;
    let clockEpochPerf = 0;
    let clockEpochTime = 0;
    let rafId = null;
    let activeChapterIdx = 0;
    let readyChapterNum = 0;
    let pendingFrameT = 0;
    let lastHudChapter = -1;
    let activeSceneId = null;
    let ccOn = true;
    let bedOn = true;
    let hasStarted = false;

    function fmt(s) {
      const clamped = Math.max(0, Math.min(total, s));
      const m = Math.floor(clamped / 60), r = Math.floor(clamped % 60);
      return String(m).padStart(2,'0') + ':' + String(r).padStart(2,'0');
    }

    function fitStage() {
      const w = Math.max(1, vwrap.clientWidth), h = Math.max(1, vwrap.clientHeight);
      const scale = Math.min(w / 1920, h / 1080);
      stageBox.style.transform = `scale(${scale.toFixed(5)})`;
    }
    window.addEventListener('resize', fitStage);
    if (window.ResizeObserver) new ResizeObserver(fitStage).observe(vwrap);
    fitStage();

    // C2 FIX: postMessage handshake works cleanly under file:// AND http:// with zero SecurityError!
    function sendFrameToChild(localT) {
      pendingFrameT = localT;
      if (readyChapterNum === activeChapterIdx + 1 && iframe.contentWindow) {
        iframe.contentWindow.postMessage({ type: 'OPENFILM_FRAME', t: localT }, '*');
      }
    }

    window.addEventListener('message', (ev) => {
      if (ev.source !== iframe.contentWindow) return;
      const d = ev.data;
      if (d && d.type === 'OPENFILM_READY' && d.chapter === activeChapterIdx + 1) {
        readyChapterNum = d.chapter;
        sendFrameToChild(pendingFrameT);
      }
    });

    chapters.forEach((c, idx) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.role = 'tab';
      b.className = 'ch-pill' + (idx === 0 ? ' active' : '');
      b.setAttribute('aria-selected', idx === 0 ? 'true' : 'false');
      b.textContent = `Ch ${c.chapter_index} (${c.time_range_label}): ${c.title.replace(/^Chapter \\d+:\\s*/, '')}`;
      b.addEventListener('click', () => seekTo(c.start));
      chRow.appendChild(b);
    });

    function syncBedPosition(t) {
      if (!bedOn) return;
      try {
        const bedDur = Number.isFinite(bed.duration) && bed.duration > 1 ? bed.duration : total;
        bed.currentTime = t % bedDur;
      } catch (e) {}
    }

    function updateHudIfNeeded(chNum) {
      if (chNum === lastHudChapter) return;
      lastHudChapter = chNum;
      const dn = PD.director_notes[String(chNum)];
      if (dn) {
        hudBody.innerHTML = `<p><strong>Location:</strong> ${dn.location}</p><p><strong>Light Window:</strong> ${dn.window}</p><p><strong>Camera / Lens:</strong> ${dn.camera}</p><p><strong>Ambient Sound:</strong> ${dn.ambient}</p><p style="color:#E2A94B;"><strong>OpenFilm Workflow:</strong> ${dn.swap_hint}</p>`;
      }
    }

    function renderAt(t, forceAudioSync) {
      currentTime = Math.max(0, Math.min(total, t));
      scrubber.value = currentTime.toFixed(1);
      timeOut.textContent = `${fmt(currentTime)} / ${fmt(total)}`;

      let chIdx = chapters.findIndex(c => currentTime >= c.start && currentTime < c.end);
      if (chIdx === -1) chIdx = currentTime < chapters[0].start ? 0 : chapters.length - 1;
      const ch = chapters[chIdx];

      if (chIdx !== activeChapterIdx) {
        activeChapterIdx = chIdx;
        readyChapterNum = 0;
        iframe.src = PD.pages[chIdx];
      }
      chRow.querySelectorAll('.ch-pill').forEach((p, i) => {
        p.classList.toggle('active', i === chIdx);
        p.setAttribute('aria-selected', i === chIdx ? 'true' : 'false');
      });

      const localT = Math.max(0, currentTime - ch.start);
      sendFrameToChild(localT);
      updateHudIfNeeded(ch.chapter_index);

      // M7 FIX: Clear captions outside active cue even when paused
      const cue = cues.find(c => currentTime >= c.start && currentTime <= c.end);
      if (!ccOn) {
        capBar.classList.add('hidden');
      } else if (cue) {
        capBar.textContent = cue.text;
        capBar.classList.remove('hidden');
      } else if (!hasStarted && currentTime === 0) {
        capBar.textContent = 'Press Play to begin the 08:00 English documentary narration & OpenFilm visual essay.';
        capBar.classList.remove('hidden');
      } else {
        capBar.textContent = '';
        capBar.classList.add('hidden');
      }

      if (playing) {
        const sc = allScenes.find(s => currentTime >= s.start && currentTime < s.end - 0.08);
        if (sc) {
          const expectedMediaOffset = Math.max(0, (currentTime - sc.start) * playbackSpeed);
          if (activeSceneId !== sc.id || forceAudioSync) {
            activeSceneId = sc.id;
            if (!vo.getAttribute('src') || !vo.getAttribute('src').endsWith(sc.audio_file)) {
              vo.src = sc.audio_file;
            }
            vo.playbackRate = playbackSpeed;
            try { vo.currentTime = expectedMediaOffset; } catch (e) {}
            vo.play().catch((err) => {
              capBar.textContent = 'Audio playback blocked by browser policy — click Play again.';
              capBar.classList.remove('hidden');
            });
          } else if (Math.abs(vo.currentTime - expectedMediaOffset) > 0.45 && !vo.paused) {
            try { vo.currentTime = expectedMediaOffset; } catch (e) {}
          }
        } else if (activeSceneId !== null) {
          activeSceneId = null;
          vo.pause();
        }
      }
    }

    function tick(now) {
      if (!playing) return;
      const elapsed = (now - clockEpochPerf) / 1000;
      const nextT = clockEpochTime + elapsed;
      if (nextT >= total) {
        pause();
        renderAt(total, false);
        return;
      }
      renderAt(nextT, false);
      rafId = requestAnimationFrame(tick);
    }

    function play() {
      if (rafId !== null) { cancelAnimationFrame(rafId); rafId = null; }
      if (currentTime >= total - 0.15) {
        currentTime = 0; // M7 FIX: Clean replay from EOF!
      }
      hasStarted = true;
      playing = true;
      overlay.classList.add('hidden');
      btnPlay.textContent = '❚❚ Pause';
      clockEpochPerf = performance.now();
      clockEpochTime = currentTime;
      activeSceneId = null;
      syncBedPosition(currentTime);
      if (bedOn) bed.play().catch(() => {});
      renderAt(currentTime, true);
      rafId = requestAnimationFrame(tick);
    }

    function pause() {
      playing = false;
      if (rafId !== null) { cancelAnimationFrame(rafId); rafId = null; }
      btnPlay.textContent = '▶ Play';
      vo.pause();
      bed.pause();
      activeSceneId = null;
    }

    function seekTo(t) {
      currentTime = Math.max(0, Math.min(total, t));
      clockEpochPerf = performance.now();
      clockEpochTime = currentTime;
      activeSceneId = null;
      vo.pause();
      syncBedPosition(currentTime);
      renderAt(currentTime, true);
      if (playing && bedOn) bed.play().catch(() => {});
    }

    overlay.addEventListener('click', play);
    btnPlay.addEventListener('click', () => playing ? pause() : play());
    scrubber.addEventListener('input', () => seekTo(Number(scrubber.value)));
    btnCC.addEventListener('click', () => {
      ccOn = !ccOn;
      btnCC.classList.toggle('on', ccOn);
      btnCC.setAttribute('aria-pressed', String(ccOn));
      btnCC.textContent = ccOn ? 'CC On' : 'CC Off';
      renderAt(currentTime, false);
    });
    btnNotes.addEventListener('click', () => {
      const v = !hud.classList.contains('visible');
      hud.classList.toggle('visible', v);
      btnNotes.classList.toggle('on', v);
      btnNotes.setAttribute('aria-pressed', String(v));
    });
    btnBed.addEventListener('click', () => {
      bedOn = !bedOn;
      btnBed.classList.toggle('on', bedOn);
      btnBed.setAttribute('aria-pressed', String(bedOn));
      if (!bedOn) {
        bed.pause();
      } else {
        syncBedPosition(currentTime);
        if (playing) bed.play().catch(() => {});
      }
    });

    renderAt(0, false);
  })();
  </script>
</body>
</html>
"""
(VIDEO_DIR / "player.html").write_text(player_html, encoding="utf-8")

print(f"AUDIT_HARDENED_OPENFILM_OK duration={TARGET_DURATION:.2f}s (08:00) speed={speed_factor:.5f} chapters={len(chs)} cues={len(cues)}")
for c in chs:
    print(f"  Ch {c['chapter_index']}: {c['time_range_label']} ({c['start']:.2f}s -> {c['end']:.2f}s)")
