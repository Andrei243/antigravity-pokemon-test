# The female Murkrow, on the skeleton and clips of the game's own export of her (sculptkit.py):
#   blender --background --factory-startup --python sculpts/murkrowf.py -- <the export's Murkrow+f.glb> <out.glb>
# He in everything (murkrow.py) but the hat: her picture has his brim with a crown two thirds as high over it.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("murkrow").murkrow(*args(), crown=0.69)
