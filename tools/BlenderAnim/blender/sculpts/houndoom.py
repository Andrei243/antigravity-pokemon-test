# Houndoom sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/houndoom.py -- <the export's Houndoom.glb> <out.glb>
# Held to the games' own 3D picture: a lean dark hound in a long stride, deep in the chest and drawn in at the loins, its neck
# upright and its head turned a little aside with the jaws wide open: an orange muzzle whose colour runs up between two red
# eyes, a long pink tongue; two great ram's horns of bone that curl out and down beside the head; bone too the two claws that
# close round its neck, the small skull at its throat, three ribs over each side of the back and the double rings above each
# paw; an orange belly, and a whip of a tail thrown up in a loop to an arrow's head. The female is houndoomf.py, this function with
# smaller horns (horn=). Houndour takes leg, ring_cuff, hound_paw, ribs and the colours from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

lx = sibling("luxio"); Beast, ramp, so, ex = lx.Beast, lx.ramp, lx.so, lx.ex
COAT, COATDK, COATLT = "#574F46", "#3C362F", "#6E655A"
ORANGE, ORANGEDK, ORANGELT = "#F07F28", "#C45A14", "#FB9A3E"
BONE, BONEDK, INK, TONGUE, GULLET, WHITE = "#DAD6D0", "#A8A29B", "#171517", "#EE8C86", "#7E2A26", "#EEF0F2"

FORE = {"R": (0.088, -0.09, 0.0), "L": (0.09, -0.245, 0.0)}
HIND = {"R": (0.088, 0.262, 0.0), "L": (0.088, 0.15, 0.0)}


# ==== the pair's helpers =====================================================================================================
def leg(b, name, bone, joints, radii, colour):
    """A leg at each side's own places: joints(side) from the shoulder or the hip down to the ankle."""
    b.each(name, lambda s: tube(joints(s), radii, seg=18, per=6), colour, bone)


def ring_cuff(b, name, at, r, high, bone, rings=2):
    """Smooth rings of bone round an ankle, one on another: at(side) is the middle of the lowest and the way they stack."""
    for i in range(rings):
        def make(s, i=i):
            c, d = at(s); d = unit(*d); c = np.array(c, float) + d * high * i * 1.02; a = np.linspace(0, 2 * math.pi, 28, endpoint=False); x = unit(*np.cross((0, 1, 0), d)); y = np.cross(d, x)
            P = [(0.6, -0.5), (0.86, -0.47), (0.97, -0.3), (1.0, 0.0), (0.97, 0.3), (0.86, 0.47), (0.6, 0.5)]
            return lx.ex.solid(np.array([c + d * h * high + np.outer(np.cos(a), x) * r * q + np.outer(np.sin(a), y) * r * q for q, h in P]))
        b.each(f"{name}{i}", make, BONE, bone, fuse=False, surface="shell")


def hound_paw(b, name, at, r, bone, colour, claw=None, toes=3):
    """A low paw of round toes, with short claws if it has them."""
    b.each(name, lambda s: ell(np.array(at[s]) + (0, 0.012 * r / 0.04, r * 0.62), (r * 0.95, r * 1.05, r * 0.62)), colour, bone)
    for i in range(toes):
        q = (i - (toes - 1) / 2) / max((toes - 1) / 2, 1)
        b.each(f"{name}toe{i}", lambda s: ell(np.array(at[s]) + (q * r * 0.72, -r * (1.02 - 0.18 * q * q), r * 0.42), (r * 0.42, r * 0.62, r * 0.42), rot=(0, 0, 10 * q)), colour, bone)
        if claw:
            def nail(s):
                o = np.array(at[s]) + (q * r * 0.8, -r * (1.55 - 0.2 * q * q), r * 0.4); return outward(tube([o, o + (q * r * 0.05, -r * 0.32, -r * 0.05), o + (q * r * 0.1, -r * 0.6, -r * 0.3)], [r * 0.2, r * 0.17, r * 0.02], seg=8, per=3))
            b.each(f"{name}claw{i}", nail, claw, bone, fuse=False, surface="shell")


