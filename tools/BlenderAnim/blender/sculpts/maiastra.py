# Maiastra, the wonder bird (Carpathia No. 10245), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/maiastra.py -- <the export's Maiastra.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10245-Maiastra.jpg) and its brief (CP-dex-6, "245. Maiastra:
# the wonder bird"): the Pasarea Maiastra of the tales, whose song heals. A tall slender bird of polished bronze and
# gold: a full breast carried high, plated in pale gold with dark seams, a long neck in an S up to a small head thrown
# back with its beak open in song, a crest of flame streaming off the crown behind a gold scroll; at each shoulder a
# golden shell with a flame in it and long scapulars down the flank; both wings lifted behind it, their feathers gold
# round a heart of fire; long bronze legs, one ahead; and the largest thing in it, a train of flame-gold plumes that
# arches over behind, falls and sweeps up again at its end. Its golden rings of song and the sparks round it are drawn
# effects and are left out.
#
# The bird is laid out looking straight ahead and then turned YAW degrees toward -X, which puts the picture's side view
# before both of the game's cameras; the train hangs in the plane those cameras see broad. maiastratale.py takes Dress,
# the train's plumes and the colours from here (sibling).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, scroll, outward, sibling, args

m = sibling("murgila")                       # its tint, build, Head and tress
g = sibling("glacirune")                     # its feather (vane)
flames = sibling("pyrevant")                 # its flame feather (plume)
lay_eyes = sibling("pincerex").lay_eyes
ramp, mix = m.ramp, m.mix

GOLD, GOLDLT, PALE, BRONZE, BRONZEDK, SEAM = "#E5A63A", "#F8CC5C", "#E6BE72", "#B06E30", "#7E4A20", "#542E12"
FLAME, FIRE, EMBER = "#F08A2A", "#E0651C", "#A8420F"
LEG, CLAW, BEAK, MOUTH, TONGUE = "#6E4526", "#3A2416", "#8C5B38", "#7E2418", "#D8644A"
IRIS, INK = "#F7A62E", "#3A1C0C"

YAW = 20.0
RIGHT, TOWARD = unit(0.85, 0.52, 0), unit(0.52, -0.85, 0)              # across the game's front view, and toward its camera


class Dress:
    """The kit seen by a bird turned yaw degrees toward -X: every shape is laid out for one that looks straight ahead and
    turned as it is added; mirror adds it on both sides ({s} in the bone); tint gives it a colour for each point."""

    def __init__(self, k, yaw=0.0):
        a = math.radians(-yaw)
        self.k, self.M = k, np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])

    def out(self, p):
        return np.asarray(p, float) @ self.M.T

    def back(self, P):
        return np.asarray(P, float) @ self.M

    def add(self, name, shape, colour, bone, tint=None, share=None, mirror=False, **kw):
        V, F = shape
        for s in ((1, -1) if mirror else (1,)):
            W = self.out(np.asarray(V, float) * (s, 1, 1)); G = F if s > 0 else [list(f)[::-1] for f in F]
            n = name + ({1: "R", -1: "L"}[s] if mirror else ""); b = bone.format(s="R" if s > 0 else "L")
            if tint is None:
                self.k.add(n, (W, G), colour, b, **kw)
            else:
                kw.pop("fuse", None)
                m.tint(self.k, n, (W, G), tint, b, share, **kw)


def feather(d, name, bone, root, way, L, w, face, stops, heart=None, bow=0.06, thick=0.018, shape=g.ROUND, tilt=0.0, mirror=False, side=(0, 0, 1.0), glow=None, dark=0.16, **kw):
    """One feather from root along way, bowed toward side; stops run its colour along it, heart along its ridge."""
    root, way = np.array(root, float), unit(*way)
    s = np.array(side, float); s = unit(*(s - way * (s @ way)))
    t = np.array([q[0] for q in shape])
    P = [root + way * L * f + s * L * bow * math.sin(math.pi * f) for f in t]
    shp, f, u, _ = g.vane(P, np.array([q[1] for q in shape]) * w / 2, np.array([q[2] for q in shape]) * w / 2, face, thick, tilt)
    C = ramp(f, stops) * (1 - dark * (u > 0.5))[:, None]
    if heart:
        C[u == 0] = ramp(f, heart)[u == 0]
    d.add(name, shp, None, bone, tint=C, fuse=False, mirror=mirror, glow=glow, **kw)


