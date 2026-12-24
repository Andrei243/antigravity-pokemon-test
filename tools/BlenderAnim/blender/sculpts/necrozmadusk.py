# Dusk Mane Necrozma sculpted again from nothing, from its two pictures: the sun lion caught in black prisms, a mask over
# its face with two long feelers, a forearm of cut crystal thrown back along its flank and black mail on its forepaws.
#   blender --background --factory-startup --python sculpts/necrozmadusk.py -- <the export's Necrozma-Dusk.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, ring_band, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, CREAMLT, CREAMDK, GOLD, BLACK, PALE, CYAN, INK = "#F6EEDA", "#FFFBF0", "#D8CAA8", "#F0BC40", "#26282E", "#F6F2E2", "#58DCF0", "#0F1014"
B = L_.Short(290, 550, 0.0017, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def necrozmadusk(src, out):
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
    k.bird = b; NZ = sibling("necrozma"); NZ.B, NZ.at, NZ.Q = B, at, Q; cut = lambda n, P, bone="body", **kw: NZ.cut(k, n, P, bone, **kw); spike = lambda n, p, q, r, d, bone="body", e=None, **kw: NZ.spine(k, n, p, q, r, d, bone, e, **kw); claw = lambda n, L, R, d, bone: NZ.claw(k, n, L, R, d, bone); wire = lambda n, L, R, bone: NZ.bar(k, n, L, R, bone)
    def prism(n, P, z, th, bone, **kw):                     # a cut crystal from its outline: a ridge down the middle of each face
        m_ = np.mean(np.array(P, float), 0); cut(n, [(x, y, z) for x, y in P] + [(m_[0] + (x - m_[0]) * 0.45, m_[1] + (y - m_[1]) * 0.45, z + e * th) for x, y in P for e in (1, -1)], bone, merge=5, **kw)
    LIM("body", [(150, 300, 0.0), (216, 316, 0.0), (272, 330, 0.0), (310, 330, 0.0)], [66, 58, 50, 46], "body"); LIM("chest", [(120, 300, 0.010), (128, 350, 0.020)], [54, 46], "body"); A("head", ell(at(74, 246, 0.020), (42 * Q, 38 * Q, 38 * Q), sub=5), "head", BLACK)
    for n, bn, L, R in (("legN", "legR", [(158, 370, 0.070), (172, 430, 0.080), (166, 490, 0.084)], [40, 29, 25]), ("legF", "legL", [(116, 370, -0.050), (92, 420, -0.060), (66, 462, -0.056)], [36, 25, 21]), ("hindN", "hindR", [(304, 340, 0.040), (312, 390, 0.060), (292, 420, 0.060), (300, 456, 0.062)], [50, 34, 19, 18]), ("hindF", "hindL", [(256, 350, -0.050), (246, 400, -0.060), (228, 440, -0.060)], [40, 26, 18])): LIM(n, L, R, bn)
    for bn, x, y, d, r, n_ in (("legR", 164, 508, 0.092, 27, 4), ("legL", 52, 474, -0.050, 22, 3), ("hindR", 302, 466, 0.070, 20, 4), ("hindL", 222, 450, -0.054, 17, 3)): A("paw" + bn, ell(at(x, y, d), (r * 1.05 * Q, r * 1.05 * Q, r * 0.68 * Q), sub=4), bn, GOLD); [J(f"nail{bn}{i}", T([(x + (i - (n_ - 1) / 2) * r * 0.52, y + 2, d + r * 0.0015), (x - 3 + (i - (n_ - 1) / 2) * r * 0.56, y + r * 0.55, d + r * 0.0021), (x - 5 + (i - (n_ - 1) / 2) * r * 0.58, y + r * 1.2, d + r * 0.0021)], [r * 0.24, r * 0.24, 0.9], 10), bn, BLACK, "shell") for i in range(n_)]
    # the mane, cream and gold
    for i, (x, y, u_, v, d, r, c_) in enumerate(((120, 220, 208, 152, 0.030, 26, GOLD), (126, 226, 230, 172, 0.044, 28, CREAMLT), (130, 236, 284, 186, 0.054, 32, CREAMLT), (132, 252, 294, 220, 0.066, 34, CREAMLT), (134, 266, 296, 262, 0.074, 34, CREAMLT), (132, 278, 270, 290, 0.080, 31, CREAMLT), (124, 288, 226, 330, 0.084, 30, CREAMLT), (116, 292, 236, 432, 0.090, 27, CREAMLT), (108, 292, 190, 400, 0.086, 24, CREAMLT), (100, 292, 140, 392, 0.080, 24, CREAMLT), (90, 290, 96, 404, 0.060, 24, CREAMLT), (80, 286, 60, 352, 0.040, 20, CREAMLT), (112, 214, 160, 150, 0.0, 24, CREAMLT), (100, 212, 122, 160, -0.030, 22, CREAMLT), (120, 226, 226, 176, -0.040, 28, CREAMLT), (126, 246, 262, 220, -0.060, 30, CREAMLT), (126, 268, 240, 270, -0.074, 30, CREAMLT), (116, 286, 196, 340, -0.074, 28, CREAMLT), (102, 290, 140, 380, -0.060, 25, CREAMLT))): tuft(f"mane{i}", x, y, u_, v, d, r, "body" if i < 1 else "head", c_)
    for i, (L, z) in enumerate((([(110, 256), (156, 268), (190, 286)], 0.112), ([(104, 280), (136, 330), (160, 372)], 0.122), ([(112, 292), (170, 356), (214, 410)], 0.124), ([(92, 288), (96, 330), (98, 386)], 0.100), ([(116, 224), (160, 196), (196, 170)], 0.076), ([(126, 240), (186, 214), (240, 200)], 0.094), ([(64, 214), (62, 192), (70, 168)], 0.040))): flat(f"goldl{i}", [(x, y, z) for x, y in L], [6, 9, 0.9], "head", GOLD, 0.5, "fur")
    # the mask: a wedge of black glass, a window of every colour, two feelers
    prism("mask", [(10, 286), (34, 244), (60, 212), (92, 230), (104, 256), (88, 284), (44, 280)], 0.050, 0.032, "head"); W_ = [("#4A62D4", (38, 244)), ("#F2F2F6", (52, 242)), ("#E8483C", (68, 246)), ("#46B8E0", (48, 252)), ("#F4E45A", (60, 252))]; [J(f"win{i}", hull([np.array(at(x + a, y + c_, 0.086)) + N * h * Q for a, c_ in ((-7, 5), (7, 5), (0, -6)) for h in (-10, 5)], merge=1), "head", col) for i, (col, (x, y)) in enumerate(W_)]
    for n, L, d in (("feelL", [(24, 264), (22, 192), (24, 124), (34, 64)], 0.030), ("feelR", [(92, 268), (130, 206), (176, 124), (240, 54)], 0.074)): claw(n, L, [11, 11, 9, 0], d, "head")
    [spike(f"chin{i}", p, q, 9, d, "head") for i, (p, q, d) in enumerate((((54, 280), (42, 328), 0.050), ((68, 282), (66, 340), 0.060), ((82, 282), (80, 322), 0.066)))]
    # the crystal arms, one behind the crown, one thrown back
    prism("foreF", [(56, 210), (60, 182), (90, 168), (134, 166), (146, 190), (128, 212)], -0.070, 0.030, "body"); cut("bladeF", [(78, 184, -0.030), (128, 184, -0.034), (100, 170, -0.040), (100, 180, -0.020), (100, 182, -0.060)], "body", merge=2, tones=("#C8C4B4", PALE, "#FFFFFF")); [spike(f"clawF{i}", p, q, 11, -0.070, "body") for i, (p, q) in enumerate((((68, 186), (64, 150)), ((92, 176), (96, 146)), ((116, 176), (132, 144)), ((136, 186), (148, 162))))]
    prism("foreN", [(244, 246), (312, 204), (398, 188), (438, 238), (430, 282), (270, 282)], 0.100, 0.046, "body"); cut("bladeN", [(302, 214, 0.142), (326, 186, 0.132), (396, 184, 0.134), (392, 214, 0.146), (352, 198, 0.156), (350, 200, 0.110)], "body", merge=2, tones=("#C8C4B4", PALE, "#FFFFFF")); claw("clawN0", [(400, 200), (398, 176), (406, 148)], [15, 14, 0], 0.100, "body"); claw("clawN1", [(424, 214), (456, 176), (500, 158)], [18, 17, 0], 0.086, "body"); claw("clawN2", [(420, 232), (480, 194), (550, 172)], [22, 20, 0], 0.112, "body")
    for i, (p, q, r, d, e) in enumerate((((236, 260), (326, 184), 20, 0.090, 0.080), ((210, 296), (264, 276), 16, 0.104, 0.104))): spike(f"thorn{i}", p, q, r, d, "body", e)
    prism("haunch", [(176, 342), (244, 288), (296, 290), (322, 330), (290, 394), (206, 370)], 0.090, 0.034, "body"); [J(f"cutl{i}", T([(x, y, 0.126), (x + 12, y + 34, 0.126)], [1.8, 1.8], 6), "body", "#8890A0") for i, (x, y) in enumerate(((226, 318), (250, 312), (272, 312)))]
    prism("mailN", [(168, 402), (186, 440), (222, 436), (216, 492), (190, 516), (178, 486), (142, 488), (128, 516), (126, 486), (148, 470)], 0.092, 0.030, "legR"); spike("mailNs", (166, 480), (170, 398), 15, 0.120, "legR"); prism("mailF", [(66, 394), (74, 440), (104, 452), (84, 486), (56, 462), (18, 470), (40, 446)], -0.046, 0.026, "legL"); spike("mailFs", (52, 460), (66, 392), 13, -0.024, "legL")
    J("tail", T([(334, 312, 0.0), (366, 278, -0.010), (376, 312, -0.010), (356, 346, -0.010), (330, 350, -0.010)], [9, 8, 9, 9, 5], 14), "tail", MAIN); [J(f"cuff{i}", ring_band(at(x, y, z), unit(*(UP + E * 0.1)), r * Q, 0.010, thick=0.006), bn, GOLD) for i, (x, y, z, r, bn) in enumerate(((310, 400, 0.060, 25, "hindR"), (298, 444, 0.062, 20, "hindR")))]
    A("panA", ell(at(62, 268, 0.076), (19 * Q, 9 * Q, 13 * Q), sub=4), "head", BLACK); A("panB", ell(at(31, 272, 0.066), (12 * Q, 9 * Q, 11 * Q), sub=4), "head", BLACK)
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.036)
    EYE = [(-1.0, -0.5), (-0.9, 0.35), (0.2, 0.55), (1.0, 0.8), (0.8, -0.3), (0.0, -0.7)]
    def look(u_, v): c = np.tile(srgb(CYAN), (len(u_), 1)); c[v > 0.35] = srgb("#C8F6FC"); return c
    P_ = [np.array(at(58, 264, 0.078)), np.array(at(28, 270, 0.060))]; ob = None
    L_.eyes(b, k, B, [(at(62, 268, 0.076), N * 0.98 - E * 0.14), (at(31, 272, 0.066), N * 0.92 - E * 0.36)], (0.0235, 0.0145), EYE, look, "#6A7086", rimwide=1.12, cut=(0.12, 0.35), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    necrozmadusk(*args())
