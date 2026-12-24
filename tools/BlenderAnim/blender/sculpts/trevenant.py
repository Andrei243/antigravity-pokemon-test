# Trevenant (No. 709) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/trevenant.py -- <the export's Trevenant.glb> <out.glb>
# From its two pictures: an old dead tree with something at home in it. Branches for antlers over a bark hood with one red eye in its
# dark, a trunk split in splintered sleeves with blackness between, two leafy arms ending in hooked wooden claws and roots
# that walk. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BARK, BARKLT, BARKDK, LEAF, LEAFLT, LEAFDK, DARK, EYE_, EYELT, INK = "#A08468", "#C8B08E", "#6E5842", "#2F9468", "#6AC48E", "#1C6246", "#34323C", "#E8485A", "#FAD0D4", "#17131A"
B = L_.Short(270, 548, 0.0019, 0.80); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def leaf(J, n, P, w, bone, col, thick=0.012, m="leaf", back=None):
    """A long leaf along points of the world, widest past its middle, pointed at both ends, a keel down it."""
    P = [np.array(p) for p in P]; f = np.linspace(0, len(P) - 1, 15); C = np.stack([np.interp(f, range(len(P)), [p[j] for p in P]) for j in range(3)], 1); C[1:-1] = (C[:-2] + C[1:-1] * 2 + C[2:]) / 4; t = np.gradient(C, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; g_ = np.array(back if back is not None else N, float); s = np.cross(t, g_); s = s / np.linalg.norm(s, axis=1)[:, None]; m_ = np.cross(s, t); h = np.interp(np.linspace(0, 1, 15), [0, 0.12, 0.35, 0.62, 0.85, 1], [0.18, 0.45, 0.85, 1.0, 0.62, 0.02]) * w * Q; k_ = np.interp(np.linspace(0, 1, 15), [0, 0.5, 1], [0.7, 1, 0.1]) * thick
    V = np.concatenate([[c - a * r, c + b_ * k * 0.5, c + a * r, c - b_ * k * 0.5] for c, a, b_, r, k in zip(C, s, m_, h, k_)]); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(14) for j in range(4)] + [[3, 2, 1, 0], [56, 57, 58, 59]]; J(n, (V, F), bone, col, m)


def shag(J, n, c, d, r, count, size, bone, colour, up=None, lift=0.35, flat=1.0, seed=0):
    """A ring of pointed tufts round c, lying along d (a direction) with their tips outward by lift."""
    d = unit(*d); s = unit(*np.cross(d, (0.3, 0.1, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.2, 0.0))); t = np.cross(d, s); c = np.array(c); rs = np.random.RandomState(seed)
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; w = size * (0.85 + 0.35 * rs.rand()); J(f"{n}{i}", tube([c + v * r * 0.75 - d * w * 0.5, c + v * r * (0.98 + lift * 0.25) + d * w * 0.25, c + v * r * (1 + lift * 0.6) + d * w], [w * 0.42, w * 0.32, 0.0014], seg=12, per=6), bone, colour, "fur")


