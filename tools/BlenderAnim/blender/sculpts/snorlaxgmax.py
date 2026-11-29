# Gigantamax Snorlax sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py),
# its colours, its sleeping face, its cream feet with their pads and white claws copied from snorlax.py (which builds as
# it is read):
#   blender --background --factory-startup --python sculpts/snorlaxgmax.py -- <the export's Snorlax-Gmax.glb> <out.glb>
#
# From the two pictures: Snorlax asleep on its back, grown into a hill. The masses, largest first: the great teal body
# lying long and low (1.3 times the height across in the pictures), its cream belly to the sky; on the belly a hill of
# grass reaching to 0.7 of the height, ringed low by a thick dark hedge, with pink beds of flowers, a cream path winding
# up it, a ring of little dark conifers and a grey rock round its crest; on the crest a tree in fruit, a dark crown
# (0.3 of the height, 0.34 across) on a short trunk, red fruit in it; the big cream soles of its feet at one end, each a
# brown pad in a cream ring with three white claws standing up over it; the arms lying out at its sides with white
# claws. The pictures hide the head behind the hill: as the game's sculptor has it, the head is at the other end from
# the feet (on the skeleton's head bone, +X), turned to the front camera, its eyes shut, its mouth with two small fangs.
# The red clouds circle the crown, on the body bone (the game's sculptor's), under the crown's top.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, srgb, inside, unit, boxy, eye_look, hull, lumpy, spread, on_ell,
                       max_clouds, MAX_RED, args)

src, out = args()
k = Kit(src, coat="fur")

TEAL, CREAM, PAD, INK, WHITE = "#22708C", "#EFE6CC", "#84664F", "#2A2422", "#FFFFFF"
GRASS, GRASS2, HEDGE, FLOWER, PATH = "#AAC25C", "#7FA24A", "#5C8836", "#D9849A", "#EADCC4"
PINE, CROWN, BARK, FRUIT, ROCK = "#2E5E50", "#2C5C4E", "#6E4A30", "#D23A48", "#A39A9C"

B = np.array([-0.03, 0.0, 0.2])           # the body's middle: long along X, feet at -X, head at +X
BR = np.array([0.43, 0.4, 0.24])
HILL = np.array([-0.04, 0.0, 0.42])
HILLR = np.array([0.4, 0.35, 0.235])
H = np.array([0.47, -0.11, 0.3])           # the head's middle, upright at the +X end, its face to the front
HR = np.array([0.185, 0.16, 0.165])


def settled(V):
    """The body: a broad ball, a little squared, flattened where it lies on the ground."""
    V = boxy(2.2)(V)
    V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.78, V[:, 2])
    return V


# --- the body, its cream belly to the sky ------------------------------------------------------------------------
k.add("body", ell(B, BR, deform=settled), TEAL, "body")
k.paint(lambda P: inside(0.31 - P[:, 2], 0.012), CREAM, on=["body"])

# --- the hill on the belly ----------------------------------------------------------------------------------------
k.add("hill", ell(HILL, HILLR), GRASS, "body", surface="leaf")
k.paint(lambda P: inside(P[:, 2] - 0.52, 0.04), GRASS2, on=["hill"])


def dist_line(x, y, pts):
    pts = np.array(pts, float)
    d = np.full(len(x), 9.0)
    for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
        ex, ey = x2 - x1, y2 - y1
        t = np.clip(((x - x1) * ex + (y - y1) * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, np.hypot(x - x1 - t * ex, y - y1 - t * ey))
    return d


for c, r in (((-0.22, 0.13), 0.1), ((0.13, -0.16), 0.085), ((0.17, 0.15), 0.08), ((-0.25, -0.05), 0.06)):
    k.paint(lambda P, c=c, r=r: inside(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) - r, 0.004) * (P[:, 2] > 0.5),
            FLOWER, on=["hill"])
PATHLINE = [(-0.39, -0.1), (-0.27, -0.2), (-0.14, -0.17), (-0.08, -0.07), (-0.02, -0.02)]
k.paint(lambda P: inside(dist_line(P[:, 0], P[:, 1], PATHLINE) - 0.03, 0.004) * (P[:, 2] > 0.46), PATH, on=["hill"])

# the hedge: thick bushes round the hill's foot, but where the head is
for i, a in enumerate(np.linspace(0, 2 * math.pi, 22, endpoint=False)):
    if abs(math.atan2(math.sin(a), math.cos(a))) < 0.5:
        continue
    r = 0.075 + 0.012 * math.sin(3.7 * i)
    c = HILL + np.array([HILLR[0] * 1.02 * math.cos(a), HILLR[1] * 1.02 * math.sin(a), 0.02 + 0.01 * math.cos(2.3 * i)])
    k.add(f"bush{i}", ell(c, (r, r, r * 0.85), deform=lumpy(4, 3, 0.1)), HEDGE, "body", surface="leaf")

