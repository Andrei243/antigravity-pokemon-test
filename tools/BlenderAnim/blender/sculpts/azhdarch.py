# Azhdarch (No. 2142 of our own, grown from Aerodactyl) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/azhdarch.py -- <the export's Azhdarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2142-Azhdarch.jpg): Aerodactyl grown into the giant of its kind, that
# walks on its folded wings: a long stiff neck plated down its throat, a skull drawn out into a deep cleaver of a beak
# and, standing over it, a great crest of rock with amber burning in it; a lean taupe body scabbed with grey scales, a
# ridge of amber stones from its shoulders to its tail and a tuft of them at the tail's end; its arms planted wide on
# clawed hands, and from each hand the long wing finger thrown up behind, with purple skin hung from it to the flank.
# It stands at the export's own lowest point (0.115), where the game hovers it; the arms, the fingers and the skin are on
# the wings' bones, the whole neck on the head's, the lower beak on the jaw's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, srgb, inside, smoothstep, unit, polygon, on_ell, spline, outward, sibling, args

g = sibling("glacirune")
ramp, vane = g.ramp, g.vane
rock = sibling("eurypterox").rock

HIDE, HIDE2, SHADE, LIT = "#6B5F55", "#5A5049", "#463E3A", "#8A7A66"
BEAK, BEAK2, SCALE, SCALE2, SCALE3 = "#8F8677", "#7A7164", "#6C6F68", "#5B5E59", "#7F8279"
CREST, CREST2, CREST3 = "#75654F", "#8E7049", "#A67C48"
AMBER, AMBER2, AMBER3, BURN = "#E08A24", "#F3A83C", "#B4651B", "#FFB238"
SKIN, SKIN2, SKIN3, CLAW, INK = "#584578", "#3F2E55", "#695589", "#BDB29A", "#1B1512"
FLOOR = 0.115

H, HR = np.array([0, -0.205, 0.852]), np.array([0.064, 0.08, 0.058])
NAPE, BIG = np.array([0, -0.195, 0.81]), 1.14
NECK = [(0, -0.085, 0.475), (0, -0.165, 0.545), (0, -0.215, 0.64), (0, -0.21, 0.735), (0, -0.19, 0.82)]
NRAD = [0.088, 0.066, 0.054, 0.05, 0.05]


def shard(k, name, b, d, L, w, t, face, colour, bone, seed=0, mirror=False, glow=None, blunt=0.0):
    """A splinter of rock or amber: from b along d, five-sided, broken to a point (or to a small edge: blunt)."""
    rs = np.random.RandomState(seed)
    b, d = np.array(b, float), unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n)
    j = lambda q: 1 + rs.uniform(-q, q)
    at = lambda f, u, v: b + d * L * f + x * w * u + n * t * v
    P = [at(-0.16, 0.7, 0), at(-0.16, -0.7, 0), at(-0.16, 0, 0.8), at(-0.16, 0, -0.8), at(0.36 * j(0.2), 1 * j(0.1), 0.1), at(0.32 * j(0.2), -1 * j(0.1), 0.1), at(0.42 * j(0.15), 0.3, 1), at(0.36, -0.42, 0.8), at(0.36, 0, -0.9), at(1, 0.05 + blunt, 0.0)]
    if blunt:
        P += [at(0.93, -blunt, 0.12), at(0.95, 0.2, -0.2)]
    k.add(name, hull(P, merge=2), colour, bone, fuse=False, mirror=mirror, surface="shell", **({"glow": glow} if glow else {}))


def scab(k, name, p, n, up, w, h, t, colour, bone, seed, mirror=True):
    """A flat angular scale lying on the hide."""
    rs = np.random.RandomState(seed)
    n = unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n))); x = np.cross(u, n); P = []
    for i in range(6):
        a = 2 * math.pi * (i + rs.uniform(-0.2, 0.2)) / 6
        o = x * math.cos(a) * w + u * math.sin(a) * h
        P += [np.array(p) + o - n * t, np.array(p) + o * 1.0 + n * t * 0.25, np.array(p) + o * 0.62 + n * t]
    rock(k, name, P, colour, bone, mirror=mirror)


