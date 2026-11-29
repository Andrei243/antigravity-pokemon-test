# Vivillon's Monsoon Pattern (plan 48, the variant forms): the base's body with the pattern's wings, by the family's
# function and table in vivillonicysnow.py (PATTERNS["Monsoon"]).
#   blender --background --factory-startup --python sculpts/vivillonmonsoon.py -- <Vivillon-Monsoon.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("vivillonicysnow").vivillon(*args(), "Monsoon")
