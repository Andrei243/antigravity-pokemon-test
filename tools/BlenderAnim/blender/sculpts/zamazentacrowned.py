# Zamazenta-Crowned (the Crowned Shield) built by zamazenta.py's and zacian.py's functions (sibling("zamazenta_first"),
# sibling("zacian_first")) on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zamazentacrowned.py -- <the export's Zamazenta-Crowned.glb> <out.glb>
#
# The base with changes (the two skeletons are the same bone for bone): Zamazenta's red trunk, grey legs with blue
# boots, hooves, neck, face, mask, eyes, ragged fur, scars, the great blue plume and the blue tail kept as the base
# makes them. From the references, what the crown adds, largest first: a great shield covering the chest from under
# the jaw nearly to the knees, red framed in pale gold with gold flames branching over it, pointed below, its upper
# edges rising beside the head; two broad gold plates a side swept up and back from the shoulders, a red flame
# along each; a helm, the ears gold crown points with a black line down each, gold flares sweeping back from the
# cheeks where the base has blue locks, the brow red with a blue chevron. The blue beard is hidden by the shield in
# the pictures and is left out; the base's cheek locks become the gold flares.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, slab, blade, polygon, outward, unit, args, sibling

Z = sibling("zacian_first")
M = sibling("zamazenta_first")

C = dict(M.C)
C.update(gold="#F0DE88", gold2="#D6B85A", shieldred="#D63A48", line="#F2F2F6")
F = M.F


def add_plume(k, F, blue, blue2):
    """The base's great blue plume over the neck (zamazenta.add_plume's first half: no cheek locks, no beard)."""
    H = F["H"]
    path = [H + (0, 0.05, 0.06), H + (0, 0.1, 0.15), H + (0, 0.2, 0.2), H + (0, 0.31, 0.17), H + (0, 0.39, 0.08),
            H + (0, 0.43, -0.01)]
    k.add("plume", blade(path, [0.07, 0.092, 0.095, 0.082, 0.06, 0.028], (1, 0, 0), 0.6), blue, "head")
    for j, (t, d, ln) in enumerate(((2, (0.3, 0.5, 1), 0.07), (3, (-0.3, 0.9, 0.6), 0.075), (4, (0.3, 1, 0.1), 0.07),
                                    (5, (0, 0.6, -0.8), 0.06))):
        k.add(f"plumetip{j}", Z.tuft(path[t] + (0, 0.02, 0.01), d, ln, 0.034, 0.017), blue2 if j % 2 else blue, "head",
              fuse=False, surface="fur")


def add_helm(k, F, C):
    """Gold flares back from the cheeks, a black line down each gold ear, a blue chevron on the red brow."""
    H = F["H"]
    for s, nm in ((1, "R"), (-1, "L")):
        for j, (o, d, ln, w) in enumerate((((0.072, 0.02, 0.0), (0.7, 0.75, 0.3), 0.17, 0.05),
                                           ((0.07, 0.0, -0.045), (0.6, 0.8, -0.25), 0.15, 0.046),
                                           ((0.06, 0.05, 0.045), (0.5, 0.75, 0.6), 0.14, 0.042))):
            k.add(f"flare{j}{nm}", Z.tuft(H + (s * o[0], o[1], o[2]), (s * d[0], d[1], d[2]), ln, w, 0.022),
                  C["gold"] if j != 1 else C["gold2"], "head", fuse=False, surface="metal")
    # The blue chevron on the brow (in every state)
    p, n = Z.R.on_ell(H, F["HR"], (0, -0.6, 0.8))
    k.decal(p, n, (0.05, 0.03), C["blue"], up=unit(0, 0.6, 0.8), eps=0.0025,
            outline=polygon([(0, 0.25), (1, 0.95), (1, 0.35), (0.12, -0.35), (0.12, -1), (-0.12, -1), (-0.12, -0.35),
                             (-1, 0.35), (-1, 0.95)]), rings=12, segs=72)
    # A black line down the face of each ear
    for s in (1, -1):
        b0 = H + np.array([0.042 * s, 0.03, 0.055])
        tip = b0 + np.array([0.02 * s, 0.035, 0.1])
        a, b = b0 + (tip - b0) * 0.25, b0 + (tip - b0) * 0.8
        k.add("earline" + ("R" if s > 0 else "L"),
              outward(blade([a + (0, -0.017, 0), b + (0, -0.01, 0)], [0.01, 0.007], unit(0.2 * s, 1, -0.4), 0.6)),
              C["mask"], "head", fuse=False, surface="metal")


