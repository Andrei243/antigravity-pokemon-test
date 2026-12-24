# Huntail (No. 367) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/huntail.py -- <the export's Huntail.glb> <out.glb>
# From its two pictures: a mouth from the bottom of the sea with a lure for a tail. A jaw that hangs open to its throat with
# six fangs in it, a crest like an open fan, orange frills down a body that winds back on itself, and at the far end a
# false little fish. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, ORANGE, ORANGEDK, MOUTH, TONGUE, WHITE, INK = "#5CAEDA", "#96D2F0", "#2E7AA8", "#F0914A", "#B85E22", "#7C2838", "#E6808A", "#FAFAF6", "#17131A"
B = L_.Short(280, 472, 0.0018, 0.8); Q = B.q; at = lambda x, y, d: B.at(x, y, d - 0.61 * B.k * (x - B.X0) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def huntail(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    BODY = [(188, 356, 0.0), (244, 372, 0.0), (330, 358, 0.02), (396, 318, 0.0), (412, 262, -0.05), (374, 230, -0.10), (300, 212, -0.13), (262, 196, -0.17), (290, 172, -0.20), (360, 162, -0.21), (436, 158, -0.21)]; R = [66, 54, 44, 34, 26, 22, 18, 15, 12.5, 11, 11]; P = [at(*p) for p in BODY]; names = ["head", "head", "seg1", "seg1", "seg21", "seg21", "seg32", "seg32", "tail", "tail"]
    bone = lambda n: {"seg1": "seg3", "seg21": "seg2", "seg32": "seg1", "head": "head", "tail": "tail"}[n]; S = np.array(C.spline(P, per=9))
    for i, n in enumerate(names):
        A(f"loop{i}", tube([tuple(p) for p in S[i * 9:(i + 1) * 9 + 1:3]], [(R[i] + (R[i + 1] - R[i]) * j / 3) * Q for j in range(4)], seg=30, per=3), bone(n))
    A("skull", ell(at(142, 304, 0.02), (92 * Q, 80 * Q, 58 * Q), sub=5), "head"); A("throat", ell(at(158, 372, 0.0), (76 * Q, 70 * Q, 56 * Q), sub=5), "head")
    A("jaw", T([(54, 408, 0.10), (84, 424, 0.125), (136, 430, 0.13), (190, 424, 0.115), (222, 396, 0.075), (222, 350, 0.05)], [12, 16, 19, 21, 21, 20], 24), "head"); A("jawb", T([(54, 408, 0.10), (70, 402, 0.02), (108, 420, -0.03), (170, 416, -0.03)], [12, 15, 22, 30], 24), "head")
    J("tongue", ell(at(142, 402, 0.075), (56 * Q, 44 * Q, 22 * Q), sub=5), "head", TONGUE)
    # the lure
    A("lure", ell(at(462, 160, -0.21), (38 * Q, 34 * Q, 36 * Q), sub=5), "tail"); A("point", T([(474, 160, -0.21), (500, 160, -0.21), (522, 160, -0.21)], [27, 15, 1.5], 24), "tail")
    for i, L in enumerate(([(452, 134, -0.21), (440, 112, -0.21), (422, 84, -0.21)], [(452, 188, -0.21), (442, 206, -0.21), (420, 226, -0.21)])):
        A(f"finlet{i}", T(L, [14, 12, 3], 18), "tail")
    # the fan of its crest, the frills, the fins below
    sl = lambda u: -0.61 * B.k * (u - B.X0) * B.q; fan = [(148, 266), (110, 222), (76, 192), (100, 170), (134, 158), (170, 156), (206, 162), (234, 178), (256, 214), (214, 234), (186, 262)]; rays = [([(150, 262), (108, 168), (114, 165), (156, 258)], ORANGEDK), ([(170, 262), (206, 160), (212, 164), (176, 262)], ORANGEDK)]; pad(b, B, "crest", fan, lambda u, v: sl(u) + 0.02, ORANGE, "head", thick=0.026, fields=rays)
    for i, (t, w, h) in enumerate(((1.62, 40, 34), (2.35, 38, 34), (3.25, 32, 32), (4.6, 30, 28), (5.5, 28, 27), (7.2, 22, 22), (7.95, 24, 22), (8.8, 24, 20))):
        j = int(t * 9); c = S[j]; d = unit(*(S[min(j + 2, len(S) - 1)] - S[j - 2])); up = unit(*(UP - d * (UP @ d))); r = np.interp(t, range(len(R)), R) * Q; n = unit(*np.cross(d, up)); bn = bone(names[min(int(t), 9)]); a = np.linspace(0, math.pi, 13); O = [c + up * r * 0.6 + d * w * Q * math.cos(q) + up * (h * Q * math.sin(q) + r * 0.3) for q in a] + [c + up * r * 0.5 - d * w * 0.8 * Q, c + up * r * 0.5 + d * w * 0.8 * Q]; J(f"frill{i}", hull([p + n * e for p in O for e in (0.007, -0.007)], merge=1), bn, ORANGE)
    pad(b, B, "finR", [(196, 418), (232, 420), (242, 446), (228, 470), (200, 472), (172, 464), (150, 446)], lambda u, v: sl(u) + 0.10, ORANGE, "head", thick=0.022); pad(b, B, "finL", [(74, 424), (56, 436), (46, 456), (48, 466), (66, 456), (94, 432)], lambda u, v: sl(u) + 0.01, ORANGE, "head", thick=0.02)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N + 0.61 * B.k * (B.back(P)[0][:, 0] - B.X0) * Q; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    HD = ["skull", "throat", "jaw", "loop0"]; OP = [(66, 352), (96, 346), (150, 348), (196, 344), (204, 362), (200, 398), (180, 412), (130, 416), (76, 408), (70, 384)]; b.paint(lambda P: 0.45 * smoothstep(0.0, -0.13, dep(P)), BLUEDK, on=["skull", "throat"]); b.paint(poly(OP, 0.0), MOUTH, on=["skull", "throat", "loop0"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 130) / 40) ** 2 - ((X(P)[:, 1] - 266) / 11) ** 2) * (dep(P) > 0), BLUELT, on=["skull"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def spot(x, y, r, dr=N):
        h, m = tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + dr * 0.35), Vector(-dr))[:2]
        if h is None:
            return
        h = np.array(h); dd = lambda P: np.linalg.norm(P - h, axis=1) + 1.0 * ((P - h) @ dr < -0.03); b.paint(lambda P: smoothstep(r * Q + 0.0015, r * Q - 0.0015, dd(P)), ORANGE); b.paint(lambda P: smoothstep(r * 0.74 * Q + 0.0015, r * 0.74 * Q - 0.0015, dd(P)), WHITE)
    for x, y, r in ((78, 314, 15), (134, 316, 17), (344, 346, 21), (405, 280, 15), (312, 222, 13), (338, 169, 10), (464, 160, 20)):
        spot(x, y, r)
        if x > 200:
            spot(x, y, r, -N)
    for i, (x, y, r, l) in enumerate(((98, 346, 12, 26), (156, 346, 12, 24), (70, 350, 9, 20), (196, 344, 10, 20), (64, 404, 14, -36), (162, 416, 15, -38))):
        d = max(on(x, y + (4 if l > 0 else 10)), 0.06) - 0.004; J(f"fang{i}", T([(x, y - (6 if l > 0 else -6), d - 0.008), (x, y + l * 0.45, d + 0.006), (x, y + l, d + 0.004)], [r, r * 0.75, 0.8], 16), "head", WHITE, "shell")
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.03)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(ORANGE), (len(u), 1)); q = np.hypot(u, v); c[q < 0.84] = srgb(WHITE); c[np.hypot((u + 0.1) / 0.3, v / 0.36) < 1] = srgb(INK); c[np.hypot(u + 0.1, v) < 0.1] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(198, 304, 0.02), N * 0.86 + E * 0.42 + UP * 0.2), (at(84, 292, -0.02), -N * 0.5 - E * 0.7 + UP * 0.4)], (0.034, 0.04), EYE, look, BLUE, rimwide=1.03, cut=(0.2, 0.45), shut=0.85, lw=0.2); k.export(out)


if __name__ == "__main__":
    huntail(*args())