# ==== the body ===================================================================================================================
def add_body(d):
    d.add("breast", ell((0, -0.055, 0.655), (0.108, 0.118, 0.132), rot=(-24, 0, 0)), BRONZE, "body", surface="metal")
    d.add("trunk", ell((0, 0.05, 0.6), (0.1, 0.165, 0.108), rot=(-24, 0, 0)), BRONZE, "body", surface="metal")
    d.add("rump", ell((0, 0.17, 0.545), (0.062, 0.09, 0.06), rot=(-18, 0, 0)), BRONZE, "tail", surface="metal")
    d.add("neck", tube([(0, -0.095, 0.71), (0, -0.096, 0.78), (0, -0.056, 0.865), (0, -0.02, 0.95), (0, -0.036, 1.025), HO + (0, 0.004, -0.005)], [0.086, 0.062, 0.043, 0.0365, 0.037, 0.04]), GOLD, "head", surface="metal")
    d.add("thigh", ell((0.06, 0.05, 0.5), (0.056, 0.086, 0.108), rot=(16, 0, 0)), BRONZE, "leg{s}", mirror=True, surface="metal")


def skin(d):
    """Pale gold plates in front, gold up the neck, bronze over the back and darkening under the belly."""
    def f(P, C):
        Q = d.back(P); x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
        body = z < 0.97
        front = smoothstep(0.03, -0.07, y + 0.35 * (z - 0.62) * (z < 0.75))
        D = mix(C, BRONZEDK, body * smoothstep(0.6, 0.45, z) * 0.75)
        D = mix(D, PALE, body * front * smoothstep(0.075, 0.035, np.abs(x)) * smoothstep(0.52, 0.58, z) * 0.95)
        D = mix(D, GOLD, body * smoothstep(0.7, 0.8, z) * (1 - front * 0.9))
        D = mix(D, BRONZEDK, body * smoothstep(0.0, 0.05, y + 0.06) * smoothstep(0.74, 0.8, z) * 0.55)          # the nape's shade
        return D
    return f


def lines(d, voxel):
    """The seams of its plates: two deep collars over the breast and one line down the middle, laid on the skin."""
    tree = g.BVHTree.FromPolygons(*[x.tolist() if hasattr(x, "tolist") else x for x in d.k._fuse(voxel, 4)])
    def on(x, z, y0=0.0):
        o = d.out((x, y0 - 0.6, z)); q = d.out((0, 1.0, 0)); h = tree.ray_cast(Vector(o), Vector(q))
        return np.array(h[0]) if h[0] is not None else d.out((x, y0 - 0.1, z))
    def seam(name, pts, r, colour, glow=None):
        P = np.array([on(*p) for p in spline([(*p, 0) for p in pts], n=25)[:, :2]]); q = np.linspace(0, 1, len(P))
        d.k.add(name, outward(tube(P, r * np.clip(np.minimum(q, 1 - q) / 0.12, 0.2, 1), seg=7, per=1)), colour, "body", fuse=False, surface="metal", glow=glow)
    for i, (w, top, low, r, c) in enumerate(((0.07, 0.79, 0.69, 0.0075, SEAM), (0.092, 0.745, 0.6, 0.0075, SEAM), (0.06, 0.765, 0.665, 0.0095, FLAME))):
        seam(f"collar{i}", [(-w, top), (-w * 0.72, (top * 0.62 + low * 0.38)), (-w * 0.3, low + 0.02), (0, low), (w * 0.3, low + 0.02), (w * 0.72, (top * 0.62 + low * 0.38)), (w, top)], r, c, glow=FLAME if c == FLAME else None)
    seam("keel", [(0, 0.6), (0.004, 0.56), (0, 0.52)], 0.006, SEAM)


