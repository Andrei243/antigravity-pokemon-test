# Fulmenhound (No. 2310 of our own, grown from Manectric) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fulmenhound.py -- <the export's Fulmenhound.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2310-Fulmenhound.jpg): Manectric's yellow helmet has come off its head
# and grown into a thundercloud, heaped from its breast up over its crown and back along its shoulders, with small
# lightnings playing on it; the head under it is a lean wolf's, dark blue like the whole coat, with tall ears yellow within,
# pale burning eyes and a bolt through each; yellow bolts run down the shoulders, the haunches and the legs, and the
# tail is split into three barbed points.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

gl = sibling("glacirune")
Bird, vane, ramp = gl.Bird, gl.vane, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick = sibling("kirinine").lick

BLUE, DEEP, LIGHT = "#2C609E", "#224876", "#3F7ABA"
BOLT, EARIN, EYE, INK = "#FADF3E", "#B79A36", "#FFF7B4", "#101B2C"
CLOUD, CLOUDTOP, CLOUDLOW, CREASE = "#EFDC88", "#F8EA9E", "#D0B276", "#BE9E62"
SPARK, CLAW, NOSE = "#FFD81E", "#D8CC98", "#1C2229"
CAM = unit(0.52, -0.85, 0.17)

# ==== the head, in units of the skull's radius, looking along -Y ==============================================================
R = 0.066
HC = np.array([0.0, -0.212, 0.478])
_p = math.radians(7)
HM = np.array([[1, 0, 0], [0, math.cos(_p), -math.sin(_p)], [0, math.sin(_p), math.cos(_p)]])
SKULL = np.array([0.95, 1.05, 0.9])


def h(p):
    return HC + HM @ (np.array(p, float) * R)


def onhead(shape):
    return np.asarray(shape[0]) * R @ HM.T + HC, shape[1]


def add_head(b):
    A = lambda n, s, c=BLUE, **kw: b.add(n, onhead(s), c, "head", **kw)
    A("skull", ell((0, 0, 0), SKULL))
    A("cheek", ell((0.46, -0.2, -0.3), (0.46, 0.66, 0.52)), mirror=True)
    A("snout", tube([(0, -0.6, -0.12), (0, -1.25, -0.24), (0, -1.95, -0.38)], [0.55, 0.4, 0.27], seg=18))
    A("jaw", tube([(0, -0.4, -0.52), (0, -1.05, -0.62), (0, -1.68, -0.62)], [0.42, 0.29, 0.2], seg=16))
    A("brow", tube([(0.15, -1.0, 0.24), (0.44, -0.86, 0.47), (0.8, -0.5, 0.62)], [0.12, 0.17, 0.12], seg=12), mirror=True)
    b.add("neck", tube([(0, -0.09, 0.36), (0, -0.14, 0.41), h((0, 0.3, -0.25))], [0.075, 0.066, 0.055]), DEEP, "head")
    q = lambda P: (P - HC) @ HM / R
    b.paint(lambda P: 0.8 * inside(q(P)[:, 2] + 0.52 - 0.12 * q(P)[:, 1], 0.12) * (P[:, 1] < -0.18), DEEP, on=["jaw", "cheek", "snout"])
    b.paint(lambda P: 0.6 * smoothstep(0.35, 0.95, q(P)[:, 2]), LIGHT, on=["skull", "brow"])
    A("nose", ell((0, -2.2, -0.24), (0.2, 0.16, 0.16), sub=3), NOSE, fuse=False, surface="shell")
    A("seam", outward(tube([(0.0, -2.06, -0.56), (0.13, -1.9, -0.6), (0.27, -1.4, -0.55), (0.4, -0.95, -0.45), (0.56, -0.62, -0.58)], [0.04, 0.05, 0.055, 0.055, 0.02], seg=8, per=4)), INK, fuse=False, mirror=True)
    # the ears: tall hollow blades, yellow within, turned a little out
    ear = [(0.28, 0.0, 0.62), (0.92, 0.12, 0.42), (0.6, 0.5, 0.5), (0.5, -0.12, 0.72), (0.34, 0.02, 1.2), (1.02, 0.18, 1.1), (0.72, 0.42, 1.2), (0.78, 0.16, 2.62)]
    A("ear", hull(ear, merge=1), BLUE, fuse=False, mirror=True)
    inner = [(0.42, -0.1, 0.78), (0.86, 0.02, 0.72), (0.44, -0.03, 1.2), (0.93, 0.08, 1.14), (0.75, 0.1, 2.2), (0.66, 0.25, 1.1)]
    A("earin", hull([(x, y - 0.06, z) for x, y, z in inner], merge=1), EARIN, fuse=False, mirror=True)
    # tufts at the back of the jaw
    for i, (p, d, ln, w) in enumerate((((0.72, -0.05, 0.1), (0.8, 0.75, 0.28), 0.95, 0.24), ((0.82, -0.1, -0.22), (0.95, 0.7, -0.12), 1.0, 0.26), ((0.74, -0.16, -0.55), (0.75, 0.6, -0.55), 0.9, 0.25), ((0.5, -0.2, -0.76), (0.4, 0.45, -0.85), 0.75, 0.22), ((0.0, 0.05, 0.88), (0.0, 0.5, 0.75), 0.6, 0.2))):
        p, d = np.array(p), unit(*d)
        A(f"tuft{i}", lick([p - d * 0.22, p + d * ln * 0.3, p + d * ln * 0.66, p + d * ln], [w * 0.9, w, w * 0.6, 0.02], unit(d[1], -d[0], 0.25), 0.6), (BLUE, LIGHT)[i % 2], fuse=False, mirror=p[0] > 0)


