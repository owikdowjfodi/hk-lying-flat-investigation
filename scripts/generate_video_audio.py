"""Generate English documentary narration (MP3 + global VTT/SRT + per-scene OpenFilm VTT sidecars
+ measured chapter timings JSON) using credential-free online edge-tts (en-GB-RyanNeural),
and synthesize a 100% free local ambient underscore WAV.
Bundled playback requires ZERO internet and ZERO paid services.
"""
import asyncio
import json
import math
import pathlib
import re
import wave
import numpy as np
import edge_tts

ROOT = pathlib.Path(r"C:\Users\user\OneDrive\桌面\anti\hk-lying-flat-project")
SCRIPT_PATH = ROOT / "video" / "SCRIPT_8MIN_EN.md"
ASSETS_DIR = ROOT / "video" / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "en-GB-RyanNeural"
RATE = "+15%"  # Calibrated to deliver an exact ~08:00 documentary runtime (~480s)

def parse_script_chapters(md_text: str):
    chapters = []
    cur = None
    for raw in md_text.splitlines():
        line = raw.strip()
        if line.startswith("## Chapter "):
            if cur:
                chapters.append(cur)
            title = re.sub(r"\s*\(\d{2}:\d{2}\s*[–-]\s*\d{2}:\d{2}\)\s*$", "", line.replace("## ", "").strip())
            cur = {"title": title, "scenes": []}
        elif line.startswith("**[SCENE ") and cur is not None:
            m = re.match(r"\*\*\[SCENE ([^|]+)\|\s*([^|]+)\|\s*Visual:\s*([^\]]+)\]\*\*", line)
            if m:
                cur["scenes"].append({
                    "id": m.group(1).strip(),
                    "target_time": m.group(2).strip(),
                    "visual": m.group(3).strip(),
                    "text": ""
                })
        elif line and not line.startswith("#") and not line.startswith("-") and not line.startswith("---") and cur and cur["scenes"]:
            clean = re.sub(r"\*([^*]+)\*", r"\1", line)
            if cur["scenes"][-1]["text"]:
                cur["scenes"][-1]["text"] += " " + clean
            else:
                cur["scenes"][-1]["text"] = clean
    if cur:
        chapters.append(cur)
    return chapters

def fmt_ts_vtt(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"

def fmt_ts_srt(sec: float) -> str:
    return fmt_ts_vtt(sec).replace(".", ",")

async def synth_scene(text: str, out_mp3: pathlib.Path):
    comm = edge_tts.Communicate(text, VOICE, rate=RATE)
    sub_events = []
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] in ("SentenceBoundary", "WordBoundary"):
                sub_events.append({
                    "type": chunk["type"],
                    "offset": chunk["offset"] / 1e7,
                    "duration": chunk["duration"] / 1e7,
                    "text": chunk["text"]
                })
    if sub_events:
        media_dur = max(e["offset"] + e["duration"] for e in sub_events)
    else:
        media_dur = max(4.0, len(text.split()) / 2.6)
    return round(media_dur, 3), sub_events

