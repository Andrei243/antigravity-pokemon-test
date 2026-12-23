# Omenblade (No. 2359 of our own, grown from Absol) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/omenblade.py -- <the export's Omenblade.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2359-Omenblade.jpg): Absol grown into a black lion of ill omen. The
# scythe of a horn at its -X side is a double one now, a crescent on a stem with a point up and a point down, and on the
# +X side, new, a second crescent stands against it; the white coat has drawn in to a great mane of pale and lavender
# locks, and that has grown into two wings of ragged feathers it cannot fly with; the face is slate, plated at brow and
# cheek, its red eyes narrow under the brow, a dark lozenge on its forehead where Absol's oval was; the tail is a long
# black cord with a steel scythe at its end.
# The joints are Absol's a twelfth larger: body (0, 0.044, 0.432), head (0, -0.22, 0.594), tail (0, 0.286, 0.475), legs
# (+-0.085, -0.132, 0.346), hinds (+-0.085, 0.198, 0.346). The wings hang on body: there is no bone for them.
# Importable: tress (a two-toned lock of some thirty points), pinion (a ragged feather in a wing's plane), scythe (a
# ridged crescent blade in two tones).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl, ra = sibling("glacirune"), sibling("raitenko")
Bird, vane = gl.Bird, gl.vane
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick, cutout = sibling("kirinine").lick, sibling("totemsight").cutout

COAT, COAT2, FACE, PLATE, DEEP, NOSE, INK = "#2F3743", "#262D3B", "#414C5B", "#55616F", "#1D232D", "#191E28", "#0E1219"
PALE, MANE, SHADE, DUSK = "#D3D8E1", "#B7BDCB", "#7F869B", "#686E84"
HORN, HORN2, EDGE, STEEL, STEEL2, CLAW, RED, EMBER = "#252C36", "#343D49", "#6C7685", "#AEB7C1", "#626B78", "#8D95A1", "#E8323C", "#FF7A6A"
CAM = unit(0.52, -0.85, 0.17)


# ==== pieces ===================================================================================================================
def tress(b, name, p, d, L, w, up, bone, tones=(SHADE, MANE, PALE), bend=1.0, flick=0.1, thick=0.42, side=0.0, mirror=False):
    """A lock of the mane: rooted at p, streaming along d, L long and w wide, dark at its root and pale at its point; up is
    out of the coat it lies on, side bows it sideways."""
    p, d = np.array(p, float), unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d))); x = np.cross(d, up)
    rows, m = ((0.0, -0.06, 0.55), (0.2, 0.0, 0.95), (0.42, 0.03 * bend, 1.0), (0.64, 0.045 * bend, 0.8), (0.83, 0.04 * bend + flick * 0.4, 0.45)), 6
    V, T = [], []
    for t, h, g in rows:
        c = p + d * L * t + up * L * h + x * L * side * math.sin(math.pi * t * 0.9)
        for q in np.linspace(0, 2 * math.pi, m, endpoint=False):
            V.append(c + x * w / 2 * g * math.cos(q) + up * w / 2 * g * thick * math.sin(q)); T.append(t - 0.1 * abs(math.cos(q)))
    V += [p + d * L + up * L * (0.04 * bend + flick), p - d * w * 0.2 - up * w * 0.2]; T += [1.0, 0.0]; V = np.array(V)
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(4) for j in range(m)]
    F += [[4 * m + j, 4 * m + (j + 1) % m, 5 * m] for j in range(m)] + [[(j + 1) % m, j, 5 * m + 1] for j in range(m)]
    b.add(name, outward((V, F)), None, bone, tint=gl.ramp(T, [(0.0, tones[0]), (0.45, tones[1]), (0.95, tones[2])]), fuse=False, mirror=mirror)


RAGGED = ((0, 0.45, 0.4), (0.12, 0.74, 0.7), (0.34, 1, 0.92), (0.58, 0.94, 1), (0.74, 0.7, 0.86), (0.86, 0.5, 0.5), (0.95, 0.2, 0.24), (1, 0.02, 0.02))