def add_flanks(d):
    """The golden shell on each shoulder with its flame, and the long scapulars that lie back from under it."""
    S = [(0, "#8A5020"), (0.4, "#CE8A32"), (0.75, "#EBB047"), (1, "#FFDF80")]
    B = [(0, "#6E3E18"), (0.45, "#9A5A24"), (0.8, "#C97A2C"), (1, "#F2BE52")]
    rows = (((0.094, 0.0, 0.6), (0.05, 1, -0.32), 0.25, 0.075, B), ((0.1, -0.01, 0.635), (0.06, 1, -0.24), 0.265, 0.075, S), ((0.1, -0.01, 0.67), (0.04, 1, -0.14), 0.24, 0.07, B),
            ((0.098, -0.04, 0.6), (0.08, 1, -0.4), 0.17, 0.07, S), ((0.106, -0.045, 0.64), (0.08, 1, -0.28), 0.18, 0.072, B), ((0.102, -0.04, 0.68), (0.03, 1, -0.16), 0.17, 0.066, S))
    for i, (r, w, L, wd, c) in enumerate(rows):
        feather(d, f"flank{i}", "body", np.array(r) + (0.004 * (i > 2), 0, 0), w, L, wd, (1, 0.1, 0.25), c, heart=[(0, "#A8652A"), (0.6, "#E8A83E"), (1, "#FFE79A")], dark=0.34, bow=-0.05, thick=0.02, mirror=True, side=(0, 0, 1), surface="metal")
    # the shell, drawn up to a point in front
    def shell(V):
        V = V.copy(); t = V[:, 1]
        V[:, 2] = V[:, 2] * (1 - 0.35 * np.clip(t, 0, 1)) + 0.45 * np.clip(-t, 0, 1) ** 2
        return V
    d.add("shell", outward(ell((0.094, -0.035, 0.675), (0.036, 0.085, 0.06), rot=(-16, 0, -8), deform=shell)), GOLD, "body", fuse=False, mirror=True, surface="metal")
    for i, (z, dz, L) in enumerate(((0.69, 0.006, 0.1), (0.667, -0.004, 0.13), (0.645, -0.014, 0.1))):          # three licks of flame inlaid along it
        P = [(0.1 + 0.031 * math.sqrt(max(0.0, 1 - ((y + 0.035) / 0.1) ** 2)), y, z + dz * (y + 0.09) / 0.1 + 0.006 * math.sin((y + 0.09) * 55)) for y in np.linspace(-0.09, -0.09 + L, 6)]
        flames.plume(d, f"shellflame{i}", "body", P, 0.0125, [(0, FIRE), (0.55, FLAME), (1, "#FFB83A")], face=(1, -0.1, 0.2), thick=0.012, n=11, mirror=True, dark=0.0)
    # the outer thigh: three flame-edged feathers down it
    for i, (y, z, L) in enumerate(((0.03, 0.555, 0.17), (0.075, 0.57, 0.19), (0.115, 0.55, 0.16))):
        feather(d, f"thighpt{i}", "leg{s}", (0.106 - 0.3 * abs(y - 0.06), y, z), (-0.12, 0.32, -1), L, 0.062, (1, 0.1 * (i - 1), 0.1), B, heart=[(0, "#A8652A"), (0.6, "#E08E34"), (1, "#FFD670")], dark=0.3, bow=0.05, thick=0.018, mirror=True, side=(0, 1, 0), surface="metal")
    # the back between the wings: three rows of bronze feathers, each over the next
    for r, (y, z, n, w) in enumerate(((0.135, 0.63, 3, 0.07), (0.08, 0.68, 4, 0.072), (0.02, 0.735, 3, 0.066))):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.052
            feather(d, f"back{r}{i}", "body", (x, y, z - 2.2 * x * x), (x * 1.6, 1, -0.5), 0.135, w, (x * 5, 0.45, 1), B if (i + r) % 2 else S, heart=[(0, SEAM), (0.6, "#C8802F"), (1, GOLDLT)], bow=0.06, thick=0.018, side=(0, 0, 1), surface="metal")


