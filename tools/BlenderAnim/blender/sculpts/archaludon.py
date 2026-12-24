# Archaludon (No. 1018) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/archaludon.py -- <the export's Archaludon.glb> <out.glb>
# From its two pictures: a suspension bridge that walks. Four white pylons for its arms and legs, a deck of dark blue steel standing on end for a
# body with its braces and red stripes, two masts tipped in warning red, and somewhere up in the girders one yellow eye. In
# the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
STEEL, STEELLT, STEELDK, NAVY, NAVYLT, NAVYDK, RED, REDLT, GOLD, GOLDLT, EYE_, INK = "#D8D6E2", "#F6F4FA", "#9C9AB2", "#1E3A6C", "#3C609C", "#122446", "#CC5048", "#EC8A80", "#E8BE4C", "#F8E098", "#F2C838", "#17131A"
B = L_.Short(280, 548, 0.00184, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def archaludon(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=NAVY: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    P3 = lambda G: [np.array(at(*p)) for p in G]; W3 = (STEEL, STEELLT, STEELDK); N3 = (NAVY, NAVYLT, NAVYDK); G3 = (GOLD, GOLDLT, "#B08A24"); R3 = (RED, REDLT, "#8A2C28"); S = lambda n, G, bone, c, mg=2: stone(b, n, P3(G), bone, *c, mg, "metal")
    # the deck: a front of navy bent in three lengths, a white hull behind it
    Lf = [(238, 146), (183, 304), (190, 364), (244, 472)]; Rt = [(298, 148), (270, 306), (284, 372), (334, 482)]
    for i in range(3):
        q = [Lf[i], Rt[i], Rt[i + 1], Lf[i + 1]]; S(f"deck{i}", [(x, y, 0.10) for x, y in q] + [(x + 24, y - 6, 0.045) for x, y in q], "body", N3, 1); S(f"hull{i}", [(x + 30, y - 6 + (4 if j < 2 else -4), 0.046) for j, (x, y) in enumerate(q)] + [(x + 98, y - 14 + (4 if j < 2 else -10), -0.13) for j, (x, y) in enumerate(q)], "body", W3, 1)
    F_ = lambda s, t: (lambda i, f: tuple(np.array(Lf[i]) * (1 - s) * (1 - f) + np.array(Rt[i]) * s * (1 - f) + np.array(Lf[i + 1]) * (1 - s) * f + np.array(Rt[i + 1]) * s * f))(min(2, int(t)), t - min(2, int(t))); mark = lambda n, G, c: J(n, hull([np.array(at(*F_(s, t), z)) for s, t in G for z in (0.094, 0.1035)], merge=1), "body", c, "metal")
    for i, t in enumerate((0.10, 0.56)): u = 0.36; mark(f"brt{i}", [(0.20, t), (0.80, t), (0.5, t + u * 0.42)], STEELLT); mark(f"brb{i}", [(0.20, t + u), (0.80, t + u), (0.5, t + u * 0.58)], STEELLT); mark(f"brl{i}", [(0.14, t + 0.05), (0.14, t + u - 0.05), (0.42, t + u / 2)], STEELLT); mark(f"brr{i}", [(0.86, t + 0.05), (0.86, t + u - 0.05), (0.58, t + u / 2)], STEELLT)
    for j, s in enumerate((0.26, 0.60)): mark(f"stra{j}", [(s, 1.18), (s + 0.17, 1.18), (s + 0.085, 1.02), (s, 1.98), (s + 0.17, 1.98)], RED); mark(f"strb{j}", [(s, 2.02), (s + 0.17, 2.02), (s, 2.90), (s + 0.17, 2.90)], RED)
    # masts, the back of the head with its boom
    S("mastR", [(292, 150, 0.09), (322, 150, 0.075), (292, 150, 0.045), (322, 150, 0.035), (318, 48, 0.085), (342, 48, 0.075), (318, 48, 0.05), (342, 48, 0.04)], "head", N3); S("mastRt", [(318, 48, 0.085), (342, 48, 0.075), (318, 48, 0.05), (342, 48, 0.04), (332, 12, 0.062)], "head", R3); S("mastL", [(236, 148, 0.02), (256, 148, 0.02), (236, 148, -0.02), (256, 148, -0.02), (252, 58, 0.015), (266, 58, 0.015), (252, 58, -0.015), (266, 58, -0.015)], "head", N3); S("mastLt", [(252, 58, 0.015), (266, 58, 0.015), (252, 58, -0.015), (266, 58, -0.015), (270, 22, 0.0)], "head", R3)
    S("crown", [(288, 98, 0.03), (322, 96, 0.02), (288, 98, -0.06), (322, 96, -0.06), (366, 160, -0.01), (366, 160, -0.08), (296, 178, 0.035), (356, 188, 0.0), (296, 178, -0.08), (356, 188, -0.09)], "head", W3); S("boom", [(352, 150, -0.02), (362, 186, -0.02), (352, 150, -0.07), (362, 186, -0.07), (374, 174, -0.03), (376, 186, -0.03), (374, 174, -0.06), (376, 186, -0.06)], "head", W3); S("boomt", [(372, 172, -0.03), (374, 187, -0.03), (372, 172, -0.06), (374, 187, -0.06), (394, 186, -0.045)], "head", G3)
    A("skull", ell(at(276, 134, 0.028), (31 * Q, 22 * Q, 25 * Q), sub=5), "head", STEEL); S("visor", [(236, 108, 0.05), (290, 100, 0.06), (236, 108, 0.0), (290, 100, 0.0), (240, 140, 0.055), (262, 122, 0.075), (288, 118, 0.072), (250, 168, 0.045), (240, 140, 0.005), (250, 168, 0.005)], "head", N3); S("chin", [(268, 146, 0.066), (296, 144, 0.062), (272, 160, 0.060), (294, 158, 0.056), (268, 146, 0.0), (296, 144, 0.0), (280, 164, 0.03)], "head", R3)
    # the pylons for arms, each on its ring
    S("ringR", [(290, 246, 0.055), (352, 242, 0.075), (290, 272, 0.055), (352, 272, 0.08), (290, 246, -0.02), (352, 242, 0.0), (290, 272, -0.02), (352, 272, 0.0)], "armR", W3); S("ringL", [(160, 256, 0.02), (212, 246, 0.02), (160, 284, 0.02), (212, 272, 0.02), (160, 256, -0.04), (212, 246, -0.04), (160, 284, -0.04), (212, 272, -0.04)], "armL", W3)
    for t, tip, a, sh, bot, d, bn in (("R", (470, 52), [(454, 82), (476, 84)], [(352, 232), (420, 236)], [(298, 316), (384, 368), (300, 346), (372, 402)], 0.105, "armR"), ("L", (180, 88), [(170, 110), (188, 112)], [(142, 240), (178, 252)], [(88, 324), (178, 360), (86, 346), (160, 388)], -0.02, "armL")):
        S("pyl" + t, [(x, y, d + z) for x, y in a for z in (0.014, -0.014)] + [(x, y, d + z) for x, y in sh for z in (0.040, -0.040)], bn, W3, 1); S("cap" + t, [(x, y, d + z) for x, y in a for z in (0.014, -0.014)] + [(tip[0], tip[1], d)], bn, G3, 1); S("pil" + t, [(x, y, d + z) for x, y in sh for z in (0.040, -0.040)] + [(bot[0][0], bot[0][1], d + 0.052), (bot[1][0], bot[1][1], d + 0.052), (bot[0][0], bot[0][1], d - 0.05), (bot[1][0], bot[1][1], d - 0.05)], bn, W3, 1)
        lx, rx = bot[0][0], bot[1][0]; w_ = rx - lx; f_ = lambda s, dy: (lx + w_ * s, bot[0][1] + (bot[1][1] - bot[0][1]) * s + dy); [S(f"foot{t}{i}", [(*f_(s, 0), d + z) for s in (s0, s1) for z in (0.050, -0.048)] + [(*f_(s, 30), d + z) for s in (s0, s1) for z in (0.046, -0.044)], bn, N3, 1) for i, (s0, s1) in enumerate(((0.02, 0.40), (0.56, 0.98)))]
    # legs, tail
    for t, x0, x1, y0, y1, d, bn in (("a", 342, 398, 384, 544, 0.085, "legR"), ("b", 186, 232, 378, 526, 0.055, "legL"), ("c", 386, 420, 390, 536, -0.075, "hindR"), ("d", 246, 272, 440, 518, -0.09, "hindL")): sp = 22 if t in "ab" else 8; S("leg" + t, [(x, y0, d + z) for x in (x0, x1) for z in (0.034, -0.034)] + [(x0 - sp, y1, d + 0.046), (x1 + sp, y1 - 6, d + 0.046), (x0 - sp, y1, d - 0.042), (x1 + sp, y1 - 6, d - 0.042)], bn, W3, 1); m_ = (x0 + x1) / 2; J("cleft" + t, hull(P3([(m_ - 12, y1 + 1, d + 0.040), (m_ + 10, y1 - 1, d + 0.040), (m_ - 2, y1 - 40, d + 0.036), (m_ - 12, y1 + 1, d + 0.050), (m_ + 10, y1 - 1, d + 0.050), (m_ - 2, y1 - 40, d + 0.0445)]), merge=1), bn, NAVY, "metal")
    S("tail", [(360, 376, -0.05), (360, 420, -0.05), (360, 376, -0.13), (360, 420, -0.13), (440, 332, -0.07), (476, 394, -0.075), (440, 332, -0.13), (476, 394, -0.125), (412, 432, -0.07), (412, 432, -0.13)], "tail", W3); S("keel", [(376, 434, -0.055), (478, 392, -0.065), (376, 434, -0.13), (478, 392, -0.13), (384, 452, -0.065), (476, 406, -0.075), (384, 452, -0.12), (476, 406, -0.12)], "tail", N3); S("stern", [(434, 344, -0.08), (474, 392, -0.08), (434, 344, -0.12), (474, 392, -0.12), (446, 306, -0.09), (462, 304, -0.09), (446, 306, -0.11), (462, 304, -0.11)], "tail", W3); S("sternt", [(446, 306, -0.09), (462, 304, -0.09), (446, 306, -0.11), (462, 304, -0.11), (453, 276, -0.10)], "tail", G3)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.build(voxel=0.0050, smooth=3, band=0.0028, wband=0.030)
    EYE = [(-0.95, -0.55), (-0.85, 0.35), (0.95, 0.75), (0.95, -0.60)]
    def look(u, v):
        q = np.hypot(u + 0.05, v + 0.02); c = np.tile(srgb(EYE_), (len(u), 1)); c[(q < 0.52) & (q > 0.36)] = srgb(INK); c[q < 0.18] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(282, 134, 0.02), N * 0.98 + E * 0.1), (at(270, 134, 0.02), -N * 0.98 - E * 0.1)], (0.024, 0.021), EYE, look, STEELDK, rimwide=1.1, cut=(0.2, 0.25), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    archaludon(*args())
