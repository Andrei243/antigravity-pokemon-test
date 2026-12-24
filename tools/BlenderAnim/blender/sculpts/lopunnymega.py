# Lopunny-Mega sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lopunnymega.py -- <the export's Lopunny-Mega.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a dancer in torn stockings, in the
# middle of a kick. She stands on the point of one foot with the other drawn up; both fists are up in muffs of cream wool with three black
# claws over the edge; her ears have become two chains, brown and tied in wool twice, that fly round her as she turns; and
# two tall cream feathers stand on her brow.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
lm = sibling("lucariomega")
BROWN, BROWNDK, BROWNLT, CREAM, CREAMDK, CREAMLT, BLACK, BLACKDK, BLACKLT, PINK, PINKDK, INK = "#8C4830", "#5C2A1A", "#B26648", "#F4DE92", "#CCAE5E", "#FCF2BE", "#343130", "#1E1C1C", "#54504E", "#E88CA8", "#B04C70", "#100C0E"
q = 0.00228


def lopunnymega(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = lm.drawn_in(95, 235, 0.84)(b, q, 178, 500, slope=-0.24)
    V.lump("skull", "head", 146, 178, 0, (42, 41, 40), BROWN, 0, sub=5, fuse=True); V.flesh("muzzle", "head", [(142, 198, 14, 27), (134, 207, 24, 17), (129, 211, 30, 9)], BROWN, seg=22); face = b.skin(0.0085, 4)
    V.flesh("neck", "body", [(162, 206, 0, 9), (168, 226, 0, 9.5), (176, 244, 0, 15), (188, 262, 0, 22), (197, 282, 0, 27)], BLACK, seg=22); V.flesh("legR", "legR", [(204, 276, 14, 25), (178, 272, 24, 20), (168, 280, 26, 18), (184, 300, 26, 14.5), (206, 320, 26, 12)], BLACK, seg=20); V.flesh("legL", "legL", [(192, 296, -8, 23), (176, 330, -10, 21), (172, 366, -10, 18), (184, 390, -8, 14), (193, 420, -8, 11.5), (192, 452, -6, 10)], BLACK, seg=20)
    V.flesh("armL", "armL", [(172, 226, 8, 6), (152, 234, 16, 5.6), (124, 242, 24, 6)], BROWN, seg=12); V.flesh("armR", "armR", [(172, 228, 6, 6), (184, 222, 16, 5.6), (204, 212, 24, 6)], BROWN, seg=12); tree = b.skin(0.0085, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.5 * smoothstep(0, -36, D(P)), BROWNDK, on=["skull", "muzzle", "arm"]); b.paint(lambda P: 0.5 * smoothstep(0, -24, D(P)), BLACKDK, on=["neck", "leg"]); b.paint(lambda P: 0.55 * np.exp(-(((X(P) - 134) / 18) ** 2 + ((Y(P) - 186) / 10) ** 2)) * (D(P) > 0), BROWNLT, on=["skull", "muzzle"]); b.paint(lambda P: lx.poly_mask(X(P), Y(P), [(166, 232), (182, 234), (204, 256), (190, 262), (166, 262)], edge=1.8) * (D(P) > 0), BROWN, on=["neck"])
    M = lambda n, bone, t, L, l=0.9, f=5.5: V.marks(n, bone, t, L, d=170, lift=l, fine=f); M("tearR", "legR", tree, [(oval(200, 268, 5.5, 14, -18), BROWN)]); M("tearL", "legL", tree, [(oval(170, 336, 9, 6.5, 0), BROWN), (oval(182, 364, 13, 7.5, 6), BROWN)])
    V.lump("bun", "tail", 232, 268, -22, (22, 22, 22), BROWN, 0, sub=4, surface="fur")
    puff = lambda n, bone, C: [V.lump(f"{n}{i}", bone, x, y, d, (r, r * 0.95, r * 0.95), CREAM if i % 2 else CREAMLT, 0, sub=4 if r > 17 else 3, surface="fur") for i, (x, y, d, r) in enumerate(C)]
    puff("cuffR", "legR", ((206, 338, 26, 19), (226, 322, 22, 17), (230, 344, 24, 17), (214, 346, 36, 14))); V.flesh("footR", "legR", [(222, 346, 28, 13), (226, 362, 30, 13), (226, 366, 34, 11)], CREAM, seg=14, fuse=False); puff("cuffL", "legL", ((178, 466, -2, 18), (196, 454, -4, 19), (209, 436, -6, 13), (188, 462, 10, 15))); V.flesh("footL", "legL", [(190, 468, -4, 14), (188, 484, 2, 14), (186, 490, 8, 11)], CREAM, seg=14, fuse=False)
    for i, (bone, L) in enumerate((("legR", ((218, 372, 44), (226, 375, 46), (234, 371, 42))), ("legL", ((179, 496, 17), (187, 499, 20), (195, 496, 16))))):
        for j, (x, y, d) in enumerate(L):
            V.lump(f"toe{i}{j}", bone, x, y - 3, d - 3, (5.5, 6, 6), CREAMLT, 0, sub=2, surface="fur")
    for n, bone, x, y, d, C in (("L", "armL", 108, 244, 30, ((103, 250), (112, 243), (122, 239))), ("R", "armR", 214, 194, 32, ((182, 201), (192, 199), (203, 203)))):
        V.lump("muff" + n, bone, x, y, d, (31, 30, 25), CREAM, 0, sub=5, surface="fur"); V.lump("paw" + n, bone, x + (3 if n == "L" else -10), y + 1, d + 13, (22, 22, 16), CREAMLT, 0, sub=4, surface="fur")
        for i, (cx, cy) in enumerate(C):
            V.leaf(f"claw{n}{i}", bone, [(cx, cy - 7, d + 28, 5), (cx, cy, d + 31, 5.6), (cx + (3 if n == "L" else -2), cy + 9, d + 29, 1.2)], BLACK, 0.8, seg=9, surface="shell")
    S_ = lambda n, bone, L: V.roll(n, bone, L, BROWN, seg=18, per=5, surface="fur")
    S_("chainL0", "earL", [(132, 146, -12, 8), (122, 90, -18, 20), (106, 84, -20, 23), (86, 118, -18, 25), (70, 152, -14, 22), (60, 180, -10, 13)]); puff("tieL0", "earL", ((36, 190, -8, 21), (56, 196, 0, 23), (76, 190, -6, 22), (56, 186, -20, 20))); S_("chainL1", "earL", [(56, 206, -8, 13), (54, 236, -8, 23), (57, 272, -8, 26), (61, 304, -8, 21), (62, 322, -8, 12)]); puff("tieL1", "earL", ((44, 338, -6, 21), (66, 340, 0, 21), (90, 326, -6, 21), (66, 330, -20, 19))); S_("chainL2", "earL", [(84, 342, -6, 12), (106, 362, -6, 21), (134, 386, -8, 22), (160, 400, -12, 13), (176, 403, -14, 3)])
    S_("chainR0", "earR", [(150, 146, -20, 8), (144, 88, -30, 17), (172, 88, -36, 20), (204, 112, -38, 22), (226, 134, -38, 18), (242, 150, -36, 11)]); puff("tieR0", "earR", ((256, 168, -34, 21), (274, 146, -34, 21), (258, 152, -24, 19), (270, 160, -46, 18))); S_("chainR1", "earR", [(270, 168, -36, 12), (300, 176, -38, 21), (334, 192, -40, 21), (366, 212, -40, 11)]); puff("tieR1", "earR", ((386, 188, -40, 21), (388, 214, -32, 20), (384, 238, -40, 20), (392, 212, -50, 18))); S_("chainR2", "earR", [(404, 210, -42, 13), (434, 206, -44, 23), (468, 190, -46, 19), (490, 168, -48, 9), (497, 154, -48, 2.4)])
    F = lambda n, L, c, f=0.55: V.leaf(n, "head", L, c, f, seg=14); F("plumeL", [(126, 148, 40, 7), (100, 112, 38, 20), (74, 72, 32, 18), (57, 42, 28, 5)], CREAM); F("plumeR", [(134, 148, 38, 7), (152, 108, 38, 22), (170, 62, 32, 20), (183, 23, 26, 6)], CREAM); F("browL", [(132, 146, 44, 8), (112, 156, 44, 14), (92, 172, 32, 8)], CREAMLT); F("browR", [(132, 146, 44, 8), (154, 154, 42, 15), (170, 168, 32, 10)], CREAMLT); V.lump("knot", "head", 131, 146, 42, (11, 9, 9), CREAMLT, 0, sub=3, surface="fur")
    V.lump("nose", "head", 128, 209, 38, (4.6, 3.6, 3.4), PINK, 0, sub=2, surface="shell"); M("smile", "head", face, [(line((130, 215), (136, 222), (146, 220), (154, 213), w=1.1), INK)], 0.8, 4)
    b.build(voxel=0.0105, smooth=4, band=0.0045, wband=0.035)
    hy.gaze(b, face, eyes_at(V, face, ((164, 190, 0.40), (120, 190, -0.55))), (11 * q, 17.5 * q), [(-0.95, -0.95), (-0.85, 0.0), (-0.35, 0.62), (0.35, 0.92), (0.95, 1.02), (1.0, 0.0), (0.5, -0.86), (-0.2, -1.0)], [(None, INK, None), (so.oval(0.66, 0.70, (0.02, -0.10)), PINK, None), (so.oval(0.36, 0.52, (0.06, -0.10)), INK, None), (so.oval(0.26, 0.24, (-0.30, 0.34)), "#FFFFFF", None)], INK, brow=(0.05, 0.6), rim=1.06, line=0.30, fine=0.0080, base=0.0022)
    k.export(out)


if __name__ == "__main__":
    lopunnymega(*args())
