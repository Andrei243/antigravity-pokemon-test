# Bisharp (No. 625) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bisharp.py -- <the export's Bisharp.glb> <out.glb>
# From its two pictures: a knight that is all edges. A red helm with a grey brim low over a cold eye, a great golden axe
# head standing before it with a white cutting edge; red pauldrons edged in gold on a narrow grey trunk ringed by two
# blades that don't close; hands that are white knives, the near one raised; two swelling red cuisses over cloven white
# greaves. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

G = sibling("genesect"); Z, L_, U, C, D, g, painted = G.Z, G.L_, G.U, G.C, G.D, G.g, G.painted
RED, REDLT, REDDK, GREY, GREYLT, GREYDK, GOLD, GOLDLT, GOLDDK, WHITE, WHITEDK, SEAM, INK = "#B32A36", "#D65560", "#74161F", "#666871", "#8A8C96", "#44454D", "#DFA42E", "#F4C65A", "#A06E16", "#F0F1F5", "#A9AEBB", "#2C2D34", "#131418"
B = U.Board(278, 545, 0.0014, 0.0); Q = B.q; at = B.at
G.B, G.Q, G.at = B, Q, at; Z.B, Z.Q, Z.at = B, Q, at; WH, REDS, GOLDS = (WHITEDK, WHITE, "#FFFFFF"), (REDDK, RED, REDLT), (GOLDDK, GOLD, GOLDLT)


def crescent(k, name, O, I, d, bone, colour, thick, edge=0.15):
    """A curved blade between two lines of the picture, thick along the inner and thin at the outer."""
    O, I = (np.array(C.spline([(*p, 0) for p in L], per=8))[:, :2] for L in (O, I)); n = len(O); V, F = [], []
    for i in range(n):
        m = (O[i] + I[i]) / 2; V += [at(*O[i], d + thick * edge / 2), at(*m, d + thick / 2), at(*I[i], d + thick / 2), at(*I[i], d - thick / 2), at(*m, d - thick / 2), at(*O[i], d - thick * edge / 2)]
    for i in range(n - 1):
        F += [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for j in range(6)]
    F += [list(range(5, -1, -1)), list(range(6 * n - 6, 6 * n))]; k.add(name, outward((np.array(V), F)), colour, bone, fuse=False, surface="metal")


def hoop(k, name, c, r, bone):
    """A blade round the trunk, open at the front: flat, thick within, its two ends drawn to points."""
    c = np.array(c); n = 44; V, F = [], []
    for i in range(n):
        t = i / (n - 1); a = math.radians(13 + 330 * t); dr = unit(*(B.N * math.cos(a) + B.E * math.sin(a))); w = math.sin(math.pi * t) ** 0.35; ri, ro = r * (0.62 + 0.2 * (1 - w)), r * (1.0 - 0.1 * (1 - w)); h = 0.0062 * (0.2 + 0.8 * w)
        V += [c + dr * ri + (0, 0, h), c + dr * (ri * 0.45 + ro * 0.55) + (0, 0, h), c + dr * ro + (0, 0, 0.0008), c + dr * ro - (0, 0, 0.0008), c + dr * (ri * 0.45 + ro * 0.55) - (0, 0, h), c + dr * ri - (0, 0, h)]
    for i in range(n - 1):
        F += [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for j in range(6)]
    F += [list(range(5, -1, -1)), list(range(6 * n - 6, 6 * n))]; k.add(name, outward((np.array(V), F)), WHITE, bone, fuse=False, surface="metal")


