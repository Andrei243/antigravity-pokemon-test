# The female Staraptor: the male's function (staraptor.py) through the kit's variant(), with a smaller white field between the
# crest and each brow: hers reaches seven tenths as far round the forehead as his and the grey closes over the rest, as her own
# 3D picture has it. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/staraptorf.py -- <the export's Staraptor+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

variant("staraptor", "staraptor", *args(), white=0.7)
