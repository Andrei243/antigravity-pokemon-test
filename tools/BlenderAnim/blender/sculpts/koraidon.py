# Koraidon (No. 1007) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/koraidon.py -- <the export's Koraidon.glb> <out.glb>
# From its two pictures: a red dragon in its Apex Build, crouched like a runner on its marks. The black wheel of its
# throat swells its breast; long clawed hands; a crown of white plumes that burn blue and magenta at the root, one of
# them a whip that arches over all of it; a fan of the same plumes at each hip and a long low tail. The pictures face
# right and are mirrored. In the picture's pixels (512) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash; blade = sibling("eternatus").blade
RED, REDLT, REDDK, DARK, DARKLT, DARKDK, WHITE, WHITEDK, BLUE, BLUEDK, MAGENTA, GOLD, INK = "#DC3A34", "#F0605A", "#A02828", "#3A3C44", "#565A64", "#24262C", "#EEECEA", "#BEBBBC", "#3440C4", "#222C8C", "#CC48C0", "#F0C040", "#1A1318"
B = L_.Short(256, 508, 0.0016, 0.86); Q = B.q; MX = lambda X: 512 - X; at = lambda X, Y, d=0.0: B.at(MX(X), Y, d); E, N, UP = -unit(*B.E), B.N, np.array([0, 0, 1.0])


