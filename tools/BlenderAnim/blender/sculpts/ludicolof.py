# The female Ludicolo: the male's script (ludicolo.py, untouched) through the kit's variant(), with thinner brown
# zigzag bands round her body: the same two zigzags at the same heights, each about half as broad (a half width of
# 0.006 for his 0.011). His bands are painted, so own() paints his yellow back over them and lays hers on top, then
# lays his pink inside the mouth again, which the yellow would otherwise have covered at the rim. Nothing else differs.
#   blender --background --factory-startup --python sculpts/ludicolof.py -- <the export's Ludicolo+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, inside, sibling, args

lc = sibling("ludicolo")                             # his zigzag and his numbers (his build is a function)
E = 0.0035                                           # his paint's edge
HALF = 0.006


def bands(k):
    for z0 in lc.STRIPES:
        k.paint(lambda P, z0=z0: inside(np.abs(P[:, 2] - lc.zig(P, z0, 0.026)) - 0.011 - 1.5 * E, E), lc.YELLOW,
                on=["body"])
        k.paint(lambda P, z0=z0: inside(np.abs(P[:, 2] - lc.zig(P, z0, 0.026)) - HALF, E), lc.BROWN, on=["body"])
    k.paint(lambda P: inside(((P[:, 0] / lc.MOUTH_HALF[0]) ** 2 + ((P[:, 2] - lc.MOUTH_C[2]) / lc.MOUTH_HALF[1]) ** 2)
                             - 1.02, 0.02) * inside(P[:, 1] + 0.06, 0.01), lc.MOUTH)


variant("ludicolo", "ludicolo", *args(), own=bands)
