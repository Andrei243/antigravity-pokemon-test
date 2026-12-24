# Mega Chesnaught sculpted again from nothing, from its two pictures: a crouched knight under two great white half shells
# with spikes and green spots, a gold mask of three points over a white beard, green gauntlets, gold claws and a red mane
# of a tail.
#   blender --background --factory-startup --python sculpts/chesnaughtmega.py -- <the export's Chesnaught-Mega.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, SHADE, GROOVE, GREEN, GREENDK, RED, REDDK, GOLD, GOLDDK, INK = "#F0EFE8", "#C6C6BC", "#A3A39A", "#4A8426", "#2F5A18", "#A02036", "#701022", "#F0C234", "#B48A1C", "#17131A"
B = L_.Short(290, 548, 0.0017, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def chesnaughtmega(src, out):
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
    cone = lambda n, a, z, r, bone, c=MAIN: J(n, T([a, tuple((np.array(a) + np.array(z)) / 2), z], [r, r * 0.55, 1.0], 26), bone, c, "shell")
    A("core", ell(at(290, 330, 0.0), (92 * Q, 84 * Q, 88 * Q), sub=5)); A("hump", ell(at(300, 236, -0.02), (104 * Q, 96 * Q, 76 * Q), sub=5)); A("hips", ell(at(330, 400, 0.0), (76 * Q, 70 * Q, 56 * Q), sub=5))
    def half(n, c, O, r, spots):
        c = np.array(c); O = unit(*O); J(n, lathe(c, O, [(0, -58 * Q), (r * 0.92 * Q, -58 * Q), (r * Q, -34 * Q), (r * 1.03 * Q, -8 * Q), (r * 0.94 * Q, 20 * Q), (r * 0.74 * Q, 38 * Q), (r * 0.72 * Q, 36 * Q), (r * 0.70 * Q, 40 * Q), (r * 0.36 * Q, 54 * Q), (r * 0.34 * Q, 52 * Q), (r * 0.32 * Q, 56 * Q), (0, 60 * Q)], seg=56), "body", MAIN, "shell"); u = unit(*np.cross(UP, O)); w = np.cross(O, u); from sculptkit import loop
        for i, (k_, h) in enumerate(((0.725, 38.5), (0.345, 54))): J(f"{n}g{i}", loop([c + (u * math.cos(t) + w * math.sin(t)) * r * k_ * Q + O * h * Q for t in np.linspace(0, 2 * math.pi, 49)[:-1]], 1.8 * Q, seg=6, per=1), "body", GROOVE, "shell")
        J(n + "boss", tube([c + O * 52 * Q, c + O * 74 * Q, c + O * 100 * Q], [22 * Q, 13 * Q, 1.0 * Q], seg=26, per=6), "body", MAIN, "shell")
        for i, (a, s) in enumerate(spots): d = u * math.cos(a) + w * math.sin(a); p = c + d * r * 0.95 * Q + O * 6 * Q; o = unit(*(d * 0.9 + O * 0.5)); J(f"{n}s{i}", lathe(p - o * 6 * Q, o, [(0, 0), (s * Q, 0), (s * 0.9 * Q, 13 * Q), (0, 17 * Q)], seg=28), "body", GREEN, "shell")
    half("shellN", at(384, 252, 0.052), N * 0.84 + E * 0.52 + UP * 0.10, 116, ((2.6, 24), (1.35, 22), (4.4, 22), (0.2, 16))); half("shellF", at(232, 232, -0.080), -N * 0.86 - E * 0.30 + UP * 0.30, 106, ((0.6, 24), (2.2, 22), (3.6, 20)))
    cone("spikeN", (276, 304, 0.120), (206, 392, 0.170), 37, "body"); cone("spikeF", (186, 214, -0.030), (14, 292, -0.080), 34, "body"); cone("spikeB", (412, 196, -0.030), (486, 134, -0.060), 34, "body"); cone("spikeB2", (300, 178, -0.120), (330, 110, -0.170), 30, "body"); J("shoulderN", ell(at(300, 296, 0.092), (46 * Q, 40 * Q, 40 * Q), sub=4), "body", MAIN, "shell"); J("shoulderF", ell(at(210, 214, -0.030), (44 * Q, 38 * Q, 34 * Q), sub=4), "body", MAIN, "shell")
    # the head in its red arch: the mask, the beard
    F_ = unit(*(N * 0.80 - E * 0.52 - UP * 0.10)); u = unit(*np.cross(UP, F_)); w = np.cross(F_, u); u = u if u @ E > 0 else -u; hc = np.array(at(178, 312, 0.096)); from sculptkit import loop
    A("neck", T([(236, 312, 0.040), (190, 312, 0.080)], [62, 48], 32), "head"); A("head", ell(hc, (42 * Q, 42 * Q, 42 * Q), sub=5), "head"); P3 = lambda x, y, z: hc + (u * x + w * y + F_ * z) * Q
    J("arch", tube([P3(62 * math.cos(t), 6 + 60 * math.sin(t), -2) for t in np.linspace(-0.55, math.pi + 0.55, 28)], [15 * Q] * 28, seg=18, per=2), "head", RED, "shell"); J("archin", tube([P3(50 * math.cos(t), 6 + 48 * math.sin(t), 4) for t in np.linspace(-0.4, math.pi + 0.4, 28)], [7 * Q] * 28, seg=14, per=2), "head", REDDK, "shell")
    for i, (x, y, z) in enumerate(((0, 66, 34), (-32, 40, 34), (32, 40, 34))): J(f"mask{i}", hull([P3(*p) for p in ((x * 0.35 - 15, 4, 40), (x * 0.35 + 15, 4, 40), (x * 0.35 - 13, 4, 30), (x * 0.35 + 13, 4, 30), (x, y, z), (x * 0.7, y * 0.55, 45), (x * 0.4, 6, 48))], merge=3), "head", GOLD, "metal")
    J("maskb", hull([P3(*p) for p in ((-27, 12, 36), (27, 12, 36), (-20, -6, 38), (20, -6, 38), (0, -12, 48), (-12, 12, 47), (12, 12, 47), (0, 22, 46), (-20, 6, 28), (20, 6, 28))], merge=4), "head", GOLD, "metal"); J("nose", ell(P3(0, -14, 46), (9 * Q, 8 * Q, 6 * Q), sub=3), "head", RED)
    for i, x in enumerate((-13, 0, 13)): J(f"slit{i}", tube([P3(x * 0.7, 6, 47.5), P3(x * 1.0, 20, 47.5), P3(x * 1.35, 34, 43)], [1.2 * Q, 4.2 * Q, 0.7 * Q], seg=12, per=5), "head", INK)
    for i in range(13): t = math.radians(196 + 148 * i / 12); r = (34, 38)[i % 2]; J(f"beard{i}", tube([P3(r * 0.5 * math.cos(t), -4 + r * 0.6 * math.sin(t), 30), P3(r * 1.05 * math.cos(t), -6 + r * 1.1 * math.sin(t), 28), P3(r * 1.75 * math.cos(t), -4 + r * 1.75 * math.sin(t), 14)], [14 * Q, 13 * Q, 0.9 * Q], seg=14, per=6), "head", "#FAFAF8", "fur")
    # arms: the far one held up, the near one a green gauntlet
    LIM("armF", [(214, 338, 0.010), (150, 350, 0.050), (96, 362, 0.090), (72, 378, 0.110)], [26, 25, 29, 28], "armL"); J("vamb", T([(158, 334, 0.050), (110, 334, 0.082), (66, 346, 0.106), (40, 366, 0.118)], [10, 24, 25, 3], 22), "armL", GREEN, "shell"); [cone(f"thornF{i}", a, z, 13, "armL", GREEN) for i, (a, z) in enumerate((((60, 346, 0.108), (14, 336, 0.120)), ((92, 332, 0.092), (76, 292, 0.094)), ((128, 338, 0.072), (112, 296, 0.060))))]
    for i, (x, y, z) in enumerate(((52, 374, 0.150), (72, 392, 0.158), (56, 402, 0.150), (88, 376, 0.156))): J(f"clawF{i}", T([(76, 382, 0.124), (x + 4, y, z - 0.008), (x - 14, y + 10, z)], [11, 11, 5], 14), "armL", GOLD, "shell")
    LIM("armN", [(326, 360, 0.090), (344, 398, 0.124), (318, 436, 0.146)], [32, 30, 32], "armR", GREEN); J("gaunt", T([(372, 380, 0.126), (340, 420, 0.150), (298, 456, 0.164), (260, 476, 0.166)], [16, 40, 47, 24], 28), "armR", GREEN, "shell"); cone("thornN", (300, 440, 0.206), (330, 392, 0.236), 15, "armR", GREENDK); [J(f"clawN{i}", T([(262, 466, 0.166), (x + 10, y, z), (x - 6, y + 6, z + 0.006)], [12, 12, 5], 14), "armR", GOLD, "shell") for i, (x, y, z) in enumerate(((240, 446, 0.180), (232, 472, 0.186), (246, 496, 0.180)))]
    # legs in bands, gold toes
    for t, L, R, bn in (("N", [(388, 408, 0.040), (416, 446, 0.058), (414, 496, 0.062), (408, 520, 0.064)], [50, 43, 39, 41], "legR"), ("F", [(246, 408, 0.010), (196, 440, 0.030), (148, 480, 0.050), (124, 512, 0.056)], [48, 41, 36, 38], "legL")):
        LIM("leg" + t, L, R, bn); x, y, d = L[-1]; x -= 8; A("foot" + t, ell(at(x, y + 8, d + 0.014), (44 * Q, 44 * Q, 20 * Q), sub=4), bn); [J(f"toe{t}{i}", T([(x + i * 24, y + 6, d + 0.056 - 0.010 * abs(i)), (x + i * 28, y + 12, d + 0.086 - 0.014 * abs(i)), (x + i * 31, y + 24, d + 0.100 - 0.016 * abs(i))], [13, 12, 2], 16), bn, GOLD, "shell") for i in (-1, 0, 1)]
    for i, (L, r) in enumerate((([(380, 390, -0.070), (430, 420, -0.090), (456, 486, -0.100), (546, 464, -0.110)], 38), ([(370, 400, -0.070), (410, 450, -0.090), (440, 510, -0.100), (510, 506, -0.104)], 34), ([(390, 360, -0.080), (440, 380, -0.100), (476, 430, -0.110), (520, 440, -0.112)], 30), ([(360, 410, -0.070), (330, 460, -0.080), (300, 490, -0.080)], 26))): J(f"mane{i}", T(L, [r * 0.8] + [r] * (len(L) - 2) + [1], 22), "body", RED if i % 2 == 0 else REDDK, "fur")
    J("tail", T([(400, 380, -0.110), (450, 390, -0.130), (490, 374, -0.140), (508, 340, -0.146)], [20, 18, 14, 1], 20), "body", MAIN, "shell"); J("tailg", T([(430, 376, -0.126), (478, 368, -0.142), (508, 338, -0.148)], [4, 11, 1], 16), "body", GREEN, "shell")
    for i, (x, y, u_, v, z, r, c_) in enumerate(((220, 372, 206, 416, 0.110, 22, GREEN), (246, 380, 244, 426, 0.124, 24, GREEN), (274, 372, 284, 414, 0.126, 22, GREENDK), (250, 366, 262, 404, 0.136, 16, "#FAFAF8"), (280, 372, 306, 402, 0.120, 16, "#FAFAF8"))): tuft(f"chest{i}", x, y, u_, v, z, r, "body", c_)
    ring = lambda P, n0, n1, on: b.paint(lambda P: 0.9 * smoothstep(2.4, 1.2, np.minimum(np.abs(X(P)[:, 1] - n0), np.abs(X(P)[:, 1] - n1))), GROOVE, on=on); ring(None, 446, 482, ["legN"]); ring(None, 452, 486, ["legF"]); b.paint(lambda P: 0.4 * smoothstep(0.0, -0.10, P @ N), SHADE)
    b.build(voxel=0.0076, smooth=4, band=0.003, wband=0.036)
    EYE = [(-1.0, -0.3), (-0.4, 0.2), (0.4, 0.5), (1.0, 0.6), (0.8, -0.2), (0.2, -0.7), (-0.5, -0.7)]
    def look(u_, v):
        c = np.tile(srgb("#FAFAF8"), (len(u_), 1)); c[np.hypot(u_ / 0.36, (v + 0.05) / 0.55) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(hc + (u * 22 - w * 16) * Q, F_ * 0.94 + u * 0.32), (hc + (-u * 22 - w * 16) * Q, F_ * 0.94 - u * 0.32)], (0.0215, 0.016), EYE, look, "#D8D8D0", rimwide=1.25, cut=(0.12, 0.35), shut=1.0, lw=0.26); k.export(out)


if __name__ == "__main__":
    chesnaughtmega(*args())
