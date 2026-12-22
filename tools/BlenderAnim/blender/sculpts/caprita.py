# Caprita, the chamois kid (Carpathia No. 10057), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/caprita.py -- <the export's Caprita.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10057-Caprita.jpg) and its brief (CP-dex-2-mountains.md, 57): a
# tawny chamois kid poised as if on one point of rock: a deep breast and a tucked belly over four bent legs gathered
# close under it, the hind hooves set down almost against the fore ones; a white face with a dark stripe through each eye
# from the horn to the nostril; two little hooked black horns; a fringe of fur along its neck and its back, a short tuft
# of a tail; hooves of grey stone, and pebbles clinging to its shins. The rock is ground and is left out.
#
# The chamois's own parts are here for capraneagra.py (through sibling("caprita")): chamois_head and mask (the face and
# its colours), horn, stone and pebbles, and fringe (locks along a back). The legs, feet, ears and eyes are the deer
# frame's (cerbel.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, loop, hull, srgb, smoothstep, unit, spline, frames, sibling, args

c = sibling("cerbel")
m = c.m
mix = c.mix

COAT, BACK, SHADE, BELLY, WHITE, DARK = "#C48A50", "#B0763F", "#8C5E38", "#97683F", "#F0EDE7", "#45352B"
TAN, FUR, NOSE, INK, HORN, GROOVE = "#CDA070", "#CB9150", "#2E2828", "#241C1C", "#3A3632", "#24211F"
STONEH, STONE, STONE2, EARIN = "#9C9B97", "#A39A8A", "#867C6C", "#7E5F4C"
HT = 0.395

ROWS = ((-0.15, 0.318, 0.04, 0.07, 0.06), (-0.128, 0.314, 0.058, 0.094, 0.074), (-0.08, 0.306, 0.067, 0.106, 0.086), (0.0, 0.308, 0.066, 0.078, 0.08), (0.07, 0.32, 0.062, 0.064, 0.078),
        (0.13, 0.322, 0.062, 0.068, 0.075), (0.17, 0.314, 0.053, 0.068, 0.066), (0.194, 0.308, 0.032, 0.044, 0.045))
KID = ((0.12, 0.16, 0.2, 0.13), (0.02, 0.255, 0.31, 0.225), (-0.12, 0.295, 0.365, 0.265), (-0.27, 0.285, 0.35, 0.24), (-0.4, 0.24, 0.305, 0.185), (-0.52, 0.2, 0.265, 0.142), (-0.63, 0.178, 0.23, 0.118), (-0.71, 0.15, 0.185, 0.102))
HEAD = m.Head((0.0, -0.172, 0.462), 17, 26, 0.196)
EYE, NRM, HALF = (0.265, -0.33, 0.055), (0.86, -0.48, 0.12), (0.0205, 0.0195)


# ---- the chamois's own ---------------------------------------------------------------------------------------------------------
def chamois_head(k, H, rows, coat, nose, white, jowl=1.0, out=0.045):
    """The deer's head with a goat's: a straight nose, a small dark one at its end, a chin; its muzzle is a part of its own."""
    c.deer_head(k, H, rows, coat, nose, jowl=jowl, pad_r=0.78, out=out)
    k.add("muzzle", H.put(ell((0, -0.61, -0.07), (0.138, 0.142, 0.13))), white, "head")


def mask(H, P, C, coat, white, dark, tan, back=-0.02, blaze=0.105, wide=0.062):
    """The face's colours: white, a blaze between two dark bands that run from the horns through the eyes to the nostrils,
    a warm patch over each eye, the coat behind the cheek."""
    q = c.drawn(H, P); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    f = (y < 0.16) & (x < 0.46) & (z > -0.56) & (z < 0.5) & (y > -1.0)
    edge = 0.022
    face = f * smoothstep(back + edge, back - edge, y - 0.32 * np.clip(-z - 0.05, 0, 0.3) + 0.55 * np.clip(z - 0.02, 0, 0.4)) * smoothstep(-0.42, -0.37, z)
    C = mix(C, white, face)
    crown = f * smoothstep(blaze - 0.02, blaze + 0.02, x) * smoothstep(-0.4, -0.34, y) * smoothstep(0.1, 0.14, z + 0.3 * (y + 0.2)) * (y < 0.02)
    C = mix(C, dark, crown)
    L = np.array([(0.0, 0.16), (-0.13, 0.1), (-0.25, 0.02), (-0.36, -0.02), (-0.48, -0.04), (-0.61, -0.055)]); W = np.array([0.8, 1.05, 1.25, 1.25, 0.95, 0.6]) * wide
    d = np.full(len(P), 9.0)
    for a, b, wa, wb in zip(L[:-1], L[1:], W[:-1], W[1:]):
        g = b - a; t = np.clip(((y - a[0]) * g[0] + (z - a[1]) * g[1]) / (g @ g), 0, 1)
        d = np.minimum(d, np.hypot(y - a[0] - g[0] * t, z - a[1] - g[1] * t) - (wa + (wb - wa) * t))
    C = mix(C, dark, f * smoothstep(0.016, -0.016, d) * smoothstep(0.07, 0.1, x))
    brow = np.hypot((y + 0.34) / 0.15, (z - 0.155 - 0.22 * (y + 0.34)) / 0.078)
    return mix(C, tan, f * smoothstep(1.12, 0.88, brow) * smoothstep(blaze, blaze + 0.03, x))


