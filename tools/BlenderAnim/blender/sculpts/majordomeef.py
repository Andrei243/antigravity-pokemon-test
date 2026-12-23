# The female Majordomee: the male's script (majordomee.py, untouched) with white where his is black below the waist and in
# the coat, as its brief has it and Indeedee's female her white: her legs white down to the paws, and her coat lined and
# faced in white (its whole inner side, the lapels and the long panels of the tails). The waistcoat's black lines, the
# black spirals and the purple are his. Nothing else differs.
#   blender --background --factory-startup --python sculpts/majordomeef.py -- <the export's Majordomee+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import inside, srgb, sibling, args

ma = sibling("majordomee")
his_body, his_coat = ma.add_body, ma.add_coat
WHITE, LINED, LINEN = "#CDCFE2", "#C6C7DD", "#D0D0E2"                     # her legs, the coat's inner side, its facings
BLACK, DEEP = ma.BLACK, ma.DEEP


def add_body(b):
    ma.BLACK = WHITE
    his_body(b)
    ma.BLACK = BLACK
    # the crease where each thigh meets the belly and its fellow, or the white is one sheet
    b.paint(lambda P: 0.55 * inside(abs(P[:, 0]) - 0.012, 0.010) * inside(P[:, 2] - 0.19, 0.02), ma.FURD, on=["thigh", "leg", "belly"])


def add_coat(b):
    ma.BLACK, ma.DEEP = LINEN, LINED
    his_coat(b)
    for p in b.k.parts:                                                    # the seam down her back stays purple: no white shows between the halves
        if p["name"].startswith("coat"):
            C = p["tint"] = p["tint"].copy(); n = ma.NU * ma.NV; C[n - ma.NV:n] = C[2 * n - ma.NV:2 * n] = srgb(ma.PURPLE)
    ma.BLACK, ma.DEEP = BLACK, DEEP


if __name__ == "__main__":
    ma.add_body, ma.add_coat = add_body, add_coat
    ma.majordomee(*args())
