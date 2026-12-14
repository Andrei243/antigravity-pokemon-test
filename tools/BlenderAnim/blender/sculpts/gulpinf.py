# The female Gulpin: the male's script (gulpin.py, untouched) through the kit's variant(), with a shorter feather on
# her crown: the same yellow leaf from the same root along the same lean, 0.163 long for his 0.19 and as broad as his.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/gulpinf.py -- <the export's Gulpin+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, leaf, outward, unit, args

FEATHER = "#F2D058"                                  # as the male writes it


def feather(k):
    k.add("feather", outward(leaf((0.0, 0.02, 0.17), unit(0.5, -0.06, 0.82), 0.163, 0.068, thick=0.017)), FEATHER,
          "head", fuse=False)


variant("gulpin", None, *args(), skip=("feather",), own=feather)
