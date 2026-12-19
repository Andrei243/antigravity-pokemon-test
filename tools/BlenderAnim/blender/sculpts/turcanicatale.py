# Turcanica's Tale Form (plan 46 · CP12b, the lament of Miorița, where the shepherd's death is told as a wedding):
# Turcanica's own sculpt (turcanica.py, untouched, run through variant()) as the bride of the lament:
#   blender --background --factory-startup --python sculpts/turcanicatale.py -- <the export's Turcanica-Tale.glb> <out.glb>
#
# The brief (CP12b): a bridal crown over the horns, the sun at one end and the moon at the other; the fleece the rose
# of dusk. So: the cream wool turned a dusk rose, its ends a paler blush, and over the crown a gilded bridal crown, a
# circlet of points with pearls, its two arms rising out over the horns to a gold sun on the +X side and a silver
# crescent moon on the -X side. The face and eyes are the base's to the digit (its KIT: eyes.* lines). The form's
# export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube, ell, hull, lathe, slab, axes, unit

t = sibling("taleform")

RECOLOR = {
    "#EEE5CD": "#E3B4B6",      # the wool, dusk rose
    "#D9CAA6": "#C78F97",      # its shade
    "#FBF4DE": "#F5D3CF",      # the ringlets' ends, a paler blush
}
GILT, PEARL, SUN, MOON = "#E2B44A", "#FFF4E6", "#FFC94A", "#DCE6FF"

CAP = np.array([0.0, -0.305, 0.8])     # the topknot's middle (turcanica.frame().CAP)
FACING = unit(0, -1, 0.25)             # the sun and moon face the front and a little up


def crescent(c, n, r):
    """A crescent moon centred at c facing n, opening up and out to +X of its own face."""
    a, b = axes(n)[:2]
    outer = [(r * math.cos(th), r * math.sin(th)) for th in np.linspace(math.radians(40), math.radians(320), 22)]
    ic, ir = 0.4 * r, 0.74 * r
    e = math.degrees(math.atan2(r * math.sin(math.radians(40)), r * math.cos(math.radians(40)) - ic))
    inner = [(ic + ir * math.cos(th), ir * math.sin(th)) for th in np.linspace(math.radians(360 - e), math.radians(e), 18)]
    return slab(outer + inner[1:-1], np.array(c, float), a, b, 0.016)


def sun(c, n, r):
    """A sun facing n: a round disc and a ring of short rays."""
    c, n = np.array(c, float), unit(*n)
    a, b = axes(n)[:2]
    shapes = [lathe(c, n, [(0, -0.009), (r, -0.009), (r * 1.04, 0), (r, 0.009), (0, 0.009)], seg=32)]
    for i in range(12):
        th = 2 * math.pi * i / 12
        e = math.cos(th) * a + math.sin(th) * b
        f = -math.sin(th) * a + math.cos(th) * b
        r0 = c + e * r * 0.95
        L = r * (1.6 if i % 2 == 0 else 1.4)
        shapes.append(hull([r0 + f * r * 0.2 + n * 0.007, r0 - f * r * 0.2 + n * 0.007, r0 + f * r * 0.2 - n * 0.007,
                            r0 - f * r * 0.2 - n * 0.007, c + e * L]))
    return t.joined(shapes)


def own(k):
    # the circlet round the topknot, a little tilted forward, with points and pearls
    cc = CAP + (0, 0.005, 0.03)
    axis = unit(0, -0.2, 1)
    a, b = axes(axis)[:2]
    ring = [cc + 0.088 * (math.cos(th) * a + math.sin(th) * b) for th in np.linspace(0, 2 * math.pi, 41)]
    gilt = [tube(ring, [0.012] * len(ring), seg=10)]
    pearls = []
    for i in range(10):
        th = 2 * math.pi * i / 10
        e = math.cos(th) * a + math.sin(th) * b
        f = -math.sin(th) * a + math.cos(th) * b
        base = cc + e * 0.088
        tip = base + axis * 0.05 + e * 0.008
        gilt.append(hull([base + f * 0.018, base - f * 0.018, base + e * 0.01, base - e * 0.01, tip]))
        pearls.append(ell(tip + axis * 0.008, (0.011, 0.011, 0.011), sub=2))
    # its two arms: out from the circlet's sides, over the horns, up to the sun (+X) and the moon (-X)
    ends = {}
    for s in (1, -1):
        root = cc + np.array((0.085 * s, 0.0, 0.0))
        end = np.array((0.205 * s, -0.27, 0.99))
        gilt.append(tube([root, root + (0.05 * s, 0.01, 0.05), end - (0.02 * s, 0, 0.04), end],
                         [0.012, 0.011, 0.01, 0.009], seg=10))
        ends[s] = end + (0.0, -0.004, 0.035)
    k.add("tcrown", t.joined(gilt), GILT, "head", fuse=False, surface="metal")
    k.add("tpearls", t.joined(pearls), PEARL, "head", fuse=False, surface="shell")
    k.add("tsun", sun(ends[1], FACING, 0.045), SUN, "head", fuse=False, glow=SUN, surface="metal")
    k.add("tmoon", crescent(ends[-1], FACING, 0.055), MOON, "head", fuse=False, glow=MOON, surface="metal")


if __name__ == "__main__":
    src, out = args()
    variant("turcanica", "turcanica", src, out, recolor=RECOLOR, own=own)
