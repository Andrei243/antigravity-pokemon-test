# The female Girafarig: the male's script (girafarig.py) through the kit's variant(), with one yellow spot on the brown of
# each flank where he has two: in her 3D picture the brown reaches over the place of his larger one, beside the line
# between yellow and brown. girafarig.py takes their number as spots. Nothing else differs.
#   blender --background --factory-startup --python sculpts/girafarigf.py -- <the export's Girafarig+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

variant("girafarig", "girafarig", *args(), spots=1)
