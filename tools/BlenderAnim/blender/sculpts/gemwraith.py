# Gemwraith (No. 2302 of our own, grown from Sableye) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gemwraith.py -- <the export's Gemwraith.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2302-Gemwraith.jpg): Sableye grown out of its imp's body into the
# ghoul it was digging toward: a hunched, long-armed thing of dark violet stone, its head thrust forward on a thick neck,
# a grin of broken rock, eyes still cut gems but red and blue in one, a stone of both colours as big as its fist in its
# breast, claws like splinters, and over its back and shoulders a whole hoard of crystals, blue and red, grown through.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, blade, hull, boxy, srgb, inside, smoothstep, unit, spline, polygon, eye_look, outward, sibling, args

gl, iw = sibling("glacirune"), sibling("ironwyrm")
Bird, Rocks, crystal = gl.Bird, iw.Rocks, iw.crystal
lick, cutout, line_on = sibling("kirinine").lick, sibling("totemsight").cutout, sibling("reefcrown").line_on

VIOLET, VIOLET_DARK, VIOLET_LIGHT, INK = "#483A66", "#2D2345", "#5F5082", "#140E22"
BLUE, RED = ("#2F8DE0", "#4FAEF4", "#8AD6FC", "#2272C4"), ("#D22D45", "#EA4C60", "#F8909C", "#AC1F38")
DIM_BLUE, DIM_RED = ("#3D4C80", "#5268A6", "#33396A"), ("#6E3050", "#8E3E5C", "#522848")
ROCK, TOOTH, MAW = ("#7E6E74", "#94858A", "#5F5259"), "#A8989A", "#1D1330"
GLOW_BLUE, GLOW_RED = (0.03, 0.27, 0.62), (0.62, 0.04, 0.09)
WHITE = "#F4F8FF"

H = np.array([0.0, -0.132, 0.408])                                                  # the skull's middle


def add_body(k):
    k.add("chest", ell((0, -0.022, 0.318), (0.083, 0.062, 0.064), rot=(18, 0, 0)), VIOLET, "body")
    k.add("hunch", ell((0, 0.022, 0.348), (0.092, 0.064, 0.062)), VIOLET, "body")
    k.add("pec", ell((0.036, -0.064, 0.33), (0.041, 0.029, 0.031)), VIOLET, "body", mirror=True)
    k.add("waist", tube([(0, -0.004, 0.27), (0, 0.004, 0.225), (0, 0.01, 0.19)], [0.057, 0.047, 0.053], seg=20), VIOLET, "body")
    k.add("hips", ell((0, 0.016, 0.182), (0.064, 0.052, 0.042)), VIOLET, "body")
    k.add("yoke", tube([(0.04, 0.0, 0.372), (0.078, -0.004, 0.36), (0.104, -0.008, 0.345)], [0.04, 0.038, 0.035]), VIOLET, "body", mirror=True)
    k.add("neck", tube([(0, -0.012, 0.362), (0, -0.06, 0.378), (0, -0.105, 0.395)], [0.053, 0.05, 0.05]), VIOLET, "head")
    # the legs: crouched, the knees out, a spur at each heel, broad gripping feet
    k.add("thigh", tube([(0.05, 0.008, 0.188), (0.086, -0.026, 0.166), (0.112, -0.054, 0.142)], [0.047, 0.0465, 0.034]), VIOLET, "leg{s}", mirror=True)
    k.add("shin", tube([(0.112, -0.05, 0.138), (0.114, -0.018, 0.094), (0.115, 0.004, 0.06), (0.118, -0.012, 0.026)], [0.032, 0.0275, 0.0235, 0.0225]), VIOLET, "leg{s}", mirror=True)
    k.add("foot", ell((0.121, -0.044, 0.0205), (0.031, 0.047, 0.018)), VIOLET, "leg{s}", mirror=True)
    for i, a in enumerate((-22, 6, 34)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); p = np.array([0.12, -0.052, 0.0185])
        k.add(f"toe{i}", tube([p, p + d * 0.028, p + d * 0.044], [0.0145, 0.0145, 0.0125]), VIOLET, "leg{s}", mirror=True)


