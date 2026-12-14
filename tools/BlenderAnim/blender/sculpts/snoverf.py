# The female Snover: the male's script (snover.py, untouched) through the kit's variant(), with a pale band round her
# middle. In her picture the white of the head runs on down the body to where his dark zigzag line is, and the bark
# begins only there, so between his bark's upper edge and his line she is white; along his bark's upper edge runs a
# thin grey zigzag line instead. His line is painted over in his bark, then his snow laid over his bark down to the
# line's middle, and the grey line laid along his bark's edge; the feet, the arms and the rest are his.
#   blender --background --factory-startup --python sculpts/snoverf.py -- <the export's Snover+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, inside, tri

SNOW, BARK = "#F2F5F9", "#B98C76"   # his snow and bark, as he writes them
GREY = "#9DA4AE"                 # hers: the thin line round her middle, grey where his line is dark brown


def around(P):
    return np.arctan2(P[:, 0], -P[:, 1]) / (2 * math.pi)


def edge(P):                     # his bark's upper edge
    return 0.262 + 0.028 * tri(around(P) * 10)


def line(P):                     # his dark line's middle
    return 0.15 + 0.022 * tri(around(P) * 10 + 0.5)


def own(k):
    body = ["low", "mid", "up", "face"]
    k.paint(lambda P: inside(np.abs(P[:, 2] - line(P)) - 0.009, 0.003), BARK, on=["low", "mid"])   # his line gone
    k.paint(lambda P: inside(line(P) - P[:, 2], 0.0025), SNOW, on=body)
    k.paint(lambda P: inside(np.abs(P[:, 2] - edge(P)) - 0.003, 0.0025), GREY, on=body)


variant("snover", None, *args(), own=own)
