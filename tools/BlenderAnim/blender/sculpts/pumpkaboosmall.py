# Pumpkaboo's Small Size, and the family's sizes (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pumpkaboosmall.py -- <the export's Pumpkaboo-Small.glb> <out.glb>
# pumpkaboolarge.py and pumpkaboosuper.py call pumpkaboosize() with their own name.
#
# The references settle what a size is: the four sizes' 3D pictures and art measured by colour (the pumpkin's salmon
# and the spirit's brown) give the same shares to within half a per cent (the pumpkin 0.628 of the height wide, the
# spirit 0.30 of the figure's area, in all four), and the 3D pictures, shot with one camera, differ only in their
# heights (0.876, 1, 1.127, 1.251 of the average's). So a size is the average's model scaled whole: pumpkaboo.py's
# own build through cinderacegmax.py's ride(), which scales every part, paint and patch about the origin. The scale
# is the form's own skeleton's against the average's (its head bone at 0.164, 0.211 and 0.233 against 0.19; its
# body bone agrees to 0.002 and both stand on the axis, so nothing of the skeleton is off). The game draws a model to
# its height, so on its board a size is the average's: the pictures make it so.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

AVERAGE_HEAD = 0.19
SIZES = {"Small": 0.164 / AVERAGE_HEAD, "Large": 0.211 / AVERAGE_HEAD, "Super": 0.233 / AVERAGE_HEAD}


def pumpkaboosize(src, out, which):
    sibling("cinderacegmax_first").ride("pumpkaboo", "pumpkaboo", src, out, SIZES[which], 0.0)


if __name__ == "__main__":
    pumpkaboosize(*args(), "Small")
