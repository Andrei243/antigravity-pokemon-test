# Galvantula (No. 596) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/galvantula.py -- <the export's Galvantula.glb> <out.glb>
# From its two pictures: a spider in a fur coat with sparks in it. A small bright face with six eyes held low between the
# sleeves of its legs, a barrel of a back barred with rose, and blue bristles standing where the charge runs out. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
YELLOW, YELLOWLT, YELLOWDK, ROSE, ROSEDK, BLUE, BLUELT, BLUEDK, WHITE, INK = "#F4CC4A", "#FCEA98", "#BE942A", "#B894B4", "#7E5E80", "#3E6EA8", "#7CA8DC", "#26466E", "#FAFAF8", "#17131A"
B = L_.Short(285, 540, 0.0019, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def galvantula(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=YELLOW: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    ab = np.array(at(322, 306, -0.07)); A("abdomen", ell(ab, (108 * Q, 104 * Q, 80 * Q), rot=(0, 0, 0), sub=5)); A("waist", T([(300, 344, 0.0), (274, 362, 0.05)], [62, 58], 34)); A("head", ell(at(258, 368, 0.10), (80 * Q, 70 * Q, 56 * Q), sub=5), "head")
    def tuft(n, p, dr, L, r, bone, col, k_=3, spread=0.5):
        p = np.array(p); d = unit(*dr); s = unit(*np.cross(d, N * 0.7 + UP * 0.1 + E * 0.2)); t = np.cross(d, s)
        for i in range(k_):
            a = (i - (k_ - 1) / 2) / max(1, (k_ - 1) / 2) if k_ > 1 else 0; v = unit(*(d + s * a * spread)); l = L * (1 - 0.28 * abs(a)); J(f"{n}{i}", hull([p + s * a * r * 0.5 * Q + (s * math.cos(q) + t * math.sin(q) * 0.55) * r * Q for q in np.linspace(0, 2 * math.pi, 6)[:-1]] + [p + s * a * r * 0.5 * Q + v * l * Q * 0.45 + (s * math.cos(q) + t * math.sin(q) * 0.55) * r * 0.75 * Q for q in np.linspace(0, 2 * math.pi, 6)[:-1]] + [p + v * l * Q], merge=2), bone, col, "fur")
    for i, (x, y, d, dr, L) in enumerate(((306, 240, -0.12, UP + E * -0.12, 74), (400, 260, -0.10, UP * 0.9 + E * 0.35, 100), (418, 318, -0.09, E * 0.95 + UP * 0.2, 66), (232, 268, -0.14, UP * 0.75 - E * 0.6, 60), (356, 262, -0.19, UP * 0.7 - N * 0.7, 90), (290, 270, -0.20, UP * 0.6 - N * 0.75 - E * 0.2, 80), (330, 320, -0.255, -N, 74))):
        tuft(f"bristle{i}", at(x, y, d), dr, L, 22, "body", BLUE, 3, 0.55)
    # legs: a thin blue limb in a great yellow sleeve, shaggy at the cuff
    LEGS = (("armA", [(326, 344, 0.12), (356, 322, 0.17), (372, 390, 0.21), (388, 450, 0.225)], 40, 552, "legR"), ("armB", [(376, 344, 0.02), (414, 322, 0.04), (444, 388, 0.07), (462, 446, 0.08)], 38, 545, "hindR"), ("armC", [(224, 336, -0.02), (178, 310, 0.02), (126, 376, 0.05), (98, 438, 0.06)], 38, 498, "legL"), ("armD", [(238, 330, -0.11), (194, 304, -0.13), (156, 370, -0.13), (132, 440, -0.13)], 32, 500, "hindL"), ("armE", [(396, 330, -0.13), (434, 306, -0.15), (464, 366, -0.16), (480, 430, -0.16)], 32, 500, "hindR"))
    for n, L, r, fy, bn in LEGS:
        A(n, T([L[0], L[1]], [16, 18], 20), bn, BLUE); A(n + "s", T([(L[1][0], L[1][1] + 4, L[1][2]), L[2], L[3]], [r * 0.55, r * 0.72, r], 28), bn); a, c = np.array(at(*L[2])), np.array(at(*L[3])); d = unit(*(c - a)); s = unit(*np.cross(d, N)); t = np.cross(d, s)
        for i in range(9):
            q = i * 2 * math.pi / 9; v = s * math.cos(q) + t * math.sin(q); J(f"{n}c{i}", hull([c + v * r * 0.75 * Q + (np.cross(v, d) * e - d * 0.6) * r * 0.42 * Q for e in (-1, 1)] + [c + v * r * 0.35 * Q + d * r * 0.4 * Q, c + v * r * 1.05 * Q + d * r * 0.25 * Q, c + v * r * 1.12 * Q + d * r * (1.0 + 0.25 * (i % 2)) * Q], merge=1), bn, YELLOW, "fur")
        tuft(n + "k", at(L[1][0], L[1][1] + 10, L[1][2]), UP * 0.8 + E * (0.2 if L[1][0] > 280 else -0.2), 44, 13, bn, YELLOW, 2, 0.4); J(n + "f", T([(L[3][0], L[3][1] + 20, L[3][2]), ((L[3][0] * 2 + 0) / 2 + (4 if L[3][0] > 280 else -4), (L[3][1] + fy) / 2 + 12, L[3][2] + 0.004), (L[3][0] + (8 if L[3][0] > 280 else -10), fy - 6, L[3][2] + 0.004)], [15, 13, 1], 16), bn, BLUE, "shell")
    for n, L, r, bn in (("palpL", [(206, 398, 0.15), (160, 424, 0.18), (112, 468, 0.20)], 24, "head"), ("palpM", [(262, 416, 0.17), (264, 462, 0.205), (272, 508, 0.215)], 25, "head")):
        J(n, T(L, [9, r, r * 0.8], 22), bn, YELLOW, "fur"); a, c = np.array(at(*L[1])), np.array(at(*L[2])); tuft(n + "t", c, c - a, 34, 15, bn, YELLOW, 3, 0.6)
    for i, (x, y, u, v, z) in enumerate(((200, 330, -0.5, 0.85, 0.13), (232, 318, -0.15, 1.0, 0.13), (292, 322, 0.2, 1.0, 0.13), (322, 336, 0.55, 0.8, 0.12), (264, 316, 0.05, 1.0, 0.08))):
        tuft(f"crown{i}", at(x, y + 8, z), E * u + UP * v, 34, 14, "head", YELLOW, 1)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HD = ["head", "waist"]; zz = lambda P: 384 - 12 * np.abs(((X(P)[:, 0] / 30) % 1) * 2 - 1); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - zz(P)), ROSE, on=HD); az = lambda P: (np.arctan2((P - ab) @ UP / (80 * Q), (P - ab) @ E / (114 * Q))); b.paint(lambda P: smoothstep(-0.02, 0.02, 0.18 - ((P - ab) @ UP) / (80 * Q) + 0.10 * np.abs(((np.arctan2((P - ab) @ N, (P - ab) @ E) * 9 / math.pi) % 1) * 2 - 1)), ROSE, on=["abdomen"])
    for a0 in (0.72, 1.32, 1.98):
        b.paint(lambda P, a0=a0: smoothstep(0.012, -0.012, np.abs(az(P) - a0 - 0.05 * np.abs((((P - ab) @ N / Q / 26) % 1) * 2 - 1)) - 0.10) * ((P - ab) @ UP > 0), ROSE, on=["abdomen"])
    b.paint(lambda P: 0.45 * smoothstep(420, 470, X(P)[:, 1]), YELLOWDK, on=["armA", "armB", "armC"]); b.paint(lambda P: 0.45 * smoothstep(400, 430, X(P)[:, 1]), ROSEDK, on=HD)
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for i, (x, y) in enumerate(((204, 348), (236, 347), (200, 372), (232, 374))):
        h = on(x, y); c = np.array(at(x, y, h)); J(f"bead{i}", ell(c, (9.5 * Q, 5 * Q, 11.5 * Q)), "head", BLUE, "shell"); J(f"glint{i}", ell(c + N * 0.0085 + UP * 0.006 - E * 0.004, (3 * Q, 1.6 * Q, 3 * Q), sub=3), "head", WHITE, "shell")
    b.build(voxel=0.007, smooth=4, band=0.0032, wband=0.034)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        q = np.hypot(u, v); c = np.tile(srgb(BLUE), (len(u), 1)); c[q < 0.62] = srgb(INK); c[np.hypot(u + 0.2, v - 0.42) < 0.27] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(278, 384, 0.1), N * 0.96 + E * 0.18), (at(200, 382, 0.1), N * 0.80 - E * 0.6)], (0.038, 0.044), EYE, look, YELLOW, rimwide=1.06, cut=(0.25, 0.45), shut=0.85, lw=0.2); k.export(out)


if __name__ == "__main__":
    galvantula(*args())
