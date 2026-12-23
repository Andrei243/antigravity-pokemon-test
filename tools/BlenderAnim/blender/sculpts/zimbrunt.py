# Zimbrunt (Carpathia No. 10062) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/zimbrunt.py -- <the export's Zimbrunt.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10062-Zimbrunt.jpg) and its brief (CP-dex-2-mountains.md, 62): a
# giant wisent, all weight before: a high hump under a dark mane that falls in rows of heavy locks over shoulders and
# breast and ends in points on a tawny barrel, straw over the loins and burnt orange on the flank; fine legs in dark
# wool with dried earth on the pasterns; the head hung low and heavy, turned aside, dark curls to the brow, a straw
# brow ridge over small grave eyes, a broad muzzle, a long straw beard with dark in it; short black horns that swing out
# and up, and between them the pale six-pointed star of the old Moldavian lands. The churned earth is left out.
#
# Built on zimbrel.py's frame. zimbrunttale.py lays its Tale Form on it: the horns' and the star's colours are
# arguments, and hump() finds the top of its wool.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, tri, unit, spline, sibling, args

zi = sibling("zimbrel")
ie, lu, mu, f_ = zi.ie, zi.lu, zi.mu, zi.f_
Side, Fur, Frame, loft, mix, build, flick, curl, cast = zi.Side, zi.Fur, zi.Frame, zi.loft, zi.mix, zi.build, zi.flick, zi.curl, zi.cast

MANE, MANED, MANEL = "#5A4536", "#35291F", "#7B6049"
TAN, STRAW, ORANGE, BELLY = "#C39454", "#D2B27D", "#C2834A", "#8A6849"
LEG, LEGD, PATCH = "#5C4838", "#3C2F26", "#BF9F6C"
FACE, FACEL, MUZZLE, MUZZLED, NOST = "#94724F", "#B48F61", "#9A7D54", "#6E5438", "#2E241C"
BEARD, BEARDD = "#C6A673", "#A07F50"
HORNS, STAR, STARRIM = ("#4E4A44", "#33322F", "#1F1E1E"), "#F3EBD6", "#2E241D"
HOOF, CLOD, CLOD2, EARIN, INK, LINE = "#45464A", "#7C6347", "#665038", "#987250", "#17110D", "#3C2C20"
EAR, EARDEEP = "#745845", "#7D5C44"

# Skeleton: body (0, 0.05, 0.62), tail (0, 0.7, 0.78), head (0, -0.58, 0.72), ears (+-0.19, -0.76, 0.63), forelegs
# (+-0.26, -0.34, 0.52), hind legs (+-0.26, 0.42, 0.52).
VOXEL, SMOOTH, YAW = 0.0136, 3, -17
ROWS = [(-0.46, 0.76, 0.12, 0.2, 0.24), (-0.4, 0.76, 0.2, 0.33, 0.38), (-0.29, 0.76, 0.255, 0.39, 0.5), (-0.14, 0.75, 0.275, 0.4, 0.52), (0.0, 0.72, 0.272, 0.37, 0.44), (0.13, 0.69, 0.262, 0.33, 0.33),
        (0.27, 0.67, 0.252, 0.3, 0.262), (0.4, 0.66, 0.23, 0.275, 0.235), (0.5, 0.65, 0.18, 0.225, 0.195), (0.555, 0.64, 0.1, 0.13, 0.115)]


