# Swampert (No. 260) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/swampert.py -- <the export's Swampert.glb> <out.glb>
# From its two pictures: a mud fish built like a wrestler, down on all fours and leaning at you. Shoulders wider than its hips, arms
# as thick as its neck planted apart, broad hands of three square fingers; a low wide head with its mouth open in a grin, two
# great dark fins that stand up from over the eyes, orange gills in three points at each cheek and orange pads on arms and
# thighs; a pale throat and belly, and behind it a tail that is one tall sail.
# The forms that borrow from Swampert read swampert_first.py, not this. For others: palm (a hand of square fingers), pad_on.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, boxy, inside, smoothstep, unit, srgb, outward, args, sibling

nk = sibling("nidoking"); ramp = nk.ramp
BLUE, BLUELT, BLUEDK, SEAM = "#3E9FDC", "#62BCF0", "#2877AE", "#1E4E70"
PALE, PALEDK, FIN, FINLT, FINLINE = "#D2D9E4", "#A5B0C2", "#4C6E86", "#62889F", "#31495C"
ORANGE, ORANGELT, ORANGEDK, MOUTH, TONGUE, INK = "#EE8C1E", "#F9A83A", "#BE6410", "#A83A48", "#EC8A8E", "#161A22"

HC = np.array([0, -0.235, 0.47]); HY, HZ, OPEN = HC[1] + 0.03, HC[2] - 0.035, 0.38
FORE = {"R": [(0.13, -0.1, 0.385), (0.2, -0.13, 0.3), (0.212, -0.175, 0.165), (0.21, -0.205, 0.06)], "L": [(0.13, -0.11, 0.385), (0.22, -0.165, 0.31), (0.246, -0.21, 0.175), (0.246, -0.235, 0.06)]}
HIND = {"R": [(0.11, 0.12, 0.23), (0.18, 0.105, 0.205), (0.222, 0.11, 0.11), (0.232, 0.1, 0.05)], "L": [(0.11, 0.1, 0.225), (0.185, 0.055, 0.19), (0.215, 0.035, 0.1), (0.225, 0.01, 0.05)]}


class Swamp(nk.Titan):
    hide = BLUE


def add_body(b):
    A = lambda n, s, bone="body", **kw: b.add(n, s, BLUE, bone, **kw)
    A("trunk", tube([(0, -0.16, 0.44), (0, -0.09, 0.39), (0, 0.0, 0.315), (0, 0.085, 0.26), (0, 0.15, 0.24)], [0.118, 0.16, 0.152, 0.134, 0.108], seg=34, per=8)); A("hump", ell((0, -0.05, 0.44), (0.14, 0.13, 0.1)))
    b.each("shoulder", lambda s: ell(np.array(FORE[s][0]) + (0.02, 0.0, 0.0), (0.09, 0.095, 0.098)), BLUE, "leg{s}"); b.each("arm", lambda s: tube(FORE[s], [0.085, 0.076, 0.069, 0.058], seg=24), BLUE, "leg{s}")
    b.each("thigh", lambda s: ell(np.array(HIND[s][1]) - (0.03, 0.0, -0.01), (0.092, 0.115, 0.098), rot=(0, 20, 0)), BLUE, "hind{s}"); b.each("shin", lambda s: tube(HIND[s], [0.09, 0.08, 0.06, 0.05], seg=20), BLUE, "hind{s}")
    A("root", tube([(0, 0.13, 0.25), (0.02, 0.2, 0.25), (0.045, 0.25, 0.25)], [0.09, 0.06, 0.035], seg=20), bone="tail")


def palm(b, name, e, out_, bone, size=1.0, colour=BLUE):
    """A broad hand flat on the ground: three square fingers fanned about the way out_ points."""
    e = np.array(e, float); a = math.atan2(out_[0], -out_[1]); z = size
    for i, q in enumerate((-0.6, 0.0, 0.6)):
        d = np.array([math.sin(a + q), -math.cos(a + q), 0]); L = (0.15 if i == 1 else 0.135) * z; P = [e + (0, 0, -0.008), e + d * L * 0.5 + (0, 0, -0.012 - e[2] * 0.25), e + d * L + (0, 0, 0.022 * z - e[2])]
        V, F = tube(P, [0.036 * z, 0.0285 * z, 0.0235 * z], seg=16, per=5); c = P[-1]; b.add(f"{name}{i}", (V, F), colour, bone); b.add(f"{name}tip{i}", ell(c, (0.0285 * z, 0.026 * z, 0.0215 * z), rot=(0, 0, math.degrees(a + q)), deform=boxy(3.0)), colour, bone)


