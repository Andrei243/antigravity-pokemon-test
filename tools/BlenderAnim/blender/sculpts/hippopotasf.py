# The female Hippopotas: the male's script (hippopotas.py, untouched) through the kit's variant(), his colours turned
# about as her picture has them: a brown hide where his is sand, her blotches in his sand and his paler patch, and
# the mound her eyes peer from, the rims of her nostrils and the vent on her back in sand where his are brown. The
# shapes, the nails, the dark of the holes and the eyes are his.
#   blender --background --factory-startup --python sculpts/hippopotasf.py -- <the export's Hippopotas+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

TAN, PATCH, DARKPATCH, BROWN = "#E4C886", "#C49A5C", "#A87440", "#94582E"    # his colours, as he writes them
HIDE = "#9E5E30"                                                             # her hide, a shade over his rims' brown

variant("hippopotas", None, *args(), recolor={TAN: HIDE, PATCH: TAN, DARKPATCH: PATCH, BROWN: TAN})
