# The female Combusken: the male's script (combusken.py, untouched) through the kit's variant(), with a smaller crest:
# his three orange plumes from the same roots, the same ways up and back, three quarters as long (0.75) and a tenth
# narrower (0.9), by torchic.py's feather() as his are. Nothing else differs.
#   blender --background --factory-startup --python sculpts/combuskenf.py -- <the export's Combusken+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args, sibling

T = sibling("torchic")
ORANGE = T.ORANGE                                      # his plumes' colour
PLUMES = [((-0.008, 0.02, 0.755), (-0.25, 0.35, 0.9), 0.14, 0.034),
          ((0.008, 0.03, 0.75), (0.45, 0.6, 0.66), 0.15, 0.036),
          ((0.0, -0.01, 0.762), (0.08, -0.4, 0.9), 0.06, 0.022)]   # his: root, way, length, width
SHORT, NARROW = 0.75, 0.9                              # hers against his


def crest(k):
    for i, (base, d, length, width) in enumerate(PLUMES):
        k.add(f"plume{i}", T.feather(base, d, length * SHORT, width * NARROW, thick=0.024), ORANGE, "head",
              fuse=False)


variant("combusken", "combusken", *args(), skip=("plume*",), own=crest)