def ribs(b, tree, rows, r, reach, lean=0.0, axis=0.33):
    """Bones laid over the back: each from the spine down the flank to a point, half sunk in the coat. rows: (y at the spine)."""
    for i, y in enumerate(rows):
        for s in (1, -1):
            P = []
            for a in np.linspace(4, reach, 11):
                q = math.radians(a) * s; d = np.array([math.sin(q), 0, math.cos(q)]); c = np.array([0, y + lean * (a / reach) ** 1.6, axis]); h = tree.ray_cast(tuple(c + d * 0.4), tuple(-d)); P.append(np.array(h[0]) + np.array(h[1]) * r * 0.15)
            b.add(f"rib{i}{s}", outward(tube(P, np.interp(np.linspace(0, 1, 11), [0, 0.12, 0.4, 0.75, 1], [0.35, 0.85, 1, 0.75, 0.08]) * r, seg=12, per=3)), BONE, "body", fuse=False, surface="shell")


# ==== Houndoom ===============================================================================================================
def add_body(b):
    b.add("chest", ell((0, -0.085, 0.315), (0.088, 0.112, 0.1), rot=(14, 0, 0)), COAT, "body")
    b.add("trunk", ell((0, 0.05, 0.33), (0.074, 0.165, 0.075), rot=(6, 0, 0)), COAT, "body")
    b.add("rump", ell((0, 0.17, 0.322), (0.074, 0.085, 0.075)), COAT, "body")
    b.add("neck", tube([(0, -0.09, 0.36), (0, -0.135, 0.44), (0, -0.15, 0.52), (0, -0.155, 0.57)], [0.082, 0.056, 0.05, 0.052]), COAT, "head")
    b.each("shoulder", lambda s: ell((0.066, -0.095, 0.3), (0.043, 0.066, 0.085), rot=(12, 0, 0)), COAT, "leg{s}")
    leg(b, "fore", "leg{s}", lambda s: [(0.07, -0.1, 0.28), (0.082, -0.1 + 0.45 * (FORE[s][1] + 0.1), 0.19), (FORE[s][0], FORE[s][1] + 0.022, 0.1), (FORE[s][0], FORE[s][1] + 0.008, 0.035)], [0.05, 0.031, 0.0225, 0.022], COAT)
    b.each("thigh", lambda s: ell((0.064, 0.175 + 0.2 * (HIND[s][1] - 0.2), 0.275), (0.045, 0.076, 0.094), rot=(-20, 0, 0)), COAT, "hind{s}")
    leg(b, "hind", "hind{s}", lambda s: [(0.074, 0.16 + 0.3 * (HIND[s][1] - 0.2), 0.245), (0.083, HIND[s][1] - 0.03, 0.18), (0.088, HIND[s][1] + 0.03, 0.125), (0.088, HIND[s][1] + 0.014, 0.075), (0.088, HIND[s][1] + 0.006, 0.035)], [0.052, 0.032, 0.0235, 0.0215, 0.022], COAT)
    hound_paw(b, "forepaw", FORE, 0.034, "leg{s}", COAT, claw=BONE); hound_paw(b, "hindpaw", HIND, 0.032, "hind{s}", COAT, claw=BONE)
    ring_cuff(b, "forecuff", lambda s: ((FORE[s][0], FORE[s][1] + 0.012, 0.062), (0, 0.16 if s == "L" else 0.05, 1)), 0.0375, 0.026, "leg{s}")
    ring_cuff(b, "hindcuff", lambda s: ((0.088, HIND[s][1] + 0.01, 0.062), (0, 0.08, 1)), 0.0355, 0.025, "hind{s}")
    belly = lambda P: np.interp(P[:, 1], [-0.2, -0.1, 0.0, 0.08, 0.2], [0.236, 0.242, 0.268, 0.288, 0.284])
    b.paint(lambda P: 0.5 * smoothstep(0.33, 0.44, P[:, 2]) * (P[:, 2] < 0.6), COATLT); b.paint(lambda P: 0.5 * smoothstep(0.16, 0.05, P[:, 2]), COATDK)
    b.paint(lambda P: inside(P[:, 2] - belly(P), 0.0035) * inside(np.abs(P[:, 0]) - 0.058, 0.003) * inside(np.abs(P[:, 1] - 0.0) - 0.175, 0.004), ORANGE, on=["chest", "trunk", "rump"])


