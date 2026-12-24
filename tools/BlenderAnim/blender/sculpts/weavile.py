# Weavile sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/weavile.py -- <the export's Weavile.glb> <out.glb>
#
# From the 3D picture: a small lean weasel of a thief under a great head. A crown of five points rises off the brow into a
# red fan nearly as wide as the creature is tall, pleated by four dark folds; a red feather hangs out of each cheek; white
# eyes with red irises glare round a gold drop on the forehead, a fang shows at one side of a smirk; a red ruff under the
# chin over a narrow waist. It crouches on bent thin legs, one arm low before it and the other up behind, each ending in a
# torn white glove of three long claws; two red feathers for a tail.
#
# The head's frame, the locks and the way the eyes are laid are kadabra.py's and machop.py's; weavilef.py calls weavile().
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, sheet, lathe, polygon, srgb, inside, smoothstep, unit, tri, spline, outward, sibling, args

K = sibling("kadabra")
put, ball, lay_look, steady, surface_of, Turned, lock, drawn, on_round = K.put, K.ball, K.lay_look, K.steady, K.surface_of, K.Turned, K.lock, K.drawn, K.r.on_round

SLATE, SLATEDK, SLATELT = "#477592", "#33566E", "#5F94B4"
RED, REDDK, FOLD, WHITE, GOLD, GOLDLT, INK = "#BC1043", "#980E38", "#6E0A28", "#D9DBDF", "#EFA81E", "#FFD968", "#16202A"
VOXEL, SMOOTH = 0.0074, 4

H, HR = np.array([0, -0.082, 0.64]), np.array([0.172, 0.146, 0.13])
YAW, NOD, NECK = 8.0, 0.0, np.array([0, -0.02, 0.62])
# each side's joints, written on +X: the left arm low before it, the right one up and back
JOINTS = {1: dict(S=(0.078, 0.0, 0.468), E=(0.232, 0.07, 0.424), W=(0.35, -0.005, 0.415), D=(0.72, -0.6, 0.12), N=(-0.05, 0.1, 1.0), hip=(0.062, 0.03, 0.325), knee=(0.186, -0.05, 0.245), ankle=(0.196, 0.055, 0.075), yaw=36),
          -1: dict(S=(0.078, -0.01, 0.462), E=(0.222, 0.03, 0.396), W=(0.33, -0.095, 0.352), D=(0.5, -0.75, -0.45), N=(0.45, -0.2, 0.87), hip=(0.062, 0.015, 0.325), knee=(0.178, -0.11, 0.25), ankle=(0.184, -0.03, 0.075), yaw=24)}


def add_body(k):
    k.add("trunk", tube([(0, -0.03, 0.475), (0, -0.012, 0.42), (0, 0.014, 0.36), (0, 0.03, 0.315)], [0.076, 0.082, 0.076, 0.082]), SLATE, "body")
    k.add("hips", ell((0, 0.028, 0.315), (0.095, 0.082, 0.058)), SLATE, "body")
    k.add("neck", tube([(0, -0.03, 0.46), (0, -0.045, 0.58)], [0.066, 0.075]), SLATE, "head")
    # the ruff: a thick red bib under the chin, deeper before, with a fold each side of its middle
    V, F = lathe((0, 0, 0), (0, 0, 1), [(0, 0.502), (0.08, 0.502), (0.106, 0.492), (0.127, 0.466), (0.143, 0.436), (0.151, 0.41), (0.149, 0.398), (0.138, 0.391), (0, 0.396)], seg=48)
    V[:, 2] -= 0.026 * np.clip(-V[:, 1] / 0.13, -0.6, 1) * np.clip((0.49 - V[:, 2]) / 0.06, 0, 1); V = V * (1, 0.86, 1) + (0, -0.042, 0.004)
    k.add("ruff", outward((V, F)), RED, "body", fuse=False, surface="fur")
    for a in (-0.42, 0.42):
        P = [(0.146 * f * math.sin(a), -0.042 - 0.126 * f * math.cos(a), z) for f, z in ((0.78, 0.478), (0.93, 0.449), (1.04, 0.414), (1.075, 0.382))]
        k.add(f"rufffold{a > 0}", outward(tube(P, [0.002, 0.0038, 0.0038, 0.002], seg=8, per=5)), FOLD, "body", fuse=False)
    # the tail: two feathers thrown out behind to one side
    for i, (L, w) in enumerate((([(0.0, 0.07, 0.335), (0.09, 0.15, 0.32), (0.19, 0.235, 0.29), (0.3, 0.325, 0.235)], [0.012, 0.044, 0.046, 0.002]), ([(0.0, 0.07, 0.345), (0.07, 0.135, 0.375), (0.145, 0.2, 0.42), (0.225, 0.268, 0.48)], [0.012, 0.034, 0.033, 0.002]))):
        k.add(f"tail{i}", lock(L, w, [0.01, 0.017, 0.014, 0.003], (0.6, -0.78, 0.2)), RED if i == 0 else REDDK, "tail", fuse=False, surface="fur")


