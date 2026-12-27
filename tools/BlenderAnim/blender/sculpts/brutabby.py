# Brutabby (No. 2432 of our own, grown from Purugly) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/brutabby.py -- <the export's Brutabby.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2432-Brutabby.jpg) and its three views: Purugly got up on its hind
# legs, the boss of an alley: a grey tabby built like a wrestler, all chest and belly on two bent legs, great arms that
# hang to the knee, the head broad and flat-faced, all jowl, under small ears, sunk between the shoulders in a cream ruff. One prong of Purugly's twin tail is still tied
# round the waist, a belt now, knotted in front with its black brush hanging; the other curls up behind. The stripes have
# gone from white to black, the smirk to a scowl with the lower fangs out, and both ears are torn, the right one worst.
# The skeleton is Purugly's, a cat on four legs: body (0, 0.022, 0.352), head (0, -0.13, 0.506), ears (0.086, -0.108, 0.66),
# legs (0.14, -0.108, 0.154), hinds (0.14, 0.151, 0.154). It stands on the hind bones; the arms are the body's, since the
# forelegs' joints are down by its fists, and the ears the head's, since theirs are inside the skull.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, loop, slab, srgb, inside, smoothstep, unit, spline, outward, sibling, args

beast = sibling("raitenko")
Bird, Skin, tinted = beast.Bird, beast.Skin, beast.tinted
build_worn = sibling("ravagoose").build_worn
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
lock = sibling("lancerow").lock
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

GREY, LIGHT, SHADE, STRIPE = "#928D87", "#A09B95", "#77716F", "#34332F"
RUFF, RUFF2, MUZZLE, NOSE, EARIN = "#CFC7BC", "#B5ACA4", "#DAD4C9", "#7A605E", "#8B756E"
CLAW, BRUSH, BRUSH2, INK, FANG, SCAR = "#33322F", "#2C272D", "#3F3A40", "#1D191B", "#F6F1E2", "#B98A86"

HC, HS = np.array([0.0, -0.105, 0.7]), 0.122


def h(x, y, z):
    return HC + np.array([x, y, z]) * HS


def hp(shape):
    return np.asarray(shape[0]) * HS + HC, shape[1]


def slash(u0, v0, u1, v1, w, bow=0.0, n=13, fat=0.42, wild=0.0):
    """The outline of a tabby's stripe: a tapering wedge from (u0, v0), blunt, to its point at (u1, v1), bowed aside by bow of its length."""
    a, c = np.array((u0, v0), float), np.array((u1, v1), float); d = c - a; L = np.linalg.norm(d); d /= L; m = np.array((-d[1], d[0]))
    t = np.linspace(0, 1, n); P = a + np.outer(t * L, d) + np.outer(np.sin(math.pi * t) * bow * L, m)
    g = np.where(t < fat, 0.35 + 0.65 * np.sin(math.pi / 2 * t / fat), np.cos(math.pi / 2 * np.clip((t - fat) / (1 - fat), 0, 1)) ** 0.8) * w
    g = np.maximum(g * (1 + wild * np.sin(t * 17)), 0.0008)
    return [tuple(p) for p in P + m * g[:, None]] + [tuple(p) for p in (P - m * g[:, None])[::-1]]


