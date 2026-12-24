# Terrakion sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/terrakion.py -- <the export's Terrakion.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a boulder that charges. The
# back is highest over the shoulders and the head is slung low in front; brown horns grow out of the brow like a yoke, broad slabs
# that hang to either side, with two peaks between them; clenched teeth in a tan face; legs like bridge piers in tan cuffs, on
# black hooves, and orange plates bolted on behind the shoulder.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
STONE, STONEDK, STONELT, TAN, TANDK, HORN, HORNDK, HORNLT, CAP, HOOF, HOOFLT, ORANGE, ORANGEDK, WHITE, INK, SEAM = "#9DA1A4", "#666B70", "#C2C6C8", "#D9BF88", "#A68A56", "#5F4A3A", "#3C2D22", "#7E6552", "#59626C", "#3C4046", "#5C626A", "#EE7E1C", "#B4540C", "#F6F6F4", "#16120E", "#4A4030"
q = 0.00183


class Pressed(Low):
    """What lies behind the shoulder is drawn in a little, or the game's board would cut it."""

    def at(V, X, Y, d=0.0):
        return Low.at(V, X if X < 200 else 200 + (X - 200) * 0.88, Y, d)

    def pic(V, P):
        X, Y = Low.pic(V, P); return np.where(X < 200, X, 200 + (X - 200) / 0.88), Y