def add_head(k):
    def goblin(V):
        V = V.copy(); low = np.clip(-V[:, 2], 0, 1)
        V[:, 0] *= 1 + 0.1 * low * (1 - low) * 4 * 0.5; V[:, 1] *= 1 - 0.1 * np.clip(V[:, 2], 0, 1)
        return V
    k.add("skull", ell(H, (0.072, 0.068, 0.064), deform=goblin), VIOLET, "head")
    k.add("jaw", ell(H + (0, -0.018, -0.04), (0.064, 0.058, 0.036)), VIOLET, "head")
    k.add("chin", ell(H + (0, -0.052, -0.05), (0.036, 0.026, 0.024)), VIOLET, "head")
    k.add("brow", tube([H + (0.064, -0.034, 0.03), H + (0.038, -0.058, 0.032), H + (0.012, -0.067, 0.017)], [0.0105, 0.0135, 0.0115]), VIOLET, "head", mirror=True)
    k.add("snub", tube([H + (0, -0.062, 0.012), H + (0, -0.075, -0.004)], [0.0105, 0.0125]), VIOLET, "head")
    k.paint(lambda P: 0.6 * inside(np.hypot((np.abs(P[:, 0]) - 0.034) / 0.031, (P[:, 2] - H[2] - 0.006) / 0.022) - 1, 0.3) * (P[:, 1] < -0.17), VIOLET_DARK, on=["skull", "brow", "snub"])
    # the ears: goblin's, broad at the root and drawn out to a point, hollow in front
    E = [H + (0.056, 0.02, 0.016), H + (0.092, 0.026, 0.032), H + (0.128, 0.034, 0.052), H + (0.158, 0.04, 0.078)]
    ax = unit(0.25, -0.95, -0.1)
    k.add("ear", outward(blade(E, [0.027, 0.0315, 0.0195, 0.002], ax, 0.42)), VIOLET, "ear{s}", fuse=False, mirror=True)
    k.add("earin", outward(blade([p + ax * 0.0085 + (0.004, 0, 0) for p in E[:3]] + [E[3] + np.array([-0.012, 0, -0.008])], [0.0165, 0.0205, 0.0115, 0.0015], ax, 0.36)), VIOLET_DARK, "ear{s}", fuse=False, mirror=True)


def paint(k):
    k.paint(lambda P: 0.5 * (1 - smoothstep(0.02, 0.17, P[:, 2])), VIOLET_DARK, on=["thigh", "shin", "foot", "toe"])
    k.paint(lambda P: 0.5 * smoothstep(0.43, 0.475, P[:, 2]), VIOLET_LIGHT, on=["skull"])
    k.paint(lambda P: 0.45 * smoothstep(0.36, 0.41, P[:, 2]) * (P[:, 1] > -0.05), VIOLET_LIGHT, on=["yoke", "hunch"])


HAND = np.array([0.182, -0.092, 0.128])


def claws(b, name, p, d, L, r, side, bone, tip, mirror=True, hook=0.3):
    """A claw like a splinter: dark at the root, its colour coming up toward the point."""
    p, d, s = np.array(p, float), unit(*d), unit(*side); n = np.cross(d, s)
    V, F = lick([p, p + d * L * 0.35 + n * L * 0.05, p + d * L * 0.7 + n * L * 0.02, p + d * L - n * L * hook * 0.4], [r * 0.9, r, r * 0.66, 0.001], s, 0.8)
    t = np.clip((V - p) @ d / L, 0, 1)[:, None]; k = smoothstep(0.3, 0.95, t)
    b.add(name, (V, F), None, bone, tint=srgb("#2A2140") * (1 - k) + srgb(tip) * k, fuse=False, mirror=mirror, surface="shell")