def horn(k, name, P, R, colour, groove, bone, rings=8, upto=0.7, deep=0.09, seg=16):
    """A horn along P ringed across: it swells and pinches along its lower part, a dark line in each pinch."""
    n = 96; Q = spline(P, n=n); t = np.linspace(0, 1, n); r = np.interp(t * (len(R) - 1), np.arange(len(R)), R)
    w = smoothstep(upto + 0.12, upto - 0.05, t); wave = np.abs(np.sin(math.pi * t / upto * rings)) ** 0.7
    k.add(name, tube(Q, r * (1 - deep * w * (1 - 2 * wave) * 0.9), seg=seg, per=1), colour, bone, fuse=False, surface="shell")
    T, A, B = frames(Q)
    for i in range(1, rings):
        j = int(round(i * upto / rings * (n - 1))); g = r[j] * (1 - deep * w[j] * 0.9)
        k.add(f"{name}line{i}", loop([Q[j] + g * 0.985 * (math.cos(a) * A[j] + math.sin(a) * B[j]) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], r[j] * 0.055, seg=5, per=1), groove, bone, fuse=False, surface="shell")


def met(tree, o, d):
    d = unit(*d); h = tree.ray_cast(Vector(np.array(o, float) + d * 0.5), Vector(-d))
    return np.array(h[0]), np.array(h[1])


def stone(p, n, up, w, h, deep, seed, sink=0.3):
    """A split of rock standing on the hide at p, its broad face along n: a jagged plate, w by h, with a ridge down it."""
    rs = np.random.RandomState(seed); n = unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n))); s = np.cross(u, n)
    ring = [(0.02, 1.0), (0.46, 0.22), (0.4, -0.42), (-0.06, -1.0), (-0.5, -0.12), (-0.34, 0.46)]
    V = []
    for x, y in ring:
        x, y = x * rs.uniform(0.82, 1.18), y * rs.uniform(0.9, 1.1); q = p + s * x * w + u * y * h * 0.5
        V += [q - n * deep * sink, q * 0.94 + p * 0.06 + n * deep * rs.uniform(0.15, 0.3)]
    for x, y, z in ((0.04, 0.42, 0.9), (0.14, -0.12, 1.0), (-0.1, -0.5, 0.8)):
        V.append(p + s * x * w + u * y * h * 0.5 + n * deep * z)
    return hull(V)


def pebbles(k, tree, name, spots, colours, bone, seed):
    """Pebbles stuck to a shin: (place, way it looks, size) each."""
    rs = np.random.RandomState(seed); G = {}
    for i, (o, d, r) in enumerate(spots):
        p, n = met(tree, o, d); v = rs.normal(size=(13, 3)); v /= np.linalg.norm(v, axis=1, keepdims=True)
        G.setdefault(i % 2, []).append(hull(p + n * r * 0.25 + v * r * (1.0, 1.0, 0.9)))
    for i, S in G.items():
        k.add(f"{name}{i}", m.join(S), colours[i], bone, fuse=False, surface="shell")


def fringe(k, name, places, colour, bone, flat=0.42):
    """Locks along a back: each (root, way it lies, length, half width, how far its tip flicks up)."""
    for i, (p, d, long, w, flick) in enumerate(places):
        p, d = np.array(p, float), unit(*d); up = unit(*(np.array([0, 0, 1.0]) - d * d[2])); side = np.cross(d, up)
        P = [p, p + d * long * 0.35 + up * long * 0.04, p + d * long * 0.7 + up * long * flick * 0.35, p + d * long + up * long * flick]
        k.add(f"{name}{i}", c.tress(P, [w * 0.7, w, w * 0.72, 0.0015], up, flat, seg=8, per=4)[0], colour, bone, fuse=False)