# ---- the body -------------------------------------------------------------------------------------------------------------
def add_body(k):
    k.add("chest", ell((0, -0.07, 0.45), (0.105, 0.105, 0.1), rot=(-28, 0, 0)), HIDE, "body", surface="scales")
    k.add("trunk", ell((0, 0.02, 0.4), (0.088, 0.13, 0.083), rot=(-32, 0, 0)), HIDE, "body", surface="scales")
    k.add("hip", ell((0, 0.105, 0.345), (0.08, 0.085, 0.072)), HIDE, "body", surface="scales")
    k.add("keel", ell((0.034, -0.115, 0.415), (0.052, 0.05, 0.062)), HIDE, "body", mirror=True, surface="scales")
    k.add("neck", tube(NECK, NRAD, seg=20, per=8), HIDE, "head", surface="scales")
    k.add("tail", tube([(0, 0.13, 0.33), (0.02, 0.21, 0.292), (0.055, 0.28, 0.283), (0.1, 0.34, 0.315), (0.128, 0.372, 0.365)], [0.066, 0.043, 0.033, 0.026, 0.018]), HIDE, "tail", surface="scales")
    k.paint(lambda P: 0.75 * inside(P[:, 2] - 0.37 + 0.35 * (P[:, 1] - 0.0), 0.03), SHADE, on=["chest", "trunk", "hip", "tail", "keel"])
    k.paint(lambda P: 0.6 * smoothstep(0.5, 0.56, P[:, 2] + 0.55 * P[:, 1]) * (P[:, 1] > -0.1), LIT, on=["chest", "trunk"])
    # the ribs of the breast, and folds down each side of the neck
    for z in (0.44, 0.405, 0.372):
        k.paint(lambda P, z=z: inside(np.abs(P[:, 2] - z - 0.35 * np.abs(P[:, 0])) - 0.0035, 0.004) * (P[:, 1] < -0.05) * (np.abs(P[:, 0]) > 0.006), SHADE, on=["chest", "trunk", "keel"])
    L = spline(NECK, n=61); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    R = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 5), NRAD)
    F = np.cross(T, (1.0, 0, 0)); F *= np.sign(-F[:, 1:2])                                   # the throat's side
    X = np.array([1.0, 0, 0])
    for i, j in enumerate((55, 50, 44, 38, 32, 26, 20, 14, 8)):                               # plates down it, each over the next
        c, f, t, r = L[j], F[j], T[j], R[j]; h = 0.05 if i < 6 else 0.056
        p = lambda a, z, lift: c + t * z + (X * math.sin(math.radians(a)) + f * math.cos(math.radians(a))) * r * lift
        P = [p(a, h * 0.5, l) for a in (-64, -30, 30, 64) for l in (0.8, 1.03)] + [p(a, -h * 0.35, l) for a in (-70, 70) for l in (0.85, 1.1)] + [p(a, -h * 0.72, 1.18) for a in (-34, 34)] + [p(0, -h * 1.02, 1.2), p(0, -h * 0.4, 0.9), p(0, -h * 0.2, 1.22)]
        rock(k, f"throat{i}", P, (SCALE, SCALE2, SCALE3)[i % 3] if i % 2 else SCALE, "head")
    for i, j in enumerate((58, 53, 48, 43, 38, 33, 28, 23, 18, 13, 8)):                      # and scales standing along its nape
        for s in (1, -1):
            o = unit(*(-F[j] + X * 0.55 * s)); b = L[j] + o * R[j] * 0.82
            shard(k, f"nape{i}{s}", b, o * 0.75 - T[j] * 0.9, 0.06 if i > 3 else 0.055, 0.021, 0.013, o, (SCALE2, SCALE)[(i + (s > 0)) % 2], "head", seed=i)


