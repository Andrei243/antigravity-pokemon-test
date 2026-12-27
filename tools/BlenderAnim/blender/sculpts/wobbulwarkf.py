# The female Wobbulwark: the male's script (wobbulwark.py) with her lips a quarter fuller and painted pink, where his are red,
# and two long lashes at the end of each shut eye. Nothing else differs.
#   blender --background --factory-startup --python sculpts/wobbulwarkf.py -- <the export's Wobbulwark+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

PINK = "#FF62A8"

if __name__ == "__main__":
    variant("wobbulwark", "wobbulwark", *args(), lips=PINK, full=1.25, lash=True)
