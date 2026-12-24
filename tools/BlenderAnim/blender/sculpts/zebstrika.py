# Zebstrika sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zebstrika.py -- <the export's Zebstrika.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a war horse struck by
# lightning and pleased about it. A deep chest and an arched neck, one foreleg lifted; the forelock is two bolts as tall as the head, the
# mane runs in jagged peaks down the neck and all along the back, and jumps off the rump as a bolt with a star at its end;
# the stripes on the flanks are cut like bolts too.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
COAL, COALDK, COALLT, WHITE, WHITEDK, HOOF, NOSE, BLUE, YELLOW, INK = "#53575E", "#2F3238", "#767B84", "#FBFBFD", "#D6D9E2", "#B7A8A6", "#17171A", "#1EB4E6", "#F4DE4A", "#0C0C10"
q = 0.00169
STRIPES = [[(187, 221), (189, 240), (184, 250), (192, 250), (175, 275), (150, 287), (134, 285), (131, 274), (150, 275), (165, 266), (172, 254), (160, 251), (178, 240)], [(203, 268), (198, 299), (222, 277), (235, 290), (238, 322), (235, 308), (229, 300), (205, 318), (190, 342), (186, 338), (184, 325), (187, 316), (150, 330), (134, 312), (135, 298), (148, 306), (175, 298), (192, 285)], [(225, 248), (245, 254), (260, 270), (278, 268), (280, 290), (264, 334), (266, 310), (265, 287), (250, 285), (245, 268)], [(311, 257), (330, 261), (336, 274), (327, 269), (322, 290), (316, 306), (318, 280)], [(335, 294), (344, 302), (343, 314), (338, 317), (325, 345), (306, 364), (298, 352), (318, 340), (331, 315)]]
MANE = [(166, 160), (188, 151), (206, 141), (200, 183), (211, 183), (202, 208), (213, 203), (205, 224), (232, 216), (224, 227), (250, 217), (243, 232), (264, 216), (264, 229), (308, 204), (297, 229), (368, 199), (328, 243), (401, 258), (368, 281), (398, 325), (388, 328), (370, 300), (348, 284), (372, 265), (330, 268), (310, 262), (240, 262), (205, 252), (188, 215), (178, 180)]


