# The female Gloom: the male's script (gloom.py, untouched) through the kit's variant(), with bigger spots on her
# flower: in place of his scatter of small pale spots, one big round pale spot on each of the four lobes, on its
# outer face a little above its middle, some three tenths of the lobe across; the small lobe on top is left plain.
# His spots are decals, which variant() cannot leave out, so they are turned the petals' own colour, and hers are
# laid over them a hair further out.
#   blender --background --factory-startup --python sculpts/gloomf.py -- <the export's Gloom+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, unit, sibling, args

g = sibling("gloom")
SIZE = 0.034                   # her spot's half width (his biggest is 0.019 across a square of that half width)


def spots(k):
    # each lobe as gloom.py lays it out
    for a in (0, 90, 180, 270):
        t = math.radians(a)
        r = g.BALL_R * (1.06 if a == 0 else 1.0)
        c = g.tilted(g.FC + np.array([0.088 * math.sin(t), -0.088 * math.cos(t), -0.004 if a == 0 else 0.0]))
        out = np.array([math.sin(t), -math.cos(t), 0.0])
        d = g.TILT @ unit(*(out * 0.75 + np.array([0, 0, 0.3])))
        p, n = g.od.on_ell(c, (r, r, r * 0.95), d)
        k.decal(p, n, (SIZE, SIZE * 0.92), g.SPOT, eps=0.005, rings=10, segs=40)


variant("gloom", "gloom", *args(), recolor={g.SPOT: g.PETAL}, own=spots)
