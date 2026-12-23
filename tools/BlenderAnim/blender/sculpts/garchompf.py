# The female Garchomp: the male's script (garchomp.py) with her dorsal fin whole, from the hint, not a picture: the
# pictures face the front and the fin behind the shoulders doesn't show. Her fin has no notch in its trailing edge, which
# runs straight on where his is bitten out; it stands where his stands, in the same plane. Nothing else differs.
#   blender --background --factory-startup --python sculpts/garchompf.py -- <the export's Garchomp+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("garchomp", "garchomp", *args(), notch=False)
