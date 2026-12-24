# The female Relicanth: relicanth.py's own sculpt with the chin that hangs the less, as her picture has it.
#   blender --background --factory-startup --python sculpts/relicanthf.py -- <the export's Relicanth+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("relicanth").relicanth(*args(), female=True)
