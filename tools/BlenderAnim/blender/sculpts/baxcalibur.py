# Baxcalibur sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/baxcalibur.py -- <the export's Baxcalibur.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a giant that stands up
# to be seen. A hill of a body on two pillars, the neck as thick as a tree going up into a small head behind a mask of ice, a
# beard of icicles under it; six sided plates down the belly and one on each knee; red tufts at the wrists. On the back stands
# the sword it falls on its enemies with, a slab of black in a jagged frame of ice.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

tk = sibling("tapukoko"); hy, lx, so, Z, Easel = tk.hy, tk.lx, tk.so, tk.Z, tk.Easel
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
hold = sibling("dragapult").hold
SEA, SEADK, SEALT, ICE, ICEDK, ICELT, ICEEDGE, RED, REDDK, BLACK, YELLOW, INK = "#3B536B", "#273A4F", "#4E6A86", "#B9E2E4", "#86B9BF", "#E2F8F8", "#F4FEFE", "#C9302E", "#98201F", "#232223", "#F5D21A", "#12100C"
q = 0.00212
ICES = (ICEDK, ICE, ICEEDGE)


def plate(b, V, n, bone, P, tones=ICES, seed=1, merge=3):
    hold(b, n, [V.at(*p) for p in P], tones, seed, bone, merge)


def stump(L, V, seg=28):
    from sculptkit import tube
    W, F = tube([V.at(*p[:3]) for p in L], np.array([p[3] for p in L]) * V.q, seg=seg, per=7); W = np.array(W, float); W[:, 2] = np.maximum(W[:, 2], 0.0); return W, F


def add_body(b, V):
    V.flesh("neck", "head", [(231, 33, -18, 30), (236, 60, -14, 35), (242, 96, -8, 42), (246, 134, -6, 49), (250, 170, -6, 58)], SEA, seg=30); V.flesh("trunk", "body", [(246, 140, -6, 50), (252, 188, -4, 64), (256, 240, 0, 76), (262, 296, 4, 87), (266, 346, 4, 91), (266, 386, 0, 78)], SEA, seg=34)
    V.flesh("armL", "armL", [(214, 196, 6, 34), (180, 222, 18, 27), (150, 240, 32, 22.5), (126, 256, 40, 19), (114, 266, 42, 14)], SEA, seg=20); V.flesh("armR", "armR", [(286, 188, 2, 42), (322, 214, 16, 37), (346, 242, 28, 29), (354, 264, 36, 23), (352, 278, 40, 17)], SEA, seg=22)
    V.flesh("thighL", "legL", [(214, 326, 6, 56), (194, 368, 20, 47), (188, 410, 20, 36), (190, 446, 16, 32)], SEA, seg=26); b.add("shankL", stump([(188, 420, 18, 34), (190, 464, 16, 33), (186, 508, 20, 36)], V), SEA, "legL"); V.lump("footL", "legL", 170, 492, 36, (36, 20, 38), SEA, 0, sub=4, fuse=True)
    V.flesh("thighR", "legR", [(312, 328, 4, 62), (336, 374, 22, 52), (346, 420, 30, 40), (350, 452, 30, 36)], SEA, seg=26); b.add("shankR", stump([(348, 430, 30, 38), (352, 470, 30, 36), (352, 515, 34, 38)], V), SEA, "legR"); V.lump("footR", "legR", 350, 496, 48, (34, 20, 40), SEA, 0, sub=4, fuse=True)
    V.flesh("tail", "tail", [(286, 372, -44, 64), (318, 386, -92, 48), (350, 380, -134, 34), (382, 356, -166, 23), (408, 338, -186, 14), (431, 341, -198, 7)], SEA, seg=24)
    # the shade under the arms and belly, the light on breast and thighs
    X = lambda P: V.pic(P)[0]; Y = lambda P: V.pic(P)[1]; n = lambda P: P @ V.N / q; sun = lambda c, r, k: (lambda P: k * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (n(P) > 0))
    b.paint(lambda P: 0.6 * smoothstep(4, -60, n(P)), SEADK, on=["neck", "trunk", "arm", "thigh", "shank"]); b.paint(lambda P: 0.55 * smoothstep(376, 420, Y(P)), SEADK, on=["trunk"]); b.paint(sun((292, 250), (26, 60), 0.55), SEALT, on=["trunk"]); b.paint(sun((346, 330), (28, 50), 0.6), SEALT, on=["thighR"]); b.paint(sun((250, 110), (20, 60), 0.45), SEALT, on=["neck"]); b.paint(sun((330, 210), (22, 26), 0.45), SEALT, on=["armR"])


