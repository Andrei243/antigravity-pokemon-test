# Spearow sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/spearow.py -- <the export's Spearow.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it stands as its bones do, on the plane the game's front
# camera sees (skeledirge.py's Low): a small bird that picks quarrels. It stands square on long pink feet with its breast out, one
# wing flung up like a mitten, rose with white fingers, and screams back over its shoulder; the head is a soft orange mane
# with every feather on end, from the crest down to the points that hang on its cream breast, round two white glaring eyes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, outward, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.sharp; ball = sibling("riolu").ball
RUST, RUSTDK, RUSTLT, CREAM, CREAMDK, ROSE, ROSEDK, ROSELT, PALE, SKIN, SKINDK, MOUTH, WHITE, INK = "#D9822A", "#A0560F", "#F0A24A", "#F2E2BE", "#C8B088", "#E0686C", "#AE4450", "#F29A98", "#FBE6EE", "#EDB8A8", "#C48A7C", "#C8485A", "#FAFAFA", "#15100E"
q = 0.00166


def add_body(b, V):
    V.flesh("trunk", "body", [(306, 292, 0, 56), (290, 326, 2, 72), (268, 350, 0, 70), (236, 370, -4, 54), (204, 384, -6, 36)], CREAM, seg=30); V.lump("belly", "body", 278, 356, 4, (74, 56, 62), CREAM, 0, sub=4, fuse=True); V.flesh("back", "body", [(300, 280, -20, 48), (250, 320, -26, 50), (196, 352, -20, 36), (170, 356, -14, 22)], RUST, seg=24)
    V.flesh("thighR", "legR", [(218, 386, 20, 32), (208, 406, 26, 20), (204, 418, 28, 14)], CREAM); V.flesh("thighL", "legL", [(292, 390, -22, 32), (300, 408, -24, 20), (304, 420, -24, 14)], CREAM)
    Y, D = lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.6 * smoothstep(376, 412, Y(P)), CREAMDK, on=["trunk", "belly"]); b.paint(lambda P: 0.5 * smoothstep(0, -50, D(P)), CREAMDK, on=["trunk", "belly"])
    for t, bone, X0, d, S in (("R", "legR", 200, 30, ((-1, 0.9), (1, 0.9), (0.45, -0.8))), ("L", "legL", 306, -22, ((0.95, 1.0), (1.45, 0.35), (-0.85, -0.55)))):
        g = 500 + 0.17 * d; V.flesh("shin" + t, bone, [(X0 + 4, 408, d, 9.5), (X0 + 1, 436, d, 8), (X0, g - 34, d, 9), (X0, g - 14, d, 12)], SKIN, seg=16)
        for i, (x, n) in enumerate(S):
            f = np.array((x * 46, 0, n * 26)) if i < 2 else np.array((x * 26, 0, n * 24)); p = lambda u, h: (X0 + f[0] * u, g - h + 0.17 * f[2] * u, d + f[2] * u); V.flesh(f"toe{t}{i}", bone, [(*p(0.1, 13), 9.5), (*p(0.55, 9), 8), (*p(0.95, 7.5), 7.5)], SKIN, seg=14)
            if i < 2:
                V.leaf(f"nail{t}{i}", bone, [(*p(0.92, 10), 7), (*p(1.15, 8), 6.4), (*p(1.42, 1), 0.9)], WHITE, 0.85, seg=12)
    for i, (x, y, X_, Y_, d) in enumerate(((198, 402, 193, 421, 34), (206, 404, 209, 427, 38), (214, 400, 217, 421, 32), (292, 406, 289, 422, -14), (302, 406, 303, 424, -12), (308, 402, 309, 417, -16))):
        V.leaf(f"cuff{i}", "legR" if i < 3 else "legL", [(x, y - 6, d - 6, 8), (x, y + 4, d - 3, 7.5), (X_, Y_, d, 0.8)], CREAM, 0.5, seg=10)
    for i, (O_, d) in enumerate((([(186, 338), (150, 328), (104, 314), (60, 306), (70, 326), (84, 348), (130, 351), (186, 358)], -10), ([(190, 352), (150, 360), (104, 370), (102, 377), (108, 386), (120, 391), (150, 380), (190, 366)], 4))):
        V.sail(f"tail{i}", "tail", sharp(O_), RUST if i == 0 else "#C87424", d, 6, fine=13, surface="fur")


def add_wings(b, V):
    """The near wing flung up: a rose palm and four white fingers. The other folded at its far side."""
    a = math.radians(38); e = V.m * V.E; W, F_ = ball(V.at(192, 288, 66), np.array((98, 20, 56)) * V.q, e * math.cos(a) - Z * math.sin(a), Z * math.cos(a) + e * math.sin(a), sub=4); W = np.array(W, float); X, Y = V.pic(W); lit = (0.75 * np.exp(-((X - 196) / 70) ** 2 - ((Y - 262) / 40) ** 2))[:, None]; low = (0.6 * smoothstep(290, 350, Y))[:, None]
    V.b.add("palm", outward((W, F_)), None, "wingR", tint=(srgb(ROSE) * (1 - low) + srgb(ROSEDK) * low) * (1 - lit) + srgb(ROSELT) * lit, fuse=False, surface="fur")
    F = ([(150, 240, 68, 17), (118, 208, 69, 20), (96, 192, 70, 14), (76, 186, 71, 4)], [(178, 232, 67, 14), (148, 208, 68, 18), (124, 196, 69, 12), (104, 189, 70, 3)], [(202, 232, 65, 10), (180, 213, 66, 14), (156, 202, 67, 10), (134, 195, 68, 2)], [(134, 262, 68, 16), (106, 238, 69, 18), (86, 222, 70, 12), (69, 213, 71, 3)], [(134, 284, 67, 12), (111, 265, 68, 14), (93, 250, 69, 9), (81, 238, 70, 2)], [(144, 300, 65, 9), (124, 289, 66, 12), (111, 280, 67, 7), (103, 268, 68, 2)])
    for i, L in enumerate(F):
        V.leaf(f"finger{i}", "wingR", L, PALE if i % 2 == 0 else "#F4D6E2", 0.85, seg=12)
    V.lump("fold", "wingL", 344, 326, -34, (28, 56, 38), ROSE, 6, sub=4); V.leaf("foldt", "wingL", [(352, 340, -40, 26), (344, 362, -44, 17), (330, 382, -46, 1.5)], ROSEDK, 0.7, seg=14)


