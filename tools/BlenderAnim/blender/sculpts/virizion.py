# Virizion sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/virizion.py -- <the export's Virizion.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it stands as its bones do, on the plane the game's front camera
# sees (skeledirge.py's Low): the lady of the three swordsmen. A long neck held up straight; horns that leave the brow as broad as a hat's
# brim and sweep back into curls, under a grey cap; a narrow smiling face; two rose-tipped leaves at the throat, plumes
# folded over the shoulders and leaves for a tail; slim legs in green stockings, bound with a pink ribbon each.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
GREEN, GREENDK, GREENLT, CREAM, CREAMDK, GREY, GREYDK, ROSE, ROSEDK, WHITE, INK = "#78BE38", "#4A8420", "#A4E05E", "#DDD0A0", "#AC9C6A", "#8C9096", "#62666E", "#E85C7C", "#B83E5C", "#F8F8F6", "#141410"
q = 0.00214


def virizion(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 262, 494, flip=True, slope=0.38)
    V.lump("skull", "head", 350, 132, 0, (42, 34, 34), GREEN, 10, sub=5, fuse=True); V.flesh("snout", "head", [(368, 144, 4, 25), (386, 149, 7, 16), (397, 149, 8, 9)], GREEN, seg=22); face = b.skin(0.0094, 4)
    V.flesh("neckh", "head", [(334, 152, 0, 28), (328, 178, 0, 21), (326, 206, 0, 21)], GREEN, seg=24); V.flesh("neck", "body", [(326, 200, 0, 21), (324, 230, 0, 27), (322, 262, 0, 40)], GREEN, seg=26); V.lump("chest", "body", 322, 294, 0, (43, 58, 42), GREEN, 0, sub=5, fuse=True); V.flesh("trunk", "body", [(310, 292, 0, 48), (262, 294, 0, 42), (212, 296, 0, 43), (188, 298, 0, 40)], GREEN, seg=30)
    LEGS = {"legR": [(300, 330, 24, 32), (299, 372, 28, 21), (302, 408, 30, 17), (308, 444, 32, 16.5), (318, 474, 34, 16), (324, 490, 36, 14)], "legL": [(332, 336, -20, 28), (324, 376, -26, 18), (320, 410, -28, 15), (322, 446, -28, 14.5), (328, 470, -28, 14.5), (332, 480, -28, 13)], "hindR": [(184, 322, 20, 40), (180, 362, 26, 28), (172, 402, 30, 19), (166, 440, 31, 15.5), (168, 474, 32, 15.5), (172, 490, 33, 14)], "hindL": [(222, 330, -22, 34), (230, 366, -28, 22), (234, 400, -30, 17), (236, 440, -30, 14), (242, 468, -30, 14.5), (246, 480, -30, 13)]}
    for n, L in LEGS.items():
        V.flesh(n, n, L, GREEN, seg=20)
    H = lambda n, L: V.flesh(n, "head", L, GREEN, seg=22)
    H("hornR", [(394, 144, 14, 6), (366, 124, 26, 15), (326, 110, 36, 17), (286, 99, 44, 16), (250, 88, 50, 14), (226, 78, 54, 14), (218, 74, 56, 11)]); H("hornL", [(388, 134, -8, 8), (380, 122, -28, 14), (388, 116, -50, 13), (402, 108, -72, 12), (416, 102, -88, 11), (420, 100, -92, 9)]); H("web", [(330, 146, 8, 26), (302, 126, 16, 22), (274, 108, 28, 13)]); H("webl", [(340, 140, -10, 26), (352, 126, -32, 18), (372, 118, -48, 10)])
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["skull", "snout", "neck", "chest", "trunk", "leg", "hind", "horn", "web"]; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); poly = lambda O_, e=2.4: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e))
    b.paint(lambda P: 0.5 * smoothstep(0, -46, D(P)), GREENDK, on=["skull", "neck", "chest", "trunk", "leg", "hind"]); b.paint(lambda P: 0.5 * smoothstep(300, 350, Y(P)), GREENDK, on=["chest"]); b.paint(sun((326, 256), (22, 26), 0.8), GREENLT, on=["chest", "neck"]); b.paint(sun((300, 104), (60, 6), 0.7), GREENLT, on=["hornR"]); b.paint(sun((304, 440), (9, 40), 0.5), GREENLT, on=["legR"]); b.paint(lambda P: 0.6 * smoothstep(118, 134, Y(P)), GREENDK, on=["web"])
    b.paint(poly([(130, 286), (232, 289), (268, 306), (292, 346), (262, 362), (258, 440), (130, 440)]), CREAM, on=["trunk", "hind"]); b.paint(lambda P: 0.5 * poly([(130, 330), (292, 330), (262, 362), (258, 440), (130, 440)], 14)(P), CREAMDK, on=["trunk", "hind"]); b.paint(poly([(332, 258), (313, 293), (313, 352), (332, 346), (356, 320), (376, 300), (376, 282), (352, 311), (345, 285)]), CREAM, on=["chest"]); b.paint(poly([(344, 124), (334, 130), (334, 148), (342, 160), (355, 168), (378, 170), (412, 160), (412, 146), (380, 135), (360, 126)], 2.0), CREAM, on=["skull", "snout", "neckh"])
    for n, A_, B_ in (("hindR", [130, 146, 165, 184, 200], [372, 392, 407, 415, 418]), ("hindL", [196, 214, 232, 252, 270], [372, 387, 400, 409, 412]), ("legR", [262, 278, 300, 320, 340], [380, 395, 407, 411, 412]), ("legL", [280, 300, 322, 340, 356], [380, 394, 404, 409, 410])):
        f = lambda P, A_=A_, B_=B_: Y(P) - np.interp(X(P), A_, B_); b.paint(lambda P, f=f: smoothstep(-1.6, 1.6, f(P)), GREEN, on=[n]); b.paint(lambda P, f=f: smoothstep(-1.6, 1.6, f(P)) * smoothstep(11.6, 8.4, f(P)), ROSE, on=[n])
        x, y = (A_[1] - 8, B_[1] - 14); d = LEGS[n][3][2]; V.leaf("ribbon" + n, n, [(A_[2], B_[2] + 5, d + 12, 7), (A_[1], B_[1] + 2, d + 6, 7), (x, y, d, 0.9)], ROSE, 0.5, seg=10)
    for n, O_ in (("legR", [(322, 440), (315, 456), (315, 478), (322, 512), (352, 512), (346, 480), (332, 455)]), ("legL", [(338, 436), (332, 452), (332, 476), (336, 500), (366, 500), (356, 460)]), ("hindR", [(180, 448), (169, 475), (167, 512), (198, 512), (192, 470)]), ("hindL", [(252, 440), (243, 468), (242, 500), (270, 500), (264, 460)])):
        b.paint(poly(O_, 2.0), GREY, on=[n])
    V.lump("cap", "head", 351, 116, -2, (47, 30, 27), GREY, 17, sub=4, surface="shell")
    for n, x, y, d, r in (("curlR", 220, 75, 57, (19, 12, 15)), ("curlL", 412, 100, -90, (18, 9, 15))):
        V.lump(n, "head", x, y, d, r, GREENLT, 14 if n == "curlR" else 0, sub=4, surface="skin")
    F = lambda n, bone, L, c, f=0.6: V.leaf(n, bone, L, c, f, seg=14, surface="leaf")
    for s, t in ((1, "R"), (-1, "L")):
        F("throat" + t, "head", [(322, 200, 14 * s, 4), (300, 182, 30 * s, 13), (272, 165, 42 * s, 14), (250, 151, 50 * s, 7), (238, 144, 54 * s, 0.9)], ROSE); F("throatg" + t, "head", [(324, 202, 13 * s, 6), (307, 188, 26 * s, 13.6), (293, 177, 34 * s, 11), (284, 170, 39 * s, 1)], GREEN, 0.68)
        for i, L in enumerate(([(298, 300, 38, 13), (268, 288, 50, 15), (236, 272, 56, 10.5), (215, 261, 58, 0.9)], [(298, 322, 38, 13), (264, 310, 50, 15), (230, 291, 56, 10.5), (208, 279, 58, 0.9)], [(296, 344, 36, 13), (268, 334, 46, 14), (242, 321, 52, 9), (225, 311, 54, 0.9)])):
            F(f"plume{t}{i}", "body", [(x, y, d * s, r) for x, y, d, r in L], GREENLT if s > 0 and i % 2 else GREEN)
        for i, L in enumerate(([(214, 272, 8, 22), (176, 240, 16, 14), (143, 211, 22, 1.5)], [(238, 266, 8, 20), (208, 236, 14, 11), (184, 209, 18, 1.5)], [(256, 268, 6, 15), (242, 246, 10, 8), (232, 222, 12, 1.5)])):
            V.flesh(f"sprig{t}{i}", "body" if i else "tail", [(x, y, d * s, r) for x, y, d, r in L], GREEN, seg=16)
    V.flesh("tail", "tail", [(214, 278, 0, 26), (166, 278, 0, 16), (124, 289, 0, 9), (84, 310, 0, 1.6)], GREEN, seg=18)
    V.marks("smile", "head", face, [(line((366, 157), (374, 161), (383, 162), (391, 160), w=1.4), "#5A4A28")], d=150, lift=0.9, fine=5)
    b.build(voxel=0.0100, smooth=4, band=0.005, wband=0.045)
    hy.gaze(b, face, eyes_at(V, face, ((360, 136, 0.10),)) + [across(V, face, 362, 136, tip=0.8, turn=0.5)], (16 * q, 10.5 * q), [(1.0, 0.9), (0.2, 0.62), (-0.5, 0.12), (-1.0, -0.8), (-0.4, -0.95), (0.3, -0.86), (0.92, -0.1)], [(None, WHITE, None), (so.oval(0.34, 0.95, (0.0, -0.1)), ROSE, None), (so.oval(0.14, 0.44, (0.0, -0.1)), INK, None)], INK, brow=(0.05, 0.5), rim=1.16, line=0.42, fine=0.0095, base=0.0020)
    k.export(out)


if __name__ == "__main__":
    virizion(*args())
