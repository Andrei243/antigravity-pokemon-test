# The female Swalot: the male's script (swalot.py, untouched) through the kit's variant(), with shorter whiskers: each
# hangs from beside the lips down the face along his own line but stops where his begins to curl out (his first three
# points and a third of the way to the fourth), so it is some three fifths as long and has no outward curl at its end.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/swalotf.py -- <the export's Swalot+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, tube, sibling, args

WHISKER = "#F4D070"                                  # as the male writes it
sw = sibling("swalot")                               # his surface() (the module holds only its parts; its build is under __main__)


def whiskers(k):
    for s in (1, -1):
        p = [sw.surface((0.3 * s, -0.95, 0.5), 0.016), sw.surface((0.42 * s, -0.9, 0.3), 0.016),
             sw.surface((0.5 * s, -0.86, 0.1), 0.016), sw.surface((0.6 * s, -0.79, -0.02), 0.018)]
        pts = p[:3] + [p[2] + (p[3] - p[2]) * 0.33]
        k.add(f"whisker{'R' if s > 0 else 'L'}", tube(pts, [0.016, 0.016, 0.016, 0.015]), WHISKER, "head", fuse=False)


variant("swalot", None, *args(), skip=("whiskerR", "whiskerL"), own=whiskers)