def add_body(b):
    b.add("pelvis", ell((0, 0.08, 0.268), (0.172, 0.142, 0.1)), GREY, "body")
    b.add("belly", ell((0, -0.008, 0.402), (0.226, 0.226, 0.168)), GREY, "body")
    b.add("chest", ell((0, 0.02, 0.545), (0.2, 0.135, 0.108)), GREY, "body")
    b.add("hump", ell((0, 0.08, 0.565), (0.182, 0.112, 0.118)), GREY, "body")
    b.add("pec", ell((0.088, -0.066, 0.545), (0.096, 0.058, 0.062), rot=(-8, -8, 0)), GREY, "body", mirror=True)
    b.add("neck", tube([(0, 0.05, 0.62), (0, -0.01, 0.655), HC + (0, 0.02, -0.01)], [0.125, 0.115, 0.098]), GREY, "head")
    # two bent legs set wide: the thigh a great haunch down to the knee, a short thick shin, a broad foot
    b.add("thigh", ell((0.135, 0.066, 0.232), (0.092, 0.112, 0.108), rot=(12, -10, 0)), GREY, "hind{s}", mirror=True)
    b.add("shin", tube([(0.152, 0.05, 0.165), (0.168, 0.088, 0.105), (0.172, 0.085, 0.058)], [0.08, 0.063, 0.058]), GREY, "hind{s}", mirror=True)
    b.add("foot", ell((0.176, 0.036, 0.046), (0.075, 0.1, 0.048)), GREY, "hind{s}", mirror=True)
    for i, dx in enumerate((-0.048, 0.0, 0.048)):
        t = np.array([0.18 + dx, -0.052 + 7 * dx * dx, 0.034])
        b.add(f"toe{i}", ell(t, (0.029, 0.04, 0.034)), GREY, "hind{s}", mirror=True)
        d = unit(dx * 5, -1, 0)
        b.add(f"toeclaw{i}", lick([t + d * 0.022 + (0, 0, 0.012), t + d * 0.045 + (0, 0, 0.007), t + d * 0.058 - (0, 0, 0.026)], [0.0155, 0.0145, 0.002], (1, 0, 0), 0.9), CLAW, "hind{s}", fuse=False, mirror=True, surface="shell")
    # its shade: under the breast, under the belt, inside the legs
    b.paint(lambda P: 0.7 * smoothstep(0.522, 0.507, P[:, 2] + 0.35 * np.clip(np.abs(P[:, 0]) - 0.09, 0, 1)) * smoothstep(0.482, 0.505, P[:, 2]) * inside(P[:, 1] + 0.02, 0.02), SHADE, on=["pec", "belly", "chest"])
    b.paint(lambda P: 0.7 * smoothstep(0.335, 0.31, P[:, 2]) * smoothstep(0.15, 0.12, np.abs(P[:, 0])), SHADE, on=["pelvis", "belly", "thigh"])


    # the breast under the bib is cream too, down to its point
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.125 * np.clip((P[:, 2] - 0.47) / 0.13, 0, 1), 0.006) * inside(P[:, 1] + 0.03, 0.01) * inside(P[:, 2] - 0.64, 0.01), RUFF2, on=["chest", "pec", "neck"])


HAND = np.array([0.322, -0.095, 0.25])


def add_arms(b):
    b.add("delt", ell((0.216, 0.03, 0.57), (0.094, 0.102, 0.1), rot=(0, 18, 0)), GREY, "body", mirror=True)
    b.add("upper", tube([(0.232, 0.03, 0.55), (0.294, 0.045, 0.465), (0.31, 0.036, 0.41)], [0.084, 0.078, 0.07]), GREY, "body", mirror=True)
    b.add("fore", tube([(0.31, 0.036, 0.41), (0.322, -0.015, 0.352), (0.322, -0.062, 0.292)], [0.074, 0.08, 0.066]), GREY, "body", mirror=True)
    b.add("palm", ell(HAND, (0.062, 0.068, 0.058), rot=(12, 0, 0)), GREY, "body", mirror=True)
    for i, (x, L) in enumerate(((0.046, 0.92), (0.016, 1.0), (-0.014, 1.0), (-0.043, 0.9))):          # knuckles forward, the fingers curled under
        o = HAND + (x, -0.05 + 5 * x * x, -0.008)
        P = [o, o + (0, -0.022, -0.03 * L), o + (0, -0.008, -0.062 * L)]
        b.add(f"finger{i}", tube(P, [0.026, 0.0265, 0.0215]), GREY, "body", mirror=True)
        b.add(f"claw{i}", lick([P[2] + (0, -0.006, -0.006), P[2] + (0, -0.006, -0.026), P[2] + (0, 0.014, -0.045)], [0.0155, 0.0135, 0.002], (1, 0, 0), 0.9), CLAW, "body", fuse=False, mirror=True, surface="shell")
    T = [HAND + (-0.042, -0.02, 0.018), HAND + (-0.066, -0.05, -0.004), HAND + (-0.06, -0.072, -0.034)]
    b.add("thumb", tube(T, [0.029, 0.0265, 0.021]), GREY, "body", mirror=True)
    b.add("thumbclaw", lick([T[2] + (0, -0.006, -0.002), T[2] + (0.002, -0.014, -0.018), T[2] + (0.006, -0.008, -0.038)], [0.0155, 0.0135, 0.002], (1, 0, 0), 0.9), CLAW, "body", fuse=False, mirror=True, surface="shell")
    # cream fur thrown out behind each elbow
    for i, (p, d, L, w) in enumerate((((0.35, 0.05, 0.4), (0.42, 0.45, 0.85), 0.1, 0.046), ((0.352, 0.075, 0.385), (0.35, 0.8, 0.6), 0.095, 0.046), ((0.345, 0.03, 0.375), (0.62, 0.25, 0.6), 0.08, 0.044), ((0.335, 0.085, 0.36), (0.2, 1, 0.2), 0.085, 0.044), ((0.35, 0.052, 0.36), (0.55, 0.55, 0.05), 0.066, 0.042))):
        b.add(f"elbow{i}", lock(np.array(p) + (0.018, 0, 0) - unit(*d) * 0.03, d, L, w, 0.03, up=(1, 0.3, 0.1), flick=0.1), RUFF if i % 2 == 0 else RUFF2, "body", fuse=False, mirror=True)