def add_arms(b, R):
    """The long arms, a mesh of their own: thin above, heavy below, hands that hang to the shins."""
    b.add("shoulder", ell((0.112, -0.008, 0.34), (0.036, 0.038, 0.038)), VIOLET, "arm{s}", mirror=True)
    b.add("upper", tube([(0.12, -0.006, 0.335), (0.146, 0.008, 0.29), (0.166, 0.004, 0.247)], [0.0315, 0.0275, 0.0265]), VIOLET, "arm{s}", mirror=True)
    b.add("fore", tube([(0.166, 0.004, 0.25), (0.176, -0.03, 0.205), (0.18, -0.066, 0.16), HAND], [0.027, 0.0345, 0.029, 0.0245]), VIOLET, "arm{s}", mirror=True)
    b.add("palm", ell(HAND + (0, -0.004, -0.004), (0.026, 0.032, 0.027)), VIOLET, "arm{s}", mirror=True)
    b.k.paint(lambda P: 0.55 * (1 - smoothstep(0.09, 0.2, P[:, 2])), VIOLET_DARK, on=["fore", "palm", "finger", "thumb"])
    for i, (x, y, dx, tip) in enumerate(((0.017, -0.028, 0.12, DIM_RED[1]), (0.02, -0.004, 0.2, DIM_BLUE[1]), (0.012, 0.018, 0.12, DIM_RED[1]))):
        o = HAND + (x, y, -0.012); P = [o, o + (0.011, -0.01, -0.024), o + (0.008, -0.014, -0.044)]
        b.add(f"finger{i}", tube(P, [0.0125, 0.013, 0.0108]), VIOLET, "arm{s}", mirror=True)
        claws(b, f"claw{i}", P[2] + (0, 0, 0.006), (-0.12, -0.12, -1), 0.062, 0.0125, (0, 1, 0), "arm{s}", tip)
    o = HAND + (-0.02, -0.02, -0.004); P = [o, o + (-0.014, -0.012, -0.018), o + (-0.013, -0.018, -0.034)]
    b.add("thumb", tube(P, [0.0125, 0.0125, 0.0105]), VIOLET, "arm{s}", mirror=True)
    claws(b, "thumbclaw", P[2] + (0, 0, 0.005), (0.2, -0.1, -1), 0.045, 0.0115, (0, 1, 0), "arm{s}", DIM_BLUE[1])
    # three splinters of dull crystal out of each forearm, and one on the back of the hand
    for i, (p, d, L, c) in enumerate((((0.195, -0.012, 0.215), (0.5, 0.25, 1), 0.1, DIM_RED), ((0.192, -0.042, 0.195), (0.75, -0.25, 0.9), 0.075, DIM_BLUE), ((0.186, 0.01, 0.19), (0.45, 0.9, 0.7), 0.07, DIM_BLUE), ((0.2, -0.072, 0.14), (1, -0.2, 0.55), 0.042, DIM_RED))):
        R(f"splinter{i}", crystal(p, d, L, L * 0.2, seed=60 + i), c, "arm{s}", merge=1, wild=0.05, mirror=True)


def add_hoard(R):
    """The crystals on the back and the shoulders: a fan of long ones out of the hump, shorter ones before it, a train of
    small ones down the spine. They hang on the body, so that raised arms leave them where they are."""
    n = 0
    def grow(p, d, L, w, hue):
        nonlocal n
        R(f"hoard{n}", crystal(p, d, L * 1.09, w * 1.13, seed=2302 + n), BLUE if hue else RED, "body", merge=1, wild=0.04, glow=GLOW_BLUE if hue else GLOW_RED); n += 1
    # angle from upright toward +X, how far it leans back, length, width, colour (1 blue)
    for a, back, L, w, hue in ((-14, 0.42, 0.215, 0.037, 1), (13, 0.55, 0.195, 0.031, 0), (34, 0.42, 0.2, 0.035, 1), (-38, 0.5, 0.18, 0.03, 0), (56, 0.5, 0.17, 0.029, 0), (-60, 0.55, 0.16, 0.027, 1), (78, 0.62, 0.14, 0.025, 1), (-82, 0.62, 0.135, 0.024, 0)):
        q = math.radians(a); p = np.array([0.062 * math.sin(q), 0.052, 0.352 + 0.034 * math.cos(q)])
        grow(p, (math.sin(q), back, math.cos(q)), L, w, hue)
    for a, back, L, w, hue in ((0, 0.12, 0.13, 0.025, 1), (24, 0.1, 0.125, 0.024, 0), (-26, 0.12, 0.13, 0.026, 0), (50, 0.05, 0.12, 0.024, 1), (-52, 0.08, 0.115, 0.024, 1)):
        q = math.radians(a); p = np.array([0.072 * math.sin(q), 0.018, 0.358 + 0.036 * math.cos(q)])
        grow(p, (math.sin(q), back, math.cos(q)), L, w, hue)
    for x, z, dx, dz, L, w, hue in ((0.022, 0.335, 0.35, 0.55, 0.11, 0.024, 0), (-0.026, 0.33, -0.3, 0.5, 0.115, 0.025, 1), (0.044, 0.3, 0.75, 0.15, 0.1, 0.021, 1), (-0.046, 0.298, -0.75, 0.15, 0.095, 0.021, 0), (0.004, 0.292, 0.1, 0.15, 0.085, 0.022, 0), (0.024, 0.262, 0.5, -0.2, 0.06, 0.0165, 1), (-0.02, 0.255, -0.45, -0.2, 0.06, 0.0165, 0), (0.002, 0.226, 0.05, -0.3, 0.042, 0.0135, 1)):
        grow((x, 0.052 - 0.25 * max(0.3 - z, 0), z), (dx, 1, dz), L, w, hue)
    # each shoulder's own cluster
    for s in (1, -1):
        for j, (p, d, L, w, hue) in enumerate((((0.1, 0.004, 0.368), (0.35, 0.1, 1), 0.098, 0.0215, 1), ((0.118, -0.018, 0.362), (0.7, -0.35, 0.9), 0.068, 0.0165, 0), ((0.12, 0.016, 0.355), (1, 0.35, 0.7), 0.078, 0.0175, 0), ((0.09, -0.026, 0.37), (0.15, -0.5, 1), 0.056, 0.0145, 1))):
            grow(np.array(p) * (s, 1, 1), np.array(d) * (s, 1, 1), L, w, hue if s > 0 else 1 - hue if j > 1 else hue)


