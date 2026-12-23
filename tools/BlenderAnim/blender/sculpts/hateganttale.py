# Hategant's Tale Form (plan 46 · CP12a, the giant of Hațeg's tale): Hategant's own sculpt (hategant.py, which is
# minisaur.py's sauropod at its great size, run through variant() with colours of its own) turned to standing stone:
#   blender --background --factory-startup --python sculpts/hateganttale.py -- <the export's Hategant-Tale.glb> <out.glb>
#
# The brief (CP12a): a hide of lichened stone, a menhir and standing stones, a dolmen on its back. So: the green hide
# turned to weathered grey stone with lobes of orange lichen and dark cracks over the shoulders, the hill's moss a
# yellow-green crust, its ferns dry as straw; on the hill's top a dolmen (three uprights under a broad capstone), before it
# a tall leaning menhir and round the hill's shoulders a ring of low standing stones. The face and eyes are the base's.
# Everything stands on the base's own hill (its part "hill", the numbers HILL and HILLR), so it follows the base.
# The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, unit

y = sibling("minisaur")
K = 1.3

BLOTS = (((0.3, -0.12, 0.45), 0.032), ((0.3, 0.3, 0.17), 0.034), ((0.32, -0.2, 0.17), 0.024), ((0.36, 0.6, 0.18), 0.034), ((-0.3, 0.06, 0.13), 0.032), ((-0.3, -0.2, 0.3), 0.03), ((-0.05, 0.62, 0.36), 0.034))        # (toward where, how wide)


def lichened(P, C):
    """Beds of darker and paler stone, and lobes of orange lichen."""
    b = np.sin(P[:, 2] * 52 + 1.6 * np.sin(P[:, 0] * 13 + P[:, 1] * 9))
    C = C * (1 - 0.13 * y.smoothstep(0.55, 0.9, b))[:, None]
    for i, (c, r) in enumerate(BLOTS):
        d = P - P[((P - np.array(c)) ** 2).sum(1).argmin()]; t = np.arctan2(d[:, 2], d[:, 1] + d[:, 0]); e = np.linalg.norm(d, axis=1) / (r * (1.2 + 0.13 * np.sin(3 * t + i) + 0.09 * np.sin(8 * t + 2 * i)))
        C = y.mix(C, "#8A7A3C", y.smoothstep(1.06, 0.94, e)); C = y.mix(C, "#C0A048", y.smoothstep(0.84, 0.72, e))
    return C


STONE = dict(hide="#9A978C", low="#6E6B63", lit="#B3B0A3", cream="#CFC9AE", creamd="#A6A08A", warm="#7E7A6E", nail="#6A665E", naild="#4C4943", wart="#BDB9AA",
             moss="#8B8C3A", mossl="#B4AE50", mossd="#5E6228", fern="#B99B52", fernd="#7F6A34", stone="#7F7B73", stoned="#5C5953", stonel="#A09C92", more=lichened)
MEGALITH = dict(stone="#6F6C68", stoned="#474643", stonel="#99958C")


def megalith(k, name, at, up, r, seed, turn=0.0, taper=0.72, square=4.2):
    """A standing stone: its foot at `at`, along up, r its half sizes (across, deep, tall)."""
    u = unit(*up); s = y.rockbit(np.array(at, float) + u * r[2] * 0.9, r, y.stand(u, turn), seed, square=square, rough=0.045, merge=17.0, taper=taper, n=22)
    y.tint(k, name, s, y.stone_tone(s, MEGALITH), "body", surface="shell")


def own(k):
    hill = next(p for p in k.parts if p["name"] == "hill"); V = hill["V"]
    h = sibling("hategant"); mid = y.body(0, h.HILL[0], 0) * K
    top = lambda x, u: float(V[np.hypot(*(V[:, :2] - (y.body(x, u, 0) * K)[:2]).T) < 0.045][:, 2].max())
    at = lambda x, u, sink=0.03: np.append((y.body(x, u, 0) * K)[:2], top(x, u) - sink)
    u0 = h.HILL[0]; T = at(0, u0 + 0.01)[2]
    # the dolmen: uprights set across the hill's top so that both cameras look under its table
    for i, (x, u, w, turn) in enumerate(((-0.075, u0 - 0.055, 0.032, 10), (0.075, u0 - 0.035, 0.034, 35), (0.01, u0 + 0.1, 0.036, -20))):
        p = at(x, u, 0.035); g = (T + 0.135 - p[2]) / 2
        megalith(k, f"upright{i}", p, (0.02 * (-1) ** i, 0.03, 1), (w * 1.25, w * 0.95, g * 1.06), 210 + i, turn)
    c = y.body(0.0, u0 + 0.01, 0) * K; c[2] = T + 0.152
    s = y.rockbit(c, (0.165, 0.138, 0.036), y.stand((0.1, -0.13, 1), 25), 221, square=3.4, rough=0.06, merge=15.0, taper=0.86, n=26); y.tint(k, "table", s, y.stone_tone(s, MEGALITH), "body", surface="shell")
    # the menhir before it, and the ring of low stones
    megalith(k, "menhir", at(0.03, u0 - 0.205, 0.05), (0.02, -0.16, 1), (0.042, 0.032, 0.125), 230, 15, taper=0.55)
    for i, (x, u, g) in enumerate(((0.135, u0 - 0.13, 0.055), (0.165, u0 + 0.03, 0.06), (0.12, u0 + 0.18, 0.052), (-0.135, u0 - 0.12, 0.055), (-0.165, u0 + 0.05, 0.06), (-0.11, u0 + 0.19, 0.054), (0.0, u0 + 0.245, 0.055))):
        megalith(k, f"ring{i}", at(x, u, 0.035), (0.5 * x / 0.16 * 0.6, 0.3 * (u - u0), 1), (0.03, 0.024, g), 240 + i, 40 * i, taper=0.7)


if __name__ == "__main__":
    src, out = args()
    variant("minisaur", "sauropod", src, out, own=own, big=True, pal=STONE)