def add_fur(b):
    # the ruff round the back of the neck, and a bib of it that comes to a point on the breast
    n = 0
    for r, (z, R, dz, L, count) in enumerate(((0.672, 0.118, -0.55, 0.082, 14), (0.638, 0.138, -0.7, 0.088, 15))):
        for i in range(count):
            a = math.radians(66 + (294 - 66) * (i + 0.5 * (r % 2)) / (count - 0.5)); o = np.array([math.sin(a), -math.cos(a), 0])
            p = np.array([0, 0.03, z + 0.03 * max(-math.cos(a), 0)]) + o * R * np.array([1.08, 1, 1])
            b.add(f"ruff{n}", lock(p, o + (0, 0, dz + 0.15 * math.sin(i * 2.4)), L * (1 + 0.22 * math.sin(i * 1.9 + r)), 0.056, 0.036, up=o * 0.5 + (0, 0, 1), flick=0.12), (RUFF, RUFF2)[(i + r) % 3 == 2], "head" if r == 0 else "body", fuse=False); n += 1
    for r, row in enumerate((((0.13, 0.612, 0.1), (0.098, 0.6, 0.115), (0.056, 0.588, 0.135), (0.0, 0.58, 0.16), (-0.056, 0.588, 0.135), (-0.098, 0.6, 0.115), (-0.13, 0.612, 0.1)), ((0.07, 0.603, 0.085), (0.026, 0.59, 0.095), (-0.026, 0.59, 0.095), (-0.07, 0.603, 0.085)))):
        for i, (x, z, L) in enumerate(row):
            y = -0.148 + 3.2 * x * x - 0.012 * r
            b.add(f"bib{r}{i}", lock((x, y, z), (x * 1.0, -0.62, -1), L, 0.07, 0.036, up=(x * 4, -1, 0.1), flick=0.06), (RUFF, RUFF2)[(i + r) % 2], "body", fuse=False)
    # grey points off the cheeks, and cream behind the hocks
    for i, (x, y, z, d, L) in enumerate(((1.12, 0.12, -0.02, (1, 0.45, -0.45), 0.42), (1.26, 0.02, -0.32, (1, 0.35, -0.6), 0.48), (1.2, -0.08, -0.62, (0.9, 0.2, -0.85), 0.48), (0.98, -0.16, -0.86, (0.6, 0.1, -1), 0.42), (1.12, 0.32, -0.42, (0.8, 0.9, -0.6), 0.48))):
        d = unit(*d); p = h(x, y, z) - d * 0.03
        b.add(f"cheekfur{i}", lock(p, d, L * HS * 1.15 + 0.012, 0.054, 0.034, up=(0.3, -1, 0.2), flick=0.1), (GREY, LIGHT)[i % 2], "head", fuse=False, mirror=True)
    for i, (x, z, L) in enumerate(((0.19, 0.15, 0.075), (0.155, 0.142, 0.075), (0.175, 0.115, 0.07))):
        b.add(f"hock{i}", lock((x, 0.13, z), ((x - 0.17) * 6, 0.7, -0.8), L, 0.046, 0.03, up=(0, 1, 0.4), flick=0.2), (RUFF, RUFF2, RUFF)[i], "hind{s}", fuse=False, mirror=True)


# ---- the twin tail ---------------------------------------------------------------------------------------------------------
def belt_at(a):
    c = math.cos(a)
    return np.array([0.215 * math.sin(a), -0.002 - 0.213 * c, 0.342 - 0.022 * c])


