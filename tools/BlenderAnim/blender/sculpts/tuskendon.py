# Tuskendon (No. 2984 of our own, grown from Great Tusk) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tuskendon.py -- <the export's Tuskendon.glb> <out.glb>
#
# From its drawing: Great Tusk grown into a mammoth: a violet hide on four pillars of legs with three blunt claws each, the back,
# the shoulders and the brow under a crust of clay cracked into cells; a mane of coarse red hair from the brow over the hump to the
# rump, the tail's tuft of the same; two great tusks that ring out to the sides and close over the head and, under them, a second,
# shorter pair (the new feature) that hangs down and crosses before the trunk; a brow of clay over a pale angry eye.
# The side view's own pixels are the measure (it faces right): P(X, Y, x) is a place from them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args
_g = sibling("glacirune"); Bird, ramp = _g.Bird, _g.ramp
_v = sibling("voltcourser"); side, poly = _v.side, _v.poly
cutout = sibling("totemsight").cutout
Fur = sibling("dambarel").Fur
Limb = sibling("anomalorex").Limb
oval = sibling("somnarna").oval
eyes_of = sibling("excavabbit").eyes_of
build_worn = sibling("scimitail").build_worn

HIDE, HIDE_LT, HIDE_DK = "#5D4A5C", "#6E5870", "#41323F"
CLAY, CLAY_LT, CLAY_DK, CRACK = "#A46C49", "#B98359", "#8A573B", "#54362B"
RED, RED_LT, RED_DK = "#8E2628", "#AE3634", "#5E181C"
TUSK, TUSK_LT, TUSK_DK = "#CDC1A6", "#E2D8BF", "#9A8D78"
CLAW, CLAW_DK, INK, EYE = "#A2917A", "#6E6050", "#191316", "#EFE8D2"
Q = 0.00155


def P(X, Y, x=0.0):
    return np.array([x, -0.13 + (715 - X) * Q, (612 - Y) * Q])


def yz(X, Y):
    return P(X, Y)[1:]


def add_body(b):
    V, F = tube([P(545, 415), P(590, 402), P(650, 392), P(705, 382), P(750, 378)], [0.128, 0.146, 0.158, 0.166, 0.142], seg=30)
    b.add("trunk", (V * (0.95, 1, 1), F), HIDE, "body")
    b.add("hump", ell(P(690, 345), (0.112, 0.15, 0.142), rot=(-14, 0, 0)), HIDE, "body")
    b.add("rump", ell(P(562, 400), (0.136, 0.115, 0.146)), HIDE, "body")
    b.add("neck", ell(P(782, 350), (0.105, 0.095, 0.125)), HIDE, "body")
    b.add("foremass", ell(P(712, 395, 0.105), (0.075, 0.09, 0.145), rot=(0, -8, 0)), HIDE, "leg{s}", mirror=True)
    b.add("fore", tube([P(712, 440, 0.132), P(706, 505, 0.142), P(710, 550, 0.146), P(712, 570, 0.148)], [0.074, 0.065, 0.064, 0.064], seg=20), HIDE, "leg{s}", mirror=True)
    b.add("hindmass", ell(P(548, 430, 0.1), (0.074, 0.088, 0.135), rot=(0, -8, 0)), HIDE, "hind{s}", mirror=True)
    b.add("hind", tube([P(552, 460, 0.122), P(536, 520, 0.134), P(526, 555, 0.138), P(526, 571, 0.14)], [0.076, 0.062, 0.06, 0.061], seg=20), HIDE, "hind{s}", mirror=True)
    for tag, X, x, bone in (("fore", 724, 0.149, "leg{s}"), ("hind", 538, 0.141, "hind{s}")):
        c = P(X, 598, x); b.add(tag + "foot", ell(c, (0.075, 0.084, 0.036)), HIDE, bone, mirror=True)
        for i, a in enumerate((-40, 2, 44)):
            r = math.radians(a + 6); d = np.array([math.sin(r), -math.cos(r), 0]); o = c + d * (0.058, 0.066, 0) + (0, 0, 0.008); s = np.array([d[1], -d[0], 0])
            b.add(f"{tag}toe{i}", ell(o, (0.029, 0.029, 0.03), sub=3), HIDE, bone, mirror=True)
            V, F = tube([o + d * 0.004 - (0, 0, 0.002), o + d * 0.018 - (0, 0, 0.004), o + d * 0.03 - (0, 0, 0.015), o + d * 0.034 - (0, 0, 0.026)], [0.018, 0.0205, 0.016, 0.006], seg=10, per=3)
            b.add(f"{tag}claw{i}", outward((V, F)), None, bone, tint=ramp((V - o) @ d / 0.045, [(0, CLAW_DK), (0.5, "#8C7C68"), (1, CLAW)]), fuse=False, mirror=True, surface="shell")


