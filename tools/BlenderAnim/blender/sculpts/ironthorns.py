# Iron Thorns sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ironthorns.py -- "<the export's Iron Thorns.glb>" <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a tyrant built like a
# tank. One bell of green plate goes from the collar down over a black iron belly, cut up before a lit window; two more pairs
# of windows glow in its breast. Haunches like boilers on small black feet, short arms with black undersides, a helmet of a head
# with its jaw hanging open; blades of green light stand out of its back, and a ringed tail ends in a star.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, spline, outward, loop, args, sibling

tk = sibling("tapukoko"); hy, lx, so, ball, Z, oval, line, Easel = tk.hy, tk.lx, tk.so, tk.ball, tk.Z, tk.oval, tk.line, tk.Easel
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
GREEN, GREENDK, GREENLT, IRON, IRONDK, IRONLT, GLOW, GLOWDK, WHITE, CAVE, CYAN, INK = "#93BC40", "#5F8428", "#B4DA5A", "#3E3A3B", "#292526", "#575253", "#16F2A2", "#0EA878", "#F2FFF8", "#2C3614", "#58D8E0", "#141212"
q = 0.00208


def shell(b, V, n, bone, L, hem, seg=56, rows=16, wall=6, top=None):
    """A bell of plate round a line of (X, Y, depth, radius): hem(a) is where along the line it ends, a round from the picture's
    front toward its right in degrees; it is closed on its inside, and its edge is rolled."""
    A = np.array(L, float); S = spline(A[:, :3], n=80); r = spline([(i, w, 0) for i, w in enumerate(A[:, 3])], n=80)[:, 1]; t = np.linspace(0, 1, 80); T = np.linspace(0, 2 * math.pi, seg, endpoint=False); H = np.array([hem((math.degrees(a) + 180) % 360 - 180) for a in T]); W, C = [], []
    R = [(k, 0.0) for k in np.linspace(0, 1, rows)] + [(1.0 + 0.008, wall * 0.5), (1.0, wall)] + [(k, wall) for k in np.linspace(0.9, 0.0, 6)]
    for k, inn in R:
        for a, h in zip(T, H):
            g = min(k * h, 1); p = V.at(*[np.interp(g, t, S[:, j]) for j in range(3)]); w = np.interp(g, t, r) - inn; o = V.N * math.cos(a) + V.E * math.sin(a); W.append(p + o * w * q); li = float(np.clip(0.5 + 0.6 * (o @ unit(-0.3, -0.8, 0.0)), 0, 1)); C.append(srgb(CAVE) if inn > wall * 0.6 else srgb(GREENDK) * (1 - li) * 0.7 + srgb(GREEN) * (1 - (1 - li) * 0.7))
    m = len(R); F = [[i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % m) * seg + (j + 1) % seg, ((i + 1) % m) * seg + j] for i in range(m) for j in range(seg)]; b.add(n, outward((np.array(W), F)), None, bone, tint=np.array(C), fuse=False, surface="metal")


def windows(V, n, bone, tree, L, d=140, out=None):
    """Lit glass let into plate: a dark rim, the glass, sparks in it."""
    for i, (P, S) in enumerate(L):
        c = np.mean(P, 0); G = [tuple(c + (np.array(p) - c) * 0.88) for p in P]; V.marks(f"{n}r{i}", bone, tree, [(P, GREENDK)], d=d, lift=0.8, fine=16, out=out); V.marks(f"{n}g{i}", bone, tree, [(G, GLOW)], d=d, lift=2.2, fine=16, out=out)
        for j, (x, y, w) in enumerate(S):
            V.marks(f"{n}s{i}{j}", bone, tree, [(oval(x, y, w, w), WHITE)], d=d, lift=3.6, fine=4, out=out)


