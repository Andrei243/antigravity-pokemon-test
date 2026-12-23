# Zoromirage (ours, No. 2571, from Zoroark) sculpted on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/zoromirage.py -- <the export's Zoromirage.glb> <out.glb>
# From its drawing: Zoroark grown lean and tall under a storm of a mane: charcoal, sweeping back from the crown and
# parting in nine great locks that turn wine-red and are each bound near the end by a teal bead, a red tuft below it: one
# down each side of the breast, one flung out on -X, the rest falling behind and to +X. A narrow fox's face, wine above
# and grey below, with burning teal eyes and a small teal mark on the brow; tall dark ears; a grey breast and belly, dark
# limbs with drawn marks, red hands and feet with dark claws. Kept of Zoroark: the mane as the largest mass, the teal bead,
# the hunch, the claws. The drawn haze about it is left out: it is no part of the creature.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, hull, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

ph = sibling("pharaurum"); Bird, ramp, cutout, tone, cast_on, eyes5, tress, hand = ph.Bird, ph.ramp, ph.cutout, ph.tone, ph.cast_on, ph.eyes5, ph.tress, ph.hand

COAT, COAT2, BELLY = "#2E3038", "#23232B", "#555860"
MANE, MANEDARK, MANELIT = "#3C4049", "#24242C", "#565A66"
WINE, WINEDARK, WINELIT = "#4E2134", "#301422", "#6E3046"
MARK, TEAL, GLOW = "#5C5268", "#1FA698", "#6CF4E4"
CLAW = ("#26222E", "#4A4456", "#141018")


def rope(b, name, pts, wide, bone, red=(0.5, 0.78), f=0.72, ridges=5, twist=0.5, seed=0.0, streak=None, tip=None):
    """A great lock: a flattened rope of a few broad strands, dark in its furrows, charcoal turning to wine along it."""
    n, na = 26, 30; L = spline(pts, n=n); T, A, B = frames(L, face=(0.35, -0.7, 0.5)); t = np.linspace(0, 1, n); w = np.maximum(np.interp(t, np.linspace(0, 1, len(wide)), wide) * np.sqrt(np.clip(t / 0.13, 0.004, 1)), 0.0012)
    a = np.linspace(0, 2 * math.pi, na, endpoint=False); ph_ = ridges * a[None] + twist * 2 * math.pi * t[:, None] + 0.7 * np.sin(2 * a[None] + 4 * t[:, None] + seed) + seed
    r = np.abs(np.cos(ph_ / 2)) ** 0.7; g = (w[:, None] * (0.84 + 0.18 * r))[..., None]
    V = (L[:, None] + A[:, None] * np.cos(a)[None, :, None] * g + B[:, None] * np.sin(a)[None, :, None] * g * f).reshape(-1, 3)
    F = [[i * na + j, i * na + (j + 1) % na, i * na + na + (j + 1) % na, i * na + na + j] for i in range(n - 1) for j in range(na)] + [list(range(na))[::-1], [(n - 1) * na + j for j in range(na)]]
    k = r.ravel(); q = np.repeat(t, na); m = smoothstep(red[0], red[1], q + 0.09 * (k - 0.6) + 0.04 * np.sin(np.tile(a, n) * 3 + seed))[:, None]
    C = ramp(k, [(0.15, MANEDARK), (0.55, MANE), (0.9, MANE), (1, MANELIT)]) * (1 - m) + ramp(k, [(0.15, WINEDARK), (0.6, WINE), (1, WINELIT)]) * m
    if streak:                                                                # slim drawn strokes lying along the lock
        for j, (c, t0, t1, a0) in enumerate(streak):
            P, N = [], []
            for u in np.linspace(t0, t1, 7):
                i = u * (n - 1); i0 = int(i); a_ = a0 + 0.5 * math.sin(u * 11); o = A[i0] * math.cos(a_) + B[i0] * math.sin(a_) * f; P.append(L[i0] + (L[min(i0 + 1, n - 1)] - L[i0]) * (i - i0) + o * np.interp(i, np.arange(n), w) * 0.985); N.append(o)
            S_ = ph.lick(P, [0.001, 0.0045, 0.007, 0.0078, 0.0066, 0.004, 0.001], unit(*N[3]), 0.55); b.add(f"{name}s{j}", S_, c, bone, fuse=False, surface="hair")
    b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, surface="hair")
    return L


