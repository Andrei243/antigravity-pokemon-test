# Slowslinger (No. 5080 of our own, grown from Slowbro-Galar) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/slowslinger.py -- <the export's Slowslinger.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/5080-Slowslinger.jpg) and the side view of its three-view sheet: a big
# pink sloth of a gunslinger, a bored half-shut eye under a hat that is a shell too, its brim curled up at the sides and
# torn, a conch standing on its crown; the Shellder on its right side grown into a long wound shell with a dark barrel,
# levelled across the belly; a second, smaller one on the other hand, hanging point down; a cuff of braided twigs on each
# wrist; violet crystals down the spine; and a tail that curls round, in a ring of shell.
# Places are the side view's pixels (M), the head's a tenth larger (HS).
# To be shared: `snail` (a wound shell along any axis, striped across its whorls), `brimmed` (a torn, curled hat brim),
# `twigs` (a cuff of cords wound over one another).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, scroll, srgb, unit, spline, frames, smoothstep, outward, sibling, args

ho = sibling("hoarsteed")
Limb, ramp, Bird, cutout, so, ex, tone, cut = ho.Limb, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone, ho.cut
Sheet = sibling("cobaltarch").Sheet
ease = sibling("aurelias").ease

PINK, PINKD, PINKL = "#EB76AC", "#B4517F", "#F48FC0"
GREY, PURPLE, DEEP, PALE = "#A69DAC", "#86629A", "#4A3758", "#C6BCCB"
IRON = ("#4A4252", "#6E6578", "#2A2532")
TWIG = ("#8A5C40", "#6B4530", "#A5744F")
GEM = ("#8A4CC4", "#B48BEA", "#4E2C8C")
INK, BAG, CREAM = "#33202F", "#94507F", "#F2ECCB"
Q = 0.00169
M = Sheet(700, 680, Q, -1)
BIG, PIV = 1.12, (712, 262)
HS = Sheet(PIV[0] - (PIV[0] - 700) / BIG, PIV[1] + (680 - PIV[1]) / BIG, Q * BIG, -1)


def snail(b, name, pts, radii, bone, whorls, stripes=4, n=130, m=30, bump=0.17, tight=1.0, skew=0.5, seed=0.0, hand=1, tones=(GREY, PURPLE, DEEP, PALE), wide=0.0):
    """A wound shell along a curve: radii its half thickness at each point, whorls the turns of its groove, each swelling between;
    stripes bands of the second colour running aslant over every whorl. Gives the shape back, to lay marks on."""
    L = spline(pts, n=n); T, A, B = frames(L); t = np.linspace(0, 1, n); R = np.maximum(np.interp(t, np.linspace(0, 1, len(radii)), radii), 0.001); a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    f = whorls * (t[:, None] ** tight) + hand * a[None] / (2 * math.pi); g = f % 1.0; s = np.sin(math.pi * g); k = 1 - bump + bump * s ** 0.55
    V, F = ex.solid(L[:, None] + (A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]) * (R[:, None] * k)[..., None])
    w = np.sin(stripes * a[None] + skew * 2 * math.pi * g + 1.9 * np.floor(f) + seed); c = smoothstep(-0.38, 0.38, w - wide)[..., None]
    C = srgb(tones[0]) * (1 - c) + srgb(tones[1]) * c; d = np.exp(-(np.minimum(g, 1 - g) / 0.055) ** 2)[..., None] * 0.9; C = C * (1 - d) + srgb(tones[2]) * d
    h = (np.exp(-((g - 0.62) / 0.1) ** 2) * 0.35)[..., None]; C = (C * (1 - h) + srgb(tones[3]) * h).reshape(-1, 3); C = np.vstack([C, C[:1], C[-1:]])
    C = C * (0.72 + 0.28 * ex.lit(V, F, ("#5A5A5A", "#C8C8C8", "#FFFFFF")).mean(1) / srgb("#C8C8C8").mean())[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="shell"); return V, F