def add_body(b, V):
    V.lump("belly", "body", 214, 338, 0, (102, 82, 92), IRON, 0, sub=5, fuse=True); V.lump("under", "body", 208, 398, 0, (88, 37, 80), GREEN, 0, sub=4, fuse=True); b.paint(lambda P: (lambda x, y: smoothstep(-1.4, 1.4, y - np.interp(x, [120, 134, 146, 176, 220, 262, 330], [398, 393, 386, 390, 404, 411, 400])))(*V.pic(P)), GREEN, on=["belly"]); b.paint(lambda P: 0.6 * smoothstep(404, 436, V.pic(P)[1]), GREENDK, on=["belly", "under"])
    up = lambda a: 0.90 - 0.16 * math.exp(-((a + 44) / 24) ** 2) + 0.05 * math.exp(-((a - 30) / 40) ** 2); shell(b, V, "bell", "body", [(180, 96, -4, 46), (184, 130, -4, 58), (194, 170, -2, 72), (206, 214, 0, 88), (213, 256, 0, 100), (216, 296, 0, 107), (216, 330, 0, 106)], up)
    b.add("rim", outward(loop([V.at(181, 98, -4) + (V.N * math.cos(a) + V.E * math.sin(a)) * 45 * q + Z * (9 * math.sin(a) - 9 * math.cos(a)) * q for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)], 5.5 * q, seg=10, per=2)), GREEN, "body", fuse=False, surface="metal")
    T = V.tree("bell"); windows(V, "eye", "body", T, (([(167, 188), (178, 172), (192, 156), (206, 145), (214, 149), (219, 166), (217, 184), (192, 187)], ((183, 177, 2.6), (191, 182, 1.6), (206, 158, 1.4))), ([(166, 229), (194, 236), (226, 245), (233, 256), (230, 276), (220, 283), (206, 276), (188, 258)], ((180, 242, 1.6), (222, 249, 2.8), (206, 262, 1.4)))))
    windows(V, "back", "body", T, (([(170, 188), (186, 164), (204, 148), (212, 156), (214, 186)], ()), ([(160, 232), (226, 246), (228, 272), (212, 278)], ())), 0, -V.N); V.marks("weld", "body", T, [(line((124, 206), (142, 182), (152, 200), (178, 212), w=1.6), GREENDK), (line((178, 212), (212, 213), (240, 196), (254, 160), w=1.6), GREENDK)], d=140, lift=0.8, fine=6)


def add_window(b, V, tree):
    P = [(117, 294), (130, 276), (146, 266), (164, 274), (187, 296), (166, 328), (144, 351), (126, 326)]; c = np.mean(P, 0); V.marks("deepr", "body", tree, [(sharp([tuple(c + (np.array(p) - c) * 1.08) for p in P]), INK)], d=150, lift=1.6, fine=10); V.marks("deep", "body", tree, [(sharp(P), GLOW)], d=150, lift=3.2, fine=10); V.marks("deepl", "body", tree, [(line((132, 278), (146, 274), (162, 279), w=1.4), GLOWDK), (line((122, 304), (146, 298), (174, 306), w=1.4), GLOWDK), (line((130, 330), (146, 326), (160, 330), w=1.4), GLOWDK)], d=150, lift=4.6, fine=6)
    for i, (x, y, w) in enumerate(((141, 283, 2.4), (150, 289, 1.6), (136, 322, 2.4), (162, 323, 1.8))):
        V.marks(f"deeps{i}", "body", tree, [(oval(x, y, w, w), WHITE)], d=150, lift=5.0, fine=4)
    V.marks("plates", "body", tree, [(line((144, 352), (146, 368), (148, 386), w=2.0), INK), (line((242, 312), (229, 340), (228, 372), (238, 396), (256, 410), w=2.4), INK)], d=150, lift=1.2, fine=7)


