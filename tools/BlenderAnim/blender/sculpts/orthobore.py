# Orthobore (No. 2968 of our own, grown from Orthworm) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/orthobore.py -- <the export's Orthobore.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2968-Orthobore.jpg) and the front view of its three-view sheet, traced
# in that view's own pixels: Orthworm grown into a tunnel's borer: its head is a steel collar with three ridged drills in
# it and an eye in the gap on either side, its long soft body, red and caked with earth, rears out of one great coil, plate
# after plate of rusted steel laps its back, a spade hangs from a knuckle at each side of its belly and a plug of earth
# closes its tail. The places are written as the front camera sees them (right, down, away), so that the coil, the reared
# neck and the turn of the head lie broad to both of the game's cameras.
# Shared through sibling("orthobore"): `Worm` (a round body along any line whose back turns as it is told, with places on
# it), `Head` (the kit for a head written straight at x = 0 and set anywhere, eyes included), `borer` (a ridged drill).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ho = sibling("hoarsteed")
Bird, ramp, cutout, so, ex, tone, cut = ho.Bird, ho.ramp, ho.cutout, ho.so, ho.ex, ho.tone, ho.cut
noise = sibling("verdigrand").noise

FLESH, FLESHL, FOLD, EARTH = "#804944", "#99645C", "#4E2B2A", "#59412F"
STEEL, IRON = ("#585D5F", "#8A9092", "#373B3D"), ("#54595C", "#868D90", "#33373A")
DRILL, RUST = ("#686761", "#A7A59B", "#3B3A35"), ("#6C5038", "#8E6E50", "#432F20")
CLOD, INK, IRIS = ("#5E4733", "#80654A", "#3B2B1E"), "#16151A", "#54405A"
Q = 0.00105
RIGHT, AWAY = np.array([0.853, 0.522, 0.0]), np.array([-0.522, 0.853, 0.0])


def C(X, Y, w=0.0):
    """A place as the front camera sees it: (X, Y) the sheet's pixels, w how far behind the picture's plane in pixels."""
    return RIGHT * (X - 330) * Q + AWAY * w * Q + np.array([0, 0, (665.5 - Y) * Q])


# --- shared ----------------------------------------------------------------------------------------------------------------
class Worm:
    """A round body along a line: rows of (place, radius, the way its back looks). at(a, t, lift): a degrees round it from
    the back, t its share of the length."""

    def __init__(self, rows, n=720):
        P = np.array([r[0] for r in rows]); L = spline(P, per=24); f = np.linspace(0, len(rows) - 1, len(L)); g = lambda A: np.stack([np.interp(f, np.arange(len(rows)), np.asarray(A, float)[:, i]) for i in range(np.asarray(A).shape[1])], 1)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); s = np.linspace(0, d[-1], n); h = lambda A: np.stack([np.interp(s, d, A[:, i]) for i in range(A.shape[1])], 1)
        self.P, self.r, D = h(L), h(g([[r[1]] for r in rows]))[:, 0], h(g([r[2] for r in rows])); self.len = d[-1]; self.row = [float(np.interp(i, f, d) / d[-1]) for i in range(len(rows))]
        T = np.gradient(self.P, axis=0); self.T = T / np.linalg.norm(T, axis=1, keepdims=True); D -= self.T * (D * self.T).sum(1, keepdims=True); self.D = D / np.linalg.norm(D, axis=1, keepdims=True); self.S = np.cross(self.T, self.D); self.n = n

    def _i(self, A, t):
        q = np.clip(t, 0, 1) * (self.n - 1); i = np.minimum(q.astype(int), self.n - 2); w = q - i; return A[i] * (1 - w)[:, None] + A[i + 1] * w[:, None] if A.ndim > 1 else A[i] * (1 - w) + A[i + 1] * w

    def at(self, a, t, lift=0.0):
        a, t = np.radians(np.ravel(np.asarray(a, float))), np.ravel(np.asarray(t, float)); lift = np.ravel(np.broadcast_to(lift, a.shape)); r = self._i(self.r, t) + lift
        return self._i(self.P, t) + (self._i(self.D, t) * np.cos(a)[:, None] + self._i(self.S, t) * np.sin(a)[:, None]) * r[:, None]

    def solid(self, shape=lambda a, t: 1.0, nt=150, na=30):
        t = np.linspace(0, 1, nt); a = np.linspace(0, 360, na, endpoint=False); V = []
        for q in t:
            k = shape(a, q) * np.ones(na); V.append(self.at(a, np.full(na, q), self._i(self.r, np.array([q]))[0] * (k - 1)))
        V = np.vstack(V + [self.P[:1] - self.T[0] * self.r[0] * 0.4, self.P[-1:] + self.T[-1] * self.r[-1] * 0.4]); m = nt * na
        F = [[i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j] for i in range(nt - 1) for j in range(na)] + [[m, (j + 1) % na, j] for j in range(na)] + [[m + 1, m - na + j, m - na + (j + 1) % na] for j in range(na)]
        return outward((V, F))

    def where(self, P):
        """Each place's share of the length and its angle from the back."""
        j = np.concatenate([((P[i:i + 4000, None] - self.P[None]) ** 2).sum(2).argmin(1) for i in range(0, len(P), 4000)]); q = P - self.P[j]
        return j / (self.n - 1), np.degrees(np.arctan2((q * self.S[j]).sum(1), (q * self.D[j]).sum(1)))


