# Lunaroar (one of ours, plan 03 · D14: Roaring Moon at 254 by night) sculpted on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lunaroar.py -- <the export's Lunaroar.glb> <out.glb>
#
# The design (ours; the game's older sculptor, PokemonModels.Ours.Paldea.cs): Roaring Moon grown, near black where it
# was teal, its red belly and wings brighter; the crescent of wings broader and torn like old sails, their edges in
# long ragged shreds with a slit or two, dark battens running out through each; its mane gone a smoky grey and its
# crests become a crown of pale horns rising off the skull and curling forward over the brow. The body, arms, legs,
# tail, fringe, face and its angry eyes are roaringmoon.py's.
# The skeleton is Roaring Moon's grown by 1.04 across and 1.06 up and lifted 0.0146 (body (0, 0, 0.498), wing{s}
# (0.083, 0.01, 0.562), arm{s} (0.083, -0.083, 0.551), head (0, -0.083, 0.615), tail (0, 0.083, 0.435)): everything is
# authored in roaringmoon.py's space and laid onto it by vesselruin.py's scaled().
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import sculptkit
from sculptkit import Kit, tube, slab, unit, variant, sibling, args

rm = sibling("roaringmoon")
scaled = sibling("vesselruin").scaled

NIGHT, RED, DARKRED, MAROON, SMOKE, CLAW = "#26243A", "#EC2A3C", "#7C1222", "#4A1424", "#5C566A", "#D8D2DC"
HORN, HORNTIP, BATTEN = "#BDB4C8", "#ECE6F0", "#1A1820"

RECOLOR = {rm.TEAL: NIGHT, rm.RED: RED, rm.DARKRED: DARKRED, rm.FEATHER: MAROON, rm.MANE: SMOKE, rm.CLAW: CLAW}

GROW = 1.36                                  # the wings' breadth beyond the inner edge, against Roaring Moon's
SHREDS = [(0.05, 0.02), (0.075, 0.03), (0.04, 0.016), (0.085, 0.035), (0.05, 0.02), (0.065, 0.03), (0.045, 0.02),
          (0.07, 0.026), (0.035, 0.015)]        # each shred's length past the wing's body and its notch's depth
SLITS = (2, 5, 7)                              # after these shreds a narrow tear runs deep into the sail


def wing_outline():
    pts = [rm.polar(t, rm.RI) for t in np.linspace(rm.T0, rm.T1, 40)]
    n = len(SHREDS)
    edges = np.linspace(rm.T1, rm.T0, n + 1)
    for i, (ln, notch) in enumerate(SHREDS):
        a, b = edges[i], edges[i + 1]
        body = lambda t: rm.RI + rm.core(t) * GROW
        # down into the notch, out along the shred's leading edge to its point, back along its trailing edge
        if i > 0:                            # the first shred rises straight off the inner edge's end
            pts.append(rm.polar(a, body(a) - notch))
        if i in SLITS:
            pts.append(rm.polar(a - 1.2, body(a) - 0.13))
            pts.append(rm.polar(a - 2.4, body(a) - notch))
        tip = a + (b - a) * 0.62
        pts.append(rm.polar(a + (b - a) * 0.3, body(a) + ln * 0.45))
        pts.append(rm.polar(tip, body(tip) + ln))
        pts.append(rm.polar(a + (b - a) * 0.8, body(b) + ln * 0.25))
    pts.append(rm.polar(rm.T0, rm.RI + rm.core(rm.T0) * GROW))
    return pts


def to3(p):
    x, z = p
    return rm.ORIGIN + x * rm.EX + z * rm.EZ


def wings(k):
    k.add("sail", slab(wing_outline(), rm.ORIGIN, rm.EX, rm.EZ, 0.024), RED, "wing{s}", fuse=False, mirror=True,
          surface="fur")
    inner = [rm.polar(t, rm.RI - 0.004) for t in np.linspace(rm.T0 + 3, rm.T1 - 4, 30)] + \
            [rm.polar(t, rm.RI + 0.03) for t in np.linspace(rm.T1 - 4, rm.T0 + 3, 30)]
    k.add("sailband", slab(inner, rm.ORIGIN, rm.EX, rm.EZ, 0.03), DARKRED, "wing{s}", fuse=False, mirror=True,
          surface="fur")
    # the battens: out from the inner edge through each shred, standing on both faces of the sail
    edges = np.linspace(rm.T1, rm.T0, len(SHREDS) + 1)
    for i, (ln, _) in enumerate(SHREDS):
        a, b = edges[i], edges[i + 1]
        t = a + (b - a) * 0.6
        r0, r1 = rm.RI + 0.02, rm.RI + rm.core(t) * GROW + ln * 0.75
        pts = [to3(rm.polar(t + (a - b) * 0.08 * f, r0 + (r1 - r0) * f)) for f in (0.0, 0.5, 1.0)]
        k.add(f"batten{i}", tube(pts, [0.0165, 0.015, 0.007]), BATTEN, "wing{s}", fuse=False, mirror=True,
              surface="fur")


def crown(k):
    """Five pale horns off the skull, up and curling forward over the brow, the outer ones splayed."""
    HC = rm.HC
    for j, x in enumerate((-0.044, -0.022, 0.0, 0.022, 0.044)):
        sx = x / 0.044
        b = HC + (x, 0.03, 0.04)
        pts = [b, b + (x * 0.5, 0.0, 0.06), b + (x * 1.0, -0.035, 0.105 - 0.015 * abs(sx)),
               b + (x * 1.3, -0.085, 0.12 - 0.025 * abs(sx)), b + (x * 1.4, -0.12, 0.09 - 0.025 * abs(sx))]
        r = 0.017 if j == 2 else 0.014
        k.add(f"horn{j}", tube(pts, [r, r * 0.85, r * 0.65, r * 0.42, 0.003]), HORN, "head", fuse=False,
              surface="shell")
        k.add(f"horntip{j}", tube(pts[3:], [r * 0.43, 0.003]), HORNTIP, "head", fuse=False, surface="shell")


def own(k):
    wings(k)
    crown(k)


def lunaroar(src, out):
    sculptkit.Kit = scaled((1.04, 1.04, 1.06), (0.0, 0.0, 0.0146))
    try:
        variant("roaringmoon", "roaringmoon", src, out, recolor=RECOLOR,
                skip=("wing", "feather*", "wingband", "crest*"), own=own)
    finally:
        sculptkit.Kit = Kit


if __name__ == "__main__":
    lunaroar(*args())