def add_body(k, T):
    T.trunk(ROWS, TAN, sq=2.2)
    T.trunk([(-0.44, 0.76, 0.2, 0.3, 0.34), (-0.34, 0.76, 0.275, 0.37, 0.5), (-0.18, 0.76, 0.318, 0.37, 0.56), (-0.06, 0.765, 0.32, 0.31, 0.52), (0.0, 0.775, 0.306, 0.24, 0.46)], MANE, name="cape")
    T.add("neck", loft([((0, -0.3, 0.8), 0.24, 0.32, 0.34), ((0, -0.45, 0.82), 0.235, 0.3, 0.27), ((0.0, -0.58, 0.82), 0.215, 0.25, 0.22)], (0, 0, 1)), MANE, "head")
    T.add("crestfill", ell((0.0, -0.46, 1.03), (0.23, 0.17, 0.2)), MANE, "body")                                          # no hollow between the hump and the poll
    for s, side, dy in ((1, "R", 0.02), (-1, "L", -0.085)):
        T.limb(f"fore{side}", s, [((0.16, -0.29, 0.66), 0.13, 0.16, 0.17), ((0.19, -0.305, 0.52), 0.128, 0.145, 0.155), ((0.2, -0.312 + dy * 0.4, 0.39), 0.102, 0.108, 0.116), ((0.2, -0.345 + dy * 0.75, 0.285), 0.088, 0.098, 0.086),
                                  ((0.198, -0.332 + dy * 0.95, 0.185), 0.071, 0.071, 0.076), ((0.198, -0.34 + dy, 0.115), 0.082, 0.082, 0.082)], LEG, f"leg{side}")
        mu.cloven(T, f"hoof{side}", 0.198 * s, -0.37 + dy, 0.085, 0.1, HOOF, f"leg{side}")
    for s, side, dy in ((1, "R", 0.0), (-1, "L", -0.095)):
        T.limb(f"hind{side}", s, [((0.145, 0.36, 0.7), 0.13, 0.18, 0.165), ((0.175, 0.345, 0.57), 0.135, 0.19, 0.175), ((0.192, 0.345 + dy * 0.3, 0.44), 0.11, 0.135, 0.145), ((0.194, 0.385 + dy * 0.6, 0.355), 0.078, 0.085, 0.09)], TAN, f"hind{side}")
        T.limb(f"shin{side}", s, [((0.192, 0.375 + dy * 0.5, 0.385), 0.095, 0.105, 0.115), ((0.196, 0.415 + dy * 0.7, 0.315), 0.089, 0.093, 0.099), ((0.196, 0.428 + dy * 0.9, 0.2), 0.075, 0.074, 0.084), ((0.196, 0.408 + dy, 0.115), 0.082, 0.082, 0.082)], LEG, f"hind{side}")
        mu.cloven(T, f"hhoof{side}", 0.196 * s, 0.382 + dy, 0.081, 0.1, HOOF, f"hind{side}")
    k.add("tail", tube(T.pts([(0, 0.53, 0.83), (0.01, 0.6, 0.79), (0.04, 0.655, 0.66), (0.06, 0.672, 0.5)]), [0.046, 0.04, 0.031, 0.034], seg=14), TAN, "tail")
    for i, (d, L, w) in enumerate((((0.15, 0.1, -1), 0.26, 0.055), ((0.45, 0.35, -1), 0.22, 0.05), ((-0.25, 0.1, -1), 0.2, 0.048), ((0.1, 0.55, -1), 0.19, 0.045), ((0.2, -0.25, -1), 0.17, 0.045))):
        k.add(f"tailend{i}", flick(T(0.06, 0.672, 0.53), T.way(*d), T.way(0.5, 1, 0), L, w, 0.16, 0.8, sink=0.3, bend=0.2 if i % 2 else -0.15), MANED, "tail")


