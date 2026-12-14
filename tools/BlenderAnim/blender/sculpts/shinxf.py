# The female Shinx: the male's script (shinx.py, untouched) through the kit's variant(), with hind paws blue where his
# are black: his hind legs are black to the ground; on her the black stops above the paw (from 0.07 down the hind leg
# and its paw are his blue), as her picture has it.
# Her picture's tuft on the crown is also shorter, some a third, but it is held as his: the tuft is his highest point
# and his board is at 0.89 across; a third shorter put hers at 0.94 and even a tuft 0.94 as long reached 0.90, at the
# cell's edge, so her tuft is his and her across stays his. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/shinxf.py -- <the export's Shinx+f.glb> <out.glb>
# The paws are a last coat of his blue on the hind parts, laid in own().
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, inside, args

BLUE = "#68B6E6"          # shinx.py's blue


def paws(k):
    k.paint(lambda P: inside(P[:, 2] - 0.07, 0.004), BLUE, on=["hind", "hpaw"])


variant("shinx", None, *args(), own=paws)
