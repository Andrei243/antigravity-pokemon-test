# Heracross sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/heracross.py -- <the export's Heracross.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a beetle that lifts things. The
# body is one egg of armour, seamed like a barrel; the horn comes out of the brow as thick as a thigh and forks like an anchor. The arms are
# pauldron, bare elbow and a great bell of a forearm with barbs behind; the thighs are eggs with a thorn, on short clawed feet.
#
# heracross(src, out, female): heracrossf.py builds her, whose horn ends in a heart.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at
BLUE, BLUEDK, BLUELT, SEAM, WHITE, YELLOW, INK = "#5187B8", "#2E587F", "#8FC0E4", "#1E3E62", "#F6F6F8", "#F8DC28", "#101018"
q = 0.00296


def horn(V, female):
    V.flesh("horn", "head", [(234, 246, 52, 27), (229, 220, 58, 25), (220, 188, 56, 20)] + ([(211, 162, 52, 12.5), (205, 138, 50, 9), (203, 114, 49, 4)] if female else [(210, 160, 50, 15), (204, 138, 46, 13)]), BLUE, seg=24)
    if female:          # the heart, two leaves apart from the stem that stands before them
        V.lump("heartl", "head", 182, 141, 42, (17.5, 38, 9), BLUE, -24, sub=4); V.lump("heartr", "head", 233, 146, 42, (18.5, 40, 9), BLUE, 27, sub=4); return
    for n, L in (("forkr", [(204, 128, 46, 14), (222, 114, 45, 17), (240, 95, 44, 13), (252, 74, 43, 7), (256, 65, 43, 4)]), ("barbr", [(228, 114, 45, 15), (246, 122, 44, 9), (257, 137, 43, 2.5)]), ("forkl", [(204, 128, 46, 14), (188, 112, 45, 14), (177, 92, 44, 9), (172, 74, 43, 5), (171, 66, 43, 4)]), ("barbl", [(188, 114, 45, 12), (174, 122, 44, 7), (167, 136, 43, 2.5)])):
        V.flesh(n, "head", L, BLUE, seg=18)


