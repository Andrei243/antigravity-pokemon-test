# The female Blaziken: the male's script (blaziken.py, untouched) through the kit's variant(), with shorter head
# feathers: the cream mane falling from her crown ends higher down her back (the low part of it and the two side
# locks each stop 0.08 short of his, about the depth of a hand), and the two red horns in a V on her brow are four
# fifths of his length, as her picture has both. The crown of the mane, the head and everything else are his.
#   blender --background --factory-startup --python sculpts/blazikenf.py -- <the export's Blaziken+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, tube, args, sibling

T = sibling("torchic")
RED, CREAM = "#DA3A2C", "#F3E6BE"                      # his colours


def feathers(k):
    # his horns: the same root and way, 0.12 long where his are 0.15
    k.add("horn", T.spike((0.03, -0.078, 0.905), (0.32, 0.1, 0.94), 0.12, 0.021, 0.018), RED, "head", fuse=False,
          mirror=True)
    # his low mane ran (0, 0.19, 0.72) to (0, 0.195, 0.48); hers ends at 0.56
    k.add("manelow", tube([(0, 0.19, 0.72), (0, 0.205, 0.625), (0, 0.198, 0.56)], [0.084, 0.07, 0.035]), CREAM,
          "body")
    # his side locks ended at (0.11, 0.165, 0.54); hers at 0.62
    k.add("lock", tube([(0.045, 0.0, 0.9), (0.085, 0.09, 0.845), (0.11, 0.15, 0.71), (0.11, 0.162, 0.62)],
                       [0.048, 0.058, 0.05, 0.026]), CREAM, "head", mirror=True)


variant("blaziken", "blaziken", *args(), skip=("horn", "manelow", "lock"), own=feathers)
