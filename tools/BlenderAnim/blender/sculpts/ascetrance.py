# Ascetrance (No. 2308 of our own, grown from Medicham) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ascetrance.py -- <the export's Ascetrance.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2308-Ascetrance.jpg): Medicham come to rest in the air, cross-legged:
# its pink gone to a deep crimson, its pale skin to slate; the cap and its bulb are gone and the two lobes have become
# balls bound in gold over its ears, with a third, of light, on its brow; the baggy trousers folded under it and
# drifting away below in long sashes edged with gold; eyes shut, one hand raised, one open in its lap, wrists and ankles
# bound; and behind its head a ring of light.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, smoothstep, unit, spline, frames, on_ell, outward, polygon, eye_look, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
caster = sibling("cerberhound").caster
steady = sibling("tripluma").steady

SKIN, SHADE, LIGHT, INK = "#7B8993", "#59656F", "#97A5AE", "#1D2027"
RED, REDDK, REDLT, WINE = "#A21E38", "#6C1229", "#BA3148", "#432436"
GOLD, WRAP, WRAPDK = "#D9A441", "#A59586", "#756A60"
HALO, GEM = ("#FFFBE2", "#FFE680", "#F3BE45"), "#FFE78E"
CAM = unit(0.52, -0.85, 0.17)

H = np.array([0.0, -0.004, 0.9])


# ==== the head ======================================================================================================================
def add_head(b):
    b.add("skull", ell(H, (0.066, 0.076, 0.07)), SKIN, "head")
    b.add("face", tube([(0, -0.028, 0.885), (0, -0.036, 0.845), (0, -0.043, 0.812)], [0.049, 0.0405, 0.0235], seg=20), SKIN, "head")
    b.add("cheekbone", ell((0.036, -0.04, 0.866), (0.02, 0.028, 0.013), rot=(0, -18, 0)), SKIN, "head", mirror=True)
    b.add("nose", tube([(0, -0.076, 0.9), (0, -0.087, 0.878), (0, -0.0885, 0.8615)], [0.0085, 0.0085, 0.0105], seg=12), SKIN, "head")
    b.add("neck", tube([(0, 0.014, 0.735), (0, 0.008, 0.775), (0, 0.0, 0.83)], [0.037, 0.0305, 0.034], seg=18), SKIN, "head")
    b.paint(lambda P: 0.5 * inside(P[:, 2] - 0.853 + 1.1 * (np.abs(P[:, 0]) - 0.026), 0.014) * inside(P[:, 1] + 0.012, 0.014) * (P[:, 2] > 0.79) * smoothstep(0.012, 0.028, np.abs(P[:, 0])), SHADE, on=["face", "skull"])
    b.paint(lambda P: 0.7 * inside(P[:, 2] - 0.802, 0.012) * (P[:, 2] > 0.75), SHADE, on=["neck"])
    b.paint(lambda P: 0.6 * smoothstep(0.92, 0.965, P[:, 2]), LIGHT, on=["skull"])


def add_face(b, tree):
    face = caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))
    P = [(0.0, 0.8335), (0.009, 0.835), (0.0185, 0.832)]
    b.add("lips", outward(tube(face([p[0] for p in P], [p[1] for p in P], [0.001] * 3), [0.0042, 0.0038, 0.0018], seg=8, per=5)), "#363B45", "head", fuse=False, mirror=True, surface="skin")
    # the ball of light on its brow, in a thin gold seat
    p, n = on_ell(H, (0.066, 0.076, 0.07), (0, -1, 0.42))
    b.add("seat", lathe(p - n * 0.006, n, [(0, 0), (0.0215, 0), (0.0235, 0.005), (0.0215, 0.01), (0, 0.01)], seg=24), GOLD, "head", fuse=False, surface="metal")
    V, F = ell(p + n * 0.006, (0.0178, 0.0178, 0.0178), sub=3); q = np.clip((V - p) @ unit(-0.15, -0.9, 0.42) / 0.024, 0, 1)
    b.add("gem", (V, F), None, "head", tint=ramp(q, [(0, "#F2B93E"), (0.55, "#FFDF72"), (0.95, "#FFFBE6")]), fuse=False, glow=GEM)