def bead(b, name, p, d, r, bone, L=0.1, curl=0.0):
    """The teal bead that binds a lock, with a gleam on it, and the tuft of wine-red hair below."""
    p, d = np.array(p, float), unit(*d); V, F = ell(p, (r, r, r), sub=3); n = (V - p) / r
    c = ramp(n @ unit(0.3, -0.5, 0.8), [(-1, "#0F5F62"), (-0.1, "#1B968C"), (0.55, "#2CC4B0"), (0.86, "#58DCCB"), (0.95, "#D8FFF8")])
    b.add(name, (V, F), None, bone, tint=c, fuse=False, surface="shell")
    x = unit(*np.cross(d, (0.52, -0.85, 0.17))); u = np.cross(x, d); s = p + d * r * 0.5
    for i, (o, l, w, sd) in enumerate(((0.0, 1.0, 1.0, curl), (0.55, 0.78, 0.72, curl + 0.16), (-0.55, 0.7, 0.72, curl - 0.16))):
        tress(b, f"{name}t{i}", s + x * o * r * 0.5, unit(*(d + x * o * 0.28)), L * l, r * 2.3 * w, u, bone, tones=(WINEDARK, WINE, WINELIT), bend=0.7, flick=0.12, thick=0.7, side=sd)


# the nine: (name, bone, points, widths, bead's radius, tuft's length, its curl)
LOCKS = [("breastR", "head", [(0.075, -0.055, 0.73), (0.098, -0.105, 0.665), (0.09, -0.135, 0.59), (0.075, -0.14, 0.535)], [0.03, 0.036, 0.031, 0.015], 0.0185, 0.075, 0.1),
         ("breastL", "head", [(-0.075, -0.055, 0.73), (-0.1, -0.1, 0.67), (-0.095, -0.13, 0.61), (-0.082, -0.135, 0.565)], [0.03, 0.035, 0.03, 0.015], 0.0185, 0.075, -0.1),
         ("flung", "tail", [(-0.09, 0.02, 0.77), (-0.19, 0.03, 0.7), (-0.275, -0.015, 0.565), (-0.345, -0.055, 0.44)], [0.06, 0.062, 0.05, 0.019], 0.024, 0.11, 0.18),
         ("high", "tail", [(0.04, 0.05, 0.835), (0.15, 0.1, 0.825), (0.255, 0.13, 0.755), (0.335, 0.13, 0.715)], [0.06, 0.066, 0.05, 0.019], 0.024, 0.105, -0.16),
         ("wide", "tail", [(0.09, 0.05, 0.79), (0.2, 0.09, 0.71), (0.29, 0.11, 0.575), (0.335, 0.11, 0.465)], [0.065, 0.075, 0.062, 0.02], 0.024, 0.115, 0.14),
         ("fall", "tail", [(0.08, 0.08, 0.76), (0.165, 0.13, 0.62), (0.225, 0.14, 0.46), (0.245, 0.135, 0.345)], [0.07, 0.08, 0.068, 0.021], 0.0245, 0.12, -0.12),
         ("near", "tail", [(0.1, 0.04, 0.71), (0.148, 0.07, 0.58), (0.168, 0.08, 0.435), (0.165, 0.075, 0.315)], [0.055, 0.064, 0.058, 0.02], 0.0235, 0.11, 0.12),
         ("backL", "tail", [(-0.07, 0.1, 0.77), (-0.15, 0.155, 0.62), (-0.2, 0.165, 0.44), (-0.205, 0.155, 0.32)], [0.075, 0.082, 0.07, 0.021], 0.0245, 0.12, 0.14),
         ("low", "tail", [(0.0, 0.14, 0.74), (-0.01, 0.215, 0.55), (-0.03, 0.225, 0.36), (-0.045, 0.205, 0.235)], [0.075, 0.084, 0.068, 0.02], 0.0245, 0.115, -0.16)]


