# The female Xatu: the male's script (xatu.py, untouched) through the kit's variant(), with one band fewer on her
# back: his three low down are yellow, red, yellow from the bottom; her picture has the upper yellow one green, the
# other two where his are (the hint's "low on the front" is the back's panel seen from the side). The yellow is the
# beak's and the other band's too, so the band is painted over in the back's green.
#   blender --background --factory-startup --python sculpts/xatuf.py -- <the export's Xatu+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, inside, sibling, args

x = sibling("xatu")
Z0, Z1 = 0.237, 0.27          # his upper yellow band, cloak()'s


def one_fewer(k):
    F = x.frame()
    back = lambda P: inside(F.SIDE - np.abs(x.round_body(F, P)[0]), 0.012)
    k.paint(lambda P: back(P) * inside(P[:, 2] - (Z1 + 0.003), 0.0025) * inside((Z0 - 0.003) - P[:, 2], 0.0025),
            x.GREEN)


variant("xatu", "xatu", *args(), own=one_fewer)