# the little conifers and the rock round the crest
for i, a in enumerate(np.linspace(0.3, 2 * math.pi + 0.3, 8, endpoint=False)):
    if 1.0 < a < 1.5:
        continue
    rr = 0.17 + 0.02 * math.sin(2 * i)
    x, y = HILL[0] + rr * math.cos(a), HILL[1] + rr * 0.9 * math.sin(a)
    z = HILL[2] + HILLR[2] * math.sqrt(max(1 - ((x - HILL[0]) / HILLR[0]) ** 2 - ((y - HILL[1]) / HILLR[1]) ** 2, 0)) - 0.012
    h, w = 0.075 + 0.015 * math.cos(i), 0.032
    k.add(f"pine{i}", hull([(x + w, y, z), (x - w * 0.5, y + w * 0.87, z), (x - w * 0.5, y - w * 0.87, z),
                            (x, y, z + h)]), PINE, "body", fuse=False, surface="leaf")
k.add("rock", hull([(0.12, 0.08, 0.6), (0.2, 0.06, 0.58), (0.18, 0.15, 0.58), (0.13, 0.15, 0.6), (0.15, 0.1, 0.68),
                    (0.18, 0.11, 0.66)]), ROCK, "body", fuse=False, surface="shell")

# the tree in fruit on the crest
k.add("trunk", tube([(-0.02, 0.0, 0.6), (-0.01, 0.0, 0.7), (0.0, 0.0, 0.8)], [0.048, 0.04, 0.036]), BARK, "body")
for i, a in enumerate((0.4, 2.4, 4.4)):
    k.add(f"root{i}", tube([(-0.02, 0.0, 0.66), (-0.02 + 0.06 * math.cos(a), 0.06 * math.sin(a), 0.62)],
                           [0.025, 0.018]), BARK, "body")
CC = np.array([0.0, 0.0, 0.865])
CR = np.array([0.18, 0.16, 0.12])
k.add("crown", ell(CC, CR * 0.9), CROWN, "body", surface="leaf")
for i, d in enumerate(spread(9, 0.7)):
    if d[2] < -0.5:
        continue
    p, n = on_ell(CC, CR * 0.82, d)
    k.add(f"crownlump{i}", ell(p, (0.07, 0.07, 0.06)), CROWN, "body", surface="leaf")
for i, d in enumerate(((0.8, -0.5, 0.2), (-0.6, -0.6, 0.1), (0.3, 0.7, 0.4), (-0.7, 0.4, -0.2), (0.2, -0.8, -0.4))):
    p, n = on_ell(CC, CR * 1.08, d)
    k.add(f"fruit{i}", ell(p, (0.03, 0.03, 0.03), sub=3), FRUIT, "body", fuse=False, surface="shell")

# --- the feet at the -X end, the soles to the world: cream, a brown pad, three white claws over each -----------------
for s, side in ((-1, "R"), (1, "L")):          # the skeleton's L leg is on +Y
    y = 0.27 * s if s > 0 else -0.19      # an uneven pose: the -Y foot drawn up, the board's diagonal clear
    k.add(f"leg{side}", tube([(-0.3, 0.13 * s, 0.22), (-0.39 if s > 0 else -0.3, (0.22 if s > 0 else 0.16) * s, 0.18)], [0.13, 0.12]), TEAL, f"leg{side}")
    FC = np.array([-0.44 if s > 0 else -0.34, y, 0.165])
    k.add(f"foot{side}", ell(FC, (0.085, 0.13, 0.15)), CREAM, f"leg{side}")
    k.decal(FC + (-0.08, 0, 0), (-1, 0, 0), (0.078, 0.085), PAD, eps=0.004, rings=10, segs=48)
    for i, dy in enumerate((-0.06, 0.0, 0.06)):
        base = FC + np.array([-0.035, dy, 0.13 - 0.25 * abs(dy)])
        d = unit(-0.45, dy * 4, 1)
        k.add(f"toe{i}{side}", tube([base, base + d * 0.07], [0.022, 0.003]), WHITE, f"leg{side}", fuse=False,
              surface="shell")

# --- the arms lying out at its sides, near the head end, three white claws at each hand ------------------------------
for s, side in ((-1, "R"), (1, "L")):
    HA = np.array([0.05, 0.44 * s, 0.17])
    k.add(f"arm{side}", tube([(0.2, 0.28 * s, 0.33), (0.14, 0.4 * s, 0.29), HA], [0.1, 0.09, 0.075]), TEAL,
          f"arm{side}")
    AD = unit(*(HA - np.array([0.14, 0.4 * s, 0.29])))
    for i, dz in enumerate((-0.04, 0.0, 0.04)):
        base = HA + AD * 0.05 + np.array([0, 0, dz])
        d = unit(-0.6, 0.6 * s, dz * 5)
        k.add(f"claw{i}{side}", tube([base, base + d * 0.055], [0.02, 0.003]), WHITE, f"arm{side}", fuse=False,
              surface="shell")

