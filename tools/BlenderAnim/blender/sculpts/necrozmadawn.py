# Dawn Wings Necrozma sculpted again from nothing, from its two pictures: a creature of black prisms astride the moon bat's
# wings, two pale crescents with a web of light between, two great forearms of cut crystal with their claws raised.
#   blender --background --factory-startup --python sculpts/necrozmadawn.py -- <the export's Necrozma-Dawn.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, BLUE, BLUELT, WEB, WEBDK, PINK, PALE, INK = "#26282E", "#8ED0EC", "#C8ECF8", "#EAF4FC", "#C2DAEE", "#F490C0", "#F6F2E2", "#0F1014"
B = L_.Short(275, 470, 0.0017, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def necrozmadawn(src, out):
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
    # the wings: a crescent rim and a web, each side, bowed forward at the tips
    def wing(n, RIM, R, WEB_, bone, z0):
        zz = lambda x: z0 + 0.00000050 * (x - 235) ** 2 * 1.4; J(n + "rim", T([(x, y, zz(x)) for x, y in RIM], R, 18), bone, BLUE, "skin"); V, F = slab([(x * kx, (-y) * Q) for x, y in WEB_], np.array(at(0, 0, 0.0)), B.E, UP, 0.007); V = np.array(V); V = V + np.outer(z0 + 0.0000007 * (X(V)[:, 0] - 235) ** 2, N); b.add(n + "web", outward((V, F)), WEB, bone, fuse=False, surface="cloth")
    wing("wL", [(146, 102), (118, 76), (84, 86), (62, 140), (56, 210), (66, 290), (86, 360), (108, 422)], [1, 11, 13, 13, 12, 11, 8, 0.9], [(118, 84), (136, 118), (140, 160), (160, 200), (196, 236), (214, 270), (200, 320), (178, 336), (156, 330), (134, 344), (104, 334), (84, 344), (68, 280), (62, 200), (76, 120)], "wingL", -0.080); wing("wR", [(404, 142), (432, 118), (468, 120), (496, 160), (506, 230), (490, 310), (456, 376), (408, 422)], [1, 11, 13, 13, 12, 11, 8, 0.9], [(430, 128), (414, 170), (394, 206), (356, 238), (300, 270), (296, 316), (326, 332), (352, 324), (384, 346), (412, 336), (444, 344), (470, 326), (494, 270), (496, 190), (472, 132)], "wingR", -0.080)
    for i, (L, bone) in enumerate((([(200, 256), (150, 230), (100, 150)], "wingL"), ([(196, 280), (140, 270), (76, 210)], "wingL"), ([(194, 304), (140, 312), (84, 304)], "wingL"), ([(306, 268), (380, 236), (448, 160)], "wingR"), ([(306, 288), (400, 270), (484, 220)], "wingR"), ([(310, 306), (400, 316), (470, 300)], "wingR"))): J(f"vein{i}", T([(x, y, -0.076 + 0.0000007 * (x - 235) ** 2) for x, y in L], [3, 3, 2], 8), bone, WEBDK)
    def star(n, x, y, r, bone, z): J(n, hull([np.array(at(x + dx * r, y + dy * r, z)) for dx, dy in ((0, -1.1), (0.24, -0.24), (1, 0), (0.24, 0.24), (0, 1.1), (-0.24, 0.24), (-1, 0), (-0.24, -0.24))][0:1] + [np.array(at(x + 0.24 * r * a, y + 0.24 * r * c_, z + e)) for a in (1, -1) for c_ in (1, -1) for e in (0.004, -0.004)], merge=1), bone, BLUE); [J(f"{n}{i}", hull([np.array(at(x + dx * r, y + dy * r, z))] + [np.array(at(x + 0.24 * r * a, y + 0.24 * r * c_, z + e)) for a in (1, -1) for c_ in (1, -1) for e in (0.004, -0.004)], merge=1), bone, BLUE) for i, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1)))]
    for i, (x, y, r, bone) in enumerate(((118, 346, 17, "wingL"), (160, 350, 15, "wingL"), (346, 378, 21, "wingR"), (410, 370, 19, "wingR"))): star(f"star{i}", x, y, r, bone, -0.076)
    # the moon behind the head, the pale shaft and its crescent foot
    J("moon", tube([np.array(at(238 + 32 * math.cos(t), 194 + 32 * math.sin(t), -0.030)) for t in np.linspace(math.pi * 0.70, math.pi * 2.3, 21)], [2 * Q] + [8 * Q] * 19 + [2 * Q], seg=14, per=2), "head", BLUE); LIM("shaft", [(238, 290, -0.010), (236, 340, 0.0), (232, 400, 0.0)], [20, 12, 15], "body", BLUELT); J("cresc", T([(174, 392, 0.010), (200, 412, 0.010), (232, 416, 0.012), (260, 410, 0.010), (278, 388, 0.010)], [0.9, 12, 17, 12, 0.9], 18), "body", BLUE)
    for i in range(3): claw(f"foot{i}", [(214 + 15 * i, 412), (212 + 16 * i, 432), (214 + 15 * i, 450)], [9, 8, 0], 0.026, "body")
    # the head and the breast of black glass
    prism("skull", [(204, 176), (228, 196), (246, 180), (258, 206), (246, 228), (218, 236), (206, 212)], 0.030, 0.034, "head"); spike("earA", (210, 196), (196, 166), 12, 0.030, "head"); spike("earB", (250, 204), (242, 170), 11, 0.030, "head"); prism("breast", [(206, 236), (246, 226), (272, 250), (262, 300), (240, 330), (218, 300)], 0.040, 0.036, "body")
    [J(f"pane{i}", hull([np.array(at(238 + (x + e) * 1.0, 262 + y + f, 0.080)) + N * h * Q for e, f in ((-7, -7), (8, -7), (8, 7), (-7, 7)) for h in (-8, 4)], merge=1), "body", PINK) for i, (x, y) in enumerate(((-10, -10), (10, -10), (-9, 10), (10, 10)))]
    spike("ridgeL", (238, 306), (190, 168), 18, 0.050, "body", 0.020); spike("ridgeR", (246, 306), (302, 174), 18, 0.050, "body", 0.020)
    # the forearms
    pale_ = lambda x0, y0, x1, y1: (lambda v: float((x0 < X(v[None])[0, 0] < x1) and (y0 < X(v[None])[0, 1] < y1)))
    prism("foreL", [(128, 264), (182, 256), (214, 316), (226, 350), (206, 388), (150, 344), (118, 312)], 0.084, 0.048, "armL"); cut("bladeL", [(162, 320, 0.130), (224, 316, 0.128), (218, 352, 0.130), (194, 334, 0.148), (194, 330, 0.100)], "armL", merge=2, tones=("#C8C4B4", PALE, "#FFFFFF")); prism("foreR", [(286, 268), (334, 262), (346, 300), (330, 344), (256, 392), (240, 364), (252, 320)], 0.084, 0.048, "armR"); cut("bladeR", [(290, 318, 0.130), (340, 296, 0.126), (326, 332, 0.130), (316, 312, 0.148), (314, 316, 0.100)], "armR", merge=2, tones=("#C8C4B4", PALE, "#FFFFFF"))
    for i, (L, d) in enumerate((([(132, 278), (116, 252), (98, 216)], 0.070), ([(152, 266), (148, 236), (156, 208), (164, 196)], 0.096), ([(172, 262), (182, 236), (196, 206)], 0.064))): claw(f"upL{i}", L, [16, 14] + [12] * (len(L) - 3) + [0], d, "armL")
    for i, (L, d) in enumerate((([(300, 274), (300, 246), (326, 204)], 0.064), ([(322, 268), (346, 240), (372, 214)], 0.096), ([(336, 282), (368, 278), (398, 250), (408, 238)], 0.074))): claw(f"upR{i}", L, [16, 14] + [13] * (len(L) - 3) + [0], d, "armR")
    wire("legWL", [(204, 366, 0.040), (176, 396, 0.040), (156, 420, 0.040)], [7, 6, 5], "legL"); spike("legTL", (158, 416), (122, 458), 6, 0.040, "legL"); wire("legWR", [(268, 372, 0.040), (290, 396, 0.040), (302, 412, 0.040)], [7, 6, 5], "legR"); spike("legTR", (300, 408), (318, 434), 6, 0.040, "legR")
    for i, (P, bone) in enumerate((([(10, 112), (50, 128), (78, 160), (90, 188), (60, 194), (32, 168)], "wingL"), ([(16, 300), (40, 268), (82, 260), (76, 284), (50, 300)], "wingL"), ([(470, 206), (506, 184), (550, 180), (524, 216), (496, 222)], "wingR"), ([(464, 302), (498, 294), (536, 334), (506, 332), (480, 318)], "wingR"))): m_ = np.mean(P, 0)[0]; prism(f"shard{i}", P, -0.080 + 0.0000007 * (m_ - 235) ** 2, 0.024, bone)
    A("pan", ell(at(240, 206, 0.052), (15 * Q, 10 * Q, 13 * Q), sub=4), "head"); b.build(voxel=0.0056, smooth=4, band=0.003, wband=0.030)
    EYE = [(-1.0, -0.5), (-0.4, 0.5), (0.4, 0.7), (1.0, 0.3), (0.7, -0.5), (-0.2, -0.7)]; HUES = [srgb(h) for h in ("#46B8E0", "#4A62D4", "#F2F2F6", "#E8483C", "#F0A030", "#A850C8")]
    def look(u_, v): i = np.floor((u_ + 1.0) * 1.5 + 0.5 * v).astype(int); j = np.floor((v + 1.0) * 1.1).astype(int); return np.array(HUES)[(i + 2 * j) % 6]
    L_.eyes(b, k, B, [(at(240, 206, 0.050), N * 0.98)], (0.0215, 0.0145), EYE, look, "#6A7086", rimwide=1.10, cut=(0.12, 0.35), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    necrozmadawn(*args())