def brimmed(b, name, at, bone, n=120, tones=(GREY, PURPLE, DEEP), notches=((62, 6, 0.16), (118, 7, 0.2), (296, 6, 0.15), (205, 5, 0.1)), thick=0.012, rows=7, patch=(20, 95, 150, 215, 285, 330)):
    """A curled brim: at(a, s) gives its places, a in degrees round from the front toward +X, s from the crown to the rim; notches
    (where, how wide, how deep) are torn out of the rim; patches of the second colour between the angles told in pairs."""
    a = np.linspace(0, 360, n, endpoint=False); reach = np.ones(n)
    for c, w, d in notches:
        q = (a - c + 180) % 360 - 180; reach -= d * np.where(q < 0, np.exp(-(q / (w * 0.35)) ** 2), np.exp(-(q / w) ** 2))
    s = np.linspace(0, 1, rows); P = np.stack([at(a, reach * x) for x in s], 0); du = np.roll(P, -1, 1) - np.roll(P, 1, 1); dv = np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True)
    N = N * np.sign(N[0, :, 2].mean()); h = thick / 2 * np.interp(s, [0, 0.8, 1], [1.2, 1, 0.75])[:, None, None]; R = np.concatenate([P + N * h, (P - N * h)[::-1]], 0); k = len(R)
    F = [[i * n + j, i * n + (j + 1) % n, ((i + 1) % k) * n + (j + 1) % n, ((i + 1) % k) * n + j] for i in range(k) for j in range(n)]; V, F = outward((R.reshape(-1, 3), F))
    C = np.tile(srgb(tones[0]), (k * n, 1)); A = np.tile(a, k); S = np.repeat(np.concatenate([s, s[::-1]]), n)
    for lo, hi in zip(patch[::2], patch[1::2]):
        e = smoothstep(-2, 2, A - lo - 12 * S) * smoothstep(2, -2, A - hi - 12 * S); C = C * (1 - e[:, None]) + srgb(tones[1]) * e[:, None]
    low = np.arange(k * n) >= rows * n; C[low] = C[low] * 0.72; e = smoothstep(0.93, 1.0, S)[:, None] * 0.35; C = C * (1 - e) + srgb("#D2C9D6") * e
    b.add(name, (V, F), None, bone, tint=np.clip(C * (0.75 + 0.3 * ex.lit(V, F, ("#606060", "#D0D0D0", "#FFFFFF")).mean(1))[:, None], 0, 1), fuse=False, surface="shell")


