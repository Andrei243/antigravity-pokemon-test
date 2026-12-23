# Mewtwo (No. 150) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mewtwo.py -- <the export's Mewtwo.glb> <out.glb>
# From its two pictures: no person. A cat's skull with blunt horns, low hard eyes and a small muzzle, on a neck like a
# stalk, and behind it the second neck, a tube from the skull to the back; a narrow breastplate over a waist no wider than
# the neck is long; then all its weight: thighs like eggs a quarter of its height, a purple belly between them that runs on
# underneath into a tail as deep as the hips, up, over and down to a club. Thin shins, feet of two round toes and a round
# heel; long arms, three fingers that end in balls, the right one held out before it.
# Places are read off the drawing: Z(Y) is the height of its line Y.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, boxy, inside, smoothstep, unit, spline, srgb, outward, args, sibling

g = sibling("glacirune"); ramp = g.ramp
eyes5 = sibling("pharaurum").eyes5

BODY, SHADE, CREASE = "#C6BECD", "#A79DB3", "#6E6379"
PURPLE, PURPLEDK, PURPLELT = "#8F6189", "#6E4769", "#A273A0"
INK = "#1B1520"

Z = lambda Y: (445 - Y) * 0.00253
HC = np.array([0, -0.02, 0.918])
OUT = np.array([0.66, 0.75, 0])
T = lambda r, z: np.array([0, 0.06, 0]) + OUT * r + np.array([0, 0, z])
TAIL = [T(-0.02, 0.35), T(0.1, 0.345), T(0.215, 0.405), T(0.31, 0.53), T(0.375, 0.655), T(0.45, 0.715), T(0.525, 0.655), T(0.535, 0.53), T(0.5, 0.41), T(0.455, 0.315)]
TAILR = [0.108, 0.1, 0.082, 0.057, 0.04, 0.032, 0.03, 0.036, 0.055, 0.05]


def add_body(b):
    A = lambda n, s, c=BODY, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("waist", tube([(0, 0.012, 0.5), (0, 0.0, 0.585), (0, -0.002, 0.65), (0, -0.004, 0.72)], [0.072, 0.054, 0.062, 0.074], seg=22))
    A("plate", ell((0, -0.014, 0.722), (0.102, 0.074, 0.066), deform=boxy(2.6)))
    A("platelow", ell((0, -0.03, 0.688), (0.079, 0.062, 0.043), rot=(8, 0, 0), deform=boxy(2.4)))
    A("collar", ell((0.1, 0.0, 0.752), (0.042, 0.042, 0.038)), mirror=True)
    A("neck", tube([(0, 0.0, 0.75), (0, -0.012, 0.85)], [0.032, 0.029]), bone="head")
    A("belly", ell((0, -0.02, 0.405), (0.088, 0.108, 0.15)), PURPLE)
    A("seat", ell((0, 0.045, 0.35), (0.092, 0.12, 0.11)), PURPLE)
    A("rump", ell((0, 0.055, 0.46), (0.085, 0.07, 0.075)))
    A("thigh", ell((0.112, -0.012, 0.405), (0.076, 0.1, 0.152), rot=(-7, -9, 0)), bone="leg{s}", mirror=True)
    A("ham", ell((0.112, 0.02, 0.385), (0.068, 0.09, 0.12), rot=(-10, -9, 0)), bone="leg{s}", mirror=True)
    A("shin", tube([(0.13, -0.032, 0.3), (0.152, -0.014, 0.215), (0.167, 0.028, 0.125), (0.17, 0.03, 0.075)], [0.05, 0.033, 0.0275, 0.03]), bone="leg{s}", mirror=True)
    A("foot", tube([(0.17, 0.025, 0.06), (0.178, -0.035, 0.042), (0.183, -0.07, 0.034)], [0.032, 0.03, 0.031]), bone="leg{s}", mirror=True)
    A("toe", ell((0.156, -0.115, 0.033), (0.032, 0.036, 0.0325)), bone="leg{s}", mirror=True)
    A("toeo", ell((0.216, -0.098, 0.033), (0.032, 0.036, 0.0325)), bone="leg{s}", mirror=True)
    A("heel", ell((0.167, 0.072, 0.055), (0.032, 0.032, 0.032)), bone="leg{s}", mirror=True)
    A("tail", tube(TAIL, TAILR, seg=20, per=8), PURPLE, "tail")
    # the belly's edge is crisp, and rounded at its top
    b.paint(lambda P: inside(((P[:, 0] / 0.084) ** 2 + ((P[:, 2] - 0.42) / 0.128) ** 2) - 1, 0.05) * (P[:, 1] < -0.03), PURPLE, on=["waist", "belly", "seat"])
    b.paint(lambda P: (1 - inside(P[:, 2] - 0.5 - 0.0 * P[:, 0], 0.012)) * (P[:, 1] > -0.03), BODY, on=["belly", "rump", "waist"])
    b.paint(lambda P: 0.75 * inside(P[:, 2] - 0.31 + 0.1 * np.clip(P[:, 1], 0, 1), 0.05), PURPLEDK, on=["belly", "seat"])
    # the plate's lower edge, its two furrows, the hollow under it
    low = lambda x: 0.65 + 0.011 * np.cos(np.clip(np.abs(x) / 0.05, 0, 1.6) * math.pi) + 0.35 * np.clip(np.abs(x) - 0.075, 0, 1)
    b.paint(lambda P: 0.7 * inside(np.abs(P[:, 2] - low(P[:, 0]) + 0.012) - 0.006, 0.014) * (P[:, 1] < 0.01), SHADE, on=["waist", "plate"])
    tree = b.skin(0.008, 3)
    def line(tag, Q, r):
        L = []
        for x, z in Q:
            h = tree.ray_cast(Vector((x, -0.4, z)), Vector((0, 1, 0))); L += [np.array(h[0]) + (0, 0.0006, 0)] if h[0] is not None else []
        b.add(tag, outward(tube(L, [0.0006] + [r] * (len(L) - 2) + [0.0006], seg=6, per=3)), CREASE, "body", fuse=False)
    line("hem", [(x, float(low(x))) for x in np.linspace(-0.07, 0.07, 13)], 0.0026)
    for s in (1, -1):
        line(f"furrow{s}", [(0.0215 * s, 0.742), (0.0155 * s, 0.722), (0.0145 * s, 0.7), (0.019 * s, 0.678)], 0.0026)
    # the thighs' line against the belly
    b.paint(lambda P: 0.45 * inside(P[:, 2] - 0.32, 0.05) * inside(0.235 - P[:, 2], 0.02), SHADE, on=["thigh", "ham"])


