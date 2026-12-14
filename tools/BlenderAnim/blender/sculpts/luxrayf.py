# The female Luxray: the male's script (luxray.py, untouched) through the kit's variant(), with a shorter mane: in her
# picture the spikes on the crown end lower and the manes out over the cheeks are shorter. Here the four spikes of the
# crown (luxray.py's mane0 to mane3) and the two cheek manes a side (cheek0, cheek1) take his paths three quarters
# as far from their roots, the same thicknesses, so the front spike ends at 1.0 for his 1.08; the cap over the crown,
# the ruff, the shoulder tufts and the back's spikes are his. Nothing else differs. Her skeleton is the male's. His
# board is at 0.67 across.
#   blender --background --factory-startup --python sculpts/luxrayf.py -- <the export's Luxray+f.glb> <out.glb>
# His crown spikes and cheek manes are left out by name and hers added in own(), on luxray.py's numbers drawn in
# toward their roots.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, blade, args

BLACK = "#2C2C36"          # luxray.py's black
SHARE = 0.75
CROWN = [  # luxray.py's (points, radii, flattened along, how round)
    ([(0.0, -0.33, 0.9), (0.0, -0.33, 0.99), (0.0, -0.3, 1.08)], [0.12, 0.075, 0.006], (0, 1, 0.2), 0.7),
    ([(0.0, -0.26, 0.93), (0.0, -0.15, 1.01), (0.0, 0.0, 1.06)], [0.11, 0.07, 0.005], (1, 0, 0), 0.8),
    ([(0.06, -0.3, 0.92), (0.15, -0.25, 1.0), (0.27, -0.16, 1.06)], [0.095, 0.06, 0.005], (0.1, -0.6, 0.8), 0.45),
    ([(0.07, -0.22, 0.93), (0.16, -0.12, 0.99), (0.27, 0.0, 1.0)], [0.09, 0.055, 0.005], (0.2, -0.3, 0.9), 0.45),
]
CHEEK = [([(0.1, -0.29, 0.8), (0.22, -0.3, 0.71), (0.35, -0.27, 0.58)], [0.095, 0.06, 0.005]),
         ([(0.1, -0.21, 0.84), (0.23, -0.17, 0.78), (0.36, -0.1, 0.72)], [0.09, 0.055, 0.005])]


def toward(pts):
    p = np.array(pts, float)
    return [tuple(p[0] + (q - p[0]) * SHARE) for q in p]


def hers(k):
    for i, (pts, rr, ax, f) in enumerate(CROWN):
        k.add(f"mane{i}", blade(toward(pts), rr, ax, f), BLACK, "head", mirror=pts[0][0] > 0)
    for i, (pts, rr) in enumerate(CHEEK):
        k.add(f"cheek{i}", blade(toward(pts), rr, (0, 1, 0.3), 0.5), BLACK, "head", mirror=True)


variant("luxray", None, *args(), skip=("mane*", "cheek*"), own=hers)
