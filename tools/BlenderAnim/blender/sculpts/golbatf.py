# The female Golbat: the male's script (golbat.py) with smaller fangs: the same four at the same places on the mouth's
# rim, each about two thirds as long and a little thinner, as her picture has them. Nothing else differs.
#   blender --background --factory-startup --python sculpts/golbatf.py -- <the export's Golbat+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

if __name__ == "__main__":
    variant("golbat", "golbat", *args(), fangs=0.62)