def pinion(b, name, at, normal, root, ang, L, w, bone, off=0.0, thick=0.016, bow=0.1, tones=(DUSK, SHADE, MANE, PALE), tilt=0.0):
    """A long ragged feather in a wing's plane: at(a, z, off) is the plane, ang the degrees it stands over level, its lower
    half in shade."""
    q = math.radians(ang); d, s = np.array([math.cos(q), math.sin(q)]), np.array([-math.sin(q), math.cos(q)])
    t = np.array([r[0] for r in RAGGED]); t2 = np.sort(np.concatenate([t, (t[1:-1] + t[2:]) / 2]))
    P = [at(*(np.array(root) + d * L * f + s * L * bow * (f * f - 0.55 * f)), off) for f in t2]
    l, r = np.interp(t2, t, [q[1] for q in RAGGED]) * w / 2, np.interp(t2, t, [q[2] for q in RAGGED]) * w / 2
    shp, f, g, side = vane(P, l, r, normal, thick, tilt)
    low = np.sign((np.array(P[2]) - P[0])[2] * 0 + 1)
    C = gl.ramp(f, [(0.0, tones[1]), (0.35, tones[2]), (0.85, tones[3])])
    dark = np.where(g * low > 0.5, 0.55, 0.0)[:, None]
    b.add(name, shp, None, bone, tint=C * (1 - dark) + srgb(tones[0]) * dark, fuse=False, mirror=True)


def scythe(b, name, pts, wide, bone, face=(0, -1, 0.1), thick=0.034, tones=(HORN, HORN2, EDGE), outer=1, n=21, mirror=False):
    """A crescent blade along pts, wide its half width at each: a ridge down its middle, its outer half a tone lighter and
    its very edge lighter still."""
    P = spline(pts, n=n); w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(wide)), wide)
    shp, f, g, side = vane(P, w, w, face, thick)
    C = np.tile(srgb(tones[0]), (len(f), 1)); C[g * outer > -0.5] = srgb(tones[1]); C[g * outer > 0.5] = srgb(tones[2])
    b.add(name, shp, None, bone, tint=C, fuse=False, mirror=mirror, surface="shell")
    return P


# ==== the body: a black lion's =================================================================================================
def add_body(b):
    b.add("chest", ell((0, -0.115, 0.415), (0.122, 0.125, 0.15)), COAT, "body")
    b.add("middle", ell((0, 0.04, 0.425), (0.102, 0.18, 0.12)), COAT, "body")
    b.add("rump", ell((0, 0.19, 0.432), (0.115, 0.112, 0.128)), COAT, "body")
    b.add("neck", tube([(0, -0.13, 0.5), (0, -0.2, 0.56), (0, -0.27, 0.6)], [0.115, 0.105, 0.09]), COAT, "head")
    ra.beast_leg(b, "fore", "leg{s}", COAT, ((0.092, -0.135, 0.36), (0.064, 0.088, 0.14)), (6, 0, 0),
                 [(0.097, -0.14, 0.32), (0.106, -0.122, 0.225), (0.11, -0.142, 0.13), (0.112, -0.156, 0.06)], [0.069, 0.059, 0.05, 0.051])
    ra.beast_leg(b, "hind", "hind{s}", COAT, ((0.09, 0.2, 0.345), (0.068, 0.106, 0.142)), (-12, 0, 0),
                 [(0.095, 0.172, 0.28), (0.102, 0.212, 0.2), (0.107, 0.262, 0.14), (0.108, 0.25, 0.056)], [0.07, 0.053, 0.041, 0.045])
    ra.beast_paw(b, "paw", "leg{s}", COAT, CLAW, (0.115, -0.182, 0.0), (0.066, 0.075, 0.042), claws=1.25)
    ra.beast_paw(b, "hpaw", "hind{s}", COAT, CLAW, (0.111, 0.222, 0.0), (0.058, 0.067, 0.037), claws=1.1)
    # the fur and the steel spur at the back of each elbow and hock
    for i, (p, d, L, c, bone) in enumerate((((0.112, -0.078, 0.265), (0.12, 0.75, -0.75), 0.062, COAT2, "leg{s}"), ((0.112, -0.075, 0.22), (0.12, 0.8, -0.55), 0.056, COAT2, "leg{s}"),
                                            ((0.114, -0.092, 0.17), (0.15, 0.7, 0.62), 0.07, CLAW, "leg{s}"),
                                            ((0.112, 0.29, 0.185), (0.1, 0.8, -0.35), 0.05, COAT2, "hind{s}"), ((0.112, 0.288, 0.16), (0.15, 0.62, 0.75), 0.075, CLAW, "hind{s}"))):
        p, d = np.array(p), unit(*d)
        b.add(f"spur{i}", lick([p - d * 0.022, p + d * L * 0.4, p + d * L + (0, 0, 0.008 * (c == CLAW))], [0.019, 0.016, 0.0015], (1, 0, 0), 0.62), c, bone, fuse=False, mirror=True, surface="shell" if c == CLAW else None)
    # the deeper tone the drawing has below: under the belly and down the inner side of the legs
    b.paint(lambda P: inside(P[:, 2] - 0.335, 0.03) * inside(np.abs(P[:, 0]) - 0.085, 0.02) * inside(0.07 - P[:, 2], 0.02), COAT2)