def add_legs(d):
    """Two feathered thighs, and long bare shanks bent back at the hock; the -X foot stands ahead."""
    for s, nm, foot, hock in ((1, "R", (0.072, 0.075, 0.022), (0.066, 0.155, 0.315)), (-1, "L", (-0.066, -0.085, 0.022), (-0.066, 0.075, 0.32))):
        foot, hock = np.array(foot), np.array(hock); b = f"leg{nm}"; hip = np.array([0.058 * s, 0.06, 0.47])
        d.add(f"ham{nm}", tube([hip, (hip + hock) / 2 + (0, -0.012, 0.0), hock + (0, -0.006, 0.02)], [0.068, 0.05, 0.026]), BRONZE, b, surface="metal")
        for i in range(7):                                                   # the thigh's ragged cuff
            a = 2 * math.pi * i / 7; o = np.array([math.sin(a), -math.cos(a), 0])
            d.add(f"cuff{nm}{i}", g.lock(hock + o * 0.021 + (0, -0.012, 0.075), (o[0] * 0.05, 0.12 + o[1] * 0.05, -1), 0.082, 0.036, 0.022, up=o), (BRONZE, "#9A6230")[i % 2], b, fuse=False, surface="metal")
        d.add(f"shank{nm}", outward(tube([hock + (0, -0.006, 0.035), hock, (hock * 0.5 + foot * 0.5) + (0, 0.006, 0), foot + (0, 0.004, 0.02)], [0.02, 0.0245, 0.015, 0.0185], seg=12, per=5)), LEG, b, fuse=False, surface="scales")
        for i, (a, L) in enumerate(((-34, 0.095), (0, 0.11), (34, 0.095), (178, 0.065))):
            q = math.radians(a); e = np.array([math.sin(q), -math.cos(q), 0])
            P = [foot + (0, 0, 0.008), foot + e * L * 0.35 + (0, 0, 0.012), foot + e * L * 0.7 + (0, 0, 0.002), foot + e * L - (0, 0, 0.006)]
            d.add(f"toe{nm}{i}", outward(tube(P, [0.019, 0.0165, 0.0145, 0.0125], seg=10, per=3)), LEG, b, fuse=False, surface="scales")
            d.add(f"claw{nm}{i}", outward(tube([P[3], P[3] + e * 0.018 + (0, 0, 0.004), P[3] + e * 0.036 - (0, 0, 0.012)], [0.0115, 0.008, 0.0015], seg=8, per=3)), CLAW, b, fuse=False, surface="shell")


# ==== the head: thrown back, its beak open in song ==================================================================================
HO = np.array([0.0, -0.08, 1.062])


def add_head(d):
    H = m.Head(d.out(HO), -20, YAW + 14, 1.12)
    k = d.k; put = H.put
    k.add("skull", put(ell((0, -0.004, 0.006), (0.052, 0.066, 0.05))), GOLD, "head", surface="metal")
    k.add("cheekR", put(ell((0.022, -0.026, -0.016), (0.034, 0.042, 0.032))), GOLDLT, "head", surface="metal")
    k.add("cheekL", put(ell((-0.022, -0.026, -0.016), (0.034, 0.042, 0.032))), GOLDLT, "head", surface="metal")
    # the beak: the upper half long and curved, the lower dropped open, the mouth red between them
    V, F = put(tube([(0, -0.045, 0.006), (0, -0.095, 0.013), (0, -0.145, 0.012), (0, -0.19, -0.004)], [0.0265, 0.018, 0.0105, 0.0015], seg=16, per=5))
    k.add("beak", outward((V, F)), BEAK, "head", fuse=False, surface="shell")
    k.add("jaw", outward(put(tube([(0, -0.035, -0.03), (0, -0.08, -0.056), (0, -0.122, -0.082)], [0.023, 0.0155, 0.0015], seg=14, per=5))), BEAK, "head", fuse=False, surface="shell")
    k.add("gape", put(hull([(0.017, -0.05, 0.0), (-0.017, -0.05, 0.0), (0.017, -0.05, -0.036), (-0.017, -0.05, -0.036), (0.008, -0.092, 0.006), (-0.008, -0.092, 0.006), (0.009, -0.082, -0.05), (-0.009, -0.082, -0.05)])), MOUTH, "head", fuse=False)
    k.add("tongue", outward(put(tube([(0, -0.055, -0.03), (0, -0.085, -0.034), (0, -0.108, -0.045)], [0.01, 0.0095, 0.003], seg=10, per=4))), TONGUE, "head", fuse=False)
    # a gold brow from the beak's root over the eye, and the scroll it ends in
    for s in (1, -1):
        L = [(0.02 * s, -0.062, 0.024), (0.041 * s, -0.046, 0.031), (0.052 * s, -0.014, 0.034), (0.055 * s, 0.022, 0.046), (0.05 * s, 0.05, 0.068)]
        k.add(f"brow{s}", outward(put(tube(L, [0.006, 0.0105, 0.0115, 0.0095, 0.002], seg=10, per=4))), BRONZE, "head", fuse=False, surface="metal")
        k.add(f"scroll{s}", outward(put(scroll((0.056 * s, 0.028, 0.016), (s, 0.1, 0.1), (0, 0, 1), 0.003, 0.021, 1.3, (0.005, 0.0075), hand=-s))), BRONZE, "head", fuse=False, surface="metal")
        # feather points behind the cheek
        for i, (y, z, w, L_) in enumerate(((0.022, -0.012, (0.35 * s, 1, -0.2), 0.062), (0.012, -0.034, (0.25 * s, 1, -0.55), 0.066), (-0.006, -0.05, (0.15 * s, 0.75, -1), 0.062))):
            V, F = g.lock(np.array((0.036 * s, y, z)), w, L_, 0.034, 0.018, up=(s, 0, 0.2), flick=0.14)
            k.add(f"cheekpt{s}{i}", put((V, F)), (GOLD, GOLDLT, GOLD)[i], "head", fuse=False, surface="metal")
    return H