def add_plates(b, V, tree):
    M = lambda n, L, bone="body", l=4.0, f=20: V.marks(n, bone, tree, [(sharp(o), c) for o, c in L], d=160, lift=l, fine=f)
    HEX = [[(207, 172), (243, 173), (255, 193), (243, 214), (202, 212), (197, 190)], [(202, 216), (243, 218), (269, 250), (246, 283), (200, 280), (188, 243)], [(200, 285), (246, 288), (269, 318), (256, 352), (204, 348), (188, 311)], [(204, 353), (256, 357), (276, 377), (276, 402), (298, 409), (282, 420), (254, 416), (230, 402), (208, 378)]]
    for i, h in enumerate(HEX):
        c = np.mean(h, 0); g = [tuple(c + (np.array(p) - c) * 0.90) for p in h]; M(f"plate{i}", [(h, ICEDK)], "under"); M(f"platel{i}", [(g, ICE if i < 3 else "#A6D3D6")], "under", 6.0)
    for t, bone, h in (("R", "legR", [(329, 394), (355, 392), (369, 412), (359, 436), (333, 438), (320, 418)]), ("L", "legL", [(160, 384), (178, 386), (190, 408), (182, 428), (165, 426), (155, 406)])):
        c = np.mean(h, 0); g = [tuple(c + (np.array(p) - c) * 0.86) for p in h]; M("knee" + t, [(h, ICEDK)], bone); M("kneel" + t, [(g, ICE)], bone, 6.0)


def add_ends(b, V):
    C = lambda n, bone, L, w, c=ICE, f=0.85: V.leaf(n, bone, [(*L[0], w), (*L[1], w * 0.85), (*L[2], 0.9)], c, f, seg=12)
    for t, bone, X, d, S in (("L", "legL", 166, 66, (-26, -6, 15)), ("R", "legR", 350, 82, (-20, 1, 21))):
        for i, x in enumerate(S):
            C(f"toe{t}{i}", bone, ((X + x, 492, d - 8), (X + x * 1.12, 499, d + 10), (X + x * 1.25, 518, d + 20)), 9.5)
    for i, L in enumerate((((114, 262, 48), (112, 276, 54), (112, 292, 52)), ((122, 264, 52), (121, 278, 58), (122, 294, 56)), ((108, 258, 44), (105, 270, 48), (106, 284, 46)))):
        C(f"clawL{i}", "armL", L, 6.5)
    for i, L in enumerate((((340, 272, 56), (333, 284, 62), (326, 298, 60)), ((350, 280, 58), (344, 292, 64), (336, 307, 62)), ((334, 264, 52), (326, 272, 58), (318, 284, 56)))):
        C(f"clawR{i}", "armR", L, 8)
    for t, bone, r, L in (("L", "armL", (116, 256, 44), (((106, 246, 46), (92, 257, 44)), ((102, 262, 50), (79, 300, 46)), ((106, 268, 50), (95, 293, 48)), ((104, 252, 40), (88, 276, 36)))), ("R", "armR", (358, 264, 48), (((340, 262, 64), (322, 275, 66)), ((358, 288, 60), (346, 322, 58)), ((372, 284, 46), (384, 318, 42)), ((366, 276, 34), (376, 300, 26)), ((350, 258, 66), (340, 268, 70))))):
        for i, (m, e) in enumerate(L):
            C(f"tuft{t}{i}", bone, (r, m, e), 11 if t == "L" else 14, RED if i % 2 == 0 else "#B62826", 0.5)


def add_sword(b, V):
    FRAME = [(300, 142), (312, 118), (322, 88), (328, 58), (336, 70), (344, 78), (353, 87), (361, 66), (368, 46), (370, 72), (371, 96), (386, 100), (401, 102), (392, 130), (384, 160), (392, 178), (398, 194), (376, 198), (372, 222), (370, 252), (352, 270), (320, 262), (296, 220), (290, 180)]; PANE = [(335, 91), (346, 102), (360, 112), (386, 121), (378, 155), (368, 200), (363, 227), (345, 212), (333, 198), (344, 180), (355, 161), (340, 171), (325, 180), (326, 164), (327, 148), (318, 158), (311, 168), (322, 132)]
    d = lambda X, Y: -58 - 0.10 * (np.asarray(X, float) - 300); V.sail("frame", "body", sharp(FRAME), lambda X, Y: srgb(ICE) + (srgb(ICEEDGE) - srgb(ICE)) * np.clip(0.75 * smoothstep(250, 60, Y), 0, 1)[:, None], d, 9, fine=26, surface="shell"); T = V.tree("frame")
    c = np.mean(PANE, 0); G = [tuple(c + (np.array(p) - c) * 1.07) for p in PANE]
    for s, o, D in (("", None, 60), ("b", -V.N, 0)):
        V.marks("rim" + s, "body", T, [(sharp(G), ICEEDGE)], d=D, lift=1.4, fine=26, out=o); V.marks("pane" + s, "body", T, [(sharp(PANE), BLACK)], d=D, lift=3.0, fine=24, out=o)
    for i, L in enumerate(([(322, 100, 4), (328, 58, 0), (338, 84, 2)], [(360, 92, -2), (368, 46, -6), (372, 90, -4)])):          # the teeth of the frame, given a ridge
        plate(b, V, f"tooth{i}", "body", [(x, y, -62 + z) for x, y, z in L] + [(np.mean([p[0] for p in L]), np.mean([p[1] for p in L]) + 8, -46), (np.mean([p[0] for p in L]), np.mean([p[1] for p in L]) + 8, -78)], seed=30 + i)


