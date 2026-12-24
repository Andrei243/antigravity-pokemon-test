# Absol-Mega sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/absolmega.py -- <the export's Absol-Mega.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): the bringer of bad news with a
# pair of wings that are only fur standing up. A smooth white helmet of hair with a blue jewel on the brow comes down in one long lock
# over half of a small blue face; a great blue sickle grows from the temple and a small one from the other; a ruff in points
# all round the neck; a blue blade of a tail, and at every ankle a burst of white with a blue thorn in it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
strand = sibling("zoroarkhisui").strand
WHITE, WHITEDK, WHITELT, BLUE, BLUEDK, BLUELT, RED, INK = "#EEF2F4", "#AEBAC2", "#FCFEFE", "#3470B8", "#1E4A80", "#5490D8", "#D81838", "#141820"
q = 0.00191


def absolmega(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 238, 500, slope=-0.36)
    V.lump("mask", "head", 134, 180, 40, (24, 34, 24), BLUE, -22, sub=4, fuse=True); V.flesh("muzzle", "head", [(138, 188, 50, 19), (143, 199, 60, 12), (145, 203, 64, 6)], BLUE, seg=18); face = b.skin(0.0070, 4)
    V.flesh("neck", "body", [(186, 196, -4, 36), (186, 236, 0, 44), (188, 276, 0, 50), (196, 312, 0, 42)], WHITE, seg=26); V.flesh("trunk", "body", [(212, 284, 0, 44), (250, 286, 0, 40), (286, 294, 0, 40)], WHITE, seg=26)
    LEGS = {"legR": [(212, 306, 26, 30), (212, 350, 32, 20), (200, 392, 36, 18), (188, 430, 40, 21), (186, 460, 46, 25), (186, 470, 52, 22)], "legL": [(170, 306, -22, 28), (182, 352, -26, 18), (204, 394, -26, 15), (222, 424, -20, 17), (220, 444, -12, 18)], "hindR": [(290, 312, 18, 34), (298, 352, 22, 24), (318, 388, 22, 17), (328, 416, 22, 17), (326, 438, 28, 21), (322, 446, 34, 20)], "hindL": [(262, 306, -24, 30), (258, 350, -28, 19), (276, 388, -28, 14), (282, 416, -26, 15), (276, 434, -20, 17)]}
    for n, L in LEGS.items():
        V.flesh(n, n, L, WHITE, seg=20)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["neck", "trunk", "leg", "hind"]; b.paint(lambda P: 0.55 * smoothstep(0, -44, D(P)), WHITEDK, on=on); b.paint(lambda P: 0.45 * smoothstep(290, 330, Y(P)), WHITEDK, on=["trunk"]); b.paint(lambda P: 0.45 * smoothstep(190, 206, Y(P)), BLUEDK, on=["mask", "muzzle"])
    # The hair: a helmet and its lock, and the thin lock on the other cheek
    V.lump("helm", "head", 162, 138, 14, (56, 48, 50), WHITELT, 0, sub=5, surface="fur"); V.lump("helmb", "head", 138, 153, 46, (33, 14, 22), WHITELT, 0, sub=4, surface="fur"); T = V.tree("helm"); G = [(0, WHITELT), (0.6, WHITELT), (1, WHITE)]
    strand(V, "lock0", "head", [(170, 122, 34, 34), (190, 156, 40, 32), (190, 200, 48, 27), (176, 238, 54, 20), (164, 270, 54, 11), (170, 302, 50, 1)], G, 0.75, seg=20, per=7); strand(V, "lock1", "head", [(118, 140, 40, 13), (107, 162, 46, 9), (110, 186, 52, 8), (119, 211, 54, 1)], G, 0.8, seg=12); strand(V, "lock2", "head", [(200, 150, 6, 30), (212, 186, 4, 24), (214, 224, 6, 14), (206, 250, 10, 1)], WHITE, 0.8, seg=14)
    V.marks("jewel", "head", T, [([(116, 118), (122, 113), (142, 112), (162, 118), (165, 126), (152, 138), (138, 148), (124, 137)], BLUE)], d=180, lift=1.6, fine=6)
    V.sail("sickle", "head", [(110, 14), (119, 22), (130, 45), (135, 72), (131, 96), (120, 108), (114, 128), (116, 152), (112, 163), (100, 165), (89, 183), (70, 170), (58, 145), (57, 118), (68, 95), (88, 70), (103, 45)], lambda X_, Y_: srgb(BLUE) + (srgb(BLUELT) - srgb(BLUE)) * (0.6 * smoothstep(60, 110, np.asarray(X_)) * smoothstep(120, 60, np.asarray(Y_)))[:, None], lambda X_, Y_: 6 + 0.10 * (np.asarray(X_, float) - 110), 6, fine=10, smooth=3, surface="shell"); V.sail("sickle1", "head", [(203, 71), (196, 84), (199, 114), (212, 136), (217, 144), (224, 136), (222, 118), (211, 96)], BLUE, -8, 5, fine=8, smooth=3, surface="shell")
    F = lambda n, bone, L, c, f=0.55, s=9, **kw: V.leaf(n, bone, L, c, f, seg=s, **kw)
    def tuft(n, bone, x0, y0, d0, x, y, d, w, c=WHITE, f=0.5, s=8):
        strand(V, n, bone, [(x0, y0, d0, w * 0.7), (x0 * 0.6 + x * 0.4, y0 * 0.6 + y * 0.4, d0 * 0.6 + d * 0.4 + 3, w), (x0 * 0.25 + x * 0.75, y0 * 0.25 + y * 0.75, d0 * 0.25 + d * 0.75 + 2, w * 0.6), (x, y, d, 1)], c, f, seg=s, per=3)
    RUFF = [(212, 188, 10, 245, 145, 8, 13), (218, 192, 14, 257, 146, 12, 12), (218, 200, 22, 287, 162, 24, 15), (218, 212, 28, 297, 200, 34, 18), (216, 226, 30, 309, 241, 34, 18), (212, 236, 32, 290, 254, 38, 15), (206, 230, 38, 259, 257, 46, 15), (204, 222, 44, 249, 219, 52, 14), (200, 244, 40, 233, 263, 52, 15), (156, 196, 6, 50, 158, 4, 15), (154, 208, 10, 64, 195, 12, 15), (154, 220, 16, 72, 222, 20, 16), (156, 232, 22, 86, 233, 28, 15), (158, 240, 28, 109, 250, 36, 14), (162, 250, 32, 107, 261, 42, 14), (190, 210, -34, 236, 176, -60, 18), (180, 214, -34, 166, 190, -64, 17), (196, 232, -40, 246, 236, -66, 18), (176, 238, -40, 142, 246, -66, 17), (188, 252, -42, 196, 282, -62, 18)]
    for i, r in enumerate(RUFF):
        tuft(f"ruff{i}", "body", *r, WHITELT if i % 3 == 0 else WHITE)
    for i, (x, y, d, w) in enumerate(((160, 356, 34, 17), (176, 370, 40, 18), (194, 340, 44, 16))):
        tuft(f"breast{i}", "body", 180, 280, 34, x, y, d, w, WHITELT if i == 1 else WHITE)
    TIPS = ((297, 82, 15), (330, 60, 17), (373, 11, 22), (378, 57, 17), (434, 55, 22), (408, 100, 18), (424, 134, 21), (408, 168, 20), (373, 211, 20), (352, 238, 20))
    for t, s in (("R", 1), ("L", -1)):
        for i, (x, y, w) in enumerate(TIPS):
            x0, y0 = 250 + 4 * i, 196 + 2.2 * i; dt = s * (34 + 0.26 * (x - 250)); tuft(f"wing{t}{i}", "wing" + t, x0, y0, s * 22, x, y, dt - (0 if i % 2 else 5) * s, w * 1.12, WHITELT if i % 2 else WHITE, 0.4, 9)
        V.flesh("wingb" + t, "wing" + t, [(228, 214, s * 14, 20), (262, 196, s * 28, 24), (300, 164, s * 44, 24), (330, 130, s * 54, 14)], WHITE, seg=14, fuse=False)
    V.sail("blade", "tail", [(294, 268), (325, 258), (350, 243), (372, 225), (390, 218), (410, 218), (432, 224), (464, 246), (430, 243), (410, 247), (395, 267), (380, 260), (362, 258), (348, 279), (325, 270), (306, 276)], lambda X_, Y_: srgb(BLUE) + (srgb(BLUEDK) - srgb(BLUE)) * (0.6 * smoothstep(235, 275, np.asarray(Y_)))[:, None], 0, 5, fine=9, surface="shell")
    for bone, base, D0, T_, th in (("legR", (208, 418), 34, ((241, 362, 11), (268, 369, 12), (274, 401, 13), (263, 425, 11), (245, 443, 11), (230, 454, 10)), [(222, 384, 30, 7), (229, 364, 28, 6), (243, 344, 26, 0.9)]), ("hindR", (336, 408), 22, ((357, 352, 12), (379, 380, 13), (373, 417, 11), (362, 441, 10)), [(326, 384, 24, 7), (331, 362, 24, 6), (338, 336, 24, 0.9)]), ("legL", (232, 412), -26, ((262, 360, 12), (276, 392, 12), (268, 424, 11), (252, 446, 10)), [(240, 382, -26, 7), (250, 362, -26, 6), (264, 345, -26, 0.9)]), ("hindL", (288, 402), -28, ((308, 352, 12), (328, 382, 12), (320, 418, 11)), [(282, 380, -28, 7), (288, 360, -28, 6), (296, 338, -28, 0.9)])):
        for i, (x, y, w) in enumerate(T_):
            tuft(f"cuff{bone}{i}", bone, *base, D0, x, y, D0 - 6 + 4 * (i % 3), w, WHITELT if i % 2 else WHITE, 0.6)
        F("thorn" + bone, bone, th, BLUE if "R" in bone else BLUEDK, 0.7, 9, surface="shell")
    for bone, C in (("legR", ((144, 464, 66, 126, 494), (170, 464, 76, 159, 504), (206, 464, 68, 220, 499))), ("hindR", ((300, 444, 46, 286, 470), (322, 442, 54, 311, 473), (346, 444, 44, 355, 471))), ("legL", ((206, 440, 6, 196, 464), (220, 442, 10, 216, 468), (236, 440, 4, 240, 464))), ("hindL", ((264, 432, -4, 256, 456), (278, 434, 0, 274, 460), (292, 432, -6, 297, 456)))):
        for i, (x, y, d, cx, cy) in enumerate(C):
            a = LEGS[bone][-1]; V.lump(f"toe{bone}{i}", bone, a[0] * 0.35 + x * 0.65, y - 4, a[2] * 0.4 + d * 0.6 - 4, (13, 13, 15), WHITE, 0, sub=3, surface="fur"); F(f"claw{bone}{i}", bone, [(x, y + 2, d - 4, 9), ((x + cx) / 2, (y + cy) / 2, d + 5, 8), (cx, cy, d + 4, 1)], BLUE, 0.8, 10, surface="shell")
    V.marks("nose", "head", face, [(oval(139, 197, 5, 1.7, 8), INK), (line((137, 204), (145, 205), (151, 205), w=0.9), INK)], d=170, lift=0.8, fine=4)
    b.build(voxel=0.0100, smooth=4, band=0.0045, wband=0.04)
    hy.gaze(b, face, eyes_at(V, face, ((150, 179, 0.45), (122, 175, -0.40))), (10.5 * q, 9 * q), [(-1.0, -0.7), (-0.3, 0.1), (0.4, 0.75), (1.0, 1.0), (0.95, -0.1), (0.4, -0.9), (-0.4, -1.0)], [(None, "#FFFFFF", None), (so.oval(0.62, 0.95, (-0.22, -0.10)), RED, None), (so.oval(0.20, 0.42, (-0.26, -0.10)), INK, None)], INK, brow=(0.05, 0.4), rim=1.12, line=0.45, fine=0.0066, base=0.0022)
    k.export(out)


if __name__ == "__main__":
    absolmega(*args())
