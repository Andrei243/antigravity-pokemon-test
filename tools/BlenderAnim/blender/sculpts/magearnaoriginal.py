# Magearna's Original Color, built by the kit's variant() from magearna.py (function magearna):
#   blender --background --factory-startup --python sculpts/magearnaoriginal.py -- <the export's Magearna-Original.glb> <out.glb>
#
# From the pictures (and magearnaoriginalmega.py's, the same colours): the gown's upper half and the two fans of ears
# a deep red, the crescents, the buckle and the ears' rims still gold; the head, the shoulders, arms, hands, neck and
# the thin legs a warm golden yellow, the eyes' frames a darker gold on it; the gown's lower half, its lobes, the cog
# and the seat round the neck white; the buckle's middle dark. The eyes, nose, mouth and chest are the steel form's.
# magearna.py writes one STEEL for the gown, the ears and the arms and one WHITE for the head, the lobes and the cog,
# so recolor takes STEEL to the yellow and own() gives the parts whose colour differs from their fellows' by name; the
# shut eyes' lid (WHITE in the base) is laid in the head's yellow.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, sibling, srgb, args

m = sibling("magearna")

RED_O, YELLOW_O, FRAME_O, DARK_O = "#C42230", "#F0CE48", "#C49428", "#38383C"
BY_NAME = {"gown": RED_O, "earR": RED_O, "earL": RED_O, "head": YELLOW_O, "legR": YELLOW_O, "legL": YELLOW_O,
           "buckleplate": DARK_O, "chestseat": m.WHITE}


def original(k):
    for p in k.parts:
        if p["name"] in BY_NAME:
            p["color"] = srgb(BY_NAME[p["name"]])
    # the eyes' gold frames, darker on the yellow head
    for d in k.decals:
        if isinstance(d["color"], str) and d["color"] == m.GOLD:
            d["color"] = FRAME_O
    # the eyes are laid after this, each state's lid in the base's WHITE: the head's yellow instead
    white, yellow = srgb(m.WHITE), srgb(YELLOW_O)
    lay = k.decal

    def decal(center, normal, half, color, **kw):
        if callable(color):
            def color(u, v, f=color):
                C = np.array(f(u, v), float)
                C[np.abs(C[:, :3] - white).max(axis=1) < 2e-3, :3] = yellow
                return C
        lay(center, normal, half, color, **kw)
    k.decal = decal


def magearna_original(src, out):
    variant("magearna", "magearna", src, out, recolor={m.STEEL: YELLOW_O}, own=original)


if __name__ == "__main__":
    magearna_original(*args())
