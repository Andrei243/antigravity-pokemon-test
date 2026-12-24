# Nidorina sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nidorina.py -- <the export's Nidorina.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it stands as its bones do, on the plane the game's front
# camera sees (skeledirge.py's Low): the shy one of the family, and not to be teased. She has come up off her front feet; the
# big head is lowered and looks up from under its brow, one ear open to you and one turned away; short arms hang, claws
# down. A white belly, one heavy rounded back with thorns along it, a stout tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, oval, line, eyes_at, ear, claws, thorn, spots, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.oval, nf.line, nf.eyes_at, nf.ear, nf.claws, nf.thorn, nf.spots, nf.sharp
BLUE, BLUEDK, BLUELT, NAVY, DENIM, BELLY, BELLYDK, WHITE, RED, INK = "#A9D3EA", "#739FC0", "#D3F0FA", "#0C5A8C", "#5C98D0", "#DCE0E2", "#AEB6BC", "#F6F6F6", "#C20E34", "#16222C"
q = 0.00168


def add_body(b, V):
    V.flesh("trunk", "body", [(272, 322, 6, 50), (262, 362, 4, 64), (246, 396, 0, 72), (232, 414, -4, 66)], BLUE, seg=30); V.lump("rump", "body", 182, 378, -14, (78, 86, 70), BLUE, 0, sub=5, fuse=True); V.flesh("back", "body", [(246, 306, -6, 46), (212, 320, -12, 50), (182, 346, -14, 52)], BLUE, seg=26)
    V.flesh("hindR", "hindR", [(164, 384, 22, 56), (150, 430, 34, 42), (150, 468, 40, 35), (152, 482, 42, 33)], BLUE, seg=24); V.flesh("hindL", "hindL", [(288, 410, -14, 40), (288, 448, -14, 32), (288, 480, -12, 31)], BLUE, seg=22)
    V.lump("shoulderR", "legR", 216, 342, 42, (37, 36, 34), BLUE, 0, sub=4, fuse=True); V.flesh("armR", "legR", [(218, 366, 56, 31), (238, 404, 72, 28.5), (256, 434, 82, 25)], BLUE, seg=22); V.lump("shoulderL", "legL", 332, 346, 8, (30, 31, 28), BLUE, 0, sub=4, fuse=True); V.flesh("armL", "legL", [(342, 368, 18, 27), (347, 398, 28, 27), (345, 414, 32, 24)], BLUE, seg=22)
    thorn(V, "th0", "body", [(190, 306, -16, 38), (154, 270, -22, 22), (115, 234, -28, 4)], BLUE); thorn(V, "th1", "body", [(152, 334, -14, 24), (132, 312, -18, 13), (112, 294, -22, 3)], BLUE); thorn(V, "tail", "tail", [(142, 392, -22, 40), (104, 362, -32, 26), (72, 332, -40, 8)], BLUE)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k: (lambda P: k * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0))
    b.paint(lambda P: lx.poly_mask(X(P), Y(P), [(176, 418), (204, 392), (238, 372), (266, 358), (292, 354), (316, 370), (306, 400), (288, 432), (270, 462), (236, 490), (190, 484), (172, 456)], edge=2.0) * (D(P) > 8), BELLY, on=["trunk", "rump"]); b.paint(lambda P: 0.55 * smoothstep(420, 470, Y(P)) * (D(P) > 8) * (X(P) > 176), BELLYDK, on=["trunk"])
    b.paint(lambda P: 0.55 * smoothstep(0, -60, D(P)), BLUEDK, on=["rump", "back", "hind", "th", "tail"]); b.paint(sun((190, 330), (26, 34), 0.65), BLUELT, on=["back", "rump"]); b.paint(sun((224, 384), (14, 22), 0.6), BLUELT, on=["armR"]); b.paint(sun((342, 384), (12, 22), 0.55), BLUELT, on=["armL"]); b.paint(lambda P: 0.5 * smoothstep(440, 486, Y(P)), BLUEDK, on=["hind"]); b.paint(lambda P: 0.6 * smoothstep(352, 330, Y(P)) * (X(P) > 236), BLUEDK, on=["trunk"])
    claws(V, "cR", "legR", (((248, 452, 92), (249, 470, 98)), ((262, 450, 98), (268, 465, 104)), ((272, 440, 96), (281, 452, 102))), w=7); claws(V, "cL", "legL", (((332, 426, 44), (326, 438, 50)), ((346, 430, 50), (348, 446, 56)), ((360, 426, 46), (367, 438, 50))), w=7); claws(V, "cH", "hindR", (((130, 490, 62), (124, 501, 70)), ((150, 492, 70), (149, 505, 80)), ((170, 490, 64), (174, 501, 72))), w=8); claws(V, "cG", "hindL", (((272, 488, 8), (268, 498, 16)), ((290, 490, 14), (291, 501, 24)), ((306, 488, 8), (312, 498, 14))), w=7.5)


