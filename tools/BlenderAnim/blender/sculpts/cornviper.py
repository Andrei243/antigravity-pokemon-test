# Cornviper (Carpathia No. 10071, Poison / Rock) sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cornviper.py -- <the export's Cornviper.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10071-Cornviper.jpg) and its brief (CP-dex-2-mountains, "71"): Viperin
# grown old and heavy on the limestone hills: the same coils, throat and zigzag, crusted along the back and the flanks with
# plates of rough stone; a great craggy horn standing on its nose, thorns over the brow and down the neck, jaws wide open on
# a violet throat, long fangs, a forked tongue and venom running from them, and a rattle of stones at the end of its tail.
#
# The body, the hide with its zigzag, the head's frame and the binding are viperin.py's (viper, handed this module): what is
# here is its line made heavier, its head (grown_head) and its stones (wear).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, srgb, inside, smoothstep, unit, spline, frames, outward, hull, sibling, args

v = sibling("viperin")
at, SCALE, Snout, mix, ramp, loft, tint, surface_of, UPZ = v.at, v.SCALE, v.Snout, v.mix, v.ramp, v.loft, v.tint, v.surface_of, v.UPZ

PAL = dict(v.PAL, skin="#66614F", rock="#8C8375", rockd="#6A6158", rockl="#A39A8A", gum="#5B3192", throat="#3C2068", tongue="#8B4CDB", venom="#9A55F0", fang="#F1E9DA")
SIZE, STILL = 0.97, 0.7
LINE = [(822, 512, 22, -212), (802, 462, 28, -218), (806, 395, 33, -224), (842, 320, 40, -230), (854, 235, 46, -230), (828, 150, 55, -215)] + [(x, h + 2, r * 1.03, e) for x, h, r, e in v.LINE[7:]]
BACK = {q - 1 if q > 2 else q * 0.5: w for q, w in v.BACK.items()}
ROUND = {q - 1 if q else 0: a for q, a in v.ROUND.items()}


def crag(pts, radii, sides, seed, rough=0.16):
    """A horn or a spur of rock through pts: a many-sided shaft whose faces are flat and unlike, each its own points."""
    rs = np.random.RandomState(seed); P = spline(pts, per=2); m = len(P); R = np.interp(np.linspace(0, len(radii) - 1, m), np.arange(len(radii)), radii); T, X, Y = frames(P)
    G = []
    for i in range(m):
        t = 2 * math.pi * (np.arange(sides) + rs.uniform(-0.22, 0.22, sides) + 0.5 * (i % 2)) / sides; r = R[i] * (1 + rs.uniform(-rough, rough, sides))
        G.append(P[i] + (r * np.cos(t))[:, None] * X[i] + (r * np.sin(t))[:, None] * Y[i] + T[i] * (rs.uniform(-0.25, 0.25, sides) * R[i])[:, None])
    V, F = [], []
    def face(*q):
        F.append(list(range(len(V), len(V) + len(q)))); V.extend(q)
    for i in range(m - 1):
        for j in range(sides):
            a, b, c, d = G[i][j], G[i][(j + 1) % sides], G[i + 1][(j + 1) % sides], G[i + 1][j]; face(a, b, c); face(a, c, d)
    for j in range(sides):
        face(P[0], G[0][(j + 1) % sides], G[0][j]); face(P[-1] + T[-1] * R[-1], G[-1][j], G[-1][(j + 1) % sides])
    return outward((np.array(V), F))


def stone(k, name, shape, c, bone, seed, share=None, light=(0.35, -0.5, 0.8)):
    """A piece of rock, each of its faces a tone of its own by the way it looks."""
    rs = np.random.RandomState(seed); V, F = shape; C = np.zeros((len(V), 3)); L = unit(*light)
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n = n / max(np.linalg.norm(n), 1e-9); q = 0.5 + 0.5 * (n @ L) + rs.uniform(-0.12, 0.12)
        C[f] = ramp([q], [(0.1, c["rockd"]), (0.55, c["rock"]), (1, c["rockl"])])[0]
    tint(k, name, (V, F), C, bone, share=share, surface="shell")


def plate(p, n, d, L, w, h, seed):
    """A rough plate of stone lying at p on the skin (n out of it) that points along d and lifts there."""
    rs = np.random.RandomState(seed); d = np.array(d, float); d = unit(*(d - n * (d @ n))); x = np.cross(d, n); j = lambda: rs.uniform(-0.16, 0.16)
    Q = [p + d * L * (a + j() * 0.5) + x * w * (s + j()) + n * h * z for a, s, z in ((-0.5, -0.5, -0.5), (-0.55, 0.45, -0.5), (0.0, -1.0, -0.4), (0.05, 1.0, -0.4), (0.4, -0.6, 0.2), (0.38, 0.62, 0.15), (-0.3, -0.35, 0.75), (-0.28, 0.4, 0.8), (0.12, -0.45, 1.15), (0.1, 0.4, 1.2), (0.95, 0.0, 1.0))]
    return hull(Q, merge=6)


