# Spiriduke's Tale Form (plan 46 · CP12a, the hearth sprite's tale): Spiriduke's own sculpt (spiriduke.py, run through
# variant()) with its smoke turned to flame:
#   blender --background --factory-startup --python sculpts/spiriduketale.py -- <the export's Spiriduke-Tale.glb> <out.glb>
#
# The brief (CP12a): its smoke turned to flame, its lamp blazing. The body below the waistcoat runs from gold to ember red in
# place of grey, tongues of fire stand off its flanks and its curls, and on the lamp three tall tongues burn round a white
# heart where the one small flame stood. Face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's export
# has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, flame, unit

sd = sibling("spiriduke")

FIRE = dict(top="#F4B04A", mid="#F0842C", dark="#CF4520", light="#FFCB5C", spark="#FFF0B0")
RED, ORANGE, GOLD, PALE = "#F0521F", "#FF8E2E", "#FFC64A", "#FFF2BE"


def tongue(k, name, p, d, h, w, lean, bone, colours=(RED, GOLD), thick=0.02):
    """A tongue of fire and its heart, a little nearer the front camera and seen from behind too."""
    p, d = np.array(p, float), unit(*d)
    k.add(name, flame(p, d, h, w, thick=thick, lean=lean), colours[0], bone, fuse=False, glow=colours[0])
    k.add(name + "heart", flame(p + d * h * 0.04, d, h * 0.6, w * 0.58, thick=thick * 1.7, lean=lean * 0.9), colours[1], bone, fuse=False, glow=colours[1])


def blaze(k):
    """The lamp alight: three tongues, the middle one tallest, and a white heart at their foot."""
    P, r = sd.LAMP + (0, 0, -0.006), sd.R_
    for i, (o, h, w, lean, a) in enumerate(((-0.022, 0.125, 0.056, -0.3, -0.34), (0.022, 0.135, 0.058, 0.3, 0.3), (0.0, 0.2, 0.078, 0.18, 0.0))):
        tongue(k, f"blaze{i}", P + r * o + sd.FACE * (0.008 * (i == 2)), r * a + (0, 0, 1), h, w, lean, sd.LAMPBONE, (ORANGE if i == 2 else RED, GOLD))
    k.add("blazecore", flame(P + sd.FACE * 0.012, (0, 0, 1), 0.075, 0.036, thick=0.046, lean=0.14), PALE, sd.LAMPBONE, fuse=False, glow=PALE)


def own(k):
    """The fire that stands off it below the waistcoat, by the picture's own pixels."""
    for i, (x, y, away, a, h, w, lean) in enumerate(((388, 742, 0.02, -0.5, 0.12, 0.055, -0.3), (430, 806, -0.03, -0.75, 0.11, 0.05, -0.32), (580, 738, 0.0, 0.42, 0.1, 0.048, 0.3), (548, 812, -0.03, 0.5, 0.1, 0.046, 0.3), (470, 792, -0.105, -0.12, 0.1, 0.05, 0.22), (512, 846, -0.075, 0.2, 0.085, 0.042, 0.26), (424, 886, -0.01, -0.9, 0.075, 0.036, -0.3), (600, 868, -0.02, 0.8, 0.07, 0.036, 0.3))):
        tongue(k, f"lick{i}", sd.PX.flat(x, y, away), sd.R_ * a + (0, 0, 1), h, w, lean, "tail", (RED if i % 2 else ORANGE, GOLD), thick=0.022)


if __name__ == "__main__":
    src, out = args()
    variant("spiriduke", "spiriduke", src, out, recolor={}, own=own, air=FIRE, hearth=blaze)