def add_mane(k, T):
    """The mane: rows of heavy locks one over the next from the withers to its hind edge, the breast and the legs' wool."""
    fur = Fur(k, VOXEL, SMOOTH, 3); rs = np.random.RandomState(7)
    def put(name, p, d, L, w, bone, colour=MANE, hook=0.3, f=0.7, bend=0.0, sink=0.45):
        q, n = fur.near(T(*p)); k.add(name, flick(q - n * w * 0.22, T.way(*d), n, L, w, hook, f, bend=bend, sink=sink), colour, bone)
    # round the trunk at y, a degrees from its ridge
    ring = lambda y, a, r=0.6: (math.sin(math.radians(a)) * r * 0.62, y, 0.79 + math.cos(math.radians(a)) * r)
    for j, (y, angles, L) in enumerate(((-0.02, (0, 16, 33, 50, 67, 84, 101, 118, 136), 0.2), (-0.14, (8, 27, 46, 65, 84, 103, 122, 140), 0.18), (-0.27, (0, 20, 40, 62, 84, 106, 128), 0.17))):
        for i, a in enumerate(angles):
            for s in ((1, -1) if a else (1,)):
                back = np.interp(a, [0, 60, 100, 140], [1.0, 0.9, 0.55, 0.3]); down = np.interp(a, [0, 60, 100, 140], [-0.12, -0.75, -1, -1])
                put(f"mane{j}{i}{s}", ring(y - 0.035 * (i % 2) + rs.uniform(-0.012, 0.012), a * s), (s * 0.35 * math.sin(math.radians(a)) * (a < 70), back, down), L * rs.uniform(0.88, 1.15), 0.068, "body", hook=0.24 if a < 50 else 0.12, bend=rs.choice([-1, 1]) * 0.28, f=0.62)
    # before them the mane goes on over the neck to the poll, and rolls in curls on the hump
    for j, (y, angles, L, r) in enumerate(((-0.39, (0, 24, 48, 72, 96, 120), 0.18, 0.6), (-0.49, (12, 40, 70, 100), 0.17, 0.5))):
        for i, a in enumerate(angles):
            for s in ((1, -1) if a else (1,)):
                put(f"nape{j}{i}{s}", ring(y, a * s, r), (s * 0.3 * math.sin(math.radians(a)), np.interp(a, [0, 60, 120], [1, 0.7, 0.3]), np.interp(a, [0, 60, 120], [0.1, -0.8, -1])), L * rs.uniform(0.9, 1.15), 0.07, "body", hook=0.2, bend=rs.choice([-1, 1]) * 0.35, f=0.62)
    for i, (y, a, h) in enumerate(((-0.33, 26, 1), (-0.31, -30, -1), (-0.2, 6, -1), (-0.17, 44, 1), (-0.15, -46, -1), (-0.31, 60, -1), (-0.3, -62, 1), (-0.08, 22, -1), (-0.07, -20, 1))):
        q, n = fur.near(T(*ring(y, a))); k.add(f"roll{i}", curl(q + n * 0.004, n, T.way(0.2 * h, 1, -0.4), 0.07, 0.05, h, 165, lift=0.55, end=0.7), MANE, "body")
    # the breast: straw among the dark, hanging to between the knees
    for j, (z, y, X, L) in enumerate(((0.72, -0.5, (-0.17, -0.06, 0.06, 0.17), 0.21), (0.58, -0.46, (-0.2, -0.105, 0.0, 0.105, 0.2), 0.2), (0.47, -0.42, (-0.13, -0.045, 0.045, 0.13), 0.17))):
        for i, x in enumerate(X):
            put(f"breast{j}{i}", (x, y, z), (x * 0.8, 0.02, -1), L * (1.12 if (i + j) % 2 else 0.9), 0.066, "body", BEARD if (j, i) in ((0, 1), (1, 3), (1, 0), (2, 1)) else MANE, hook=0.12, f=0.6, bend=0.22 if i % 2 else -0.22)
    for s in (1, -1):
        b = "R" if s > 0 else "L"
        for i, (x, y, z, d, L, c) in enumerate(((0.3, -0.2, 0.5, (0, 0.4, -1), 0.17, LEG), (0.33, -0.3, 0.5, (0.05, 0.1, -1), 0.17, PATCH), (0.3, -0.42, 0.52, (0.02, -0.05, -1), 0.17, PATCH), (0.19, -0.45, 0.5, (0, -0.05, -1), 0.15, PATCH))):
            put(f"elbow{b}{i}", (s * x, y, z), (d[0] * s, d[1], d[2]), L, 0.064, f"leg{b}", c, hook=0.08, bend=0.15 * s)
        for i, (x, y, z, d) in enumerate(((0.18, 0.53, 0.47, (0, 0.3, -1)), (0.3, 0.4, 0.43, (0, 0.2, -1)), (0.28, 0.25, 0.42, (0, 0.15, -1)))):
            put(f"breech{b}{i}", (s * x, y, z), (d[0] * s, d[1], d[2]), 0.11, 0.06, f"hind{b}", TAN, hook=0.08)
    for i, (y, x) in enumerate(((0.02, 0.08), (0.08, -0.07), (0.15, 0.08), (0.22, -0.05))):
        put(f"belly{i}", (x, y, 0.3), (0, 0.5, -1), 0.09, 0.06, "body", TAN, hook=0.05)
    for tag, s, x, y, b in (("fR", 1, 0.198, -0.32, "legR"), ("fL", -1, 0.198, -0.425, "legL"), ("hR", 1, 0.196, 0.408, "hindR"), ("hL", -1, 0.196, 0.313, "hindL")):
        for j, (z, r, L) in enumerate(((0.14, 0.063, 0.068), (0.215, 0.055, 0.075))):
            for i in range(8 - j):
                a = 2 * math.pi * (i + 0.3 + 0.5 * j) / (8 - j); o = np.array([math.cos(a), math.sin(a), 0])
                k.add(f"cuff{tag}{j}{i}", flick(T(s * x + o[0] * r, y + o[1] * r + 0.012 * j, z), T.way(o[0] * 0.55, o[1] * 0.55, -1), T.way(*o), L, 0.04, 0.22, 0.7, sink=0.7), LEG, b)