def add_head(b, V):
    V.lump("skull", "head", 318, 202, 6, (58, 54, 52), RUST, 0, sub=5, fuse=True); V.lump("mane", "head", 324, 246, 6, (54, 50, 52), RUST, 0, sub=4, fuse=True); b.paint(lambda P: 0.55 * smoothstep(222, 282, V.pic(P)[1]), RUSTDK, on=["mane", "skull"]); b.paint(lambda P: 0.45 * smoothstep(0, -40, V.deep(P)), RUSTDK, on=["mane", "skull"]); b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (308, 166)) / (30, 12)) ** 2).sum(1)), RUSTLT, on=["skull"])
    c = np.array((320.0, 218.0)); T = [(278, 124, 14), (288, 130, 10), (306, 112, 14), (316, 112, 0), (342, 128, 8), (365, 119, -4), (386, 120, 6), (387, 142, 10), (450, 164, 0), (428, 186, 12), (410, 213, 16), (403, 248, 14), (400, 262, 6), (375, 285, 20), (357, 300, 28), (339, 312, 36), (324, 319, 42), (309, 317, 46), (291, 333, 48), (281, 316, 46), (273, 310, 38), (266, 294, 32), (261, 272, 26), (268, 146, 20)]
    for i, (x, y, d) in enumerate(T):
        t = np.array((x, y), float); u = t - c; L = np.hypot(*u); r = c + u * (0.42 if L < 105 else 0.30); w = 19 if L < 105 else 25; V.leaf(f"spike{i}", "head", [(*r, d * 0.6, w * 0.85), (*(r + (t - r) * 0.45), d * 0.9 + 4, w), (*(r + (t - r) * 0.75), d, w * 0.55), (*t, d - 2, 0.8)], (RUST, "#C9751F", RUSTLT if y < 170 else RUST)[i % 3], 0.62, seg=12)
    for i, (x, y, d) in enumerate(((300, 124, -34), (344, 122, -38), (384, 140, -36), (414, 176, -40), (408, 220, -42), (392, 262, -40), (362, 294, -36), (326, 312, -30), (290, 306, -20), (270, 270, -24), (350, 180, -62), (366, 226, -62), (330, 270, -56), (306, 220, -58))):          # and round the back of its head
        t = c + (np.array((x, y), float) - c) * 1.1 + (0, 26); r = c + (t - c) * 0.38 - (0, 10); V.leaf(f"nape{i}", "head", [(*r, d * 0.75, 17), (*(r + (t - r) * 0.45), d * 1.2 - 4, 19), (*t, d * 1.5 - 8, 0.8)], (RUSTDK, "#BC6A1C")[i % 2], 0.6, seg=12)
    b_ = lambda n, X, Y, d, r, c_, t: V.lump(n, "head", X, Y, d, r, c_, t, sub=4, surface="shell"); b_("beak", 283, 215, 62, (32, 19, 24), SKIN, 8); V.leaf("hook", "head", [(272, 214, 72, 18), (260, 228, 80, 15), (256, 242, 82, 9), (259, 254, 82, 1.2)], SKIN, 0.9, seg=16, surface="shell")
    V.lump("gape", "head", 287, 244, 58, (17, 15, 18), MOUTH, 24, sub=3, surface="skin"); V.leaf("under", "head", [(308, 240, 46, 10), (296, 260, 60, 13), (281, 266, 72, 9), (269, 265, 78, 1.5)], SKIN, 0.75, seg=14, surface="shell")


def spearow(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 262, 500, flip=True, slope=0.20); add_head(b, V); face = b.skin(0.0074, 4); add_body(b, V); tree = b.skin(0.0084, 4)
    V.marks("breast", "body", tree, [(line((254, 357), (276, 372), (306, 378), (338, 368), w=1.6), "#A08A66"), (line((224, 366), (242, 390), (268, 404), (300, 404), w=1.6), "#A08A66")], d=140, lift=0.9, fine=6)
    add_wings(b, V); b.build(voxel=0.0094, smooth=4, band=0.0045, wband=0.04)
    hy.gaze(b, face, eyes_at(V, face, ((279, 194, 0.62), (307, 193, -0.10))), (16 * q, 15 * q), [(-1.0, -0.28), (-0.2, 0.42), (0.96, 1.05), (0.92, 0.0), (0.52, -0.86), (-0.62, -0.92)], [(None, WHITE, None), (so.oval(0.30, 0.95, (-0.34, -0.2)), INK, None), (so.oval(0.12, 0.34, (-0.36, -0.1)), "#F8D8DC", None)], INK, brow=(0.05, 0.8), rim=1.14, line=0.45, fine=0.0085, base=0.0022)
    k.export(out)


if __name__ == "__main__":
    spearow(*args())