def bolt_head(b, tree):
    """The bolt through each eye: up over the brow's end and down on to the cheek in a barb."""
    n = unit(0.72, -0.68, 0.12); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); o = h((0.62, -0.62, 0.12))
    at = caster(tree, lambda u, v: (o + n * 0.2 + (x * u + y * v) * R, -n))
    O = [(0.1, 1.0), (0.44, 1.0), (0.3, 0.64), (0.82, 0.58), (0.56, 0.14), (1.0, 0.08), (0.4, -0.56), (-0.6, -0.76), (0.05, -0.3), (0.3, 0.0), (0.36, 0.28), (0.06, 0.5)]
    b.add("facebolt", cutout(at, [(x * 1.12 + 0.05, z * 1.15) for x, z in O], 0.0018, 0.006, 0.2), BOLT, "head", fuse=False, mirror=True)


# ==== the body =====================================================================================================================
def add_body(b):
    b.add("chest", ell((0, -0.105, 0.295), (0.086, 0.108, 0.104)), BLUE, "body")
    b.add("loin", ell((0, 0.035, 0.307), (0.075, 0.155, 0.088), rot=(3, 0, 0)), BLUE, "body")
    b.add("rump", ell((0, 0.142, 0.322), (0.076, 0.082, 0.078)), BLUE, "body")
    b.add("shoulder", ell((0.066, -0.112, 0.27), (0.045, 0.066, 0.098), rot=(8, 0, 0)), BLUE, "leg{s}", mirror=True)
    b.add("foreleg", tube([(0.074, -0.108, 0.24), (0.08, -0.084, 0.172), (0.083, -0.098, 0.1), (0.084, -0.112, 0.048)], [0.048, 0.039, 0.033, 0.031]), BLUE, "leg{s}", mirror=True)
    b.add("thigh", ell((0.066, 0.147, 0.262), (0.047, 0.08, 0.1), rot=(-14, 0, 0)), BLUE, "hind{s}", mirror=True)
    b.add("hindleg", tube([(0.076, 0.12, 0.215), (0.081, 0.145, 0.168), (0.085, 0.197, 0.118), (0.085, 0.182, 0.048)], [0.052, 0.042, 0.031, 0.0305]), BLUE, "hind{s}", mirror=True)
    for nm, y, bone in (("f", -0.134, "leg{s}"), ("h", 0.16, "hind{s}")):
        b.add(f"paw{nm}", ell((0.086, y, 0.029), (0.038, 0.049, 0.03)), BLUE, bone, mirror=True)
        for i, dx in enumerate((-0.0275, -0.0092, 0.0092, 0.0275)):
            t = np.array([0.087 + dx, y - 0.038 + 10 * dx * dx, 0.0195])
            b.add(f"toe{nm}{i}", ell(t, (0.0125, 0.0195, 0.0185)), BLUE, bone, mirror=True)
            b.add(f"claw{nm}{i}", lick([t + (0, -0.008, 0.004), t + (dx * 0.1, -0.024, 0.002), t + (dx * 0.15, -0.035, -0.0155)], [0.009, 0.0078, 0.0012], (1, 0, 0), 0.85), CLAW, bone, fuse=False, mirror=True, surface="shell")
    b.paint(lambda P: 0.85 * inside(P[:, 2] - 0.262 - 0.1 * np.clip(P[:, 1], 0, 0.2), 0.02) * (np.abs(P[:, 0]) < 0.06), DEEP, on=["chest", "loin", "rump"])
    b.add("tailroot", tube([(0, 0.17, 0.338), (0.016, 0.215, 0.352), (0.036, 0.24, 0.36)], [0.04, 0.031, 0.026]), BLUE, "tail")


