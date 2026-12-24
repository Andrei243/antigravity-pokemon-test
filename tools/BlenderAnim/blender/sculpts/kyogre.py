# Kyogre (No. 382) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kyogre.py -- <the export's Kyogre.glb> <out.glb>
# From its two pictures: a great blue whale of the deep. A blunt head with a white jaw under a red line that runs through
# small yellow eyes, a white oval on the brow, two broad square-ended fins with red rings and lines and four white nails
# each, a pair of red-edged fins on the back, white bars on the flank and a tail of four long torn ribbons.
# Laid out in the picture's pixels, drawn together along their breadth (latias.py's Short).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad, painted = L_.U, L_.C, L_.D, L_.g, L_.pad, L_.painted; fr = L_.fr
BLUE, BLUELT, BLUEDK, WHITE, SHADE, RED, INK = "#2A5CB8", "#4A80D6", "#1D4188", "#ECEFF4", "#BEC6D6", "#E0394A", "#14161E"


def ringed(b, B, name, outline, d, bone, thick, strokes, nails):
    """A broad fin as one pad with red lines drawn on it, and its white nails."""
    dep = d if callable(d) else (lambda u, v: np.full(np.shape(u), float(d)))
    def at(u, v, l):
        u, v, l = (np.ravel(a) for a in np.broadcast_arrays(u, v, l)); return B.at(0, 0, 0) + np.outer(u * B.q, B.E) - np.outer(v * B.q, [0, 0, 1.0]) + np.outer(dep(u, v) + l, B.N)
    O = [tuple(p[:2]) for p in C.spline([(*p, 0) for p in outline], per=3, closed=True)]
    (V, F), K = fr.cushion(at, O, BLUE, lines=[(tuple(map(tuple, np.array(C.spline([(*p, 0) for p in l], per=6))[:, :2])), w, RED) for l, w in strokes], thick=thick, step=5.0); b.add(name, outward((V, F)), None, bone, tint=np.array(K), fuse=False, surface="skin")
    for i, (p, q, w) in enumerate(nails):
        n = np.array([q[1] - p[1], p[0] - q[0]], float); n *= w / np.linalg.norm(n); p, q = np.array(p, float), np.array(q, float); p = p - (q - p) * 0.55; pad(b, B, f"{name}nail{i}", [tuple(p + n * 0.8), tuple(q + n), tuple(q - n), tuple(p - n * 0.8)], d, WHITE, bone, thick=thick * 1.12, step=4.0)


