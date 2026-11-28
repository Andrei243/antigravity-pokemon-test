# Felinaroi (No. 10218, Carpathia, Fire/Steel), sculpted from nothing on the skeleton and clips of the game's own export:
#   blender --background --factory-startup --python sculpts/felinaroi.py -- <the export's Felinaroi.glb> <out.glb>
# Grown from Felinarel's script (sibling("felinarel")): its lantern, ears, spirals, flame and one glowing eye.
# From the picture (docs/art/reference/gemini/carpathia/10218-Felinaroi.jpg) and the brief (CP-dex-4b-towns-more.md,
# 218): a tall wrought-iron boulevard lamp on two thin legs. Its head is Felinarel's lantern grown, a crown of iron
# points round the eave and the same scrollwork cat ears on the dome, the flame's heart its eye; under it a short neck
# with a curl each side, a slim black body (chest, a pinched waist, hips) worked with rusty scrolls on the chest and
# flaring scrolls at the hips; two arms of flowering ironwork, each with a curl above and one below, ending in a hook
# from which a small lantern hangs; two slim legs to cat paws with claws and a curl at each ankle; a great iron scroll
# of a tail sweeping back and out to +X.
# The picture flings both arms out in a T (the +X one raised): built held forward and out at 47 degrees from the front
# and a little down, the lanterns hanging at hip height beside the body, a mirror pair.
#
# Reference ratios (picture, 920 px tall): the head lantern 0.36 of the height with its cap (built 0.36), 0.17 of it
# wide (built 0.17, the body 0.10 wide at the chest: built 0.10); the legs 0.43 (built 0.43); an arm's lantern 0.13
# tall (built 0.13).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, unit, args, sibling

fl = sibling("felinarel")
IRON, RUST = fl.IRON, fl.RUST
WIRE = 0.014                     # the ornaments' iron rods (0.022 of the height: the picture's scrolls are finer)

HEAD = fl.Lantern((0, 0, 0.975), 0.1, 0.08, 0.1)
S = 1.18


def arm(k, sx):
    bone = "armR" if sx > 0 else "armL"
    P = [(0.05, 0.0, 0.78), (0.1, -0.05, 0.815), (0.155, -0.13, 0.82), (0.2, -0.205, 0.795), (0.212, -0.226, 0.77)]
    P = [np.array((sx * x, y, z)) for x, y, z in P]
    k.add(f"arm{sx}", tube(P, [0.023, 0.02, 0.019, 0.018, 0.016]), IRON, bone, surface="metal")
    d = unit(sx * 0.1, -0.14, 0)
    # a curl rising over the arm and one hanging under it, in the arm's upright plane
    up = fl.spiral(P[1] + (0, 0, 0.05) + d * 0.02, d, (0, 0, 1), 0.04, 0.009, -math.pi / 2 - 0.4, -1.25 * sx, n=20)
    fl.wire(k, f"armcurl{sx}a", [P[1] + (0, 0, 0.01)] + up, WIRE, 0.8 * WIRE, RUST, bone)
    dn = fl.spiral(P[2] + (0, 0, -0.045) + d * 0.02, d, (0, 0, 1), 0.035, 0.008, math.pi / 2 + 0.4, 1.25 * sx, n=20)
    fl.wire(k, f"armcurl{sx}b", [P[2] + (0, 0, -0.012)] + dn, WIRE, 0.8 * WIRE, RUST, bone)
    tip = fl.spiral(P[3] + (0, 0, 0.035) + d * 0.025, d, (0, 0, 1), 0.026, 0.007, -math.pi / 2, -1.1 * sx, n=16)
    fl.wire(k, f"armcurl{sx}c", [P[3] + (0, 0, 0.012)] + tip, 0.85 * WIRE, 0.7 * WIRE, IRON, bone)
    # the hook and the lantern hanging from it
    hook = [P[4], P[4] + (sx * 0.006, -0.004, -0.012), P[4] + (0, 0, -0.024)]
    fl.wire(k, f"hook{sx}", hook, 0.012, 0.011, IRON, bone)
    L = fl.Lantern((sx * 0.212, -0.226, 0.643), 0.048, 0.038, 0.048)
    # the pane facing the body is left without its flame: its patch would be cast from inside the other lantern
    fl.lantern(k, L, bone, 0.54, ears=None, side_curls=False, eave=1.28,
               flames=("front", "back", "+x" if sx > 0 else "-x"))


