# Shogunpod (No. 2768 of our own, grown from Golisopod) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/shogunpod.py -- <the export's Shogunpod.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2768-Shogunpod.jpg) and its three views: Golisopod's hunched woodlouse
# grown into a warlord: its great arched back in lapped plates of steel, grey above and teal below, each edged in gold,
# running down into a tail that ends in a fan; a samurai's shoulder guards over two arms that are all claw; four small
# hands before a breastplate of five points; two great armoured legs and two pairs of small ones behind them; a helmet
# with its neck guards over a scowling face with lit eyes and tusks; and what a player must see first, the crest that
# stands from its brow, two horns and a spear, as wide as its breast.
# Joints: body (0, 0, 0.47), arm (0.19, -0.022, 0.582), tail (0, 0.09, 0.358), head (0, -0.078, 0.638), leg (0.09, 0.022, 0.269).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, slab, srgb, unit, spline, smoothstep, inside, outward, boxy, torus, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lick, cutout, caster = sibling("kirinine").lick, sibling("totemsight").cutout, sibling("cerberhound").caster
so, ex = sibling("somnarna"), sibling("excavabbit")
tone = sibling("guillotyne").tone

GREY, TEAL, GOLD = ("#65716F", "#98A6A3", "#414B48"), ("#35505A", "#5B7C85", "#22343B"), ("#C39B45", "#EBD28C", "#7E5F26")
UNDER, UNDERD, FACE, FACED, CLAW = "#46565A", "#2B383C", "#7F8B88", "#4C5755", ("#8D9A98", "#C6D0CE", "#5A6563")
CYAN, CYANL, INK = "#3FDDE0", "#B8FBFA", "#10181A"
GLOW = (0.12, 0.5, 0.5)


def metal(b, name, shape, tones, bone, mirror=False, **kw):
    V, F = outward(shape)

    b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, mirror=mirror, surface="metal", **kw)


def bead(b, name, P, r, bone, mirror=False, tones=GOLD, seg=6, per=2):
    metal(b, name, tube(P, [r] * len(P), seg=seg, per=per), tones, bone, mirror)