def add_head(b, horn):
    b.look((0, -0.15, 0.5), yaw=-20, pitch=4, size=1.14)
    b.add("skull", ell((0, -0.168, 0.578), (0.055, 0.07, 0.055)), COAT, "head")
    b.add("cheek", ell((0.026, -0.19, 0.55), (0.034, 0.046, 0.034)), COAT, "head", mirror=True)
    b.add("brow", ell((0.027, -0.193, 0.597), (0.029, 0.034, 0.031), rot=(0, 0, 20)), COAT, "head", mirror=True)
    b.add("muzzle", tube([(0, -0.195, 0.572), (0, -0.243, 0.562), (0, -0.287, 0.554), (0, -0.316, 0.55)], [0.042, 0.035, 0.0285, 0.0225]), ORANGE, "head")
    b.add("jaw", tube([(0, -0.185, 0.532), (0, -0.22, 0.49), (0, -0.248, 0.447), (0, -0.259, 0.425)], [0.034, 0.0275, 0.021, 0.0155]), ORANGE, "head")
    # orange over the muzzle, the corner of the mouth and up between the eyes
    def mask(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; up = np.interp(z, [0.575, 0.6, 0.625, 0.64], [0.03, 0.013, 0.0095, 0.002])
        return np.maximum(inside(y + 0.222 + 0.35 * np.clip(0.555 - z, 0, 1), 0.0035) * inside(z - 0.585, 0.0035), inside(x - up, 0.0035) * (y < -0.18) * inside(z - 0.638, 0.003) * (z > 0.57))
    b.paint(lambda P: (P[:, 1] < -0.13) * (P[:, 2] > 0.5) * (1 - mask(P)), COAT, on=["muzzle", "skull", "cheek", "brow"]); b.paint(mask, ORANGE)
    b.paint(lambda P: 0.7 * mask(P) * smoothstep(0.555, 0.59, P[:, 2]), ORANGELT)
    b.add("nose", ell((0, -0.334, 0.562), (0.0165, 0.014, 0.0135)), INK, "head", fuse=False, surface="skin")
    TG = [(0, -0.2, 0.522), (0, -0.236, 0.498), (0.002, -0.266, 0.462), (0.004, -0.275, 0.428)]
    b.add("gullet", ell((0, -0.21, 0.522), (0.031, 0.031, 0.032), rot=(35, 0, 0)), GULLET, "head", fuse=False, surface="skin")
    V, F = tube(TG, [0.021, 0.023, 0.0215, 0.013], seg=16, per=6); c = spline(TG, n=60)
    near = c[np.argmin(((V[:, None] - c[None]) ** 2).sum(2), 1)]; n = unit(0, -0.6, 0.8); d = (V - near) @ n; b.add("tongue", outward((V - np.outer(d * 0.62, n), F)), TONGUE, "head", fuse=False, surface="skin")
    for nm, p, q in (("fangu", (0.0185, -0.296, 0.539), (0.019, -0.3, 0.514)), ("fangl", (0.0165, -0.246, 0.452), (0.018, -0.256, 0.478))):
        b.add(nm, outward(tube([p, tuple((np.array(p) + q) / 2), q], [0.0068, 0.005, 0.0008], seg=8, per=2)), WHITE, "head", fuse=False, mirror=True, surface="shell")
    H = np.array([(0.032, -0.15, 0.615), (0.062, -0.14, 0.652), (0.105, -0.12, 0.668), (0.146, -0.1, 0.643), (0.157, -0.098, 0.595), (0.137, -0.118, 0.556), (0.118, -0.135, 0.545)]); H = H[0] + (H - H[0]) * horn
    b.add("horn", outward(tube(H, np.array([0.024, 0.0265, 0.0255, 0.0215, 0.0155, 0.008, 0.001]) * (0.35 + 0.65 * horn), seg=16, per=7)), BONE, "head", fuse=False, mirror=True, surface="shell")
    b.ahead()


def add_bones(b, tree):
    ribs(b, tree, (-0.015, 0.06, 0.132), 0.0155, 92, lean=0.03)
    for s in (1, -1):
        P = [(0.012 * s, -0.045, 0.452), (0.062 * s, -0.062, 0.452), (0.093 * s, -0.115, 0.425), (0.088 * s, -0.172, 0.385), (0.056 * s, -0.212, 0.352), (0.036 * s, -0.222, 0.334)]
        b.add(f"collar{s}", outward(tube(P, [0.004, 0.0165, 0.0215, 0.0185, 0.0105, 0.001], seg=14, per=6)), BONE, "body", fuse=False, surface="shell")
    h = tree.ray_cast((0, -1, 0.352), (0, 1, 0)); p = np.array(h[0])
    b.add("skullet", ell(p + (0, -0.006, 0), (0.026, 0.015, 0.032), rot=(-14, 0, 0)), BONE, "body", fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"socket{s}", ell(p + (0.0095 * s, -0.0165, -0.002), (0.0078, 0.0055, 0.011), rot=(-14, 0, -16 * s), sub=3), INK, "body", fuse=False)


def add_tail(b):
    T = [(0, 0.225, 0.35), (0.03, 0.3, 0.345), (0.09, 0.38, 0.37), (0.135, 0.415, 0.435), (0.13, 0.39, 0.505), (0.085, 0.325, 0.54), (0.04, 0.262, 0.53)]
    b.add("tail", outward(tube(T, [0.017, 0.0125, 0.0112, 0.0108, 0.0105, 0.0102, 0.0095], seg=12, per=8)), COAT, "tail", fuse=False)
    e = np.array(T[-1]); d = unit(-0.5, -0.72, -0.5); n = unit(0.55, -0.8, 0.12); n = unit(*(n - d * (n @ d))); w = np.cross(n, d)
    b.add("arrow", hull([e + d * 0.085, e - d * 0.018 + w * 0.041, e - d * 0.018 - w * 0.041, e + d * 0.012 + n * 0.014, e + d * 0.012 - n * 0.014]), COAT, "tail", fuse=False)


EYE = [(-1.0, -0.5), (-0.35, 0.02), (0.3, 0.45), (1.0, 0.95), (0.93, 0.1), (0.5, -0.6), (-0.1, -0.85), (-0.65, -0.82)]


def hound_eyes(b, tree, p, n, half, outline, layers, brow, rim=1.18, thin=0.58):
    """excavabbit's eyes_of for a narrow head: its layers at thin of their heights, or the far eye stands off the cheek."""
    a, h = half; E = [so.Face(tree, p, n, s) for s in (1, -1)]
    for f in E:
        f.at = (lambda u, v, l, at=f.at: at(u, v, np.asarray(l) * thin))
    smooth = lambda O, g=1.0: [(u * a * g, v * h * g) for u, v in spline([(*q, 0) for q in O], per=4, closed=True)[:, :2]]
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            L = [(smooth(outline, rim), INK, None, 0.003)]; own = [(u * 0.985, v * 0.985) for u, v in smooth(outline)]
            for j, (O, c) in enumerate(layers):
                q = smooth(O) if O is not None else smooth(outline)
                if O is not None:
                    q = ex.within([(-u, v) for u, v in q] if i and c == "#FFFFFF" else q, own)
                L.append((q, c, None, 0.0046 + 0.0016 * j))
            so.eye(b, f, "eye" + sd, state, L, half, INK, brow=brow, line=0.34, fine=0.007)
    ex.states(b, lay)


def houndoom(src, out, horn=1.0):
    k = Kit(src, coat="fur"); b = Beast(k)
    add_body(b); add_head(b, horn); tree = b.skin(0.0062); add_bones(b, tree); add_tail(b)
    b.build(voxel=0.0062, smooth=4, band=0.005, wband=0.03)
    b.again(); tree = b.skin_of(); hound_eyes(b, tree, (0.05, -0.208, 0.595), unit(0.8, -0.59, 0.1), (0.022, 0.017), EYE, [(None, WHITE), (so.oval(0.46, 0.66, (0.04, -0.14), n=22), "#D8202E"), (so.oval(0.2, 0.34, (0.0, -0.14), n=14), INK), (so.oval(0.1, 0.14, (-0.16, 0.16), n=10), "#FFFFFF")], (0.05, 0.55)); b.ahead()
    k.export(out)


def _skin_of(b):
    """The finished body as the head sees it, straight ahead."""
    from mathutils.bvhtree import BVHTree
    P, F, _ = b.k.surfaces[b.k.name]; return BVHTree.FromPolygons(b.back(P).tolist(), F)


Beast.skin_of = _skin_of

if __name__ == "__main__":
    houndoom(*args())
