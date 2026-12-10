"""Prepare everything caps.py needs, from the source video.
Usage: WORK=<dir> python3 -I prep.py <video>
Writes: audio16.wav, speech.json, words.json, phrases.json, db.npy, then run align.py for aligned.json:
  python3 -I tools/align.py $WORK/phrases.json $WORK/audio16.wav $WORK/aligned.json"""
import json, os, subprocess, sys, numpy as np
from faster_whisper import WhisperModel
from faster_whisper.vad import get_speech_timestamps, VadOptions
W = os.environ.get("WORK", "work"); os.makedirs(W, exist_ok=True); J = lambda f: os.path.join(W, f)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", J("audio16.wav")], check=True)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", J("audio16.wav"), "-f", "s16le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
json.dump([[s["start"] / 16000, s["end"] / 16000] for s in get_speech_timestamps(a, VadOptions())], open(J("speech.json"), "w"))
fr = 160; e = np.sqrt(np.mean(a[:len(a) // fr * fr].reshape(-1, fr) ** 2, 1)); np.save(J("db.npy"), 20 * np.log10(e + 1e-6))
m = WhisperModel("ivrit-ai/whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8")
segs, _ = m.transcribe(a, language="he", word_timestamps=True, vad_filter=True, beam_size=5)
out = [{"t": s.text, "w": [[w.word, round(w.start, 2), round(w.end, 2)] for w in s.words]} for s in segs]
json.dump(out, open(J("words.json"), "w"), ensure_ascii=False)
ph = []
for s in out:
    cur = []
    for w, st, en in s["w"]:
        w = w.strip()
        if w.startswith("-") and cur: cur[-1][0] += w; cur[-1][2] = en; continue
        end = w.endswith((".", ",", "?"))
        cur.append([w.rstrip(".,"), st, en])
        if end: ph.append(cur); cur = []
    if cur: ph.append(cur)
for p in ph:
    for k, t in enumerate(p): t.append(k == len(p) - 1)
json.dump(ph, open(J("phrases.json"), "w"), ensure_ascii=False)
for s in out: print(round(s["w"][0][1], 1) if s["w"] else "", s["t"])
