# Furfrou (No. 676) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/furfrou.py -- <the export's Furfrou.glb> <out.glb>
# From its two pictures: a great poodle never yet clipped. A dark narrow face with a blue nose and a heavy blue lid under
# a storm of hair in long pointed locks, two ears that hang to the breast like curtains, a white coat in clean masses
# with tufts at the chest and heels, dark paws, a tail like a plume. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted; squash = sibling("hydreigon").squash
WHITE, SHADE, SHADEDK, DARK, DARKLT, BLUE, RED, INK = "#E9E4DB", "#C3BCB4", "#9C958F", "#4A4144", "#6A5F62", "#4E8AAE", "#CC3038", "#1C181A"
B = U.Board(282, 548, 0.0014, 0.0); Q = B.q; at = B.at


def lock(k, name, L, R, d, bone, flat=0.6, tone=1.0):
    """A lock of the coat: a tube along places of the picture to a point, shaded toward its under side."""
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=18, per=7), P, flat)); S = np.array(C.spline(P, per=16)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; c = srgb(WHITE) + (srgb(SHADE) - srgb(WHITE)) * smoothstep(0.2, -0.9, o @ unit(*(B.N * 0.4 + np.array([0, 0, 0.9]))))[:, None]; k.bird.add(name, (V, F), None, bone, tint=c * tone, fuse=False, surface="fur")


def furfrou(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone)
    A("trunk", tube([at(222, 352, 0.0), at(282, 366, 0.0), at(344, 370, -0.01), at(380, 380, -0.012)], [66 * Q, 58 * Q, 53 * Q, 48 * Q], seg=34, per=8)); A("neck", tube([at(220, 346, 0.0), at(204, 292, 0.0), at(208, 230, 0.0)], [62 * Q, 47 * Q, 40 * Q], seg=30, per=8))
    for n, L, R, d, t in (("legR", [(258, 384), (264, 446), (264, 498), (264, 522)], [44, 32, 29, 31], [0.045, 0.06, 0.065, 0.065], 1), ("legL", [(210, 392), (200, 448), (192, 488), (190, 506)], [40, 30, 26, 28], [-0.045, -0.06, -0.06, -0.06], 1), ("hindR", [(374, 386), (386, 436), (400, 484), (402, 514)], [49, 35, 27, 29], [0.035, 0.055, 0.06, 0.06], 1), ("hindL", [(330, 400), (336, 452), (346, 492), (348, 504)], [40, 29, 24, 25], [-0.05, -0.065, -0.065, -0.065], 1)):
        P = [at(x, y, e) for (x, y), e in zip(L, d)]; A(n, tube(P, [r * Q for r in R], seg=24, per=8), n); x, y = L[-1]; r = R[-1]; z = d[-1]
        k.add("paw" + n, ell(at(x - 5, y + 14, z + 0.016), (r * 0.98 * Q, r * 0.95 * Q, r * 0.5 * Q), sub=4), DARK, n, fuse=False, surface="skin")
        for i in range(3):
            k.add(f"toe{n}{i}", ell(at(x - 5 + (i - 1) * r * 0.62, y + 17, z + 0.016 + r * Q * (0.72 if i == 1 else 0.6)), (r * 0.36 * Q, r * 0.36 * Q, r * 0.36 * Q), sub=3), DARKLT if i == 1 else DARK, n, fuse=False, surface="skin")
        for i, (dx, dy, h) in enumerate(((30, -46, 12), (40, -20, 12), (34, 2, 10))):                 # the heel's feathers
            lock(k, f"heel{n}{i}", [(x + 10, y + dy * 0.4 + 6), (x + 10 + dx * 0.6, y + dy * 0.7 + 4), (x + 8 + dx, y + dy)], [h, h * 0.8, 0.8], z - 0.012, n)
        for i, dx in enumerate((-16, 0, 16)):
            lock(k, f"cuff{n}{i}", [(x + dx, y - 16), (x + dx * 1.2, y), (x + dx * 1.35, y + 13)], [11, 9, 0.8], z + 0.026 + 0.008 * (i == 1), n, 0.5)
    # the head: a dark narrow face in the white
    A("skull", ell(at(214, 190, 0.0), (52 * Q, 50 * Q, 50 * Q), sub=5), "head"); A("face", tube([at(196, 218, 0.022), at(164, 228, 0.034), at(136, 230, 0.04), at(124, 228, 0.042)], [31 * Q, 21 * Q, 13 * Q, 9 * Q], seg=26, per=8), "head", DARK); k.add("nose", ell(at(116, 223, 0.044), (12 * Q, 9 * Q, 8 * Q), sub=4), BLUE, "head", fuse=False, surface="skin")
    # the ears: long curtains
    for n, L, R, d in (("earR", [(238, 206), (246, 252), (246, 312), (240, 372)], [24, 29, 34, 27], [0.05, 0.075, 0.085, 0.085]), ("earL", [(182, 214), (166, 262), (160, 314), (156, 364)], [20, 24, 28, 23], [-0.045, -0.055, -0.06, -0.055])):
        sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d)]; V, F = squash(tube(P, [r * Q for r in R], seg=26, per=9), P, 0.5); A(n, (V, F), n)
    # the storm of hair: a mass and its locks, standing back from the brow; a fringe over the eyes
    A("mop", ell(at(228, 150, -0.004), (62 * Q, 62 * Q, 52 * Q), rot=(0, 14, 0), sub=5), "head")
    HL = (([(176, 172), (150, 158), (122, 146)], [22, 16, 1], 0.02), ([(180, 154), (152, 124), (134, 88)], [25, 18, 1], 0.01), ([(192, 132), (176, 104), (172, 76)], [24, 17, 1], -0.02), ([(206, 126), (208, 96), (220, 66)], [28, 20, 1], 0.012), ([(228, 122), (240, 94), (258, 74)], [30, 22, 1], 0.02), ([(248, 128), (278, 108), (312, 98)], [32, 24, 1], 0.026), ([(262, 144), (292, 132), (326, 130)], [32, 23, 1], 0.034), ([(268, 164), (296, 160), (324, 166)], [30, 21, 1], 0.03),
          ([(264, 182), (290, 190), (314, 204)], [28, 19, 1], 0.02), ([(256, 200), (276, 216), (298, 236)], [24, 16, 1], 0.012), ([(236, 124), (262, 96), (288, 84)], [28, 20, 1], -0.035), ([(260, 150), (292, 146), (318, 148)], [28, 20, 1], -0.04), ([(262, 184), (288, 206), (300, 224)], [25, 17, 1], -0.03))
    for i, (L, R, d) in enumerate(HL):
        lock(k, f"mop{i}", L, R, d, "head", 0.75)
    for i, (L, R, d) in enumerate((([(196, 156), (172, 176), (146, 202)], [19, 14, 0.8], [0.055, 0.064, 0.06]), ([(204, 152), (184, 178), (168, 210)], [18, 13, 0.8], [0.062, 0.072, 0.07]), ([(218, 152), (212, 178), (208, 202)], [20, 14, 0.8], [0.064, 0.078, 0.08]), ([(232, 160), (242, 176), (268, 178)], [18, 13, 0.8], [0.062, 0.076, 0.082]), ([(190, 160), (160, 182), (132, 194)], [18, 13, 0.8], [0.03, 0.03, 0.025]))):
        lock(k, f"fringe{i}", L, R, d, "head", 0.6)
    # tufts: the breast, the shoulder, under the belly
    for i, (p, q, r, d) in enumerate((((190, 318), (146, 306), 17, 0.02), ((188, 338), (148, 334), 16, 0.03), ((200, 356), (166, 366), 15, 0.045), ((276, 322), (320, 306), 18, 0.06), ((276, 342), (324, 336), 17, 0.066), ((268, 358), (306, 370), 16, 0.074), ((236, 408), (228, 438), 13, 0.05), ((296, 408), (300, 436), 13, 0.02), ((310, 406), (324, 430), 12, 0.0))):
        lock(k, f"tuft{i}", [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 2), q], [r, r * 0.8, 0.8], d, "body", 0.6)
    # the tail
    for i, (L, R, d) in enumerate((([(382, 356), (412, 326), (420, 276), (400, 210)], [24, 37, 29, 1], -0.012), ([(398, 344), (428, 322), (444, 296), (450, 264)], [22, 27, 18, 1], -0.004), ([(396, 352), (428, 346), (456, 322)], [20, 20, 1], 0.004), ([(404, 330), (430, 296), (428, 246)], [22, 23, 1], -0.024))):
        lock(k, f"tail{i}", L, R, d, "tail", 0.75)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.75 * smoothstep(0.02, -0.12, P @ B.N), SHADE, on=["trunk", "neck", "leg", "hind", "skull", "mop", "ear"]); b.paint(lambda P: 0.6 * smoothstep(392, 470, X(P)[:, 1]) * (X(P)[:, 1] < 470), SHADE, on=["trunk"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 1] - 214) / 7) ** 2) * (X(P)[:, 0] < 168), DARKLT, on=["face"])
    b.paint(lambda P: smoothstep(1.1, 0.95, np.hypot((X(P)[:, 0] - 190) / 34, (X(P)[:, 1] - 218) / 27)) * (P @ B.N > -0.04), DARK, on=["skull", "face", "neck"]); b.paint(lambda P: smoothstep(1.08, 0.94, np.hypot((X(P)[:, 0] - 196) / 21, (X(P)[:, 1] - 201) / 13)) * (P @ B.N > 0.0), BLUE, on=["skull", "face", "mop"])
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.04)
    for t in ("legR", "legL", "hindR", "hindL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, -0.3), (-0.4, 0.2), (0.3, 0.45), (1.0, 0.55), (0.95, -0.1), (0.4, -0.75), (-0.4, -0.75)]
    def look(u, v):
        c = np.tile(srgb("#F2EEEC"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.46, (v + 0.12) / 0.62); c[q < 1] = srgb(RED); c[q < 0.4] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(191, 214, 0.02), B.N - B.E * 0.36 + np.array([0, 0, 0.08])), (at(182, 214, 0.015), -B.N * 0.42 - B.E * 0.88 + np.array([0, 0, 0.12]))], (0.0245, 0.0165), EYE, look, BLUE, rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    furfrou(*args())