def add_mane(b):
    # the mass the locks spring from, a mesh of its own
    b.add("crown", ell((0, 0.005, 0.765), (0.1, 0.115, 0.09)), MANE, "tail", surface="hair")
    b.add("nape", ell((0, 0.07, 0.68), (0.145, 0.105, 0.13)), MANE, "tail", surface="hair")
    b.add("fallmass", ell((0, 0.105, 0.52), (0.135, 0.085, 0.17)), MANEDARK, "tail", surface="hair")
    b.add("skirt", ell((0, 0.115, 0.40), (0.11, 0.06, 0.12)), WINEDARK, "tail", surface="hair")
    for i, (name, bone, P, w, r, L, c) in enumerate(LOCKS):
        st = [("#1E8078", 0.4, 0.66, 1.1), (MARK, 0.2, 0.45, 2.2), ("#1E8078", 0.42, 0.66, 4.2), (MARK, 0.22, 0.5, 5.2)] if i > 1 else None
        P = [np.array(p) for p in P]; rope(b, "lock" + name, P, w, bone, red=(0.42, 0.72) if i > 1 else (0.3, 0.6), seed=i * 1.3, streak=st)
        d = unit(*(P[-1] - P[-2])); d = unit(*(d * 0.6 + np.array([0, 0, -0.55]))); bead(b, "bead" + name, P[-1] + d * r * 0.55, d, r, bone, L, c)
    # locks with no bead: two flicks over the brow, one that curls up behind, and shorter ones to fill the sweep
    for i, (P, w, red) in enumerate((([(0.012, -0.03, 0.8), (0.03, -0.012, 0.86), (0.052, 0.012, 0.88), (0.062, 0.02, 0.92)], [0.045, 0.04, 0.02, 0.001], (2, 3)), ([(-0.045, -0.035, 0.79), (-0.062, -0.022, 0.845), (-0.064, -0.012, 0.862), (-0.056, -0.012, 0.888)], [0.036, 0.03, 0.015, 0.001], (2, 3)),
                                     ([(0.01, 0.06, 0.82), (0.1, 0.12, 0.86), (0.19, 0.155, 0.83), (0.27, 0.165, 0.865)], [0.06, 0.056, 0.036, 0.001], (0.5, 0.75)), ([(-0.04, 0.03, 0.82), (-0.12, 0.08, 0.79), (-0.2, 0.1, 0.69), (-0.25, 0.09, 0.6)], [0.06, 0.066, 0.045, 0.002], (0.6, 0.85)),
                                     ([(0.02, 0.09, 0.8), (0.07, 0.19, 0.7), (0.1, 0.225, 0.52), (0.115, 0.215, 0.36)], [0.07, 0.075, 0.06, 0.002], (0.55, 0.8)), ([(-0.03, 0.09, 0.8), (-0.08, 0.19, 0.68), (-0.115, 0.215, 0.5), (-0.125, 0.2, 0.35)], [0.07, 0.072, 0.056, 0.002], (0.55, 0.8)), ([(-0.08, 0.02, 0.72), (-0.135, 0.06, 0.58), (-0.145, 0.07, 0.42), (-0.135, 0.06, 0.3)], [0.05, 0.056, 0.045, 0.002], (0.45, 0.75)))):
        rope(b, f"free{i}", P, w, "tail", red=red, seed=i * 2.1 + 0.6)
    b.build(name="mane", voxel=0.012, smooth=4, band=0.02)


