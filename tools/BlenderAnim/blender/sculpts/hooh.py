# Ho-Oh (No. 250) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hooh.py -- <the export's Ho-Oh.glb> <out.glb>
# From its two pictures: in flight, one wing raised high and one spread, each a red arm with long feathers that run from white
# to green under a shorter row of red; a red breast over a white belly, a red neck with a green ring, a yellow beak wide open
# and a crown of rounded yellow lobes; a great fan of golden tail feathers with pale torn tips; dark blue feet drawn up.
# Laid out in the picture's own pixels, mirrored (lugia.py's Board: the game's camera has its face to the left).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, smoothstep, unit, spline, outward, srgb, inside, args, sibling

U = sibling("lugia"); D = U.D; C = U.C; g = D.g
RED, REDLT, REDDK, WHITE, SHADE, GREEN, GREENLT = "#EA4320", "#F4643A", "#B62C14", "#EEF0EC", "#BCC3C6", "#6FB52A", "#93CF45"
GOLD, GOLDDK, PALE, CROWN, CROWNDK, BEAK, FOOT, FOOTDK, MOUTH, INK = "#F2AE1E", "#CF8412", "#F7E08A", "#F6C62F", "#D79A16", "#F5BC2A", "#4C6C93", "#34507A", "#B23A42", "#1D1A20"
B = U.Board(240, 474, 0.0023, 0.0); Q = B.q
M = lambda X: 480 - X                                                                  # the picture mirrored


def plume(b, name, L, wide, stops, bone, d=0.0, thick=0.0085, round_=0.55, torn=0, n=34, m=7, crisp=True):
    """A feather on the picture's plane: along the pixels L (points, or points with a depth), its broadest half width in
    pixels, stops of colour along it; a blunt pointed end, torn into torn teeth; the face to the viewer bulges, so does its back."""
    P = np.array([B.at(p[0], p[1], (p[2] if len(p) > 2 else 0.0) + d) for p in L]); S = np.array(spline([tuple(p) for p in P], per=12)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]); s /= s[-1]; t = 1 - (1 - np.linspace(0, 1, n)) ** 1.15; S = np.stack([np.interp(t, s, S[:, i]) for i in range(3)], 1)
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; W = np.cross(T, B.N); W /= np.linalg.norm(W, axis=1)[:, None]; w = wide * Q * np.interp(t, [0, 0.12, round_, 0.88, 0.96, 1], [0.35, 0.62, 1.0, 0.8, 0.5, 0.06]); v = np.linspace(-1, 1, m); V, K = [], []; col = D.ramp(t, stops)
    end = (0.05 * np.abs(((v + 1) * torn / 2) % 1 * 2 - 1) if torn else np.zeros(m)) * np.linalg.norm(P[-1] - P[0])
    for side in (1, -1):
        for i in range(n):
            f = thick * np.sqrt(np.clip(1 - v ** 2, 0, 1)) * min(1, (1 - t[i]) * 8 + 0.15); V.append(S[i] + np.outer(v * w[i], W[i]) + np.outer(side * f, B.N) - np.outer(end * smoothstep(0.7, 1, t[i]), T[i])); K.append(np.tile(col[i], (m, 1)) * (1 - 0.1 * np.exp(-(v / 0.12) ** 2))[:, None])
    V, K = np.concatenate(V), np.concatenate(K); I = lambda k, i, j: k * n * m + i * m + j; F = [[I(k, i, j), I(k, i, j + 1), I(k, i + 1, j + 1), I(k, i + 1, j)][::1 if k else -1] for k in (0, 1) for i in range(n - 1) for j in range(m - 1)]
    for i in range(n - 1):
        for j in (0, m - 1):
            F.append([I(0, i, j), I(0, i + 1, j), I(1, i + 1, j), I(1, i, j)][::1 if j else -1])
    for i in (0, n - 1):
        for j in range(m - 1):
            F.append([I(0, i, j), I(0, i, j + 1), I(1, i, j + 1), I(1, i, j)][::-1 if i else 1])
    b.add(name, outward((V, F)), None, bone, tint=K, fuse=False, surface="fur")


