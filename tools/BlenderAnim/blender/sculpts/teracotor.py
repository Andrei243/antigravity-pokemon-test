# Teracotor (No. 10232, Carpathia, Fire/Rock), sculpted from nothing on the skeleton and clips of the game's own export:
#   blender --background --factory-startup --python sculpts/teracotor.py -- <the export's Teracotor.glb> <out.glb>
#
# Grown from Sobitel's script (sibling("sobitel"): its tile, tiled wall and box, vent eye, fire door, foot, caps and
# smoke). From the picture (docs/art/reference/gemini/carpathia/10232-Teracotor.jpg) and the brief
# (CP-dex-4b-towns-more.md, "232. Teracotor: a village stove"): a big old village stove, a block a little wider than
# tall, clad in glazed tiles of green and cream: a band of large cream tiles with flowers and leafy sprigs in relief
# round its top, cream columns at the corners of its front and down the middle of each side, green tiles elsewhere;
# an iron rim round its top with caps on the corners, an iron plinth round its foot, and four short square iron feet
# under it (the skeleton's two leg bones carry two each). On top two stepped tiers, cream round their sides and green
# on top, and on them a stout iron chimney on a collar, bent up into an elbow toward +X, with a short curl of smoke at
# its mouth (as Sobitel's: the line keeps it). Its face: two round iron vents for eyes, glowing orange between their
# bars, and under them a glowing fire door with a flame and coals, its little leaf swung open on the -X hinge. Its
# arms are tiled pillars that lean out from its upper corners and reach the ground: an iron cap at the shoulder, two
# cream tiled blocks and a green one, and an iron firebox at the foot whose grates glow. The back carries the cream
# band and its flowers round, the arms' tiles, and an ash grate low down.
#
# Skeleton: root, body (0, 0, 0.65), chimney (0, 0.02, 1.09), armL/armR (-+0.38, 0, 0.84), legL/legR (-+0.2, 0, 0.28).
# The stove on body, the chimney on chimney, each pillar arm on its arm bone from the shoulder down, two feet on each
# leg bone.
#
# Reference ratios (picture): the block 0.57 of the height to the chimney's top (built 0.55); the block 1.25 times as
# wide as tall (built 1.25); the arm 0.23 of the height across (built 0.22), its firebox 0.24 (built 0.25); the
# vent 0.17 of the block's width (built 0.18); the door 0.39 of it (built 0.39); the feet showing 0.07 of the height
# (built 0.09). Sobitel's grown form: the same tile, vent, door, feet and caps, larger and further along (a cream
# band, flowers, arms, a stepped top, glowing vents).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, outward, srgb, unit, boxy, args, sibling

so = sibling("sobitel")
IRON, IRON_DK, IRON_LT, INK = so.IRON, so.IRON_DK, so.IRON_LT, so.INK
GREEN, GREEN2, GREEN_LIT = "#3F7D46", "#37723E", "#4C8E52"
CREAM, CREAM2 = "#E8DEC0", "#DDD2B0"
RELIEF = "#B9AE88"
GROUT = "#9A9C86"
GLOW = so.GLOW
EMBER = "#FF9A36"

C = np.array([0.0, 0.0, 0.52])
H = np.array([0.35, 0.26, 0.34])         # z 0.18 to 0.86
T = so.T
EYE_X, EYE_Z, EYE_R = 0.15, 0.612, 0.066
DOOR = np.array([-0.02, 0.0, 0.37])
DOOR_W, DOOR_H = 0.125, 0.095


def framed(p, ex, n, ez, V):
    M = np.stack([ex, n, ez], 1)
    return V @ M.T + p


def petal(p, ex, n, ez, at, size, ang, rr=(1.0, 0.45)):
    """A small raised petal or leaf on a tile's face, at (a, b) in the face, turned by ang."""
    ca, sa = math.cos(ang), math.sin(ang)
    d = ex * ca + ez * sa
    s = -ex * sa + ez * ca
    V, F = ell((0, 0, 0), (size * rr[1], 0.0065, size * rr[0]), sub=2)
    M = np.stack([s, n, d], 1)
    return V @ M.T + p + ex * at[0] + ez * at[1] + n * 0.002, F


