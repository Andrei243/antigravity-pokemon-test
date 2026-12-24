# Ninetales sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ninetales.py -- <the export's Ninetales.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it stands as its bones do, on the plane the game's front camera sees (tapukoko.py's Easel): a fox that has sat down
# to be looked at. It sits upright on narrow forelegs, a deep breast with a ragged bib, and looks back over its own tails: a long
# fine muzzle, a red slit of an eye, a crest blown back in five locks. The tails are nine, each by itself: they leave one place
# as thin as a wrist and swell and roll over like waves, five standing, two rolled on the ground and two laid round in front,
# and every one of them ends in a flame.
#
# WRITTEN TO BE GROWN FROM: brush (one such tail from its line, with its shades and its burning tip) serves its kin.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, spline, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, so, Z, oval, line, Easel = tk.hy, tk.lx, tk.so, tk.Z, tk.oval, tk.line, tk.Easel
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
across = sibling("tinglu").across
CREAM, CREAMDK, CREAMLT, FLAME, FLAMELT, RED, INK, INNER = "#EFE08A", "#C3AC55", "#FBF3B4", "#E8641A", "#F59A3C", "#D8142C", "#1D1512", "#B99C62"
q = 0.00190


def brush(b, V, n, bone, L, tip=0.84, seg=24, per=11, f=1.0):
    """A tail along (X, Y, depth, half width in pixels): dark where it begins, light along its back; from the share tip of its
    length on it burns, in tongues."""
    A = np.array(L, float); W, F = tube([V.at(*p[:3]) for p in L], A[:, 3] * V.q, seg=seg, per=per); W = np.array(W, float); C = spline(np.array([V.at(*p[:3]) for p in L]), n=260); D = ((W[:, None] - C[None]) ** 2).sum(2); i = D.argmin(1); s = i / (len(C) - 1); o = W - C[i]; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9
    k = np.clip(0.62 * (1 - smoothstep(0.0, 0.42, s)) + 0.34 * np.clip(-(o @ Z) * 0.8 - (o @ V.N) * 0.12, 0, 1), 0, 0.8)[:, None]; l = (np.clip(o @ unit(*(Z * 0.8 + V.N * 0.5)), 0, 1) ** 2 * smoothstep(0.2, 0.55, s) * 0.6)[:, None]; C_ = srgb(CREAM) * (1 - k) + srgb(CREAMDK) * k; C_ = C_ * (1 - l) + srgb(CREAMLT) * l
    a = np.arctan2(o @ V.N, o @ Z); g = smoothstep(tip - 0.018, tip + 0.018, s + 0.05 * np.sin(a * 4 + 0.7))[:, None]; h = smoothstep(tip + 0.12, tip, s)[:, None]; T = srgb(FLAME) * (1 - 0.5 * h) + srgb(FLAMELT) * 0.5 * h
    b.add(n, outward((W, F)), None, bone, tint=C_ * (1 - g) + T * g, fuse=False, surface="fur")


def add_tails(b, V):
    T = lambda i, L, bone="tail", tip=0.84: brush(b, V, f"tail{i}", bone, L, tip)
    T(0, [(232, 380, -34, 7), (258, 328, -44, 15), (290, 262, -56, 24), (306, 205, -64, 28), (298, 168, -68, 25), (278, 160, -84, 16), (268, 180, -96, 8), (270, 200, -100, 0.8)])
    T(1, [(231, 380, -30, 7), (246, 326, -38, 16), (266, 256, -48, 29), (274, 192, -54, 36), (258, 148, -58, 34), (230, 142, -76, 21), (222, 166, -90, 10), (228, 190, -96, 0.8)])
    T(2, [(230, 380, -24, 7), (228, 326, -28, 17), (236, 250, -34, 32), (242, 178, -38, 43), (216, 131, -42, 43), (180, 134, -58, 29), (168, 164, -74, 14), (178, 192, -82, 0.8)])
    T(3, [(228, 380, -17, 7), (208, 330, -18, 18), (196, 262, -20, 34), (186, 196, -23, 46), (150, 162, -28, 45), (108, 170, -44, 28), (92, 204, -62, 15), (102, 236, -72, 0.8)])
    T(4, [(227, 381, -9, 7), (190, 345, -8, 18), (154, 292, -7, 34), (128, 240, -7, 47), (92, 216, -12, 44), (60, 246, -26, 28), (60, 288, -42, 14), (82, 316, -52, 0.8)])
    T(5, [(226, 384, 0, 7), (178, 364, 3, 17), (126, 346, 5, 26), (80, 350, 6, 33), (66, 382, 8, 29), (92, 408, 2, 18), (124, 412, -8, 10), (146, 402, -14, 0.8)]); T(6, [(226, 386, 10, 7), (180, 382, 20, 19), (138, 384, 28, 31), (112, 412, 34, 34), (130, 444, 30, 24), (164, 448, 18, 11), (188, 440, 10, 0.8)])
    T(7, [(224, 390, 22, 7), (188, 394, 40, 20), (160, 420, 56, 37), (196, 441, 66, 39), (246, 444, 72, 35), (294, 456, 76, 25), (326, 470, 78, 14), (354, 486, 80, 0.8)], "body", 0.86); T(8, [(214, 398, 34, 6), (250, 404, 52, 17), (300, 401, 64, 20.5), (350, 391, 67, 19), (388, 392, 64, 17), (416, 408, 60, 11), (438, 439, 58, 0.8)], "body", 0.86)


