"""Procedural music + SFX + VO mix for Episode 01 -> audio/mix.wav (48 kHz stereo).
All sounds are synthesized here (no samples), so the episode has no licensing issues."""
import os, json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from timeline import START, TOTAL, FPS, VO, sec

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(ROOT, "audio"); os.makedirs(AUD, exist_ok=True)
SR = 48000
DUR = TOTAL / FPS
N = int(DUR * SR) + SR
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.2, sustain=None):
    e = np.ones(n)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if sustain is None:
        e *= np.exp(-np.arange(n) / (r * SR))
    else:
        nr = max(1, int(r * SR)); e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, "low", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def place(buf, x, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    x = x[: len(buf) - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * gain * l * 1.414
    buf[i:i + len(x), 1] += x * gain * r * 1.414


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------------ instruments
def epiano(f, d, vel=0.5):
    t = t_(d)
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) +
         0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 9))
    return x * env(len(t), 0.004, 0.9) * vel


def pluck(f, d=0.5, vel=0.5):
    t = t_(d)
    x = np.sign(np.sin(2 * np.pi * f * t)) * 0.4 + np.sin(2 * np.pi * f * t)
    return lp(x * env(len(t), 0.002, 0.12), 2400) * vel


def pad(f, d, vel=0.3, bright=1500):
    t = t_(d)
    x = sum(np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6)) / k for k in (1, 2, 3, 4)) + \
        sum(np.sin(2 * np.pi * f * 1.004 * k * t) / k for k in (1, 2, 3))
    return lp(x, bright) * env(len(t), 0.6, 0.8, sustain=True) * vel


def bass(f, d, vel=0.6):
    t = t_(d)
    return lp(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t), 500) * env(len(t), 0.005, 0.35) * vel


def kick():
    t = t_(0.35)
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 0.9


def snare():
    t = t_(0.25)
    return (bp(rng.standard_normal(len(t)), 1200, 6000) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 18) * 0.6


def hat(open_=False):
    t = t_(0.18 if open_ else 0.05)
    return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * (14 if open_ else 60)) * 0.25


CH = {"I": [60, 64, 67, 71], "vi": [57, 60, 64, 67], "ii": [62, 65, 69, 72], "V": [55, 59, 62, 65],
      "IV": [53, 57, 60, 64], "iii": [52, 55, 59, 62], "bVI": [56, 60, 63, 67], "bVII": [58, 62, 65, 69]}


def groove(dur, bpm=100, prog=("I", "vi", "ii", "V"), drums=True, lead=True, padv=0.0, vel=1.0):
    out = np.zeros((int(dur * SR) + SR, 2))
    beat = 60 / bpm
    bar = 4 * beat
    nb = int(np.ceil(dur / bar))
    mel = [72, 74, 76, 79, 76, 74, 72, 69]
    for b in range(nb):
        c = CH[prog[b % len(prog)]]
        t0 = b * bar
        for k, m in enumerate(c):
            place(out, epiano(midi(m), bar * 0.95, 0.12 * vel), t0 + k * 0.012, pan=(k - 1.5) * 0.25)
        if padv:
            for m in c:
                place(out, pad(midi(m), bar, padv * vel), t0)
        place(out, bass(midi(c[0] - 24), beat * 1.6, 0.5 * vel), t0)
        place(out, bass(midi(c[0] - 24), beat * 0.9, 0.4 * vel), t0 + 2.5 * beat)
        if drums:
            for q in range(4):
                if q in (0, 2):
                    place(out, kick(), t0 + q * beat, 0.6 * vel)
                else:
                    place(out, snare(), t0 + q * beat, 0.35 * vel)
                place(out, hat(), t0 + q * beat + beat / 2, 0.5 * vel, pan=0.3)
                place(out, hat(), t0 + q * beat, 0.3 * vel, pan=0.3)
        if lead:
            for q in range(8):
                if (b + q) % 3 == 0:
                    continue
                m = mel[(q + b * 3) % len(mel)] + (12 if q % 4 == 3 else 0)
                place(out, pluck(midi(m), 0.4, 0.1 * vel), t0 + q * beat / 2, pan=0.4 * np.sin(q))
    return out[: int(dur * SR)]