def add_head(b):
    A = lambda n, s, c=BODY, **kw: b.add(n, s, c, "head", **kw)
    A("skull", ell(HC + (0, 0.0, 0.004), (0.12, 0.118, 0.1)))
    A("temple", ell(HC + (0.062, -0.012, -0.022), (0.062, 0.085, 0.066)), mirror=True)
    A("face", ell(HC + (0, -0.062, -0.062), (0.07, 0.068, 0.05)))
    A("muzzle", ell(HC + (0, -0.112, -0.075), (0.043, 0.036, 0.034)))
    A("nose", ell(HC + (0, -0.128, -0.058), (0.026, 0.024, 0.021)))
    A("brow", tube([HC + (0.016, -0.121, -0.024), HC + (0.05, -0.112, 0.012), HC + (0.082, -0.084, 0.034), HC + (0.1, -0.055, 0.044)], [0.0115, 0.0155, 0.0135, 0.008]), mirror=True)
    # blunt horns, waisted and cut flat
    V, F = tube([HC + (0.055, 0.004, 0.05), HC + (0.074, 0.006, 0.098), HC + (0.084, 0.008, 0.138), HC + (0.095, 0.01, 0.185)], [0.052, 0.037, 0.0275, 0.036], seg=18)
    d = unit(0.2, 0.05, 1); t = (V - (HC + (0.091, 0.01, 0.163))) @ d; V = V - np.outer(np.clip(t, 0, None), d); V[:, 1] = HC[1] + 0.006 + (V[:, 1] - HC[1] - 0.006) * 0.82
    A("horn", (V, F), mirror=True)
    # the second neck
    b.add("tubeup", tube([HC + (0, 0.085, -0.035), HC + (0, 0.135, -0.075), HC + (0, 0.142, -0.125)], [0.029, 0.025, 0.025]), BODY, "head")
    b.add("tubelow", tube([HC + (0, 0.142, -0.125), HC + (0, 0.12, -0.18), HC + (0, 0.065, -0.225)], [0.025, 0.027, 0.034]), BODY, "body")
    b.paint(lambda P: 0.55 * inside(np.abs(P[:, 2] - HC[2] + 0.108) - 0.012, 0.012) * (P[:, 1] < HC[1] + 0.05), SHADE, on=["face", "neck"])


