# Mistretel (Carpathia No. 10087) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/mistretel.py -- <the export's Mistretel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10087-Mistretel.jpg) and its brief (CP-dex-2b-mountains-more.md,
# 87): a wild boar piglet with its nose down in the leaf litter: head, neck and back one egg-shaped line that runs down
# into a long wedge of a snout with a flat disc at its end, two buds of tusks, small dark eyes; round ears held back;
# cream stripes along back and flanks, long over short; four thin legs on muddy little hoofs, and a tail curled in a ring.
#
# The two boars' frame is here; mistretor.py takes it through sibling("mistretel"): band (a stripe laid along a flank, its
# edge crisp), snout (the disc with its nostrils), trotter (a cloven foot with its dew claws), and the ears.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, tri, unit, spline, outward, lathe, sibling, args

zi = sibling("zimbrel")
ie, lu, mu, ce = zi.ie, zi.lu, zi.mu, zi.ce
Side, Fur, Frame, loft, lick, mix, tint, build, flick, cast = zi.Side, zi.Fur, zi.Frame, zi.loft, zi.lick, zi.mix, zi.tint, zi.build, zi.flick, zi.cast

COAT, LIGHT, SHADE, DEEP = "#A57E58", "#BF976C", "#855E47", "#6B4936"
STRIPE, SNOUT, SNOUTL, NOST = "#EBDBB4", "#A67A68", "#C49A86", "#3E2820"
TUSK, HOOF, MUD, EARIN, INK, LINE = "#F0E2C0", "#5E4C3A", "#74573F", "#7E5844", "#1C100A", "#553A2B"


# ==== the frame of the two boars ==================================================================================================
def band(k, T, tree, name, line, half, colour, bone, axis, thick, seed=0, rough=0.0, across=5, reach=0.8):
    """
    A stripe laid on a trunk: line is places (y, degrees round from the ridge of the back, + toward +X), half its half
    width at each, as lengths; it runs out to a point at both ends and stands thick proud of the skin. axis: the height the
    degrees are about. rough: how ragged its two edges are, a share of its width.
    """
    n = 33; L = spline([(y, a, 0) for y, a in line], n=n)[:, :2]; u = np.linspace(0, 1, n); rs = np.random.RandomState(seed)
    W = np.interp(u, np.linspace(0, 1, len(half)), half); W = np.maximum(W, 0.0004); G = np.zeros((n, across, 3)); up = np.zeros((n, across, 3))
    e = [1 + rough * tri(u * 9 + rs.uniform(0, 1)), 1 + rough * tri(u * 11 + rs.uniform(0, 1))]
    for i in range(n):
        for j, g in enumerate(np.linspace(-1, 1, across)):
            a = math.radians(L[i, 1]); d = T.way(math.sin(a), 0, math.cos(a)); o = T(0, L[i, 0], axis); r = 0.12
            for _ in range(2):                                          # the width is a length on the skin, whatever the girth there
                b = a + g * W[i] * e[0 if g < 0 else 1][i] / r; d = T.way(math.sin(b), 0, math.cos(b)); h = tree.ray_cast(Vector(o + d * reach), Vector(-d))
                q, m = (np.array(h[0]), np.array(h[1])) if h[0] is not None else (o + d * r, d); r = np.linalg.norm(q - o)
            G[i, j] = q; up[i, j] = m
    lift = thick * (1 - np.abs(np.linspace(-1, 1, across)) ** 4)[None, :] * np.minimum(1, W / W.max() * 2)[:, None]
    top, low = G + up * (lift + thick * 0.05)[..., None], G - up * thick
    V = np.vstack([top.reshape(-1, 3), low.reshape(-1, 3)]); m = n * across; I = lambda i, j: i * across + j; F = []
    for i in range(n - 1):
        for j in range(across - 1):
            F += [[I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)], [m + I(i, j), m + I(i, j + 1), m + I(i + 1, j + 1), m + I(i + 1, j)]]
        F += [[I(i, 0), m + I(i, 0), m + I(i + 1, 0), I(i + 1, 0)], [I(i, across - 1), I(i + 1, across - 1), m + I(i + 1, across - 1), m + I(i, across - 1)]]
    for j in range(across - 1):
        F += [[I(0, j), I(0, j + 1), m + I(0, j + 1), m + I(0, j)], [I(n - 1, j), m + I(n - 1, j), m + I(n - 1, j + 1), I(n - 1, j + 1)]]
    k.add(name, outward((V, F)), colour, bone, fuse=False)


