# Maushold (the Family of Three) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/mausholdfamilyofthree.py -- <Maushold-Family-Of-Three.glb> <out.glb>
#
# The design, from the references: the family of four with one little one. The two grown mice stand where they stand in
# maushold.py (the one on the left in pale blue-grey shorts, the one on the right in a pale blue-grey vest, each with the
# line's great round head, big round ears, bead eyes and tiny nose), but apart, their heads a gap between them; their
# one little one stands in front of them in the middle (the skeleton's head3), plain white, its head larger for its
# size, and holds a paw of each of them, its arms out to the sides, the parents' inner arms down to it. Built by the
# line's own Mouse and mouse() (tandemaus.py), as maushold.py is; nothing of either script is changed.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, sibling, args

t = sibling("tandemaus")
m4 = sibling("maushold")

BIG, SMALL, SMALL_HEAD, PARENT_X = m4.BIG, m4.SMALL, m4.SMALL_HEAD, m4.PARENT_X
CHILD = 0.46                 # the little one: its head half its parents', its ears under their inner eyes
CHILD_FOOT = (0.0, -0.19, 0.0)  # in front of its parents: its ears clear of their cheeks and below their inner eyes


def child_tail(m):
    """The little one's tail, from its rump round behind it and out to its +X side."""
    pts = [(0.0, 0.038, 0.05), (0.03, 0.085, 0.034), (0.075, 0.1, 0.04), (0.095, 0.085, 0.064),
           (0.08, 0.07, 0.078), (0.064, 0.08, 0.064)]
    return [m.world(p) for p in pts]


def family_of_three(src, out):
    k = Kit(src, coat="fur")
    lp = t.Mouse((-PARENT_X, 0.012, 0), BIG, 0, "a", "head")
    rp = t.Mouse((PARENT_X, -0.012, 0), BIG, 0, "b", "head2")
    kid = t.Mouse(CHILD_FOOT, CHILD, 0, "c", "head3", head_k=SMALL_HEAD, eye_k=1.25)
    # the paws the little one holds, out at its sides a little below its cheeks
    hold_l = np.array([-0.072, -0.136, 0.056])
    hold_r = np.array([0.072, -0.136, 0.056])
    t.mouse(k, lp, "shorts", hands=(hold_l + (0.004, 0.012, 0.004), None), tail=m4.curl(lp, -1))
    t.mouse(k, rp, "vest", hands=(None, hold_r + (-0.004, 0.012, 0.004)), tail=m4.curl(rp, 1))
    t.mouse(k, kid, None, hands=(hold_r + (-0.004, -0.008, -0.004), hold_l + (0.004, -0.008, -0.004)),
            tail=child_tail(kid))
    k.build(voxel=0.0039, smooth=4, band=0.006, wband=0.03)
    k.eye_states(lambda st: t.lay_eyes(k, (lp, rp, kid), st))
    k.export(out)


if __name__ == "__main__":
    family_of_three(*args())