def head_frame(k, T):
    return Frame(k, T(0, -0.65, 0.84), 0.24, yaw=-11, pitch=-34)


def add_head(k, F):
    F.add("skull", loft([((0, 0.6, 0.05), 0.72, 0.7, 0.62), ((0, 0.2, 0.05), 0.88, 0.8, 0.72), ((0, -0.3, 0.02), 0.86, 0.78, 0.66), ((0, -0.8, -0.04), 0.68, 0.66, 0.5), ((0, -1.2, -0.1), 0.52, 0.5, 0.4)], (0, 0, 1), sq=2.3, seg=26), FACE)
    F.add("cheek", ell((0.42, -0.2, -0.34), (0.42, 0.62, 0.46)), FACE, both=True)
    F.add("brow", loft([((0.36, -1.0, 0.27), 0.11, 0.12, 0.1), ((0.62, -0.76, 0.37), 0.16, 0.16, 0.13), ((0.84, -0.4, 0.36), 0.12, 0.14, 0.1)], (0, 0, 1), side=(0.6, -0.7, 0)), FACEL, both=True)
    F.add("forehead", ell((0, -0.52, 0.4), (0.5, 0.42, 0.4)), MANE)
    F.add("muzzle", loft([((0, -1.08, -0.16), 0.54, 0.44, 0.4), ((0, -1.36, -0.17), 0.64, 0.44, 0.45), ((0, -1.62, -0.18), 0.6, 0.38, 0.4)], (0, 0, 1), sq=2.7, seg=26), MUZZLE)
    F.add("chin", ell((0, -1.24, -0.58), (0.45, 0.38, 0.2)), MUZZLED)
    F.add("sidenose", ell((0.4, -1.42, 0.02), (0.24, 0.24, 0.2)), MUZZLE, both=True)


