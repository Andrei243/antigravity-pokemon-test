# Mew sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mew.py -- <the export's Mew.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): something newly born
# that has never touched the ground. The head is tipped to one side, wide at the ears and small at the chin; tall eyes set
# apart, white with a blue that looks up; a pear of a body with hands too small to hold with and long rabbit's feet hanging,
# and round all of it, in one line no thicker than a finger, the tail, out behind, across and up again to its long bud.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, spline, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, so, Z, oval, line, Easel = tk.hy, tk.lx, tk.so, tk.Z, tk.oval, tk.line, tk.Easel
eyes_at = sibling("scorbunny").eyes_at
PINK, PINKDK, PINKLT, ROSE, BLUE, BLUEDK, WHITE, INK = "#F3C6D2", "#CE93A6", "#FBE2E9", "#B87A8E", "#2A9BE0", "#125C9C", "#FCFCFD", "#4A3440"
q = 0.00192


def add_body(b, V):
    V.flesh("trunk", "body", [(240, 212, 0, 19), (246, 232, 0, 24), (258, 260, 0, 36), (270, 290, 0, 47), (276, 306, 0, 47)], PINK, seg=28); V.lump("belly", "body", 264, 306, 12, (41, 38, 38), PINK, 0, sub=4, fuse=True); V.lump("hip", "body", 312, 306, 4, (34, 35, 38), PINK, -10, sub=4, fuse=True)
    V.flesh("legL", "legL", [(254, 332, 8, 18), (254, 358, 12, 16.5), (261, 382, 18, 17.5), (267, 396, 22, 14)], PINK); V.flesh("legR", "legR", [(334, 318, 6, 19), (350, 346, 10, 17.5), (363, 382, 16, 19), (373, 416, 22, 21), (377, 430, 24, 17)], PINK)
    V.flesh("armL", "armL", [(232, 232, 12, 11), (212, 238, 18, 10), (197, 250, 24, 8), (189, 260, 28, 6)], PINK, seg=16); V.flesh("armR", "armR", [(256, 216, 14, 12), (280, 221, 20, 11), (300, 225, 26, 8.5), (311, 227, 29, 6)], PINK, seg=16)
    for t, bone, r, S in (("L", "armL", (190, 258, 28), ((180, 262, 30), (183, 269, 32), (190, 270, 32))), ("R", "armR", (310, 227, 29), ((321, 224, 30), (320, 230, 33), (312, 236, 33)))):
        for i, e in enumerate(S):
            V.roll(f"finger{t}{i}", bone, [(*r, 3.6), (*((np.array(r) + e) / 2), 3.2), (*e, 2.2)], PINK, seg=10, surface="skin")
    b.paint(lambda P: 0.55 * smoothstep(2 * q, -40 * q, P @ V.N), PINKDK, on=["trunk", "belly", "hip"]); b.paint(lambda P: 0.45 * smoothstep(318, 340, V.pic(P)[1]) * smoothstep(384, 344, V.pic(P)[1]), PINKDK, on=["belly", "hip", "legL"]); b.paint(lambda P: 0.5 * smoothstep(236, 218, V.pic(P)[1]), PINKDK, on=["trunk"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (258, 282)) / (22, 28)) ** 2).sum(1)) * (P @ V.N > 0), PINKLT, on=["trunk", "belly"])


def add_tail(b, V):
    L = [(322, 304, -20, 8), (352, 288, -38, 6.4), (396, 262, -62, 6), (430, 230, -78, 6), (447, 205, -84, 6), (436, 188, -86, 6), (396, 181, -84, 6), (340, 189, -76, 6), (282, 204, -66, 6), (224, 224, -58, 6), (164, 244, -46, 6), (106, 254, -32, 6), (78, 244, -22, 6), (67, 222, -14, 6), (74, 194, -10, 6), (94, 166, -10, 6.4), (108, 151, -12, 8), (122, 138, -14, 12), (136, 126, -16, 16.5), (150, 114, -18, 20), (164, 103, -20, 22), (178, 93, -21, 22), (192, 84, -22, 19), (204, 76, -22.5, 13.5), (214, 69, -23, 7), (223, 63, -24, 1)]
    W, F = tube([V.at(*p[:3]) for p in L], np.array([p[3] for p in L]) * q, seg=20, per=6); W = np.array(W, float); n = W[:, 2]; C = spline(np.array([V.at(*p[:3]) for p in L]), n=300); i = ((W[:, None] - C[None]) ** 2).sum(2).argmin(1); k = np.clip((C[i][:, 2] - n) / (12 * q) + 0.25, 0, 1)[:, None] * 0.6; e = smoothstep(0.62, 0.95, i / len(C))[:, None] * 0.6 * (1 - k); b.add("tail", outward((W, F)), None, "tail", tint=(srgb(PINK) * (1 - k) + srgb(PINKDK) * k) * (1 - e) + srgb(PINKLT) * e, fuse=False, surface="skin")


