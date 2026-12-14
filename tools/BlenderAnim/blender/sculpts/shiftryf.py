# The female Shiftry: the male's script (shiftry.py, untouched) through the kit's variant(), with smaller leaf fans
# on her hands: each of the three leaves 0.8 as long and as broad (0.168 by 0.042 for his 0.21 by 0.052), its brown
# rib shortened with it, from the same hub and in the same spread. (The pictures also show her head's leaves smaller;
# his script gives Shiftry none there, so nothing is changed for them.) Nothing else differs.
#   blender --background --factory-startup --python sculpts/shiftryf.py -- <the export's Shiftry+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, unit, slab, args

GREEN, RIB = "#2E9C48", "#A06A40"                     # as the male writes them
S = 0.8


def her_fans(k):
    hand = np.array([0.19, -0.12, 0.4])
    a = unit(0.55, 0.3, -0.75)
    n0 = unit(0.05, -1, 0.2)
    n = n0 - a * (a @ n0); n /= np.linalg.norm(n)
    spread = np.cross(n, a)
    L, W = 0.21 * S, 0.052 * S
    leaf = [(t * L, W * math.sin(math.pi * t ** 0.75)) for t in np.linspace(0, 1, 18)]
    leaf += [(t * L, -W * math.sin(math.pi * t ** 0.75)) for t in np.linspace(1, 0, 18)[1:-1]]
    rib = [(x * S, y * S) for x, y in [(0.0, 0.011), (0.14, 0.006), (0.15, 0.0), (0.14, -0.006), (0.0, -0.011)]]
    for j, deg in enumerate((-28, 0, 28)):
        th = math.radians(deg)
        d = a * math.cos(th) + spread * math.sin(th)
        ez = np.cross(n, d)
        o = hand + d * 0.015
        k.add(f"fan{j}", slab(leaf, o, d, ez, 0.022), GREEN, "arm{s}", fuse=False, mirror=True, surface="leaf")
        k.add(f"rib{j}", slab(rib, o, d, ez, 0.028), RIB, "arm{s}", fuse=False, mirror=True, surface="leaf")


variant("shiftry", "shiftry", *args(), skip=("fan*", "rib*"), own=her_fans)