def add_beard(k, F, T):
    """Locks from the chin and along the jaw that hang straight down whatever way the head is held."""
    down = T.way(0, 0.04, -1); fw = F.way((0, -1, 0)); sd = F.way((1, 0, 0))
    L = [((0.0, -1.2, -0.62), 0.27, BEARD), ((0.24, -1.08, -0.62), 0.27, BEARDD), ((-0.24, -1.08, -0.62), 0.27, BEARD), ((0.0, -0.86, -0.66), 0.32, BEARDD),  ((0.4, -0.66, -0.62), 0.29, BEARD), ((-0.4, -0.66, -0.62), 0.28, BEARDD), ((0.12, -0.66, -0.7), 0.3, BEARDD),
         ((0.62, -0.34, -0.58), 0.27, BEARD), ((-0.62, -0.34, -0.58), 0.27, BEARD), ((-0.1, -0.4, -0.72), 0.27, BEARD), ((0.78, 0.0, -0.42), 0.25, BEARDD), ((-0.78, 0.0, -0.42), 0.25, BEARDD), ((0.4, -0.15, -0.72), 0.24, MANE), ((-0.4, -0.15, -0.72), 0.24, MANE)]
    for i, (p, l, c) in enumerate(L):
        k.add(f"beard{i}", flick(F.at(p), down + sd * p[0] * 0.12, fw + sd * p[0] * 1.2, l, 0.058, 0.12, 0.62, sink=0.25, bend=0.2 if i % 2 else -0.2), c, "head")


def add_mop(k, F):
    """Curls from the poll to the brow, darker than the face; they part round the star."""
    F.add("mop", ell((0, 0.16, 0.56), (0.84, 0.62, 0.42)), MANE)
    rs = np.random.RandomState(4)
    for j, (y, z, X, L, w) in enumerate(((-0.32, 0.7, (-0.54, 0.54), 0.34, 0.2), (-0.05, 0.95, (-0.72, -0.44, -0.14, 0.18, 0.46, 0.74), 0.34, 0.21), (0.2, 1.0, (-0.66, -0.34, 0.0, 0.34, 0.66), 0.46, 0.22), (0.55, 0.86, (-0.6, -0.2, 0.2, 0.6), 0.5, 0.24))):
        for i, x in enumerate(X):
            p = (x, y, z - 0.42 * x * x); n = (x * 0.9, -0.55 + y, 0.8); d = (x * 0.7, -1 if y < 0.4 else 1, -0.55 if y < 0 else -0.1)
            F.add(f"curl{j}{i}", flick(p, d, n, L * rs.uniform(0.9, 1.15), w, 0.42, 0.8, sink=0.4, bend=0.7 * rs.choice([-1, 1]), tip=0.25), MANE)
    for i, (x, d, b) in enumerate(((-0.6, (-0.5, 0.5, 1), 0.6), (-0.2, (-0.1, 0.6, 1), -0.6), (0.2, (0.3, 0.6, 1), 0.6), (0.6, (0.6, 0.5, 1), 0.6))):
        F.add(f"hook{i}", flick((x, 0.25, 1.0 - 0.4 * x * x), d, (0.3, -1, 0.1), 0.36, 0.17, 0.05, 0.85, sink=0.4, bend=b, tip=0.3), MANE)


