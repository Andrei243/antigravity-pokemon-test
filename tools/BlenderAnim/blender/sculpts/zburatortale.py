# Zburator's Tale Form (plan 46 · CP12a, the Zmeu's sun that cannot set): Zburator's own sculpt (zburator.py,
# untouched, run through variant()) as the sun that will not go down:
#   blender --background --factory-startup --python sculpts/zburatortale.py -- <the export's Zburator-Tale.glb> <out.glb>
#
# The brief (CP12a): a ring of sun fire round it, flames running round the ring, its coal gone to glowing embers. So:
# its near-black coal a deep ember red, its gold paler and hotter, and behind it a ring of sun fire standing upright,
# facing forward, with tongues of flame running out round its rim. The face and eyes are the base's to the digit (its
# KIT: eyes.* lines). The form's export (like the species' own today) is the game's hand-built skeleton, not the
# generated one zburator.py was laid out on: its joints stand 0.12 to 0.23 higher and it has no legs. zburator.py
# now raises itself 0.12 onto the species' own export (hovering, as the game's own sculpt does) and hangs its legs and
# talons on the body; this form's skeleton stands 0.053 higher again, so the body is raised 0.05 more here (0.17 in
# all, as it was).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, ring_band, outward

t = sibling("taleform")
zb = sibling("zburator")
nz = sibling("nazdravan")

SUNFIRE, SUNGLOW, WHITEHOT = "#FFA834", "#FFB43C", "#FFECAA"
RECOLOR = {
    zb.COAL: "#76291E",
    zb.COAL2: "#933E28",
    zb.GOLD: WHITEHOT,
}
C = np.array((0.0, 0.07, 0.36))     # the ring's middle, behind the body
R = 0.3


MOVED = {"legR": "body", "legL": "body"}
LIFT = 0.05     # over zburator.py's own 0.12: the form's skeleton stands 0.053 higher than the species'


def own(k):
    for p in k.parts:
        p["bone"] = MOVED.get(p["bone"], p["bone"])
    t.lift(k, LIFT)
    k.add("tring", outward(ring_band(C, (0, 1, 0), R, 0.04, thick=0.03)), SUNFIRE, "body", fuse=False,
          glow=SUNGLOW, surface="shell")
    fl = nz.Flames()
    for i in range(12):
        a = (i + 0.25) * 2 * math.pi / 12
        d = np.array((math.cos(a), 0.0, math.sin(a)))
        if d[2] < -0.75:            # none down into the ground under it
            continue
        tangent = np.array((-math.sin(a), 0.0, math.cos(a)))
        fl.flame(C + d * R, d + tangent * 0.5, 0.1, 0.028, "body", side=(0, 1, 0), flick=0.25, color=SUNFIRE,
                 glow=SUNGLOW)
    fl.add_to(k, "tringfire")


if __name__ == "__main__":
    src, out = args()
    variant("zburator", "zburator", src, out, recolor=RECOLOR, own=own)