BALL, BR = np.array([0.105, 0.006, 0.897]), np.array([0.043, 0.055, 0.055])


def add_balls(b):
    """The balls over its ears, bound in gold: a boss at the pole, a ring round it, and a scallop of six to the rim."""
    def on(t, a, lift=0.001):
        t, a = math.radians(t), math.radians(a)
        return on_ell(BALL, BR, (math.cos(t), math.sin(t) * math.cos(a), math.sin(t) * math.sin(a)), lift)[0]
    V, F = ell(BALL, BR, sub=4); d = (V - BALL) / BR; t = np.degrees(np.arccos(np.clip(d[:, 0], -1, 1)))
    b.add("ball", (V, F), None, "head", tint=ramp(t, [(0, REDLT), (24, REDLT), (30, RED), (85, "#8C1A32"), (120, REDDK)]), fuse=False, mirror=True, surface="shell")
    st = dict(fuse=False, mirror=True, surface="metal")
    for nm, tt, r in (("inner", 29, 0.0042), ("outer", 92, 0.005)):
        L = [on(tt, a) for a in range(0, 361, 15)]
        b.add(f"band{nm}", outward(tube(L, [r] * len(L), seg=8, per=1)), GOLD, "head", **st)
    for i in range(6):
        L = [on(29 + 41 * math.sin(math.pi * s) ** 0.75, 60 * i + 60 * s) for s in np.linspace(0, 1, 11)]
        b.add(f"scallop{i}", outward(tube(L, [0.0036] * 11, seg=6, per=1)), GOLD, "head", **st)


def add_halo(b):
    c, R, r = np.array([0, 0.088, 0.898]), 0.15, 0.0135; n, m = 72, 14; V, C, F = [], [], []
    for i in range(n):
        a = 2 * math.pi * i / n; e = np.array([math.cos(a), 0, math.sin(a)])
        for j in range(m):
            w = 2 * math.pi * j / m; V.append(c + e * (R + r * math.cos(w)) + np.array([0, 1.0, 0]) * r * 0.8 * math.sin(w)); C.append(abs(math.cos(w)))
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j] for i in range(n) for j in range(m)]
    b.add("halo", outward((np.array(V), F)), None, "head", tint=ramp(C, [(0, HALO[0]), (0.5, HALO[0]), (0.8, HALO[1]), (1, HALO[2])]), fuse=False, glow=HALO[1])


# ==== the trunk and the folded legs ============================================================================================
def add_trunk(b):
    b.add("chest", ell((0, 0.008, 0.692), (0.084, 0.053, 0.062)), SKIN, "body")
    b.add("pec", ell((0.04, -0.024, 0.702), (0.041, 0.026, 0.032), rot=(0, 12, 0)), SKIN, "body", mirror=True)
    b.add("trap", tube([(0.02, 0.016, 0.768), (0.06, 0.014, 0.75), (0.092, 0.01, 0.737)], [0.024, 0.024, 0.024], seg=12), SKIN, "body", mirror=True)
    b.add("waist", tube([(0, 0.006, 0.65), (0, 0.002, 0.6), (0, 0.002, 0.54)], [0.061, 0.0485, 0.056], seg=22), SKIN, "body")
    under = lambda P: P[:, 2] - (0.677 + 7.5 * (np.abs(P[:, 0]) - 0.042) ** 2)          # the breast's lower line
    b.paint(lambda P: 0.85 * inside(under(P), 0.004) * smoothstep(-0.032, -0.008, under(P)) * (P[:, 1] < -0.015) * (np.abs(P[:, 0]) < 0.085), SHADE, on=["chest", "pec", "waist"])
    b.paint(lambda P: 0.7 * inside(np.abs(P[:, 0]) - 0.0045, 0.004) * (P[:, 1] < -0.02) * (P[:, 2] < 0.74), SHADE, on=["chest", "pec", "waist"])
    b.paint(lambda P: 0.5 * smoothstep(0.03, 0.055, np.abs(P[:, 0])) * (P[:, 2] < 0.655), SHADE, on=["waist"])


