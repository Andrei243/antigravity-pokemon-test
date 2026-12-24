# Necrozma-Ultra (Ultra Necrozma) sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/necrozmaultra.py -- <Necrozma-Ultra.glb export> <out.glb>
#
# Another body: Necrozma's skeleton raised 0.104 with a pair of wing bones. Necrozma's script (sibling("necrozma_first")) is
# the example: its flat-faced helpers (point_along, box_along, hexring) and its way of making a prism.
# From the pictures: a dragon of golden light. Its largest masses are four wings, two a side, pale cream sails with
# scalloped trailing edges, each held by a gold strut along its leading edge that ends in a hooked claw (the upper
# pair's struts are its arms, raised out beside the head); then its legs, which end in great gold crystal prisms
# like Necrozma's hands, each with a point rising at its top and three gold claws below; a long pale tail sweeping
# down and out behind with a few spikes; a slender pale trunk with a pointed gold plate of facets down the chest; a
# small pale head under a gold crest with a peak and two horns swept up and out, sharp eyes under a gold V on the brow.
# Masses ranked from the pictures (3D, against the height 1): the wings (span 1.4 in the art's pose), the leg prisms
# (0.33 tall, 0.13 across each), the tail, the chest plate (0.2 tall), the head with its crest (0.22 tall).
# Bones: body (0, 0, 0.604); head (0, -0.02, 0.714); arms (+-0.06, 0, 0.684); wings (+-0.05, 0.04, 0.724); legs
# (+-0.05, 0, 0.524). The export stands 0.99 tall from 0.107 (it hovers): voxel 0.0065, the thickness floor 0.03.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, slab, srgb, unit, eye_look, polygon, on_ell, inside, args, sibling)

nz = sibling("necrozma_first")

LIGHT, SHADE = "#FBF5D8", "#EFE2A8"         # the body of light, and its shaded fold
GOLD, GOLDDEEP = "#F4CA22", "#D9A614"
SAIL = "#F9F1C6"
IRIS, PUPIL, INK = "#E23C46", "#3A0A14", "#5A4410"

HEAD = np.array([0.0, -0.035, 0.805])
HR = np.array([0.064, 0.06, 0.066])
CHEST = np.array([0.0, -0.005, 0.64])
HIP = np.array([0.05, 0.0, 0.53])
PRISM_TOP, PRISM_LOW = 0.41, 0.13
TOP_C, LOW_C = (0.125, -0.03), (0.145, -0.045)       # the prism leans out to its foot
PRISM_R = 0.078
VOXEL = 0.0065


def core(k):
    k.add("torso", ell(CHEST, (0.058, 0.045, 0.1)), LIGHT, "body")
    k.add("hips", ell((0, 0.005, 0.54), (0.06, 0.042, 0.045)), LIGHT, "body")
    k.add("neck", tube([CHEST + (0, -0.005, 0.07), HEAD + (0, 0.015, -0.05)], [0.03, 0.026]), LIGHT, "head")
    k.add("head", ell(HEAD, HR), LIGHT, "head")
    k.add("snout", ell(HEAD + (0, -0.04, -0.03), (0.032, 0.03, 0.026)), LIGHT, "head")
    # the thighs down into the prisms
    k.add("thigh", tube([HIP, (0.1, -0.02, 0.47), (TOP_C[0], TOP_C[1], PRISM_TOP - 0.01)], [0.042, 0.038, 0.034]),
          LIGHT, "leg{s}", mirror=True)
    # the tail, sweeping down behind and out to +X
    pts = [(0, 0.04, 0.53), (0.04, 0.13, 0.44), (0.12, 0.22, 0.31), (0.2, 0.28, 0.2), (0.27, 0.31, 0.13)]
    k.add("tail", tube(pts, [0.042, 0.034, 0.026, 0.019, 0.014]), LIGHT, "body")


def chest_plate(k):
    """The pointed gold plate of facets down the chest, and its darker middle ridge."""
    f = CHEST[1] - 0.042
    k.add("plate", hull([(x * s, y, z) for s in (1, -1) for x, y, z in
                         ((0.05, f + 0.01, 0.725), (0.062, f + 0.012, 0.66), (0.042, f + 0.004, 0.6),
                          (0.026, f + 0.03, 0.56), (0.03, f + 0.04, 0.7))]
                        + [(0, f - 0.022, 0.68), (0, f - 0.018, 0.6), (0, f + 0.0, 0.52), (0, f + 0.02, 0.745)]),
          GOLD, "body", fuse=False, surface="shell")
    k.add("ridge", nz.point_along((0, f - 0.016, 0.62), (0, -0.05, -1), 0.09, 0.024, 0.018), GOLDDEEP, "body",
          fuse=False, surface="shell")


