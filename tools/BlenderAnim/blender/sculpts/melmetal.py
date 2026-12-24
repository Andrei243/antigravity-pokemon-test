# Melmetal (No. 809) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/melmetal.py -- <the export's Melmetal.glb> <out.glb>
# From its two pictures: liquid metal that wears its nuts like armour. A gold nut for a head with an arch over one dark
# ball of an eye, a body of quicksilver that pools into two short legs shod in iron, a nut in its belly with a red wire;
# two enormous arms, each an iron nut at the shoulder, a run of bright metal, and a block of a nut for a fist, the near
# one larger than its body. Laid out in the picture's pixels on latias.py's foreshortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g
STEEL, STEELLT, STEELDK, IRON, IRONLT, IRONDK, GOLD, GOLDLT, GOLDDK, RED, INK = "#A9ADB6", "#ECEEF2", "#5C6068", "#4A4850", "#6E6C76", "#2C2A31", "#E8B84C", "#F8DC8C", "#A87A24", "#D0343A", "#1A191E"
B = L_.Short(278, 545, 0.0015, 0.69); Q = B.q; at = B.at; SUN = unit(-0.25, -0.5, 0.85)


def nut(k, name, c, axis, R, h, bore, bone, tones=(IRONDK, IRON, IRONLT), up=(0, 0, 1.0), turn=0.0, squash=(1.0, 1.0)):
    """An iron nut: a six-sided block of radius R (its corners) and height h along its axis, bevelled at its corners, with
    a round hole of radius bore through it (none: nought), each face toned by its light."""
    a = unit(*axis); x = unit(*(np.array(up) - a * (np.array(up) @ a))); y = np.cross(a, x); c = np.array(c); n = 36; ang = [turn + 2 * math.pi * i / n for i in range(n)]
    def rad(t, k_=1.0):
        u = (t - turn) % (math.pi / 3) - math.pi / 6; return R * k_ * min(math.cos(math.pi / 6) / math.cos(u), 0.965)
    prof = [(1.0, -0.40), (1.0, 0.40), (0.93, 0.5)]; rows = [[c + (x * math.cos(t) * squash[0] + y * math.sin(t) * squash[1]) * rad(t, m) + a * h * z for t in ang] for m, z in [(0.93, -0.5)] + prof]; inn = [[c + (x * math.cos(t) * squash[0] + y * math.sin(t) * squash[1]) * bore + a * h * z for t in ang] for z in (0.5, -0.5)]
    V, F, K = [], [], []
    if bore:
        rows += inn
    else:                                                                          # a solid one: each face one plate
        for q in (rows[-1], rows[0][::-1]):
            F.append(list(range(len(V), len(V) + n))); V += q
    for j in range(len(rows) - (0 if bore else 1)):
        A_, B_ = rows[j], rows[(j + 1) % len(rows)]
        for i in range(n):
            i2 = (i + 1) % n; f = [A_[i], A_[i2], B_[i2], B_[i]]; F.append(list(range(len(V), len(V) + 4))); V += f
    V, F = outward((np.array(V), F)); K = np.zeros((len(V), 3))
    for f in F:
        m = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); m = m / (np.linalg.norm(m) + 1e-12); K[f] = D.ramp([m @ SUN], [(-0.6, tones[0]), (0.15, tones[1]), (0.95, tones[2])])[0]
    k.bird.add(name, (V, F), None, bone, tint=np.clip(K, 0, 1), fuse=False, surface="metal")