def shins(J, h, near, far, r, seed, bones=("foreR", "foreL", "hindR", "hindL")):
    """Where pebbles stick to each leg: strewn round its cannon from the joint to the pastern."""
    out = {}
    for i, n in enumerate(bones):
        rs = np.random.RandomState(seed + i); a, b = np.array(J[n][-3]), np.array(J[n][-2]); L = []
        for q in range(near):
            t = rs.uniform(-0.08, 1.05); th = 2 * math.pi * (q * 0.382 + rs.uniform(-0.05, 0.05)) + far
            L.append((a + (b - a) * t, (math.cos(th), math.sin(th), 0.1), r * rs.uniform(0.6, 1.15)))
        out[n] = L
    return out


# ==== Caprita ====================================================================================================================
LEGS = {"foreR": ((0.04, -0.1, 0.29), (0.039, -0.104, 0.142), (0.035, -0.082, 0.047), (0.034, -0.09, 0)), "foreL": ((-0.04, -0.105, 0.29), (-0.039, -0.124, 0.148), (-0.035, -0.114, 0.048), (-0.034, -0.126, 0)),
        "hindR": ((0.038, 0.128, 0.325), (0.046, 0.075, 0.238), (0.043, 0.142, 0.172), (0.037, 0.074, 0.05), (0.036, 0.054, 0)),
        "hindL": ((-0.038, 0.12, 0.325), (-0.046, 0.058, 0.238), (-0.043, 0.112, 0.17), (-0.036, 0.03, 0.05), (-0.035, 0.008, 0))}


def lining(u, v):
    return EARIN if abs(v) < 0.42 - 0.3 * u + 0.1 * abs(((u * 8) % 2) - 1) else TAN


def skin(P, C):
    x, y, z = P.T; ax = np.abs(x)
    C = np.tile(srgb(COAT), (len(P), 1))
    C = mix(C, BACK, smoothstep(0.355, 0.39, z) * smoothstep(-0.1, -0.04, y) * 0.6)
    C = mix(C, BELLY, smoothstep(0.258, 0.236, z + 0.2 * ax) * smoothstep(0.05, 0.026, ax) * smoothstep(0.15, 0.1, y) * smoothstep(-0.13, -0.08, y) * smoothstep(0.19, 0.21, z) * 0.8)
    C = mix(C, SHADE, smoothstep(0.2, 0.1, z) * 0.5)
    C = mix(C, TAN, smoothstep(30, 18, c.about(P, [(-0.1, 0.33), (-0.14, 0.4), (-0.165, 0.45)])) * smoothstep(0.35, 0.4, z) * (y < -0.09) * 0.8)
    return mask(HEAD, P, C, COAT, WHITE, DARK, TAN)


def kid_eye():
    """A kid's round brown eye."""
    D, I, G = srgb("#1C1412"), srgb("#6A4A30"), srgb("#8E6844")
    def look(u, v):
        q = np.tile(D, (len(u), 1)); e = np.hypot(u, v); q[e < 0.8] = I; q[(e < 0.74) & (v < -0.25)] = G; q[np.hypot(u, v) < 0.44] = D
        q[np.hypot((u + 0.28) / 0.27, (v - 0.36) / 0.27) < 1] = (0.95, 0.95, 0.95); return q
    return look