def snout(F, y, z, w, h, colours, tilt=0.0, deep=0.16, bone="head"):
    """The disc at a snout's end at (y, z) of the head, w by h its half sizes, tilted up by tilt degrees, with a paler rim and two
    nostrils."""
    dark, rim, nost = colours; a = math.radians(tilt); fw = np.array([0, -math.cos(a), math.sin(a)]); up = np.array([0, math.sin(a), math.cos(a)]); c = np.array([0, y, z]); V, C, Q = [], [], []
    prof = [(0.0, 1.0), (0.45, 1.0), (0.74, 1.03), (0.88, 1.06), (0.98, 0.9), (1.02, 0.55), (0.98, 0.1), (0.9, -0.6)]; seg = 40
    for r, d in prof:
        for i in range(seg):
            t = 2 * math.pi * i / seg; x, v = math.cos(t), math.sin(t); s = (abs(x) ** 2.4 + abs(v) ** 2.4) ** (-1 / 2.4)
            V.append(c + np.array([x * s * w * r, 0, 0]) + up * v * s * h * r * (1 + 0.1 * (v > 0)) + fw * deep * d); C.append(srgb(rim if r > 0.8 and d > 0.5 else dark))
    m = len(prof); Q = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)] + [[(m - 1) * seg + j for j in range(seg)]]
    V, C = np.array(V), np.array(C); V = V * F.g @ F.M.T + F.c; tint(F.k, "disc", outward((V, Q)), C, bone, surface="skin")
    for s in (1, -1):
        e = ell((0, 0, 0), (w * 0.2, deep * 0.22, h * 0.36), rot=(0, s * 14, 0), sub=3); M = np.stack([(1, 0, 0), -fw, up]); W = e[0] @ M + c + np.array([s * w * 0.38, 0, 0]) - up * h * 0.03 + fw * deep * 1.0
        F.add(f"nostril{s}", outward((W, e[1])), nost, fuse=False, bone=bone)


def trotter(k, T, tag, x, y, r, h, colour, bone, dew=True):
    """A cloven foot at (x, y) with two dew claws behind it."""
    mu.cloven(T, f"hoof{tag}", x, y, r, h, colour, bone)
    if dew:
        for g in (1, -1):
            b = np.array([x + g * r * 0.62, y + r * 1.0, h * 1.35])
            T.add(f"dew{tag}{g}", lick([b - (0, r * 0.5, -h * 0.1), b, b + (0, r * 0.18, -h * 0.26), b + (0, r * 0.2, -h * 0.5)], [r * 0.3, r * 0.34, r * 0.28, r * 0.14], (1, 0, 0), 0.8), colour, bone, fuse=False, surface="shell")


# ==== Mistretel ===================================================================================================================
# Skeleton: body (0, 0, 0.22), head (0, -0.18, 0.26), ears (+-0.06, -0.21, 0.29), tail (0, 0.22, 0.28), forelegs
# (+-0.09, -0.13, 0.16), hind legs (+-0.09, 0.14, 0.16).
VOXEL, SMOOTH, YAW = 0.0043, 4, -21
AXIS = 0.235
ROWS = [(-0.175, 0.22, 0.082, 0.085, 0.095), (-0.13, 0.23, 0.104, 0.115, 0.118), (-0.07, 0.237, 0.117, 0.128, 0.134), (0.0, 0.24, 0.122, 0.132, 0.142), (0.07, 0.24, 0.12, 0.13, 0.138), (0.125, 0.232, 0.112, 0.124, 0.127), (0.138, 0.229, 0.11, 0.122, 0.125)]
STRIPES = [([(-0.12, 13), (0.0, 13), (0.09, 13), (0.18, 15)], (0.0, 0.0075, 0.0095, 0.009, 0.006, 0.0)), ([(-0.125, 40), (-0.01, 35), (0.09, 35), (0.18, 42)], (0.0, 0.01, 0.0125, 0.0115, 0.008, 0.0)),
           ([(-0.115, 67), (-0.03, 58), (0.07, 57), (0.188, 68)], (0.0, 0.0115, 0.014, 0.014, 0.0105, 0.0)), ([(-0.035, 79), (0.03, 75), (0.095, 74)], (0.0, 0.0075, 0.008, 0.0)),
           ([(-0.085, 97), (-0.01, 92), (0.075, 88)], (0.0, 0.0085, 0.0095, 0.008, 0.0)), ([(0.135, 83), (0.165, 86), (0.19, 98)], (0.0, 0.0075, 0.007, 0.0))]


