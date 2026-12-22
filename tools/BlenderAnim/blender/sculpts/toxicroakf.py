# The female Toxicroak: the male's script (toxicroak.py, untouched) through the kit's variant(), with her smaller
# throat sac: in her picture the red sac is about nine tenths as wide and seven eighths as tall as his, its top
# under the jaw where his is. His sac ("sac") is left out and hers put in its place; everything else is his.
#   blender --background --factory-startup --python sculpts/toxicroakf.py -- <the export's Toxicroak+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, args, ell

RED = "#EC3E66"                 # his sac's colour, as he writes it


def own(k):
    # his: ell((0, -0.125, 0.575), (0.138, 0.098, 0.108)); hers 0.9 as wide and deep, 0.87 as tall, its top kept
    k.add("sac", ell((0, -0.121, 0.589), (0.124, 0.088, 0.094)), RED, "body", fuse=False, surface="shell")


if __name__ == "__main__":
    variant("toxicroak", "toxicroak", *args(), skip=("sac",), own=own)