def add_ridge(k):
    """Amber along the spine: great stones at the shoulders, less and less to the tail, a tuft at its end."""
    S = spline([(0, -0.045, 0.545), (0, 0.02, 0.5), (0, 0.09, 0.432), (0.0, 0.155, 0.372), (0.02, 0.21, 0.335)], n=41)
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    C = (AMBER, AMBER2, AMBER3)
    for i, (j, x, L, w, lean) in enumerate(((1, 0.0, 0.075, 0.022, 0.1), (5, 0.018, 0.1, 0.027, 0.2), (6, -0.022, 0.085, 0.024, -0.3), (10, -0.004, 0.142, 0.035, 0.05), (12, 0.036, 0.085, 0.025, 0.5), (13, -0.038, 0.075, 0.023, -0.5), (15, 0.008, 0.112, 0.03, 0.1), (18, 0.03, 0.07, 0.022, 0.5), (19, -0.028, 0.07, 0.021, -0.45),
                                            (20, 0.0, 0.085, 0.024, 0.0), (23, 0.022, 0.055, 0.018, 0.4), (24, -0.02, 0.055, 0.018, -0.4), (26, 0.002, 0.07, 0.021, 0.1), (29, 0.016, 0.048, 0.016, 0.35), (30, -0.016, 0.045, 0.016, -0.35), (32, 0.0, 0.056, 0.018, 0.0), (35, 0.01, 0.042, 0.015, 0.2), (38, 0.0, 0.046, 0.015, 0.0))):
        up = unit(*np.cross(np.cross(T[j], (0, 0, 1.0)), T[j]))
        d = unit(*(up + np.array([lean, 0, 0]) + T[j] * 0.38))
        shard(k, f"stone{i}", S[j] + (x, 0, -0.012 - 0.35 * abs(x)), d, L + 0.012, w, w * 0.8, (0.5, -0.85, 0.2), C[(i * 2) % 3], "body" if j < 34 else "tail", seed=20 + i, blunt=0.12)
    e, t = np.array([0.126, 0.37, 0.36]), unit(0.35, 0.42, 0.85)
    for i, (d, L, w) in enumerate(((t, 0.105, 0.023), (t + np.array([0.55, -0.1, 0]), 0.085, 0.019), (t + np.array([-0.7, -0.1, -0.1]), 0.075, 0.018), (t + np.array([0.1, 0.8, -0.3]), 0.07, 0.018), (t + np.array([0.3, -0.9, -0.3]), 0.06, 0.016))):
        shard(k, f"tuft{i}", e, d, L, w, w * 0.8, (0.5, -0.85, 0.2), C[i % 2], "tail", seed=60 + i)
    Z = spline([(0.02, 0.21, 0.292), (0.055, 0.28, 0.283), (0.1, 0.34, 0.315)], n=9)
    for i, (j, o) in enumerate(((0, (0.4, -0.5, 0.9)), (2, (0.3, -0.2, 1)), (4, (0.8, -0.6, 0.4)), (6, (0.2, -0.2, 1)), (3, (-0.5, 0.4, 0.8)), (7, (0.8, -0.6, 0.5)))):
        o = unit(*o); k.add(f"bead{i}", outward(ell(Z[j] + o * 0.032, (0.011, 0.011, 0.009), sub=2)), C[i % 2], "tail", fuse=False, surface="shell")


# ---- the head -------------------------------------------------------------------------------------------------------------
JAW = np.array([0, -0.225, 0.795])
TIP = np.array([0, -0.482, 0.664])


