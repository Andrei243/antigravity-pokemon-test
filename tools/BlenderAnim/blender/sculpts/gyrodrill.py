# Gyrodrill (No. 2237 of our own, grown from Hitmontop) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gyrodrill.py -- <the export's Gyrodrill.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2237-Gyrodrill.jpg): Hitmontop grown up and stood on its feet: a
# squat wrestler in ochre with a pale chest, an underjaw with two tusks, clawed fists in patterned bracers, bent legs on
# clawed feet; the point it span on is a great spiral drill set in a helmet; the brim it span in is a wheel of armour,
# brown blocks and red panels, that hangs tilted about its waist; and the tail, once a cord with a ball, is as thick as
# its leg, banded dark and pale, with a head of flint.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, loop, lathe, axes, srgb, inside, unit, spline, on_ell, outward, polygon, sibling, args

Bird = sibling("glacirune").Bird
cutout = sibling("totemsight").cutout
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick, banded = sibling("kirinine").lick, sibling("orbweavix").banded

SKIN, SKIN2, PALE, PALE2 = "#C38E45", "#A87434", "#D3B878", "#B99C5C"
DRILL, DRILL2, HELM, HELM2 = "#875E45", "#A67C5D", "#9A775A", "#7C5C44"
BLOCK, PANEL, PANEL2, UNDER = "#8F6A50", "#A8503A", "#BC6448", "#4A382D"
BAND, BAND2, CLAW, FLINT, TUSK, INK = "#4C463A", "#AD9C66", "#77706C", "#8E8C8A", "#EFE8D6", "#241A14"

H, HR = np.array([0, -0.108, 0.698]), np.array([0.097, 0.092, 0.092])                 # the head
AXIS = unit(0, -0.36, 1.0)                                                             # the drill's line, leaning the way it looks
CROWN = np.array([0, -0.094, 0.764])
WHEEL, TILT = np.array([0, 0.012, 0.372]), unit(0, -0.17, 1.0)                        # the wheel's middle and its axis


def add_body(b):
    b.add("chest", ell((0, 0.0, 0.565), (0.158, 0.115, 0.112)), SKIN, "body")
    b.add("hump", ell((0, 0.035, 0.635), (0.142, 0.098, 0.088)), SKIN, "body")
    b.add("pec", ell((0.066, -0.084, 0.572), (0.07, 0.05, 0.05), rot=(0, -8, 0)), SKIN, "body", mirror=True)
    b.add("waist", ell((0, 0.002, 0.44), (0.128, 0.102, 0.115)), SKIN, "body")
    b.add("hips", ell((0, 0.012, 0.32), (0.135, 0.108, 0.075)), SKIN, "body")
    b.paint(lambda P: inside(np.hypot(P[:, 0] / np.interp(P[:, 2], [0.36, 0.46, 0.56, 0.63], [0.095, 0.095, 0.128, 0.125]), np.clip(P[:, 2] - 0.565, 0, 1) / 0.07) - 1, 0.04) * (P[:, 1] < -0.035) * (P[:, 2] > 0.35), PALE, on=["chest", "pec", "waist"])
    # the red plate over the belly, standing up out of the wheel, and the flap under it
    def front(q, d):
        return np.array([q[0], -0.094 - d - 0.12 * (0.47 - q[1]) + 1.6 * q[0] ** 2 * 0, q[1]])
    O, I = [(-0.088, 0.385), (0.088, 0.385), (0.052, 0.486), (-0.052, 0.486)], [(-0.048, 0.4), (0.048, 0.4), (0.028, 0.452), (-0.028, 0.452)]
    b.add("buckle", hull([front(q, -0.02) for q in O] + [front((q[0] * 0.92, 0.436 + (q[1] - 0.436) * 0.9), 0.014) for q in O], merge=2), PANEL, "body", fuse=False, surface="shell")
    b.add("buckleface", hull([front(q, 0.012) for q in I] + [front((q[0] * 0.88, 0.426 + (q[1] - 0.426) * 0.86), 0.023) for q in I], merge=2), PANEL2, "body", fuse=False, surface="shell")
    b.add("flap", hull([(x, y, z) for x, z, y in ((-0.05, 0.31, -0.1), (0.05, 0.31, -0.1), (0.032, 0.238, -0.088), (-0.032, 0.238, -0.088))] + [(x, y, z) for x, z, y in ((-0.05, 0.31, -0.07), (0.05, 0.31, -0.07), (0.032, 0.238, -0.06), (-0.032, 0.238, -0.06))], merge=2), HELM2, "body", fuse=False, surface="leather")


