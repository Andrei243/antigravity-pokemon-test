# Gigantamax Melmetal sculpted from nothing on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/melmetalgmax.py -- <the export's Melmetal-Gmax.glb> <out.glb>
# Kin of melmetal.py and meltan.py (sibling("meltan")): the line's gold nut, its dark metal ball of an eye with its
# glint, its liquid silver and its dark hex nuts.
#
# From the two pictures, largest mass first: the +X arm, a huge egg of liquid silver (some 0.6 of the height long,
# 0.45 across) hung from the shoulder by a chain of dark nuts and a silver joint, its long axis from the shoulder down
# and out to +X, three dark cubes set in it (a large one in its front face, one at its far end, one on its top); then
# the body, a broad arch of silver whose two thick legs come down from under the head to feet like drops, far apart
# (the stance some 0.8 of the height wide), a dark cube on each foot; the head small on the arch's top: Melmetal's
# gold nut lying back with the dark ball of the eye in its hole, a small grey nut under it at the front; the -X arm a
# short chain of a dark nut and a silver joint to a round silver fist with a dark cube on it, held out at the arch's
# shoulder. Gigantamax's red clouds circle the head's back and -X side. Nothing drawn in the air is left out.
# The skeleton: body (0, 0, 0.36), arms (+-0.13, 0, 0.44), head (0, -0.02, 0.5), legs (+-0.08, 0, 0.22).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Euler
from sculptkit import (Kit, ell, tube, hull, ring_band, axes, srgb, unit, eye_look, args, sibling, max_clouds,
                       MAX_RED)

mt = sibling("meltan")
GOLD, GOLD_IN, SILVER, BALL = mt.GOLD, mt.GOLD_IN, mt.SILVER, mt.BALL
DARK, GREY = "#47484E", "#8D9098"
VOXEL = 0.007
L = 1.25                                      # the stance lifted: the pictures stand taller than wide

HEAD = np.array([0.0, -0.03, 0.61 * L])          # the gold nut's middle
FACE = unit(0, -0.62, 0.78)                   # where its hole looks: forward and up, to the front camera
NUT_AP, NUT_HOLE, NUT_DEPTH = 0.074, 0.041, 0.032
EYE_R = 0.035
EGG, EGGR, EGG_TURN = np.array([0.4, -0.04, 0.52 * L]), np.array([0.285, 0.17, 0.215]), (0, 33, 0)


def turned(shape, R, c):
    V, F = shape
    return V @ R.T + c, F


def nut_toward(c, d, ap, hole, depth):
    """Meltan's nut (meltan.nut, made facing -Y) turned so its hole looks along d, its middle at c."""
    V, F = mt.nut((0, 0, 0), ap, hole, depth, tilt=0)
    a = math.atan2(-d[2], -d[1])           # a turn about X takes -Y to d
    R = np.array(Euler((a, 0, 0)).to_matrix())
    return turned((V, F), R, np.array(c, float))


def prism(c, d, ap, length, turn=0.0):
    """A solid hex nut along d (melmetal.py's): a flat-faced hull of two hexagons, ap from the axis to each flat."""
    a, b = axes(d)
    d = unit(*d)
    r = ap / math.cos(math.radians(30))
    pts = []
    for s in (-0.5, 0.5):
        for i in range(6):
            t = math.radians(turn + 60 * i)
            pts.append(np.array(c, float) + d * length * s + r * (math.cos(t) * a + math.sin(t) * b))
    return hull(pts)


def cube(c, n, size, spin=0.0):
    """A dark cube set in a surface: one face square to n, half of it sunk."""
    a, b = axes(n)
    n = unit(*n)
    t = math.radians(spin)
    a, b = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
    h = size / 2
    return hull([np.array(c, float) + n * (z * h) + a * x * h + b * y * h
                 for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])


def egg_point(d):
    """A point of the egg along d in its own frame, and the outward normal there (in the model's space)."""
    R = np.array(Euler([math.radians(x) for x in EGG_TURN]).to_matrix())
    d = unit(*d)
    p = d / math.sqrt(((d / EGGR) ** 2).sum())
    n = p / EGGR ** 2
    return EGG + R @ p, unit(*(R @ n))


