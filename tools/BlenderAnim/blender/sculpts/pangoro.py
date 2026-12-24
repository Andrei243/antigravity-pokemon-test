# Pangoro sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pangoro.py -- <the export's Pangoro.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a brawler with a code. The feet
# are planted wide, one fist cocked by the ear and one held out; the little white head juts on its bull neck, eyes slits, teeth
# bared, a sprig of bamboo in the corner of the mouth; grey fur stands up in a collar, hangs over the white belly in points, and
# flies out behind him like a coat thrown over the shoulders.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
GREY, GREYDK, GREYLT, FIST, FISTLT, WHITE, WHITEDK, CUFF, CLAW, INK, GREEN, TEETH, COAT = "#7A7C7E", "#4A4C50", "#9C9EA0", "#4C5056", "#6A6E76", "#F2EFE6", "#C6C0B2", "#9A9EA2", "#1E242C", "#121418", "#2FA05C", "#FAFAF6", "#5E6064"
q = 0.00200


def pangoro(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = sibling("frogadier").pressed(150, 310, 0.86)(b, q, 245, 491, slope=-0.16)
    V.lump("belly", "body", 246, 346, 4, (84, 78, 68), GREY, 0, sub=5, fuse=True); V.flesh("chest", "body", [(238, 304, 0, 76), (232, 266, 0, 66), (218, 236, 0, 46), (204, 220, 0, 34)], GREY, seg=30)
    V.lump("skull", "head", 172, 202, 22, (36, 37, 35), WHITE, 0, sub=5, fuse=True); V.flesh("muzzle", "head", [(164, 220, 34, 26), (152, 228, 44, 18), (146, 230, 48, 13)], WHITE, seg=20); V.flesh("jaw", "head", [(176, 226, 30, 26), (174, 244, 28, 17), (182, 256, 22, 7)], WHITE, seg=18); face = b.skin(0.0080, 4)
    V.flesh("armL", "armL", [(198, 286, 2, 38), (164, 306, 12, 34), (126, 322, 22, 33), (92, 320, 32, 28), (80, 310, 36, 25)], GREY, seg=24); V.flesh("armR", "armR", [(272, 262, 6, 50), (316, 246, 12, 42), (338, 218, 18, 36), (330, 188, 26, 33), (312, 176, 34, 29)], GREY, seg=26)
    V.flesh("legL", "legL", [(206, 384, 4, 44), (166, 398, 14, 40), (154, 434, 18, 35), (152, 468, 22, 32)], GREY, seg=26); V.flesh("footL", "legL", [(146, 476, 28, 25), (124, 482, 50, 18), (114, 486, 58, 13)], GREY, seg=18); V.flesh("legR", "legR", [(306, 380, 4, 54), (340, 408, 10, 46), (356, 446, 16, 38), (358, 474, 20, 35)], GREY, seg=26); V.flesh("footR", "legR", [(362, 480, 34, 26), (370, 488, 52, 18)], GREY, seg=18)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["belly", "chest", "arm", "leg", "foot"]; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); front = lambda P: smoothstep(-6, 6, D(P))
    b.paint(lambda P: 0.55 * smoothstep(0, -66, D(P)), GREYDK, on=on); b.paint(lambda P: 0.5 * smoothstep(396, 426, Y(P)), GREYDK, on=["belly"]); b.paint(sun((262, 250), (34, 22), 0.6), GREYLT, on=["chest", "armR"]); b.paint(sun((150, 398), (18, 30), 0.6), GREYLT, on=["legL"]); b.paint(sun((330, 410), (20, 34), 0.6), GREYLT, on=["legR"])
    white = lambda P: lx.poly_mask(X(P), Y(P), [(176, 262), (250, 262), (300, 296), (326, 318), (324, 340), (306, 366), (284, 380), (256, 396), (236, 410), (204, 396), (178, 374), (166, 340), (170, 300)], edge=4.0); b.paint(lambda P: white(P) * front(P), WHITE, on=["belly", "chest"]); b.paint(lambda P: 0.6 * white(P) * front(P) * smoothstep(356, 404, Y(P)), WHITEDK, on=["belly"]); b.paint(lambda P: 0.45 * smoothstep(240, 262, Y(P)), WHITEDK, on=["jaw", "muzzle"])
    F = lambda n, bone, L, c, f=0.5: V.leaf(n, bone, L, c, f, seg=6)
    def fringe(n, bone, C, c, w):
        for i, (x0, y0, d0, x, y, d) in enumerate(C):
            F(f"{n}{i}", bone, [(x0, y0, d0, w), (x0 * 0.45 + x * 0.55, y0 * 0.45 + y * 0.55, d0 * 0.4 + d * 0.6 + 3, w * 0.82), (x, y, d, 0.9)], c[i % len(c)])
    G2 = (GREY, "#6E7072", GREYLT)
    fringe("apron", "body", [(192, 266, 66, 186, 312, 74), (208, 262, 70, 207, 306, 78), (224, 268, 72, 240, 313, 80), (246, 272, 70, 282, 317, 76), (270, 280, 62, 318, 322, 62), (176, 270, 56, 172, 330, 60), (200, 264, 68, 197, 296, 77)], G2, 19); fringe("ruff", "body", [(184, 262, 50, 136, 262, 46), (186, 272, 52, 142, 276, 50), (212, 226, 20, 234, 168, 0), (208, 224, 14, 219, 173, -4), (222, 238, 34, 256, 205, 34), (190, 258, 60, 160, 276, 62), (204, 226, -20, 206, 186, -34), (196, 232, 30, 208, 196, 26)], G2, 17)
    fringe("cuffL", "armL", [(82, 312, 40, x, y, d) for x, y, d in ((36, 305, 44), (49, 338, 48), (71, 346, 46), (94, 350, 42), (112, 325, 38), (108, 296, 32), (94, 279, 30))], (CUFF, "#8A8E92"), 16); fringe("cuffR", "armR", [(308, 176, 36, x, y, d) for x, y, d in ((296, 128, 34), (330, 142, 28), (338, 191, 28), (321, 204, 40), (306, 213, 46), (274, 216, 50), (250, 222, 48), (334, 166, 24))], (CUFF, "#8A8E92"), 18)
    fringe("sockL", "legL", [(152, 452, 34, x, y, d) for x, y, d in ((114, 462, 36), (128, 472, 52), (150, 476, 56), (176, 476, 48), (198, 470, 30), (212, 460, 10))], (GREY, CUFF), 17); fringe("sockR", "legR", [(358, 456, 32, x, y, d) for x, y, d in ((316, 484, 36), (336, 486, 54), (358, 486, 60), (382, 484, 52), (408, 474, 24), (398, 480, -10))], (GREY, CUFF), 18)
    V.lump("fistL", "armL", 72, 300, 46, (32, 37, 30), FIST, -14, sub=4, surface="skin"); V.lump("fistR", "armR", 280, 172, 58, (45, 34, 32), FIST, 14, sub=4, surface="skin")
    for i, (bone, x, y, d, r, t) in enumerate((("armL", 54, 284, 68, (13, 17, 12), 0), ("armL", 68, 296, 74, (13, 18, 12), -8), ("armL", 82, 308, 72, (13, 17, 12), -12), ("armL", 88, 322, 60, (12, 14, 12), -20), ("armR", 252, 160, 78, (18, 15, 13), 0), ("armR", 268, 174, 88, (18, 16, 13), 0), ("armR", 288, 186, 86, (18, 15, 13), 0), ("armR", 306, 190, 72, (16, 13, 13), 0))):
        V.lump(f"knuckle{i}", bone, x, y, d, r, FISTLT if i % 2 else FIST, t, sub=3, surface="skin")
    for i, (x, y, d, x0, y0, w) in enumerate(((162, 153, 26, 166, 182, 13), (199, 147, 10, 182, 180, 16), (217, 164, 0, 194, 188, 14), (214, 196, 6, 196, 206, 13), (182, 160, -6, 176, 182, 14), (200, 168, -26, 184, 190, 14), (180, 160, 26, 174, 178, 10))):
        F(f"tousle{i}", "head", [(x0, y0, d * 0.7 + 4, w), (x0 * 0.45 + x * 0.55, y0 * 0.45 + y * 0.55, d * 0.9 + 3, w * 0.8), (x, y, d, 0.9)], WHITE if i % 2 == 0 else "#E6E2D6", 0.6)
    V.lump("earR", "head", 197, 178, 20, (15, 15, 9), FIST, 0, sub=3, surface="fur"); V.lump("earL", "head", 148, 182, -10, (12, 13, 9), FIST, 0, sub=3, surface="fur"); V.lump("nose", "head", 145, 222, 60, (9, 7.5, 6), INK, 0, sub=3, surface="shell")
    V.roll("twig", "head", [(150, 239, 58, 1.8), (120, 235, 72, 1.7), (95, 231, 82, 1.6)], GREEN, seg=8, surface="leaf"); F("sprig0", "head", [(95, 231, 82, 2), (88, 216, 84, 6.5), (77, 198, 86, 0.8)], GREEN, 0.3); F("sprig1", "head", [(95, 231, 82, 1.6), (90, 235, 84, 3.2), (84, 239, 86, 0.6)], GREEN, 0.3)
    ragged = [(212, 190), (250, 206), (300, 240), (340, 262), (400, 325), (440, 342), (477, 352), (454, 362), (465, 371), (427, 378), (430, 392), (404, 386), (391, 403), (365, 374), (346, 392), (326, 372), (308, 398), (284, 374), (262, 398), (238, 372), (214, 392), (196, 360), (188, 300), (194, 230)]
    V.sail("coat", "body", ragged, lambda X_, Y_: srgb(GREY) + (srgb(GREYDK) - srgb(GREY)) * smoothstep(240, 390, np.asarray(Y_))[:, None], lambda X_, Y_: -76 - 0.12 * np.maximum(np.asarray(X_, float) - 260, 0) - 0.10 * np.maximum(np.asarray(Y_, float) - 240, 0) + 6 * np.sin(np.asarray(X_, float) / 14.0), 5, fine=10, surface="fur")
    for n, bone, C in (("L", "legL", ((100, 486, 66), (110, 494, 74), (124, 494, 74))), ("R", "legR", ((354, 496, 74), (374, 498, 78), (394, 492, 66)))):
        for i, (x, y, d) in enumerate(C):
            F(f"claw{n}{i}", bone, [(x + 6, y - 12, d - 16, 9), (x + 3, y - 6, d - 6, 8), (x - 1, y + 6, d + 2, 1)], CLAW, 0.85)
    M = lambda n, L, l=0.9, f=5.0: V.marks(n, "head", face, L, d=160, lift=l, fine=f); M("gum", [(sharp([(146, 242), (159, 230), (177, 226), (182, 241), (166, 245), (150, 245)]), "#3A3230")], 0.8); M("teeth", [(sharp([(150, 241), (161, 232), (175, 229), (179, 239), (165, 242), (151, 243)]), TEETH)], 1.7); M("tooth", [(line((157, 235), (160, 241), (163, 232), (167, 241), (171, 231), (174, 239), w=0.9), "#4A403C")], 2.6); M("scowl", [(line((145, 202), (148, 208), (147, 214), w=1.4), "#5A5650"), (line((152, 200), (153, 206), w=1.4), "#5A5650")], 0.8)
    b.build(voxel=0.0124, smooth=4, band=0.0055, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((172, 205, 0.30), (144, 210, -0.75))), (16 * q, 9.5 * q), [(-1.0, -0.55), (-0.2, 0.30), (0.6, 0.86), (1.0, 1.05), (0.80, 0.0), (0.2, -0.75), (-0.6, -0.95)], [(None, INK, None), (so.oval(0.15, 0.26, (-0.10, -0.12)), WHITE, None)], INK, brow=(0.34, 0.45), rim=1.05, line=0.4, fine=0.0080, base=0.0022)
    k.export(out)


if __name__ == "__main__":
    pangoro(*args())