def twigs(b, name, c, d, r, bone, wide=0.062, tones=TWIG, cords=9, thin=0.0125, seed=0):
    """A cuff of cords wound over one another round a wrist: c its middle, d the way the arm runs, r the wrist's radius."""
    rs = np.random.RandomState(seed); d = unit(*d); x = unit(*np.cross(d, (0.2, 1, 0.1))); y = np.cross(d, x); c = np.array(c, float); a = np.linspace(0, 2 * math.pi, 26, endpoint=False)
    V, F = lathe(c, d, [(0, -wide * 0.42), (r * 0.98, -wide * 0.42), (r * 1.1, 0), (r * 0.98, wide * 0.42), (0, wide * 0.42)], seg=24); b.add(name + "core", (V, F), "#5A3A28", bone, fuse=False, surface="leaf")
    for i in range(cords):
        o = (i / (cords - 1) - 0.5) * wide; tilt = (0.55 if i % 2 else -0.5) * wide * rs.uniform(0.5, 0.8); ph = rs.uniform(0, 6.28); k = rs.uniform(0.96, 1.1)
        L = c + d * (o + tilt * np.sin(a + ph))[:, None] + (x * np.cos(a)[:, None] + y * np.sin(a)[:, None]) * (r * k + 0.006 * np.sin(3 * a + ph))[:, None]
        T = np.roll(L, -1, 0) - np.roll(L, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = L - c - d * ((L - c) @ d)[:, None]; U /= np.linalg.norm(U, axis=1, keepdims=True); W = np.cross(T, U); q = np.linspace(0, 2 * math.pi, 8, endpoint=False)
        P = L[:, None] + (U[:, None] * np.cos(q)[None, :, None] + W[:, None] * np.sin(q)[None, :, None]) * thin * rs.uniform(0.9, 1.15); m = len(a)
        F = [[u * 8 + v, u * 8 + (v + 1) % 8, ((u + 1) % m) * 8 + (v + 1) % 8, ((u + 1) % m) * 8 + v] for u in range(m) for v in range(8)]
        C = np.where((np.cos(q) > 0.3)[None, :, None], srgb(tones[2 if i % 3 == 0 else 0]), srgb(tones[1])) * (1 - 0.3 * (np.sin(14 * a + 2 * i) > 0.55))[:, None, None]
        b.add(f"{name}{i}", outward((P.reshape(-1, 3), F)), None, bone, tint=np.broadcast_to(C, P.shape).reshape(-1, 3), fuse=False, surface="leaf")
    for i, (p, s) in enumerate(((2.6, 1), (5.3, -1), (4.0, 1))):
        e = c + (x * math.cos(p) + y * math.sin(p)) * r * 1.05 + d * wide * 0.3 * s; w = unit(*(x * math.cos(p) + y * math.sin(p) + d * 1.1 * s))
        b.add(f"{name}end{i}", outward(tube([e - w * 0.01, e + w * 0.022, e + w * 0.045 + (0.004, 0, 0.004)], [thin * 0.9, thin * 0.8, thin * 0.45], seg=7, per=2)), tones[0], bone, fuse=False, surface="leaf")


TRUNK = Limb(M, [(716, 236, 62, 0, 58), (718, 272, 69, 0, 67), (713, 312, 78, 0, 82), (706, 360, 86, 0, 93), (701, 410, 95, 0, 104), (699, 460, 103, 0, 115), (704, 510, 108, 0, 120), (714, 555, 98, 0, 112), (722, 588, 66, 0, 84)])
LEG = Limb(M, [(690, 520, 54, 68, 48), (686, 575, 56, 82, 54), (690, 612, 46, 89, 46), (696, 640, 38, 92, 40)])
SKULL = Limb(HS, [(758, 240, 36, 0, 42), (742, 229, 52, 0, 58), (710, 219, 57, 0, 67), (670, 215, 49, 0, 67), (636, 219, 37, 0, 60), (608, 224, 28, 0, 49), (590, 227, 19, 0, 34)], ref=(0, 0, 1))
TAIL = [(0, 0.1, 0.25), (0.0, 0.2, 0.185), (0.015, 0.3, 0.145), (0.06, 0.39, 0.115), (0.145, 0.43, 0.092), (0.225, 0.385, 0.071), (0.262, 0.29, 0.05), (0.262, 0.2, 0.031), (0.25, 0.14, 0.018)]
TAILR = [0.15, 0.128, 0.104, 0.092, 0.081, 0.067, 0.049, 0.03, 0.014]


def add_body(b):
    b.add("trunk", TRUNK.shape(30), PINK, "body"); b.add("skull", SKULL.shape(28), PINK, "head")
    b.add("jaw", ell(HS(655, 240), (0.108, 0.11, 0.032), rot=(6, 0, 0)), PINK, "head"); b.add("socket", ell(HS(640, 203, 47), (0.034, 0.05, 0.042)), PINK, "head", mirror=True)
    b.add("shoulder", ell(M(706, 344, 70), (0.06, 0.085, 0.09)), PINK, "body", mirror=True)
    b.add("leg", LEG.shape(26), PINK, "leg{s}", mirror=True); b.add("thigh", ell(M(682, 560, 74), (0.09, 0.11, 0.115)), PINK, "leg{s}", mirror=True)
    b.add("foot", ell(M(690, 667, 93), (0.068, 0.085, 0.026)), PINK, "leg{s}", mirror=True)
    for i, (x, y) in enumerate(((66, 652), (93, 643), (120, 653))):
        b.add(f"toe{i}", tube([M(690, 664, 93 + (x - 93) * 0.6), M(y + 6, 668, x), M(y - 6, 670.5, x * 1.02)], [0.024, 0.0225, 0.0165], seg=14), PINK, "leg{s}", mirror=True)
    b.add("tail", tube(TAIL, TAILR, seg=26, per=7), PINK, "tail")
    sh = lambda c, r: (lambda P: np.exp(-(((P - np.array(c)) / np.array(r)) ** 2).sum(1)))
    b.paint(lambda P: 0.85 * smoothstep(0.02, -0.03, P[:, 2] - 0.735 + 0.35 * (P[:, 1] + 0.12)) * smoothstep(0.62, 0.68, P[:, 2]) * (P[:, 1] < -0.03), PINKD, on=["trunk", "jaw"])
    b.paint(lambda P: 0.8 * smoothstep(0.23, 0.17, P[:, 2]) * (np.abs(P[:, 0]) < 0.2), PINKD, on=["trunk"])
    b.paint(lambda P: 0.7 * smoothstep(0.12, 0.05, np.abs(P[:, 0])) * (P[:, 2] < 0.2) * (P[:, 1] < 0.12), PINKD, on=["leg", "thigh"])
    b.paint(lambda P: 0.7 * smoothstep(0.075, 0.03, P[:, 2]) * (P[:, 1] > 0.1), PINKD, on=["tail"])
    e, n = HS(637, 204, 56), unit(0.83, -0.55, 0.1); u = unit(*np.cross((0, 0, 1), n)); v = np.cross(n, u)       # the heavy lid
    def lid(P):
        d = P * np.where(P[:, :1] < 0, np.array([-1.0, 1, 1]), 1.0) - e; a, c = d @ u, d @ v; return 0.8 * smoothstep(0.0, 0.006, c - 0.004) * smoothstep(0.004, -0.004, c - 0.05 + 11 * a * a) * (np.abs(d @ n) < 0.06)
    b.paint(lid, "#C95A93", on=["skull", "socket"])
    b.paint(lambda P: 0.55 * sh((0.0, -0.17, 0.42), (0.1, 0.09, 0.1))(P), PINKL, on=["trunk"])


def add_face(b, tree):
    half = [(580, 238, 0), (584, 237, 14), (598, 235, 33), (622, 234, 50), (650, 237, 60), (672, 243, 64), (680, 249, 65)]
    L = [HS(X, Y, -x) for X, Y, x in half[::-1]] + [HS(X, Y, x) for X, Y, x in half[1:]]; L = np.array([np.array(tree.find_nearest(Vector(p))[0]) for p in spline(L, n=46)]); L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4
    b.add("mouth", outward(tube(L, np.interp(np.linspace(0, 1, 46), [0, 0.08, 0.5, 0.92, 1], [0.003, 0.0065, 0.0055, 0.0065, 0.003]), seg=7, per=1)), INK, "head", fuse=False, surface="skin")
    for s in (1, -1):
        f = so.Face(tree, HS(594, 215, 15), (0.42, -0.88, 0.25), s); b.add(f"nostril{s}", cutout(f.at, so.oval(0.0065, 0.0125, n=14), 0.0015, 0.006, 0.01), INK, "head", fuse=False, surface="skin")
        f = so.Face(tree, HS(637, 204, 56), (0.83, -0.55, 0.1), s)                                       # the crease over the eye, and the folds behind the cheek
        b.add(f"crease{s}", cutout(f.at, so.stroke([(-0.043, 0.026), (-0.026, 0.044), (0.004, 0.051), (0.032, 0.043), (0.049, 0.021)], 0.0062), 0.0036, 0.006, 0.012), PINKD, "head", fuse=False, surface="skin")
        for i, (X, Y, U, V_, x) in enumerate(((716, 236, 706, 268, 66), (736, 240, 722, 280, 66))):
            P = [np.array(tree.find_nearest(Vector(HS(X + (U - X) * t + 7 * math.sin(math.pi * t), Y + (V_ - Y) * t, x * s)))[0]) for t in np.linspace(0, 1, 7)]
            b.add(f"fold{s}{i}", outward(tube(P, [0.0012, 0.0038, 0.0046, 0.0046, 0.0042, 0.003, 0.001], seg=6, per=2)), PINKD, "head", fuse=False, surface="skin")


def add_hat(b):
    o = HS(677, 166); sk = 0.0
    def at(a, s):
        a = np.radians(a); s = np.broadcast_to(np.asarray(s, float), a.shape); q = np.abs(np.sin(a)); front = np.cos(a); r0 = np.stack([0.088 * np.sin(a), -0.108 * np.cos(a)], -1); r1 = np.stack([(0.198 - 0.03 * q ** 4) * np.sin(a), -np.where(front > 0, 0.205, 0.2) * np.cos(a)], -1)
        p = r0 + (r1 - r0) * s[:, None]; up = 0.085 * q ** 1.6 * np.where(np.sin(a) > 0, 1.15, 1.0); down = np.where(front > 0, 0.022, 0.062) * (1 - q) ** 0.8
        z = 0.012 + up * s ** 1.7 - down * s ** 1.4 + 0.006 * np.sin(5 * a + 1) * s; return np.stack([p[:, 0], o[1] + p[:, 1], o[2] + z], -1)
    brimmed(b, "brim", at, "head")
    def crown(V):
        V = V.copy(); z = V[:, 2]; k = 1 - 0.18 * np.clip(z, 0, 1); V[:, 0] *= k * (1 - 0.18 * np.exp(-((z - 0.75) / 0.3) ** 2) * (V[:, 1] < 0)); V[:, 2] = z - 0.26 * np.exp(-(V[:, 0] / 0.28) ** 2) * (z > 0.3) * smoothstep(0.5, -0.4, V[:, 1]); return V
    V, F = outward(ell(o + (0, -0.006, 0.03), (0.098, 0.115, 0.107), deform=crown, sub=4)); C = tone(V, F, (PURPLE, "#A888B8", DEEP)); g = np.exp(-((V[:, 2] - o[2] - 0.036 - 0.008 * np.sin(24 * V[:, 0] + 1)) / 0.011) ** 2)[:, None] * 0.7
    b.add("crown", (V, F), None, "head", tint=C * (1 - g) + srgb(DEEP) * g, fuse=False, surface="shell")
    a = o + (0.012, 0.012, 0.088); snail(b, "conch", [a + (-0.01, -0.028, -0.034), a + (0.0, 0.012, 0.006), a + (0.018, 0.056, 0.044), a + (0.03, 0.082, 0.088)], (0.055, 0.078, 0.074, 0.056, 0.04, 0.024, 0.002), "head", 3.4, stripes=2, n=80, m=24, tight=0.9, bump=0.2)


def add_tailring(b):
    L = spline(TAIL, per=7); R = np.interp(np.arange(len(L)), np.linspace(0, len(L) - 1, len(TAILR)), TAILR); T, A, B = frames(L, face=(0, 0, 1)); i0 = 21; n = 9; m = 40; a = np.linspace(0, 2 * math.pi, m, endpoint=False); rows = []; j = np.linspace(i0 - 2.6, i0 + 2.6, n)
    f = lambda M_, q: np.stack([np.interp(q, np.arange(len(M_)), M_[:, c]) for c in range(3)], -1)
    c, t, u, v = f(L, j), f(T, j), f(A, j), f(B, j); r = np.interp(j, np.arange(len(L)), R); prof = np.array([-0.004, 0.012, 0.018, 0.0195, 0.0185, 0.0195, 0.018, 0.012, -0.004])
    G = c[:, None] + (u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None]) * (r + prof)[:, None, None]; G[..., 2] = np.maximum(G[..., 2], 0.003); V, F = ex.solid(G)
    w = smoothstep(-0.3, 0.3, np.sin(5 * a[None] + 0.5 * np.arange(n)[:, None]))[..., None]; C = (srgb(GREY) * (1 - w) + srgb(PURPLE) * w) * np.array([0.6, 0.85, 1, 1, 0.72, 1, 1, 0.85, 0.6])[:, None, None]; C = C.reshape(-1, 3); C = np.vstack([C, C[:1], C[-1:]])
    b.add("ring", (V, F), None, "tail", tint=C, fuse=False, surface="shell")
    p = L[i0]; d = unit(0.62, -0.5, 0.42); d = unit(*(d - T[i0] * (d @ T[i0]))); q = p + d * (R[i0] + 0.012); x = unit(*np.cross((0, 0, 1), d)); y = np.cross(d, x)
    D = [(0.0, 0.03), (0.022, 0.028), (0.042, 0.019), (0.051, 0.004), (0.05, -0.012), (0.0, -0.012)]; V, F = lathe(q, d, D, seg=32); b.add("ringeye", (V, F), None, "tail", tint=tone(V, F, (GREY, PALE, PURPLE)), fuse=False, surface="shell")
    P = [q + d * (0.0345 - 0.018 * (r_ / 0.045) ** 2) + (x * math.cos(g_) + y * math.sin(g_)) * r_ for g_, r_ in zip(np.linspace(0.6, 0.6 + 2 * math.pi * 2.1, 40), np.linspace(0.003, 0.044, 40))]
    b.add("ringcurl", outward(tube(P, np.linspace(0.0032, 0.0052, 40), seg=7, per=1)), DEEP, "tail", fuse=False, surface="shell")


