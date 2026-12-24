# Exeggutor (No. 103) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/exeggutor.py -- <the export's Exeggutor.glb> <out.glb>
# From its two pictures: a palm tree sitting down. Three heads like eggs under one great crown of drooping leaves, one
# laughing, one smirking, one looking away; a barrel of a trunk in bands, and two stubby feet stuck out with their soles
# to the viewer. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); O_ = sibling("doduo"); U, C, D, g = L_.U, L_.C, L_.D, L_.g
LEAF, LEAFLT, LEAFDK, EGG, EGGDK, TRUNK, TRUNKDK, SOLE, WHITE, MOUTH, TONGUE, INK = "#3E9A48", "#7CC45E", "#226234", "#F0E6A4", "#C8B870", "#A8805E", "#6E4E36", "#E8D88C", "#FAFAF6", "#A23A40", "#E68488", "#17131A"
B = L_.Short(290, 550, 0.00178, 0.9); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def strap(b, name, P, w, bone):
    """A long leaf with a fold down its middle through the points P, paler toward its tip."""
    S = np.array(C.spline(P, per=9)); n = len(S); T = np.gradient(S, axis=0); V, K, F = [], [], []; f0 = None
    for i in range(n):
        t = unit(*T[i]); f = unit(*(UP * 0.8 + N * 0.75)); s = np.cross(t, f); s = unit(*s) if np.linalg.norm(s) > 0.15 or f0 is None else f0; s = s if f0 is None or s @ f0 > 0 else -s; f0 = s; m = np.cross(s, t); m = m if m @ f > 0 else -m; a = i / (n - 1); h = w * (0.55 + 0.45 * smoothstep(0, 0.3, a)) * (1 - smoothstep(0.45, 1.0, a) ** 1.3 * 0.97); c = srgb(LEAF) * (1 - a) + srgb(LEAFLT) * a
        c = c if a > 0.25 else srgb(LEAFDK) * (1 - a * 4) + c * a * 4; V += [S[i] - s * h - m * h * 0.2, S[i] + m * h * 0.42, S[i] + s * h - m * h * 0.2, S[i] - m * h * 0.1]; K += [c, c * 1.06, c * 0.94, c * 0.7]
    for i in range(n - 1):
        for j in range(4):
            q = (j + 1) % 4; F.append((4 * i + j, 4 * i + q, 4 * i + 4 + q, 4 * i + 4 + j))
    F += [(3, 2, 1, 0), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]; F = [t for q in F for t in (q[:3], (q[0], q[2], q[3]))]; b.add(name, outward((np.array(V), np.array(F))), None, bone, tint=np.clip(np.array(K), 0, 1), fuse=False, surface="leaf")


