# Diancie (No. 719) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/diancie.py -- <the export's Diancie.glb> <out.glb>
# From its two pictures: a jewel that is a princess. A round cut diamond for a brow with four great crystals raised behind it, long ones
# swept down like hair, a slate face with red eyes, sleeves and a scalloped bodice of white, and all of it standing in the
# rock it came from. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
PINK, PINKLT, PINKDK, SLATE, SLATELT, SLATEDK, ROCK, ROCKLT, ROCKDK, WHITE, WHITEDK, GOLD, GOLDDK, RED, REDDK, INK = "#EE9EC6", "#FCD6E8", "#C9659A", "#84829C", "#A9A7BE", "#5C5A72", "#9A95B0", "#C4BFD4", "#66617C", "#FAFAFD", "#C8CADA", "#F4E2A0", "#C4A95A", "#D8434E", "#8E2230", "#17131A"
B = L_.Short(280, 492, 0.0020, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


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


def crystal(p, q, r, n=6, wide=0.62, tip=0.24):
    """A crystal from p to its point q, widest wide of the way along."""
    p, q = np.array(p), np.array(q); d = q - p; L = np.linalg.norm(d); d = d / L; s = unit(*np.cross(d, N)); t = np.cross(d, s); R = lambda f, w: [p + d * L * f + (s * math.cos(a) + t * math.sin(a) * 0.72) * r * Q * w for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    return R(0, 0.35) + R(wide, 1.0) + [q]


def diancie(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=SLATE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("head", ell(at(275, 200, 0.0), (50 * Q, 47 * Q, 46 * Q), sub=5), "head"); A("torso", T([(272, 246, 0.0), (270, 280, 0.0), (270, 320, 0.0)], [24, 27, 34], 32), c=WHITE); G = lambda n, p, q, r, bone="head", w=0.62, nn=6, base=PINK: stone(b, n, crystal(at(*p), at(*q), r, nn, w), bone, base, PINKLT, PINKDK, 2)
    for i, (p, q, r, w) in enumerate((((262, 172, -0.03), (246, 66, -0.04), 26, 0.55), ((294, 172, -0.03), (346, 72, -0.04), 27, 0.55), ((236, 184, -0.03), (196, 122, -0.05), 24, 0.6), ((312, 184, -0.03), (396, 116, -0.05), 29, 0.62), ((278, 176, -0.08), (292, 90, -0.13), 26, 0.55))): G(f"crown{i}", p, q, r, w=w)
    G("tailR", (312, 214, -0.045), (456, 316, -0.03), 24, w=0.86); G("tailL", (238, 218, -0.045), (106, 290, -0.03), 24, w=0.84); G("tailRb", (300, 222, -0.08), (392, 330, -0.12), 20, w=0.84); G("tailLb", (250, 222, -0.08), (176, 316, -0.12), 20, w=0.84)
    # the round diamond, its table and its facets
    o = np.array(at(278, 150, 0.018)); d = unit(*(N * 0.9 + UP * 0.42)); s = unit(*np.cross(UP, d)); u = np.cross(d, s); ring = lambda r, z, n, q=0.0: [o + (s * math.cos(a) + u * math.sin(a)) * r * Q + d * z * Q for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]; stone(b, "diamond", ring(50, 4, 12) + ring(47, 18, 12, 0.26) + ring(36, 32, 8) + ring(24, 40, 8, 0.39) + ring(40, -24, 12), "head", PINK, PINKLT, PINKDK, 1); J("table", hull(ring(20, 38, 8, 0.39) + ring(20, 42, 8, 0.39), merge=1), "head", PINKLT, "shell")
    [J(f"ear{t}", T([(x, y, 0.0), ((x + p) / 2, (y + q) / 2 + 3, -0.004), (p, q, -0.006)], [18, 15, 1], 20), "head", SLATE, "skin") for t, x, y, p, q in (("L", 242, 184, 208, 150), ("R", 312, 184, 362, 154))]; J("nose", hull([np.array(at(276 + x, y, 0.086 + z)) for x, y, z in ((-14, 190, 0.0), (14, 190, 0.0), (0, 204, 0.004), (0, 182, 0.0), (0, 192, 0.012), (0, 192, -0.03))], merge=2), "head", GOLD, "shell")
    # the collar of gold, the gem at the throat, sleeves, bodice
    [J(f"collar{t}", T([(274, 262, 0.052), (274 + 26 * w, 256, 0.045), (274 + 36 * w, 236, 0.012), (274 + 24 * w, 226, -0.02)], [11, 13, 12, 7], 22), "body", GOLD, "shell") for t, w in (("L", -1), ("R", 1))]; stone(b, "gem", [np.array(at(x, y, d_)) for x, y, d_ in ((278, 236, 0.062), (258, 254, 0.066), (300, 254, 0.066), (280, 292, 0.068), (279, 252, 0.092), (279, 252, 0.03))], "body", PINK, PINKLT, PINKDK, 1)
    for t, w, L in (("L", -1, [(252, 262, 0.0), (222, 266, 0.015), (190, 262, 0.03)]), ("R", 1, [(292, 262, 0.0), (330, 272, 0.015), (368, 276, 0.03)])): J("sleeve" + t, T(L, [13, 16, 20], 24), "arm" + t, WHITE, "cloth"); x, y, z = L[2]; J("hand" + t, T([(x - 4 * w, y, z), (x + 12 * w, y - 3, z), (x + 24 * w, y - 8, z)], [11, 9, 1], 18), "arm" + t, SLATE, "skin"); J("handb" + t, T([(x + 4 * w, y + 4, z), (x + 14 * w, y + 8, z + 0.006), (x + 22 * w, y + 8, z + 0.006)], [7, 6, 0.9], 14), "arm" + t, SLATE, "skin")
    n_ = 72; V, F = [], []; pr = [(26, 288, 0.0), (44, 306, 0.0), (64, 326, 0.3), (76, 344, 1.0), (72, 349, 1.0), (40, 330, 0.3)]; ph = np.linspace(0, 2 * math.pi, n_ + 1)[:-1]
    for r, y, k_ in pr: V += [np.array(at(270, y + 9 * k_ * abs(math.sin(a * 4.5)), 0.0)) + (E * math.cos(a) + N * math.sin(a) * 0.86) * (r + 3 * k_ * abs(math.sin(a * 4.5))) * Q for a in ph]
    F = [[i * n_ + j, i * n_ + (j + 1) % n_, (i + 1) * n_ + (j + 1) % n_, (i + 1) * n_ + j] for i in range(5) for j in range(n_)] + [list(range(n_))[::-1], [5 * n_ + j for j in range(n_)]]; J("bodice", (np.array(V), F), "body", WHITE, "cloth")
    # the rock, a vein of crystal broken out of it
    RK = [(202, 340, 0.0), (216, 336, 0.056), (264, 336, 0.072), (314, 340, 0.05), (330, 352, 0.0), (216, 338, -0.062), (268, 336, -0.080), (312, 342, -0.055), (174, 350, 0.02), (180, 392, 0.075), (190, 402, -0.07), (232, 366, 0.128), (292, 362, 0.122), (328, 402, 0.045), (330, 384, -0.06), (262, 396, -0.13), (236, 420, 0.105), (292, 432, 0.075), (300, 430, -0.06), (206, 440, 0.03), (218, 446, -0.05), (218, 490, 0.012), (240, 484, -0.025), (256, 468, 0.035)]; stone(b, "rock", [np.array(at(*p)) for p in RK], "body", ROCK, ROCKLT, ROCKDK, 4)
    [stone(b, f"vein{i}", [np.array(at(*p)) for p in P], "body", PINK, PINKLT, PINKDK, 2) for i, P in enumerate(([(322, 344, 0.055), (334, 384, 0.075), (320, 412, 0.09), (290, 400, 0.128), (296, 366, 0.125), (314, 380, 0.128), (300, 390, 0.03)], [(290, 398, 0.10), (316, 410, 0.095), (302, 440, 0.095), (284, 452, 0.09), (270, 420, 0.108), (292, 424, 0.122), (290, 420, 0.03)]))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.4 * smoothstep(218, 246, X(P)[:, 1]), SLATEDK, on=["head"]); b.paint(lambda P: 0.35 * smoothstep(0.02, -0.08, dep(P)), SLATEDK, on=["head"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    Z.seams(k, tree, [[(264, 226), (270, 230), (276, 228), (283, 230), (290, 225)]], 0.0, "head", 0.0026)
    b.build(voxel=0.0058, smooth=4, band=0.003, wband=0.03)
    EYE = [(-0.9, 0.05), (-0.45, 0.5), (0.2, 0.9), (0.75, 0.95), (0.95, 0.3), (0.85, -0.45), (0.35, -0.95), (-0.3, -0.95), (-0.75, -0.55)]
    def look(u, v):
        q = np.hypot(u, v); c = np.tile(srgb(RED), (len(u), 1)); c[np.hypot((u + 0.02) / 0.52, (v + 0.05) / 0.66) < 1] = srgb("#F6C8D8"); c[np.hypot((u + 0.02) / 0.27, (v + 0.05) / 0.48) < 1] = srgb(REDDK); c[np.hypot(u + 0.25, v - 0.38) < 0.17] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(295, 208, 0.0), N * 0.96 + E * 0.25), (at(255, 208, 0.0), N * 0.96 - E * 0.25)], (0.031, 0.038), EYE, look, SLATE, rimwide=1.08, cut=(0.25, 0.3), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    diancie(*args())