def add_body(b):
    lean = (-14, 0, 0)
    b.add("chest", ell((0, -0.045, 0.56), (0.09, 0.068, 0.085), rot=lean), BELLY, "body")
    b.add("ribs", ell((0, -0.03, 0.495), (0.074, 0.058, 0.075), rot=lean), BELLY, "body")
    b.add("waist", ell((0, -0.012, 0.425), (0.062, 0.05, 0.07)), BELLY, "body")
    b.add("hips", ell((0, 0.005, 0.365), (0.08, 0.06, 0.06)), BELLY, "body")
    b.add("neck", tube([(0, -0.04, 0.6), (0, -0.07, 0.64), (0, -0.095, 0.665)], [0.066, 0.058, 0.055]), BELLY, "head")
    b.add("thigh", ell((0.086, -0.012, 0.31), (0.051, 0.063, 0.095), rot=(20, 6, 0)), COAT, "leg{s}", mirror=True)
    K, HK, BL = np.array([0.11, -0.062, 0.24]), np.array([0.128, 0.04, 0.135]), np.array([0.135, -0.018, 0.036])
    b.add("shin", tube([(0.095, -0.035, 0.3), K, (K + HK) / 2 + (0, 0.006, 0), HK], [0.052, 0.043, 0.034, 0.028]), COAT, "leg{s}", mirror=True)
    b.add("foot", tube([HK, (HK + BL) / 2 + (0, 0.004, 0), BL], [0.0275, 0.026, 0.032]), COAT, "leg{s}", mirror=True)
    b.add("paw", ell(BL + (0, -0.03, -0.008), (0.042, 0.05, 0.026)), WINE, "leg{s}", mirror=True)
    wob = lambda P: 0.008 * np.abs(np.sin(P[:, 2] * 62 + 0.6)) + 0.004 * np.sin(P[:, 2] * 140)
    # wine down the flanks, charcoal behind; the feet red to the hock
    b.paint(lambda P: inside(0.052 + 0.1 * np.clip(P[:, 2] - 0.44, 0, 0.12) - np.abs(P[:, 0]) + wob(P), 0.004) * (P[:, 2] < 0.62), WINE, on=["chest", "ribs", "waist", "hips"])
    b.paint(lambda P: inside(0.012 - P[:, 1] + 0.004 * np.sin(P[:, 2] * 90), 0.006), COAT, on=["chest", "ribs", "waist", "hips", "neck"])
    b.paint(lambda P: inside(P[:, 2] - 0.088 + 0.016 * np.sin(P[:, 0] * 160 + P[:, 1] * 90), 0.005), WINE, on=["foot", "shin"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.062 + 0.25 * np.clip(0.36 - P[:, 2], 0, 0.2) + wob(P) * 0.8, 0.004) * (P[:, 1] < 0.0) * (P[:, 2] > 0.26), BELLY, on=["thigh"])
    tree = b.skin(0.0078, 4)
    for j, dx in enumerate((-0.028, -0.0095, 0.0095, 0.028)):
        p = BL + (dx, -0.07 + 0.35 * abs(dx), -0.012); d = unit(dx * 5, -1, -0.35); b.add(f"toe{j}", ell(p, (0.0125, 0.02, 0.0145), sub=2), WINE, "leg{s}", fuse=False, mirror=True)
        V, F = outward(tube([p + d * 0.008 + (0, 0, 0.003), p + d * 0.032 + (0, 0, 0.004), p + d * 0.05 - (0, 0, 0.004)], [0.0095, 0.0075, 0.001], seg=7, per=3)); b.add(f"toeclaw{j}", (V, F), None, "leg{s}", tint=tone(V, F, CLAW), fuse=False, mirror=True, surface="shell")
    # a drawn curl on each thigh, tufts at the shoulder, the hip and the hock, a ruffle down the breast
    T = cast_on(tree, (0.8, -0.6, 0.05), o=(0.115, -0.03, 0.31))
    Q = np.array([(-0.012, -0.05), (0.012, -0.03), (0.02, 0.0), (0.008, 0.026), (-0.014, 0.024), (-0.018, 0.004), (-0.004, -0.004)]); L = spline(np.c_[Q, np.zeros(7)], n=26)[:, :2]; tg = np.gradient(L, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); N = np.stack([-tg[:, 1], tg[:, 0]], 1) * (np.interp(np.linspace(0, 1, 26), [0, 0.35, 0.8, 1], [0.0012, 0.0062, 0.005, 0.0015]))[:, None]
    b.add("curl", cutout(T, [tuple(q) for q in np.vstack([L + N, (L - N)[::-1]])], 0.0035, 0.006, 0.012), MARK, "leg{s}", fuse=False, mirror=True)
    for i, (p, d, l, w, up, c, bn) in enumerate((((0.105, -0.045, 0.61), (0.75, 0.1, -0.75), 0.1, 0.058, (0.6, -0.6, 0.5), WINE, "body"), ((0.115, -0.02, 0.6), (0.9, 0.3, -0.5), 0.09, 0.055, (0.5, -0.2, 0.8), WINE, "body"), ((0.128, 0.046, 0.15), (0.1, 0.8, -0.5), 0.05, 0.034, (0, 1, 0.4), COAT, "leg{s}"), ((0.12, -0.04, 0.225), (0.3, 0.7, -0.6), 0.06, 0.036, (1, 0, 0.2), COAT, "leg{s}"), ((0.02, -0.112, 0.6), (-0.15, -0.15, -1), 0.08, 0.036, (0, -1, 0), "#666973", "body"), ((0.035, -0.098, 0.545), (-0.2, -0.05, -1), 0.07, 0.032, (0.3, -1, 0), "#666973", "body"), ((0.07, -0.05, 0.42), (0.2, -0.1, -1), 0.08, 0.036, (1, -0.4, 0), WINE, "body"))):
        tress(b, f"tuft{i}", p, d, l, w, up, bn, tones=(c, c, WINELIT if c == WINE else c), bend=0.5, flick=0.16, thick=0.5, mirror=True) if False else _tuft(b, f"tuft{i}", p, d, l, w, up, bn, c)
    # the tail of its own, small behind so great a mane
    P = [(0, 0.05, 0.37), (0.02, 0.12, 0.3), (0.075, 0.2, 0.215), (0.15, 0.25, 0.165), (0.215, 0.265, 0.17)]
    rope(b, "brush", P, [0.034, 0.05, 0.062, 0.045, 0.002], "body", red=(0.62, 0.95), seed=3.0)