def add_bolts(b, tree):
    st = dict(fuse=False, mirror=True)
    side = caster(tree, lambda u, v: (np.array([0.5, u, v]), np.array([-1.0, 0, 0])))
    fore = [(-0.118, 0.372), (-0.076, 0.37), (-0.094, 0.322), (-0.062, 0.33), (-0.112, 0.243), (-0.101, 0.293), (-0.135, 0.283)]
    foreleg = [(-0.117, 0.262), (-0.098, 0.25), (-0.07, 0.196), (-0.08, 0.158), (-0.066, 0.163), (-0.097, 0.082), (-0.091, 0.135), (-0.107, 0.13), (-0.092, 0.196)]
    hip = [(0.104, 0.374), (0.15, 0.378), (0.182, 0.345), (0.172, 0.303), (0.2, 0.308), (0.182, 0.262), (0.2, 0.263), (0.183, 0.19), (0.163, 0.25), (0.146, 0.245), (0.15, 0.288), (0.128, 0.284), (0.146, 0.336), (0.132, 0.352)]
    shin = [(0.178, 0.175), (0.202, 0.15), (0.207, 0.108), (0.198, 0.052), (0.187, 0.1), (0.191, 0.135)]
    # those of the forelegs are cast from the front quarter, where either camera finds them
    t = math.radians(30); w, e = np.array([-math.cos(t), math.sin(t), 0]), np.array([math.sin(t), math.cos(t), 0]); o = np.array([0.072, -0.1, 0])
    quarter = caster(tree, lambda u, v: (o - w * 0.4 + e * (u + 0.1) + np.array([0, 0, v]), w))
    b.add("boltfore", cutout(quarter, fore, 0.0028, 0.01, 0.014), BOLT, "leg{s}", **st)
    b.add("boltleg", cutout(quarter, foreleg, 0.0024, 0.009, 0.012), BOLT, "leg{s}", **st)
    b.add("bolthip", cutout(side, hip, 0.0028, 0.01, 0.014), BOLT, "hind{s}", **st)
    b.add("boltshin", cutout(side, shin, 0.0024, 0.009, 0.012), BOLT, "hind{s}", **st)
    # along the back: round from the spine (metres at 0.1 out), and back
    def ray(u, v):
        a = u / 0.1; d = np.array([math.sin(a), 0, math.cos(a)]); return np.array([0, v, 0.32]) + d * 0.4, -d
    back = [(0.05, -0.02), (0.085, 0.0), (0.118, 0.018), (0.082, 0.032), (0.112, 0.058), (0.07, 0.072), (0.09, 0.092), (0.062, 0.118), (0.036, 0.112), (0.06, 0.086), (0.04, 0.07), (0.082, 0.056), (0.05, 0.026), (0.078, 0.016), (0.03, 0.0)]
    b.add("boltback", cutout(caster(tree, ray), back, 0.0026, 0.01, 0.014), BOLT, "body", **st)
    front = caster(tree, lambda u, v: (np.array([u, -0.5, v]), np.array([0, 1.0, 0])))
    b.add("boltshank", cutout(front, [(0.05, 0.2), (0.062, 0.2), (0.064, 0.15), (0.08, 0.12), (0.076, 0.072), (0.066, 0.112), (0.053, 0.145)], 0.0024, 0.009, 0.012), BOLT, "leg{s}", **st)


