# The female Doduo: the male's script (doduo.py, untouched) through the kit's variant(), her two necks beige where
# his are near black. Nothing else differs.
#   blender --background --factory-startup --python sculpts/doduof.py -- <the export's Doduo+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args

NECK = "#2A272C"        # his necks, as he writes them
BEIGE = "#D6BA92"       # hers

variant("doduo", "doduo", *args(), recolor={NECK: BEIGE})