def add_crest(d, H):
    """Flame streaming off the crown: tongues that leave it backward, rise and flick over."""
    S = [(0, "#FFC63E"), (0.3, "#FF9E28"), (0.62, "#EE701C"), (1, "#C23E10")]
    K = [(0, "#FFE480"), (0.5, "#FFCE48"), (1, "#F48822")]
    class Put:                                                                   # the head's own measures
        def add(self, name, shape, colour, bone, tint=None, **kw):
            m.tint(d.k, name, H.put(shape), tint, bone, None, **{a: b for a, b in kw.items() if a not in ("mirror", "fuse")})
    for i, (o, a, L, w, c) in enumerate((((0, -0.03, 0.05), 44, 0.1, 0.02, 0.5), ((0.018, -0.006, 0.05), 30, 0.2, 0.03, 0.34), ((-0.018, -0.002, 0.05), 40, 0.15, 0.026, -0.1), ((0, 0.014, 0.05), 20, 0.27, 0.034, 0.44),
                                         ((0.026, 0.024, 0.042), 8, 0.2, 0.029, -0.16), ((-0.026, 0.028, 0.04), 12, 0.21, 0.028, 0.36), ((0.014, 0.042, 0.022), -10, 0.21, 0.028, 0.4), ((-0.02, 0.044, 0.012), -22, 0.14, 0.024, -0.12), ((0.028, 0.036, 0.0), -30, 0.12, 0.022, 0.34))):
        q = math.radians(a + 6); e = np.array([o[0] * 3.2, math.cos(q), math.sin(q)]); e = e / np.linalg.norm(e); u = np.array([0, -math.sin(q), math.cos(q)]); o = np.array(o, float)
        P = [o - e * 0.02, o + e * L * 0.25 + u * L * 0.05, o + e * L * 0.52 - u * L * 0.05 * np.sign(c), o + e * L * 0.78 + u * L * c * 0.3, o + e * L * 0.93 + u * L * c]
        flames.plume(Put(), f"crest{i}", "head", P, w, S, face=(1, -0.55, 0.35), thick=0.022, glow="#FFB431", n=13, heart=K, dark=0.1)


# ==== the wings: lifted behind the shoulders ========================================================================================
WS = np.array([0.075, 0.05, 0.7])                                                # the shoulder
UP = unit(0.5, 0.42, 0.76)                                                       # along the arm
BK = np.array([0.32, 0.95, -0.12]); BK = unit(*(BK - UP * (BK @ UP)))            # across it, to where the feathers trail
WN = np.cross(BK, UP)                                                            # the wing's outer face


def wing_at(a, b, off=0.0):
    return WS + UP * a + BK * b + WN * off


