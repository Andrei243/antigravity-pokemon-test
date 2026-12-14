# The female Staraptor: the male's script (staraptor.py, untouched) through the kit's variant(), with a smaller white
# forehead: his white between the grey masks reaches up under the crest to some 0.86 of the height; on her the grey of
# the masks closes over it from 0.845 up, so less white shows over each eye, as her picture has it. Nothing else
# differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/staraptorf.py -- <the export's Staraptor+f.glb> <out.glb>
# The white is paint, so own() lays a last coat of his mask's grey (staraptor.py's MASK, the colour beside it) over the
# top of it, on the head's front only (in front of y -0.15, within 0.12 of the middle, under the crest's root).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, inside, args

MASK = "#666064"          # staraptor.py's mask grey
TOP = 0.845               # her white stops here; his at 0.858


def forehead(k):
    k.paint(lambda P: inside(TOP - P[:, 2], 0.0025) * (P[:, 2] < 0.88) * (P[:, 1] < -0.15) * (abs(P[:, 0]) < 0.12),
            MASK, on=["head", "neck"])


variant("staraptor", None, *args(), own=forehead)