def add_mouth(b):
    tree = b.skin(0.008, 3); L = []
    for x, z in ((-0.038, -0.0935), (-0.02, -0.089), (0.0, -0.0875), (0.02, -0.089), (0.038, -0.0935)):
        h = tree.ray_cast(Vector(HC + (x * 1.5, -0.4, z)), Vector(unit(-x * 1.5, 1, 0))); L.append(np.array(h[0]) + (0, -0.0014, 0))
    b.add("mouth", outward(tube(L, [0.0008, 0.0026, 0.0028, 0.0026, 0.0008], seg=6, per=4)), CREASE, "head", fuse=False)
    for s in (1, -1):
        h = tree.ray_cast(Vector(HC + (0.0105 * s, -0.4, -0.055)), Vector((0, 1, 0)))
        b.add(f"nostril{s}", ell(np.array(h[0]), (0.0024, 0.0024, 0.0062), rot=(0, -18 * s, 0), sub=2), CREASE, "head", fuse=False)


def add_arms(b):
    """The right arm held out before it with the hand spread, the left hanging; each a limb that swells at the forearm."""
    A = lambda n, s, bone, c=BODY: b.add(n, s, c, bone)
    def hand(tag, bone, palm, fingers, r=0.0275):
        A("palm" + tag, ell(palm, (0.032, 0.032, 0.032)), bone)
        for i, (m, e) in enumerate(fingers):
            A(f"finger{tag}{i}", tube([palm, m, e], [0.024, 0.0175, 0.0165]), bone); A(f"ball{tag}{i}", ell(e, (r, r, r)), bone)
    p = np.array([-0.318, -0.218, 0.735])
    A("shoulderL", ell((-0.118, 0.0, 0.752), (0.044, 0.042, 0.041)), "armL")
    A("armupL", tube([(-0.115, 0.0, 0.752), (-0.172, -0.032, 0.692), (-0.222, -0.092, 0.664), (-0.285, -0.176, 0.7), p], [0.034, 0.03, 0.029, 0.034, 0.03]), "armL")
    hand("L", "armL", p, ((p + (-0.012, -0.03, 0.05), p + (-0.006, -0.05, 0.106)), (p + (-0.055, -0.012, -0.004), p + (-0.106, -0.026, -0.008)), (p + (0.024, -0.052, -0.018), p + (0.04, -0.098, -0.036))), r=0.0315)
    q = np.array([0.29, -0.052, 0.515])
    A("shoulderR", ell((0.118, 0.0, 0.752), (0.044, 0.042, 0.041)), "armR")
    A("armupR", tube([(0.115, 0.0, 0.752), (0.172, 0.018, 0.704), (0.228, 0.018, 0.64), (0.268, -0.018, 0.575), q], [0.034, 0.029, 0.0275, 0.031, 0.027]), "armR")
    hand("R", "armR", q, ((q + (-0.022, -0.036, -0.035), q + (-0.022, -0.052, -0.082)), (q + (0.022, -0.036, -0.042), q + (0.03, -0.052, -0.09)), (q + (0.045, 0.012, -0.03), q + (0.068, 0.012, -0.08))), r=0.0275)


EYE = [(-1.0, -0.72), (-0.55, -0.12), (-0.05, 0.42), (0.38, 0.95), (0.66, 1.0), (0.92, 0.45), (0.98, -0.2), (0.86, -0.78), (0.3, -0.92), (-0.4, -0.88)]


def look(u, v):
    c = np.tile(srgb("#EFEDF3"), (len(u), 1)); d = np.hypot((u - 0.16) / 0.44, (v + 0.08) / 0.74)
    c[d < 1] = srgb("#5A2F63"); c[d < 0.84] = srgb("#8E55A0"); c[d < 0.52] = srgb("#150D1A"); c[np.hypot((u - 0.3) / 0.13, (v - 0.26) / 0.17) < 1] = 1.0
    return c


def mewtwo(src, out):
    k = Kit(src, coat="skin"); b = g.Bird(k)
    add_body(b); add_head(b); add_mouth(b)
    b.build(voxel=0.0078, smooth=4, band=0.006, wband=0.03)
    p, n = HC + (0.057, -0.1, -0.026), unit(0.5, -1, -0.02)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.036, 0.0315), EYE, look, BODY, INK, rim=INK, rimwide=1.15, cut=(0.1, 0.7), shut=0.95, lw=0.17)
    add_arms(b); b.build(voxel=0.0078, smooth=4, band=0.006, wband=0.03, name="arms")
    k.export(out)


if __name__ == "__main__":
    mewtwo(*args())