def wing(b, t, arm, tips, reach, d, wide, cover=0.66):
    """A wing on the plane at the depth d: its arm's line, the tips of the long feathers from the wing's end inward."""
    A = np.array(spline([(*p, 0) for p in arm], per=30))[:, :2]; n = len(tips); at = lambda f: A[int(round(f * (len(A) - 1)))]; bone = "wing" + t
    for i, e in enumerate(tips):
        f = np.interp(i / (n - 1), [0, 1], reach); r = at(f); e = np.array(e, float); bend = np.array([(e - r)[1], -(e - r)[0]]) * 0.05 * (1 if t == "R" else -1); c = (r + e) / 2 + bend; z = d + 0.005 * (i % 2)
        plume(b, f"long{t}{i}", [r, c, e], wide, [(0, WHITE), (0.74, WHITE), (0.765, GREENLT), (1, GREEN)], bone, d=z)
        q = r + (e - r) * (cover if i else 0.86); c = (r + q) / 2 + bend * cover
        for s in (1, -1):
            plume(b, f"red{t}{i}{s}", [r, c, q], wide * 1.12, [(0, RED), (0.45, RED), (1, REDLT)], bone, d=d + 0.0165 * s + 0.004 * (i % 2), n=24)
    b.add("arm" + t, U.B.flat(tube([B.at(p[0], p[1], d * min(1, i / 2)) for i, p in enumerate(arm)], np.interp(np.linspace(0, 1, len(arm)), [0, 0.25, 0.6, 1], [27, 19, 13, 4]) * Q, seg=22, per=8), d, 0.85), RED, bone)


def hd(X, Y, d=0.0):
    """A place on the head, drawn 1.3 times its size about the neck's end; X as the picture has it."""
    return B.at(M(300) + (M(X) - M(300)) * 1.3, 196 + (Y - 196) * 1.3, 0.05 + d)


