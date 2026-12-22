# Stimalaur's Tale Form (plan 46 · CP12b, the Solomonar's tale: the lake dragon the wizard calls up into the storm):
# Stimalaur's own sculpt (stimara.py's lake_dragon with great=True, untouched, run through variant()) under the storm:
#   blender --background --factory-startup --python sculpts/stimalaurtale.py -- <the export's Stimalaur-Tale.glb> <out.glb>
#
# The brief (CP12b): a thundercloud over its crown with lightning, one at the tail fin. So: a storm-dark thundercloud
# caught on the tips of its crown of ice, bolts striking down from it on either side clear of the face, and a smaller one
# over the tail's fan with a bolt of its own; the fins a storm's blue in place of aqua, the flecks of its skin darker. The
# face and eyes are the base's to the digit (its KIT: eyes.* lines). The clouds' places are read off the base's own antlers
# and fan, so they stay with them. The form's export has the species' skeleton unchanged.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling

t = sibling("taleform")
b = sibling("stimara")

STORM = dict(fin="#5F9CB8", finlit="#A3CFE6", findark="#2F6180", vein="#24516E")
CLOUDTOP, CLOUDLOW, LIGHTNING = "#A2AABF", "#474F66", "#DDF4FF"


def thunder(k, name, c, r, bone, seed, bolts):
    """A thundercloud about c, dark below, and its bolts, each through places told from its middle."""
    c = np.array(c, float)
    k.add(name, t.cloud(c, r, n=7, seed=seed), CLOUDTOP, bone, fuse=False, surface="leather")
    k.add(name + "low", t.cloud(c + (0, 0, -0.2 * r), r * 0.9, n=5, seed=seed + 1, flat=0.42), CLOUDLOW, bone, fuse=False, surface="leather")
    k.add(name + "bolts", t.joined([t.bolt([c + np.array(p) for p in P], w=w) for w, *P in bolts]), LIGHTNING, bone, fuse=False, glow=LIGHTNING, surface="shell")


def own(k):
    crown = b.HEAD(b.hg(640, 90, 0.0))                              # between the tips of its antlers
    thunder(k, "tcloud", crown + (0, 0, 0.035), 0.15, "head", 182,
            [(0.0125, (0.085, -0.03, -0.03), (0.135, -0.045, -0.09), (0.1, -0.035, -0.12), (0.155, -0.05, -0.22)),
             (0.0125, (-0.085, -0.01, -0.03), (-0.13, -0.015, -0.09), (-0.095, -0.01, -0.125), (-0.15, -0.02, -0.225)),
             (0.011, (0.0, 0.07, -0.03), (0.02, 0.11, -0.1), (-0.015, 0.115, -0.13), (0.02, 0.16, -0.235))])
    fan = b.at(205, 108, -0.31)                                      # over the curl of its tail
    thunder(k, "ttail", fan + (0, 0, 0.045), 0.1, "tail", 184,
            [(0.011, *[b.SEEN(r, z, e) for r, z, e in ((0.05, -0.02, 0.05), (0.075, -0.075, 0.075), (0.045, -0.1, 0.08), (0.085, -0.185, 0.085))]),
             (0.011, *[b.SEEN(r, z, e) for r, z, e in ((-0.045, -0.02, -0.05), (-0.08, -0.07, -0.075), (-0.05, -0.095, -0.08), (-0.09, -0.175, -0.085))])])


if __name__ == "__main__":
    src, out = args()
    variant("stimara", "lake_dragon", src, out, own=own, great=True, pal=STORM)
