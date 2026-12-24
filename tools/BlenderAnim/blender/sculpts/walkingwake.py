# Walking Wake sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/walkingwake.py -- "<the export's Walking Wake.glb>" <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a dragon that runs on
# two legs as water runs. All of it leans forward behind a crystal crest, a loop of horn with two more swept back from it; a
# small white muzzle under them, and then the mane, a violet thundercloud as big as the body that streams away in locks with
# tongues of flame on its ridge. Little hands held under, long blue legs in full stride, and a tail that parts in two white whips.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, outward, args, sibling

sk = sibling("skeledirge"); tk = sk.tk; Low = sk.Low; hy, lx, so, Z = tk.hy, tk.lx, tk.so, tk.Z
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
across = sibling("tinglu").across
SEA, SEADK, SEALT, WHITE, SHADE, VIOLET, VIOLETDK, VIOLETLT, HORN, HORNDK, HORNLT, ROSE, FLAME, RED, YELLOW, INK = "#3CA9B4", "#23747F", "#63CBD2", "#F2F5F8", "#B4C2CE", "#9A55A6", "#6A3379", "#BC76C6", "#2E93A8", "#1A5F78", "#8CF2EA", "#EE5A6E", "#F6A03C", "#D8361E", "#F8E860", "#141018"
q = 0.00205


def crystal(b, V, n, L, seg=14):
    """A horn that is dark at the root and pale at the end: L is (X, Y, depth, half width, how pale)."""
    W, F = tube([V.at(*p[:3]) for p in L], np.array([p[3] for p in L]) * V.q, seg=seg, per=6); W = np.array(W, float); P = np.array([V.at(*p[:3]) for p in L]); g = np.array([p[4] for p in L], float); D = ((W[:, None] - P[None]) ** 2).sum(2); w = 1 / (D + 1e-7) ** 2; t = ((w * g).sum(1) / w.sum(1))[:, None]
    C = np.where(t < 0.5, srgb(HORNDK) + (srgb(HORN) - srgb(HORNDK)) * t * 2, srgb(HORN) + (srgb(HORNLT) - srgb(HORN)) * (t * 2 - 1)); b.add(n, outward((W, F)), None, "head", tint=C, fuse=False, surface="shell")


def add_body(b, V):
    V.flesh("trunk", "body", [(130, 286, 0, 36), (170, 292, 0, 44), (212, 288, 0, 43), (246, 284, 0, 40)], SEA, seg=26); T = "tail"
    V.flesh("tail", T, [(236, 278, 6, 36), (284, 282, 10, 25), (330, 262, 12, 20), (366, 238, 12, 16), (396, 226, 12, 14), (418, 238, 12, 12.5), (430, 266, 12, 11), (440, 296, 12, 9.5), (456, 315, 12, 8), (470, 308, 12, 6.5)], SEA, seg=18, per=8); V.flesh("tailb", T, [(240, 270, -10, 26), (288, 254, -18, 17), (322, 242, -22, 14), (344, 256, -24, 12), (362, 286, -24, 11), (384, 311, -24, 9.5), (408, 308, -24, 8), (428, 288, -24, 6.5)], SEA, seg=16, per=8)
    V.roll("whip", T, [(466, 312, 12, 7), (474, 300, 12, 5.5), (480, 276, 12, 4), (494, 264, 12, 3), (512, 263, 12, 0.8)], WHITE, seg=10); V.roll("whipb", T, [(424, 292, -24, 7), (438, 276, -24, 5), (458, 262, -24, 3.6), (482, 260, -24, 0.8)], WHITE, seg=10)
    X = lambda P: V.pic(P)[0]; Y = lambda P: V.pic(P)[1]; saw = lambda P, L: (lambda x, y: smoothstep(-1.4, 1.4, y - np.interp(x, [p[0] for p in L], [p[1] for p in L])))(X(P), Y(P)); b.paint(lambda P: saw(P, [(268, 308), (290, 292), (308, 276), (310, 290), (324, 268), (328, 282), (338, 258), (344, 270), (352, 232), (366, 240), (372, 244), (376, 210), (380, 190), (520, 190)]), WHITE, on=["tail"]); b.paint(lambda P: saw(P, [(290, 280), (302, 260), (314, 244), (318, 256), (326, 230), (340, 200), (520, 200)]), WHITE, on=["tailb"]); b.paint(lambda P: 0.7 * smoothstep(0, -24, V.deep(P)) * smoothstep(318, 340, X(P)), SHADE, on=["tailb"]); b.paint(lambda P: 0.35 * smoothstep(4, -14, V.deep(P)) * (X(P) > 360), SHADE, on=["tail"])
    for i, (x, y, a) in enumerate(((389, 216, 80), (412, 230, 30), (426, 254, 15), (436, 284, 0), (452, 306, 60), (352, 266, 200), (366, 296, 225))):
        r = math.radians(a); d = 12 if i < 5 else -24; V.roll(f"barb{i}", T, [(x, y, d, 3.4), (x + math.cos(r) * 5, y - math.sin(r) * 5, d, 2.4), (x + math.cos(r) * 11, y - math.sin(r) * 11, d, 0.5)], WHITE, seg=8)


