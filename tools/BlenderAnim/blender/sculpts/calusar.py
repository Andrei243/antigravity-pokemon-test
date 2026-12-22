# Calusar, the dancer grown (Carpathia No. 10191), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calusar.py -- <the export's Calusar.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10191-Calusar.jpg) and its brief (CP-dex-4-folk-and-legends.md,
# 191): a tall lean golden hare in a dancer's stance, one foot planted and the other leading with its heel off the ground,
# its fists held wide; the tall carved staff in the near one, green and red ribbons and tassels tied near its top; a white
# shirt worked in dark red at collar, shoulders, cuffs and hem, two embroidered bands crossed over the breast, a red sash
# knotted at the far hip with its tasselled ends flying; white trousers gathered at the knee; dark straps wound round
# the shins under two rows of brass bells, a steel spur at each heel; a black felt hat with a ring of flowers and
# ribbons of pink, green, red and white streaming from both its sides, the long scrolled ears up through it.
#
# The costume's makers are calusel.py's (cloth, stitch, bell, scroll_on, streamer), the body the hares' (iepurel.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, lathe, ring_band, srgb, smoothstep, unit, spline, outward, sibling, args

cl = sibling("calusel"); ce = sibling("cerbel")
ie, lu, mix, loft, lick, foot, leg, tint = cl.ie, cl.lu, cl.mix, cl.loft, cl.lick, cl.foot, cl.leg, cl.tint
FUR, CREAM, LINE, SASH, SASHD, SHIRT, SHIRTD, STITCH, WHITE = cl.FUR, cl.CREAM, cl.LINE, cl.SASH, cl.SASHD, cl.SHIRT, cl.SHIRTD, cl.STITCH, cl.WHITE
FELT, FELTD, STRAP, STRAP2, STEEL = "#3A3230", "#241E1D", "#362924", "#7A3A2A", "#A9ADB8"
STAFF, STAFFD, STAFFL, TASSEL = "#8A5A36", "#54341F", "#B07C4C", "#B08450"
RED, GREEN, PINK = "#C8282A", "#2F8A44", "#E0B4A8"

# Skeleton: body (0, 0, 0.62), arms (+-0.13, 0, 0.7), head (0, 0, 0.78), ears (+-0.05, 0, 0.97), legs (+-0.07, 0, 0.46),
# tail (0, 0.11, 0.46).
VOXEL, SMOOTH = 0.0088, 4
FISTR, STAFFWAY = np.array([0.335, -0.005, 0.605]), unit(0.25, 0.03, 0.97)
FISTL = np.array([-0.298, -0.155, 0.63])
KNEER, ANKLER = np.array([0.166, -0.03, 0.262]), np.array([0.206, 0.03, 0.085])
KNEEL, ANKLEL = np.array([-0.122, -0.072, 0.288]), np.array([-0.092, 0.018, 0.135])
TAIL = [(0.02, 0.1, 0.475), (0.07, 0.15, 0.475), (0.115, 0.178, 0.515), (0.124, 0.17, 0.57), (0.11, 0.145, 0.61)]
TAILR = [0.03, 0.043, 0.046, 0.036, 0.012]
Z = (0.845, 0.815, 0.775, 0.72, 0.66, 0.6, 0.555, 0.51, 0.47, 0.43)
WIDE = (0.05, 0.053, 0.1, 0.12, 0.117, 0.1, 0.093, 0.118, 0.146, 0.174)
DEEP = (0.048, 0.05, 0.072, 0.09, 0.09, 0.081, 0.075, 0.094, 0.114, 0.136)


