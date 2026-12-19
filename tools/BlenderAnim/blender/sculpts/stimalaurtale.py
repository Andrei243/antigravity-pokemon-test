# Stimalaur's Tale Form (plan 46 · CP12b, the Solomonar's tale: the lake dragon the wizard calls up into the storm):
# Stimalaur's own sculpt (stimara.py's lake_dragon with great=True, untouched, run through variant()) under the storm:
#   blender --background --factory-startup --python sculpts/stimalaurtale.py -- <the export's Stimalaur-Tale.glb> <out.glb>
#
# The brief (CP12b): a thundercloud over its crown with lightning, one at the tail fin. So: a small storm-dark
# thundercloud hanging over the crown of ice-blue horns with bolts striking down to it, and a smaller one over the
# tail's fan with a bolt of its own; the fins a stormier aqua. The face and eyes are the base's to the digit (its KIT:
# eyes.* lines). Stimalaur's script builds through Stimara's lake_dragon(great=True), so variant() calls that. The
# form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling

t = sibling("taleform")

RECOLOR = {
    "#8CDAD2": "#86C2D6",      # the fins, a stormier aqua
    "#5DB8B4": "#5A98B4",
}
CLOUDTOP, CLOUDLOW, LIGHTNING = "#A8B0C2", "#4E566A", "#D8F2FF"

HC = np.array([0.0, -0.335, 0.875])       # the head's middle (stimara.lake_dragon)


def own(k):
    c = HC + (0.0, 0.04, 0.24)
    k.add("tcloud", t.cloud(c, 0.12, n=7, seed=182), CLOUDTOP, "head", fuse=False, surface="leather")
    k.add("tcloudlow", t.cloud(c + (0, 0, -0.025), 0.105, n=6, seed=183, flat=0.4), CLOUDLOW, "head", fuse=False,
          surface="leather")
    bolts = [t.bolt([c + (0.05, -0.02, -0.04), c + (0.08, -0.03, -0.08), c + (0.06, -0.01, -0.11),
                     c + (0.1, -0.02, -0.16)], w=0.011),
             t.bolt([c + (-0.05, 0.02, -0.04), c + (-0.07, 0.04, -0.09), c + (-0.05, 0.05, -0.12),
                     c + (-0.09, 0.07, -0.17)], w=0.01)]
    k.add("tbolts", t.joined(bolts), LIGHTNING, "head", fuse=False, glow=LIGHTNING, surface="shell")
    # the tail's: a smaller cloud over the fan at its tip, a bolt down to it
    tc = np.array((0.12, 0.74, 0.97))
    k.add("ttailcloud", t.cloud(tc, 0.085, n=6, seed=184), CLOUDTOP, "tail", fuse=False, surface="leather")
    k.add("ttailcloudlow", t.cloud(tc + (0, 0, -0.02), 0.075, n=5, seed=185, flat=0.4), CLOUDLOW, "tail", fuse=False,
          surface="leather")
    k.add("ttailbolt", t.bolt([tc + (0.01, -0.01, -0.03), tc + (0.04, -0.02, -0.07), tc + (0.02, -0.01, -0.1),
                               tc + (0.05, -0.03, -0.15)], w=0.01), LIGHTNING, "tail", fuse=False, glow=LIGHTNING,
          surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("stimara", "lake_dragon", src, out, recolor=RECOLOR, own=own, great=True)
