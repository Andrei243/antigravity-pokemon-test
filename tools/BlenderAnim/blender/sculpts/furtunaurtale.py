# Furtunaur's Tale Form (plan 46 · CP12b, the Solomonar's tale: the storm the wizard rides): Furtunaur's own sculpt
# (furtunaur.py, untouched, run through variant()) as the storm itself:
#   blender --background --factory-startup --python sculpts/furtunaurtale.py -- <the export's Furtunaur-Tale.glb> <out.glb>
#
# The brief (CP12b): a thundercloud and lightning on its back; the wings pale as thunderheads. So: the grey membrane of
# the wings and their cloud patches turned the pale white-grey of a thunderhead in sunlight, and over its back between
# the wings a thundercloud, pale above and storm-dark beneath, with bolts of lightning forking down from it past the
# flanks. The faces and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the species'
# skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling

t = sibling("taleform")

RECOLOR = {
    "#69748C": "#C8CDD8",      # the wings' membrane, a thunderhead's pale grey
    "#9AA4BA": "#EEF0F6",      # their cloud patches, white
}
CLOUDTOP, CLOUDLOW, LIGHTNING = "#E3E6EE", "#6C7488", "#BFE8FF"


def own(k):
    c = np.array((0.0, 0.09, 0.95))
    k.add("tcloud", t.cloud(c, 0.17, n=8, seed=241), CLOUDTOP, "body", fuse=False, surface="leather")
    k.add("tcloudlow", t.cloud(c + (0.0, 0.0, -0.035), 0.15, n=7, seed=242, flat=0.4), CLOUDLOW, "body", fuse=False,
          surface="leather")
    bolts = [
        t.bolt([(0.1, 0.03, 0.9), (0.15, 0.05, 0.84), (0.13, 0.08, 0.8), (0.2, 0.1, 0.72), (0.19, 0.13, 0.67),
                (0.24, 0.15, 0.6)], w=0.014),
        t.bolt([(0.15, 0.06, 0.84), (0.21, 0.02, 0.82), (0.25, 0.0, 0.76)], w=0.009),
        t.bolt([(-0.1, 0.14, 0.9), (-0.16, 0.12, 0.83), (-0.14, 0.17, 0.78), (-0.21, 0.19, 0.7), (-0.2, 0.23, 0.64)],
               w=0.013),
        t.bolt([(0.0, 0.2, 0.9), (0.04, 0.27, 0.84), (0.01, 0.31, 0.79), (0.06, 0.36, 0.72)], w=0.011),
    ]
    k.add("tbolts", t.joined(bolts), LIGHTNING, "body", fuse=False, glow=LIGHTNING, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("furtunaur", "furtunaur", src, out, recolor=RECOLOR, own=own)