def add_body(k):
    k.add("neck", loft([((0, 0.0, 0.79), 0.044, 0.042, 0.042), ((0.0, -0.012, 0.83), 0.045, 0.043, 0.043), ((0.0, -0.02, 0.87), 0.05, 0.048, 0.05)], (0, 1, 0)), FUR, "head")
    k.add("breast", ell((0, -0.012, 0.79), (0.045, 0.04, 0.035)), CREAM, "body")
    f = unit(0.86, -0.1, -0.24); k.shaft = ie.fist(k, "R", FISTR, f, -np.cross(STAFFWAY, f), 0.056, CREAM, LINE, "armR", thumb=-1, grip=0.3)
    k.add("wristR", tube([(0.26, 0.002, 0.632), FISTR - f * 0.02], [0.031, 0.032]), FUR, "armR")
    f = unit(-0.75, -0.62, -0.06); ie.fist(k, "L", FISTL, f, (0.5, -0.72, -0.35), 0.056, CREAM, LINE, "armL", thumb=1)
    k.add("wristL", tube([(-0.24, -0.1, 0.642), FISTL - f * 0.02], [0.031, 0.032]), FUR, "armL")
    leg(k, "shinR", [(KNEER + (0.004, 0.004, -0.016), 0.04, 0.041, 0.043), ((0.182, -0.006, 0.19), 0.041, 0.042, 0.045), (ANKLER, 0.034, 0.036, 0.037), ((0.214, 0.024, 0.055), 0.036, 0.04, 0.036)], FUR, "legR")
    foot(k, "R", (0.205, 0.062), (0.282, -0.125), 0.112, 0.07, CREAM, LINE, "legR", toes=3)
    leg(k, "shinL", [(KNEEL + (0.004, 0.01, -0.016), 0.04, 0.041, 0.043), ((-0.106, -0.028, 0.212), 0.04, 0.041, 0.044), (ANKLEL, 0.033, 0.035, 0.036), ((-0.098, 0.012, 0.1), 0.035, 0.038, 0.034)], FUR, "legL")
    foot(k, "L", (-0.084, 0.045), (-0.192, -0.155), 0.11, 0.065, CREAM, LINE, "legL", toes=3, lift=0.082)
    lu.brush(k, "tail", TAIL, TAILR, FUR)


def head_frame(k):
    return ie.Frame(k, (0.0, -0.038, 0.905), 0.112, yaw=-15, pitch=0, roll=3)


def add_ears(k, F):
    tones = (FUR, cl.LINING, cl.LININGD, cl.TIP); W = 0.112
    r = F.at((0.42, 0.14, 0.72)); q = np.array([0.33, 0.07, 1.205]) - r
    a = ie.ear(k, "earR", [r, r + q * (0.24, 0.2, 0.34), r + q * (0.6, 0.5, 0.71), r + q], W, (0.4, -0.88, 0.1), "earR", tones, tip=0.8, down=0.26, lined=(0.1, 0.9), line=0.72)
    cl.scroll_on(k, "scrollR", a, W, cl.SWIRL, "earR", r=0.044); cl.scroll_on(k, "scrollRb", a, W, cl.SWIRL, "earR", behind=True, flip=-1, r=0.044)
    r = F.at((-0.3, 0.2, 0.8)); q = np.array([0.08, 0.1, 1.272]) - r
    b = ie.ear(k, "earL", [r, r + q * (0.12, 0.2, 0.33), r + q * (0.46, 0.5, 0.7), r + q], W, (-0.5, 0.86, 0.06), "earL", tones, tip=0.8, down=0.24, lined=(0.1, 0.9), line=0.72)
    cl.scroll_on(k, "scrollL", b, W, cl.SWIRL, "earL", behind=True, r=0.044); cl.scroll_on(k, "scrollLb", b, W, cl.SWIRL, "earL", flip=-1, r=0.044)


def folds(u, t):
    return cl.shirt_folds(np.interp(u, [0, 0.69, 1], [0, 0.6, 1]), t)


