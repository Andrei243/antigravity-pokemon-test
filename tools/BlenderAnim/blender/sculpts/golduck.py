# Golduck sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/golduck.py -- <the export's Golduck.glb> <out.glb>
# From its two pictures: a lean strong blue swimmer that stands crouched, knees out: broad in the chest and the haunch, a
# great head whose crest is a fan of four spikes over the back of the skull, slanted red eyes with a red jewel between them,
# a long broad cream bill thrown open on a pink mouth, long arms with the elbows out and big webbed hands, big webbed feet,
# white claws, and a thick tail that carries on from the back and rises to a point.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, slab, inside, smoothstep, unit, on_ell, outward, sibling, args

pg = sibling("pidgey"); Bird, ramp = pg.Bird, pg.ramp

BLUE, BLUEDK, BLUELT = "#4C82BA", "#38649A", "#79A9D6"
CREAM, CREAMDK, CREAMLT, MOUTH, MOUTHDK, TONGUE = "#DDD09C", "#B5A673", "#E9DFB6", "#B4606E", "#7E3C4A", "#D0828C"
CLAW, GEM, INK = "#E2E2E0", "#C93A34", "#1B2438"
H, HR = np.array([0, -0.035, 0.815]), np.array([0.118, 0.118, 0.112])
DE = unit(0.6, -0.78, 0.16)


def add_body(b):
    b.add("chest", ell((0, -0.03, 0.61), (0.142, 0.11, 0.115), rot=(-8, 0, 0)), BLUE, "body")
    b.add("waist", ell((0, 0.0, 0.48), (0.122, 0.106, 0.135)), BLUE, "body")
    b.add("hips", ell((0, 0.025, 0.37), (0.138, 0.118, 0.1)), BLUE, "body")
    b.add("neck", tube([(0, -0.005, 0.65), (0, -0.02, 0.73), H + (0, 0.01, -0.02)], [0.105, 0.09, 0.095]), BLUE, "head")
    b.add("head", ell(H, HR), BLUE, "head")
    b.add("brow", ell(H + (0, -0.025, 0.045), (0.098, 0.088, 0.065)), BLUE, "head")
    b.add("muzzle", ell(H + (0, -0.075, -0.045), (0.082, 0.06, 0.056)), BLUE, "head")
    # the crest: four broad spikes fanned over the back of the head, one with the skull
    for i, (a, m, e, r) in enumerate((((0.04, 0.01, 0.06), (0.062, 0.055, 0.14), (0.085, 0.115, 0.265), 0.058), ((0.078, 0.02, 0.022), (0.138, 0.06, 0.075), (0.222, 0.115, 0.145), 0.052))):
        b.add(f"crest{i}", blade([H + np.array(a), H + np.array(m), H + (np.array(m) + e) / 2, H + np.array(e)], [r, r * 0.8, r * 0.48, 0.0095], (0.25, -0.9, 0.35), 0.72), BLUE, "head", mirror=True)
    b.add("tail", tube([(0, 0.05, 0.4), (0.025, 0.16, 0.335), (0.075, 0.275, 0.31), (0.145, 0.38, 0.355), (0.2, 0.45, 0.455), (0.232, 0.485, 0.565), (0.245, 0.495, 0.655)], [0.1, 0.085, 0.07, 0.054, 0.037, 0.02, 0.005]), BLUE, "tail")
    # legs bent, knees out and forward
    b.add("haunch", ell((0.142, -0.02, 0.325), (0.084, 0.108, 0.12), rot=(18, 16, 0)), BLUE, "leg{s}", mirror=True)
    b.add("knee", tube([(0.15, -0.035, 0.31), (0.19, -0.085, 0.225), (0.196, -0.05, 0.14), (0.2, -0.025, 0.07)], [0.082, 0.07, 0.053, 0.05]), BLUE, "leg{s}", mirror=True)
    b.add("foot", ell((0.206, -0.055, 0.038), (0.058, 0.078, 0.036)), BLUE, "leg{s}", mirror=True)
    b.add("shoulder", ell((0.148, -0.018, 0.655), (0.052, 0.054, 0.05)), BLUE, "body", mirror=True)
    # paint: darker down the back, a light on the breast, the brow and the knees
    b.paint(lambda P: 0.6 * smoothstep(0.02, 0.1, P[:, 1] - 0.25 * np.clip(P[:, 1] - 0.15, 0, 1)) * (P[:, 1] < 0.6), BLUEDK)
    b.paint(lambda P: 0.45 * np.exp(-(P[:, 0] / 0.08) ** 2 - ((P[:, 2] - 0.52) / 0.11) ** 2) * (P[:, 1] < -0.02), BLUELT, on=["chest", "waist", "hips"])
    b.paint(lambda P: 0.5 * np.exp(-((np.abs(P[:, 0]) - 0.19) / 0.04) ** 2 - ((P[:, 2] - 0.245) / 0.035) ** 2) * (P[:, 1] < -0.08), BLUELT, on=["knee", "haunch"])


