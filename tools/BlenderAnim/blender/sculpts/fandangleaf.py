# Fandangleaf (No. 6549 of our own, grown from Lilligant-Hisui) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fandangleaf.py -- <the export's Fandangleaf.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/6549-Fandangleaf.jpg): the leaf dancer grown up: a slim green figure on
# long legs whose feet stand on their points, a skirt of white petals over dark saw-edged leaves, open in front, a great
# red and orange bloom for a head-dress over a small painted face, streamers of leaf turning yellow at their ends, and in
# each hand an open pleated fan of leaf with a white flower edged in orange across it.
# Helpers other scripts may take: petal (a cupped petal or a leaf whose tip curls, coloured by any function of place),
# fan (a pleated fan with a pattern on both its faces and its sticks).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, tri, sibling, args

gr = sibling("glacirune"); Bird, ramp, vane = gr.Bird, gr.ramp, gr.vane
cutout = sibling("totemsight").cutout
ex = sibling("excavabbit"); solid, eyes_of = ex.solid, ex.eyes_of
so = sibling("somnarna")
brush = sibling("pyropaladin").brush
ease = sibling("aurelias").ease

SKIN, SKINLT, MID, DARK = "#8DB268", "#A6C47E", "#5E9552", "#3F7845"
FACE, HAIR, YELLOW, LIME = "#A7BC80", "#437F48", "#E0AE38", "#9AAE3E"
FIRE, ORANGE, DEEP = "#D2432E", "#E8873A", "#9E2D26"
WHITE, WHITESH, VEIN = "#C6CCC3", "#93A78C", "#6D9A50"
LEAFDK, LEAFMD = "#33613A", "#5B8F45"
FAN, FANLT, FANDK, FANOR = "#548A40", "#74A855", "#2F5A2C", "#D9793A"
MARK, INK = "#C4603A", "#2A2018"

OVAL = (0.34, 0.62, 0.88, 1.0, 0.98, 0.84, 0.56, 0.03)
LEAFY = (0.3, 0.6, 0.9, 1.0, 0.92, 0.74, 0.5, 0.26, 0.02)


def petal(b, name, p, d, n, L, W, colour, bone, arc=30.0, cup=0.25, nu=15, nv=11, shape=OVAL, thick=0.009, saw=0.0, teeth=7, twist=0.0, mirror=False, surface="leaf", power=1.0):
    """
    A petal or a leaf from p along d, its face along n: L long and W wide, its line turning toward n by arc degrees on its
    way to the tip (below nought: away), its sides raised by cup of the half width; saw cuts its edge into teeth.
    colour(t, u, face): t along it, u across it (-1 to 1), face 1 on its own side and -1 behind.
    """
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d)
    t = np.linspace(0, 1, nu); q = np.radians(arc) * t ** power; T = np.cos(q)[:, None] * d + np.sin(q)[:, None] * n; N = np.cos(q)[:, None] * n - np.sin(q)[:, None] * d
    M = p + np.vstack([[0, 0, 0], np.cumsum((T[1:] + T[:-1]) / 2 * L / (nu - 1), 0)])
    w = np.maximum(W / 2 * np.interp(t, np.linspace(0, 1, len(shape)), shape), 0.0012); u = np.linspace(-1, 1, nv)
    if saw:
        w = w * (1 - saw * ((t * teeth) % 1.0)) + 0.0008
    S = np.cos(np.radians(twist) * t)[:, None] * s + np.sin(np.radians(twist) * t)[:, None] * N; N = np.cross(T, -S) if np.cross(T, -S)[0] @ N[0] > 0 else np.cross(T, S)
    G = M[:, None] + S[:, None] * (u[None] * w[:, None])[..., None] + N[:, None] * ((cup * u[None] ** 2 - 0.06 * np.exp(-(u[None] / 0.12) ** 2)) * w[:, None])[..., None]
    h = thick / 2 * (0.4 + 0.6 * np.sqrt(np.clip(1 - u ** 2, 0, 1)))[None, :, None]
    V, F = solid(np.concatenate([G + N[:, None] * h, (G - N[:, None] * h)[:, ::-1]], 1))
    tt, uu = np.repeat(t, nv), np.tile(u, nu); A, B = colour(tt, uu, 1).reshape(nu, nv, 3), colour(tt, uu, -1).reshape(nu, nv, 3)
    K = np.concatenate([A, B[:, ::-1]], 1).reshape(-1, 3); K = np.vstack([K, K[:1], K[-1:]])
    b.add(name, (V, F), None, bone, tint=np.clip(K, 0, 1), fuse=False, mirror=mirror, surface=surface)