def add_legs(k):
    for s, J in JOINTS.items():
        hip, kn, an = (np.array(J[n]) for n in ("hip", "knee", "ankle"))
        put(k, s, "thigh", tube([hip, (hip + kn) / 2 + (0.0, -0.006, 0.004), kn], [0.064, 0.055, 0.04]), SLATE, "leg{s}")
        put(k, s, "shin", tube([kn, (kn + an) / 2 + (0.0, 0.016, 0), an, an + (0, 0, -0.03)], [0.038, 0.036, 0.029, 0.031]), SLATE, "leg{s}")
        q = math.radians(J["yaw"]); f = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); c = np.array([an[0], an[1], 0.0])
        put(k, s, "foot", ball(c + f * 0.034 + (0, 0, 0.031), (0.046, 0.066, 0.031), e, (0, 0, 1)), SLATE, "leg{s}")
        for i, t in enumerate((-1, 0, 1)):
            d = unit(*(f + e * t * 0.36)); p = c + e * t * 0.03 + f * (0.078 - 0.012 * abs(t)) + (0, 0, 0.026)
            put(k, s, f"claw{i}", outward(tube([p - d * 0.012, p + d * 0.022 + (0, 0, 0.004), p + d * 0.052 - (0, 0, 0.004), p + d * 0.078 - (0, 0, 0.022)], [0.0165, 0.0165, 0.012, 0.0015], seg=12, per=5)), WHITE, "leg{s}", fuse=False, surface="shell")


def add_arms(k):
    for s, J in JOINTS.items():
        S, E, W, D, N = (np.array(J[n], float) for n in "SEWDN"); m = np.array([s, 1, 1.0])
        put(k, s, "arm", tube([S, S * 0.5 + E * 0.5 + (0, 0, 0.004), E, E * 0.5 + W * 0.5, W], [0.044, 0.036, 0.033, 0.035, 0.036]), SLATE, "arm{s}")
        d = unit(*D); x = unit(*np.cross(d, N)); z = np.cross(x, d); C = W + d * 0.034
        put(k, s, "palm", ball(C, (0.05, 0.056, 0.036), x, z), WHITE, "arm{s}")
        # three long claws spread from the glove, bent over toward the palm, and a short one for a thumb
        for i, (t, L) in enumerate(((-1, 0.135), (0, 0.152), (1, 0.138))):
            b = C + x * t * 0.029 + d * 0.028; e = unit(*(d + x * t * 0.5))
            put(k, s, f"finger{i}", outward(tube([b, b + e * L * 0.42 + z * 0.01, b + e * L * 0.78 - z * 0.004, b + e * L * 1.04 - z * 0.04], [0.024, 0.0225, 0.0165, 0.0015], seg=12, per=6)), WHITE, "arm{s}", fuse=False)
        b = C - x * 0.036; e = unit(*(d * 0.7 - x * 0.8 - z * 0.3)); put(k, s, "thumb", outward(tube([b, b + e * 0.04, b + e * 0.078 + d * 0.014 - z * 0.012], [0.02, 0.017, 0.0015], seg=12, per=5)), WHITE, "arm{s}", fuse=False)
        # the glove's torn edge runs up the forearm in points
        a, w = unit(*(W - E)) * m, W * m; u = unit(*np.cross(a, (0.2, 0.3, 1.0))); v = np.cross(a, u)
        def torn(P, a=a, w=w, u=u, v=v):
            q = P - w; g = np.arctan2(q @ v, q @ u)
            return inside(-(q @ a) - 0.022 - 0.024 * tri(g * 5 / (2 * math.pi)), 0.004) * (np.linalg.norm(q - np.outer(q @ a, a), axis=1) < 0.08)
        k.paint(torn, WHITE, on=["arm" + ("R" if s > 0 else "L")])


