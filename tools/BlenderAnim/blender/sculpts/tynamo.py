# Tynamo (No. 602) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tynamo.py -- <the export's Tynamo.glb> <out.glb>
# From its two pictures: a slip of an eel with one spark in it. A blunt white head, a small red star of a mouth, the body ringed and
# tapering inside a wide soft fin that ripples to a point, and a zigzag of yellow down the side. In the picture's pixels
# (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
WHITE, WHITELT, SHADE, SHADEDK, GOLD, RED, REDDK, INK = "#EDF1FA", "#FFFFFF", "#B9C6E2", "#7E8DAE", "#F2BE34", "#D25A66", "#8E2A3A", "#17131A"
B = L_.Short(290, 440, 0.0021, 0.69); Q = B.q; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0]); at = B.at


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def tynamo(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    M = [(128, 184), (176, 208), (228, 236), (284, 272), (334, 312), (388, 352)]; R = [58, 71, 66, 54, 37, 5]; A("body", T([(x, y, 0.0) for x, y in M], R, 44)); A("head", ell(at(150, 200, 0.0), (76 * Q, 74 * Q, 72 * Q), sub=5), "head"); A("nose", ell(at(118, 186, 0.0), (52 * Q, 54 * Q, 56 * Q), sub=5), "head")
    # the fin that runs all round it, rippling
    F0 = soft([(224, 160), (270, 164), (330, 184), (376, 216), (402, 262), (410, 300), (434, 314), (456, 334), (464, 362), (484, 384), (496, 408), (493, 430), (466, 414), (436, 402), (404, 420), (368, 420), (330, 402), (296, 398), (258, 400), (222, 384), (196, 352), (170, 312), (180, 262), (240, 230)], 1); pad(b, B, "fin", F0, lambda u, v: 0.006 * np.sin(u / 34.0 + v / 60.0), SHADE, "tail", thick=0.013, fields=[([(224, 160), (330, 184), (376, 216), (404, 280), (380, 268), (340, 222), (270, 186)], WHITELT), ([(388, 350), (440, 384), (493, 430), (490, 424), (442, 378), (392, 346)], SHADEDK)])
    ax = unit(*(np.array(at(*M[-1], 0.0)) - np.array(at(*M[0], 0.0)))); 
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.7 * smoothstep(-8, 40, (X(P)[:, 1] - 184) * 0.86 - (X(P)[:, 0] - 128) * 0.55), SHADE); 
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    n_ = lambda t: (np.interp(t, np.linspace(0, 1, 6), [m[0] for m in M]), np.interp(t, np.linspace(0, 1, 6), [m[1] for m in M]))
    for s in (1, -1):
        line(f"spark{s}", [(212, 238), (222, 222), (242, 226), (240, 252), (236, 288), (252, 306), (272, 296), (288, 276), (300, 284), (296, 308), (320, 326), (352, 338), (384, 350)], 0.0042, GOLD, "body", s); line(f"rib{s}a", [(236, 188), (262, 208), (300, 240), (346, 296), (384, 346)], 0.0022, SHADEDK, "body", s); line(f"rib{s}b", [(178, 274), (222, 306), (276, 336), (330, 348), (384, 352)], 0.0022, SHADEDK, "body", s)
    for i, (x, y, r) in enumerate(((206, 224, 67.5),)):
        c = np.array(at(x, y, 0.0)); u = unit(*np.cross(ax, N)); J(f"ring{i}", tube([c + (N * math.cos(a) + u * math.sin(a)) * (r + 0.6) * Q for a in np.linspace(0, 2 * math.pi, 41)], [0.0028] * 41, seg=8, per=2), "body", SHADEDK)
    from sculptkit import polygon
    d = unit(*(-E * 0.72 + N * 0.66 + UP * 0.12)); star = [(0.85 * (0.30 if i % 2 else 1.0) * math.cos(i * math.pi / 4 + 0.2), 0.85 * (0.30 if i % 2 else 1.0) * math.sin(i * math.pi / 4 + 0.2)) for i in range(8)]
    b.skin(0.0064, 4); k.decal(np.array(at(118, 186, 0.0)) + d * 40 * Q, d, (0.064, 0.064), REDDK, eps=0.004, rings=12, segs=96, outline=polygon(star)); k.decal(np.array(at(118, 186, 0.0)) + d * 40 * Q, d, (0.053, 0.053), RED, eps=0.0056, rings=12, segs=96, outline=polygon(star))
    b.build(voxel=0.0064, smooth=4, band=0.003, wband=0.04)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot(u + 0.1, v - 0.42) < 0.27] = srgb(WHITELT); return c
    L_.eyes(b, k, B, [(at(156, 204, 0.0), N * 0.95 - E * 0.3 + UP * 0.05), (at(156, 204, 0.0), -N * 0.95 - E * 0.3 + UP * 0.05)], (0.036, 0.047), EYE, look, WHITE, rimwide=1.0, cut=(0.25, 0.4), shut=0.85, lw=0.22); k.export(out)


if __name__ == "__main__":
    tynamo(*args())
