# The female Scyther: the male's script (scyther.py) with a longer abdomen, about a fifth longer from the same root and a
# little fuller, its lower seam further down, as her picture has it. Nothing else differs.
#   blender --background --factory-startup --python sculpts/scytherf.py -- <the export's Scyther+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("scyther", "scyther", *args(), belly=1.22)