def add_body(b, V):
    V.flesh("breast", "body", [(354, 196, 0, 29), (352, 228, 2, 37), (346, 268, 4, 48), (338, 308, 2, 52), (324, 344, 0, 48)], CREAM, seg=28); V.flesh("back", "body", [(330, 270, -8, 40), (306, 318, -14, 46), (278, 358, -16, 46), (256, 388, -14, 38)], CREAM, seg=26); V.flesh("belly", "body", [(330, 340, 0, 42), (300, 380, 2, 38), (276, 408, 0, 30)], CREAM)
    V.lump("haunchR", "hindR", 262, 392, 26, (38, 40, 30), CREAM, 6, sub=4, fuse=True); V.lump("haunchL", "hindL", 284, 396, -36, (36, 38, 26), CREAM, 0, sub=4, fuse=True); V.flesh("shankR", "hindR", [(258, 420, 38, 20), (282, 446, 46, 13), (304, 456, 52, 12)], CREAM); V.flesh("shankL", "hindL", [(286, 424, -36, 18), (310, 446, -34, 12), (330, 452, -32, 11)], CREAM)
    V.flesh("legA", "legR", [(320, 336, 22, 27), (314, 376, 28, 17), (309, 416, 30, 12.5), (308, 446, 32, 12)], CREAM); V.lump("pawA", "legR", 314, 460, 42, (15, 10.5, 18), CREAM, 0, sub=3, fuse=True); V.flesh("legB", "legL", [(352, 326, 10, 28), (351, 372, 14, 17), (347, 414, 14, 12.5), (346, 444, 16, 12)], CREAM); V.lump("pawB", "legL", 354, 457, 26, (16, 10.5, 18), CREAM, 0, sub=3, fuse=True)
    X = lambda P: V.pic(P)[0]; Y = lambda P: V.pic(P)[1]; b.paint(lambda P: 0.32 * smoothstep(2 * q, -40 * q, P @ V.N), CREAMDK, on=["breast", "back", "belly", "haunch"]); b.paint(lambda P: 0.6 * smoothstep(352, 402, Y(P)), CREAMDK, on=["belly", "leg"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (346, 250)) / (20, 44)) ** 2).sum(1)) * (P @ V.N > 0), CREAMLT, on=["breast"]); b.paint(lambda P: 0.5 * np.exp(-(((np.stack(V.pic(P), 1) - (258, 372)) / (20, 16)) ** 2).sum(1)) * (P @ V.N > 0), CREAMLT, on=["haunchR"])
    for i, (x, y, d, X_, Y_, w) in enumerate(((306, 292, 34, 300, 330, 12), (318, 302, 44, 314, 344, 13), (332, 308, 50, 331, 356, 14), (347, 308, 50, 348, 364, 14), (362, 302, 46, 364, 350, 13), (376, 290, 38, 382, 332, 12), (388, 272, 24, 398, 306, 11), (392, 280, 4, 402, 316, 11), (326, 276, 46, 322, 316, 11), (356, 278, 50, 358, 322, 12))):
        V.leaf(f"bib{i}", "body", [(x, y - 14, d - 11, w * 0.8), (x, y + 6, d - 4, w), ((x + X_) / 2, (y + Y_) / 2 + 6, d - 5, w * 0.75), (X_, Y_, d - 6, 0.8)], CREAM, 0.5, seg=12)