class Head(Bird):
    """The kit for a head written straight, its face to -Y and its middle at x = 0, then turned by yaw and set at a place."""

    def set(self, at, yaw, pitch=0.0):
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); p, q = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)); self.c = np.array(at, float)
        self.R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]]).T @ np.array([[1, 0, 0], [0, p, -q], [0, q, p]]); return self

    def out(self, V):
        return np.asarray(V, float) @ self.R.T + self.c

    def back(self, V):
        return (np.asarray(V, float) - self.c) @ self.R


def borer(b, name, base, d, L, r, bone, turns=8, seg=26, tones=DRILL, seed=0):
    """A drill: collar on collar down to its point, each with a bright lip and a dark root, brown with earth in places."""
    prof, shade = [(0, -0.12), (0.8, -0.12), (0.98, -0.08)], [0, 0, 0]; f = np.linspace(0, 0.9, turns + 1); w = lambda x: (1 - x) ** 0.86
    for a, z in zip(f, f[1:]):
        g = z - a; prof += [(w(a) * 1.0, a), (w(a) * 1.12, a + g * 0.16), (w(a) * 1.11, a + g * 0.34), (w(a) * 0.9, a + g * 0.48), (w(z) * 0.96, z - g * 0.04)]; shade += [-0.5, 0.35, 0.3, -0.35, 0.0]
    prof += [(w(0.9) * 1.1, 0.915), (w(0.93), 0.94), (0.0, 1.0)]; shade += [0.3, 0.0, 0.2]
    V, F = lathe(base, d, [(p * r, h * L) for p, h in prof], seg=seg); h = ((V - np.array(base, float)) @ unit(*d)) / L; k = np.interp(h, *zip(*sorted(zip([p[1] for p in prof], shade))))
    K = tone(V, F, tones); K = np.where(k[:, None] < 0, K * (1 + k[:, None] * 0.9), K + (srgb(tones[1]) - K) * np.maximum(k, 0)[:, None]); m = (smoothstep(0.46, 0.7, noise(V, 1.1, seed)) * 0.7)[:, None]
    b.add(name, (V, F), None, bone, tint=K * (1 - m) + tone(V, F, RUST) * m, fuse=False, surface="metal")


