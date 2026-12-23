# The female Voltglider: the male's script (voltglider.py, untouched) through the kit's variant(), with a shorter stripe
# on her head, as Pachirisu's female: his blue comes down over the whole forehead to a point between the eyes; hers
# stops on the crown, its point half as far down. The two stripes of her tail are
# shorter with it (his own stripes=), so she is told from behind too. Nothing else differs.
#   blender --background --factory-startup --python sculpts/voltgliderf.py -- <the export's Voltglider+f.glb> <out.glb>
# The stripe is paint, so own() lays a last coat of his white over the part of it that is in front of hers.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, inside, sibling, args

vo = sibling("voltglider")


def shorter(k):
    def bare(P):
        # degrees round the head from straight ahead (0) up to the crown (90), seen from its side: his point is at 17
        q = P - vo.H; x = np.abs(P[:, 0])
        a = np.degrees(np.arctan2(q[:, 2] / vo.HR[2], -q[:, 1] / vo.HR[1]))
        edge = np.interp(x, [0, 0.03, 0.05, 0.13], [36, 55, 66, 74])
        return inside((a - edge) * 0.0018, 0.003) * (P[:, 1] < vo.H[1] + 0.03)
    k.paint(bare, vo.WHITE, on=["head"])


if __name__ == "__main__":
    variant("voltglider", "voltglider", *args(), own=shorter, stripes=0.74)
