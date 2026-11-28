# Sobitel (No. 10231, Carpathia, Fire), sculpted from nothing on the skeleton and clips of the game's own export:
#   blender --background --factory-startup --python sculpts/sobitel.py -- <the export's Sobitel.glb> <out.glb>
#
# From the picture (docs/art/reference/gemini/carpathia/10231-Sobitel.jpg) and the brief (CP-dex-4b-towns-more.md,
# "231. Sobitel: a small stove"): a small square stove, a cube a little wider than deep, clad in glazed green tiles
# (three by three on the top, four courses on each side laid like bricks, every tile bevelled with a grey-olive grout
# between); iron corner caps at its four top corners, an iron plinth round its foot with caps on its corners, and four
# short square iron feet on stepped plates. Its face: two round iron vents for eyes (a dark grille of two bars in a
# ring, a lug on either side), and under them, a little to the -X side, an iron fire door for a mouth, its window
# glowing orange with a flame, its small barred leaf swung open on a hinge at the -X edge (as drawn: hinged on +X it
# would stand between the front camera and the glow). On its top, toward the back and the +X side, a short iron pipe
# bent up into an elbow, and a short curl of grey smoke at its mouth (the brief names the wisp; drawn long it would
# make the model tall and its body small, so it is a short thick curl fixed to the pipe).
#
# Written to be grown from (teracotor.py imports it with sibling("sobitel")): the tile, the tiled wall and box, the
# vent eye, the fire door, the foot and the board check are the functions below.
#
# Skeleton: root, body (0, 0, 0.36), chimney (0.06, 0.06, 0.58), legL/legR (-+0.13, -0.13, 0.12), hindL/hindR
# (-+0.13, 0.13, 0.12). The stove on body, the pipe and its smoke on chimney, a foot on each leg bone.
#
# Reference ratios (picture): the feet showing under the plinth 0.14 of the height to the pipe's top (built 0.14);
# the box as wide as 1.07 its depth (built 1.05); the vent 0.17 of the box's width across (built 0.21, a tenth and
# more for the game's size); the door 0.35 of the box's width (built 0.37); the pipe 0.13 of the box's width across
# (built 0.14). The export's 0.956 includes the old sculpt's long smoke tube: this build is shorter on purpose.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, outward, srgb, unit, boxy, eye_look, args

# --- the line's palette -----------------------------------------------------------------------------------------------
GREEN, GREEN2, GREEN_LIT = "#4C8A3E", "#437F37", "#5A9A4A"
GROUT = "#8E957A"
IRON, IRON_DK, IRON_LT = "#4A4A4D", "#2E2E31", "#6A6A6E"
GLOW, FLAME, FLAME_HOT = "#F2701E", "#FFA62E", "#FFE27A"
SMOKE = "#D4D4D8"
INK = "#141416"

# --- the frame --------------------------------------------------------------------------------------------------------
C = np.array([0.0, 0.0, 0.355])          # the stove's middle
H = np.array([0.205, 0.195, 0.2])        # the core's half sizes: z 0.155 to 0.555
T = 0.019                                # a tile's thickness
EYE_X, EYE_Z, EYE_R = 0.09, 0.415, 0.05
DOOR = np.array([-0.012, 0.0, 0.265])    # the door's middle on the front (y set by the tiles' face)
DOOR_W, DOOR_H = 0.082, 0.064


def tile(o, ex, n, ez, w, h, t=T, bevel=0.006):
    """A glazed tile: a bevelled block, w by h half sizes in the plane of ex and ez, t thick out along n."""
    o, ex, n, ez = (np.array(a, float) for a in (o, ex, n, ez))
    pts = []
    for a in (-1, 1):
        for b in (-1, 1):
            pts.append(o + ex * a * w + ez * b * h)
            pts.append(o + n * t + ex * a * (w - bevel) + ez * b * (h - bevel))
    return hull(pts)