def _tuft(b, name, p, d, L, w, up, bone, c):
    om = sibling_omen
    om.tress(b, name, p, d, L, w, up, bone, tones=(c, c, WINELIT if c == WINE else c), bend=0.5, flick=0.16, thick=0.5, mirror=True)


sibling_omen = sibling("omenblade")


def add_arms(b):
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); bn = f"arm{side}"; SH, EL, WR = np.array([0.098, -0.035, 0.585]) * m, np.array([0.158, -0.03, 0.478]) * m, np.array([0.168, -0.115, 0.385]) * m
        b.add(f"upper{side}", tube([SH, (SH + EL) / 2 + (0.006 * s, 0, 0), EL], [0.044, 0.039, 0.035]), COAT, bn); b.add(f"fore{side}", tube([EL, (EL + WR) / 2 + (0.008 * s, 0, 0), WR], [0.035, 0.039, 0.028]), COAT, bn)
    b.paint(lambda P: inside(P[:, 2] - 0.408 + 0.35 * (P[:, 1] + 0.1) + 0.008 * np.sin(P[:, 0] * 200), 0.005), WINE)
    tree = b.skin(0.0078, 3)
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); bn = f"arm{side}"; EL, WR = np.array([0.158, -0.03, 0.478]) * m, np.array([0.168, -0.115, 0.385]) * m; d = unit(*(WR - EL))
        hand(b, "hand" + side, bn, WR + d * 0.008, (0.02 * s, -0.45, -1), (-0.75 * s, 0.45, 0), 0.1, s, (0.5, 0.42, 0.5, 0.65), (WINE, WINE), CLAW, 0.34)
        # drawn chevrons down the forearm
        A = cast_on(tree, (0.85 * s, -0.5, 0.35), up=-d, o=(EL + WR) / 2)
        for i, h in enumerate((0.034, 0.012, -0.012)):
            O = [(-0.02, h - 0.012), (0.0, h + 0.004), (0.02, h - 0.012), (0.02, h - 0.004), (0.0, h + 0.0145), (-0.02, h - 0.004)]; b.add(f"mark{side}{i}", cutout(A, O, 0.003, 0.005, 0.014), MARK, bn, fuse=False)
        sibling_omen.tress(b, f"eltuft{side}", EL + np.array([0.012, 0.018, 0.012]) * m, np.array([0.3, 0.75, 0.35]) * m, 0.062, 0.04, np.array([0.3, 0.3, 1]), bn, tones=(COAT, COAT, COAT2), flick=0.12)
        sibling_omen.tress(b, f"eltuftb{side}", EL + np.array([0.014, 0.016, -0.008]) * m, np.array([0.35, 0.85, -0.2]) * m, 0.052, 0.036, np.array([0.3, 0.3, 1]), bn, tones=(COAT, COAT, COAT2), flick=0.12)
    b.build(name="arms", voxel=0.0078, smooth=3, wband=0.02)


