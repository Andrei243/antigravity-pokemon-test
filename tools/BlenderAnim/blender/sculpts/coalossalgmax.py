# Gigantamax Coalossal sculpted again from nothing, from its two pictures: a furnace as large as a hill, its body of dressed
# stone with fire in its slots, its shoulders a slope of live coals to two black peaks, a small head that breathes flame.
#   blender --background --factory-startup --python sculpts/coalossalgmax.py -- <the export's Coalossal-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, ROCKLT, ROCKDK, COAL, EMBER, EMBERDK, FIRE, FIRELT, CLOUD, INK = "#5A5552", "#7C7672", "#383434", "#1E1618", "#B01E1C", "#5E1214", "#FC9A2C", "#FEDC6A", "#E22A5C", "#17131A"
B = L_.Short(300, 548, 0.0017, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def coalossalgmax(src, out):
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
    stone = sibling("calyrex").stone; rk = lambda n, P, bone="body", c=MAIN, m=3: stone(b, n, [np.array(at(*p)) for p in P], bone, c, ROCKLT if c == MAIN else MAIN, ROCKDK if c == MAIN else COAL, m, "shell")
    def boulder(n, x, y, z, r, bone, c=MAIN, k_=0):
        rk(n, [(x + r * a * (1 + 0.10 * ((i * 7 + k_) % 3 - 1)), y + r * e, z + r * Q * d) for i, (a, e, d) in enumerate(((1, 0.3, 0.2), (-1, 0.2, 0.3), (0.3, -1, 0.1), (-0.4, -0.9, 0.4), (0.5, 0.9, 0.3), (-0.5, 0.95, 0.1), (0.4, 0.2, 1), (-0.5, -0.1, 0.95), (0.3, -0.3, -1), (-0.4, 0.4, -0.9), (0.9, -0.5, -0.3), (-0.9, -0.5, -0.2)))], bone, c)
    c0 = 288; LIM("tub", [(c0, 262, 0.0), (c0 - 2, 340, 0.0), (c0, 404, 0.0)], [104, 128, 118], "body")
    # the slope of coals, black at its peaks
    V, F = tube([at(276, y, 0.0) for y in (30, 60, 100, 150, 200, 240, 272)], [r * Q for r in (5, 22, 44, 70, 92, 108, 110)], seg=64, per=7); V = np.array(V); h = np.sin(V[:, 0] * 610) * np.sin(V[:, 2] * 530 + V[:, 0] * 200) * np.sin(V[:, 1] * 570); V = V + (V - np.array(at(276, 180, 0.0))) * (h * 0.035)[:, None] * np.array([1, 1, 0]); y = X(V)[:, 1]; t = smoothstep(40, 150, y)[:, None]; K = srgb(COAL) * (1 - t) + srgb(EMBERDK) * t; q = smoothstep(0.05, 0.42, h)[:, None] * smoothstep(80, 150, y)[:, None]; K = K * (1 - q) + srgb(EMBER) * q; q = smoothstep(0.62, 0.74, h)[:, None] * smoothstep(90, 160, y)[:, None]; K = K * (1 - q) + srgb(FIRE) * q; b.add("coals", outward((V, F)), None, "body", tint=K, fuse=False, surface="shell")
    J("peak2", T([(306, 150, 0.010), (298, 96, 0.010), (294, 58, 0.010)], [38, 22, 3], 9), "body", COAL, "shell")
    for i, (x, y, w) in enumerate(((190, 270, 20), (220, 258, 15), (252, 256, 13), (300, 250, 13), (330, 262, 14))): J(f"drip{i}", T([(x, y - 24, 0.150 - 0.0000085 * (x - 280) ** 2 * 1.0), (x, y - 2, 0.178 - 0.0000085 * (x - 280) ** 2), (x, y + 18, 0.182 - 0.0000085 * (x - 280) ** 2)], [w, w * 0.9, 1], 12), "body", EMBER, "shell")
    # dressed stone: slabs and doors on the front, set round the barrel
    def slot(n, x, y, w, h_, th, c, bone="body", m="shell", glow=False):
        R = np.interp(y, [262, 340, 404, 470], [104, 128, 118, 100]); a = math.asin(max(-0.98, min(0.98, (x - c0) / R / 1.0))); o = unit(*(N * math.cos(a) + E * math.sin(a))); e1 = unit(*np.cross(UP, o)); p = np.array(at(c0, y, 0.0)) + o * R * Q; f_ = 0.72; J(n, hull([p + (e1 * dx * w + UP * dy * h_) * Q + o * z * Q for dx, dy in ((-1, -0.8), (-0.7, -1), (0.7, -1), (1, -0.8), (1, 0.8), (0.7, 1), (-0.7, 1), (-1, 0.8)) for z in (-10, th)] , merge=3), bone, c, m)
    for i, (x, y, w, h_, th, c) in enumerate(((204, 300, 18, 26, 10, ROCKLT), (236, 300, 13, 24, 13, MAIN), (276, 300, 22, 40, 12, ROCKLT), (338, 296, 22, 34, 10, MAIN), (184, 430, 12, 44, 8, MAIN), (208, 440, 11, 52, 12, ROCKLT), (232, 450, 11, 48, 9, MAIN), (270, 414, 15, 96, 16, ROCKLT), (302, 430, 12, 60, 9, MAIN), (242, 370, 13, 15, 11, ROCKLT), (330, 380, 16, 24, 10, ROCKLT), (342, 440, 16, 30, 9, MAIN))): slot(f"slab{i}", x, y, w, h_, th, c)
    for i, (x, y, w, h_) in enumerate(((166, 372, 6, 19), (184, 356, 8, 34), (210, 354, 8, 26), (312, 306, 9, 32))): slot(f"frame{i}", x, y, w + 5, h_ + 7, 4, ROCKDK); slot(f"fire{i}", x, y, w, h_, 7, FIRE)
    J("boiler", lathe(at(384, 370, 0.020), unit(*(E * 0.90 + N * 0.42)), [(0, -40 * Q), (74 * Q, -40 * Q), (78 * Q, 0), (70 * Q, 18 * Q), (56 * Q, 24 * Q), (0, 26 * Q)], seg=9), "body", MAIN, "shell"); rk("boilt", [(336, 312, 0.090), (430, 320, 0.050), (344, 344, 0.120), (424, 346, 0.080), (380, 296, 0.040), (380, 330, 0.140), (380, 340, 0.0)], "body")
    # the head
    rk("skull", [(152, 158, 0.110), (206, 152, 0.110), (214, 190, 0.130), (206, 214, 0.120), (160, 172, 0.150), (190, 150, 0.150), (196, 182, 0.166), (170, 150, 0.060), (210, 172, 0.060), (156, 178, 0.090)], "head", ROCKDK); rk("jawr", [(166, 212, 0.120), (204, 206, 0.120), (206, 224, 0.120), (174, 228, 0.130), (188, 222, 0.150), (190, 214, 0.080)], "head", ROCKDK); A("maw", ell(at(178, 194, 0.126), (24 * Q, 20 * Q, 22 * Q), sub=4), "head", FIRE); [J(f"tooth{i}", T([(162 + 11 * i, 178, 0.150), (163 + 11 * i, 200 - 3 * i, 0.154)], [5, 1], 8), "head", FIRELT, "metal") for i in range(3)]
    # arms, fists of coal, the spikes behind
    LIM("armR", [(366, 220, 0.060), (404, 214, 0.080), (420, 232, 0.090)], [44, 40, 40], "armR"); [boulder(f"fistR{i}", x, y, z, r, "armR", ROCKDK, i) for i, (x, y, z, r) in enumerate(((384, 236, 0.150, 33), (420, 250, 0.176, 36), (456, 252, 0.140, 35), (446, 212, 0.120, 34), (404, 208, 0.140, 32), (430, 284, 0.140, 27)))]; LIM("armL", [(180, 290, -0.040), (140, 306, -0.040), (120, 316, -0.036)], [36, 28, 26], "armL"); [boulder(f"fistL{i}", x, y, z, r, "armL", ROCKDK, i) for i, (x, y, z, r) in enumerate(((100, 324, -0.004, 26), (120, 340, 0.010, 24), (126, 308, 0.010, 24)))]
    for i, (p, q, r, z) in enumerate((((372, 200), (436, 16), 17, -0.050), ((392, 196), (440, 134), 17, -0.020), ((158, 256), (122, 208), 9, -0.050), ((160, 262), (120, 254), 8, -0.030))): J(f"spike{i}", T([(*p, z), ((p[0] * 0.45 + q[0] * 0.55), (p[1] * 0.45 + q[1] * 0.55), z), (*q, z)], [r, r * 0.72, 0.9], 5), "body", ROCKDK, "shell")
    rk("mast", [(346, 164, -0.030), (412, 160, -0.030), (356, 220, 0.030), (418, 216, 0.020), (372, 150, -0.070), (400, 220, -0.090), (380, 184, 0.040)], "body")
    # feet of boulders
    [boulder(f"footR{i}", x, y, z, r, "legR", ROCKDK if i < 4 else MAIN, i) for i, (x, y, z, r) in enumerate(((356, 518, 0.150, 28), (396, 518, 0.180, 30), (438, 516, 0.150, 30), (460, 510, 0.090, 27), (400, 488, 0.100, 44)))]; [boulder(f"footL{i}", x, y, z, r, "legL", ROCKDK if i < 2 else MAIN, i) for i, (x, y, z, r) in enumerate(((140, 502, 0.040, 26), (178, 502, 0.070, 27), (188, 480, 0.0, 36)))]; LIM("shinR", [(380, 440, 0.060), (396, 490, 0.080)], [50, 36], "legR"); LIM("shinL", [(214, 440, -0.010), (192, 482, 0.0)], [44, 28], "legL")
    puffs("cla", [(262, 38, 0.010), (222, 34, 0.020), (196, 52, 0.026), (194, 72, 0.026)][::-1], r0=13); puffs("clb", [(300, 42, 0.010), (330, 46, 0.010), (346, 66, 0.010), (338, 82, 0.010)], r0=15)
    b.build(voxel=0.0078, smooth=4, band=0.003, wband=0.036)
    EYE = [(-1.0, -0.4), (-0.4, 0.2), (0.4, 0.55), (1.0, 0.7), (0.8, -0.2), (0.0, -0.6)]
    def look(u_, v): return np.tile(srgb(FIRELT), (len(u_), 1))
    A2 = None; L_.eyes(b, k, B, [(at(170, 188, 0.126), N * 0.80 - E * 0.30 + UP * 0.52), (at(186, 188, 0.126), N * 0.84 + E * 0.20 + UP * 0.50)], (0.012, 0.009), EYE, look, FIRE, rimwide=1.2, cut=(0.12, 0.35), shut=1.0, lw=0.28); k.export(out)


if __name__ == "__main__":
    coalossalgmax(*args())