def add_wings(d):
    arm = spline([wing_at(-0.03, -0.01), wing_at(0.08, -0.03), wing_at(0.18, -0.012), wing_at(0.26, 0.035)], n=41)
    d.add("arm", outward(tube(arm[::4], np.interp(np.linspace(0, 1, 11), [0, 0.4, 0.8, 1], [0.044, 0.034, 0.026, 0.016]), seg=12, per=3)), GOLD, "wing{s}", fuse=False, mirror=True, surface="metal")
    way = lambda deg: UP * math.cos(math.radians(deg)) + BK * math.sin(math.radians(deg))
    G = [(0, "#A8652A"), (0.25, "#DB9434"), (0.6, GOLD), (0.9, "#FFDE70"), (1, "#FFE88E")]
    K = [(0, "#8A4A1C"), (0.3, FIRE), (0.62, FLAME), (0.82, "#FFC23E"), (1, "#FFE88E")]
    shape = ((0, 0.45, 0.45), (0.16, 0.72, 0.76), (0.42, 0.95, 1), (0.66, 1, 0.94), (0.82, 0.8, 0.68), (0.93, 0.42, 0.34), (1, 0.02, 0.02))
    # the long feathers fanned from the hand, then back along the arm; each with a flame down its middle
    LONG = [(0.98, 20, 0.38, 0.074), (0.94, 35, 0.4, 0.08), (0.87, 50, 0.385, 0.082), (0.77, 64, 0.35, 0.08), (0.64, 77, 0.31, 0.076), (0.49, 88, 0.265, 0.07), (0.32, 97, 0.23, 0.066)]
    for i, (t, a, L, w) in enumerate(LONG):
        p = arm[int(t * 40)] + WN * 0.004 * (i % 2) ; e = way(a)
        feather(d, f"quill{i}", "wing{s}", p, e, L, w, WN, G, heart=K, bow=0.09, thick=0.018, shape=shape, tilt=8, mirror=True, side=-np.cross(WN, e) * -1)
        for sg in (1, -1):
            f0 = p + e * L * 0.3 + WN * (0.0115 * sg + 0.0)
            s = np.cross(WN, e)
            flames.plume(d, f"quillfire{i}{'a' if sg > 0 else 'b'}", "wing{s}", [f0, f0 + e * L * 0.16 + s * L * 0.075, f0 + e * L * 0.32 + s * L * 0.075, f0 + e * L * 0.5 + s * L * 0.035], w * 0.2, [(0, EMBER), (0.5, FIRE), (1, FLAME)], face=WN * sg, thick=0.01, n=9, mirror=True, dark=0.0)
    # two rows of coverts over their roots, on both faces: flame-shaped, orange then gold
    for r, (n, L, w, a0, a1, off, st, ht) in enumerate(((7, 0.205, 0.066, 26, 100, 0.016, [(0, "#8E4A1C"), (0.4, FIRE), (0.75, FLAME), (1, "#FFC23E")], [(0, EMBER), (0.6, "#FFB83A"), (1, "#FFE07A")]), (6, 0.125, 0.06, 34, 104, 0.027, [(0, "#A8652A"), (0.5, "#D9963C"), (1, GOLDLT)], [(0, SEAM), (0.6, GOLD), (1, "#FFE88E")]))):
        for i in range(n):
            q = i / (n - 1)
            for sg in (1, -1):
                p = arm[int((0.95 - 0.72 * q) * 40)] + WN * off * sg
                e = way(a0 + (a1 - a0) * q)
                feather(d, f"covert{r}{i}{'a' if sg > 0 else 'b'}", "wing{s}", p, e, L * (1 - 0.18 * q), w, WN * sg, st, heart=ht, bow=0.05, thick=0.015, shape=flames.TONGUE, tilt=8, mirror=True, side=np.cross(WN, e))


