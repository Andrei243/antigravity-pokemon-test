# The female Atlascross: the male's script (atlascross.py, untouched) with her horn ending in a heart where his parts into
# two flukes: a full heart of his blue, its point on the stem's top, as wide as his fork and as high. His script lays the
# horn in a mesh of its own after the body, which variant() does not reach, so his add_horn is put out for hers here.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/atlascrossf.py -- <the export's Atlascross+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import tube, outward, smoothstep, sibling, args

at = sibling("atlascross")
FOOT = np.array([0.0, -0.262, 1.062])                                      # the heart's point
WIDE, TALL, THICK = 0.142, 0.232, 0.04                                     # half its width, its height, half its thickness


def heart(n=72, m=9):
    """A heart with full faces: its outline drawn in toward its middle as it rises, front and back alike."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x = np.sin(t) ** 3
    z = (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t) + 17) / 29
    mid = 0.56; V, F = [], []
    for a in np.linspace(-math.pi / 2, math.pi / 2, 2 * m + 1)[1:-1]:
        g, y = math.cos(a) ** 0.8, math.sin(a)
        V.append(np.stack([x * g * WIDE, y * THICK * np.ones(n), (mid + (z - mid) * g) * TALL], 1))
    r = len(V); V = np.vstack(V + [[(0, -THICK, mid * TALL), (0, THICK, mid * TALL)]])
    F += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(r - 1) for j in range(n)]
    F += [[r * n, (j + 1) % n, j] for j in range(n)] + [[r * n + 1, (r - 1) * n + j, (r - 1) * n + (j + 1) % n] for j in range(n)]
    return outward((V + FOOT, F))


def add_horn(b):
    # his stem, paint and build (atlascross.py's add_horn), her heart
    P = [(0, -0.165, 0.9), (0, -0.222, 0.965), (0, -0.256, 1.035), (0, -0.262, 1.1)]
    b.add("stem", tube(P, [0.056, 0.044, 0.036, 0.037], seg=16, per=6), at.BLUE, "head")
    b.add("heart", heart(), at.BLUE, "head")
    b.k.paint(lambda P: 0.62 * smoothstep(0.98, 1.26, P[:, 2]), at.LIGHT)
    b.build(voxel=0.0085, smooth=5, name="horn", surface=None)


if __name__ == "__main__":
    at.add_horn = add_horn
    at.atlascross(*args())