def ambient_pad(dur, prog, vel=0.35, bright=1800):
    out = np.zeros((int(dur * SR) + SR, 2))
    bar = dur / len(prog)
    for i, ch in enumerate(prog):
        for k, m in enumerate(CH[ch]):
            place(out, pad(midi(m), bar + 0.6, vel, bright), i * bar, pan=(k - 1.5) * 0.3)
            place(out, epiano(midi(m + 12), 1.2, 0.05), i * bar + k * 0.18, pan=(k - 1.5) * 0.4)
        place(out, bass(midi(CH[ch][0] - 24), bar, 0.35), i * bar)
    return out[: int(dur * SR)]


# ------------------------------------------------------------------ sfx
def whoosh(d=0.6, up=True):
    t = t_(d)
    n = rng.standard_normal(len(t))
    fc = np.linspace(400, 4000, len(t)) if up else np.linspace(4000, 300, len(t))
    out = np.zeros(len(t))
    for i in range(0, len(t), 1024):        # block-wise sweep
        seg = n[i:i + 1024]
        out[i:i + len(seg)] = bp(seg, max(100, fc[i] * 0.6), min(20000, fc[i] * 1.4))
    return out * np.sin(np.pi * t / d) ** 2 * 0.8


def click():
    t = t_(0.03)
    return hp(rng.standard_normal(len(t)), 2000) * np.exp(-t * 300) * 0.6


def key_click():
    t = t_(0.04)
    return (bp(rng.standard_normal(len(t)), 1500, 5000) * np.exp(-t * 180)) * 0.35


def chime(notes=(84, 88, 91), d=0.9, step=0.07):
    out = np.zeros(int((d + step * len(notes)) * SR))
    for i, m in enumerate(notes):
        t = t_(d)
        x = (np.sin(2 * np.pi * midi(m) * t) + 0.4 * np.sin(2 * np.pi * midi(m) * 2.76 * t)) * np.exp(-t * 4)
        out[int(i * step * SR): int(i * step * SR) + len(x)] += x * 0.4
    return out


def kaching():
    a = chime((88, 93, 96, 100), 1.0, 0.05)
    t = t_(0.12)
    ka = bp(rng.standard_normal(len(t)), 2000, 8000) * np.exp(-t * 40) * 0.6
    a[: len(ka)] += ka
    return a


def pop():
    t = t_(0.12)
    f = 300 + 900 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * 0.6


def boing(d=0.6):
    t = t_(d)
    f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4) + 200 * np.exp(-t * 6)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 0.5


def fail_tone():
    out = np.zeros(int(1.0 * SR))
    for i, m in enumerate((67, 63)):
        t = t_(0.45)
        x = lp(np.sign(np.sin(2 * np.pi * midi(m) * t)), 1500) * env(len(t), 0.01, 0.25) * 0.3
        out[int(i * 0.22 * SR): int(i * 0.22 * SR) + len(x)] += x
    return out


def page_flip():
    t = t_(0.12)
    return bp(rng.standard_normal(len(t)), 800, 6000) * np.sin(np.pi * t / 0.12) ** 2 * 0.35


def footstep():
    t = t_(0.09)
    return lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 50) * 0.5


def tape_stop(d=0.7):
    t = t_(d)
    f = 220 * (1 - t / d) ** 2 + 20
    x = lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1200)
    return x * (1 - t / d) * 0.35


def scratch(d=0.55):
    t = t_(d)
    sp = np.abs(np.sin(2 * np.pi * 3.2 * t)) * 1.6 + 0.2
    ph = np.cumsum(sp) / SR
    x = bp(rng.standard_normal(len(t)), 600, 4000) * 0.4 + np.sin(2 * np.pi * 330 * ph * 3) * 0.5
    return x * np.exp(-t * 2.5) * 0.7