def sheeted(top, low):
    """Two grids of places (n x m x 3), a face and its back, made one closed piece whose every rim is a strip: for a sheet whose end is
    no point (a fan's edge, a hem)."""
    n, m = top.shape[:2]; V = np.concatenate([top, low[:, ::-1]], 1).reshape(-1, 3); c = 2 * m
    F = [[i * c + j, i * c + (j + 1) % c, i * c + c + (j + 1) % c, i * c + c + j] for i in range(n - 1) for j in range(c)]
    F += [[j + 1, j, c - 1 - j, c - 2 - j] for j in range(m - 1)] + [[(n - 1) * c + q for q in (j, j + 1, c - 2 - j, c - 1 - j)] for j in range(m - 1)]
    return outward((V, F))


def mix(A, B, m):
    return A * (1 - m[:, None]) + B * m[:, None]


def fan(b, name, o, x, y, R, a0, a1, bone, folds=12, petals=4, mirror=False, thick=0.0065, deep=0.0036):
    """An open fan about o in the plane of x and y: R long, from a0 to a1 degrees, folds pleats, each with a lit and a shaded side;
    the same flower of white points edged in orange on both its faces, its bare sticks inside it, a stout stick at each end."""
    o, x, y = np.array(o, float), unit(*x), unit(*y); n = np.cross(x, y); m = folds * 2 + 1; fine = 5
    a = np.radians(np.linspace(a0, a1, m)); A = np.interp(np.arange((m - 1) * fine + 1) / fine, np.arange(m), a); zig = np.interp(np.arange((m - 1) * fine + 1) / fine, np.arange(m), np.where(np.arange(m) % 2, 1.0, -1.0))
    side = (np.arange((m - 1) * fine + 1) // fine) % 2; side = np.append(side[:-1], side[-2])
    r = np.concatenate([[0.04, 0.2, 0.345, 0.355], np.linspace(0.38, 0.88, 26), [0.92, 1.0]]); nr, na = len(r), len(A)
    edge = 1.0 - 0.055 * (zig < 0) * 1.0 - 0.0275 * (np.abs(zig) < 0.9)
    rr = r[:, None] * np.where(r[:, None] > 0.9, 1 - (1 - edge[None]) * (r[:, None] - 0.9) / 0.1, 1.0); dep = deep * np.clip(r / 0.5, 0.25, 1.4)[:, None] * zig[None]
    G = o + (rr * R * np.cos(A)[None])[..., None] * x + (rr * R * np.sin(A)[None])[..., None] * y + dep[..., None] * n
    V, F = sheeted(G + n * thick / 2, G - n * thick / 2)
    f = (A - A[0]) / (A[-1] - A[0]); ph = np.abs((f * petals) % 1.0 - 0.5) * 2          # 0 on a petal's middle, 1 between two
    RR, PH, SD = np.meshgrid(r, ph, indexing="ij")[0].ravel(), np.tile(ph, nr), np.tile(side, nr)
    wide = np.interp(RR, [0.35, 0.44, 0.56, 0.7, 0.86], [1.1, 1.06, 0.92, 0.58, 0.0]); q = PH / np.maximum(wide, 1e-3)
    C = np.where(SD[:, None] > 0, srgb(FANLT), srgb(FAN)); out_ = (RR > 0.352) & (RR < 0.86)
    C[out_ & (q < 1.0)] = srgb("#CDD0C4"); C[out_ & (q < 0.82)] = srgb(FANOR); C[out_ & (q < 0.5)] = srgb("#CDD0C4")
    C[(RR > 0.352) & (RR < 0.4 + 0.1 * (1 - PH))] = srgb(FANOR)
    C *= np.where(SD[:, None] > 0, 1.0, 0.86)
    stick = RR <= 0.352; C[stick] = np.where((np.abs(np.tile(zig, nr)[stick]) > 0.9)[:, None] & (np.tile(zig, nr)[stick] > 0)[:, None], srgb("#5A9048"), srgb("#1D3A1E")); C[(RR > 0.33) & (RR < 0.366)] = srgb("#2A4A26")
    C = C.reshape(nr, na, 3); K = np.concatenate([C, C[:, ::-1]], 1).reshape(-1, 3)
    b.add(name, (V, F), None, bone, tint=K, fuse=False, mirror=mirror, surface="leaf")
    for i, t in enumerate((a0 - 1.0, a1 + 1.0)):
        g = x * math.cos(math.radians(t)) + y * math.sin(math.radians(t))
        b.add(f"{name}guard{i}", outward(tube([o - g * R * 0.1, o + g * R * 0.5, o + g * R * 1.02], [0.0075, 0.007, 0.0062], seg=10, per=3)), "#3F7434", bone, fuse=False, mirror=mirror, surface="leaf")
    b.add(f"{name}pin", outward(ell(o, (0.0095, 0.0135, 0.0095), sub=2)), "#2F5A2C", bone, fuse=False, mirror=mirror, surface="leaf")


# --- the figure --------------------------------------------------------------------------------------------------------------
H, HR = np.array([0, -0.012, 0.622]), np.array([0.0605, 0.056, 0.066])
FLOWER = np.array([0, 0.006, 0.664])
WRIST = np.array([0.158, -0.05, 0.43])


def chin(V):
    V = V.copy(); lo = np.clip(-V[:, 2], 0, 1); V[:, 0] *= 1 - 0.42 * lo ** 2; V[:, 1] *= 1 - 0.18 * lo ** 2; return V


LEG = {1: [(0.027, 0.002, 0.405), (0.043, -0.018, 0.3), (0.043, -0.034, 0.215), (0.041, -0.02, 0.13), (0.04, -0.022, 0.06), (0.042, -0.052, 0.019)],
       -1: [(-0.027, 0.004, 0.405), (-0.043, 0.004, 0.3), (-0.043, -0.002, 0.215), (-0.04, 0.028, 0.13), (-0.04, 0.036, 0.06), (-0.041, 0.008, 0.019)]}


def add_figure(b):
    b.add("chest", ell((0, -0.004, 0.512), (0.047, 0.036, 0.038)), MID, "body")
    b.add("waist", tube([(0, -0.002, 0.5), (0, 0, 0.455), (0, 0.002, 0.42)], [0.039, 0.0285, 0.038]), MID, "body")
    b.add("hips", ell((0, 0.004, 0.408), (0.05, 0.042, 0.034)), MID, "body")
    b.add("neck", tube([(0, 0.002, 0.53), (0, -0.002, 0.585)], [0.0195, 0.0165]), SKIN, "head")
    b.add("head", ell(H, HR, deform=chin), FACE, "head")
    b.add("hair", ell(H + (0, 0.016, 0.006), (0.0635, 0.052, 0.066)), HAIR, "head")
    b.add("shoulder", ell((0.043, 0.0, 0.533), (0.021, 0.02, 0.019)), SKIN, "arm{s}", mirror=True)
    b.add("arm", tube([(0.043, 0.0, 0.533), (0.078, 0.004, 0.497), (0.112, 0.0, 0.466), WRIST], [0.0185, 0.0165, 0.0165, 0.0125]), SKIN, "arm{s}", mirror=True)
    b.add("palm", ell(WRIST + (0.006, -0.004, -0.006), (0.0155, 0.0135, 0.0155)), DARK, "arm{s}", mirror=True)
    for s, sd in ((1, "R"), (-1, "L")):
        b.add("leg" + sd, tube(LEG[s], [0.036, 0.0325, 0.0235, 0.0245, 0.0148, 0.0135]), SKIN, "leg" + sd)
        t = np.array(LEG[s][-1]); b.add("foot" + sd, tube([np.array(LEG[s][-2]) + (0, 0.004, -0.004), (np.array(LEG[s][-2]) + t) / 2 + (0, -0.003, 0), t + (0, -0.004, -0.001)], [0.0165, 0.0165, 0.0125]), DARK, "leg" + sd)
    # the bodice: a leaf-pointed neckline, darker sides that draw in to the waist; bare shoulders
    ang = lambda P: np.arctan2(P[:, 0], -P[:, 1])
    neck = lambda P: 0.527 - 0.021 * np.exp(-(ang(P) / 0.3) ** 2) + 0.008 * tri(ang(P) * 1.6 + 0.5) - P[:, 2]
    b.paint(lambda P: inside(-neck(P), 0.0022) * 0 + inside(-neck(P), 0.0022) * 0 + (1 - inside(-neck(P), 0.0022)), SKIN, on=["chest"])
    b.paint(lambda P: inside(np.abs(P[:, 2] - 0.47) - (0.012 + 0.34 * np.abs(P[:, 0])) + 0.014 * tri(P[:, 2] * 45), 0.0025), DARK, on=["chest", "waist"])
    # the forearms run dark in long points, and the feet
    b.paint(lambda P: smoothstep(0.075, 0.125, np.abs(P[:, 0])), MID, on=["arm"])
    b.paint(lambda P: smoothstep(0.122, 0.146, np.abs(P[:, 0])), DARK, on=["arm", "palm"])
    b.paint(lambda P: inside(P[:, 2] - 0.068 - 0.03 * np.clip(tri(np.arctan2(P[:, 0] - np.sign(P[:, 0]) * 0.031, -P[:, 1] + 0.01) * 0.64), -0.2, 1), 0.0022), DARK, on=["leg", "foot"])
    # the hairline: hair down both cheeks and to a point over the brow
    def hairline(P):
        q = P - H; x = np.abs(q[:, 0]); z = q[:, 2]
        face = (q[:, 1] < -0.006) & (x < 0.0535 - 0.35 * np.clip(-z - 0.01, 0, 1)) & (z < 0.021 + 0.9 * np.minimum(x, 0.02) - 0.55 * np.clip(x - 0.02, 0, 1))
        return 1.0 - face
    b.paint(hairline, HAIR, on=["head", "hair"])
    b.paint(lambda P: ((P[:, 1] < H[1] - 0.006) * 1.0) * (1 - hairline(P)), FACE, on=["head", "hair"])
    # fingers over the fan's root
    for i, (dx, dz) in enumerate(((0.016, 0.004), (0.02, -0.005), (0.018, -0.014))):
        p = WRIST + (dx, -0.012, dz)
        b.add(f"finger{i}", outward(tube([p + (-0.012, 0.004, 0.004), p + (0.0, -0.007, 0.001), p + (0.009, -0.001, -0.003)], [0.006, 0.0058, 0.0045], seg=9, per=3)), "#4E8A4E", "arm{s}", fuse=False, mirror=True)


def fiery(seed=0.0, deep=False):
    """Red petals with flames of orange running up from the root and a lit edge."""
    a, c = (ORANGE, FIRE) if not deep else ("#C2502E", DEEP)
    def f(t, u, face):
        j = 0.13 * tri(u * 2.1 + seed) + 0.07 * tri(u * 5.3 + seed * 2)
        C = ramp(t - j * (t > 0.08), [(0, "#A8532A"), (0.1, "#D97A34"), (0.42, a), (0.49, c), (0.84, c), (0.9, "#DD5C34" if not deep else c), (1, "#E8743A" if not deep else c)])
        C = mix(C, np.tile(srgb(a), (len(t), 1)), 0.75 * smoothstep(0.8, 0.96, np.abs(u)) * smoothstep(0.3, 0.5, t))
        return C * (1.0 if face < 0 else 0.8)
    return f


def golden(t, u, face):
    j = 0.12 * tri(u * 2.4)
    return ramp(t - j, [(0, "#F2B23E"), (0.28, "#F2A83E"), (0.36, "#E8823A"), (0.8, "#E5762F"), (1, "#EFA04A")]) * (1.0 if face < 0 else 0.82)


def add_flower(b):
    q = np.array([0, 0, 1.0]); n = 0
    def ring(count, turn, r, z, rise, L, W, arc, cup, colour, jit=0.0, tip=(0.42, 0.74, 0.96, 1.0, 0.9, 0.66, 0.34, 0.02)):
        nonlocal n
        for i in range(count):
            a = 2 * math.pi * (i + turn) / count; o = np.array([math.sin(a), -math.cos(a), 0]); e = math.radians(rise + jit * math.sin(i * 2.7))
            petal(b, f"bloom{n}", FLOWER + o * r + q * z, o * math.cos(e) + q * math.sin(e), -o * math.sin(e) + q * math.cos(e), L * (1 + 0.07 * math.sin(i * 1.9 + n)), W, colour(i), "head", arc=arc, cup=cup, shape=tip, thick=0.011, nu=17, nv=11, twist=6 * (-1) ** i); n += 1
    full = (0.46, 0.78, 0.97, 1.0, 0.97, 0.86, 0.6, 0.05)
    ring(8, 0.5, 0.044, -0.002, -12, 0.15, 0.115, 62, 0.42, lambda i: fiery(i * 0.37), 5)
    ring(6, 0.0, 0.046, 0.006, 4, 0.158, 0.136, 96, 0.5, lambda i: fiery(i * 0.31 + 0.2), 3, full)
    ring(6, 0.5, 0.032, 0.012, 30, 0.142, 0.115, 66, 0.5, lambda i: golden, 0, full)
    ring(6, 0.0, 0.016, 0.022, 56, 0.138, 0.1, 34, 0.5, lambda i: fiery(i * 0.4, True), 0, full)
    b.add("heart", outward(ell(FLOWER + (0, 0, 0.045), (0.04, 0.04, 0.042), sub=2)), "#C25A2C", "head", fuse=False)
    b.add("calyx", outward(ell(FLOWER + (0, 0.004, -0.004), (0.058, 0.054, 0.022), sub=3)), HAIR, "head", fuse=False)


def add_streamers(b):
    st = [(0, HAIR), (0.3, "#4C8A45"), (0.5, "#8AA63E"), (0.7, "#D2AC3A"), (1, "#E4B03C")]
    wd = np.array([0.45, 0.72, 0.9, 1.0, 0.86, 0.7, 0.78, 0.6, 0.03])
    for i, (P, w) in enumerate((([(0.052, 0.012, 0.652), (0.098, 0.04, 0.634), (0.142, 0.064, 0.648), (0.172, 0.078, 0.676), (0.192, 0.088, 0.672)], 0.0125),
                                ([(0.05, 0.02, 0.634), (0.096, 0.05, 0.594), (0.15, 0.078, 0.588), (0.186, 0.092, 0.56), (0.182, 0.09, 0.518)], 0.0145),
                                ([(0.05, 0.004, 0.642), (0.083, 0.014, 0.628), (0.108, 0.02, 0.629), (0.128, 0.022, 0.65)], 0.0105),
                                ([(0.034, 0.036, 0.624), (0.064, 0.074, 0.572), (0.1, 0.1, 0.536), (0.11, 0.108, 0.488)], 0.0135))):
        L = spline(P, n=24); t = np.linspace(0, 1, 24); W = w * np.interp(t, np.linspace(0, 1, 9), wd)
        shp, f, g, s = vane(L, W, W * (1 - 0.35 * (np.abs(t - 0.45) < 0.03)), (0.35, -0.9, 0.3), 0.013, 0)
        b.add(f"stream{i}", shp, None, "head", tint=ramp(f, st) * (1 - 0.18 * (g > 0.5))[:, None], fuse=False, mirror=True, surface="leaf")
    L = spline([(0.05, -0.024, 0.656), (0.062, -0.034, 0.62), (0.061, -0.038, 0.585), (0.052, -0.044, 0.552)], n=16); t = np.linspace(0, 1, 16); W = 0.0145 * np.interp(t, [0, 0.3, 0.6, 0.85, 1], [0.6, 1, 0.8, 0.5, 0.03])
    shp, f, g, s = vane(L, W, W, (0.6, -0.8, 0), 0.013); b.add("cheeklock", shp, None, "head", tint=ramp(f, [(0, HAIR), (0.25, "#8AA63E"), (0.55, "#D8AE3A"), (1, "#E4B03C")]) * (1 - 0.18 * (g > 0.5))[:, None], fuse=False, mirror=True, surface="leaf")


def add_skirt(b):
    q = np.array([0, 0, 1.0])
    def white(t, u, face):
        C = ramp(t, [(0, "#8FAE78"), (0.22, "#B4C2A8"), (0.45, WHITE), (1, WHITE)]) * (1 - 0.16 * (u > 0) * (t > 0.1))[:, None]
        g = np.abs(u); v = np.maximum(np.exp(-(g / 0.07) ** 2) * (t < 0.86), 0.0 * np.exp(-((((t - 0.2 * g) * 5) % 1 - 0.5) / 0.1) ** 2) * (g < 0.72) * (t > 0.15) * (t < 0.85))
        return mix(C, np.tile(srgb(VEIN), (len(t), 1)), 0.8 * v) * (1.0 if face > 0 else 0.72)
    def green(t, u, face):
        C = ramp(t, [(0, LEAFDK), (0.5, "#3E7040"), (1, LEAFMD)]) * (1 - 0.15 * (u > 0))[:, None]; g = np.abs(u)
        v = np.maximum(np.exp(-(g / 0.08) ** 2), 0.7 * np.exp(-((((t - 0.22 * g) * 6) % 1 - 0.5) / 0.11) ** 2) * (g < 0.8)); return mix(C, np.tile(srgb("#2A4F30" if face > 0 else "#24452A"), (len(t), 1)), 0.7 * v)
    def one(name, a, r, z, fall, L, W, arc, colour, **kw):
        a = math.radians(a); o = np.array([math.sin(a), -math.cos(a), 0]); e = math.radians(fall)
        petal(b, name, np.array([0, 0.003, z]) + o * r, o * math.cos(e) - q * math.sin(e), o * math.sin(e) + q * math.cos(e), L, W, colour, "body", arc=arc, **kw)
    for i, (a, L, f) in enumerate(((27, 0.175, 62), (-27, 0.175, 62), (62, 0.2, 48), (-62, 0.2, 48), (98, 0.205, 44), (-98, 0.205, 44), (133, 0.21, 48), (-133, 0.21, 48), (162, 0.215, 54), (-162, 0.215, 54))):
        one(f"under{i}", a, 0.028, 0.425, f, L * 1.04, 0.108, -8, green, cup=-0.18, shape=LEAFY, saw=0.24, teeth=5, nu=25, nv=9, thick=0.009)
    for i, (a, L, f) in enumerate(((49, 0.2, 40), (-49, 0.2, 40), (82, 0.216, 28), (-82, 0.216, 28), (112, 0.216, 28), (-112, 0.216, 28), (148, 0.19, 41), (-148, 0.19, 41))):
        one(f"lower{i}", a, 0.03, 0.436, f, L, 0.098, 14 if abs(a) > 60 else 4, white, cup=-0.2, nu=19, nv=13, thick=0.0095)
    for i, (a, L, f) in enumerate(((36, 0.128, 36), (-36, 0.128, 36), (74, 0.135, 27), (-74, 0.135, 27), (118, 0.13, 27), (-118, 0.13, 27), (180, 0.145, 38))):
        one(f"upper{i}", a, 0.026, 0.45, f, L, 0.092, -18, white, cup=-0.24, nu=17, nv=13, thick=0.0095)


def add_marks(b, tree):
    """What is painted on the face, and the leaves on the legs."""
    p = H + np.array([0.0375, -0.06, 0.002]); S = 0.00142
    for s in (1, -1):
        f = so.Face(tree, p, (0.45, -0.9, 0.02), s).at
        for i, (L, w) in enumerate((([(-19, 7), (-10, 16), (4, 22)], 0.0052), ([(19, 27), (13, 35), (10, 44)], 0.005), ([(21, -9), (11, -13), (-1, -20)], 0.0046), ([(17, -18), (9, -22), (2, -26)], 0.0032))):
            b.add(f"warpaint{i}{s}", cutout(f, brush([(x * S, y * S) for x, y in L], w, (0.15, 1, 0.8, 0.1), n=9), 0.0028, 0.006, 0.01), MARK, "head", fuse=False)
    m = so.Face(tree, H + np.array([0, -0.05, -0.037]), (0, -1, -0.05), 1).at
    G = [(-0.019, 0.0055), (-0.008, 0.0015), (0.008, 0.0015), (0.019, 0.0055), (0.0115, -0.0075), (0, -0.0125), (-0.0115, -0.0075)]
    b.add("mouthrim", cutout(m, G, 0.0026, 0.006, 0.008), INK, "head", fuse=False); b.add("mouth", cutout(m, [(x * 0.74, z * 0.62 - 0.0014) for x, z in G], 0.0042, 0.005, 0.008), "#B4503C", "head", fuse=False)
    for s, sd in ((1, "R"), (-1, "L")):
        G = np.array(LEG[s])
        for i, (z, h, w, t) in enumerate(((0.268, 0.043, 0.0125, 1), (0.158, 0.043, 0.0125, -1))):
            n = unit(0.55 * s, -0.84, 0); c = np.array([np.interp(-z, -G[:, 2], G[:, j]) for j in (0, 1)] + [z]); f = so.Face(tree, c + n * 0.03, n, 1).at
            b.add(f"legleaf{i}{sd}", cutout(f, brush([(-0.011 * t * s, h), (0.004 * t * s, 0.01), (0.009 * t * s, -h)], w, (0.05, 0.85, 1, 0.7, 0.1), n=11), 0.0022, 0.007, 0.02), MID, "leg" + sd, fuse=False)


EYE = [(1.0, 0.6), (0.55, 0.78), (0.0, 0.66), (-0.55, 0.16), (-1.0, -0.6), (-0.45, -0.74), (0.15, -0.72), (0.65, -0.42), (0.92, 0.1)]


def fandangleaf(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k)
    add_figure(b)
    tree = b.skin(0.0052, 3)
    add_marks(b, tree); add_flower(b); add_streamers(b); add_skirt(b)
    fan(b, "fan", WRIST + (0.012, -0.012, -0.004), (0.98, 0.2, 0), (0, 0, 1), 0.188, 30, -92, "arm{s}", mirror=True)
    b.build(voxel=0.0055, smooth=3, band=0.004, wband=0.02)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    iris = lambda u, v: ramp(np.hypot(u / 0.45, (v + 0.02) / 0.8), [(0, "#8A2E1C"), (0.4, "#C2482A"), (0.75, "#E07A3A"), (1.1, "#7A2A1A")])
    eyes_of(b, tree, H + np.array([0.0385, -0.06, 0.004]), (0.5, -0.87, 0.02), (0.0238, 0.0192), EYE,
            [(None, "#D9DDD6", None), (so.oval(0.44, 0.8, (-0.02, 0.0), n=18), iris, None), (so.oval(0.13, 0.52, (-0.02, 0.0), n=12), "#1C120E", None), (so.oval(0.13, 0.2, (0.18, 0.3), n=8), "#FFFFFF", None)],
            INK, brow=(0.12, 0.5), line=0.3, fine=0.008, rim=1.17, lashes=([(1.42, 0.98), (0.7, 0.96), (0.0, 0.8), (-0.45, 0.36), (-0.8, -0.2)], 0.005))
    for o in bpy.data.objects:                       # a deep nod would put the bloom's brim over the eyes: the head follows its bone in part
        if o.type == "MESH":
            ease(o, {"head": 0.62})
    k.export(out)


if __name__ == "__main__":
    fandangleaf(*args())
