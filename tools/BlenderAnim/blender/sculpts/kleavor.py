# Kleavor (No. 900) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kleavor.py -- <the export's Kleavor.glb> <out.glb>
# From its two pictures: a mantis turned to stone and gold. Two great chipped axes of black rock on thin gold arms, the
# one swung up behind its head and the other low at its side; a small scowling head under a black brow, bearded like a
# lord, a burr of black shards on its shoulder; armour plates for thighs on thin white shins, and black claws. The
# pictures face right and are mirrored. Laid out in the picture's pixels on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; leaf = sibling("rillaboom").leaf; blade = sibling("eternatus").blade
GOLD, GOLDLT, GOLDDK, ROCK, ROCKLT, ROCKDK, WHITE, WHITEDK, INK = "#D2A24A", "#E6BE6C", "#9A7030", "#463840", "#5E4E56", "#2E242A", "#E6E2D8", "#ABA79E", "#1C1619"
B = L_.Short(280, 548, 0.0015, 0.88); Q = B.q; at = lambda X, Y, d=0.0: B.at(560 - X, Y, d); E, N, UP = -unit(*B.E), B.N, np.array([0, 0, 1.0])


def axe(b, name, O, d, bone):
    """A blade of chipped rock: the whole outline thin, and a smaller one of a lighter stone thicker, so that its edge is ground."""
    O = np.array(O, float); c = O.mean(0); F = lambda P: [(-(560 - x - 280) * -Q * B.k, (548 - y) * Q) for x, y in P]; o = d * N
    b.add(name, slab(F(O), o, unit(*B.E), UP, 0.016), ROCKDK, bone, fuse=False, surface="shell"); b.add(name + "in", slab(F(c + (O - c) * 0.84), o, unit(*B.E), UP, 0.03), ROCK, bone, fuse=False, surface="shell")


