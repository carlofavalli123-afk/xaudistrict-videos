import numpy as np, wave
SR = 44100; DUR = 32.0; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(21)
BPM = 150; B = 60 / BPM; T0 = 3.2; S16 = B / 4
def nf(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR);
    if i >= N: return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * (1 - pan) ** 0.5 if pan > 0 else s
    R[i:i + len(s)] += s * (1 + pan) ** 0.5 if pan < 0 else s
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 45 + 160 * np.exp(-t * 35); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.tanh(2.2 * np.sin(ph) * np.exp(-t * 9))
def clap():
    n = int(0.3 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    e = np.exp(-t * 18) + 0.6 * sum(np.exp(-np.maximum(0, t - k * 0.011) * 120) * (t >= k * 0.011) for k in range(3))
    X = np.fft.rfft(x * e); fr = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-((fr - 1500) / 1200) ** 2) + 0.3 * (fr > 3000)
    return np.fft.irfft(X, n) * 1.2
def hat(d=0.05):
    n = int(0.12 * SR); x = rng.standard_normal(n); x = np.diff(np.concatenate([[0], x]))
    return x * np.exp(-np.arange(n) / SR / d) * 0.5
def b808(freq, length):
    n = int(length * SR); t = np.arange(n) / SR
    f = freq * (1 + 1.2 * np.exp(-t * 40)); ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.minimum(1, t / 0.005) * np.exp(-t / (length * 0.8)); e[-400:] *= np.linspace(1, 0, 400)
    return np.tanh(1.8 * np.sin(ph)) * e
def bell(freq, d=0.9):
    n = int(d * 2 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t + 1.8 * np.exp(-t * 6) * np.sin(2 * np.pi * freq * 3.5 * t))
    return s * env(n, 0.002, d * 0.45)
def pad(freqs, length):
    n = int(length * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in freqs:
        for dt in (-0.12, 0.0, 0.11):
            ph = rng.uniform(0, 6.28); s += 2 * ((f * (1 + dt / 100) * t + ph / 6.28) % 1) - 1
    X = np.fft.rfft(s); fr = np.fft.rfftfreq(n, 1 / SR); X /= (1 + (fr / 900) ** 2); s = np.fft.irfft(X, n)
    e = np.minimum(1, t / 0.4) * np.minimum(1, (length - t) / 0.4)
    return s / (len(freqs) * 3) * e
def noise_riser(length, rev=False):
    n = int(length * SR); x = rng.standard_normal(n); t = np.linspace(0, 1, n)
    e = t ** 2.5; X = np.fft.rfft(x * e); fr = np.fft.rfftfreq(n, 1 / SR); X *= (fr > 400); s = np.fft.irfft(X, n)
    return s * 0.25
def impact():
    n = int(1.4 * SR); t = np.arange(n) / SR
    f = 32 + 90 * np.exp(-t * 20); boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.8)
    cr = rng.standard_normal(n) * np.exp(-t * 3.5) * 0.25
    return np.tanh(1.5 * boom) + cr

CH = [(52, [52, 55, 59], 28), (52, [52, 55, 59], 28), (48, [48, 52, 55], 36), (47, [47, 51, 54], 35)]  # Dm Bb C A
MOTIF = [(0, 0), (2, 0), (5, 3), (7, 0), (10, -2), (13, 7)]  # (16th step, semis above chord root+12)

# intro
add(pad([nf(57), nf(60), nf(64), nf(45)], 3.4), 0.0, 0.55)
add(noise_riser(1.6), 0.15, 0.8)
add(impact(), 2.40, 0.9)
add(b808(nf(33), 1.1), 2.40, 0.8)
for k, st in enumerate(MOTIF[:4]): add(bell(nf(57 + 12 + st[1])), 1.9 + st[0] * S16, 0.18, 0.3)
add(noise_riser(0.6), 2.6, 0.7)

MUTE = [(15.14, 16.09), (28.30, 99)]
def muted(t): return any(a <= t < b for a, b in MUTE)
bar = 0; t = T0
while t < 28.30:
    root, chord, bass = CH[bar % 4]
    add(pad([nf(m) for m in chord], 4 * B + 0.3), t, 0.32)
    for st in range(16):
        tt = t + st * S16
        if tt >= 28.30: break
        if muted(tt): continue
        if st in (0, 6, 11) or (bar % 2 == 1 and st == 14): add(kick(), tt, 0.9)
        if st == 8: add(clap(), tt, 0.55)
        if st % 2 == 0: add(hat(), tt, 0.22, 0.2 * (1 if st % 4 else -1))
        if bar % 2 == 1 and st >= 12:  # rolls
            for r in range(2): add(hat(0.03), tt + r * S16 / 2, 0.16, -0.3)
    for st, iv in [(0, 0), (6, 0), (11, 12 if bar % 2 else 0)]:
        tt = t + st * S16
        if not muted(tt) and tt < 28.30: add(b808(nf(bass + iv), (16 - st if st < 10 else 4) * S16 * 0.95), tt, 0.85)
    for st, iv in MOTIF:
        tt = t + st * S16
        if tt < 28.30 and (bar % 4 != 3 or st < 8):
            add(bell(nf(root + 12 + iv)), tt, 0.15, 0.35 if st % 4 else -0.35)
    bar += 1; t += 4 * B

add(noise_riser(0.85), 15.18, 0.8)
for h in [7.6, 10.72, 11.92, 16.16, 20.0, 22.96, 27.6]: add(impact(), h, 0.55)
# ending
add(impact(), 28.30, 0.7); add(b808(nf(33), 3.0), 28.30, 0.8)
add(pad([nf(45), nf(57), nf(60), nf(64)], 5.4), 28.30, 0.6)
for k, (st, iv) in enumerate(MOTIF[:5]): add(bell(nf(69 + iv), 1.4), 29.4 + k * 0.45, 0.14, 0.3 * (-1) ** k)

mix = np.stack([L, R], 1)
mix = np.tanh(mix * 0.9); mix /= np.abs(mix).max() / 0.89
fade = np.ones(N); i0 = int(30.6 * SR); fade[i0:] = np.linspace(1, 0, N - i0) ** 1.5; mix *= fade[:, None]
with wave.open("music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("ok")