def kyogre(src, out):
    B = L_.Short(200, 352, 0.00205, 0.76); Q = B.q; at = B.at; k = Kit(src, coat="skin"); b = g.Bird(k); A = lambda n, s, c=BLUE, bone="body": b.add(n, s, c, bone)
    A("trunk", tube([at(74, 262, 0.1), at(112, 252, 0.09), at(164, 238, 0.06), at(222, 218, 0.0), at(276, 198, -0.06), at(322, 186, -0.1), at(354, 180, -0.12)], [27 * Q, 46 * Q, 62 * Q, 61 * Q, 42 * Q, 21 * Q, 5 * Q], seg=40, per=8)); A("jaw", tube([at(76, 276, 0.115), at(116, 280, 0.115), at(166, 274, 0.09)], [23 * Q, 33 * Q, 34 * Q], seg=28, per=8))
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.55 * smoothstep(0.0, -0.13, P @ B.N) + 0.45 * smoothstep(262, 306, X(P)[:, 1]) * smoothstep(180, 220, X(P)[:, 0]), BLUEDK, on=["trunk"])
    LINE = [(48, 262), (72, 262), (96, 264), (118, 272), (140, 276), (164, 270), (180, 262), (194, 254)]; lx, ly = np.array(LINE, float).T
    b.paint(lambda P: smoothstep(-1.2, 1.2, X(P)[:, 1] - np.interp(X(P)[:, 0], lx, ly)) * smoothstep(196, 186, X(P)[:, 0]) * smoothstep(-0.05, -0.03, P @ B.N), WHITE, on=["trunk", "jaw"]); b.paint(lambda P: 0.5 * smoothstep(284, 312, X(P)[:, 1]) * smoothstep(196, 186, X(P)[:, 0]), SHADE, on=["trunk", "jaw"])
    b.paint(painted(B, [(108, 240), (124, 218), (156, 212), (170, 222), (158, 244), (126, 256)]), WHITE, on=["trunk"]); b.paint(painted(B, [(178, 226), (194, 222), (200, 232), (186, 242)]), WHITE, on=["trunk"])
    for q in ([(262, 224), (272, 220), (276, 238), (264, 244)], [(280, 214), (290, 209), (294, 226), (284, 232)]):
        b.paint(painted(B, q, ease=False), WHITE, on=["trunk"])
    tree = b.skin(0.007, 4); L = [np.array(tree.ray_cast(Vector(at(x, y, 0.8)), Vector(-B.N))[0]) for x, y in [(np.interp(t, [0, 1], [56, 192]), np.interp(np.interp(t, [0, 1], [56, 192]), lx, ly)) for t in np.linspace(0, 1, 36)]]; b.add("line", outward(tube(L, np.interp(np.linspace(0, 1, 36), [0, 0.1, 0.92, 1], [0.004, 0.0075, 0.0075, 0.002]), seg=10, per=1)), RED, "body", fuse=False)
    # the great fins, the near one toward us and the far one behind the head
    near = lambda u, v: 0.13 + 0.09 * np.clip((u - 215) / 180, 0, 1); far = lambda u, v: -0.02 - 0.04 * np.clip((150 - u) / 120, 0, 1)
    ringed(b, B, "finR", [(206, 246), (250, 234), (310, 242), (372, 254), (378, 282), (352, 316), (312, 334), (270, 322), (232, 294)], near, "finR", 0.026, [([(258, 252), (292, 254), (306, 270), (290, 288), (258, 286), (244, 270), (258, 252)], 7), ([(302, 262), (336, 264), (368, 262)], 6), ([(304, 276), (334, 288), (354, 304)], 6), ([(288, 290), (306, 308), (318, 326)], 6), ([(334, 264), (330, 286), (312, 302)], 5), ([(246, 262), (226, 256)], 5)], [((374, 262), (396, 262), 10), ((368, 292), (388, 302), 10), ((342, 316), (358, 334), 10), ((308, 328), (314, 350), 10)])
    ringed(b, B, "finL", [(156, 206), (146, 172), (118, 152), (72, 152), (38, 166), (54, 186), (92, 204)], far, "finL", 0.02, [([(96, 166), (118, 168), (126, 180), (110, 192), (90, 188), (82, 176), (96, 166)], 5.5), ([(84, 174), (62, 168), (48, 170)], 5), ([(100, 166), (98, 156)], 4.5)], [((46, 164), (26, 172), 8), ((62, 156), (46, 142), 8), ((84, 153), (78, 135), 8), ((108, 154), (110, 135), 8)])
    # the fins of the back, edged in red, the small spines and the ribbons of the tail
    for n, O, d in (("backL", [(176, 186), (194, 158), (226, 146), (228, 176), (222, 190)], -0.03), ("backR", [(206, 206), (224, 182), (250, 166), (288, 156), (276, 182), (268, 212), (222, 232)], 0.105)):
        O = [tuple(p[:2]) for p in C.spline([(*p, 0) for p in O], per=4, closed=True)]; c = np.mean(O, 0); pad(b, B, n, O, d, RED, "body", thick=0.02, fields=[([tuple(c + (np.array(p) - c) * (1 - 7 / max(10, np.linalg.norm(np.array(p) - c)))) for p in O], BLUE)], step=4.5)
    pad(b, B, "spine", [(286, 180), (300, 152), (322, 128), (318, 160), (320, 188)], -0.05, BLUE, "body", thick=0.02)
    for i, (L, r, d) in enumerate((([(322, 188), (366, 202), (404, 188), (430, 184)], 11, -0.1), ([(326, 184), (374, 180), (408, 172), (428, 163)], 9, -0.12), ([(318, 178), (296, 150), (316, 128), (346, 124)], 9, -0.17), ([(322, 176), (322, 152), (338, 142), (358, 138)], 7.5, -0.15))):
        S = np.array(C.spline([(*p, 0) for p in L], per=5))[:, :2]; t = np.linspace(0, 1, len(S)); T = np.gradient(S, axis=0); N = np.stack([T[:, 1], -T[:, 0]], 1) / np.linalg.norm(T, axis=1)[:, None]; w = (r * np.interp(t, [0, 0.2, 0.6, 1], [0.7, 1, 0.92, 0.32]))[:, None]; O = np.concatenate([S + N * w, (S - N * w)[::-1]]); pad(b, B, f"ribbon{i}", [tuple(p) for p in O], d, BLUE if i % 2 == 0 else BLUELT, "tail", thick=0.016, step=5.0)
    ob = b.build(voxel=0.007, smooth=5, band=0.004, wband=0.035)
    for t in "LR":
        C.share(ob, "fin" + t, "body", 0.3)
    EYE = [(-1.0, -0.1), (-0.4, 0.55), (0.4, 0.6), (1.0, 0.1), (0.5, -0.5), (-0.4, -0.6)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u + 0.02) / 0.52, (v - 0.02) / 0.52); c[q < 1] = srgb("#F2C52E"); c[q < 0.42] = srgb(INK); return c
    V = B.N * 0.8 - B.E * 0.4
    L_.eyes(b, k, B, [(at(104, 263, 0.1), V + np.array([0, 0, 0.12])), (at(70, 258, 0.05), -B.N * 0.55 - B.E * 1.1 + np.array([0, 0, 0.12]))], (0.027, 0.0155), EYE, look, BLUE, rimwide=1.3, cut=(0.14, 0.35), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    kyogre(*args())
