# Articuno sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/articuno.py -- <the export's Articuno.glb> <out.glb>
# Traced from its drawing: an upright blue bird with a small head, a crest of three deep blue blades that spring from the
# beak and cut the brown eyes, a short grey beak, a shield of white down hung on the breast and ending in a point, wings
# thrown up whose long strap feathers part at their ends, thin grey legs, and the deep blue ribbon of a tail that runs out
# to its left, turns over on itself and comes back under it to a point.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

pt = sibling("pidgeotto"); pg = sibling("pidgey"); gr, Bird, ramp, vane, plume, lock = pg.gr, pg.Bird, pg.ramp, pg.vane, pg.plume, pg.lock
cast_on = sibling("pharaurum").cast_on
ease = sibling("aurelias").ease

BLUE, BLUEDK, BLUELT, SKY = "#5FA6D2", "#3F80B4", "#86C0E2", "#A3D2EA"
DEEP, DEEPDK, DEEPLT = "#1F7CAE", "#155A88", "#3C9FCB"
WHITE, WHITEDK, GREY, GREYDK, CLAW = "#C6D6E0", "#A3BFD0", "#8D8686", "#6C6668", "#B9B4B2"
Q = 0.0026                                                          # the drawing's pixel
H, HR = np.array([0, -0.04, 0.888]), np.array([0.073, 0.08, 0.073])
DE = unit(0.74, -0.66, 0.05)


def add_body(b):
    b.add("breast", ell((0, -0.04, 0.69), (0.1, 0.1, 0.14), rot=(-8, 0, 0)), BLUE, "body")
    b.add("trunk", ell((0, 0.012, 0.625), (0.096, 0.1, 0.13), rot=(-16, 0, 0)), BLUE, "body")
    b.add("belly", ell((0, 0.0, 0.575), (0.09, 0.092, 0.09)), BLUE, "body")
    b.add("rump", ell((0, 0.075, 0.555), (0.06, 0.07, 0.055), rot=(-20, 0, 0)), BLUE, "body")
    b.add("neck", tube([(0, -0.02, 0.76), (0, -0.026, 0.83), H + (0, 0.006, -0.005)], [0.078, 0.064, 0.066]), BLUE, "head")
    b.add("head", ell(H, HR), BLUE, "head")
    b.paint(lambda P: 0.55 * smoothstep(0.02, 0.1, P[:, 1]), BLUEDK, on=["trunk", "breast", "rump", "neck"])
    b.paint(lambda P: 0.45 * np.exp(-((P[:, 2] - 0.85) / 0.05) ** 2) * inside(P[:, 1] + 0.03, 0.05), BLUELT)


BIB = [(0, 0.822), (0.014, 0.8), (0.024, 0.818), (0.036, 0.79), (0.05, 0.8), (0.06, 0.765), (0.078, 0.735), (0.087, 0.69), (0.086, 0.64), (0.078, 0.6), (0.069, 0.606), (0.056, 0.556), (0.046, 0.57), (0.03, 0.52), (0.018, 0.536), (0.0, 0.482)]


def paint_bib(b):
    # painted, not laid on: a loose shield of down was inked in specks all over
    O = [(1.12 * x, z) for x, z in BIB]; O = O + [(-x, z) for x, z in O[-2:0:-1]]
    b.paint(lambda P: pt.poly(P[:, 0], P[:, 2], O, 0.004) * inside(P[:, 1] + 0.012, 0.006), WHITE)
    b.paint(lambda P: 0.6 * pt.poly(P[:, 0], P[:, 2], O, 0.004) * inside(P[:, 1] + 0.012, 0.006) * inside(P[:, 2] - 0.6, 0.06), WHITEDK)


def add_head(b):
    pg.beak(b, H + (0, -0.07, -0.012), size=0.86, gape=17, tip="#989092", low=GREYDK, root=GREYDK, shine="#B0A8A9", mouth="#7C4450", tongue="#C9848F", nose="#55504F")
    st, sd = [(0, DEEPDK), (0.25, DEEP), (0.7, DEEPLT), (1, DEEP)], [(0, DEEPDK), (0.3, DEEP), (0.75, "#3493C2"), (1, DEEPDK)]
    W = [0.006, 0.024, 0.036, 0.03, 0.014, 0.0006]
    plume(b, "crest", [H + np.array(p) for p in ((0, -0.086, 0.016), (0.0, -0.062, 0.07), (0.006, -0.012, 0.112), (0.02, 0.045, 0.15), (0.04, 0.1, 0.19))], np.array([0.007, 0.028, 0.04, 0.026, 0.0006]), st, "head", (0.62, -0.5, 0.5), thick=0.036, n=22, dark=0.2, surface="shell")
    plume(b, "side", [H + np.array(p) for p in ((0.008, -0.084, 0.006), (0.048, -0.066, 0.038), (0.082, -0.012, 0.058), (0.114, 0.062, 0.074), (0.146, 0.132, 0.1))], [0.006, 0.025, 0.036, 0.023, 0.0006], sd, "head", (0.8, -0.3, 0.55), thick=0.034, n=22, dark=0.2, mirror=True, surface="shell")