def pad_on(b, tree, name, bone, o, n, up, half, stripes=2):
    """An orange pad on a limb: an oval cast along -n from o, swollen, with creases across."""
    n = unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); o = np.array(o, float); a = np.linspace(0, 2 * math.pi, 40, endpoint=False); O = [(math.cos(t) * half[0] * 1000, math.sin(t) * half[1] * 1000) for t in a]
    def at(u, v, l):
        u, v, l = (np.ravel(q) for q in np.broadcast_arrays(u, v, l)); P = []
        for p, q, h in zip(u / 1000, v / 1000, l):
            s = o + x * p + y * q; H, m = nk.hit(tree, s + n * 0.12, -n); P.append((H if H is not None else s) + n * h)
        return np.array(P)
    lines = [([(-half[0] * 900, k * half[1] * 420 - 6), (0, k * half[1] * 420 + 6), (half[0] * 900, k * half[1] * 420 - 6)], 4.0, ORANGEDK) for k in np.linspace(-1, 1, stripes)]
    (V, F), C = nk.fr.cushion(at, O, ORANGE, lines=lines, thick=0.0145, edge=0.002, round_=20.0, step=7.0); b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, surface="skin")


def add_head(b):
    A = lambda n, s, c=BLUE, **kw: b.add(n, s, c, "head", **kw)
    b.look((0, -0.16, 0.43), yaw=-6, pitch=2, size=1.12)
    A("skull", ell(HC + (0, 0.012, 0.006), (0.128, 0.122, 0.082), deform=boxy(2.2))); A("snout", ell(HC + (0, -0.072, -0.004), (0.094, 0.082, 0.056), deform=boxy(2.1))); A("jaw", ell(HC + (0, -0.036, -0.085), (0.118, 0.122, 0.052), rot=(12, 0, 0))); A("neck", ell(HC + (0, 0.1, -0.045), (0.12, 0.12, 0.105)))
    A("orbit", ell(HC + (0.056, -0.066, 0.034), (0.033, 0.038, 0.032)), mirror=True)
    A("brow", tube([HC + (0.02, -0.112, 0.036), HC + (0.056, -0.106, 0.064), HC + (0.092, -0.066, 0.074)], [0.012, 0.018, 0.013]), mirror=True)
    pale = lambda P: inside(P[:, 2] - (HZ + 0.004 - 0.4 * np.clip(HY - P[:, 1], 0, 1)), 0.0045) * (P[:, 1] < HC[1] + 0.06); b.paint(pale, PALE, on=["skull", "jaw", "neck"])
    w, f = 0.17, 0.28; b.gape("gape", hull([(s * w, HY + 0.003, HZ + 0.012 + z) for s in (1, -1) for z in (0.004, -0.006)] + [(s * w, HY - f, HZ - 0.02 + z) for s in (1, -1) for z in (0.0, -f * OPEN)] + [(0, HY - f, HZ - 0.02), (0, HY - f, HZ - 0.02 - f * OPEN)]), MOUTH)
    # the gills: a cushion of orange at the cheek and three points out of it
    for s, t in ((1, "R"), (-1, "L")):
        c = HC + (0.118 * s, 0.018, -0.026); L = [c + (0.004 * s, 0, 0.004)]; V, F = ell(c, (0.04, 0.058, 0.05)); b.add("gill" + t, (V, F), None, "head", tint=ramp((V[:, 2] - c[2]) / 0.05, [(-1, ORANGEDK), (0, ORANGE), (1, ORANGELT)]), fuse=False, surface="skin")
        for i, (d, L_, r) in enumerate((((1, 0.55, 0.28), 0.135, 0.028), ((1, 0.5, -0.12), 0.1, 0.021), ((0.9, 0.35, -0.55), 0.14, 0.03))):
            d = unit(d[0] * s, d[1], d[2]); p = c + d * 0.022; V, F = outward(tube([p, p + d * L_ * 0.5, p + d * L_], [r, r * 0.62, 0.002], seg=14, per=6)); b.add(f"point{t}{i}", (V, F), None, "head", tint=ramp((V - p) @ d / L_, [(0, ORANGE), (1, ORANGELT)]), fuse=False, surface="skin")
    HFIN = [(200, 296), (196, 262), (205, 230), (222, 206), (246, 194), (270, 193), (288, 200), (297, 222), (290, 238), (270, 256), (256, 280), (226, 300)]
    nk.dish(b, "fin", HFIN, [([(206, 288), (204, 262), (214, 234), (230, 214), (250, 203), (268, 202), (282, 210), (287, 222), (280, 234), (262, 252), (246, 276), (224, 292)], FIN)], 0.00235, (208, 300), HC + (0.048, -0.03, 0.05), (0.9, -0.25, 0.02), (-0.16, 0.34, 1), FINLT, FIN, cup=0.012, thick=0.0085, edge=0.004, centre=(246, 242))
    b.ahead()