def add_spikes(b, R):
    # spurs of its own dark stone on the thighs and the heels, and the feet's crystal nails
    for i, (p, d, L) in enumerate((((0.09, 0.016, 0.195), (0.8, 0.35, 0.8), 0.05), ((0.112, -0.012, 0.176), (1, 0.15, 0.6), 0.045), ((0.115, 0.018, 0.066), (0.2, 1, 0.45), 0.048))):
        R(f"spur{i}", crystal(p, d, L, 0.0145, seed=80 + i), (VIOLET, VIOLET_LIGHT, VIOLET_DARK), "leg{s}", merge=1, wild=0.05, mirror=True)
    for i, a in enumerate((-22, 6, 34)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); p = np.array([0.12, -0.052, 0.0185]) + d * 0.044
        claws(b, f"nail{i}", p + (0, 0, 0.002), d - (0, 0, 0.28), 0.036, 0.0118, (d[1], -d[0], 0), "leg{s}", (RED[0], BLUE[0], BLUE[1])[i])
    # the crown: two broken stumps of rock and grit between them, a chip of each colour, a stud in each ear
    for i, (p, d, L, w) in enumerate((((0.036, 0.004, 0.048), (0.42, 0.1, 1), 0.066, 0.017), ((0.05, -0.012, 0.038), (0.85, -0.1, 0.8), 0.04, 0.0125), ((0.022, -0.016, 0.056), (0.1, -0.35, 1), 0.03, 0.0115))):
        for s in (1, -1):
            R(f"rock{i}{s}", crystal(H + np.array(p) * (s, 1, 1), np.array(d) * (s, 1, 1), L * (1 if s > 0 else 0.88), w, seed=90 + 2 * i + (s > 0)), ROCK, "head", merge=1, wild=0.1)
    for i, (p, d, c, g) in enumerate((((0.044, -0.03, 0.044), (0.5, -0.6, 1), BLUE, GLOW_BLUE), ((-0.044, -0.03, 0.044), (-0.5, -0.6, 1), RED, GLOW_RED))):
        R(f"chip{i}", crystal(H + p, d, 0.026, 0.0095, seed=100 + i), c, "head", merge=1, wild=0.04, glow=g)
    for s, c, g in ((1, RED, GLOW_RED), (-1, BLUE, GLOW_BLUE)):
        R(f"stud{s}", crystal(H + np.array((0.108 * s, 0.018, 0.016)), (0.3 * s, -0.5, -1), 0.026, 0.0095, seed=110 + s), c, "earR" if s > 0 else "earL", merge=1, wild=0.04, glow=g)