def add_head(b, V):
    V.lump("skull", "head", 226, 156, 4, (66, 47, 56), PINK, -13, sub=5, fuse=True); V.lump("cheeks", "head", 224, 180, 12, (54, 38, 48), PINK, -13, sub=4, fuse=True); V.lump("muzzle", "head", 214, 203, 34, (27, 21, 27), PINK, -10, sub=4, fuse=True)
    V.flesh("earR", "head", [(254, 130, -2, 25), (263, 114, -4, 16), (270, 101, -6, 5)], PINK); V.flesh("earL", "head", [(178, 150, -4, 23), (163, 141, -6, 15), (152, 135, -8, 5)], PINK)
    b.paint(lambda P: 0.55 * smoothstep(6 * q, -46 * q, P @ V.N), PINKDK, on=["skull", "cheeks", "ear"]); b.paint(lambda P: 0.7 * np.exp(-(((np.stack(V.pic(P), 1) - (212, 148)) / (34, 26)) ** 2).sum(1)) * (P @ V.N > 0), PINKLT, on=["skull", "cheeks"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (212, 200)) / (16, 12)) ** 2).sum(1)) * (P @ V.N > 0), PINKLT, on=["muzzle", "cheeks"]); b.paint(lambda P: 0.5 * smoothstep(210, 228, V.pic(P)[1]), PINKDK, on=["muzzle", "cheeks"])


def mew(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Easel(b, q, 246, 494); add_head(b, V); face = b.skin(0.0080, 4); add_body(b, V); tree = b.skin(0.0080, 4)
    M = lambda n, L, l=0.8, f=4.0, t=face, bone="head": V.marks(n, bone, t, L, d=110, lift=l, fine=f)
    M("tick", [(line((234, 157), (232, 164), (233, 173), w=1.5), ROSE), (line((187, 172), (192, 178), (195, 186), w=1.5), ROSE)]); M("smile", [(line((201, 214), (209, 218), (218, 217), (226, 212), w=1.2), ROSE)])
    M("toeL", [(line((258, 391), (260, 399), (263, 406), w=1.4), ROSE), (line((268, 388), (271, 396), (273, 404), w=1.4), ROSE)], t=tree, bone="legL"); M("toeR", [(line((366, 418), (368, 430), (371, 441), w=1.6), ROSE), (line((377, 417), (380, 430), (382, 440), w=1.6), ROSE)], t=tree, bone="legR")
    add_tail(b, V); b.build(voxel=0.0080, smooth=5, band=0.005, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((257, 170, 0.36), (184, 189, -0.44))), (13.5 * q, 20 * q), [(-0.86, -0.55), (-0.82, 0.15), (-0.45, 0.8), (0.1, 1.0), (0.62, 0.72), (0.95, 0.0), (0.9, -0.62), (0.3, -0.86), (-0.4, -0.95)], [(None, WHITE, None), (so.oval(0.60, 0.86, (0.02, -0.04)), BLUEDK, None), (so.oval(0.51, 0.77, (0.02, -0.05)), BLUE, None), (so.oval(0.22, 0.24, (-0.06, 0.42)), "#FFFFFF", None)], INK, brow=(0.25, 0.4), rim=1.07, line=0.16, fine=0.0095, base=0.0018)
    k.export(out)


if __name__ == "__main__":
    mew(*args())