H = np.array([0, -0.118, 0.69])


def add_head(b):
    def cheeky(V):
        V = V.copy(); t = np.clip(-V[:, 1], 0, 1); V[:, 0] *= 1 - 0.32 * t; V[:, 2] *= 1 - 0.12 * t; return V
    b.add("skull", ell(H, (0.078, 0.078, 0.066), deform=cheeky), WINE, "head")
    b.add("muzzle", tube([H + (0, -0.04, -0.018), H + (0, -0.095, -0.036), H + (0, -0.145, -0.05)], [0.045, 0.031, 0.0195]), WINE, "head")
    b.add("jaw", tube([H + (0, -0.02, -0.045), H + (0, -0.08, -0.056), H + (0, -0.125, -0.062)], [0.036, 0.024, 0.0145]), BELLY, "head")
    b.add("cheek", ell(H + (0.05, 0.0, -0.028), (0.032, 0.045, 0.032)), BELLY, "head", mirror=True)
    line = lambda P: H[2] - 0.022 + 0.3 * (P[:, 1] - H[1] + 0.05) + 0.28 * np.abs(P[:, 0])
    b.paint(lambda P: inside(P[:, 2] - np.minimum(line(P), H[2] - 0.0155), 0.0035), "#5E616A")
    b.paint(lambda P: inside(H[1] + 0.02 - P[:, 1], 0.01), COAT)
    tree = b.skin(0.0056, 3)
    b.add("nose", ell(H + (0, -0.16, -0.042), (0.0145, 0.012, 0.0115), sub=3), "#15131A", "head", fuse=False, surface="shell")
    F_ = cast_on(tree, (0, -0.72, 0.7), o=H + (0, -0.05, 0.035))
    b.add("brand", cutout(F_, [(0, 0.032), (0.0095, 0.008), (0, -0.016), (-0.0095, 0.008)], 0.0035, 0.006, 0.012), TEAL, "head", fuse=False, surface="shell")
    for s in (1, -1):
        A = cast_on(tree, (0.9 * s, -0.42, 0.0), o=H + (0, -0.05, 0))
        def stroke(name, L, w, c, lift=0.0032):
            L = spline(np.c_[np.array(L, float), np.zeros(len(L))], n=14)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * np.interp(np.linspace(0, 1, 14), np.linspace(0, 1, len(w)), w)[:, None]
            b.add(f"{name}{s}", cutout(A, [tuple(q) for q in np.vstack([L + N, (L - N)[::-1]]) * (s, 1)], lift, 0.005, 0.012), c, "head", fuse=False)
        stroke("smile", [(-0.088, -0.052), (-0.05, -0.05), (-0.015, -0.046), (0.012, -0.034), (0.022, -0.022)], [0.0016, 0.0032, 0.0034, 0.003, 0.001], "#17141C")
        E = cast_on(tree, (0.62 * s, -0.78, 0.1), o=H + (0.04 * s, -0.05, 0.008))
        b.add(f"flick{s}", cutout(E, [(x * s, z) for x, z in ((0.0, 0.0265), (0.016, 0.0305), (0.04, 0.043), (0.026, 0.024), (0.014, 0.0225))], 0.0035, 0.005, 0.012), TEAL, "head", fuse=False)
        # fur off the cheeks, in two points
        for i, (p, d, L, c) in enumerate((((0.066, 0.0, -0.022), (0.8, 0.55, -0.35), 0.075, "#5E616A"), ((0.056, -0.002, -0.05), (0.6, 0.5, -0.75), 0.07, "#4A4D56"), ((0.068, 0.002, 0.008), (0.85, 0.6, 0.05), 0.07, WINE))):
            sibling_omen.tress(b, f"cheekfur{s}{i}", H + np.array(p) * (s, 1, 1), np.array(d) * (s, 1, 1), L, 0.042, (0.5 * s, -0.8, 0.3), "head", tones=(c, c, c), flick=0.08, thick=0.5)
        # tall ears, wine at the root and near black to the tip, cupped, with a grey lining
        bn = "earR" if s > 0 else "earL"; R, M, Tt = H + np.array([0.044 * s, 0.018, 0.04]), H + np.array([0.066 * s, 0.028, 0.105]), H + np.array([0.082 * s, 0.045, 0.185]); face = unit(0.42 * s, -0.9, 0.1)
        V, F = blade([R, (R + M) / 2 + (0.004 * s, 0, 0), M, (M + Tt) / 2 + (0.002 * s, 0, 0), Tt], [0.034, 0.037, 0.031, 0.018, 0.0015], face, 0.4); V, F = outward((V, F))
        b.add(f"ear{s}", (V, F), None, bn, tint=ramp((V[:, 2] - R[2]) / 0.145, [(0.1, WINE), (0.38, WINE), (0.55, "#26242E"), (1, "#1E1D26")]), fuse=False)
        V, F = blade([R + face * 0.0125 + (0.002 * s, 0, 0.018), M + face * 0.0095 - (0, 0, 0.012), M + face * 0.007 + (Tt - M) * 0.45], [0.018, 0.0205, 0.002], face, 0.32); b.add(f"lining{s}", outward((V, F)), "#6A5F70", bn, fuse=False)
    b.build(name="face", voxel=0.0056, smooth=3, band=0.005)
    n = unit(0.6, -0.86, 0.12); p = H + (0.0415, -0.048, 0.006)
    return [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)]


def look(u, v):
    c = np.tile(srgb("#2CC8B8"), (len(u), 1)); return c


def glass(u, v):
    c = ramp(np.hypot(u, v * 1.3), [(0, "#C6FFF6"), (0.4, "#7CF6E6"), (1, "#34D8C6")])
    return np.where((np.abs(u + 0.08) < 0.13)[:, None], srgb("#0E3C44"), c)


def zoromirage(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.03)
    add_arms(b); add_mane(b)
    places = add_head(b)
    O = [(-1.0, -0.72), (-0.5, -0.1), (0.1, 0.32), (0.62, 0.66), (1.0, 0.86), (0.9, 0.2), (0.5, -0.42), (0.0, -0.74), (-0.55, -0.88)]
    eyes5(b, "face", places, (0.029, 0.0215), O, look, WINE, "#7CF6E6", rim="#17101A", rimwide=1.3, glass=glass, glow=GLOW, cut=(0.1, 0.62), shut=1.05, lw=0.2, gfine=0.24)
    k.export(out)


if __name__ == "__main__":
    zoromirage(*args())
