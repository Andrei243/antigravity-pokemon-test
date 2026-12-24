# Gigantamax Corviknight sculpted from nothing on the skeleton and clips of the game's own export of the form
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/corviknightgmax.py -- <Corviknight-Gmax.glb> <out.glb>
#
# Corviknight's own body, head, helm, beak, eyes, tail and feet (sibling("corviknight_first"), which builds under
# __main__): the form's skeleton is the base's. From the two pictures, the masses largest first: the two wings spread
# wide and raised, each as long as the body is tall, a fan of long separate feathers of dark indigo steel, every one
# with a long glowing red slit down its middle; then the body as the base's, its folded cape gone, the breast's blue
# plates showing; the helm of a head; the red clouds over the head. The feathers drawn flying free round it (its
# Feather Dance's blades) are left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, hull, inside, unit, args, sibling, max_clouds, MAX_RED

cvk = sibling("corviknight_first")
r = cvk.r
spike = r.spike
NAVY, DEEP, SHEEN, VISOR = cvk.NAVY, cvk.DEEP, cvk.SHEEN, cvk.VISOR
BEAKC, LEGC, TALON, RED, GLINT, LINE = cvk.BEAKC, cvk.LEGC, cvk.TALON, cvk.RED, cvk.GLINT, cvk.LINE
FEATHER, FEATHER2, SLIT = "#2C2A50", "#353364", "#F0384E"
BREAST = "#4F51A0"

SHOULDER = np.array([0.125, 0.01, 0.6])     # the wing's root, by its joint (0.12, 0, 0.54)
RISE = 42.0                                 # the wing's lift above level, degrees
SWEEP = 22.0                                # and its sweep back
ARM = 0.32                                  # shoulder to wrist
WING_T = 0.03                               # a feather's thickness (0.03 of the height at its root)


def wing_frame():
    """The wing's own axes on +X: o out along the arm, t toward the trailing edge in the wing's plane, n its face."""
    e, w = math.radians(RISE), math.radians(SWEEP)
    o = np.array([math.cos(e) * math.cos(w), math.cos(e) * math.sin(w), math.sin(e)])
    n0 = np.array([0.0, -1.0, 0.15])
    n = n0 - o * (o @ n0); n /= np.linalg.norm(n)
    t = np.cross(n, o)
    if t[2] > 0:
        t = -t
    return o, t, n


def body(k, F):
    """The base's body with its folded wing left out: the neck, the trunk, the chest, the head and the thighs."""
    k.add("neck", ell(*F.NECK), NAVY, "head")
    c, rr, rot = F.BODY
    k.add("body", ell(c, rr, rot=rot), NAVY, "body")
    k.add("chest", ell(*F.CHEST), NAVY, "body")
    k.add("head", ell(F.H, F.HR), NAVY, "head")
    for s, b in ((1, "legR"), (-1, "legL")):
        k.add("thigh", ell((0.07 * s, 0.01, 0.285), (0.06, 0.07, 0.06)), NAVY, b)
    k.add("shoulder", ell((0.12, 0.0, 0.575), (0.06, 0.07, 0.06)), NAVY, "wing{s}", mirror=True)


