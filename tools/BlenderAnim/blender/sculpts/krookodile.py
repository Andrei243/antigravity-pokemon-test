# Krookodile sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/krookodile.py -- <the export's Krookodile.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it stands as its bones do, on the plane the game's front camera sees
# (skeledirge.py's Low): a gangster of a crocodile. The black band over the eyes runs up into two peaks like a mask; the snout hangs
# off it as long as an arm, ringed in black, wide at the nose; teeth stick out at the jaw's corners. A white barrel of a belly
# on two great haunches, black slashes in from the sides, thin arms with hooked three-fingered hands, a banded tail held high.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
RED, REDDK, REDLT, WHITE, BLUEISH, SHADE, BLACK, BLACKLT, CLAW, GREY, INK = "#C93248", "#86182C", "#EE5E70", "#F0F6F8", "#C6D6E8", "#98A8BA", "#33363C", "#565A62", "#F6F6F6", "#A8B0B8", "#0A0A0C"
q = 0.00155


def krookodile(src, out):
    k = Kit(src, coat="scales"); b = lx.Beast(k); V = Low(b, q, 262, 492, flip=True, slope=0.12)
    V.lump("belly", "body", 266, 352, 6, (96, 94, 86), RED, 0, sub=5, fuse=True); V.flesh("chest", "body", [(270, 296, 2, 82), (274, 244, -4, 62), (272, 200, -8, 48), (264, 166, -8, 42)], RED, seg=30)
    V.lump("skull", "head", 256, 142, 18, (90, 52, 62), RED, 0, sub=5, fuse=True); V.lump("dome", "head", 254, 114, 14, (56, 36, 48), RED, 0, sub=4, fuse=True); V.flesh("hornR", "head", [(212, 124, 26, 30), (198, 96, 20, 16), (190, 74, 16, 6), (189, 64, 15, 2)], RED, seg=18); V.flesh("hornL", "head", [(302, 128, 22, 30), (320, 102, 14, 16), (331, 86, 10, 6), (335, 78, 9, 2)], RED, seg=18)
    face = b.skin(0.0086, 4); V.flesh("snout", "head", [(246, 184, 46, 34), (242, 204, 72, 37), (236, 238, 98, 37), (231, 268, 114, 40), (228, 288, 120, 39)], RED, seg=28); V.lump("nosepad", "head", 226, 290, 124, (45, 29, 34), RED, 0, sub=4, fuse=True); full = b.skin(0.0086, 4)
    V.lump("thighR", "legR", 140, 412, 16, (43, 58, 46), RED, 0, sub=5, fuse=True); V.flesh("shinR", "legR", [(136, 440, 22, 40), (134, 470, 30, 35), (132, 486, 34, 32)], RED, seg=22); V.lump("thighL", "legL", 384, 408, 14, (46, 66, 48), RED, 0, sub=5, fuse=True); V.flesh("shinL", "legL", [(386, 440, 20, 42), (386, 470, 28, 36), (388, 486, 32, 33)], RED, seg=22)
    V.flesh("tail", "tail", [(190, 372, -44, 66), (146, 360, -76, 52), (104, 332, -96, 38), (82, 292, -104, 29), (74, 246, -104, 23), (82, 200, -100, 17), (95, 164, -96, 8), (108, 142, -92, 1.5)], RED, seg=24)
    ARMR = [(212, 218, 0, 26), (184, 208, 8, 17), (166, 202, 20, 15), (150, 218, 34, 13.5), (138, 232, 44, 15)]; ARML = [(318, 226, 2, 30), (356, 234, 10, 21), (392, 226, 20, 17.5), (412, 234, 32, 16), (424, 256, 42, 15)]
    V.flesh("armR", "armR", ARMR, RED, seg=20); V.flesh("armL", "armL", ARML, RED, seg=20)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["belly", "chest", "skull", "dome", "horn", "snout", "nosepad", "thigh", "shin", "tail", "arm"]; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); poly = lambda O_, e=2.6: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e))
    b.paint(lambda P: 0.55 * smoothstep(0, -66, D(P)), REDDK, on=["belly", "chest", "skull", "dome", "thigh", "arm"]); b.paint(lambda P: 0.5 * smoothstep(150, 196, Y(P)), REDDK, on=["skull"]); b.paint(sun((250, 108), (24, 20), 0.7), REDLT, on=["dome", "skull"]); b.paint(sun((236, 244), (14, 26), 0.6), REDLT, on=["snout"]); b.paint(sun((388, 396), (14, 40), 0.7), REDLT, on=["thighL"]); b.paint(sun((136, 392), (13, 34), 0.6), REDLT, on=["thighR"]); b.paint(lambda P: 0.5 * smoothstep(284, 318, Y(P)), REDDK, on=["nosepad", "snout"])
    white = poly(e=4.5, O_=[(284, 208), (308, 238), (330, 272), (344, 326), (354, 372), (358, 402), (334, 440), (300, 462), (230, 462), (194, 434), (176, 396), (172, 350), (178, 306), (200, 280), (240, 230), (264, 200)]); front = lambda P: smoothstep(-8, 4, D(P))
    b.paint(lambda P: white(P) * front(P), WHITE, on=["belly", "chest"]); b.paint(lambda P: 0.75 * white(P) * front(P) * smoothstep(300, 400, Y(P)), BLUEISH, on=["belly", "chest"]); b.paint(lambda P: 0.7 * white(P) * front(P) * smoothstep(396, 446, Y(P)), SHADE, on=["belly"])
    for O_ in ([(272, 273), (310, 252), (326, 224), (400, 214), (400, 262), (362, 262), (330, 272)], [(304, 353), (340, 333), (372, 298), (410, 290), (410, 340), (382, 326), (345, 350)], [(206, 329), (184, 306), (168, 288), (130, 290), (130, 326), (170, 324)]):
        b.paint(lambda P, O_=O_: poly(O_)(P) * smoothstep(-60, -40, D(P)), BLACK, on=["belly", "chest"])
    bd = lambda lo, hi, s, x0: (lambda P: smoothstep(-2, 2, Y(P) + s * (X(P) - x0) - lo) * smoothstep(2, -2, Y(P) + s * (X(P) - x0) - hi)); b.paint(lambda P: smoothstep(2, -2, Y(P) - 210), BLACK, on=["tail"]); b.paint(bd(258, 300, 0.18, 80), BLACK, on=["tail"]); b.paint(lambda P: smoothstep(-2, 2, Y(P) - 298), BLACK, on=["tail"]); b.paint(poly([(30, 316), (84, 291), (120, 288), (108, 312), (94, 342), (78, 370), (30, 372)]), RED, on=["tail"])
    b.paint(lambda P: smoothstep(-2, 2, Y(P) - (184 + 0.004 * (X(P) - 242) ** 2)) * smoothstep(2, -2, Y(P) - (208 + 0.008 * (X(P) - 242) ** 2)), BLACK, on=["snout"]); b.paint(lambda P: smoothstep(-2, 2, X(P) - 148 + 0.6 * (Y(P) - 215)) * smoothstep(178, 173, X(P)), BLACK, on=["armR"]); b.paint(lambda P: smoothstep(-2, 2, X(P) - 382) * smoothstep(242, 238, Y(P)), BLACK, on=["armL"]); b.paint(lambda P: smoothstep(-2, 2, Y(P) - (474 + 0.17 * 30)), BLACK, on=["shin"])
    M = lambda n, L, l=0.9, t=face, f=7.0: V.marks(n, "head", t, L, d=170, lift=l, fine=f); M("mask", [([(192, 80), (199, 106), (212, 130), (229, 152), (245, 147), (262, 152), (270, 156), (296, 136), (318, 108), (331, 88), (330, 118), (319, 146), (302, 166), (280, 177), (268, 172), (256, 160), (245, 158), (233, 165), (217, 171), (204, 161), (195, 142), (190, 112)], INK)]); M("nost", [(sharp([(191, 283), (199, 292), (200, 304), (193, 296)]), INK), (sharp([(247, 288), (243, 298), (232, 306), (236, 296)]), INK)], 0.9, full, 5); M("seam", [(line((198, 240), (206, 256), (211, 270), w=1.4), REDDK), (line((256, 246), (244, 256), (231, 270), w=1.4), REDDK)], 0.8, full, 5)
    depth = sibling("feraligatr").depth
    for i, (x, y) in enumerate(((190, 180), (200, 186), (296, 196), (309, 191))):
        d = depth(V, face, x, y); V.leaf(f"tooth{i}", "head", [(x, y - 2, d - 3, 7), (x + 1, y + 6, d + 3, 5), (x + 2, y + 15, d + 4, 0.8)], WHITE, 0.8, seg=10, surface="shell")
    for i, s in enumerate((0.35, -0.35)):
        V.sail(f"ridge{i}", "tail", sharp([(126, 260), (163, 300), (170, 338), (132, 350), (100, 306)]), BLACK, lambda X, Y, s=s: -70 + s * (300 - np.asarray(Y, float)), 5, fine=11, surface="scales")
    def hand(t, bone, F):
        for i, (L, tip) in enumerate(F):
            V.flesh(f"finger{t}{i}", bone, L, RED, seg=14); x, y, d, r = L[-1]; u = (np.array(tip, float) - (x, y, d)); V.leaf(f"nail{t}{i}", bone, [(x - u[0] * 0.15, y - u[1] * 0.15, d, 8), (*(np.array((x, y, d)) + u * 0.45), 6.5), (*tip, 0.8)], CLAW, 0.85, seg=10, surface="shell")
    hand("R", "armR", [([(138, 232, 46, 13), (122, 219, 56, 9.5), (112, 224, 62, 8)], (122, 242, 68)), ([(140, 238, 46, 13), (118, 246, 58, 9.5), (105, 250, 64, 8)], (120, 258, 74)), ([(144, 236, 44, 13), (162, 246, 56, 9.5), (163, 256, 62, 8)], (140, 261, 72))]); hand("L", "armL", [([(424, 258, 44, 13), (444, 256, 58, 9.5), (450, 264, 64, 8)], (427, 290, 74)), ([(422, 266, 44, 13), (402, 280, 56, 9.5), (396, 292, 62, 8)], (414, 310, 70)), ([(430, 268, 42, 13), (454, 284, 52, 9.5), (460, 304, 56, 8)], (434, 322, 64))])
    nf.claws(V, "toeR", "legR", (((112, 484, 62), (98, 498, 76)), ((126, 488, 70), (114, 503, 84)), ((144, 488, 70), (138, 504, 84))), CLAW, w=9.5); nf.claws(V, "toeL", "legL", (((376, 488, 68), (372, 504, 82)), ((394, 488, 70), (398, 505, 84)), ((410, 484, 62), (420, 499, 76))), CLAW, w=9.5)
    b.build(voxel=0.0094, smooth=4, band=0.0045, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((216, 156, 0.40), (281, 162, -0.30))), (9 * q, 11 * q), so.oval(1.0, 1.0), [(None, "#8C96A2", None), (so.oval(0.44, 0.60, (-0.06, -0.10)), INK, None), (so.oval(0.34, 0.30, (-0.10, 0.44)), "#FFFFFF", None)], INK, brow=(0.05, 0.6), rim=1.10, line=0.46, fine=0.0066, base=0.0034, shut=GREY)
    k.export(out)


if __name__ == "__main__":
    krookodile(*args())
