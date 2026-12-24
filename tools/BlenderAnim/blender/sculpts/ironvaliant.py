# Iron Valiant (No. 1006) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ironvaliant.py -- <the export's Iron Valiant.glb> <out.glb>
# From its two pictures: a knight that is a machine in a gown. White plates on a black wire of a waist, a green dome of
# hair under one blade of glass, a gown of long white and green leaves open on two thin legs, and its two swords joined
# at the hilt and laid across its hip. In the picture's pixels (512) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, torus, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; blade = sibling("eternatus").blade; squash = sibling("hydreigon").squash
WHITE, SHADE, GREEN, GREENLT, GREENDK, DARK, DARKLT, PINK, PINKLT, TEAL, TEALLT, INK = "#ECEEF2", "#B6BAC8", "#58B25C", "#86D084", "#348040", "#34333C", "#55545F", "#E63C7E", "#F884B0", "#86D4CC", "#BCF0E8", "#17161C"
B = L_.Short(200, 508, 0.0018, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def lock(b, name, L, R, d, bone, colour, shade, flat=0.4, surface="plastic"):
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=20, per=9), P, flat)); S = np.array(C.spline(P, per=14)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; c = srgb(colour) + (srgb(shade) - srgb(colour)) * smoothstep(0.2, -0.9, o @ unit(*(N * 0.5 + UP * 0.8)))[:, None]; b.add(name, (V, F), None, bone, tint=c, fuse=False, surface=surface)


def ironvaliant(src, out):
    k = Kit(src, coat="plastic"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone); J = lambda n, s, bone="body", c=WHITE, m="plastic": b.add(n, outward(s), c, bone, fuse=False, surface=m); px = lambda O: [((x - B.X0) * Q * B.k, (B.ground - y) * Q) for x, y in O]
    # the breastplate, the wire of a waist, the ring of the hips
    A("breast", tube([at(152, 172, 0.0), at(152, 188, 0.006), at(152, 204, 0.006)], [24 * Q, 36 * Q, 20 * Q], seg=30, per=8)); A("waist", tube([at(152, 208, 0.0), at(152, 226, 0.0), at(151, 240, 0.0), at(150, 264, 0.0)], [12 * Q, 13 * Q, 8 * Q, 12 * Q], seg=20, per=8), c=DARK); J("hips", torus(at(150, 268, 0.0), unit(*(UP + N * 0.12)), 20 * Q, 15 * Q, seg=40, rseg=16)); J("heart", ell(at(156, 192, 0.066), (9 * Q, 5 * Q, 13 * Q), rot=(0, 0, 31), sub=4), c=PINK)
    # the legs, thin and flared
    for t, x, x1, y1, d in (("L", 138, 133, 470, -0.012), ("R", 167, 172, 506, 0.03)):
        J("leg" + t, tube([at(x, 278, d), at(x, 318, d), at(x + 1, 350, d), at(x1, 420, d), at(x1, y1, d)], [11 * Q, 10 * Q, 10 * Q, 13 * Q, 18 * Q], seg=24, per=8), "leg" + t); J("knee" + t, ell(at(x + 1, 348, d + 0.004), (12 * Q, 12 * Q, 13 * Q), sub=4), "leg" + t, "#D4D6E0")
        for i, o in enumerate((-9, 0, 8)):
            J(f"line{t}{i}", tube([at(x1 + o * 0.8, y1 - 40 + 6 * abs(i - 1), d + 0.0235 - 0.0006 * o * o * 0.1), at(x1 + o, y1 - 3, d + 0.0315 - 0.0009 * o * o * 0.1)], [1.6 * Q, 2 * Q], seg=8, per=4), "leg" + t, PINK)
    # the gown: green leaves within, white ones without, all round
    for i, (L, R, d) in enumerate((([(132, 262), (112, 330), (94, 410), (88, 472)], [10, 27, 22, 1], (0.012, 0.0, -0.01, -0.016)), ([(176, 262), (200, 330), (204, 410), (194, 474)], [10, 26, 21, 1], (0.01, 0.0, -0.01, -0.016)), ([(150, 262), (134, 340), (130, 430), (124, 486)], [12, 30, 24, 1], (-0.036, -0.075, -0.094, -0.1)), ([(158, 262), (178, 340), (184, 430), (178, 488)], [12, 30, 24, 1], (-0.036, -0.075, -0.094, -0.1)))):
        lock(b, f"inner{i}", L, R, d, "body", GREEN, "#4EA654", 0.3, "leaf")
    for i, (L, R, d) in enumerate((([(128, 262), (90, 316), (56, 400), (50, 496)], [10, 24, 23, 1], (0.0, 0.01, 0.016, 0.02)), ([(180, 262), (218, 320), (244, 408), (246, 492)], [10, 23, 22, 1], (0.0, 0.008, 0.012, 0.014)), ([(132, 262), (100, 326), (76, 410), (70, 488)], [10, 26, 23, 1], (-0.03, -0.062, -0.08, -0.086)), ([(174, 262), (206, 326), (230, 410), (232, 486)], [10, 26, 23, 1], (-0.03, -0.062, -0.08, -0.086)))):
        lock(b, f"outer{i}", L, R, d, "body", WHITE, "#E2E4EC", 0.35)
    lock(b, "hem", [(46, 380), (44, 430), (52, 494)], [1, 7, 1], (0.044, 0.046, 0.03), "body", PINK, PINK, 0.3)
    # the arms: plates that taper to small black hands
    P = lambda *p: np.array(at(*p)); b.add("shoulderL", hull([P(130, 174, 0.014), P(126, 196, 0.02), P(66, 176, 0.012), P(88, 206, 0.03), P(100, 184, 0.036), P(104, 194, -0.02), P(84, 214, 0.0), P(124, 184, -0.022)], merge=2), WHITE, "armL", fuse=False, surface="plastic"); J("foreL", tube([at(74, 196, 0.02), at(80, 226, 0.03), at(94, 258, 0.04), at(104, 280, 0.044)], [7 * Q, 16 * Q, 13 * Q, 8 * Q], seg=20, per=8), "armL"); J("handL", ell(at(107, 286, 0.046), (9 * Q, 8 * Q, 8 * Q), sub=4), "armL", DARK)
    J("upperR", tube([at(180, 180, 0.004), at(190, 206, 0.014), at(200, 228, 0.022)], [15 * Q, 15 * Q, 10 * Q], seg=20, per=8), "armR"); J("foreR", tube([at(196, 214, 0.024), at(210, 240, 0.036), at(226, 266, 0.05), at(234, 280, 0.054)], [8 * Q, 17 * Q, 12 * Q, 7 * Q], seg=20, per=8), "armR"); J("elbowR", tube([at(206, 192, 0.02), at(204, 214, 0.026), at(208, 232, 0.034)], [1 * Q, 10 * Q, 6 * Q], seg=16, per=7), "armR", "#D8DAE4"); J("handR", ell(at(236, 287, 0.058), (9 * Q, 8 * Q, 8 * Q), sub=4), "armR", DARK)
    # the double sword across its hip
    ds = 0.066; o = N * ds; J("hilt", tube([at(236, 287, ds), at(296, 303, ds)], [2.6 * Q] * 2, seg=12, per=4), "armR", PINK, "metal"); J("hilt2", tube([at(236, 287, ds), at(196, 272, 0.02), at(150, 256, -0.052), at(90, 238, -0.056)], [2.6 * Q] * 4, seg=12, per=6), "armR", PINK, "metal")
    for n_, O, dd in (("bladeR", [(290, 302), (326, 289), (366, 300), (412, 326), (456, 366), (492, 408), (448, 392), (400, 362), (350, 326)], ds), ("bladeL", [(20, 174), (24, 194), (44, 218), (74, 238), (112, 252), (104, 238), (82, 218), (54, 194)], -0.056)):
        O = np.array(O, float); b.add(n_, slab(px(O), N * dd, unit(*B.E), UP, 0.008), PINK, "armR", fuse=False, surface="metal"); c = O.mean(0); b.add(n_ + "e", slab(px(c + (O - c) * np.array((1.02, 1.09))), N * dd, unit(*B.E), UP, 0.0035), "#F4EEF2", "armR", fuse=False, surface="metal")
    for i, (x, y) in enumerate(((354, 312), (394, 334), (436, 368), (460, 384))):
        J(f"spark{i}", ell(at(x, y, ds + 0.004), (3.4 * Q, 2 * Q, 3.4 * Q), sub=3), "armR", WHITE)
    # the head
    A("face", ell(at(153, 140, 0.026), (28 * Q, 28 * Q, 23 * Q), sub=5), "head", DARK); A("neck", tube([at(152, 152, 0.0), at(152, 176, 0.0)], [10 * Q, 11 * Q], seg=18), "head", DARK)
    J("dome", ell(at(152, 112, -0.004), (45 * Q, 42 * Q, 36 * Q), sub=5), "head", GREEN); lock(b, "bangL", [(150, 84), (130, 104), (118, 134)], [16, 21, 4], (0.05, 0.064, 0.056), "head", GREEN, GREENDK, 0.6); lock(b, "bangM", [(158, 82), (158, 112), (152, 154)], [18, 21, 1], (0.054, 0.082, 0.088), "head", GREENLT, GREEN, 0.5); lock(b, "bangR", [(162, 86), (182, 106), (194, 138)], [16, 18, 2], (0.046, 0.054, 0.036), "head", GREEN, GREENDK, 0.6)
    for i, (L, R, d) in enumerate((([(116, 122), (98, 150), (92, 186)], [16, 24, 12], (0.0, 0.0, 0.0)), ([(188, 124), (198, 154), (200, 184)], [15, 20, 9], (-0.008, -0.01, -0.012)), ([(140, 118), (128, 150), (124, 176)], [24, 24, 6], (-0.05, -0.062, -0.058)), ([(166, 118), (176, 150), (180, 176)], [24, 24, 6], (-0.05, -0.062, -0.058)))):
        lock(b, f"bun{i}", L, R, d, "head", GREEN, GREENDK, 0.75)
    lock(b, "bunin", [(92, 146), (86, 166), (88, 188)], [2, 10, 5], (0.02, 0.028, 0.024), "head", PINK, PINK, 0.35); lock(b, "bunin2", [(196, 160), (197, 174), (196, 188)], [2, 7, 4], (0.01, 0.013, 0.01), "head", PINK, PINK, 0.35)
    for i, (p, q, w) in enumerate((((130, 128), (72, 108), 8), ((132, 138), (86, 134), 8), ((134, 146), (106, 152), 7), ((178, 130), (208, 106), 7), ((178, 140), (204, 134), 7), ((176, 148), (194, 152), 6))):
        blade(b, f"fin{i}", at(*p, 0.05 if i < 3 else 0.036), at(*q, 0.05 if i < 3 else 0.03), w * Q, 4 * Q, UP, "head", WHITE, mid=0.35)
    b.add("glass", hull([P(155, 0, 0.0), P(162, 24, 0.0), P(166, 72, 0.01), P(163, 104, 0.02), P(142, 92, 0.02), P(140, 72, 0.01), P(150, 48, 0.0), P(153, 70, 0.026), P(153, 70, -0.014)], merge=1), TEAL, "head", fuse=False, surface="metal")
    b.paint(lambda P_: 0.5 * smoothstep(0.0, -0.05, P_ @ N), SHADE, on=["breast"])
    b.build(voxel=0.0048, smooth=4, band=0.004, wband=0.026)
    EYE = [(-1.0, 0.75), (0.0, 0.45), (1.0, 0.1), (0.8, -0.55), (0.0, -0.8), (-0.8, -0.3)]
    def look(u, v):
        c = np.tile(srgb(PINK), (len(u), 1)); q = np.hypot((u - 0.1) / 0.62, (v + 0.12) / 0.6); c[q < 1] = srgb(PINKLT); c[q < 0.62] = srgb("#7A1C44"); return c
    L_.eyes(b, k, B, [(at(136, 139, 0.03), N * 0.96 - E * 0.28), (at(170, 141, 0.03), N * 0.96 + E * 0.28)], (0.0175, 0.0165), [(-x, y) for x, y in EYE][::-1], look, PINK, rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    ironvaliant(*args())