TRUNK = [P(842, 330, 0.0), P(853, 370, -0.002), P(858, 415, -0.004), P(864, 458, -0.01), P(882, 492, -0.024), P(910, 507, -0.04), P(934, 499, -0.052)]
TRUNK_R = [0.062, 0.05, 0.043, 0.038, 0.032, 0.029, 0.033]


def add_head(b):
    b.add("skull", ell(P(806, 316), (0.108, 0.098, 0.108), rot=(12, 0, 0)), HIDE, "head")
    b.add("facef", ell(P(828, 345), (0.094, 0.066, 0.078)), HIDE, "head")
    b.add("socket", ell(P(822, 366, 0.066), (0.044, 0.05, 0.042)), HIDE, "head", mirror=True)
    b.add("socketlow", ell(P(826, 398, 0.046), (0.032, 0.036, 0.034)), HIDE, "head", mirror=True)
    b.add("jaw", ell(P(806, 398), (0.062, 0.056, 0.05)), HIDE, "head")
    b.add("snout", tube(TRUNK, TRUNK_R, seg=20), HIDE, "head")
    e = unit(*(TRUNK[-1] - TRUNK[-2])); m = TRUNK[-1] + e * 0.032
    b.add("lipend", ell(m - e * 0.006, (0.042, 0.02, 0.04)), HIDE, "head")
    L = spline(TRUNK, n=60); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.linspace(0, 6, 60), range(7), TRUNK_R)
    for i, t in enumerate((0.2, 0.29, 0.38, 0.47, 0.56, 0.65, 0.74, 0.83)):              # rolls of skin across the trunk
        j = int(t * 59); f = unit(*np.cross((1.0, 0, 0), T[j])); f = f if f[1] < 0 or f[2] > 0.5 else -f; A = np.radians(np.linspace(-72, 72, 9))
        b.add(f"roll{i}", tube([L[j] + (np.array([1.0, 0, 0]) * math.sin(a) + f * math.cos(a)) * (R[j] - 0.002) + T[j] * 0.006 * math.cos(a) for a in A], [0.003] + [0.0085] * 7 + [0.003], seg=8, per=2), HIDE, "head")
    for s in (1, -1):
        c = m + np.array([0.015 * s, 0, 0]) + e * 0.011; b.add(f"nostril{s}", ell(c, (0.0085, 0.006, 0.016), sub=2), INK, "head", fuse=False, surface="skin")
    # Ears: small cupped leaves, a darker hollow in each
    def ear(u, v, l):
        u, v, l = (np.asarray(q, float) for q in (u, v, l)); o = P(778, 312, 0.092); r = np.hypot(u / 0.05, v / 0.075)
        out_ = unit(0.62, 0.72, 0.1); up = unit(-0.12, 0.1, 1); f = np.cross(out_, up); f = f if f[1] < 0 else -f
        return o + np.multiply.outer(u + 0.028, out_) + np.multiply.outer(v, up) + np.multiply.outer(l + 0.02 * r ** 2, f)
    E = [(-0.036, -0.036), (-0.04, 0.02), (-0.02, 0.058), (0.014, 0.074), (0.042, 0.052), (0.05, 0.014), (0.034, -0.024), (0.022, -0.05), (0.006, -0.072), (-0.018, -0.06)]
    b.add("ear", cutout(ear, E, 0.009, 0.018, 0.02), HIDE_LT, "ear{s}", fuse=False, mirror=True, surface="skin")
    b.add("earin", cutout(ear, [(u * 0.68, v * 0.7) for u, v in E], 0.0125, 0.007, 0.02), HIDE_DK, "ear{s}", fuse=False, mirror=True, surface="skin")


