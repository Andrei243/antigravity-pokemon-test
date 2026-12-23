# The female Tripluma: the male's script (tripluma.py, untouched) through the kit's variant(), with rosier necks: Dodrio's
# female has beige necks where his are black; the male Tripluma's are buff already, so hers, with the bare faces that
# are one skin with them, are a clear step rosier. Nothing else differs.
#   blender --background --factory-startup --python sculpts/triplumaf.py -- <the export's Tripluma+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, args

SKIN = sibling("tripluma").SKIN
PALE = "#F0BEA8"


if __name__ == "__main__":
    variant("tripluma", "tripluma", *args(), recolor={SKIN: PALE})
