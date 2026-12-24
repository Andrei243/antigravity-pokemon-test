# The female Sneasel, on the skeleton and clips of the game's own export of her (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sneaself.py -- <the export's Sneasel+f.glb> <out.glb>
# He in everything (sneasel.py) but the feather over the ear: her picture's is about half as long.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("sneasel").sneasel(*args(), female=True)
