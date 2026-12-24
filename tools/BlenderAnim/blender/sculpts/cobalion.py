# Cobalion sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cobalion.py -- <the export's Cobalion.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a stag cast in steel. It
# stands with one foreleg out, the neck a pillar that ends behind in a crest; two ringed horns lie back from between the eyes
# as long as the neck; under the pale narrow face hangs a white beard down to the knees of the chest; gold blades stand from
# the shoulders, ice-pale ones for a tail, and the legs end in pale spats over iron hooves.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
from sculptkit import spline
BLUE, BLUEDK, BLUELT, PALE, PALEDK, IRON, IRONLT, GOLD, GOLDDK, GOLDLT, SNOW, SNOWDK, ICE, WHITE, INK = "#2F8CB4", "#175A78", "#55B8DC", "#B8D6E2", "#7E9EAE", "#45484E", "#666A72", "#DFA45E", "#A8703A", "#F3CB92", "#F7F8FA", "#C4CCD8", "#D2EEF6", "#F8F8F8", "#141416"
q = 0.00223


def cobalion(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 250, 492, slope=-0.40)
    V.lump("skull", "head", 164, 164, 0, (26, 27, 24), PALE, 0, sub=5, fuse=True); V.flesh("snout", "head", [(156, 170, 4, 20), (142, 167, 8, 13), (130, 162, 9, 6), (126, 161, 9, 3)], PALE, seg=22); face = b.skin(0.0094, 4)
    V.flesh("neckh", "head", [(186, 158, 0, 22), (196, 176, 0, 23), (200, 206, 0, 23)], BLUE, seg=24); V.flesh("nape", "head", [(200, 156, 0, 20), (222, 146, 0, 10), (243, 140, 0, 2)], BLUE); V.flesh("neck", "body", [(200, 200, 0, 23), (200, 234, 0, 27), (202, 268, 0, 42)], BLUE, seg=26); V.lump("chest", "body", 200, 306, 0, (50, 58, 46), BLUE, 0, sub=5, fuse=True); V.flesh("trunk", "body", [(214, 308, 0, 52), (262, 310, 0, 42), (300, 312, 0, 40), (322, 318, 0, 42)], BLUE, seg=30)
    LEGS = {"legR": [(238, 324, 26, 40), (248, 368, 30, 25), (254, 408, 32, 17.5), (260, 440, 34, 18), (262, 470, 38, 24), (258, 486, 42, 26)], "legL": [(180, 336, -22, 34), (162, 380, -26, 20), (160, 416, -24, 17), (172, 446, -22, 18), (176, 468, -20, 23), (172, 482, -18, 25)], "hindR": [(320, 330, 20, 44), (338, 380, 28, 28), (354, 416, 32, 19), (361, 446, 34, 19), (364, 472, 38, 25), (360, 487, 42, 27)], "hindL": [(300, 336, -24, 38), (306, 382, -32, 23), (314, 418, -34, 16.5), (320, 446, -34, 17), (320, 466, -32, 23), (316, 478, -30, 25)]}
    for n, L in LEGS.items():
        V.flesh(n, n, L, BLUE, seg=22)
    tree = b.skin(0.0110, 4); X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["neck", "nape", "chest", "trunk", "leg", "hind"]; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0))
    b.paint(lambda P: 0.5 * smoothstep(0, -50, D(P)), BLUEDK, on=on); b.paint(lambda P: 0.5 * smoothstep(326, 366, Y(P)), BLUEDK, on=["trunk", "chest"]); b.paint(sun((232, 284), (24, 24), 0.8), BLUELT, on=["trunk", "chest"]); b.paint(sun((248, 356), (9, 40), 0.6), BLUELT, on=["legR"]); b.paint(sun((312, 316), (14, 28), 0.7), BLUELT, on=["hindR", "trunk"]); b.paint(sun((200, 206), (8, 34), 0.5), BLUELT, on=["neck"]); b.paint(lambda P: 0.5 * smoothstep(174, 192, Y(P)), PALEDK, on=["skull", "snout"])
    for n, A_, B_, x0 in (("legR", [232, 243, 252, 280, 290], [436, 441, 447, 417, 410], 250), ("legL", [146, 156, 164, 186, 196], [442, 447, 449, 420, 412], 166), ("hindR", [336, 346, 354, 376, 388], [434, 439, 442, 415, 406], 352), ("hindL", [294, 304, 312, 334, 344], [434, 438, 441, 415, 406], 312)):
        f = lambda P, A_=A_, B_=B_: Y(P) - np.interp(X(P), A_, B_); b.paint(lambda P, f=f: smoothstep(-3, 3, f(P)), IRON, on=[n]); b.paint(lambda P, f=f: smoothstep(-3, 3, f(P) - 14), PALE, on=[n]); y1 = LEGS[n][-1][1]
        b.paint(lambda P, x0=x0, y1=y1: lx.poly_mask(X(P), Y(P), [(x0 - 50, y1 + 60), (x0 - 40, y1 - 2), (x0 - 18, y1 - 14), (x0 + 12, y1 - 14), (x0 + 22, y1 - 4), (x0 + 25, y1 + 60)], edge=2.4), IRON, on=[n])
    for e, d, o in ((0, 170, None), (1, 0, -V.N)):
        V.marks(f"nick{e}", "body", tree, [(sharp(O_), IRON) for O_ in ([(196, 222), (199, 211), (211, 202), (208, 213), (200, 223)], [(201, 241), (205, 230), (212, 228), (208, 238)], [(331, 326), (337, 334), (341, 351), (335, 345)], [(341, 326), (345, 334), (342, 331)])], d=d, lift=1.0, fine=6, out=o)
    V.lump("poll", "head", 200, 144, 0, (18, 11, 15), IRON, 0, sub=3)
    for t, L in (("R", [(140, 157, 12, 4), (156, 146, 20, 11), (180, 135, 26, 13), (204, 120, 28, 12.5), (222, 106, 28, 10.5), (238, 94, 28, 9.5), (260, 77, 26, 6), (285, 62, 24, 0.9)]), ("L", [(140, 156, 4, 4), (156, 138, -6, 10), (178, 122, -16, 12), (200, 110, -22, 12), (218, 100, -26, 10), (236, 96, -30, 8.5), (256, 88, -34, 5.5), (275, 82, -38, 0.9)])):
        V.roll("horn" + t, "head", L, GOLD if t == "R" else "#CE9450", seg=18, per=5, surface="shell"); A_ = np.array(L, float); W_ = spline(A_[:, :3], n=61); r_ = spline([(r, 0, 0) for r in A_[:, 3]], n=61)[:, 0]
        for i, j in enumerate((12, 17, 23, 30, 45, 52)):
            V.roll(f"ring{t}{i}", "head", [(*W_[j - 1], r_[j] * 0.94), (*W_[j], r_[j] * 1.13), (*W_[j + 1], r_[j] * 0.94)], GOLDDK, seg=18, per=2, surface="shell")
    B = lambda n, L, c=SNOW, f=0.75: V.leaf(n, "head", L, c, f, seg=18)
    B("beard0", [(172, 196, 20, 13), (150, 214, 28, 25), (142, 244, 32, 29), (156, 270, 32, 25), (174, 290, 28, 18), (180, 308, 34, 11), (170, 327, 44, 0.9)]); B("beard1", [(164, 218, 34, 18), (152, 244, 40, 21), (166, 268, 38, 20), (186, 286, 32, 14), (194, 300, 28, 8), (188, 314, 26, 0.9)], "#ECF0F4"); B("wispa", [(160, 206, 28, 12), (142, 205, 28, 8), (128, 195, 28, 0.9)]); B("wispb", [(158, 208, 32, 12), (174, 203, 30, 8), (185, 196, 28, 0.9)]); B("wispc", [(160, 254, 42, 13), (178, 256, 42, 8), (193, 248, 40, 0.9)]); B("beard2", [(166, 210, 4, 18), (150, 236, 2, 24), (158, 266, 6, 20), (170, 288, 8, 11), (172, 306, 8, 0.9)], SNOWDK)
    glow = lambda X_, Y_: srgb(GOLD) + (srgb(GOLDLT) - srgb(GOLD)) * smoothstep(300, 235, np.asarray(Y_))[:, None] * 0.7
    for t, s in (("R", 1), ("L", -1)):
        V.sail("blade" + t, "body", sharp([(220, 314), (240, 270), (258, 244), (273, 222), (266, 273), (303, 233), (285, 283), (305, 275), (290, 297), (270, 321), (266, 306), (258, 300), (245, 301)]), glow, lambda X_, Y_, s=s: s * (50 + 0.20 * (314 - np.asarray(Y_, float))), 6, fine=9, surface="shell")
    for i, (x, y, d) in enumerate(((387, 237, 4), (396, 270, -4), (374, 301, 6), (355, 319, -4), (376, 252, 24), (380, 284, -24))):
        V.leaf(f"tail{i}", "tail", [(306, 284, 0, 9), (306 + (x - 306) * 0.45, 284 + (y - 284) * 0.40 - 4, d * 0.5, 15 if i < 2 else 11), (x, y, d, 0.9)], ICE if i % 2 == 0 else PALE, 0.5, seg=14)
    V.marks("line", "head", face, [(line((149, 172), (157, 167), (180, 173), w=1.2), PALEDK), (line((141, 181), (150, 179), (160, 180), w=1.4), INK), (line((130, 159), (134, 165), (130, 171), w=1.1), INK)], d=150, lift=0.9, fine=5)
    b.build(voxel=0.0112, smooth=4, band=0.005, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((163, 158, 0.08),)) + [across(V, face, 160, 158, tip=0.8, turn=-0.5)], (13.5 * q, 10 * q), [(-1.0, -0.1), (-0.2, 0.5), (0.7, 1.0), (1.0, 0.7), (0.86, -0.3), (0.3, -0.92), (-0.4, -0.86)], [(None, WHITE, None), (so.oval(0.44, 0.60, (-0.18, -0.12)), GOLD, None), (so.oval(0.18, 0.28, (-0.20, -0.08)), INK, None)], INK, brow=(0.05, 0.5), rim=1.13, line=0.40, fine=0.0095, base=0.0020)
    k.export(out)


if __name__ == "__main__":
    cobalion(*args())