def melmetal(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=STEEL: b.add(n, s, c, bone); UP = np.array([0, 0, 1.0]); E = unit(*B.E); N = B.N; GO = (GOLDDK, GOLD, GOLDLT)
    # the body: a waist that pools out into two legs, shod in iron
    A("waist", tube([at(262, 330, 0.0), at(262, 382, 0.0), at(266, 428, 0.0), at(268, 462, 0.0)], [50 * Q, 46 * Q, 66 * Q, 78 * Q], seg=40, per=8)); A("legL", tube([at(234, 456, 0.02), at(214, 486, 0.04), at(212, 516, 0.045)], [60 * Q, 52 * Q, 41 * Q], seg=32, per=8), "legL"); A("legR", tube([at(302, 452, 0.0), at(330, 476, 0.0), at(338, 500, 0.0)], [58 * Q, 49 * Q, 37 * Q], seg=32, per=8), "legR")
    nut(k, "shoeL", at(212, 530, 0.045), UP + N * 0.05, 47 * Q, 27 * Q, 0, "legL", up=E, turn=0.3); nut(k, "shoeR", at(340, 512, 0.0), UP, 42 * Q, 24 * Q, 0, "legR", up=E, turn=0.5)
    # the head: the gold nut, the pool of metal in it, the arch, the ball
    T_ = unit(*(UP + N * 0.24)); c = np.array(at(263, 318, 0.0)); nut(k, "crown", c, T_, 84 * Q, 72 * Q, 62 * Q, "head", GO, up=E, turn=0.25); A("pool", ell(c + T_ * 30 * Q, (62 * Q, 62 * Q, 22 * Q), sub=5), "head", STEELLT)
    nut(k, "arch", c + T_ * 60 * Q - N * 0.004, unit(*(N * 0.94 - E * 0.2 - UP * 0.12)), 46 * Q, 22 * Q, 29 * Q, "head", GO, up=UP, turn=math.pi / 6 + 0.02)
    # the near arm: the shoulder's nut, bright metal over the elbow, the great block of a fist
    nut(k, "shR", at(384, 280, 0.03), E * 0.82 + N * 0.55 + UP * 0.05, 72 * Q, 78 * Q, 50 * Q, "armR", up=UP, turn=0.18); A("stubR", tube([at(334, 300, 0.0), at(384, 280, 0.03), at(446, 302, 0.055)], [38 * Q, 50 * Q, 44 * Q], seg=30, per=8), "armR"); A("runR", tube([at(440, 300, 0.055), at(484, 340, 0.075), at(494, 402, 0.09), at(472, 448, 0.105)], [41 * Q, 42 * Q, 52 * Q, 50 * Q], seg=32, per=8), "armR")
    nut(k, "fistR", at(424, 432, 0.14), N * 0.72 - E * 0.55 + UP * 0.3, 85 * Q, 82 * Q, 0, "armR", up=UP + E * 0.18, turn=0.0, squash=(1.03, 0.74)); A("holdR", tube([at(480, 420, 0.1), at(440, 430, 0.12)], [54 * Q, 50 * Q], seg=28), "armR")
    # the far arm: the same, smaller, a nut round its wrist
    nut(k, "shL", at(170, 292, -0.02), -E * 0.85 + N * 0.45 + UP * 0.05, 62 * Q, 64 * Q, 42 * Q, "armL", up=UP, turn=0.1); A("stubL", tube([at(212, 306, 0.0), at(170, 294, -0.02), at(130, 322, -0.02)], [34 * Q, 42 * Q, 28 * Q], seg=28, per=8), "armL"); A("runL", tube([at(130, 322, -0.02), at(102, 356, -0.012), at(80, 398, 0.0), at(66, 430, 0.01)], [27 * Q, 24 * Q, 42 * Q, 47 * Q], seg=30, per=8), "armL")
    nut(k, "wristL", at(104, 354, -0.012), unit(*(np.array(at(84, 392, 0.0)) - np.array(at(122, 330, -0.02)))), 38 * Q, 30 * Q, 23 * Q, "armL", up=UP + E * 0.4); nut(k, "fistL", at(78, 462, 0.045), N * 0.7 + E * 0.35 - UP * 0.35, 58 * Q, 56 * Q, 0, "armL", up=UP, turn=0.25)
    # the nut in the belly and its wire
    nut(k, "navel", at(264, 402, 0.083), N * 0.97 + UP * 0.12, 32 * Q, 24 * Q, 17 * Q, "body", (STEELDK, "#8C9099", "#C4C8D0"), up=UP, turn=0.0); k.add("bolt", ell(at(264, 402, 0.07), (18 * Q, 18 * Q, 18 * Q), sub=4), STEELDK, "body", fuse=False, surface="metal"); k.add("wire", outward(tube([at(306, 412, 0.05), at(326, 404, 0.06), at(344, 392, 0.062)], [4 * Q, 6 * Q, 5.5 * Q], seg=14, per=5)), RED, "body", fuse=False, surface="plastic")
    # quicksilver: dark at its edges, broad bright lights
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.75 * smoothstep(0.02, -0.07, P @ B.N), STEELDK)
    for x, y, rx, ry in ((236, 446, 34, 20), (296, 440, 26, 15), (252, 362, 11, 24), (500, 380, 17, 30), (452, 312, 22, 11), (64, 404, 14, 24), (110, 338, 8, 12)):
        b.paint(lambda P, x=x, y=y, rx=rx, ry=ry: 0.95 * smoothstep(1.25, 0.75, np.hypot((X(P)[:, 0] - x) / rx, (X(P)[:, 1] - y) / ry)) * (P @ B.N > -0.01), STEELLT, on=["waist", "leg", "run", "stub", "hold"])
    b.paint(lambda P: 0.6 * smoothstep(480, 520, X(P)[:, 1]), STEELDK, on=["leg"])
    for x, y, w in ((316, 420, 7), (214, 420, 6), (538, 420, 8)):
        b.paint(lambda P, x=x, w=w: 0.6 * np.exp(-((X(P)[:, 0] - x - 0.12 * (X(P)[:, 1] - 420)) / w) ** 2) * (P @ B.N > 0), STEELDK, on=["waist", "leg", "run"])
    e = c + T_ * 53 * Q + N * 0.016; A("ball", ell(e, (17.5 * Q, 17.5 * Q, 17.5 * Q), sub=5), "head", INK)
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.04); C.share(ob, "armR", "body", 0.85); C.share(ob, "armL", "body", 0.85); f = unit(*(N * 0.95 - E * 0.18 + UP * 0.12))
    CIRC = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    def look(u, v):
        c = np.tile(srgb("#2A2930"), (len(u), 1)); r = np.hypot(u, v); c[r < 0.52] = srgb("#0C0C10"); c[np.hypot((u + 0.3) / 0.24, (v - 0.36) / 0.2) < 1] = srgb("#F4F4F8"); return c
    D.eyes5(b, k.name, [(e + f * 17.5 * Q, f)], (0.0215, 0.0215), CIRC, look, INK, "#D8DAE2", rim=INK, rimwide=1.03, cut=(0.12, 0.5), shut=1.0, lw=0.2); k.export(out)


if __name__ == "__main__":
    melmetal(*args())
