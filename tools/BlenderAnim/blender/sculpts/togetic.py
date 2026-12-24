# Togetic sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/togetic.py -- <the export's Togetic.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a little white luck-bringer
# out for a walk in the air. A round pear of a body on a slim neck, and a head drawn up into three soft peaks like a jester's cap, which
# are the head itself and no ears; small tall eyes, a laugh, paddles of arms and feet, two hollow wings, and the triangles
# of its old eggshell, red and blue, round its middle.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.sharp
WHITE, SHADE, DEEP, RED, BLUE, MOUTH, TONGUE, INK = "#F1EDE2", "#CFC9BA", "#DDD8CA", "#E43A2A", "#3E8FD0", "#6E1C24", "#DC6058", "#121010"
q = 0.00124


def add_body(b, V):
    V.lump("egg", "body", 264, 354, 0, (87, 75, 80), WHITE, 0, sub=5, fuse=True); V.flesh("neck", "body", [(252, 312, 0, 56), (242, 280, 0, 37), (234, 250, 0, 26), (228, 222, 0, 23)], WHITE, seg=26)
    V.flesh("armL", "armL", [(204, 312, -18, 20), (180, 304, -16, 25), (152, 284, -12, 25.5), (128, 265, -10, 16), (115, 258, -9, 7)], WHITE, seg=20); V.flesh("armR", "armR", [(290, 306, 46, 17), (289, 282, 60, 25), (294, 254, 68, 22), (302, 234, 70, 12), (305, 227, 70, 6)], WHITE, seg=20)
    V.flesh("shankL", "legL", [(250, 412, 6, 20), (226, 432, 16, 14), (206, 446, 22, 14)], WHITE); V.flesh("footL", "legL", [(148, 415, 24, 14), (168, 430, 24, 22), (192, 448, 24, 25), (208, 460, 24, 17)], WHITE, seg=20); V.flesh("shankR", "legR", [(286, 400, 40, 22), (300, 418, 76, 17)], WHITE); V.flesh("footR", "legR", [(300, 388, 92, 17), (304, 412, 92, 25), (313, 438, 90, 23), (317, 455, 88, 13)], WHITE, seg=20)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["egg", "neck", "arm", "shank", "foot"]
    b.paint(lambda P: 0.45 * smoothstep(-6, -76, D(P)), SHADE, on=on); b.paint(lambda P: 0.6 * smoothstep(384, 430, Y(P)), SHADE, on=["egg"]); b.paint(lambda P: 0.5 * smoothstep(236, 206, Y(P)), SHADE, on=["neck"]); b.paint(lambda P: 0.35 * smoothstep(290, 345, X(P)), SHADE, on=["egg"])
    wing = [(401, 142), (402, 152), (395, 185), (382, 214), (362, 240), (347, 262), (337, 280), (322, 289), (302, 292), (296, 266), (311, 219), (330, 190), (352, 168), (378, 152)]; hollow = [(396, 162), (391, 185), (376, 215), (358, 241), (344, 262), (334, 262), (330, 246), (341, 221), (362, 195), (384, 171)]
    near = lambda X, Y: 14 - 0.45 * (np.asarray(X, float) - 300); far = lambda X, Y: -26 - 1.7 * (300 - np.asarray(X, float))
    shift = lambda O_: [(300 - (x - 300) * 0.62, y + 6) for x, y in O_]
    for n, bone, m, d, s in (("wingR", "wingR", lambda O_: O_, near, 1.0), ("wingL", "wingL", shift, far, 2.0)):
        V.sail(n, bone, m(wing), WHITE, d, 8 * s, fine=9, smooth=3, surface="skin")
        for f in (1, -1):
            V.sail(f"{n}h{f}", bone, m(hollow), DEEP, lambda X, Y, f=f, d=d: d(X, Y) + f * 6.6 * s, 2.4 * s, fine=9, smooth=3, surface="skin")


