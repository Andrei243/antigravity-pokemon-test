# Genesect-Chill, a member of genesectdouse's family (its tables and function are in genesectdouse.py):
#   blender --background --factory-startup --python sculpts/genesectchill.py -- <the export's Genesect-Chill.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("genesectdouse").drive(*args(), "Chill")