def add_tail(b):
    P = [(0.0, 0.272, 0.475), (0.03, 0.345, 0.415), (0.065, 0.392, 0.31), (0.115, 0.42, 0.215), (0.185, 0.43, 0.17), (0.25, 0.42, 0.195)]
    b.add("tail", tube(P, [0.043, 0.03, 0.0255, 0.0235, 0.022, 0.02], seg=12), COAT, "tail")
    o = np.array(P[-1]); s = unit(*np.cross((0, 0, 1.0), CAM)); z = np.array([0, 0, 1.0])
    at = lambda x, h: o + s * x + z * h
    # the collar it grows from, broken into barbs, and the scythe
    b.add("socket", hull([at(-0.03, -0.022), at(0.014, -0.03), at(0.042, 0.004), at(0.02, 0.05), at(-0.02, 0.04)] + [at(-0.005, 0.0) + CAM * 0.028 * g for g in (1, -1)] + [at(0.02, 0.03) + CAM * 0.022 * g for g in (1, -1)]), STEEL2, "tail", fuse=False, surface="metal")
    scythe(b, "blade", [at(0.012, 0.015), at(0.05, 0.085), at(0.072, 0.165), at(0.072, 0.25), at(0.045, 0.345)], [0.03, 0.037, 0.034, 0.024, 0.001], "tail", face=CAM, thick=0.03, tones=(STEEL2, STEEL, "#C9D0D8"), outer=1)
    for i, (x, h, dx, dz) in enumerate(((0.04, 0.03, 0.05, 0.035), (-0.012, 0.055, -0.026, 0.05))):
        b.add(f"barb{i}", hull([at(x - 0.018, h - 0.014), at(x + 0.012, h - 0.018), at(x, h + 0.02), at(x, h) + CAM * 0.013, at(x, h) - CAM * 0.013, at(x + dx, h + dz)]), STEEL2, "tail", fuse=False, surface="metal")


# ==== the head =================================================================================================================
HC, HS = np.array([0.0, -0.318, 0.622]), 0.113


def h(x, y, z):
    return HC + np.array([x, y, z]) * HS


def hp(shape):
    return np.asarray(shape[0]) * HS + HC, shape[1]


