# Zacian-Crowned (the Crowned Sword) built by zacian.py's functions (sibling("zacian_first")) on the skeleton and clips of
# the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zaciancrowned.py -- <the export's Zacian-Crowned.glb> <out.glb>
#
# The base with changes (the two skeletons are the same bone for bone): Zacian's trunk, legs, hooves, neck, face,
# mask, eyes, mane, ragged blue fur, scars and tail kept as zacian.py makes them. From the references, what the crown
# adds, largest first: a fan of four long pale-gold blades a side rising up and back from the shoulders like wings,
# blue fur standing between their roots, a gold plate over each shoulder; a great gold sword held crosswise in the
# jaws, its hilt out past the far side of the muzzle and its blade running back along the +X flank, a rose line down
# its middle; a gold helm over the head (the head's top in gold, the ears gold crown points, a middle point and small
# side points, gold cheek guards back along the jaw, a red mark down the brow); the braids become a salmon-pink sash
# hugging each flank from the chest to the rump and trailing out behind; the tail a lighter salmon brush.
# (The sculptor's comments speak of a rose glowing blade: the pictures' blade is gold with a pink line, not a light.)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, ribbon, polygon, outward, unit, args, sibling

Z = sibling("zacian_first")

C = dict(Z.C)
C.update(gold="#EED97A", gold2="#C9A64C", sash="#EE8A78", sash2="#D8705E", tail="#E07C6C", tail2="#C6655A",
         rose="#E8788A", crest="#D8485A")
F = dict(Z.F)


def blade_outline(L, w):
    """A long jagged blade of armour: broad at its root, a step in its back edge, a point at its end."""
    return [(0, -w * 0.45), (0.35 * L, -w * 0.55), (0.78 * L, -w * 0.32), (L, 0.0), (0.82 * L, w * 0.42),
            (0.6 * L, w * 0.3), (0.55 * L, w * 0.62), (0.25 * L, w * 0.56), (0, w * 0.42)]


def add_wings(k, C):
    """Four gold blades a side from the shoulder, up, back and a little out: the form's largest mass."""
    root = np.array([0.085, -0.12, 0.53])
    fan = (((0.32, 0.42, 0.85), 0.5, 0.085, (0, 0, 0)), ((0.38, 0.66, 0.66), 0.47, 0.08, (0, 0.04, -0.01)),
           ((0.38, 0.84, 0.42), 0.41, 0.074, (0, 0.09, -0.02)), ((0.32, 0.95, 0.12), 0.32, 0.066, (0, 0.15, -0.03)))
    for i, (d, L, w, off) in enumerate(fan):
        d = unit(*d)
        o = root + np.array(off)
        n = unit(1.0, -0.3, -0.25)
        ez = np.cross(n, d)
        k.add(f"wing{i}", slab(blade_outline(L, w * 1.2), o, d, ez, 0.026), C["gold"], "body", fuse=False, mirror=True,
              surface="metal")
        w = w * 1.2
        stripe = [(0.12 * L, -w * 0.1), (0.7 * L, -w * 0.06), (0.85 * L, w * 0.04), (0.5 * L, w * 0.14), (0.12 * L, w * 0.12)]
        k.add(f"wingline{i}", slab(stripe, o, d, ez, 0.032), C["gold2"], "body", fuse=False, mirror=True,
              surface="metal")
    # Blue fur standing up between the blades' roots
    for j, (d, ln) in enumerate((((0.3, 0.5, 0.8), 0.17), ((0.35, 0.8, 0.5), 0.15), ((0.2, 0.3, 1.0), 0.13))):
        k.add(f"wingfur{j}", Z.tuft(root + (0.0, 0.03 + 0.03 * j, -0.02), d, ln, 0.034, 0.017),
              C["coat"] if j % 2 == 0 else C["deep"], "body", fuse=False, mirror=True, surface="fur")
    # The gold plate over the shoulder, where the blades are rooted
    k.add("pauldron", slab([(-0.07, -0.02), (-0.04, 0.05), (0.04, 0.065), (0.08, 0.02), (0.06, -0.05), (-0.03, -0.06)],
                           (0.128, -0.15, 0.5), (0, 1, 0), (-0.35, 0, 1), 0.03), C["gold"], "body", fuse=False,
          mirror=True, surface="metal")


def add_helm(k, F, C):
    """The helm's own points and guards over Zacian's head (whose top is already gold)."""
    H = F["H"]
    k.add("crownmid", Z.tuft(H + (0, -0.03, 0.07), (0, 0.25, 1), 0.11, 0.03, 0.017), C["gold"], "head", fuse=False,
          surface="metal")
    for s, nm in ((1, "R"), (-1, "L")):
        k.add("crownside" + nm, Z.tuft(H + (s * 0.07, 0.03, 0.04), (s * 0.8, 0.5, 0.6), 0.075, 0.026, 0.015), C["gold"],
              "head", fuse=False, surface="metal")
        for j, (o, d, ln) in enumerate((((0.072, 0.0, -0.035), (0.45, 0.8, -0.35), 0.1),
                                        ((0.064, 0.04, -0.06), (0.4, 0.75, -0.6), 0.08))):
            k.add(f"guard{j}{nm}", Z.tuft(H + (s * o[0], o[1], o[2]), (s * d[0], d[1], d[2]), ln, 0.03, 0.016),
                  C["gold"], "head", fuse=False, surface="metal")
    # The red mark down the brow (a patch on the fused head, in every state)
    p, n = Z.R.on_ell(H, F["HR"], (0, -0.62, 0.79))
    k.decal(p, n, (0.03, 0.05), C["crest"], up=unit(0, 0.6, 0.8), eps=0.0025,
            outline=polygon([(0, 1), (0.9, 0.35), (0.35, -0.2), (0, -1), (-0.35, -0.2), (-0.9, 0.35)]), rings=12,
            segs=60)


