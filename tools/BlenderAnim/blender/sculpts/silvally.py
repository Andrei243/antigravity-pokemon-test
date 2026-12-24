# Silvally (No. 773) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/silvally.py -- <the export's Silvally.glb> <out.glb>
# From its two pictures: a made thing with its mask thrown off. A white helm of a crest with three long plumes, a red and
# black mask of a face held by a bolt, a mane of white panels falling to the breast; green insect's claws for forelegs, one
# lifted; a dark hound's body with violet plates on it, and a blue tail that opens like a fish's round a white web.
# Laid out in the picture's pixels on latias.py's foreshortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted, pad = L_.U, L_.C, L_.D, L_.g, L_.painted, L_.pad; squash = sibling("hydreigon").squash
WHITE, SHADE, SHADEDK, GREY, DARK, DARKLT, GREEN, GREENLT, GREENDK, BLUE, BLUELT, VIOLET, RED, INK = "#EEF0F4", "#C3C9D6", "#98A0B2", "#A6ABB6", "#4A4446", "#6A6264", "#4E8A74", "#78B098", "#30604E", "#2E5E9A", "#4E86C4", "#5C4E8C", "#D83A36", "#1A181C"
B = L_.Short(268, 545, 0.0014, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def blade(k, name, L, R, d, bone, colour=WHITE, shade=SHADE, flat=0.45, surface="fur"):
    """A panel of the mane, a plume or a claw: a tube along places of the picture to a point, darker beneath."""
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=18, per=7), P, flat)); S = np.array(C.spline(P, per=16)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; c = srgb(colour) + (srgb(shade) - srgb(colour)) * smoothstep(0.3, -0.9, o @ unit(*(N * 0.5 + UP * 0.85)))[:, None]; k.bird.add(name, (V, F), None, bone, tint=c, fuse=False, surface=surface)


def silvally(src, out, memory=None):
    """memory: (its tone, the eye's) of the disc it carries, on the plumes, the tail's web, the bolts and the eyes."""
    deep = lambda c: "#" + "".join(f"{int(int(c[i:i + 2], 16) * 0.70):02X}" for i in (1, 3, 5)); FEATHER, FEATHERDK, WEB, DISC, IRIS = (memory[0], deep(memory[0]), memory[0], memory[0], memory[1]) if memory else (WHITE, SHADE, WHITE, GREY, "#F2F2F4")
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=DARK: b.add(n, s, c, bone)
    # the hound's body, its hind legs
    A("trunk", tube([at(206, 376, 0.0), at(262, 398, 0.0), at(318, 398, 0.0), at(358, 394, 0.0)], [47 * Q, 45 * Q, 46 * Q, 47 * Q], seg=32, per=8)); A("neck", tube([at(206, 372, 0.0), at(198, 326, 0.0), at(196, 280, 0.0)], [48 * Q, 34 * Q, 29 * Q], seg=28, per=8), c=WHITE)
    for n, L, R, d in (("hindR", [(358, 398), (376, 436), (394, 472), (396, 508), (384, 532)], [48, 38, 22, 18, 20], (0.03, 0.05, 0.055, 0.055, 0.058)), ("hindL", [(316, 414), (312, 450), (306, 486), (290, 512)], [38, 29, 18, 19], (-0.045, -0.055, -0.055, -0.052))):
        P = [at(x, y, e) for (x, y), e in zip(L, d)]; A(n, tube(P, [r * Q for r in R], seg=24, per=8), n); h = L[-1]
        for i, (x, y, z) in enumerate(((-22, 4, 0.0), (-18, 9, 0.018), (-4, 10, 0.026))):
            A(f"toe{n}{i}", tube([at(*h, d[-1]), at(h[0] + x, h[1] + y, d[-1] + z)], [16 * Q, 10 * Q], seg=16), n)
    # the green claws of the forelegs: the far one planted, the near one lifted
    A("legL", tube([at(196, 420, -0.03), at(184, 456, -0.02), at(160, 494, -0.01), at(136, 512, -0.005)], [23 * Q, 16 * Q, 12.5 * Q, 14 * Q], seg=20, per=8), "legL", GREEN); A("legR", tube([at(240, 414, 0.045), at(270, 444, 0.075), at(248, 456, 0.09), at(212, 446, 0.1), at(188, 442, 0.105)], [27 * Q, 23 * Q, 18 * Q, 13 * Q, 15 * Q], seg=22, per=8), "legR", GREEN)
    for n, d, T in (("legL", -0.004, ([(140, 508), (112, 514), (90, 524), (74, 528)], [(140, 510), (120, 522), (104, 530), (92, 532)], [(142, 512), (150, 522), (158, 530), (166, 532)])), ("legR", 0.108, ([(192, 438), (178, 452), (172, 472), (178, 490)], [(196, 440), (194, 460), (190, 480), (196, 498)], [(206, 444), (212, 462), (208, 480), (212, 494)], [(186, 436), (170, 444), (160, 460), (164, 476)]))):
        for i, L in enumerate(T):
            blade(k, f"claw{n}{i}", L, [9.5, 9, 6.5, 0.8], [d, d + 0.008 * (i % 3), d + 0.012 * (i % 3), d + 0.014 * (i % 3)], n, GREEN, GREENDK, 0.9, "shell")
    for i, (p, q, r) in enumerate((((246, 456), (236, 482), 11), ((262, 460), (258, 490), 12), ((278, 454), (282, 484), 12), ((288, 440), (300, 466), 10))):
        blade(k, f"tatter{i}", [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q], [r, r * 0.8, 0.8], 0.07, "legR", DARK, INK, 0.7)
    blade(k, "spurL", [(172, 474), (188, 470), (202, 460)], [8, 6, 0.8], -0.01, "legL", GREEN, GREENDK, 0.8, "shell")
    # the tail: two blue blades and the white web between them
    A("tailroot", tube([at(360, 372, -0.01), at(384, 364, -0.02)], [28 * Q, 20 * Q], seg=22), "tail", BLUE); blade(k, "tailA", [(372, 366), (404, 332), (442, 304), (486, 283)], [21, 19, 13, 0.8], [-0.02, -0.028, -0.034, -0.038], "tail", BLUE, "#1E406E", 0.5, "skin"); blade(k, "tailB", [(372, 368), (406, 396), (442, 430), (490, 453)], [21, 18, 12, 0.8], [-0.018, -0.026, -0.032, -0.036], "tail", BLUE, "#1E406E", 0.5, "skin")
    pad(b, B, "web", [(380, 364), (404, 338), (440, 312), (468, 298), (452, 322), (450, 342), (468, 350), (476, 370), (464, 384), (448, 388), (446, 408), (458, 434), (424, 410), (398, 386)], -0.03, WEB, "tail", thick=0.012)
    for i, L in enumerate(([(392, 366), (424, 358), (456, 352)], [(392, 370), (426, 378), (456, 384)], [(392, 362), (420, 336), (450, 314)], [(394, 374), (418, 394), (444, 414)])):
        k.add(f"ray{i}", outward(tube([at(x, y, -0.0215) for x, y in L], [2.6 * Q, 2.2 * Q, 0.6 * Q], seg=8, per=6)), FEATHERDK, "tail", fuse=False)
    # the head: a skull in white, the mask, the snout and jaw, the bolt
    A("skull", ell(at(172, 246, 0.01), (42 * Q, 40 * Q, 39 * Q), sub=5), "head", WHITE); A("mask", tube([at(164, 258, 0.022), at(140, 272, 0.034), at(114, 290, 0.04)], [37 * Q, 27 * Q, 13 * Q], seg=26, per=8), "head", RED); A("jaw", tube([at(172, 290, 0.02), at(152, 316, 0.034), at(134, 322, 0.04)], [23 * Q, 17 * Q, 9 * Q], seg=20, per=6), "head", GREY); b.add("maw", ell(at(136, 303, 0.075), (24 * Q, 9 * Q, 24 * Q), rot=(0, -28, 0)), "#C8403C", "head", carve=True)
    k.add("nosecap", hull([at(*p) for p in ((166, 276, 0.076), (136, 276, 0.076), (106, 288, 0.056), (108, 298, 0.05), (140, 292, 0.074), (166, 288, 0.078), (106, 290, 0.026), (120, 278, 0.03), (138, 284, 0.08))], merge=5), "#3A373C", "head", fuse=False, surface="metal"); k.add("cheekbar", outward(tube([at(188, 274, 0.074), at(164, 284, 0.08), at(130, 292, 0.074)], [6 * Q, 6.5 * Q, 2.5 * Q], seg=12, per=6)), "#C9CDD6", "head", fuse=False, surface="metal")
    for i, (x, y, z) in enumerate(((124, 297, 0.066), (140, 295, 0.076), (152, 292, 0.08))):
        p = np.array(at(x, y, z)); k.add(f"fang{i}", outward(tube([p, p - (0, 0, 5 * Q), p - (0, 0, 11 * Q)], [4 * Q, 3 * Q, 0.4 * Q], seg=10)), WHITE, "head", fuse=False, surface="shell")
    k.add("bolt", lathe(at(192, 272, 0.074), N, [(r * Q, h * Q) for r, h in ((0, -6), (14, -6), (15, 0), (13, 5), (0, 6))], seg=30), DISC, "head", fuse=False, surface="metal"); k.add("slot", outward(tube([at(185, 266, 0.0825), at(199, 278, 0.0825)], [1.8 * Q, 1.8 * Q], seg=8, per=3)), "#54565E", "head", fuse=False); k.add("boltL", lathe(at(176, 274, -0.046), -N, [(r * Q, h * Q) for r, h in ((0, -6), (14, -6), (15, 0), (13, 5), (0, 6))], seg=30), DISC, "head", fuse=False, surface="metal")
    # the helm: a crest of overlapping plates over the brow, its grey beak, the plumes
    for i, (L, R, d) in enumerate((([(152, 246), (128, 228), (118, 204), (136, 168), (168, 146)], [16, 25, 29, 28, 9], 0.012), ([(170, 240), (160, 210), (158, 182), (172, 152)], [20, 28, 26, 8], 0.034), ([(188, 238), (184, 212), (182, 186), (186, 168)], [18, 24, 21, 6], 0.045), ([(172, 240), (164, 208), (162, 180), (172, 154)], [20, 27, 25, 8], -0.016))):
        blade(k, f"helm{i}", L, R, d, "head", (WHITE, "#D6DBE6", "#C6CDDB", SHADE)[i], (SHADE, SHADEDK, SHADEDK, SHADEDK)[i], 0.6)
    k.add("helmbeak", hull([at(*p) for p in ((102, 238, 0.018), (112, 212, 0.034), (128, 206, 0.036), (134, 232, 0.036), (118, 252, 0.026), (114, 214, 0.0), (130, 226, 0.0), (120, 232, 0.042))], merge=5), GREY, "head", fuse=False, surface="metal")
    for i, (L, d) in enumerate((([(178, 164), (200, 122), (234, 72)], 0.01), ([(186, 186), (232, 160), (280, 130)], 0.02), ([(190, 222), (234, 216), (280, 210)], 0.026))):
        blade(k, f"plume{i}", L, [9, 15, 0.8], [d, d - 0.012, d - 0.024], "head", FEATHER, FEATHERDK, 0.4)
    # the mane: panels that fall over the neck and end in points
    PN = (([(204, 250), (230, 276), (266, 316)], [18, 21, 5], 0.044), ([(208, 272), (228, 306), (252, 342)], [17, 20, 5], 0.05), ([(200, 296), (214, 330), (222, 360)], [17, 19, 1], 0.054), ([(196, 330), (240, 354), (306, 380)], [24, 27, 1], 0.05), ([(204, 350), (232, 384), (266, 412)], [22, 23, 1], 0.06), ([(196, 350), (212, 396), (224, 440)], [22, 23, 1], 0.068), ([(182, 340), (184, 392), (188, 446)], [20, 22, 1], 0.056), ([(170, 336), (164, 384), (158, 436)], [18, 19, 1], 0.036), ([(178, 326), (166, 356), (156, 392)], [14, 14, 1], 0.036), ([(160, 336), (148, 372), (146, 400)], [15, 15, 1], 0.0),
          ([(196, 254), (222, 286), (250, 326)], [18, 20, 4], -0.036), ([(192, 280), (212, 322), (232, 354)], [18, 20, 1], -0.044), ([(200, 336), (240, 364), (288, 388)], [23, 25, 1], -0.046), ([(200, 350), (220, 396), (238, 426)], [22, 23, 1], -0.056), ([(180, 340), (180, 388), (178, 428)], [20, 20, 1], -0.042))
    for i, (L, R, d) in enumerate(PN):
        blade(k, f"mane{i}", L, R, d, "head" if i in (0, 1, 2, 10, 11) else "body", WHITE, SHADE if i % 2 else SHADEDK, 0.5)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.6 * smoothstep(0.0, -0.08, P @ N), INK, on=["trunk", "hind"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 1] - 368) / 14) ** 2) * (X(P)[:, 0] > 270), DARKLT, on=["trunk"]); b.paint(lambda P: 0.6 * smoothstep(0.02, -0.06, P @ N), SHADEDK, on=["neck", "skull"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 1] - 440) / 9) ** 2), GREENLT, on=["legR"])
    for O in ([(340, 402), (352, 396), (362, 404), (358, 418), (344, 418)], [(346, 422), (360, 420), (372, 430), (368, 446), (354, 444)], [(358, 448), (372, 448), (380, 460), (374, 472), (362, 466)], [(384, 486), (396, 484), (402, 496), (398, 508), (388, 506)], [(382, 510), (394, 512), (396, 524), (386, 528)], [(296, 478), (308, 474), (314, 488), (306, 500), (296, 494)]):
        b.paint(painted(B, O, ease=False), VIOLET, on=["hind", "trunk"])
    b.paint(painted(B, [(116, 280), (136, 256), (156, 236), (178, 236), (186, 254), (174, 284), (146, 290)]), RED, on=["skull", "mask"]); b.paint(lambda P: (P @ N < 0.005) * (X(P)[:, 0] < 168), RED, on=["mask"])
    ob = b.build(voxel=0.006, smooth=4, band=0.004, wband=0.035)
    for t in ("legR", "legL", "hindR", "hindL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, -0.55), (-0.45, 0.15), (0.2, 0.6), (1.0, 0.95), (0.9, 0.0), (0.4, -0.7), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u - 0.02) / 0.42, (v + 0.04) / 0.62); c[q < 1] = srgb(IRIS); c[q < 0.5] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(156, 255, 0.022), N - E * 0.36 + UP * 0.14), (at(146, 258, 0.02), -N * 0.5 - E * 0.8 + UP * 0.14)], (0.026, 0.0185), EYE, look, RED, rimwide=1.1, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    silvally(*args())
