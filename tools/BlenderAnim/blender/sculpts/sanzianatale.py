# Sanziana's Tale Form (plan 46 · CP12a, the Sanziene's midsummer night): Sanziana's own sculpt (sanziana.py,
# untouched, run through variant()) with what the tale lights:
#   blender --background --factory-startup --python sculpts/sanzianatale.py -- <the export's Sanziana-Tale.glb> <out.glb>
#
# The brief (CP12a): a lit wreath of bedstraw sprigs, gold hair and gold wings. So: the gauzy white wings turned
# midsummer gold with deeper gold veins, the hair a brighter gold, and round the bedstraw crown a wreath of lit sprigs,
# small glowing star-flowers standing out of its clusters. The face, skin and eyes are the base's to the digit (its
# KIT: eyes.* lines). The form's export (like the species' own today) is the game's hand-built skeleton, which has no
# legs and no sprout: what sanziana.py puts on those bones goes on the body (the legs, under her skirt) and the head
# (the antennae) instead.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, ell, outward, sibling

t = sibling("taleform")

RECOLOR = {
    "#F3F3EF": "#F6D867",      # the wings' gauze, gold
    "#BFC2BC": "#C9961E",      # their veins
    "#E4C452": "#F2C433",      # the hair, a brighter gold
    "#C9A43C": "#D4A01C",
}
LIT, STARLIT = "#FFD24A", "#FFF0A0"     # the wreath's light
HC = np.array([0.0, -0.005, 0.785])


MOVED = {"legR": "body", "legL": "body", "sprout": "head"}     # nothing left on them since sanziana.py moved them itself


def own(k):
    for p in k.parts:
        p["bone"] = MOVED.get(p["bone"], p["bone"])
    sprigs, flowers = [], []
    for i in range(18):
        a = 2 * math.pi * (i + 0.5) / 18
        d = np.array([math.sin(a), -math.cos(a), 0])
        root = HC + np.array([0, 0.016, 0.092]) + d * np.array([0.096, 0.09, 0]) + (0, 0, 0.012 * math.cos(3 * a))
        out = np.array([d[0] * 0.75, d[1] * 0.75, 0.66]); out /= np.linalg.norm(out)
        sprigs.append(ell(root + out * 0.008, (0.011, 0.011, 0.011), sub=2))
        flowers.append(t.star(root + out * 0.02, out, 0.015))
    k.add("talewreath", outward(t.joined(sprigs)), LIT, "head", fuse=False, glow=LIT, surface="leaf")
    k.add("talewreathstars", outward(t.joined(flowers)), STARLIT, "head", fuse=False, glow=STARLIT, surface="leaf")


if __name__ == "__main__":
    src, out = args()
    variant("sanziana", "sanziana", src, out, recolor=RECOLOR, own=own)