def digits(b, name, o, dirs, L, r, bone, palm_n, claw=0.034, web=0.8, mirror=True, sag=0.0):
    """Webbed fingers or toes: each a tapering rod with a hooked white claw, cream skin stretched between neighbours."""
    o = np.array(o, float); D = [unit(*d) for d in dirs]; pn = np.array(palm_n, float)
    for i, d in enumerate(D):
        l = L * (1.08 if i == 1 else 0.96)
        b.add(f"{name}{i}", outward(tube([o, o + d * l * 0.5 + pn * r * 0.45, o + d * l], [r * 1.12, r, r * 0.92], seg=14, per=5)), BLUE, bone, fuse=False, mirror=mirror, surface="scales")
        e = o + d * l; b.add(f"{name}claw{i}", outward(tube([e + d * r * 0.2, e + d * claw * 0.62 - pn * claw * 0.05, e + d * claw * 1.15 - pn * claw * 0.5], [r * 0.85, r * 0.6, 0.0012], seg=10, per=4)), CLAW, bone, fuse=False, mirror=mirror, surface="shell")
    for i in range(len(D) - 1):
        p, q = D[i], D[i + 1]; ex = p; ez = unit(*(q - p * (q @ p))); flat = lambda v: (float(v @ ex), float(v @ ez)); m = unit(*(p + q))
        O = [flat(v * L * web) for v in (p * 0.05, p * 1.05, (p * 0.82 + m * 0.2) * 0.9, m * 0.8, (q * 0.82 + m * 0.2) * 0.9, q * 1.05)]
        b.add(f"{name}web{i}", slab(O, o + pn * r * 0.35, ex, ez, r * 0.7), CREAM, bone, fuse=False, mirror=mirror, surface="skin")


def add_arms(b):
    b.add("arm", tube([(0.138, -0.017, 0.66), (0.222, 0.018, 0.605), (0.268, 0.035, 0.525), (0.262, -0.045, 0.475), (0.25, -0.12, 0.45)], [0.07, 0.055, 0.046, 0.044, 0.037]), BLUE, "arm{s}", mirror=True)
    b.add("hand", ell((0.246, -0.15, 0.436), (0.045, 0.048, 0.032), rot=(28, 0, 0)), BLUE, "arm{s}", mirror=True)