def synthesize_ambient_bed(total_seconds: float, out_wav: pathlib.Path):
    sr = 22050
    n_samples = int(sr * (total_seconds + 1.5))
    t = np.linspace(0, total_seconds + 1.5, n_samples, dtype=np.float32)
    chords = [
        [146.83, 220.00, 261.63, 329.63],
        [116.54, 174.61, 220.00, 293.66],
        [130.81, 196.00, 220.00, 261.63],
        [110.00, 164.81, 196.00, 261.63],
    ]
    seg_len = 48.0
    sig = np.zeros(n_samples, dtype=np.float32)
    for idx in range(int(math.ceil((total_seconds + 1.5) / seg_len))):
        start_s = idx * seg_len
        end_s = min(total_seconds + 1.5, (idx + 1) * seg_len)
        i0, i1 = int(start_s * sr), int(end_s * sr)
        if i1 <= i0:
            continue
        tt = t[i0:i1] - start_s
        dur = end_s - start_s
        env = np.ones_like(tt)
        fade_n = int(min(4.0, dur / 3.0) * sr)
        if 0 < fade_n < len(env):
            env[:fade_n] = np.sin(np.linspace(0, np.pi / 2, fade_n)) ** 2
            env[-fade_n:] = np.cos(np.linspace(0, np.pi / 2, fade_n)) ** 2
        freqs = chords[idx % len(chords)]
        pad = np.zeros_like(tt)
        for j, f in enumerate(freqs):
            lfo = 0.85 + 0.15 * np.sin(2 * np.pi * (0.07 + 0.02 * j) * tt)
            pad += (0.32 if j == 0 else 0.18) * lfo * np.sin(2 * np.pi * f * tt)
        pulse = 0.04 * np.exp(-((tt % 4.0) * 2.5)) * np.sin(2 * np.pi * (freqs[0] * 0.5) * tt)
        sig[i0:i1] += (pad + pulse) * env
    in_n = min(n_samples // 4, int(2.5 * sr))
    out_n = min(n_samples // 4, int(4.5 * sr))
    sig[:in_n] *= np.linspace(0, 1, in_n)
    sig[-out_n:] *= np.linspace(1, 0, out_n)
    peak = float(np.max(np.abs(sig))) or 1.0
    sig = (sig / peak) * 0.09
    pcm = np.clip(sig * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

async def main():
    md = SCRIPT_PATH.read_text(encoding="utf-8")
    chapters = parse_script_chapters(md)
    scene_dir = ASSETS_DIR / "scenes_audio"
    scene_dir.mkdir(exist_ok=True)

    timeline = []
    vtt_lines = ["WEBVTT", ""]
    srt_lines = []
    srt_idx = 1
    cursor = 2.0  # Opening 2s visual breath (covered by Chapter 1 starting at t=0.00!)

    for ci, ch in enumerate(chapters, 1):
        ch_visual_start = 0.0 if ci == 1 else round(cursor, 2)
        ch_scenes = []
        for si, sc in enumerate(ch["scenes"], 1):
            base_name = f"scene_{ci}_{si}"
            out_mp3 = scene_dir / f"{base_name}.mp3"
            out_sidecar_vtt = scene_dir / f"{base_name}.vtt"
            media_dur, events = await synth_scene(sc["text"], out_mp3)

            sidecar_lines = ["WEBVTT", ""]
            words = [e for e in events if e["type"] == "WordBoundary"]
            if words:
                chunk_size = 11
                for k in range(0, len(words), chunk_size):
                    grp = words[k:k + chunk_size]
                    local_s = grp[0]["offset"]
                    local_e = min(media_dur, grp[-1]["offset"] + grp[-1]["duration"] + 0.08)
                    cue_text = " ".join(w["text"] for w in grp)
                    # OpenFilm sidecar VTT (clip-relative)
                    sidecar_lines.append(f"{fmt_ts_vtt(local_s)} --> {fmt_ts_vtt(local_e)}")
                    sidecar_lines.append(cue_text)
                    sidecar_lines.append("")
                    # Global timeline VTT/SRT
                    vtt_lines.append(f"{fmt_ts_vtt(cursor + local_s)} --> {fmt_ts_vtt(cursor + local_e)}")
                    vtt_lines.append(cue_text)
                    vtt_lines.append("")
                    srt_lines.append(f"{srt_idx}\n{fmt_ts_srt(cursor + local_s)} --> {fmt_ts_srt(cursor + local_e)}\n{cue_text}\n")
                    srt_idx += 1
            else:
                sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", sc["text"]) if s.strip()]
                per_s = media_dur / max(1, len(sentences))
                for k, sent in enumerate(sentences):
                    local_s = k * per_s
                    local_e = min(media_dur, (k + 1) * per_s)
                    sidecar_lines.append(f"{fmt_ts_vtt(local_s)} --> {fmt_ts_vtt(local_e)}")
                    sidecar_lines.append(sent)
                    sidecar_lines.append("")
                    vtt_lines.append(f"{fmt_ts_vtt(cursor + local_s)} --> {fmt_ts_vtt(cursor + local_e)}")
                    vtt_lines.append(sent)
                    vtt_lines.append("")
                    srt_lines.append(f"{srt_idx}\n{fmt_ts_srt(cursor + local_s)} --> {fmt_ts_srt(cursor + local_e)}\n{sent}\n")
                    srt_idx += 1

            out_sidecar_vtt.write_text("\n".join(sidecar_lines), encoding="utf-8")

            pause_after = 0.85
            sc_rec = {
                "id": sc["id"],
                "chapter_index": ci,
                "chapter_title": ch["title"],
                "audio_file": f"assets/scenes_audio/{base_name}.mp3",
                "vtt_sidecar": f"assets/scenes_audio/{base_name}.vtt",
                "start": round(cursor, 2),
                "media_duration": round(media_dur, 2),
                "slot_duration": round(media_dur + pause_after, 2),
                "end": round(cursor + media_dur, 2),
                "visual": sc["visual"],
                "text": sc["text"]
            }
            ch_scenes.append(sc_rec)
            cursor += media_dur + pause_after

        cursor += 0.9  # Chapter transition beat
        ch_visual_end = round(cursor + 4.0, 2) if ci == len(chapters) else round(cursor, 2)
        timeline.append({
            "chapter_index": ci,
            "title": ch["title"],
            "start": ch_visual_start,
            "end": ch_visual_end,
            "scenes": ch_scenes
        })

    total_duration = timeline[-1]["end"]
    (ASSETS_DIR / "narration_en.vtt").write_text("\n".join(vtt_lines), encoding="utf-8")
    (ASSETS_DIR / "narration_en.srt").write_text("\n".join(srt_lines), encoding="utf-8")
    timings = {
        "voice": VOICE,
        "rate": RATE,
        "tts_mode": "Credential-free online edge-tts for generation; 100% local offline playback",
        "total_duration_seconds": total_duration,
        "total_duration_mmss": f"{int(total_duration // 60):02d}:{int(total_duration % 60):02d}",
        "chapters": timeline
    }
    (ASSETS_DIR / "chapter_timings.json").write_text(json.dumps(timings, indent=2), encoding="utf-8")
    synthesize_ambient_bed(total_duration, ASSETS_DIR / "ambient_bed.wav")
    print(f"AUDIO_REBUILD_OK total={total_duration}s ({timings['total_duration_mmss']}) scenes={sum(len(c['scenes']) for c in timeline)} cues={srt_idx-1}")

if __name__ == "__main__":
    asyncio.run(main())