# --- the crust of clay: cells of a net thrown over the hide, each a plate of its own ----------------------------------
def cells(seeds, near, gap):
    """The net's cells: round each seed what is nearer to it than to any other, drawn in by gap for the crack between."""
    out_ = []
    for i, s in enumerate(seeds):
        O = [s + np.array(q) * near for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j, t in enumerate(seeds):
            d = t - s; L = np.linalg.norm(d)
            if i == j or L > near * 3:
                continue
            n = d / L; c = L / 2 - gap; R = []
            for a, e in zip(O, O[1:] + O[:1]):
                fa, fe = c - (a - s) @ n, c - (e - s) @ n
                if fa >= 0:
                    R.append(a)
                if fa * fe < 0:
                    R.append(a + (e - a) * fa / (fa - fe))
            O = R
            if len(O) < 3:
                break
        out_.append(O)
    return out_


def rounded(O, k=0.22):
    """An outline with its corners cut, for clay that has crumbled."""
    O = [np.array(q) for q in O]; R = []
    for p, q, r in zip(O[-1:] + O[:-1], O, O[1:] + O[:1]):
        a, c = np.linalg.norm(p - q), np.linalg.norm(r - q)
        if min(a, c) < 1e-4:
            continue
        R += [q + (p - q) * k, q + (r - q) * k]
    return R


def grid(u0, u1, v0, v1, du, dv, seed, jit=0.3):
    rs = np.random.RandomState(seed); S = []
    for i, v in enumerate(np.arange(v0, v1, dv)):
        for u in np.arange(u0 + (i % 2) * du / 2, u1, du):
            S.append((u + rs.uniform(-jit, jit) * du, v + rs.uniform(-jit, jit) * dv))
    return np.array(S)


def within_(q, O):
    x, y = q; odd = False
    for (a, b_), (c, d) in zip(O, O[1:] + O[:1]):
        if (b_ > y) != (d > y) and x < (c - a) * (y - b_) / (d - b_) + a:
            odd = not odd
    return odd


FLANK = [(512, 372), (520, 428), (545, 428), (562, 404), (580, 398), (590, 366), (604, 372), (608, 408), (632, 408), (646, 384), (668, 384), (686, 352), (704, 306), (728, 298), (748, 302), (756, 276), (748, 246), (735, 232), (690, 226), (640, 246), (590, 290), (540, 338)]
SHOULDER = [(688, 330), (706, 306), (730, 302), (752, 312), (764, 345), (770, 385), (758, 412), (738, 432), (712, 424), (698, 398), (684, 368)]


def wrap(V):
    """Places as (y, height) with the flank unrolled: straight out from the trunk's axis, so that the net keeps its size over the back."""
    return np.stack([V[:, 0] * 0, V[:, 1], 0.33 + 0.17 * np.arctan2(V[:, 2] - 0.33, np.abs(V[:, 0]))], 1)


def add_clay(b, tree):
    def at(u, v, l):
        R = []
        for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            t = (c - 0.33) / 0.17; d = np.array([math.cos(t), 0, math.sin(t)]); q = tree.ray_cast(tuple(np.array([0, a, 0.33]) + d * 0.5), tuple(-d)); R.append(np.array(q[0]) + np.array(q[1]) * h)
        return np.array(R)
    y0 = P(716, 0)[1]
    def flat(u, v, l):                                                             # the shoulder's: from the leg's own upright axis
        R = []
        for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            t = (a - y0) / 0.092; d = np.array([math.cos(t), math.sin(t), 0]); q = tree.ray_cast(tuple(np.array([0.1, y0, c]) + d * 0.35), tuple(-d)); R.append(np.array(q[0]) + np.array(q[1]) * h)
        return np.array(R)
    rs = np.random.RandomState(5); n = 0
    for tag, R, seeds, near, bone in (("clay", FLANK, grid(476, 800, 222, 490, 40, 31, 3, 0.36), 56, "body"), ("shclay", SHOULDER, grid(656, 800, 278, 490, 34, 31, 8, 0.36), 50, "leg{s}")):
        for s, O in zip(seeds, cells(seeds, near, 1.25)):
            if len(O) < 3 or not within_(s, R):
                continue
            O = [tuple(yz(*q)) for q in rounded(O, 0.13)]; c = ramp([rs.rand()], [(0, CLAY_DK), (0.45, CLAY), (1, CLAY_LT)])[0]
            V, F = cutout(at if tag == "clay" else flat, O, 0.0065 if tag == "clay" else 0.0085, 0.016, 0.035); z = np.clip((V[:, 2] - 0.3) / 0.25, 0, 1)
            b.add(f"{tag}{n}", (V, F), None, bone, tint=np.clip(c * (0.86 + 0.2 * z)[:, None], 0, 1), fuse=False, mirror=True, surface="shell"); n += 1
    for i, (X, Y, bone) in enumerate(((645, 402, "body"), (696, 436, "leg{s}"), (712, 447, "leg{s}"), (768, 398, "leg{s}"))):
        b.add(f"chip{i}", cutout(flat, [tuple(yz(X + u, Y + v)) for u, v in ((-6, -1), (-1, -8), (6, -3), (4, 6), (-3, 7))], 0.006, 0.014, 0.03), CLAY, bone, fuse=False, mirror=True, surface="shell")
    # The forehead's: cast from ahead and above, down to the root of the trunk
    d = unit(0, 0.86, -0.5); up = np.cross((1.0, 0, 0), d); up = up if up[2] > 0 else -up; o = P(826, 300)
    def ahead(u, v, l):
        R = []
        for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            m = o + np.array([a, 0, 0]) + up * c; q = tree.ray_cast(tuple(m - d * 0.4), tuple(d), 0.8); q = q if q[0] is not None else tree.find_nearest(tuple(m)); R.append(np.array(q[0]) + np.array(q[1]) * h)
        return np.array(R)
    S = grid(-0.13, 0.13, -0.02, 0.12, 0.052, 0.038, 12, 0.34)
    for i, (s, O) in enumerate(zip(S, cells(S, 0.07, 0.0018))):
        if len(O) >= 3 and abs(s[0]) < 0.086 - 0.35 * max(0.02 - s[1], 0) and s[1] > -0.012:
            c = ramp([rs.rand()], [(0, CLAY_DK), (0.5, CLAY), (1, CLAY_LT)])[0]
            V, F = cutout(ahead, rounded(O, 0.13), 0.006, 0.015, 0.03); b.add(f"fclay{i}", (V, F), None, "head", tint=np.tile(c, (len(V), 1)), fuse=False, surface="shell")
    # The brows: two heavy rolls of clay a side, slanting down to the trunk's root
    for i, (A, r) in enumerate((([P(824, 296, 0.102), P(842, 299, 0.082), P(855, 309, 0.054)], (0.017, 0.027, 0.026)), ([P(853, 305, 0.058), P(862, 316, 0.042), P(862, 327, 0.026)], (0.023, 0.026, 0.017)))):
        V, F = tube(A, r, seg=14, per=6); b.add(f"brow{i}", outward((V, F)), None, "head", tint=ramp(np.clip((V[:, 2] - V[:, 2].min()) / np.ptp(V[:, 2]), 0, 1), [(0, "#6E4531"), (0.4, CLAY), (1, CLAY_LT)]), fuse=False, mirror=True, surface="shell")
    for i, (Y, w, h) in enumerate(((334, 0.03, 0.011), (351, 0.033, 0.0115), (368, 0.03, 0.01))):                # clay still on the trunk's root
        def bridge(u, v, l, z=yz(0, Y)[1]):
            R = []
            for a, c, h_ in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                q = tree.ray_cast((a, -0.8, z + c), (0, 1.0, 0), 1.2); R.append(np.array(q[0]) + np.array(q[1]) * h_)
            return np.array(R)
        b.add(f"bridge{i}", cutout(bridge, [(-w, -h * 0.6), (-w * 0.5, -h), (0, -h * 0.7), (w * 0.6, -h), (w, -h * 0.5), (w * 0.9, h * 0.8), (w * 0.3, h), (-w * 0.4, h * 0.8), (-w * 0.9, h)], 0.005, 0.014, 0.02), CLAY if i else CLAY_LT, "head", fuse=False, surface="shell")


# --- ivory -------------------------------------------------------------------------------------------------------------
def tusk(b, name, pts, radii):
    V, F = outward(tube(pts, radii, seg=16, per=7)); L = spline(pts, n=120); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); t = j / 119
    N = V - L[j]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); lit = np.clip(0.5 + 0.5 * N @ unit(0.3, -0.35, 0.9), 0, 1)
    C = ramp(lit, [(0, TUSK_DK), (0.4, TUSK), (0.85, TUSK_LT), (1, TUSK_LT)]) * (0.93 + 0.07 * np.cos(9 * np.arctan2(N[:, 0], N[:, 2]) + 14 * t))[:, None] * np.interp(t, [0, 0.12, 1], [0.8, 1, 1])[:, None]
    b.add(name, (V, F), None, "head", tint=C, fuse=False, mirror=True, surface="shell")


