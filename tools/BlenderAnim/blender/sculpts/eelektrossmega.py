# Mega Eelektross sculpted again from nothing, from its two pictures: a blue eel with a round toothed mouth, between two
# twins of white electric jelly, each a mouth stopped with a cross of gold and a long tail that waves behind.
#   blender --background --factory-startup --python sculpts/eelektrossmega.py -- <the export's Eelektross-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLUELT, BLUEDK, YEL, CREAM, RED, REDDK, WHITE, PEARL, GOLD, PINK, INK = "#1F5270", "#3C7898", "#143A52", "#F2DC48", "#EEE6A8", "#D84A50", "#7E1E28", "#FAFAFC", "#E8E8F0", "#F4B828", "#E46A88", "#17131A"
B = L_.Short(280, 440, 0.00172, 0.73); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def eelektrossmega(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=MAIN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0]; P2 = lambda O, soft=1.2: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)))
    def plate(n, O, z, bone, col, th=0.012, m="metal", lean=None):
        """A plate in the picture's plane, thick in its middle; z a depth, or a rule of X and Y."""
        O = np.array(O, float); c = O.mean(0); d = z if callable(z) else (lambda x, y: z); R = []
        for f, e in ((1.0, 0.0022), (0.55, th)):
            for x, y in c + (O - c) * f: R += [np.array(at(x, y, d(x, y))) + N * e, np.array(at(x, y, d(x, y))) - N * e]
        J(n, hull(R, merge=4), bone, col, m)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    def flat(n, L, R, bone, col, f=0.35, m="metal", sg=18):
        P = [at(*p) for p in L]; S = np.array(C.spline(P, per=14)); V, F = tube(P, [r * Q for r in R], seg=sg, per=9); V = np.array(V); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = (V - S[i]) @ N; J(n, (V - np.outer(o * (1 - f), N), F), bone, col, m)
    LIM = lambda n, L, R, bone, c=None, sg=26: A(n, T(L, R, sg), bone, *(() if c is None else (c,)))
    saw = lambda P, w=12, p=20, i=0: w * np.abs(((X(P)[:, i] / p) % 1) * 2 - 1); front = lambda f, z=0.0: (lambda P: f(P) * (P @ N > z)); above = lambda y, k=0.0, x0=0.0, soft=1.5: (lambda P: smoothstep(soft, -soft, X(P)[:, 1] - y - k * (X(P)[:, 0] - x0) - saw(P)))
    H_ = lambda n, P, bone="body", c=MAIN, m=3, s="shell": J(n, hull([np.array(at(*p)) for p in P], merge=m), bone, c, s); kx = float(np.linalg.norm(np.array(at(1, 0, 0)) - np.array(at(0, 0, 0)))); sheet = lambda n, P, th, c, bone="body", z=0.0, s="shell": J(n, slab([(x * kx, (-y) * Q) for x, y in P], np.array(at(0, 0, z)), B.E, UP, th), bone, c, s)
    def edged(n, P, z, bone="body", c=None, r=None, th=0.012, inset=5):          # a plate with a rim of gold
        c = c or MAIN; r = r or GOLD; m_ = np.mean(np.array(P, float), 0); sheet(n + "r", P, th, r, bone, z); sheet(n, [tuple(m_ + (np.array(p) - m_) * max(0.2, 1 - inset / max(1, np.linalg.norm(np.array(p) - m_)))) for p in P], th * 1.7, c, bone, z)
    def mouth(n, c, o, r, bone, cross):
        o = unit(*o); q = r * Q; c = np.array(at(*c)) + o * 0.92 * q; J(n, lathe(c, o, [(0, -0.10 * q), (0.92 * q, -0.30 * q), (1.08 * q, -0.10 * q), (1.12 * q, 0.14 * q), (1.0 * q, 0.34 * q), (0.80 * q, 0.34 * q), (0.70 * q, 0.16 * q), (0, 0.12 * q)], seg=40), bone, RED, "skin")
        a_ = unit(*np.cross(UP, o)); w = np.cross(o, a_); J(n + "in", lathe(c + o * 0.12 * q, o, [(0, 0), (0.74 * q, 0), (0.70 * q, 0.10 * q), (0, 0.13 * q)], seg=36), bone, WHITE if cross else REDDK)
        if cross: [J(f"{n}x{i}", hull([c + (d * e * 0.72 + s_ * f * 0.13) * q + o * h * q for e in (1, -1) for f in (1, -1) for h in (0.16, 0.30)], merge=1), bone, GOLD, "skin") for i, (d, s_) in enumerate(((a_, w), (w, a_)))]
        else: [J(f"{n}t{i}", tube([c + (a_ * math.cos(t) + w * math.sin(t)) * 0.92 * q + o * 0.30 * q, c + (a_ * math.cos(t) + w * math.sin(t)) * 0.80 * q + o * 0.66 * q, c + (a_ * math.cos(t) + w * math.sin(t)) * 0.56 * q + o * 0.92 * q], [0.25 * q, 0.19 * q, 0.03 * q], seg=14, per=5), bone, WHITE, "shell") for i, t in enumerate((0.6, 2.4, 3.7, 5.6))]
    LIM("body", [(108, 322, 0.030), (150, 288, 0.020), (200, 266, 0.0), (250, 266, -0.020), (296, 286, -0.030)], [41, 45, 44, 37, 28], "head"); LIM("ghost", [(270, 270, -0.024), (330, 262, -0.040), (390, 240, -0.050), (430, 206, -0.050), (446, 170, -0.050), (470, 146, -0.050)], [30, 24, 17, 12, 9, 10], "tail", WHITE); mouth("maw", (94, 336, 0.036), -E * 0.76 - UP * 0.42 + N * 0.52, 38, "head", False)
    for i, (x, y, u_, v) in enumerate(((276, 240, 312, 232), (286, 262, 322, 256), (290, 286, 324, 288), (282, 304, 312, 316))): tuft(f"frill{i}", x, y, u_, v, 0.0, 14, "head", WHITE)
    # the blue arm and its cream web
    J("armb", T([(146, 262, 0.0), (166, 236, -0.010), (206, 204, -0.016), (250, 172, -0.016), (284, 152, -0.016)], [15, 11, 9, 9, 13], 18), "armL", MAIN, "skin"); flat("webA", [(162, 250, -0.006), (204, 218, -0.014), (252, 182, -0.016), (272, 166, -0.016)], [15, 21, 14, 1], "armL", CREAM, 0.26, "skin", 18)
    for i, (x, y, u_, v) in enumerate(((200, 226, 228, 238), (226, 206, 250, 214))): tuft(f"webt{i}", x, y, u_, v, -0.010, 10, "armL", CREAM)
    # the twins
    LIM("twinL", [(36, 262, -0.060), (92, 222, -0.080), (160, 204, -0.096), (226, 212, -0.104), (270, 206, -0.104), (310, 172, -0.100), (350, 158, -0.100), (380, 142, -0.100)], [36, 38, 32, 22, 15, 10, 8, 10], "armL", WHITE); mouth("mawL", (28, 270, -0.056), -E * 0.84 - UP * 0.24 + N * 0.42, 35, "armL", True); LIM("twinR", [(276, 366, 0.080), (336, 322, 0.070), (398, 294, 0.056), (444, 250, 0.040), (470, 204, 0.030), (504, 192, 0.030), (524, 178, 0.030), (540, 152, 0.030)], [43, 44, 34, 21, 13, 9.5, 9, 11], "armR", WHITE); mouth("mawR", (264, 376, 0.086), -E * 0.66 - UP * 0.30 + N * 0.66, 41, "armR", True)
    for n, L, R, bone in (("finL", [(82, 210, -0.080), (74, 176, -0.080), (90, 152, -0.080), (120, 150, -0.080), (150, 144, -0.080)], [16, 21, 16, 8, 8], "armL"), ("finR", [(312, 300, 0.070), (306, 262, 0.074), (322, 232, 0.076), (356, 224, 0.076), (386, 208, 0.076)], [20, 25, 19, 9, 9], "armR"), ("finRb", [(318, 382, 0.090), (336, 408, 0.096), (356, 396, 0.096), (366, 372, 0.096), (376, 358, 0.096)], [14, 21, 14, 7, 8], "armR"), ("finG", [(290, 262, -0.050), (292, 236, -0.056), (310, 220, -0.056)], [10, 13, 1], "tail")): flat(n, L, R, bone, WHITE, 0.36, "skin", 20)
    for i, (L, bone) in enumerate((([(70, 194, -0.064), (80, 164, -0.066)], "armL"), ([(84, 200, -0.064), (94, 168, -0.066)], "armL"), ([(300, 282, 0.092), (310, 246, 0.094)], "armR"), ([(316, 286, 0.092), (326, 248, 0.094)], "armR"), ([(326, 390, 0.108), (340, 404, 0.112)], "armR"), ([(292, 256, -0.044), (296, 238, -0.046)], "tail"))): J(f"ray{i}", T(L, [3.4, 3.4], 8), bone, GOLD)
    [J(f"petal{i}", ell(at(332 + 13 * math.cos(t), 344 + 16 * math.sin(t), 0.142), (9.5 * Q, 9 * Q, 10 * Q), sub=3), "armR", GOLD) for i, t in enumerate(np.linspace(0, 2 * math.pi, 6)[:-1])]; J("petalc", ell(at(332, 344, 0.146), (8 * Q, 10 * Q, 13 * Q), sub=3), "armR", RED); [J(f"dotR{i}", ell(at(x, y, z), (6 * Q, 7 * Q, 7 * Q), sub=3), "armR", GOLD) for i, (x, y, z) in enumerate(((362, 326, 0.128), (380, 314, 0.120), (398, 304, 0.106)))]
    bl = P2([(118, 302), (132, 262), (150, 248), (176, 250), (158, 266), (182, 268), (162, 284), (176, 296), (150, 300), (152, 318), (132, 330)], 1.6); b.paint(front(bl, 0.0), YEL, on=["body"]); [J(f"dot{i}", ell(at(178 + 17 * i, 284 - 5 * i + 0.6 * i * i, 0.076 - 0.007 * i), (6.6 * Q, 6 * Q, 7.5 * Q), sub=3), "head", YEL) for i in range(6)]
    b.build(voxel=0.0068, smooth=4, band=0.003, wband=0.032)
    EYE = [(-1.0, -0.3), (-0.5, 0.4), (0.2, 0.7), (1.0, 0.5), (0.8, -0.2), (0.2, -0.7), (-0.5, -0.7)]
    def look(u_, v):
        c = np.tile(srgb(PINK), (len(u_), 1)); c[np.hypot((u_ + 0.05) / 0.36, (v + 0.02) / 0.42) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(138, 306, 0.024), N * s - E * 0.2) for s in (1, -1)], (0.022, 0.0185), EYE, look, YEL, rimwide=1.22, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    eelektrossmega(*args())