def hooh(src, out):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    b.add("belly", tube([B.at(M(262), 262), B.at(M(243), 292), B.at(M(222), 326), B.at(M(203), 346)], [40 * Q, 53 * Q, 48 * Q, 28 * Q], seg=32, per=8), WHITE, "body"); b.add("neck", tube([B.at(M(258), 262), B.at(M(274), 236, 0.015), B.at(M(290), 212, 0.035), B.at(M(300), 196, 0.05)], [38 * Q, 24 * Q, 19 * Q, 20 * Q], seg=26, per=8), RED, "body")
    wing(b, "R", [(M(236), 262), (M(196), 222), (M(158), 150), (M(128), 78), (M(107), 26)], [(M(82), 10), (M(62), 48), (M(50), 92), (M(48), 136), (M(56), 180), (M(72), 218), (M(92), 254), (M(116), 286), (M(144), 312)], (0.8, 0.04), -0.05, 17.5)
    wing(b, "L", [(M(268), 262), (M(312), 246), (M(362), 218), (M(404), 182), (M(430), 152)], [(M(449), 166), (M(451), 196), (M(441), 226), (M(422), 254), (M(396), 280), (M(366), 302), (M(334), 318), (M(300), 328)], (0.78, 0.05), 0.05, 16)
    # the tail: a fan of long golden feathers with pale torn tips
    for i, (x, y) in enumerate(((34, 368), (40, 398), (56, 428), (84, 452), (114, 466), (146, 456), (172, 430))):
        plume(b, f"fan{i}", [(M(205), 338), (M((205 + x) / 2 + 4), (338 + y) / 2 - 6), (M(x), y)], 17, [(0, GOLDDK), (0.35, GOLD), (0.66, GOLD), (0.8, PALE), (1, "#FBEFB8")], "tail", d=-0.05 + 0.007 * (i % 2) + 0.002 * i, thick=0.01, torn=3, round_=0.72)
    for t, L, dp in (("R", [(208, 330), (196, 346), (188, 356)], 0.075), ("L", [(238, 344), (246, 364), (252, 376)], 0.035)):
        P = [B.at(M(x), y, dp) for x, y in L]; b.add("shank" + t, tube(P, [0.045, 0.027, 0.026], seg=18), FOOT, "leg" + t)
        for i, a in enumerate((-1, 0, 1)):
            e = P[-1]; o = B.E * 0.0; b.add(f"toe{t}{i}", outward(tube([e + B.N * 0.012 * a + np.array([0, 0, 0.004]), e - B.E * 0.03 + B.N * 0.024 * a, e - B.E * 0.047 + B.N * 0.028 * a + np.array([0, 0, -0.022]), e - B.E * 0.036 + B.N * 0.026 * a + np.array([0, 0, -0.045])], [0.017, 0.0175, 0.0145, 0.003], seg=14, per=6)), FOOT, "leg" + t, fuse=False, surface="scales")
    # the head: beak open, a crown of rounded lobes
    b.add("skull", ell(hd(305, 182), (0.058, 0.058, 0.056), sub=5), RED, "head"); b.add("throat", tube([hd(300, 198), hd(306, 188)], [0.045, 0.05], seg=22), RED, "head")
    for n, L, r in (("upper", [(316, 178), (336, 170), (356, 163), (377, 164)], [0.041, 0.033, 0.021, 0.002]), ("lower", [(314, 192), (330, 193), (346, 193), (360, 188)], [0.03, 0.024, 0.015, 0.002])):
        V, F = outward(tube([hd(*p) for p in L], r, seg=22, per=8)); b.add(n, (V, F), None, "head", tint=D.ramp(np.linspace(0, 1, 40), [(0, CROWNDK), (1, BEAK)])[np.clip(((V[:, 2] - V[:, 2].min()) / np.ptp(V[:, 2]) * 39).astype(int), 0, 39)], fuse=False, surface="shell")
    b.add("tongue", outward(U.B.flat(tube([hd(318, 187), hd(334, 184), hd(346, 183)], [0.02, 0.016, 0.004], seg=16), 0.05, 1.1)), MOUTH, "head", fuse=False)
    for i, (m, e, r) in enumerate((((288, 158), (277, 150), 12), ((290, 146), (283, 131), 12.5), ((299, 142), (296, 122), 13), ((308, 146), (309, 127), 12), ((314, 154), (318, 142), 10.5))):
        V, F = outward(tube([hd(303, 172, 0), hd(*m), hd(*e)], [0.016, r * 0.72 * Q * 1.3, r * 0.9 * Q * 1.3], seg=18, per=8)); h = np.clip((V[:, 2] - hd(303, 172)[2]) / 0.13, 0, 1); b.add(f"crown{i}", U.B.flat((V, F), 0.05 + 0.006 * (i % 2), 0.95), None, "head", tint=D.ramp(h, [(0, CROWNDK), (0.5, CROWN), (1, "#FBDA62")]), fuse=False, surface="fur")
    # red breast over white belly, the ring, shade
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.5 * smoothstep(0.02, -0.1, P @ B.N) + 0.4 * smoothstep(290, 350, X(P)[:, 1]), SHADE, on=["belly"])
    def breast(P):
        x = X(P); return inside(x[:, 1] - (283 + 0.12 * np.abs(M(240) - x[:, 0]) + 5 * np.cos((x[:, 0] - M(240)) / 14)), 1.6)
    b.paint(breast, RED, on=["belly", "arm", "neck"]); b.paint(lambda P: 0.45 * smoothstep(0.0, -0.09, P @ B.N) * breast(P), REDDK, on=["belly", "neck"])
    ax, bx = B.at(M(279), 229, 0.02), unit(*(B.at(M(290), 212, 0.035) - B.at(M(274), 236, 0.015))); b.paint(lambda P: inside(np.abs((P - ax) @ bx) - 0.0125, 0.003), GREEN, on=["neck"])
    b.build(voxel=0.0072, smooth=5, band=0.005, wband=0.035)
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F); EYE = [(-1.0, -0.2), (-0.6, 0.35), (0.0, 0.62), (0.6, 0.7), (1.0, 0.5), (0.7, -0.35), (0.1, -0.7), (-0.6, -0.55)]
    def look(u, v):
        c = np.tile(srgb("#F6F4EE"), (len(u), 1)); q = np.hypot((u + 0.15) / 0.44, (v - 0.0) / 0.62); c[q < 1] = srgb("#C22A30"); c[q < 0.48] = srgb(INK); return c
    E = []
    for s in (1, -1):
        n = unit(*(B.N * s - B.E * 0.42 + np.array([0, 0, 0.12]))); E.append((np.array(tree.ray_cast(Vector(hd(306, 178) + n * 0.3), Vector(-n))[0]), n))
    D.eyes5(b, k.name, E, (0.031, 0.021), EYE, look, RED, INK, rim=INK, rimwide=1.32, cut=(0.12, 0.45), shut=1.0, lw=0.22)
    k.export(out)


if __name__ == "__main__":
    hooh(*args())