def add_tusks(b):
    tusk(b, "tusk", [P(812, 360, 0.07), P(838, 377, 0.118), P(870, 377, 0.17), P(904, 350, 0.217), P(925, 305, 0.241), P(927, 258, 0.243), P(914, 220, 0.22), P(891, 204, 0.18), P(870, 214, 0.142), P(860, 232, 0.118)],
         [0.036, 0.0385, 0.0385, 0.037, 0.035, 0.032, 0.027, 0.02, 0.012, 0.003])
    tusk(b, "low", [P(826, 388, 0.05), P(834, 418, 0.068), P(842, 452, 0.082), P(860, 474, 0.082), P(890, 468, 0.056), P(918, 446, 0.034), P(938, 420, 0.013)],
         [0.027, 0.0285, 0.029, 0.0285, 0.024, 0.016, 0.003])


# --- the mane ------------------------------------------------------------------------------------------------------------
MANE = [(832, 288, 10), (818, 262, 18), (790, 238, 26), (752, 216, 30), (712, 208, 32), (668, 218, 32), (624, 246, 28), (582, 284, 23), (544, 322, 17), (516, 352, 9)]


def add_mane(b):
    pts = [P(X, Y) for X, Y, _ in MANE]; M = Limb(pts, [h * Q * 1.05 for *_, h in MANE], [0.03, 0.055, 0.074, 0.084, 0.088, 0.084, 0.074, 0.06, 0.044, 0.022], (0, 0, 1))
    V, F = M.solid(nt=44, na=28); b.add("mane", (V, F), None, "body", tint=ramp(np.clip((V[:, 2] - np.interp(-V[:, 1], [-0.2, 0.05, 0.3], [0.42, 0.57, 0.5])) / 0.08, 0, 1), [(0, RED_DK), (0.6, RED), (1, RED)]), fuse=False, surface="hair")
    from mathutils.bvhtree import BVHTree
    fur = Fur(b, BVHTree.FromPolygons(V.tolist(), F)); rs = np.random.RandomState(4)
    A = [(0, RED_DK), (0.3, RED), (1, RED)]; B = [(0, RED_DK), (0.25, RED), (1, RED_LT)]
    for r, (deg, m, L, w) in enumerate(((102, 11, 0.125, 0.05), (66, 10, 0.15, 0.056), (32, 10, 0.155, 0.056), (0, 11, 0.13, 0.05))):
        for i in range(m):
            for s in ((1, -1) if deg else (1,)):
                t = 0.05 + 0.86 * (i + 0.5 * (r % 2)) / m; o = M.at(s * deg + rs.uniform(-6, 6), t)
                back = np.array([0, 0.9, -0.12]); down = np.array([s * 0.35, 0.5, -0.9]); d = down * (deg / 100) + back * (1 - deg / 100)
                fur.tuft("mlock", o, d, L * rs.uniform(0.85, 1.12), w * rs.uniform(0.85, 1.1), B if (i + r) % 3 == 0 else A, "body" if t > 0.14 else "body", flick=0.018 if deg > 50 else 0.045, thick=0.16, sink=0.012, bend=rs.uniform(-0.3, 0.3))
    for i, (x, X, Y, dx, dz, L) in enumerate(((0.0, 828, 276, 0.0, 0.5, 0.085), (0.034, 826, 274, 0.3, 0.4, 0.078), (-0.034, 826, 274, -0.3, 0.4, 0.078), (0.058, 816, 270, 0.55, 0.25, 0.075), (-0.058, 816, 270, -0.55, 0.25, 0.075), (0.018, 812, 252, 0.1, 0.8, 0.09), (-0.02, 808, 250, -0.1, 0.8, 0.09))):
        fur.tuft("fringe", P(X, Y, x) - np.array([0, 0.01, 0]), (dx, -0.75, dz), L, 0.044, B if i % 2 else A, "body", flick=0.035, thick=0.24, sink=0.012)
    return M