def zebstrika(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 215, 496, slope=-0.42)
    V.lump("skull", "head", 143, 186, 0, (37, 38, 31), COAL, 0, sub=5, fuse=True); V.flesh("muzzle", "head", [(132, 198, 6, 30), (114, 213, 10, 24), (98, 227, 12, 20), (94, 230, 12, 18)], COAL, seg=24); face = b.skin(0.0078, 4)
    V.flesh("neckh", "head", [(156, 200, 0, 32), (160, 226, 0, 33)], COAL, seg=26); V.flesh("neck", "body", [(158, 220, 0, 33), (164, 252, 0, 37), (174, 290, 0, 46)], COAL, seg=28); V.flesh("trunk", "body", [(172, 316, 0, 46), (210, 308, 0, 61), (262, 298, 0, 52), (306, 298, 0, 50)], COAL, seg=32)
    LEGS = {"legR": [(206, 336, 24, 33), (203, 370, 28, 23), (198, 402, 30, 14.5), (196, 440, 31, 12.5), (192, 472, 33, 13.5), (188, 488, 34, 15.5)], "legL": [(156, 338, -20, 32), (120, 350, -16, 21), (97, 360, -12, 15), (108, 385, -10, 11.5), (128, 412, -8, 11.5), (146, 431, -6, 11.5), (160, 437, -4, 13)], "hindR": [(312, 318, 20, 42), (322, 354, 26, 28), (334, 386, 30, 16.5), (334, 420, 30, 13), (331, 450, 31, 12.5), (324, 478, 33, 14), (321, 487, 34, 15.5)], "hindL": [(278, 340, -24, 34), (274, 378, -30, 18), (274, 410, -32, 13), (268, 440, -32, 12.5), (262, 470, -31, 14), (260, 476, -30, 15.5)]}
    for n, L in LEGS.items():
        V.flesh(n, n, L, COAL, seg=20)
    tree = b.skin(0.0086, 4); X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["skull", "muzzle", "neck", "trunk", "leg", "hind"]; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0))
    b.paint(lambda P: 0.5 * smoothstep(0, -50, D(P)), COALDK, on=on); b.paint(lambda P: 0.55 * smoothstep(326, 372, Y(P)), COALDK, on=["trunk"]); b.paint(sun((200, 340), (13, 34), 0.8), COALLT, on=["legR"]); b.paint(sun((246, 272), (30, 14), 0.6), COALLT, on=["trunk"]); b.paint(sun((146, 170), (18, 11), 0.6), COALLT, on=["skull"]); b.paint(sun((316, 330), (14, 26), 0.6), COALLT, on=["hindR"])
    band = lambda lo, hi, s=0.0, x0=0: (lambda P: smoothstep(-1.4, 1.4, Y(P) + s * (X(P) - x0) - lo) * smoothstep(1.4, -1.4, Y(P) + s * (X(P) - x0) - hi)); hoof = lambda y: (lambda P: smoothstep(-1.2, 1.2, Y(P) - y))
    for n, B, y in (("legR", ((404, 424), (450, 468)), 487), ("hindR", ((393, 413), (443, 460)), 480), ("hindL", ((388, 409), (437, 454)), 472)):
        for lo, hi in B:
            b.paint(band(lo, hi, 0.12, 330 if n == "hindR" else 270 if n == "hindL" else 198), WHITE, on=[n])
        b.paint(hoof(y), HOOF, on=[n])
    for P_ in ([(70, 368), (92, 364), (106, 366), (112, 376), (94, 390)], [(122, 392), (138, 403), (148, 420), (136, 438), (114, 416)]):
        b.paint(lambda P, P_=P_: lx.poly_mask(X(P), Y(P), P_, edge=1.6), WHITE, on=["legL"])
    b.paint(lambda P: smoothstep(-1.4, 1.4, X(P) - 157) * (Y(P) > 415), HOOF, on=["legL"]); b.paint(lambda P: smoothstep(1.02, 0.96, (((X(P) - 95) / 21.5) ** 2 + ((Y(P) - 229) / 18) ** 2) ** 0.5), NOSE, on=["muzzle"])
    for e, d, o in ((0, 170, None), (1, 0, -V.N)):
        V.marks(f"bolt{e}", "body", tree, [(sharp(O_), WHITE) for O_ in STRIPES], d=d, lift=1.0, fine=9.5, out=o)
    M = lambda n, L, l=0.9: V.marks(n, "head", face, L, d=150, lift=l, fine=5); M("blaze", [(sharp([(111, 175), (109, 190), (99, 207), (88, 212), (98, 200), (104, 186)]), WHITE)]); M("flash", [(sharp([(149, 188), (156, 177), (156, 185), (162, 187), (158, 193), (162, 199), (152, 203)]), WHITE)], 0.6); M("lip", [(line((116, 239), (126, 236), (134, 231), w=1.4), COALDK)])
    look = lambda X, Y: srgb(WHITE) + (srgb(WHITEDK) - srgb(WHITE)) * (0.5 * smoothstep(200, 262, np.asarray(Y)))[:, None]
    V.sail("mane", "body", sharp(MANE), look, 0, 8, fine=11, surface="fur"); V.sail("lockA", "head", sharp([(110, 65), (120, 126), (103, 150), (104, 174), (98, 180), (99, 150), (104, 138), (86, 143)]), look, lambda X, Y: -8 - 0.05 * (180 - np.asarray(Y, float)), 7, fine=8, surface="fur"); V.sail("lockB", "head", sharp([(161, 60), (155, 124), (163, 126), (166, 158), (146, 160), (126, 176), (137, 134), (111, 139), (118, 126)]), look, lambda X, Y: 16 - 0.10 * (180 - np.asarray(Y, float)), 7, fine=8, surface="fur")
    V.sail("shawl", "head", sharp([(176, 156), (190, 182), (188, 201), (164, 217), (172, 196), (176, 178)]), look, 31, 3.5, fine=7, surface="fur")
    V.lump("star", "body", 404, 338, 0, (15, 15, 13), WHITE, 0, sub=3, surface="fur")
    for i, (x, y, d) in enumerate(((420, 315, 2), (435, 336, 6), (428, 351, -6), (424, 394, 4), (376, 366, 4), (371, 333, -4), (392, 318, 10), (404, 336, 36), (408, 342, -36))):
        V.leaf(f"ray{i}", "body", [(404, 338, 0, 11), (404 + (x - 404) * 0.45, 338 + (y - 338) * 0.45, d * 0.45, 8.5), (x, y, d, 0.8)], WHITE, 0.7, seg=10)
    for n, O_, I_, d in (("earR", [(199, 117), (188, 150), (166, 161), (160, 154), (168, 133)], [(190, 128), (182, 147), (169, 153), (167, 148), (174, 135)], 20), ("earL", [(89, 119), (108, 136), (107, 158), (95, 157), (90, 140)], [(94, 130), (105, 139), (104, 153), (98, 151), (95, 141)], -18)):
        V.sail(n, "head", sharp(O_), NOSE, d, 5, fine=7, surface="fur"); V.sail(n + "in", "head", sharp(I_), BLUE, d + 5, 2, fine=6, surface="skin")
    b.build(voxel=0.0094, smooth=4, band=0.0045, wband=0.04)
    hy.gaze(b, face, eyes_at(V, face, ((142, 194, 0.05),)) + [across(V, face, 138, 192, tip=0.8, turn=-0.5)], (11.8 * q, 12 * q), [(-1.0, -0.5), (-0.25, 0.32), (0.45, 1.0), (0.9, 0.5), (1.0, -0.2), (0.55, -0.85), (-0.2, -1.0), (-0.76, -0.88)], [(None, YELLOW, None), (so.oval(0.52, 0.62, (-0.12, -0.04)), BLUE, None), (so.oval(0.22, 0.34, (-0.16, 0.06)), INK, None), (so.oval(0.10, 0.13, (-0.26, 0.10)), "#FFFFFF", None)], INK, brow=(0.05, 0.5), rim=1.12, line=0.34, fine=0.0080, base=0.0016)
    k.export(out)


if __name__ == "__main__":
    zebstrika(*args())