def band_on(k, name, a, b, half, behind=False, n=50, m=7, lift=0.0075):
    """An embroidered band over the shirt between two places (x, z), before or behind it: dark red with a chain of diamonds."""
    zz = np.array(Z)[::-1]; U, W = np.linspace(0, 1, n), np.linspace(-1, 1, m); a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); s = np.array([-d[1], d[0]])
    G = a[None, None] + (b - a) * U[:, None, None] + s * half * W[None, :, None]; x, z = G[..., 0], G[..., 1]
    w, dp = np.interp(z, zz, WIDE[::-1]), np.interp(z, zz, DEEP[::-1]); y = np.sqrt(np.clip(1 - (x / w) ** 2, 0.02, 1)) * dp; e = 1 if behind else -1
    P = np.stack([x * 1.02, e * (y + lift), z], -1); N = np.stack([x / w ** 2, e * y / dp ** 2, np.zeros_like(x)], -1); N /= np.linalg.norm(N, axis=2, keepdims=True)
    V = np.vstack([P.reshape(-1, 3), (P - N * 0.007).reshape(-1, 3)]); o = n * m; I = lambda i, j: i * m + j; Q = []
    for i in range(n - 1):
        Q += [f for j in range(m - 1) for f in ([I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)], [o + I(i, j), o + I(i, j + 1), o + I(i + 1, j + 1), o + I(i + 1, j)])]
        Q += [[I(i, 0), o + I(i, 0), o + I(i + 1, 0), I(i + 1, 0)], [I(i, m - 1), I(i + 1, m - 1), o + I(i + 1, m - 1), o + I(i, m - 1)]]
    for j in range(m - 1):
        Q += [[I(0, j), I(0, j + 1), o + I(0, j + 1), o + I(0, j)], [I(n - 1, j), o + I(n - 1, j), o + I(n - 1, j + 1), I(n - 1, j + 1)]]
    uu, vv = np.meshgrid(U, W, indexing="ij"); C = np.tile(srgb(STITCH), (o, 1)); q = np.abs((uu.ravel() * 7) % 1 - 0.5) * 2 + np.abs(vv.ravel()) / 0.72
    C[(q < 0.95) & (q > 0.3)] = srgb(WHITE)
    tint(k, name, outward((V, Q)), np.vstack([C, C]), "body", surface="cloth")


def tassel(k, name, top, d, r, colour, bone, share=None):
    """A tassel: a knot, a skirt of threads and its own line round the neck."""
    d = unit(*d); top = np.array(top, float); j = lambda V: V
    V, F = lathe(top, d, [(0, 0), (r * 0.62, r * 0.25), (r * 0.7, r * 0.8), (r * 0.42, r * 1.15), (r * 0.75, r * 1.7), (r * 1.05, r * 3.2), (r * 0.75, r * 3.5), (0, r * 3.1)], seg=16)
    h = (V - top) @ d; i = np.arange(len(V)); c = np.tile(srgb(colour), (len(V), 1)); c[(i % 2 == 0) & (h > r * 1.4)] *= 0.72; c[np.abs(h - r * 1.15) < r * 0.1] *= 0.55
    tint(k, name, outward((V, F)), c, bone, share=share, surface="cloth")


