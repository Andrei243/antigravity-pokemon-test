# Sawsbuck's seasons (Summer, Autumn, Winter) as its Spring Form (sawsbuck.py, untouched) through the kit's variant():
#   blender --background --factory-startup --python sculpts/sawsbucksummer.py -- <Sawsbuck-Summer.glb export> <out.glb>
# The family's tables are here; sawsbuckautumn.py and sawsbuckwinter.py call seasons() with their own name.
# From the pictures (they overrule "colours and what grows on its antlers and chest" where they say more):
#   every season: the spring's brown stag, its face, eyes, ears, saddle and orange hem; the blossoms and pink buds of
#   spring gone from the antlers, which end in small yellow tips; the spots on the back in the season's colour.
#   Summer: a great canopy of pointed green leaves on each antler, out to the sides and up; no ruff (the cream chest
#   shows as a bib under the neck); no socks: the legs brown to the hooves.
#   Autumn: on each antler a mass of salmon-red leaves rising and arching out, then hanging down beside the head to
#   the neck, dark red pointed leaves standing out of it; the cream ruff and socks of spring.
#   Winter: bare white antlers; the cream turned white (belly, jaw, ear linings); a big white ruff round the neck's
#   foot with a feathered tuft swept back over each shoulder; white fluffy boots flared over the hooves, fringed.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, ell, tube, blade, hull, lumpy, unit, inside, spline, torus

# the base's colours and part names, as sawsbuck.py writes them
BROWN, CREAM, ANTLER, SPOT = "#86593C", "#F2DFA8", "#5A3324", "#E9849C"
SPRING_FLORA = ("petal*", "bloom", "bud*")           # dl.flower's petals and middles, and the buds at the tips
SPRING_RUFF = ("ruff", "tuft*")
TIP = "#F2C43A"
# the antlers' three tips on the +X side (the beam, the forward tine, the inner tine)
TIPS = [(0.13, -0.195, 1.04), (0.155, -0.29, 0.955), (0.075, -0.225, 1.05)]
LEGS = [(0.061, -0.12), (0.063, 0.155)]

GREEN, DEEP_GREEN = "#1E9E4C", "#127038"
SALMON, LEAF_RED = "#EC6C5A", "#B42C2A"
WHITE = "#F2F1EE"


def tips(k):
    for i, c in enumerate(TIPS):
        k.add(f"tip{i}", ell(c, (0.012, 0.012, 0.014), sub=3), TIP, "head", fuse=False, mirror=True, surface="shell")


def point_leaf(k, name, c, d, n, length, width, color, thick=0.03, mirror=True):
    """A pointed leaf as a flat-faced solid: from c along d, broadest a third of the way, its face to n."""
    c = np.array(c, float); d = unit(*d); n = np.array(n, float); n = n - d * (n @ d); n /= np.linalg.norm(n)
    side = np.cross(n, d)
    pts = []
    for t, w in ((0.0, 0.25), (0.35, 1.0), (0.7, 0.55), (1.0, 0.0)):
        q = c + d * length * t
        for sg in (1, -1):
            for f in (1, -1):
                pts.append(q + side * width * w * sg + n * thick / 2 * f * (1 - 0.6 * t))
    k.add(name, hull(pts), color, "head", fuse=False, mirror=mirror, surface="leaf")


# --- summer --------------------------------------------------------------------------------------------------------
def summer(k):
    tips(k)
    # the canopy on each antler: a broad bushy mass, out to the side and up, shaded under its pointed leaves
    C = np.array((0.2, -0.205, 1.0))
    k.add("canopy", ell(C, (0.18, 0.12, 0.08), rot=(0, -25, 0), deform=lumpy(5, 3, 0.16)), DEEP_GREEN, "head",
          mirror=True, surface="leaf")
    k.add("canopytop", ell(C + (0.0, 0.0, 0.035), (0.16, 0.105, 0.065), rot=(0, -25, 0), deform=lumpy(4, 3, 0.18)),
          GREEN, "head", mirror=True, surface="leaf")
    # the leaves round its rim and over its top, pointing outward from the head
    rim = [(-40, 0.0), (-10, 0.05), (20, 0.1), (50, 0.12), (80, 0.1), (110, 0.05), (140, 0.0), (170, -0.04),
           (200, -0.06), (230, -0.04), (260, -0.03), (300, -0.02), (330, -0.02)]
    for i, (a, up) in enumerate(rim):
        t = math.radians(a)
        d = unit(math.cos(t) * 0.95 + 0.25, math.sin(t), up + 0.15 + 0.35 * max(math.cos(t), 0))
        base = C + np.array((math.cos(t) * 0.11, math.sin(t) * 0.07, 0.02 + 0.05 * math.cos(t)))
        L = 0.15 if abs(math.sin(t)) < 0.6 else 0.11
        point_leaf(k, f"frond{i}", base, d, (0, 0, 1), L, 0.045, GREEN if i % 3 else DEEP_GREEN)
    for i, (x, y, a) in enumerate([(0.12, -0.24, 30), (0.24, -0.17, -20), (0.3, -0.25, 10), (0.16, -0.15, 160)]):
        t = math.radians(a)
        point_leaf(k, f"crown{i}", (x, y, 1.03 + 0.12 * x), (math.cos(t), math.sin(t) * 0.6, 0.6), (0, -0.3, 1),
                   0.13, 0.042, DEEP_GREEN)
    # no socks: the legs brown down to the hooves
    def legs(P):
        ax = np.abs(P[:, 0])
        d = np.min([np.hypot(ax - x, P[:, 1] - y) for x, y in LEGS], axis=0)
        return inside(d - 0.05, 0.002) * inside(P[:, 2] - 0.2, 0.004)
    k.paint(legs, BROWN)


