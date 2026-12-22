# Nazdravan's Tale Form (plan 46 · CP12b, the tale of Făt-Frumos's steed, who ate embers and flew him over the world):
# Nazdravan's own sculpt (nazdravan.py, untouched, run through variant()) in its flight:
#   blender --background --factory-startup --python sculpts/nazdravantale.py -- <the export's Nazdravan-Tale.glb> <out.glb>
#
# The brief (CP12b): the wings raised in white-gold fire. So: the folded bronze wings left out, and in their place two
# wings raised high off the shoulders and cupped forward: a bronze arm that goes up from the withers, back to the elbow,
# forward to the wrist and out along the hand; the long quills fanned from it from straight up to down and back; a row of
# shorter ones over them and the coverts' scales over those, on the wing's face and on its back alike; every feather
# alight from its edges, and white-gold fire leaping off the points. The feathers are Nazdravan's own (its feather, on
# this script's private copy of the module, whose two globals for the folded wing's surface, on and OUT, are given the
# raised one's), and the fire is its mane's (Fire). The face and eyes are the base's to the digit (its KIT: eyes.* lines).
# The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, ell, unit

nz = sibling("nazdravan")
m = nz.m

SKIP = ("wingbase*", "covert*", "feather*", "tip*")
WHITEGOLD = [(0, "#FFA83E"), (0.22, "#FFC04A"), (0.48, "#FFDD7E"), (0.75, "#FFF0B8"), (1, "#FFF8DC")]

# ---- the raised wing's surface: p out and back from the shoulder, q up it, off toward the way its face looks ------------------------
ROOT = np.array([0.095, -0.063, 0.725])
SPREAD = unit(0.8, 0.6, 0)
RISE = np.array([0.16, 0.12, 1.0]); RISE = unit(*(RISE - SPREAD * (RISE @ SPREAD)))
FACE = np.cross(RISE, SPREAD); FACE = FACE if FACE[1] < 0 else -FACE


def on(p, q, off=0.0):
    """Cupped: its outer reach and its top bend forward."""
    return ROOT + SPREAD * p + RISE * q + FACE * (off + 0.24 * p * p + 0.1 * max(q, 0) ** 2 - 0.03 * math.sin(min(max(q, 0) / 0.5, 1) * math.pi))


ARM = [(-0.03, -0.06), (0.03, 0.02), (0.085, 0.115), (0.075, 0.2), (0.04, 0.3), (0.05, 0.385), (0.105, 0.435), (0.165, 0.455)]
ARMR = [0.05, 0.052, 0.044, 0.037, 0.034, 0.033, 0.025, 0.008]


def flame(base, d, L, r, bow):
    """The line and the radii of a tongue that leaves a feather: thin where it takes, broad at its middle, flicked up at its point."""
    d = unit(*d); up = unit(*(RISE - d * (RISE @ d)))
    return [base + d * L * t + up * L * (bow * math.sin(2 * math.pi * t) + 0.17 * t ** 3) for t in np.linspace(0, 1, 9)], [r * g for g in (0.3, 0.7, 0.95, 1.0, 0.86, 0.64, 0.42, 0.21, 0.04)]


