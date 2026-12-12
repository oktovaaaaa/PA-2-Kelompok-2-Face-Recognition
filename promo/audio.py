"""Synthesize the soundtrack (music bed + SFX) synced to index.html's timeline -> out/soundtrack.wav"""
import os, wave
import numpy as np

SR = 44100
T2, T3, T4, T5, T6, END = 3.8, 10.2, 16.8, 22.6, 27.2, 32.5
ATT = [4.4, 6.3, 8.2]
STEP = [10.8, 11.85, 12.9, 13.95]
OK = 15.0
N = int(SR * (END + 0.3))
L = np.zeros(N); Rr = np.zeros(N)
rng = np.random.default_rng(7)


def put(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * (1 - max(pan, 0))
    Rr[i:i + len(sig)] += sig * (1 + min(pan, 0))


def env(n, a=0.005, r=0.1):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
    return e


def lp(x, cut):
    a = np.exp(-2 * np.pi * cut / SR); y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s; y[i] = s
    return y


def note(f): return 440 * 2 ** ((f - 69) / 12)


def kick():
    n = int(.45 * SR); t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.9


def hat():
    n = int(.06 * SR); x = rng.standard_normal(n); x = x - lp(x, 6000)
    return x * env(n, .001, .02) * .25


def clap():
    n = int(.2 * SR); x = rng.standard_normal(n); x = lp(x - lp(x, 900), 5000)
    e = env(n, .001, .06)
    return x * e * .5


def tick():
    n = int(.03 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2400 * t) * env(n, .0005, .006) * .35


def pad(midis, dur, gain=.12, cut=1600):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in midis:
        for d in (-0.08, 0.0, 0.08):
            f = note(m + d)
            x += 2 * ((t * f) % 1) - 1  # saw
    x = lp(x / (len(midis) * 3), cut)
    e = np.minimum(1, t / .4) * np.minimum(1, (dur - t) / .5)
    return x * e * gain


def bass(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = note(m)
    x = np.sin(2 * np.pi * f * t) + .35 * np.sign(np.sin(2 * np.pi * f * t))
    return lp(x, 500) * env(n, .004, dur * .7) * .35


def whoosh(dur=.7, up=True):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    cut = np.linspace(400, 6000, n) if up else np.linspace(6000, 400, n)
    y = np.zeros(n); s = 0.0
    for i in range(n):
        a = np.exp(-2 * np.pi * cut[i] / SR); s = (1 - a) * x[i] + a * s; y[i] = s
    e = np.sin(np.pi * t / dur) ** 2
    return y * e * .55


def chime(freqs, step=.07, dur=.6, gain=.22):
    out = np.zeros(int((dur + step * len(freqs)) * SR))
    for k, f in enumerate(freqs):
        n = int(dur * SR); t = np.arange(n) / SR
        s = (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * env(n, .002, .18)
        i = int(k * step * SR); out[i:i + n] += s
    return out * gain


def buzz(dur=.42):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * 140 * t)) + np.sign(np.sin(2 * np.pi * 147 * t))
    x = lp(x, 1800)
    gate = (np.floor(t / .14) % 2 == 0).astype(float) * .8 + .2
    return x * gate * env(n, .003, .3) * .16


def sweep(dur=.75):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 600 + 900 * (t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) * .07


def boom():
    n = int(1.6 * SR); t = np.arange(n) / SR
    f = 30 + 80 * np.exp(-t * 6)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    nz = lp(rng.standard_normal(n), 1200) * np.exp(-t * 5) * .6
    return (s + nz) * .9


def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 200 * 2 ** (t / dur * 3)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / dur) ** 2 * .08
    nz = rng.standard_normal(n); nz = (nz - lp(nz, 2000)) * (t / dur) ** 3 * .12
    return s + nz


def pop():
    n = int(.12 * SR); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 20) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .04) * .35


# ---------- music ----------
# S1-S2 tense: A minor pads + clock ticks
for k in np.arange(0, T3, .5):
    put(tick(), k, .9 if k < T2 else .6, pan=.3 * (1 if int(k * 2) % 2 else -1))
put(pad([57, 60, 64], T2 + .4, .10, 900), 0)
put(pad([53, 57, 60], 3.3, .10, 1100), T2)
put(pad([52, 56, 59], 3.3, .10, 1100), T2 + 3.2)
for b in np.arange(T2, T3, .5):
    put(kick(), b, .55)
    put(bass(45 if b < T2 + 3.2 else 40, .45), b, .8)
# S3+ uplifting: C - G - Am - F, 120bpm
prog = [([60, 64, 67], 36), ([59, 62, 67], 43), ([57, 60, 64], 45), ([57, 60, 65], 41)]
t0, i = T3, 0
while t0 < T6:
    ch, root = prog[i % 4]
    d = min(2.0, T6 - t0)
    put(pad(ch, d + .3, .12, 2200), t0)
    for b in np.arange(0, d, .5):
        put(kick(), t0 + b, .8)
        put(hat(), t0 + b + .25, .9, pan=.2)
        put(bass(root, .22), t0 + b, 1); put(bass(root + 12, .2), t0 + b + .25, .6)
        if int(round(b * 2)) % 2 == 1: put(clap(), t0 + b, .6)
    # arp sparkle
    for k, m in enumerate((ch * 3)[:8]):
        put(chime([note(m + 12)], dur=.25, gain=.05), t0 + k * .25, pan=(-.4 if k % 2 else .4))
    t0 += 2.0; i += 1
# S6 resolve: big C chord
put(pad([48, 55, 60, 64, 67], END - T6 + .3, .16, 2600), T6)
put(bass(36, 3.0), T6 + .15, 1.2)

# ---------- SFX ----------
for T in (T2, T4, T5, T6):
    put(whoosh(.8), T - .45, .9)
for k, t in enumerate((.6, 1.2, 1.8)):
    put(pop(), t, .8)
for k in range(3):
    put(whoosh(.25, False), 2.35 + k * .12, .35)
put(boom(), 3.0, .7)
put(whoosh(.5), T2 + .05, .5)
for a in ATT:
    put(whoosh(.35), a, .35)
    put(sweep(.75), a + .35, 1)
    put(buzz(), a + 1.1, 1)
for s in STEP:
    put(chime([1318.5, 1760.0], step=.06, dur=.35, gain=.18), s + .75)
put(chime([1046.5, 1318.5, 1568.0, 2093.0], step=.08, dur=.9, gain=.22), OK)
for k in range(4):
    put(pop(), T4 + .9 + k * .45, .6)
    put(pop(), T5 + 1.1 + k * .4, .6)
put(riser(1.4), T6 - 1.4, 1)
put(boom(), T6 + .3, .9)
put(chime([1568.0, 2093.0, 2637.0], step=.09, dur=1.2, gain=.2), T6 + .35)
put(pop(), T6 + 2.0, .7)

# ---------- master ----------
mix = np.stack([L, Rr], 1)
fade = np.ones(N); fs = int((END - 1.2) * SR); fe = int(END * SR)
fade[fs:fe] = np.linspace(1, 0, fe - fs); fade[fe:] = 0
mix *= fade[:, None]
mix = np.tanh(mix * 1.3) / np.tanh(1.3)
mix *= .89 / np.max(np.abs(mix))
os.makedirs(os.path.join(os.path.dirname(__file__), "out"), exist_ok=True)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "soundtrack.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("wrote", out)