class Arch:
    """The run of a plated body: stations along a line in the midplane, each with the way out of it, half its width and how
    deep it stands; at(a, t, lift) gives places on it, a in degrees from its ridge toward +X, t along it in 0..1."""

    def __init__(self, line, wide, deep, out_, bend=None, n=60, power=2.2):
        L = spline([(0, y, z) for y, z in line], n=n); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = np.cross((1.0, 0, 0), T); O = O * (1 if O[n // 2] @ np.array(out_, float) > 0 else -1)
        s = np.linspace(0, 1, n); f = lambda q: np.interp(s, np.linspace(0, 1, len(q)), q); self.s, self.O, self.w, self.h, self.p = s, O, f(wide), f(deep), power; self.C = L - O * self.h[:, None]; self.C[:, 0] += f(bend) if bend else 0

    def at(self, a, t, lift=0.0):
        a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); g = lambda M: np.stack([np.interp(t, self.s, M[:, i]) for i in range(3)], -1); C, O = g(self.C), g(self.O); w, h = np.interp(t, self.s, self.w), np.interp(t, self.s, self.h)
        q = np.radians(a); c, s = np.cos(q), np.sin(q); e = (np.abs(c) ** self.p + np.abs(s) ** self.p) ** (1 / self.p); x, y = w * s / e, h * c / e; n = np.stack([s / w, c / h], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        return C + O * (y + n[..., 1] * lift)[..., None] + np.array([1.0, 0, 0]) * (x + n[..., 0] * lift)[..., None]


def lame(b, name, at, a, t0, t1, tones, bone, dip=0.0, lift=(0.004, 0.018), thick=0.012, rim=0.0062, nu=25, nv=5, sides=True, scallop=0.0, mirror=False, proud=0.0):
    """One plate lapped over the next: from t0 to t1 of at, its hinder edge standing off and drawn down by dip in the middle,
    a bead of gold along that edge and up its two sides."""
    end = lambda u: t1 + dip * (1 - np.abs(2 * u - 1) ** 1.3) - scallop * np.sin(np.clip(np.abs(2 * u - 1), 0, 1) * math.pi) ** 2
    f = lambda u, v, more=0.0: at(-a + 2 * a * u, t0 + (end(u) - t0) * v, lift[0] + (lift[1] - lift[0]) * v + more)
    metal(b, name, sheet(f, nu, nv, thick), tones, bone, mirror)
    if rim:
        U = np.linspace(0, 1, nu); P = list(f(U, np.ones(nu), proud))
        if sides:
            V = np.linspace(0.15, 0.85, 3); P = list(f(np.zeros(3), V)) + P + list(f(np.ones(3), V[::-1]))
        bead(b, name + "rim", P, rim, bone, mirror, per=1)


# ==== the body =====================================================================================================================
BACK = Arch([(-0.1, 0.715), (-0.03, 0.755), (0.06, 0.742), (0.135, 0.69), (0.19, 0.605), (0.216, 0.505), (0.222, 0.4), (0.21, 0.3), (0.222, 0.215), (0.262, 0.15), (0.32, 0.117), (0.372, 0.108)],
            [0.115, 0.158, 0.18, 0.19, 0.19, 0.182, 0.168, 0.148, 0.12, 0.092, 0.068, 0.05], [0.09, 0.13, 0.16, 0.165, 0.16, 0.15, 0.135, 0.12, 0.095, 0.07, 0.05, 0.036], (0, 1, 0.3), bend=[0, 0, 0, 0, 0, 0, 0, 0.004, 0.02, 0.045, 0.075, 0.1])
FRONT = Arch([(-0.115, 0.6), (-0.14, 0.53), (-0.142, 0.45), (-0.128, 0.37), (-0.1, 0.3)], [0.095, 0.125, 0.13, 0.12, 0.09], [0.08, 0.1, 0.11, 0.1, 0.08], (0, -1, 0))


def add_body(b):
    b.add("trunk", tube([(0, 0.05, 0.3), (0, 0.035, 0.4), (0, 0.02, 0.5), (0, -0.01, 0.6)], [0.115, 0.135, 0.145, 0.115], seg=22), UNDER, "body")
    b.add("breast", ell((0, -0.04, 0.47), (0.118, 0.092, 0.13)), UNDER, "body")
    b.add("hump", ell((0, 0.05, 0.6), (0.15, 0.13, 0.12)), UNDER, "body")
    b.add("belly", ell((0, -0.02, 0.31), (0.105, 0.095, 0.09)), UNDER, "body")
    b.add("abdomen", tube([(0, 0.08, 0.3), (0, 0.13, 0.22), (0.02, 0.19, 0.15), (0.055, 0.27, 0.1), (0.085, 0.33, 0.095)], [0.115, 0.1, 0.075, 0.052, 0.036], seg=18), UNDER, "body")
    b.add("neck", tube([(0, -0.03, 0.6), (0, -0.1, 0.625)], [0.085, 0.07]), UNDER, "head")
    b.paint(lambda P: 0.8 * (P[:, 1] < 0.02) * sum(inside(np.abs(P[:, 2] - z - 0.25 * np.abs(P[:, 0])) - 0.0045, 0.004) for z in (0.225, 0.262, 0.3)), UNDERD, on=["belly", "abdomen", "trunk"])
    # the back: twelve plates, the upper grey, the lower teal; the last run down the tail
    T = [0.0, 0.075, 0.155, 0.25, 0.355, 0.455, 0.545, 0.625, 0.695, 0.76, 0.82, 0.875, 0.93]
    for i in range(12):
        a = np.interp(i, [0, 2, 7, 11], [84, 100, 112, 120]); m = GREY if i < 6 else TEAL
        lame(b, f"back{i}", BACK.at, a, max(T[i] - 0.03, 0), T[i + 1] + 0.012, m, "body", dip=0.02 if i < 6 else 0.01, lift=(0.0, 0.017 if i < 7 else 0.012), thick=0.013 if i < 8 else 0.01, rim=0.0066 if i < 8 else 0.0052, nu=23 if i < 7 else 19, nv=4, proud=0.007 if i < 6 else 0.002)
    # the fan at the tail's end
    e = np.array([0.098, 0.355, 0.1]); d = unit(0.5, 0.8, 0.3); up = unit(-0.42, 0.1, 1.0); up = unit(*(up - d * (up @ d))); s = np.cross(d, up)
    for i, q in enumerate(np.linspace(-63, 63, 7)):
        g = d * math.cos(math.radians(q)) + up * math.sin(math.radians(q)) * 1.0; L = 0.135 * (1 - 0.12 * abs(q) / 63); x = np.cross(s, g)
        O = [(-0.014, 0.0), (-0.028, 0.45), (-0.036, 0.8), (-0.03, 0.92), (-0.012, 0.99), (0.0, 0.95), (0.012, 1.0), (0.03, 0.92), (0.036, 0.8), (0.028, 0.45), (0.014, 0.0)]
        metal(b, f"fan{i}", slab([(u, v * L) for u, v in O], e + s * 0.0045 * ((i % 2) - 0.5) * 2, x, g, 0.013), GREY if i % 2 else ("#5F6B6A", "#8F9C9A", "#3E4847"), "tail")
    metal(b, "fanroot", ell(e - d * 0.005, (0.034, 0.034, 0.034), sub=3), TEAL, "tail")


def add_breastplate(b):
    T = [0.0, 0.2, 0.42, 0.64, 0.84]
    for i in range(4):
        lame(b, f"chest{i}", FRONT.at, [62, 70, 72, 66][i], max(T[i] - 0.04, 0), T[i + 1] - 0.02, GREY if i != 3 else GREY, "body", dip=0.21, lift=(0.004, 0.02), thick=0.012, rim=0.006, nu=19, nv=5)


# ==== arms and hands ================================================================================================================
S_, E_, W_ = np.array((0.195, -0.022, 0.585)), np.array((0.262, -0.012, 0.455)), np.array((0.28, -0.06, 0.36))
TALON = [(0.268, 0.045, 0.535), (0.298, 0.012, 0.47), (0.32, -0.042, 0.378), (0.32, -0.112, 0.278), (0.292, -0.188, 0.18), (0.242, -0.255, 0.098), (0.192, -0.295, 0.045)]


def talon(b, name, pts, outer, inner, thick, face, bone, cap=0.0, teeth=0, n=34, mirror=True):
    """A claw: outer and inner half its width at each point, thick its middle; a shell of grey steel down to cap, the blade
    teal beyond it and its cutting edge gold, with teeth bitten into it."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); g = lambda q: np.interp(t, np.linspace(0, 1, len(q)), q); o, w, h = g(outer), g(inner), g(thick)
    from sculptkit import frames
    T, A, B = frames(L, face=face); down = np.array([0, 0, -1.0]) if L[-1][2] < L[0][2] else np.array([0, 0, 1.0]); A = A * (1 if A[n // 2] @ np.array([-0.5, 0.6, -0.4]) > 0 else -1); B = np.cross(T, A)      # A: toward the cutting edge
    if teeth:
        w = w * (1 - 0.32 * np.abs(((t - cap) * teeth) % 1 - 0.0) * (t > cap) * (t < 0.88))
    X = [(-1.0, 0.0), (-0.72, 0.62), (-0.2, 1.0), (0.3, 0.86), (0.66, 0.5), (1.0, 0.08)]; prof = X + [(u, -v) for u, v in X[::-1]]; m = len(prof); R, C = [], []
    c = {q: [srgb(z) for z in tn] for q, tn in (("g", GREY), ("t", TEAL), ("o", GOLD))}
    for i in range(n):
        ring = []
        for j, (u, v) in enumerate(prof):
            r = u * (w[i] if u > 0 else o[i]); ring.append(L[i] + A[i] * r + B[i] * v * h[i]); nz = (B[i] * np.sign(v) * 0.8 + A[i] * u * 0.6) @ unit(0.3, -0.5, 0.8)
            k = "g" if t[i] < cap + 0.05 * u else ("o" if u > 0.5 else "t"); q = c[k]; C.append(q[0] + (q[1] - q[0]) * np.clip(nz, 0, 1) * 0.6 if nz > 0 else q[0] + (q[2] - q[0]) * np.clip(-nz, 0, 1) * 0.7)
        R.append(ring)
    V, F = ex.solid(np.array(R)); C = np.vstack(C + [C[0], C[-1]])
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=mirror, surface="metal"); return L, A, B, o, w, h, t


def add_arms(b):
    b.add("upper", tube([S_, S_ * 0.5 + E_ * 0.5, E_], [0.062, 0.056, 0.048]), UNDER, "arm{s}", mirror=True)
    b.add("fore", tube([E_, W_, W_ + (0.006, -0.03, -0.05)], [0.05, 0.052, 0.045]), UNDER, "arm{s}", mirror=True)
    d = unit(*(E_ - S_)); V, F = torus(S_ * 0.12 + E_ * 0.88, d, 0.048, 0.0085, seg=26, rseg=8); b.add("elbow", (V, F), CYAN, "arm{s}", fuse=False, mirror=True, glow=GLOW)
    face = (0.72, -0.68, 0.12); L, A, B, o, w, h, t = talon(b, "claw", TALON, [0.004, 0.066, 0.084, 0.074, 0.054, 0.03, 0.001], [0.004, 0.048, 0.076, 0.07, 0.052, 0.029, 0.001], [0.008, 0.034, 0.041, 0.038, 0.031, 0.02, 0.002], face, "arm{s}", cap=0.56, teeth=9)
    # the shell's gold: down its outer edge, round its lower rim, and a line across it
    k = [i for i in range(len(t)) if t[i] < 0.54]; f = lambda i, u, v: L[i] + A[i] * u * (w[i] if u > 0 else o[i]) + B[i] * v * h[i]
    for sg, nm in ((1, "a"), (-1, "b")):
        j = k[-1]; P = [f(j + 1, -1.0, 0.1 * sg), f(j + 1, -0.72, 0.66 * sg), f(j, -0.45, 0.9 * sg), f(j + 1, -0.2, 1.06 * sg), f(j + 1, 0.25, 0.94 * sg), f(j + 2, 0.66, 0.55 * sg), f(j + 2, 1.0, 0.1 * sg)]; bead(b, "clawrim" + nm, P, 0.0062, "arm{s}", True)
        j = k[len(k) // 2 + 2]; P = [f(j - 1, -1.0, 0.1 * sg), f(j, -0.7, 0.7 * sg), f(j + 1, -0.4, 0.95 * sg), f(j - 1, -0.1, 1.05 * sg), f(j, 0.3, 0.94 * sg), f(j - 2, 0.7, 0.55 * sg), f(j - 3, 1.0, 0.1 * sg)]; bead(b, "clawline" + nm, P, 0.0046, "arm{s}", True)
    bead(b, "clawedge", [f(i, -1.0, 0) - A[i] * 0.001 for i in k[::2]], 0.0062, "arm{s}", True)
    # the lesser finger behind the blade, and the lit joint it turns on
    J = L[17] + A[17] * 0.066 + B[17] * 0.004
    talon(b, "finger", [J + (0.0, 0.01, 0.03), J + A[17] * 0.034 + (0, -0.006, -0.02), J + A[17] * 0.04 + (-0.012, -0.036, -0.085), J + A[17] * 0.014 + (-0.036, -0.074, -0.14)], [0.022, 0.03, 0.023, 0.001], [0.02, 0.026, 0.02, 0.001], [0.018, 0.021, 0.016, 0.001], face, "arm{s}", n=16)
    V, F = torus(J + (0, 0.0, 0.012), unit(0.1, -0.3, -1), 0.024, 0.007, seg=22, rseg=8); b.add("fingerring", (V, F), CYAN, "arm{s}", fuse=False, mirror=True, glow=GLOW)


def add_shoulders(b):
    """The great shoulder guards: a raised collar of grey and two hanging lames of teal, laced and edged in gold."""
    A, B = np.array((0.125, -0.024, 0.69)), np.array((0.305, -0.036, 0.5)); d = unit(*(B - A)); Ln = np.linalg.norm(B - A); o = unit(0.72, -0.12, 0.68); o = unit(*(o - d * (o @ d))); x = np.cross(d, o)
    def at(a, t, l=0.0):
        a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); q = np.radians(a); r = np.interp(t, [0, 0.35, 1], [0.082, 0.1, 0.118]) + l; s = np.sign(np.sin(q)) * np.abs(np.sin(q)) ** 0.9
        return A + d * (t * Ln)[..., None] + (o * np.cos(q)[..., None] + x * s[..., None]) * r[..., None]
    lame(b, "guard0", at, 84, 0.0, 0.36, GREY, "arm{s}", dip=0.03, lift=(-0.004, 0.012), thick=0.014, rim=0.0068, nu=19, nv=5, mirror=True)
    lame(b, "guard1", at, 80, 0.3, 0.72, TEAL, "arm{s}", dip=0.03, lift=(-0.002, 0.01), thick=0.013, rim=0.0062, nu=19, nv=5, mirror=True, scallop=0.03)
    lame(b, "guard2", at, 76, 0.66, 1.06, TEAL, "arm{s}", dip=0.03, lift=(-0.002, 0.01), thick=0.013, rim=0.0062, nu=19, nv=5, mirror=True, scallop=0.03)
    # the collar's raised rim, and the lacing: short silver bars across the lowest lame
    U = np.linspace(-84, 84, 15); bead(b, "guardtop", list(at(U, np.full(15, 0.0), 0.004)), 0.0072, "arm{s}", True)
    for i, a in enumerate((-46, -24, -2, 20, 42)):
        metal(b, f"lace{i}", tube(at(np.array([a, a + 1.0]), np.array([0.75, 0.86]), 0.013), [0.0052, 0.0052], seg=6, per=1), CLAW, "arm{s}", True)


def small_claws(b, name, p, d, n, r, bone, count=3, size=1.0, spread_=0.5, mirror=True):
    d, n = unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n)
    for i in range(count):
        u = (i - (count - 1) / 2); g = unit(*(d + x * u * spread_)); q = p + x * u * r * 1.05 + d * r * 0.4; L = r * 2.7 * size
        V, F = lick([q, q + g * L * 0.4 + n * L * 0.06, q + g * L * 0.75 - n * L * 0.02, q + g * L - n * L * 0.28], [r * 0.52, r * 0.58, r * 0.38, 0.0012], x, 0.95)
        b.add(f"{name}{i}", (V, F), None, bone, tint=tone(V, F, CLAW), fuse=False, mirror=mirror, surface="shell")


def add_hands(b):
    """Two pairs of small jointed arms before the breast, grey over dark, a lit ring at each elbow."""
    for i, (S, E, W, s) in enumerate((((0.118, -0.082, 0.558), (0.158, -0.15, 0.485), (0.098, -0.212, 0.478), 1.0), ((0.122, -0.07, 0.42), (0.16, -0.135, 0.345), (0.1, -0.196, 0.338), 0.95))):
        S, E, W = (np.array(q) for q in (S, E, W)); d1, d2 = unit(*(E - S)), unit(*(W - E))
        metal(b, f"hupper{i}", tube([S, (S + E) / 2, E - d1 * 0.012], [0.025 * s, 0.0265 * s, 0.019 * s], seg=12, per=3), TEAL, "body", True)
        metal(b, f"hfore{i}", tube([E + d2 * 0.004, E * 0.55 + W * 0.45, W - d2 * 0.006], [0.0195 * s, 0.0265 * s, 0.02 * s], seg=12, per=3), GREY, "body", True)
        V, F = torus(E - d1 * 0.022, d1, 0.0185 * s, 0.0058, seg=20, rseg=7); b.add(f"hring{i}", (V, F), CYAN, "body", fuse=False, mirror=True, glow=GLOW)
        V, F = torus(W - d2 * 0.012, d2, 0.0215 * s, 0.0052, seg=20, rseg=7); metal(b, f"hcuff{i}", (V, F), GOLD, "body", True)
        metal(b, f"hpalm{i}", ell(W + d2 * 0.012, (0.0195 * s,) * 3, sub=2), TEAL, "body", True); small_claws(b, f"hclaw{i}_", W + d2 * 0.012, d2 + np.array([0, 0, -0.35]), (0, -0.2, 1), 0.0165 * s, "body", size=1.05)


# ==== the legs =======================================================================================================================
def add_legs(b):
    H_, K, N = np.array((0.105, 0.005, 0.29)), np.array((0.178, -0.095, 0.215)), np.array((0.176, -0.066, 0.075))
    b.add("thigh", tube([H_, H_ * 0.5 + K * 0.5 + (0.006, 0, 0.012), K], [0.078, 0.076, 0.055], seg=18), UNDER, "leg{s}", mirror=True)
    b.add("shin", tube([K, N, N - (0, 0, 0.03)], [0.05, 0.039, 0.039]), UNDER, "leg{s}", mirror=True)
    b.add("foot", ell((0.178, -0.092, 0.028), (0.052, 0.07, 0.028), deform=boxy(2.4)), UNDER, "leg{s}", mirror=True)
    def cone(A, B, out_, r0, r1):
        A, B = np.array(A), np.array(B); d = unit(*(B - A)); Ln = np.linalg.norm(B - A); o = np.array(out_, float); o = unit(*(o - d * (o @ d))); x = np.cross(d, o)
        def at(a, t, l=0.0):
            a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); q = np.radians(a); r = r0 + (r1 - r0) * t + l; return A + d * (t * Ln)[..., None] + (o * np.cos(q)[..., None] + x * np.sin(q)[..., None]) * r[..., None]
        return at
    lame(b, "cuisse", cone(H_ + (0.012, -0.01, 0.022), K, (0.62, -0.6, 0.5), 0.076, 0.062), 74, 0.02, 0.86, TEAL, "leg{s}", dip=0.06, lift=(0.0, 0.007), thick=0.013, rim=0.006, nu=15, nv=5, mirror=True)
    kn = unit(0.42, -0.9, 0.12); metal(b, "kneecap", ell(K + (0.012, -0.02, 0.004), (0.047, 0.045, 0.052), deform=boxy(2.4), sub=3), GREY, "leg{s}", True)
    kx = unit(*np.cross((0, 0, 1.0), kn)); ky = np.cross(kn, kx); bead(b, "kneerim", [K + (0.012, -0.02, 0.004) + kn * 0.026 + kx * u * 0.043 + ky * v * 0.05 for u, v in ((-0.95, 0.5), (-0.85, -0.25), (-0.4, -0.72), (0, -1.0), (0.4, -0.72), (0.85, -0.25), (0.95, 0.5))], 0.0062, "leg{s}", True)
    lame(b, "greave", cone(K + (0, -0.01, -0.028), N + (0, -0.004, -0.012), (0.35, -1, 0.1), 0.045, 0.054), 96, 0.04, 0.86, GREY, "leg{s}", dip=0.1, lift=(0.0, 0.007), thick=0.013, rim=0.006, nu=17, nv=5, mirror=True)
    V, F = torus(K + (0.002, 0.004, -0.03), (0, 0.1, 1), 0.047, 0.0075, seg=26, rseg=8); b.add("kneering", (V, F), CYAN, "leg{s}", fuse=False, mirror=True, glow=GLOW)
    small_claws(b, "toe", np.array((0.18, -0.142, 0.026)), (0.12, -1, -0.12), (0, 0, 1), 0.0265, "leg{s}", size=0.82, spread_=0.22)
    # the two pairs behind them, short and jointed
    for i, (x, y, k) in enumerate(((0.142, 0.045, 1.0), (0.138, 0.135, 0.94))):
        P = [(x - 0.055, y - 0.005, 0.25 * k), (x, y - 0.012, 0.185 * k), (x + 0.006, y, 0.13)]
        b.add(f"hind{i}", tube(P, [0.048, 0.042, 0.032]), UNDER, "body", mirror=True)
        metal(b, f"hindshin{i}", tube([(x + 0.006, y - 0.002, 0.142), (x + 0.008, y - 0.006, 0.085), (x + 0.01, y, 0.034)], [0.031, 0.036, 0.027], seg=12, per=3), GREY, "body", True)
        for j, (z, r) in enumerate(((0.136, 0.034), (0.046, 0.0295))):
            V, F = torus((x + 0.008, y - 0.002, z), (0, 0, 1), r, 0.0056, seg=20, rseg=7); metal(b, f"hindrim{i}{j}", (V, F), GOLD, "body", True)
        metal(b, f"hindfoot{i}", ell((x + 0.012, y - 0.016, 0.019), (0.028, 0.036, 0.0185), sub=2), TEAL, "body", True); small_claws(b, f"hindtoe{i}_", np.array((x + 0.013, y - 0.042, 0.017)), (0.1, -1, -0.15), (0, 0, 1), 0.0165, "body", size=0.8, spread_=0.25)


# ==== the head =======================================================================================================================
H = np.array([0, -0.186, 0.622])


def add_head(b):
    P = lambda x, y, z: H + np.array([x, y, z])
    b.add("skull", ell(P(0, 0.03, 0.02), (0.082, 0.084, 0.08)), FACED, "head")
    b.add("face", ell(P(0, -0.022, -0.006), (0.068, 0.056, 0.058), deform=boxy(2.3)), FACE, "head")
    b.add("cheek", ell(P(0.044, -0.034, -0.026), (0.028, 0.03, 0.026)), FACE, "head", mirror=True)
    b.add("snout", ell(P(0, -0.05, -0.03), (0.036, 0.036, 0.03), deform=boxy(2.3)), FACE, "head")
    b.add("chin", ell(P(0, -0.042, -0.058), (0.034, 0.03, 0.018)), FACE, "head")
    b.add("frown", tube([P(0.066, -0.04, 0.034), P(0.036, -0.068, 0.024), P(0.008, -0.078, 0.006)], [0.011, 0.0145, 0.0125]), FACE, "head", mirror=True)
    b.paint(lambda Q: 0.85 * inside(np.abs(Q[:, 0]) - 0.07, 0.01) * inside(np.abs(Q[:, 2] - H[2] - 0.006 - 0.32 * (np.abs(Q[:, 0]) - 0.03)) - 0.016, 0.006) * inside(0.01 - np.abs(Q[:, 0]), 0.005) * (Q[:, 1] < H[1] - 0.03), UNDERD, on=["face", "cheek", "frown", "skull"])


def helmet_at(a, e, l=0.0):
    """Places on the helmet: a round it in degrees from the brow toward +X, e up it from its rim (0) to its crown (90)."""
    a, e = np.broadcast_arrays(np.asarray(a, float), np.asarray(e, float)); q, f = np.radians(a), np.radians(e); d = np.stack([np.sin(q) * np.cos(f), -np.cos(q) * np.cos(f), np.sin(f)], -1); return H + (0, 0.034, 0.03) + d * (np.array([0.096, 0.1, 0.086]) + np.asarray(l, float)[..., None])


def crestpiece(b, name, O, G, at, ex_, ez, tones=GREY, thick=0.015):
    """A blade of the crest: its outline O in gold, and G, the same drawn in, in steel, proud of it on both faces."""
    metal(b, name + "gold", slab(O, at, ex_, ez, thick), GOLD, "head"); metal(b, name, slab(G, at, ex_, ez, thick * 1.5), tones, "head")


def inset(O, w):
    """An outline drawn in by w all round (its corners mitred, not past twice w)."""
    P = np.array(O, float); a = (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum(); s = 1 if a > 0 else -1; R = []
    for i in range(len(P)):
        e1, e2 = P[i] - P[i - 1], P[(i + 1) % len(P)] - P[i]; e1, e2 = e1 / np.linalg.norm(e1), e2 / np.linalg.norm(e2); n1, n2 = np.array([-e1[1], e1[0]]) * s, np.array([-e2[1], e2[0]]) * s; m = n1 + n2; q = m @ m; R.append(P[i] + m * min(2 * w / max(q, 1e-6), 2.2 * w / max(math.sqrt(q), 1e-6)))
    return [tuple(p) for p in R]


# the crest in its own plane, in metres: x out from the midline, y up from the brow
HORN = [(0.012, 0.004), (0.046, 0.012), (0.07, 0.04), (0.084, 0.076), (0.092, 0.104), (0.088, 0.116), (0.096, 0.122), (0.108, 0.114), (0.11, 0.13), (0.104, 0.142), (0.126, 0.166), (0.158, 0.186), (0.19, 0.2), (0.152, 0.206), (0.112, 0.192), (0.08, 0.164), (0.06, 0.126), (0.048, 0.084), (0.034, 0.05), (0.012, 0.032)]
SPEAR = [(-0.013, 0.02), (-0.0165, 0.07), (-0.0125, 0.106), (-0.03, 0.142), (-0.0255, 0.166), (-0.016, 0.172), (-0.012, 0.192), (0.0, 0.222), (0.012, 0.192), (0.016, 0.172), (0.0255, 0.166), (0.03, 0.142), (0.0125, 0.106), (0.0165, 0.07), (0.013, 0.02)]


def add_helmet(b):
    # the bowl: ribs of teal steel, a gold knop, a grey brow plate and a brim with a gold lip
    metal(b, "bowl", sheet(lambda u, v: helmet_at(-180 + 360 * np.minimum(u, 0.9999), 2 + 86 * v, 0.0035 * np.abs(np.sin(u * math.pi * 14)) * np.cos(np.radians(86 * v))), 57, 9, 0.014), TEAL, "head")
    metal(b, "knop", ell(helmet_at(0, 90) + (0, 0, 0.004), (0.02, 0.02, 0.0105), sub=3), GOLD, "head")
    brim = lambda u, v: helmet_at(-104 + 208 * u, 3 + 0 * v, 0.004 + v * (0.008 + 0.018 * np.clip(np.sin(np.pi * u), 0, 1) ** 0.5)) + np.stack([0 * u, 0 * u, 0.016 - 0.012 * v * np.sin(np.pi * u) + 0 * u], -1)
    metal(b, "brim", sheet(brim, 25, 4, 0.012), GREY, "head"); U = np.linspace(0, 1, 25); bead(b, "brimlip", list(brim(U, np.ones(25))), 0.0068, "head")
    lame(b, "browplate", lambda a, t, l=0.0: helmet_at(a, 34 - 28 * t, 0.006 + l), 74, 0.0, 1.0, GREY, "head", lift=(0.0, 0.004), rim=0, nu=19, nv=4); bead(b, "browtop", list(helmet_at(np.linspace(-74, 74, 17), 34 + 12 * np.cos(np.linspace(-74, 74, 17) * math.pi / 150) , 0.01)), 0.0052, "head")
    # the neck guards: two lames a side, swept out and back from the helmet's rim
    for i in range(2):
        def guard(a, t, l=0.0, i=i):
            a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); q = np.radians(96 + a); r = 0.1 + 0.022 * i + 0.034 * t + l; z = 0.036 - 0.05 * i - 0.062 * t
            return H + np.stack([np.sin(q) * r * 1.06, 0.034 - np.cos(q) * r * 1.02, z + 0 * r], -1)
        lame(b, f"neckguard{i}", guard, 40 - 2 * i, 0.0, 1.0, TEAL, "head", dip=0.0, lift=(0.0, 0.004), thick=0.012, rim=0.0056, nu=11, nv=4, mirror=True)
    metal(b, "stud", ell(H + (0.118, -0.0 + 0.0, 0.018), (0.009, 0.009, 0.009), sub=2), (CYAN, CYANL, "#2A9FA2"), "head", True)
    # the crest, leaning back a little from the brow plate
    ez = unit(0, 0.16, 1); o = H + np.array([0, -0.082, 0.06]); g = 1.12; ex_ = np.array([1.0, 0, 0])
    for s in (1, -1):
        e = unit(1.0 * s, 0.1, 0); O = [(u * g, v * g) for u, v in HORN]; crestpiece(b, f"horn{s}", O, inset(O, 0.0062), o + (0, 0.004, 0), e, ez)
    O = [(u * g * 1.15, v * g) for u, v in SPEAR]; crestpiece(b, "spear", O, inset(O, 0.006), o - (0, 0.004, 0), ex_, ez, thick=0.018)
    for i, (z, w, h) in enumerate(((0.15, 0.0095, 0.03), (0.066, 0.0075, 0.03))):
        b.add(f"gem{i}", slab([(0, -h * g), (w * g, 0), (0, h * g), (-w * g, 0)], o - (0, 0.004, 0) + ez * z * g, ex_, ez, 0.034), CYAN, "head", fuse=False, glow=GLOW)
    O = [(0, -0.026), (0.022, 0.0), (0.014, 0.024), (0, 0.036), (-0.014, 0.024), (-0.022, 0.0)]; crestpiece(b, "boss", O, inset(O, 0.0062), o + (0, -0.012, 0.014), ex_, ez, thick=0.02)


def add_face(b, tree):
    at = caster(tree, lambda u, v: (np.array([u * 1.2, -0.6, v]), unit(-u * 0.8, 1, 0))); z = H[2]; kw = dict(fuse=False, surface="shell")
    b.add("mouth", cutout(at, so.stroke([(-0.033, z - 0.05), (-0.017, z - 0.043), (0, z - 0.041), (0.017, z - 0.043), (0.033, z - 0.05)], 0.0085), 0.003, 0.008, 0.007), INK, "head", **kw)
    for s in (1, -1):
        b.add(f"line{s}", cutout(at, so.stroke([(s * 0.01, z - 0.006), (s * 0.024, z - 0.014), (s * 0.034, z - 0.028)], 0.005), 0.003, 0.007, 0.007), FACED, "head", **kw)
        # the tusks: thick curved horns out of the cheeks, down and in
        p = H + np.array([0.062 * s, -0.048, -0.028]); V, F = lick([p + (-0.012 * s, 0.012, 0.012), p + (0.01 * s, -0.012, 0.0), p + (0.012 * s, -0.026, -0.03), p + (0.003 * s, -0.036, -0.052), p + (-0.012 * s, -0.044, -0.068)], [0.018, 0.0225, 0.0185, 0.0115, 0.0012], (0, -1, 0.2), 0.95)
        b.add(f"tusk{s}", (V, F), None, "head", tint=tone(V, F, CLAW), fuse=False, surface="shell"); q = p + np.array([0.0105 * s, -0.013, -0.004]); V, F = torus(q, unit(0.18 * s, -0.42, -1), 0.0215, 0.0045, seg=18, rseg=6); metal(b, f"tuskring{s}", (V, F), GOLD, "head")


EYE = [(-1.0, -0.42), (-0.5, 0.0), (0.05, 0.36), (0.6, 0.66), (1.06, 0.84), (0.96, 0.1), (0.6, -0.5), (0.05, -0.82), (-0.55, -0.76)]


def eyes(b, tree):
    """Slits of light under the brim, in dark sockets."""
    at = [so.Face(tree, H + np.array([0.036, -0.07, 0.006]), (0.4, -0.91, 0.02), s) for s in (1, -1)]; half = (0.0296, 0.0205); a, h = half
    pts = lambda g: [(u * a * g, v * h * g) for u, v in spline([(*q, 0) for q in EYE], per=3, closed=True)[:, :2]]
    def look(u, v):
        return ramp(np.hypot(u / a + 0.05, v / h * 1.2), [(0.0, "#E9FFFE"), (0.4, CYANL), (0.85, CYAN), (1.1, "#25B9C0")])
    def lay(state):
        for f, sd in zip(at, "RL"):
            so.eye(b, f, "eye" + sd, state, [(pts(1.24), INK, None, 0.003), (pts(0.98), look, GLOW, 0.0048)], half, INK if state in ("Open", "Fierce") else CYAN, brow=(-0.05, 0.5), line=0.3, fine=0.007, surface="shell")
    sibling("raitenko").states(b, lay)


def shogunpod(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(b); add_legs(b); add_arms(b); add_head(b); tree = b.skin(0.0082)
    add_breastplate(b); add_shoulders(b); add_hands(b); add_helmet(b); add_face(b, tree)
    parts = list(k.parts)
    # the tail bends as one from its middle on, its flesh and its plates alike, and only half as far as its bone
    wag = lambda Q: 0.5 * smoothstep(0.13, 0.34, Q[:, 1]) * smoothstep(0.42, 0.26, Q[:, 2])
    def weigh(Q, W, bi):
        w = wag(Q)[:, None]; W = W / W.sum(1, keepdims=True); one = np.zeros_like(W); one[:, bi["tail"]] = 1; return W * (1 - w) + one * w
    k.weigh = weigh
    ob = b.build(voxel=0.0082, smooth=4, band=0.005, wband=0.035)
    sibling("nimbolga").reweigh(b, ob, parts, ("back", "fan"), lambda Q: {"tail": wag(Q), "body": 1 - wag(Q)})
    sibling("nimbolga").reweigh(b, ob, parts, ("guard", "lace"), lambda Q: {"arm{s}": 0.4 + 0 * Q[:, 0], "body": 0.6 + 0 * Q[:, 0]})
    eyes(b, tree)
    k.export(out)


if __name__ == "__main__":
    shogunpod(*args())