def add_body(b, V):
    V.lump("belly", "body", 265, 352, 0, (82, 84, 78), BLUE, 0, sub=5, fuse=True); V.lump("dome", "head", 263, 288, 0, (81, 86, 80), BLUE, 0, sub=5, fuse=True); V.lump("brow", "head", 236, 262, 34, (46, 34, 44), BLUE, 0, sub=4, fuse=True)
    V.lump("padR", "armR", 346, 306, 18, (30, 31, 29), BLUE, 0, sub=4, fuse=True); V.flesh("upR", "armR", [(350, 308, 18, 28), (370, 326, 26, 21), (382, 340, 30, 15)], BLUE); V.flesh("elR", "armR", [(380, 338, 30, 8), (400, 355, 36, 8)], BLUE); V.flesh("bellR", "armR", [(402, 356, 40, 11), (416, 380, 48, 20), (427, 404, 54, 26), (432, 422, 56, 24), (432, 436, 56, 17)], BLUE, seg=22)
    V.lump("padL", "armL", 184, 306, -14, (28, 28, 28), BLUE, 0, sub=4, fuse=True); V.flesh("upL", "armL", [(180, 308, -14, 25), (166, 328, -8, 19), (156, 341, -4, 14)], BLUE); V.flesh("elL", "armL", [(158, 338, -4, 8), (138, 354, 2, 8)], BLUE); V.flesh("bellL", "armL", [(138, 354, 2, 12), (112, 366, 6, 20), (86, 378, 10, 26), (74, 388, 12, 24), (68, 396, 14, 17)], BLUE, seg=22)
    for n, bone, L in (("bR0", "armR", [(424, 392, 40, 16), (444, 398, 38, 10), (462, 403, 36, 1.5)]), ("bR1", "armR", [(432, 412, 42, 18), (454, 422, 38, 11), (475, 429, 36, 1.5)]), ("bL0", "armL", [(104, 376, 0, 14), (108, 396, -6, 9), (107, 413, -10, 1.5)]), ("bL1", "armL", [(86, 392, 2, 16), (82, 412, -4, 10), (81, 430, -8, 1.5)])):
        V.flesh(n, bone, L, BLUE)
    V.lump("thighR", "legR", 355, 404, 16, (34, 38, 35), BLUE, 10, sub=4, fuse=True); V.flesh("thornR", "legR", [(376, 384, 12, 15), (385, 368, 6, 8), (387, 357, 4, 2)], BLUE); V.lump("ankleR", "legR", 376, 446, 26, (22, 15, 21), BLUE, 0, sub=3, fuse=True); V.flesh("footR", "legR", [(374, 462, 28, 18), (392, 474, 36, 17), (400, 482, 40, 12)], BLUE); V.lump("thighL", "legL", 180, 406, -6, (33, 40, 34), BLUE, -10, sub=4, fuse=True); V.flesh("thornL", "legL", [(172, 386, -14, 15), (164, 370, -20, 8), (162, 358, -22, 2)], BLUE); V.lump("ankleL", "legL", 181, 450, 2, (21, 15, 20), BLUE, 0, sub=3, fuse=True); V.flesh("footL", "legL", [(182, 466, 6, 18), (164, 476, 12, 16), (156, 482, 16, 12)], BLUE)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); on = ["belly", "dome", "pad", "up", "bell", "thigh", "foot", "ankle", "el", "bR", "bL", "thorn"]
    b.paint(lambda P: 0.5 * smoothstep(0, -80, D(P)), BLUEDK, on=on); b.paint(lambda P: 0.5 * smoothstep(380, 440, Y(P)), BLUEDK, on=["belly"]); b.paint(sun((236, 278), (30, 16), 0.8), BLUELT, on=["dome", "brow"]); b.paint(sun((236, 350), (34, 36), 0.45), BLUELT, on=["belly"]); b.paint(sun((342, 300), (15, 15), 0.7), BLUELT, on=["pad"]); b.paint(sun((356, 396), (16, 20), 0.8), BLUELT, on=["thighR"]); b.paint(sun((176, 398), (14, 18), 0.6), BLUELT, on=["thighL"]); b.paint(sun((420, 402), (12, 18), 0.6), BLUELT, on=["bellR"]); b.paint(sun((96, 372), (16, 10), 0.6), BLUELT, on=["bellL"]); b.paint(sun((222, 214), (9, 36), 0.6), BLUELT, on=["horn"])
    for i, (bone, L) in enumerate((("armR", [(422, 436, 62, 10), (417, 454, 68, 9.5), (412, 474, 68, 1.2)]), ("armR", [(442, 440, 60, 10), (440, 458, 66, 9.5), (436, 477, 66, 1.2)]), ("armL", [(74, 388, 32, 10), (73, 402, 38, 9.5), (74, 419, 38, 1.2)]), ("armL", [(58, 392, 24, 10), (55, 408, 30, 9.5), (57, 426, 30, 1.2)]), ("legR", [(394, 480, 48, 13), (408, 490, 56, 10.5), (424, 505, 62, 1.2)]), ("legL", [(160, 480, 24, 13), (146, 488, 32, 10.5), (128, 500, 38, 1.2)]))):
        V.leaf(f"claw{i}", bone, L, WHITE, 0.9, seg=14, surface="shell")
    for s, L in (("L", [(212, 246, 48, 7), (194, 220, 42, 5.5), (182, 206, 38, 5.5)]), ("R", [(268, 244, 48, 7), (282, 218, 44, 5.5), (291, 204, 42, 5.5)])):
        x, y, d, r = L[-1]; V.roll("feel" + s, "head", L, BLUE, seg=12); V.lump("knob" + s, "head", x - 4 if s == "L" else x + 4, y - 11, d, (14.5, 14.5, 14.5), BLUE, 0, sub=3)


def heracross(src, out, female=False):
    k = Kit(src, coat="shell"); b = lx.Beast(k); V = Low(b, q, 262, 494, slope=-0.12); add_body(b, V); tree = b.skin(0.0150, 4); horn(V, female)
    M = lambda n, bone, L, d=190, out_=None: V.marks(n, bone, tree, [(line(*P, w=1.6), SEAM) for P in L], d=d, lift=0.8, fine=5, out=out_); M("mouth", "head", [((205, 283), (212, 291), (255, 293), (266, 285))]); M("belt", "body", [((186, 303), (197, 311), (235, 315), (278, 314), (318, 303))]); M("stave", "body", [((197, 311), (202, 350), (211, 388), (219, 411), (226, 424)), ((278, 314), (284, 350), (292, 388), (298, 412), (302, 428)), ((219, 411), (260, 415), (298, 412))])
    M("wing", "body", [((190, 303), (230, 312), (270, 314), (320, 303)), ((262, 314), (263, 360), (264, 400), (264, 424))], 0, -V.N); M("wingh", "head", [((262, 312), (263, 280), (262, 240), (258, 218))], 0, -V.N)
    b.build(voxel=0.0140, smooth=3, band=0.007, wband=0.07)
    hy.gaze(b, tree, eyes_at(V, tree, ((273, 267, 0.35), (202, 264, -0.75))), (17 * q, 19 * q), so.oval(1.0, 1.0), [(None, YELLOW, None), (so.oval(0.56, 0.64, (-0.08, -0.04)), INK, None), (so.oval(0.20, 0.20, (-0.04, 0.30)), "#FFFFFF", None)], INK, brow=(0.1, 0.55), rim=1.09, line=0.28, fine=0.0230, base=0.0030)
    k.export(out)


if __name__ == "__main__":
    heracross(*args())