def add_head(b):
    A = lambda n, s, c, **kw: b.add(n, hp(s), c, "head", **kw)
    A("skull", ell((0, 0, 0.12), (0.86, 0.92, 0.84)), FACE)
    A("cheek", ell((0.48, -0.2, -0.3), (0.42, 0.5, 0.52)), FACE, mirror=True)
    A("snout", tube([(0, -0.5, 0.12), (0, -0.92, 0.0), (0, -1.17, -0.12)], [0.46, 0.4, 0.35], seg=18), FACE)
    A("pad", ell((0.23, -1.13, -0.31), (0.27, 0.32, 0.235)), FACE, mirror=True)
    A("jaw", tube([(0, -0.25, -0.66), (0, -0.72, -0.7), (0, -1.05, -0.68)], [0.42, 0.33, 0.26], seg=16), FACE)
    # plates: the brows, swept up and back to the horns' roots; the bridge of the nose; the cheeks
    A("brow", tube([(0.17, -0.9, 0.3), (0.44, -0.8, 0.42), (0.72, -0.52, 0.62), (0.8, -0.2, 0.8)], [0.12, 0.155, 0.15, 0.1], seg=12), PLATE, mirror=True)
    A("bridge", ell((0, -0.93, 0.16), (0.2, 0.36, 0.17), rot=(18, 0, 0)), PLATE)
    A("cheekplate", ell((0.72, -0.25, -0.22), (0.17, 0.34, 0.3), rot=(0, 0, -20)), PLATE, mirror=True)
    kw = dict(fuse=False, surface="shell")
    A("nose", hull([(-0.22, -1.42, 0.0), (0.22, -1.42, 0.0), (0, -1.53, -0.25), (-0.14, -1.28, 0.1), (0.14, -1.28, 0.1), (-0.18, -1.52, -0.08), (0.18, -1.52, -0.08), (0, -1.25, -0.2)], merge=1), NOSE, **kw)
    # the ears: pointed, set low behind the horns' roots, a dark hollow in each
    A("ear", hull([(0.74, 0.0, 0.42), (0.8, 0.18, 0.02), (0.72, 0.3, 0.3), (1.42, 0.16, 0.62), (1.0, -0.06, 0.2), (1.08, -0.02, 0.52)], merge=1), FACE, fuse=False, mirror=True)
    A("earin", hull([(0.88, -0.06, 0.37), (0.93, -0.03, 0.18), (1.27, 0.07, 0.53), (1.0, -0.07, 0.44), (0.9, 0.02, 0.3), (1.1, 0.03, 0.4)], merge=1), DEEP, fuse=False, mirror=True)
    # the small spike before each horn
    A("spike", lick([(0.5, -0.44, 0.72), (0.56, -0.42, 0.98), (0.58, -0.34, 1.26)], [0.13, 0.1, 0.008], (0, 1, 0), 0.7), PLATE, mirror=True, **kw)
    for x, y, z, L, r in ((0.33, -1.2, -0.44, 0.38, 0.08),):
        A(f"fang{x}", lick([(x, y, z + 0.08), (x + 0.01, y - 0.03, z - L * 0.5), (x + 0.01, y + 0.02, z - L)], [r, r * 0.85, 0.006], (1, 0, 0), 0.9), "#D8DCE2", mirror=True, **kw)


def add_face(b, tree):
    """What is drawn on the face: the dark brow between the plates, its lozenge, the lines of the muzzle."""
    at = ra.Skin(tree).of(lambda u, v: (h(u, -3.0, v), np.array([0, 1.0, 0])))
    st = dict(fuse=False)
    b.add("forehead", cutout(at, [(0.0, 0.3), (0.15, 0.52), (0.4, 0.72), (0.4, 0.95), (-0.4, 0.95), (-0.4, 0.72), (-0.15, 0.52)], 0.0025, 0.01, 0.12), DEEP, "head", **st)
    b.add("lozenge", cutout(at, [(0.0, 0.42), (0.12, 0.64), (0.0, 0.9), (-0.12, 0.64)], 0.0055, 0.012, 0.12), PLATE, "head", **st)
    line = lambda n, pts, r, m=False: b.add(n, outward(tube([b_ for b_ in np.array([at([u], [v], [0.001])[0] for u, v in spline([(*q, 0) for q in pts], n=9)[:, :2]])], [r * 0.3] + [r] * 7 + [r * 0.3], seg=6, per=1)), INK, "head", fuse=False, mirror=m)
    line("lip", [(0.0, -0.42), (0.15, -0.5), (0.34, -0.46), (0.5, -0.5), (0.58, -0.64)], 0.0042, True)
    line("philtrum", [(0.0, -0.22), (0.0, -0.42)], 0.0035)