def add_head(b, V):
    V.lump("skull", "head", 199, 143, 4, (71, 64, 62), WHITE, 0, sub=5, fuse=True); V.flesh("nape", "head", [(226, 214, 0, 23), (218, 190, 2, 32)], WHITE); V.flesh("peak0", "head", [(184, 120, 6, 56), (179, 88, 4, 41), (180, 62, 2, 22), (182, 46, 2, 9), (183, 38, 2, 3)], WHITE, seg=26); V.flesh("peak1", "head", [(224, 122, 0, 52), (250, 96, -6, 36), (272, 76, -11, 19), (287, 62, -14, 7), (293, 56, -15, 2)], WHITE, seg=26); V.flesh("peak2", "head", [(186, 122, -20, 46), (170, 98, -48, 27), (159, 82, -68, 13), (153, 72, -80, 3)], WHITE, seg=24)
    D = V.deep; b.paint(lambda P: 0.45 * smoothstep(0, -66, D(P)), SHADE, on=["skull", "peak", "nape"]); b.paint(lambda P: 0.5 * smoothstep(170, 212, V.pic(P)[1]), SHADE, on=["skull", "nape"]); b.paint(lambda P: 0.3 * smoothstep(230, 285, V.pic(P)[0]), SHADE, on=["peak1", "skull"])


def togetic(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 262, 524, slope=-0.24); add_head(b, V); face = b.skin(0.0062, 4); add_body(b, V); tree = b.skin(0.0066, 4)
    M = lambda n, L, l=0.9, f=5.0: V.marks(n, "head", face, L, d=150, lift=l, fine=f); M("brow", [(line((179, 118), (187, 112), (203, 110), w=1.5), INK)]); M("maw", [([(164, 190), (177, 187), (188, 181), (192, 188), (193, 194), (189, 199), (180, 199), (171, 195)], MOUTH)]); M("tongue", [([(172, 193), (180, 188), (191, 189), (192, 194), (188, 198), (180, 198)], TONGUE)], 2.0)
    ring = [(212, 325), (215, 320), (222, 320), (272, 329), (279, 334), (278, 341), (262, 364), (245, 382), (237, 385), (230, 381), (222, 362), (214, 340)]; hole = [(227, 337), (231, 334), (256, 339), (262, 344), (258, 352), (245, 366), (239, 368), (234, 364)]
    def tri(n, dx, dy, s, c, o=None, sx=1.0):
        g = lambda O_: [(246 + dx + (x - 246) * s * sx, 350 + dy + (y - 350) * s) for x, y in O_]; V.marks(n, "body", tree, [(g(ring), c)], d=130 if o is None else 0, lift=1.8, fine=6, out=o); V.marks(n + "h", "body", tree, [(g(hole), WHITE)], d=130 if o is None else 0, lift=3.0, fine=6, out=o)
    tri("red0", 0, 0, 1.0, RED); V.marks("blue0", "body", tree, [([(190, 362), (196, 367), (206, 387), (205, 393), (200, 397), (192, 384)], BLUE)], d=130, lift=0.9, fine=5); V.marks("blue1", "body", tree, [([(252, 398), (258, 388), (262, 400), (258, 408)], BLUE)], d=130, lift=0.9, fine=5); V.marks("red1", "body", tree, [([(340, 350), (343, 356), (339, 372), (333, 386), (330, 380), (333, 364)], RED)], d=130, lift=0.9, fine=5); tri("blue2", 44, 4, 0.8, BLUE, -V.N); tri("red2", -26, 22, 0.7, RED, -V.N)
    V.marks("toeL", "legL", tree, [(line((142, 411), (149, 415), (155, 421), w=1.2), "#A8A090")], d=130, lift=0.9, fine=5); V.marks("toeR", "legR", tree, [(line((297, 376), (298, 384), (302, 392), w=1.2), "#A8A090")], d=140, lift=0.9, fine=5)
    b.build(voxel=0.0068, smooth=5, band=0.004, wband=0.018)
    hy.gaze(b, face, eyes_at(V, face, ((196, 143, 0.10), (144, 162, -0.80))), (6.6 * q, 13.5 * q), so.oval(1.0, 1.0), [(None, INK, None), (so.oval(0.5, 0.36, (-0.25, 0.55)), "#FFFFFF", None)], INK, brow=(0.1, 0.5), rim=1.05, line=0.42, fine=0.0052, base=0.0012)
    k.export(out)


if __name__ == "__main__":
    togetic(*args())