# the wing, in the drawing's pixels from the shoulder (195, 215): its arm and each feather from root to tip
ARM = [(178, 232), (205, 196), (228, 150), (250, 98), (300, 64), (352, 38)]
TIPS = [(372, 30), (368, 58), (361, 86), (352, 113), (341, 140), (328, 167), (312, 193), (294, 217), (274, 236), (252, 250), (230, 258)]
ROOTS = [(292, 74), (280, 84), (268, 95), (258, 107), (250, 121), (243, 136), (236, 151), (228, 166), (219, 181), (209, 194), (199, 205)]


class Wing:
    SH, EX, EZ = np.array([0.075, 0.012, 0.735]), unit(0.955, 0.295, 0), np.array([0, 0, 1.0])

    def __init__(self, b):
        self.b, self.n = b, np.cross(self.EX, self.EZ)

    def at(self, X, Y, off=0.0):
        a, z = (X - 195) * Q, (215 - Y) * Q
        return self.SH + self.EX * a + self.EZ * z + self.n * (off + 0.05 * math.sin(min(max(a / 0.4, 0), 1) * math.pi))

    def feather(self, name, r, t, w, stops, back, off, thick=0.018, bow=0.06):
        r, t = np.array(r, float), np.array(t, float); d = t - r; s = np.array([-d[1], d[0]]); f = np.array([0, 0.2, 0.45, 0.7, 0.86, 0.95, 1.0])
        L = [self.at(*(r + d * q - s * bow * 4 * q * (1 - q) * 0.5), off) for q in f]
        W = np.array([0.55, 0.8, 0.95, 1.0, 0.95, 0.72, 0.18]) * w * Q
        s, f, g, e = vane(L, W, W * 0.96, self.n, thick, 8)
        C = np.where((e > 0)[:, None], ramp(f, stops), ramp(f, back)) * (1 - 0.15 * (g > 0.5) - 0.05 * (g == 0))[:, None]
        self.b.add(name, s, None, "wing{s}", tint=C, fuse=False, mirror=True)


def add_wings(b):
    w = Wing(b); b.add("arm", tube([w.at(*p) for p in ARM], [0.055, 0.042, 0.034, 0.027, 0.018, 0.008]), BLUE, "wing{s}", mirror=True)
    for i, (r, t) in enumerate(zip(ROOTS, TIPS)):
        w.feather(f"strap{i}", r, t, 11.6, [(0, BLUEDK), (0.4, BLUE), (0.75, BLUELT), (1, SKY)], [(0, BLUEDK), (0.5, "#4F97C8"), (1, BLUELT)], -0.0016 * i)
    for sg in (1, -1):
        for i in range(8):
            t = i / 7; j = t * 10; k0 = int(min(j, 9)); f = j - k0; r = np.array(ROOTS[k0]) * (1 - f) + np.array(ROOTS[k0 + 1]) * f; q = np.array(TIPS[k0]) * (1 - f) + np.array(TIPS[k0 + 1]) * f
            r0 = r + (r - q) * 0.12; w.feather(f"cover{i}{sg}", r0, r0 + (q - r0) * (0.5 + 0.08 * t), 14.5, [(0, BLUE), (0.6, BLUELT), (1, "#92C8E6")], [(0, BLUEDK), (0.6, BLUE), (1, "#6AAEDA")], (0.019 + 0.001 * (i % 2)) * sg)


# the ribbon: its middle line in a plane broad to both cameras (out, up, toward), its half width and how far it is turned over
RIGHT, TOWARD = unit(0.86, 0.51, 0), unit(0.51, -0.86, 0)
LINE = [(0.0, 0.535, 0.0, 0.026, 0), (0.1, 0.525, -0.01, 0.036, 0), (0.22, 0.575, -0.03, 0.046, -8), (0.34, 0.628, -0.045, 0.052, -14), (0.435, 0.61, -0.03, 0.055, -38), (0.475, 0.525, 0.01, 0.055, -62), (0.44, 0.42, 0.05, 0.054, -48),
        (0.345, 0.335, 0.08, 0.052, -20), (0.22, 0.3, 0.09, 0.047, -4), (0.09, 0.3, 0.085, 0.038, 4), (-0.02, 0.275, 0.07, 0.026, 6), (-0.085, 0.215, 0.055, 0.001, 8)]