# --- the body ----------------------------------------------------------------------------------------------------------------
back = lambda r, u, w: RIGHT * r + np.array([0, 0, 1.0]) * u + AWAY * w
BODY = Worm([(C(262, 206, -40), 84 * Q, back(0.1, 1, 0.1)), (C(325, 196, 0), 81 * Q, back(0.45, 1, 0.3)), (C(366, 232, 26), 73 * Q, back(1, 0.8, 0.6)), (C(376, 290, 38), 67 * Q, back(1, 0.25, 0.8)), (C(368, 350, 36), 65 * Q, back(1, -0.1, 0.9)),
             (C(352, 412, 22), 67 * Q, back(0.9, -0.3, 1)), (C(331, 474, 0), 70 * Q, back(0.8, -0.2, 1)), (C(314, 536, -26), 73 * Q, back(0.7, 0.3, 1)), (C(290, 582, -56), 74 * Q, back(0.4, 1, 0.8)), (C(226, 596, -66), 68 * Q, back(0, 1, 0.25)),
             (C(158, 596, -34), 63 * Q, back(-0.1, 1, 0)), (C(112, 586, 34), 58 * Q, back(-0.1, 1, 0)), (C(128, 564, 108), 54 * Q, back(0, 1, 0)), (C(198, 552, 150), 52 * Q, back(0, 1, 0)), (C(286, 566, 150), 52 * Q, back(0, 1, -0.1)),
             (C(366, 582, 112), 53 * Q, back(0, 1, 0)), (C(424, 566, 66), 51 * Q, back(-0.3, 1, -0.2)), (C(458, 520, 34), 46 * Q, back(-0.5, 0.7, -0.45)), (C(474, 480, 18), 39 * Q, back(-0.6, 0.6, -0.5))])
RINGS = 27


def add_body(b):
    fold = lambda t: np.abs((t * RINGS) % 1.0 - 0.5) * 2                              # 1 at a fold between two rings
    b.add("worm", BODY.solid(lambda a, t: 1.035 - 0.115 * fold(t) ** 6, nt=RINGS * 8, na=34), FLESH, "body")
    def folds(P):
        t, a = BODY.where(P); return 0.75 * smoothstep(0.72, 0.98, fold(t))
    b.paint(lambda P: (lambda t, a: 0.55 * smoothstep(110, 170, np.abs(a)))(*BODY.where(P)), FLESHL, on=["worm"]); b.paint(lambda P: 0.85 * smoothstep(0.45, 0.57, noise(P, 0.72, 3.0)), EARTH, on=["worm"]); b.paint(folds, FOLD, on=["worm"])
    for i, (a, t, r) in enumerate(SPADES):
        p = BODY.at([a], [t], [-0.004])[0]; b.add(f"knob{i}", ell(p, (r * 0.62,) * 3, sub=3), FLESHL, "body")


SPADES = [(s * a, t, r * Q) for a, t, r in ((110, 0.110, 31), (110, 0.188, 30), (108, 0.272, 29), (104, 0.352, 29)) for s in (1, -1)]