def add_head(k):
    k.add("skull", ell(H, HR), LIT, "head", surface="scales")
    up = tube([(0, -0.235, 0.848), (0, -0.31, 0.808), (0, -0.39, 0.754), TIP + (0, 0.012, 0.024)], [0.056, 0.048, 0.0385, 0.0265], seg=16, per=6)
    k.add("beak", (up[0] * (0.82, 1, 1), up[1]), BEAK, "head", surface="shell")
    k.add("brow", tube([(0.034, -0.27, 0.868), (0.055, -0.235, 0.892), (0.062, -0.185, 0.9)], [0.015, 0.02, 0.016]), LIT, "head", mirror=True, surface="scales")
    lo = tube([JAW + (0, 0.012, -0.004), JAW + (0, -0.065, -0.046), JAW + (0, -0.15, -0.092), TIP + (0, 0.022, -0.012)], [0.044, 0.039, 0.0305, 0.0165], seg=16, per=6)
    k.add("jaw", (lo[0] * (0.86, 1, 1), lo[1]), BEAK2, "jaw", surface="shell")
    k.add("gular", ell((0, -0.2, 0.775), (0.044, 0.05, 0.05)), HIDE, "head", surface="scales")
    along = lambda P: (P[:, 1] + 0.235) * -1                                               # the pale horn of the beak darkens to its end
    shrunk = lambda P: NAPE + (P - NAPE) / BIG
    k.paint(lambda P: 0.55 * smoothstep(0.02, 0.12, along(shrunk(P))), BEAK, on=["skull", "brow"])
    k.paint(lambda P: 0.5 * smoothstep(0.16, 0.25, along(shrunk(P))), "#6B655C", on=["beak", "jaw"])
    # the line of the mouth, and the hollow in the side of the beak
    line = lambda y: np.interp(-y, [0.2, 0.225, 0.3, 0.39, 0.475], [0.806, 0.803, 0.763, 0.71, 0.668])
    tree = k.skin(0.0066)
    for s in (1, -1):
        L = [tree.ray_cast(Vector((0.3 * s, y, float(line(y)))), Vector((-s, 0, 0)))[0] for y in np.linspace(-0.215, -0.445, 12)]
        k.add(f"lips{s}", tube([np.array(p) for p in L if p is not None], [0.0016] + [0.0042] * (sum(p is not None for p in L) - 1), seg=6, per=2), "#332B27", "head", fuse=False)
    # the beak ends in a cleaver: flat-faced horn over its point, above and below
    for nm, bone, c, P in (("cleaver", "head", BEAK, ((0.026, -0.4, 0.776), (0.0, -0.405, 0.795), (0.0345, -0.395, 0.728), (0.02, -0.455, 0.74), (0.0, -0.455, 0.752), (0.022, -0.465, 0.69), (0.007, -0.502, 0.69), (0.004, -0.508, 0.662), (0.016, -0.47, 0.674))),
                           ("anvil", "jaw", BEAK2, ((0.03, -0.38, 0.712), (0.024, -0.375, 0.676), (0.0, -0.37, 0.662), (0.018, -0.462, 0.672), (0.012, -0.455, 0.645), (0.003, -0.492, 0.655), (0.0, -0.44, 0.634)))):
        rock(k, nm, [(x * s, y, z) for x, y, z in P for s in (1, -1)], c, bone)
    k.decal((0.04, -0.302, 0.813), unit(0.93, -0.3, 0.2), (0.045, 0.0185), "#4F463E", up=unit(0, 0.42, 1), eps=0.0035, outline=polygon([(-1, -0.55), (-0.3, 0.75), (0.7, 0.95), (1, 0.2), (0.6, -0.8), (-0.5, -1)]), rings=8, segs=48, mirror=True, mirror_outline=True)
    # little horns over the snout and the eye
    for i, (b, d, L, w) in enumerate((((0.02, -0.282, 0.868), (0.2, 0.3, 1), 0.045, 0.014), ((0.046, -0.232, 0.9), (0.35, 0.25, 1), 0.07, 0.018), ((0.064, -0.175, 0.872), (0.9, 0.6, 0.45), 0.055, 0.017))):
        shard(k, f"hornlet{i}", b, d, L, w, w * 0.8, (0.6, -0.8, 0), (LIT, CREST, LIT)[i], "head", seed=80 + i, mirror=True)


def gem(k, name, p, n, up, L, w, bone="head", mirror=False):
    """A window of amber set in rock: a long six-sided stone that gives its own light."""
    p, n = np.array(p, float), unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n))); x = np.cross(u, n)
    O = [(-0.3, -1), (0.35, -0.95), (1, -0.3), (0.9, 0.35), (0.25, 1), (-0.5, 0.8), (-1, 0.05)]
    k.add(name, hull([p + x * a * w + u * b * L - n * 0.012 for a, b in O] + [p + x * a * w * 0.72 + u * b * L * 0.76 + n * 0.0095 for a, b in O], merge=2), BURN, bone, fuse=False, mirror=mirror, glow=BURN, surface="shell")