def add_head(b, V):
    V.lump("skull", "head", 276, 246, 26, (74, 72, 64), BLUE, 0, sub=5, fuse=True); V.flesh("snout", "head", [(270, 282, 48, 50), (246, 300, 68, 36), (230, 311, 80, 23)], BLUE, seg=24); V.lump("cheek", "head", 298, 288, 34, (50, 42, 48), BLUE, 0, sub=4, fuse=True)
    D = V.deep; Y = lambda P: V.pic(P)[1]; b.paint(lambda P: 0.5 * smoothstep(20, -34, D(P)), BLUEDK, on=["skull", "cheek"]); b.paint(lambda P: 0.55 * smoothstep(300, 332, Y(P)), BLUEDK, on=["cheek", "snout"]); b.paint(lambda P: 0.7 * np.exp(-(((np.stack(V.pic(P), 1) - (244, 214)) / (30, 26)) ** 2).sum(1)) * (D(P) > 20), BLUELT, on=["skull"])
    ear(V, "earL", "head", [(311, 206), (314, 188), (326, 154), (338, 129), (344, 122), (346, 132), (344, 142), (362, 131), (392, 122), (420, 115), (440, 114), (437, 121), (421, 132), (436, 143), (449, 150), (438, 158), (428, 170), (424, 195), (417, 215), (400, 232), (370, 245), (340, 254), (322, 236)], BLUE, [([(322, 201), (340, 171), (362, 153), (391, 138), (404, 151), (414, 175), (417, 202), (405, 222), (380, 236), (348, 240), (334, 220)], NAVY), ([(322, 201), (340, 184), (366, 170), (378, 181), (385, 205), (383, 214), (366, 228), (348, 240), (334, 220)], DENIM)], lambda X, Y: 14 - 0.10 * (X - 311))
    ear(V, "earR", "head", [(220, 224), (196, 188), (176, 158), (183, 157), (197, 170), (198, 140), (209, 110), (223, 77), (230, 80), (232, 91), (241, 95), (256, 85), (262, 102), (280, 118), (292, 137), (290, 160), (282, 196), (252, 220)], BLUE, [([(216, 200), (212, 160), (222, 120), (238, 106), (262, 118), (278, 142), (272, 178), (250, 206)], NAVY), ([(220, 200), (222, 166), (238, 146), (256, 158), (256, 184), (242, 204)], DENIM)], -8, back=True)
    V.leaf("fang", "head", [(325, 302, 52, 7.5), (325, 311, 56, 6.5), (324, 324, 56, 0.9)], WHITE, 0.75, seg=10)


def nidorina(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 252, 511, flip=True, slope=0.24); add_head(b, V); face = b.skin(0.0078, 4); add_body(b, V); tree = b.skin(0.0088, 4)
    M = lambda n, L, l=0.9, f=5.0: V.marks(n, "head", face, L, d=170, lift=l, fine=f); M("nostril", [(line((214, 315), (217, 319), (220, 323), w=1.7), INK), (line((235, 324), (238, 321), (241, 318), w=1.7), INK)]); M("mouth", [(line((232, 330), (262, 329), (296, 322), (330, 304), w=1.6), "#4E7894")]); M("brow", [(line((206, 250), (209, 260), (213, 270), w=1.5), "#4E7894"), (line((288, 258), (281, 268), (276, 278), w=1.5), "#4E7894")])
    spots(b, V, "spot", "under", tree, [sharp([(133, 348), (136, 336), (141, 331), (142, 338), (139, 346)]), sharp([(112, 393), (122, 391), (128, 400), (124, 416), (116, 432), (111, 420)]), sharp([(120, 441), (128, 442), (131, 449), (126, 457), (121, 450)])], NAVY, lift=1.2); spots(b, V, "spotb", "under", tree, [sharp([(200, 350), (214, 346), (222, 360), (212, 374), (200, 366)]), sharp([(160, 374), (174, 368), (182, 384), (170, 402), (158, 392)]), sharp([(196, 402), (206, 400), (210, 412), (200, 418)])], NAVY, 0, -V.N, lift=1.2)
    b.build(voxel=0.0088, smooth=5, band=0.005, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((213, 268, 0.90), (298, 273, -0.30))), (20.5 * q, 17.5 * q), [(-1.04, -0.98), (-0.55, -0.35), (0.1, 0.35), (0.78, 1.02), (1.0, 0.25), (0.94, -0.52), (0.1, -0.78)], [(None, "#F2F4F6", None), (so.oval(0.60, 0.92, (-0.26, -0.24)), RED, None), (so.oval(0.20, 0.36, (-0.32, -0.42)), "#FFFFFF", None)], INK, brow=(0.05, 0.7), rim=1.1, line=0.35, fine=0.0112, base=0.0018)
    k.export(out)


if __name__ == "__main__":
    nidorina(*args())