def add_tails(b):
    def bands(count, end=None):
        def f(t, a):
            q = (t * count + 0.16 * np.abs(((a * 2 + 0.25) % 1) - 0.5)) % 1.0
            C = np.where((q > 0.62)[:, None], srgb(STRIPE)[None], srgb(GREY)[None])
            if end:
                C = np.where((t + 0.02 * np.abs(((a * 5) % 1) - 0.5) > end)[:, None], srgb(BRUSH)[None], C)
            return C
        return f
    k0 = 0.16                                                                  # the knot, a little to the +X side of the front
    tinted(b, "belt", [belt_at(a) for a in np.linspace(k0, k0 + 2 * math.pi, 25)], [0.03] + [0.043] * 6 + [0.042] * 6 + [0.03], bands(11), "body", n=150, seg=16)
    # one great overhand knot: a turn of the tail right round the belt, over the strap that comes in from the other side, and the
    # end let fall out of the bottom of it
    K = belt_at(k0); e = unit(0.95, 0.12, 0.34); q1 = unit(*np.cross(e, (0, 0, 1.0))); q2 = np.cross(q1, e); q1 = q1 if q1[1] < 0 else -q1
    b.add("knotturn", loop([K + e * -0.014 + (0, -0.02, 0.004) + 0.056 * math.cos(q) * q1 + 0.058 * math.sin(q) * q2 for q in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.04, seg=14), LIGHT, "body", fuse=False)
    b.add("knotstrap", outward(tube([K + np.array(p) for p in ((0.142, 0.074, -0.004), (0.102, 0.012, 0.01), (0.056, -0.044, 0.036), (0.004, -0.062, 0.034))], [0.036, 0.04, 0.035, 0.026], seg=14)), GREY, "body", fuse=False)
    def falling(t, a):
        edge = 0.45 + 0.05 * np.abs(((a * 5) % 1) - 0.5) * 2
        return np.where((t > edge)[:, None], srgb(BRUSH)[None], srgb(GREY)[None] * (1 - 0.3 * smoothstep(0.24, 0.1, t))[:, None])
    P = [K + np.array(p) for p in ((0.012, -0.045, 0.0), (0.036, -0.066, -0.032), (0.05, -0.074, -0.07), (0.05, -0.068, -0.11), (0.046, -0.062, -0.155), (0.044, -0.06, -0.2), (0.05, -0.062, -0.245))]
    tinted(b, "fall", P, [0.03, 0.036, 0.034, 0.035, 0.046, 0.042, 0.004], falling, "body", n=90, seg=18)
    for i, (x, y, z, L, c) in enumerate(((-0.026, -0.018, -0.13, 0.125, BRUSH2), (0.004, -0.036, -0.12, 0.16, BRUSH), (0.032, -0.022, -0.125, 0.145, BRUSH2), (-0.012, 0.024, -0.13, 0.13, BRUSH), (0.028, 0.022, -0.13, 0.13, BRUSH))):
        b.add(f"brush{i}", lock(K + (0.042 + x, -0.066 + y, z), (x * 4 + 0.06, y * 2, -1), L, 0.052, 0.036, up=(x, y, 0.02), flick=-0.05), c, "body", fuse=False)
    # the other prong: out from the rump to the +X side, round and up behind the arm
    T = [(0.06, 0.16, 0.262), (0.13, 0.235, 0.235), (0.215, 0.275, 0.262), (0.258, 0.265, 0.34), (0.24, 0.25, 0.425), (0.218, 0.255, 0.505), (0.232, 0.285, 0.58), (0.292, 0.312, 0.62)]
    tinted(b, "tail", T, [0.05, 0.047, 0.045, 0.044, 0.043, 0.042, 0.043, 0.04], bands(9, 0.9), "body", n=150, seg=16)


# ---- the stripes -----------------------------------------------------------------------------------------------------------------
def add_stripes(b, tree, arms):
    st = dict(fuse=False, mirror=True); S, A = Skin(tree), Skin(arms)
    C = lambda at, O, f=0.022: cutout(at, O, 0.0045, 0.012, f)
    # across the back, from the spine out, and round on to the flank
    R = 0.17
    at = S.of(lambda u, v: (np.array([0, 0.05, v]) + np.array([math.sin(u / R), math.cos(u / R), 0]) * 0.45, -np.array([math.sin(u / R), math.cos(u / R), 0])))
    for i, (v0, u0, v1, u1, w, bow) in enumerate(((0.645, 0.02, 0.6, 0.15, 0.014, 0.1), (0.585, 0.008, 0.555, 0.16, 0.0165, 0.12), (0.525, 0.012, 0.495, 0.175, 0.0165, 0.12), (0.465, 0.01, 0.44, 0.15, 0.0145, 0.12), (0.49, 0.4, 0.455, 0.24, 0.0135, 0.1), (0.432, 0.44, 0.425, 0.25, 0.013, 0.05))):
        b.add(f"back{i}", C(at, slash(u0, v0, u1, v1, w, bow, wild=0.12)), STRIPE, "body", **st)
    # shoulder, arm and forearm, from the outer side; u: back to front
    out_ = A.of(lambda y, z: (np.array([0.62, y, z]), np.array([-1.0, 0, 0])))
    top = A.of(lambda a, y: (np.array([0.2, y, 0.55]) + np.array([math.sin(a), 0, math.cos(a)]) * 0.4, -np.array([math.sin(a), 0, math.cos(a)])))
    for i, (a0, y0, a1, y1, w, bow) in enumerate(((0.0, 0.05, 1.35, -0.045, 0.085, 0.12), (0.12, 0.1, 1.5, 0.02, 0.085, 0.1))):
        O = [(u, 0.0) for u in ()] or slash(a0, y0 * 5, a1, y1 * 5, w, bow, wild=0.06)
        b.add(f"delt{i}", cutout(lambda u, v, l: top(u, np.asarray(v) / 5, l), O, 0.0045, 0.012, 0.11), STRIPE, "body", **st)
    for i, r in enumerate(((0.118, 0.5, -0.03, 0.468, 0.016, 0.08), (0.05, 0.405, -0.07, 0.4, 0.0155, 0.12), (0.045, 0.352, -0.085, 0.335, 0.0155, 0.12), (-0.02, 0.302, -0.115, 0.285, 0.0125, 0.1))):
        b.add(f"arm{i}", C(out_, slash(*r, wild=0.08)), STRIPE, "body", **st)
    front = A.of(lambda x, z: (np.array([x, -0.6, z]), np.array([0, 1.0, 0])))
    for i, r in enumerate(((0.33, 0.445, 0.24, 0.432, 0.011, -0.1), (0.36, 0.38, 0.262, 0.362, 0.012, -0.1))):
        b.add(f"armfront{i}", C(front, slash(*r, wild=0.08)), STRIPE, "body", **st)
    # thigh and shin, round the limb from its outer side toward the front
    L = S.limb(0.13, 0.065, 0.1)
    for i, r in enumerate(((-0.075, 0.292, 0.075, 0.255, 0.0155, 0.1), (-0.085, 0.235, 0.06, 0.205, 0.0145, 0.1))):
        b.add(f"thighstripe{i}", C(L, slash(*r, wild=0.08)), STRIPE, "hind{s}", **st)
    L = S.limb(0.168, 0.085, 0.06)
    b.add("shinstripe", C(L, slash(-0.045, 0.118, 0.055, 0.1, 0.0115, 0.08)), STRIPE, "hind{s}", **st)
    # the crown's four and one on each cheek
    at = S.of(lambda u, v: (HC + np.array([math.sin(u) * math.cos(v), -math.cos(u) * math.cos(v) * 0.9, math.sin(v)]) * 0.3 + (0, 0.02, 0.01), -np.array([math.sin(u) * math.cos(v), -math.cos(u) * math.cos(v) * 0.9, math.sin(v)])))
    crown = S.of(lambda x, t: (h(x, 0.05, 0.1) + np.array([0, -math.cos(t), math.sin(t)]) * 0.3, -np.array([0, -math.cos(t), math.sin(t)])))
    for i, (x0, t0, x1, t1, w) in enumerate(((0.13, 2.2, 0.1, 0.82, 0.085), (0.42, 2.1, 0.36, 0.98, 0.08))):
        b.add(f"crown{i}", cutout(crown, slash(x0, t0, x1, t1, w, 0.03), 0.004, 0.012, 0.16), STRIPE, "head", **st)
    side = S.of(lambda y, z: (h(0, y, z) + (0.5, -0.1, 0), unit(-1, 0.2, 0)))
    b.add("cheekmark", cutout(side, slash(-0.14, 0.3, -0.2, -0.08, 0.06, -0.22), 0.004, 0.012, 0.15), STRIPE, "head", **st)


# ---- the head ---------------------------------------------------------------------------------------------------------------------
def add_head(b):
    A = lambda n, s, c, **kw: b.add(n, hp(s), c, "head", **kw)
    A("skull", ell((0, 0, 0.03), (1.15, 0.98, 0.93)), GREY)
    A("cheek", ell((0.72, -0.1, -0.42), (0.63, 0.66, 0.6)), GREY, mirror=True)                 # the jowls: the widest of it
    A("bridge", tube([(0, -0.7, 0.32), (0, -0.88, 0.08), (0, -0.96, -0.08)], [0.36, 0.33, 0.29]), GREY)
    A("pad", ell((0.32, -0.8, -0.4), (0.46, 0.4, 0.31)), MUZZLE, mirror=True)
    A("chin", ell((0, -0.72, -0.8), (0.68, 0.46, 0.31)), MUZZLE)
    A("jaw", ell((0, -0.5, -0.84), (0.8, 0.56, 0.32)), MUZZLE)
    # a brow like a shelf, down to the nose
    A("brow", tube([(0.1, -0.95, 0.2), (0.46, -0.93, 0.41), (0.88, -0.62, 0.54)], [0.13, 0.165, 0.09]), GREY, mirror=True)
    b.paint(lambda P: 0.5 * inside(np.hypot((np.abs(P[:, 0]) / HS - 0.5) / 0.36, ((P[:, 2] - HC[2]) / HS - 0.02) / 0.3) - 1, 0.35) * (P[:, 1] < HC[1] - 0.05), "#6B6267", on=["skull", "cheek", "bridge"])
    A("nose", ell((0, -1.24, -0.1), (0.2, 0.12, 0.135), sub=3, deform=lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)), NOSE, fuse=False, surface="shell")
    # the ears: tall points, torn; the +X one has lost a great bite and has a hole in it
    for s in (1, -1):                                                         # small, wide at the root and set far apart
        big = [(-0.52, -0.1), (-0.48, 0.32), (-0.34, 0.8), (-0.1, 1.32), (0.04, 1.24), (0.12, 1.02), (0.0, 0.94), (0.16, 0.84), (0.12, 0.76), (-0.12, 0.46), (0.3, 0.6), (0.44, 0.66), (0.54, 0.3), (0.58, -0.1)]
        small = [(-0.5, -0.1), (-0.42, 0.34), (-0.24, 0.8), (-0.02, 1.24), (0.1, 1.05), (0.16, 0.86), (-0.02, 0.62), (0.3, 0.56), (0.46, 0.34), (0.56, -0.1)]
        O = [(u * 0.84, v * 0.6) for u, v in (big if s > 0 else small)]
        o, up, ex = np.array([0.74 * s, 0.04, 0.68]), unit(0.42 * s, 0.05, 1), unit(0.92 * s, 0.32, -0.36)
        A(f"ear{s}", slab([(u, v) for u, v in O], o, ex, up, 0.17), GREY, fuse=False)
        n = np.cross(ex, up); n = n if n[1] < 0 else -n
        c = np.array([0.0, 0.22])
        I = [tuple(c + (np.array(p) - c) * 0.72) for p in O]
        A(f"earback{s}", slab([tuple(c + (np.array(p) - c) * 0.8) for p in O], o - n * 0.09, ex, up, 0.1), GREY, fuse=False)
        A(f"earin{s}", slab(I, o + n * 0.055, ex, up, 0.1), EARIN, fuse=False)
        for i, (u, L) in enumerate(((-0.24, 0.34), (0.0, 0.22), (0.24, 0.24))):
            q = o + ex * u + n * 0.12
            A(f"earfur{i}{s}", lock(q, up + ex * u * 0.3, L, 0.24, 0.13, up=n, flick=0.1), RUFF2, fuse=False)
    A("earroot", ell((0.7, 0.06, 0.66), (0.42, 0.28, 0.27), rot=(0, 32, 0)), GREY, mirror=True)