def add_sword(k, C):
    """The sword held crosswise in the jaws: the grip through the mouth, the hilt's flourish past the -X cheek, the
    guard at the +X cheek and the blade back along the +X flank, its flat face turned outward."""
    y, z = -0.43, 0.695
    k.add("grip", outward(tube([(-0.09, y, z), (0.065, y, z)], [0.016, 0.016])), C["gold2"], "head", fuse=False,
          surface="metal")
    a = np.array([-0.095, y, z])
    k.add("pommel", hull([a + p for p in ((0, -0.03, 0.03), (0, 0.03, 0.03), (0, -0.03, -0.03), (0, 0.03, -0.03),
                                          (-0.03, -0.05, 0.05), (-0.03, 0.0, 0.0), (-0.035, -0.055, -0.03))]),
          C["gold"], "head", fuse=False, surface="metal")
    g = np.array([0.07, y, z])
    k.add("guard", hull([g + p for p in ((-0.01, -0.02, 0.04), (0.01, -0.02, 0.04), (-0.01, 0.02, 0.035), (0.01, 0.02, 0.035),
                                         (-0.012, -0.02, -0.065), (0.012, -0.02, -0.065), (-0.01, 0.02, -0.055),
                                         (0.01, 0.02, -0.055), (0.0, 0.05, 0.0))]), C["gold"], "head", fuse=False,
          surface="metal")
    tip = np.array([0.185, 0.08, 0.44])
    d = tip - (g + (0.008, 0, 0)); L = float(np.linalg.norm(d)); d /= L
    ez = np.array([0.0, 0.25, 1.0])
    w = 0.062
    out_line = [(0, -w / 2), (0.15 * L, -w * 0.58), (0.86 * L, -w * 0.4), (L, 0.0), (0.86 * L, w * 0.4),
                (0.15 * L, w * 0.58), (0, w / 2)]
    k.add("swordblade", slab(out_line, g + (0.008, 0, 0), d, ez, 0.022), C["gold"], "head", fuse=False,
          surface="metal")
    k.add("fuller", slab([(0.05 * L, -w * 0.12), (0.8 * L, -w * 0.07), (0.88 * L, 0.0), (0.8 * L, w * 0.07),
                          (0.05 * L, w * 0.12)], g + (0.008, 0, 0), d, ez, 0.028), C["rose"], "head", fuse=False,
          surface="metal")


def add_sash(k, C):
    """The salmon sash hugging each flank from the chest to the rump and trailing out behind, its end a point."""
    pts = [(0.05, -0.3, 0.45), (0.122, -0.22, 0.41), (0.148, -0.08, 0.37), (0.15, 0.06, 0.37), (0.138, 0.19, 0.42),
           (0.12, 0.3, 0.51), (0.13, 0.4, 0.6), (0.15, 0.47, 0.66)]
    k.add("sash", ribbon(pts, [0.05, 0.085, 0.1, 0.1, 0.09, 0.075, 0.05, 0.0], thick=0.012, face=(1, 0, 0.05)),
          C["sash"], "body", fuse=False, mirror=True, surface="cloth")
    k.add("sashline", ribbon(pts[1:6], [0.02, 0.026, 0.026, 0.022, 0.0], thick=0.018, face=(1, 0, 0.05)), C["sash2"],
          "body", fuse=False, mirror=True, surface="cloth")


def zaciancrowned(src, out):
    k = Kit(src, coat="fur")
    Z.add_trunk(k, F, C["coat"])
    Z.add_legs(k, F, C["coat"], C["leg"], C["hoof"])
    Z.add_neck(k, F, C["coat"])
    Z.add_head(k, F, C["gold"], C["face"], C["nose"], ears=True, ear_color=C["gold"])
    for p in k.parts:
        if p["name"] in ("head", "earR", "earL"):
            p["surface"] = "metal"
    Z.add_mane(k, F, C["coat"], C["deep"])
    Z.add_back_fur(k, F, (C["coat"], C["deep"]))
    Z.add_skirt(k, F, (C["deep"], C["coat"]))
    add_wings(k, C)
    add_sash(k, C)
    add_helm(k, F, C)
    add_sword(k, C)
    Z.add_scars(k, F, C["face"])
    Z.add_mask(k, F, C["mask"])
    Z.add_tail(k, C["tail"], C["tail2"])
    k.build(voxel=0.0075, band=0.004)
    k.eye_states(lambda s: Z.eyes(k, F, s, C))
    k.export(out)


if __name__ == "__main__":
    zaciancrowned(*args())