def cut_gem(c, n, up, O, h, table=0.56, sink=0.01):
    """A cut stone of any convex outline O (u, v places), standing h out of the surface at c."""
    n = unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); c = np.array(c, float)
    M = np.mean(O, axis=0); P = []
    for u, v in O:
        e = x * u + y * v; m = x * M[0] + y * M[1]
        P += [c - n * sink + e * 0.92, c + n * h * 0.35 + e, c + n * h + m + (e - m) * table]
    return hull(P, merge=1)


def add_heart(b, tree):
    """The stone in its breast: red below and to one side, blue above, in a setting of dark rock."""
    q = tree.ray_cast(Vector((0.006, -0.3, 0.3)), Vector((0, 1, 0))); p = np.array(q[0]); n = unit(0.12, -1, 0.05); up = unit(0.32, 0, 1)
    O = np.array([(0, 0.05), (0.031, 0.027), (0.031, -0.025), (0, -0.05), (-0.031, -0.027), (-0.031, 0.025)])
    b.add("setting", cut_gem(p, n, up, O * 1.22, 0.007, table=0.9, sink=0.02), VIOLET_DARK, "body", fuse=False, surface="shell")
    V, F = cut_gem(p, n, up, O, 0.026, sink=0.004); C = np.zeros((len(V), 3)); d = unit(0.72, 0, 0.69)
    t = lambda q: (q - p) @ d / 0.04
    for f in F:
        m = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); m /= np.linalg.norm(m); lit = 0.82 + 0.32 * max(m @ unit(0.2, -0.6, 0.75), 0)
        for i in f:
            k = smoothstep(-0.3, 0.3, t(V[i])); C[i] = np.clip((srgb(RED[1]) * (1 - k) + srgb(BLUE[1]) * k) * lit, 0, 1)
    b.add("heart", (V, F), None, "body", tint=C, fuse=False, glow=(0.45, 0.12, 0.5), surface="shell")


def wrap(tree, lift0=0.0):
    """The face as a place to draw on: u round it from straight ahead, in radians, z up it, in the model's measure."""
    def at(u, z, lift=0.0):
        u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); lift = np.broadcast_to(np.asarray(lift, float), u.shape); out_ = np.zeros(u.shape + (3,))
        for i in np.ndindex(u.shape):
            d = np.array([math.sin(u[i]), -math.cos(u[i]), 0.0]); o = np.array([0, H[1] - 0.012, z[i]])
            h = tree.ray_cast(Vector(o + d * 0.2), Vector(-d))[0]
            out_[i] = (np.array(h) if h is not None else o) + d * (lift[i] + lift0)
        return out_
    return at


def add_grin(b, tree):
    at = wrap(tree); z0 = H[2] - 0.037
    top = lambda u: z0 + 0.008 + 0.0075 * u * u
    low = lambda u: z0 - 0.0155 + 0.0195 * abs(u) ** 1.7
    U = np.linspace(-1.12, 1.12, 21)
    b.add("maw", cutout(at, [(u, top(u)) for u in U] + [(1.2, top(1.2) + 0.003)] + [(u, low(u)) for u in U[::-1]] + [(-1.2, top(1.2) + 0.003)], 0.0015, sunk=0.006, fine=0.11), MAW, "head", fuse=False)
    # the teeth: a few blunt splinters of rock, those above between those below
    for i, u in enumerate((-0.8, -0.4, 0.0, 0.4, 0.8)):
        w = 0.135; t = top(u) + 0.0035
        b.add(f"fang{i}", cutout(at, [(u - w, t), (u + w, t), (u + w * 0.62, t - 0.0125), (u + 0.02, t - 0.017), (u - w * 0.6, t - 0.0115)], 0.0058, sunk=0.009, fine=0.11), (TOOTH, "#968689")[i % 2], "head", fuse=False, surface="shell")
    for i, u in enumerate((-0.6, -0.2, 0.2, 0.6)):
        w = 0.125; t = low(u) - 0.0045
        b.add(f"tusk{i}", cutout(at, [(u - w, t), (u + w, t), (u + w * 0.6, t + 0.0125), (u - 0.02, t + 0.0165), (u - w * 0.62, t + 0.0115)], 0.0046, sunk=0.009, fine=0.11), ("#968689", TOOTH)[i % 2], "head", fuse=False, surface="shell")


