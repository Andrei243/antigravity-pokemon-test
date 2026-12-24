# Golurk (No. 623) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/golurk.py -- <the export's Golurk.glb> <out.glb>
# From its two pictures: a suit of clay armour with something burning in it. Shoulders like cannonballs with a horn on each,
# fists as big as its chest, a skirt of plates over short piers of legs; a crack across the breast held shut by a strap and
# two bolts, and old signs that shine. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
TEAL, TEALLT, TEALDK, BLUE, BLUEDK, BRASS, BRASSLT, BRASSDK, GLOW, DARK, INK = "#7EB6BA", "#B0DADC", "#4E8488", "#3A7E9C", "#22546E", "#B8835A", "#DCA87A", "#7E5434", "#FCE28C", "#2A2E36", "#17131A"
B = L_.Short(285, 548, 0.0018, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def golurk(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=TEAL: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    c = lambda y, x=282, d=0.0: np.array(at(x, y, d)); lat = lambda n, x, y0, prof, col, bone, d=0.0, ax=UP, seg=48: J(n, lathe(c(y0, x, d), ax, [(0, 0)] + [(r * Q, (y0 - y) * Q) for r, y in prof] + [(0, (y0 - prof[-1][1]) * Q)], seg=seg), bone, col, "shell")
    A("barrel", ell(c(182), (107 * Q, 94 * Q, 98 * Q), sub=5)); A("neck", tube([c(100, 288), c(72, 290), c(60, 290)], [44 * Q, 33 * Q, 30 * Q], seg=36, per=8), "head", BLUE)
    lat("collar", 288, 100, [(66, 100), (70, 94), (62, 84), (44, 82)], TEALLT, "body"); lat("belt", 282, 266, [(94, 266), (102, 262), (110, 216), (104, 206), (90, 204)], TEAL, "body"); lat("skirt", 282, 350, [(98, 350), (106, 346), (106, 332), (88, 268), (80, 264)], TEAL, "body"); lat("under", 282, 352, [(94, 352), (94, 346)], DARK, "body")
    for i in range(12):
        a = i * math.pi / 6; v = E * math.cos(a) + N * math.sin(a); J(f"pleat{i}", tube([c(272) + v * 89.5 * Q, c(334) + v * 106.6 * Q], [0.0022, 0.0022], seg=6, per=4), "body", BLUEDK)
    stone(b, "knot", [c(y, 288 + x, z) for x, y, z in ((-14, 48, 0.02), (16, 48, 0.02), (-14, 48, -0.02), (16, 48, -0.02), (-24, 30, 0.018), (28, 30, 0.018), (-24, 30, -0.018), (28, 30, -0.018), (0, 34, 0.03), (2, 34, -0.03))], "head", BLUE, TEAL, BLUEDK)
    # shoulders with a horn each, arms, bracelets, fists
    for t, x, y, r, d, hx, hy in (("R", 414, 114, 68, 0.03, 478, 14), ("L", 158, 134, 60, -0.03, 108, 62)):
        w = 1 if t == "R" else -1; A("shoulder" + t, ell(c(y, x, d), (r * Q,) * 3, sub=5), "arm" + t); o = np.array(at(x + w * r * 0.42, y - r * 0.62, d)); p = np.array(at(hx, hy, d)); v = unit(*(p - o)); s = unit(*np.cross(v, N)); u = np.cross(s, v); stone(b, "horn" + t, [o + (s * math.cos(a) + u * math.sin(a)) * r * 0.58 * Q for a in np.linspace(0, 2 * math.pi, 7)[:-1]] + [p], "arm" + t, TEAL if t == "R" else BLUE, TEALLT, TEALDK)
    for t, U_, br, hd, FG in (("R", [(430, 170, 0.03), (450, 214, 0.04), (454, 262, 0.05)], (452, 216, 0.04, 66), (450, 302, 0.055), ((404, 368), (424, 384), (444, 386), (464, 382), (492, 340))), ("L", [(148, 178, -0.03), (124, 222, 0.0), (112, 260, 0.02)], (122, 238, 0.005, 60), (98, 312, 0.04), ((62, 372), (80, 388), (100, 390), (118, 384), (138, 344)))):
        A("arm" + t, T(U_, [36, 38, 48], 32), "arm" + t); v = unit(*(np.array(at(*U_[2])) - np.array(at(*U_[0])))); o = np.array(at(*br[:3])); R = br[3]; J("ring" + t, lathe(o - v * 26 * Q, v, [(0, 0), (R * 0.9 * Q, 0), (R * Q, 5 * Q), (R * 1.04 * Q, 25 * Q), (R * Q, 46 * Q), (R * 0.9 * Q, 52 * Q), (0, 52 * Q)], seg=44), "arm" + t, BRASS, "metal"); [J(f"groove{t}{i}", lathe(o + v * (z - 26) * Q, v, [(0, 0), (R * 1.052 * Q, 0), (R * 1.052 * Q, 2.2 * Q), (0, 2.2 * Q)], seg=44), "arm" + t, BRASSDK, "metal") for i, z in enumerate((17, 32))]
        A("fist" + t, ell(at(*hd), (56 * Q, 50 * Q, 54 * Q), sub=5), "arm" + t)
        for i, (x, y) in enumerate(FG):
            A(f"finger{t}{i}", T([(hd[0] + (x - hd[0]) * 0.7, hd[1] + 24, hd[2] + 0.055), ((hd[0] + (x - hd[0]) * 0.92), (hd[1] + y) / 2 + 14, hd[2] + 0.06), (x, y - 8, hd[2] + 0.04)], [15, 15, 12], 18), "arm" + t)
        p = np.array(at(hd[0] + (12 if t == "R" else -10), hd[1] - 36, hd[2] + (0.088 if t == "R" else 0.075))); n_ = unit(*(N * 0.8 + UP * 0.5 + E * (0.25 if t == "R" else -0.25))); s = unit(*(E * 0.9 - UP * (0.42 if t == "R" else -0.3))); s = unit(*(s - n_ * (s @ n_))); u = np.cross(n_, s); J("plate" + t, hull([p + s * a * 30 * Q + u * e * 30 * Q + n_ * z for a, e in ((1, 0.15), (0.15, 1), (-1, -0.15), (-0.15, -1)) for z in (-0.03, 0.006)], merge=1), "arm" + t, TEAL if t == "R" else BLUE, "shell"); k1 = [(-0.45, -0.45), (0.45, -0.45), (0.45, 0.4), (-0.4, 0.4), (-0.4, -0.12), (0.12, -0.12), (0.12, 0.1)]; J("sign" + t, tube([p + (s * a + u * e) * 30 * Q + n_ * 0.0085 for a, e in sharp(k1)], [0.0045] * 12, seg=8, per=2), "arm" + t, GLOW)
    # legs like piers, anklets, slabs of feet
    for t, x, fx, d, w in (("R", 356, 384, 0.02, 1), ("L", 220, 196, -0.02, -1)):
        A("leg" + t, T([(x, 336, d), (x + w * 2, 392, d), ((x + fx) / 2, 436, d), (fx - w * 6, 456, d)], [38, 30, 42, 46], 32), "leg" + t); o = c(500, fx - w * 8, d); lat("anklet" + t, fx - w * 8, 502, [(58, 502), (62, 498), (63, 474), (62, 452), (57, 448)], BRASS, "leg" + t, d); [lat(f"agroove{t}{i}", fx - w * 8, y + 2, [(63.6, y + 2), (63.6, y)], BRASSDK, "leg" + t, d) for i, y in enumerate((466, 482))]
        X0, X1 = (fx - 66, fx + 66) if w > 0 else (fx - 76, fx + 62); stone(b, "foot" + t, [np.array(at(x_, y, d)) + N * z for x_, y, z in ((X0 + 8, 504, 0.10), (X1 - 8, 504, 0.10), (X0 + 8, 504, -0.09), (X1 - 8, 504, -0.09), (X0, 516, 0.125), (X1, 516, 0.125), (X0, 547, 0.135), (X1, 547, 0.135), (X0, 516, -0.10), (X1, 516, -0.10), (X0, 547, -0.10), (X1, 547, -0.10))], "leg" + t, TEAL, TEALLT, TEALDK)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    BL = [(186, 148), (196, 116), (230, 92), (340, 90), (368, 110), (384, 146), (366, 160), (358, 182), (338, 178), (330, 200), (300, 194), (286, 206), (262, 196), (240, 206), (216, 190), (204, 170), (190, 172)]; b.paint(poly(BL, 0.0), BLUE, on=["barrel"]); b.paint(lambda P: (dep(P) < 0) * smoothstep(1.4, -1.4, X(P)[:, 1] - 176 - 10 * np.abs((X(P)[:, 0] / 18 % 1) * 2 - 1)), BLUE, on=["barrel"]); b.paint(lambda P: (X(P)[:, 0] < 142) * (X(P)[:, 1] < 160) * 1.0, BLUE, on=["shoulderL"]); b.paint(lambda P: 0.45 * smoothstep(0.03, -0.1, dep(P)), TEALDK, on=["shoulder", "arm", "fist", "leg"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    line("crack0", [tuple(p) for p in sharp([(182, 204), (194, 184), (188, 178), (206, 156)])], 0.0045, GLOW, "body"); line("crack1", [tuple(p) for p in sharp([(262, 128), (284, 116), (290, 124), (314, 108), (318, 116), (338, 106)])], 0.0045, GLOW, "body")
    for t, cx, cy, r in (("R", 410, 100, 28), ("L", 160, 138, 23)):
        P = [(cx + a * r, cy + e * r) for a, e in ((-0.9, 0.55), (-0.75, -0.7), (0.8, -0.85), (0.95, 0.35), (-0.25, 0.75), (-0.2, -0.05), (0.4, -0.15), (0.4, 0.2))]; line("glyph" + t, [tuple(p) for p in sharp(P)], 0.0042, GLOW, "arm" + t)
    p = [np.array(at(x, y, max(on(x, y), 0.1) + 0.006)) for x, y in ((220, 122), (258, 170))]; v = unit(*(p[1] - p[0])); n_ = unit(*(N - v * (N @ v))); s = np.cross(v, n_); O = [p[1] + (v * math.cos(a) + s * math.sin(a)) * 27 * Q for a in np.linspace(-math.pi / 2, math.pi / 2, 9)] + [p[0] - (v * math.cos(a) + s * math.sin(a)) * 27 * Q for a in np.linspace(-math.pi / 2, math.pi / 2, 9)]; J("strap", hull([o + n_ * z for o in O for z in (-0.04, 0.026)], merge=1), "body", BRASS, "metal")
    for i, o in enumerate(p):
        J(f"bolt{i}", lathe(o + n_ * 0.025, n_, [(0, 0), (12 * Q, 0), (12 * Q, 0.005), (10 * Q, 0.007), (0, 0.007)], seg=24), "body", BRASSLT, "metal"); J(f"slot{i}", hull([o + n_ * z + v * a * 8 * Q + s * e * 1.6 * Q for a in (-1, 1) for e in (-1, 1) for z in (0.030, 0.0335)], merge=1), "body", BRASSDK, "metal")
    b.build(voxel=0.0068, smooth=3, band=0.003, wband=0.03)
    from mathutils.bvhtree import BVHTree
    V, F, _ = k.surfaces[k.name]; tr = BVHTree.FromPolygons(V.tolist(), F); PL = []
    for x, n in ((302, unit(*(N * 0.92 + E * 0.38))), (276, unit(*(N * 0.92 - E * 0.38)))):
        h = tr.ray_cast(Vector(np.array(at(x, 68, 0.0)) + n * 0.4), Vector(-n))[0]; PL.append((np.array(h), n))
    from sculptkit import polygon
    def lay(state):
        for i, (p, n) in enumerate(PL):
            bars = {"Open": [(0, 0, 3.4, 11)] + ([(4.5, 8, 6.5, 3.2)] if i == 0 else []), "Shut": [(0, 4, 8, 2.6)], "Squeeze": [(0, 3, 8, 2.6), (0, -4, 6, 2.4)], "Fierce": [(0, 2, 8.5, 5)], "Smile": [(0, -3, 8, 3), ]}[state]
            x = unit(*np.cross(UP, n)); 
            for j, (u, v_, hw, hh) in enumerate(bars):
                sl = 0.45 if state == "Fierce" else 0.0; g_ = 1 if i == 0 else -1; k.decal(p + (x * u - UP * v_) * Q, n, (hw * 1.42 * Q, hh * 1.42 * Q), GLOW, eps=0.005 + 0.0008 * j, rings=6, segs=48, outline=polygon([(-0.7, -0.7), (0.7, -0.7), (0.7, 0.7 if g_ > 0 or not sl else 0.7 - 2 * sl * 0.7), (-0.7, 0.7 - (2 * sl * 0.7 if g_ > 0 else 0))]))
    k.eye_states(lay); k.export(out)


if __name__ == "__main__":
    golurk(*args())
