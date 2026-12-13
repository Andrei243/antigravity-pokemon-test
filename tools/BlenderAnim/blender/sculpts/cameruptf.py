# The female Camerupt: the male's script (camerupt.py, untouched) through the kit's variant(), with taller volcanoes on
# her back: each cone 1.2 times as tall from the same foot (0.18 for his 0.15), as broad as his, with the same flat
# faces. own() plays his volcano() again with his own RandomState(7) into a list, so the cones are his to the point,
# takes the two cones from it and stretches them up from their feet; the rings of boulders round the feet are his and
# stand where they stood (variant() leaves them be, and the replay's copies are thrown away). Nothing else differs.
#   blender --background --factory-startup --python sculpts/cameruptf.py -- <the export's Camerupt+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, args

cm = sibling("camerupt")                             # his volcano() and numbers (his build is a function)
TALL = 1.2


class Taken:
    """Stands in for the kit while his volcano() is played again: keeps what it adds."""
    def __init__(self):
        self.parts = []

    def add(self, name, shape, color, bone, **kw):
        self.parts.append((name, shape, color, bone, kw))


def cones(k):
    rs = np.random.RandomState(7)                    # his volcano() is the only one to draw from his
    for i, y in enumerate(cm.CONES):
        got = Taken()
        cm.volcano(got, y, i, rs)
        name, (V, F), color, bone, kw = got.parts[0]
        assert name == f"cone{i}"
        zb = cm.body_top(0, y) - 0.03                # his cone's foot
        V = np.array(V, float).copy()
        V[:, 2] = zb + (V[:, 2] - zb) * TALL
        k.add(name, (V, F), color, bone, **kw)


variant("camerupt", "camerupt", *args(), skip=("cone0", "cone1"), own=cones)