def bisharp(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone); plate, ring = G.plate, G.ring
    A("trunk", tube([at(276, 178, 0.0), at(271, 214, 0.0), at(268, 280, 0.0), at(268, 356, 0.0)], [25 * Q, 33 * Q, 32 * Q, 30 * Q], seg=30, per=8)); A("face", ell(at(280, 170, 0.014), (40 * Q, 37 * Q, 33 * Q), sub=5), "head", GREY); A("chin", tube([at(262, 190, 0.044), at(250, 197, 0.056)], [11 * Q, 5 * Q], seg=18), "head", GOLD)
    for t, L, R in (("R", [(296, 346, 0.03), (326, 368, 0.055), (332, 404, 0.06), (332, 436, 0.06)], [30, 50, 30, 13]), ("L", [(250, 342, -0.005), (224, 362, -0.01), (220, 396, -0.01), (222, 426, -0.01)], [28, 46, 27, 12])):
        A("cuisse" + t, tube([at(*p) for p in L], [r * Q for r in R], seg=30, per=8), "leg" + t, RED)
    # the helm: a red dome, its grey brim dropped low in front and drawn down behind
    c = np.array(at(290, 136, 0.012)); V, F = ell((0, 0, 0), (45 * Q, 45 * Q, 47 * Q), sub=5); V = np.array(V); lim = -4 * Q; V[:, 2] = np.where(V[:, 2] < lim, lim, V[:, 2]); k.add("dome", outward((V + c, F)), RED, "head", fuse=False, surface="metal")
    n = 60; V, F = [], []
    for i in range(n):
        a = 2 * math.pi * i / n; dr = unit(*(B.N * math.cos(a) + B.E * math.sin(a))); f = -B.E * 0.75 + B.N * 0.66; front = max(0, float(dr @ f)); back = max(0, float(dr @ -f)); low = -(17 + 4 * front + 30 * back ** 3) * Q
        V += [c + dr * 45.5 * Q + (0, 0, -2 * Q), c + dr * (47 + 5 * front + 7 * back ** 2) * Q + (0, 0, low), c + dr * (43 + 5 * front + 7 * back ** 2) * Q + (0, 0, low), c + dr * 40 * Q + (0, 0, -2 * Q)]
    for i in range(n):
        j = (i + 1) % n; F += [[i * 4 + e, i * 4 + (e + 1) % 4, j * 4 + (e + 1) % 4, j * 4 + e] for e in range(4)]
    k.add("brim", outward((np.array(V), F)), GREYLT, "head", fuse=False, surface="metal")
    # the axe before it: gold, a white edge, a hook at its top
    crescent(k, "axe", [(217, 88), (220, 124), (232, 154), (248, 178)], [(252, 112), (256, 118), (262, 138), (258, 166)], 0.052, "head", GOLD, 0.034, 0.6); crescent(k, "edge", [(206, 78), (208, 130), (222, 164), (246, 186)], [(217, 88), (220, 124), (232, 154), (248, 178)], 0.052, "head", WHITE, 0.018, 0.1); crescent(k, "hook", [(286, 104), (290, 86), (278, 72), (250, 68)], [(250, 122), (262, 110), (266, 94), (250, 70)], 0.05, "head", GOLD, 0.03, 0.8)
    # the pauldrons with their gold lining
    for t, p, m, r in (("R", (322, 212, 0.03), unit(*(B.E * 0.9 + B.N * 0.25 + np.array([0, 0, 0.12]))), 0.88), ("L", (220, 210, -0.02), unit(*(-B.E * 0.9 + B.N * 0.1 + np.array([0, 0, 0.12]))), 0.86)):
        p = np.array(at(*p)); k.add("pauldron" + t, lathe(p, m, [(x * Q * r, h * Q * r) for x, h in ((0, -26), (38, -26), (40, -20), (38, -2), (28, 18), (12, 29), (0, 31))], seg=36), RED, "body", fuse=False, surface="metal"); k.add("lining" + t, lathe(p, m, [(x * Q * r, h * Q * r) for x, h in ((0, -32), (40, -32), (42.5, -28), (41, -23), (0, -23))], seg=36), GOLD, "body", fuse=False, surface="metal")
    hoop(k, "hoopA", at(266, 254, 0.012), 0.113, "body"); hoop(k, "hoopB", at(262, 308, 0.012), 0.113, "body")
    # the hands of knives: the near one raised, the far one hanging
    G.limb(k, "wristR", at(326, 206, 0.05), at(362, 184, 0.075), 13, 13, "armR", GREY); G.limb(k, "wristL", at(212, 214, -0.03), at(188, 246, -0.02), 13, 13, "armL", GREY)
    plate(k, "handR", ring([(342, 206), (356, 140), (384, 128), (404, 160), (398, 214), (372, 206)], 0.013, 0.085) + ring([(366, 180), (380, 150)], 0.027, 0.09), "armR", WH); plate(k, "knifeR", ring([(358, 146), (398, 142), (390, 104), (362, 104)], 0.013, 0.09) + ring([(374, 66)], 0.002, 0.09) + ring([(376, 128)], 0.021, 0.09), "armR", WH); plate(k, "thumbR", ring([(346, 150), (362, 146), (358, 118)], 0.011, 0.105) + ring([(346, 104)], 0.002, 0.11), "armR", WH); plate(k, "heelR", ring([(374, 200), (404, 176), (414, 196)], 0.012, 0.08) + ring([(402, 238)], 0.002, 0.075), "armR", WH)
    plate(k, "handL", ring([(166, 240), (198, 240), (204, 296), (180, 326), (156, 300)], 0.013, -0.015) + ring([(180, 268), (178, 300)], 0.026, -0.012), "armL", WH); plate(k, "knifeL", ring([(152, 298), (194, 306), (182, 340), (154, 340)], 0.012, -0.01) + ring([(158, 372)], 0.002, -0.005) + ring([(170, 320)], 0.021, -0.01), "armL", WH); plate(k, "heelL", ring([(162, 254), (188, 236), (192, 216)], 0.012, -0.02) + ring([(176, 176)], 0.002, -0.022), "armL", WH)
    # the greaves, each cloven to the toe
    for t, K, S in (("R", [(320, 430), (344, 430)], [[(330, 440), (322, 500), (326, 530), (346, 552), (350, 500)], [(338, 436), (352, 500), (356, 554), (376, 534), (364, 480)]]), ("L", [(212, 420), (234, 422)], [[(214, 426), (206, 466), (160, 516), (190, 508), (224, 470)], [(224, 426), (222, 468), (186, 512), (212, 506), (236, 470)]])):
        d = 0.062 if t == "R" else -0.008
        for i, P in enumerate(S):
            e = d + (0.012 if i == 0 else -0.004); plate(k, f"greave{t}{i}", ring(P, 0.012, e) + ring([(sum(x for x, _ in P) / 5, sum(y for _, y in P) / 5 - 8)], 0.028, e) + ring([K[i]], 0.012, d), "leg" + t, WH)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.55 * smoothstep(0.0, -0.1, P @ B.N), GREYDK, on=["trunk", "face"]); b.paint(lambda P: 0.55 * smoothstep(0.0, -0.1, P @ B.N), REDDK, on=["cuisse"]); b.paint(lambda P: 0.6 * np.exp(-(np.minimum(np.abs(X(P)[:, 0] - 318), np.abs(X(P)[:, 0] - 218)) / 13) ** 2 - ((X(P)[:, 1] - 350) / 15) ** 2) * (P @ B.N > 0.02), REDLT, on=["cuisse"]); b.paint(painted(B, [(258, 316), (282, 316), (282, 366), (270, 388), (260, 366)], ease=False), GREY, on=["cuisse", "trunk"])
    tree = b.skin(0.0066, 4); Z.seams(k, tree, [[(258, 196), (256, 250), (256, 320), (262, 372)], [(280, 200), (280, 250), (279, 320), (276, 366)]], 0, "body", 0.0019)
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.03); EYE = [(-1.0, -0.35), (-0.4, 0.05), (0.3, 0.35), (1.0, 0.6), (0.9, -0.2), (0.4, -0.75), (-0.4, -0.8)]
    def look(u, v):
        c = np.tile(srgb("#F3F3F1"), (len(u), 1)); q = np.hypot((u + 0.05) / 0.3, (v + 0.12) / 0.55); c[q < 1] = srgb(INK); c[q < 0.35] = srgb("#8C9099"); return c
    L_.eyes(b, k, B, [(at(284, 178, 0.014), unit(*(B.N * 0.95 - B.E * 0.22 - np.array([0, 0, 0.12])))), (at(276, 178, 0.014), unit(*(-B.N * 0.62 - B.E * 0.78 - np.array([0, 0, 0.12]))))], (0.0265, 0.0145), EYE, look, GREY, rimwide=1.18, cut=(0.12, 0.5), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    bisharp(*args())