def ornament_for(kind):
    """The relief a cream tile carries: a flower (a ring of petals round a heart) or a sprig (a stem and leaves)."""
    def lay(k, p, ex, n, ez, w, h, r, i, kind=kind):
        if not kind(r, i):
            return
        m = min(w, h)
        nm = f"orn{len(k.parts)}"
        if kind(r, i) == "flower":
            for j in range(5):
                a = j / 5 * 2 * math.pi + 0.3
                k.add(f"{nm}p{j}", petal(p, ex, n, ez, (math.cos(a) * m * 0.36, math.sin(a) * m * 0.36), m * 0.3,
                                         a, (1.0, 0.55)), RELIEF, "body", fuse=False, surface="shell")
            k.add(f"{nm}c", petal(p, ex, n, ez, (0, 0), m * 0.16, 0, (1.0, 1.0)), CREAM2, "body", fuse=False,
                  surface="shell")
        else:
            st = min(h * 0.75, m * 1.3)
            k.add(f"{nm}s", petal(p, ex, n, ez, (0, 0), st, math.pi / 2, (1.0, 0.06 / max(st, 0.01) * 0.3 + 0.07)),
                  RELIEF, "body", fuse=False, surface="shell")
            for j, (b, sgn) in enumerate([(-0.45, 1), (-0.05, -1), (0.3, 1), (0.62, -1)]):
                a = math.pi / 2 - sgn * 0.85
                k.add(f"{nm}l{j}", petal(p, ex, n, ez, (sgn * m * 0.22, b * st), m * 0.26, a, (1.0, 0.45)), RELIEF,
                      "body", fuse=False, surface="shell")
    return lay


def arm(k, s):
    """A tiled pillar arm, leaning out from the upper corner to the ground: an iron cap, two cream blocks, a green
    block, an iron firebox whose grates glow."""
    bone = "armR" if s > 0 else "armL"
    top = np.array([0.475 * s, -0.02, 0.81])
    u = unit(0.17 * s, -0.06, -0.98)                   # down along the arm
    Z = -u
    X = np.cross((0, 1.0, 0), Z); X /= np.linalg.norm(X)
    Y = np.cross(Z, X)
    R = np.stack([X, Y, Z], 1)
    k.add(f"shoulder{s}", so.box_hull(top + Z * 0.02, (0.108, 0.125, 0.065), bevel=0.012, R=R), IRON, bone,
          fuse=False, surface="metal")
    for j, (d, col) in enumerate([(0.17, CREAM), (0.35, CREAM), (0.53, GREEN)]):
        c = top + u * d
        half = (0.088, 0.1, 0.072)
        k.add(f"armcore{s}{j}", so.box_hull(c, half, R=R), GROUT, bone, fuse=False, surface="shell")
        if col == CREAM:
            orn = ornament_for(lambda r, i: "flower" if (i + j) % 2 == 0 else "sprig")
            k_orn = orn
        else:
            k_orn = None
        so.tile_box(k, f"arm{s}{j}", c, half, ["front", "back", "right", "left"], 1,
                    {"front": 2, "back": 2, "right": 1, "left": 1}, lambda r, i, col=col: col, bone, R=R,
                    stagger=False, ornament={"front": k_orn, "back": None, "right": k_orn if s > 0 else None,
                                             "left": k_orn if s < 0 else None})
    # the firebox on the ground, its grates glowing on the front and the outer side
    fc = np.array([0.6 * s, -0.07, 0.1])
    k.add(f"firebox{s}", so.box_hull(fc, (0.12, 0.13, 0.1), bevel=0.012), IRON, bone, fuse=False, surface="metal")
    k.add(f"fireboxlip{s}", so.box_hull(fc + (0, 0, 0.098), (0.128, 0.138, 0.014), bevel=0.004), IRON_DK, bone,
          fuse=False, surface="metal")
    for face, ex, n, W in [("f", np.array([1.0, 0, 0]), np.array([0, -1.0, 0]), 0.13),
                           ("o", np.array([0, 1.0 * s, 0]), np.array([1.0 * s, 0, 0]), 0.12)]:
        o = fc + n * (0.13 if face == "f" else 0.12)
        k.add(f"grate{face}{s}", slab([(-0.085, -0.055), (0.085, -0.055), (0.085, 0.055), (-0.085, 0.055)], o, ex,
                                      (0, 0, 1), 0.008), EMBER, bone, fuse=False, glow=EMBER)
        for b in range(5):
            x = -0.068 + b * 0.034
            k.add(f"gbar{face}{s}{b}", so.box_hull(o + ex * x + n * 0.006, (0.006, 0.006, 0.058),
                                                   R=np.stack([ex, n, np.array([0, 0, 1.0])], 1)), IRON_DK, bone,
                  fuse=False, surface="metal")