# ==== the train ====================================================================================================================
# each plume is drawn in the plane both cameras see broad: (out to the right and back, up) from the train's root, half its
# width, how far toward the front camera it stands, and which of the colours it wears
TROOT = np.array([0.035, 0.2, 0.548])
G1 = ([(0, "#D9902E"), (0.25, "#F2BE48"), (0.55, "#F8D060"), (0.8, "#F29A2C"), (1, "#C9521A")], [(0, "#E8A83A"), (0.4, "#FFE488"), (0.75, "#FFC84A"), (1, "#EE7A22")])
G2 = ([(0, "#B8661F"), (0.3, "#E68A28"), (0.6, "#EE8224"), (0.85, "#CE5418"), (1, "#8E3410")], [(0, "#D98A2C"), (0.4, "#FFC04A"), (0.7, "#FF9C30"), (1, "#C04A16")])
G3 = ([(0, "#8E4818"), (0.3, "#C05A1A"), (0.65, "#BE4C16"), (1, "#7E2C0E")], [(0, "#A85A1E"), (0.5, "#E8782A"), (1, "#A03C12")])
STREAK = ([(0, "#B8661F"), (0.3, "#DE7420"), (0.7, "#C04E16"), (1, "#8A300E")], [(0, "#C8742A"), (0.5, "#F2902E"), (1, "#A84014")])
TRAIN = [
    ([(-0.02, 0.0), (0.09, 0.035), (0.2, 0.02), (0.285, -0.065), (0.3, -0.175), (0.255, -0.262), (0.19, -0.268), (0.18, -0.222)], 0.047, 0.012, G1),
    ([(-0.02, -0.005), (0.07, 0.012), (0.155, -0.035), (0.21, -0.13), (0.235, -0.235), (0.29, -0.325), (0.365, -0.335), (0.41, -0.26), (0.415, -0.17)], 0.05, 0.034, G1),
    ([(-0.02, -0.01), (0.05, -0.022), (0.105, -0.105), (0.13, -0.215), (0.175, -0.33), (0.255, -0.405), (0.345, -0.405), (0.42, -0.335)], 0.05, 0.05, G1),
    ([(-0.02, -0.015), (0.025, -0.05), (0.055, -0.145), (0.068, -0.255), (0.11, -0.365), (0.185, -0.432), (0.27, -0.45)], 0.046, 0.06, G2),
    ([(-0.02, -0.02), (0.005, -0.075), (0.01, -0.17), (0.006, -0.26), (0.03, -0.345), (0.085, -0.41)], 0.04, 0.045, G2),
    ([(-0.01, 0.0), (0.1, 0.055), (0.2, 0.055), (0.275, 0.07)], 0.032, -0.012, G1),
    ([(-0.02, 0.0), (0.11, 0.015), (0.23, -0.02), (0.32, -0.11), (0.35, -0.22), (0.33, -0.3), (0.29, -0.33)], 0.045, -0.03, G2),
    ([(-0.02, -0.01), (0.08, -0.03), (0.17, -0.12), (0.2, -0.24), (0.26, -0.35), (0.34, -0.38), (0.41, -0.33)], 0.05, -0.048, G1),
    ([(-0.02, -0.01), (0.03, -0.06), (0.08, -0.17), (0.1, -0.29), (0.16, -0.4), (0.24, -0.43)], 0.048, -0.062, G2),
    ([(-0.02, -0.02), (0.0, -0.09), (0.02, -0.2), (0.0, -0.3), (-0.035, -0.37)], 0.038, -0.045, G3)]


BETWEEN = [(0, 1, 0.052), (1, 2, 0.07), (2, 3, 0.082), (3, 4, 0.08), (6, 7, -0.06), (7, 8, -0.082), (8, 9, -0.08)]          # slim dark flames that part one plume from the next


def between(a, b):
    """The line half way between two plumes of the train."""
    P, Q = (spline([(*p, 0) for p in TRAIN[i][0]], n=9)[:, :2] for i in (a, b))
    return (P + Q) / 2


def train_plume(d, name, P, half, colours, face=TOWARD, n=33, licks=True, bone="tail", seed=0, shape=((0, 0.36), (0.14, 0.7), (0.32, 1), (0.6, 0.94), (0.8, 0.66), (0.92, 0.34), (1, 0.02))):
    """One plume of the train along a line of places: broad, its colours running along it, tongues of flame leaving its
    edges, a lighter one down its middle."""
    L = spline(P, n=n)
    flames.plume(d, name, bone, L, half, colours[0], face=face, thick=0.024, n=n, shape=shape, heart=colours[1], dark=0.14)
    if not licks:
        return
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); total = np.linalg.norm(np.diff(L, axis=0), axis=1).sum()
    for j, (at, side, ln) in enumerate(((0.3, 1, 0.24), (0.45, -1, 0.27), (0.58, 1, 0.24), (0.7, -1, 0.23), (0.82, 1, 0.18))):
        i = int((at + 0.03 * math.sin(seed * 2.1 + j)) * (n - 1)); t = T[i]; s = unit(*np.cross(t, face)) * side; w = half * np.interp(at, *zip(*shape)); ln = ln * total
        o = L[i] + s * w * 0.35
        P2 = [o, o + t * ln * 0.32 + s * w * 0.42, o + t * ln * 0.66 + s * w * 0.72, o + t * ln + s * (w * 0.75 + ln * 0.16)]
        if min(p[2] for p in P2) < 0.02:
            continue
        c = at + (1 - at) * 0.25
        flames.plume(d, f"{name}lick{j}", bone, P2, w * 0.5, [(0, _at(colours[0], at)), (0.5, _at(colours[0], c + 0.15)), (1, _at(colours[0], min(c + 0.4, 1)))], face=face, thick=0.017, n=9, dark=0.1)


