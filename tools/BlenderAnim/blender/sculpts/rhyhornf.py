# The female Rhyhorn: the male's script (rhyhorn.py) with a smaller horn on the nose, from the same root and pointing the
# same way, about two thirds as long and a little thinner. Nothing else differs.
#   blender --background --factory-startup --python sculpts/rhyhornf.py -- <the export's Rhyhorn+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("rhyhorn", "rhyhorn", *args(), horn=(0.66, 0.86))
