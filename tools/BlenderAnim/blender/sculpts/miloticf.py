# The female Milotic: her male's own function (milotic.py) with her longer red fins. In her picture the two fins that
# fall like hair from behind the brows come down over the coil, some 1.35 times as long as his and a little broader
# toward their ends; nothing else differs.
#   blender --background --factory-startup --python sculpts/miloticf.py -- <the export's Milotic+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("milotic").milotic(*args(), long=1.32)
