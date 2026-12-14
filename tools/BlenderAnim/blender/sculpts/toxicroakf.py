# The female Toxicroak: the male's script (toxicroak.py, untouched) through the kit's variant(), with her smaller
# throat sac: in her picture the red sac is about nine tenths as wide and seven eighths as tall as his, its top
# under the jaw where his is. His sac ("sac") is left out and hers put in its place; everything else is his.
#   blender --background --factory-startup --python sculpts/toxicroakf.py -- <the export's Toxicroak+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args, ell

RED = "#E0505E"                 # his sac's colour, as he writes it


def own(k):
    # his: ell((0, -0.1, 0.6), (0.115, 0.08, 0.098)); hers 0.9 as wide and deep, 0.87 as tall, its top kept
    k.add("sac", ell((0, -0.1, 0.613), (0.103, 0.072, 0.085)), RED, "body", fuse=False, surface="shell")


variant("toxicroak", None, *args(), skip=("sac",), own=own)
