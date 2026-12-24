# The female Alakazam: the male's own function (alakazam.py) with a much shorter moustache in the place of his: each side a
# short lock from under the nose that turns up beside the snout and ends, below the cheek's spike, in a torn tuft. Nothing
# else differs.
#   blender --background --factory-startup --python sculpts/alakazamf.py -- <the export's Alakazam+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

A = sibling("alakazam")
# his line's first point, and a much nearer end
LINE = [A.MOUSTACHE[0], (0.05, -0.27, 0.692), (0.1, -0.262, 0.705), (0.148, -0.252, 0.745), (0.182, -0.244, 0.79)]
WIDE = [0.011, 0.017, 0.029, 0.047, 0.062]


def short(t):
    A.moustache(t, LINE, WIDE, torn=0.28)


if __name__ == "__main__":
    A.alakazam(*args(), tache=short)