def add_legs(b, V):
    V.flesh("thighR", "hindR", [(232, 284, 22, 44), (254, 308, 34, 38), (282, 334, 42, 25), (304, 356, 44, 19), (314, 384, 44, 19), (320, 408, 44, 23)], SEA, seg=24); V.flesh("thighL", "hindL", [(196, 300, -24, 34), (182, 326, -32, 25), (176, 350, -34, 18), (164, 378, -34, 15), (156, 402, -32, 19)], SEA, seg=20)
    F = lambda n, bone, L, c=SEA, f=0.6: V.leaf(n, bone, L, c, f, seg=12)
    F("hemR0", "hindR", [(318, 398, 42, 20), (342, 414, 36, 13), (378, 429, 28, 0.8)]); F("hemR1", "hindR", [(316, 398, 46, 18), (300, 416, 46, 11), (282, 431, 44, 0.8)]); F("hemR2", "hindR", [(322, 400, 30, 20), (338, 418, 16, 13), (356, 430, 4, 0.8)]); F("hemL0", "hindL", [(158, 398, -34, 18), (180, 414, -38, 12), (205, 423, -42, 0.8)]); F("hemL1", "hindL", [(156, 394, -28, 15), (140, 402, -24, 9), (121, 407, -22, 0.8)])
    for t, L in (("hindR", ([(318, 408, 50, 13), (306, 418, 64, 12), (297, 441, 76, 1)], [(322, 408, 54, 14), (328, 420, 72, 12), (336, 444, 84, 1)], [(328, 408, 48, 13), (346, 418, 58, 12), (361, 440, 66, 1)])), ("hindL", ([(152, 404, -26, 14), (124, 412, -20, 11), (84, 428, -12, 1)], [(152, 410, -20, 13), (128, 420, -8, 11), (102, 434, 0, 1)], [(150, 408, -36, 12), (130, 414, -38, 10), (108, 426, -40, 1)]))):
        for i, l in enumerate(L):
            F(f"claw{t}{i}", t, l, WHITE, 0.85)
    V.flesh("armR", "legR", [(186, 306, 26, 15), (158, 318, 38, 13.5), (142, 334, 42, 10.5), (137, 352, 44, 9)], SEA, seg=14); V.flesh("armL", "legL", [(118, 312, -14, 13), (92, 332, -16, 10.5), (80, 350, -16, 9.5), (82, 366, -14, 8.5)], SEA, seg=14)
    for t, S in (("legR", (((134, 354, 44), (126, 362, 48), (130, 377, 48)), ((139, 354, 48), (140, 362, 52), (143, 374, 52)), ((130, 350, 42), (122, 356, 44), (121, 368, 44)))), ("legL", (((84, 368, -12), (92, 372, -8), (102, 367, -6)), ((82, 370, -14), (86, 377, -12), (95, 380, -10)), ((80, 368, -18), (80, 376, -18), (87, 384, -18))))):
        for i, (a, m, e) in enumerate(S):
            F(f"nail{t}{i}", t, [(*a, 5.5), (*m, 4.6), (*e, 0.6)], WHITE, 0.85)
    b.paint(lambda P: 0.55 * smoothstep(-6, -46, V.deep(P)), SEADK, on=["thigh", "arm", "trunk"]); b.paint(lambda P: 0.5 * np.exp(-(((np.stack(V.pic(P), 1) - (236, 300)) / (18, 40)) ** 2).sum(1)) * (V.deep(P) > 10), SEALT, on=["thighR"])


