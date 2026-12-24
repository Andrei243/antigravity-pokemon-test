# Gigantamax Alcremie sculpted again from nothing, from its two pictures: a wedding cake of five tiers melting into a pool
# of cream, stars round the lowest, a violet bow with a clover, berries and oranges, ruffs of piped cream between and
# the little cook herself on the top.
#   blender --background --factory-startup --python sculpts/alcremiegmax.py -- <the export's Alcremie-Gmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
MAIN, CREAM, CREAMDK, CUSTARD, STAR, STARDK, PINK, VIOLET, VIOLETDK, CLOVER, CLOVERDK, BLUE, BLUEDK, ORANGE, ORANGEDK, ROSE, ROSEDK, COCOA, COCOADK, BOW, BERRY, SKIN_, CLOUD, INK = "#FBF6EC", "#FFFDF8", "#E4D6C6", "#F2DDA0", "#F6E25C", "#F0B43A", "#EFB4D8", "#B07CC8", "#865AA2", "#3C9A3C", "#2A7430", "#2C4C84", "#1C3258", "#F08A4A", "#C8602C", "#C4606E", "#9A404E", "#6E5058", "#4E363E", "#2E6CA8", "#D8324E", "#F6DCD0", "#E22A5C", "#17131A"
B = L_.Short(278, 548, 0.0017, 0.98); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def alcremiegmax(src, out):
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
    X0_ = 278; P = lambda t, r, y, h=0.0: np.array(at(X0_, y, 0.0)) + (E * math.cos(t) + N * math.sin(t)) * (r + h) * Q; ring = lambda n, r, y, m, size, c, tall=1.0, bone="body", a0=0.0: [J(f"{n}{i}", tube([P(a0 + 2 * math.pi * i / m, r - size * 0.25, y + size * 0.6), P(a0 + 2 * math.pi * i / m, r, y), P(a0 + 2 * math.pi * i / m, r - size * 0.20, y - size * tall)], [size * 0.78 * Q, size * 0.92 * Q, size * 0.16 * Q], seg=11, per=3), bone, c, "skin") for i in range(m)]
    # the pool, run out in tongues
    A("pool", ell(at(X0_, 528, 0.0), (178 * Q, 168 * Q, 24 * Q), sub=5)); [A(f"run{i}", ell(P(t, r, 534), (w * Q, w * Q, 13 * Q), sub=5)) for i, (t, r, w) in enumerate(((0.1, 190, 48), (0.5, 160, 50), (1.0, 168, 44), (1.55, 158, 56), (2.1, 170, 46), (2.7, 176, 50), (3.15, 196, 46), (3.7, 160, 50), (4.3, 168, 50), (4.9, 160, 56), (5.6, 172, 48)))]
    # the great tier: custard under a glaze of cream with a wavy hem, stars and pearls
    A("tier1", lathe(at(X0_, 540, 0.0), UP, [(0, 0), (176 * Q, 0), (170 * Q, 50 * Q), (158 * Q, 110 * Q), (142 * Q, 168 * Q), (124 * Q, 196 * Q), (0, 204 * Q)], seg=72), c=CREAM)
    ang = lambda P_: np.arctan2((P_ - np.array(at(X0_, 0, 0.0))) @ N, (P_ - np.array(at(X0_, 0, 0.0))) @ E); ht = lambda P_: 548 - P_[:, 2] / Q
    b.paint(lambda P_: smoothstep(-2.2, 2.2, ht(P_) - 386 - 13 * np.sin(6 * ang(P_) + 0.6)) * smoothstep(2.2, -2.2, ht(P_) - 474 - 17 * np.sin(5 * ang(P_) + 2.0)), CUSTARD, on=["tier1"])
    def star(n, t, r, y, R, th, c, lean=0.16):
        o = unit(*(E * math.cos(t) + N * math.sin(t) + UP * lean)); ex = unit(*np.cross(UP, o)); ey = np.cross(o, ex); q = P(t, r, y); O = [(R * (1 if i % 2 == 0 else 0.56) * math.sin(math.pi * i / 5), R * (1 if i % 2 == 0 else 0.56) * math.cos(math.pi * i / 5)) for i in range(10)]; V = [q + o * th * Q] + [q + (ex * p[0] + ey * p[1]) * f * Q + o * z * Q for f, z in ((0.80, th * 0.92), (0.96, th * 0.62), (1.0, th * 0.10), (1.0, -8)) for p in O]; F = [[0, 1 + i, 1 + (i + 1) % 10] for i in range(10)] + [[1 + a * 10 + i, 1 + (a + 1) * 10 + i, 1 + (a + 1) * 10 + (i + 1) % 10, 1 + a * 10 + (i + 1) % 10] for a in range(3) for i in range(10)] + [[31 + (i + 1) % 10, 31 + i, len(V)] for i in range(10)]; V.append(q - o * 8 * Q); J(n, (np.array(V), F), "body", c, "skin")
    for i in range(7): t = math.pi / 2 + 2 * math.pi * i / 7; star(f"star{i}", t, 160, 430, 38, 15, STAR); star(f"stard{i}", t, 169, 429, 19, 10, STARDK); J(f"pearl{i}", ell(P(t + math.pi / 7, 163, 418), (11 * Q,) * 3, sub=3), "body", CREAM, "shell")
    ring("ruffA", 122, 334, 19, 25, CREAM, 1.35)
    # the second tier: pink and violet, tied with a bow
    J("tier2", lathe(at(X0_, 330, 0.0), UP, [(0, 0), (112 * Q, 0), (106 * Q, 40 * Q), (99 * Q, 80 * Q), (0, 84 * Q)], seg=64), "body", PINK, "skin"); J("sash", lathe(at(X0_, 300, 0.0), UP, [(0, 0), (111 * Q, 0), (106.5 * Q, 26 * Q), (0, 27 * Q)], seg=64), "body", VIOLET, "cloth")
    f_ = math.pi / 2 + 0.05
    for s in (1, -1): o = unit(*N); q = np.array(at(X0_ - 6, 280, 0.0)) + N * 112 * Q; J(f"bow{s}", hull([q + (E * a * s + UP * c_) * Q + N * z * Q for a, c_, z in ((4, 0, 0), (4, 0, 14), (30, 26, 2), (30, 26, 14), (54, 32, -6), (54, 32, 6), (62, 4, -12), (62, 4, 4), (50, -26, -6), (50, -26, 6), (26, -24, 2), (26, -24, 14))], merge=3), "body", VIOLET, "cloth")
    for i in range(4): t = math.pi / 4 + math.pi / 2 * i; q = np.array(at(X0_ - 6, 280, 0.0)) + N * 128 * Q + (E * math.cos(t) + UP * math.sin(t)) * 14 * Q; [J(f"clover{i}{e}", ell(q + (E * math.cos(t + 0.55 * e) + UP * math.sin(t + 0.55 * e)) * 4.5 * Q, (9.5 * Q, 5 * Q, 9.5 * Q), sub=2), "body", CLOVER if i % 2 else CLOVERDK, "leaf") for e in (1, -1)]
    ring("ruffB", 92, 244, 17, 20, CREAM, 1.2)
    # the third: berries in a chain over a dark glaze, slices of orange
    J("tier3", lathe(at(X0_, 240, 0.0), UP, [(0, 0), (84 * Q, 0), (80 * Q, 34 * Q), (72 * Q, 62 * Q), (0, 66 * Q)], seg=60), "body", "#56607E", "skin"); J("glaze", lathe(at(X0_, 226, 0.0), UP, [(0, 0), (85 * Q, 0), (83 * Q, 14 * Q), (0, 15 * Q)], seg=60), "body", ORANGE, "skin")
    for j in range(4):
        t0 = math.pi / 2 + math.pi / 2 * j; [J(f"berry{j}{i}", ell(P(t0 + (i - 2) * 0.235, 82, 206 - (18, 8, 0, 8, 18)[i] * -0.6 - 8), ((12 if i == 2 else 9.5) * Q,) * 3, sub=3), "body", BLUEDK if i % 2 else BLUE, "shell") for i in range(5)]; t = t0 + math.pi / 4; o = unit(*(E * math.cos(t) + N * math.sin(t))); [J(f"orng{j}{i}", lathe(P(t, 79, 206), unit(*(o + UP * 0.1)), [(0, 0), (r * Q, 0), (r * 0.94 * Q, z * Q), (0, (z + 1.5) * Q)], seg=20), "body", c, "skin") for i, (r, z, c) in enumerate(((17, 7, ORANGEDK), (13, 9, ORANGE), (5, 11, "#F8D070")))]
    ring("ruffC", 72, 176, 15, 16, CREAMDK, 1.1)
    # the fourth, rose, with hearts
    J("tier4", lathe(at(X0_, 174, 0.0), UP, [(0, 0), (62 * Q, 0), (59 * Q, 24 * Q), (52 * Q, 44 * Q), (0, 48 * Q)], seg=52), "body", ROSE, "skin"); [[J(f"heart{i}{s}", tube([P(math.pi / 2 + math.pi / 3 * i, 60, 158) - UP * 6 * Q, P(math.pi / 2 + math.pi / 3 * i + 0.13 * s, 58.5, 150) + UP * 1 * Q], [4 * Q, 6.5 * Q], seg=12, per=4), "body", ROSEDK, "skin") for s in (1, -1)] for i in range(6)]; ring("ruffD", 49, 128, 13, 11, COCOA, 0.8)
    # the cook on the top, a curl of berry rope each side
    A("skirt", lathe(at(X0_, 126, 0.0), UP, [(0, 0), (34 * Q, 0), (29 * Q, 16 * Q), (17 * Q, 30 * Q), (0, 34 * Q)], seg=36), c=COCOA); A("chest", ell(at(X0_, 92, 0.0), (16 * Q, 14 * Q, 17 * Q), sub=4), c=SKIN_); A("headc", ell(at(X0_, 66, 0.004), (19 * Q, 18 * Q, 18 * Q), sub=5), c=SKIN_); A("hair", ell(at(X0_ + 1, 56, -0.012), (25 * Q, 21 * Q, 21 * Q), sub=5), c=COCOA); [A(f"lock{s}", tube([at(X0_ + 20 * s, 56, 0.004), at(X0_ + 26 * s, 74, 0.008), at(X0_ + 18 * s, 88, 0.010)], [9 * Q, 8 * Q, 3 * Q], seg=14, per=6), c=COCOA) for s in (1, -1)]; J("curl", T([(X0_ + 4, 40, 0.0), (X0_ - 6, 24, 0.0), (X0_ + 6, 12, 0.0), (X0_ + 17, 20, 0.0), (X0_ + 10, 27, 0.0)], [13, 10, 8.5, 7, 3], 14), "body", COCOA, "skin")
    for s in (1, -1): J(f"tie{s}", hull([np.array(at(X0_ + a * s, y, z)) for a, y, z in ((2, 94, 0.030), (2, 94, 0.046), (22, 82, 0.022), (22, 82, 0.034), (22, 106, 0.022), (22, 106, 0.034))], merge=2), "body", BOW, "cloth"); J(f"hand{s}", T([(X0_ + 13 * s, 90, 0.010), (X0_ + 28 * s, 86, 0.018), (X0_ + 36 * s, 74, 0.016)], [6, 5.5, 6.5], 12), "body", SKIN_, "skin"); [J(f"rope{s}{i}", ell(at(X0_ + (28 + 9 * i) * s, 104 + (0, 2, 6, 13, 22)[i], 0.020), ((8.5 - 0.5 * i) * Q,) * 3, sub=3), "body", BERRY, "shell") for i in range(5)]
    J("knot", ell(at(X0_, 94, 0.040), (6 * Q, 5 * Q, 6 * Q), sub=3), "body", BOW, "cloth"); puffs("cla", [(X0_ - 44, 40, 0.0), (X0_ - 62, 48, 0.0), (X0_ - 72, 62, 0.0)], r0=7); puffs("clb", [(X0_ + 42, 38, 0.0), (X0_ + 60, 44, 0.0), (X0_ + 70, 58, 0.0)], r0=7)
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(math.cos(t), 1.0 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]
    def look(u_, v): c = np.tile(srgb("#C83A5A"), (len(u_), 1)); c[np.hypot(u_ / 0.5, v / 0.55) < 1] = srgb(INK); c[np.hypot(u_ + 0.3, v - 0.35) < 0.22] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(X0_ + 8.5 * s, 68, 0.004), N * 0.94 + E * 0.32 * s) for s in (-1, 1)], (0.0088, 0.0112), EYE, look, SKIN_, rimwide=1.10, cut=(0.12, 0.35), shut=1.0, lw=0.30); k.export(out)


if __name__ == "__main__":
    alcremiegmax(*args())
