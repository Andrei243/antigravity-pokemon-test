# Quaquaval (No. 914) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/quaquaval.py -- <the export's Quaquaval.glb> <out.glb>
# From its two pictures: a dancer at carnival. A small white head and a yellow bill under a wave of blue hair, a brow
# like a scarlet wing and one pale plume; feathered sleeves flung to one side with long hands, the hip out, flared legs
# in chevrons on yellow feet; behind it a fan of water like a peacock's, its drops trailing away. The pictures face right
# and are mirrored. In the picture's pixels (512) on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash
BLUE, BLUELT, BLUEDK, SKY, SKYDK, WHITE, SHADE, RED, REDDK, YELLOW, YELLOWDK, INK = "#3644C0", "#5A6CE0", "#242C86", "#84DCEE", "#56AEC8", "#F0F6FA", "#BCC8DA", "#E2512A", "#AE3818", "#F2B450", "#C4842E", "#151A30"
B = L_.Short(256, 508, 0.00165, 0.97); Q = B.q; MX = lambda X: 512 - X; at = lambda X, Y, d=0.0: B.at(MX(X), Y, d); E, N, UP = -unit(*B.E), B.N, np.array([0, 0, 1.0])


def lock(b, name, L, R, d, bone, colour=BLUE, shade=BLUEDK, flat=0.6, surface="fur", tip=None, at_=0.55):
    """A plume along L; tip: the colour past the share at_ of its length."""
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=18, per=8), P, flat)); S = np.array(C.spline(P, per=16)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; c = np.tile(srgb(colour), (len(V), 1)); m = smoothstep(0.2, -0.9, o @ unit(*(N * 0.5 + UP * 0.8)))[:, None]
    if tip:
        t = i / (len(S) - 1); s_ = np.linalg.norm(V - S[i], axis=1) / (max(R) * Q); w = smoothstep(at_ - 0.02, at_ + 0.02, t + 0.10 * s_)[:, None]; c = c * (1 - w) + srgb(tip) * w
    b.add(name, (V, F), None, bone, tint=c * (1 - 0.3 * m), fuse=False, surface=surface)


def drop(b, name, p, q, w, d, bone, rim=None):
    """A drop of water lying in the picture's plane from its point p to its round end q; rim: a wider one of another colour behind."""
    p, q = np.array(p, float), np.array(q, float)
    for n_, k_, th, cc in (((("r", 1.42, 0.3, rim),) if rim else ()) + (("o", 1.0, 0.42, SKY), ("i", 0.52, 0.62, WHITE))):
        m = p + (q - p) * 0.6; a = m + (p - m) * k_ * (0.92 if n_ == "i" else 1); e = m + (q - m) * k_; ts = 1 - (1 - np.linspace(0, 1, 15)) ** 1.35; P = [at(*(a + (e - a) * t), d) for t in ts]; V, F = outward(squash(tube(P, [w * k_ * Q * (0.03 + 0.99 * math.sin(math.pi * min(1, t * 0.985) ** 1.35) ** 0.9) for t in ts], seg=22, per=2), P, th / k_ * 0.8)); b.add(name + n_, (V, F), cc, bone, fuse=False, surface="plastic")


def quaquaval(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone)
    # the body, the hip out
    A("neck", tube([at(254, 138, 0.02), at(254, 162, 0.012), at(252, 190, 0.006)], [13 * Q, 12 * Q, 19 * Q], seg=22, per=8), "head", WHITE); A("trunk", tube([at(252, 196, 0.004), at(246, 222, 0.0), at(228, 250, -0.004), at(218, 272, -0.004)], [23 * Q, 29 * Q, 37 * Q, 42 * Q], seg=30, per=9))
    # the legs in their flares
    A("legL", tube([at(206, 268, 0.018), at(202, 314, 0.036), at(206, 356, 0.046), at(210, 402, 0.05), at(214, 452, 0.05)], [40 * Q, 32 * Q, 21 * Q, 25 * Q, 36 * Q], seg=28, per=9), "legL"); A("legR", tube([at(240, 272, -0.01), at(276, 300, -0.01), at(292, 326, -0.012), at(278, 364, -0.028), at(272, 402, -0.034), at(270, 426, -0.036)], [36 * Q, 26 * Q, 20 * Q, 18 * Q, 24 * Q, 29 * Q], seg=26, per=9), "legR")
    for t, bn, p, d, TO in (("L", "legL", (218, 466), 0.056, [((204, 480), (184, 500), 0.09), ((228, 484), (244, 500), 0.11), ((248, 476), (276, 484), 0.084), ((206, 468), (182, 466), 0.01)]), ("R", "legR", (284, 444), -0.03, [((292, 460), (300, 480), 0.012), ((306, 462), (328, 486), 0.004), ((312, 450), (340, 462), -0.016), ((262, 444), (240, 440), -0.06)])):
        A("ankle" + t, tube([at(p[0] - 2, p[1] - 20, d - 0.004), at(*p, d)], [15 * Q, 15 * Q], seg=18), bn, YELLOW)
        for i, (m, e, dd) in enumerate(TO):
            A(f"toe{t}{i}", tube([at(*p, d), at(*m, (d + dd) / 2 + 0.004), at(*((np.array(m) + e) / 2), dd)], [13 * Q, 11 * Q, 11 * Q], seg=16, per=7), bn, YELLOW); k.add(f"tip{t}{i}", outward(tube([at(*(np.array(m) * (1 - v) + np.array(e) * v), dd + 0.001) for v in np.linspace(0.35, 1.05, 9)], [12.5 * Q * max(0.3, 1 - abs(2 * v - 0.92) ** 2.4) ** 0.5 for v in np.linspace(0, 1, 9)], seg=20, per=2)), RED, bn, fuse=False, surface="shell")
    # the sleeves and the long hands
    A("armR", tube([at(264, 206, 0.02), at(296, 200, 0.05), at(328, 204, 0.07), at(352, 212, 0.078)], [17 * Q, 17 * Q, 15 * Q, 14 * Q], seg=20, per=8), "wingR"); A("armL", tube([at(250, 214, -0.02), at(286, 244, -0.024), at(318, 266, -0.02), at(334, 272, -0.016)], [15 * Q, 14 * Q, 11 * Q, 11 * Q], seg=18, per=8), "wingL")
    for t, bn, p, r, FG in (("R", "wingR", (354, 212, 0.08), 7.2, [((376, 210), (396, 217), 0.094), ((386, 226), (410, 250), 0.09), ((374, 236), (384, 258), 0.1), ((360, 238), (364, 276), 0.104), ((348, 202), (358, 190), 0.1)]), ("L", "wingL", (336, 274, -0.014), 5.8, [((352, 270), (358, 262), -0.012), ((362, 282), (382, 292), -0.006), ((350, 292), (362, 310), 0.0), ((340, 296), (344, 316), 0.0)])):
        A("palm" + t, ell(at(*p), (r * 2 * Q, r * 1.6 * Q, r * 1.7 * Q), sub=4), bn)
        for i, (m, e, dd) in enumerate(FG):
            A(f"fing{t}{i}", tube([at(*p), at(*m, dd), at(*e, dd)], [r * Q, r * Q, r * 0.6 * Q], seg=14, per=7), bn)
    for i, (L, R, d) in enumerate((([(262, 212), (256, 232), (250, 250)], [13, 12, 1], 0.07), ([(276, 208), (276, 238), (270, 262)], [15, 15, 1], 0.082), ([(292, 208), (298, 242), (296, 270)], [16, 16, 1], 0.09), ([(308, 208), (318, 242), (324, 268)], [16, 15, 1], 0.094), ([(324, 208), (336, 234), (346, 254)], [14, 12, 1], 0.096))):
        lock(b, f"sleeve{i}", L, R, d, "wingR", tip=SKY, at_=0.62, flat=0.4)
    for i, (L, R, d) in enumerate((([(278, 250), (282, 280), (282, 300)], [13, 12, 1], -0.002), ([(292, 258), (300, 288), (304, 316)], [14, 13, 1], 0.0), ([(308, 266), (320, 288), (328, 304)], [12, 10, 1], 0.002))):
        lock(b, f"sleeveb{i}", L, R, d, "wingL", tip=SKY, at_=0.62, flat=0.4)
    for i, (L, R, d) in enumerate((([(252, 202), (232, 190), (222, 162)], [15, 17, 1], 0.036), ([(258, 206), (246, 208), (232, 212)], [14, 13, 1], 0.046), ([(258, 200), (278, 186), (290, 158)], [14, 16, 1], 0.026), ([(250, 206), (262, 214), (268, 206)], [13, 12, 4], 0.05), ([(246, 200), (230, 196), (216, 180)], [14, 15, 1], -0.03), ([(256, 200), (272, 194), (284, 178)], [13, 14, 1], -0.03))):
        lock(b, f"collar{i}", L, R, d, "body", SKY, SKYDK, 0.5)
    # the head, the bill
    A("skull", ell(at(254, 122, 0.022), (25 * Q, 24 * Q, 24 * Q), sub=5), "head", WHITE); b.add("bill", outward(tube([at(260, 120, 0.05), at(266, 134, 0.064), at(268, 148, 0.066), at(271, 160, 0.064)], [11 * Q, 12 * Q, 8 * Q, 1 * Q], seg=20, per=8)), YELLOW, "head", fuse=False, surface="shell"); b.add("bill2", outward(tube([at(258, 134, 0.05), at(256, 142, 0.058), at(254, 146, 0.06)], [6 * Q, 5 * Q, 2 * Q], seg=16, per=7)), YELLOWDK, "head", fuse=False, surface="shell")
    # the hair: one wave with three crests, the scarlet brow, the plume
    A("hair", tube([at(278, 88, 0.02), at(250, 82, 0.026), at(216, 80, 0.018), at(188, 74, 0.008)], [24 * Q, 33 * Q, 29 * Q, 20 * Q], seg=28, per=9), "head")
    for i, (L, R, d) in enumerate((([(236, 60), (196, 60), (158, 36)], [22, 17, 1], 0.028), ([(224, 74), (184, 72), (150, 48)], [22, 18, 1], 0.036), ([(224, 86), (186, 88), (152, 68)], [20, 16, 1], 0.03), ([(224, 72), (190, 62), (164, 44)], [22, 17, 1], -0.014), ([(218, 88), (184, 86), (160, 74)], [20, 15, 1], -0.022), ([(276, 70), (296, 78), (306, 94)], [20, 14, 1], 0.016), ([(214, 98), (194, 110), (190, 126), (204, 142)], [12, 10, 7, 1], -0.004))):
        lock(b, f"wave{i}", L, R, d, "head", BLUE if i % 2 else BLUELT, BLUEDK, 0.75)
    for i, (L, R, d) in enumerate((([(262, 111), (236, 97), (204, 99), (162, 86)], [8, 10, 11, 1], (0.074, 0.076, 0.062, 0.036)), ([(248, 104), (220, 104), (190, 109), (170, 103)], [6, 8, 8, 1], (0.076, 0.07, 0.052, 0.036)), ([(260, 111), (276, 99), (298, 101), (319, 90)], [8, 10, 10, 1], (0.074, 0.064, 0.044, 0.03)), ([(264, 107), (286, 105), (308, 110)], [6, 8, 1], (0.068, 0.052, 0.034)))):
        lock(b, f"brow{i}", L, R, d, "head", RED, REDDK, 0.6)
    lock(b, "plume", [(266, 100), (270, 74), (254, 36), (218, 2)], [5, 20, 25, 3], (0.074, 0.074, 0.06, 0.044), "head", SKY, SKYDK, 0.5, "plastic")
    b.add("plumeband", outward(squash(tube([at(278, 66, 0.078), at(262, 72, 0.092), at(246, 60, 0.082)], [4 * Q, 5 * Q, 4 * Q], seg=12, per=8), [at(278, 66, 0.078), at(262, 72, 0.092), at(246, 60, 0.082)], 0.8)), WHITE, "head", fuse=False, surface="plastic")
    # the fan of water and the drops that trail from it
    for i, (p, q, w) in enumerate((((180, 206), (128, 146), 17), ((178, 212), (108, 202), 16), ((186, 204), (194, 142), 14), ((182, 214), (138, 236), 12))):
        drop(b, f"fan{i}", p, q, w, -0.066 - 0.004 * i, "body", rim=BLUE if i < 3 else None)
    A("root", tube([at(214, 226, -0.03), at(186, 212, -0.062)], [20 * Q, 14 * Q], seg=18), c=SKY)
    for i, (p, q, w) in enumerate((((160, 230), (150, 268), 15), ((152, 272), (164, 326), 17), ((168, 330), (232, 354), 16))):
        drop(b, f"trail{i}", p, q, w, -0.064 + 0.01 * i, "body")
    # the chevrons
    X = lambda P: np.stack([MX(B.back(P)[0][:, 0]), B.back(P)[0][:, 1]], 1)
    def scallop(y0, x0, w, th=3.0):
        def f(P):
            x, y = X(P)[:, 0], X(P)[:, 1]; u = np.abs(((x - x0) / w + 0.5) % 1.0 - 0.5) * 2; return smoothstep(th + 0.7, th - 0.7, np.abs(y - (y0 - 9 * u ** 2)))
        return f
    for y in (396, 424):
        b.paint(scallop(y, 210, 25), SKY, on=["legL"])
    for y in (374, 400):
        b.paint(scallop(y, 274, 22, 2.6), SKY, on=["legR"])
    b.paint(scallop(244, 238, 24), SKY, on=["trunk"]); b.paint(lambda P: 0.55 * smoothstep(0.0, -0.07, P @ N), BLUEDK, on=["trunk", "leg", "arm"]); b.paint(lambda P: 0.45 * np.exp(-((X(P)[:, 0] - 196) / 10) ** 2 - ((X(P)[:, 1] - 296) / 26) ** 2) * (P @ N > 0), BLUELT, on=["legL"])
    ob = b.build(voxel=0.0056, smooth=4, band=0.004, wband=0.03)
    for t in ("legR", "legL", "wingR", "wingL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, -0.1), (-0.5, 0.6), (0.3, 0.7), (1.0, 0.2), (0.6, -0.6), (-0.2, -0.85), (-0.8, -0.6)]
    def look(u, v):
        c = np.tile(srgb("#F8FBFC"), (len(u), 1)); q = np.hypot(u / 0.56, (v - 0.05) / 0.74); c[q < 1] = srgb("#46B6D0"); c[q < 0.5] = srgb(INK); c[np.hypot((u + 0.16) / 0.13, (v - 0.32) / 0.18) < 1] = 1.0; return c
    L_.eyes(b, k, B, [(at(243, 127, 0.02), N * 0.94 - E * 0.3), (at(270, 126, 0.01), N * 0.6 + E * 0.8)], (0.0205, 0.0195), EYE, look, WHITE, rimwide=1.18, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    quaquaval(*args())