def melmetalgmax(src, out):
    k = Kit(src, coat="metal")

    # ---- the arch: two thick legs from under the head down to drops of feet, far apart
    k.add("apex", tube([(-0.12, 0.02, 0.4 * L), (0.0, 0.02, 0.46 * L), (0.12, 0.02, 0.4 * L)], [0.115, 0.13, 0.115]), SILVER,
          "body")
    k.add("neck", ell((0, -0.01, 0.53 * L), (0.075, 0.07, 0.06)), SILVER, "head")
    for s, sd in ((1, "R"), (-1, "L")):
        # each foot a great drop, flat on the ground, a dark cube sunk in its top
        # the -X foot set a little forward and the +X one back: the stance is turned onto the boards' diagonal
        fy = 0.03 if s > 0 else -0.06
        k.add("leg" + sd, tube([(0.1 * s, 0.02, 0.42 * L), (0.18 * s, 0.025, 0.33 * L), (0.235 * s, 0.02 + fy * 0.5, 0.2 * L),
                                (0.26 * s, fy, 0.09)], [0.105, 0.09, 0.088, 0.1]), SILVER, "leg" + sd)
        k.add("foot" + sd, ell((0.27 * s, fy - 0.015, 0.062), (0.145, 0.13, 0.064)), SILVER, "leg" + sd)
        k.add("ankle" + sd, ell((0.265 * s, fy - 0.012, 0.13), (0.112, 0.1, 0.075)), SILVER, "leg" + sd)
    k.add("footcubeR", cube((0.305, -0.01, 0.15), unit(0.3, -0.35, 1), 0.115, spin=10), DARK, "legR", fuse=False,
          surface="metal")
    k.add("footcubeL", cube((-0.305, -0.1, 0.145), unit(-0.3, -0.35, 1), 0.1, spin=-12), DARK, "legL", fuse=False,
          surface="metal")

    # ---- the head: the gold nut lying back with the eye in its hole, a small grey nut under it at the front
    k.add("eyeball", ell(HEAD - FACE * 0.004, (EYE_R, EYE_R, EYE_R)), BALL, "head")
    k.add("eyenut", nut_toward(HEAD, FACE, NUT_AP, NUT_HOLE, NUT_DEPTH), GOLD, "head", fuse=False, surface="metal")
    k.add("eyenutwall", ring_band(HEAD, FACE, NUT_HOLE * 0.982, NUT_DEPTH * 0.96, thick=0.0018), GOLD_IN, "head",
          fuse=False, surface="metal")
    k.add("neckwell", ell(HEAD - FACE * 0.03, (0.05, 0.05, 0.03)), SILVER, "head")
    k.add("necknut", mt.nut((0, -0.09, 0.51 * L), 0.032, 0.016, 0.022, tilt=0), GREY, "head", fuse=False,
          surface="metal")
    k.add("necknutwall", ring_band((0, -0.09, 0.51 * L), (0, 1, 0), 0.0158, 0.021, thick=0.0016), DARK, "head",
          fuse=False, surface="metal")

    # ---- the +X arm: a chain of dark nuts and a silver joint to the great egg of a fist
    k.add("shouldernutR", prism((0.12, 0.01, 0.6 * L), (1, 0, 0.25), 0.045, 0.06), DARK, "armR", fuse=False,
          surface="metal")
    k.add("jointR", ell((0.185, 0.0, 0.62 * L), (0.055, 0.05, 0.05)), SILVER, "armR")
    k.add("elbownutR", prism((0.235, -0.02, 0.6 * L), (1, -0.2, -0.3), 0.05, 0.055, turn=15), DARK, "armR", fuse=False,
          surface="metal")
    def egg(V):
        V = V.copy()
        s = 1 + 0.18 * V[:, 0]              # narrower toward the shoulder (-x of its own frame)
        V[:, 1] *= s; V[:, 2] *= s
        return V
    k.add("egg", ell(EGG, EGGR, rot=EGG_TURN, deform=egg), SILVER, "armR")
    for name, d, size, spin in (("eggcube0", (0.05, -1, 0.1), 0.13, 8), ("eggcube1", (1, -0.35, -0.1), 0.11, 25),
                                ("eggcube2", (0.2, -0.2, 1), 0.1, 15)):
        p, n = egg_point(d)
        k.add(name, cube(p + n * 0.012, n, size, spin), DARK, "armR", fuse=False, surface="metal")

    # ---- the -X arm: a dark nut, a silver joint, a round silver fist with a dark cube on it
    k.add("shouldernutL", prism((-0.115, 0.01, 0.53 * L), (-1, 0, -0.3), 0.04, 0.055), DARK, "armL", fuse=False,
          surface="metal")
    k.add("jointL", ell((-0.19, -0.09, 0.49 * L), (0.055, 0.05, 0.05)), SILVER, "armL")
    k.add("fistL", ell((-0.28, -0.17, 0.45 * L), (0.082, 0.078, 0.08)), SILVER, "armL")
    k.add("fistcubeL", cube((-0.355, -0.205, 0.45 * L), unit(-0.85, -0.45, 0.1), 0.075, spin=20), DARK, "armL",
          fuse=False, surface="metal")

    # ---- the red clouds circling the head's back and its -X side
    for i, cl in enumerate(max_clouds(HEAD + (0, 0.02, 0.0), 0.15, 0.036, n=3, sweep=50, arc=150, turn=135)):
        k.add(f"cloud{i}", cl, MAX_RED, "head", fuse=False, glow=MAX_RED)

    k.build(voxel=VOXEL, smooth=5, band=0.006, wband=0.05)

    # ---- the eye: the dark ball's face in the hole, its glint (meltan.py's ball_look), looking out along FACE
    def lay(state):
        look = eye_look(state, mt.ball_look, mt.CB, mt.CL, line=0.15)
        k.decal(HEAD + FACE * (EYE_R - 0.004), FACE, (EYE_R * 0.92, EYE_R * 0.92), look, eps=0.0008, rings=20,
                segs=56, up=(0, 0.78, 0.62))
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    melmetalgmax(*args())