FANC, FANR, OPEN, TILT = np.array([0, 0.02, 0.6]), 0.465, 63.0, 14.0
FOLDS = (-49.0, -16.0, 17.0, 49.0)


def fan_at(a, q):
    """The fan: a its angle from upright (degrees), q 0..1 from its root to its rim: five panes, each bowed between its folds."""
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float)); edges = np.array([-OPEN, *FOLDS, OPEN]); i = np.clip(np.searchsorted(edges, a) - 1, 0, 4)
    t = (a - edges[i]) / (edges[i + 1] - edges[i]); w = np.radians(a); r = FANR * q * (1 + 0.022 * np.sin(math.pi * t) - 0.07 * (np.abs(a) / OPEN) ** 2)
    l = math.radians(TILT); up, deep = np.array([0, math.sin(l), math.cos(l)]), np.array([0, -math.cos(l), math.sin(l)])
    bow = (0.02 * np.sin(math.pi * t) + 0.03 * np.sin(w) ** 2) * q
    return FANC + (r * np.sin(w))[..., None] * np.array([1.0, 0, 0]) + (r * np.cos(w))[..., None] * up + bow[..., None] * deep


def add_fan(t):
    t.add("fan", outward(sheet(lambda u, v: fan_at(-OPEN + 2 * OPEN * u, 0.16 + 0.84 * v), 81, 13, 0.017)), RED, fuse=False, surface="fur")
    for i, a in enumerate(FOLDS):
        P = fan_at(np.full(9, a), np.linspace(0.3, 0.992, 9)); t.add(f"fold{i}", outward(tube(P, np.full(9, 0.0109), seg=8, per=2)), FOLD, fuse=False, surface="fur")


FEATHER = [(0.13, -0.005, 0.625), (0.205, 0.012, 0.606), (0.285, 0.026, 0.574), (0.352, 0.036, 0.536), (0.386, 0.04, 0.51)]
FWIDE = [0.022, 0.058, 0.066, 0.036, 0.002]


def ears(t, share=1.0):
    """The red feather out of each cheek; share: how much of his length and depth hers keeps (weavilef.py)."""
    P0 = np.array(FEATHER[0]); L = [P0 + (np.array(p) - P0) * share for p in FEATHER]
    t.add("earfeather", lock(L, [w * share for w in FWIDE], [0.012, 0.016, 0.0145, 0.01, 0.003], (0.15, -0.95, 0.25)), RED, mirror=True, fuse=False, surface="fur")
    f = unit(0.15, -0.95, 0.25); t.add("earrib", outward(tube([p + f * d for p, d in zip(L[1:], (0.0145, 0.0125, 0.008, 0.001))], [0.003, 0.0044, 0.0038, 0.0012], seg=8, per=5)), FOLD, mirror=True, fuse=False, surface="fur")