def add_wing(k):
    C = nz.spline([(p, q, 0) for p, q in ARM], n=101)[:, :2]                       # along the arm, from the shoulder to the hand's end
    fire = nz.Fire(); n = 0
    # the long quills: where on the arm, the way, the length, the breadth
    quills = [(0.97, 74, 0.37, 0.082), (0.93, 62, 0.43, 0.088), (0.89, 50, 0.475, 0.09), (0.85, 38.5, 0.495, 0.092), (0.8, 27, 0.49, 0.092), (0.74, 15.5, 0.47, 0.092), (0.67, 4, 0.44, 0.092), (0.59, -8, 0.405, 0.09), (0.5, -20, 0.365, 0.088), (0.41, -32, 0.32, 0.084), (0.32, -45, 0.27, 0.078)]
    side = 1
    def lay(name, p, q, a, L, w, off, shape, base, lit, heart, **kw):
        nz.on = lambda p, q, o=0.0: on(p, q, side * o); nz.OUT = FACE * side
        nz.feather(k, name, p, q, a, L, w, off, shape, base, lit, heart, **kw)
    nz.FIRE1, nz.FIRE2 = "#FFB23C", "#FFF0BE"
    for i, (s, a, L, w) in enumerate(quills):
        p, q = C[int(s * 100)]; r = math.radians(a); d = np.array([math.cos(r), math.sin(r)])
        lay(f"tquill{i}", p, q, a, L, w, 0.004 - 0.0022 * (i - 5), nz.POINT, ("#8A5A30", "#5E3C22") if i % 2 else ("#7A4C28", "#53341E"), 0.36 + 0.04 * (i % 3), 0.7, bow=-0.05, thick=0.015)
        # the fire off its point
        u = np.array([-d[1], d[0]])
        for f, z, up, long, r0, bow in ((0.62, 0.0, 0.14, 0.56 + 0.04 * math.sin(i * 2.3), 0.0225, 0.06), (0.56, 0.024, 0.34, 0.33, 0.0145, 0.07), (0.72, -0.02, -0.1, 0.27, 0.0135, -0.06)):
            e = np.array([p, q]) + d * L * f + u * (z - 0.05 * L * (f - f * f))
            go = unit(*(on(*(e + d * 0.05)) - on(*e)))
            fire.tongue(*flame(on(*e), go + RISE * up, L * long, r0, bow * (1 if i % 2 else -1)))
    for side in (1, -1):
        # the row over them, on the face and on the back
        for i, (s, a, L, w) in enumerate(quills[1:]):
            p, q = C[int((s - 0.02) * 100)]
            lay(f"tshort{side}{i}", p, q, a - 4, L * 0.56, w * 0.86, 0.022 - 0.0012 * i, nz.POINT, ("#A2703A", "#7A4F2A") if i % 2 else ("#93622F", "#6C4524"), 0.56, 0.82, lift=0.004)
        # the coverts' scales, two rows down the arm
        for r_, (cnt, L, w, off, reach) in enumerate(((10, 0.135, 0.062, 0.036, 0.03), (9, 0.105, 0.056, 0.045, 0.004))):
            for i in range(cnt):
                s = 0.97 - 0.7 * (i + 0.5 * r_) / (cnt - 0.5); p, q = C[int(s * 100)]
                a = float(np.interp(s, [u[0] for u in quills[::-1]], [u[1] for u in quills[::-1]])) - 6; r = math.radians(a)
                lay(f"tcovert{side}{r_}{i}", p + math.cos(r) * reach, q + math.sin(r) * reach, a, L, w, off, nz.SCALE, ("#C88E4C", "#96602F") if (i + r_) % 2 else ("#B47C40", "#875528"), 2, 2, thick=0.012, tilt=-5)
    # the arm, round, along the leading edge
    P = [on(p, q, 0.004) for p, q in ARM]
    shp, f, _ = m.tress(P, ARMR, None, 1.0, seg=18, per=6)
    m.tint(k, "tarm", shp, nz.ramp(f, [(0, nz.BRONZE), (0.3, "#B87440"), (0.6, nz.SHEEN), (1, "#F0B45A")]), "wing{s}", mirror=True)
    k.add("tshoulder", ell((0.085, -0.115, 0.69), (0.05, 0.085, 0.075), rot=(-10, 0, 0)), nz.BRONZE, "body", mirror=True)
    V, Fc = m.join([m.tress(P[::2], r[::2], FACE, 0.7, seg=8, per=1)[0] for P, r, _, _ in fire.tongues])      # each tongue whole: their roots are in the feathers
    m.tint(k, "twingfire", (V, Fc), fire.colours(V, WHITEGOLD), "wing{s}", mirror=True, glow="#FFD67A", surface="hair")


if __name__ == "__main__":
    src, out = args()
    variant("nazdravan", "nazdravan", src, out, recolor={}, skip=SKIP, own=add_wing)
