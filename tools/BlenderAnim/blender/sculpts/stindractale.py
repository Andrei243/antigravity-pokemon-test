# Stindrac's Tale Form (plan 46 · CP12b, the Draco's war banner): Stindrac's own sculpt (stindrac.py, untouched, run
# through variant()) rising to war:
#   blender --background --factory-startup --python sculpts/stindractale.py -- <the export's Stindrac-Tale.glb> <out.glb>
#
# The brief (CP12b): a crest of bronze spear points behind its howling head, flags streaming from its loops, a tongue
# of flame out of its jaws. So: five spear points fanned back off the crown in bronze and gold, a tongue of flame out
# of the open jaws, three flags (crimson, gold and green) streaming out sideways from the cloth body's hump and loops,
# and its crimson and bronze a shade brighter. The face and eyes are the base's to the digit (its KIT: eyes.* lines).
# The form's export is the base's skeleton set 0.006 higher (the game's sculpt of the form hovers), so the whole body
# is raised with it (lift).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, unit

t = sibling("taleform")
st = sibling("stindrac")
nz = sibling("nazdravan")
lu = sibling("lupling")

WARBRONZE, WARGOLD, WARRED, WARGREEN = "#B4844A", "#E2B248", "#C8202A", "#40824C"
SUNFIRE, WHITEHOT = "#FF9A2A", "#FFECAA"
RECOLOR = {st.BRONZE: "#B08450"}


def own(k):
    t.lift(k, 0.006)
    # the crest of spear points fanned back off the crown, in the head's own frame (laid level, facing -Y)
    spears = []
    for i in range(5):
        a = math.radians(-50 + 25 * i)
        root = st.H((0.024 * math.sin(a), 0.0, 0.09))
        tip = st.H((0.16 * math.sin(a), 0.1 + 0.02 * math.cos(a), 0.3 - 0.03 * abs(i - 2)))
        spears.append((root, tip, WARBRONZE if i % 2 == 0 else WARGOLD))
    for j, (root, tip, col) in enumerate(spears):
        k.add(f"tspear{j}", lu.spike(root, tip - root, float(np.linalg.norm(tip - root)), 0.034, 0.01), col, "head", fuse=False, surface="metal")
    # a tongue of flame out of the jaws, leaning forward and up as the head howls
    fl = nz.Flames()
    m = st.H((0, -0.2, -0.008))
    d = st.H((0, -0.5, 0.09)) - st.H((0, 0, 0))
    fl.flame(m, d, 0.15, 0.03, "head", side=(1, 0, 0), flick=0.2, color=SUNFIRE, glow="#FFB040")
    fl.add_to(k, "tfire")
    # flags streaming out sideways from the loops of the cloth body
    for j, (s, out, col) in enumerate(((5.0, (1, 0.15, -0.35), WARRED), (4.1, (1, -0.15, -0.15), WARGOLD),
                                       (2.6, (-1, 0.1, -0.4), WARGREEN))):
        c, tt, n, b, r = st.at(s)
        side = 1 if out[0] > 0 else -1
        p = c + np.array((side * (r + 0.004), 0, 0.01))
        dd = unit(*out)
        path = [p, p + dd * 0.1 + (0, 0, 0.025), p + dd * 0.2 - (0, 0, 0.01), p + dd * 0.29 + (0, 0, 0.02)]
        k.add(f"tflag{j}", st.ribbon(path, 0.075, 0.05, (1.5, 1.7)), col, st.BONES[int(s)], fuse=False)


if __name__ == "__main__":
    src, out = args()
    variant("stindrac", "stindrac", src, out, recolor=RECOLOR, own=own)