def breast(k, F):
    """The blue plates of the breast the spread wings bare: a broad shield of the sheen's colour cut into three by seams."""
    def shield(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        top = 0.56 - 0.25 * x * x / 0.01
        return (inside(z - top, 0.003) * inside(0.33 - z, 0.003) * inside(np.abs(x) - 0.12, 0.003)
                * inside(y + 0.02, 0.004))
    k.paint(shield, BREAST, on=["body", "chest"])
    seam = lambda P: (inside(np.abs(P[:, 2] - 0.45) - 0.005, 0.002) + inside(np.abs(P[:, 0]) - 0.005, 0.002)
                      * inside(P[:, 2] - 0.45, 0.003))
    k.paint(lambda P: np.clip(seam(P), 0, 1) * inside(np.abs(P[:, 0]) - 0.12, 0.003) * inside(P[:, 1] + 0.02, 0.004)
            * inside(P[:, 2] - 0.56, 0.003) * inside(0.33 - P[:, 2], 0.003), DEEP, on=["body", "chest"])


def armour(k, F):
    """The base's shoulder plates, the thighs' plates and the throat's ruff (its folded primaries are the wings now)."""
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        k.add("pauldron", hull([p * m for p in ((0.08, -0.08, 0.57), (0.17, -0.06, 0.57), (0.17, 0.06, 0.57),
                                                (0.08, 0.05, 0.59), (0.09, -0.07, 0.64), (0.16, -0.05, 0.64),
                                                (0.16, 0.04, 0.63), (0.09, 0.04, 0.645))]),
              NAVY, f"wing{'R' if s > 0 else 'L'}", fuse=False, surface="metal")
        for b, t in (((0.07, -0.05, 0.36), (0.1, -0.07, 0.25)), ((0.1, 0.03, 0.36), (0.13, 0.03, 0.25))):
            k.add("thighplate", spike(np.array(b) * m, np.array(t) * m, 0.08, 0.03, side=(0, 1, 0)), DEEP,
                  f"leg{'R' if s > 0 else 'L'}", fuse=False, surface="metal")
    for x, y, z, ln in ((0.0, -0.155, 0.6, 0.1), (0.06, -0.14, 0.59, 0.09), (-0.06, -0.14, 0.59, 0.09),
                        (0.035, -0.18, 0.52, 0.08), (-0.035, -0.18, 0.52, 0.08)):
        b = np.array([x, y, z])
        k.add("ruff", spike(b, b + unit(x * 2, -0.35, -1) * ln, 0.06, 0.024, side=(1, 0, 0)), NAVY, "body",
              fuse=False, surface="metal")


def feather(root, d, side, length, width, k, name, bone, col, lift):
    """One long feather: a pointed plate of the wing's steel, and its red slit thicker than it so both faces show it."""
    half = [(0.0, width * 0.3), (length * 0.12, width * 0.5), (length * 0.72, width * 0.46), (length * 0.9, width * 0.3),
            (length, 0.0)]
    outline = half + [(a, -h) for a, h in half[::-1][1:-1]] + [(0.0, -width * 0.3)]
    k.add(name, slab(outline, root, d, side, WING_T), col, bone, fuse=False, surface="metal")
    slit = [(length * 0.2, 0.0), (length * 0.32, width * 0.12), (length * 0.7, width * 0.12), (length * 0.82, 0.0),
            (length * 0.7, -width * 0.12), (length * 0.32, -width * 0.12)]
    k.add(name + "slit", slab(slit, root + lift, d, side, WING_T + 0.012), SLIT, bone, fuse=False, glow=SLIT,
          surface="metal")


# (where along the arm it grows 0..1 and past to the tip, its angle from the trailing edge toward the arm, length)
FEATHERS = [(0.08, 8, 0.28), (0.28, 20, 0.33), (0.48, 32, 0.37), (0.68, 44, 0.42), (0.86, 56, 0.46),
            (1.0, 68, 0.5), (1.0, 80, 0.52), (1.0, 92, 0.5)]


def wing(k, s):
    """A spread wing on +X (s 1) or -X: the arm out and up, the fan of feathers from it, the shortest nearest the body."""
    o, t, n = wing_frame()
    m = np.array([s, 1, 1.0])
    bone = f"wing{'R' if s > 0 else 'L'}"
    k.add("arm" + bone[-1], tube([SHOULDER * m, (SHOULDER + o * ARM * 0.5 + n * 0.004) * m, (SHOULDER + o * ARM) * m],
                                 [0.055, 0.045, 0.032]), NAVY, bone, fuse=False, surface="metal")
    for i, (at, ang, ln) in enumerate(FEATHERS):
        a = math.radians(ang)
        d = t * math.cos(a) + o * math.sin(a)
        side = np.cross(n, d)                       # across the feather, in the wing's plane
        root = SHOULDER + o * (ARM * at) + n * (0.006 * (i % 2) - 0.003 * i * 0.2)
        col = FEATHER if i % 2 == 0 else FEATHER2
        lift = n * 0.0
        # mirrored by hand: the points, d and side all flipped in x, which keeps the plate wound as it was (slab
        # turns itself outward)
        feather(root * m, d * m, side * m, ln, 0.085, k, f"feather{bone[-1]}{i}", bone, col, lift)
    # the coverts over the feathers' roots, short and broad, on the wing's face
    for i, at in enumerate((0.15, 0.45, 0.75)):
        a = math.radians(30 + 20 * i)
        d = t * math.cos(a) + o * math.sin(a)
        side = np.cross(n, d)
        root = SHOULDER + o * (ARM * at) - n * 0.02
        half = [(0.0, 0.05), (0.08, 0.055), (0.13, 0.0)]
        outline = half + [(a_, -h) for a_, h in half[::-1][1:]]
        k.add(f"covert{bone[-1]}{i}", slab(outline, root * m, d * m, side * m, WING_T), DEEP, bone, fuse=False,
              surface="metal")


def legs_tucked(k):
    """The legs drawn up under the belly as it flies: the thighs fused in, a short thick shank bent forward, three
    toes forward and one back, the talons hanging just under the body (the legs some an eighth of the height)."""
    for s, side in ((1, "R"), (-1, "L")):
        x = 0.075 * s
        knee, ank = np.array([x, -0.02, 0.27]), np.array([x * 1.08, -0.085, 0.2])
        k.add(f"leg{side}", tube([knee, (knee + ank) / 2 + (0, -0.01, 0), ank], [0.036, 0.033, 0.03]), LEGC,
              f"leg{side}", fuse=False, surface="scales")
        for j, ang in enumerate((-30, 0, 30, 180)):
            a = math.radians(ang)
            d = np.array([math.sin(a) * s * 0.8, -math.cos(a), -0.75 if ang != 180 else -0.3])
            d /= np.linalg.norm(d)
            ln = 0.06 if ang != 180 else 0.035
            tip = ank + d * ln
            k.add(f"toe{side}{j}", tube([ank, tip], [0.019, 0.016]), LEGC, f"leg{side}", fuse=False, surface="scales")
            cd = unit(d[0], d[1] * 0.4, -1)
            k.add(f"claw{side}{j}", spike(tip, tip + cd * 0.045, 0.024, 0.02), TALON, f"leg{side}", fuse=False,
                  surface="shell")


def corviknightgmax(src, out_path):
    F = cvk.frame()
    k = Kit(src, coat="metal")
    body(k, F)
    cvk.coat(k, F)
    breast(k, F)
    cvk.helmet(k, F)
    cvk.beak(k, F)
    armour(k, F)
    for s in (1, -1):
        wing(k, s)
    r.tail(k, F, [(12, 0.3, 0.09, NAVY), (0, 0.27, 0.08, DEEP), (26, 0.26, 0.08, DEEP)], pitch=-38, thick=0.02,
           lean=30)
    legs_tucked(k)
    # the red clouds: two wisps over the crown, behind and to the sides, clear of the face (which is at 270)
    for i, c in enumerate(max_clouds(F.H + np.array([0, 0.05, 0.17]), 0.16, 0.04, n=2, arc=180, turn=60, sweep=70)):
        k.add(f"cloud{i}", c, MAX_RED, "head", fuse=False, glow=MAX_RED)
    k.build(voxel=F.VOXEL, band=0.006, wband=0.06)
    k.eye_states(r.eyes(k, F, r.iris_eye(VISOR, RED, GLINT, at=(-0.1, -0.05), r=0.55),
                        lambda u: 0.35 + 0.4 * u, lambda u: 0.0 + 0.55 * u, lid=VISOR, ink=LINE))
    k.export(out_path)


if __name__ == "__main__":
    corviknightgmax(*args())
