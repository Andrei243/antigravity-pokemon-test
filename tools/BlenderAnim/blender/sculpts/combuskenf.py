# The female Combusken: combusken.py's own sculpt with the crest the shorter, as her picture has it.
#   blender --background --factory-startup --python sculpts/combuskenf.py -- <the export's Combusken+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("combusken").combusken(*args(), female=True)