def add_body(k, T):
    T.trunk(ROWS, COAT, sq=2.05)
    for s, side, dy in ((1, "R", 0.008), (-1, "L", -0.03)):
        T.limb(f"fore{side}", s, [((0.06, -0.1, 0.2), 0.042, 0.052, 0.052), ((0.068, -0.108, 0.15), 0.037, 0.041, 0.044), ((0.072, -0.11 + dy * 0.6, 0.1), 0.0285, 0.031, 0.031), ((0.073, -0.112 + dy * 0.9, 0.06), 0.0235, 0.0245, 0.0255),
                                  ((0.073, -0.112 + dy, 0.032), 0.0255, 0.026, 0.0265)], COAT, f"leg{side}")
        trotter(k, T, f"f{side}", 0.073 * s, -0.12 + dy, 0.027, 0.03, HOOF, f"leg{side}")
    for s, side, dy in ((1, "R", 0.0), (-1, "L", -0.034)):
        T.limb(f"hind{side}", s, [((0.052, 0.112, 0.205), 0.05, 0.064, 0.072), ((0.066, 0.116, 0.155), 0.048, 0.058, 0.066), ((0.076, 0.118 + dy * 0.4, 0.115), 0.034, 0.037, 0.041), ((0.077, 0.146 + dy * 0.8, 0.078), 0.0245, 0.0245, 0.0285),
                                  ((0.077, 0.144 + dy, 0.034), 0.025, 0.0255, 0.026)], COAT, f"hind{side}")
        trotter(k, T, f"h{side}", 0.077 * s, 0.135 + dy, 0.026, 0.03, HOOF, f"hind{side}")
    # the tail: out from the rump, once round in a ring that faces both cameras, and a flick at its end
    e, up = np.array([0.853, 0.522, 0]), np.array([0, 0, 1.0]); r = 0.021; a = T(0, 0.19, 0.29); c = a + e * 0.034 + up * 0.031
    P = [a - e * 0.01, a + e * 0.012] + [c + (e * math.sin(t) - up * math.cos(t)) * r + np.array([0.522, -0.853, 0]) * 0.009 * (t / 6.28 - 0.5) for t in np.radians([0, 60, 120, 180, 240, 300, 355])] + [c + e * 0.026 - up * 0.022, c + e * 0.044 - up * 0.013]
    k.add("tail", tube(P, [0.0098, 0.0092] + [0.0086] * 7 + [0.0072, 0.002], seg=12, per=6), COAT, "tail", fuse=False)


def head_frame(k, T):
    return Frame(k, T(0, -0.185, 0.195), 0.095, yaw=-17, pitch=-43)


def add_head(k, F):
    F.add("skull", loft([((0, 0.6, 0.05), 0.86, 0.85, 0.85), ((0, 0.2, 0.04), 1.0, 0.98, 0.94), ((0, -0.25, 0.0), 0.98, 0.93, 0.84), ((0, -0.7, -0.07), 0.8, 0.76, 0.64), ((0, -1.1, -0.13), 0.58, 0.54, 0.47), ((0, -1.45, -0.17), 0.45, 0.4, 0.38), ((0, -1.68, -0.18), 0.43, 0.36, 0.36)], (0, 0, 1), sq=2.1, seg=30), COAT)
    F.add("jowl", ell((0.42, -0.42, -0.36), (0.42, 0.56, 0.46)), COAT, both=True)
    F.add("chin", ell((0, -1.2, -0.52), (0.27, 0.36, 0.16)), COAT)
    snout(F, -1.87, -0.17, 0.5, 0.4, (SNOUT, SNOUTL, NOST), tilt=14, deep=0.13)


def ears(k, F, L, w, root, d, face, tones, cup=0.42, prof=((0, 0.5), (0.12, 0.74), (0.32, 1.0), (0.55, 0.98), (0.76, 0.76), (0.91, 0.44), (1.0, 0.12))):
    coat, lining, deep, tip = tones
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        ce.ear(k, side, F.at(np.array(root) * m), F.way(np.array(d) * m) * L * F.g, w * F.g, F.way(np.array(face) * m), ((coat, tip), lambda u, v: (deep if u < 0.5 and abs(v) < 0.45 else lining) if abs(v) < 0.72 and 0.06 < u < 0.88 else None), f"ear{side}", cup=cup, thick=0.14, prof=prof)