def add_costume(k):
    skirt = cl.skirt(0.54, 0.44)
    cl.cloth(k, "shirt", [(0, 0, z) for z in Z], WIDE, DEEP, cl.shirt_colours, "body", folds=folds, nu=42, nv=100, dense=((0, 0.1), (0.865, 0.99)), share=skirt)
    sl = dict(folds=cl.sleeve_folds, nu=26, nv=52, dense=cl.SEWN); w = (0.05, 0.062, 0.06, 0.066, 0.06, 0.052)
    cl.cloth(k, "sleeveR", [(0.06, 0, 0.765), (0.145, 0.002, 0.722), (0.215, 0.006, 0.668), (0.3, 0.0, 0.62)], w, w, cl.sleeve_colours(), "armR", **sl)
    cl.cloth(k, "sleeveL", [(-0.06, 0, 0.765), (-0.145, -0.012, 0.722), (-0.205, -0.055, 0.668), (-0.268, -0.128, 0.638)], w, w, cl.sleeve_colours(), "armL", front=(0.35, -0.92, 0.1), **sl)
    for s in (1, -1):
        for e in (0, 1):
            band_on(k, f"cross{s}{e}", (0.066 * s, 0.798), (-0.088 * s, 0.578), 0.019, behind=e == 1, lift=0.0075 if s > 0 else 0.012)
    wrap = lambda u, t: np.tile(srgb(SASH), (len(u), 1)) * (1 - 0.35 * smoothstep(0.7, 1.0, np.abs(np.sin(u * math.pi * 3 + 1.2 * np.sin(2 * math.pi * t))))[:, None])
    cl.cloth(k, "sash", [(0, 0, 0.592), (0, 0, 0.564), (0, 0, 0.532)], (0.108, 0.105, 0.122), (0.092, 0.089, 0.102), wrap, "body", folds=lambda u, t: 1 + 0.03 * np.abs(np.sin(u * math.pi * 3 + 1.2 * np.sin(2 * math.pi * t))), nu=20, nv=64, within=SASHD, tuck=0.004)
    fly = cl.skirt(0.57, 0.47, part=0.95)
    n = np.array([-0.058, -0.083, 0.562]); FACE = (0.52, -0.85, 0.25)
    k.add("knot", outward(ell(n, (0.026, 0.02, 0.031), rot=(0, 20, -25), sub=3)), SASHD, "body", fuse=False, surface="cloth")
    for i, (P, c) in enumerate((([n, n + (-0.05, -0.035, -0.03), n + (-0.1, -0.05, -0.052), n + (-0.142, -0.075, -0.072)], SASH), ([n, n + (-0.034, -0.04, -0.045), n + (-0.066, -0.06, -0.09), n + (-0.098, -0.09, -0.122)], "#C82220"), ([n, n + (0.0, -0.034, -0.05), n + (-0.006, -0.058, -0.098), n + (-0.022, -0.08, -0.134)], SASH))):
        cl.streamer(k, f"end{i}", P, [0.026, 0.034, 0.036, 0.026], c, "body", face=FACE, twist=(0, 10, -14, 6), thick=0.007, share=fly)
        tassel(k, f"tassel{i}", P[-1], unit(*(np.array(P[-1]) - P[-2])) + (0, 0, -0.5), 0.0165, "#C82220", "body", share=fly)
    # white trousers, gathered into the straps under the knee
    def linen(u, t):
        a = 2 * math.pi * t; return mix(np.tile(srgb(SHIRT), (len(u), 1)), SHIRTD, 0.5 * smoothstep(0.35, 1.0, np.cos(6 * a + 5 * u)) * smoothstep(0.6, 0.9, u))
    puff = lambda u, t: 1 + 0.05 * smoothstep(0.55, 0.9, u) * np.cos(2 * math.pi * t * 9) + 0.035 * np.cos(2 * math.pi * t * 4 + 7 * u) * smoothstep(0.1, 0.4, u)
    def hang(side):
        return lambda V: {f"leg{side}": smoothstep(0.52, 0.43, V[:, 2]), "body": 1 - smoothstep(0.52, 0.43, V[:, 2])}
    r = (0.05, 0.07, 0.08, 0.083, 0.076, 0.046)
    cl.cloth(k, "trouserR", [(0.045, 0.0, 0.52), (0.082, -0.01, 0.425), (0.142, -0.032, 0.335), (0.168, -0.029, 0.25)], r, r, linen, "legR", folds=puff, nu=24, nv=50, share=hang("R"))
    cl.cloth(k, "trouserL", [(-0.045, 0.0, 0.52), (-0.078, -0.034, 0.44), (-0.122, -0.078, 0.362), (-0.12, -0.066, 0.276)], r, r, linen, "legL", folds=puff, nu=24, nv=50, share=hang("L"))
    # the straps, the bells and the spurs
    V0 = np.array([0.52, -0.85, 0.17])
    for side, kn, an, m in (("R", KNEER, ANKLER, (0.182, -0.006, 0.19)), ("L", KNEEL, ANKLEL, (-0.106, -0.028, 0.212))):
        ln = spline([kn + (0, 0, 0.02), np.array(m), an, an + (0.004 if side == "R" else -0.006, -0.006, -0.03)], n=41); at = lambda t: np.array([np.interp(t, np.linspace(0, 1, 41), ln[:, i]) for i in range(3)])
        way = lambda t: unit(*(at(min(1, t + 0.05)) - at(max(0, t - 0.05)))); bone = f"leg{side}"
        k.add(f"cuff{side}", ring_band(at(0.12), way(0.12), 0.055, 0.034, thick=0.009, nu=41), STRAP, bone, fuse=False, surface="leather")
        k.add(f"cuffred{side}", ring_band(at(0.2), way(0.2), 0.0555, 0.018, thick=0.011, nu=41), STRAP2, bone, fuse=False, surface="leather")
        for i, (t, q) in enumerate(((0.4, 0.34), (0.47, -0.4), (0.6, 0.36))):
            d = way(t); d = unit(*(d + np.cross(d, unit(0.52, -0.85, 0)) * q)); k.add(f"strap{side}{i}", ring_band(at(t), d, 0.049 - 0.008 * t, 0.017, thick=0.007, nu=37), STRAP, bone, fuse=False, surface="leather")
        k.add(f"anklet{side}", ring_band(at(0.82), way(0.82), 0.0445, 0.034, thick=0.009, nu=41), STRAP, bone, fuse=False, surface="leather")
        for row, (t, R, E, s) in enumerate(((0.2, 0.072, (-1.45, -0.72, 0.0, 0.72, 1.45), 0.0205), (0.78, 0.06, (-1.3, -0.45, 0.45, 1.3), 0.0175))):
            d = way(t); a = unit(*(V0 - d * (V0 @ d))); b = np.cross(d, a); c = at(t)
            for i, e in enumerate(E):
                o = a * math.cos(e) + b * math.sin(e); cl.bell(k, f"bell{side}{row}{i}", c + o * R + (0, 0, -0.012), unit(*(o * 0.4 + (0, 0, -1.0))), s, bone)
        # the spur stands off the heel behind the ankle
        h = at(0.62); back = unit(0.55, 0.83, 0.12); star = [((0.027 if i % 2 == 0 else 0.012) * math.cos(math.pi * i / 7), (0.027 if i % 2 == 0 else 0.012) * math.sin(math.pi * i / 7)) for i in range(14)]
        k.add(f"stem{side}", tube([h + back * 0.03, h + back * 0.078], [0.009, 0.0075], seg=10, per=2), STEEL, bone, fuse=False, surface="metal")
        k.add(f"spur{side}", slab(star, h + back * 0.088, back, (0, 0, 1), 0.01), STEEL, bone, fuse=False, surface="metal")