# ==== the head =================================================================================================================
LIPS = [(150, 640), (200, 660), (270, 684), (360, 680), (470, 622), (590, 572), (690, 560), (780, 545)]
STRIPE = [(555, 470), (610, 440), (690, 398), (700, 425), (785, 378), (810, 405), (900, 405), (900, 520), (820, 500), (735, 452), (720, 465), (600, 474)]
ARROW = [(400, 334), (455, 250), (560, 195), (615, 165), (640, 60), (900, 20), (900, 110), (840, 215), (660, 215), (640, 258), (520, 270)]
JAW = [((880, 470), 34, 74), ((800, 580), 32, 84), ((695, 690), 26, 78), ((590, 780), 21, 66), ((490, 856), 17, 50), ((405, 890), 13, 30)]                 # its line: place, half as deep, half as wide


def grown_head(k, c, cord):
    f = Snout(at(330, 512, 88), 185, 180, 3, -36, -15); h = f.h
    k.add("skull", f.rows([((118, 555), (150, 640), 38), ((190, 490), (268, 684), 58), ((300, 345), (440, 640), 78), ((440, 240), (610, 575), 98), ((600, 172), (790, 560), 108), ((770, 105), (900, 480), 94), ((920, 60), (985, 400), 66)]), c["skin"], "head")
    for s in (1, -1):
        k.add(f"brow{s}", tube([f.put(352, 492, 62, s), f.put(420, 420, 86, s), f.put(520, 375, 102, s), f.put(640, 330, 108, s)], [0.016, 0.029, 0.03, 0.012], seg=12), c["skin"], "head")
        k.add(f"cheek{s}", h.put(ell(f.own(790, 400, 84) * (s, 1, 1), (0.05, 0.095, 0.07), rot=(-6, 0, 0))), c["skin"], "head")
        k.add(f"nose{s}", h.put(ell(f.own(255, 590, 42) * (s, 1, 1), (0.028, 0.042, 0.032))), c["skin"], "head")

    def paint(P, C):
        x, y, q = f.seen(P); on = (q[:, 1] < 0.26) & (np.linalg.norm(q, axis=1) < 0.42)
        M = np.array(LIPS, float); C = mix(C, c["deep"], 0.6 * smoothstep(-75, -10, y - np.interp(x, M[:, 0], M[:, 1])) * on)
        C = mix(C, c["zig"], inside(off(x, y, STRIPE), 5) * on); C = mix(C, c["zig"], inside(off(x, y, ARROW), 5) * on * (q[:, 2] > 0))
        roof = smoothstep(-0.72, -0.9, np.gradient(q[:, 2]) * 0 - 1) * 0                                                       # (the roof of the mouth is its own piece)
        return mix(C, c["gum"], roof)
    off = v.off
    # the lower jaw, pale and ringed, the violet of the mouth and the tongue
    def along(spec, dz=0.0, wide=1.0, deep=1.0, a=0, z=None):
        R = []
        for (x, y), d, w in spec[a:z]:
            p = f.own(x, y, 0); R.append(((0, p[1], p[2] + dz), w / SCALE * wide, d / SCALE * deep, d / SCALE * deep))
        return h.put(loft(R, UPZ, sq=2.3, seg=26))
    S = along(JAW); x, y, q = f.seen(S[0]); P = spline([(a, b_, 0) for (a, b_), _, _ in JAW], per=16); n = ((x[:, None] - P[None, :, 0]) ** 2 + (y[:, None] - P[None, :, 1]) ** 2).argmin(1) / (len(P) - 1)
    C = np.tile(srgb(c["belly"]), (len(S[0]), 1)); C = mix(C, c["bellylow"], smoothstep(0.35, 0.0, n) * 0.7); tint(k, "jaw", S, C, "head", surface="scales")
    for i, t in enumerate((0.2, 0.33, 0.46, 0.59, 0.72, 0.84)):
        J = np.array([(*f.own(a, b_, 0)[1:], w / SCALE, d / SCALE) for (a, b_), d, w in JAW]); g = t * (len(J) - 1); r = np.array([np.interp(g, np.arange(len(J)), J[:, m]) for m in range(4)]); T = np.array([np.interp(g + 0.05, np.arange(len(J)), J[:, m]) - np.interp(g - 0.05, np.arange(len(J)), J[:, m]) for m in (0, 1)]); T /= np.linalg.norm(T); N = np.array([T[1], -T[0]]); N = N if N[1] < 0 else -N
        Q = [h((math.cos(a) * r[2] * 1.01, r[0] + N[0] * math.sin(a) * r[3] * 1.02, r[1] + N[1] * math.sin(a) * r[3] * 1.02)) for a in np.radians(np.linspace(-14, 194, 19))]
        k.add(f"jawring{i}", outward(tube(Q, [0.0035] * 19, seg=6, per=1)), c["seam"], "head", fuse=False, surface="scales")
    M = [((850, 480), 34, 66), ((775, 540), 40, 80), ((700, 600), 36, 76), ((620, 690), 22, 60), ((540, 770), 14, 48), ((480, 815), 8, 34)]
    tint(k, "mouth", *(lambda S: (S, mix(np.tile(srgb(c["gum"]), (len(S[0]), 1)), c["throat"], smoothstep(420, 640, f.seen(S[0])[0]))))(along(M)), "head", surface="skin")
    k.add("tongue", along([((720, 610), 16, 38), ((630, 650), 22, 44), ((550, 730), 20, 38), ((465, 805), 14, 28)], dz=0.012), c["tongue"], "head", fuse=False, surface="skin")
    for i, (Q, r) in enumerate(((((475, 800), (395, 850), (350, 905), (330, 950)), (0.022, 0.024, 0.022, 0.018)), (((334, 930), (302, 970), (284, 1020), (278, 1060)), (0.0165, 0.014, 0.011, 0.002)), (((334, 930), (356, 985), (360, 1050), (358, 1095)), (0.0165, 0.012, 0.0115, 0.017)))):
        k.add(f"fork{i}", outward(tube([f.put(a, b_, 0) for a, b_ in Q], r, seg=10, per=5)), c["venom"], "head", fuse=False, surface="skin")
    tree = None
    # fangs, teeth, venom
    F = [((322, 648), (370, 740), (400, 845), 46, 0.0235), ((455, 880), (462, 835), (446, 785), 36, 0.0155)]
    for s in (1, -1):
        for i, (a, b_, z, sd, r) in enumerate(F):
            S = outward(tube([f.put(*a, sd, s), f.put(*b_, sd, s), f.put(*z, sd * 0.9, s)], [r, r * 0.8, 0.0015], seg=10, per=5)); y = f.seen(S[0])[1]
            tint(k, f"fang{s}{i}", S, mix(np.tile(srgb(c["fang"]), (len(y), 1)), c["venom"], smoothstep(728, 690, y) * 0.85) if i == 0 else np.tile(srgb(c["fang"]), (len(y), 1)), "head", surface="shell")
        L = spline([(a, b_, 0) for a, b_ in LIPS[:7]], n=26); tree = tree or surface_of(k, 0.0062, 4)
        k.add(f"lips{s}", outward(tube([f.skin(tree, p[0], p[1] - 16, 40, s)[0] for p in L], np.interp(np.linspace(0, 1, 26), [0, 0.1, 0.85, 1], [0.003, 0.0062, 0.0062, 0.0015]), seg=7, per=1)), c["ink"], "head", fuse=False)
        k.add(f"nostril{s}", outward(tube([h(f.own(a, b_, 66) * (s, 1, 1)) for a, b_ in ((272, 610), (285, 590), (304, 570))], [0.006, 0.0125, 0.006], seg=8, per=3)), c["ink"], "head", fuse=False)
    for i, (a, b_, z, sd, r) in enumerate((((520, 850), (500, 900), (492, 985), 50, 0.0095), ((400, 838), (402, 860), (402, 915), 41, 0.008))):
        k.add(f"drip{i}", outward(tube([f.put(*a, sd), f.put(*b_, sd), f.put(z[0], z[1] - 25, sd), f.put(*z, sd)], [r, r * 0.8, r * 1.7, r * 1.4], seg=10, per=4)), c["venom"], "head", fuse=False, surface="skin")
    # the horn on its nose, the thorns over its brow, the crown and the jaw
    stone(k, "horn", crag([f.put(268, 520, 0), f.put(215, 380, 0), f.put(150, 235, 0), f.put(98, 130, 0), f.put(66, 40, 0)], [0.064, 0.056, 0.037, 0.021, 0.004], 7, 5, 0.13), c, "head", 3)
    for i, (x, y, r) in enumerate(((305, 455, 0.036), (165, 470, 0.03))):
        stone(k, f"foot{i}", hull([f.put(x, y, 26 if i == 0 else 10) + unit(*q) * r for q in np.random.RandomState(i + 4).normal(size=(16, 3))], merge=8), c, "head", i)
    for s in (1, -1):
        for i, (a, b_, sd, sz, L, r) in enumerate((((560, 370), (605, 280), 104, 112, 0, 0.027), ((670, 345), (742, 212), 112, 128, 0, 0.036), ((755, 340), (812, 278), 112, 126, 0, 0.024), ((900, 470), (985, 470), 92, 118, 0, 0.026))):
            p, z = f.put(*a, sd - 12, s), f.put(*b_, sz, s); stone(k, f"thorn{s}{i}", v.spine(p, z - p, np.linalg.norm(z - p), r, h.way((s, 0, 0.4)), sides=6), c, "head", 10 + i)
    for i, (a, b_, r) in enumerate((((345, 320), (300, 290), 0.022), ((390, 285), (368, 208), 0.028), ((475, 235), (452, 165), 0.032))):
        p, z = f.put(*a, 0), f.put(*b_, 0); stone(k, f"crown{i}", v.spine(p, z - p, np.linalg.norm(z - p), r, h.way((1, 0, 0)), sides=6), c, "head", 20 + i)
    return f, paint, (500, 468, 86), (0.049, 0.046), (0.93, -0.32, 0.08)