def add_head(k, plume):
    t = Turned(k, NECK, YAW, NOD)
    t.add("head", ell(H, HR), SLATE)
    t.add("jaw", ell((0, -0.118, 0.565), (0.118, 0.1, 0.074)), SLATE)
    t.add("nose", ell((0, -0.2, 0.578), (0.05, 0.036, 0.034)), SLATE)
    # the crown: five points that rise off the brow before the fan
    t.add("crown0", blade([(0, -0.135, 0.71), (0, -0.112, 0.79), (0, -0.09, 0.85), (0, -0.082, 0.884)], [0.075, 0.05, 0.02, 0.003], (0, 1, 0), 0.5), SLATE)
    t.add("crown1", blade([(0.085, -0.115, 0.69), (0.118, -0.088, 0.755), (0.146, -0.068, 0.81), (0.16, -0.06, 0.838)], [0.072, 0.047, 0.02, 0.003], (0.2, 1, 0), 0.5), SLATE, mirror=True)
    t.add("crown2", blade([(0.125, -0.06, 0.65), (0.175, -0.045, 0.69), (0.218, -0.035, 0.728), (0.243, -0.03, 0.75)], [0.066, 0.042, 0.018, 0.003], (0.35, 1, 0), 0.5), SLATE, mirror=True)
    t.add("jowl", blade([(0.115, -0.07, 0.58), (0.158, -0.052, 0.568), (0.196, -0.04, 0.55)], [0.05, 0.028, 0.003], (0.35, 1, 0), 0.6), SLATE, mirror=True)
    add_fan(t)
    plume(t)
    return t


def add_marks(k, t, tree):
    face = lambda a, z: on_round(H, HR * (1.0, 1.15, 1.0), a, z)
    stroke = lambda name, L, half, colour, d, **kw: drawn(k, tree, name, t.at(np.array(L, float)), half, colour, "head", o=t.to(d), **kw)
    # the gold drop on the brow, three strokes over it
    p = np.array([0, -0.213, 0.662]); h = tree.ray_cast(K.Vector(t.at(p + (0, -0.2, 0.03))), K.Vector(t.to(unit(0, 1, -0.15)))); g = np.array(h[0]); up = unit(*t.to((0, 0.28, 1.0)))
    k.add("gem", outward(ball(g, (0.027, 0.0165, 0.036), t.to((1, 0, 0)), up)), GOLD, "head", fuse=False, surface="shell")
    k.add("glint", outward(ball(g + np.array(h[1]) * 0.0125 + up * 0.008, (0.0125, 0.0065, 0.017), t.to((1, 0, 0)), up, sub=3)), GOLDLT, "head", fuse=False, surface="shell")
    for i, (x0, x1, z0, z1) in enumerate(((0.0, 0.0, 0.704, 0.744), (0.025, 0.043, 0.697, 0.726), (-0.025, -0.043, 0.697, 0.726))):
        stroke(f"ray{i}", [(x0, -0.24, z0), ((x0 + x1) / 2, -0.24, (z0 + z1) / 2), (x1, -0.24, z1)], [0.0045, 0.0042, 0.001], INK, (0, 1, 0))
    # the nose, the smirk with its fang on the side the game's camera sees
    stroke("nosetip", [(-0.008, -0.3, 0.586), (0, -0.3, 0.584), (0.008, -0.3, 0.586)], [0.003, 0.0055, 0.003], INK, (0, 1, 0))
    stroke("smirk", [(-0.062, -0.28, 0.551), (-0.03, -0.28, 0.541), (0.0, -0.28, 0.538), (0.034, -0.28, 0.541), (0.07, -0.28, 0.556)], [0.001, 0.0034, 0.0036, 0.0036, 0.001], INK, (0, 1, 0))
    q = tree.ray_cast(K.Vector(t.at((0.036, -0.4, 0.539))), K.Vector(t.to((0, 1, 0)))); q = np.array(q[0]); d = t.to(unit(0.1, -0.1, -1))
    k.add("fang", outward(tube([q - d * 0.004, q + d * 0.01 + t.to((0, -0.004, 0)), q + d * 0.021], [0.0088, 0.0068, 0.001], seg=10, per=4)), "#F2F2EE", "head", fuse=False, surface="shell")
    # two lashes at each eye's outer corner
    for s in (1, -1):
        for i, (z0, z1, x1) in enumerate(((0.632, 0.647, 0.168), (0.615, 0.619, 0.172))):
            stroke(f"lash{s}{i}", [(s * 0.142, -0.22, z0), (s * (0.142 + x1) / 2, -0.2, (z0 + z1) / 2), (s * x1, -0.19, z1)], [0.0045, 0.004, 0.001], INK, (-0.5 * s, 0.85, 0))