def trevenant(src, out):
    k = Kit(src, coat="leather"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=DARK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("core", T([(256, 226, 0.0), (262, 280, 0.0), (266, 340, 0.0), (270, 400, 0.0)], [28, 29, 31, 36], 32)); A("hoodin", ell(at(254, 214, 0.0), (32 * Q, 28 * Q, 29 * Q), sub=5))
    # bark in sleeves with splintered hems
    def bark(n, prof, teeth, bone, dy, seed, o=(0, 0), up=0):
        rs = np.random.RandomState(seed); m = 48; ph = np.linspace(0, 2 * math.pi, m + 1)[:-1]; j_ = np.array([(1.0 if i % 4 == 0 else 0.35 if i % 4 == 2 else 0.15) * (0.7 + 0.5 * rs.rand()) for i in range(m)]); V = []
        for i, (x, y, r) in enumerate(prof): e = teeth * j_ if i == len(prof) - 1 else (-up * j_ if i == 0 else 0 * j_); V += [np.array(at(x, y + q, 0.0)) + (E * math.cos(a) + N * math.sin(a) * 0.94) * r * (1 + 0.035 * math.sin(a * 7 + seed) + 0.02 * math.sin(a * 13)) * Q for a, q in zip(ph, e)]
        V += [np.array(at(x, y + q * 0.96, 0.0)) + (E * math.cos(a) + N * math.sin(a) * 0.94) * (r - 6) * Q for (x, y, r), e in ((prof[-1], teeth * j_), (prof[0], -up * j_)) for a, q in zip(ph, e)]; R_ = len(prof) + 2; V = np.array(V); F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % R_) * m + (j + 1) % m, ((i + 1) % R_) * m + j] for i in range(R_) for j in range(m)]; K = np.tile(srgb(BARK), (len(V), 1)); g_ = np.array([0.5 * (math.sin(a * 11 + seed) > 0.75) for a in ph] * R_)[:, None]; K = K * (1 - g_) + srgb(BARKDK) * g_; b.add(n, outward((V, F)), None, bone, tint=K, fuse=False, surface="leather")
    bark("sleeveA", [(260, 276, 41), (264, 304, 42), (268, 328, 45)], 26, "body", 0, 2, up=8); bark("sleeveB", [(270, 372, 44), (272, 400, 50), (276, 430, 60)], 16, "body", 0, 5, up=14)
    # the hood: a cap of bark open at the front over the eye
    A("hood", ell(at(254, 196, -0.012), (48 * Q, 40 * Q, 28 * Q), sub=5), c=BARK); A("hoodb", T([(254, 206, -0.055), (256, 250, -0.055)], [38, 34], 28), c=BARK); [A(f"cheek{t}", T([(254 + w * 42, 200, 0.004), (254 + w * 44, 228, 0.012), (254 + w * 34, 246, 0.03)], [15, 15, 12], 22), c=BARK) for t, w in (("L", -1), ("R", 1))]; A("chin", T([(226, 246, 0.052), (252, 250, 0.068), (284, 246, 0.052)], [12, 12, 12], 22), c=BARK); [J(f"splint{i}", T([(x, 246, z), (x + 1, 258, z + 0.004), (x + 3, 270 + 5 * (i % 2), z)], [9, 6, 0.8], 12), "body", BARK, "leather") for i, (x, z) in enumerate(((216, 0.03), (232, 0.06), (250, 0.07), (268, 0.066), (286, 0.045), (298, 0.01), (222, -0.07), (246, -0.085), (272, -0.08)))]
    # antlers with their few leaves, the snag of a horn
    lf = lambda n, L, w, bone, col=LEAF, th=0.012: leaf(J, n, [at(*p) for p in L], w, bone, col, th)
    for t, L, LV in (("L", [(238, 200, -0.01), (196, 204, -0.01), (166, 186, -0.012), (166, 156, -0.012), (150, 136, -0.012), (152, 118, -0.012)], (((150, 134), (136, 122)), ((158, 160), (134, 158)), ((168, 168), (188, 148)))), ("R", [(272, 200, -0.01), (312, 196, -0.01), (334, 172, -0.012), (324, 138, -0.012), (326, 110, -0.012), (322, 86, -0.012)], (((326, 112), (342, 90)), ((326, 128), (356, 126)), ((322, 116), (304, 112))))):
        A("antler" + t, T(L, [22, 20, 17, 14, 11, 4], 26), c=BARK); [lf(f"bud{t}{i}", [(*p, -0.01), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 2, -0.006), (*q, -0.004)], 5.5, "body") for i, (p, q) in enumerate(LV)]
    A("snag", T([(246, 196, 0.05), (236, 172, 0.062), (240, 150, 0.052), (228, 124, 0.045)], [17, 14, 10, 1], 22), c=BARK)
    rs = np.random.RandomState(4)
    def bush(n, c, r, count, L, w, bone, only=None):
        c = np.array(c)
        for i in range(count):
            h = 1 - 2 * (i + 0.5) / count; a = i * 2.39996; v = E * math.cos(a) * math.sqrt(1 - h * h) + N * math.sin(a) * math.sqrt(1 - h * h) + UP * h
            if only is not None and not only(v): continue
            p = c + v * r * 0.72 * Q; g_ = unit(*np.cross(v, UP * 0.4 + N * 0.6 + E * 0.1)); e = c + v * (r + L * (0.8 + 0.4 * rs.rand())) * Q; J(f"{n}{i}", hull([p + g_ * w * q * Q for q in (-0.6, 0.6)] + [p + (e - p) * 0.55 + g_ * w * q * Q for q in (-1, 1)] + [e, p + (e - p) * 0.5 + np.cross(g_, v) * w * 0.5 * Q, p + (e - p) * 0.5 - np.cross(g_, v) * w * 0.5 * Q], merge=3), bone, LEAF if rs.rand() > 0.35 else LEAFLT, "leaf")
    bush("mop", at(256, 176, -0.03), 30, 60, 20, 8, "body", lambda v: v[2] > 0.05 and v @ N < 0.75); J("mopb", ell(at(256, 178, -0.03), (32 * Q, 32 * Q, 26 * Q), sub=4), "body", LEAFDK, "leaf")
    # the arms: splintered bark, a ball of leaves, a hand of hooks
    for t, w, L, c, r, tw, HK in (("R", 1, [(292, 298, 0.0), (334, 278, 0.02), (376, 258, 0.04), (412, 246, 0.055)], (452, 252, 0.07), 47, [(392, 250, 0.045), (394, 216, 0.05), (382, 196, 0.05), (398, 170, 0.05)], (((452, 262), (424, 290), (438, 336)), ((476, 262), (474, 300), (466, 340)), ((490, 256), (522, 296), (494, 352)), ((436, 264), (418, 276), (416, 306)))), ("L", -1, [(236, 312, 0.0), (206, 318, 0.02), (176, 324, 0.04), (150, 326, 0.05)], (108, 336, 0.065), 44, [(160, 322, 0.045), (164, 294, 0.05), (152, 276, 0.05), (158, 256, 0.05)], (((104, 338), (128, 356), (130, 392)), ((86, 340), (84, 372), (100, 398)), ((70, 340), (42, 376), (76, 412)), ((120, 336), (140, 350), (138, 372))))):
        A("core" + t, T(L, [14, 13, 14, 16], 22), "arm" + t); P_ = [np.array(at(*p)) for p in L]
        for i, (a, e, r0) in enumerate(((P_[0], P_[1], 17), (P_[1] + (P_[2] - P_[1]) * 0.25, P_[3], 19))): d = unit(*(e - a)); s_ = unit(*np.cross(d, N)); q_ = np.cross(d, s_); J(f"arm{t}{i}", hull([a + (e - a) * f + (s_ * math.cos(h) + q_ * math.sin(h)) * (r0 + 2 * f) * Q for f in (0.08, 0.92) for h in np.linspace(0, 2 * math.pi, 9)[:-1]], merge=2), "arm" + t, BARK, "leather"); [J(f"chip{t}{i}{j}", hull([p + (s_ * math.cos(h + g_) + q_ * math.sin(h + g_)) * (r0 + 1) * Q for g_ in (-0.35, 0.35) for p in (a + (e - a) * 0.86, )] + [a + (e - a) * 0.86 + (s_ * math.cos(h) + q_ * math.sin(h)) * (r0 - 7) * Q, e + d * 10 * Q + (s_ * math.cos(h) + q_ * math.sin(h)) * r0 * Q], merge=1), "arm" + t, BARK, "leather") for j, h in enumerate(np.linspace(0, 2 * math.pi, 6)[:-1])]
        J("twig" + t, T(tw, [13, 11, 8, 0.9], 18), "arm" + t, BARK, "leather"); [lf(f"tl{t}{i}", [(tw[k_][0], tw[k_][1], 0.052), (tw[k_][0] + 10 * v, tw[k_][1] - 8, 0.056), (tw[k_][0] + 22 * v, tw[k_][1] - 14, 0.056)], 6, "arm" + t) for i, (k_, v) in enumerate(((2, -1), (2, 1), (3, 1)))]
        J("ball" + t, ell(at(*c), (r * 0.9 * Q, r * 0.8 * Q, r * 0.95 * Q), sub=4), "arm" + t, LEAFDK, "leaf"); bush("leaf" + t, at(*c), r, 90, 16, 8, "arm" + t); J("palm" + t, ell(at(c[0] + 6 * w, c[1] + 6, c[2] + 0.055), (40 * Q, 30 * Q, 27 * Q), sub=4), "arm" + t, BARK, "leather")
        for i, (p, m, q) in enumerate(HK): z = c[2] + (0.085, 0.10, 0.08, 0.06)[i]; J(f"hook{t}{i}", T([(*p, z - 0.02), ((p[0] + m[0]) / 2, (p[1] + m[1]) / 2 - 3, z), (*m, z), (*q, z - 0.012)], [17, 19, 16, 1], 24), "arm" + t, BARK, "leather")
    # roots that walk
    A("root", T([(274, 424, 0.0), (278, 454, 0.0), (282, 516, 0.0)], [56, 50, 2], 36), c=BARK)
    for i, (L, r, bn) in enumerate((([(240, 440, 0.03), (188, 424, 0.05), (152, 434, 0.055), (128, 480, 0.055), (104, 538, 0.055)], 21, "legL"), ([(250, 446, 0.06), (212, 418, 0.10), (184, 444, 0.115), (178, 490, 0.115), (196, 530, 0.115)], 19, "legL"), ([(318, 440, 0.03), (366, 424, 0.05), (396, 436, 0.055), (424, 484, 0.055), (412, 536, 0.055)], 21, "legR"), ([(304, 446, 0.06), (336, 420, 0.10), (352, 452, 0.115), (334, 500, 0.115), (340, 546, 0.115)], 19, "legR"), ([(250, 450, -0.06), (222, 452, -0.10), (210, 486, -0.115), (220, 526, -0.115)], 17, "legL"), ([(306, 450, -0.06), (344, 456, -0.10), (330, 492, -0.12), (308, 524, -0.12)], 17, "legR"))): A(f"walk{i}", T(L, [r * 1.15, r, r * 0.95, r * 0.7, 2][:len(L) - 1] + [2], 26), bn, BARK)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.45 * smoothstep(0.02, -0.1, dep(P)), BARKDK, on=["hood", "root", "walk", "antler"]); b.paint(lambda P: 0.45 * smoothstep(0.86, 0.97, np.sin(X(P)[:, 0] * 0.42 + 1.4 * np.sin(X(P)[:, 1] * 0.04))), BARKDK, on=["root", "walk", "hood"]); b.paint(lambda P: 0.45 * smoothstep(470, 546, X(P)[:, 1]), BARKLT, on=["walk"]); b.paint(poly([(224, 210), (248, 214), (262, 218), (284, 208), (286, 226), (274, 238), (240, 240), (226, 230)], 0.02), DARK, on=["hood", "hoodb", "cheek", "chin"])
    b.build(voxel=0.0072, smooth=3, band=0.003, wband=0.032)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        q = np.hypot(u, v); c = np.tile(srgb(EYE_), (len(u), 1)); c[q < 0.52] = srgb(EYELT); return c
    L_.eyes(b, k, B, [(at(252, 226, 0.05), N)], (0.024, 0.024), EYE, look, "#6A6674", rimwide=1.08, cut=(0.25, 0.4), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    trevenant(*args())