def add_tail(b):
    pts = [P(532, 372), P(508, 392, 0.004), P(494, 430, 0.018), P(480, 455, 0.04), P(466, 452, 0.062), P(460, 432, 0.072)]
    b.add("tail", tube(pts, [0.03, 0.02, 0.0145, 0.013, 0.013, 0.013], seg=12), HIDE, "tail"); lick = sibling("kirinine").lick; o = pts[-1]
    for i, (dx, dy, z, L, w) in enumerate(((0.0, 0.005, 1, 0.15, 0.026), (0.014, 0.012, 0.95, 0.115, 0.021), (-0.014, 0.008, 0.95, 0.12, 0.021), (0.007, -0.014, 0.9, 0.1, 0.019), (-0.004, 0.02, 0.85, 0.095, 0.019))):
        e = o + np.array([dx * 1.4, dy * 1.4, L * z]); V, F = lick([o - (0, 0, 0.022), o + np.array([dx, dy, L * 0.22]), o + np.array([dx * 1.8, dy * 1.8, L * 0.55]), e], [0.011, w, w * 0.8, 0.0015], (0.6, 0.8, 0), 0.7)
        b.add(f"tuft{i}", (V, F), None, "tail", tint=ramp((V[:, 2] - o[2] + 0.02) / (L + 0.02), [(0, RED_DK), (0.35, RED), (1, RED_LT if i % 2 else RED)]), fuse=False, surface="hair")


