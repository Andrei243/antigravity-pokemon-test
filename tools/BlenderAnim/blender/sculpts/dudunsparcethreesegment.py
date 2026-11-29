# Dudunsparce (Three-Segment Form) on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dudunsparcethreesegment.py -- <Dudunsparce-Three-Segment.glb> <out.glb>
#
# The base with one segment more: dudunsparce.py is run through the kit's variant(), untouched, with its tail's stub
# left out, and this form's own laid on before its body is built. The head, the mouth, the spiral and the eyes are the
# base's to the digit (the head, seg1 and wing bones are the same in the two skeletons).
# From the references: behind the base's first segment a second blue ring with its cream saddle, carrying a third pair
# of white blade wings (smaller than the two pairs on the head); a second yellow segment behind it, on seg2; then the
# body rises nearly upright into the stub, which here ends in a point: the ridged yellow stub, its blue collar, and a
# blue cone on top (the two-segment form's stub is blunt).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, ell, tube, slab, lathe, ring_band, unit, inside, args

d2 = sibling("dudunsparce")
YELLOW, BLUE, PALE, WING, GROOVE = d2.YELLOW, d2.BLUE, d2.PALE, d2.WING, d2.GROOVE
SEG1 = d2.SEG1                               # the base's second segment, (0.035, 0.155, 0.09)

SEG2 = np.array([0.048, 0.295, 0.086])       # the third segment, on seg2, the body bending toward +X
SR2 = np.array([0.076, 0.09, 0.079])
RING2 = (0.042, 0.232)                      # the second ring's middle (x, y), square to the bend
STUB = np.array([0.08, 0.39, 0.15])          # the stub's base, the body risen to it
SD = unit(0.08, 0.2, 0.97)                  # nearly upright, leaning back


def stub(k):
    """The ridged yellow stub, its blue collar and the blue point on top."""
    L, R0, R1, lip = 0.1, 0.06, 0.046, 0.006
    cuts = [0.0, 0.034, 0.067, L]
    prof = [(0.0, -0.01), (R0, -0.01)]
    r = lambda s: R0 + (R1 - R0) * s / L
    for a, b in zip(cuts, cuts[1:]):
        if a > 0:
            prof.append((r(a) + lip, a))
        prof.append((r(b), b))
    prof.append((0.0, L))
    k.add("stub3", lathe(STUB, SD, prof, seg=44), YELLOW, "tail", fuse=False)
    for a in cuts[1:-1]:
        k.add(f"stubgroove{int(a * 1000)}", ring_band(STUB + SD * (a - 0.004), SD, r(a) + 0.0015, 0.006, thick=0.004,
                                                       nu=49), GROOVE, "tail", fuse=False)
    top = STUB + SD * (L - 0.004)
    k.add("stubcollar", lathe(top, SD, [(0.0, 0.0), (0.054, 0.0), (0.056, 0.011), (0.052, 0.026), (0.0, 0.026)], seg=44),
          BLUE, "tail", fuse=False)
    k.add("stubpoint", lathe(top + SD * 0.024, SD, [(0.0, 0.0), (0.04, 0.0), (0.03, 0.022), (0.012, 0.042), (0.0, 0.05)],
                             seg=44), BLUE, "tail", fuse=False)


def hind_wings(k):
    """The third pair: short white blades standing up and back from the second ring."""
    for side, sname in ((1, "R"), (-1, "L")):
        root = np.array([RING2[0] + 0.06 * side, RING2[1] + 0.01, 0.142])
        d = unit(0.5 * side, 0.55, 0.67)
        n = unit(0.75 * side, -0.3, -0.35)
        n = n - d * (n @ d); n /= np.linalg.norm(n)
        ex = np.cross(d, n)
        t = np.linspace(0, 1, 18)
        L, w = 0.085, 0.032
        half = w * np.sqrt(t) * (1 - t) ** 0.55 * 1.55
        outline = [(half[j], t[j] * L) for j in range(len(t))] + [(-half[j], t[j] * L) for j in range(len(t) - 2, 0, -1)]
        k.add(f"hindwing{sname}", slab(outline, root, ex, d, 0.018), WING, "seg2", fuse=False)


def own(k):
    # the second waist and its ring, the third segment, the body rising into the stub
    k.add("waist2", tube([SEG1 + (0, 0.07, 0), SEG2 + (0, -0.065, 0)], [0.068, 0.067]), YELLOW, "seg2")
    k.add("seg2", ell(SEG2, SR2), YELLOW, "seg2")
    k.add("riser", tube([SEG2 + (0, 0.05, 0.005), (0.07, 0.37, 0.1), STUB + (0, -0.002, -0.012)],
                        [0.07, 0.066, 0.062]), YELLOW, "tail")
    k.add("tailroot3", ell(STUB + (0, 0.0, -0.01), (0.064, 0.064, 0.05)), YELLOW, "tail")
    stub(k)
    hind_wings(k)
    ring = lambda P: inside(np.abs(P[:, 1] - RING2[1] + 0.2 * (P[:, 0] - RING2[0])) - 0.021, 0.003)
    k.paint(lambda P: ring(P) * (P[:, 2] < 0.2), BLUE, on=["waist2", "seg"])
    k.paint(lambda P: ring(P) * inside(0.133 - P[:, 2], 0.003), PALE, on=["waist2", "seg"])
    # the blue underside along the new parts
    k.paint(lambda P: inside(P[:, 2] - 0.058, 0.003) * (P[:, 1] > 0.2), BLUE, on=["waist2", "seg2", "riser"])


def three_segment(src, out):
    variant("dudunsparce", "dudunsparce", src, out, skip=("stub", "groove*", "collar", "tailroot"), own=own)


if __name__ == "__main__":
    three_segment(*args())