LEG = [(0.05, 0.03, 0.487), (0.125, 0.0, 0.492), (0.198, -0.052, 0.466), (0.202, -0.1, 0.424), (0.13, -0.143, 0.396), (0.066, -0.152, 0.385)]
LEGR = [0.074, 0.083, 0.08, 0.068, 0.056, 0.036]


def add_lap(b):
    b.add("seat_", ell((0, 0.018, 0.478), (0.118, 0.096, 0.064)), RED, "body")
    b.add("trouser", tube(LEG, LEGR, seg=22), RED, "body", mirror=True)
    b.paint(lambda P: 0.75 * inside(P[:, 2] - 0.425 - 0.35 * (np.abs(P[:, 0]) - 0.1) * 0, 0.035), REDDK, on=["trouser", "seat_"])
    b.paint(lambda P: 0.55 * smoothstep(0.5, 0.56, P[:, 2]), REDLT, on=["trouser"])
    # a few long folds, out from the waist and in toward the ankle
    for pts, w in (([(0.075, -0.06, 0.53), (0.13, -0.075, 0.5), (0.18, -0.118, 0.47)], 0.0055), ([(0.07, -0.08, 0.49), (0.115, -0.085, 0.462), (0.15, -0.115, 0.448)], 0.006),
                   ([(0.075, -0.18, 0.4), (0.13, -0.2, 0.41), (0.2, -0.165, 0.43)], 0.005), ([(0.08, -0.17, 0.37), (0.14, -0.19, 0.37), (0.21, -0.15, 0.385)], 0.0055), ([(0.16, 0.03, 0.57), (0.215, 0.0, 0.54), (0.26, -0.04, 0.49)], 0.005)):
        L = spline(pts, n=30); g = np.sin(np.pi * np.linspace(0.04, 0.96, 30)) ** 0.6
        def fold(P, L=L, g=g, w=w):
            Q = np.column_stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]]); D = np.linalg.norm(Q[:, None] - L[None], axis=2); i = D.argmin(1)
            d = np.linalg.norm((Q - L[i]) * (1, 0.35, 1), axis=1); return 0.7 * inside(d - w * g[i], 0.0035)
        b.paint(fold, REDDK, on=["trouser"])


def wrap(b, name, pts, r, bone, turns=5):
    """Strips of cloth wound round a limb: a tube with a step at each turn, dark in the step."""
    L = spline(pts, n=turns * 6 + 1); t = np.linspace(0, 1, len(L)) * turns; f = t % 1.0
    R0 = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, len(r)), r)
    V, F = tube(L, R0 * (0.95 + 0.1 * f), seg=14, per=1); i = np.argmin(((V[:, None] - L[None]) ** 2).sum(2), 1)
    b.add(name, outward((V, F)), None, bone, tint=ramp(f[i], [(0, WRAPDK), (0.2, WRAP), (1, "#B5A594")]), fuse=False, surface="cloth")


def foot(b, name, ankle, toe, up):
    a, t, u = np.array(ankle), np.array(toe), unit(*up); d = unit(*(t - a)); s = np.cross(d, u); L = np.linalg.norm(t - a)
    b.add(name, outward(tube([a - d * 0.01, a + d * L * 0.35 + u * 0.004, a + d * L * 0.78, t], [0.0225, 0.025, 0.0245, 0.0175], seg=14, per=5)), SKIN, "body", fuse=False)
    for i, q in enumerate((-1.0, -0.45, 0.1, 0.62, 1.1)):
        o = t + s * q * 0.0175 - d * abs(q - 0.1) * 0.006
        b.add(f"{name}toe{i}", ell(o + d * 0.008, (0.0088, 0.0105, 0.0088) if i else (0.0112, 0.0125, 0.0105), sub=2), SKIN if i % 2 else LIGHT, "body", fuse=False)