# --- autumn --------------------------------------------------------------------------------------------------------
def autumn(k):
    tips(k)
    # each side's mass: up from the antler, arching out and hanging down beside the head to the neck
    path = [(0.06, -0.215, 1.03), (0.12, -0.21, 1.12), (0.22, -0.205, 1.14), (0.3, -0.2, 1.06), (0.33, -0.195, 0.94),
            (0.335, -0.19, 0.82), (0.32, -0.185, 0.7)]
    # a fused run of bumpy clumps close together (a bushy mass, not a string of beads), thickest on the arch's top
    P = spline(path, per=8)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    for i, s in enumerate(np.arange(0, cum[-1], 0.036)):
        f = s / cum[-1]
        q = np.array([np.interp(s, cum, P[:, j]) for j in range(3)])
        r = 0.088 - 0.04 * f ** 1.3
        k.add(f"clump{i}", ell(q, (r, r * 0.9, r), rot=(0, 0, 37 * i), deform=lumpy(4, 3, 0.18), sub=3), SALMON,
              "head", mirror=True, surface="leaf")
    k.add("crownmass", ell((0.19, -0.205, 1.12), (0.11, 0.09, 0.075), deform=lumpy(5, 3, 0.2)), SALMON, "head",
          mirror=True, surface="leaf")
    # dark red pointed leaves standing out of it
    for i, f in enumerate(np.linspace(0.05, 0.95, 11)):
        j = int(f * (len(P) - 1))
        q = P[j]
        out = unit(q[0] - 0.17, 0.25 * (-1 if i % 2 else 1), q[2] - 0.95)
        r = 0.088 - 0.04 * f ** 1.3
        point_leaf(k, f"redleaf{i}", q + out * r * 0.75, out, (0, -1, 0.2), 0.065, 0.024, LEAF_RED, thick=0.026)


# --- winter --------------------------------------------------------------------------------------------------------
def winter(k):
    tips(k)
    # the ruff: a thick white collar round the neck's foot, a fluffy front, a feathered tuft back over each shoulder
    k.add("collar", torus((0, -0.17, 0.575), (0, -0.42, 0.91), 0.074, 0.055), WHITE, "body")
    k.add("bib", ell((0, -0.215, 0.5), (0.095, 0.06, 0.1), deform=lumpy(5, 3, 0.28)), WHITE, "body")
    for i, (z, dy, dz, L) in enumerate([(0.64, 1.0, 0.3, 0.19), (0.61, 1.0, 0.1, 0.2), (0.58, 1.0, -0.08, 0.17),
                                        (0.55, 1.0, -0.25, 0.12)]):
        base = np.array((0.075, -0.16, z))
        d = unit(0.5, dy, dz)
        k.add(f"wing{i}", blade([base, base + d * L * 0.5, base + d * L], [0.06, 0.048, 0.01], (0, 0, 1), 0.5),
              WHITE, "body", mirror=True)
    for i, (x, z, d) in enumerate([(0.0, 0.42, (0, -0.4, -1)), (0.05, 0.43, (0.6, -0.5, -0.8)),
                                   (0.09, 0.5, (1, -0.4, -0.3))]):
        base = np.array((x, -0.225, z))
        k.add(f"frill{i}", blade([base, base + unit(*d) * 0.035, base + unit(*d) * 0.065], [0.032, 0.022, 0.004],
                                 (0, 1, 0), 0.5), WHITE, "body", mirror=x > 0)
    # the boots: white and flared over the hooves, a fringe of points round their foot
    for (x, y), bone, nm in zip(LEGS, ("leg{s}", "hind{s}"), ("fore", "hind")):
        k.add("boot" + nm,tube([(x, y, 0.215), (x, y, 0.12), (x, y, 0.055)], [0.039, 0.044, 0.054]), WHITE,
              bone, mirror=True)
        for j in range(7):
            t = 2 * math.pi * (j + 0.5) / 7
            r = np.array((math.cos(t), math.sin(t), 0))
            a = np.array((x, y, 0.07)) + r * 0.045
            k.add(f"fringe{nm}{j}", blade([a, a + r * 0.016 + (0, 0, -0.03), a + r * 0.03 + (0, 0, -0.058)],
                                          [0.016, 0.011, 0.003], r, 0.55),
                  WHITE, bone, mirror=True)


SEASONS = {
    #          skipped parts                    colours swapped                                       own parts
    "Summer": (SPRING_FLORA + SPRING_RUFF, {SPOT: "#2C8A40"}, summer),
    "Autumn": (SPRING_FLORA, {SPOT: "#B83A30"}, autumn),
    "Winter": (SPRING_FLORA + SPRING_RUFF, {SPOT: WHITE, CREAM: WHITE, ANTLER: "#E8E5DF"}, winter),
}


def seasons(src, out, which):
    skip, recolor, own = SEASONS[which]
    return variant("sawsbuck", "sawsbuck", src, out, recolor=recolor, skip=skip, own=own)


if __name__ == "__main__":
    seasons(*args(), "Summer")
