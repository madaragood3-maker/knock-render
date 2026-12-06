"""PLACEHOLDER timing (no recording yet): spreads the script words over an assumed duration by letter count, with pauses at punctuation.
Only for checking that story.json builds. Replace it with the real thing once the narration exists:
   python scripts/align_ar.py projects/shadowless/audio/narration.wav projects/shadowless/script.txt projects/shadowless/words.json
   (or, if the speech model cannot be downloaded: python projects/shadowless/make_words.py)"""
import re, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 46.0
lines = [l for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().split("\n") if l.strip()]
words = [(w, li) for li, l in enumerate(lines) for w in l.split() if re.search(r"\w", w)]
wt = [len(re.sub(r"[^\w]", "", w)) + 0.6 for w, _ in words]
pause = [0.0] * len(words)
for i, (w, li) in enumerate(words[:-1]):
    pause[i] = (0.55 if words[i + 1][1] != li else 0.25 if re.search(r"[.,،؟?!:…»]$", w) or w.endswith("...") else 0.0)
tot = sum(wt) + sum(pause); k = (DUR - 0.3 - sum(pause)) / sum(wt); t = 0.0; out = []
for (w, _), x, p in zip(words, wt, pause):
    out.append({"w": w, "t": round(t, 3), "end": round(t + x * k * 0.92, 3)}); t += x * k + p
json.dump({"speech_end": round(t, 3), "words": out}, open(os.path.join(HERE, "words.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "words, speech ends", round(t, 2), "s (placeholder)")