def add_bill(b):
    """The bill, written level and forward from its hinge, the upper half let down a little and the lower thrown open."""
    o = H + (0, -0.075, -0.034)
    def turn(V, a, c=(0, 0, 0)):
        V = np.array(V, float) - c; a = math.radians(a); y, z = V[:, 1], V[:, 2]; return np.stack([V[:, 0], y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)], -1) + c
    wide = lambda y, X, W: np.interp(-y, X, W)
    # upper: high at the brow, dished, broad and rounded at its end, hanging over there
    V, F = tube([(0, 0.05, 0.008), (0, -0.02, 0.012), (0, -0.09, -0.002), (0, -0.155, -0.008), (0, -0.2, -0.018)], [0.044, 0.042, 0.03, 0.026, 0.02], seg=26, per=7)
    t = np.clip((-V[:, 1] + 0.05) / 0.27, 0, 1); V[:, 0] *= wide(V[:, 1], [-0.05, 0.0, 0.06, 0.13, 0.19, 0.22], [2.05, 2.05, 2.2, 2.25, 2.3, 2.2])
    lip = np.interp(-V[:, 1], [-0.05, 0.14, 0.19, 0.225], [-0.012, -0.02, -0.034, -0.045]); V[:, 2] = np.maximum(V[:, 2], lip - 0.35 * np.abs(V[:, 0]) * smoothstep(-0.02, -0.12, V[:, 1]) * 0.35)
    b.add("bill", outward((o + turn(V, 17), F)), None, "head", tint=ramp(t, [(0, CREAMDK), (0.2, CREAM), (0.7, CREAMLT), (1, CREAM)]), fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", outward((o + turn(ell((0.024 * s, -0.056, 0.036), (0.0045, 0.012, 0.004), sub=2)[0], 17), ell((0, 0, 0), (1, 1, 1), sub=2)[1])), "#8C7C4E", "head", fuse=False, surface="shell")
    # lower: a shallow scoop, its rim cream, its floor the tongue
    c = np.array([0, 0.02, -0.02]); A = 62
    V, F = tube([(0, 0.05, -0.034), (0, -0.03, -0.036), (0, -0.1, -0.035), (0, -0.145, -0.032)], [0.032, 0.03, 0.025, 0.018], seg=24, per=6); V[:, 0] *= wide(V[:, 1], [-0.05, 0.0, 0.1, 0.16], [2.35, 2.45, 2.5, 2.4]); V[:, 2] = np.minimum(V[:, 2], -0.024)
    b.add("lowbill", outward((o + turn(V, A, c), F)), CREAM, "head", fuse=False, surface="shell")
    V, F = ell((0, -0.045, -0.0225), (0.057, 0.105, 0.0065), sub=4); b.add("floor", outward((o + turn(V, A, c), F)), MOUTH, "head", fuse=False, surface="skin")
    V, F = ell((0, -0.055, -0.0175), (0.033, 0.075, 0.008), sub=3); b.add("tongue", outward((o + turn(V, A, c), F)), TONGUE, "head", fuse=False, surface="skin")
    b.add("gullet", outward(ell(o + (0, 0.0, -0.045), (0.066, 0.05, 0.05), sub=4)), MOUTHDK, "head", fuse=False, surface="skin")


EYE = [(-1.0, -0.72), (-0.4, 0.02), (0.3, 0.58), (0.96, 1.0), (1.0, 0.45), (0.76, -0.28), (0.25, -0.78), (-0.4, -0.95)]


def golduck(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b)
    digits(b, "toe", (0.21, -0.085, 0.032), [(math.sin(math.radians(a)), -math.cos(math.radians(a)), -0.03) for a in (-36, 12, 60)], 0.13, 0.0225, "leg{s}", (0, 0, 1), claw=0.044, web=0.95)
    b.add("heel", outward(tube([(0.205, 0.015, 0.034), (0.207, 0.05, 0.028), (0.208, 0.078, 0.01)], [0.018, 0.013, 0.001], seg=10, per=4)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")
    add_bill(b)
    gp, gn = on_ell(H + (0, -0.025, 0.045), (0.098, 0.088, 0.065), (0, -1, 0.35)); b.add("gem", outward(ell(gp + gn * 0.004, (0.019, 0.014, 0.019), sub=3)), GEM, "head", fuse=False, surface="shell")
    b.build(voxel=0.0092, smooth=4, band=0.008, wband=0.045)
    # the eyes on the head, before the arms are there to be hit
    pg.lay_eyes(b, on_ell(H, HR, DE)[0], DE, (0.043, 0.034), outline=EYE, pupil=(0.15, 0.4, (-0.05, -0.14)), iris=("#C8382E", 0.4, 0.66), ink=INK, rim=1.2, brow=(0.0, 0.6))
    add_arms(b)
    q = (0.244, -0.172, 0.428); digits(b, "finger", q, [(-0.74, -0.24, -0.66), (0.02, -0.36, -0.93), (0.76, -0.2, -0.66)], 0.116, 0.02, "arm{s}", unit(0, -0.92, 0.38), claw=0.042, web=0.96)
    b.build(voxel=0.0092, smooth=4, band=0.008, wband=0.045, name="arms")
    k.export(out)


if __name__ == "__main__":
    golduck(*args())
