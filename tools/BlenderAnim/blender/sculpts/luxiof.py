# The female Luxio: the male's script (luxio.py, untouched) through the kit's variant(), with a shorter mane: in her
# picture the locks down the cheeks are shorter, and the spike on the crown ends lower. Here each of the three locks a
# side takes his path four fifths as far from its root, the same thicknesses; the ruff under the chin is his.
# The crown's spike is his too, held: it is his highest point, and his board is already at 0.93 across, over the
# 0.90 the cell allows. Drawn in to three quarters, as the picture has it, it brought hers to 0.98, so it is left
# where his is and her across stays his. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/luxiof.py -- <the export's Luxio+f.glb> <out.glb>
# His locks are left out by name and hers added in own(), on luxio.py's numbers drawn in toward their roots.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, blade, args

BLACK = "#2E2E38"          # luxio.py's black


def toward(pts, share):
    """Points drawn in toward the first by a share of the way."""
    p = np.array(pts, float)
    return [tuple(p[0] + (q - p[0]) * share) for q in p]


def hers(k):
    for i, (a, m, b, r) in enumerate([((0.15, -0.24, 0.58), (0.22, -0.23, 0.5), (0.26, -0.21, 0.37), 0.065),
                                      ((0.15, -0.15, 0.62), (0.23, -0.13, 0.57), (0.29, -0.1, 0.5), 0.06),
                                      ((0.12, -0.14, 0.52), (0.18, -0.12, 0.42), (0.2, -0.1, 0.33), 0.055)]):
        k.add(f"lock{i}", blade(toward([a, m, b], 0.8), [r, r * 0.7, 0.004], (1, 0.3, 0), 0.45), BLACK, "head",
              mirror=True)


variant("luxio", None, *args(), skip=("lock*",), own=hers)