def edges(cols, W, odd):
    """A course's joints: cols tiles across 2W, an odd course laid half a tile over (halves at its ends)."""
    if not odd:
        return np.linspace(-W, W, cols + 1)
    cw = 2 * W / cols
    return np.array([-W] + [-W + cw / 2 + i * cw for i in range(cols)] + [W])


def tile_wall(k, name, o, ex, n, ez, W, Hh, rows, cols, colour, bone, stagger=True, gap=0.006, t=T, skip=None,
              ornament=None, surface="shell"):
    """
    A face of tiles: o its middle on the core, ex across (W half), ez up (Hh half), n out. colour(r, i) gives each
    tile's colour; skip(r, i, a, b) leaves a tile out (where a door stands); ornament(k, centre, ex, n, ez, w, h, r, i)
    lays something on a tile's face.
    """
    o, ex, n, ez = (np.array(a, float) for a in (o, ex, n, ez))
    rh = 2 * Hh / rows
    for r in range(rows):
        e = edges(cols, W, stagger and r % 2 == 1)
        for i in range(len(e) - 1):
            a, b = e[i], e[i + 1]
            zc = -Hh + (r + 0.5) * rh
            xc = (a + b) / 2
            if skip and skip(r, i, xc, zc):
                continue
            w = (b - a) / 2 - gap / 2
            h = rh / 2 - gap / 2
            p = o + ex * xc + ez * zc
            k.add(f"{name}{r}_{i}", tile(p, ex, n, ez, w, h, t), colour(r, i), bone, fuse=False, surface=surface)
            if ornament:
                ornament(k, p + n * t, ex, n, ez, w, h, r, i)


def tile_box(k, name, c, half, faces, rows, cols, colour, bone, top=None, R=np.eye(3), **kw):
    """
    The faces of a tiled box round a core of half sizes half (in the frame R, columns x, y, z): faces names which
    ("front", "back", "left", "right", "top"); rows and cols (dictionaries by face or numbers) lay each.
    """
    c = np.array(c, float); hx, hy, hz = half
    X, Y, Z = R[:, 0], R[:, 1], R[:, 2]
    spec = {"front": (c - Y * hy, X, -Y, Z, hx, hz), "back": (c + Y * hy, -X, Y, Z, hx, hz),
            "right": (c + X * hx, Y, X, Z, hy, hz), "left": (c - X * hx, -Y, -X, Z, hy, hz),
            "top": (c + Z * hz, X, Z, Y, hx, hy)}
    for f in faces:
        o, ex, n, ez, W, Hh = spec[f]
        rr = rows[f] if isinstance(rows, dict) else rows
        cc = cols[f] if isinstance(cols, dict) else cols
        col = colour[f] if isinstance(colour, dict) else colour
        extra = {key: (v[f] if isinstance(v, dict) else v) for key, v in kw.items()}
        tile_wall(k, f"{name}_{f}", o, ex, n, ez, W, Hh, rr, cc, col, bone, **extra)


def box_hull(c, half, bevel=0.0, R=np.eye(3)):
    """A hard-edged block (iron), its top and bottom edges bevelled by bevel."""
    c = np.array(c, float); hx, hy, hz = half
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                pts.append(c + R @ np.array([sx * hx, sy * hy, sz * (hz - bevel)]))
                if bevel:
                    pts.append(c + R @ np.array([sx * (hx - bevel), sy * (hy - bevel), sz * hz]))
    return hull(pts)


def vent_look(bars, inner, ring=IRON_LT, light="#FFFFFF"):
    """A round iron vent for an eye: a ring, a dark (or glowing) inside crossed by upright bars, a catch-light."""
    cb, ci, cr, cl = srgb(bars), srgb(inner), srgb(ring), srgb(light)
    def look(u, v):
        r = np.hypot(u, v)
        c = np.tile(ci, (len(u), 1))
        bar = (np.abs(np.abs(u) - 0.3) < 0.13) & (np.abs(v) < 0.66)
        c[~bar] = ci
        c[bar] = cb
        c[r > 0.76] = cr
        c[((u + 0.38) / 0.16) ** 2 + ((v - 0.42) / 0.13) ** 2 < 1] = cl
        return c
    return look


