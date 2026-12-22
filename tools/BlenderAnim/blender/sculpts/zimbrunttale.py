# Zimbrunt's Tale Form (plan 46 · CP12a, the aurochs of the mountain's tale): Zimbrunt's own sculpt (zimbrunt.py,
# untouched, run through variant()) of the mountain:
#   blender --background --factory-startup --python sculpts/zimbrunttale.py -- <the export's Zimbrunt-Tale.glb> <out.glb>
#
# The brief (CP12a): boulders on its hump, granite horns, an amber star. So: three boulders of grey stone bedded in
# the wool of the hump, the black horns turned speckled granite, and the pale star on the brow amber. The face and
# eyes are the base's to the digit (its KIT: eyes.* lines). The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, hull

t = sibling("taleform")

RECOLOR = {
    "#262428": "#8C8781",      # the horns, granite
    "#F2E8D2": "#F0A433",      # the star, amber
}
STONE, STONE2 = "#8E8A84", "#77736E"


def own(k):
    rs = np.random.RandomState(31)
    stones = ([], [])
    for i, (x, y, r) in enumerate(((0.0, -0.22, 0.12), (-0.16, -0.06, 0.1), (0.17, -0.02, 0.095))):
        z = t.top_at(k, x, y, "humppuff", "hump") - 0.1 * r
        P = rs.normal(size=(18, 3))
        P /= np.linalg.norm(P, axis=1, keepdims=True)
        P *= np.array([r, r * 0.9, r * 0.75]) * (0.85 + 0.25 * rs.rand(18, 1))
        stones[i % 2].append(hull(P + (x, y, z)))
    k.add("taleboulder", t.joined(stones[0]), STONE, "body", fuse=False, surface="shell")
    k.add("taleboulder2", t.joined(stones[1]), STONE2, "body", fuse=False, surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("zimbrunt", "zimbrunt", src, out, recolor=RECOLOR, own=own)