def crest(k):
    """The gold crest over the head: a peak, and two horns swept up and out."""
    c = HEAD + np.array([0, 0.005, 0.0])
    k.add("crown", hull([c + (x * s, y, z) for s in (1, -1) for x, y, z in
                         ((0.056, -0.022, 0.043), (0.034, -0.056, 0.056), (0.052, 0.042, 0.038), (0.022, 0.0, 0.083))]
                        + [c + (0, -0.066, 0.048), c + (0, 0.055, 0.05)]), GOLD, "head", fuse=False,
          surface="shell")
    k.add("peak", nz.point_along(c + (0, -0.01, 0.078), (0, 0.25, 1.0), 0.1, 0.04, 0.03), GOLD, "head", fuse=False,
          surface="shell")
    k.add("horn", nz.point_along(c + (0.038, 0.0, 0.058), (0.75, 0.3, 0.6), 0.1, 0.034, 0.026), GOLDDEEP, "head",
          fuse=False, mirror=True, surface="shell")
    k.add("cheek", nz.point_along(c + (0.05, -0.01, -0.01), (0.8, 0.2, -0.25), 0.06, 0.028, 0.022), GOLDDEEP, "head",
          fuse=False, mirror=True, surface="shell")


def legs(k):
    """Each leg ends in a gold crystal prism like Necrozma's hand: a point at its top, three claws below."""
    def at(z):
        t = (PRISM_TOP - z) / (PRISM_TOP - PRISM_LOW)
        return (TOP_C[0] + (LOW_C[0] - TOP_C[0]) * t, TOP_C[1] + (LOW_C[1] - TOP_C[1]) * t)
    ry = PRISM_R * 0.85
    # a crystal: its top cut on a slant (higher at the outer side), widest below the middle, narrowing to its foot
    top = [(x, y, z + 0.06 * (x - at(PRISM_TOP)[0]) / PRISM_R)
           for x, y, z in nz.hexring(at(PRISM_TOP), PRISM_R * 0.85, ry * 0.85, PRISM_TOP)]
    mid_z = PRISM_LOW + 0.12
    k.add("prism", hull(top + nz.hexring(at(mid_z), PRISM_R * 1.08, ry * 1.08, mid_z)
                        + nz.hexring(at(PRISM_LOW), PRISM_R * 0.82, ry * 0.82, PRISM_LOW)
                        + [(TOP_C[0] - 0.015, TOP_C[1] - 0.01, PRISM_TOP + 0.05)]), GOLD, "leg{s}", fuse=False,
          mirror=True, surface="shell")
    k.add("prismpoint", nz.point_along((TOP_C[0] + 0.04, TOP_C[1], PRISM_TOP - 0.02), (0.3, 0.0, 1.0), 0.1, 0.045,
                                       0.034), GOLDDEEP, "leg{s}", fuse=False, mirror=True, surface="shell")
    c = at(PRISM_LOW)
    for i, t in enumerate((-1, 0, 1)):
        base = (c[0] + 0.04 * t, c[1] - 0.025, PRISM_LOW + 0.01)
        k.add(f"claw{i}", nz.point_along(base, (0.2 * t, -0.5, -0.85), 0.11, 0.036, 0.03), GOLD, "leg{s}",
              fuse=False, mirror=True, surface="shell")


def tail_spikes(k):
    for i, (p, d) in enumerate((((0.06, 0.16, 0.43), (0.3, 0.6, 0.75)), ((0.13, 0.23, 0.32), (0.4, 0.6, 0.7)),
                                ((0.2, 0.285, 0.215), (0.5, 0.55, 0.65)))):
        k.add(f"tailspike{i}", nz.point_along(p, d, 0.07 - 0.012 * i, 0.034, 0.026), SHADE, "body", fuse=False,
              surface="shell")