def vent_puck(k, x, yface, z, r, bone="body"):
    """The iron boss a vent eye sits on (fused, for its patch), standing proud of the tiles, a lug on either side."""
    k.add(f"vent{'R' if x > 0 else 'L'}", ell((x, yface - 0.004, z), (r * 1.02, 0.03, r * 0.96)), IRON, bone,
          surface="metal")
    for s in (-1, 1):
        k.add(f"lug{'R' if x > 0 else 'L'}{s}", ell((x + s * (r + 0.012), yface - 0.002, z), (0.02, 0.02, 0.018)),
              IRON, bone, surface="metal")


def vent_eyes(k, state, yface, x, z, r, bars, inner, lid, line):
    look = vent_look(bars, inner)
    for s in (1, -1):
        f = eye_look(state, look, srgb(lid), srgb(line), line=0.16)
        lk = f if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
        k.decal((s * x + 0.0007 * s, yface - 0.034, z), (0, -1, 0.02), (r * 0.9, r * 0.86), lk, eps=0.0026,
                rings=20, segs=56)


def fire_door(k, c, w, h, bone="body", depth=0.016, coals=False, open_deg=105):
    """
    The fire door, a mouth: an iron frame of four bars round a window glowing orange with a flame, its little barred
    leaf swung open on a hinge at the frame's -X edge. c is the middle of its back on the tiles' face.
    """
    c = np.array(c, float)
    ex, n, ez = np.array([1.0, 0, 0]), np.array([0, -1.0, 0]), np.array([0, 0, 1.0])
    f = 0.016 + 0.08 * w                                   # the frame's bar width
    for i, (dx, dz, hw, hh) in enumerate([(0, h + f / 2, w + f, f / 2), (0, -h - f / 2, w + f, f / 2),
                                          (-w - f / 2, 0, f / 2, h), (w + f / 2, 0, f / 2, h)]):
        k.add(f"doorframe{i}", box_hull(c + ex * dx + ez * dz + n * depth / 2, (hw, depth / 2, hh), bevel=0.003),
              IRON, bone, fuse=False, surface="metal")
    k.add("doorback", box_hull(c - n * 0.009, (w + f + 0.05, 0.0075, h + f + 0.035)), IRON_DK, bone,
          fuse=False, surface="metal")
    # the window, the flame in it (and coals in the grown stove's)
    k.add("doorglow", slab([(-w, -h), (w, -h), (w, h), (-w, h)], c + n * 0.004, ex, ez, 0.008), GLOW, bone,
          fuse=False, glow=GLOW)
    fl = [(-0.75, -0.8), (-0.55, 0.0), (-0.35, 0.35), (-0.3, -0.1), (0.0, 0.82), (0.15, 0.05), (0.38, 0.55),
          (0.5, -0.05), (0.75, -0.8)]
    k.add("doorflame", slab([(a * w, b * h) for a, b in fl], c + n * 0.009, ex, ez, 0.006), FLAME, bone, fuse=False,
          glow=FLAME)
    hot = [(-0.4, -0.8), (-0.2, -0.05), (0.0, 0.35), (0.18, -0.1), (0.4, -0.8)]
    k.add("doorhot", slab([(a * w, b * h) for a, b in hot], c + n * 0.0125, ex, ez, 0.004), FLAME_HOT, bone,
          fuse=False, glow=FLAME_HOT)
    if coals:
        rs = np.random.RandomState(232)
        for j in range(6):
            p = c + n * 0.015 + ex * (rs.uniform(-0.7, 0.7) * w) + ez * (-0.72 * h + rs.uniform(0, 0.12) * h)
            k.add(f"coal{j}", hull(p + rs.normal(size=(8, 3)) * 0.011 * np.array([1.3, 0.7, 0.9])), IRON_DK, bone,
                  fuse=False, surface="metal")
    # the leaf, swung open about its hinge (the frame's -X edge, standing a little out)
    a = math.radians(open_deg)
    hinge = c + ex * (-w - f) + n * (depth + 0.004)
    d = np.array([math.cos(a), -math.sin(a), 0.0])          # along the leaf from the hinge
    lw = w * 0.55                                           # half the leaf's width: about half the window's
    face = np.cross(ez, d)                                  # the leaf's outer face
    k.add("doorleaf", slab([(0, -h * 0.98), (lw * 2, -h * 0.98), (lw * 2, h * 0.98), (0, h * 0.98)], hinge, d, ez,
                           0.016), IRON, bone, fuse=False, surface="metal")
    for j, t in enumerate((0.3, 0.62, 0.94)):
        p = hinge + d * lw * 2 * t + face * 0.012
        k.add(f"doorbar{j}", box_hull(p, (0.008, 0.008, h * 0.62), R=np.stack([d, face, ez], 1)), IRON_DK, bone,
              fuse=False, surface="metal")
    k.add("hingepin", outward(tube([hinge - ez * h, hinge + ez * h], [0.011, 0.011], seg=10)), IRON_DK, bone,
          fuse=False, surface="metal")