def add_shield(k, C):
    """The shield over the chest, folded down its middle so each half faces the front camera's side: a gold field
    with a red one inset, gold flames over the red; pointed below, its upper edges rising beside the head."""
    o = np.array([0.0, -0.335, 0.0])
    ex = unit(1, 0.42, 0)
    ez = (0, 0, 1)
    half = [(0, 0.12), (0.12, 0.25), (0.175, 0.42), (0.17, 0.6), (0.135, 0.74), (0.1, 0.66), (0.05, 0.6), (0, 0.585)]
    k.add("shield", slab(half, o, ex, ez, 0.03), C["gold"], "body", fuse=False, mirror=True, surface="metal")
    red = [(0, 0.17), (0.105, 0.28), (0.15, 0.43), (0.145, 0.57), (0.11, 0.64), (0.06, 0.575), (0, 0.555)]
    k.add("shieldred", slab(red, o, ex, ez, 0.04), C["shieldred"], "body", fuse=False, mirror=True, surface="metal")
    for j, fl in enumerate(([(0, 0.2), (0.025, 0.3), (0.02, 0.5), (0, 0.545)],
                            [(0.02, 0.34), (0.13, 0.46), (0.14, 0.5), (0.045, 0.42)],
                            [(0.02, 0.24), (0.1, 0.3), (0.11, 0.34), (0.03, 0.31)],
                            [(0.03, 0.5), (0.11, 0.6), (0.09, 0.62), (0.025, 0.56)])):
        k.add(f"shieldflame{j}", slab(fl, o, ex, ez, 0.05), C["gold"], "body", fuse=False, mirror=True,
              surface="metal")


def add_plates(k, C):
    """Two broad gold plates a side swept up and back from the shoulder, a red flame along each."""
    root = np.array([0.11, -0.16, 0.5])
    for i, (d, L, w, off) in enumerate((((0.42, 0.55, 0.72), 0.38, 0.12, (0, 0, 0)),
                                        ((0.45, 0.82, 0.36), 0.33, 0.1, (0, 0.06, -0.04)))):
        d = unit(*d)
        n = unit(1.0, -0.35, -0.2)
        ez = np.cross(n, d)
        p = root + np.array(off)
        outline = [(0, -w * 0.45), (0.4 * L, -w * 0.55), (0.85 * L, -w * 0.25), (L, 0.05 * w), (0.75 * L, w * 0.4),
                   (0.55 * L, w * 0.3), (0.45 * L, w * 0.58), (0.15 * L, w * 0.5), (0, w * 0.4)]
        k.add(f"plate{i}", slab(outline, p, d, ez, 0.03), C["gold"], "body", fuse=False, mirror=True, surface="metal")
        flame = [(0.1 * L, -w * 0.12), (0.6 * L, -w * 0.2), (0.88 * L, -w * 0.05), (0.62 * L, w * 0.06),
                 (0.45 * L, w * 0.22), (0.1 * L, w * 0.12)]
        k.add(f"plateflame{i}", slab(flame, p, d, ez, 0.038), C["shieldred"], "body", fuse=False, mirror=True,
              surface="metal")


def zamazentacrowned(src, out):
    k = Kit(src, coat="fur")
    Z.add_trunk(k, F, C["coat"])
    Z.add_legs(k, F, C["coat"], C["leg"], C["hoof"], scale=1.08)
    Z.add_neck(k, F, C["coat"])
    Z.add_head(k, F, C["coat"], C["face"], C["nose"], ears=True, ear_color=C["gold"])
    for p in k.parts:
        if p["name"] in ("earR", "earL"):
            p["surface"] = "metal"
    add_plume(k, F, C["blue"], C["blue2"])
    Z.add_back_fur(k, F, (C["coat"], C["deep"]), z=0.56)
    Z.add_skirt(k, F, (C["deep"], C["coat"]))
    M.add_boots(k, F, C["blue"], C["blue2"])
    add_helm(k, F, C)
    add_shield(k, C)
    add_plates(k, C)
    Z.add_scars(k, F, C["face"])
    Z.add_mask(k, F, C["mask"])
    Z.add_tail(k, C["blue"], C["blue2"], base=(0.0, 0.27, 0.51))
    k.build(voxel=0.0075, band=0.004)
    k.eye_states(lambda s: Z.eyes(k, F, s, C))
    k.export(out)


if __name__ == "__main__":
    zamazentacrowned(*args())