def skin(k, F, T):
    def colour(P, C):
        p = T.back(P); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; q = F.back(P); a = np.abs(q[:, 0]); h = zi.relief(k, P) / 1.95
        is_ = lambda c: np.linalg.norm(C - srgb(c), axis=1) < 0.03
        hide, leg, face, mane, straw = is_(TAN), is_(LEG), is_(FACE), is_(MANE), is_(BEARD) | is_(BEARDD) | is_(PATCH)
        # the hide: straw over the loins, orange on the flank, brown beneath, dark wool from the hocks down
        jag = lambda f: tri(y * f + p[:, 0] * 2)
        hide = hide * 1.0
        C = mix(C, ORANGE, hide * smoothstep(0.03, -0.03, z - 0.74 - 0.03 * jag(6)) * smoothstep(0.36, 0.31, y + 0.02 * tri(z * 9)))
        C = mix(C, STRAW, hide * smoothstep(0.02, -0.02, np.hypot((y - 0.16) / 0.15, (z - 0.96) / 0.17) - 1 - 0.12 * tri(y * 14)))
        C = mix(C, STRAW, hide * smoothstep(0.02, -0.02, np.hypot((y - 0.41) / 0.1, (z - 0.78) / 0.16) - 1 - 0.12 * tri(z * 12)) * 0.7)
        C = mix(C, BELLY, hide * smoothstep(0.02, -0.02, z - 0.45 - 0.03 * jag(9)) * (y < 0.26) * smoothstep(0.27, 0.23, x))
        C = mix(C, LEG, hide * smoothstep(0.012, -0.012, z - 0.4 - 0.05 * tri(np.arctan2(p[:, 0] - np.sign(p[:, 0]) * 0.19, y - 0.38) * 2.2)) * (y > 0.15) * (np.linalg.norm(C - srgb(MANED), axis=1) > 0.03))
        # the face: a pale bridge and lids, pale round the eye so that it shows, the brow dark round the star
        C = mix(C, FACEL, face * smoothstep(0.05, -0.05, np.linalg.norm((np.stack([a, q[:, 1], q[:, 2]], 1) - (0.64, -0.76, 0.03)) / (0.4, 0.42, 0.36), axis=1) - 1))
        C = mix(C, FACEL, face * smoothstep(0.03, -0.03, a - 0.3 + 0.2 * (q[:, 1] + 1.0)) * smoothstep(0.05, 0.12, q[:, 2]) * smoothstep(-0.72, -0.8, q[:, 1]))
        C = mix(C, MANE, face * smoothstep(0.03, -0.03, a - 0.42 - 0.05 * tri(q[:, 1] * 5)) * smoothstep(0.2, 0.28, q[:, 2]) * smoothstep(-0.92, -0.86, q[:, 1]))
        C = mix(C, MANE, face * smoothstep(-0.05, 0.05, q[:, 1] - 0.12 - 0.1 * tri(q[:, 2] * 3)))
        wool = np.maximum(np.maximum(mane, leg), straw) * 1.0
        C0 = C.copy()
        C = mix(C, MANED, np.maximum(mane, leg) * smoothstep(-0.0004, -0.0042, h)); C = mix(C, MANEL, np.maximum(mane, leg) * smoothstep(0.0026, 0.0066, h) * 0.8)
        C = mix(C, "#7E6140", straw * smoothstep(-0.0004, -0.004, h) * 0.9)
        C = mix(C, "#7A5636", face * smoothstep(-0.0008, -0.0045, h) * 0.8); C = mix(C, "#8A5A30", hide * smoothstep(-0.0008, -0.0045, h) * 0.8 * smoothstep(0.46, 0.4, y))
        return C
    return colour


def add_muzzle(k, F, tree, r=0.026):
    for s in (1, -1):
        k.decal(cast(tree, F, s * 0.31, -0.04), F.way((s * 0.42, -1, 0.25)), (0.175 * F.g, 0.13 * F.g), NOST, up=F.way((s * -0.5, 0, 1)), eps=0.0042, rings=4, segs=28)
        P = [cast(tree, F, x * s, z, y=y, d=d) for x, y, z, d in ((0.0, 0, -0.49, (0, -1, 0)), (0.2, 0, -0.49, (0, -1, 0)), (0.42, -0.6, -0.48, (s * 0.5, -1, 0)), (0.3, -1.34, -0.49, (s, -0.3, 0)), (0.3, -1.14, -0.55, (s, -0.2, 0)), (0.3, -1.0, -0.64, (s, -0.2, 0)))]
        k.add(f"lips{s}", tube(P, [r * F.g] * 5 + [r * F.g * 0.4], seg=6, per=4), LINE, "head", fuse=False)