def add_feet(b):
    # the +X leg crosses in front, its foot out on the other side; the -X leg's comes out under it
    wrap(b, "ankleA", [(0.078, -0.153, 0.386), (0.03, -0.17, 0.376), (-0.01, -0.176, 0.364)], [0.034, 0.029, 0.0265], "body")
    foot(b, "footA", (-0.012, -0.176, 0.363), (-0.108, -0.166, 0.326), (0, -0.55, 0.8))
    wrap(b, "ankleB", [(-0.074, -0.142, 0.378), (-0.03, -0.142, 0.36), (0.012, -0.142, 0.343)], [0.034, 0.029, 0.0265], "body")
    foot(b, "footB", (0.014, -0.142, 0.342), (0.112, -0.146, 0.312), (0, -0.55, 0.8))


# ==== the arms, a mesh of their own ============================================================================================
def add_arms(b):
    for s, P, r in ((1, [(0.094, 0.01, 0.728), (0.128, 0.012, 0.67), (0.157, -0.004, 0.61), (0.122, -0.066, 0.618), (0.083, -0.108, 0.634)], (0.034, 0.03, 0.0265, 0.025, 0.0195)),
                    (-1, [(-0.094, 0.01, 0.728), (-0.13, 0.012, 0.668), (-0.158, -0.004, 0.604), (-0.118, -0.07, 0.588), (-0.072, -0.108, 0.578)], (0.034, 0.03, 0.0265, 0.025, 0.0195))):
        bone = "armR" if s > 0 else "armL"
        b.add(f"arm{s}", tube(P, r, seg=16), SKIN, bone)
        b.add(f"deltoid{s}", ell((0.1 * s, 0.01, 0.722), (0.036, 0.036, 0.042), rot=(0, -20 * s, 0)), SKIN, bone)
    b.paint(lambda P: 0.7 * inside(P[:, 2] - 0.602 - 0.05 * (P[:, 1] < -0.02), 0.01), SHADE)
    # the raised hand: two fingers up, the others bent to the thumb
    h = np.array([0.075, -0.118, 0.655])
    b.add("palmA", ell(h, (0.022, 0.015, 0.0265), rot=(0, 12, 0)), SKIN, "armR")
    for i, (q, r) in enumerate((([(-0.006, -0.002, 0.014), (-0.014, -0.004, 0.05), (-0.0195, -0.004, 0.087)], 0.0096), ([(0.008, 0.0, 0.014), (0.0065, -0.002, 0.052), (0.002, -0.002, 0.096)], 0.0096),
                                ([(0.018, -0.002, 0.012), (0.024, -0.016, 0.034), (0.012, -0.034, 0.03), (-0.004, -0.036, 0.018)], 0.0088), ([(0.022, -0.002, 0.0), (0.03, -0.018, 0.012), (0.018, -0.034, 0.008)], 0.0085),
                                ([(-0.014, -0.004, -0.01), (-0.025, -0.02, 0.0), (-0.01, -0.034, 0.013)], 0.0095))):
        b.add(f"fingerA{i}", tube([h + p for p in np.array(q)], np.linspace(1.0, 0.82, len(q)) * r, seg=10), SKIN, "armR")
    b.paint(lambda P: 0.55 * smoothstep(0.08, 0.095, -P[:, 1]), LIGHT, on=["palm", "finger"])
    # the open hand in its lap, palm up, thumb and first finger closed in a ring
    h = np.array([-0.043, -0.124, 0.574])
    b.add("palmB", ell(h, (0.028, 0.023, 0.0135), rot=(0, 5, 0)), SKIN, "armL")
    for i, (q, r) in enumerate((([(0.016, 0.01, 0.0), (0.045, 0.01, -0.004), (0.068, 0.007, 0.0)], 0.0092), ([(0.018, 0.0, 0.0), (0.05, -0.006, -0.004), (0.074, -0.01, 0.002)], 0.0092),
                                ([(0.016, -0.014, 0.002), (0.044, -0.022, 0.004), (0.05, -0.022, 0.026), (0.03, -0.02, 0.038)], 0.009), ([(-0.006, -0.02, 0.004), (0.004, -0.024, 0.026), (0.026, -0.021, 0.037)], 0.0095))):
        b.add(f"fingerB{i}", tube([h + p for p in np.array(q)], np.linspace(1.0, 0.82, len(q)) * r, seg=10), SKIN, "armL")
    wrap(b, "wrapA", [(0.14, -0.034, 0.612), (0.112, -0.078, 0.622), (0.086, -0.105, 0.633)], [0.0305, 0.028, 0.0235], "armR")
    wrap(b, "wrapB", [(-0.138, -0.04, 0.596), (-0.108, -0.082, 0.586), (-0.076, -0.106, 0.579)], [0.0305, 0.028, 0.0235], "armL")


