# The female Dambarel: the male's script (dambarel.py, untouched) through the kit's variant(), with a smaller pale
# muzzle, as Bibarel's female has a smaller mask: his whole muzzle and chin are cream with a paler brown washed round
# them; hers are the coat's brown, and cream only in two small rounds under the nose and a spot on the chin. The
# shape is his, so the teeth, the nose and the lines of the mouth lie as they do on him. Nothing else differs.
#   blender --background --factory-startup --python sculpts/dambarelf.py -- <the export's Dambarel+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, srgb, inside, sibling, args

da = sibling("dambarel")


def muzzle(k):
    n = 0
    for p in k.parts:
        if p["name"] in ("muzzleR", "muzzleL", "chin"):
            p["color"] = srgb(da.BROWN); n += 1
    assert n == 3, "his muzzle is not the three parts dambarel.py lays"
    def pale(P):
        x, z = np.abs(P[:, 0]), P[:, 2]
        d = np.minimum(np.hypot((x - 0.03) / 0.036, (z - 0.77) / 0.036), np.hypot(x / 0.04, (z - 0.722) / 0.036))
        return inside((d - 1) * 0.036, 0.004) * (P[:, 1] < -0.28)
    k.paint(pale, da.CREAM, on=["muzzle", "chin"])


if __name__ == "__main__":
    variant("dambarel", "dambarel", *args(), recolor={da.LIGHT: da.BROWN}, own=muzzle)
