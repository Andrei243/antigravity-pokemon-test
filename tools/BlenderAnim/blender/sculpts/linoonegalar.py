# Linoone-Galar sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/linoonegalar.py -- <the export's Linoone-Galar.glb> <out.glb>
# From its 3D picture, laid out in its pixels, on the plane the game's front camera sees (skeledirge.py's Low): a badger fired from a gun. It
# is in the middle of a leap, its back one bow from the tail's brush to the nose, striped black and white along its length; a
# star round the pink eye, a tongue whipping out of the corner of the grin; grey guards on the forearms like a biker's, and
# two hooked claws to each foot.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
strand = sibling("zoroarkhisui").strand; slate = sibling("zigzagoongalar").slate
WHITE, WHITEDK, BLACK, BLACKLT, PINK, GREY, GREYDK, CLAW, INK = "#F6F5F4", "#CDCBCE", "#2C2826", "#4C4642", "#E83C84", "#8C9094", "#64686C", "#84888E", "#141012"
q = 0.00112


def linoonegalar(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 246, 398, flip=True, slope=0.85)
    V.flesh("brush", "tail", [(47, 122, 0, 6), (54, 146, 0, 16), (72, 176, 0, 26), (104, 198, 0, 33), (142, 208, 0, 38)], WHITE, seg=24); V.flesh("trunk", "body", [(150, 214, 0, 44), (190, 216, 0, 55), (232, 218, 0, 57), (276, 232, 0, 52), (316, 250, 0, 46), (346, 268, 0, 43)], WHITE, seg=30); V.flesh("headb", "head", [(352, 272, 0, 43), (384, 294, 0, 41), (412, 316, 0, 33), (434, 336, 0, 23), (452, 354, 0, 13), (458, 361, 0, 7)], WHITE, seg=26); V.lump("thighR", "hindR", 184, 248, 26, (56, 44, 30), WHITE, 0, sub=4, fuse=True); V.lump("thighL", "hindL", 190, 248, -26, (52, 42, 30), WHITE, 0, sub=4, fuse=True); tree = b.skin(0.0060, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; poly = lambda O_, e=1.7: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e)); on = ["brush", "trunk", "head", "thigh"]
    b.paint(lambda P: 0.4 * smoothstep(0, -40, D(P)), WHITEDK, on=on)
    b.paint(poly([(30, 110), (41, 134), (50, 156), (62, 172), (88, 193), (118, 202), (174, 200), (224, 207), (250, 217), (273, 234), (244, 228), (221, 229), (231, 238), (221, 253), (246, 247), (284, 264), (256, 235), (297, 241), (288, 224), (330, 244), (362, 264), (394, 304), (388, 322), (330, 303), (274, 275), (290, 290), (268, 297), (262, 330), (100, 320), (60, 240), (20, 160)]), BLACK, on=on); b.paint(poly([(287, 312), (350, 324), (352, 350), (290, 350)]), BLACK, on=["trunk"])
    b.paint(poly([(207, 175), (240, 177), (276, 187), (320, 205), (356, 230), (392, 256), (416, 284), (432, 306), (446, 324), (430, 328), (452, 348), (462, 360), (472, 340), (440, 280), (400, 235), (330, 190), (270, 168), (218, 166), (250, 172)]), BLACK, on=["trunk", "head"]); b.paint(lambda P: 0.5 * np.exp(-(((X(P) - 190) / 30) ** 2 + ((Y(P) - 236) / 14) ** 2)), BLACKLT, on=["thigh"])
    M = lambda n, L, l=0.8, f=5.0, d=150, o=None: V.marks(n, "head", tree, L, d=d, lift=l, fine=f, out=o); ST = [(400, 296), (410, 309), (428, 311), (424, 326), (433, 345), (417, 341), (412, 352), (402, 338), (380, 326), (393, 317)]; GR = line((374, 316), (382, 331), (397, 344), (414, 353), (430, 358), w=3.0)
    M("star", [(ST, BLACK)]); M("grin", [(GR, PINK)]); M("starx", [(ST, BLACK)], d=-150, o=-V.N); M("grinx", [(GR, PINK)], d=-150, o=-V.N)
    V.lump("nose", "head", 456, 364, 0, (8.5, 8, 9), BLACK, 0, sub=3, surface="shell")
    strand(V, "tongue", "head", [(400, 344, 34, 3), (420, 356, 32, 6.5), (431, 378, 32, 7), (433, 394, 34, 5), (427, 411, 34, 0.8)], [(0, "#B82460"), (0.4, PINK), (1, PINK)], 0.4, seg=12, surface="skin")
    for i, (x0, y0, d0, w, x, y, d) in enumerate(((60, 160, 10, 14, 58, 104, 6), (58, 158, -8, 13, 50, 112, -8), (66, 166, 0, 13, 68, 126, 0), (50, 158, 14, 10, 39, 130, 10), (52, 160, -14, 10, 42, 136, -12), (276, 286, 34, 15, 263, 296, 38), (290, 296, 36, 13, 276, 304, 40), (300, 304, 36, 12, 284, 314, 40), (276, 286, -34, 15, 263, 296, -38), (296, 302, -36, 13, 280, 312, -40))):
        slate(V, f"tuft{i}", "tail" if i < 5 else "body", V.at(x0, y0, d0), V.at(x, y, d), w, V.N if d0 >= 0 else -V.N, BLACK if i in (3, 4) else WHITE)
    for t, s in (("R", 1), ("L", -1)):
        for i, (x0, y0, x, y, w) in enumerate(((372, 262, 373, 221, 12), (378, 264, 384, 231, 12), (384, 268, 394, 244, 11), (390, 274, 403, 257, 10), (364, 266, 360, 246, 9))):
            V.leaf(f"ear{t}{i}", "head", [(x0, y0, s * 30, w * 0.8), ((x0 + x) / 2, (y0 + y) / 2, s * 37, w), (x, y, s * 40, 0.8)], WHITE, 0.45, seg=9, surface="fur")
    for t, s, dx, dy in (("R", 1, 0, 0), ("L", -1, 62, -36)):
        P = lambda x, y, d, r, dx=dx, dy=dy, s=s: (x + dx, y + dy, s * d, r); V.flesh("fore" + t, "leg" + t, [P(306, 304, 16, 26), P(324, 328, 26, 21), P(344, 352, 32, 18)] if s > 0 else [(330, 284, -20, 24), (380, 296, -34, 20), (424, 306, -44, 16), (444, 314, -48, 13)], BLACK, seg=18, fuse=False, surface="fur"); g = (349, 354, 34) if s > 0 else (444, 306, -48)
        V.lump("guard" + t, "leg" + t, *g, (24, 25, 22) if s > 0 else (17, 18, 17), GREY, -20, sub=4, surface="metal"); h = [(352, 370, 38, 15), (358, 378, 40, 14.5)] if s > 0 else [(456, 318, -50, 11), (461, 325, -50, 10.5)]; V.flesh("wrist" + t, "leg" + t, h, BLACK, seg=16, fuse=False, surface="fur")
        for i, L in enumerate(([(354, 384, 46, 8.5), (362, 396, 48, 7), (370, 411, 48, 0.9)], [(366, 380, 38, 8.5), (375, 391, 38, 7), (383, 405, 36, 0.9)]) if s > 0 else ([(458, 330, -46, 6.5), (467, 342, -46, 5.4), (474, 354, -46, 0.9)], [(464, 326, -54, 6.5), (472, 338, -56, 5.4), (478, 350, -56, 0.9)])):
            V.leaf(f"claw{t}{i}", "leg" + t, L, CLAW, 0.85, seg=10, surface="shell")
        H = [(138, 252, 26, 26), (112, 266, 32, 20), (92, 280, 36, 15)]; V.flesh("shin" + t, "hind" + t, [(x + (0 if s > 0 else 14), y - (0 if s > 0 else 8), s * d, r) for x, y, d, r in H], BLACK, seg=18, fuse=False, surface="fur")
        for i, L in enumerate(([(92, 278, 42, 9), (74, 286, 44, 7.5), (51, 296, 44, 0.9)], [(94, 286, 34, 9), (78, 294, 34, 7.5), (58, 300, 32, 0.9)])):
            V.leaf(f"spur{t}{i}", "hind" + t, [(x + (0 if s > 0 else 14), y - (0 if s > 0 else 8), s * d, r) for x, y, d, r in L], CLAW, 0.85, seg=10, surface="shell")
    b.build(voxel=0.0047, smooth=3, band=0.0025, wband=0.026)
    hy.gaze(b, tree, eyes_at(V, tree, ((405, 324, 0.0),)) + [across(V, tree, 405, 324, tip=0.95, turn=0.0)], (12.5 * q, 11 * q), [(1.0, 0.86), (0.35, 0.35), (-0.45, -0.35), (-1.0, -1.0), (-0.2, -0.92), (0.6, -0.55), (1.05, 0.1)], [(None, PINK, None), (so.oval(0.26, 0.22, (-0.45, -0.62)), INK, None), (so.oval(0.14, 0.18, (0.15, -0.05)), "#FFFFFF", None)], INK, brow=(0.05, 0.3), rim=1.12, line=0.36, fine=0.0050, base=0.0024, shut=PINK)
    k.export(out)


if __name__ == "__main__":
    linoonegalar(*args())