# ==== the cloth =====================================================================================================================
def cloth(b, name, pts, left, right, face=CAM, twist=None, dark=0.0, thick=0.0105, bow=0.16, per=7):
    """A sash: a strip along a curve, its half widths each side at every point (nought at the end draws a tip), bowed a
    little across, edged on both faces with gold and a wine band inside it; its back and its dips darker."""
    L = spline(pts, per=per); m = len(L); s = np.linspace(0, 1, m); g = lambda q: np.maximum(np.interp(s, np.linspace(0, 1, len(q)), q), 7e-4)
    l, r = g(left), g(right); T, A, B = frames(L, face=face)
    if twist is not None:
        w = np.radians(np.interp(s, np.linspace(0, 1, len(twist)), twist))[:, None]; A, B = A * np.cos(w) + B * np.sin(w), B * np.cos(w) - A * np.sin(w)
    U = np.array([-1, -0.87, -0.86, -0.68, -0.67, 0, 0.67, 0.68, 0.86, 0.87, 1.0]); K = len(U)
    base = [GOLD, GOLD, WINE, WINE, None, None, None, WINE, WINE, GOLD, GOLD]
    V, C = [], []
    for side in (1, -1):
        for i in range(m):
            wide = l[i] + r[i]
            for u, c in zip(U, base):
                x = (l[i] if u < 0 else r[i]) * u
                V.append(L[i] + A[i] * x + B[i] * (wide * 0.5 * bow * (1 - u * u) + side * thick / 2))
                lit = np.clip(0.5 + 0.5 * B[i][2] * side + 0.25 * (side > 0), 0, 1)
                q = srgb(REDDK) + (srgb(RED) - srgb(REDDK)) * np.clip((0.25 + lit) * (1 - dark), 0, 1) if c is None else srgb(c) * (1 - 0.35 * dark)
                C.append(q)
    o = m * K; F = []
    for i in range(m - 1):
        for j in range(K - 1):
            a = i * K + j; F += [[a, a + 1, a + K + 1, a + K], [o + a, o + a + K, o + a + K + 1, o + a + 1]]
        a = i * K; F += [[a, a + K, o + a + K, o + a], [a + K - 1, o + a + K - 1, o + a + 2 * K - 1, a + 2 * K - 1]]
    e = (m - 1) * K
    F += [[j, o + j, o + j + 1, j + 1] for j in range(K - 1)] + [[e + j, e + j + 1, o + e + j + 1, o + e + j] for j in range(K - 1)]
    b.add(name, outward((np.array(V), F)), None, "body", tint=np.array(C), fuse=False, surface="cloth")