def add_limbs(b, V):
    V.lump("haunchR", "legR", 314, 384, 48, (52, 74, 48), GREEN, -4, sub=5, fuse=True); V.flesh("calfR", "legR", [(320, 420, 52, 40), (322, 448, 54, 27), (323, 466, 54, 23)], GREEN); V.lump("haunchL", "legL", 118, 372, 28, (42, 62, 42), GREEN, -8, sub=5, fuse=True); V.flesh("calfL", "legL", [(122, 410, 30, 32), (126, 440, 32, 24), (128, 460, 32, 21)], GREEN)
    b.paint(lambda P: 0.6 * smoothstep(376, 440, V.pic(P)[1]), GREENDK, on=["haunch", "calf"]); b.paint(lambda P: 0.65 * np.exp(-(((np.stack(V.pic(P), 1) - (306, 344)) / (24, 22)) ** 2).sum(1)) * (P @ V.N > 0), GREENLT, on=["haunchR"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (94, 342)) / (16, 22)) ** 2).sum(1)) * (P @ V.N > 0), GREENLT, on=["haunchL"])
    for t, bone, X, Y, d, S in (("R", "legR", 325, 488, 62, ((-20, 14), (4, 26), (27, 20))), ("L", "legL", 118, 486, 42, ((-34, 12), (-22, 24), (2, 30)))):
        V.lump("foot" + t, bone, X, Y, d, (30, 20, 30), IRON, 0, sub=4, fuse=True); V.flesh("ank" + t, bone, [(X - 1 if t == "R" else X + 8, Y - 24, d - 8, 21), (X, Y - 6, d - 4, 24)], IRON)
        for i, (x, e) in enumerate(S):
            V.leaf(f"claw{t}{i}", bone, [(X + x * 0.7, Y - 2, d + e * 0.4, 12), (X + x * 1.1, Y + 7, d + e, 12), (X + x * 1.55, Y + 24.5, d + e * 1.5, 1.0)], IRON if i % 2 else IRONDK, 0.85, seg=10)
    V.flesh("armR", "armR", [(284, 208, 44, 27), (306, 206, 60, 28), (332, 210, 72, 25), (352, 216, 76, 19)], GREEN, seg=22); V.flesh("armL", "armL", [(126, 222, 20, 22), (104, 220, 36, 21), (80, 222, 46, 18), (66, 224, 48, 14)], GREEN, seg=18); b.paint(lambda P: (lambda x, y: smoothstep(-1.4, 1.4, y - np.interp(x, [255, 262, 280, 296, 304, 320, 334, 340], [214, 216, 220, 216, 210, 206, 210, 232])) * smoothstep(344, 338, x) * smoothstep(252, 246, y))(*V.pic(P)), IRON, on=["armR"]); b.paint(lambda P: (lambda x, y: smoothstep(-1.4, 1.4, y - np.interp(x, [60, 66, 74, 90, 116], [236, 228, 225, 232, 234])))(*V.pic(P)), IRON, on=["armL"])
    for t, bone, L in (("R", "armR", (((340, 198, 84), (343, 180, 88)), ((356, 204, 86), (373, 199, 92)), ((356, 218, 88), (377, 228, 94)))), ("L", "armL", (((66, 214, 54), (54, 205, 56)), ((58, 224, 56), (48, 225, 60)), ((64, 232, 56), (55, 238, 60))))):
        for i, (r, e) in enumerate(L):
            V.roll(f"talon{t}{i}", bone, [(*r, 8 if t == "R" else 6), (*(np.array(r) * 0.5 + np.array(e) * 0.5), 5 if t == "R" else 3.6), (*e, 0.7)], IRON, seg=10, surface="metal")


def add_back(b, V):
    for i, (P, d) in enumerate((([(222, 88), (302, 48), (250, 126)], -46), ([(250, 130), (319, 99), (274, 170)], -58), ([(268, 168), (304, 162), (341, 148), (306, 186), (276, 190)], -60), ([(290, 186), (330, 176), (357, 170), (336, 194), (300, 204)], -52), ([(206, 82), (228, 52), (228, 88)], -34))):
        V.sail(f"thorn{i}", "body", sharp(P), GLOW, d, 6 if i < 2 else 5, fine=12, glow=GLOW); c = np.mean(P, 0)
        for j, k in enumerate((0.35, -0.3)):
            x, y = c + (np.array(P[1]) - c) * k; V.lump(f"spark{i}{j}", "body", x, y, d + (6 if i < 2 else 5), (2.2, 2.2, 1.2), WHITE, sub=1)
    L = [(286, 356, -52, 50), (330, 348, -66, 41), (372, 342, -78, 32), (408, 332, -86, 23), (428, 322, -90, 17)]; V.flesh("tail", "tail", L, GREEN, seg=24); C = [V.at(*p[:3]) for p in L]
    for j, (i, t) in enumerate(((1, 0.8), (2, 0.55), (3, 0.3))):
        p = C[i] * (1 - t) + C[min(i + 1, 4)] * t; r = L[i][3] * (1 - t) + L[min(i + 1, 4)][3] * t; a = unit(*(C[min(i + 1, 4)] - C[i])); x = unit(*np.cross(a, Z)); y = np.cross(a, x); b.add(f"hoop{j}", outward(loop([p + (x * math.cos(k) + y * math.sin(k)) * r * 0.99 * q for k in np.linspace(0, 2 * math.pi, 26, endpoint=False)], 2.8 * q, seg=8, per=2)), GLOW, "tail", fuse=False, surface="metal", glow=GLOW)
    for i, (e, c) in enumerate((((415, 268, -84), GREEN), ((466, 308, -96), GREEN), ((450, 344, -92), GREEN), ((438, 312, -58), GREEN), ((436, 318, -124), GREEN), ((455, 260, -94), IRON))):
        V.roll(f"star{i}", "tail", [(428, 320, -90, 15), (*(np.array((428, 320, -90)) * 0.5 + np.array(e) * 0.5), 9), (*e, 0.8)], c, seg=12, surface="metal")


