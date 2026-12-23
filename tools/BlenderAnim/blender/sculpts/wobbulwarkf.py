# The female Wobbulwark: the male's script (wobbulwark.py, untouched) with its lips painted red, as he was written to take
# them (his are a pale blue). Nothing else differs.
#   blender --background --factory-startup --python sculpts/wobbulwarkf.py -- <the export's Wobbulwark+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

RED = "#D3262E"

if __name__ == "__main__":
    variant("wobbulwark", "wobbulwark", *args(), lips=RED)
