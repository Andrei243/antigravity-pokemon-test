# The female Camerupt: camerupt.py's own sculpt with the craters on her back the taller, as her picture has them.
#   blender --background --factory-startup --python sculpts/cameruptf.py -- <the export's Camerupt+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("camerupt").camerupt(*args(), female=True)