# --- the wings: two a side, each a pale sail held by a gold strut that ends in a hooked claw ----------------------------
WINGS = [
    # origin, outward, up in the sail's plane, the leading edge (a, b), the trailing edge back to the root
    dict(o=(0.06, 0.05, 0.74), ex=(1.0, 0.42, 0.0), ez=(0.0, 0.18, 1.0), bone="arm{s}",
         lead=[(0.0, 0.03), (0.1, 0.1), (0.2, 0.17), (0.29, 0.22)],
         trail=[(0.36, 0.24), (0.33, 0.16), (0.3, 0.1), (0.25, 0.1), (0.21, 0.04), (0.15, 0.05), (0.11, -0.01),
                (0.05, -0.01), (0.01, -0.03)]),
    dict(o=(0.055, 0.07, 0.67), ex=(1.0, 0.5, -0.3), ez=(-0.05, 0.25, 1.0), bone="wing{s}",
         lead=[(0.0, 0.03), (0.12, 0.08), (0.24, 0.1), (0.33, 0.09)],
         trail=[(0.41, 0.07), (0.35, 0.02), (0.31, -0.04), (0.25, -0.02), (0.21, -0.08), (0.15, -0.05), (0.1, -0.1),
                (0.05, -0.05), (0.01, -0.03)]),
]


def wings(k):
    for j, w in enumerate(WINGS):
        ex = unit(*w["ex"]); ez = np.array(w["ez"], float); ez = ez - ex * np.dot(ez, ex); ez /= np.linalg.norm(ez)
        o = np.array(w["o"], float)
        outline = w["lead"] + w["trail"]
        k.add(f"sail{j}", slab(outline, o, ex, ez, 0.02), SAIL, "wing{s}", fuse=False, mirror=True)
        # the strut along the leading edge, a little in front of the sail, and its hook curling back
        n = np.cross(ex, ez)
        def P(a, b):
            return o + a * ex + b * ez - n * 0.008
        a1, b1 = w["lead"][-1]
        pts = [P(*q) for q in w["lead"]] + [P(a1 + 0.04, b1 + 0.035), P(a1 + 0.035, b1 + 0.075),
                                            P(a1 + 0.0, b1 + 0.07)]
        k.add(f"strut{j}", tube(pts, [0.018, 0.017, 0.016, 0.015, 0.015, 0.014, 0.013]), GOLD, w["bone"], fuse=False,
              mirror=True, glow=GOLD, surface="shell")


# --- the face -------------------------------------------------------------------------------------------------------
CI, CP, CW, CL, CK = srgb(IRIS), srgb(PUPIL), srgb("#FFFFFF"), srgb(LIGHT), srgb(INK)
EYE = polygon([(1.0, 0.25), (0.2, 0.75), (-1.0, 0.15), (-0.3, -0.5), (0.5, -0.45)])


def eye_open(u, v):
    c = np.tile(CW, (len(u), 1))
    c[np.hypot((u + 0.1) / 0.75, v) < 0.62] = CI
    c[np.hypot((u + 0.1) / 0.75, v) < 0.34] = CP
    c[np.hypot(u - 0.2, v - 0.3) < 0.16] = CW
    return c


def brow(k):
    # the gold V on the brow, in every state
    p, n = on_ell(HEAD, HR, (0, -1, 0.33))
    k.decal(p, n, (0.032, 0.024), srgb(GOLD), outline=polygon([(-1, 1), (-0.55, 1), (0, -0.1), (0.55, 1), (1, 1),
                                                              (0, -1)]), eps=0.003, rings=16, segs=64)


def eyes(k, state):
    for s in (1, -1):
        p, n = on_ell(HEAD, HR, unit(0.42 * s, -1, 0.05))
        look = eye_look(state, eye_open, CL, CK, line=0.2)
        f = look if s > 0 else (lambda a, b, g=look: g(-a, b))
        k.decal(p, n, (0.028, 0.0145), f, up=unit(-0.3 * s, 0, 1), eps=0.0025,
                outline=EYE if s > 0 else polygon([(-a, b) for a, b in
                                                   [(1.0, 0.25), (0.2, 0.75), (-1.0, 0.15), (-0.3, -0.5), (0.5, -0.45)]]),
                rings=20, segs=56)


def necrozmaultra(src, out):
    k = Kit(src, coat="shell")
    core(k)
    chest_plate(k)
    crest(k)
    legs(k)
    tail_spikes(k)
    wings(k)
    # the body's shade: the waist and the tail's underside a little warmer
    k.paint(lambda P: inside(P[:, 2] - 0.5, 0.02) * (P[:, 1] > 0.02), SHADE, on=["tail"])
    brow(k)
    k.build(voxel=VOXEL, smooth=4, band=0.006, wband=0.05)
    k.eye_states(lambda st: eyes(k, st))
    k.export(out)


if __name__ == "__main__":
    necrozmaultra(*args())
