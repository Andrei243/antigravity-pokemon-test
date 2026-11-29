# Vivillon's Continental Pattern (plan 48, the variant forms): the base's body with the pattern's wings, by the family's
# function and table in vivillonicysnow.py (PATTERNS["Continental"]).
#   blender --background --factory-startup --python sculpts/vivilloncontinental.py -- <Vivillon-Continental.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import sibling, args

if __name__ == "__main__":
    sibling("vivillonicysnow").vivillon(*args(), "Continental")
