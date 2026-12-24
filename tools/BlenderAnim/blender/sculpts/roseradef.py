# The female Roserade: the male's script (roserade.py) with a longer leaf of a cape, as her picture has it: a quarter
# longer from the collar to its teeth, and a little broader with it. Nothing else differs.
#   blender --background --factory-startup --python sculpts/roseradef.py -- <the export's Roserade+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("roserade", "roserade", *args(), cape=1.26)
