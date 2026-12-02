"""Original chiptune soundtrack + sound effects for the Pokegent Arena story (all synthesised here,
no samples, no copyrighted melody). Timings match story.html. Usage: python3 make_audio.py out.wav"""
import sys, wave
import numpy as np

SR = 44100
DUR = 24.6
N = int(SR * DUR)
rng = np.random.default_rng(7)
buf = np.zeros(N, dtype=np.float64)
BPM = 132
BEAT = 60.0 / BPM

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def hz(name):
    n = NOTE[name[0]]; i = 1
    if name[i] == '#': n += 1; i += 1
    octave = int(name[i:]); return 440.0 * 2 ** ((n + (octave - 4) * 12 - 9) / 12)

def ramp(x, a, b):               # 0 before a, 1 after b, linear between (arrays or scalars)
    return np.clip((x - a) / max(b - a, 1e-9), 0, 1)

def osc(freq, n, kind='square', duty=.5, glide_to=None):
    t = np.arange(n) / SR
    f = freq if glide_to is None else freq + (glide_to - freq) * (t / (n / SR))
    ph = np.cumsum(np.full(n, f) if np.isscalar(f) else f) / SR
    if kind == 'square': return np.where((ph % 1) < duty, 1.0, -1.0)
    if kind == 'tri': return 2 * np.abs(2 * ((ph + .25) % 1) - 1) - 1
    if kind == 'saw': return 2 * (ph % 1) - 1
    return np.sin(2 * np.pi * ph)

def env(n, a=.004, d=.18, sustain=0.0):
    t = np.arange(n) / SR
    e = np.minimum(t / a, 1) * (sustain + (1 - sustain) * np.exp(-t / d))
    return e * np.minimum(1, (n - np.arange(n)) / (SR * .004))   # tiny release to avoid clicks

def add(start, sig, vol):
    i = int(start * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    buf[i:j] += sig[:j - i] * vol

def note(start, name_or_hz, dur, vol, kind='square', duty=.5, d=.18, sustain=0.0):
    f = hz(name_or_hz) if isinstance(name_or_hz, str) else name_or_hz
    n = int(dur * SR); add(start, osc(f, n, kind, duty) * env(n, d=d, sustain=sustain), vol)

def noise(start, dur, vol, d=.05, hp=True):
    n = int(dur * SR); x = rng.standard_normal(n)
    if hp: x = np.diff(x, prepend=0)
    add(start, x * env(n, a=.001, d=d), vol)

def thump(start, vol=.9):
    n = int(.22 * SR); add(start, osc(170, n, 'sine', glide_to=45) * env(n, d=.07), vol); noise(start, .09, vol * .35, d=.03)

def kick(start, vol=.55):
    n = int(.2 * SR); add(start, osc(120, n, 'sine', glide_to=40) * env(n, a=.001, d=.06), vol)

def whoosh(a, b, vol=.25, up=True):
    n = int((b - a) * SR); x = np.diff(rng.standard_normal(n), prepend=0); t = np.linspace(0, 1, n)
    add(a, x * (t if up else 1 - t) ** 1.6, vol)

def glide(start, dur, f0, f1, vol, kind='sine'):
    n = int(dur * SR); e = np.minimum(np.arange(n) / (SR * .02), 1) * np.minimum(1, (n - np.arange(n)) / (SR * .05))
    add(start, osc(f0, n, kind, glide_to=f1) * e, vol)

def blip(start, f=880, vol=.22): note(start, f, .07, vol, 'square', .25, d=.05)

def bell(start, vol=.3):
    for k, (f, v) in enumerate([(1318.5, 1), (1975.5, .6), (2637, .3)]):
        n = int(.7 * SR); add(start, osc(f, n, 'sine') * env(n, a=.002, d=.22), vol * v)

# ---------------------------------------------------------------- music bed
CH = [('A2', ['A4', 'C5', 'E5']), ('F2', ['F4', 'A4', 'C5']), ('C3', ['C5', 'E5', 'G5']), ('G2', ['G4', 'B4', 'D5'])]
MEL = [[(0, 'E5', 1), (1, 'G5', .5), (1.5, 'A5', .5), (2, 'E5', 1), (3, 'C5', 1)],
       [(0, 'F5', 1), (1, 'A5', .5), (1.5, 'C6', .5), (2, 'A5', 1), (3, 'F5', 1)],
       [(0, 'G5', 1), (1, 'E5', .5), (1.5, 'G5', .5), (2, 'C6', 1), (3, 'G5', 1)],
       [(0, 'D5', 1), (1, 'G5', .5), (1.5, 'B5', .5), (2, 'D6', 1), (3, 'B5', 1)]]
def layer(t, a, b, fi=.4, fo=.4): return float(ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b)))