# --- the head: Snorlax's, upright at the +X end, turned to the front -------------------------------------------------
def head_shape(V):
    V = boxy(2.4)(V)
    s = 1 + 0.06 * np.clip(-V[:, 2], 0, 1) - 0.1 * np.clip(V[:, 2], 0, 1) ** 2
    V[:, 0] *= s
    return V


k.add("head", ell(H, HR, deform=head_shape), TEAL, "head")
for s, side in ((-1, "L"), (1, "R")):
    EB = H + np.array([0.11 * s, 0.01, 0.12])
    k.add(f"ear{side}", blade([EB, EB + (0.02 * s, -0.004, 0.06), EB + (0.04 * s, -0.008, 0.1)],
                              [0.055, 0.035, 0.004], (0, 1, 0), 0.6), TEAL, f"ear{side}")


def round_head(P):
    return np.arctan2(P[:, 0] - H[0], -(P[:, 1] - H[1])) * HR[0], P[:, 2]


def in_poly(x, y, pts):
    pts = np.array(pts, float)
    res = np.zeros(len(x), bool)
    for (x1, y1), (x2, y2) in zip(pts, np.roll(pts, -1, axis=0)):
        res ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1)
    return res


# the cream face, its top coming down in a point between the eyes (snorlax.py's mask, drawn for this head)
F0 = [(0.0, 0.8), (0.05, 0.828), (0.1, 0.852), (0.15, 0.868), (0.185, 0.862), (0.215, 0.83), (0.235, 0.76),
      (0.24, 0.66), (0.22, 0.55), (0.0, 0.55)]
F0 = F0 + [(-a, z) for a, z in F0[::-1][1:-1]]
FACE = [(a * 0.8, H[2] + (z - 0.765) * 0.9) for a, z in F0]
k.paint(lambda P: inside(np.where(in_poly(*round_head(P), FACE), -1.0, 1.0) * 0.004, 0.003)
        * (P[:, 1] < H[1] + 0.05) * (P[:, 0] > H[0] - 0.22), CREAM, on=["head"])

CI, CC_ = srgb(INK), srgb(CREAM)
FD = unit(0.0, -1, 0.1)                # the face looks forward


def mouth(u, v):
    c = np.tile(CC_, (len(u), 1))
    c[np.abs(v - 0.25 * np.cos(u * math.pi * 1.5)) < 0.55] = CI
    return c


k.decal(H + (0, -HR[1] * 0.93, -0.055), unit(0, -1, 0.12), (0.055, 0.008), mouth, eps=0.003, rings=6, segs=60)
for x in (-0.034, 0.034):
    base = H + np.array([x, -HR[1] * 0.93 - 0.002, -0.063])
    k.add(f"fang{x > 0}", tube([base, base + (0, -0.002, 0.03)], [0.013, 0.002]), WHITE, "head", fuse=False,
          surface="shell")


def slit(u, v):
    c = np.tile(CC_, (len(u), 1))
    c[(np.abs(u) < 0.9) & (np.abs(v - (0.34 * (1 - u * u) - 0.16)) < 0.2)] = CI
    return c


def sleepy(state, flip):
    """eye_look's states on the always-shut slit; Fierce is the slit tilted down toward the nose."""
    if state != "Fierce":
        return eye_look(state, slit, CC_, CI, line=0.2)

    def look(u, v):
        uu = -u if flip else u
        c = np.tile(CC_, (len(u), 1))
        c[(np.abs(u) < 0.9) & (np.abs(v - (0.42 * uu - 0.05)) < 0.2)] = CI
        return c
    return look


def eyes(state):
    for s in (1, -1):
        de = unit(0.36 * s, -0.92, 0.1)
        E = H + np.array([0.068 * s, -0.135, 0.03])
        look = sleepy(state, False)
        k.decal(E, de, (0.042, 0.025), (lambda u, v, look=look, s=s: look(u * s, v)), eps=0.004, rings=20, segs=56)


# --- the red clouds: three wisps circling the crown, in the open air, under its top ----------------------------------
for i, c in enumerate(max_clouds(CC + (0, 0, 0.01), 0.3, 0.045, n=3, arc=270, turn=35, sweep=70, rise=0.2)):
    k.add(f"cloud{i}", c, MAX_RED, "body", fuse=False, glow=MAX_RED)

k.build(voxel=0.0095, band=0.006)
k.eye_states(eyes)
k.export(out)
