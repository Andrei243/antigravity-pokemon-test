# The female Shoalwraith: the male's script (shoalwraith.py, untouched) with the torn red stripe down each flank, from the
# gill to the tail, which its drawing shows and its brief gives to her alone. Nothing else differs.
#   blender --background --factory-startup --python sculpts/shoalwraithf.py -- <the export's Shoalwraith+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args


if __name__ == "__main__":
    sibling("shoalwraith").shoalwraith(*args(), stripe=True)