def add_mouth(b, tree):
    b.add("tongue", ell(HC + (0, -0.068, -0.078), (0.082, 0.085, 0.022), rot=(16, 0, 0), sub=4), TONGUE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        p, n = nk.hit(tree, HC + (0.013 * s, -0.5, 0.0), (0, 1, 0)); b.add(f"nostril{s}", ell(p, (0.005, 0.004, 0.0035), sub=2), INK, "head", fuse=False)


SAIL = [(306, 344), (318, 296), (330, 244), (336, 224), (350, 228), (374, 244), (394, 272), (410, 312), (418, 352), (419, 398), (410, 432), (390, 456), (356, 468), (330, 464), (318, 440), (330, 400), (322, 368)]


def add_sail(b):
    """The tail: one tall fan, turned so that both cameras see it broad."""
    x, n = np.array([0.87, 0.49, 0]), np.array([0.49, -0.87, 0]); o = np.array([0.03, 0.205, 0.275]); q = 0.0021
    def at(u, v, l):
        u, v, l = (np.ravel(a) for a in np.broadcast_arrays(u, v, l)); return o + np.outer((u - 326) * q, x) + np.outer((372 - v) * q, (0, 0.0, 1.0)) + np.outer(l - 0.03 * np.clip((u - 326) / 90, 0, 1) ** 2, n)
    lines = [([(326, 380), (340, 318), (364, 246)], 3.4, FINLINE), ([(330, 380), (372, 364), (414, 344)], 3.4, FINLINE), ([(330, 392), (368, 424), (398, 446)], 3.4, FINLINE), ([(326, 396), (340, 434), (346, 462)], 3.4, FINLINE)]
    (V, F), C = nk.fr.cushion(at, SAIL, lambda P: ramp(np.clip((P[:, 1] - 224) / 240, 0, 1), [(0, FINLT), (0.5, FIN), (1, "#3E5C72")]), lines=lines, thick=0.011, edge=0.004, round_=14.0, step=8.0); b.add("sail", outward((V, F)), None, "tail", tint=C, fuse=False, surface="skin")


EYE = [(math.cos(a), min(math.sin(a), 0.42 + 0.42 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)]


def look(u, v):
    c = np.tile(srgb("#F2A124"), (len(u), 1)); c[np.hypot(u, v) < 0.62] = srgb("#FBC650"); c[np.hypot(u / 0.3, v / 0.56) < 1] = srgb(INK); c[np.hypot((u - 0.1) / 0.16, (v - 0.32) / 0.2) < 1] = 1.0
    return c


def swampert(src, out):
    k = Kit(src, coat="skin"); b = Swamp(k); add_body(b); add_head(b); add_sail(b)
    for s, t in ((1, "R"), (-1, "L")):
        f, h = np.array(FORE[t]), np.array(HIND[t]); palm(b, "hand" + t, f[-1] * (s, 1, 1), ((0.18 if t == "R" else 0.45) * s, -1), "leg" + t); palm(b, "foot" + t, h[-1] * (s, 1, 1), ((0.75 if t == "R" else 0.5) * s, -1), "hind" + t, size=0.9)
    b.paint(lambda P: 0.5 * smoothstep(0.2, 0.0, P[:, 2]), BLUEDK); b.paint(lambda P: 0.45 * smoothstep(0.3, 0.5, P[:, 2]), BLUELT)
    belly = lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 1], [-0.3, -0.2, 0.0, 0.2], [0.09, 0.1, 0.105, 0.06]), 0.005) * inside(P[:, 2] - np.interp(P[:, 1], [-0.3, -0.2, -0.13, 0.0, 0.15], [0.47, 0.42, 0.355, 0.26, 0.2]), 0.005); b.paint(belly, PALE, on=["trunk", "neck", "hump"]); b.paint(lambda P: 0.6 * belly(P) * smoothstep(0.3, 0.15, P[:, 2]), PALEDK, on=["trunk"])
    for s, t in ((1, "R"), (-1, "L")):
        S = lambda *v: np.array([v[0] * s, v[1], v[2]]); T = nk.rh.only(b, ("arm" + t, "shoulder" + t)); f = np.array(FORE[t]); m = (f[1] + f[2]) / 2 * (s, 1, 1); d = unit(*((f[1] - f[2]) * (s, 1, 1))); pad_on(b, T, "armpad" + t, "leg" + t, m, (S(0.75, -0.66, 0.2) if s > 0 else S(0.35, -0.9, 0.35)), d, (0.034, 0.072))
        T = nk.rh.only(b, ("thigh" + t, "shin" + t)); h = np.array(HIND[t]); m = (h[1] + h[2]) / 2 * (s, 1, 1); d = unit(*((h[1] - h[2]) * (s, 1, 1))); pad_on(b, T, "legpad" + t, "hind" + t, m, S(0.72, -0.5, 0.5), d, (0.033, 0.075))
    b.again(); add_mouth(b, nk.head_tree(b)); b.ahead(); b.form(voxel=0.0085, smooth=4, band=0.005, wband=0.035)
    b.again(); b.eyes(HC + (0.066, -0.1, 0.038), unit(0.5, -0.9, 0.18), (0.0215, 0.0225), EYE, look, "#4FAAE4", cut=(0.25, 0.45), shut=1.1, lw=0.22, rimwide=1.16)
    k.export(out)


if __name__ == "__main__":
    swampert(*args())
