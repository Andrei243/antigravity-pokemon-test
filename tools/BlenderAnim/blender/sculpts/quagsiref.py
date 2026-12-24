# The female Quagsire: quagsire.py's own sculpt with the fin down her back the smaller, as her picture has it.
#   blender --background --factory-startup --python sculpts/quagsiref.py -- <the export's Quagsire+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("quagsire").quagsire(*args(), female=True)