def add_mouth(b, tree):
    S = Skin(tree)
    # the lips' line, laid on the muzzle: down at both corners over a jaw thrust out
    L = [(-0.62, -0.84), (-0.52, -0.69), (-0.3, -0.6), (0.0, -0.585), (0.3, -0.6), (0.52, -0.69), (0.62, -0.84)]
    P = np.array([S.cast(h(x * 1.25, -2.4, z), unit(-x * 0.32, 1, 0), 0.0015) for x, z in np.array(spline([(x, z, 0) for x, z in L], n=33))[:, :2]])
    for _ in range(3):                                                         # drawn over the crease between pad and chin, not down into it
        P[1:-1, 1] = np.minimum(P[1:-1, 1], (P[:-2, 1] + P[2:, 1]) / 2)
    P[:, 1] = [min(P[max(i - 3, 0):i + 4, 1]) for i in range(33)]
    P[1:-1, 1] = (P[:-2, 1] + P[1:-1, 1] + P[2:, 1]) / 3
    b.add("lips", outward(tube(P, np.interp(np.linspace(0, 1, 33), [0, 0.12, 0.88, 1], [0.003, 0.0076, 0.0076, 0.003]), seg=8, per=1)), INK, "head", fuse=False)
    P = np.array([S.cast(h(0, -2.4, z), (0, 1.0, 0), 0.001) for z in np.linspace(-0.24, -0.57, 9)])
    b.add("lipline", outward(tube(P, [0.0042] * 9, seg=8, per=1)), INK, "head", fuse=False)
    # the fangs stand up out of the lower jaw
    for i, (x, L, r) in enumerate(((0.44, 0.44, 0.13),)):
        p = (S.cast(h(x * 1.2, -2.4, -0.7), unit(-x * 0.3, 1, 0), 0.0) - HC) / HS + (0, 0.02, 0)
        b.add(f"fang{i}", hp(lick([p + (0, 0.16, -0.03), p + (0.01, -0.02, L * 0.25), p + (0.03, -0.09, L * 0.62), p + (0.04, -0.07, L)], [r, r, r * 0.7, 0.012], (0, 1, 0), 0.9)), FANG, "head", fuse=False, mirror=True, surface="shell")
    # the scar over the +X eye
    at = S.of(lambda u, v: (h(u + 0.12, -2.6, v), np.array([0, 1.0, 0])))
    b.add("scar", cutout(at, [(0.42, 0.72), (0.5, 0.74), (0.54, 0.5), (0.5, 0.36), (0.44, 0.52)], 0.004, 0.01, 0.12), SCAR, "head", fuse=False)
    b.add("scarlow", cutout(at, [(0.56, -0.12), (0.66, -0.1), (0.72, -0.34), (0.7, -0.46), (0.6, -0.3)], 0.004, 0.01, 0.12), SCAR, "head", fuse=False)