def add_mane(b, V):
    V.lump("cloud", "body", 140, 236, 0, (78, 92, 64), VIOLET, 0, sub=5, fuse=True); V.flesh("cloudb", "body", [(120, 158, 0, 36), (150, 168, 0, 48), (184, 196, 0, 46), (214, 214, 0, 38), (246, 212, 0, 33), (274, 224, 0, 24), (298, 224, 0, 20), (314, 206, 0, 13), (319, 188, 0, 7), (318, 168, 0, 1.5)], VIOLET, seg=24, per=8); V.flesh("cloudc", "body", [(250, 210, -8, 22), (280, 208, -14, 14), (298, 196, -16, 8), (300, 178, -16, 1.5)], VIOLET, seg=14); V.flesh("cloudd", "body", [(96, 296, 0, 34), (150, 312, 0, 28), (182, 316, 6, 18), (196, 330, 10, 9), (199, 346, 10, 1.5)], VIOLET, seg=18)
    b.paint(lambda P: 0.65 * smoothstep(262, 330, V.pic(P)[1]), VIOLETDK, on=["cloud"]); b.paint(lambda P: 0.5 * smoothstep(-10, -56, V.deep(P)), VIOLETDK, on=["cloud"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (92, 236)) / (22, 44)) ** 2).sum(1)) * (V.deep(P) > 0), VIOLETLT, on=["cloud"])
    for s, t in ((1, ""), (-1, "b")):          # the locks that lie on it, on either side
        for i, (L, c) in enumerate((([(92, 214, 40, 12), (128, 196, 62, 28), (166, 216, 66, 34), (200, 212, 50, 24), (220, 196, 40, 12), (229, 184, 36, 0.8)], VIOLET), ([(84, 234, 38, 14), (108, 266, 60, 34), (152, 284, 66, 36), (188, 288, 56, 26), (208, 306, 48, 14), (216, 332, 44, 0.8)], "#A661B2" if s > 0 else VIOLET), ([(72, 250, 26, 10), (82, 290, 40, 26), (122, 314, 46, 24), (166, 322, 40, 16), (199, 346, 32, 0.8)], "#8A4896"), ([(112, 170, 28, 16), (146, 178, 44, 30), (196, 206, 42, 30), (244, 214, 32, 22), (278, 212, 22, 12), (304, 198, 14, 0.8)], "#8E4C9B"))):
            V.leaf(f"lock{i}{t}", "body", [(x, y, d * s, w) for x, y, d, w in L], c, 0.34, seg=14, face=V.N)
    for i, (r, m, e) in enumerate((((104, 146), (113, 112), (116, 71)), ((128, 142), (148, 108), (177, 87)), ((160, 154), (182, 126), (201, 98)), ((180, 160), (200, 150), (219, 133)), ((228, 190), (233, 172), (235, 149)), ((246, 194), (251, 178), (252, 155)))):
        k = 1.0 if i < 4 else 0.62; g = lambda a, c, t: tuple(np.array(a) * (1 - t) + np.array(c) * t); V.leaf(f"tongue{i}", "body", [(*r, 0, 17 * k), (*g(r, m, 0.7), 0, 14 * k), (*m, 0, 11 * k), (*g(m, e, 0.45), 0, 6 * k), (*g(m, e, 0.62), 0, 4 * k)], ROSE, 0.6, seg=12); V.leaf(f"tonguet{i}", "body", [(*g(r, m, 0.98), 0, 9.6 * k), (*g(m, e, 0.42), 0, 7.6 * k), (*e, 0, 0.8)], FLAME, 0.66, seg=12)