def foot(k, name, x, y, half, top, bone):
    """A short square iron foot on a wider stepped plate."""
    plate = half * 1.32
    k.add(f"{name}plate", box_hull((x, y, plate * 0.28), (plate, plate, plate * 0.28), bevel=plate * 0.12), IRON,
          bone, fuse=False, surface="metal")
    zb = plate * 0.56
    k.add(f"{name}block", box_hull((x, y, (zb + top) / 2), (half, half, (top - zb) / 2), bevel=half * 0.1), IRON,
          bone, fuse=False, surface="metal")


def corner_caps(k, name, c, half, z, size, bone, top=True):
    """Iron caps over a box's corners at height z: a rounded bracket over each, standing a little proud."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = np.array([c[0] + sx * half[0], c[1] + sy * half[1], z])
            pts = []
            for ax, ay, az in [(0, 0, 0), (-sx, 0, 0), (0, -sy, 0), (0, 0, -1 if top else 1)]:
                pts.append(p + np.array([ax, ay, az]) * size * 1.6 + np.array([sx, sy, 1 if top else -1]) * 0.006)
            for ax, ay in [(-sx, -sy)]:
                pts.append(p + np.array([ax * size * 0.6, ay * size * 0.6, (-1 if top else 1) * size * 0.6]))
            pts.append(p + np.array([sx, sy, 0]) * 0.012 + np.array([0, 0, (1 if top else -1) * 0.004]))
            k.add(f"{name}{sx}{sy}", hull(pts), IRON, bone, fuse=False, surface="metal")


def smoke(k, base, size, bone="chimney", lean=(1.0, 0.0)):
    """A short thick curl of smoke at a pipe's mouth: three lobes rising and leaning, thinning as they go."""
    base = np.array(base, float)
    lx, ly = lean
    pts = [base + np.array([0, 0, -0.2]) * size, base + np.array([0.25 * lx, 0.25 * ly, 0.45]) * size,
           base + np.array([0.6 * lx, 0.6 * ly, 0.95]) * size, base + np.array([0.45 * lx, 0.45 * ly, 1.45]) * size,
           base + np.array([0.75 * lx, 0.75 * ly, 1.85]) * size]
    k.add("smoke", outward(tube(pts, [0.42 * size, 0.42 * size, 0.38 * size, 0.3 * size, 0.2 * size], seg=14)), SMOKE,
          bone, fuse=False, surface="cloth")


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l) = %.2f of the square, shows %.3f = %.2f, in a square of %.3f"
          % (0.853 * w + 0.522 * l, (0.853 * w + 0.522 * l) / sq, np.ptp(proj), np.ptp(proj) / sq, sq))


