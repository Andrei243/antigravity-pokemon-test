# The female Hypno: the male's sculpt (hypno.py) with the ruff of her own 3D picture, twice as deep: it hangs over the
# breast to the waist in longer points. Nothing else differs.
#   blender --background --factory-startup --python sculpts/hypnof.py -- <the export's Hypno+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

m = sibling("hypno")

if __name__ == "__main__":
    m.hypno(*args(), drop=1.15)
