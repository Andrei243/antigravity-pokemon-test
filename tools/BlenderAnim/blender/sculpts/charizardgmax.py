# Charizard-Gmax sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/charizardgmax.py -- <the export's Charizard-Gmax.glb> <out.glb>
# Charizard grown to a giant, from the two pictures: largest first, two great wings that are fire (tongues of flame
# fanned up and out from the shoulders), a body that is one huge round belly, pale pink-white in front with gold
# diamonds scattered over its lower half and the orange darkening to brown over the back and shoulders, a thick tail
# curling up on the +X side to a large flame circled by the red clouds, thick arms held forward over the belly with
# three long white claws a hand, short heavy legs with white claws, and Charizard's head carried high on the long neck,
# its jaws open in a roar (two fangs above), flames licking up the back of the neck. Built by Charmander's and
# Charmeleon's functions as Charizard is; the face is Charizard's (charizard.py builds as it is read under __main__,
# but its body is inline: what is needed is copied here and changed).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, outward, srgb, inside, smoothstep, unit, args, sibling, polygon, flame,
                       on_ell, max_clouds, MAX_RED)

cm = sibling("charmander")
cl = sibling("charmeleon")
ORANGE, DARK = "#EE8A2E", "#C0642A"
BELLY = "#F2DCE2"
GOLD = "#F2D22A"
TEAL = srgb("#1E7F94")
MOUTH_IN = "#7A1E22"
FIRE, FIRE_GLOW = "#FF6A1A", "#FF6A1A"
FIRE2, FIRE2_GLOW = "#FF9A1E", "#FF9A1E"
HEART, HEART_GLOW = "#FFD23A", "#FFD23A"

BODY_C, BODY_R = np.array([0.0, -0.02, 0.47]), np.array([0.30, 0.27, 0.28])
FACE = unit(0.3, -0.95, 0.12)               # the fire's flat sides look toward the front


def tongues(k, name, bone, root, specs, face):
    """Tongues of flame from root: (direction, length, width, lean) each, one red piece, one orange and a yellow
    heart on each face, joined a colour (each glowing piece is a material)."""
    outer, mid, hearts = [], [], []
    f = np.array(face, float)
    for i, (d, L, w, lean) in enumerate(specs):
        d = unit(*d)
        base = np.array(root, float) + d * 0.04
        outer.append(flame(base, d, L, w, thick=0.022, lean=lean, face=f))
        mid.append(flame(base + d * 0.02, d, L * 0.72, w * 0.7, thick=0.034, lean=lean * 0.8, face=f))
        # Each layer thicker than the one round it, so it shows on both faces (the back camera's too)
        hearts.append(flame(base + d * 0.04, d, L * 0.4, w * 0.4, thick=0.046, lean=lean * 0.6, face=f))
    k.add(name, cm.join(*outer), FIRE, bone, fuse=False, glow=FIRE_GLOW)
    k.add(name + "mid", cm.join(*mid), FIRE2, bone, fuse=False, glow=FIRE2_GLOW)
    k.add(name + "heart", cm.join(*hearts), HEART, bone, fuse=False, glow=HEART_GLOW)


def fire_wings(k):
    """Two wings of fire fanned up and out from the shoulders, a mirror pair."""
    for s, side in ((1, "R"), (-1, "L")):
        root = np.array([0.13 * s, 0.12, 0.72])
        specs = []
        for a, L, w, lean in ((86, 0.34, 0.17, -0.25), (66, 0.46, 0.2, 0.3), (46, 0.58, 0.21, 0.25),
                              (26, 0.55, 0.2, 0.3), (6, 0.45, 0.17, -0.2), (-14, 0.33, 0.14, 0.25)):
            r = math.radians(a)
            specs.append(((math.cos(r) * s, 0.28, math.sin(r)), L, w, lean * s))
        tongues(k, f"wing{side}", f"wing{side}", root, specs, FACE * np.array([s, 1, 1]))
        # A second row between the first's tongues, a little behind them, so the wing reads as one billowing mass
        specs = []
        for a, L, w, lean in ((76, 0.38, 0.17, 0.25), (56, 0.44, 0.19, 0.3), (36, 0.44, 0.19, -0.2), (16, 0.38, 0.17, -0.25)):
            r = math.radians(a)
            specs.append(((math.cos(r) * s, 0.32, math.sin(r)), L, w, lean * s))
        tongues(k, f"wingback{side}", f"wing{side}", root + np.array([0, 0.035, 0]), specs, FACE * np.array([s, 1, 1]))


