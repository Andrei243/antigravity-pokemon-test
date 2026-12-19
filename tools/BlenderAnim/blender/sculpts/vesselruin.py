# Vesselruin (one of ours, plan 03 · D14: Ting-Lu at 258 with Chi-Yu in the party) sculpted on the skeleton and clips
# of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/vesselruin.py -- <the export's Vesselruin.glb> <out.glb>
#
# The design (ours; the game's older sculptor, PokemonModels.Ours.Paldea.cs): Ting-Lu grown heavier, the ritual bowl on
# its neck become a great bronze bell hung mouth down over its neck and shoulders, a raised band at its lip, engraved
# panels and rust on its flanks, a loop at its crown and a red seal glowing on its front; the bowl's prongs grown into
# two branching antlers out of the bell's shoulders, bronze darkening to pale verdigris tips. The body, legs, head and
# eyes are tinglu.py's, its eyes a quarter larger.
# The skeleton is Ting-Lu's grown by 1.05 (body (0, 0.021, 0.441), head (0, -0.315, 0.441), tail (0, 0.325, 0.504),
# legs (+-0.136, -0.189, 0.336), hinds (+-0.136, 0.21, 0.336)): everything is authored in tinglu.py's space and laid
# onto it by Scaled, below (scale 1.05 about the origin), so the parts stand on the export's own joints.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import sculptkit
from sculptkit import Kit, tube, hull, lathe, unit, variant, args

BRONZE, BRONZE2, BRONZEDK, RUSTSPOT = "#3F7769", "#5A968A", "#22423A", "#93402C"
ANTLER, TIP = "#4C6E5E", "#9CC4B0"
SEAL, SEALIN, SEALGOLD = "#E2322A", "#8E1410", "#F2B848"


def scaled(scale, shift=(0.0, 0.0, 0.0), eye_grow=1.0):
    """
    A Kit that lays every part, paint and patch it is handed onto a skeleton grown by `scale` (x, y, z, about the
    origin) and moved by `shift`: one of ours built on its forebear's script, whose export's joints are the forebear's
    grown. eye_grow: the eyes' patches (rings=20, segs=56, as every eye of ours is laid) that much larger.
    """
    S = np.array(scale, float) * np.ones(3)
    T = np.array(shift, float)

    class Scaled(Kit):
        def add(self, name, shape, color, bone, fuse=True, mirror=False, glow=None, surface=None, carve=False):
            V, F = shape
            Kit.add(self, name, (np.asarray(V, float) * S + T, F), color, bone, fuse=fuse, mirror=mirror, glow=glow,
                    surface=surface, carve=carve)

        def paint(self, mask, color, on=None):
            Kit.paint(self, lambda P, m=mask: m((P - T) / S), color, on=on)

        def decal(self, center, normal, half, color, up=(0, 0, 1), eps=0.004, outline=None, rings=14, segs=44,
                  surface=None, mirror=False, flip=False, mirror_outline=False):
            n = np.array(normal, float) / S
            u = np.array(up, float) * S
            g = float(S.mean()) * (eye_grow if (rings, segs) == (20, 56) else 1.0)
            Kit.decal(self, np.array(center, float) * S + T, n / np.linalg.norm(n), tuple(h * g for h in half), color,
                      up=u / np.linalg.norm(u), eps=eps, outline=outline, rings=rings, segs=segs, surface=surface,
                      mirror=mirror, flip=flip, mirror_outline=mirror_outline)

    return Scaled


# --- the bell, in tinglu.py's space ----------------------------------------------------------------------------------
BC = np.array([0.0, -0.27, 0.575])           # the middle of its mouth
BD = unit(0, 0.12, 1)                        # its axis, tipped back a little
BX = np.array([1.0, 0, 0])
BY = unit(*np.cross(BD, BX))                 # toward its front (-Y)
if BY[1] > 0:
    BY = -BY


def B(r, th, s):
    """A point of the bell's frame: r from its axis at angle th (0 is +X, pi/2 its front), s up the axis."""
    return BC + r * math.cos(th) * BX + r * math.sin(th) * BY + s * BD


def bell_r(s):
    return float(np.interp(s, [-0.02, 0.04, 0.1, 0.2, 0.27, 0.33, 0.37, 0.385],
                           [0.262, 0.222, 0.196, 0.18, 0.172, 0.145, 0.09, 0.0]))