def terrakion(src, out):
    k = Kit(src, coat="shell"); b = lx.Beast(k); V = Pressed(b, q, 245, 492, slope=-0.40)
    V.lump("skull", "head", 170, 236, 34, (51, 60, 48), TAN, 0, sub=5, fuse=True); V.lump("chin", "head", 160, 266, 46, (36, 28, 34), TAN, 0, sub=4, fuse=True); face = b.skin(0.0100, 4)
    V.flesh("neck", "body", [(190, 280, 10, 60), (210, 262, 0, 66)], STONE, seg=28); V.flesh("trunk", "body", [(196, 316, 0, 72), (254, 300, 0, 90), (316, 306, 0, 82), (372, 312, 0, 66), (398, 318, 0, 54)], STONE, seg=36)
    LEGS = {"legR": [(306, 330, 34, 60), (322, 380, 44, 46), (328, 418, 46, 41), (330, 448, 48, 38), (330, 474, 50, 43), (330, 492, 52, 46)], "legL": [(150, 326, -34, 48), (142, 378, -36, 38), (134, 420, -34, 34), (128, 450, -32, 32), (122, 472, -30, 36), (118, 482, -28, 38)], "hindR": [(396, 324, 20, 56), (412, 374, 30, 44), (424, 418, 38, 37), (430, 450, 40, 34), (431, 476, 42, 39), (431, 490, 44, 42)], "hindL": [(346, 336, -40, 54), (326, 384, -56, 42), (312, 420, -60, 33), (300, 450, -62, 30), (292, 470, -62, 34), (288, 476, -60, 36)]}
    for n, L in LEGS.items():
        V.flesh(n, n, L, STONE, seg=24)
    V.flesh("tail", "tail", [(384, 280, 0, 22), (402, 258, -4, 11), (412, 244, -8, 2)], STONE); tree = b.skin(0.0120, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["neck", "trunk", "leg", "hind", "tail"]; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); poly = lambda O_, e=2.6: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e))
    b.paint(lambda P: 0.55 * smoothstep(0, -80, D(P)), STONEDK, on=on); b.paint(lambda P: 0.55 * smoothstep(340, 410, Y(P)), STONEDK, on=["trunk"]); b.paint(sun((282, 280), (26, 44), 0.8), STONELT, on=["trunk", "legR"]); b.paint(sun((404, 330), (14, 36), 0.7), STONELT, on=["hindR"]); b.paint(sun((318, 370), (18, 30), 0.5), STONELT, on=["legR"])
    front = lambda P: smoothstep(-26, -8, D(P)); throat = poly([(153, 280), (205, 274), (222, 315), (246, 350), (298, 406), (270, 430), (230, 420), (180, 396), (157, 350)]); b.paint(lambda P: throat(P) * front(P), TAN, on=["neck", "trunk"]); b.paint(lambda P: 0.7 * throat(P) * front(P) * smoothstep(340, 410, Y(P)), TANDK, on=["neck", "trunk"]); b.paint(lambda P: 0.6 * smoothstep(262, 298, Y(P)), TANDK, on=["skull", "chin"])
    for n, top in (("legR", 404), ("legL", 404), ("hindR", 411), ("hindL", 424)):
        x, y, d, r = LEGS[n][-1]; j = 2 if n != "hindL" else 2; b.paint(lambda P, top=top, n=n: smoothstep(-1.8, 1.8, Y(P) + (0.0 if n != "legL" else -0.18 * (X(P) - 140)) - top), TAN, on=[n]); b.paint(lambda P, x=x, y=y, r=r: smoothstep(1.03, 0.97, (((X(P) - x + r * 0.12) / (r * 1.10)) ** 2 + (np.maximum(y + 0.17 * 0 + r * 0.30 - Y(P), 0) / (r * 0.78)) ** 2) ** 0.5) * (Y(P) > y - r * 0.62), HOOF, on=[n])
        V.roll("cuff" + n, n, [(LEGS[n][2][0], top + 1, LEGS[n][2][2], LEGS[n][2][3] * 1.00), (LEGS[n][2][0], top + 3, LEGS[n][2][2], LEGS[n][2][3] * 1.10), (LEGS[n][2][0] + 1, top + 22, LEGS[n][2][2] + 1, LEGS[n][2][3] * 1.08), (LEGS[n][2][0] + 1, top + 25, LEGS[n][2][2] + 1, LEGS[n][2][3] * 0.98)], TAN, seg=26, per=3)
    V.lump("cap", "head", 166, 200, 34, (37, 37, 38), CAP, 0, sub=4)
    grain = lambda X_, Y_: srgb(HORN) + (srgb(HORNLT) - srgb(HORN)) * smoothstep(250, 150, np.asarray(Y_))[:, None] * 0.8
    slab = lambda n, O_, xs, ds, t=9: V.sail(n, "head", O_, grain, lambda X_, Y_: np.interp(np.asarray(X_, float), xs, ds), t, fine=11, surface="shell")
    slab("yokeR", [(140, 226), (158, 214), (200, 194), (214, 189), (262, 183), (261, 200), (250, 236), (217, 304), (262, 276), (305, 241), (330, 210), (350, 190), (352, 178), (341, 150), (332, 139), (324, 138), (296, 152), (246, 164), (222, 163), (207, 128), (194, 162), (184, 190), (174, 165), (160, 186), (148, 214)], [140, 200, 260, 350], [92, 74, 88, 96]); slab("yokeL", [(147, 226), (134, 205), (124, 186), (117, 157), (112, 190), (113, 209), (72, 201), (52, 232), (33, 262), (50, 302), (90, 330), (91, 250), (97, 227), (113, 222), (130, 222)], [34, 92, 118, 147], [-30, -10, 46, 90])
    for s, t in ((1, "R"), (-1, "L")):
        for i, O_ in enumerate(([(315, 265), (325, 243), (345, 228), (360, 218), (374, 217), (387, 235), (383, 252), (362, 270), (330, 284)], [(331, 291), (378, 272), (390, 292), (345, 313), (338, 311)])):
            V.sail(f"plate{t}{i}", "body", O_, lambda X_, Y_: srgb(ORANGE) + (srgb(ORANGEDK) - srgb(ORANGE)) * (0.5 * smoothstep(250, 310, np.asarray(Y_)))[:, None], s * 74, 13, fine=10, surface="shell")
    V.marks("rib", "body", tree, [(line(*P, w=1.8), SEAM) for P in (((167, 296), (169, 340), (180, 370), (194, 386)), ((195, 287), (207, 325), (222, 360), (244, 382)))], d=190, lift=1.0, fine=8)
    M = lambda n, L, l=0.9: V.marks(n, "head", face, L, d=190, lift=l, fine=6); M("gumr", [([(125, 266), (131, 248), (150, 240), (182, 240), (190, 252), (185, 262), (165, 263), (146, 269), (133, 277)], SEAM)], 0.8); M("teeth", [([(128, 265), (134, 250), (151, 243), (180, 243), (187, 252), (183, 259), (165, 260), (145, 266), (133, 273)], WHITE)], 1.7); M("bite", [(line((129, 262), (146, 252), (166, 249), (186, 252), w=1.3), SEAM)], 2.6); M("scowl", [(line((131, 222), (147, 238), (149, 243), w=1.6), SEAM), (line((147, 238), (161, 216), w=1.6), SEAM), (line((203, 217), (209, 230), (211, 243), w=1.4), TANDK)])
    b.build(voxel=0.0125, smooth=4, band=0.006, wband=0.07)
    hy.gaze(b, face, eyes_at(V, face, ((187, 209, 0.25), (126, 222, -0.90))), (20 * q, 13 * q), [(-1.0, -0.55), (-0.1, 0.24), (0.8, 1.0), (1.0, 0.92), (0.96, -0.85), (0.0, -0.98), (-0.7, -0.92)], [(None, WHITE, None), (so.oval(0.44, 0.92, (0.0, -0.06)), ORANGE, None), (so.oval(0.18, 0.44, (-0.04, 0.0)), INK, None), (so.oval(0.10, 0.18, (-0.18, 0.22)), "#FFFFFF", None)], INK, brow=(0.05, 0.5), rim=1.12, line=0.40, fine=0.0120, base=0.0022)
    k.export(out)


if __name__ == "__main__":
    terrakion(*args())
