# Accelgor (No. 617) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/accelgor.py -- <the export's Accelgor.glb> <out.glb>
# From its two pictures: a ninja who left his armour for speed. A pink helm of a head coiled at the back, banded in green and marked
# with a black star, a scowl in a black mask, and the rest of it wound in blue cloth with two scarves flying. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
PINK, PINKLT, PINKDK, GREEN, GREENDK, BLUE, BLUELT, BLUEDK, BLACK, WHITE, INK = "#EA7288", "#F8A8B4", "#AE4860", "#8AD47E", "#569A50", "#6E88AE", "#9CB4D2", "#46597C", "#2E2A34", "#FAFAF8", "#17131A"
B = L_.Short(340, 548, 0.0019, 0.88); Q = B.q; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0]); at = lambda x, y, d: B.at(x, y, d + (0.25 * B.k * (330 - x) * B.q if x < 330 else 0.0))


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



def accelgor(src, out):
    k = Kit(src, coat="cloth"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", T([(318, 268, 0.0), (366, 348, 0.0), (418, 410, 0.0), (460, 478, 0.0), (484, 520, 0.0)], [54, 62, 58, 42, 26], 44)); A("collar", T([(312, 244, 0.0), (358, 322, 0.0), (414, 372, 0.0)], [48, 52, 42], 38)); A("head", ell(at(424, 204, 0.0), (92 * Q, 84 * Q, 104 * Q), sub=5), "head", PINK); A("crown", ell(at(392, 178, 0.0), (72 * Q, 66 * Q, 66 * Q), sub=5), "head", PINK); A("snout", ell(at(466, 276, 0.03), (56 * Q, 62 * Q, 46 * Q), sub=5), "head", PINK)
    # the coil at the back of its head
    a = np.linspace(-0.5, 2 * math.pi * 1.35, 36); [J(f"coil{z}", tube([np.array(at(346 - q * math.cos(t), 178 - q * math.sin(t), z * (0.058 + 0.0009 * i))) for i, (q, t) in enumerate(zip(np.linspace(27, 5, 36), a))], np.linspace(31, 10, 36) * Q, seg=26, per=2), "head", PINK, "shell") for z in (1, -1)]
    J("nub", ell(at(506, 296, 0.09), (17 * Q, 17 * Q, 15 * Q), sub=4), "head", PINK, "shell"); J("lip", T([(430, 316, 0.105), (458, 324, 0.128), (488, 318, 0.10)], [8, 12, 9], 20), "head", PINK, "shell")
    # crossed arms of cloth, points of the collar
    A("armR", T([(344, 322, 0.085), (388, 372, 0.13), (442, 378, 0.145), (484, 360, 0.11)], [28, 30, 29, 25], 28), "armR"); A("armL", T([(482, 350, 0.0), (494, 374, 0.05), (464, 394, 0.10)], [26, 26, 24], 26), "armL")
    for i, (p, q, r, d) in enumerate((((300, 256), (236, 208), 24, 0.045), ((318, 246), (274, 216), 22, 0.0), ((336, 238), (322, 216), 18, 0.05), ((300, 256), (244, 214), 22, -0.05), ((330, 270), (286, 244), 24, -0.09), ((360, 262), (346, 230), 20, -0.08))):
        J(f"point{i}", T([(*p, d), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d), (*q, d)], [r, r * 0.6, 0.8], 18), "body", BLUE, "cloth")
    # the scarves, the torn foot
    pad(b, B, "scarfa", [(318, 290), (290, 288), (250, 296), (206, 290), (160, 262), (120, 224), (84, 208), (62, 206), (76, 226), (70, 236), (92, 246), (106, 262), (140, 290), (180, 312), (222, 322), (262, 316), (300, 318)], lambda u, v: -0.03 - 0.0006 * (330 - u) + 0.012 * np.sin(u / 36.0), BLUE, "body", thick=0.022, fields=[([(60, 204), (120, 226), (160, 264), (150, 276), (110, 244), (72, 226)], BLUELT)]); pad(b, B, "scarfb", [(320, 300), (290, 312), (250, 312), (200, 300), (150, 288), (96, 278), (50, 280), (72, 296), (68, 306), (100, 318), (120, 328), (170, 344), (220, 352), (262, 350), (280, 330), (310, 322)], lambda u, v: 0.02 - 0.0004 * (330 - u) + 0.012 * np.sin(u / 30.0 + 2), BLUE, "body", thick=0.022, fields=[([(50, 280), (150, 288), (200, 300), (190, 312), (120, 300), (72, 296)], BLUEDK)])
    A("foot", T([(486, 524, 0.0), (440, 526, 0.0), (398, 514, 0.0)], [25, 25, 21], 26), "legL"); [J(f"rag{i}", T([(408, 514, z * 0.5), ((408 + x) / 2 - 4, (514 + y) / 2, z), (x, y, z)], [16, 12, 0.8], 16), "legL", BLUE, "cloth") for i, (x, y, z) in enumerate(((346, 494, 0.02), (366, 462, 0.0), (388, 474, 0.03), (350, 520, 0.03), (374, 540, 0.02), (356, 506, -0.03), (380, 470, -0.03)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HD = ["head", "crown", "snout"]; b.paint(lambda P: 0.45 * smoothstep(0.02, -0.14, dep(P)), BLUEDK, on=["body", "collar"]); b.paint(lambda P: 0.35 * smoothstep(0.02, -0.14, dep(P)), PINKDK, on=HD)
    b.paint(lambda P: smoothstep(1.2, -1.2, U.apart(X(P), [(330, 122), (352, 108), (398, 136), (430, 182), (446, 238), (444, 290), (416, 288), (416, 240), (402, 192), (376, 154), (350, 134)])), GREEN, on=HD); b.paint(poly([(478, 160), (486, 206), (518, 216), (490, 224), (490, 268), (474, 230), (446, 214), (472, 206)], 0.0, 1.1), BLACK, on=HD); b.paint(lambda P: smoothstep(1.2, -1.2, U.apart(X(P), [(364, 226), (392, 262), (420, 262), (446, 284), (484, 286), (520, 300), (520, 308), (470, 302), (430, 306), (402, 306), (388, 290)])), BLACK, on=HD)
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    for i, L in enumerate(([(338, 370), (352, 376), (356, 368), (378, 376), (384, 368), (420, 376), (424, 368), (446, 374), (450, 366), (490, 364)], [(382, 428), (396, 434), (400, 426), (426, 434), (430, 426), (456, 430), (460, 422), (498, 424)], [(414, 480), (428, 486), (432, 478), (454, 484), (458, 476), (510, 472)], [(336, 318), (352, 312), (348, 326), (366, 322), (362, 340), (380, 340)])):
        line(f"wrap{i}", [tuple(p) for p in sharp(L)], 0.0032, BLUEDK, "body")
    b.build(voxel=0.007, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-1.0, -0.4), (0.0, 0.15), (0.9, 0.75), (0.95, 0.0), (0.5, -0.75), (-0.2, -0.9), (-0.8, -0.8)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.1) / 0.2, (v + 0.12) / 0.36) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(420, 276, 0.0), N * 0.96 - E * 0.1), (at(500, 268, 0.0), N * 0.3 + E * 0.95)][::1], (0.056, 0.048), [(-u, v) for u, v in EYE][::-1], lambda u, v: look(-u, v), "#77727F", rimwide=1.1, cut=(0.2, 0.3), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    accelgor(*args())
