# The female Numel: the male's script (numel.py, untouched) through the kit's variant(), with a bigger hump on her
# back: the same ellipsoid over the same middle, a little broader and longer (0.14 by 0.16 for his 0.13 by 0.15) and
# a good deal taller (0.135 for his 0.1), so her back stands some 0.035 higher. His green cap is painted by height,
# so it climbs with the hump as it does in her picture. Nothing else differs.
#   blender --background --factory-startup --python sculpts/numelf.py -- <the export's Numel+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, ell, args

YELLOW = "#F4C66E"                                   # as the male writes it


def hump(k):
    k.add("hump", ell((0, 0.06, 0.255), (0.14, 0.16, 0.135)), YELLOW, "body")


variant("numel", "numel", *args(), skip=("hump",), own=hump)