def plume(b, name, L, R, d, bone, stops, flat=0.35, fuse=False, surface="fur"):
    """A flat plume along L, its colour told by stops: (share of the length, colour)."""
    P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; sibling("hydreigon").B = B; V, F = outward(squash(tube(P, [r * Q for r in R], seg=14, per=8), P, flat)); S = np.array(C.spline(P, per=16)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); t = i / (len(S) - 1); K = np.array([srgb(c) for _, c in stops]); T = [s for s, _ in stops]; c = np.stack([np.interp(t, T, K[:, j]) for j in range(3)], 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; b.add(name, (V, F), None, bone, tint=c * (1 - 0.22 * smoothstep(0.2, -0.9, o @ unit(*(N * 0.5 + UP * 0.8))))[:, None], fuse=fuse, surface=surface)


FIRE = [(0, BLUE), (0.2, BLUE), (0.34, MAGENTA), (0.48, WHITE), (1, WHITE)]


def koraidon(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone)
    # the trunk that runs from the neck into the tail, the black wheel of the throat
    A("neck", tube([at(374, 168, 0.03), at(352, 192, 0.016), at(346, 226, 0.0)], [27 * Q, 34 * Q, 44 * Q], seg=28, per=8)); A("trunk", tube([at(346, 226, 0.0), at(350, 276, 0.0), at(340, 334, 0.0), at(312, 384, -0.01), at(262, 418, -0.03)], [45 * Q, 46 * Q, 39 * Q, 44 * Q, 34 * Q], seg=32, per=9)); A("tail", tube([at(270, 414, -0.025), at(212, 432, -0.04), at(160, 428, -0.045), at(110, 412, -0.045), at(64, 408, -0.04), at(18, 428, -0.035)], [33 * Q, 26 * Q, 19 * Q, 13 * Q, 9 * Q, 1.5 * Q], seg=24, per=9), "tail"); A("wheel", tube([at(384, 204, 0.03), at(390, 246, 0.036), at(376, 290, 0.03)], [31 * Q, 42 * Q, 32 * Q], seg=30, per=8), c=DARK)
    # the treads across the wheel
    for i in range(8):
        a = -1.25 + 2.5 * i / 7; m = np.array(at(384 + 36 * math.cos(a), 246 + 60 * math.sin(a), 0.036)); o = unit(*(E * math.cos(a) * 1.0 - UP * math.sin(a) * 0.7)); w = N
        for s in (1, -1):
            p = m + w * s * 14 * Q; b.add(f"tread{i}{s}", hull([p + w * u * 12 * Q + np.cross(w, o) * v * 5 * Q + o * z * Q for u in (1, -1) for v in (1, -1) for z in (-14, 6 - 3 * (u * s > 0))], merge=2), DARKLT, "body", fuse=False, surface="leather")
    # the near leg, bent under it; the far one set out in front
    A("legL", tube([at(330, 356, 0.05), at(282, 372, 0.09), at(252, 396, 0.105), at(242, 440, 0.095), at(234, 474, 0.09)], [40 * Q, 36 * Q, 30 * Q, 25 * Q, 23 * Q], seg=28, per=9), "legL"); A("legR", tube([at(352, 366, -0.03), at(400, 372, -0.02), at(436, 392, -0.01), at(426, 440, -0.02), at(414, 474, -0.025)], [38 * Q, 33 * Q, 26 * Q, 24 * Q, 21 * Q], seg=26, per=9), "legR")
    FT = (("L", "legL", (230, 484), 0.095, [((196, 492), (148, 500), 0.09), ((206, 498), (172, 507), 0.125), ((232, 500), (222, 508), 0.145), ((252, 492), (274, 494), 0.11)], 20), ("R", "legR", (414, 482), -0.022, [((396, 492), (382, 500), 0.004), ((432, 494), (458, 502), 0.012), ((450, 488), (496, 492), -0.012)], 18))
    for t, bn, p, d, TO, r in FT:
        A("foot" + t, ell(at(*p, d), (26 * Q, 27 * Q, r * Q), sub=4), bn)
        for i, (m, e, dd) in enumerate(TO):
            A(f"toe{t}{i}", tube([at(*p, d), at(*m, (d + dd) / 2 + 0.004), at(*e, dd)], [17 * Q, 13 * Q, 3 * Q], seg=16, per=7), bn); blade(b, f"nail{t}{i}", at((m[0] + e[0]) / 2, (m[1] + e[1]) / 2 - 1, (d + dd * 3) / 4 + 0.004), at(e[0] + (6 if e[0] > p[0] else -6), e[1] + 1, dd + 0.004), 9 * Q, 7 * Q, UP, bn, WHITE, mid=0.3)
    # the arms and the long hands
    A("armL", tube([at(330, 262, 0.05), at(290, 246, 0.085), at(252, 272, 0.125), at(232, 312, 0.155), at(226, 338, 0.17)], [30 * Q, 27 * Q, 21 * Q, 19 * Q, 21 * Q], seg=22, per=9), "armL"); A("armR", tube([at(372, 280, -0.03), at(408, 300, -0.02), at(430, 326, 0.0), at(440, 344, 0.01)], [22 * Q, 16 * Q, 13 * Q, 14 * Q], seg=18, per=8), "armR")
    HN = (("L", "armL", (228, 342, 0.172), [((205, 358), (194, 384), 0.16), ((220, 372), (220, 402), 0.184), ((240, 370), (248, 398), 0.19), ((258, 352), (284, 370), 0.18)], 10.5), ("R", "armR", (441, 346, 0.012), [((428, 356), (420, 372), 0.012), ((444, 362), (446, 380), 0.03), ((456, 358), (468, 374), 0.026), ((458, 346), (474, 356), 0.01)], 8.5))
    for t, bn, p, FG, r in HN:
        for i, (m, e, dd) in enumerate(FG):
            A(f"fing{t}{i}", tube([at(*p), at(*m, (p[2] + dd) / 2 + 0.006), at(*e, dd)], [r * 1.25 * Q, r * Q, r * 0.35 * Q], seg=14, per=7), bn); blade(b, f"claw{t}{i}", at((m[0] + e[0] * 2) / 3, (m[1] + e[1] * 2) / 3, dd + 0.002), at(e[0] * 1.0 + (e[0] - m[0]) * 0.35, e[1] + (e[1] - m[1]) * 0.35, dd - 0.002), r * 0.55 * Q, r * 0.5 * Q, E, bn, WHITE, mid=0.3)
    # the head
    A("skull", tube([at(368, 158, 0.036), at(388, 156, 0.05), at(404, 164, 0.06), at(420, 172, 0.066)], [25 * Q, 25 * Q, 18 * Q, 11 * Q], seg=26, per=8), "head"); A("jaw", tube([at(376, 174, 0.044), at(398, 180, 0.058), at(412, 182, 0.063)], [16 * Q, 12 * Q, 7 * Q], seg=20, per=7), "head")
    for i, (L, R, d) in enumerate((([(384, 150), (376, 132), (374, 112)], [9, 8, 1], 0.09), ([(396, 148), (392, 130), (390, 114)], [8, 7, 1], 0.036), ([(362, 150), (356, 140), (344, 132)], [10, 8, 1], 0.08))):
        plume(b, f"horn{i}", L, R, d, "head", [(0, RED), (1, REDLT)], 0.7, surface="scales")
    for i, (x, y, L) in enumerate(((414, 172, 6), (400, 174, 7), (410, 181, 4.5), (396, 183, 4.5))):
        blade(b, f"fang{i}", at(x, y, 0.079), at(x + 2, y + (L if i < 2 else -L), 0.083), 4.5 * Q, 3 * Q, E, "head", WHITE)
    # the crown
    for i, (tip, w, d0, d1) in enumerate((((330, 92), 11, 0.03, 0.0), ((352, 50), 13, 0.02, -0.03), ((378, 42), 13, 0.0, -0.06), ((440, 16), 15, 0.02, -0.05), ((470, 34), 14, 0.03, -0.01), ((488, 38), 15, 0.045, 0.03), ((497, 80), 14, 0.055, 0.05))):
        c = np.array((404, 140)); t = np.array(tip); plume(b, f"crown{i}", [tuple(c), tuple(c + (t - c) * 0.33), tuple(c + (t - c) * 0.68), tip], [9, w, w * 1.05, 1], np.linspace(d0, d1, 4), "head", FIRE, 0.3)
    plume(b, "whip", [(404, 148), (418, 106), (404, 56), (356, 12), (300, 10), (262, 48), (238, 122), (202, 188), (160, 222), (126, 212)], [13, 14, 9.5, 7, 6.5, 6.2, 6, 5.6, 5, 2.5], (0.06, 0.066, 0.062, 0.056, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05), "plume", [(0, BLUE), (0.08, BLUE), (0.16, MAGENTA), (0.27, WHITE), (1, WHITE)], 0.85); plume(b, "whip2", [(362, 176), (318, 178), (284, 198), (252, 206), (240, 194)], [7, 6, 5, 4.5, 2], -0.04, "head", [(0, WHITEDK), (1, WHITE)], 0.85)
    plume(b, "lockA", [(410, 142), (440, 146), (462, 138), (482, 122)], [15, 13, 9, 1], (0.07, 0.08, 0.08, 0.076), "head", [(0, BLUE), (0.55, BLUE), (0.8, MAGENTA), (1, MAGENTA)], 0.6); plume(b, "lockB", [(412, 144), (434, 154), (442, 170), (436, 192)], [13, 10, 8, 1], (0.074, 0.088, 0.09, 0.09), "head", [(0, BLUE), (1, BLUEDK)], 0.6); plume(b, "lockC", [(388, 146), (404, 130), (420, 128)], [11, 15, 8], (0.07, 0.07, 0.06), "head", [(0, BLUE), (1, BLUE)], 0.7)
    # the spines down its nape, the plume at its shoulder
    for i, (r, tip) in enumerate((((364, 146), (338, 124)), ((352, 160), (320, 142)), ((342, 176), (304, 156)), ((334, 194), (296, 178)), ((330, 214), (298, 206)))):
        for s in (1, -1):
            r_ = np.array(r); t_ = np.array(tip); plume(b, f"nape{i}{s}", [tuple(r_), tuple((r_ + t_) / 2 + (1, 3)), tuple(t_)], [12, 10, 1], (0.0 + s * 0.012, s * 0.018 - 0.004, s * 0.022 - 0.008), "head" if i < 2 else "body", [(0, BLUE), (1, BLUE if s > 0 else BLUEDK)], 0.55)
    plume(b, "cape", [(336, 262), (338, 236), (318, 212), (280, 212), (236, 236)], [14, 18, 17, 12, 1], (0.085, 0.09, 0.09, 0.088, 0.08), "body", [(0, BLUEDK), (0.3, BLUE), (1, BLUE)], 0.55); plume(b, "cape2", [(326, 262), (320, 232), (292, 214), (262, 226)], [12, 15, 12, 1], -0.07, "body", [(0, BLUEDK), (1, BLUE)], 0.55)
    # the fans at its hips
    for s in (1, -1):
        for i, (tip, w) in enumerate((((214, 246), 12), ((168, 248), 14), ((142, 304), 15), ((146, 366), 15), ((160, 418), 14), ((196, 456), 13))):
            c = np.array((302, 336)); t = np.array(tip) + (0 if s > 0 else 8); blue = i == 0; plume(b, f"fan{i}{s}", [tuple(c), tuple(c + (t - c) * 0.32), tuple(c + (t - c) * 0.7), tuple(t)], [10, w * 1.2, w * 1.15, 1], [s * v for v in (0.03, 0.05 + 0.002 * i, 0.066, 0.078)], "body", [(0, BLUE), (1, BLUE)] if blue else [(0, BLUE), (0.28, BLUE), (0.42, MAGENTA), (0.52, WHITE), (1, WHITE)], 0.3)
    # what is painted
    X = lambda P: np.stack([MX(B.back(P)[0][:, 0]), B.back(P)[0][:, 1]], 1); poly = lambda O, front=0.0, soft=1.4: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(352, 300), (376, 306), (372, 340), (366, 372), (352, 404), (322, 436), (262, 456), (200, 462), (150, 452), (156, 424), (200, 424), (262, 420), (300, 400), (322, 372), (336, 336)], -1), DARK, on=["trunk", "tail"])
    for x, y0, y1 in ((176, 420, 452), (204, 424, 460), (234, 424, 462), (264, 420, 458), (294, 404, 448)):
        b.paint(poly([(x - 2, y0), (x + 2, y0), (x + 9, y1), (x + 5, y1)], -1, 0.8), DARKDK, on=["trunk", "tail"])
    b.paint(poly([(330, 300), (352, 296), (356, 330), (348, 372), (332, 388), (322, 370), (338, 338)], 0.0), WHITE, on=["trunk"]); b.paint(poly([(300, 372), (336, 358), (346, 372), (332, 396), (304, 402), (276, 396)], 0.04), WHITE, on=["legL", "trunk"]); b.paint(poly([(352, 384), (370, 372), (410, 398), (430, 408), (396, 410), (368, 404)], -0.02), WHITE, on=["legR"])
    for i in range(6):
        x = 142 - 17 * i; b.paint(poly([(x - 8, 392 + 0.1 * (142 - x)), (x + 8, 392), (x - 1, 414 - 1.4 * i)], -1, 0.8), WHITE, on=["tail"])
    for O in ([(258, 264), (270, 256), (268, 272), (256, 278)], [(276, 250), (288, 246), (288, 260), (274, 264)], [(304, 250), (324, 252), (338, 270), (342, 296), (330, 276), (314, 264)]):
        b.paint(poly(O, 0.04, 1.0), WHITE, on=["armL", "trunk"])
    for i, (tip, a) in enumerate((((344, 206), (374, 206)), ((336, 232), (366, 230)), ((342, 262), (368, 256)), ((352, 286), (372, 278)))):   # flames of red over the white rim of the wheel
        x, y = tip; u, v = a; b.paint(poly([(x - 12, y - 1), (u - 14, v - 14), (u + 2, v), (u - 14, v + 14)], 0.02, 1.0), WHITE, on=["neck", "trunk"])
    WA = lambda P: (X(P)[:, 0] - 386) / 40; WB = lambda P: (X(P)[:, 1] - 247) / 78; WR = lambda P: np.hypot(WA(P), WB(P)); WT = lambda P: np.arctan2(WB(P), WA(P))
    b.paint(lambda P: smoothstep(0.62, 0.66, WR(P)) * smoothstep(0.24, 0.14, np.abs((WT(P) / 0.42) % 1.0 - 0.5)), "#6A6E7A", on=["wheel"]); b.paint(lambda P: smoothstep(0.045, 0.025, np.abs(WR(P) - 0.6)), "#7C808C", on=["wheel"]); b.paint(lambda P: smoothstep(0.34, 0.28, WR(P)), "#50545E", on=["wheel"])
    b.paint(lambda P: 0.55 * smoothstep(0.0, -0.08, P @ N), REDDK, on=["neck", "arm", "leg", "skull"]); b.paint(lambda P: 0.4 * np.exp(-((X(P)[:, 0] - 268) / 26) ** 2 - ((X(P)[:, 1] - 372) / 12) ** 2) * (P @ N > 0), REDLT, on=["legL"])
    tree = b.skin(0.0058, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(424, 176), (412, 178), (398, 174), (384, 176)]], 0.02, "head", 0.0013)
    ob = b.build(voxel=0.0058, smooth=4, band=0.004, wband=0.034); C.share(ob, "tail", "body", 0.6); C.share(ob, "head", "body", 0.8)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(1.0, 0.75), (0.0, 0.45), (-1.0, -0.1), (-0.7, -0.6), (0.1, -0.7), (0.8, -0.2)]
    def look(u, v):
        c = np.tile(srgb(GOLD), (len(u), 1)); q = np.hypot((u + 0.15) / 0.16, (v + 0.08) / 0.55); c[q < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(391, 159, 0.05), N * 0.97 + E * 0.18), (at(391, 159, 0.03), -N * 0.9 + E * 0.42)], (0.021, 0.0145), [(-x, y) for x, y in EYE][::-1], look, RED, rimwide=1.18, cut=(0.12, 0.5), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    koraidon(*args())
