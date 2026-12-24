# Archeops sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/archeops.py -- <the export's Archeops.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): the first bird, still half a
# lizard and shrieking about it. A long red neck thrown forward with a scaled green hood over it and the jaws agape; a yellow body
# all ruffled down; wings that are arms, with red clawed hands at the top and long blue quills fanned from the wrist down to the
# shoulder, each quill a feather by itself; green-tufted thighs with quills of their own, and a red whip of a tail with a blue star.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
YELLOW, YELLOWDK, YELLOWLT, RED, REDDK, REDLT, TEAL, TEALDK, TEALLT, BLUE, BLUEDK, BLUELT, MOUTH, WHITE, INK = "#E8B844", "#AA7C22", "#F8D878", "#CC3440", "#86202C", "#EA626A", "#1F9698", "#0F6068", "#4CC0BE", "#2C80D0", "#1A58A0", "#5CAAEC", "#EE9A94", "#F6F6F6", "#141012"
q = 0.00180


def archeops(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 245, 524, slope=-0.30)
    V.flesh("head_", "head", [(172, 186, 12, 20), (148, 184, 16, 21), (126, 194, 18, 17), (110, 206, 19, 12), (102, 214, 19, 7)], RED, seg=24); V.flesh("jaw", "jaw", [(158, 200, 14, 13), (147, 218, 16, 13), (140, 234, 17, 9), (137, 243, 17, 4)], RED, seg=18); V.flesh("neckh", "head", [(166, 188, 12, 21), (190, 188, 10, 20), (208, 198, 8, 20)], RED, seg=22); face = b.skin(0.0076, 4)
    V.flesh("neck", "body", [(204, 196, 8, 20), (222, 210, 4, 24), (236, 222, 0, 30)], RED, seg=22); V.lump("breast", "body", 242, 238, 0, (46, 48, 42), YELLOW, 0, sub=5, fuse=True); V.flesh("trunk", "body", [(246, 256, 0, 44), (276, 270, -2, 42), (308, 268, -6, 28), (336, 266, -10, 13)], YELLOW, seg=28)
    ARMR = [(262, 228, 14, 24), (284, 194, 28, 14), (290, 160, 34, 13.5), (288, 130, 36, 18), (286, 114, 36, 16)]; ARML = [(214, 226, -22, 22), (196, 188, -40, 14), (182, 158, -48, 14), (174, 136, -50, 18), (172, 124, -50, 16)]
    V.flesh("armR", "wingR", ARMR, YELLOW, seg=20); V.flesh("armL", "wingL", ARML, YELLOW, seg=20)
    V.lump("thighR", "legR", 294, 292, 26, (32, 30, 28), TEAL, 0, sub=4, fuse=True); V.lump("thighL", "legL", 218, 292, -20, (26, 25, 24), TEAL, 0, sub=4, fuse=True); V.flesh("shinR", "legR", [(286, 304, 44, 18), (266, 291, 60, 16), (246, 284, 68, 12), (236, 288, 72, 8)], RED, seg=20); V.flesh("shinL", "legL", [(214, 304, -4, 15), (194, 293, 8, 14), (178, 290, 16, 10.5), (171, 294, 20, 7)], RED, seg=20)
    V.flesh("tail", "tail", [(322, 300, -14, 27), (325, 334, -18, 17), (320, 364, -20, 14), (298, 394, -20, 12), (272, 414, -18, 7.5), (249, 438, -16, 3)], RED, seg=20)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); hood = lambda P: lx.poly_mask(X(P), Y(P), [(90, 224), (92, 190), (116, 168), (148, 155), (182, 155), (240, 184), (250, 214), (228, 206), (200, 188), (177, 181), (156, 184), (138, 198), (118, 212), (106, 224)], edge=2.2)
    b.paint(lambda P: 0.5 * smoothstep(0, -40, D(P)), YELLOWDK, on=["breast", "trunk", "arm"]); b.paint(lambda P: 0.55 * smoothstep(276, 312, Y(P)), YELLOWDK, on=["trunk"]); b.paint(sun((244, 214), (20, 16), 0.7), YELLOWLT, on=["breast"]); b.paint(lambda P: 0.5 * smoothstep(0, -24, D(P)), REDDK, on=["neck", "head_", "tail"]); b.paint(lambda P: 0.45 * smoothstep(200, 214, Y(P)) * (X(P) > 160), REDDK, on=["neck"]); b.paint(sun((186, 190), (18, 6), 0.5), REDLT, on=["neck"])
    b.paint(lambda P: hood(P), TEAL, on=["head_", "neck"]); b.paint(lambda P: 0.7 * hood(P) * np.exp(-((Y(P) - np.interp(X(P), [100, 130, 165, 230], [196, 176, 166, 190])) / 5) ** 2), TEALLT, on=["head_", "neck"]); b.paint(lambda P: 0.55 * smoothstep(290, 318, Y(P)), TEALDK, on=["thigh"])
    M = lambda n, bone, t, L, d=150, l=0.9, f=5.0: V.marks(n, bone, t, L, d=d, lift=l, fine=f); M("scale", "head", face, [(line(*P, w=1.3), TEALDK) for P in (((106, 198), (114, 200), (123, 204)), ((117, 178), (126, 184), (134, 194)), ((136, 174), (145, 178), (152, 185)), ((166, 168), (170, 174), (173, 181)), ((190, 172), (194, 179), (197, 187)))])
    M("maw", "jaw", face, [(sharp([(136, 209), (158, 205), (154, 222), (145, 236), (138, 241), (135, 228)]), MOUTH)], 150, 1.4)
    F = lambda n, bone, L, c, f=0.3: V.leaf(n, bone, L, c, f, seg=7)
    def quill(n, bone, root, tip, w, c):
        r, t = np.array(root, float), np.array(tip, float); F(n, bone, [(*r, 4), (*(r + (t - r) * 0.35), w * 0.86), (*(r + (t - r) * 0.68), w), (*t, 0.9)], c)
    tint = (BLUE, "#2874C2", BLUELT)
    for i, (r, t, w) in enumerate((((292, 126, 24), (350, 33, 6), 17), ((294, 132, 22), (402, 62, 0), 18), ((296, 140, 20), (408, 94, -6), 18), ((296, 150, 18), (404, 136, -10), 17), ((294, 166, 16), (377, 188, -12), 13.5), ((290, 180, 14), (350, 223, -12), 13.5), ((284, 194, 12), (319, 238, -8), 12), ((276, 206, 10), (297, 244, -4), 10))):
        quill(f"quillR{i}", "wingR", r, t, w, tint[i % 3])
    for i, (r, t, w) in enumerate((((176, 130, -56), (129, 61, -66), 15), ((174, 136, -56), (101, 79, -72), 15), ((174, 144, -56), (95, 109, -78), 15), ((178, 154, -54), (99, 149, -78), 14), ((186, 168, -50), (128, 176, -84), 12), ((194, 184, -46), (156, 200, -86), 11), ((202, 198, -40), (184, 222, -80), 10))):
        quill(f"quillL{i}", "wingL", r, t, w, tint[i % 3])
    for i, (r, t, w) in enumerate((((306, 286, 14), (398, 295, -8), 13), ((308, 296, 14), (414, 323, -10), 14), ((302, 306, 14), (376, 350, -6), 13))):
        quill(f"quillr{i}", "legR", r, t, w, tint[(i + 1) % 3])
    for i, (r, t, w) in enumerate((((222, 304, -26), (239, 368, -40), 12), ((230, 304, -26), (267, 369, -42), 13), ((236, 300, -26), (283, 350, -44), 12))):
        quill(f"quilll{i}", "legL", r, t, w, tint[(i + 2) % 3])
    for i, (x, y, d) in enumerate(((229, 403, -10), (205, 436, -6), (233, 473, -14), (277, 462, -16), (287, 430, -20), (252, 404, -26))):
        quill(f"star{i}", "tail", (249, 434, -16), (x, y, d), 9.5, tint[i % 2])
    def ruff(n, bone, C, c, w):
        for i, (x0, y0, d0, x, y, d) in enumerate(C):
            F(f"{n}{i}", bone, [(x0, y0, d0, w), (x0 * 0.45 + x * 0.55, y0 * 0.45 + y * 0.55, d0 * 0.45 + d * 0.55 + 2, w * 0.8), (x, y, d, 0.8)], c[i % len(c)], 0.55)
    Yl = (YELLOW, YELLOWLT, "#D8A636")
    ruff("tuftR", "wingR", [(288, 128, 40, x, y, d) for x, y, d in ((311, 102, 34), (324, 114, 30), (328, 127, 28), (323, 139, 28), (257, 107, 44), (250, 119, 40), (253, 133, 38), (300, 104, 48), (268, 104, 46))] + [(290, 148, 38, 318, 148, 28), (290, 158, 38, 314, 160, 28), (288, 168, 34, 312, 173, 24)], Yl, 11); ruff("tuftL", "wingL", [(174, 138, -46, x, y, d) for x, y, d in ((201, 119, -48), (205, 133, -50), (203, 147, -50), (150, 122, -44), (146, 137, -42), (143, 146, -42), (151, 157, -44), (160, 116, -40), (190, 114, -44))], Yl, 11)
    ruff("mane", "body", [(236, 214, 24, 228, 180, 18), (244, 208, 26, 250, 179, 18), (252, 212, 22, 265, 193, 14), (224, 226, 34, 193, 218, 40), (222, 236, 38, 186, 240, 44), (222, 248, 36, 194, 254, 42), (220, 262, 28, 188, 275, 34), (226, 222, 32, 206, 208, 36), (240, 232, 42, 214, 244, 54), (232, 220, 36, 222, 224, 50), (232, 214, -20, 214, 196, -26), (250, 210, -20, 254, 184, -30), (224, 240, -26, 196, 246, -36), (318, 266, 6, 352, 253, 0), (322, 270, 2, 362, 272, -8), (316, 262, -14, 346, 262, -28), (248, 300, 30, 252, 326, 34), (268, 306, 22, 276, 328, 24)], Yl, 12)
    Tl = (TEAL, TEALLT, TEALDK); ruff("cuffR", "legR", [(294, 292, 34, x, y, d) for x, y, d in ((276, 262, 34), (296, 263, 28), (318, 272, 20), (334, 288, 16), (338, 310, 18), (324, 326, 24), (305, 339, 30), (284, 330, 40), (268, 318, 50), (270, 278, 50))], Tl, 13); ruff("cuffL", "legL", [(218, 292, -14, x, y, d) for x, y, d in ((214, 269, -10), (196, 274, -4), (188, 276, 6), (206, 314, -4), (222, 324, -10), (243, 334, -18), (240, 280, -30))], Tl, 11)
    def claws_(n, bone, C):
        for i, L in enumerate(C):
            F(f"{n}{i}", bone, L, WHITE, 0.85)
    for n, bone, C in (("fingR", "wingR", ([(284, 116, 40, 12), (270, 104, 48, 9), (269, 92, 50, 7.5)], [(286, 114, 42, 12), (282, 100, 50, 9), (282, 88, 52, 7.5)], [(288, 116, 40, 12), (298, 104, 48, 9), (300, 92, 50, 7.5)])), ("fingL", "wingL", ([(172, 126, -46, 12), (163, 116, -38, 9), (158, 112, -36, 7.5)], [(174, 124, -46, 12), (170, 110, -38, 9), (168, 106, -36, 7.5)], [(178, 126, -46, 12), (186, 116, -38, 9), (187, 110, -36, 7.5)]))):
        for i, L in enumerate(C):
            V.roll(f"{n}{i}", bone, L, RED, seg=12, surface="skin")
    claws_("nailR", "wingR", [[(268, 94, 50, 6.5), (269, 86, 52, 5.5), (274, 78, 54, 0.8)], [(281, 90, 52, 6.5), (283, 82, 54, 5.5), (287, 74, 56, 0.8)], [(299, 94, 50, 6.5), (301, 86, 52, 5.5), (305, 77, 54, 0.8)]]); claws_("nailL", "wingL", [[(159, 113, -35, 6), (152, 112, -32, 5), (148, 115, -30, 0.8)], [(168, 107, -35, 6), (161, 104, -32, 5), (156, 105, -30, 0.8)], [(187, 111, -35, 6), (180, 108, -32, 5), (174, 109, -30, 0.8)]])
    claws_("talonR", "legR", [[(238, 286, 78, 7), (232, 294, 84, 6), (237, 307, 86, 0.8)], [(250, 286, 80, 7), (244, 296, 86, 6), (248, 309, 88, 0.8)], [(264, 292, 78, 7), (259, 300, 84, 6), (262, 312, 86, 0.8)]]); claws_("talonL", "legL", [[(174, 292, 26, 6.5), (169, 300, 30, 5.5), (173, 310, 32, 0.8)], [(182, 293, 28, 6.5), (178, 302, 32, 5.5), (183, 312, 34, 0.8)], [(192, 294, 24, 6.5), (187, 300, 30, 5.5), (189, 309, 32, 0.8)]])
    claws_("tooth", "head", [[(124, 211, 26, 4), (124, 215, 28, 3), (125, 221, 28, 0.7)]]); claws_("fang", "jaw", [[(134, 236, 26, 3.5), (133, 233, 27, 3), (131, 228, 28, 0.7)], [(146, 234, 27, 3.5), (147, 231, 28, 3), (148, 226, 28, 0.7)]])
    b.build(voxel=0.0100, smooth=4, band=0.0045, wband=0.04)
    hy.gaze(b, face, eyes_at(V, face, ((144, 191, 0.05),)) + [across(V, face, 142, 190, tip=0.8, turn=-0.5)], (14 * q, 11 * q), [(-1.0, -0.62), (-0.6, 0.25), (0.05, 0.86), (0.66, 0.96), (1.0, 0.4), (0.92, -0.45), (0.45, -0.92), (-0.3, -0.98)], [(None, WHITE, None), (so.oval(0.15, 0.62, (-0.16, -0.04)), INK, None)], INK, brow=(0.05, 0.5), rim=1.12, line=0.40, fine=0.0078, base=0.0018)
    k.export(out)


if __name__ == "__main__":
    archeops(*args())
