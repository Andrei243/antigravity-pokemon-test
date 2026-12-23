# The female Behemowdon: the male's script (behemowdon.py, untouched) through the kit's variant(), with a darker hide:
# his earth brown, its shade, its belly and the rims of the vents each taken down by a third or more. The sandstone, the
# sand, the teeth and the eyes are his, but the line of a shut eye, which would be lost on her hide, is of the sand.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/behemowdonf.py -- <the export's Behemowdon+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, srgb, sibling, args

be = sibling("behemowdon")
DARK = {be.HIDE: "#352C24", be.SHADE: "#271F1A", be.BELLY: "#35271F", be.RIM: "#43392E", be.PORE: "#0E0B08"}
LINE = "#A08254"


def shut_line(k):
    states, decal = k.eye_states, k.decal
    def sandy(look):
        def f(u, v):
            C = np.array(look(u, v), float); C[np.abs(C - srgb(be.INK)).max(1) < 2e-3] = srgb(LINE); return C
        return f
    def eyes(lay):
        def laid(state):
            if state not in ("Open", "Fierce"):
                k.decal = lambda c, n, half, look, **kw: decal(c, n, half, sandy(look), **kw)
            lay(state); k.decal = decal
        states(laid)
    k.eye_states = eyes


if __name__ == "__main__":
    variant("behemowdon", "behemowdon", *args(), recolor=DARK, own=shut_line)
