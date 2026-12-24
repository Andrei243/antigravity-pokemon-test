# The female Gligar: the male's script (gligar.py) with a smaller stinger on the ball at the tail's end, about two thirds
# as long as his and thinner, as her picture has it. Nothing else differs.
#   blender --background --factory-startup --python sculpts/gligarf.py -- <the export's Gligar+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("gligar", "gligar", *args(), sting=0.65)