def add_crest(k):
    """The great crest: broken spires of rock crowded over the skull, as deep as they are wide, amber in them."""
    F = (0.5, -0.85, 0.1)
    c = np.array([0, -0.185, 0.875])
    for i, (b, d, L, w, t, col, m) in enumerate((((0, 0.0, 0.0), (0.02, 0.46, 1), 0.205, 0.064, 0.055, CREST2, False), ((0.036, 0.005, -0.005), (0.26, 0.42, 1), 0.165, 0.042, 0.044, CREST3, True), ((0, 0.05, -0.01), (0.0, 0.8, 1), 0.175, 0.056, 0.05, CREST, False),
                                                 ((0.05, 0.03, -0.015), (0.55, 0.75, 0.8), 0.145, 0.037, 0.034, CREST, True), ((0.018, -0.045, 0.0), (0.12, 0.2, 1), 0.105, 0.027, 0.025, CREST, True), ((0.058, 0.035, -0.045), (0.68, 1, 0.38), 0.148, 0.034, 0.03, CREST3, True),
                                                 ((0.05, 0.04, -0.075), (0.55, 1, 0.1), 0.125, 0.032, 0.028, CREST2, True), ((0.04, 0.03, -0.105), (0.5, 1, -0.2), 0.085, 0.025, 0.022, CREST, True), ((0, 0.075, -0.05), (0, 1, 0.35), 0.115, 0.05, 0.04, CREST, False))):
        shard(k, f"spire{i}", c + np.array(b), d, L, w, t, F, col, "head", seed=100 + i, mirror=m, blunt=0.16 if i < 4 else 0.08)
    gem(k, "amberA", (0.032, -0.2, 0.98), (0.62, -0.85, 0.2), (0.1, 0.42, 1), 0.046, 0.022, mirror=True)
    gem(k, "amberB", (0.084, -0.15, 0.955), (0.85, -0.62, 0.05), (0.35, 0.5, 1), 0.036, 0.018, mirror=True)
    gem(k, "amberC", (0.103, -0.116, 0.862), (0.72, -0.62, 0.55), (0.6, 0.95, 0.35), 0.032, 0.013, mirror=True)
    gem(k, "amberD", (0.0, -0.062, 0.985), (0.1, 1, -0.25), (0, 0.5, 1), 0.036, 0.02)
    for i, (y, z, r, x) in enumerate(((-0.17, 0.812, 0.0125, 0.052), (-0.192, 0.787, 0.0105, 0.049), (-0.16, 0.778, 0.009, 0.046), (-0.215, 0.807, 0.0075, 0.049), (-0.2, 0.764, 0.007, 0.043))):
        k.add(f"drop{i}", outward(ell((x, y, z), (r, r * 1.3, r), sub=2)), (AMBER2, AMBER)[i % 2], "head", fuse=False, mirror=True, surface="shell")


# ---- the wings, folded and walked on ----------------------------------------------------------------------------------------
SHOULDER, ELBOW, WRIST = np.array([0.098, -0.075, 0.48]), np.array([0.198, -0.055, 0.375]), np.array([0.262, -0.205, 0.165])
FINGER = [(0.268, -0.185, 0.142), (0.315, -0.06, 0.235), (0.365, 0.055, 0.36), (0.405, 0.15, 0.51), (0.418, 0.198, 0.7)]          # the wing's long finger, thrown up behind