def teracotor(src, dest):
    k = Kit(src, coat="shell")
    k.add("core", ell(C, H, deform=boxy(10)), GROUT, "body")
    yface = C[1] - H[1] - T
    for s in (1, -1):
        so.vent_puck(k, s * EYE_X, yface, EYE_Z, EYE_R)

    rows = 4
    def front_col(r, i):
        if r == rows - 1 or (r == 2 and i in (0, 3)):
            return CREAM
        return GREEN if (r + i) % 2 else GREEN2
    def side_col(r, i):
        if r == rows - 1 or (r == 2 and i == 1):
            return CREAM
        return GREEN if (r + i) % 2 else GREEN2
    back_col = front_col
    def front_orn(r, i):
        if r == rows - 1:
            return "flower" if i in (1, 2) else "sprig"
        return "sprig" if (r == 2 and i in (0, 3)) else None
    def side_orn(r, i):
        if r == rows - 1:
            return "flower" if i == 1 else "sprig"
        return "sprig" if (r == 2 and i == 1) else None
    back_orn = front_orn
    def door_gap(r, i, a, b):
        return abs(a - DOOR[0]) < DOOR_W + 0.012 and abs(b + C[2] - DOOR[2]) < DOOR_H + 0.012
    so.tile_box(k, "tile", C, H, ["front", "back", "right", "left"], rows, {"front": 4, "back": 4, "right": 3, "left": 3},
                {"front": front_col, "back": back_col, "right": side_col, "left": side_col}, "body", stagger=False,
                skip={"front": door_gap, "back": None, "right": None, "left": None},
                ornament={"front": ornament_for(front_orn), "back": ornament_for(back_orn),
                          "right": ornament_for(side_orn), "left": ornament_for(side_orn)})
    so.tile_box(k, "tile", C, H, ["top"], 3, 4, lambda r, i: GREEN if (r + i) % 2 else GREEN2, "body", stagger=False)

    # Iron: the rim round the top with caps on its corners, the plinth with its caps, four feet
    zt = C[2] + H[2] + T * 0.5
    for i, (c, half) in enumerate([((0, -(H[1] + T), zt), (H[0] + T + 0.012, 0.016, 0.022)),
                                   ((0, H[1] + T, zt), (H[0] + T + 0.012, 0.016, 0.022)),
                                   ((H[0] + T, 0, zt), (0.016, H[1] + T + 0.012, 0.022)),
                                   ((-(H[0] + T), 0, zt), (0.016, H[1] + T + 0.012, 0.022))]):
        k.add(f"rim{i}", so.box_hull(c, half, bevel=0.005), IRON, "body", fuse=False, surface="metal")
    so.corner_caps(k, "cap", C, H + T * 0.8, zt + 0.012, 0.036, "body")
    k.add("plinth", so.box_hull((0, 0, 0.15), (H[0] + T + 0.014, H[1] + T + 0.014, 0.034), bevel=0.01), IRON, "body",
          fuse=False, surface="metal")
    so.corner_caps(k, "footcap", C, H + T + 0.016, 0.165, 0.028, "body", top=False)
    for bone, x in (("legR", 0.2), ("legL", -0.2)):
        for y in (-0.15, 0.15):
            so.foot(k, f"{bone}{'f' if y < 0 else 'b'}", x, y, 0.072, 0.125, bone)

    # The stepped top: two tiers, cream round their sides, green on top
    z0 = C[2] + H[2] + T
    for j, (half, sides) in enumerate([((0.25, 0.19, 0.042), 4), ((0.175, 0.13, 0.032), 3)]):
        c = np.array([0, 0.0, z0 + half[2]])
        k.add(f"tiercore{j}", so.box_hull(c, half), GROUT, "body", fuse=False, surface="shell")
        so.tile_box(k, f"tier{j}", c, half, ["front", "back", "right", "left"], 1,
                    {"front": sides, "back": sides, "right": 3, "left": 3}, lambda r, i: CREAM, "body",
                    stagger=False, t=0.014)
        so.tile_box(k, f"tier{j}", c, half, ["top"], 2, sides, lambda r, i: GREEN if (r + i) % 2 else GREEN2, "body",
                    stagger=False, t=0.014)
        z0 = c[2] + half[2] + 0.014

    # The chimney on its collar, bent up into an elbow toward +X, and its curl of smoke
    pb = np.array([0.0, 0.02, z0])
    k.add("collar", so.box_hull(pb + (0, 0, 0.045), (0.072, 0.072, 0.045), bevel=0.01), IRON, "chimney", fuse=False,
          surface="metal")
    k.add("collarband", lathe(pb + (0, 0, 0.09), (0, 0, 1), [(0, -0.004), (0.07, -0.004), (0.07, 0.02), (0, 0.02)],
                              seg=32), IRON_DK, "chimney", fuse=False, surface="metal")
    pipe = [pb + (0, 0, 0.1), pb + (0, 0, 0.16), pb + (0.022, 0, 0.215), pb + (0.08, 0, 0.245)]
    k.add("pipe", outward(tube(pipe, [0.052, 0.052, 0.05, 0.05], seg=20)), IRON, "chimney", fuse=False,
          surface="metal")
    k.add("piperim", lathe(pb + (0.08, 0, 0.245), unit(1, 0, 0.45), [(0, -0.016), (0.058, -0.016), (0.058, 0.012),
                                                                     (0, 0.012)], seg=28), IRON_DK, "chimney",
          fuse=False, surface="metal")
    so.smoke(k, pb + (0.125, 0, 0.265), 0.058)

    # The mouth, and the ash grate low on the back
    so.fire_door(k, (DOOR[0], yface, DOOR[2]), DOOR_W, DOOR_H, coals=True)
    yb = C[1] + H[1] + T
    k.add("ashgrate", so.box_hull((0, yb + 0.008, 0.27), (0.11, 0.01, 0.05), bevel=0.003), IRON, "body", fuse=False,
          surface="metal")
    k.add("ashglow", slab([(-0.08, -0.03), (0.08, -0.03), (0.08, 0.03), (-0.08, 0.03)], (0, yb + 0.019, 0.27),
                          (-1, 0, 0), (0, 0, 1), 0.006), EMBER, "body", fuse=False, glow=EMBER)
    for b in range(4):
        k.add(f"ashbar{b}", so.box_hull((-0.06 + b * 0.04, yb + 0.024, 0.27), (0.007, 0.006, 0.034)), IRON_DK, "body",
              fuse=False, surface="metal")

    # The arms; the relief laid on an arm's tiles goes with the arm
    for s in (1, -1):
        n0 = len(k.parts)
        arm(k, s)
        for p in k.parts[n0:]:
            if p["name"].startswith("orn"):
                p["bone"] = "armR" if s > 0 else "armL"

    k.build(voxel=0.009, smooth=3)
    so.board(k.ob)
    k.eye_states(lambda state: so.vent_eyes(k, state, yface, EYE_X, EYE_Z, EYE_R, IRON_DK, EMBER, IRON, EMBER))
    k.export(dest)


if __name__ == "__main__":
    teracotor(*args())
