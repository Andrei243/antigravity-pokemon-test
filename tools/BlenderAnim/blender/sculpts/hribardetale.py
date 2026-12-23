# Hribarde's Tale Form (plan 46 · CP12a, the old mushroom of the night forest's tale): Hribarde's own sculpt (hribarde.py, run
# through variant() with colours of its own) by night:
#   blender --background --factory-startup --python sculpts/hribardetale.py -- <the export's Hribarde-Tale.glb> <out.glb>
#
# The brief (CP12a): a night-dark cap, a curtain of moss from its brim, foxfire stalks, glowing cracks. So: the brown cap turned
# the blue-black of the night forest over dusky violet pores, every crack in it a pale foxfire green, the small mushrooms on
# it foxfire too, on stalks twice as tall and giving their own light, and moss hanging in long falls all round the brim, parted
# before the face. The face, the beard and the eyes are the base's.
# The curtain hangs from the base's own rim (cap_at) and leans with the cap (lean), so it follows the base.
# The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling

FOXFIRE = "#8DF2B8"
NIGHT = dict(cap="#2B2C48", capd="#171830", capl="#41446C", crack=FOXFIRE, pore="#7C7698", pored="#4B4668", stem="#B9B7BE", stemd="#7F7C8C", steml="#CFCDD2", root="#96919C",
             moss="#3C6B45", mossl="#5E9A58", mossd="#23452F", fern="#4E9A62", fernd="#2C6244", smcap=FOXFIRE, smcapd="#4FC48A", smstem="#C9F7DA", glow=FOXFIRE)


def own(k):
    h = sibling("hribarde"); y = h.y; H = h.Hair(NIGHT); rs = np.random.RandomState(4); pal = dict(h.PAL, **NIGHT)
    n = 34
    for i in range(n):
        a = -math.pi + 2 * math.pi * (i + rs.uniform(-0.25, 0.25)) / n
        gap = abs(math.degrees(np.angle(np.exp(1j * (a - math.radians(-76))))))                # the face, seen from the game's front
        if gap < 44: continue
        p = h.cap_at(np.array([a]), np.array([h.PORE + 0.6]))[0][0]; inn = np.append((h.CC - p)[:2] * 0.045, 0)
        L = (0.2 + 0.09 * math.sin(i * 2.3) + 0.05 * math.sin(i * 5.1)) * min(1, 0.45 + (gap - 44) / 60); L = min(L, p[2] - 0.12); w = 0.034 * rs.uniform(0.85, 1.2); q = rs.uniform(-0.02, 0.02)
        side = np.array([-math.sin(a), math.cos(a), 0]); out = np.array([math.cos(a), math.sin(a), 0.05])
        H.lock([p + inn * 0.4 + (0, 0, 0.02), p + inn + side * q * 0.3 - (0, 0, L * 0.3), p + inn * 1.2 - side * q - (0, 0, L * 0.66), p + inn * 1.1 + side * q - (0, 0, L)], [w * 0.8, w, w * 0.72, 0.002], out, pal["mossl"] if i % 2 else pal["moss"], pal["mossd"], f=0.42, lines=(-0.4, 0.3), root=0.7, seg=8)
    H.put(k, "curtain")


if __name__ == "__main__":
    src, out = args()
    variant("hribarde", "hribarde", src, out, own=own, pal=NIGHT)