def hand(k, tag, c, bone, spreadx, size=1.0):
    """A clawed foot or hand set flat: four toes, each a claw."""
    c = np.array(c, float)
    k.add(tag, ell(c + (0, 0, 0.004), (0.034 * size, 0.04 * size, 0.02 * size)), HIDE2, bone, mirror=True, surface="scales")
    for i, a in enumerate(spreadx):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        P = [c + d * 0.02 * size, c + d * 0.052 * size + (0, 0, 0.008), c + d * 0.076 * size - (0, 0, 0.003)]
        k.add(f"{tag}toe{i}", tube(P, [0.0175 * size, 0.0155 * size, 0.0125 * size]), HIDE2, bone, mirror=True, surface="scales")
        k.add(f"{tag}claw{i}", outward(tube([P[2] - d * 0.004, P[2] + d * 0.02 * size + (0, 0, 0.003), np.array([*(P[2] + d * 0.044 * size)[:2], FLOOR + 0.002])], [0.0125 * size, 0.0105 * size, 0.002], seg=8, per=3)), CLAW, bone, fuse=False, mirror=True, surface="shell")


def blotch(p, q):
    """Where the dark cloud lies in the skin: 0 to 1."""
    f = np.sin(9.5 * p + 2.4 * np.sin(5.2 * q + 0.7)) + np.sin(12.0 * q - 3.1 * np.sin(4.4 * p + 1.9)) * 0.8
    return smoothstep(0.25, 0.6, f)


def skin(k, name, at, nu, nv, thick=0.011, pat=(1.0, 1.0, 0.0)):
    V, F = sheet(at, nu, nv, thick)
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    m = blotch(u * pat[0] + pat[2], v * pat[1])[..., None]
    fold = (0.5 + 0.5 * np.cos(2 * np.pi * v * 3))[..., None]
    C = (srgb(SKIN) * (1 - m) + srgb(SKIN2) * m) * (1 - 0.25 * fold) + srgb(SKIN3) * 0.25 * fold * (1 - m) + srgb(SKIN2) * 0.25 * fold * m
    C = C.reshape(-1, 3)
    k.add(name, outward((V, F)), None, "wing{s}", tint=np.vstack([C, C]), fuse=False, mirror=True, surface="skin")