def paints(b):
    b.paint(lambda V: poly([(520, 330), (522, 420), (544, 422), (570, 400), (590, 372), (606, 404), (630, 402), (650, 380), (672, 376), (690, 372), (700, 398), (712, 422), (736, 428), (756, 410), (766, 385), (766, 300), (765, 160), (560, 160)], yz, 0.005)(wrap(V)), CRACK, on=["trunk", "hump", "rump", "foremass", "hindmass"])
    b.paint(lambda V: 0.8 * (1 - smoothstep(0.12, 0.26, V[:, 2])) , HIDE_DK, on=["trunk"])
    b.paint(lambda V: 0.5 * smoothstep(0.02, -0.06, np.abs(V[:, 0]) - 0.14) * (1 - smoothstep(0.1, 0.24, V[:, 2])), HIDE_DK, on=["fore", "hind"])
    b.paint(lambda V: inside(-0.012 * (P(0, 0)[2] - P(0, 318)[2]) / 0.49 - (V[:, 2] - P(0, 322)[2]), 0.004) * inside(V[:, 1] - P(800, 0)[1], 0.01) * inside(np.abs(V[:, 0]) - 0.084, 0.004), CRACK, on=["skull"])
    b.paint(lambda V: 0.6 * inside(np.linalg.norm((V - P(842, 326, 0.07) * (np.sign(V[:, :1]) * (1, 0, 0) + (0, 1, 1))) / (0.04, 0.05, 0.03), axis=1) - 1, 0.25), HIDE_DK, on=["skull", "facef", "socket"])


ALMOND = [(-1.05, -0.62), (-0.55, -0.2), (0.1, 0.24), (0.7, 0.62), (1.08, 0.7), (1.0, 0.05), (0.6, -0.58), (0.0, -0.86), (-0.65, -0.86)]


def tuskendon(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); add_head(b); add_tail(b); paints(b); tree = b.skin(0.007, 4)
    add_clay(b, tree); add_tusks(b); add_mane(b)
    build_worn(b, ("clay", "shclay", "chip"), voxel=0.007, smooth=4, band=0.008, wband=0.05)
    n = unit(0.62, -0.78, 0.05); o = P(846, 329, 0.071); q = tree.ray_cast(tuple(o + n * 0.3), tuple(-n))[0]
    pupil = [(-0.42, -0.25), (-0.25, 0.3), (0.1, 0.4), (0.24, -0.1), (0.1, -0.62), (-0.22, -0.66)]
    eyes_of(b, tree, np.array(q), n, (0.027, 0.021), ALMOND, [(None, EYE, None), (pupil, INK, None), (oval(0.1, 0.14, (-0.16, -0.02), n=12), "#FFFFFF", None)], INK, brow=(0.2, 0.5), line=0.34, fine=0.008, rim=1.24, shut="#D5C2CB")
    k.export(out)


if __name__ == "__main__":
    tuskendon(*args())