def green_of(seed):
    rs = np.random.RandomState(seed)
    def col(r, i):
        return GREEN if rs.rand() < 0.6 else GREEN2
    return col


def sobitel(src, dest):
    k = Kit(src, coat="shell")
    # The core, grout-coloured, that shows between the tiles; the vent bosses on it
    k.add("core", ell(C, H, deform=boxy(9)), GROUT, "body")
    yface = C[1] - H[1] - T
    for s in (1, -1):
        vent_puck(k, s * EYE_X, yface, EYE_Z, EYE_R)

    # The tiles: four courses a side, three by three on top
    def door_gap(r, i, a, b):
        return abs(a - DOOR[0]) < DOOR_W + 0.012 and abs(b + C[2] - DOOR[2]) < DOOR_H + 0.012
    def eye_gap(r, i, a, b):
        return False
    lit = lambda r, i: GREEN_LIT
    tile_box(k, "tile", C, H, ["front", "back", "right", "left"], 4, 3,
             {"front": green_of(1), "back": green_of(2), "right": green_of(3), "left": green_of(4)}, "body",
             skip={"front": door_gap, "back": None, "right": None, "left": None})
    tile_box(k, "tile", C, H, ["top"], 3, 3, lambda r, i: GREEN_LIT if (r + i) % 2 else GREEN, "body", stagger=False)

    # Iron: caps on the top corners, the plinth round the foot with its own caps, four feet
    corner_caps(k, "cap", C, H + T * 0.6, C[2] + H[2] + T * 0.3, 0.026, "body")
    k.add("plinth", box_hull((0, 0, 0.128), (H[0] + T + 0.01, H[1] + T + 0.01, 0.028), bevel=0.008), IRON, "body",
          fuse=False, surface="metal")
    corner_caps(k, "footcap", C, H + T + 0.012, 0.14, 0.02, "body", top=False)
    for bone, x, y in (("legR", 0.13, -0.13), ("legL", -0.13, -0.13), ("hindR", 0.13, 0.13), ("hindL", -0.13, 0.13)):
        foot(k, bone, x, y, 0.046, 0.105, bone)

    # The mouth: the fire door
    fire_door(k, (DOOR[0], yface, DOOR[2]), DOOR_W, DOOR_H)

    # The pipe on its top, bent up into an elbow toward +X, and its curl of smoke
    pb = np.array([0.065, 0.065, C[2] + H[2] + T])
    k.add("pipecollar", lathe(pb, (0, 0, 1), [(0, -0.004), (0.042, -0.004), (0.042, 0.014), (0.034, 0.02), (0, 0.02)],
                              seg=28), IRON_DK, "chimney", fuse=False, surface="metal")
    pipe = [pb + (0, 0, 0.0), pb + (0, 0, 0.06), pb + (0.012, 0, 0.1), pb + (0.045, 0, 0.13)]
    k.add("pipe", outward(tube(pipe, [0.031, 0.031, 0.03, 0.03], seg=18)), IRON, "chimney", fuse=False,
          surface="metal")
    k.add("piperim", lathe(pb + (0.045, 0, 0.13), unit(1, 0, 0.55), [(0, -0.012), (0.036, -0.012), (0.036, 0.008),
                                                                      (0, 0.008)], seg=24), IRON_DK, "chimney",
          fuse=False, surface="metal")
    smoke(k, pb + (0.075, 0, 0.158), 0.052)

    k.build(voxel=0.005, smooth=3)
    board(k.ob)
    k.eye_states(lambda state: vent_eyes(k, state, yface, EYE_X, EYE_Z, EYE_R, IRON_LT, INK, IRON, INK))
    k.export(dest)


if __name__ == "__main__":
    sobitel(*args())