def add_wings(k):
    bone = "wing{s}"
    k.add("shoulder", ell(SHOULDER, (0.058, 0.062, 0.062)), HIDE, bone, mirror=True, surface="scales")
    k.add("humerus", tube([SHOULDER, (SHOULDER + ELBOW) / 2 + (0.01, 0, 0.012), ELBOW], [0.055, 0.044, 0.036]), HIDE, bone, mirror=True, surface="scales")
    k.add("forearm", tube([ELBOW, ELBOW * 0.6 + WRIST * 0.4 + (0.012, 0.004, 0), WRIST], [0.038, 0.034, 0.029]), HIDE, bone, mirror=True, surface="scales")
    hand(k, "hand", (0.266, -0.232, FLOOR + 0.03), bone, (-48, -14, 18, 52), 1.12)
    # the finger, a spar from the wrist to its point
    S = spline(FINGER, n=41)
    k.add("finger", outward(tube(S[::4], np.interp(np.linspace(0, 1, 11), [0, 0.3, 0.7, 1], [0.024, 0.019, 0.014, 0.003]), seg=10, per=3)), HIDE, bone, fuse=False, mirror=True, surface="scales")
    # the skin behind it: from the finger forward and in to the arm and the flank, bitten back in one deep scallop above
    A = spline([WRIST + (0.004, 0.012, 0), (WRIST + ELBOW) / 2 + (0.004, 0.02, 0), ELBOW + (0.004, 0.028, 0.0), (0.175, 0.045, 0.43), (0.235, 0.105, 0.448), (0.33, 0.15, 0.5), (0.4, 0.185, 0.62), (0.418, 0.198, 0.698)], n=41)
    q = np.arange(41)
    curve = lambda C, u: np.stack([np.interp(u * 40, q, C[:, i]) for i in range(3)], -1)
    n = unit(0.9, -0.38, 0.12)
    def outer(u, v):
        belly = (np.sin(np.pi * np.clip(v, 0, 1)) * np.sin(np.pi * np.clip(u, 0, 1)) * 0.02 + 0.006 * np.sin(2 * np.pi * v * 3) * np.sin(np.pi * u))[..., None]
        return curve(S, u) * (1 - v[..., None]) + curve(A, u) * v[..., None] + n * belly
    skin(k, "vane", outer, 34, 15, pat=(1.7, 1.0, 0.3))
    # and the curtain between the arm and the flank, seen from before
    arm = spline([SHOULDER + (0.0, 0.03, -0.02), ELBOW + (-0.008, 0.02, 0), (ELBOW + WRIST) / 2 + (-0.01, 0.01, 0), WRIST + (-0.012, 0.012, 0.008)], n=41)
    flank = spline([(0.082, -0.02, 0.44), (0.084, 0.04, 0.39), (0.09, 0.085, 0.345), (0.096, 0.105, 0.3)], n=41)
    def inner(u, v):
        p = curve(arm, u) * (1 - v[..., None]) + curve(flank, u) * v[..., None]
        hem = (np.sin(np.pi * v) * smoothstep(0.35, 1, u) * 0.062)[..., None]
        return p + np.array([0, 0, 1.0]) * hem + np.array([0, 1.0, 0]) * (np.sin(np.pi * v) * 0.02 * u)[..., None]
    skin(k, "curtain", inner, 20, 15, pat=(0.9, 0.9, 0.9))
    # and from the flank out behind to the wing's skin, over the hip
    top = spline([ELBOW + (0.0, 0.03, 0.01), (0.175, 0.045, 0.43), (0.235, 0.105, 0.448)], n=41)
    side = spline([(0.082, 0.0, 0.44), (0.08, 0.06, 0.42), (0.078, 0.12, 0.38)], n=41)
    skin(k, "web", lambda u, v: curve(top, u) * (1 - v[..., None]) + curve(side, u) * v[..., None] - np.array([0, 0, 1.0]) * (np.sin(np.pi * v) * 0.012)[..., None], 12, 9, pat=(0.6, 0.8, 0.1))
    # scales scabbed over the shoulder and down the arm, the elbow's barbs
    tree = k.skin(0.0066)
    for i, (p, nr, up, w, h) in enumerate((((0.14, -0.105, 0.508), (0.7, -0.6, 0.55), (0.2, 0.4, 1), 0.036, 0.03), ((0.108, -0.13, 0.476), (0.45, -0.9, 0.25), (0.5, 0.2, 1), 0.026, 0.034), ((0.168, -0.09, 0.46), (0.85, -0.55, 0.2), (0.2, 0, 1), 0.024, 0.027), ((0.118, -0.07, 0.545), (0.45, -0.3, 1), (0.2, 1, 0), 0.03, 0.026),
                                            ((0.24, -0.1, 0.345), (0.8, -0.6, 0.2), (0.2, 0.4, 1), 0.021, 0.028), ((0.262, -0.125, 0.3), (0.85, -0.5, 0.2), (0.2, 0.4, 1), 0.02, 0.026), ((0.232, -0.142, 0.302), (0.3, -0.95, 0.1), (0.2, 0.4, 1), 0.0165, 0.022), ((0.273, -0.16, 0.25), (0.85, -0.5, 0.2), (0.2, 0.4, 1), 0.019, 0.022), ((0.252, -0.192, 0.228), (0.3, -0.95, 0.1), (0.2, 0.4, 1), 0.0155, 0.02), ((0.283, -0.19, 0.2), (0.85, -0.5, 0.2), (0.2, 0.4, 1), 0.0165, 0.019))):
        p, nr = tree.find_nearest(Vector(p))[:2]
        scab(k, f"scab{i}", p, nr, up, w, h, 0.0085, (SCALE, SCALE2, SCALE3)[i % 3], bone, 200 + i)
    for i, (b, d, L) in enumerate((((0.226, -0.06, 0.39), (0.9, 0.1, 0.75), 0.05), ((0.24, -0.075, 0.352), (1, 0.05, 0.5), 0.045), ((0.215, -0.045, 0.418), (0.75, 0.1, 1), 0.045))):
        shard(k, f"barb{i}", b, d, L, 0.0165, 0.013, (0.3, -0.9, 0.3), SCALE2, bone, seed=230 + i, mirror=True)


