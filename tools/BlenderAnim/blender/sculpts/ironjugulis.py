# Iron Jugulis (No. 993) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ironjugulis.py -- <the export's Iron Jugulis.glb> <out.glb>
# From its two pictures: a hydra off an assembly line. Three blue-screened heads in crests of magenta light, two of them its hands, a coat of
# black plate with a ragged collar, bands of pink round the belly, and six jointed black struts where wings should be. In
# the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLACK, BLACKLT, BLACKDK, GREY, BLUE, BLUELT, BLUEDK, PINK, PINKLT, PINKDK, INK = "#444046", "#6C6870", "#28252A", "#5E5C60", "#4A78B4", "#7CA6DA", "#2C4C7C", "#F23CC0", "#FC96E0", "#B01C88", "#17131A"
B = L_.Short(270, 540, 0.00180, 0.80); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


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


def ironjugulis(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", T([(196, 262, 0.03), (226, 310, 0.02), (260, 370, 0.0), (276, 410, 0.0)], [44, 72, 84, 62], 42)); A("neck", T([(204, 270, 0.03), (184, 230, 0.05), (160, 196, 0.06)], [36, 27, 26], 28), "head")
    def crest(n, c, d, R, tips, bone, w=0.30):
        """Blades of light standing round a head: c its middle, d the way it faces."""
        d = unit(*d); s = unit(*np.cross(d, UP)); t = np.cross(s, d)
        for i, (a, l) in enumerate(tips): v = s * math.cos(a) + t * math.sin(a); q = np.cross(d, v); p0 = c - d * R * 0.25 + v * R * 0.55; J(f"{n}{i}", hull([p0 + q * R * w * 1.5, p0 - q * R * w * 1.5, p0 + v * l * 0.45 + q * R * w * 1.35, p0 + v * l * 0.45 - q * R * w * 1.35, p0 + v * l - d * R * 0.35, p0 + v * l * 0.4 + d * R * 0.16, p0 + v * l * 0.4 - d * R * 0.22], merge=1), bone, PINK, "metal")
    def head(n, x, y, z, d, r, bone, fused):
        c = np.array(at(x, y, z)); d = unit(*d); s = unit(*np.cross(d, UP)); t = np.cross(s, d); pt = lambda a, u, v_: c + (d * a + s * u + t * v_) * r * Q; add_ = (lambda nm, sh: A(nm, sh, bone, BLUE)) if fused else (lambda nm, sh: J(nm, sh, bone, BLUE, "metal")); add_(n + "sk", ell(c, (r * 1.0 * Q,) * 3, sub=5)); add_(n + "up", tube([pt(0.3, 0, 0.12), pt(0.95, 0, 0.02), pt(1.42, 0, -0.06)], [0.80 * r * Q, 0.60 * r * Q, 0.34 * r * Q], seg=26, per=7)); add_(n + "lo", tube([pt(0.1, 0, -0.55), pt(0.7, 0, -0.72), pt(1.12, 0, -0.80)], [0.55 * r * Q, 0.40 * r * Q, 0.22 * r * Q], seg=22, per=7)); J(n + "maw", tube([pt(0.4, 0, -0.42), pt(1.0, 0, -0.44)], [0.42 * r * Q, 0.22 * r * Q], seg=18, per=5), bone, INK, "skin"); return c, d
    c0, d0 = head("h", 128, 206, 0.075, -E * 0.72 + N * 0.68, 38, "head", True); crest("cr", c0, d0, 60 * Q, [(a, l * Q) for a, l in ((3.30, 96), (2.72, 118), (2.10, 126), (1.56, 124), (1.02, 96), (0.40, 60), (-0.20, 46), (3.85, 60))], "head")
    c1, d1 = head("r", 362, 326, 0.115, N * 0.78 - UP * 0.50 + E * 0.25, 31, "armR", False); crest("rc", c1, d1, 48 * Q, [(i * 2 * math.pi / 9 + 0.2, (74 if i % 2 else 62) * Q) for i in range(9)], "armR"); c2, d2 = head("l", 62, 384, 0.10, -E * 0.62 + N * 0.55 + UP * 0.35, 25, "armL", False); crest("lc", c2, d2, 38 * Q, [(a, 66 * Q) for a in (0.7, 1.35, 2.0, 2.65, 3.3, 3.95)], "armL")
    [J(f"eyeh{i}", ell(c_ + (unit(*np.cross(d_, UP)) * s * 0.78 + np.array([0, 0, 1.0]) * 0.36 + d_ * 0.52) * r_ * Q, (7 * Q, 7 * Q, 6 * Q), sub=3), bn, INK, "skin") for i, (c_, d_, r_, s, bn) in enumerate(((c1, d1, 31, 1, "armR"), (c1, d1, 31, -1, "armR"), (c2, d2, 25, 1, "armL"), (c2, d2, 25, -1, "armL")))]
    # arms, the collar's rags
    seg_ = lambda n, L, R, bone, col=BLACK: [J(f"{n}{i}", T([L[i], L[i + 1]], [R[i], R[i] * 0.92], 20), bone, col, "metal") for i in range(len(L) - 1)]
    seg_("armr", [(286, 290, 0.055), (326, 300, 0.075), (352, 318, 0.095)], [17, 16], "armR"); seg_("arml", [(172, 372, 0.05), (160, 398, 0.07), (128, 408, 0.085), (96, 398, 0.092), (74, 388, 0.095)], [9, 15, 16, 15], "armL"); J("elb", hull([np.array(at(*p)) for p in ((168, 402, 0.06), (150, 396, 0.075), (150, 410, 0.075), (156, 402, 0.09), (156, 402, 0.05), (182, 366, 0.05))], merge=1), "armL", BLACK, "metal")
    o = np.array(at(214, 300, 0.022)); ax_ = unit(*(np.array(at(250, 372, 0.0)) - np.array(at(196, 258, 0.03)))); e1 = unit(*np.cross(ax_, N)); e2 = np.cross(ax_, e1)
    for i in range(12): a = i * math.pi / 6; v = e1 * math.cos(a) + e2 * math.sin(a); q = np.cross(ax_, v); l = 62 if i % 2 else 48; J(f"rag{i}", hull([o - ax_ * 30 * Q + v * 50 * Q + q * 15 * Q, o - ax_ * 30 * Q + v * 50 * Q - q * 15 * Q, o + v * 73 * Q + q * 19 * Q, o + v * 73 * Q - q * 19 * Q, o + ax_ * (l - 14) * Q + v * 90 * Q, o + v * 58 * Q, o - ax_ * 30 * Q + v * 36 * Q], merge=1), "body", BLACK, "metal")
    J("yoke", T([(188, 246, 0.04), (204, 276, 0.03), (218, 306, 0.02)], [36, 56, 70], 34), "body", BLACK, "metal"); [J(f"nring{i}", tube([np.array(at(x, y, z)) + (unit(*np.cross(unit(*(E * 0.5 - UP * 0.8)), N)) * math.cos(t) + N * math.sin(t)) * r * Q for t in np.linspace(0, 2 * math.pi, 33)], [3.4 * Q] * 33, seg=8, per=1), "head", BLACKLT, "metal") for i, (x, y, z, r) in enumerate(((172, 212, 0.055, 28), (182, 228, 0.05, 29), (192, 244, 0.045, 32)))]
    # six struts
    for s, d in ((1, 0.0), (-1, -0.10)):
        for i, L in enumerate(([(272, 232), (318, 122), (398, 58), (484, 44)], [(284, 240), (340, 176), (440, 156), (540, 184)], [(290, 248), (350, 226), (450, 232), (546, 300)])): D_ = [(x - 60 * (s < 0) - 24 * j * (s < 0), y + 6 * (s < 0), d - 0.03 - 0.022 * j * (1 if s < 0 else 0.4)) for j, (x, y) in enumerate(L)]; seg_(f"strut{s}{i}", D_, [11, 10, 8], "wing" + ("L" if s > 0 else "R")); J(f"tip{s}{i}", T([D_[3], (D_[3][0] + 12, D_[3][1] + (6 if i else -4), D_[3][2])], [7, 0.9], 12), "wing" + ("L" if s > 0 else "R"), BLACK, "metal")
    # legs, the tail's segments
    for t, L, w, bn in (("L", [(366, 350, 0.05), (380, 400, 0.055), (392, 466, 0.045)], 22, "legL"), ("R", [(206, 408, 0.05), (222, 440, 0.055), (240, 466, 0.05)], 27, "legR")): V, F = T([L[0], L[1], ((L[1][0] + L[2][0]) / 2, (L[1][1] + L[2][1]) / 2, L[1][2]), L[2]], [w * 0.8, w, w * 0.9, 3], 24); J("fin" + t, (V, F), bn, BLUE, "metal")
    A("hip", ell(at(330, 330, 0.02), (52 * Q, 44 * Q, 58 * Q), sub=5), "body", BLUE)
    for i, (x, y, u, v, r, c) in enumerate(((318, 404, 330, 440, 17, BLUE), (331, 444, 328, 476, 14, BLUE), (327, 480, 318, 520, 11, BLACK))): J(f"tail{i}", T([(x, y, 0.02), (u, v, 0.022)], [r, r * 0.8] if i < 2 else [r, 0.9], 20), "tail", c, "metal"); i < 2 and J(f"tailp{i}", T([(x - 5, y, 0.032), (u - 4, v, 0.032)], [r * 0.72, r * 0.6], 16), "tail", PINK, "metal")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    t_ = lambda P: ((P - o) @ ax_) / Q; a_ = lambda P: np.arctan2((P - o) @ N, (P - o) @ e1); 
    band = lambda P, x0, x1: smoothstep(-1.3, 1.3, X(P)[:, 0] + 0.30 * (X(P)[:, 1] - 380) - x0) * smoothstep(1.3, -1.3, X(P)[:, 0] + 0.30 * (X(P)[:, 1] - 380) - x1) * (X(P)[:, 1] > 300); b.paint(lambda P: band(P, 186, 200), PINK, on=["body"]); b.paint(lambda P: band(P, 200, 252), GREY, on=["body"]); [b.paint(lambda P, x=x: band(P, x, x + 3), BLACKDK, on=["body"]) for x in (214, 230)]; b.paint(lambda P: band(P, 252, 280), PINK, on=["body", "hip"]); b.paint(lambda P: band(P, 280, 500), BLUE, on=["body", "hip"]); b.paint(lambda P: band(P, 0, 186), BLUE, on=["body"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    b.build(voxel=0.0062, smooth=4, band=0.0028, wband=0.030)
    sd = unit(*np.cross(d0, UP)); EYE = [(-0.95, 0.0), (-0.4, 0.62), (0.4, 0.80), (0.95, 0.35), (0.75, -0.45), (0.0, -0.78), (-0.65, -0.55)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u + 0.02) / 0.42, (v - 0.02) / 0.40); c[q < 1] = srgb(PINK); return c
    L_.eyes(b, k, B, [(c0 + (d0 * 0.45 + UP * 0.42) * 38 * Q, sd * s * 0.80 + d0 * 0.42 + UP * 0.40) for s in ((1, -1) if sd @ N > 0 else (-1, 1))], (0.026, 0.023), EYE, look, BLUELT, rimwide=1.0, cut=(0.2, 0.25), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    ironjugulis(*args())
