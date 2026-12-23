# The female Rhydon: the male's script (rhydon.py) with a smaller horn, the same tan drill with its dark thread, from the
# same root and pointing the same way, about seven tenths as long and a little thinner. Nothing else differs.
#   blender --background --factory-startup --python sculpts/rhydonf.py -- <the export's Rhydon+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("rhydon", "rhydon", *args(), horn=(0.7, 0.86))
