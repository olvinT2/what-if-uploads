"""EP21 music + SFX + VO mix -> audio/mix.wav (48 kHz stereo). Instruments/SFX live in lib/sound.py."""
import os, sys, json
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
from sound import *          # noqa: F401,F403  (SR, place, groove, ambient_pad, sfx...)
from timeline import START, TOTAL, VO, BUBBLES

AUD = os.path.join(ROOT, "audio")
DUR = TOTAL
N = int(DUR * SR) + SR
S = lambda sc, t: START[sc] + t
VOICE_PITCH = {"dog": 470, "mom": 720, "teacher": 640, "boy": 560, "agent": 360}


def put_stereo(buf, x, t0, gain=1.0):
    place(buf, x[:, 0], t0, gain, -0.12); place(buf, x[:, 1], t0, gain, 0.12)


def hard_stop(music, t0, gap=0.0):
    i = int(t0 * SR); k = int(0.04 * SR)
    music[i:i + k] *= np.linspace(1, 0, k)[:, None]
    music[i + k:i + k + int(gap * SR)] = 0


def build():
    music = np.zeros((N, 2)); sfx = np.zeros((N, 2)); vo = np.zeros((N, 2))
    # ---- music
    place(music, ambient_pad(3.3, ("I", "IV"), 0.22, 2600)[:, 0], 0, 1.0)
    g1 = groove(S("s3", 3.9) - S("s1", 3.25), 110, prog=("I", "vi", "IV", "V"), vel=0.95)
    put_stereo(music, g1, S("s1", 3.25))
    hard_stop(music, S("s3", 3.9), 0.1)
    g2 = groove(S("s4", 0) - S("s3", 5.9), 110, prog=("vi", "IV", "I", "V"), vel=0.8, lead=False)
    put_stereo(music, g2, S("s3", 5.9))
    g3 = groove(S("s5", 0) - S("s4", 0), 118, prog=("I", "V", "vi", "IV"), padv=0.08, vel=1.1)
    put_stereo(music, g3, S("s4", 0))
    g4 = groove(6.0, 92, prog=("ii", "V", "I", "vi"), vel=0.75, lead=False, drums=True)
    put_stereo(music, g4, S("s5", 0))
    hard_stop(music, S("s5", 6.0))
    sad = ambient_pad(S("s6", 7.0) - S("s5", 6.3), ("vi", "IV", "vi", "IV", "ii", "V"), 0.2, 800)
    put_stereo(music, sad, S("s5", 6.3))
    hard_stop(music, S("s6", 7.0), 5)
    # ---- sfx
    for sc in ("s2", "s3", "s4", "s5", "s6"):
        place(sfx, whoosh(0.45), S(sc, 0) - 0.3, 0.45)
    for (sc, who, text, t0, t1, *_r) in BUBBLES:
        d = min(t1 - t0, 0.25 + 0.055 * len(text))
        place(sfx, talk_blips(d, VOICE_PITCH[who], 13, seed=len(text)), S(sc, t0) + 0.05, 0.32, 0.1)
        place(sfx, pop(), S(sc, t0), 0.35)
    place(sfx, chime((84, 88, 91, 96), 1.2, 0.08), S("s1", 0.1), 0.25)
    place(sfx, boing(), S("s1", 3.25), 0.55); place(sfx, crash(0.4), S("s1", 3.25), 0.25)
    place(sfx, pop(), S("s2", 2.4), 0.6)
    for k in range(4):
        place(sfx, clink(), S("s2", 0.6 + k * 0.45), 0.4, rng.uniform(-0.5, 0.5))
    place(sfx, stamp(), S("s2", 5.1), 0.8); place(sfx, boom(0.8), S("s2", 5.1), 0.35)
    place(sfx, scratch(), S("s3", 3.9), 0.7)
    place(sfx, crickets(1.8), S("s3", 4.0), 0.8)
    place(sfx, bark(), S("s3", 4.1), 0.7); place(sfx, bark(470), S("s3", 4.35), 0.6)
    place(sfx, stamp(), S("s3", 6.0), 0.7); place(sfx, fail_tone(), S("s3", 6.15), 0.4)
    place(sfx, pop(), S("s4", 0.4), 0.6)
    for k, tt in enumerate((1.2, 1.9, 2.6, 3.3, 4.0)):
        place(sfx, chime((91 + k, 96 + k), 0.4, 0.05), S("s4", tt), 0.3, 0.3)
    place(sfx, party_horn(0.6), S("s4", 2.9), 0.5)
    place(sfx, coin_rush(2.2, 18), S("s4", 3.2), 0.45)
    place(sfx, kaching(), S("s4", 5.5), 0.45)
    place(sfx, page_flip(), S("s5", 3.8), 0.8); place(sfx, whoosh(0.35), S("s5", 3.75), 0.35)
    place(sfx, pen_scribble(1.1), S("s5", 4.6), 0.6)
    place(sfx, stamp(), S("s5", 5.8), 0.6)
    place(sfx, glitch_down(), S("s5", 6.0), 0.7); place(sfx, fail_tone(), S("s5", 6.1), 0.45)
    place(sfx, whoosh(0.4, up=False), S("s5", 6.5), 0.4)
    for k in range(6):
        place(sfx, crickets(2.0), S("s6", k * 1.9), 0.45)
    place(sfx, wind(S("s6", 11) - S("s6", 0)), S("s6", 0), 0.08)
    place(sfx, scratch(), S("s6", 7.0), 0.9)
    place(sfx, sad_trombone(), S("s6", 7.45), 0.9)
    # ---- vo
    spans = []
    for key, (sc, t0) in VO.items():
        a, sr = sf.read(os.path.join(AUD, "vo", key + ".wav"))
        a = resample_poly(a, SR, sr)
        place(vo, a, S(sc, t0), 1.0)
        spans.append((S(sc, t0), S(sc, t0) + len(a) / SR))
    duck = np.ones(N)
    for a, b in spans:
        duck[max(0, int((a - 0.15) * SR)):int((b + 0.2) * SR)] = 0.45
    k = int(0.12 * SR)
    duck = np.convolve(duck, np.ones(k) / k, mode="same")
    mix = music * 0.26 * duck[:, None] + sfx * 0.55 + vo * 0.95
    mix = mix[: int(DUR * SR)]
    rms = np.sqrt(np.mean(mix ** 2)) or 1
    mix = mix * (10 ** (-17 / 20) / rms)
    mix = np.tanh(mix * 1.1) / 1.1 * 0.97
    sf.write(os.path.join(AUD, "mix.wav"), mix, SR)
    json.dump(spans, open(os.path.join(AUD, "vo_spans.json"), "w"))
    print("mix", round(len(mix) / SR, 2), "s", "peak", round(float(np.abs(mix).max()), 3))


if __name__ == "__main__":
    build()
