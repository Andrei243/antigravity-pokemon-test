# Lupodac's Tale Form (plan 46 · CP12b, the tale of the Dacian wolf-standard, the draco carried before the host):
# Lupodac's own sculpt (lupodac.py, untouched, run through variant()) as the standard's wolf:
#   blender --background --factory-startup --python sculpts/lupodactale.py -- <the export's Lupodac-Tale.glb> <out.glb>
#
# The brief (CP12b): a draco banner on a pole; the mane a crimson war cloak. So: the great dark mane, its ruffle and
# its withers turned a deep war crimson, and strapped across the shoulders a dark pole rising up and back with the
# draco on its head: a bronze wolf's head, jaws open, and behind it the windsock of the standard streaming back in
# bands of crimson and bone white. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's
# export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube, ell, hull, unit

t = sibling("taleform")
spike = sibling("lupling").spike

CRIMSON, POLE, BRONZE, BRONZE2, CLOTH, WHITE = "#8E1C26", "#3A2A1E", "#C08A3E", "#8A5A26", "#A2202C", "#EFE6D2"


def own(k):
    for prefix in ("mane", "ruffle", "withers"):
        t.recolour(k, prefix, CRIMSON)
    # the strap across the shoulders and the pole rising behind the mane, up and back
    k.add("tstrap", tube([(0.105, -0.08, 0.47), (0.06, -0.03, 0.555), (0.0, -0.01, 0.57), (-0.06, -0.03, 0.555),
                          (-0.105, -0.08, 0.47)], [0.016] * 5, seg=10), BRONZE2, "body", fuse=False, surface="leather")
    foot, top = np.array((0.07, -0.02, 0.5)), np.array((0.12, 0.13, 0.98))
    k.add("tpole", tube([foot, top], [0.014, 0.012], seg=12), POLE, "body", fuse=False, surface="shell")
    # the draco's head, facing forward on the pole's top: a skull, a long snout, open jaws, ears laid back
    h = top + np.array((0.0, -0.02, 0.03))
    parts = [ell(h, (0.04, 0.05, 0.036)), ell(h + (0, -0.06, -0.002), (0.024, 0.05, 0.018), rot=(-10, 0, 0)),
             ell(h + (0, -0.05, -0.03), (0.02, 0.045, 0.009), rot=(14, 0, 0))]
    for s in (1, -1):
        parts.append(spike(h + (0.022 * s, 0.01, 0.025), (0.3 * s, 0.6, 1), 0.05, 0.016, 0.008))
        parts.append(spike(h + (0.015 * s, -0.09, -0.012), (0, -0.1, -1), 0.016, 0.005, 0.004))
    k.add("tdraco", t.joined(parts), BRONZE, "body", fuse=False, surface="metal")
    # the windsock streaming back from the jaws' hinge, in bands, widening a little and then tapering, waving
    path = [h + (0, 0.035, -0.01)]
    for i in range(1, 9):
        f = i / 8
        path.append(h + np.array((0.03 * math.sin(f * 5.0), 0.035 + 0.34 * f, -0.01 - 0.12 * f - 0.03 * math.sin(f * 4))))
    r = [0.03, 0.034, 0.036, 0.034, 0.03, 0.025, 0.019, 0.012, 0.006]
    for j in range(4):
        seg = path[2 * j:2 * j + 3]
        rad = r[2 * j:2 * j + 3]
        k.add(f"tsock{j}", tube(seg, rad, seg=14), CLOTH if j % 2 == 0 else WHITE, "body", fuse=False,
              surface="cloth")


if __name__ == "__main__":
    src, out = args()
    variant("lupodac", "lupodac", src, out, recolor={}, own=own)
