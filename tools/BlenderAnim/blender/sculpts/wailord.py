# Wailord (No. 321) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/wailord.py -- <the export's Wailord.glb> <out.glb>
# From its two pictures: an airship that swims. One long blunt mass of blue over cream, pleated from the lip to the waist,
# an eye no bigger than a rivet, fins far back and small. In the picture's pixels (560) on latias.py's shortened Board,
# turned so that its length runs away from the viewer.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, CREAM, CREAMDK, LINE, INK = "#3C8EC6", "#7CC0EA", "#1E5E92", "#E4DED4", "#B0A8A0", "#A09890", "#17131A"
B = L_.Short(275, 420, 0.00145, 0.86); Q = B.q; at = lambda x, y, d: B.at(x, y, d - 0.61 * B.k * (x - B.X0) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def wailord(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("hull", T([(112, 236, 0.0), (160, 256, 0.0), (220, 284, 0.0), (300, 322, 0.0), (370, 352, 0.0), (404, 364, 0.0)], [100, 113, 114, 97, 72, 57], 64))
    def fin(n, P, R, bn, col=BLUE):
        sibling("hydreigon").B = B; Z = [at(*p) for p in P]; J(n, sibling("hydreigon").squash(tube(Z, [r * Q for r in R], seg=24, per=9), Z, 0.4), bn, col)
    sl = lambda u: -0.61 * B.k * (u - B.X0) * B.q
    for t, z in (("R", 1), ("L", -1)):
        for m, (O, x0, d0, dy) in enumerate((([(312, 300), (340, 268), (386, 246), (440, 232), (442, 246), (428, 264), (390, 282), (344, 306)], 320, 0.088, 0), ([(376, 334), (404, 302), (448, 280), (496, 266), (498, 280), (484, 298), (448, 314), (400, 338)], 384, 0.066, 0))):
            up = 0 if z > 0 else -20; pad(b, B, f"fin{t}{m}", [(x, y + up) for x, y in O], lambda u, v, x0=x0, d0=d0, z=z: sl(u) + z * (d0 + 0.0009 * (u - x0)), BLUE, "fin" + t, thick=0.024)
    fin("fluke", [(420, 330, 0.0), (480, 306, 0.0), (548, 306, 0.0)], (26, 18, 1), "tail"); fin("keel", [(430, 372, 0.0), (470, 366, 0.0), (512, 364, 0.0)], (22, 13, 1), "tail", CREAM)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N + 0.61 * B.k * (B.back(P)[0][:, 0] - B.X0) * Q; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    axis = np.array([(0, 182), (30, 180), (80, 173), (120, 180), (170, 206), (220, 236), (270, 262), (320, 288), (380, 316), (440, 338), (560, 370)], float); edge = lambda P: np.interp(X(P)[:, 0], axis[:, 0], axis[:, 1]); b.paint(lambda P: smoothstep(-1.5, 1.5, X(P)[:, 1] - edge(P)), CREAM, on=["hull"]); b.paint(lambda P: 0.5 * smoothstep(40, 170, X(P)[:, 1] - edge(P)), CREAMDK, on=["hull"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 0] - 140) / 60) ** 2 - ((X(P)[:, 1] - 150) / 12) ** 2), BLUELT, on=["hull"]); b.paint(lambda P: 0.4 * smoothstep(30, 0, edge(P) - X(P)[:, 1]) * (X(P)[:, 1] < edge(P)), BLUEDK, on=["hull"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    G = []; ln = np.array([(112, 236), (160, 256), (220, 284), (300, 322), (344, 341)], float); rr = np.array([100, 113, 114, 97, 81], float); dd = unit(*(np.array(at(300, 322, 0.0)) - np.array(at(160, 256, 0.0)))); sd = unit(*np.cross(dd, UP)); dn = np.cross(sd, dd); dn = dn if dn[2] < 0 else -dn
    from sculptkit import tube as tb
    for i, q in enumerate(np.linspace(-1.4, 1.4, 13)):
        v = dn * math.cos(q) + sd * math.sin(q); P = []; o = np.array(at(112, 236, 0.0))
        for a in (0.62, 0.85, 1.1, 1.35):
            w = -dd * math.cos(a) + v * math.sin(a); P.append(np.array(tree.ray_cast(Vector(o + w * 0.4), Vector(-w))[0]) + w * 0.0008)
        for t in np.linspace(0.08, 1.0, 13):
            x = 100 + 244 * t; c = np.array(at(x, np.interp(x, ln[:, 0], ln[:, 1]), 0.0)); h = tree.ray_cast(Vector(c + v * 0.3), Vector(-v))[0]
            if h is not None:
                P.append(np.array(h) + v * 0.0008)
        J(f"pleat{i}", tb(P, [0.0021] * len(P), seg=8, per=2), "body", LINE)
    R = []
    for q in np.linspace(-1.4, 1.4, 21):
        v = dn * math.cos(q) + sd * math.sin(q); c = np.array(at(344, 341, 0.0)); R.append(np.array(tree.ray_cast(Vector(c + v * 0.3), Vector(-v))[0]) + v * 0.0008)
    J("belt", tb(R, [0.0021] * len(R), seg=8, per=2), "body", LINE)
    b.build(voxel=0.0062, smooth=9, band=0.0035, wband=0.034)
    a = np.linspace(0, 2 * math.pi, 21)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot(u + 0.2, v - 0.25) < 0.4] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(180, 192, 0.0), N * 0.86 + UP * 0.5), (at(180, 192, 0.0), -N * 0.86 + UP * 0.5)], (0.0095, 0.0095), EYE, look, BLUE, rimwide=1.02, cut=(0.15, 0.4), shut=1.8, lw=0.26); k.export(out)


if __name__ == "__main__":
    wailord(*args())
