# Oricorio's Sensu Style on its own export, built by the styles' shared build in oricoriopompom.py (sculptkit.py):
#   blender --background --factory-startup --python sculpts/oricoriosensu.py -- <the export's Oricorio-Sensu.glb> <out.glb>
# What the style is (its fans, its crown of feathers, its nearly shut eyes) is said in oricoriopompom.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import args, sibling

if __name__ == "__main__":
    sibling("oricoriopompom").style(*args(), "Sensu")