# ==== the stones ===============================================================================================================
def wear(k, c, cord, f):
    rs = np.random.RandomState(71); n = 0
    def lay(q, a, L, w, h, lean=1.0):
        nonlocal n
        p, d = cord.on(q, a, -0.004); t = -cord.at(q)[1]; s = cord.share([q]); shape = plate(p, d, t * lean + cord.at(q)[3] * rs.uniform(-0.35, 0.35), L, w, h, 100 + n)
        stone(k, f"stone{n}", shape, c, cord.stops[0][1], n, share=lambda P, s=s: {b: np.full(len(P), float(g[0])) for b, g in s.items()}); n += 1
    top = float(cord.k[-1])
    q = 24.2
    while q < top - 2.6:                                                                       # the ridge of thorny plates down its neck
        r = cord.at(q)[4]; g = rs.uniform(0.85, 1.15); a = np.interp(q, [24, 26, 30, 32, 34], [20, 6, 4, 0, 16]); lay(q, a + rs.uniform(-8, 8), 0.075 * g, 0.036 * g, 0.03 * g); q += 0.62 * g * 0.1 / r * 0.95
    # plates in twos and threes on the coils' shoulders and flanks
    for q0, a, m in ((11.4, -66, 3), (12.6, -74, 2), (13.5, -52, 3), (15.2, -70, 3), (16.8, -56, 3), (18.4, -70, 3), (19.8, -54, 3), (20.6, -78, 2), (21.7, -72, 3), (22.8, -80, 3), (23.7, -66, 2), (14.6, 34, 2), (17.6, 38, 2), (19.6, 34, 2)):
        for i in range(m):
            g = rs.uniform(0.85, 1.3); lay(q0 + (i - m / 2) * 0.42 + rs.uniform(-0.08, 0.08), a + (18 if i % 2 else -9) + rs.uniform(-7, 7), 0.078 * g, 0.04 * g, 0.021 * g)
    # the rattle: stones strung on the end of its tail, and a last thorn
    s = cord.share([0.0]); own = lambda P: {b: np.full(len(P), float(g[0])) for b, g in s.items()}
    for i, (x, y, r) in enumerate(((803, 478, 0.05), (812, 520, 0.054), (822, 560, 0.048), (840, 594, 0.036))):
        o = at(512 + (x - 512) * 0.965, y, -214); Q = np.random.RandomState(50 + i).normal(size=(26, 3)); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
        stone(k, f"rattle{i}", hull(o + Q * (r, r, r * 0.78), merge=10), c, cord.stops[0][1], 60 + i, share=own)
        for j in range(3):
            t = 2.1 * j + 0.7 * i; d = unit(math.cos(t), math.sin(t), 0.55); stone(k, f"burr{i}{j}", v.spine(o + d * r * 0.7, d, r * 0.95, r * 0.42, (0, 0, 1)), c, cord.stops[0][1], 70 + 4 * i + j, share=own)
    a = at(512 + (842 - 512) * 0.965, 600, -214); stone(k, "tip", crag([a, a + (0.024, 0.01, 0.045), a + (0.066, 0.034, 0.075)], [0.03, 0.022, 0.003], 6, 9), c, cord.stops[0][1], 80, share=own)


if __name__ == "__main__":
    v.viper(*args(), own=sys.modules[__name__])