def add_face(k, F, tree, r=0.022, line=((-1.56, -0.4), (-1.35, -0.42), (-1.12, -0.44), (-0.92, -0.4), (-0.78, -0.3))):
    for s in (1, -1):
        P = []
        for y, z in line:
            d = F.way((s, -0.12, -0.2)); o = F.at((0, y, z)); h = tree.ray_cast(Vector(o + d * F.g * 3), Vector(-d)); P.append(np.array(h[0]))
        k.add(f"lips{s}", tube(P, [r * F.g] * 4 + [r * F.g * 0.4], seg=6, per=4), LINE, "head", fuse=False)


def bud(F, name, base, d, up, L, r, colour, bone="head"):
    """A tusk's bud: a short thick horn that curls from d toward up."""
    b, d, up = np.array(base, float), unit(*d), unit(*up)
    F.add(name, tube([b - d * L * 0.3, b + d * L * 0.3 + up * L * 0.1, b + d * L * 0.5 + up * L * 0.5, b + d * L * 0.45 + up * L * 0.98], [r, r, r * 0.74, r * 0.12], seg=12, per=5), colour, both=True, bone=bone, fuse=False, surface="shell")


def skin(k, F, T):
    def colour(P, C):
        p = T.back(P); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; q = F.back(P); h = zi.relief(k, P, 40) / 0.62
        hd = smoothstep(0.02, -0.02, np.linalg.norm((q - (0, -0.6, -0.1)) * (0.9, 0.62, 0.85), axis=1) - 1.05)
        C = mix(C, LIGHT, smoothstep(0.0, 0.11, z - 0.255) * (1 - hd) * 0.55); C = mix(C, LIGHT, hd * smoothstep(0.25, 0.75, q[:, 2]) * 0.7)
        C = mix(C, SHADE, smoothstep(0.008, -0.008, z - np.interp(y, [-0.16, -0.1, 0.0, 0.1, 0.18], [0.155, 0.135, 0.15, 0.15, 0.16]) - 0.004 * tri(y * 30)) * smoothstep(0.075, 0.055, x) * (1 - hd))
        C = mix(C, SHADE, hd * smoothstep(-0.42, -0.62, q[:, 2]) * 0.8)
        C = mix(C, SHADE, smoothstep(-0.0009, -0.0045, h) * 0.85 * smoothstep(0.16, 0.12, np.where(z > 0.15, y, 0)))
        ph = np.arctan2(p[:, 1] - np.where(y < 0, -0.12, 0.135), np.abs(x) - 0.074)
        return mix(C, MUD, smoothstep(0.003, -0.003, z - 0.062 - 0.007 * tri(ph * 0.65) - 0.003 * tri(ph * 1.7)))
    return colour


ROUND = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]


def bead(u, v):
    """A small dark bead, u to the back of the head: brown low in it, a clear light high toward the nose."""
    c = np.tile(srgb("#1C100A"), (len(u), 1)); c[(np.hypot(u, v) < 0.84) & (v < -0.3 - 0.2 * np.abs(u))] = srgb("#5A3520")
    c[np.hypot((u + 0.2) / 0.34, (v - 0.36) / 0.27) < 1] = (0.97, 0.97, 0.95)
    return c


def mistretel(src, out):
    k = Kit(src, coat="fur"); T = Side(k, YAW)
    add_body(k, T)
    F = head_frame(k, T); add_head(k, F)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    ears(k, F, 0.92, 0.72, (0.62, 0.36, 0.72), (0.5, 0.95, 0.62), (0.55, -0.7, 0.75), (COAT, EARIN, DEEP, COAT))
    add_face(k, F, tree); bud(F, "tusk", (0.4, -1.3, -0.4), (0.9, -0.25, 0), (0.12, 0.35, 1), 0.34, 0.095, TUSK)
    for i, (L, w) in enumerate(STRIPES):
        for s in (1, -1):
            band(k, T, tree, f"stripe{i}{s}", [(y, a * s) for y, a in L], w, STRIPE, "body", AXIS, 0.0022 if i else 0.0034, seed=i)
    build(k, skin(k, F, T), voxel=VOXEL, smooth=SMOOTH, band=0.004, wband=0.026)
    lu.eyes(k, F, (0.8, -0.72, 0.12), (0.93, -0.36, 0.12), (0.142, 0.19), ROUND, bead, COAT, INK, up=(0, 0.45, 0.9), line=0.17, lift=0.003, shut=1.15)
    k.export(out)


if __name__ == "__main__":
    mistretel(*args())