def add_plates(b):
    """Plate after plate down the back, stepped in at its ends, each with a raised bright rim."""
    def plate(nm, t0, t1, U, tones, seed, lift=7.0, step=0.42, slots=0):
        us = np.array([-1, -0.99, -0.94, -0.8, -0.66, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.66, 0.8, 0.94, 0.99, 1]); vs = np.array([0, 0.0, 0.1, 0.17, 0.5, 0.83, 0.9, 1.0, 1.0]); m, k = len(us), len(vs); V, E = [], []
        for u in us:
            s = step * smoothstep(0.58, 0.68, abs(u)); a = t0 + (t1 - t0) * s
            for j, v in enumerate(vs):
                rim = j in (1, 2, 6, 7) or abs(u) > 0.9; h = -9 if j in (0, k - 1) or abs(u) == 1 else lift + (3.2 if rim else 0); V.append(BODY.at([u * U], [a + (t1 - a) * v], [h * Q])[0]); E.append(1.0 if rim and h > 0 else 0.0)
        F = [[i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j] for i in range(m - 1) for j in range(k - 1)]; o = len(V); V = np.array(V); low = BODY.at(np.repeat(us * U, k), np.concatenate([t0 + (t1 - t0) * step * smoothstep(0.58, 0.68, abs(u)) * (1 - vs) + (t1 - t0) * vs for u in us]), np.full(o, -10 * Q))
        V = np.vstack([V, low]); F += [[o + i for i in f[::-1]] for f in F]; B = [i * k for i in range(m)] + [(m - 1) * k + j for j in range(1, k)] + [i * k + k - 1 for i in range(m - 2, -1, -1)] + [j for j in range(k - 2, 0, -1)]
        F += [[a, z, o + z, o + a] for a, z in zip(B, B[1:] + B[:1])]; V, F = outward((V, F)); K = tone(V, F, tones); e = np.concatenate([E, np.zeros(o)])[:, None]; w = (smoothstep(0.5, 0.66, noise(V, 0.95, seed)) * 0.8)[:, None] * (1 - 0.5 * e)
        K = K * (1 - w) + tone(V, F, RUST) * w; K = K + (srgb(tones[1]) - K) * e * 0.45; b.add(nm, (V, F), None, "body", tint=K, fuse=False, surface="metal")
        for i in range(slots):
            a = -24 + 24 * i; t = (t0 + t1) / 2; L = (t1 - t0) * 0.2; b.add(f"{nm}slot{i}", outward(tube(BODY.at(np.full(5, a), np.linspace(t - L, t + L, 5), (lift + 0.3) * Q), np.full(5, 3.0 * Q), seg=8, per=2)), INK, "body", fuse=False, surface="metal")
    rows = [(0.026, 0.084, 84), (0.089, 0.128, 80), (0.133, 0.169, 78), (0.174, 0.208, 74), (0.213, 0.246, 68), (0.252, 0.285, 62), (0.292, 0.324, 56), (0.331, 0.362, 52), (0.369, 0.400, 52),
            (0.452, 0.489, 78), (0.500, 0.535, 80), (0.545, 0.578, 82), (0.588, 0.620, 82), (0.630, 0.661, 82), (0.671, 0.702, 80), (0.712, 0.742, 78), (0.752, 0.782, 78), (0.792, 0.822, 78), (0.832, 0.862, 84), (0.872, 0.902, 98), (0.912, 0.942, 108), (0.950, 0.978, 112)]
    for i, (a, z, U) in enumerate(rows):
        plate(f"plate{i}", a, z, U, STEEL, 5 + i * 1.3, 9 if i == 0 else 7, slots=3 if i in (0, 5) else 0)


def add_spades(b):
    for i, (a, t, r) in enumerate(SPADES):
        c = BODY._i(BODY.P, np.array([t]))[0]; p = BODY.at([a], [t], [r * 0.35])[0]; n = unit(*(p - c)); down = np.array([0, 0, -1.0]) - 0.35 * BODY._i(BODY.D, np.array([t]))[0]; down = unit(*(down - n * (down @ n))); s = np.cross(down, n)
        q = p + n * r * 0.5 + down * r * 0.62; V, F = outward(tube([p - n * r * 0.2, p + n * r * 0.18 + down * r * 0.22, q, q + down * r * 0.8], np.array([0.27, 0.25, 0.24, 0.2]) * r, seg=10, per=4)); b.add(f"rod{i}", (V, F), None, "body", tint=tone(V, F, IRON), fuse=False, surface="metal")
        o = q + down * r * 0.35; w, L = r * 0.92, r * 2.15; P = [o + s * w * x + down * L * y + n * h * r for x, y, h in ((-0.8, 0, 0), (0.8, 0, 0), (1, 0.12, -0.06), (-1, 0.12, -0.06), (0.92, 0.55, -0.1), (-0.92, 0.55, -0.1), (0, 1, -0.05), (0, 0.1, 0.2), (0, 0.6, 0.12), (-0.7, 0.1, -0.24), (0.7, 0.1, -0.24), (0, 0.6, -0.24))]
        cut(b, f"spade{i}", hull(P, merge=1), STEEL, "body", seed=i, vary=0.05, surface="metal")