def add_earth(k, T, tree):
    """Clods of dried earth caught in the wool over each hoof: three or four to a leg, large."""
    rs = np.random.RandomState(9); G = ([], [])
    for s, x, y, b in ((1, 0.198, -0.33, "legR"), (-1, 0.198, -0.43, "legL"), (1, 0.196, 0.42, "hindR"), (-1, 0.196, 0.32, "hindL")):
        S = []
        for i, (a, z, r) in enumerate(((-100, 0.2, 0.034), (-35, 0.185, 0.03), (30, 0.215, 0.028), (-160, 0.17, 0.028), (110, 0.19, 0.032))):
            a = math.radians(a) * s if s > 0 else math.pi - math.radians(a); d = T.way(math.cos(a), math.sin(a), 0.05); o = T(s * x, y, z)
            h = tree.ray_cast(Vector(o + d * 0.4), Vector(-d)); q = np.array(h[0]); v = rs.normal(size=(30, 3)); v /= np.linalg.norm(v, axis=1, keepdims=True)
            S.append(hull(q + d * r * 0.3 + v * r * 1.35 * (1.1, 1.0, 0.85)))
        k.add(f"earth{b}", mu.join(S), CLOD if s > 0 else CLOD2, b, fuse=False, surface="shell")


def hump(k, x, y):
    """The top of the wool over (x, y) of the body as it is drawn, and the way it looks: for what a form lays there."""
    T = Side(k, YAW); tree = Fur(k, VOXEL, SMOOTH, 1).tree; h = tree.ray_cast(Vector(T(x, y, 2.0)), Vector((0, 0, -1)))
    return np.array(h[0]), np.array(h[1])


EYE = [(p[0], p[1]) for p in spline([(-1.1, -0.45, 0), (-0.78, 0.2, 0), (-0.25, 0.55, 0), (0.4, 0.72, 0), (0.95, 0.5, 0), (1.12, -0.05, 0), (0.8, -0.62, 0), (0.15, -0.92, 0), (-0.6, -0.88, 0)], per=4, closed=True)]


def grave(u, v):
    """A grave eye, u to the back of the head: brown under the brow's shade, black at its heart, one small light."""
    c = mix(np.tile(srgb("#4A2E1A"), (len(u), 1)), "#17100A", smoothstep(-0.6, 0.1, v - 0.25 * u))
    c[np.hypot((u + 0.02) / 0.5, (v + 0.12) / 0.62) < 1] = srgb("#120C08")
    c[np.hypot((u + 0.3) / 0.27, (v - 0.12) / 0.32) < 1] = (0.96, 0.95, 0.9)
    return c


def zimbrunt(src, out, horns=HORNS, star=(STAR, STARRIM)):
    k = Kit(src, coat="fur"); T = Side(k, YAW)
    add_body(k, T); add_mane(k, T)
    F = head_frame(k, T)
    add_head(k, F); add_beard(k, F, T); add_mop(k, F)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    for s, side in ((1, "R"), (-1, "L")):
        zi.horn(k, F, f"horn{side}", s, [(0.55, 0.26, 0.5), (0.95, 0.28, 0.5), (1.36, 0.36, 0.68), (1.5, 0.6, 1.1), (1.3, 0.88, 1.5)], [0.25, 0.25, 0.215, 0.14, 0.02], horns)
        zi.leaf_ear(k, F, side, (0.74, 0.16, 0.04), (0.8, 0.34, -0.42), 0.98, 0.56, (EAR, EARIN, EARDEEP), face=(0.55, -0.6, 0.6))
    add_muzzle(k, F, tree); add_earth(k, T, tree)
    zi.star(k, cast(tree, F, 0.0, 0.42, d=(0, -0.8, 0.6), y=-0.6), F.way((0, -0.8, 0.6)), F.way((0.05, 0, 1)), 0.3 * F.g, 6, star[0], star[1], inner=0.56, eps=0.005, grow=1.2)
    E, N, H = (0.64, -0.76, 0.05), (0.8, -0.6, 0.1), (0.24, 0.25)
    build(k, skin(k, F, T), voxel=VOXEL, smooth=SMOOTH, band=0.009, wband=0.07)
    lu.eyes(k, F, E, N, H, EYE, grave, FACEL, INK, up=(0, 0.45, 0.88), line=0.2, lift=0.0085)
    k.export(out)


if __name__ == "__main__":
    zimbrunt(*args())
