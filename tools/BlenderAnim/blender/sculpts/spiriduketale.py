# Spiriduke's Tale Form (plan 46 · CP12a, the hearth sprite's tale): Spiriduke's own sculpt (spiriduke.py,
# untouched, run through variant()) with its smoke turned to flame:
#   blender --background --factory-startup --python sculpts/spiriduketale.py -- <the export's Spiriduke-Tale.glb> <out.glb>
#
# The brief (CP12a): its smoke turned to flame, its lamp blazing. So: the grey smoke of its lower body and its wisps
# turned to fire, orange darkening to ember red, the wisps alight, and over the lamp a blaze of three tongues of flame
# where a small flame stood. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export
# has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, srgb, flame

t = sibling("taleform")

RECOLOR = {
    "#8E8886": "#F28A2E",      # the smoke, flame
    "#6E6866": "#C8421E",      # its darker eddies, embers
}
FIRE, HEART = "#FF8A2A", "#FFE08A"


def own(k):
    for p in k.parts:          # the wisps alight
        if p["name"].startswith("wisp"):
            p["glow"] = "#F28A2E"
    lo, hi, mid = t.box(k, "flame")
    base = np.array([mid[0], mid[1], lo[2] + 0.004])
    tongues, hearts = [], []
    for i, (dx, h, lean) in enumerate(((0.0, 0.15, 0.15), (-0.026, 0.1, -0.35), (0.026, 0.11, 0.35))):
        d = np.array([dx * 3, 0, 1.0])
        tongues.append(flame(base + (dx, 0, 0), d, h, 0.06 if i == 0 else 0.042, thick=0.016, lean=lean))
        hearts.append(flame(base + (dx, -0.006, 0.004), d, h * 0.62, (0.06 if i == 0 else 0.042) * 0.55, thick=0.02,
                            lean=lean))
    k.add("taleblaze", t.joined(tongues), FIRE, "armR", fuse=False, glow=FIRE)
    k.add("taleblazeheart", t.joined(hearts), HEART, "armR", fuse=False, glow=HEART)


if __name__ == "__main__":
    src, out = args()
    variant("spiriduke", "spiriduke", src, out, recolor=RECOLOR, own=own, skip=("flame",))
