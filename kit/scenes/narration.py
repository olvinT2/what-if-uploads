"""Synthesize narration lines with Kokoro (local TTS) -> audio/vo/*.wav + vo_lengths.json"""
import os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "audio", "vo"); os.makedirs(OUT, exist_ok=True)
VOICE, SPEED = "am_fenrir", 1.15   # house voice

LINES = {
    "s1": "What if you spent an entire year pretending to be a millionaire memecoin trader?",
    "s2a": "You make eight dollars on your first trade.",
    "s2b": "Suddenly, you're convinced you're the next Warren Buffett.",
    "s3a": "One month in, you haven't made any money.",
    "s3b": "But you've developed a very impressive talent for pretending you have.",
    "s4a": "By month three, you're calling yourself smart money.",
    "s4b": "Despite being unable to afford lunch.",
    "s5a": "Six months later, your portfolio is down ninety-seven percent.",
    "s5b": "But your confidence has somehow quadrupled.",
    "s6a": "Nine months in, you're no longer trading memecoins.",
    "s6b": "The memecoins are trading you.",
    "s7a": "After an entire year of pretending to be rich, you finally have something to show for it.",
    "s7b": "You're not a millionaire.",
    "s7c": "You're just a full-time LARPer.",
}

# House pronunciation fixes: "meme"/"memecoin" must be said "meem".
FIX_WORDS = {"memecoins": "mˈimkɔɪnz", "memecoin": "mˈimkɔɪn", "memes": "mˈimz", "meme": "mˈim",
             "LARPer": "lˈɑɹpɚ", "LARPed": "lˈɑɹpt", "LARP": "lˈɑɹp"}
import re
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


# What the voice actually reads (subtitles keep LINES). "!" and "..." make the read punchier.
SPOKEN = {
    "s1": "What if you spent an entire year... pretending to be a millionaire memecoin trader?",
    "s2a": "You make eight dollars on your first trade!",
    "s2b": "Suddenly, you're convinced you're the next Warren Buffett!",
    "s3b": "But you've developed a very impressive talent for pretending you have!",
    "s4a": "By month three, you're calling yourself... smart money.",
    "s5a": "Six months later, your portfolio is down ninety-seven percent!",
    "s5b": "But your confidence has somehow quadrupled!",
    "s6b": "The memecoins are trading you!",
    "s7c": "You're just a full-time LARPer!",
}

if __name__ == "__main__":
    k = Kokoro(os.path.join(ROOT, "tts", "model.onnx"), os.path.join(ROOT, "tts", "voices.npz"))
    lens = {}
    for key, txt in LINES.items():
        a, sr = k.create(to_phonemes(k, SPOKEN.get(key, txt)), voice=VOICE, speed=SPEED, is_phonemes=True)
        # trim leading/trailing silence
        idx = np.where(np.abs(a) > 0.01)[0]
        a = a[max(0, idx[0] - 600): idx[-1] + 2400]
        sf.write(os.path.join(OUT, key + ".wav"), a, sr)
        lens[key] = round(len(a) / sr, 3)
        print(key, lens[key])
    json.dump({"sr": sr, "lengths": lens, "lines": LINES}, open(os.path.join(OUT, "vo_lengths.json"), "w"), indent=1)
