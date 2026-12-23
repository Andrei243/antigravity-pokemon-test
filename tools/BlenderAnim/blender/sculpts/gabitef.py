# The female Gabite: the male's script (gabite.py) with her dorsal fin whole: in her picture the fin on her back has no
# notch in its trailing edge, which runs straight on where his is bitten out; it stands where his stands, in the same
# plane. Nothing else differs.
#   blender --background --factory-startup --python sculpts/gabitef.py -- <the export's Gabite+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("gabite", "gabite", *args(), notch=False)
