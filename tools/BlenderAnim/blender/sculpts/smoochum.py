# Smoochum sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/smoochum.py -- <the export's Smoochum.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a baby in a wig. The hair is cut,
# not poured: a cap with a fringe in two panels parted over the brow, a flap over each temple, a bob that flares behind the
# cheeks and a tuft of four blades on top. Under the fringe two round eyes look up, over a pair of lips like a rubber ring; hands on hips.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at
HAIR, HAIRDK, HAIRLT, SKIN, SKINDK, SKINLT, CREAM, CREAMDK, LIP, LIPLT, MOUTH, WHITE, BLUE, INK = "#F4D838", "#C49C1C", "#FBEC86", "#D268BC", "#9E4490", "#EE94DC", "#F3E8AE", "#CDBB78", "#F29AB4", "#FAC4D2", "#B8484C", "#F8F8F8", "#1C9CC4", "#141014"
q = 0.00143
dome = lambda X, Y: -10 + 106 * np.sqrt(np.clip(1 - ((np.asarray(X, float) - 248) / 132) ** 2 - ((np.asarray(Y, float) - 264) / 88) ** 2, 0.02, 1))


def add_body(b, V):
    V.flesh("trunk", "body", [(256, 372, 0, 46), (256, 398, 0, 58), (256, 424, 0, 65), (255, 440, 0, 57)], CREAM, seg=30); V.lump("seat", "body", 256, 427, 0, (67, 45, 59), CREAM, 0, sub=5, fuse=True)
    for s, bone, L in ((-1, "armL", [(214, 380, 8, 21), (186, 389, 14, 18), (179, 404, 22, 14), (188, 420, 32, 10.5)]), (1, "armR", [(302, 376, 8, 21), (330, 386, 14, 18), (337, 400, 22, 14), (328, 415, 32, 10.5)])):
        V.flesh(bone, bone, L, CREAM, seg=20)
    V.flesh("legL", "legL", [(206, 456, 8, 23), (196, 476, 16, 26), (194, 485, 20, 20)], CREAM); V.flesh("legR", "legR", [(296, 458, 8, 23), (303, 478, 16, 25), (304, 487, 20, 19)], CREAM)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.5 * smoothstep(0, -50, D(P)), CREAMDK, on=["trunk", "seat", "arm", "leg"]); b.paint(lambda P: 0.5 * smoothstep(398, 372, Y(P)), CREAMDK, on=["trunk"]); hem = lambda P: smoothstep(-2.8, 2.8, Y(P) - np.interp(X(P), [180, 197, 215, 245, 272, 300, 322, 340], [398, 406, 422, 436, 440, 434, 423, 412])); b.paint(hem, SKIN, on=["trunk", "seat"]); b.paint(lambda P: 0.5 * hem(P) * smoothstep(446, 484, Y(P)), SKINDK, on=["trunk", "seat"])


