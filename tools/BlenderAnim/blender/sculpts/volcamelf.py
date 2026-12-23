# The female Volcamel: the male's script (volcamel.py, untouched) with larger cones: each of the three TALL of his over the
# hide and WIDE across, crater, lava and all, standing where his do; along the back they grow less, so that the three
# stay three. Nothing else differs.
#   blender --background --factory-startup --python sculpts/volcamelf.py -- <the export's Volcamel+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import sibling, args

vo = sibling("volcamel")
TALL, WIDE, LONG = 1.32, 1.24, 1.12
his_cone = vo.cone


def cone(b, tree, name, at, top, rt, rx, ry, seed, runs, **kw):
    foot = vo.cast(tree, (at[0], at[1], 1.0), (0, 0, -1))[0][2]
    his_cone(b, tree, name, at, foot + (top - foot) * TALL, rt * WIDE, rx * WIDE, ry * LONG, seed, tuple((a, L, w * WIDE) for a, L, w in runs), **kw)


if __name__ == "__main__":
    vo.cone = cone
    vo.volcamel(*args())