def band(b, tree, name, pts, w, d):
    """The edge of the hip cloth lying on the thighs: a line cast along d, gold either side of wine."""
    L = spline(pts, per=6); T = np.gradient(L, axis=0); d = unit(*d); S = np.cross(T, d); S /= np.linalg.norm(S, axis=1, keepdims=True); m = len(L)
    U = np.array([-1, -0.56, -0.55, 0.55, 0.56, 1.0]); G = np.zeros((2, m, 6, 3))
    for i in range(m):
        for j, u in enumerate(U):
            q = L[i] + S[i] * w * u; h = tree.ray_cast((q - d * 0.5).tolist(), d.tolist())[0]; p = np.array(h) if h is not None else q
            G[0, i, j], G[1, i, j] = p - d * 0.0065, p + d * 0.005
    V = G.reshape(-1, 3); o = m * 6; F = []
    for i in range(m - 1):
        for j in range(5):
            a = i * 6 + j; F += [[a, a + 1, a + 7, a + 6], [o + a, o + a + 6, o + a + 7, o + a + 1]]
        a = i * 6; F += [[a, a + 6, o + a + 6, o + a], [a + 5, o + a + 5, o + a + 11, a + 11]]
    e = (m - 1) * 6
    F += [[j, o + j, o + j + 1, j + 1] for j in range(5)] + [[e + j, e + j + 1, o + e + j + 1, o + e + j] for j in range(5)]
    C = np.array([srgb(c) for c in (GOLD, GOLD, WINE, WINE, GOLD, GOLD)] * (2 * m))
    b.add(name, outward((V, F)), None, "body", tint=C, fuse=False, mirror=True, surface="cloth")


def add_sash(b, tree):
    # the wound waistband
    P = [(0, 0.0)]
    for i in range(4):
        z = 0.018 * i; P += [(0.064 + 0.004 * (3 - i), z + 0.002), (0.072 + 0.004 * (3 - i), z + 0.009), (0.063 + 0.004 * (3 - i), z + 0.0165)]
    V, F = lathe((0, 0.002, 0.516), (0.02, -0.03, 1), P + [(0, 0.073)], seg=40); V[:, 1] = 0.002 + (V[:, 1] - 0.002) * 0.86
    b.add("waistband", (V, F), None, "body", tint=ramp((V[:, 2] - 0.516) / 0.018 % 1.0, [(0, REDDK), (0.3, RED), (0.65, REDLT), (1, REDDK)]), fuse=False, surface="cloth")
    band(b, tree, "hipband", [(0.062, -0.052, 0.55), (0.092, -0.042, 0.56), (0.124, -0.012, 0.57), (0.137, 0.026, 0.56), (0.126, 0.058, 0.54)], 0.0135, (0, 0.15, -1))
    # the sashes: the long ones stream back on +X, where both cameras see them
    cloth(b, "sash0", [(0.085, 0.07, 0.43), (0.165, 0.105, 0.35), (0.205, 0.115, 0.265), (0.165, 0.09, 0.195), (0.19, 0.08, 0.15), (0.262, 0.085, 0.124)], [0.03, 0.044, 0.05, 0.05, 0.045, 0], [0.03, 0.044, 0.05, 0.05, 0.034, 0])
    cloth(b, "sash1", [(0.13, 0.075, 0.475), (0.215, 0.115, 0.472), (0.27, 0.135, 0.432), (0.325, 0.15, 0.434), (0.372, 0.16, 0.462)], [0.02, 0.026, 0.027, 0.024, 0], [0.02, 0.026, 0.027, 0.02, 0], twist=[0, 10, 20, 0, -10])
    cloth(b, "sash2", [(0.12, 0.085, 0.44), (0.212, 0.13, 0.412), (0.285, 0.152, 0.362), (0.322, 0.155, 0.296), (0.302, 0.15, 0.232)], [0.026, 0.035, 0.039, 0.038, 0.0], [0.026, 0.035, 0.039, 0.03, 0.0])
    cloth(b, "sash3", [(0.0, -0.062, 0.42), (-0.004, -0.082, 0.31), (-0.034, -0.1, 0.228), (-0.098, -0.108, 0.196), (-0.15, -0.108, 0.172), (-0.215, -0.1, 0.182)], [0.04, 0.046, 0.046, 0.04, 0.034, 0], [0.04, 0.046, 0.046, 0.044, 0.04, 0])
    cloth(b, "sash4", [(-0.05, 0.06, 0.43), (-0.055, 0.07, 0.32), (-0.03, 0.066, 0.235), (-0.04, 0.05, 0.18), (-0.012, 0.045, 0.12)], [0.036, 0.044, 0.044, 0.036, 0], [0.036, 0.044, 0.044, 0.04, 0], dark=0.45)
    cloth(b, "sash5", [(0.045, 0.045, 0.42), (0.056, 0.05, 0.32), (0.074, 0.04, 0.24), (0.056, 0.03, 0.185)], [0.032, 0.038, 0.036, 0], [0.032, 0.038, 0.03, 0], dark=0.55)
    cloth(b, "sash6", [(-0.115, 0.07, 0.445), (-0.185, 0.095, 0.392), (-0.228, 0.1, 0.312), (-0.205, 0.09, 0.244), (-0.243, 0.085, 0.192)], [0.026, 0.035, 0.038, 0.035, 0], [0.026, 0.035, 0.038, 0.028, 0])
    cloth(b, "sash7", [(-0.13, 0.065, 0.475), (-0.215, 0.09, 0.468), (-0.27, 0.1, 0.424), (-0.322, 0.105, 0.436)], [0.02, 0.026, 0.024, 0], [0.02, 0.026, 0.02, 0])