# ==== the tail: three barbed points ============================================================================================
def add_tail(b):
    o = np.array([0.03, 0.234, 0.36]); ex = unit(0.6, 0.8, 0); up = np.array([0, 0, 1.0]); f = np.cross(up, ex); f = f * np.sign(f @ CAM)
    P = lambda a, z: o + ex * a + up * z
    for i, (line, g) in enumerate((([(-0.02, -0.01), (0.055, 0.02), (0.1, 0.075), (0.16, 0.155), (0.225, 0.245)], 1.0), ([(-0.02, -0.006), (0.07, -0.004), (0.13, 0.012), (0.2, 0.044), (0.29, 0.09)], 1.0), ([(-0.02, -0.004), (0.05, -0.03), (0.095, -0.066), (0.155, -0.098), (0.238, -0.13)], 0.94))):
        T = [0, 0.16, 0.34, 0.455, 0.47, 0.62, 0.635, 0.8, 1.0]; L = spline([P(*q) for q in line], per=16); s = np.linspace(0, 1, len(L))
        Q = np.stack([np.interp(T, s, L[:, c]) for c in range(3)], 1)
        up_ = [0.021, 0.0195, 0.0175, 0.0145, 0.033, 0.0185, 0.018, 0.0105, 0.0006]; low = [0.021, 0.0195, 0.018, 0.0165, 0.016, 0.0125, 0.0295, 0.0145, 0.0006]
        if i == 1:
            up_, low = low, up_
        (V, F), t, a, face = vane(Q, np.array(up_) * g, np.array(low) * g, f, 0.028)
        c = ramp(0.5 + 0.5 * a, [(0, DEEP), (0.45, BLUE), (1, LIGHT)])
        b.add(f"point{i}", (V, F), None, "tail", tint=c, fuse=False)


# ==== the cloud ====================================================================================================================
MASS = (((0, -0.045, 0.468), (0.105, 0.125, 0.12)), ((0, -0.15, 0.335), (0.1, 0.075, 0.095)))
PUFFS = [  # x, y, z, r: those off the midline are set on both sides, a little unlike
    (0.012, -0.055, 0.572, 0.092), (0.075, -0.1, 0.535, 0.052), (0.066, 0.045, 0.525, 0.078), (0.1, -0.035, 0.5, 0.072), (0.122, -0.085, 0.452, 0.046),
    (0.0, 0.112, 0.475, 0.07), (0.078, 0.105, 0.442, 0.05), (0.112, 0.045, 0.432, 0.055), (0.118, -0.035, 0.405, 0.062), (0.0, 0.158, 0.432, 0.034), (0.1, 0.085, 0.405, 0.03),
    (0.112, -0.132, 0.395, 0.055), (0.085, -0.185, 0.345, 0.062), (0.115, -0.105, 0.335, 0.04), (0.03, -0.222, 0.335, 0.055), (0.0, -0.205, 0.27, 0.064), (0.066, -0.16, 0.282, 0.045), (0.022, -0.185, 0.226, 0.034), (0.128, 0.008, 0.468, 0.032), (0.05, -0.012, 0.628, 0.036)]


