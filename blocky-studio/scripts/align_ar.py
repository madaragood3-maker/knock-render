"""Word timestamps for an ARABIC narration, aligned to the written script. Runs locally (faster-whisper).
usage: python scripts/align_ar.py <narration.wav> <script.txt> <words.json>      (set WHISPER_MODEL=medium for dialect-heavy audio; default small)
Same output and same word indexing as scripts/align.py: one entry per script word, where a script word is any whitespace-separated token that contains a letter.
That is exactly how projects/shadowless/make_story.py counts words, so the cue indices line up."""
import sys, json, re, os, subprocess, difflib
import numpy as np, imageio_ffmpeg
from faster_whisper import WhisperModel

wav, script_path, out = sys.argv[1:4]
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
text = open(script_path, encoding="utf-8").read()
segs, _ = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8").transcribe(
    audio, word_timestamps=True, vad_filter=False, language="ar", initial_prompt=" ".join(text.split()[:30]))
heard = [w for s in segs for w in s.words]
def norm(s):   # letters only; no diacritics; alef/yeh/heh variants folded so dialect spellings still match
    s = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", s)
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return re.sub(r"[^\w]", "", s.lower())
script = [w for w in text.split() if re.search(r"\w", w)]
a, b = [norm(w) for w in script], [norm(w.word) for w in heard]
times = [None] * len(script)
for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if tag == "equal" or (tag == "replace" and i1 - i0 == j1 - j0):
        for k in range(i1 - i0): times[i0 + k] = (heard[j0 + k].start, heard[j0 + k].end)
    elif tag == "replace":   # different counts (a word split or merged): pair up the similar ones, interpolate the rest
        for i in range(i0, i1):
            best = max(range(j0, j1), key=lambda j: difflib.SequenceMatcher(None, a[i], b[j]).ratio())
            if difflib.SequenceMatcher(None, a[i], b[best]).ratio() > 0.7 and not any(times[k] == (heard[best].start, heard[best].end) for k in range(i0, i)):
                times[i] = (heard[best].start, heard[best].end)
missing = [i for i, t in enumerate(times) if t is None]
for i in missing:
    p = next((k for k in range(i - 1, -1, -1) if times[k]), None); n = next((k for k in range(i + 1, len(times)) if times[k] and k not in missing), None)
    t0 = times[p][1] if p is not None else 0.0; t1 = times[n][0] if n is not None else len(audio) / 16000
    run = [k for k in missing if (p is None or k > p) and (n is None or k < n)]
    j = run.index(i); step = (t1 - t0) / len(run)
    times[i] = (t0 + j * step, t0 + (j + 1) * step)
for i in range(1, len(times)):   # word starts must never go backwards
    if times[i][0] < times[i - 1][0]: times[i] = (times[i - 1][0] + 0.02, max(times[i][1], times[i - 1][0] + 0.06))
win = 320; n = len(audio) // win
rms = np.sqrt((audio[:n * win].reshape(n, win) ** 2).mean(axis=1) + 1e-12)
loud = np.nonzero(20 * np.log10(rms) > -40)[0]
speech_end = float((loud[-1] + 1) * win / 16000) if len(loud) else len(audio) / 16000
json.dump({"speech_end": round(speech_end, 3), "words": [{"w": w, "t": round(t[0], 3), "end": round(t[1], 3)} for w, t in zip(script, times)]}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(script)} script words, {len(heard)} heard, {len(missing)} interpolated{': ' + ', '.join(script[i] for i in missing) if missing else ''}; speech ends at {speech_end:.2f} s")