def add_head(b, V):
    V.lump("skull", "head", 186, 78, 2, (36, 42, 38), GREEN, 0, sub=4, fuse=True); V.flesh("snout", "head", [(182, 56, 8, 32), (160, 58, 24, 25), (142, 66, 36, 18), (132, 76, 42, 12)], GREEN, seg=22); V.flesh("cheek", "head", [(186, 60, 30, 16), (190, 84, 30, 14), (194, 112, 24, 14)], GREEN)
    b.paint(lambda P: 0.55 * np.exp(-(((np.stack(V.pic(P), 1) - (158, 44)) / (24, 14)) ** 2).sum(1)), GREENLT, on=["snout", "skull"]); b.paint(lambda P: 0.55 * smoothstep(92, 124, V.pic(P)[1]), GREENDK, on=["skull"])
    V.lump("maw", "head", 162, 96, 26, (26, 17, 26), CAVE, 0, sub=3); V.lump("gum", "jaw", 160, 120, 26, (33, 20, 30), IRON, 0, sub=4); V.lump("tongue", "jaw", 158, 104, 28, (27, 6, 25), "#6E8A2C", 0, sub=3)
    F = lambda n, bone, L, c, f=0.85: V.leaf(n, bone, L, c, f, seg=8, surface="metal")
    for i, (x, y, d, X_, Y_, w) in enumerate(((134, 108, 48, 131, 96, 7), (146, 110, 54, 145, 97, 6), (164, 110, 54, 164, 100, 7), (182, 106, 44, 186, 94, 7))):
        F(f"tusk{i}", "jaw", [(x, y + 6, d - 3, w), (x, y, d - 1, w * 0.8), (X_, Y_, d + 1, 0.7)], IRON)
    F("fang", "head", [(178, 72, 44, 7), (179, 80, 46, 5), (179, 88, 46, 0.7)], GREEN); F("beak", "head", [(134, 80, 50, 8), (133, 90, 52, 6), (134, 99, 50, 0.8)], GREEN)
    H = lambda n, L, c=GREEN: V.leaf(n, "head", L, c, 0.8, seg=14, surface="metal"); H("crest", [(150, 44, 14, 15), (172, 26, 4, 16), (188, 14, -4, 10), (202, 0, -10, 0.8)]); H("browR", [(146, 58, 44, 9), (170, 48, 42, 14), (198, 32, 34, 12), (236, 14, 22, 0.8)], GREENLT); H("browL", [(136, 56, 20, 8), (150, 42, -8, 11), (160, 28, -34, 9), (176, 12, -56, 0.8)]); H("nib", [(138, 60, 44, 7), (134, 44, 42, 7), (134, 23, 36, 0.8)])


def ironthorns(src, out):
    k = Kit(src, coat="metal"); b = lx.Beast(k); V = Easel(b, q, 226, 506); add_head(b, V); face = b.skin(0.0084, 3); add_body(b, V); belly = b.skin(0.0106, 3); add_window(b, V, belly); add_limbs(b, V); tree = b.skin(0.0106, 3); add_back(b, V)
    windows(V, "knee", "legR", tree, ((sharp([(330, 381), (340, 366), (351, 351), (353, 366), (352, 380)]), ()), (sharp([(345, 400), (357, 396), (357, 412), (352, 412)]), ()))); V.marks("nostril", "head", face, [(oval(130, 76, 1.8, 2.6), GREENDK), (oval(139, 76, 1.8, 2.6), GREENDK)], d=120, lift=1.0, fine=3)
    b.build(voxel=0.0106, smooth=3, band=0.0035, wband=0.04)
    hy.gaze(b, face, eyes_at(V, face, ((172, 63, 0.4), (138, 63, -0.75))), (14 * q, 8 * q), [(-1.0, -0.75), (-0.3, 0.0), (0.4, 0.55), (1.0, 1.0), (1.02, 0.0), (0.95, -0.75), (0.0, -0.85)], [(None, INK, None), (so.oval(0.34, 0.66, (0.1, -0.08)), CYAN, CYAN), (so.oval(0.15, 0.34, (0.1, -0.08)), INK, None)], INK, brow=(0.05, 0.6), rim=1.12, line=0.5, fine=0.0095, base=0.0036, shut=CYAN)
    k.export(out)


if __name__ == "__main__":
    ironthorns(*args())