def add_head(b, V):
    V.flesh("throat", "head", [(354, 206, 0, 30), (351, 184, 0, 31)], CREAM); V.lump("skull", "head", 344, 166, 0, (34, 29, 28), CREAM, 8, sub=4, fuse=True); V.flesh("muzzle", "head", [(336, 172, 0, 26), (314, 177, 0, 19), (292, 182, 0, 12.5), (277, 183, 0, 9)], CREAM, seg=22); V.flesh("chin", "head", [(330, 188, 0, 15), (304, 193, 0, 9), (288, 194, 0, 6.5)], CREAM); V.lump("nose", "head", 272, 179, 0, (5, 4.6, 6.5), INK, sub=3)
    b.paint(lambda P: 0.55 * smoothstep(188, 208, V.pic(P)[1]), CREAMDK, on=["chin", "skull", "throat"]); b.paint(lambda P: 0.3 * smoothstep(-2 * q, -28 * q, P @ V.N), CREAMDK, on=["skull", "throat"])
    for s, bone, L, I in (("R", "head", [(348, 156, 14, 15), (344, 138, 14, 13), (340, 122, 13, 8), (336, 105, 12, 0.8)], [(343, 150, 24, 8), (340, 134, 22, 6.5), (337, 112, 16, 0.7)]), ("L", "head", [(322, 152, -16, 13), (314, 142, -19, 11), (305, 135, -21, 7), (293, 127, -23, 0.8)], [(318, 152, -10, 6), (310, 143, -12, 5), (298, 131, -18, 0.6)])):
        V.leaf("ear" + s, bone, L, CREAM, 0.55, seg=14); V.leaf("inner" + s, bone, I, INNER, 0.35, seg=10)
    for i, (L, c) in enumerate((([(326, 134, 0, 13), (344, 108, -2, 23), (370, 92, -3, 15), (395, 75, -4, 0.8)], CREAM), ([(334, 132, -8, 18), (364, 108, -10, 24), (406, 101, -12, 15), (436, 90, -14, 0.8)], "#E6D47C"), ([(342, 134, -4, 20), (388, 118, -4, 24), (428, 128, -5, 20), (452, 146, -6, 11), (463, 170, -6, 0.8)], CREAM), ([(346, 142, 8, 16), (386, 138, 10, 19), (416, 154, 10, 12), (435, 177, 9, 0.8)], CREAMLT), ([(352, 152, 0, 17), (388, 158, 0, 20), (411, 180, 0, 16), (416, 204, 0, 9), (407, 227, 0, 0.8)], "#E9D981"))):
        V.leaf(f"lock{i}", "head", L, c, 0.62, seg=16)


def ninetales(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Easel(b, q, 262, 470, flip=True); add_head(b, V); face = b.skin(0.0072, 3); add_body(b, V)
    M = lambda n, L, l=0.9, f=4.0: V.marks(n, "head", face, L, d=90, lift=l, fine=f); M("mouth", [(line((281, 192), (292, 190), (304, 188), (317, 183), w=1.5), "#8A7434")])
    b.build(voxel=0.0084, smooth=4, band=0.005, wband=0.045); add_tails(b, V); b.build(name="tails", surface="Ninetales")
    hy.gaze(b, face, eyes_at(V, face, ((320, 163, -0.30),)) + [across(V, face, 326, 164, tip=0.8, turn=-0.4)], (7.6 * q, 4.4 * q), [(1.0, -0.8), (0.5, 0.1), (-0.2, 0.75), (-1.0, 1.0), (-0.7, 0.1), (0.0, -0.75), (0.6, -1.0)][::-1], [(None, RED, None), (so.oval(0.16, 0.5, (0.0, 0.0)), "#7A0818", None), (so.oval(0.14, 0.2, (-0.36, 0.42)), "#FFFFFF", None)], INK, brow=(1.15, -0.55), rim=1.16, line=0.4, fine=0.0044, base=0.0024)
    k.export(out)


if __name__ == "__main__":
    ninetales(*args())
