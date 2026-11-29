# Keldeo-Resolute sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/keldeoresolute.py -- <the export's Keldeo-Resolute.glb> <out.glb>
#
# The base with changes: keldeo.py's own trunk, legs, hooves, head, tail, face and eyes, called through sibling (its
# frame unchanged: the same colours, the same eye places), and what the Resolute Form changes laid on it, from the
# pictures, largest first: the horn become a long blue sword rising forward and up from the brow, notched along its
# back edge; the red mane grown fuller and wilder, swept back in flame-like locks, falling in locks by the cheeks, with
# a crest of orange, green and blue feathers standing up off its top; the navy brim gone, a light blue ear at each side
# of the head; the light blue tuft at the throat become a cape over the chest and shoulders, ragged at its hem, a yellow
# diamond on its front.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lumpy, polygon, on_ell, unit, sibling, args

kd = sibling("keldeo")
H, HR = kd.H, kd.HR
RED, RED_DEEP, BLUE, CREAM = kd.RED, kd.RED_DEEP, kd.BLUE, kd.CREAM
SWORD, SWORD_EDGE = "#2F64B2", "#24508F"
DIAMOND = "#F6E07A"
FEATHERS = ("#F49A3A", "#7CCB5A", "#6EC4EE")


def sword(k):
    """The horn as a long flat blade from the brow, forward and up, its back edge notched."""
    root = np.array([0.0, -0.18, 0.375])
    d = unit(0, -0.8, 0.6)
    ez = unit(0, 0.6, 0.8)                     # across the blade, toward its notched back edge
    L, W = 0.29, 0.066
    out = [(-0.02, -W * 0.4)]
    for t in np.linspace(0.1, 0.85, 5):        # the straight front edge
        out.append((L * t, -W * 0.4 * (1 - 0.6 * t)))
    out.append((L, 0.0))                       # the point
    for t in (0.82, 0.62, 0.42, 0.22):         # the notched back edge: four saw teeth pointing to the tip
        w = W * 0.6 * (1 - 0.45 * t)
        out.append((L * t, w))
        out.append((L * (t - 0.12), w * 0.4))
    out.append((-0.02, W * 0.4))
    k.add("sword", slab(out, root, d, ez, 0.022), SWORD, "head", fuse=False, surface="shell")


def ears(k):
    for s, sd in ((1, "R"), (-1, "L")):
        b = H + np.array((0.05 * s, -0.015, 0.03))
        tip = b + np.array((0.055 * s, 0.01, 0.04))
        P = [b + (0, -0.018, 0), b + (0, 0.018, 0), b + (0.01 * s, 0, -0.012), b + (-0.008 * s, 0, 0.01), tip,
             (b + tip) / 2 + (0.004 * s, -0.012, 0), (b + tip) / 2 + (0, 0.012, 0)]
        k.add(f"ear{sd}", hull(P), BLUE, "head", fuse=False, surface="fur")


def mane(k):
    """The red mane: a fuller mass swept back, flame-like locks off its back, locks falling by the cheeks."""
    k.add("mane", ell(H + (0, 0.035, 0.085), (0.078, 0.09, 0.06), deform=lumpy(4, 3, 0.03)), RED, "head")
    k.add("manefront", ell(H + (0, -0.005, 0.095), (0.058, 0.042, 0.04), deform=lumpy(4, 3, 0.03)), RED, "head")
    k.add("maneback", ell(H + (0, 0.1, 0.06), (0.062, 0.065, 0.055), deform=lumpy(4, 3, 0.03)), RED, "head")
    for s, sd in ((1, "R"), (-1, "L")):
        k.add(f"cheeklock{sd}", tube([H + (0.05 * s, 0.0, 0.04), H + (0.065 * s, 0.01, -0.01),
                                      H + (0.06 * s, 0.0, -0.05), H + (0.048 * s, -0.012, -0.075)],
                                     [0.028, 0.026, 0.02, 0.014]), RED, "head")
    for j, (base, d, L, w) in enumerate((((0.0, 0.12, 0.1), (0.0, 1, 0.3), 0.12, 0.034),
                                          ((0.04, 0.1, 0.07), (0.45, 1, 0.1), 0.11, 0.03),
                                          ((-0.04, 0.1, 0.07), (-0.45, 1, 0.1), 0.11, 0.03),
                                          ((0.0, 0.13, 0.03), (0.15, 1, -0.4), 0.1, 0.03))):
        k.add(f"flamelock{j}", kd.plume(H + base, d, L, w, 0.018, orient=(1, 0, 0), bend=(0, 0, 1), curl=0.02),
              RED_DEEP if j == 0 else RED, "head", fuse=False, surface="fur")
    # the crest of feathers off the mane's top, up and back, fanned
    for j, (dx, col) in enumerate(zip((0.022, 0.0, -0.022), FEATHERS)):
        k.add(f"feather{j}", kd.plume(H + (dx, 0.01, 0.135), (dx * 9, 0.55, 1), 0.1, 0.02, 0.014, orient=(1, 0, 0),
                                      bend=(0, 1, 0), curl=0.02), col, "head", fuse=False, surface="fur")


CAPE_C, CAPE_R = np.array([0.0, -0.105, 0.285]), np.array([0.07, 0.062, 0.05])


def cape(k):
    """The light blue cape over the chest and shoulders, its hem ragged."""
    k.add("cape", ell(CAPE_C, CAPE_R), BLUE, "head")
    for j, a in enumerate((-62, -118, -32, -148, 0, 180)):
        r = math.radians(a)
        out = np.array([math.cos(r), math.sin(r), 0.0])
        base = CAPE_C + out * (CAPE_R * 0.8) + (0, 0, -0.01)
        L = 0.095 if j < 2 else 0.08
        k.add(f"hem{j}", kd.plume(base, out * 0.45 + (0, 0, -1), L, 0.028, 0.014, orient=(math.cos(r + math.pi / 2),
                                  math.sin(r + math.pi / 2), 0), bend=out, curl=0.012), BLUE, "head", fuse=False,
              surface="fur")
    # the yellow diamond on the cape's front
    p, n = on_ell(CAPE_C, CAPE_R, (0, -1, -0.35))
    k.decal(p, n, (0.016, 0.026), DIAMOND, eps=0.003, rings=6, segs=24,
            outline=polygon([(0, -1), (1, 0), (0, 1), (-1, 0)]))


if __name__ == "__main__":
    src, out_path = args()
    k = Kit(src, coat="fur")
    kd.add_trunk(k)
    kd.add_legs(k)
    kd.add_head(k)
    sword(k)
    ears(k)
    mane(k)
    cape(k)
    kd.add_tail(k)
    kd.add_face(k)
    k.build(voxel=0.005, band=0.005)
    k.eye_states(lambda s: kd.eyes(k, s))
    k.export(out_path)