def crickets(d=2.0):
    t = t_(d)
    x = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 25 * t) > 0.6) * ((t % 0.7) < 0.28)
    return lp(x, 6000) * 0.08


def bloop():
    t = t_(0.2)
    f = 900 - 600 * t / 0.2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.45


def glitch_down(d=0.6):
    t = t_(d)
    f = 1200 * np.exp(-t * 6) + 60
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * ((t * 40 % 1) > 0.3)
    return lp(x, 3000) * np.exp(-t * 2) * 0.25


def slurp():
    t = t_(0.35)
    f = 300 + 900 * t / 0.35
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
    return (bp(rng.standard_normal(len(t)), 500, 2500) * 0.5 + tone) * np.sin(np.pi * t / 0.35) * ((t * 30 % 1) < 0.7) * 0.5


def buzz(d=0.6):
    t = t_(d)
    return lp(np.sign(np.sin(2 * np.pi * 160 * t)), 400) * ((t * 6 % 1) < 0.6) * 0.2


def clink():
    t = t_(0.25)
    return (np.sin(2 * np.pi * 3200 * t) + 0.5 * np.sin(2 * np.pi * 5100 * t)) * np.exp(-t * 25) * 0.15


def party_horn(d=0.5):
    t = t_(d)
    f = 520 + 60 * np.sin(2 * np.pi * 7 * t)
    return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 2500) * env(len(t), 0.02, 0.15, sustain=True) * 0.25


def fall_whistle(d=0.7):
    t = t_(d)
    f = 2400 * np.exp(-t * 1.6)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.18 * np.linspace(0.3, 1, len(t))


def boom(d=1.6):
    t = t_(d)
    f = 35 + 60 * np.exp(-t * 8)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5)
    x += lp(rng.standard_normal(len(t)), 600) * np.exp(-t * 4) * 0.6
    return x * 0.9


def crash(d=0.8):
    t = t_(d)
    return (bp(rng.standard_normal(len(t)), 300, 5000) * np.exp(-t * 7) + 0.3 * np.sin(2 * np.pi * 120 * t) * np.exp(-t * 12)) * 0.5


def wind(d):
    t = t_(d)
    x = lp(rng.standard_normal(len(t)), 500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * t))
    return x * 0.25


def traffic(d):
    t = t_(d)
    x = lp(rng.standard_normal(len(t)), 300) * 0.4
    for k in range(int(d / 3)):
        c = rng.uniform(0, d - 2)
        g = np.exp(-((t - c) ** 2) / 0.5)
        x += bp(rng.standard_normal(len(t)), 150, 900) * g * 0.6
    for k in range(int(d / 2)):                     # birds
        c = rng.uniform(0, d - 0.3); tt = t_(0.15)
        bird = np.sin(2 * np.pi * (3500 + 1500 * np.sin(2 * np.pi * 12 * tt)) * tt) * np.exp(-tt * 20) * 0.08
        i = int(c * SR); x[i:i + len(bird)] += bird
    return x * 0.5


def sad_trombone():
    out = np.zeros(int(2.2 * SR))
    notes = [(62, 0.0, 0.32), (61, 0.36, 0.32), (60, 0.72, 0.32), (59, 1.08, 1.0)]
    for m, st, d in notes:
        t = t_(d)
        vib = 1 + (0.012 * np.sin(2 * np.pi * 6 * t) if d > 0.5 else 0)
        f = midi(m) * vib
        ph = np.cumsum(f) / SR
        x = sum(np.sin(2 * np.pi * k * ph) / k ** 0.8 for k in range(1, 9))
        x = lp(x, 1800) * env(len(t), 0.04, 0.12, sustain=True)
        out[int(st * SR): int(st * SR) + len(x)] += x * 0.22
    return out