def add_gems(b, tree):
    rs = np.random.RandomState(80)
    for i, (Y, r) in enumerate(((276, 0.03), (302, 0.034), (338, 0.04), (376, 0.038), (416, 0.033), (442, 0.032), (478, 0.036))):
        z = M(0, Y)[2]; h = tree.ray_cast(Vector((0, 0.6, z)), Vector((0, -1, 0))); p = np.array(h[0]); d = unit(rs.uniform(-0.12, 0.12), 1, 0.25); e = unit(1, 0, 0); g = np.cross(d, e); a = np.linspace(0, 2 * math.pi, 6, endpoint=False) + rs.uniform(0, 1)
        R = [p - d * 0.012 + (e * math.cos(q) * 0.8 + g * math.sin(q) * 1.2) * r for q in a] + [p + d * r * 0.7 + (e * math.cos(q) * 0.62 + g * math.sin(q) * 0.85) * r for q in a] + [p + d * r * 1.55 + (0, 0, r * 0.15)]
        cut(b, f"gem{i}", hull(R), GEM, "body", seed=i, vary=0.1)
    for i, (X, Y, r) in enumerate(((713, 448, 0.0165), (737, 450, 0.0195), (752, 437, 0.0135), (722, 470, 0.0115), (741, 480, 0.0115), (729, 425, 0.0125))):
        for s in (1, -1):
            y, z = M(X, Y)[1:]; h = tree.ray_cast(Vector((0.6 * s, y, z)), Vector((-s, 0, 0))); p, n = np.array(h[0]), np.array(h[1]); u = unit(*np.cross((0, 0, 1), n)); v = np.cross(n, u); a = np.linspace(0, 2 * math.pi, 5, endpoint=False) + i
            cut(b, f"fleck{i}{s}", hull([p - n * 0.005 + (u * math.cos(q) + v * 1.3 * math.sin(q)) * r for q in a] + [p + n * r * 0.6 + (u * math.cos(q) * 0.5 + v * 0.7 * math.sin(q)) * r for q in a]), GEM, "body", seed=i, vary=0.1)


