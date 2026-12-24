# The female Kadabra: the male's own function (kadabra.py) with a shorter moustache in the place of his: the same two broad
# locks from under the nose, along the same curve, ending some three fifths of the way down his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/kadabraf.py -- <the export's Kadabra+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import spline, sibling, args

K = sibling("kadabra")
SHARE = 0.58                   # how much of his length hers keeps


def short(t):
    P = spline(K.MOUSTACHE, n=41)[:int(41 * SHARE)]
    line = P[np.linspace(0, len(P) - 1, 7).astype(int)] + np.linspace(0, 1, 7)[:, None] ** 2 * np.array([0.03, 0.035, 0.0])      # its end thrown a little out
    K.moustache(t, line, K.MWIDE)


if __name__ == "__main__":
    K.kadabra(*args(), tache=short)
