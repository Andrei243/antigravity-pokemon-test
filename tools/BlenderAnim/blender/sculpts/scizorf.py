# The female Scizor: the male's script (scizor.py) with a larger abdomen, about a tenth longer and a little fuller from the
# same root, its grey plate grown with it, as her picture has it. Nothing else differs.
#   blender --background --factory-startup --python sculpts/scizorf.py -- <the export's Scizor+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("scizor", "scizor", *args(), belly=1.12)