def kleavor(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GOLD: b.add(n, s, c, bone); H = lambda n, P, bone, c=GOLD: b.add(n, hull([np.array(at(*p)) for p in P], merge=2), c, bone, fuse=False, surface="shell")
    # the thorax, the white neck of the waist, the shield of the belly
    A("thorax", ell(at(296, 236, -0.01), (54 * Q, 46 * Q, 42 * Q), sub=5)); A("waist", tube([at(280, 262, -0.01), at(270, 292, -0.005), at(268, 318, 0.0)], [24 * Q, 16 * Q, 20 * Q], seg=22, per=8), c=WHITE); A("shield", tube([at(268, 322, 0.0), at(268, 356, 0.004), at(266, 392, 0.006), at(265, 430, 0.006)], [48 * Q, 46 * Q, 29 * Q, 5 * Q], seg=30, per=9))
    # the thighs of plate, white in the joint, the shins, the feet
    for t, bn, J, PL, SH, FT, CL, d in (
        ("L", "legL", [(236, 346), (190, 352), (146, 372)], [(169, 294), (228, 316), (206, 372), (170, 394), (112, 377), (128, 336)], [(142, 372), (142, 396), (154, 430)], [(164, 424), (166, 460), (154, 496)], [((144, 488), (96, 516)), ((150, 498), (116, 522)), ((162, 502), (144, 524)), ((168, 494), (176, 516))], 0.03),
        ("R", "legR", [(300, 346), (334, 356), (352, 384)], [(331, 296), (372, 322), (384, 402), (340, 402), (310, 372), (308, 322)], [(352, 384), (356, 410), (349, 446)], [(350, 440), (356, 476), (352, 508)], [((358, 506), (402, 541)), ((352, 512), (377, 548)), ((342, 512), (350, 542)), ((336, 502), (328, 526))], 0.05)):
        A("joint" + t, tube([at(*p, d * f) for p, f in zip(J, (0.3, 0.8, 1.0))], [20 * Q, 18 * Q, 12 * Q], seg=20, per=7), bn, WHITE); A("shin" + t, tube([at(*p, d) for p in SH], [11 * Q, 9 * Q, 9 * Q], seg=16, per=7), bn, WHITE)
        c = np.mean(PL, 0); H("plate" + t, [(x, y, d + s * 0.008) for x, y in PL for s in (1, -1)] + [(c[0] + (x - c[0]) * 0.62, c[1] + (y - c[1]) * 0.62, d + s * 0.05) for x, y in PL for s in (1, -1)], bn, GOLD)
        p0, p1, p2 = (np.array(at(*p, d)) for p in FT); blade(b, "shank" + t, p0 + UP * 4 * Q, p2 - UP * 4 * Q, 17 * Q, 17 * Q, E, bn, GOLD, mid=0.55, blunt=0.75)
        for i, (p, q) in enumerate(CL):
            blade(b, f"claw{t}{i}", at(*p, d + 0.008 * i), at(*q, d + 0.014 + 0.012 * i), 9 * Q, 8 * Q, UP, bn, ROCK, mid=0.3)
    # the arm swung up, the arm held low, and their axes
    A("armL", tube([at(244, 220, -0.03), at(184, 176, -0.05), at(139, 138, -0.055), at(76, 82, -0.055)], [15 * Q, 10 * Q, 11 * Q, 10 * Q], seg=16, per=8), "armL"); A("armR", tube([at(334, 262, 0.03), at(352, 300, 0.055), at(372, 324, 0.065), at(424, 344, 0.075), at(472, 364, 0.078)], [14 * Q, 10 * Q, 11 * Q, 9.5 * Q, 9 * Q], seg=16, per=8), "armR")
    axe(b, "axeL", [(12, 89), (40, 114), (72, 134), (86, 128), (88, 78), (105, 18), (122, 50), (131, 62), (130, 120), (146, 164), (174, 200), (207, 228), (196, 262), (184, 316), (140, 306), (98, 289), (66, 258), (48, 233), (34, 176), (32, 140)], -0.045, "armL")
    axe(b, "axeR", [(415, 287), (440, 306), (452, 326), (452, 374), (486, 402), (516, 428), (549, 437), (534, 452), (513, 471), (492, 464), (463, 472), (436, 452), (412, 425), (394, 396), (380, 367), (412, 356), (420, 326)], 0.088, "armR")
    # the burr of shards on its shoulder, the star of gold in it, the white horn
    c = np.array(at(262, 206, -0.012)); n = 0
    for i in range(46):
        z = 1 - 2 * (i + 0.5) / 46; a = i * 2.39996; r = math.sqrt(1 - z * z); w = np.array((r * math.cos(a), r * math.sin(a), z))
        if w @ N < -0.75 or w @ E > 0.72:
            continue
        t = np.cross(w, N); t = np.cross(t, w); t = unit(*t) if np.linalg.norm(t) > 0.2 else UP; leaf(b, f"shard{n}", c + w * 44 * Q, w * 0.55 - t * 0.75, w, 34 * Q, 17 * Q, "body", (ROCK, ROCKDK, ROCKLT)[i % 3]); n += 1
    A("burr", ell(c, (46 * Q, 44 * Q, 44 * Q), sub=4), c=ROCKDK); s0 = np.array(at(240, 214, 0.052))
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.3; q = E * math.cos(a) + UP * math.sin(a); blade(b, f"star{i}", s0 - N * 0.006, s0 + q * 27 * Q - N * 0.006, 8 * Q, 9 * Q, np.cross(N, q), "body", GOLD, mid=0.3)
    H("horn", [(256, 168, -0.02), (280, 168, -0.02), (268, 160, 0.0), (268, 164, -0.04), (278, 128, -0.02), (262, 130, -0.02), (268, 102, -0.02)], "body", WHITE)
    # the head, the beak of a face
    A("skull", ell(at(352, 200, 0.055), (46 * Q, 43 * Q, 39 * Q), sub=5), "head"); A("face", tube([at(350, 214, 0.085), at(346, 240, 0.105), at(338, 258, 0.112)], [30 * Q, 20 * Q, 9 * Q], seg=22, per=8), "head", GOLDLT)
    H("crest", [(354, 176, 0.04), (386, 178, 0.04), (370, 176, 0.066), (370, 176, 0.014), (406, 112, 0.04), (366, 124, 0.04), (388, 116, 0.058), (388, 116, 0.022), (394, 78, 0.036), (400, 92, 0.036)], "head", ROCK)
    # the brow: two black slabs that meet over the beak, their ends flung up
    H("browL", [(348, 226, 0.146), (352, 200, 0.138), (322, 168, 0.112), (306, 188, 0.108), (326, 211, 0.134), (332, 190, 0.144)], "head", ROCK); H("browLt", [(326, 172, 0.118), (306, 194, 0.108), (298, 164, 0.08), (309, 130, 0.07), (320, 156, 0.1), (310, 172, 0.12)], "head", ROCKDK)
    H("browR", [(348, 226, 0.146), (348, 200, 0.138), (382, 182, 0.122), (394, 202, 0.112), (370, 214, 0.134), (366, 196, 0.144)], "head", ROCK); H("browRt", [(378, 182, 0.122), (390, 206, 0.112), (404, 200, 0.09), (424, 178, 0.07), (398, 184, 0.1), (394, 194, 0.118)], "head", ROCKDK)
    # the beard and the whiskers
    for i, (x, y, d, ex, ey, L, W, cc) in enumerate(((312, 224, 0.08, -0.5, 0.9, 46, 17, ROCK), (318, 244, 0.088, -0.3, 1, 48, 17, ROCKDK), (330, 260, 0.1, -0.1, 1, 44, 17, ROCK), (344, 266, 0.106, 0.1, 1, 40, 16, ROCKLT), (360, 260, 0.098, 0.25, 1, 42, 17, ROCK), (374, 246, 0.084, 0.45, 1, 42, 16, ROCKDK), (384, 228, 0.07, 0.8, 0.8, 38, 15, ROCK), (306, 206, 0.066, -1, 0.5, 36, 15, ROCKDK), (326, 236, 0.104, -0.35, 0.8, 34, 12, ROCKLT), (366, 232, 0.1, 0.5, 0.7, 34, 12, ROCKLT))):
        leaf(b, f"beard{i}", at(x, y, d), E * ex - UP * ey + N * 0.1, N, L * Q, W * Q, "head", cc)
    b.paint(lambda P: 0.55 * smoothstep(0.02, -0.06, P @ N), GOLDDK, on=["thorax", "shield", "skull"]); b.paint(lambda P: 0.5 * smoothstep(0.01, -0.03, P @ N), WHITEDK, on=["waist", "joint", "shin"])
    ob = b.build(voxel=0.0056, smooth=4, band=0.004, wband=0.03)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, 0.75), (0.0, 0.42), (1.0, -0.05), (0.9, -0.5), (0.1, -0.7), (-0.8, -0.35)]
    def look(u, v):
        c = np.tile(srgb("#F2F0E8"), (len(u), 1)); q = np.hypot((u - 0.15) / 0.2, (v + 0.12) / 0.34); c[q < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(329, 213, 0.06), N * 0.95 - E * 0.3), (at(368, 215, 0.06), N * 0.95 + E * 0.3)], (0.024, 0.0165), [(-x, y) for x, y in EYE][::-1], look, GOLD, rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    kleavor(*args())
