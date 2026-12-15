"""House narration for both styles: Kokoro TTS, voice am_fenrir, speed 1.15, punchy read.

Always synthesize through to_phonemes() so "meme"/"memecoin" are said "meem".
Add new problem words to FIX_WORDS.
"""
import os, re, json
import numpy as np
import soundfile as sf

VOICE, SPEED = "am_fenrir", 1.15

FIX_WORDS = {"memecoins": "mˈimkɔɪnz", "memecoin": "mˈimkɔɪn", "memes": "mˈimz", "meme": "mˈim",
             "LARPer": "lˈɑɹpɚ", "LARPed": "lˈɑɹpt", "LARP": "lˈɑɹp"}
_FIX_RE = re.compile(r"\b(" + "|".join(sorted(FIX_WORDS, key=len, reverse=True)) + r")\b", re.I)


def to_phonemes(k, text):
    """Phonemize text with espeak via Kokoro's tokenizer, splicing in FIX_WORDS."""
    out, pos = [], 0
    for m in _FIX_RE.finditer(text):
        if text[pos:m.start()].strip():
            out.append(k.tokenizer.phonemize(text[pos:m.start()], "en-us"))
        key = next(w for w in FIX_WORDS if w.lower() == m.group(1).lower())
        out.append(FIX_WORDS[key])
        pos = m.end()
    if text[pos:].strip():
        out.append(k.tokenizer.phonemize(text[pos:], "en-us"))
    return " ".join(p.strip() for p in out)


def synth_all(lines, spoken, out_dir, tts_dir):
    """lines: key -> subtitle text; spoken: key -> what the voice reads (falls back to lines).
    Writes out_dir/<key>.wav and out_dir/vo_lengths.json; returns {key: seconds}."""
    from kokoro_onnx import Kokoro
    os.makedirs(out_dir, exist_ok=True)
    k = Kokoro(os.path.join(tts_dir, "model.onnx"), os.path.join(tts_dir, "voices.npz"))
    lens = {}
    sr = 24000
    for key, txt in lines.items():
        a, sr = k.create(to_phonemes(k, spoken.get(key, txt)), voice=VOICE, speed=SPEED, is_phonemes=True)
        idx = np.where(np.abs(a) > 0.01)[0]
        a = a[max(0, idx[0] - 600): idx[-1] + 2400]
        sf.write(os.path.join(out_dir, key + ".wav"), a, sr)
        lens[key] = round(len(a) / sr, 3)
        print(key, lens[key])
    json.dump({"sr": sr, "lengths": lens, "lines": lines}, open(os.path.join(out_dir, "vo_lengths.json"), "w"), indent=1)
    return lens
