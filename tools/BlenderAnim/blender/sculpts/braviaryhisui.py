# Braviary-Hisui sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/braviaryhisui.py -- <the export's Braviary-Hisui.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): an eagle that has seen something
# we have not. It comes down with its feet first, in a white bonnet of feathers bigger than its body, over whose brow
# burns a second pair of eyes, a violet flame with cyan rings in it; the beak open and screaming; long white fingers to the
# wings over a hem of slate, a slate body, a white fan of a tail, and yellow feet with four black hooks each.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
strand = sibling("zoroarkhisui").strand
WHITE, WHITEDK, SLATE, SLATEDK, SLATELT, YELLOW, YELLOWDK, HOOK, MAW, RED, FLAME, FLAMELT, CYAN, EYE, INK = "#F6F5F5", "#C4C6CC", "#54585C", "#34373A", "#74797E", "#F2B838", "#B47C1C", "#3C464C", "#E8644C", "#A8381C", "#EA8CEE", "#F6CCF8", "#B4FAFA", "#4CA098", "#141618"
q = 0.00117


def braviaryhisui(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 240, 541, slope=-0.30)
    V.lump("bonnet", "head", 164, 226, 0, (63, 60, 56), WHITE, 0, sub=5, fuse=True); V.lump("chin", "head", 178, 270, 0, (40, 32, 42), WHITE, 0, sub=4, fuse=True); V.lump("brow", "head", 128, 262, 8, (40, 36, 36), WHITE, 0, sub=4, fuse=True); V.lump("cheek", "head", 136, 294, 8, (22, 15, 26), SLATE, 0, sub=3, fuse=True); face = b.skin(0.0052, 4)
    V.flesh("trunk", "body", [(216, 268, 0, 40), (238, 306, 0, 52), (256, 346, 0, 56), (270, 378, 0, 46)], SLATE, seg=28); V.flesh("thighR", "legR", [(282, 368, 16, 34), (290, 396, 24, 26), (290, 422, 30, 17)], SLATE, seg=20); V.flesh("thighL", "legL", [(226, 360, -18, 32), (212, 386, -20, 23), (202, 400, -20, 15)], SLATE, seg=20)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.55 * smoothstep(0, -50, D(P)), SLATEDK, on=["trunk", "thigh"]); b.paint(lambda P: 0.45 * np.exp(-(((X(P) - 252) / 26) ** 2 + ((Y(P) - 304) / 26) ** 2)) * (D(P) > 0), SLATELT, on=["trunk"]); b.paint(lambda P: 0.55 * smoothstep(0, -50, D(P)), WHITEDK, on=["bonnet", "chin", "brow"]); b.paint(lambda P: 0.4 * smoothstep(270, 306, Y(P)), WHITEDK, on=["chin"])
    F = lambda n, bone, L, c, f=0.4, s=7, **kw: strand(V, n, bone, L, c, f, seg=s, per=3, **kw)
    n = 0; R = (63, 60, 56)
    for a in range(-84, 211, 21):                                    # the bonnet's feathers, in rows from the crown back
        for j, h in enumerate((-46, -14, 18, 48)):
            t, e = math.radians(a + (10 if j % 2 else 0)), math.radians(h); u = np.array((math.cos(t) * math.cos(e), math.sin(t) * math.cos(e), math.sin(e))); p = np.array((166, 230, 0)) + u * R * 0.93; lean = np.array((0.75, 0.25, 0.0)); w = lean - u * (lean @ u); w = w / (np.linalg.norm(w) + 1e-6)
            if p[0] < 138 and p[1] > 200 or p[1] > 268:
                continue
            tip = p + w * 26 + u * 9; F(f"plume{n}", "head", [(*(p - w * 9), 6), (*(p + w * 5 + u * 3), 9), (*tip, 0.8)], WHITE if n % 3 else "#E4E6EA", 0.35, 6); n += 1
    for i, (x0, y0, x, y, d) in enumerate(((196, 262, 226, 252, 20), (196, 272, 222, 270, 26), (190, 282, 210, 292, 24), (180, 290, 190, 304, 26), (168, 292, 172, 311, 28), (158, 290, 154, 300, 32), (198, 268, 224, 262, -16), (188, 284, 202, 300, -14), (174, 292, 178, 310, -8), (200, 256, 228, 242, 0))):
        F(f"ruff{i}", "head", [(x0, y0, d, 11), ((x0 + x) / 2, (y0 + y) / 2, d + 5, 9), (x, y, d, 0.8)], WHITE if i % 2 else "#E4E6EA", 0.5, 7)
    M = lambda n, L, l=0.9, f=4.6: V.marks(n, "head", face, L, d=170, lift=l, fine=f)
    M("flame0", [([(98, 286), (88, 266), (90, 250), (99, 240), (101, 222), (109, 238), (114, 256), (128, 246), (146, 236), (166, 230), (188, 226), (180, 244), (186, 250), (170, 264), (156, 280), (134, 284), (116, 293)], FLAMELT)]); M("flame1", [([(100, 284), (94, 264), (98, 244), (108, 246), (113, 264), (130, 250), (150, 241), (176, 236), (168, 254), (152, 274), (132, 281), (116, 291)], FLAME)], 1.7); M("ring", [(line((112, 275), (116, 260), (128, 252), (146, 247), (162, 246), (156, 262), (144, 275), (126, 280), (112, 277), w=2.4), CYAN)], 2.6); M("ring2", [(sharp([(118, 276), (124, 265), (139, 261), (136, 270), (126, 277)]), CYAN)], 2.6); M("ring3", [(line((88, 258), (92, 268), (97, 280), w=2.0), CYAN)], 2.6)
    for i, L in enumerate(([(100, 214, 34, 3), (106, 206, 36, 5), (113, 204, 38, 0.8)], [(192, 214, 44, 3), (202, 210, 46, 5), (212, 208, 44, 0.8)], [(76, 232, 22, 3), (69, 222, 20, 5), (72, 212, 18, 0.8)], [(194, 246, 48, 2.6), (201, 242, 48, 4), (208, 236, 46, 0.8)])):
        F(f"spark{i}", "head", L, FLAMELT, 0.4, 8, surface="skin")
    V.flesh("beak", "head", [(130, 302, 10, 17), (114, 302, 16, 16), (102, 310, 20, 11), (98, 322, 21, 7), (100, 334, 21, 1.2)], YELLOW, seg=18, fuse=False, surface="shell"); V.leaf("cere", "head", [(106, 298, 26, 9), (105, 288, 24, 7), (103, 276, 20, 1)], RED, 0.7, seg=10, surface="shell"); V.flesh("jaw", "head", [(144, 306, 10, 8), (134, 322, 16, 7), (124, 336, 20, 5), (118, 344, 22, 1.4)], YELLOW, seg=14, fuse=False, surface="shell"); V.flesh("maw", "head", [(136, 306, 14, 9), (127, 318, 19, 8), (121, 332, 23, 4)], MAW, seg=12, fuse=False, surface="skin")
    rise = lambda k_, x: (lambda X_, Y_: k_ * (30 + 0.30 * np.abs(np.asarray(X_, float) - x)))
    wR = [(246, 262), (238, 282), (241, 298), (250, 274), (268, 256), (300, 236), (332, 218), (352, 206), (382, 212), (420, 222), (448, 219), (430, 212), (412, 202), (450, 206), (483, 191), (452, 190), (425, 184), (466, 178), (501, 137), (466, 154), (422, 161), (480, 135), (494, 80), (450, 118), (413, 135), (455, 95), (469, 50), (462, 34), (436, 76), (390, 118), (415, 80), (421, 45), (407, 13), (390, 60), (365, 100), (315, 148), (305, 176), (302, 205), (284, 230)]
    V.sail("wingR", "wingR", wR, lambda X_, Y_: srgb(WHITE) + (srgb(WHITEDK) - srgb(WHITE)) * (0.4 * smoothstep(400, 480, np.asarray(X_)))[:, None], rise(1, 246), 3.6, fine=11, smooth=3, surface="fur"); V.sail("hemR", "wingR", [(256, 262), (300, 226), (340, 200), (408, 222), (423, 244), (394, 237), (407, 259), (378, 250), (390, 273), (365, 263), (371, 283), (352, 273), (357, 291), (337, 280), (341, 296), (322, 284), (327, 299), (310, 288), (315, 301), (295, 282), (268, 276)], SLATE, lambda X_, Y_: 23 + 0.30 * np.abs(np.asarray(X_, float) - 246), 3.4, fine=12, surface="fur"); V.flesh("shoulderR", "wingR", [(246, 280, 36, 9), (262, 254, 42, 14), (290, 228, 46, 13), (306, 196, 48, 9)], WHITE, seg=14, fuse=False, surface="fur")
    wL = [(172, 196), (140, 200), (104, 202), (80, 185), (68, 155), (45, 132), (13, 117), (40, 115), (73, 139), (56, 112), (32, 94), (65, 103), (90, 134), (80, 106), (62, 87), (95, 105), (109, 132), (106, 110), (96, 93), (118, 105), (126, 137), (128, 109), (140, 125), (139, 145), (150, 133), (153, 152), (166, 170)]
    V.sail("wingL", "wingL", wL, "#E6E8EC", rise(-1, 150), 3.4, fine=11, smooth=3, surface="fur"); V.sail("hemL", "wingL", [(172, 196), (150, 152), (120, 164), (96, 186), (110, 206), (124, 200), (136, 214), (150, 204)], SLATE, lambda X_, Y_: -36 - 0.30 * np.abs(np.asarray(X_, float) - 150), 3.2, fine=8, surface="fur"); V.flesh("shoulderL", "wingL", [(206, 262, -36, 14), (184, 226, -40, 16), (160, 194, -38, 12)], SLATE, seg=14, fuse=False, surface="fur")
    V.sail("tail", "tail", [(290, 350), (318, 364), (350, 372), (396, 392), (424, 410), (448, 428), (412, 422), (420, 430), (388, 424), (394, 440), (380, 436), (393, 459), (364, 430), (374, 458), (346, 428), (324, 424), (298, 412), (284, 384)], lambda X_, Y_: srgb(WHITE) + (srgb(WHITEDK) - srgb(WHITE)) * (0.6 * smoothstep(400, 440, np.asarray(Y_)))[:, None], 4, 3.6, fine=11, surface="fur"); F("stripe", "body", [(290, 296, 44, 2), (308, 332, 34, 6), (318, 366, 20, 1)], WHITE, 0.4, 10)
    for i, (bone, L) in enumerate([("legR", [(x0, y0, d, 9), ((x0 + x) / 2, (y0 + y) / 2, d + 5, 7), (x, y, d, 0.8)]) for x0, y0, x, y, d in ((282, 420, 268, 402, 44), (286, 424, 300, 412, 46), (296, 424, 312, 430, 38), (294, 430, 303, 456, 40), (284, 432, 280, 458, 42), (290, 430, 308, 440, 14), (284, 428, 292, 452, 10))] + [("legL", [(x0, y0, d, 8), ((x0 + x) / 2, (y0 + y) / 2, d + 5, 6), (x, y, d, 0.8)]) for x0, y0, x, y, d in ((202, 394, 190, 370, -10), (196, 396, 178, 383, -8), (206, 402, 216, 420, -10), (202, 404, 202, 431, -8), (196, 404, 186, 422, -6), (208, 398, 218, 408, -26))]):
        F(f"cuff{i}", bone, L, SLATE if i % 2 else SLATELT, 0.6, 7)
    for bone, L in (("legR", [(284, 432, 34, 9), (274, 440, 42, 11), (264, 446, 48, 13)]), ("legL", [(202, 402, -14, 8), (186, 404, -8, 10), (174, 408, -2, 12)])):
        V.roll("ankle" + bone, bone, L, YELLOW, seg=14, surface="skin")
    T = (("legR", (264, 446, 48), ((228, 428, 58, 230, 450), (240, 420, 68, 241, 442), (262, 421, 72, 257, 447), (266, 478, 46, 252, 471))), ("legL", (174, 408, -2), ((132, 392, 8, 129, 413), (146, 380, 18, 136, 403), (162, 382, 22, 147, 403), (170, 438, -2, 150, 434))))
    for bone, r, D_ in T:
        for i, (x, y, d, cx, cy) in enumerate(D_):
            r_ = np.array(r, float); t = np.array((x, y, d), float); V.roll(f"toe{bone}{i}", bone, [(*r_, 11), (*(r_ * 0.45 + t * 0.55 + (0, -5 if i < 3 else 0, 4)), 8.5), (*t, 8)], YELLOW, seg=12, per=4, surface="skin"); F(f"hook{bone}{i}", bone, [(x, y + (2 if i < 3 else 0), d + 3, 7), ((x + cx) / 2 - 2, (y + cy) / 2, d + 8, 5.4), (cx, cy, d + 6, 0.8)], HOOK, 0.9, 9, surface="shell")
    b.build(voxel=0.0068, smooth=4, band=0.003, wband=0.026)
    hy.gaze(b, face, eyes_at(V, face, ((130, 294, 0.05),)) + [across(V, face, 118, 294, tip=0.85, turn=-0.4)], (10.5 * q, 8.5 * q), [(-0.95, 0.35), (0.1, 0.9), (0.75, 0.95), (1.0, 0.1), (0.5, -0.8), (-0.3, -0.95), (-0.9, -0.4)], [(None, WHITE, None), (so.oval(0.55, 0.80, (-0.10, 0.0)), EYE, None), (so.oval(0.30, 0.46, (-0.10, 0.0)), "#1C4844", None), (so.oval(0.12, 0.18, (-0.24, 0.30)), "#FFFFFF", None)], INK, brow=(0.05, 0.5), rim=1.14, line=0.4, fine=0.0052, base=0.0014)
    k.export(out)


if __name__ == "__main__":
    braviaryhisui(*args())
