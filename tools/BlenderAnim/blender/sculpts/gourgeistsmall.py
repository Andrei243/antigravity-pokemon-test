# Gourgeist's Small Size, and the family's sizes (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gourgeistsmall.py -- <the export's Gourgeist-Small.glb> <out.glb>
# gourgeistlarge.py and gourgeistsuper.py call gourgeistsize() with their own name.
#
# As for Pumpkaboo's sizes (pumpkaboosmall.py): the four sizes' pictures measured by colour give the same shares to
# within half a per cent (the hair 0.85 of the height across, the body 0.55, its area 0.345 of the figure's), and the
# 3D pictures, shot with one camera, differ only in height (0.875, 1, 1.128, 1.25). So a size is gourgeist.py's own
# build scaled whole by cinderacegmax.py's ride(), by the form's head bone against the average's (0.276, 0.34 and
# 0.375 against 0.311; the body bone agrees to 0.007). The form's skeleton is not scaled whole: its head's y and its
# arm joints' x and y are the average's and the arm joints rise with the head; scaled whole, the arm joints of the
# model stand off the skeleton's by at most 0.01 (Super), a pivot inside the hair's root, which the clips bear.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

AVERAGE_HEAD = 0.311
SIZES = {"Small": 0.276 / AVERAGE_HEAD, "Large": 0.34 / AVERAGE_HEAD, "Super": 0.375 / AVERAGE_HEAD}


def gourgeistsize(src, out, which):
    sibling("cinderacegmax_first").ride("gourgeist", "gourgeist", src, out, SIZES[which], 0.0)


if __name__ == "__main__":
    gourgeistsize(*args(), "Small")
