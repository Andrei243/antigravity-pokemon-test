# The female Snover: snover.py's own build with a pale band round her middle. In her picture the snow runs on down the
# body to where his crack in the bark is and the bark begins only there; a thin grey zigzag stands where his begins.
#   blender --background --factory-startup --python sculpts/snoverf.py -- <the export's Snover+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("snover").snover(*args(), female=True)