def bell(k):
    # the bell, mouth down over the neck: the hollow's roof, its inner wall, the lip, the outer flank up to the crown
    k.add("bell", lathe(BC, BD, [(0, 0.1), (0.15, 0.08), (0.2, 0.01), (0.236, -0.02), (0.264, -0.02), (0.262, 0.0),
                                 (0.238, 0.03), (0.21, 0.06), (0.196, 0.1), (0.183, 0.18), (0.176, 0.24),
                                 (0.165, 0.29), (0.145, 0.33), (0.112, 0.36), (0.065, 0.378), (0.0, 0.385)], seg=56),
          BRONZE, "head", fuse=False, surface="metal")
    # the raised band over the lip and a thinner one at the shoulder
    k.add("lipband", lathe(BC, BD, [(0.25, 0.006), (0.27, 0.01), (0.266, 0.032), (0.236, 0.036)], seg=56), BRONZEDK,
          "head", fuse=False, surface="metal")
    k.add("shoulderband", lathe(BC, BD, [(0.168, 0.27), (0.18, 0.272), (0.174, 0.288), (0.158, 0.29)], seg=56),
          BRONZEDK, "head", fuse=False, surface="metal")
    # engraved panels on its flanks: raised plates, the front one left for the seal
    for i, (th, w) in enumerate([(0.0, 0.5), (math.pi, 0.5), (-math.pi / 2, 0.6), (-math.pi / 2 - 1.1, 0.4),
                                 (-math.pi / 2 + 1.1, 0.4), (math.pi / 2 + 1.0, 0.36), (math.pi / 2 - 1.0, 0.36)]):
        pts = []
        for t in np.linspace(th - w / 2, th + w / 2, 4):
            for s in (0.09, 0.2):
                for dr in (-0.004, 0.008):
                    pts.append(B(bell_r(s) + dr, t, s))
        k.add(f"panel{i}", hull(pts), BRONZE2, "head", fuse=False, surface="metal")
    # rust spots
    for i, (th, s, r) in enumerate([(0.5, 0.06, 0.022), (2.5, 0.15, 0.02), (-0.8, 0.22, 0.018), (-2.4, 0.07, 0.02),
                                    (1.9, 0.26, 0.015), (-1.6, 0.27, 0.016)]):
        c = B(bell_r(s), th, s)
        n = unit(*(c - (BC + s * BD)))
        a = unit(*np.cross(n, BD))
        pts = [c + n * 0.01 + a * r * math.cos(q) + BD * r * 0.8 * math.sin(q)
               for q in np.linspace(0, 2 * math.pi, 7, endpoint=False)]
        k.add(f"bellrust{i}", hull(pts + [c - n * 0.008]), RUSTSPOT, "head", fuse=False, surface="metal")
    # the loop at its crown
    top = BC + 0.38 * BD
    ring = [top + 0.03 * BD + BX * 0.045 * math.cos(q) + BD * 0.045 * math.sin(q) for q in np.linspace(0, 2 * math.pi, 13)]
    k.add("crownloop", tube(ring, [0.014] * len(ring)), BRONZEDK, "head", fuse=False, surface="metal")
    # the red seal on its front: a disc, a darker ring on it and a gold mark in its middle
    th = math.pi / 2
    sc = B(bell_r(0.15) + 0.006, th, 0.15)
    sn = unit(*(sc - (BC + 0.15 * BD)))
    k.add("seal", lathe(sc - sn * 0.008, sn, [(0, 0), (0.07, 0), (0.07, 0.016), (0.062, 0.02), (0, 0.02)], seg=40),
          SEAL, "head", fuse=False, surface="metal", glow=SEAL)
    k.add("sealring", lathe(sc + sn * 0.006, sn, [(0.042, 0), (0.052, 0), (0.052, 0.02), (0.042, 0.02)], seg=40),
          SEALIN, "head", fuse=False, surface="metal")
    a = unit(*np.cross(sn, BD)); b = np.cross(sn, a)
    mark = [sc + sn * 0.02 + 0.026 * (a * math.cos(q) + b * math.sin(q)) * (1.0 if j % 2 == 0 else 0.45)
            for j, q in enumerate(np.linspace(0, 2 * math.pi, 10, endpoint=False))]
    k.add("sealmark", hull(mark + [sc + sn * 0.006]), SEALGOLD, "head", fuse=False, surface="metal", glow=SEALGOLD)


def antlers(k):
    """Two branching antlers out of the bell's shoulders, out and up, three tines each, pale at the tips."""
    for s in (1, -1):
        sd = "R" if s > 0 else "L"
        root = B(0.166, 0.0 if s > 0 else math.pi, 0.28)
        beam = [root, root + (0.06 * s, 0.02, 0.07), root + (0.11 * s, 0.03, 0.15), root + (0.13 * s, 0.0, 0.23),
                root + (0.12 * s, -0.03, 0.29)]
        k.add("beam" + sd, tube(beam, [0.03, 0.026, 0.022, 0.017, 0.011]), ANTLER, "head", fuse=False, surface="metal")
        k.add("beamtip" + sd, tube(beam[3:] + [beam[4] + (-0.008 * s, -0.012, 0.03)], [0.0175, 0.0115, 0.004]), TIP,
              "head", fuse=False, surface="metal")
        for j, (at, d, ln) in enumerate([(1, (0.03 * s, -0.07, 0.05), 0.09), (2, (0.07 * s, 0.03, 0.06), 0.1),
                                         (3, (-0.04 * s, 0.05, 0.06), 0.08)]):
            b0 = np.array(beam[at])
            dd = np.array(d) / np.linalg.norm(d)
            pts = [b0, b0 + dd * ln * 0.55 + (0, 0, 0.01), b0 + dd * ln + (0, 0, 0.025)]
            k.add(f"tine{j}" + sd, tube(pts, [0.016, 0.011, 0.004]), ANTLER, "head", fuse=False, surface="metal")
            k.add(f"tinetip{j}" + sd, tube([pts[1], pts[2]], [0.0115, 0.0035]), TIP, "head", fuse=False,
                  surface="metal")


def own(k):
    bell(k)
    antlers(k)


def vesselruin(src, out):
    sculptkit.Kit = scaled(1.05, eye_grow=1.25)
    try:
        variant("tinglu", "tinglu", src, out,
                skip=("bowl", "floor", "band", "panel*", "rust*", "knob", "backprong", "fork", "frontprong",
                      "sideprong*"),
                own=own)
    finally:
        sculptkit.Kit = Kit


if __name__ == "__main__":
    vesselruin(*args())