def add_staff(k):
    c, _ = k.shaft; d = STAFFWAY; lo, hi, r = -0.3, 0.385, 0.0205; b = "armR"
    e1 = unit(*np.cross(d, (0, 1, 0))); e2 = np.cross(d, e1); ns, na = 120, 18; S = np.linspace(lo, hi, ns); A = np.linspace(0, 2 * math.pi, na, endpoint=False)
    ss, aa = np.meshgrid(S, A, indexing="ij"); R = r * (1 + 0.04 * np.sin(ss * 21)); C = np.tile(srgb(STAFF), (ss.size, 1)).reshape(ns, na, 3)
    u = (ss - lo) / (hi - lo)
    for t, w in ((0.05, 0.006), (0.085, 0.006), (0.2, 0.006), (0.31, 0.006), (0.58, 0.006), (0.635, 0.006), (0.86, 0.006), (0.94, 0.006), (0.975, 0.006)):
        C[np.abs(u - t) < w] = srgb(STAFFD)
    for a, z, n in ((0.1, 0.185, 3), (0.215, 0.295, 3), (0.65, 0.76, 3), (0.875, 0.925, 3)):
        q = np.abs((aa / (2 * math.pi) * n) % 1 - 0.5) * 2 + np.abs((u - a) / (z - a) - 0.5) * 2; m = (u > a) & (u < z)
        C[m & (q < 1.0) & (q > 0.5)] = srgb(STAFFD); C[m & (q <= 0.5)] = srgb(STAFFL)
    V = [(c + d * ss[..., None] + (e1 * np.cos(aa)[..., None] + e2 * np.sin(aa)[..., None]) * R[..., None]).reshape(-1, 3), np.array([c + d * lo, c + d * hi])]
    F = [[i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j] for i in range(ns - 1) for j in range(na)] + [[ns * na, (j + 1) % na, j] for j in range(na)] + [[ns * na + 1, (ns - 1) * na + j, (ns - 1) * na + (j + 1) % na] for j in range(na)]
    tint(k, "staff", outward((np.vstack(V), F)), np.vstack([C.reshape(-1, 3), np.tile(srgb(STAFFL), (2, 1))]), b, surface="leaf")
    tie = c + d * 0.262; out = unit(0.75, -0.55, 0); FACE = (0.52, -0.85, 0.2)
    for i, (o, col) in enumerate(((0.0, GREEN), (0.012, RED))):
        k.add(f"wound{i}", ring_band(tie - d * o, unit(*(d + out * 0.2)), 0.0225, 0.011, thick=0.006, nu=25), col, b, fuse=False, surface="cloth")
    p = tie + out * 0.026
    cl.streamer(k, "tie0", [p, p + (0.045, -0.012, -0.03), p + (0.07, -0.02, -0.075), p + (0.09, -0.024, -0.12)], [0.014, 0.022, 0.024, 0.026], GREEN, b, face=FACE, twist=(0, 14, -16, 10))
    cl.streamer(k, "tie1", [p, p + (0.03, -0.014, -0.036), p + (0.045, -0.02, -0.078), p + (0.068, -0.022, -0.108)], [0.014, 0.02, 0.022, 0.024], RED, b, face=FACE, twist=(0, -14, 12, -10))
    for i, (x, h) in enumerate(((0.004, 0.15), (0.042, 0.168))):
        q = p + (x, -0.02, -h); k.add(f"thread{i}", tube([p, p + (x * 0.6, -0.018, -h * 0.5), q], [0.0055, 0.005, 0.005], seg=7, per=4), TASSEL, b, fuse=False, surface="cloth"); tassel(k, f"tuft{i}", q, (0.05, 0, -1), 0.0145, TASSEL, b)


