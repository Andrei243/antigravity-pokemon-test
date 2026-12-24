# The female Finneon: her male's own function (finneon.py) with her bigger lower lobes. In her picture only the small lower
# lobe of each tail wing has grown, its pink spot with it; the great upper lobes are his.
#   blender --background --factory-startup --python sculpts/finneonf.py -- <the export's Finneon+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("finneon").finneon(*args(), lower=1.28)