def add_wheel(b):
    """The wheel: fourteen sections turn about, a brown block standing proud, a red panel set back, over a dark floor."""
    x, y = axes(TILT); st = dict(fuse=False, surface="shell")
    at = lambda a, r, h: WHEEL + (x * math.cos(a) + y * math.sin(a)) * r + TILT * h
    n = 14; R = 0.29
    for i in range(n):
        big = i % 2 == 0
        w = math.pi / n * (1.12 if big else 0.93); a0 = 2 * math.pi * i / n + math.pi / 2
        S = [(R, -0.02), (R, 0.018), (R - 0.03, 0.047), (R - 0.095, 0.05), (R - 0.095, -0.03), (R - 0.045, -0.046)] if big else [(R - 0.012, -0.018), (R - 0.012, 0.015), (R - 0.038, 0.038), (R - 0.09, 0.041), (R - 0.09, -0.026), (R - 0.05, -0.038)]
        b.add(f"wheel{i}", hull([at(a0 + w * f, r, h) for f in (-1, -0.34, 0.34, 1) for r, h in S], merge=9), BLOCK if big else (PANEL, PANEL2)[(i // 2) % 2], "body", **st)
        if big:                                                                          # two notches cut in each block
            for s in (-1, 1):
                q = a0 + s * w * 0.27; e = 0.013
                b.add(f"notch{i}{s}", hull([at(q + g * e, r, h + u) for g in (-1, 1) for r, h in ((R - 0.012, 0.034), (R - 0.052, 0.05)) for u in (-0.004, 0.0035)], merge=1), UNDER, "body", **st)
    b.add("wheelunder", lathe(WHEEL, TILT, [(0, -0.034), (R - 0.036, -0.046), (R - 0.008, -0.026), (R - 0.02, -0.012), (0, -0.012)], seg=42), UNDER, "body", **st)
    b.add("wheellip", loop([at(2 * math.pi * i / 28, R - 0.093, 0.049) for i in range(28)], 0.0085, seg=8, per=2), DRILL2, "body", **st)


def claws(b, name, C, dirs, bone, L, r, curl, mirror=True):
    for i, (o, d) in enumerate(dirs):
        p = C + np.array(o); d = unit(*d); c = np.array(curl)
        b.add(f"{name}{i}", lick([p - d * L * 0.25, p + d * L * 0.3, p + d * L * 0.68 + c * L * 0.12, p + d * L + c * L * 0.38], [r * 0.85, r, r * 0.74, 0.0015], np.cross(d, c), 0.86), CLAW, bone, fuse=False, mirror=mirror, surface="shell")


def add_arms(b):
    S, E, W = np.array([0.196, 0.0, 0.612]), np.array([0.262, 0.02, 0.512]), np.array([0.238, -0.126, 0.498])
    b.add("shoulder", ell(S, (0.088, 0.088, 0.086)), SKIN, "arm{s}", mirror=True)
    b.add("upper", ell((S + E) / 2 + (0.008, 0.0, 0.0), (0.066, 0.07, 0.085), rot=(0, -32, 0)), SKIN, "arm{s}", mirror=True)
    b.add("fore", tube([E, (E + W) / 2 + (0.006, 0, 0), W], [0.064, 0.064, 0.05]), SKIN, "arm{s}", mirror=True)
    d = unit(*(W - E)); x, y = axes(d); L = 0.092; o = E + d * 0.05
    st = dict(fuse=False, mirror=True, surface="leather")
    b.add("bracer", lathe(o, d, [(0, 0.004), (0.066, 0.004), (0.063, L - 0.004), (0, L - 0.004)], seg=30), HELM2, "arm{s}", **st)
    for i, h in enumerate((0.0, L - 0.02)):
        b.add(f"bracerim{i}", lathe(o + d * h, d, [(0, 0), (0.069, 0.0), (0.073, 0.005), (0.072, 0.017), (0.068, 0.021), (0, 0.021)], seg=30), DRILL2, "arm{s}", **st)
    m = 18
    b.add("zigzag", loop([o + d * (0.031 if i % 2 else L - 0.029) + (x * math.cos(2 * math.pi * i / m) + y * math.sin(2 * math.pi * i / m)) * 0.066 for i in range(m)], 0.0062, seg=6, per=1), BAND2, "arm{s}", **st)
    F = W + d * 0.072 + (0.0, 0, 0.0)
    b.add("fist", ell(F, (0.058, 0.056, 0.054)), SKIN, "arm{s}", mirror=True)
    for i, dx in enumerate((-0.03, 0.002, 0.033)):
        b.add(f"knuckle{i}", ell(F + (dx, -0.034, 0.022 - 6 * dx * dx), (0.0225, 0.028, 0.0235)), SKIN, "arm{s}", mirror=True)
    claws(b, "claw", F, [((-0.034, -0.054, 0.022), (-0.35, -1, -0.25)), ((0.0, -0.06, 0.026), (-0.12, -1, -0.25)), ((0.034, -0.054, 0.02), (0.12, -1, -0.25)), ((-0.05, -0.022, -0.02), (-0.6, -0.9, -0.1))], "arm{s}", 0.07, 0.0195, (0, 0, -1))


def add_legs(b):
    K, A = np.array([0.166, -0.05, 0.196]), np.array([0.156, 0.016, 0.095])
    b.add("thigh", ell((0.118, -0.012, 0.246), (0.082, 0.094, 0.09), rot=(16, 24, 0)), SKIN, "leg{s}", mirror=True)
    b.add("knee", ell(K, (0.058, 0.056, 0.055)), SKIN, "leg{s}", mirror=True)
    b.add("shin", tube([K, (K + A) / 2 + (0.002, 0.012, 0), A], [0.054, 0.05, 0.044]), SKIN, "leg{s}", mirror=True)
    b.add("calf", ell((0.16, 0.012, 0.145), (0.044, 0.046, 0.052)), SKIN, "leg{s}", mirror=True)
    b.add("foot", ell((0.168, -0.034, 0.04), (0.058, 0.082, 0.04)), SKIN, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.036, 0.0, 0.036)):
        b.add(f"toe{i}", ell((0.17 + dx, -0.09 + 9 * dx * dx, 0.034), (0.0235, 0.03, 0.03)), SKIN, "leg{s}", mirror=True)
    claws(b, "toeclaw", np.array([0.17, -0.1, 0.034]), [((-0.038, 0.004, 0), (-0.25, -1, -0.12)), ((0, -0.006, 0), (0, -1, -0.12)), ((0.038, 0.004, 0), (0.25, -1, -0.12))], "leg{s}", 0.054, 0.0185, (0, 0, -1))
    claws(b, "spur", np.array([0.156, 0.044, 0.034]), [((0, 0, 0), (0, 1, -0.1))], "leg{s}", 0.05, 0.0165, (0, 0, -1))
    b.add("anklet", lathe((0.16, 0.001, 0.084), unit(0.03, -0.5, 1), [(0, 0), (0.054, 0.0), (0.0595, 0.004), (0.0585, 0.024), (0.053, 0.028), (0, 0.028)], seg=28), HELM, "leg{s}", fuse=False, mirror=True, surface="leather")


def add_tail(b):
    P = [(0, 0.06, 0.29), (0.045, 0.17, 0.2), (0.14, 0.27, 0.148), (0.25, 0.318, 0.19), (0.318, 0.316, 0.3), (0.338, 0.296, 0.42), (0.318, 0.274, 0.522)]
    n = 13
    cuts = np.cumsum(np.linspace(1.35, 0.65, n)); cuts /= cuts[-1]
    banded(b, "tail", "tail", P, [(0, 0.09), (0.3, 0.083), (0.55, 0.07), (0.8, 0.05), (1, 0.032)], [(c, (BAND, BAND2)[i % 2]) for i, c in enumerate(cuts)], seg=22, per=9, mirror=False)
    o = np.array(P[-1]); d = unit(-0.2, -0.24, 1.0); x, y = axes(d)
    ring = lambda h, r, t: [o + d * h + (x * math.cos(a + t) + y * math.sin(a + t)) * r for a in np.linspace(0, 2 * math.pi, 5, endpoint=False)]
    b.add("flint", hull(ring(-0.012, 0.03, 0) + ring(0.03, 0.05, 0.5) + ring(0.066, 0.034, 0.2) + [o + d * 0.152 + x * 0.006], merge=2), FLINT, "tail", fuse=False, surface="shell")


def add_head(b):
    b.add("neck", ell((0, -0.035, 0.655), (0.092, 0.08, 0.075)), SKIN, "head")
    b.add("head", ell(H, HR), SKIN, "head")
    b.add("jaw", ell((0, -0.152, 0.645), (0.086, 0.062, 0.044)), PALE, "head")
    b.add("lip", tube([(0.076, -0.17, 0.655), (0.046, -0.206, 0.67), (0, -0.217, 0.674), (-0.046, -0.206, 0.67), (-0.076, -0.17, 0.655)], [0.013, 0.0165, 0.0175, 0.0165, 0.013]), PALE, "head")
    b.add("muzzle", ell((0, -0.176, 0.697), (0.05, 0.028, 0.02)), PALE, "head")
    b.add("nose", tube([(-0.02, -0.198, 0.71), (0, -0.204, 0.713), (0.02, -0.198, 0.71)], [0.0115, 0.0135, 0.0115]), SKIN, "head")
    b.add("brow", tube([(0.012, -0.196, 0.757), (0.045, -0.192, 0.773), (0.084, -0.156, 0.791)], [0.0155, 0.0215, 0.0175]), SKIN, "head", mirror=True)
    for s in (1, -1):
        b.add(f"nostril{s}", ell((0.0115 * s, -0.214, 0.708), (0.0052, 0.0045, 0.0045), sub=2), INK, "head", fuse=False)
    b.add("mouth", outward(tube([(0.083, -0.172, 0.662), (0.05, -0.2085, 0.6845), (0, -0.2195, 0.689), (-0.05, -0.2085, 0.6845), (-0.083, -0.172, 0.662)], [0.003, 0.0058, 0.0062, 0.0058, 0.003], seg=8, per=5)), INK, "head", fuse=False)
    b.add("tusk", lick([(0.066, -0.19, 0.668), (0.0705, -0.199, 0.682), (0.073, -0.198, 0.697), (0.071, -0.194, 0.712)], [0.0135, 0.0125, 0.0085, 0.0012], (0, 1, 0), 0.9), TUSK, "head", fuse=False, mirror=True, surface="shell")
    # the helmet: a cap over the crown and the nape, two bands under the drill, and a guard down each cheek
    st = dict(fuse=False, surface="shell")
    x, y = axes(AXIS)
    b.add("cap", lathe(CROWN + (0, 0.014, 0) - AXIS * 0.012, AXIS, [(0, 0), (0.1, 0.0), (0.109, 0.008), (0.107, 0.05), (0.1, 0.054), (0.1, 0.058), (0.103, 0.062), (0.098, 0.094), (0.088, 0.099), (0, 0.099)], seg=12), HELM, "head", **st)
    b.add("nape", ell(H + (0, 0.04, 0.012), (0.099, 0.075, 0.075), sub=3), HELM2, "head", **st)
    def side(u, v, l):
        a = np.asarray(u, float) / 0.095; q = np.sqrt(np.clip(1 - ((np.asarray(v, float) - 0.68) / 0.125) ** 2, 0.1, 1)); r = 0.104 * q + l
        return np.stack([np.sin(a) * r, H[1] - np.cos(a) * r * 1.0, np.asarray(v, float)], -1)
    for s in (1, -1):
        G = [(0.112, 0.752), (0.215, 0.752), (0.22, 0.69), (0.19, 0.63), (0.132, 0.622), (0.108, 0.652), (0.128, 0.69)]
        b.add(f"guard{s}", cutout(side, [(s * u, v) for u, v in G], 0.0115, 0.018, 0.022), HELM, "head", **st)
        b.add(f"guardin{s}", cutout(side, [(s * (0.166 + (u - 0.166) * 0.62), 0.69 + (v - 0.69) * 0.62) for u, v in G], 0.0155, 0.012, 0.022), HELM2, "head", **st)
    # the drill: a cone, and one ridge wound round it from its foot to its point
    B0 = CROWN + AXIS * 0.082; LEN = 0.285
    b.add("drill", lathe(B0, AXIS, [(0, 0), (0.0925, 0.0), (0.0925, 0.004), (0, LEN)], seg=36), DRILL, "head", **st)
    t = np.linspace(0, 1, 150) ** 0.92; turns = 5.4; a = 2 * math.pi * turns * t + 1.0
    r = 0.0925 * (1 - t); hold = 0.0145 * (1 - 0.72 * t)
    P = B0 + AXIS * (LEN * t)[:, None] + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * (r + hold * 0.18)[:, None]
    b.add("ridge", outward(tube(P, hold, seg=8, per=1)), DRILL2, "head", **st)


EYE = [(-1.0, -0.5), (-0.5, -0.12), (0.1, 0.28), (0.65, 0.62), (1.0, 0.72), (1.0, 0.1), (0.72, -0.55), (0.15, -0.9), (-0.5, -0.92), (-0.9, -0.78)]


def look(u, v):
    C = np.tile(srgb("#F4EFE2"), (len(u), 1)); r = np.hypot((u + 0.14) / 0.52, (v + 0.14) / 0.74)
    C[r < 1] = srgb("#7A6236"); C[r < 0.6] = srgb(INK)
    C[np.hypot((u + 0.3) / 0.13, (v - 0.04) / 0.17) < 1] = (1, 1, 1)
    return C


def gyrodrill(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); add_arms(b); add_legs(b); add_head(b); add_wheel(b); add_tail(b)
    b.build(voxel=0.0092, smooth=4, band=0.007, wband=0.035)
    n = unit(0.5, -0.86, 0.0)
    E = [(steady(k, np.array([0.0505 * s, -0.185, 0.7395]), n * (s, 1, 1), reach=0.003), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0345, 0.0255), EYE, look, SKIN, INK, rimwide=1.2, shut=1.0, line=0.19, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    gyrodrill(*args())