# ==== the horns ==================================================================================================================
def add_horns(b):
    """In units of the model from the head's middle, x and up: the double scythe on its stem at -X, the crescent at +X."""
    at = lambda x, z, y=0.0: HC + np.array([x, 0.02 + y + 0.14 * max(z, 0), z])
    L = [(-0.165, -0.085), (-0.215, -0.02), (-0.237, 0.06), (-0.232, 0.15), (-0.197, 0.235), (-0.135, 0.303), (-0.05, 0.348)]
    scythe(b, "hornA", [at(*p) for p in L], [0.001, 0.017, 0.031, 0.043, 0.036, 0.021, 0.001], "head", face=(0, -1, 0.14), thick=0.042, outer=-1)
    b.add("stem", lick([at(-0.055, 0.045), at(-0.11, 0.08), at(-0.165, 0.09), at(-0.208, 0.082), at(-0.238, 0.07)], [0.038, 0.03, 0.03, 0.036, 0.02], (0, 1, 0), 0.55), HORN, "head", fuse=False, surface="shell")
    R = [(0.05, 0.05), (0.105, 0.062), (0.165, 0.09), (0.195, 0.15), (0.188, 0.225), (0.14, 0.298), (0.06, 0.348)]
    scythe(b, "hornB", [at(*p) for p in R], [0.024, 0.032, 0.042, 0.046, 0.038, 0.022, 0.001], "head", face=(0, -1, 0.14), thick=0.042, outer=1)
    b.add("hornBroot", outward(tube([at(0.05, 0.045), at(0.095, 0.06), at(0.145, 0.082)], [0.037, 0.032, 0.02], seg=10, per=4)), HORN2, "head", fuse=False, surface="shell")
    scythe(b, "hornBspur", [at(0.15, 0.09), at(0.185, 0.045), at(0.186, -0.012)], [0.026, 0.018, 0.001], "head", face=(0, -1, 0.14), thick=0.03, outer=1, n=9)


