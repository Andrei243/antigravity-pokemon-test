# The female Heracross, on the skeleton and clips of the game's own export of her (sculptkit.py):
#   blender --background --factory-startup --python sculpts/heracrossf.py -- <the export's Heracross+f.glb> <out.glb>
# He in everything (heracross.py) but the end of the horn: her picture's is shorter, and is a heart on its stem.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("heracross").heracross(*args(), female=True)