# the eye: a lid as straight as a blade down to the nose, round below
GLARE = [(-1.0, -0.1), (-0.3, 0.26), (0.4, 0.64)] + [tuple(p[:2]) for p in spline([(1.0, 0.98, 0), (0.98, 0.3, 0), (0.76, -0.4, 0), (0.28, -0.86, 0), (-0.3, -0.9, 0), (-0.8, -0.56, 0), (-1.0, -0.1, 0)], per=4)[:-1]]


def eye(u, v):
    c = np.tile(srgb("#F4F5F6"), (len(u), 1)); x, y = u + 0.06, v + 0.1
    for d, col, e in ((np.hypot(x / 0.46, y / 0.66) - 1, "#7A0C26", 0.06), (np.hypot(x / 0.39, y / 0.57) - 1, "#D21C44", 0.06), (np.hypot(x / 0.12, y / 0.44) - 1, INK, 0.12), (np.hypot((x + 0.17) / 0.1, (y - 0.24) / 0.13) - 1, "#FFFFFF", 0.15), (-(v - 0.42 - 0.54 * u + 0.17), INK, 0.05)):
        m = inside(d, e)[:, None]; c = c * (1 - m) + srgb(col) * m
    return c


def shades(k, t):
    t.paint(lambda P: 0.5 * np.exp(-(P[:, 0] / 0.12) ** 2 - ((P[:, 2] - 0.7) / 0.05) ** 2) * (P[:, 1] < -0.06), SLATELT, on=["head", "crown"])
    t.paint(lambda P: 0.55 * smoothstep(-0.05, 0.03, P[:, 1]), SLATEDK, on=["head", "crown", "jowl"])
    k.paint(lambda P: 0.45 * smoothstep(0.13, 0.03, P[:, 2]), SLATEDK, on=["shin", "foot"])
    k.paint(lambda P: 0.4 * np.exp(-(P[:, 0] / 0.05) ** 2) * (P[:, 1] < 0) * (P[:, 2] < 0.42), SLATELT, on=["trunk", "hips"])


def weavile(src, out, plume=ears):
    k = Kit(src, coat="fur")
    add_body(k)
    t = add_head(k, plume)
    tree = surface_of(k, VOXEL, SMOOTH)
    add_marks(k, t, tree)
    add_legs(k)
    shades(k, t)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.007, wband=0.028)
    E = []
    for s in (1, -1):
        p = np.array([s * 0.098, -0.2, 0.61]); n = unit(0.42 * s, -0.9, 0.06)
        E.append((steady(k, t.at(p), t.to(n), up=t.to((0, 0, 1)), reach=0.0024), t.to(n)))
    k.eye_states(lambda state: lay_look(k, state, E, (0.05, 0.044), GLARE, eye, SLATE, rim=0.0052, line=0.15, cut=(0.22, 0.42), up=t.to((0, 0, 1)), closed=INK))
    # the arms are a mesh of their own, made after the eyes
    add_arms(k)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.007, wband=0.028, name="arms")
    k.export(out)


if __name__ == "__main__":
    weavile(*args())