def add_mask(b, V):
    P = lambda n, L, t=ICES, s=1: plate(b, V, n, "head", L, t, s)
    P("brow", [(187, 50, 36), (189, 26, 28), (200, 7, 14), (225, 4, 10), (237, 24, 14), (222, 44, 34), (203, 56, 50), (192, 66, 50), (204, 24, 36), (214, 14, 26), (196, 44, 48), (226, 8, -6), (240, 26, -4)], s=2); P("templeR", [(233, 21, 18), (247, 27, 8), (246, 46, 12), (235, 60, 22), (216, 50, 38), (222, 42, 40), (239, 38, 26), (244, 34, -16), (242, 56, -8), (226, 28, 28)], (ICEDK, ICE, ICELT), 3)
    P("snout", [(173, 56, 54), (187, 58, 58), (201, 56, 54), (218, 50, 36), (233, 61, 18), (222, 66, 28), (207, 78, 48), (192, 79, 56), (187, 66, 60), (212, 60, 44), (196, 70, 20), (228, 60, 4)], s=4); P("horn", [(171, 55, 62), (186, 57, 60), (190, 68, 60), (182, 64, 66), (190, 60, 48)], (ICE, ICELT, ICEEDGE), 5)
    P("jaw", [(195, 85, 54), (209, 85, 48), (226, 68, 34), (240, 50, 18), (255, 50, 10), (254, 66, 12), (241, 79, 22), (214, 96, 42), (197, 97, 50), (232, 72, 32), (248, 58, -18), (240, 80, -8)], (ICEDK, ICE, ICELT), 6); P("gape", [(196, 76, 48), (208, 77, 42), (228, 64, 22), (226, 70, 20), (208, 87, 40), (196, 88, 48), (210, 80, 10)], (INK, "#1A2734", "#24364A"), 7)
    for i, (r, m, e, w) in enumerate((((200, 92, 50), (196, 106, 50), (194, 122, 48), 7.5), ((213, 92, 42), (221, 104, 38), (228, 117, 34), 7.5), ((207, 92, 46), (207, 100, 46), (208, 109, 45), 6), ((226, 82, 28), (231, 94, 24), (234, 105, 20), 6.5), ((236, 74, 16), (237, 84, 12), (238, 94, 8), 6), ((190, 92, 40), (186, 102, 36), (184, 112, 32), 6))):
        V.leaf(f"beard{i}", "head", [(*r, w), (*m, w * 0.75), (*e, 0.7)], ICE if i % 2 else ICELT, 0.6, seg=8)
    P("browL", [(190, 26, 28), (186, 50, 36), (190, 62, 34), (196, 56, -6), (198, 30, -10), (202, 12, 0), (188, 40, 10)], (ICEDK, ICE, ICELT), 8)
    return V.tree("brow", "temple", "snout")


def baxcalibur(src, out):
    k = Kit(src, coat="scales"); b = lx.Beast(k); V = Easel(b, q, 262, 508); add_body(b, V); tree = b.skin(0.0112, 4); add_plates(b, V, tree); add_ends(b, V); add_sword(b, V); T = add_mask(b, V); b.build(voxel=0.0112, smooth=4, band=0.005, wband=0.06)
    E = eyes_at(V, T, ((231, 37, 0.55),)); w = unit(*(V.E - V.N * 0.15)); h = T.ray_cast(tuple(V.at(191, 38, 14) - w * 0.2), tuple(w)); E.append((np.array(h[0]), unit(*(-V.E + V.N * 0.25))))
    hy.gaze(b, T, E, (11.5 * q, 8.6 * q), [(-1.0, -0.95), (-0.45, -0.1), (0.2, 0.6), (0.8, 1.0), (1.0, 0.7), (0.85, -0.1), (0.3, -0.6), (-0.35, -0.9)], [(None, YELLOW, None), ([(0.15, 0.62), (0.32, 0.62), (0.3, -0.5), (0.18, -0.58)], INK, None), ([(-0.3, 0.1), (-0.16, 0.24), (-0.18, -0.6), (-0.3, -0.7)], INK, None), ([(0.58, 0.8), (0.68, 0.84), (0.66, 0.0), (0.58, -0.16)], INK, None)], INK, brow=(0.1, 0.6), rim=1.14, line=0.45, fine=0.0095, base=0.0048)
    k.export(out)


if __name__ == "__main__":
    baxcalibur(*args())