# ------------------------------------------------------------------ assemble
def build():
    music = np.zeros((N, 2)); sfx = np.zeros((N, 2)); vo = np.zeros((N, 2))
    S = lambda sc, f: sec(sc, f)
    # music sections
    place(music, ambient_pad(S("s1", 151) + 0.1, ("I", "IV", "vi"), 0.28, 2600)[:, 0], 0, 1.0)      # dreamy intro
    g1 = groove(S("s4", 248) - S("s1", 151), 100)
    place(music, g1[:, 0], S("s1", 151), 1.0, -0.1); place(music, g1[:, 1], S("s1", 151), 1.0, 0.1)
    g2 = groove(S("s5", 1) - S("s4", 300), 100, vel=0.7, lead=False)
    place(music, g2[:, 0], S("s4", 300), 1.0)
    epic = groove(S("s5", 251) - S("s5", 1), 112, prog=("I", "V", "vi", "IV"), padv=0.08, vel=1.1)
    place(music, epic[:, 0], S("s5", 1), 1.0, -0.1); place(music, epic[:, 1], S("s5", 1), 1.0, 0.1)
    sad = ambient_pad(S("s6", 1) - S("s5", 251), ("vi", "IV"), 0.22, 700)
    place(music, sad[:, 0], S("s5", 251), 1.0)
    g3 = groove(S("s6", 258) - S("s6", 1), 104, vel=0.9)
    place(music, g3[:, 0], S("s6", 1), 1.0, -0.1); place(music, g3[:, 1], S("s6", 1), 1.0, 0.1)
    fin = ambient_pad(S("s7", 420) - S("s6", 290), ("IV", "V", "iii", "vi", "IV", "V", "I"), 0.1, 2200)
    place(music, fin[:, 0], S("s6", 290), 1.0, -0.15); place(music, fin[:, 1], S("s6", 290), 1.0, 0.15)
    # fades at hard stops
    for t0 in (S("s4", 248), S("s6", 258), S("s7", 420)):
        i = int(t0 * SR); music[i:i + int(0.04 * SR)] *= np.linspace(1, 0, int(0.04 * SR))[:, None]; music[i + int(0.04 * SR):i + int(0.6 * SR)] *= 0
    # ---- sfx
    place(sfx, wind(S("s1", 81)), 0, 0.22)
    place(sfx, whoosh(0.7), S("s1", 81) - 0.45, 0.55)
    place(sfx, chime((84, 88, 91, 96), 1.2, 0.06), S("s1", 90), 0.35)
    place(sfx, whoosh(0.5, up=False), S("s1", 151) - 0.3, 0.5)
    place(sfx, fail_tone(), S("s1", 152), 0.4)
    for f in range(155, 240, 5):
        place(sfx, key_click(), S("s1", f) + rng.uniform(0, 0.03), 0.5, 0.2)
    for f in range(1, 100, 4):
        place(sfx, key_click(), S("s2", f) + rng.uniform(0, 0.03), 0.6, 0.2)
    place(sfx, click(), S("s2", 106), 0.9)
    place(sfx, kaching(), S("s2", 120), 0.5)
    for f in range(150, 200, 6):
        place(sfx, chime((96 + (f // 6) % 5,), 0.15, 0.0), S("s2", f), 0.18)
    place(sfx, kaching(), S("s2", 200), 0.45)
    place(sfx, whoosh(0.4), S("s2", 214), 0.4)
    place(sfx, boing(), S("s2", 219), 0.5)
    place(sfx, party_horn(), S("s2", 229), 0.6)
    place(sfx, footstep(), S("s2", 237), 1.0)
    for i in range(6):
        place(sfx, page_flip(), S("s3", 6 + i * 8), 0.8, rng.uniform(-0.4, 0.4))
    place(sfx, whoosh(0.5), S("s3", 70), 0.5)
    for f in (100, 128, 156, 184):
        place(sfx, pop(), S("s3", f), 0.6, rng.uniform(-0.5, 0.5))
    for f in (130, 150, 170):
        place(sfx, chime((96,), 0.3, 0), S("s3", f), 0.15)
    place(sfx, fail_tone(), S("s3", 258), 0.45)
    place(sfx, traffic(S("s5", 1) - S("s4", 1)), S("s4", 1), 0.6)
    for f in range(1, 198, 13):
        place(sfx, footstep(), S("s4", f), 0.35, -0.2)
        place(sfx, footstep(), S("s4", f + 6), 0.3, 0.2)
    place(sfx, tape_stop(), S("s4", 248), 0.7)
    place(sfx, crickets(1.6), S("s4", 252), 1.0)
    place(sfx, bloop(), S("s4", 282), 0.5)
    place(sfx, whoosh(2.4), S("s5", 1), 0.35)
    place(sfx, whoosh(1.6), S("s5", 90), 0.3)
    place(sfx, chime((88, 91, 95, 100), 1.0, 0.05), S("s5", 165), 0.35)
    place(sfx, whoosh(0.5), S("s5", 158), 0.45)
    place(sfx, glitch_down(), S("s5", 250), 0.7)
    for f in range(265, 390, 34):
        place(sfx, slurp(), S("s5", f), 0.45)
    place(sfx, buzz(), S("s6", 14), 0.6); place(sfx, buzz(), S("s6", 36), 0.5)
    for f in (70, 79, 88, 97, 106):
        place(sfx, clink(), S("s6", f), 0.7, rng.uniform(-0.5, 0.5))
    place(sfx, whoosh(0.4), S("s6", 118), 0.35)
    place(sfx, party_horn(0.6), S("s6", 192), 0.55)
    place(sfx, fall_whistle(0.75), S("s6", 236), 0.8)
    place(sfx, boom(), S("s6", 258), 0.9)
    place(sfx, crash(), S("s6", 268), 0.7)
    place(sfx, boing(0.5), S("s6", 276), 0.35)
    place(sfx, wind(S("s7", 420) - S("s7", 1)), S("s7", 1), 0.12)
    for f in range(1, 160, 13):
        place(sfx, footstep(), S("s7", f), 0.3, -0.1); place(sfx, footstep(), S("s7", f + 6), 0.28, 0.1)
    place(sfx, click(), S("s7", 176), 0.5)
    place(sfx, scratch(), S("s7", 420), 0.9)
    place(sfx, sad_trombone(), S("s7", 420) + 0.45, 0.9)
    # ---- vo
    meta = json.load(open(os.path.join(AUD, "vo", "vo_lengths.json")))
    vo_spans = []
    for key, (sc, f) in VO.items():
        a, sr = sf.read(os.path.join(AUD, "vo", key + ".wav"))
        a = resample_poly(a, SR, sr)
        t0 = S(sc, f)
        place(vo, a, t0, 1.0)
        vo_spans.append((t0, t0 + len(a) / SR))
    # duck music under VO
    duck = np.ones(N)
    for a, b in vo_spans:
        i0, i1 = int((a - 0.15) * SR), int((b + 0.2) * SR)
        duck[max(0, i0):i1] = 0.45
    k = int(0.12 * SR)
    duck = np.convolve(duck, np.ones(k) / k, mode="same")
    mix = music * 0.26 * duck[:, None] + sfx * 0.55 + vo * 0.95
    np.save("/tmp/stems.npy", np.stack([(music * 0.26 * duck[:, None]).mean(1), sfx.mean(1) * 0.55, vo.mean(1) * 0.95]))
    mix = mix[: int(DUR * SR)]
    rms = np.sqrt(np.mean(mix ** 2)) or 1
    mix = mix * (10 ** (-17 / 20) / rms)
    mix = np.tanh(mix * 1.1) / 1.1 * 0.97
    sf.write(os.path.join(AUD, "mix.wav"), mix, SR)
    json.dump(vo_spans, open(os.path.join(AUD, "vo_spans.json"), "w"))
    print("mix", round(len(mix) / SR, 2), "s")


if __name__ == "__main__":
    build()