# ==== the mane ===================================================================================================================
def add_mane(b, k):
    """A core of shaded fur and the locks that lie on it, each row over the next: up and back off the brow, back and down
    at the sides, straight down the breast to a point between the forelegs."""
    m = Bird(k)
    m.add("top", ell((0, -0.175, 0.655), (0.142, 0.145, 0.142)), SHADE, "head")
    m.add("collar", ell((0, -0.17, 0.54), (0.152, 0.15, 0.13)), SHADE, "head")
    m.add("breast", ell((0, -0.225, 0.42), (0.118, 0.09, 0.145)), SHADE, "body")
    m.add("scruff", ell((0, -0.055, 0.52), (0.095, 0.12, 0.075)), SHADE, "body")
    tree = m.skin(0.012)
    n = 0
    for z, y0, a0, a1, count, L, w in ((0.31, -0.2, -50, 50, 7, 0.11, 0.042), (0.36, -0.2, -68, 68, 10, 0.15, 0.046), (0.41, -0.2, -84, 84, 13, 0.175, 0.05), (0.46, -0.19, -98, 98, 16, 0.18, 0.052),
                                       (0.51, -0.18, -150, 150, 21, 0.18, 0.052), (0.56, -0.17, -168, 168, 22, 0.175, 0.052), (0.61, -0.17, -172, 172, 20, 0.17, 0.052), (0.66, -0.17, -175, 175, 18, 0.17, 0.052), (0.71, -0.17, -176, 176, 16, 0.165, 0.052)):
        for i in range(count):
            a = a0 + (a1 - a0) * i / (count - 1) + 5 * math.sin(i * 2.7 + z * 50)
            if z > 0.5 and abs(a) < (38 if z < 0.55 else 58):
                continue
            q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0])
            hit = tree.ray_cast(Vector(np.array([0, y0, z]) + o * 0.5), Vector(-o))
            if hit[0] is None:
                continue
            p, nr = np.array(hit[0]), np.array(hit[1])
            up = float(smoothstep(0.5, 0.74, z)) * float(1 - smoothstep(0.1, 0.75, o[1])); side = abs(math.sin(q))
            flow = np.array([o[0] * (0.2 + 0.25 * up), 0.12 + 1.0 * up + 0.35 * side, -1.0 + 1.15 * up])
            flow = flow + 0.3 * math.sin(i * 2.9 + z * 43) * np.cross(nr, flow)
            d = flow - nr * (flow @ nr); d = unit(*d) + nr * (0.1 + 0.07 * max(o[1], 0))
            j = 1 + 0.24 * math.sin(i * 1.9 + z * 31)
            tress(m, f"lock{n}", p - nr * (0.01 - 0.012 * max(o[1], 0)) - unit(*d) * 0.02, d, L * j, w, nr, "head" if z > 0.5 else "body", (DUSK, SHADE, MANE) if (i * 5 + int(z * 100)) % 7 < 2 else (SHADE, MANE, PALE), bend=1.2, flick=0.08 + 0.06 * math.sin(i * 3.1), side=0.13 * math.sin(i * 2.3 + z * 20)); n += 1
    # the ruff that stands round the face, its points thrown out and back
    for ring, (rx, rz, count, L, y) in enumerate(((0.128, 0.132, 21, 0.17, -0.26), (0.092, 0.098, 18, 0.165, -0.3))):
        for i in range(count):
            a = math.radians(-142 + 284 * (i + 0.5 * ring * 0) / (count - 1)); o = np.array([math.sin(a), 0, -math.cos(a)])      # 0 under the chin, round to either ear
            p = np.array([0, 0, 0.6]) + o * (rx, 0, rz); hit = tree.ray_cast(Vector((p[0], -0.8, p[2])), Vector((0, 1, 0)))
            p[1] = min(hit[0][1] if hit[0] is not None else y, y) - 0.004
            hi = max(o[2], 0)
            d = unit(o[0] * 0.95, 0.42, o[2] * 0.7 - 0.3 + 0.35 * hi)
            tress(m, f"ruff{ring}{i}", p - d * 0.03, d, L * (1 + 0.2 * math.sin(i * 2.6 + ring)), 0.05, unit(o[0] * 0.35, -1, o[2] * 0.35), "head", (DUSK, SHADE, MANE) if (i + ring) % 4 == 1 else (SHADE, MANE, PALE), bend=1.0, flick=-0.05, side=0.14 * math.sin(i * 1.7 + ring))
    # the crest that springs from the brow between the horns and falls back over the crown
    for i, (x, y, z, dx, dy, dz, L, w) in enumerate(((0.0, -0.33, 0.715, 0.0, 0.35, 1.0, 0.15, 0.06), (0.045, -0.325, 0.712, 0.25, 0.4, 1.0, 0.13, 0.055), (-0.045, -0.325, 0.712, -0.25, 0.4, 1.0, 0.135, 0.055), (0.02, -0.285, 0.75, 0.12, 0.6, 1.0, 0.15, 0.06),
                                                     (-0.03, -0.275, 0.755, -0.15, 0.7, 1.0, 0.14, 0.06), (0.075, -0.27, 0.73, 0.35, 0.7, 0.8, 0.13, 0.055), (-0.075, -0.27, 0.73, -0.35, 0.7, 0.8, 0.13, 0.055), (0.0, -0.225, 0.775, 0.05, 1.0, 0.7, 0.15, 0.062),
                                                     (0.05, -0.2, 0.775, 0.2, 1.0, 0.55, 0.15, 0.062), (-0.05, -0.2, 0.775, -0.2, 1.0, 0.55, 0.15, 0.062), (0.02, -0.14, 0.775, 0.1, 1.0, 0.2, 0.15, 0.062), (-0.03, -0.14, 0.775, -0.1, 1.0, 0.2, 0.15, 0.062))):
        d = unit(dx, dy, dz); tress(m, f"crest{i}", np.array((x, y, z)) - d * 0.03, d, L, w, np.cross(d, np.cross((0, -0.6, 1.0), d)), "head", flick=-0.12, bend=1.6, side=0.1 * (-1) ** i)
    # the crown, falling back over the nape
    for i, (x, y) in enumerate(((0.0, -0.045), (0.045, -0.055), (-0.045, -0.055), (0.085, -0.075), (-0.085, -0.075), (0.022, -0.08), (-0.022, -0.08), (0.065, -0.1), (-0.065, -0.1), (0.0, -0.115), (0.04, -0.13), (-0.04, -0.13), (0.09, -0.14), (-0.09, -0.14), (0.015, -0.16), (-0.02, -0.165))):
        hit = tree.ray_cast(Vector((x, y, 1.2)), Vector((0, 0, -1))); p, nr = np.array(hit[0]), np.array(hit[1])
        flow = np.array([x * 2.5 + 0.15 * math.sin(i * 2.2), 1.0, -0.35]); d = unit(*(flow - nr * (flow @ nr))) + nr * 0.13
        tress(m, f"crown{i}", p + nr * 0.003 - unit(*d) * 0.02, d, 0.16 * (1 + 0.15 * math.sin(i * 1.7)), 0.054, nr, "head", (DUSK, SHADE, MANE) if i % 4 == 2 else (SHADE, MANE, PALE), bend=1.0, flick=0.08, side=0.12 * (-1) ** i)
    # the scruff between the shoulders, down to where the wings part
    for i, (x, y, L) in enumerate(((0.0, 0.03, 0.12), (0.045, 0.02, 0.12), (-0.045, 0.02, 0.12), (0.022, -0.01, 0.13), (-0.022, -0.01, 0.13), (0.065, -0.015, 0.13), (-0.065, -0.015, 0.13), (0.0, -0.05, 0.13), (0.045, -0.045, 0.13), (-0.045, -0.045, 0.13))):
        hit = tree.ray_cast(Vector((x, y, 1.2)), Vector((0, 0, -1))); z = min(hit[0][2], 0.6)
        tress(m, f"scruff{i}", (x, y, z + 0.004), (x * 3, 1.0, -0.42), L, 0.05, (x * 2, 0.35, 1.0), "body", bend=1.2, flick=0.1, side=0.1 * (-1) ** i)
    # the forelock's three points down on the brow
    for i, (x, L) in enumerate(((0.0, 0.075), (0.034, 0.055), (-0.034, 0.055))):
        p = np.array((x, -0.375, 0.755)); d = unit(x * 6, -0.62, -0.8)
        tress(m, f"forelock{i}", p, d, L, 0.036, (0, -1, 0.7), "head", bend=0.5, flick=0.0)
    m.build(voxel=0.011, smooth=3, name="mane")


