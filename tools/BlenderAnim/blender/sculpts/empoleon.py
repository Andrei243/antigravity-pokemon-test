# Empoleon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/empoleon.py -- <the export's Empoleon.glb> <out.glb>
# Prinplup grown (prinplup.py's helpers), held to the games' own 3D picture: a tall penguin in a tail coat, heavy at the hips
# and narrow at the neck, its head a tenth larger than drawn so that the face reads: narrow blue eyes in a blue mask between
# the shaft and the prongs of a gold trident that grows from the beak; a stiff blue collar whose points stand out beside the
# head, a blue tie that widens to a blade over the belly, a white shirt front with lapels and a lace hem of three rings a
# side; long black flippers edged in blue steel with a spike and a faceted plate at the elbow and three gold claws; ragged
# trouser cuffs over gold webbed feet, a gold blade down the nape and short coat tails.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, blade, hull, slab, sheet, srgb, inside, smoothstep, unit, outward, sibling, args

pr = sibling("prinplup"); g, Bird, ramp, cutout, so = pr.g, pr.Bird, pr.ramp, pr.cutout, pr.so
lock = sibling("lancerow").lock
NAVY, NAVYDK, NAVYLT = "#2A3845", "#1B2630", "#3A4B59"
BLUE, BLUEDK, BLUELT = "#3791E6", "#2568AC", "#5CBDF8"
WHITE, GOLD, GOLDDK, GOLDLT = "#DDE3EA", "#F0C532", "#BF8E22", "#FBE062"

MH = g.Photo(24, 8, 0.0043, 291, 418)                              # the head in the picture's pixels
BODY = [(0.13, 0.02, 0.06, 0.05), (0.165, 0.02, 0.18, 0.16), (0.225, 0.02, 0.238, 0.218), (0.32, 0.015, 0.27, 0.248), (0.44, 0.01, 0.272, 0.25), (0.56, 0.006, 0.254, 0.232), (0.68, 0.002, 0.23, 0.208), (0.79, 0.0, 0.206, 0.186), (0.89, 0.0, 0.178, 0.164),
        (0.97, 0.0, 0.158, 0.15), (1.04, -0.004, 0.147, 0.146), (1.12, -0.006, 0.143, 0.145), (1.19, -0.004, 0.116, 0.12), (1.228, 0.0, 0.07, 0.072), (1.243, 0.0, 0.024, 0.024)]
K = 0.0042                                                         # metres a degree round the breast
front = lambda u, v, l: pr.round_at(BODY, np.asarray(u) / K, v, l)
deg = lambda O: [(a * K, z) for a, z in O]
both = lambda O: O + [(-a, z) for a, z in O[::-1] if abs(a) > 1e-6]


def add_body(b):
    b.add("body", pr.barrel(BODY), NAVY, "body")
    b.add("thigh", tube([(0.118, 0.01, 0.27), (0.138, 0.0, 0.18), (0.148, -0.012, 0.085)], [0.118, 0.1, 0.076]), NAVY, "leg{s}", mirror=True)
    b.paint(lambda P: 0.5 * smoothstep(0.02, 0.2, P[:, 1]), NAVYDK)
    b.paint(lambda P: 0.6 * inside(np.hypot((np.abs(P[:, 0]) - 0.12) / 0.09, (P[:, 2] - 0.68) / 0.3) - 1, 0.35) * smoothstep(0.02, -0.08, P[:, 1]), NAVYLT)
    for i in range(9):                                                     # the trousers' torn ends
        q = 2 * math.pi * i / 9 + 0.2; o = np.array([math.sin(q), -math.cos(q), 0]); c = np.array([0.149, -0.014, 0])
        b.add(f"cuff{i}", lock(c + o * 0.058 + (0, 0, 0.125), unit(o[0] * 0.42, o[1] * 0.42, -1), 0.088, 0.062, 0.026, up=o, flick=0.1), (NAVY, NAVYDK)[i % 2], "leg{s}", fuse=False, mirror=True)
    for i, s in enumerate((1, -1)):
        b.add(f"coattail{i}", outward(blade([(0.05 * s, 0.17, 0.36), (0.075 * s, 0.25, 0.25), (0.1 * s, 0.3, 0.12)], [0.06, 0.085, 0.008], (0, 0.93, 0.36), 0.34)), NAVYDK, "body", fuse=False)
    b.add("nape", outward(blade([(0, 0.128, 1.09), (0, 0.162, 0.98), (0, 0.186, 0.88), (0, 0.205, 0.76)], [0.02, 0.05, 0.054, 0.003], (0, 0.97, 0.2), 0.42)), GOLD, "body", fuse=False, surface="shell")