def caprita(src, out):
    k = Kit(src, coat="fur"); H = HEAD
    k.add("trunk", c.loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in ROWS], (0, 0, 1), sq=2.1, seg=26), COAT, "body")
    k.add("breast", ell((0, -0.112, 0.282), (0.058, 0.06, 0.08)), COAT, "body")
    k.add("neck", c.loft([((0, -0.06, 0.32), 0.058, 0.07, 0.06), ((0, -0.1, 0.36), 0.056, 0.07, 0.062), ((0, -0.132, 0.41), 0.0455, 0.052, 0.046)], (0, 1, 0.55)), COAT, "body")
    k.add("nape", c.loft([((0, -0.132, 0.41), 0.0455, 0.052, 0.046), ((0.0, -0.16, 0.458), 0.041, 0.042, 0.042)], (0, 1, 0.55)), COAT, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"blade{b}", ell((s * 0.038, -0.1, 0.3), (0.032, 0.048, 0.078), rot=(-14, s * 4, 0)), COAT, f"leg{b}")
        k.add(f"haunch{b}", ell((s * 0.036, 0.126, 0.3), (0.036, 0.066, 0.078), rot=(10, s * 4, 0)), COAT, f"hind{b}")
    for n, j in LEGS.items():
        bone = ("leg" if n[0] == "f" else "hind") + n[-1]
        c.leg(k, n, j, c.FORE if n[0] == "f" else c.HIND, HT, COAT, bone, fine=1.16, low=0.026)
        c.foot(k, "hoof" + n, j[-1], 0.0225, 0.032, STONEH, bone)
        k.add("claw" + n, ell(np.array(j[-2]) + (0, 0.017, -0.017), (0.012, 0.007, 0.0105), sub=2), STONE2, bone, fuse=False, surface="shell")
    chamois_head(k, H, KID, COAT, NOSE, WHITE)
    tree = m.tree_of(k._fuse(0.0056, 4))
    c.mouth(k, H, tree, INK, r=0.012)
    for s, b in ((1, "R"), (-1, "L")):
        o = H.at(0.225 * s, 0.0, 0.13); to = c.abreast(H) * s * 0.066 + (0, 0, 0.066)
        k.add(f"earfoot{b}", ell(o - to * 0.03, (0.0145, 0.0145, 0.0155)), COAT, "head")
        c.ear(k, b, o, to, 0.05, H.way(0.3 * s, -1, 0.1) + (0.3, 0, 0), ((COAT, SHADE), lining), f"ear{b}", prof=((0, 0.4), (0.12, 0.7), (0.32, 0.97), (0.5, 1.0), (0.7, 0.8), (0.88, 0.44), (1.0, 0.08)))
        o = H.at(0.105 * s, -0.09, 0.235); X, Y = c.abreast(H, 0.6) * s, H.way(0, 1, 0) * (1, 1, 0)
        horn(k, f"horn{b}", [o + X * a + Y * q + (0, 0, z) for a, q, z in ((0, 0, -0.012), (0.004, 0.0, 0.02), (0.011, 0.006, 0.042), (0.021, 0.018, 0.058), (0.031, 0.034, 0.063), (0.037, 0.044, 0.058))], [0.0148, 0.0145, 0.013, 0.0102, 0.0066, 0.0015], HORN, GROOVE, "head", rings=5, upto=0.62, deep=0.1, seg=12)
    F = []                                                              # the fringe: along the nape, then the spine
    for i, z in enumerate(np.linspace(0.486, 0.402, 13)):
        y = np.interp(z, [0.41, 0.43, 0.452, 0.473, 0.486], [-0.086, -0.1, -0.112, -0.128, -0.138])
        for s in (0.5, -0.5) if i % 2 else (0, 0.95, -0.95):
            F.append(((s * 0.013, y - 0.004 + 0.004 * abs(s), z - 0.004), (s * 0.1, 0.74, -0.6), 0.054 - 0.012 * abs(s), 0.0086, 0.4 - 0.12 * abs(s)))
    k_ = [(y, np.interp(y, [-0.06, -0.03, -0.005, 0.02, 0.045, 0.07, 0.095, 0.12, 0.145], [0.388, 0.379, 0.379, 0.383, 0.388, 0.391, 0.392, 0.39, 0.38])) for y in np.linspace(-0.06, 0.138, 17)]
    fringe(k, "nape", F, COAT, "head")
    fringe(k, "mane", [((s * 0.014, y + 0.008 * abs(s), z - 0.005), (s * 0.1, 1, 0.12 - 0.5 * max(y - 0.08, 0) / 0.08), 0.066 - 0.012 * abs(s), 0.0092, 0.3 - 0.1 * abs(s)) for i, (y, z) in enumerate(k_) for s in ((0.45, -0.45) if i % 2 else (0, 0.9, -0.9))], COAT, "body")
    fringe(k, "beard", [((s * 0.02, -0.155 + 0.03 * i, 0.262 - 0.02 * i), (s * 0.2, 0.25, -1), 0.04, 0.012, -0.12) for i in range(3) for s in (1, -1, 0)], COAT, "body")
    k.add("dock", c.tress([(0, 0.15, 0.33), (0.004, 0.196, 0.342), (0.012, 0.218, 0.322), (0.016, 0.222, 0.294)], [0.016, 0.0215, 0.019, 0.006], None, 1.0, seg=12)[0], COAT, "tail", fuse=False)
    fringe(k, "tail", [((0.01 + s * 0.011, 0.213 - 0.004 * abs(s), 0.33 - 0.012 * j), (0.1 + s * 0.22, 0.3 - 0.1 * abs(s), -0.9), 0.066 - 0.01 * abs(s) - 0.012 * j, 0.0115, 0.16) for j in (0, 1) for s in ((0, 1, -1) if j else (0.5, -0.5))], BACK, "tail", flat=0.6)
    for i, (n, L) in enumerate(shins(LEGS, HT, 8, 0.4, 0.0118, 3).items()):
        pebbles(k, tree, f"peb{n}", L, (STONE, STONE2), ("leg" if n[0] == "f" else "hind") + n[-1], 20 + i)
    m.build(k, skin=skin, voxel=0.0051, smooth=4, band=0.007, wband=0.03)
    c.eyes(k, H, EYE, NRM, HALF, kid_eye(), "#C99B6A", INK, lash=0.0034)
    k.export(out)


if __name__ == "__main__":
    caprita(*args())