bars = int(DUR / (BEAT * 4)) + 1
for bar in range(bars):
    t0 = bar * BEAT * 4; root, tones = CH[bar % 4]
    for s in range(16):                                   # arpeggio (16th notes)
        ts = t0 + s * BEAT / 4
        g = layer(ts, 0, 22.2, .6, .8) * (.5 if ts < 3.2 or ts > 19.4 else .8)
        if g > 0: note(ts, tones[[0, 1, 2, 1][s % 4]], BEAT / 4 * .9, .05 * g, 'square', .25, d=.07)
    for b in range(4):                                    # bass
        tb = t0 + b * BEAT; g = layer(tb, 1.2, 22.4, .5, .8)
        if g > 0: note(tb, hz(root) * (2 if b == 2 else 1), BEAT * .9, .13 * g, 'tri', d=.4, sustain=.25)
        gk = layer(tb, 3.2, 21.9, .3, .5)
        if gk > 0 and tb < 21.9: kick(tb, .5 * gk)
        for h in (0, .5):                                  # hats
            th = tb + h * BEAT; gh = layer(th, 3.2, 21.9, .3, .5)
            if gh > 0: noise(th, .04, .05 * gh * (1 if h == 0 else .7), d=.015)
        gs = layer(tb, 7.2, 19.4, .2, .4)
        if gs > 0 and b in (1, 3): noise(tb, .12, .22 * gs, d=.05)
    for (off, nm, ln) in MEL[bar % 4]:                    # lead melody during the battle
        tm = t0 + off * BEAT; gm = layer(tm, 7.2, 19.4, .2, .5)
        if gm > 0: note(tm, nm, ln * BEAT * .92, .075 * gm, 'square', .5, d=.25, sustain=.35)

# ---------------------------------------------------------------- sound effects
glide(.3, .22, 520, 260, .3); glide(.78, .16, 520, 300, .22)                                  # ball bounces
for k, nm in enumerate(['C6', 'E6', 'G6', 'C7']): note(1.25 + k * .06, nm, .16, .12, 'sine', d=.1)    # ball opens
thump(1.3, .55)
for i in range(5): blip(3.6 + i * .12, 700 + i * 140, .16)                                     # tiles pop in
for tt in (4.6, 5.2, 5.8, 6.35): blip(tt, 1046, .2)                                            # selection ticks
blip(6.9, 880, .26); blip(6.97, 1318, .26)                                                     # Send out! pressed
whoosh(7.0, 7.4, .35)
glide(8.2, .55, 300, 900, .14, 'tri'); thump(8.75, .7)                                         # Aura Sphere
whoosh(9.0, 9.28, .22); thump(9.3, .55); glide(9.3, .22, 520, 180, .1, 'square')               # Ditto: Pound
glide(9.55, .15, 200, 600, .15, 'saw'); thump(10.05, .85)                                      # Close Combat
glide(10.35, .25, 900, 300, .1, 'sine'); thump(10.6, .5); glide(10.6, .2, 520, 180, .1, 'square')  # Ditto: Struggle Bug
glide(11.0, .6, 500, 2200, .1, 'saw'); thump(11.45, .8)                                        # Flash Cannon
whoosh(11.7, 11.93, .22); thump(11.95, .55); glide(11.95, .2, 520, 180, .1, 'square')          # Ditto: Struggle
thump(12.3, 1.0)
glide(12.55, .5, 700, 150, .2, 'tri')                                                          # Ditto faints
for k, nm in enumerate(['C5', 'E5', 'G5', 'C6']): note(13.05 + k * .09, nm, .15, .22, 'square', .25, d=.12)   # fanfare
for nm in ('C5', 'E5', 'G5', 'C6'): note(13.45, nm, .9, .09, 'square', .5, d=.5, sustain=.3)
bell(14.4, .32)                                                                                # recommended move
for tt in (16.7, 17.4, 18.1): blip(tt, 988, .22)                                               # button highlights
for k, nm in enumerate(['E6', 'G6', 'B6']): note(18.3 + k * .06, nm, .14, .1, 'sine', d=.08)
whoosh(19.45, 19.8, .25); blip(19.6, 784, .2); blip(19.68, 1175, .2)                           # Pokedex opens
blip(21.0, 988, .2)
thump(22.55, .6); glide(22.3, .25, 400, 900, .1, 'tri')                                        # outro
for nm in ('A4', 'C5', 'E5', 'A5'): note(22.9, nm, 1.6, .08, 'square', .5, d=.9, sustain=.2)
bell(23.2, .28)

# ---------------------------------------------------------------- master
buf *= ramp(np.arange(N) / SR, 0, .05) * (1 - ramp(np.arange(N) / SR, DUR - 1.2, DUR))
buf = np.tanh(buf * 1.6) / np.tanh(1.6)
buf *= 0.85 / max(1e-9, np.max(np.abs(buf)))
pcm = (buf * 32767).astype('<i2')
out = sys.argv[1] if len(sys.argv) > 1 else 'story-audio.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', out, f'{DUR}s peak={np.max(np.abs(buf)):.2f}')
