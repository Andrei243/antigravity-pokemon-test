# The female Typhonarch: the male's script (typhonarch.py, untouched) through the kit's variant(), with white whiskers
# where his are the pale blue of ice. Nothing else differs.
#   blender --background --factory-startup --python sculpts/typhonarchf.py -- <the export's Typhonarch+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, args

WHISKER = sibling("typhonarch").WHISKER
WHITE = "#FFFFFF"


if __name__ == "__main__":
    variant("typhonarch", "typhonarch", *args(), recolor={WHISKER: WHITE})