def add_hat(k, F):
    prof = [(0, 0.62), (0.84, 0.6), (1.3, 0.58), (1.36, 0.62), (1.3, 0.67), (0.86, 0.71), (0.8, 0.76), (0.77, 1.2), (0.7, 1.28), (0.58, 1.27), (0, 1.22)]
    V, Q = lathe((0, 0.1, 0), (0, 0, 1), [(r, z) for r, z in prof], seg=52); rad = np.hypot(V[:, 0], V[:, 1] - 0.1); a = np.arctan2(V[:, 1] - 0.1, V[:, 0])
    m = smoothstep(0.85, 1.36, rad); V = V + np.stack([0 * a, 0 * a, 0.08 + m * (0.1 * np.cos(2 * a) - 0.05 + 0.02 * np.cos(5 * a + 1)) - 0.12 * (V[:, 1] < -9)], 1)
    F.add("hat", outward((V, Q)), FELT, fuse=False, surface="cloth")
    F.add("hatband", lathe((0, 0.1, 0.8), (0, 0, 1), [(0.7, 0), (0.86, 0.0), (0.84, 0.14), (0.7, 0.14)], seg=44), FELTD, fuse=False, surface="cloth")
    B = ce.Bunch(); cols = (("#CF2A2C", "#8E1420", "#F0C23C"), ("#2F68C4", "#1C4590", "#F2D35A"), ("#EFC13A", "#D0902A", "#A8641E"), ("#CF2A2C", "#8E1420", "#F0C23C"), ("#EFC13A", "#D0902A", "#A8641E"), ("#2F68C4", "#1C4590", "#F2D35A"), ("#C64A6A", "#8E2A48", "#F2D35A"))
    A = (-93, -124, -58, -154, -28, 178, 2, 32, 142, 62, 108); W = (0, 1, 1, 2, 3, 5, 4, 6, 0, 1, 2); R = (0.33, 0.29, 0.3, 0.27, 0.29, 0.25, 0.27, 0.23, 0.26, 0.25, 0.26)
    for i, (g, w, r) in enumerate(zip(A, W, R)):
        g = math.radians(g); o = np.array([math.cos(g), math.sin(g), 0]); p = F.at(o * 1.0 + (0, 0.1, 0.96 + 0.05 * (i % 2)))
        B.flower(p, F.way(o + (0, 0, 0.45)), r * F.g, None, *cols[w], turn=i * 0.7, cup=0.18)
        for s in (1, -1):
            t = np.array([-o[1], o[0], 0]) * s; B.leaf(F.at(o * 0.98 + t * 0.12 + (0, 0.1, 0.94)), F.way(t * 0.9 + o * 0.35 + (0, 0, 0.75 if (i + (s > 0)) % 2 else -0.05)), 0.4 * F.g, 0.17 * F.g, "#4E9A48", "#2F6E34", face=F.way(o + (0, 0, 0.4)))
    B.put(k, "flowers", "head")
    fall = lambda V: {"head": 1 - 0.55 * smoothstep(0.94, 0.72, V[:, 2]), "body": 0.55 * smoothstep(0.94, 0.72, V[:, 2])}; FACE = (0.52, -0.85, 0.1)
    for i, (col, r, e, w) in enumerate(((PINK, (-1.1, 0.1, 0.6), (-0.372, 0.0, 0.795), 0.024), (GREEN, (-1.08, 0.24, 0.6), (-0.34, 0.03, 0.732), 0.03), (RED, (-1.02, 0.38, 0.6), (-0.268, 0.05, 0.69), 0.03), (WHITE, (-0.95, 0.5, 0.6), (-0.21, 0.09, 0.68), 0.026),
                                         (RED, (1.05, 0.46, 0.6), (0.318, 0.1, 0.742), 0.032), (WHITE, (1.0, 0.56, 0.6), (0.268, 0.12, 0.7), 0.027), (GREEN, (0.9, 0.68, 0.6), (0.226, 0.13, 0.685), 0.03), (PINK, (0.5, 0.95, 0.6), (0.06, 0.17, 0.72), 0.026), (RED, (-0.2, 1.02, 0.6), (-0.04, 0.18, 0.7), 0.028))):
        a, b = F.at(r), np.array(e); q = b - a
        cl.streamer(k, f"stream{i}", [a, a + q * (0.36, 0.4, 0.2) + (0, 0.01, 0), a + q * (0.72, 0.75, 0.58), b], [w * 0.8, w, w * 1.05, w * 1.1], col, "head", face=FACE, twist=(0, 12 * (-1) ** i, -14 * (-1) ** i, 10), share=fall)