def add_shirt(b):
    half = [(0, 0.935), (9, 0.93), (27, 0.868), (16, 0.832), (23, 0.77), (38, 0.69), (58, 0.612), (57, 0.592), (47, 0.572), (29, 0.522), (13, 0.468), (0, 0.45)]
    b.add("shirt", cutout(front, deg(both(half)), 0.005, 0.012, 0.045), WHITE, "body", fuse=False, surface="cloth")
    for i, (a, z) in enumerate(((47.5, 0.566), (29.5, 0.517), (12.5, 0.463))):
        ring = lambda r, n=20: [(a * K + r * math.cos(q), z + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        b.add(f"lace{i}", cutout(front, ring(0.0415), 0.007, 0.012, 0.045), WHITE, "body", fuse=False, mirror=True, surface="cloth")
        b.add(f"hole{i}", cutout(front, ring(0.0165, 12), 0.0105, 0.008, 0.045), NAVYDK, "body", fuse=False, mirror=True)
    tie = [(0.027, 0.93), (0.021, 0.86), (0.021, 0.76), (0.027, 0.66), (0.045, 0.56), (0.088, 0.455), (0.066, 0.36), (0.034, 0.285)]
    V, F = cutout(front, [(0.0, 0.94)] + tie + [(0, 0.235)] + [(-x, z) for x, z in tie[::-1]], 0.02, 0.026, 0.04)
    b.add("tie", (V, F), None, "body", tint=ramp(V[:, 2] - 0.55 * V[:, 0], [(0.2, BLUEDK), (0.42, BLUE), (0.75, BLUELT), (0.95, BLUE)]), fuse=False, surface="metal")
    # the collar: each side from the knot round to a tall point beside the head
    A = [0, 25, 50, 72, 88, 97, 104, 118]; top = [0.928, 0.957, 1.012, 1.095, 1.19, 1.262, 1.15, 0.995]; low = [0.888, 0.893, 0.92, 0.95, 0.968, 0.978, 0.982, 0.985]
    def at(u, v):
        th = 118 * u; z0, z1 = np.interp(th, A, low), np.interp(th, A, top); z = z0 + (z1 - z0) * v; r = 0.018 + 0.05 * np.clip((th - 20) / 60, 0, 1) + 0.33 * np.clip(z - 0.98, 0, 1) ** 1.05
        q = np.radians(th); R = 0.166 + r; return np.stack([R * np.sin(q), -R * np.cos(q) - 0.004, z], -1)
    V, F = outward(sheet(at, 40, 9, 0.024)); b.add("collar", (V, F), None, "body", tint=ramp(V[:, 2], [(0.9, BLUEDK), (1.0, BLUE), (1.12, BLUELT), (1.26, BLUE)]), fuse=False, mirror=True, surface="metal")


W = pr.Board((0.19, 0.0, 0.83), (0.54, -0.1, -0.84), (0.46, -0.86, 0.22))
LIMB = [(-0.07, -0.07, 0.06, 0.05), (0.05, -0.115, 0.1, 0.055), (0.18, -0.135, 0.122, 0.05), (0.32, -0.135, 0.125, 0.043), (0.46, -0.105, 0.108, 0.036), (0.6, -0.055, 0.08, 0.029), (0.71, 0.0, 0.052, 0.022), (0.77, 0.03, 0.038, 0.016)]


def plate(b, name, P, front_, edge, thick, colour, high):
    """A steel plate in the flipper's plane with a ridge to one raised point on each face, lit facet by facet."""
    P = [np.array(q, float) for q in P]; m = np.array(high[:2]); W_, G, C = [], [], []
    for s in (1, -1):
        for a, e in zip(P, P[1:] + P[:1]):
            T = [W(*a, s * edge), W(*e, s * edge), W(*m, s * high[2])]; T = T if s > 0 else T[::-1]; n = np.cross(T[1] - T[0], T[2] - T[0]); n /= np.linalg.norm(n) + 1e-12
            G.append(list(range(len(W_), len(W_) + 3))); W_ += T; C += [ramp(abs(n @ unit(0.25, -0.6, 0.75)), [(0.1, BLUEDK), (0.45, BLUE), (0.9, BLUELT)])[0]] * 3
    for a, e in zip(P, P[1:] + P[:1]):
        G.append(list(range(len(W_), len(W_) + 4))); W_ += [W(*a, edge), W(*a, -edge), W(*e, -edge), W(*e, edge)]; C += [srgb(BLUEDK)] * 4
    V, F = np.array(W_), G; V2, F2 = outward((V, F)); b.add(name, (V2, F2), None, "wing{s}", tint=np.array(C), fuse=False, mirror=True, surface="metal")


def add_flippers(b):
    s, C = pr.flat_limb(W, LIMB, [(-0.07, NAVY, NAVY), (0.2, NAVYDK, NAVY), (0.45, NAVYDK, NAVYLT), (0.77, NAVYDK, NAVY)])
    b.add("flipper", s, None, "wing{s}", tint=C, fuse=False, mirror=True)
    b.add("shoulder", tube([(0.09, 0.0, 0.89), (0.15, 0.003, 0.835), W(0.03, -0.01, -0.012), W(0.15, -0.008, -0.004)], [0.08, 0.086, 0.076, 0.045]), NAVY, "wing{s}", mirror=True)
    # the steel edge: one flat blade that stands out all round the lower limb, a spike outside and the elbow's plate inside
    rim = [(0.27, 0.1), (0.3, 0.145), (0.375, 0.255), (0.405, 0.142), (0.55, 0.13), (0.7, 0.095), (0.88, 0.043), (0.7, -0.055), (0.56, -0.12), (0.45, -0.16), (0.38, -0.175), (0.27, -0.16), (0.24, -0.11)]
    b.add("edge", slab([(q[0], q[1]) for q in rim], W.o, W.d, W.w, 0.03), BLUE, "wing{s}", fuse=False, mirror=True, surface="metal")
    plate(b, "elbow", [(0.215, -0.125), (0.27, -0.055), (0.355, -0.05), (0.42, -0.105), (0.43, -0.165), (0.355, -0.195), (0.265, -0.18)], None, 0.034, 0, BLUE, (0.325, -0.12, 0.062))
    plate(b, "spike", [(0.29, 0.1), (0.31, 0.15), (0.385, 0.275), (0.405, 0.15), (0.42, 0.105), (0.36, 0.085)], None, 0.022, 0, BLUE, (0.36, 0.135, 0.046))
    for i, (a, c) in enumerate(((0.5, -0.005), (0.545, 0.05), (0.59, 0.0))):
        p = W(a, c, 0.03); b.add(f"claw{i}", outward(tube([p, p + W.d * 0.035 + W.n * 0.014, p + W.d * 0.085 + W.n * 0.002], [0.019, 0.0175, 0.002], seg=10, per=4)), GOLD, "wing{s}", fuse=False, mirror=True, surface="shell")


def add_head(b, t):
    mask = [(262, 190), (264, 140), (279, 141), (283, 158), (294, 145), (299, 160), (308, 168), (308, 182), (290, 190)]
    b.paint(MH.area(mask, 0.008, near=(0, 0.0, 1.1)), BLUE)
    b.paint(MH.area([(268, 172), (270, 150), (279, 148), (284, 163), (294, 152), (300, 164), (300, 170)], 0.01, near=(0, 0.0, 1.1)), BLUELT)
    kw = dict(fuse=False, surface="metal"); face = (0.0, 0.97, 0.25)
    b.add("beak", outward(tube([(0, -0.12, 1.012), (0, -0.175, 1.004), (0, -0.218, 0.982), (0, -0.248, 0.95)], [0.07, 0.062, 0.043, 0.01], seg=20)), GOLD, "head", **kw)
    b.add("lowbeak", outward(tube([(0, -0.13, 0.958), (0, -0.185, 0.944), (0, -0.215, 0.934)], [0.056, 0.044, 0.015], seg=18)), GOLDDK, "head", **kw)
    for s in (1, -1):
        b.add(f"nostril{s}", ell((0.022 * s, -0.236, 0.99), (0.0045, 0.005, 0.009), rot=(0, 20 * s, 0), sub=2), GOLDDK, "head", **kw)
    b.add("shaft", outward(blade([(0, -0.215, 0.985), (0, -0.204, 1.06), (0, -0.178, 1.17), (0, -0.142, 1.28), (0, -0.11, 1.35)], [0.03, 0.025, 0.022, 0.02, 0.018], face, 0.75)), GOLDLT, "head", **kw)
    q = lambda x, y, z: np.array([x, y, z])
    b.add("spear", hull([q(0, -0.02, 1.535), q(0.055, -0.095, 1.385), q(-0.055, -0.095, 1.385), q(0.018, -0.11, 1.325), q(-0.018, -0.11, 1.325), q(0, -0.128, 1.385), q(0, -0.068, 1.395)], merge=1), GOLD, "head", **kw)
    P = [(0.0, -0.212, 0.985), (0.055, -0.196, 0.993), (0.108, -0.163, 1.008), (0.15, -0.118, 1.05), (0.164, -0.092, 1.13), (0.168, -0.076, 1.23), (0.172, -0.066, 1.29)]
    b.add("prong", outward(blade(P, [0.036, 0.038, 0.037, 0.034, 0.026, 0.02, 0.017], (0.35, 0.9, 0.0), 0.7)), GOLD, "head", fuse=False, mirror=True, surface="metal")
    b.add("barb", hull([q(0.196, -0.03, 1.425), q(0.188, -0.062, 1.27), q(0.112, -0.088, 1.305), q(0.158, -0.072, 1.255), q(0.165, -0.094, 1.315), q(0.17, -0.044, 1.32)], merge=1), GOLDLT, "head", fuse=False, mirror=True, surface="metal")


EYE = [(-1.0, -0.5), (-0.5, -0.02), (0.2, 0.52), (0.98, 0.95), (0.96, 0.25), (0.55, -0.4), (-0.05, -0.8), (-0.6, -0.86)]


def empoleon(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); t = b.skin(0.0105, 4); add_shirt(b); add_head(b, t); add_flippers(b)
    b.build(voxel=0.0105, smooth=4, band=0.006, wband=0.03)
    g.follow(k.ob, lambda P: smoothstep(0.94, 1.05, P[:, 2]), fused=len(k.surfaces[k.name][0]))
    pr.web(b, (0.155, -0.045), 15, 1.18, GOLD); pr.webs(b, GOLDDK, 0.01)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); p, n = MH.hit(tree, 289.5, 170.5)
    g.eyes_of(b, tree, p, unit(*(n + (0, -0.15, 0.0))), (0.044, 0.034), EYE, [(None, WHITE, None), (so.oval(0.36, 0.72, (0.02, -0.12), n=20), "#1E6FC8", None), (so.oval(0.17, 0.4, (0.02, -0.12), n=14), "#0B1420", None), (so.oval(0.1, 0.2, (-0.12, 0.14), n=10), "#FFFFFF", None)],
              "#101820", brow=(-0.05, 0.5), line=0.36, fine=0.014, rim=1.2)
    k.export(out)


if __name__ == "__main__":
    empoleon(*args())