def add_plug(b):
    """The plug of baked earth its tail drives before it, in cracked slabs."""
    p, d = BODY.P[-1], BODY.T[-1]; x = BODY.D[-1]; y = np.cross(d, x); r = 38 * Q; rs = np.random.RandomState(2968)
    V, F = lathe(p - d * r * 0.5, d, [(0, 0), (r * 1.04, 0), (r * 1.08, r * 0.5), (r * 0.98, r * 1.1), (r * 0.8, r * 1.6), (0, r * 1.75)], seg=14); b.add("plug", (V, F), None, "body", tint=tone(V, F, CLOD) * 0.8, fuse=False, surface="shell")
    for i in range(11):
        a = 2 * math.pi * i / 11; e = x * math.cos(a) + y * math.sin(a); s = np.cross(d, e); L = r * rs.uniform(1.05, 2.0); w = r * rs.uniform(0.2, 0.33); o = p - d * r * 0.45 + e * r * 0.94
        cut(b, f"slab{i}", hull([o + s * w * u + d * L * v + e * h * r * (1 - 0.32 * v) for u, v, h in ((-1, 0, 0.16), (1, 0, 0.16), (-1, 0, -0.2), (1, 0, -0.2), (-0.9, 0.7, 0.2), (0.9, 0.62, 0.2), (0.8, 0.98, -0.02), (-0.8, 1, -0.05), (0.8, 0.95, -0.36), (-0.8, 0.95, -0.36))]), CLOD, "body", seed=i, vary=0.16)


def add_head(h):
    g = lambda x, y, z: np.array([x, y, z], float) * Q
    h.add("hub", ell(g(0, -6, 0), np.array((80, 46, 80)) * Q), IRON[0], "head"); h.add("snout", ell(g(0, -40, 2), np.array((52, 34, 52)) * Q), IRON[0], "head")
    h.add("bulge", ell(g(60, -45, 20), np.array((27, 30, 27)) * Q), "#73787C", "head", mirror=True)
    prof = [(66, -22), (84, -26), (95, -20), (97, -6), (95, 0), (95, 30), (97, 34), (97, 44), (90, 52), (70, 52), (66, -22)]; V, F = lathe((0, 0, 0), (0, 1, 0), [(r * Q, y * Q) for r, y in prof], seg=44)
    K = tone(V, F, STEEL); w = (smoothstep(0.52, 0.68, noise(V, 0.8, 1.0)) * 0.7)[:, None]; h.add("collar", (V, F), None, "head", tint=K * (1 - w) + tone(V, F, RUST) * w, fuse=False, surface="metal")
    ring = lambda u, v, l: np.stack([np.sin(np.radians(u)) * (95 * Q + np.asarray(l)), np.asarray(v) * Q, np.cos(np.radians(u)) * (95 * Q + np.asarray(l))], -1)
    for i, a in enumerate((-58, -20, 20, 58, 132, 160, -132, -160)):
        h.add(f"slot{i}", cutout(ring, [(a - 7, 9), (a + 7, 9), (a + 7, 20), (a - 7, 20)], 0.0012, 0.005, 8.0), INK, "head", fuse=False, surface="metal")
    for s in (1, -1):
        h.add(f"badge{s}", cutout(ring, [(s * 80, -4), (s * 80, 32), (s * 98, 36), (s * 102, 2)], 0.0035, 0.008, 9.0), "#8B9194", "head", fuse=False, surface="metal")
        for j, y in enumerate((7, 20)):
            h.add(f"badgedot{j}{s}", cutout(ring, [(s * 86, y), (s * 86, y + 7), (s * 96, y + 8), (s * 96, y + 1)], 0.0052, 0.005, 9.0), INK, "head", fuse=False, surface="metal")
    # the three drills: one over, two under
    for i, (c, d, L, r) in enumerate((((0, -44, 40), (0, -1, 0.06), 138, 48), ((45, -40, -38), (0.13, -1, -0.42), 152, 50), ((-45, -40, -38), (-0.13, -1, -0.42), 152, 50))):
        c = g(*c); d = unit(*d); V, F = lathe(c - d * 22 * Q, d, [(0, 0), (r * 0.98 * Q, 0), (r * 1.02 * Q, 14 * Q), (r * 0.8 * Q, 22 * Q), (0, 22 * Q)], seg=26); h.add(f"chuck{i}", (V, F), None, "head", tint=tone(V, F, IRON), fuse=False, surface="metal"); borer(h, f"drill{i}", c + d * 6 * Q, d, L * Q, r * Q, "head", seed=i * 2.0)
    # a hard lid of steel over each eye
    cut(h, "lid", hull([g(*p) for p in ((46, -70, 39), (52, -66, 51), (74, -50, 52), (90, -30, 42), (91, -36, 34), (78, -62, 34), (54, -78, 34), (70, -30, 50))]), STEEL, "head", seed=3, vary=0.05, mirror=True, surface="metal")