def gemwraith(src, out):
    k = Kit(src, coat="skin")
    b, R = Bird(k), Rocks(k)
    add_body(k)
    add_head(k)
    paint(k)
    tree = b.skin(0.0052, 3)
    for i, (P, h, m) in enumerate((([(0.004, -0.3, 0.302), (0.03, -0.3, 0.298), (0.058, -0.3, 0.31)], 0.0028, True), ([(0.03, -0.3, 0.272), (0.05, -0.3, 0.28), (0.066, -0.3, 0.296)], 0.0024, True), ([(0.026, -0.3, 0.252), (0.042, -0.3, 0.258), (0.056, -0.3, 0.272)], 0.0024, True))):
        line_on(k, tree, f"crease{i}", P, (0, 1, 0), h, VIOLET_DARK, "body", mirror=m)
    add_grin(b, tree)
    add_heart(b, tree)
    add_hoard(R)
    add_spikes(b, R)
    for s in (1, -1):
        k.decal(H + (0.0065 * s, -0.09, -0.006), unit(0.4 * s, -1, -0.1), (0.0032, 0.0046), INK, eps=0.0025, rings=4, segs=16)
    b.build(voxel=0.0052, smooth=3, band=0.006, wband=0.028)
    add_arms(b, R)
    b.build(voxel=0.0052, smooth=3, band=0.006, wband=0.028, name="arms")

    # the eyes: a cut stone each, blue above and red below round a clear table, sunk in a dark socket under the brow
    P, F, _ = k.surfaces[k.name]; body = BVHTree.FromPolygons(P.tolist(), F); E = {}
    for s in (1, -1):
        n = unit(0.46 * s, -1, 0.04); o = H + np.array([0.0335 * s, -0.06, 0.003])
        E[s] = (np.array(body.ray_cast(Vector(o + n * 0.3), Vector(-n))[0]), n)
    RX, RY = 0.0225, 0.0195
    HEX = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * math.pi, 9)[:-1] + math.pi / 8]
    CL, CI = srgb("#3E3259"), srgb("#B9A8DC")
    def clip(O, a, b_, c):
        """An outline cut by the line a u + b v = c, the side below it kept."""
        Q = []
        for (u, v), (x, y) in zip(O, O[1:] + O[:1]):
            p, q = a * u + b_ * v - c, a * x + b_ * y - c
            if p <= 0:
                Q.append((u, v))
            if (p < 0) != (q < 0):
                t = p / (p - q); Q.append((u + (x - u) * t, v + (y - v) * t))
        return Q
    def eyes(state):
        for s in (1, -1):
            p, n = E[s]; tag = "R" if s > 0 else "L"
            if state in ("Open", "Fierce"):
                O = clip(HEX, -0.42 * s, 1, 0.52) if state == "Open" else clip(HEX, -0.62 * s, 1, 0.2)
                k.decal(p, n, (RX * 1.28, RY * 1.3), INK, eps=0.003, outline=polygon(O), rings=8, segs=72)
                hi, lo = clip(O, 0.25 * s, -1, 0.04), clip(O, -0.25 * s, 1, -0.04)
                sc = lambda Q, g=1.0: np.array([(u * RX * g, v * RY * g) for u, v in Q])
                k.add(f"gemhi{tag}", cut_gem(p, n, (0, 0, 1.0), sc(hi), 0.0105, table=0.7, sink=0.006), BLUE[2], "head", fuse=False, glow=GLOW_BLUE, surface="shell")
                k.add(f"gemlo{tag}", cut_gem(p, n, (0, 0, 1.0), sc(lo), 0.0105, table=0.7, sink=0.006), RED[1], "head", fuse=False, glow=GLOW_RED, surface="shell")
                k.add(f"gemtable{tag}", cut_gem(p + n * 0.007, n, (0, 0, 1.0), sc([(0.42 * math.cos(q) - 0.06 * s, 0.4 * math.sin(q) - 0.02) for q in np.linspace(0, 2 * math.pi, 7)[:-1]]), 0.006, table=0.75, sink=0.004), WHITE, "head", fuse=False, glow=(0.6, 0.6, 0.7), surface="shell")
            else:
                f = eye_look(state, None, CL, CI, line=0.17)
                k.decal(p, n, (RX * 1.16, RY * 1.16), f if s > 0 else (lambda u, v, f=f: f(-u, v)), eps=0.0032, outline=polygon(HEX), rings=28, segs=96)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    gemwraith(*args())
