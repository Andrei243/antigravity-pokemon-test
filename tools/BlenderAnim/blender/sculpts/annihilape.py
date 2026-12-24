# Annihilape (No. 979) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/annihilape.py -- <the export's Annihilape.glb> <out.glb>
# From its two pictures: rage that outlived its body. A ball of grey fur that burns upward in great white-tipped flames,
# some already come away; two red slits and a pink snout deep between hanging locks; broken black shackles on slate
# wrists and ankles, fists like hammers on arms too thin for them. In the picture's pixels (512) on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash
GREY, GREYDK, WHITE, SLATE, SLATELT, SLATEDK, BLACK, BLACKLT, PINK, PINKDK, RED, INK = "#A9A9B8", "#77778A", "#F2F2F6", "#5E6E80", "#8292A4", "#3E4A5A", "#2E2E34", "#4C4C54", "#EE7EA2", "#B84A70", "#E0302E", "#1B1A1F"
B = L_.Short(250, 508, 0.0017, 0.92); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def flame(b, name, L, R, d, bone="body", start=0.45, end=0.85, flat=0.72, root=GREY):
    """A tongue of fur along L that burns white toward its tip."""
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=20, per=9), P, flat)); S = np.array(C.spline(P, per=14)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); t = i / (len(S) - 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; w = smoothstep(start, end, t)[:, None]; c = srgb(root) * (1 - w) + srgb(WHITE) * w; m = smoothstep(0.25, -0.9, o @ unit(*(N * 0.5 + UP * 0.8)))[:, None]; b.add(name, (V, F), None, bone, tint=c * (1 - m * 0.26), fuse=False, surface="fur")


def annihilape(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone)
    A("ball", ell(at(248, 288, 0.0), (98 * Q, 92 * Q, 100 * Q), sub=5)); A("skirt", tube([at(252, 340, 0.0), at(252, 386, 0.0)], [82 * Q, 50 * Q], seg=30))
    # the limbs: thin, with great hands and feet
    A("armL", tube([at(172, 306, 0.02), at(116, 300, 0.05), at(82, 322, 0.076), at(62, 364, 0.09)], [20 * Q, 18 * Q, 20 * Q, 23 * Q], seg=22, per=9), "armL", SLATE); A("handL", ell(at(50, 410, 0.096), (35 * Q, 33 * Q, 42 * Q), sub=5), "armL", SLATE); A("armR", tube([at(330, 300, 0.0), at(384, 292, 0.02), at(420, 316, 0.046), at(432, 356, 0.06), at(438, 392, 0.07)], [20 * Q, 17 * Q, 18 * Q, 22 * Q, 25 * Q], seg=22, per=9), "armR", SLATE); A("handR", ell(at(450, 424, 0.076), (38 * Q, 35 * Q, 44 * Q), sub=5), "armR", SLATE)
    for t, bn, L in (("L", "armL", (((38, 442), (32, 462), 0.116), ((56, 446), (52, 470), 0.126), ((72, 436), (72, 458), 0.116), ((80, 408), (90, 430), 0.13))), ("R", "armR", (((476, 446), (476, 470), 0.09), ((458, 456), (456, 484), 0.112), ((438, 450), (438, 476), 0.112), ((420, 416), (410, 444), 0.108)))):
        for i, (m, e, d) in enumerate(L):
            A(f"fing{t}{i}", tube([at(m[0], m[1] - 14, d - 0.012), at(*m, d), at(*e, d)], [15 * Q, 13.5 * Q, 11 * Q], seg=16, per=7), bn, SLATE)
    A("legL", tube([at(196, 372, 0.03), at(168, 392, 0.05), at(172, 432, 0.056)], [22 * Q, 17 * Q, 17 * Q], seg=20, per=8), "legL", SLATE); A("legR", tube([at(312, 376, 0.0), at(348, 390, 0.016), at(338, 446, 0.02)], [22 * Q, 17 * Q, 17 * Q], seg=20, per=8), "legR", SLATE)
    for t, bn, p, d, TO in (("L", "legL", (164, 462), 0.062, ((112, 466, 0.066), (124, 476, 0.092), (144, 482, 0.108), (166, 482, 0.112))), ("R", "legR", (338, 474, ), 0.028, ((308, 490, 0.062), (326, 496, 0.078), (346, 496, 0.076), (362, 488, 0.06)))):
        A("foot" + t, ell(at(*p, d), ((40 if t == "L" else 33) * Q, 36 * Q, 25 * Q), sub=5), bn, SLATE)
        for i, (x, y, e) in enumerate(TO):
            A(f"toe{t}{i}", ell(at(x, y, e), (13 * Q, 13 * Q, 11 * Q), sub=4), bn, SLATE)
    # the shackles: hoops of iron with a broken link
    for n_, bn, p, q, r in (("cuffR", "armR", (430, 352, 0.058), (437, 384, 0.068), 28), ("cuffLl", "legL", (170, 412, 0.053), (171, 440, 0.057), 24), ("cuffLr", "legR", (342, 424, 0.018), (339, 456, 0.021), 24)):
        a, e = np.array(at(*p)), np.array(at(*q)); ax = unit(*(e - a)); m = (a + e) / 2; L = np.linalg.norm(e - a)
        for j, (rr, ln, cc) in enumerate(((r + 3, L, BLACK), (r + 6, L * 0.26, BLACKLT))):
            for s in ((0,) if j == 0 else (-1, 1)):
                b.add(f"{n_}{j}{s}", ring_band(m + ax * s * L * 0.4, ax, rr * Q, ln, 0.011), cc, bn, fuse=False, surface="metal")
    for i, (x, y, d) in enumerate(((462, 354, 0.086), (470, 374, 0.092))):
        b.add(f"link{i}", outward(tube([np.array(at(x, y, d)) + (E * math.cos(a) * 11 + UP * math.sin(a) * 9) * Q for a in np.linspace(0.6, 5.6, 14)], [4.5 * Q] * 14, seg=12, per=2)), BLACK, "armR", fuse=False, surface="metal")
    # the fire of it, from behind to the front
    for i, (L, R, d) in enumerate((
        ([(210, 250), (172, 206), (146, 160), (128, 134), (86, 124)], [34, 40, 31, 17, 1], (0.0, -0.01, -0.02, -0.02, -0.016)), ([(196, 280), (140, 246), (112, 206), (88, 186), (50, 186)], [30, 31, 24, 13, 1], (0.03, 0.036, 0.03, 0.024, 0.02)),
        ([(228, 236), (208, 168), (240, 118), (288, 90), (268, 34)], [38, 48, 42, 24, 1], (0.03, 0.03, 0.02, 0.01, 0.006)), ([(292, 240), (302, 178), (328, 136), (346, 80)], [42, 50, 28, 1], (0.0, -0.01, -0.02, -0.022)), ([(324, 266), (362, 214), (392, 172), (430, 132)], [36, 40, 27, 1], (0.03, 0.03, 0.02, 0.012)),
        ([(210, 260), (190, 214), (180, 196)], [44, 38, 14], (0.05, 0.05, 0.04)), ([(274, 250), (278, 206), (282, 178)], [46, 42, 16], (0.05, 0.05, 0.036)), ([(320, 280), (372, 256), (398, 250), (424, 226)], [30, 26, 15, 1], (0.0, -0.01, -0.016, -0.02)),
        ([(200, 240), (176, 180), (150, 128)], [44, 38, 1], (-0.08, -0.11, -0.12)), ([(250, 230), (246, 160), (232, 92)], [50, 46, 1], (-0.08, -0.11, -0.12)), ([(300, 240), (338, 184), (374, 140)], [44, 38, 1], (-0.08, -0.11, -0.12)), ([(190, 280), (140, 250), (96, 232)], [40, 32, 1], (-0.06, -0.09, -0.1)), ([(310, 280), (364, 250), (408, 200)], [40, 32, 1], (-0.06, -0.09, -0.1)))):
        flame(b, f"fire{i}", L, R, d)
    for i, (L, R, d) in enumerate((([(192, 226), (158, 252), (156, 300), (180, 344), (196, 378)], [15, 24, 22, 13, 1], (0.12, 0.13, 0.142, 0.15, 0.144)), ([(180, 244), (148, 284), (156, 330), (140, 374)], [18, 24, 17, 1], (0.09, 0.1, 0.11, 0.108)), ([(240, 226), (284, 234), (322, 276), (324, 316), (334, 366)], [14, 24, 25, 16, 1], (0.142, 0.15, 0.142, 0.144, 0.136)), ([(262, 226), (324, 236), (360, 274), (394, 312)], [14, 24, 18, 1], (0.12, 0.114, 0.1, 0.09)), ([(270, 236), (304, 270), (320, 312), (318, 340)], [12, 16, 11, 1], (0.144, 0.15, 0.15, 0.146)))):
        flame(b, f"lock{i}", L, R, d, start=0.55, end=0.95, flat=0.6)
    for i, (L, R, d) in enumerate((([(192, 350), (194, 400), (206, 444)], [26, 22, 1], 0.09), ([(220, 360), (222, 420), (236, 482)], [30, 27, 1], 0.1), ([(258, 360), (264, 412), (282, 462)], [30, 26, 1], 0.096), ([(290, 350), (302, 392), (324, 432)], [28, 22, 1], 0.074), ([(168, 330), (142, 344), (112, 352)], [22, 16, 1], 0.03), ([(166, 306), (130, 310), (96, 290)], [22, 16, 1], 0.0), ([(330, 320), (362, 330), (386, 316)], [22, 15, 1], 0.0), ([(210, 350), (204, 410), (214, 456)], [34, 28, 1], -0.09), ([(250, 356), (252, 426), (244, 482)], [38, 32, 1], -0.1), ([(292, 350), (302, 404), (300, 446)], [34, 28, 1], -0.09), ([(180, 336), (164, 382), (150, 408)], [26, 19, 1], -0.04), ([(322, 336), (338, 376), (358, 396)], [26, 18, 1], -0.04))):
        flame(b, f"beard{i}", L, R, d, start=1.5, end=2.0, flat=0.55)
    for i, (L, R, d) in enumerate((([(238, 72), (248, 40), (230, 18), (204, 0)], [1.5, 11, 10, 1], 0.0), ([(82, 152), (68, 142), (58, 124), (42, 104)], [2, 9, 8, 1], 0.02), ([(384, 132), (398, 108), (400, 88), (414, 60)], [1.5, 11, 9, 1], 0.0))):
        flame(b, f"wisp{i}", L, R, d, start=-1, end=0, flat=0.6)
    # the face: a band of dark under the brow, the snout, the marks of its anger
    X = lambda P: B.back(P)[0]; poly = lambda O, front=0.0, soft=1.4: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front)); b.paint(poly([(172, 284), (212, 296), (248, 296), (296, 274), (308, 294), (292, 326), (244, 336), (200, 334), (176, 316)], 0.05), "#3A3840", on=["ball"]); b.paint(lambda P: 0.6 * smoothstep(0.0, -0.1, P @ N), GREYDK, on=["ball", "skirt"]); b.paint(lambda P: 0.5 * smoothstep(0.03, -0.03, P @ N), SLATEDK, on=["arm", "leg"]); b.paint(lambda P: 0.4 * np.exp(-((X(P)[:, 0] - 40) / 12) ** 2 - ((X(P)[:, 1] - 396) / 22) ** 2), SLATELT, on=["handL"])
    from mathutils import Vector
    tree = b.skin(0.0066, 4); hit = lambda x, y: np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5), Vector(-N))[0]); s0 = hit(232, 322); b.add("snout", outward(ell(s0 + N * 0.004, (25 * Q, 15 * Q, 20 * Q), rot=(0, 0, 31), sub=5)), PINK, "body", fuse=False, surface="skin")
    for i, x in enumerate((-7, 7)):
        b.add(f"nostril{i}", outward(ell(s0 + N * (0.004 + 14.2 * Q) + E * x * Q, (2.6 * Q, 2 * Q, 5.5 * Q), sub=3)), PINKDK, "body", fuse=False, surface="skin")
    for i, (cx, cy) in enumerate(((244, 266), (276, 304))):
        for j in range(4):
            a = math.pi / 2 * j + 0.5; c = np.array((cx + 4 * math.cos(a), cy + 4 * math.sin(a))); L = [c + 8 * np.array((math.cos(a + 0.62), math.sin(a + 0.62))), c, c + 8 * np.array((math.cos(a - 0.62), math.sin(a - 0.62)))]; H = [hit(*p) + N * 0.0012 for p in L]; b.add(f"vein{i}{j}", outward(tube(H, [1.2 * Q, 1.7 * Q, 1.2 * Q], seg=8, per=4)), INK, "body", fuse=False, surface="skin")
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.036)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, 0.8), (0.0, 0.42), (1.0, -0.1), (0.7, -0.6), (0.0, -0.6), (-0.8, 0.0)]
    look = lambda u, v: np.tile(srgb(RED), (len(u), 1))
    L_.eyes(b, k, B, [(at(200, 308, 0.06), N * 0.96 - E * 0.2), (at(270, 301, 0.06), N * 0.98 + E * 0.1)], (0.036, 0.0225), EYE, look, "#3A3840", rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    annihilape(*args())
