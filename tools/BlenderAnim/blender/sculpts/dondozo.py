# Dondozo (No. 977) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dondozo.py -- <the export's Dondozo.glb> <out.glb>
# From its two pictures: a catfish as big as its hunger. A hump of blue back over a jaw that hangs open like a sack, a
# dark lip all round it and the bright throat within; a scowl of a small eye, long feelers, a pale fold of belly that
# sweeps back and the tail curled round under it. In the picture's pixels (512) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, NAVY, NAVYLT, PALE, PALEDK, WHITE, THROAT, THROATDK, INK = "#3E98E8", "#74BCF6", "#2A70BC", "#28508E", "#3C6CB0", "#C4C4D4", "#9494AA", "#EEEEF4", "#4AA8F0", "#2C78C4", "#14182A"
B = L_.Short(262, 436, 0.0019, 0.72); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def dondozo(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); J = lambda n, s, bone="body", c=NAVY, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the hump of its back, the long head, the body that goes away behind and comes round
    A("back", tube([at(98, 256, 0.02), at(150, 224, 0.02), at(212, 190, 0.01), at(280, 176, 0.0), at(350, 190, -0.01), at(412, 226, -0.02)], [44 * Q, 62 * Q, 84 * Q, 88 * Q, 80 * Q, 62 * Q], seg=44, per=9)); A("belly", tube([at(262, 262, 0.0), at(330, 270, 0.0), at(392, 268, -0.01), at(440, 280, -0.02), at(470, 304, -0.02)], [76 * Q, 82 * Q, 74 * Q, 52 * Q, 36 * Q], seg=40, per=9), c=PALE); A("tail", tube([at(462, 292, -0.02), at(478, 336, -0.01), at(454, 374, 0.004), at(410, 398, 0.014), at(360, 408, 0.02), at(316, 408, 0.024)], [38 * Q, 32 * Q, 25 * Q, 18 * Q, 11 * Q, 7 * Q], seg=26, per=9), "tail", PALE)
    # the jaw: a sack that hangs from the snout's sides
    A("jaw", tube([at(150, 312, 0.02), at(172, 330, 0.014), at(214, 316, 0.006), at(262, 280, 0.0)], [50 * Q, 58 * Q, 62 * Q, 62 * Q], seg=36, per=9), c=PALE)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.6: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    # the plan of its colours: bright above, a dark band along the side in steps, pale below
    TOP = [(40, 292), (62, 268), (92, 262), (104, 250), (130, 254), (142, 236), (168, 238), (190, 214), (214, 216), (226, 188), (252, 186), (266, 168), (290, 166), (300, 148), (332, 146), (346, 160), (366, 160), (380, 176), (410, 186), (440, 202), (480, 220)]
    LOW = [(40, 320), (100, 318), (160, 300), (200, 276), (250, 262), (290, 240), (340, 222), (400, 218), (450, 226), (490, 240)]
    yt = lambda P: np.interp(X(P)[:, 0], *zip(*TOP)); yl = lambda P: np.interp(X(P)[:, 0], *zip(*LOW)); y = lambda P: X(P)[:, 1]
    b.paint(lambda P: smoothstep(1.4, -1.4, y(P) - yt(P)), BLUE, on=["back"]); b.paint(lambda P: smoothstep(-1.4, 1.4, y(P) - yt(P)) * smoothstep(1.4, -1.4, y(P) - yl(P)), NAVY, on=["back", "belly", "jaw"]); b.paint(lambda P: smoothstep(-1.4, 1.4, y(P) - yl(P)), PALE, on=["back"])
    b.paint(lambda P: 0.5 * smoothstep(330, 372, y(P)), PALEDK, on=["jaw", "belly"]); b.paint(lambda P: 0.45 * np.exp(-((X(P)[:, 0] - 252) / 60) ** 2 - ((y(P) - 122) / 14) ** 2), BLUELT, on=["back"])
    # the dark back of the tail
    b.paint(lambda P: smoothstep(-1.5, 1.5, (X(P)[:, 0] - 470) * 0.2 + (y(P) - 372) - 0.10 * (470 - X(P)[:, 0]) * 1.0) * (X(P)[:, 0] < 476), NAVY, on=["tail"])
    # the open mouth: the lip's ring, and what is inside of it
    LIP = [(112, 304), (150, 298), (190, 284), (214, 268), (236, 252), (246, 270), (238, 300), (216, 330), (192, 362), (164, 380), (134, 380), (112, 356), (102, 326)]
    b.paint(poly(LIP, 0.0), THROAT, on=["jaw", "back", "belly"]); b.paint(lambda P: 0.75 * poly(LIP, 0.0)(P) * smoothstep(330, 290, y(P)), THROATDK, on=["jaw", "back", "belly"]); b.paint(lambda P: 0.6 * poly(LIP, 0.0)(P) * np.exp(-((X(P)[:, 0] - 172 - 0.0 * y(P)) / 2.5) ** 2), THROATDK, on=["jaw"])
    from mathutils import Vector
    tree = b.skin(0.0066, 4)
    def hit(x, y_, s=1):
        h = tree.ray_cast(Vector(np.array(at(x, y_, 0.0)) + N * s * 0.5), Vector(-N * s))[0]; return None if h is None else np.array(h)
    low = np.array(C.spline([(*p, 0) for p in [(94, 306), (100, 336), (114, 364), (136, 384), (166, 384), (196, 364), (222, 332), (242, 302), (250, 272), (240, 250)]], per=8))[:, :2]; H = []
    for x, y_ in low:
        h = hit(x, y_); c = np.array(at(x, y_, 0.03)); h = c if h is None else h; H.append(h + N * 0.006)
    H = np.array(H)
    for _ in range(3):
        H[1:-1] = (H[:-2] + 2 * H[1:-1] + H[2:]) / 4
    m = len(H); J("lip", tube(H, [Q * 13.5 * (0.35 + 0.65 * math.sin(math.pi * (0.12 + 0.8 * j / (m - 1))) ** 0.6) for j in range(m)], seg=18, per=1), c=NAVY)
    up = [(56, 302), (84, 306), (116, 304), (150, 294), (184, 278), (210, 264)]; H = [hit(*p) for p in np.array(C.spline([(*p, 0) for p in up], per=6))[:, :2]]; H = [h + N * 0.002 for h in H if h is not None]; J("upperlip", tube(H, [4.5 * Q] * len(H), seg=12, per=1), c=WHITE)
    # the steps on its side, the pale spots of its brow
    def plate(n, pts, c, lift=0.0016):
        ce = np.mean(pts, 0); V = [hit(*ce)] + [hit(*p) for p in pts]
        if any(v is None for v in V):
            return
        nn = unit(*np.cross(V[2] - V[1], V[3] - V[1])); nn = nn * np.sign(nn @ N); V = np.array(V) + nn * lift; W = np.array(V) - nn * 0.012; M = len(pts); F = [[0, 1 + j, 1 + (j + 1) % M] for j in range(M)] + [[1 + j, M + 2 + j, M + 2 + (j + 1) % M, 1 + (j + 1) % M] for j in range(M)] + [[M + 1, M + 2 + (j + 1) % M, M + 2 + j] for j in range(M)]; b.add(n, outward((np.r_[V, W], F)), c, "body", fuse=False, surface="skin")
    hexa = lambda x, y_, r, t=0.0: [(x + r * 1.25 * math.cos(math.pi / 3 * i + t), y_ + r * 0.85 * math.sin(math.pi / 3 * i + t)) for i in range(6)]
    for i, (x, y_, r) in enumerate(((114, 256, 11), (184, 222, 11), (218, 212, 9), (76, 278, 7))):
        plate(f"step{i}", hexa(x, y_, r, -0.3), BLUELT)
    for i, (x, y_, rx, rz, t) in enumerate(((102, 210, 14, 9, 0.35), (140, 207, 17, 10, -0.45), (160, 180, 8, 15, 0.1))):
        plate(f"spot{i}", [(x + rx * math.cos(a) * math.cos(t) - rz * math.sin(a) * math.sin(t), y_ + rx * math.cos(a) * math.sin(t) + rz * math.sin(a) * math.cos(t)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], WHITE)
    # the fins: three small fans on the brow, the great one of its back, those of the flanks, the tail's
    def fan(n, base, tips, d, bone, th=0.012):
        O = [base[0]] + tips + [base[1]]; O = [tuple(p[:2]) for p in C.spline([(*p, 0) for p in O], per=3, closed=True)]; pad(b, B, n, O, d, WHITE, bone, thick=th); c = np.mean(base, 0)
        for i, t in enumerate(tips[1:-1]):
            t = np.array(t, float); s = 1 if not callable(d) else 1
            for s in (1, -1):
                J(f"{n}r{i}{s}", tube([np.array(at(*(c + (t - c) * f), d)) + N * s * (th * 0.62 + 0.001) for f in (0.45, 0.72, 0.9)], [0.8 * Q, 1.6 * Q, 0.6 * Q], seg=6, per=5), bone, PALEDK)
    fan("crestA", [(74, 206), (106, 186)], [(58, 188), (64, 166), (84, 162), (102, 170)], 0.02, "body"); fan("crestB", [(96, 190), (124, 172)], [(90, 162), (100, 138), (120, 136), (128, 154)], 0.018, "body"); fan("crestC", [(134, 172), (166, 152)], [(132, 140), (144, 116), (164, 114), (174, 134)], 0.014, "body")
    fan("dorsal", [(360, 150), (394, 206)], [(362, 128), (374, 100), (404, 92), (432, 112), (450, 144), (450, 178), (430, 200)], 0.052, "body", 0.018); fan("caudal", [(320, 402), (312, 414)], [(304, 380), (284, 378), (264, 386), (252, 402), (270, 412), (296, 416)], 0.024, "tail")
    fan("flankR", [(376, 236), (400, 262)], [(372, 262), (382, 306), (386, 352), (398, 366), (412, 330), (412, 290)], 0.118, "finR", 0.016); fan("flankL", [(376, 236), (400, 262)], [(372, 262), (382, 306), (386, 352), (398, 366), (412, 330), (412, 290)], -0.135, "finL", 0.016)
    # the feelers
    for i, (L, R, d) in enumerate((([(182, 246), (232, 238), (290, 250), (340, 270), (370, 300)], [6, 2.6, 2.4, 2, 1], (0.118, 0.15, 0.165, 0.17, 0.17)), ([(70, 262), (44, 256), (24, 268), (12, 294)], [5, 2.6, 2.2, 1], (0.0, -0.01, -0.02, -0.03)), ([(172, 384), (182, 404), (206, 412), (228, 402), (222, 390), (206, 390)], [4, 3, 2.8, 2.6, 2.2, 1], (0.05, 0.06, 0.07, 0.074, 0.074, 0.074)), ([(268, 286), (290, 306), (322, 312)], [3, 2, 1], (0.12, 0.135, 0.14)), ([(252, 316), (264, 340), (290, 354)], [3, 2, 1], (0.1, 0.12, 0.13)))):
        P = [np.array(at(x, y_, e)) for (x, y_), e in zip(L, d)]; h = hit(*L[0]) if i != 1 else None
        if h is not None:
            P[0] = h - N * 0.004
        J(f"feeler{i}", tube(P, [r * Q for r in R], seg=10, per=9), c=WHITE)
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.036); C.share(ob, "tail", "body", 0.5)
    EYE = [(-1.0, -0.1), (-0.2, 0.3), (0.7, 0.75), (1.0, 0.5), (0.8, -0.4), (0.1, -0.85), (-0.7, -0.7)]
    def look(u, v):
        c = np.tile(srgb("#F4F6F8"), (len(u), 1)); c[np.hypot((u + 0.05) / 0.34, (v + 0.12) / 0.48) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(152, 252, 0.0), N * s * 0.96 - E * 0.24 + UP * 0.06) for s in (1, -1)], (0.0255, 0.0215), EYE, look, NAVYLT, rimwide=1.16, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    dondozo(*args())