def exeggutor(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=TRUNK: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="shell": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("trunk", ell(at(300, 462, 0.0), (90 * Q, 84 * Q, 74 * Q), sub=5)); A("waist", ell(at(298, 404, 0.0), (72 * Q, 68 * Q, 70 * Q), sub=5)); A("neck", tube([at(280, 370, -0.01), at(272, 336, -0.02)], [52 * Q, 38 * Q], seg=30), "head")
    H = {"1": (at(232, 350, 0.075), 51), "2": (at(334, 336, 0.05), 49), "3": (at(192, 334, -0.06), 45)}
    for t, (c, r) in H.items():
        A("egg" + t, ell(c, (r * Q, r * Q, r * 0.97 * Q), sub=5), "head", EGG)
    # the crown
    R = np.array([268, 312.0])
    for i, (x, y, e, d) in enumerate(((145, 97, 0.0, 10), (40, 202, 0.05, 11), (46, 292, 0.10, 11), (65, 363, 0.13, 10), (331, 71, 0.0, 11), (451, 86, 0.0, 11), (477, 127, 0.06, 10), (519, 221, 0.05, 11), (490, 304, 0.10, 11), (240, 142, 0.05, 8), (100, 150, -0.14, 10), (200, 96, -0.16, 10), (300, 110, -0.2, 11), (400, 130, -0.2, 10), (450, 220, -0.2, 11), (110, 260, -0.18, 11), (380, 330, -0.24, 10), (170, 330, -0.24, 10))):
        t = np.array([x, y], float); v = t - R; L = np.hypot(*v); hz = abs(v[0]) / L; m1 = R + v * 0.33 - [0, L * 0.2 * hz]; m2 = R + v * 0.68 - [0, L * 0.21 * hz]; strap(b, f"leaf{i}", [at(*R, 0.0), at(*m1, e * 0.5), at(*m2, e * 0.9), at(*t, e)], d * 1.15 * Q, "leaves")
    # the feet, the soles to the viewer
    for t, s, hip, f, d, CL in (("L", -1, (236, 498), (184, 500), 0.12, ((146, 474), (180, 456))), ("R", 1, (362, 494), (396, 494), 0.13, ((366, 464), (406, 444)))):
        bn = "leg" + t; A("thigh" + t, tube([at(*hip, 0.02), at((hip[0] + f[0]) / 2, (hip[1] + f[1]) / 2, 0.07)], [38 * Q, 36 * Q], seg=26), bn); A("foot" + t, ell(at(*f, d - 0.03), (39 * Q, 42 * Q, 47 * Q), sub=5), bn)
        for i, (x, y) in enumerate(CL):
            v = np.array([x - f[0], y - f[1]], float); v /= np.hypot(*v); J(f"claw{t}{i}", tube([at(x - v[0] * 16, y - v[1] * 16, d - 0.015), at(x - v[0] * 4, y - v[1] * 4, d - 0.008), at(x + v[0] * 16, y + v[1] * 16, d - 0.004)], [13 * Q, 10.5 * Q, 0.8 * Q], seg=16, per=7), bn, WHITE)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    for y in (384, 430, 486):
        b.paint(lambda P, y=y: 0.8 * smoothstep(3.0, 1.0, np.abs(X(P)[:, 1] - y - 0.0012 * ((X(P)[:, 0] - 300) ** 2) * -1 * (dep(P) > 0))), TRUNKDK, on=["trunk", "waist"])
    b.paint(lambda P: 0.4 * smoothstep(0.02, -0.14, dep(P)), TRUNKDK, on=["trunk", "waist", "thigh"])
    for x, y, rx, ry, a in ((178, 508, 25, 38, 0.35), (404, 502, 25, 38, -0.12)):
        b.paint(lambda P, x=x, y=y, rx=rx, ry=ry, a=a: smoothstep(1.08, 0.98, np.hypot(((X(P)[:, 0] - x) * math.cos(a) - (X(P)[:, 1] - y) * math.sin(a)) / rx, ((X(P)[:, 0] - x) * math.sin(a) + (X(P)[:, 1] - y) * math.cos(a)) / ry)) * (dep(P) > 0.09), SOLE, on=["foot"])
    b.paint(lambda P: 0.45 * smoothstep(362, 404, X(P)[:, 1]) * (dep(P) < 0.2), EGGDK, on=["egg"])
    b.paint(poly([(192, 354), (206, 357), (222, 357), (240, 351), (240, 368), (230, 384), (212, 386), (199, 374)], 0.06), MOUTH, on=["egg1"]); b.paint(poly([(203, 372), (216, 367), (234, 370), (228, 381), (212, 383)], 0.06), TONGUE, on=["egg1"]); b.paint(poly([(314, 346), (330, 349), (350, 344), (368, 332), (364, 346), (348, 355), (328, 356)], 0.05), MOUTH, on=["egg2"])
    K_ = sibling("krabby"); K_.at, K_.N = at, N; on = K_.seat(b)
    for i, (x, y) in enumerate(((201, 356), (232, 354))):
        d = on(x, y) - 0.004; J(f"fang{i}", tube([at(x, y - 3, d), at(x, y + 5, d + 0.003), at(x, y + 11, d)], [4.5 * Q, 4 * Q, 0.8 * Q], seg=12, per=6), "head", WHITE)
    b.build(voxel=0.0064, smooth=4, band=0.0035, wband=0.034)
    EYE = [(-1.0, -0.1), (-0.3, 0.45), (0.9, 0.55), (1.0, 0.1), (0.45, -0.7), (-0.4, -0.75)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.1) / 0.16, (v + 0.05) / 0.3) < 1] = srgb(INK); return c
    pair = lambda P, EY=EYE: (lambda: L_.eyes(b, k, B, P, (0.027, 0.0235), EY, look, EGG, rimwide=1.14, cut=(0.2, 0.5), shut=1.0, lw=0.24)); WE = [(-1.0, 0.7), (0.2, 0.5), (1.0, -0.1), (0.4, -0.75), (-0.5, -0.6)]
    O_.many(k, [pair([(at(250, 332, 0.07), N * 0.94 + E * 0.3 + UP * 0.15), (at(208, 334, 0.07), N * 0.9 - E * 0.42 + UP * 0.15)], WE), pair([(at(358, 320, 0.05), N * 0.88 + E * 0.42 + UP * 0.2), (at(316, 322, 0.05), N * 0.96 - E * 0.24 + UP * 0.2)]), pair([(at(168, 320, -0.05), N * 0.3 - E * 0.93 + UP * 0.2), (at(168, 320, -0.08), -N * 0.5 - E * 0.84 + UP * 0.2)])]); k.export(out)


if __name__ == "__main__":
    exeggutor(*args())