def leg(k, sx):
    bone = "legR" if sx > 0 else "legL"
    P = [(0.05, 0.0, 0.54), (0.068, -0.01, 0.42), (0.08, -0.018, 0.29), (0.094, -0.008, 0.15), (0.1, 0.0, 0.05)]
    P = [np.array((sx * x, y, z)) for x, y, z in P]
    k.add(f"leg{sx}", tube(P, [0.038, 0.032, 0.025, 0.021, 0.02]), IRON, bone, surface="metal")
    # a cat's paw with three toes and claws
    k.add(f"paw{sx}", ell((sx * 0.103, -0.026, 0.024), (0.031, 0.048, 0.024)), IRON, bone, surface="metal")
    for i, dx in enumerate((-0.019, 0.0, 0.019)):
        tc = np.array((sx * 0.103 + dx, -0.066 + 0.008 * abs(dx) / 0.019, 0.016))
        k.add(f"toe{sx}{i}", ell(tc, (0.012, 0.014, 0.014)), IRON, bone, surface="metal")
        k.add(f"claw{sx}{i}", hull([tc + (-0.006, -0.008, -0.004), tc + (0.006, -0.008, -0.004),
                                    tc + (-0.005, -0.008, 0.006), tc + (0.005, -0.008, 0.006), tc + (0, -0.026, -0.008)]),
              RUST, bone, fuse=False, surface="metal")
    # a curl at the ankle's outer side, facing the front
    sp = fl.spiral((sx * 0.14, -0.012, 0.1), (sx, 0, 0), (0, 0, 1), 0.024, 0.006, math.pi if sx > 0 else 0.0,
                   -1.1 * sx, n=16)
    fl.wire(k, f"ankle{sx}", [np.array((sx * 0.112, -0.012, 0.092))] + sp, WIRE, 0.8 * WIRE, RUST, bone)


def body(k):
    fl.lantern(k, HEAD, "head", S, ears="head", crown=True, dome=0.85, wirer=0.0115)
    # the neck, with a curl each side under the lantern
    k.add("neck", tube([(0, 0, 0.78), (0, 0, 0.83), (0, 0, 0.87)], [0.03, 0.026, 0.03]), IRON, "head",
          surface="metal")
    for sx in (1, -1):
        sp = fl.spiral((sx * 0.045, -0.006, 0.835), (sx, 0, 0), (0, 0, 1), 0.022, 0.006,
                       math.pi * 0.95 if sx > 0 else math.pi * 0.05, -1.1 * sx, n=16)
        fl.wire(k, f"neckcurl{sx}", [np.array((sx * 0.02, -0.006, 0.845))] + sp[1:], 0.0115, 0.009, RUST, "head")
    # the slim body: a chest, a pinched waist, hips
    k.add("chest", ell((0, 0, 0.735), (0.064, 0.05, 0.075)), IRON, "body", surface="metal")
    k.add("waist", ell((0, 0, 0.645), (0.043, 0.038, 0.06)), IRON, "body", surface="metal")
    k.add("hips", ell((0, 0, 0.565), (0.074, 0.054, 0.052)), IRON, "body", surface="metal")
    # rusty scrolls on the chest, a pair of C-curls facing the front, and scrolls flaring at the hips
    for sx in (1, -1):
        sp = fl.spiral((sx * 0.026, -0.052, 0.735), (sx, 0, 0), (0, 0, 1), 0.026, 0.007, math.pi / 2, 1.15 * sx, n=18)
        fl.wire(k, f"chestcurl{sx}", [np.array((0.0, -0.049, 0.765))] + sp, 0.0105, 0.008, RUST, "body")
        sp = fl.spiral((sx * 0.085, -0.03, 0.58), (sx, 0, 0), (0, 0, 1), 0.024, 0.006, math.pi * 1.2 if sx > 0
                       else -math.pi * 0.2, -1.1 * sx, n=16)
        fl.wire(k, f"hipcurl{sx}", [np.array((sx * 0.05, -0.04, 0.6))] + sp, 0.0115, 0.009, RUST, "body")
    for sx in (1, -1):
        arm(k, sx)
        leg(k, sx)
    # the tail: a great scroll from the hips back and out to +X, facing the cameras
    d = unit(math.sin(math.radians(35)), math.cos(math.radians(35)), 0)
    C = np.array((0, 0.04, 0.54)) + d * 0.2
    sp = fl.spiral(C, d, (0, 0, 1), 0.088, 0.018, -math.pi / 2, 1.35, n=36, tight=True)
    stem = [np.array((0, 0.035, 0.585)), np.array((0, 0.045, 0.5)) + d * 0.07]
    fl.wire(k, "tail", stem + sp, 0.02, 0.014, IRON, "tail")
    for i, (t, r0, a0, tw) in enumerate(((0.08, 0.03, math.pi * 1.4, -1.1), (0.15, 0.024, math.pi * 0.4, -1.0))):
        cc = np.array((0, 0.045, 0.5)) + d * t + (0, 0, 0.04 if i == 0 else -0.035)
        fl.wire(k, f"tailcurl{i}", fl.spiral(cc, d, (0, 0, 1), r0, 0.006, a0, tw, n=16), WIRE, 0.75 * WIRE, RUST,
                "tail")


def felinaroi(src, out):
    k = Kit(src, coat="metal")
    body(k)
    k.build(voxel=0.0068, smooth=3, band=0.006, wband=0.04)
    k.eye_states(lambda st: fl.eye(k, HEAD, st, S))
    k.export(out)


if __name__ == "__main__":
    felinaroi(*args())