def _at(stops, t):
    """The colour of a ramp at t, as a written colour."""
    c = ramp([t], stops)[0]; c = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
    return "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in np.clip(c, 0, 1))


def add_train(d):
    w = Dress(d.k)                                                                # the train is laid out in the model's own space
    o = d.out(TROOT)
    for i, (P, half, near, c) in enumerate(TRAIN + [(between(a, b)[1:], 0.0165, near, STREAK) for a, b, near in BETWEEN]):
        Q = [o + RIGHT * a * 1.3 + np.array([0, 0, 1.0]) * (b * 1.02 + 0.055 * math.sin(math.pi * min(max(a, 0) / 0.42, 1))) + TOWARD * near * 1.3 * (1 - 0.75 * math.exp(-max(a, 0.0) / 0.05)) for a, b in P]
        slim = i >= len(TRAIN)
        train_plume(w, f"plume{i}", Q, half * 1.18, c, seed=i, licks=not slim, **(dict(shape=((0, 0.03), (0.2, 0.55), (0.5, 1), (0.8, 0.7), (1, 0.02))) if slim else {}))
    # short feathers over its root, so that it grows out of the back
    for i, (x, dx, dz, L) in enumerate(((0.0, 0.0, -0.05, 0.17), (0.035, 0.22, -0.2, 0.17), (-0.035, -0.22, -0.2, 0.17), (0.055, 0.35, -0.5, 0.16), (-0.055, -0.35, -0.5, 0.16), (0.0, 0.05, 0.2, 0.15), (0.03, 0.1, -1.1, 0.15), (-0.035, -0.2, -1.1, 0.15), (0.0, 0.0, -0.75, 0.17))):
        feather(d, f"cover{i}", "tail", (x, 0.125, 0.585 - abs(x) * 0.7), (dx, 1, dz), L, 0.066, (dx * 1.2, 0.25, 1), [(0, "#A8652A"), (0.6, "#E0A03C"), (1, GOLDLT)], heart=[(0, SEAM), (0.6, GOLD), (1, "#FFE88E")], bow=0.05, thick=0.02, surface="metal")


# ==== the eye =========================================================================================================================
def eye(u, v):
    """Amber, dark-rimmed above, with a round pupil and one glint."""
    r = np.hypot(u, v)
    C = ramp(np.clip((v + 0.8) / 1.6, 0, 1), [(0, "#FFD666"), (0.5, IRIS), (1, "#D9781C")])
    C[np.hypot((u + 0.12) / 0.36, (v - 0.02) / 0.5) < 1] = srgb(INK)
    C[np.hypot((u - 0.06) / 0.17, (v - 0.26) / 0.2) < 1] = srgb("#FFF8E4")
    C[r > 0.98] = srgb(INK)
    return C


ALMOND = [(-1.0, -0.42), (-0.62, 0.3), (-0.1, 0.72), (0.5, 0.74), (1.0, 0.5), (0.86, -0.12), (0.4, -0.66), (-0.2, -0.8), (-0.7, -0.68)]


def maiastra(src, out):
    k = Kit(src, coat="fur")
    d = Dress(k, YAW)
    add_body(d)
    H = add_head(d)
    lines(d, 0.0085)
    add_flanks(d)
    add_legs(d)
    add_crest(d, H)
    add_wings(d)
    add_train(d)
    m.build(k, skin(d), voxel=0.0075, smooth=4, band=0.012, wband=0.05)
    E = [(m.steady(k, H.at(0.047 * s, -0.033, 0.007), H.way(0.86 * s, -0.5, 0.12), reach=0.0026), H.way(0.86 * s, -0.5, 0.12)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0275, 0.023), ALMOND, eye, GOLD, INK, rimwide=1.2, shut=1.0, line=0.17, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    maiastra(*args())