BUTT, MUZZLE = np.array([-0.045, -0.235, 0.432]), np.array([0.5, -0.045, 0.6])


def add_arms(b):
    # the arm on +X holds the barrel up from under; the other hangs into its shell
    b.add("armR", tube([(0.125, -0.005, 0.535), (0.205, 0.02, 0.47), (0.245, 0.02, 0.43), (0.32, -0.02, 0.452), (0.365, -0.045, 0.49)], [0.062, 0.057, 0.055, 0.047, 0.045], seg=20), PINK, "armR")
    G = lambda t: BUTT + (MUZZLE - BUTT) * t; ax = unit(*(MUZZLE - BUTT)); fr = unit(*np.cross(ax, (0, 0, 1.0))); fr = fr * np.sign(-fr[1]); up = unit(*np.cross(ax, fr)); up = up * np.sign(up[2])
    c = G(0.76); R = 0.052
    b.add("handR", ell(c - up * 0.052 + fr * 0.006, (0.054, 0.045, 0.036)), PINK, "armR")
    for i, (o, l) in enumerate(((-0.032, 1.0), (0.012, 1.08))):
        q = c + ax * o; b.add(f"finger{i}", tube([q - up * 0.05 + fr * 0.02, q - up * 0.024 + fr * (R + 0.014), q + up * 0.03 * l + fr * (R + 0.006)], [0.024, 0.021, 0.0125], seg=12), PINK, "armR")
    b.add("thumb", tube([c - up * 0.05 - fr * 0.015, c - up * 0.02 - fr * (R + 0.012), c + up * 0.022 - fr * (R + 0.004)], [0.024, 0.021, 0.013], seg=12), PINK, "armR")
    W = np.array([-0.262, -0.105, 0.395]); b.add("armL", tube([(-0.125, -0.005, 0.535), (-0.2, -0.03, 0.482), (-0.238, -0.075, 0.43), W], [0.062, 0.056, 0.05, 0.046], seg=20), PINK, "armL")
    twigs(b, "cuffR", (0.325, -0.022, 0.456), (0.075, -0.04, 0.07), 0.054, "armR", seed=3); twigs(b, "cuffL", W + (0.004, 0.006, 0.01), (-0.25, -0.35, -0.6), 0.055, "armL", wide=0.07, seed=7)
    # the great shell and its barrel
    P = [BUTT, G(0.06), G(0.2), G(0.4), G(0.6), G(0.8), G(0.93)]; r = (0.012, 0.074, 0.1, 0.108, 0.104, 0.096, 0.088, 0.079, 0.07, 0.061, 0.053, 0.046, 0.043)
    V, F = snail(b, "gun", P, r, "armR", 6.6, stripes=3, n=170, m=44, tight=0.86, bump=0.24, skew=0.3)
    W_ = np.linalg.norm(MUZZLE - BUTT); rt = lambda x: np.interp(x / W_, np.linspace(0, 0.93, len(r)), r)
    def lip(a, c, l):                                                         # its opening: a along the shell, c round it from the front downward
        a, c, l = (np.ravel(np.asarray(q_, float)) for q_ in np.broadcast_arrays(a, c, l)); h = -c / 0.1; return BUTT + ax * a[:, None] + (fr * np.cos(h)[:, None] - up * np.sin(h)[:, None]) * (rt(a) * 0.985 + l)[:, None]
    q = math.radians(28); oval = lambda s_, g=1.0: [(0.15 + (math.cos(t) * 0.082 * s_ * math.cos(q) + math.sin(t) * 0.036 * s_ * g * math.sin(q)), -0.056 - (math.cos(t) * 0.082 * s_ * math.sin(q) - math.sin(t) * 0.036 * s_ * g * math.cos(q))) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    b.add("lip", cutout(lip, oval(1.0, 1.1), 0.009, 0.02, 0.016), "#94859C", "armR", fuse=False, surface="shell"); b.add("mouthhole", cutout(lip, oval(0.82), 0.012, 0.012, 0.016), "#2C2235", "armR", fuse=False, surface="skin")
    s = G(0.9); V, F = lathe(s, ax, [(0, 0), (0.045, 0), (0.044, 0.03), (0.0425, 0.075), (0.05, 0.088), (0.052, 0.108), (0.049, 0.114), (0.0385, 0.114), (0.037, 0.07), (0, 0.07)], seg=36)
    d = (V - s) @ ax; rr = np.linalg.norm(V - s - np.outer(d, ax), axis=1); C = tone(V, F, IRON); C[(rr < 0.0392) & (d > 0.03)] = srgb("#100D15"); b.add("barrel", (V, F), None, "armR", tint=C, fuse=False, surface="metal")
    # the second Shellder: a fat whorl with its eye of a spiral, and the spire below
    D = [W + (0.004, 0.006, 0.02), W + (-0.02, -0.025, -0.05), W + (-0.042, -0.046, -0.12), W + (-0.066, -0.066, -0.19), W + (-0.09, -0.084, -0.262)]
    snail(b, "small", D, (0.05, 0.08, 0.09, 0.084, 0.064, 0.05, 0.04, 0.028, 0.015, 0.002), "armL", 4.6, stripes=3, n=110, m=38, tight=1.6, bump=0.24, skew=0.3, hand=-1)
    n = unit(0.48, -0.86, 0.12); q = D[1] + (0.012, -0.002, -0.016) + n * 0.064; x = unit(*np.cross((0, 0, 1), n)); y = np.cross(n, x)
    V, F = lathe(q, n, [(0, 0.034), (0.024, 0.031), (0.043, 0.02), (0.053, 0.003), (0.05, -0.02), (0, -0.02)], seg=32); b.add("smalleye", (V, F), None, "armL", tint=tone(V, F, (GREY, PALE, PURPLE)), fuse=False, surface="shell")
    P = [q + n * (0.038 - 0.019 * (r_ / 0.046) ** 2) + (x * math.cos(g_) + y * math.sin(g_)) * r_ for g_, r_ in zip(np.linspace(1.2, 1.2 + 2 * math.pi * 2.1, 40), np.linspace(0.003, 0.046, 40))]
    b.add("smallcurl", outward(tube(P, np.linspace(0.0034, 0.0056, 40), seg=7, per=1)), DEEP, "armL", fuse=False, surface="shell")


def slowslinger(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); tree = b.skin(0.0094)
    add_face(b, tree); add_hat(b); add_tailring(b); add_gems(b, tree)
    def weigh(P, W, bi):                                                      # the neck passes from body to head by height alone behind, wholly the head's before
        h = smoothstep(0.62, 0.76, P[:, 2] - 0.12 * np.clip(P[:, 1] + 0.08, -0.2, 0.2) * 0) * (W[:, bi["body"]] + W[:, bi["head"]]); s = W[:, bi["body"]] + W[:, bi["head"]]; W[:, bi["head"]] = h; W[:, bi["body"]] = s - h; return W
    k.weigh = weigh; b.build(voxel=0.0094, smooth=5, band=0.006, wband=0.05)
    add_arms(b); ob = b.build(voxel=0.0105, smooth=4, band=0.006, wband=0.03, name="arms"); ease(ob, {"arm": 0.45})
    lid = [(-1.0, 0.24), (-0.4, 0.25), (0.3, 0.23), (1.0, 0.14), (0.93, -0.25), (0.6, -0.68), (0.05, -0.86), (-0.55, -0.72), (-0.93, -0.3)]
    ex.eyes_of(b, tree, HS(635, 204, 57), (0.83, -0.55, 0.06), (0.041, 0.042), lid, [([(u * 1.12, v * 1.2 - 0.12) for u, v in lid], BAG, None), (None, CREAM, None), (so.oval(0.3, 0.36, (-0.2, 0.14), n=18), "#241A2A", None)],
               INK, brow=(0.08, 0.3), line=0.2, rim=1.18)
    k.export(out)


if __name__ == "__main__":
    slowslinger(*args())