# ==== the eyes, shut in every state but one =======================================================================================
LID, HALF = "#66737D", (0.0275, 0.0215)
EYE = [(-1.0, -0.25), (-0.7, 0.3), (-0.2, 0.68), (0.35, 0.72), (0.8, 0.4), (1.0, -0.05), (0.75, -0.55), (0.3, -0.86), (-0.25, -0.88), (-0.72, -0.62)]
EYE = [tuple(p[:2]) for p in spline([(u, v, 0) for u, v in EYE], per=4, closed=True)]


def arc_look(tilt=0.0, bend=0.42):
    """The lid, dark as its socket, and the heavy line of its lashes."""
    def f(u, v):
        C = np.tile(srgb(LID), (len(u), 1)); y = -0.2 - bend * (1 - u * u) + tilt * u
        w = 0.27 * np.sqrt(np.clip(1.05 - u * u, 0, 1)); C[np.abs(v - y) < w] = srgb(INK); return C
    return f


def ascetrance(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_head(b)
    tree = b.skin(0.0058); add_face(b, tree)
    add_trunk(b)
    head = k.parts; k.parts = []; add_lap(b); lap = b.skin(0.007); k.parts = head + k.parts
    add_balls(b); add_halo(b); add_feet(b); add_sash(b, lap)
    b.build(voxel=0.0062, smooth=4, band=0.005, wband=0.03)
    E = []
    for s in (1, -1):
        n = unit(0.4 * s, -0.9, 0.0); p = np.array(tree.ray_cast((0.03 * s, -0.4, 0.884), (0, 1.0, 0))[0]); E.append((steady(k, p, n, reach=0.0026), n))
    add_arms(b)
    b.build(voxel=0.0058, smooth=3, band=0.005, wband=0.02, name="arms")
    def eyes(state):
        f = {"Open": arc_look(), "Shut": arc_look(), "Fierce": arc_look(0.42, 0.12), "Smile": arc_look(0.0, -0.5)}.get(state) or eye_look("Squeeze", None, srgb(LID), srgb(INK), line=0.2)
        for s, (p, n) in zip((1, -1), E):
            k.decal(p, n, HALF, f if s > 0 else (lambda u, v, f=f: f(-u, v)), eps=0.004, rings=24, segs=72, outline=polygon([(s * u, v) for u, v in EYE][::s]))
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    ascetrance(*args())
