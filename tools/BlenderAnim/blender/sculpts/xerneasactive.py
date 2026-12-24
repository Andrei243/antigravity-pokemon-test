# Xerneas's Active Mode, built by the kit's variant() from xerneas.py, whose xerneas(src, out, active=True) already
# lays the coloured lights in the tines:
#   blender --background --factory-startup --python sculpts/xerneasactive.py -- <the export's Xerneas-Active.glb> <out.glb>
#
# From the pictures: the Neutral Mode's pale blue antlers turn a pale cream-gold, each tine's end lit in a colour of
# its own (the base's lights); the pale V on the chest, the stripes down the legs and the hooves take the same cream;
# a few small coloured lights shine on the rump's side at the edge of the blue. Body, head, mask and eyes unchanged.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, sibling, on_ell, args

x = sibling("xerneas_first")

CREAM, CREAM2, PALE_A = "#F4ECBE", "#E6D8A0", "#F2EAC8"
# the rump's ellipsoid as raikou.add_trunk lays it in xerneas.py (centre, radii), and its lights (direction, colour)
RUMP_C, RUMP_R = (0.0, 0.17, x.BODY_Z), (0.095, 0.115, 0.1045)
RUMP_LIGHTS = [((0.75, -0.35, 0.55), x.LIGHTS[0]), ((0.72, -0.1, 0.68), x.LIGHTS[1]), ((0.7, 0.15, 0.7), x.LIGHTS[4]),
               ((0.78, 0.05, 0.45), x.LIGHTS[5])]


def lights(k):
    for d, col in RUMP_LIGHTS:
        for s in (1, -1):
            p, n = on_ell(RUMP_C, RUMP_R, (d[0] * s, d[1], d[2]))
            k.decal(p, n, (0.013, 0.011), col, eps=0.003, rings=8, segs=32)


def xerneas_active(src, out):
    variant("xerneas_first", "xerneas", src, out, recolor={x.ANTLER: CREAM, x.ANTLER2: CREAM2, x.PALE: PALE_A}, own=lights,
            active=True)


if __name__ == "__main__":
    xerneas_active(*args())