def skin(F):
    def colour(P, C):
        x, y, z = P.T; q = F.back(P); hd = smoothstep(1.45, 1.35, np.linalg.norm(q * (1, 0.72, 0.9), axis=1)) * (z > 0.79)
        C = cl.jaw_paint(F, P, C, hd)
        C = mix(C, CREAM, smoothstep(-0.02, -0.035, y) * (z < 0.86) * (z > 0.76) * (np.abs(x) < 0.05) * (1 - hd))
        return mix(C, CREAM, smoothstep(0.155, 0.163, y) * (z > 0.44) * (z < 0.64))
    return colour


def add_fur(k, F):
    fur = ie.Fur(k, VOXEL, SMOOTH, 23); g = F.g; soft = dict(flick=0.16, wild=0.3, sway=0.16, ridge=0.26, thick=0.0045, lift=0.006)
    for s, side in ((1, "R"), (-1, "L")):
        fur.tier(f"ruff{side}", [F.at(np.array(p) * (s, 1, 1)) for p in ((0.76, 0.2, 0.2), (0.82, 0.24, -0.14), (0.7, 0.22, -0.56), (0.35, 0.1, -0.84))], F.way((0.5 * s, 1, -0.5)), 5, 0.42 * g, 0.14 * g, FUR, "head", **soft)
    cl.whisker_spikes(k, F, (((0.66, -0.22, -0.02), (0.92, -0.04, -0.02), (1.16, 0.12, 0.06), 0.15, FUR), ((0.66, -0.24, -0.26), (0.96, -0.04, -0.34), (1.24, 0.14, -0.34), 0.17, FUR), ((0.58, -0.24, -0.5), (0.84, -0.06, -0.68), (1.06, 0.1, -0.82), 0.17, CREAM)))
    for i, (P, w) in enumerate((([(0.02, -0.86, 0.5), (0.03, -0.96, 0.4), (0.0, -1.0, 0.26), (-0.05, -1.0, 0.14)], 0.1), ([(-0.12, -0.84, 0.5), (-0.17, -0.94, 0.42), (-0.23, -0.95, 0.32), (-0.3, -0.92, 0.26)], 0.08))):
        F.add(f"lock{i}", lick(P, [w * 0.9, w, w * 0.62, 0.01], (0.1, -0.9, 0.3), 0.5), FUR, fuse=False)
    for i, (x, L) in enumerate(((0.0, 0.07), (-0.022, 0.05), (0.022, 0.05))):
        k.add(f"bib{i}", lick([(x, -0.034, 0.83), (x * 1.1, -0.054, 0.805), (x * 0.8, -0.062, 0.83 - L)], [0.016, 0.015, 0.003], (0, -1, 0.1), 0.5), CREAM, "body", fuse=False)
    lu.brush_fur(fur, "brush", TAIL, TAILR, ((0.14, 0, 360, 6, 0.052, FUR), (0.38, 80, 280, 5, 0.055, CREAM), (0.38, -80, 80, 4, 0.055, FUR), (0.6, 70, 290, 5, 0.052, CREAM), (0.6, -70, 70, 3, 0.052, FUR)), end=(6, 0.066, 0.016, (CREAM, FUR)), flick=0.2)
    return fur


def calusar(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    F = head_frame(k)
    cl.dancer_head(F, long=1.08)
    fur = add_fur(k, F)
    ie.toelines(k, fur.tree)
    ie.mouth(F, fur.tree, cl.INK, r=0.03, line=((0.0, -0.58), (0.14, -0.68), (0.28, -0.66), (0.42, -0.55), (0.52, -0.4)))
    for s in (1, -1):
        F.add(f"brow{s}", lick([np.array(p) * (s, 1, 1) for p in ((0.12, -0.98, 0.2), (0.3, -0.94, 0.34), (0.52, -0.82, 0.44), (0.7, -0.58, 0.44))], [0.05, 0.08, 0.07, 0.01], (0.3 * s, -0.85, 0.4), 0.5), cl.BROW, fuse=False)
    add_ears(k, F)
    add_costume(k)
    add_staff(k)
    add_hat(k, F)
    ie.build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.007, wband=0.024)
    lu.eyes(k, F, (0.5, -0.76, 0.02), (0.62, -0.78, 0.06), (0.37, 0.3), cl.EYE, cl.dancer_eye(), FUR, cl.INK, line=0.16, lift=0.005)
    k.export(out)


if __name__ == "__main__":
    calusar(*args())