def add_eyes(h, tree):
    look = lambda u, v: ramp(np.hypot(u + 0.12, v - 0.02), [(0, "#1A141F"), (0.4, "#1A141F"), (0.5, "#8B6A98"), (0.85, IRIS), (1.1, "#3A2C40")]); g = lambda x, y, z: np.array([x, y, z], float) * Q
    ex.eyes_of(h, tree, g(82, -56, 18), (0.9, -0.44, 0.02), (18 * Q, 15.5 * Q), so.oval(1, 1, n=22), [(None, look, None), (so.oval(0.26, 0.28, (0.22, 0.38)), "#FFFFFF", None)], INK, brow=(0.3, 0.5), rim=1.22, fine=0.008, line=0.34)


def share(ob, k, pieces):
    """Every loose piece of the body whole on the bones of the body's nearest stretch, and all of it told by the length."""
    names = ["head", "seg9", "seg8", "seg7", "seg6", "body", "seg4"]; stops = [(0.0, 0), (0.05, 1), (0.13, 1), (0.2, 2), (0.28, 3), (0.37, 4), (0.45, 5), (0.86, 5), (0.97, 6)]
    def of(t):
        w = np.zeros(len(names)); i = max(j for j, (s, _) in enumerate(stops) if s <= t); a, z = stops[i], stops[min(i + 1, len(stops) - 1)]; f = 0 if a is z else smoothstep(a[0], z[0], t); w[a[1]] += 1 - f; w[z[1]] += f
        half = w[0] * 0.5; w[0] -= half; w[1] += half; tail = w[6] * 0.5; w[6] -= tail; w[5] += tail; return w
    G = [ob.vertex_groups[n] for n in names]; P = np.array([v.co[:] for v in ob.data.vertices]); at = 0
    for nm, n, bone in pieces:
        T = np.zeros(n) if bone == "head" else BODY.where(P[at:at + n])[0]; T = np.full(n, T.mean()) if nm.startswith(("spade", "rod", "slab", "plug")) else T; W = {}
        for i in range(n):
            w = W.setdefault(round(float(T[i]), 4), of(float(T[i])))
            for g in ob.vertex_groups:
                g.remove([at + i])
            for g, q in zip(G, w):
                if q > 0.01:
                    g.add([at + i], float(q), "REPLACE")
        at += n


def orthobore(src, dst):
    k = Kit(src, coat="shell"); b = Bird(k); yaw = -math.degrees(math.atan2(0.369, 0.93)); h = Head(k).set(C(238, 208, -58), yaw, -2.0); V = 0.0062
    add_body(b); add_head(h); tree = h.skin(V, 3); add_plates(b); add_spades(b); add_plug(b)

    loose = [(p["name"], len(p["V"]), p["bone"]) for p in k.parts if not p["fuse"]]; ob = b.build(voxel=V, smooth=3, band=0.005, wband=0.02); n = len(k.surfaces[k.name][0])

    share(ob, k, [("skin", n, "body")] + loose); eyes(h, tree, k); k.export(dst)



def eyes(h, tree, k):
    """The eyes go with the head as the head's own iron does: half on its bone, half on the neck's."""
    add_eyes(h, tree)
    import bpy
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("eyes."):
            a, z = o.vertex_groups["head"], o.vertex_groups["seg9"]
            for i in range(len(o.data.vertices)):
                a.add([i], 0.5, "REPLACE"); z.add([i], 0.5, "REPLACE")


if __name__ == "__main__":
    orthobore(*args())