EYE = [(-1.0, -0.42), (-0.5, -0.02), (0.0, 0.3), (0.5, 0.56), (0.96, 0.74), (1.02, 0.2), (0.78, -0.42), (0.3, -0.78), (-0.3, -0.84), (-0.76, -0.7)]


def look(u, v):
    C = np.tile(srgb("#F1EAD2"), (len(u), 1))
    C[v > 0.12 + 0.46 * u] = srgb("#B9AE9A")
    C[np.hypot((u + 0.02) / 0.27, (v + 0.12) / 0.4) < 1] = srgb("#17130F")
    return C


def brutabby(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_arms(b)
    arms = b.skin(0.0092)
    keep, k.parts, k.paints = (k.parts, k.paints), [], []
    add_body(b); add_head(b)
    tree = b.skin(0.0092)
    add_stripes(b, tree, arms); add_mouth(b, tree); add_fur(b); add_tails(b)
    k.parts += keep[0]; k.paints += keep[1]
    build_worn(b, ("back", "thighstripe", "shinstripe"), voxel=0.0092, smooth=4, band=0.006, wband=0.04)
    E = []
    for s in (1, -1):
        n = unit(0.42 * s, -0.9, 0.06); p = h(0.5 * s, -0.92, 0.05)
        E.append((steady(k, p, n, reach=0.0025), n))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.033, 0.0235), EYE, look, "#7A7472", INK, rimwide=1.26, shut=1.12, line=0.17 if st == "Squeeze" else 0.24, cut=True, lift=0.0015 if st in ("Open", "Fierce") else 0.004))
    k.export(out)


if __name__ == "__main__":
    brutabby(*args())
