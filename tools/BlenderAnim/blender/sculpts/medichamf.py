# The female Medicham: medicham.py's own sculpt with the bulb over her head the smaller, as her picture has it.
#   blender --background --factory-startup --python sculpts/medichamf.py -- <the export's Medicham+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("medicham").medicham(*args(), female=True)