def add_cloud(b):
    k = b.k; balls = []
    for i, (c, r) in enumerate(MASS):
        b.add(f"mass{i}", ell(c, r), CLOUD, "body")
    for i, (x, y, z, r) in enumerate(PUFFS):
        for s in ((1, -1) if x > 0.02 else (1,)):
            j = 0.006 * math.sin(7.3 * i + 2 * s); c = np.array([s * x + (0.0 if x else 0), y + j, z - j * s]); q = r * (1 + 0.05 * s * math.cos(3.1 * i))
            balls.append((c, q)); b.add(f"puff{i}{s}", ell(c, (q, q, q * 0.95), sub=3), CLOUD, "body")
    # a wisp left trailing over the back
    b.add("wisp", tube([(0.0, 0.13, 0.42), (0.012, 0.175, 0.408), (0.03, 0.205, 0.42), (0.04, 0.222, 0.442)], [0.03, 0.021, 0.0135, 0.005]), CLOUD, "body")
    C, Q = np.array([c for c, q in balls]), np.array([q for c, q in balls])
    def crease(P):
        D = np.sort(np.linalg.norm(P[:, None] - C[None], axis=2) - Q[None], axis=1)
        return 0.42 * (1 - smoothstep(0.0, 0.02, D[:, 1] - D[:, 0])) * (1 - smoothstep(0.004, 0.02, D[:, 0]))
    b.paint(lambda P: smoothstep(0.47, 0.6, P[:, 2] - 0.35 * P[:, 1]), CLOUDTOP)
    b.paint(lambda P: 0.85 * (1 - smoothstep(0.23, 0.45, P[:, 2] - 0.25 * P[:, 1])), CLOUDLOW)
    b.paint(crease, CREASE)
    P, F = k._fuse(0.0085, 5); tree = BVHTree.FromPolygons(P.tolist(), F)
    # the small lightnings on it, and the sparks
    Z = [(-0.34, 0.78), (0.06, 0.82), (-0.06, 0.24), (0.34, 0.3), (-0.1, -0.86), (0.02, -0.12), (-0.38, -0.16)]
    for i, (at_, d, turn, size) in enumerate((((0.1, -0.035, 0.5), (0.9, -0.45, 0.35), 0.35, 0.05), ((0.066, 0.045, 0.525), (0.75, 0.25, 0.65), -0.4, 0.046), ((0.085, -0.185, 0.345), (0.7, -0.75, 0.0), -0.3, 0.047), ((-0.1, -0.035, 0.5), (-0.85, -0.5, 0.35), -0.35, 0.05),
                                              ((0.0, 0.112, 0.475), (0.1, 0.9, 0.35), 0.35, 0.052), ((-0.118, -0.035, 0.405), (-0.95, 0.1, 0.0), 0.4, 0.044), ((-0.066, 0.045, 0.525), (-0.6, 0.6, 0.6), 0.4, 0.044), ((0.0, -0.205, 0.27), (-0.35, -0.9, -0.1), 0.4, 0.045))):
        near = int(np.argmin(np.linalg.norm(C - np.array(at_), axis=1)))                    # each lies on the open face of one puff
        n = unit(*d); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); o = C[near] + n * (Q[near] + 0.035); c, s = math.cos(turn), math.sin(turn)
        at = caster(tree, lambda u, v, o=o, n=n, x=x, y=y: (o + x * u + y * v, -n))
        b.add(f"flash{i}", cutout(at, [((u * c - v * s) * size, (u * s + v * c) * size) for u, v in Z], 0.004, 0.012, 0.01), SPARK, "body", fuse=False, glow=SPARK)
    for i, (a, e) in enumerate(((20, 30), (62, 8), (100, 45), (140, 20), (35, -25), (-20, 55), (-60, 15), (-110, 40), (-150, 10), (170, 55), (-35, -30), (78, -12))):
        a, e = math.radians(a), math.radians(e); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); q = tree.ray_cast((np.array([0, -0.07, 0.43]) + d * 0.4).tolist(), (-d).tolist())[0]
        b.add(f"spark{i}", ell(q, (0.0085, 0.0085, 0.0085), sub=2), SPARK, "body", fuse=False, glow=SPARK)


ALMOND = [(-1.0, -0.62), (-0.5, -0.14), (0.1, 0.3), (0.6, 0.6), (1.0, 0.78), (1.0, 0.4), (0.88, -0.02), (0.66, -0.4), (0.36, -0.7), (0.0, -0.88), (-0.4, -0.95), (-0.76, -0.86)]


def look(u, v):
    C = np.tile(srgb(EYE), (len(u), 1)); r = np.hypot((u - 0.02) / 0.8, (v + 0.12) / 0.75)
    C[r > 0.86] = srgb("#F6D94A"); C[r < 0.5] = srgb("#FFFFF2")
    return C


def fulmenhound(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    add_bolts(b, b.skin(0.006))
    add_head(b)
    parts = k.parts; k.parts = [p for p in parts if p["bone"] == "head"]; tree = b.skin(0.006); k.parts = parts
    bolt_head(b, tree); add_tail(b)
    b.build(voxel=0.006, smooth=4, band=0.005, wband=0.03)
    E = []
    for s in (1, -1):
        p = h(on_ell((0, 0, 0), SKULL, (0.58 * s, -0.82, 0.13))[0]); n = unit(0.58 * s, -0.81, 0.08); E.append((steady(k, p, n, HM[:, 2], reach=0.0026), n))
    add_cloud(b)
    b.build(voxel=0.0085, smooth=5, band=0.012, name="cloud", surface=None)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0255, 0.02), ALMOND, look, BLUE, INK, up=HM[:, 2], rimwide=1.25, shut=1.0, line=0.2, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    fulmenhound(*args())