def diamond(k, c, n, half, color, hollow=None, eps=0.004):
    D = polygon([(0, 1), (1, 0), (0, -1), (-1, 0)])
    k.decal(c, n, half, color, eps=eps, outline=D, rings=6, segs=48)
    if hollow:
        k.decal(c, n, (half[0] * 0.5, half[1] * 0.5), hollow, eps=eps + 0.003, outline=D, rings=5, segs=48)


def charizard_gmax(src, out):
    k = Kit(src, coat="scales")

    # The head: Charizard's, a tenth larger, carried high on the long neck, the jaws open in a roar
    G = 1.1
    H, HR = np.array([0.0, -0.15, 1.04]), np.array([0.088, 0.09, 0.078]) * G
    def at(x, y, z):
        return H + G * np.array([x, y, z])
    k.add("head", ell(H, HR), ORANGE, "head")
    k.add("snout", ell(at(0, -0.1, -0.005), np.array((0.062, 0.1, 0.048)) * G, rot=(-14, 0, 0)), ORANGE, "head")
    k.add("jaw", ell(at(0, -0.075, -0.085), np.array((0.06, 0.095, 0.03)) * G, rot=(30, 0, 0)), ORANGE, "head")
    k.add("mouthin", ell(at(0, -0.085, -0.05), np.array((0.05, 0.08, 0.03)) * G, rot=(10, 0, 0)), MOUTH_IN, "head")
    k.add("brow", ell(at(0, -0.045, 0.025), np.array((0.075, 0.07, 0.035)) * G, rot=(12, 0, 0)), ORANGE, "head")
    for s in (1, -1):
        k.add(f"horn{'R' if s > 0 else 'L'}", cm.claw(at(0.042 * s, 0.065, 0.03), unit(0.25 * s, 1, 0.1), 0.14 * G,
                                                      0.042 * G, 0.036 * G), DARK, "head", fuse=False, surface="scales")
        k.add(f"fang{'R' if s > 0 else 'L'}", cm.claw(at(0.034 * s, -0.17, -0.042), (0, -0.15, -1), 0.03, 0.018, 0.014,
                                                      up=(0, 1, 0)), cm.CLAW, "head", fuse=False, surface="shell")
    k.decal(at(0.022, -0.205, 0.018), unit(0.25, -0.85, 0.45), (0.007, 0.0055), cm.NOSTRIL, eps=0.004, rings=4, segs=16,
            mirror=True)
    k.add("neckroot", tube([(0, 0.05, 0.64), (0, 0.045, 0.75), (0, 0.0, 0.85)], [0.14, 0.1, 0.075]), ORANGE, "body")
    k.add("neck", tube([(0, 0.0, 0.85), (0, -0.05, 0.93), (0, -0.11, 0.99)], [0.075, 0.066, 0.062]), ORANGE, "head")

    # The body: one great round belly, the hips under it, the shoulders hunched up into the neck's root
    k.add("torso", ell(BODY_C, BODY_R), ORANGE, "body")
    k.add("shoulders", ell((0, 0.04, 0.66), (0.22, 0.18, 0.13)), ORANGE, "body")
    k.add("hips", ell((0, 0.04, 0.3), (0.26, 0.2, 0.14)), ORANGE, "body")

    # Arms: thick, forward and a little down over the belly's upper edge, three long white claws a hand
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add(f"arm{side}", tube(np.array([(0.18, -0.03, 0.67), (0.27, -0.14, 0.62), (0.24, -0.27, 0.57)]) * m,
                                 [0.075, 0.065, 0.055]), ORANGE, f"arm{side}")
        HC = np.array((0.23, -0.31, 0.55))
        k.add(f"hand{side}", ell(HC * m, (0.055, 0.05, 0.048)), ORANGE, f"arm{side}")
        for j, d in enumerate([(0.4, -0.75, -0.55), (0.0, -0.8, -0.6), (-0.4, -0.75, -0.55)]):
            d = unit(*d)
            tip = HC + d * 0.04
            k.add(f"claw{side}{j}", cm.claw(tip * m, np.array(d) * m, 0.1, 0.04, 0.032), cm.CLAW, f"arm{side}",
                  fuse=False, surface="shell")

    # Legs: heavy thighs fused into the hips, a stub of shin, broad feet with three white claws
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add(f"thigh{side}", ell(np.array((0.21, -0.01, 0.26)) * m, (0.15, 0.17, 0.17), rot=(-12, 0, 0)), ORANGE,
              f"leg{side}")
        k.add(f"shin{side}", tube(np.array([(0.22, -0.03, 0.15), (0.22, -0.03, 0.07)]) * m, [0.09, 0.08]), ORANGE,
              f"leg{side}")
        k.add(f"foot{side}", ell(np.array((0.22, -0.07, 0.04)) * m, (0.09, 0.13, 0.045)), ORANGE, f"leg{side}")
        for j, dx in enumerate((-0.042, 0.0, 0.042)):
            b = np.array((0.22 + dx, -0.18, 0.03))
            k.add(f"toe{side}{j}", cm.claw(b * m, np.array((dx * 0.6, -1, -0.35)) * m, 0.055, 0.034, 0.026),
                  cm.CLAW, f"leg{side}", fuse=False, surface="shell")

    # The tail: thick at the hips, back low and curling up on the +X side to its great flame, pale beneath
    TAIL = [(0, 0.15, 0.33), (0.03, 0.33, 0.19), (0.12, 0.47, 0.14), (0.21, 0.54, 0.2), (0.24, 0.56, 0.29)]
    k.add("tail", tube(TAIL, [0.15, 0.1, 0.07, 0.052, 0.042]), ORANGE, "tail")
    cm.flame(k, (0.24, 0.56, 0.3), 1.75)

    # The colours of the body: the pale belly over the front, the back and shoulders darkening to brown
    def belly(P):
        e = ((P[:, 0] / 0.235) ** 2 + ((P[:, 2] - 0.43) / 0.3) ** 2)
        return inside(e - 1, 0.03) * (P[:, 1] < -0.02) * (P[:, 2] < 0.74)
    k.paint(belly, BELLY, on=["torso", "hips", "shoulders"])
    k.paint(cl.tail_underside(TAIL, below=0.02, start=0.24), BELLY, on=["tail"])
    def back(P):
        return smoothstep(0.02, 0.12, P[:, 1]) * smoothstep(0.52, 0.66, P[:, 2]) * (P[:, 2] < 0.9)
    k.paint(back, DARK, on=["torso", "shoulders", "neckroot", "hips"])

    # Gold diamonds scattered over the belly's lower half, most on the +X side the front camera sees
    for (ax, az), (hw, hh), hollow in [((0.35, -0.25), (0.022, 0.034), None), ((0.55, -0.4), (0.02, 0.03), None),
                                        ((0.2, -0.45), (0.024, 0.036), BELLY), ((0.42, -0.58), (0.018, 0.028), None),
                                        ((0.7, -0.2), (0.02, 0.03), BELLY), ((0.1, -0.15), (0.016, 0.026), None),
                                        ((-0.25, -0.5), (0.02, 0.03), None), ((-0.45, -0.3), (0.018, 0.028), BELLY),
                                        ((0.62, -0.55), (0.016, 0.024), None)]:
        p, n = on_ell(BODY_C, BODY_R, (ax, -1, az))
        diamond(k, p, n, (hw, hh), GOLD, hollow)

    # Flames licking up the back of the neck, and the wings of fire
    tongues(k, "neckfire", "body", (0, 0.13, 0.74), [((0.25, 0.6, 1), 0.24, 0.09, 0.2), ((-0.25, 0.6, 1), 0.22, 0.08, -0.2),
                                                     ((0.0, 0.45, 1), 0.3, 0.1, 0.25)], FACE)
    fire_wings(k)

    # The red clouds circling the tail's flame, in open air beside it
    for i, c in enumerate(max_clouds((0.24, 0.56, 0.56), 0.2, 0.05, n=2, arc=120, turn=-10, sweep=70, rise=0.5)):
        k.add(f"cloud{i}", c, MAX_RED, "flame", fuse=False, glow=MAX_RED)

    # The eyes: Charizard's, small and fierce under the brow
    cut = cl.brow_cut(0.32, 0.45)
    de = unit(0.68, -0.68, 0.26)
    E = cm.on_ell(H, HR, de)
    eyes = cl.eyes_under_brow(k, E, de, (0.026 * G, 0.031 * G), cl.fierce_eye(TEAL, cut), cut, srgb(ORANGE))

    k.build(voxel=0.008, smooth=4)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    charizard_gmax(*args())
