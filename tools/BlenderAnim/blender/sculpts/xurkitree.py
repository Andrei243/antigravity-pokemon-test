# Xurkitree sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/xurkitree.py -- <the export's Xurkitree.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a bundle of cable that has
# got up and walked. A star of white spikes for a head and no face; a trunk of ribbed black flex that parts into legs and arms,
# bound at every joint by a white cable tie with its tail standing off like a leaf; arms that split in two strands and join again,
# and hands of bare copper wire; one foot a plug held up with its three pins out, the others roots on the ground.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
from sculptkit import outward
BLACK, BLACKDK, BLACKLT, WHITE, WHITEDK, COPPER, COPPERDK, COPPERLT = "#2C312E", "#161A18", "#5A625E", "#F2F7F5", "#C4D2CE", "#C27A38", "#8A4E1E", "#EAAE5E"
q = 0.00219


def xurkitree(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 245, 492, slope=-0.06)
    V.flesh("trunk", "body", [(238, 164, 0, 13), (236, 196, 0, 18), (233, 232, 0, 23), (230, 262, 0, 24)], BLACK, seg=26)
    V.flesh("armR0", "armR", [(248, 190, 4, 12), (264, 218, 10, 11.5), (284, 246, 14, 11), (300, 254, 16, 9)], BLACK, seg=16); V.flesh("armL0", "armL", [(222, 214, -4, 12), (206, 236, -4, 11), (184, 251, 0, 9), (164, 256, 4, 8)], BLACK, seg=16)
    for n, bone, L in (("armR1", "armR", [(294, 252, 16, 8), (312, 250, 22, 8), (326, 235, 26, 8), (344, 230, 28, 8), (366, 238, 28, 8)]), ("armR2", "armR", [(292, 256, 14, 8), (312, 270, 12, 8), (334, 274, 14, 8), (352, 260, 20, 8), (366, 246, 26, 8)]), ("armL1", "armL", [(168, 254, 4, 7), (150, 243, 10, 7), (132, 244, 14, 7), (114, 257, 16, 7)]), ("armL2", "armL", [(168, 260, 2, 7), (148, 272, 0, 7), (130, 273, 4, 7), (114, 264, 12, 7)])):
        V.flesh(n, bone, L, BLACK, seg=14)
    V.flesh("legL", "legL", [(217, 266, 10, 17), (207, 306, 18, 17), (200, 350, 22, 13), (194, 400, 24, 12.5), (190, 452, 26, 12), (187, 478, 28, 14)], BLACK, seg=22); V.flesh("rootL0", "legL", [(186, 484, 32, 14), (164, 490, 48, 11), (142, 495, 60, 9)], BLACK, seg=16); V.flesh("rootL1", "legL", [(192, 484, 30, 16), (210, 488, 38, 10), (226, 492, 44, 7)], BLACK, seg=14)
    V.flesh("legM", "legL", [(212, 322, -10, 12), (226, 372, -24, 11), (240, 418, -32, 10.5), (243, 452, -34, 10), (243, 476, -34, 11)], BLACK, seg=18); V.flesh("rootM0", "legL", [(240, 478, -34, 13), (222, 484, -26, 9), (208, 488, -20, 7)], BLACK, seg=12); V.flesh("rootM1", "legL", [(246, 478, -34, 13), (262, 484, -36, 9), (276, 486, -36, 6)], BLACK, seg=12)
    V.flesh("legR", "legR", [(244, 262, 4, 15), (274, 312, 10, 12), (302, 344, 14, 11.5), (320, 372, 18, 11), (326, 396, 20, 12), (321, 416, 22, 12)], BLACK, seg=18); V.flesh("strand", "legR", [(258, 278, 0, 6), (280, 290, -2, 5.5), (293, 312, 2, 5.5), (298, 334, 8, 6)], BLACK, seg=12); V.lump("plug", "legR", 312, 446, 28, (30, 25, 24), BLACK, 0, sub=4, fuse=True)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; fl = ["trunk", "arm", "leg", "root", "strand", "plug"]; b.paint(lambda P: 0.55 * smoothstep(0, -30, D(P)), BLACKDK, on=fl)
    c = np.array((229.0, 138.0, 0.0)); V.lump("core", "head", *c, (28, 27, 27), WHITE, 0, sub=4, surface="shell")
    for i, (x, y, d, w) in enumerate(((216, 62, 4, 15), (250, 87, 16, 14), (274, 96, -10, 14), (304, 120, 4, 15), (290, 169, 14, 14), (261, 188, 24, 13), (184, 198, 10, 16), (162, 157, 0, 13), (178, 135, 30, 13), (169, 100, 0, 15), (202, 100, -26, 13), (244, 154, 86, 17), (206, 128, 74, 15), (246, 112, 70, 14), (216, 172, 58, 14), (222, 112, -84, 16), (256, 150, -76, 16), (198, 156, -72, 15), (240, 96, -58, 14), (226, 184, -50, 14), (286, 132, -52, 13), (176, 122, -54, 13))):
        t = np.array((x, y, d), float); u = t - c; V.leaf(f"ray{i}", "head", [(*(c + u * 0.12), w), (*(c + u * 0.42), w * 0.72), (*t, 0.8)], WHITE if i % 3 else "#E2ECEA", 0.85, seg=8, surface="shell")
    def tie(n, bone, x, y, d, r, u, tail=None):
        """A cable tie: a white band round the flex along u, and its tail."""
        u = np.array(u, float); u /= np.linalg.norm(u); p = np.array((x, y, d), float); c = V.at(*p); w = V.at(*(p + u)) - V.at(*(p - u)); w /= np.linalg.norm(w); e = np.cross(w, V.N); e /= np.linalg.norm(e); g = np.cross(w, e); W, G = [], 24
        for s, h in ((0.86, -4.2), (1.16, -4.2), (1.24, 0.0), (1.16, 4.2), (0.86, 4.2)):
            W += [c + V.q * (w * h + r * s * (e * math.cos(t) + g * math.sin(t))) for t in np.linspace(0, 2 * math.pi, G, endpoint=False)]
        b.add("tie" + n, outward((np.array(W), [[i * G + j, i * G + (j + 1) % G, (i + 1) % 5 * G + (j + 1) % G, (i + 1) % 5 * G + j] for i in range(5) for j in range(G)])), WHITE, bone, fuse=False, surface="shell")
        if tail is not None:
            t = np.array(tail, float); a = p + (t - p) * 0.22; V.leaf("tag" + n, bone, [(*a, 4), (*(a + (t - a) * 0.35), 8.5), (*(a + (t - a) * 0.68), 8), (*t, 0.8)], WHITE, 0.4, seg=12, surface="shell"); v = t - a; pr = np.array((-v[1], v[0], 0.0)); pr /= np.linalg.norm(pr) + 1e-9
            for j, s in enumerate((0.4, 0.55, 0.7)):
                m = a + v * s; V.roll(f"rib{n}{j}", bone, [(*(m - pr * 4.5 + (0, 0, 3.4)), 0.9), (*(m + (0, 0, 4.4)), 1.0), (*(m + pr * 4.5 + (0, 0, 3.4)), 0.9)], WHITEDK, seg=6, per=2, surface="shell")
    tr_ = b.skin(0.0100, 4); L_ = lambda n, bone, P: V.marks(n, bone, tr_, [(line(*p, w=1.5), BLACKLT) for p in P], d=150, lift=0.7, fine=7); L_("flexa", "body", [((228, 186), (222, 224), (218, 256)), ((237, 184), (235, 224), (232, 262)), ((246, 188), (246, 224), (243, 252))]); L_("flexb", "legL", [((212, 292), (202, 318), (196, 340)), ((222, 290), (210, 320), (204, 340)), ((191, 362), (187, 400), (184, 448)), ((199, 362), (196, 400), (193, 448))]); L_("flexc", "legR", [((264, 296), (280, 318), (296, 336)), ((312, 358), (322, 380), (324, 404))])
    for T in (("a", "armR", 260, 212, 8, 12, (16, 28, 6), (302, 192, 16)), ("b", "armR", 296, 254, 16, 11, (1, 0.35, 0), (315, 214, 20)), ("c", "armR", 361, 241, 27, 13, (1, 0, 0), (351, 185, 22)), ("d", "armL", 212, 226, -4, 12.5, (-16, 22, 0), (179, 198, 0)), ("e", "armL", 166, 257, 4, 10, (1, -0.1, 0), (162, 216, 6)), ("f", "armL", 116, 261, 15, 11, (1, 0, 0), (119, 216, 16)), ("g", "legL", 213, 276, 12, 18, (-8, 40, 6), (174, 252, 30)), ("h", "legL", 200, 346, 22, 14, (-4, 40, 4), (148, 340, 30)), ("i", "legL", 189, 460, 26, 13, (-3, 40, 2), (146, 466, 34)), ("j", "legR", 252, 278, 5, 15.5, (26, 36, 6), (190, 236, 44)), ("k", "legR", 304, 346, 14, 12, (20, 30, 4)), ("l", "legR", 321, 417, 22, 12.5, (-4, 20, 2)), ("m", "legL", 220, 354, -19, 12.5, (12, 40, -8)), ("n", "legL", 243, 448, -34, 11, (2, 40, 0), (203, 446, -28))):
        tie(*T)
    for n, bone, h, C in (("R", "armR", (374, 238, 32), (((374, 214), (382, 190), (380, 176), (385, 163), 40), ((392, 218), (408, 212), (420, 198), (433, 194), 34), ((394, 244), (408, 246), (420, 254), (436, 258), 38), ((384, 262), (394, 266), (402, 278), (404, 289), 44), ((366, 254), (364, 262), (360, 266), (361, 269), 48), ((366, 220), (360, 212), (357, 200), (352, 190), 50))), ("L", "armL", (106, 262, 20), (((102, 248), (100, 240), (96, 234), (93, 226), 26), ((94, 256), (86, 252), (82, 250), (76, 247), 20), ((108, 274), (104, 284), (98, 288), (97, 296), 30), ((118, 276), (122, 286), (120, 290), (123, 297), 24), ((126, 272), (134, 274), (138, 280), (147, 283), 10), ((120, 250), (124, 242), (128, 240), (128, 230), 8)))):
        V.lump("knot" + n, bone, *h, (9, 9, 9), COPPER, 0, sub=3, surface="shell")
        for i, w in enumerate(C):
            dd = w[4]; P = [(*h, 3.6)] + [(x, y, h[2] + (dd - h[2]) * (j + 1) / 4, 3.4) for j, (x, y) in enumerate(w[:4])]; V.roll(f"wire{n}{i}", bone, P, COPPERLT if i % 2 else COPPER, seg=8, per=3, surface="shell")
    F = lambda n, bone, L: V.leaf(n, bone, L, COPPERLT, 0.9, seg=10, surface="shell")
    for i, L in enumerate(([(300, 436, 50, 6), (292, 446, 60, 5), (284, 458, 64, 0.9)], [(326, 442, 50, 6), (326, 452, 58, 5), (329, 464, 62, 0.9)], [(310, 456, 50, 7), (309, 470, 58, 5.5), (307, 489, 60, 0.9)])):
        F(f"pin{i}", "legR", L)
    for i, (x, y, d, x_, y_, d_) in enumerate(((148, 490, 64, 134, 498, 76), (168, 488, 56, 158, 498, 70), (224, 490, 44, 238, 493, 48), (274, 484, -36, 288, 488, -36), (212, 486, -20, 200, 491, -16))):
        F(f"root{i}", "legL", [(x, y, d, 5), ((x + x_) / 2, (y + y_) / 2, (d + d_) / 2, 4.5), (x_, y_, d_, 0.9)])
    core = V.tree("core")
    b.build(voxel=0.0118, smooth=3, band=0.005, wband=0.045)
    hy.gaze(b, core, eyes_at(V, core, ((236, 138, 0.25), (222, 138, -0.25))), (3.5 * q, 3.5 * q), so.oval(1.0, 1.0), [(None, WHITE, None)], "#E8F0EE", brow=(0.05, 0.6), rim=1.02, line=0.3, fine=0.0060, base=0.0010, shut="#E8F0EE")
    k.export(out)


if __name__ == "__main__":
    xurkitree(*args())
