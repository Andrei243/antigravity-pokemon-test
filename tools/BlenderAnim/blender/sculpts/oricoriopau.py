# Oricorio's Pa'u Style on its own export, built by the styles' shared build in oricoriopompom.py (sculptkit.py):
#   blender --background --factory-startup --python sculpts/oricoriopau.py -- <the export's Oricorio-Pau.glb> <out.glb>
# What the style is (its skirt of grass, its crown of petals, its sleepy eyes) is said in oricoriopompom.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("oricoriopompom").style(*args(), "Pau")