# ==== the wings ==================================================================================================================
class Vane:
    """The upright plane of a wing, which looks a little more ahead than aside, so that both cameras see both wings."""
    EX, EZ, O = unit(0.8, 0.6, 0), np.array([0, 0, 1.0]), np.array([0.07, -0.055, 0.5])
    N = np.cross(unit(0.8, 0.6, 0), (0, 0, 1.0))

    def __call__(self, a, z, off=0.0):
        return self.O + self.EX * a + self.EZ * z + self.N * off


def add_wings(k):
    b, at = Bird(k), Vane()
    ARM = [(-0.05, -0.05), (0.04, 0.0), (0.11, 0.075), (0.165, 0.165), (0.19, 0.225)]
    b.add("arm", tube([at(*p) for p in ARM], [0.056, 0.042, 0.032, 0.026, 0.018]), MANE, "body", mirror=True)
    L = spline([(*p, 0) for p in ARM], n=41)[:, :2]; on = lambda t: L[int(round(8 + 32 * t))]
    n = 0
    # the long feathers: a fan at the hand, then along the arm to the shoulder
    for i, (t, ang, ln, w) in enumerate(((1.0, 62, 0.2, 0.046), (1.0, 49, 0.29, 0.054), (0.97, 37, 0.315, 0.058), (0.92, 27, 0.365, 0.06), (0.84, 18, 0.33, 0.06), (0.74, 10, 0.34, 0.06), (0.62, 2, 0.29, 0.06), (0.5, -5, 0.3, 0.06), (0.36, -13, 0.245, 0.06), (0.2, -23, 0.235, 0.058), (0.05, -36, 0.175, 0.056))):
        pinion(b, f"long{i}", at, Vane.N, on(t), ang, ln, w, "body", off=0.002 * (i % 2) - 0.001 * i + 0.004); n += 1
    # shorter ones over their roots, two rows on each face
    for f in (1, -1):
        for r, (reach, w, off, count) in enumerate(((0.68, 0.05, 0.013, 12), (0.46, 0.047, 0.023, 12), (0.3, 0.043, 0.034, 11))):
            for i in range(count):
                t = 1 - i / (count - 1); ang = 58 - 92 * (1 - t) ** 0.85
                ln = (0.17 + 0.135 * math.sin(math.pi * (0.2 + 0.62 * (1 - t)))) * reach
                pinion(b, f"cover{f}{r}{i}", at, Vane.N, on(t) - np.array([0.012 + 0.016 * r, -0.006 * r]), ang + 6 * math.sin(i * 2.1 + r), ln * (1 + 0.12 * math.sin(i * 3.3)), w, "body", off=f * (off + 0.0015 * (i % 2)), thick=0.018, tones=(SHADE, SHADE, MANE, PALE))
    # the leading edge: short points that turn up off the arm
    for i in range(7):
        t = i / 6; p = on(t); d = np.array((-0.25 + 0.5 * t, 1.0)); q = at(*p) ; dd = unit(*(Vane.EX * d[0] + Vane.EZ * d[1]))
        tress(b, f"lead{i}", q - dd * 0.02, dd, 0.1 - 0.02 * t, 0.045, Vane.N, "body", flick=0.0, bend=0.3, side=0.12, mirror=True)
    # fur that carries the mane on over the shoulder and under the wing
    for i, (x, y, z, d, ln) in enumerate(((0.085, -0.06, 0.545, (0.35, 0.9, 0.35), 0.13), (0.1, -0.06, 0.505, (0.4, 0.95, 0.0), 0.13), (0.105, -0.055, 0.465, (0.25, 0.9, -0.35), 0.125), (0.1, -0.02, 0.485, (0.25, 1.0, -0.12), 0.14), (0.04, -0.03, 0.55, (0.1, 1.0, 0.0), 0.15), (0.075, 0.02, 0.535, (0.15, 1.0, -0.2), 0.13), (0.03, 0.045, 0.545, (0.05, 1.0, -0.12), 0.12))):
        tress(b, f"shoulder{i}", (x, y, z), d, ln, 0.062, (0.5, 0, 0.85), "body", flick=0.05, mirror=True)
    b.build(voxel=0.011, smooth=3, name="wings")


EYE = [(-1.0, -0.72), (-0.45, -0.1), (0.1, 0.3), (0.6, 0.62), (1.0, 0.8), (0.95, 0.12), (0.6, -0.5), (0.05, -0.82), (-0.5, -0.92)]


def look(u, v):
    C = np.tile(srgb(RED), (len(u), 1))
    C[v < -0.45] = srgb(EMBER)
    C[np.abs(u - 0.12) < 0.13 * np.sqrt(np.clip(1 - (v / 1.1) ** 2, 0, 1))] = srgb("#26070C")
    return C


def omenblade(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_mane(b, k); add_wings(k)
    add_body(b); add_head(b)
    tree = b.skin(0.0085)
    add_face(b, tree); add_tail(b); add_horns(b)
    b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.05)
    E = []
    for s in (1, -1):
        n = unit(0.5 * s, -0.86, 0.06); p = h(0.5 * s, -0.82, 0.13)
        E.append((steady(k, p, n, reach=0.0025), n))

    def lay(state):
        lay_eyes(k, state, E, (0.0315, 0.0235), EYE, look, FACE, INK if state in ("Open", "Fierce") else "#D9444C", rimwide=1.28, shut=1.0, line=0.2)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    omenblade(*args())