def add_head(b, V):
    V.flesh("skull", "head", [(90, 224, 0, 19), (74, 222, 0, 21), (52, 224, 0, 17), (34, 227, 0, 13), (27, 229, 0, 9)], WHITE, seg=20); V.flesh("jaw", "head", [(80, 236, 0, 18), (56, 238, 0, 11), (42, 240, 0, 7)], WHITE); V.flesh("mask", "head", [(92, 206, 0, 21), (66, 206, 0, 19), (46, 206, 0, 13)], HORNDK, seg=18); V.lump("cheekR", "head", 74, 222, 20, (15, 12, 8), HORN, -20, sub=3, fuse=True); V.lump("cheekL", "head", 74, 222, -20, (15, 12, 8), HORN, -20, sub=3, fuse=True)
    b.paint(lambda P: 0.6 * smoothstep(234, 246, V.pic(P)[1]), SHADE, on=["skull", "jaw"])
    for s, t in ((1, "R"), (-1, "L")):
        V.leaf("fang" + t, "head", [(48, 238, 7 * s, 4), (46, 244, 7 * s, 3), (46, 251, 7 * s, 0.6)], WHITE, 0.8, seg=8)
        crystal(b, V, "sweep" + t, [(40, 204, 12 * s, 9, 0.0), (72, 192, 24 * s, 13, 0.15), (100, 172, 34 * s, 14, 0.35), (120, 142, 40 * s, 13, 0.75), (148, 126, 44 * s, 12.5, 1.0), (158, 121, 45 * s, 11.5, 1.0)]); crystal(b, V, "front" + t, [(40, 204, 8 * s, 8, 0.0), (24, 184, 20 * s, 9, 0.3), (16, 164, 26 * s, 9, 0.8), (6, 158, 28 * s, 8, 1.0)]); crystal(b, V, "brow" + t, [(44, 206, 12 * s, 8, 0.0), (24, 200, 16 * s, 6, 0.1), (8, 189, 18 * s, 4, 0.3)])
    crystal(b, V, "loop", [(36, 200, 6, 10, 0.0), (30, 170, 4, 11, 0.3), (32, 132, 2, 11, 0.6), (42, 98, 0, 11.5, 0.9), (57, 76, 0, 10.5, 1.0), (70, 98, 0, 11.5, 0.9), (75, 130, 0, 11, 0.6), (68, 166, 0, 11, 0.3), (48, 200, 0, 10, 0.0)])


def walkingwake(src, out):
    k = Kit(src, coat="scales"); b = lx.Beast(k); V = Low(b, q, 226, 432, slope=-0.62); add_head(b, V); face = b.skin(0.0080, 3); add_body(b, V); add_legs(b, V); tree = b.skin(0.0100, 3)
    V.marks("gem", "under", tree, [(sharp(p), WHITE) for p in ([(234, 284), (240, 273), (253, 279), (250, 292)], [(251, 299), (268, 309), (274, 325), (252, 317)], [(278, 330), (290, 331), (298, 341), (284, 338)])], d=150, lift=1.8, fine=8); V.marks("gemb", "under", tree, [(sharp(p), WHITE) for p in ([(214, 296), (222, 286), (232, 292), (226, 304)], [(200, 316), (212, 312), (214, 326), (202, 330)])], d=0, lift=1.8, fine=8, out=-V.N)
    add_mane(b, V); b.build(voxel=0.0100, smooth=4, band=0.0045, wband=0.05); E = eyes_at(V, face, ((55, 215, 0.1),)) + [across(V, face, 55, 215, turn=-0.8)]
    hy.gaze(b, face, E, (12.5 * q, 6.6 * q), [(-1.0, -0.8), (-0.4, 0.1), (0.3, 0.7), (1.0, 1.0), (0.95, 0.1), (0.4, -0.6), (-0.4, -0.95)], [(None, RED, None), (so.oval(0.56, 0.72, (-0.12, -0.08)), YELLOW, None), (so.oval(0.12, 0.5, (-0.16, -0.05)), INK, None)], INK, brow=(0.05, 0.6), rim=1.16, line=0.45, fine=0.0078, base=0.0036)
    k.export(out)


if __name__ == "__main__":
    walkingwake(*args())
