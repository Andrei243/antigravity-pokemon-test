# Gigantamax Kingler sculpted again from nothing, from its two pictures: a crab grown grey and barnacled, foam pouring from
# its mouth in a beard, one claw small on a long arm and the other a tower that hangs open over all the rest.
#   blender --background --factory-startup --python sculpts/kinglergmax.py -- <the export's Kingler-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, GREYLT, GREYDK, BROWN, BROWNDK, ORANGE, ORANGEDK, CREAM, CREAMDK, WHITE, SHADE, PINK, CLOUD, INK = "#7A7A78", "#9C9C98", "#54544F", "#6A3418", "#46210E", "#E07E32", "#B4581C", "#EAE0C8", "#C4B698", "#FBFBFA", "#D6D2DA", "#F06A98", "#E22A5C", "#17131A"
B = L_.Short(300, 550, 0.0017, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def kinglergmax(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=MAIN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0]; P2 = lambda O, soft=1.2: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)))
    def plate(n, O, z, bone, col, th=0.012, m="metal", lean=None):
        """A plate in the picture's plane, thick in its middle; z a depth, or a rule of X and Y."""
        O = np.array(O, float); c = O.mean(0); d = z if callable(z) else (lambda x, y: z); R = []
        for f, e in ((1.0, 0.0022), (0.55, th)):
            for x, y in c + (O - c) * f: R += [np.array(at(x, y, d(x, y))) + N * e, np.array(at(x, y, d(x, y))) - N * e]
        J(n, hull(R, merge=4), bone, col, m)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    def flat(n, L, R, bone, col, f=0.35, m="metal", sg=18):
        P = [at(*p) for p in L]; S = np.array(C.spline(P, per=14)); V, F = tube(P, [r * Q for r in R], seg=sg, per=9); V = np.array(V); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = (V - S[i]) @ N; J(n, (V - np.outer(o * (1 - f), N), F), bone, col, m)
    LIM = lambda n, L, R, bone, c=None, sg=26: A(n, T(L, R, sg), bone, *(() if c is None else (c,)))
    saw = lambda P, w=12, p=20, i=0: w * np.abs(((X(P)[:, i] / p) % 1) * 2 - 1); front = lambda f, z=0.0: (lambda P: f(P) * (P @ N > z)); above = lambda y, k=0.0, x0=0.0, soft=1.5: (lambda P: smoothstep(soft, -soft, X(P)[:, 1] - y - k * (X(P)[:, 0] - x0) - saw(P)))
    H_ = lambda n, P, bone="body", c=MAIN, m=3, s="shell": J(n, hull([np.array(at(*p)) for p in P], merge=m), bone, c, s); kx = float(np.linalg.norm(np.array(at(1, 0, 0)) - np.array(at(0, 0, 0)))); sheet = lambda n, P, th, c, bone="body", z=0.0, s="shell": J(n, slab([(x * kx, (-y) * Q) for x, y in P], np.array(at(0, 0, z)), B.E, UP, th), bone, c, s)
    def edged(n, P, z, bone="body", c=None, r=None, th=0.012, inset=5):          # a plate with a rim of gold
        c = c or MAIN; r = r or GOLD; m_ = np.mean(np.array(P, float), 0); sheet(n + "r", P, th, r, bone, z); sheet(n, [tuple(m_ + (np.array(p) - m_) * max(0.2, 1 - inset / max(1, np.linalg.norm(np.array(p) - m_)))) for p in P], th * 1.7, c, bone, z)
    def puffs(n, P, bone="body", r0=9.0):              # the red cloud of a giant: a chain of puffs from large to small
        L = np.array(C.spline([tuple(p) for p in P], per=4)); [J(f"{n}{i}", ell(at(p[0] + 0.30 * r0 * math.sin(i * 2.3), p[1] + 0.34 * r0 * math.cos(i * 1.9), p[2]), (r * Q, r * Q, r * Q), sub=3), bone, CLOUD, "skin") for i, p in enumerate(L[::1]) for r in (r0 * (1.12 - 0.80 * i / len(L)) * (1.0, 0.68, 0.86)[i % 3],)]
    A("body", ell(at(200, 350, 0.0), (76 * Q, 74 * Q, 50 * Q), sub=5), "body"); A("shoulder", ell(at(250, 310, -0.020), (52 * Q, 56 * Q, 50 * Q), sub=5), "body"); [A(f"barn{i}", ell(at(x, y, z), (r * Q,) * 3, sub=4), "body") for i, (x, y, z, r) in enumerate(((146, 330, 0.050, 22), (170, 318, 0.080, 20), (216, 308, 0.090, 22), (246, 330, 0.080, 20), (186, 304, -0.040, 24), (230, 288, 0.030, 24)))]
    # foam: a beard of bubbles and two moustaches
    import random; rn = random.Random(5)
    for i in range(46): t = (i / 45.0) ** 0.8; y = 384 + 150 * t; w = 62 * (1 - t) ** 0.75 + 5; a = rn.uniform(0, 2 * math.pi); q = math.sqrt(rn.uniform(0.2, 1.0)); r = 20 * (1 - 0.55 * t) * rn.uniform(0.85, 1.2); A(f"foam{i}", ell(at(208 + w * q * math.cos(a), y, 0.030 + w * q * math.sin(a) * Q * 0.8), (r * Q,) * 3, sub=3), "body", WHITE)
    LIM("foamc", [(208, 384, 0.030), (208, 440, 0.030), (207, 500, 0.030), (207, 536, 0.030)], [58, 44, 22, 8], "body", WHITE)
    for i, L in enumerate((((124, 370), (146, 378), (168, 370)), ((188, 356), (214, 350), (240, 350), (262, 340)))): [A(f"mou{i}{j}", ell(at(x, y, 0.124 - 0.0000075 * (x - 204) ** 2), (13 * Q, 11 * Q, 9 * Q), sub=3), "body", WHITE) for j, (x, y) in enumerate(L)]
    [J(f"crown{i}", T([(x, y, 0.040), ((x + u_) / 2, (y + v) / 2, 0.042), (u_, v, 0.040)], [10, 7.5, 1], 7), "body", BROWN, "shell") for i, (x, y, u_, v) in enumerate(((164, 312, 152, 282), (180, 306, 172, 262), (200, 302, 198, 248), (220, 300, 226, 254)))]; J("tongue", ell(at(212, 292, 0.056), (15 * Q, 12 * Q, 10 * Q), sub=3), "body", PINK, "skin"); J("tongueb", ell(at(162, 322, 0.076), (11 * Q, 8 * Q, 7 * Q), sub=3), "body", PINK, "skin")
    # the great claw: a cowl of brown and orange over rows of teeth, and the white jaw it opens on
    LIM("claw", [(232, 90, 0.060), (292, 130, 0.070), (342, 190, 0.070), (362, 250, 0.060)], [80, 98, 88, 66], "armR", BROWN); LIM("clawh", [(362, 250, 0.060), (400, 236, 0.050), (440, 246, 0.040), (476, 250, 0.036)], [58, 40, 22, 1.5], "armR", ORANGE); LIM("clawl", [(330, 220, 0.080), (300, 276, 0.080), (346, 282, 0.076)], [62, 38, 46], "armR", ORANGE)
    fr = P2([(152, 168), (208, 92), (262, 76), (330, 104), (398, 190), (436, 240), (420, 300), (286, 306), (246, 240), (196, 190)], 2.4); b.paint(front(fr, 0.055), ORANGE, on=["claw", "clawl"])
    A("gum", ell(at(280, 168, 0.176), (76 * Q, 34 * Q, 46 * Q), rot=(0, 42, 0), sub=5), "armR", SHADE); [J(f"tooth{i}", ell(at(236 + 27 * i, 128 + 27 * i, 0.206 - 0.003 * abs(i - 1.5)), (42 * Q, 21 * Q, 20 * Q), rot=(0, -44, 0), sub=4), "armR", WHITE if i % 2 else "#EFE6EC", "shell") for i in range(4)]
    LIM("jaw", [(344, 286, 0.090), (330, 350, 0.090), (320, 420, 0.086), (310, 486, 0.080)], [64, 54, 34, 4], "armR", WHITE); [J(f"plate{i}", ell(at(316 - 3 * i, 300 + 34 * i, 0.190 - 0.010 * i), ((30 - 2 * i) * Q, 13 * Q, 15.5 * Q), sub=4), "armR", SHADE, "shell") for i in range(3)]; J("mark", T([(396, 312, 0.150), (386, 334, 0.156), (392, 350, 0.150), (380, 368, 0.146)], [5, 8, 7, 3], 10), "armR", ORANGE)
    J("cap", hull([np.array(at(x, y, 0.060 + z)) for x, y in ((190, 18), (280, 18), (300, 34), (176, 34)) for z in (-0.060, 0.060)], merge=3), "armR", GREYDK, "shell"); LIM("root", [(300, 280, -0.010), (330, 250, 0.020)], [40, 40], "armR")
    # the small claw on its long arm
    LIM("armL", [(136, 362, 0.0), (84, 360, 0.0), (52, 336, 0.0), (44, 300, 0.0), (66, 272, 0.0), (80, 262, 0.0)], [18, 14, 14, 13, 12, 13], "armL", GREYDK); A("nip", ell(at(94, 232, 0.0), (32 * Q, 28 * Q, 36 * Q), sub=5), "armL", BROWN); A("nipo", ell(at(96, 246, 0.020), (22 * Q, 22 * Q, 22 * Q), sub=4), "armL", ORANGE); J("nipm", ell(at(90, 230, 0.044), (15 * Q, 8 * Q, 12 * Q), rot=(0, 20, 0), sub=4), "armL", GREYLT, "shell")
    [J(f"thornL{i}", T([(x, y, 0.004), (u_, v, 0.004)], [6, 0.9], 8), "armL", GREYDK, "shell") for i, (x, y, u_, v) in enumerate(((110, 352, 106, 336), (72, 362, 60, 374), (42, 330, 28, 332), (34, 300, 24, 292)))]
    LIM("back", [(396, 210, -0.080), (440, 176, -0.100), (486, 152, -0.110)], [27, 25, 29], "body", GREYDK); [J(f"thornB{i}", T([(x, y, -0.090), (u_, v, -0.090)], [9, 0.9], 8), "body", GREYDK, "shell") for i, (x, y, u_, v) in enumerate(((420, 172, 414, 144), (450, 196, 462, 222), (470, 136, 470, 118)))]
    # the legs: cream, jointed, tipped in orange
    for n, bn, L, R, tip in (("a", "legL", [(140, 382, 0.040), (92, 396, 0.070), (56, 402, 0.080), (46, 446, 0.084), (42, 478, 0.084)], [12, 11, 14, 12, 15], (56, 524)), ("b", "legL", [(160, 400, -0.060), (146, 440, -0.070), (152, 470, -0.070)], [11, 9, 11], (158, 500)), ("c", "legR", [(356, 390, -0.030), (378, 420, -0.030), (380, 462, -0.030), (382, 480, -0.030)], [14, 14, 11, 14], (384, 512)), ("d", "legR", [(436, 270, -0.020), (446, 330, 0.0), (474, 380, 0.010), (500, 420, 0.014)], [20, 25, 22, 26], (502, 540))):
        LIM("leg" + n, L, R, bn, CREAM if n != "b" else GREYDK); e = L[-1]; J("tip" + n, T([(e[0], e[1] - 4, e[2]), ((e[0] + tip[0]) / 2 + (8 if n == "d" else 0), (e[1] + tip[1]) / 2, e[2] + 0.004), (tip[0], tip[1], e[2] + 0.002)], [R[-1] * 0.95, R[-1] * 0.72, 0.9], 14), bn, ORANGE if n != "b" else BROWNDK, "shell")
        for j, (p, r) in enumerate(zip(L[1:-1], R[1:-1])): A(f"kn{n}{j}", ell(at(*p), (r * 1.25 * Q,) * 3, sub=4), bn, CREAM if n != "b" else GREYDK)
    puffs("cla", [(192, 216, 0.060), (160, 220, 0.066), (142, 238, 0.070), (142, 256, 0.070)][::-1], r0=9); puffs("clb", [(222, 224, 0.060), (216, 264, 0.070), (196, 272, 0.076)], r0=11)
    b.paint(lambda P: 0.5 * smoothstep(0.0, -0.12, P @ N), BROWNDK, on=["claw"]); b.build(voxel=0.0076, smooth=4, band=0.003, wband=0.036)
    EYE = [(math.cos(t), 0.8 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]
    def look(u_, v): c = np.tile(srgb(INK), (len(u_), 1)); c[np.hypot(u_ + 0.25, v - 0.3) < 0.24] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(158, 344, 0.0), N * 0.95 - E * 0.26), (at(232, 334, 0.0), N * 0.95 + E * 0.10)], (0.0175, 0.0150), EYE, look, GREYLT, rimwide=1.2, cut=(0.12, 0.35), shut=1.0, lw=0.28); k.export(out)


if __name__ == "__main__":
    kinglergmax(*args())