def add_legs(k):
    bone = "leg{s}"
    k.add("thigh", ell((0.092, 0.1, 0.315), (0.052, 0.07, 0.078), rot=(24, 0, 0)), HIDE, bone, mirror=True, surface="scales")
    k.add("shin", tube([(0.1, 0.07, 0.275), (0.108, 0.105, 0.225), (0.112, 0.148, 0.185), (0.113, 0.125, 0.145)], [0.046, 0.037, 0.028, 0.0255]), HIDE, bone, mirror=True, surface="scales")
    hand(k, "foot", (0.115, 0.1, FLOOR + 0.027), bone, (-38, 0, 38), 1.0)
    k.paint(lambda P: 0.55 * inside(P[:, 2] - 0.22, 0.04), SHADE, on=["shin", "foot"])
    tree = k.skin(0.0066)
    for i, (z, y, x) in enumerate(((0.345, 0.075, 0.137), (0.31, 0.055, 0.14), (0.275, 0.05, 0.138), (0.33, 0.115, 0.144))):
        p, n = tree.find_nearest(Vector((x, y, z)))[:2]
        scab(k, f"legscab{i}", p, n, (0, 0.3, 1), 0.019, 0.017, 0.007, (SCALE, SCALE2)[i % 2], bone, 240 + i)
    shard(k, "heelspur", (0.112, 0.165, 0.195), (0.1, 0.8, 0.9), 0.05, 0.0135, 0.012, (1, 0, 0), SCALE2, bone, seed=250, mirror=True)


def ease_wings(kit):
    """The clips flap the wings' bones as a hoverer's, thirty degrees at rest and fifty in a strike, and here the arms on
    those bones are what it stands on: each point of them follows its wing only in part and the body for the rest, less
    at the hands and more toward the finger's point, so the hands shift where they are planted and the skin beats."""
    ob = kit.ob; index = {q.name: q.index for q in ob.vertex_groups}; body = ob.vertex_groups["body"]
    for bone in ("wingR", "wingL"):
        wing = ob.vertex_groups[bone]
        for v in ob.data.vertices:
            w = {q.group: q.weight for q in v.groups}; a = w.get(index[bone], 0.0)
            if a > 0:
                share = 0.26 + 0.44 * float(smoothstep(-0.08, 0.2, v.co[1]) * smoothstep(0.3, 0.6, v.co[2]))
                wing.add([v.index], a * share, "REPLACE")
                body.add([v.index], w.get(index["body"], 0.0) + a * (1 - share), "REPLACE")


def look(u, v):
    """Amber, a slit, a glint."""
    r = np.hypot((u + 0.05) / 0.92, (v + 0.1) / 0.85)
    C = ramp(np.clip(r, 0, 1), [(0, "#FFD873"), (0.5, "#FFA62A"), (0.85, "#E0761A"), (1, "#B9540F")])
    C[np.hypot((u + 0.05) / 0.16, (v + 0.08) / 0.55) < 1] = srgb("#241008")
    C[np.hypot((u + 0.26) / 0.13, (v - 0.14) / 0.17) < 1] = (1, 1, 1)
    return C


def azhdarch(src, out):
    kit = Kit(src, coat="scales")
    k = g.Bird(kit)
    k.decal = kit.decal
    add_body(k)
    add_ridge(k)
    add_head(k)
    add_crest(k)
    add_wings(k)
    add_legs(k)
    # the head grown about the top of the neck: a small one on so long a neck is lost at the game's size
    grown = k.grow(NAPE, BIG, keep=("neck", "throat", "nape"))
    for d in kit.decals:
        d["c"], d["half"] = grown(d["c"]), (d["half"][0] * BIG, d["half"][1] * BIG)
    k.build(voxel=0.0066, smooth=4, band=0.007, wband=0.03)
    ease_wings(kit)
    g.eyes(k, grown(H), HR * BIG, look, "#6A5C4C", INK, de=(0.84, -0.52, 0.12), half=(0.0375, 0.0275))
    kit.export(out)


if __name__ == "__main__":
    azhdarch(*args())