def add_tail(b):
    A = np.array(LINE) * (1.16, 1, 1.1, 1.2, 1); n = 66; t = np.linspace(0, 1, n)
    S = spline(A[:, :3], n=n); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A[:, :3], axis=0), axis=1))]); c /= c[-1]
    P = np.array([0, 0.085, 0.0]) + RIGHT * S[:, :1] + np.array([0, 0, 1.0]) * S[:, 1:2] + TOWARD * S[:, 2:3]
    w, tw = np.interp(t, c, A[:, 3]), np.radians(np.interp(t, c, A[:, 4]))
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); side = np.cross(np.tile(TOWARD, (n, 1)), T); side /= np.linalg.norm(side, axis=1, keepdims=True); face = np.cross(T, side)
    E = side * np.cos(tw)[:, None] + face * np.sin(tw)[:, None]; N = np.cross(T, E)
    v = np.array([-1, -0.72, -0.36, -0.3, 0.0, 0.3, 0.36, 0.72, 1.0]); m = len(v); th = 0.0075 * (1 - 0.55 * np.abs(v) ** 3)
    top = P[:, None] + E[:, None] * (v * w[:, None])[..., None] + N[:, None] * th[None, :, None] * np.minimum(1, w / 0.02)[:, None, None]; low = top - 2 * N[:, None] * th[None, :, None] * np.minimum(1, w / 0.02)[:, None, None]
    V = np.concatenate([top.reshape(-1, 3), low.reshape(-1, 3)]); o = n * m; F = []
    for i in range(n - 1):
        for j in range(m - 1):
            a = i * m + j; F += [[a, a + 1, a + m + 1, a + m], [o + a, o + a + m, o + a + m + 1, o + a + 1]]
        for j in (0, m - 1):
            a = i * m + j; q = [a, a + m, o + a + m, o + a]; F.append(q if j == 0 else q[::-1])
    for i in (0, n - 1):
        for j in range(m - 1):
            a = i * m + j; q = [a, o + a, o + a + 1, a + 1]; F.append(q if i == 0 else q[::-1])
    u = np.repeat(t, m); vv = np.tile(v, n); crease = np.isin(np.round(np.abs(vv), 2), (0.3, 0.36))
    front = ramp(u, [(0, DEEPDK), (0.15, DEEP), (0.4, DEEPLT), (0.6, DEEP), (0.85, DEEPLT), (1, DEEP)]) * (1 - 0.3 * crease - 0.12 * (vv < -0.5))[:, None]
    back = ramp(u, [(0, DEEPDK), (0.3, "#1B6A9A"), (0.55, DEEPDK), (0.8, "#1B6A9A"), (1, DEEPDK)]) * (1 - 0.3 * crease)[:, None]
    b.add("ribbon", outward((V, F)), None, "tail", tint=np.concatenate([front, back]), fuse=False)
    for i, (x, d) in enumerate(((0.0, (0.2, 1, -0.5)), (0.03, (0.75, 0.9, -0.25)), (-0.03, (-0.35, 0.9, -0.6)), (0.012, (0.55, 1, 0.1)))):
        b.add(f"cover{i}", lock((x, 0.09, 0.565 - 0.012 * i), d, 0.12, 0.05, 0.024, up=(0.3, 0.3, 0.9), flick=0.05), (BLUE, BLUEDK)[i % 2], "body", fuse=False)


def articuno(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    gr.legs(b, (BLUE, BLUELT, BLUEDK), GREY, CLAW, hip=(0.055, 0.01, 0.525), knee=(0.062, 0.03, 0.41), foot=(0.074, -0.02, 0.25), r=0.0185, toes=0.092, thigh=0.052, cuff=7)
    tree = b.skin(0.0085, 4)
    paint_bib(b); add_head(b); add_wings(b); add_tail(b)
    b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.035)
    pg.ease_wings(k, 0.5); ease(k.ob, {"tail": 0.45})
    pg.lay_eyes(b, on_ell(H, HR, DE)[0], DE, (0.034, 0.026), outline=[(-1.0, -0.12), (-0.4, 0.28), (0.3, 0.66), (0.98, 0.92), (0.98, 0.2), (0.62, -0.62), (0.1, -0.9), (-0.5, -0.76), (-0.9, -0.42)], pupil=(0.24, 0.4, (-0.1, -0.12)), iris=("#7C4E30", 0.44, 0.7), ink="#14283A", brow=(0.05, 0.45))
    k.export(out)


if __name__ == "__main__":
    articuno(*args())
