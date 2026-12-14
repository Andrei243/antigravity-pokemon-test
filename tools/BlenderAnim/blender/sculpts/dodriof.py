# The female Dodrio: the male's script (dodrio.py, untouched) through the kit's variant(), with pale necks: her three
# necks are the warm tan of her beaks and legs where his are black (as doduof.py does for Doduo). Nothing else
# differs; the black of her lower body and her head's dark crests stay.
#   blender --background --factory-startup --python sculpts/dodriof.py -- <the export's Dodrio+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

NECK = "#2A272C"               # his necks (doduo.py's NECK, which dodrio.py takes)
PALE = "#DDBE98"               # hers, from her picture: a little lighter than Doduo's female's "#D6BA92"

variant("dodrio", "dodrio", *args(), recolor={NECK: PALE})