def add_hair(b, V):
    V.lump("cap", "head", 248, 256, -16, (119, 76, 94), HAIR, 0, sub=5, fuse=True)
    for i, L in enumerate(([(152, 258, -24, 34), (138, 300, -28, 27), (134, 336, -28, 17)], [(346, 246, -24, 36), (364, 284, -28, 29), (374, 312, -28, 18)], [(190, 268, -62, 50), (178, 312, -74, 42), (175, 330, -76, 26)], [(306, 262, -62, 50), (324, 306, -74, 42), (328, 322, -76, 26)], [(248, 270, -72, 54), (250, 308, -86, 48), (252, 326, -88, 30)], [(158, 262, -46, 38), (146, 314, -54, 32), (140, 346, -56, 16)], [(340, 254, -46, 38), (358, 300, -54, 32), (366, 328, -56, 16)])):
        V.flesh(f"bob{i}", "head", L, HAIR, seg=20)
    V.lump("bobh", "head", 248, 314, -62, (114, 52, 56), HAIR, 0, sub=5, fuse=True)          # one hem all round
    D = V.deep; b.paint(lambda P: 0.55 * smoothstep(0, -96, D(P)), HAIRDK, on=["cap", "bob"]); b.paint(lambda P: 0.45 * smoothstep(300, 366, V.pic(P)[1]), HAIRDK, on=["bob"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (244, 196)) / (60, 14)) ** 2).sum(1)), HAIRLT, on=["cap"])
    look = lambda X, Y: srgb(HAIRLT) + (srgb(HAIR) - srgb(HAIRLT)) * smoothstep(195, 240, np.asarray(Y))[:, None]
    for i, (O_, up) in enumerate((([(236, 190), (238, 206), (234, 230), (231, 262), (200, 268), (170, 273), (157, 267), (158, 238), (168, 212), (190, 196)], 4), ([(240, 190), (290, 186), (312, 197), (324, 218), (333, 242), (324, 254), (290, 256), (259, 260), (252, 240), (243, 210)], 4), ([(170, 206), (160, 236), (152, 274), (138, 284), (120, 277), (124, 256), (140, 230)], 0), ([(312, 196), (336, 204), (356, 221), (374, 246), (360, 256), (340, 253), (326, 226)], 0))):
        V.sail(f"fringe{i}", "head", O_, look if up else (lambda X, Y: look(X, Y) * 0.86), lambda X, Y, up=up: dome(X, Y) + up, 7, fine=9, surface="fur")
    V.sail("part", "head", [(239, 218), (250, 246), (257, 264), (231, 266), (234, 246)], SKIN, lambda X, Y: dome(X, Y) - 1.5, 5, fine=6, surface="skin"); V.lump("knot", "head", 236, 183, -6, (30, 13, 26), HAIR, 0, sub=3)
    for i, L in enumerate(([(226, 184, 0, 13), (190, 166, 4, 18), (158, 146, 4, 11), (133, 137, 2, 1.5)], [(232, 182, 6, 9), (216, 156, 12, 12), (203, 134, 12, 7), (199, 122, 10, 1.5)], [(240, 180, 6, 9), (248, 152, 12, 12), (255, 130, 12, 7), (256, 114, 10, 1.5)], [(246, 184, 0, 13), (284, 164, 4, 18), (312, 138, 4, 11), (330, 117, 2, 1.5)], [(230, 184, -14, 12), (206, 160, -34, 14), (190, 140, -48, 1.5)], [(244, 184, -14, 12), (268, 158, -34, 14), (284, 136, -48, 1.5)])):
        V.leaf(f"blade{i}", "head", L, HAIR if i % 2 else HAIRLT, 0.7, seg=14)


def smoochum(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 250, 497, slope=-0.06); V.lump("face", "head", 250, 299, 10, (101, 77, 86), SKIN, 0, sub=5, fuse=True); face = b.skin(0.0074, 4); add_hair(b, V); add_body(b, V)
    b.paint(lambda P: 0.55 * smoothstep(320, 376, V.pic(P)[1]), SKINDK, on=["face"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (246, 280)) / (28, 26)) ** 2).sum(1)) * (V.deep(P) > 0), SKINLT, on=["face"])
    V.lump("lips", "head", 254, 334, 84, (34, 32, 17), LIP, 0, sub=5, surface="skin"); lips = V.tree("lips"); V.marks("lipin", "head", lips, [(oval(254, 332, 20, 18, 0), LIPLT)], d=170, lift=0.6, fine=5); V.marks("maw", "head", lips, [(oval(254, 335, 11.5, 11.5, 0), MOUTH)], d=170, lift=1.8, fine=4)
    b.build(voxel=0.0070, smooth=4, band=0.0045, wband=0.04)
    hy.gaze(b, face, eyes_at(V, face, ((302, 284, 0.30), (194, 290, -0.32))), (29.5 * q, 29.5 * q), so.oval(1.0, 1.0), [(None, WHITE, None), (so.oval(0.56, 0.76, (-0.22, 0.05)), INK, None), (so.oval(0.42, 0.36, (-0.22, -0.32)), BLUE, None), (so.oval(0.20, 0.24, (-0.22, 0.46)), "#FFFFFF", None)], INK, brow=(0.05, 0.6), rim=1.06, line=0.24, fine=0.0120, base=0.0018)
    k.export(out)


if __name__ == "__main__":
    smoochum(*args())
