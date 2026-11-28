# Turnulet sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/turnulet.py -- <the export's Turnulet.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10201-Turnulet.jpg) and brief (CP-dex-4-folk-and-
# legends.md, "201. Turnulet: a turret"): a small round tower of grey and tan stone, a little wider at its foot, on a
# heavier course of big blocks, under a steep cone of red tiles that overhangs it like a hat. Its one eye is a small
# arched window with a stone surround and a sill, lit warm orange from inside; its mouth a slit window, dark, with a
# lintel and a sill. Ivy climbs its +X side (the picture's right) from the base to the eave and round toward the back;
# moss in the joints. Two round stone feet under the base. The back has an arrow slit and the stonework carried round.
# One window for an eye, as the picture and the brief have it (the game's older sculpt gave it two).
# The first of its line (Turnulet, Cetatoare): the palette, the roof of tile courses, the stonework, the window eye
# and the ivy are here, and Cetatoare takes them through sibling("turnulet").
#
# Skeleton: root, body (0, 0, 0.3), head (0, 0, 0.46), legL / legR (-+0.075, -0.02, 0.12). The tower, its eye and
# mouth on body, the roof (its hat) on head, a foot of two stones on each leg. Height 0.80, as the export.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, srgb, inside, smoothstep, unit, eye_look, outward, polygon, args

# --- the line's palette ------------------------------------------------------------------------------------------
STONE, STONE_LT, STONE_TAN, STONE_DK, MORTAR = "#9C988E", "#B4AFA4", "#A89670", "#7E7A72", "#5C5852"
MOSS, MOSS_DK = "#76843E", "#55662E"
TILE, TILE_DK, TILE_UNDER = "#B04A3A", "#983C2E", "#6E2A22"
IVY, IVY_LT, IVY_STEM = "#3C6A32", "#5C8C44", "#3E4E28"
PANE_HOT, PANE, PANE_EDGE = "#FFE49A", "#F2A23E", "#C06A26"
SHUTTER, INK = "#6A4A32", "#2A1E16"
SLOT = "#2A2622"

# --- the frame ---------------------------------------------------------------------------------------------------
WALL_Z0, WALL_Z1 = 0.165, 0.505          # the wall between the base course and the eave
R_FOOT, R_TOP = 0.203, 0.176             # its radius at the foot and under the eave
BASE_Z0, BASE_Z1, R_BASE = 0.062, 0.172, 0.222
EAVE_Z, ROOF_TIP, R_EAVE = 0.492, 0.80, 0.232
EYE_A, EYE_Z, EYE_HALF = 0.05, 0.395, (0.042, 0.064)
MOUTH_Z = 0.27
VOXEL = 0.0055


def wall_r(z):
    t = np.clip((np.asarray(z, float) - WALL_Z0) / (WALL_Z1 - WALL_Z0), 0, 1)
    return R_FOOT + (R_TOP - R_FOOT) * t


def az(P):
    """The angle round the upright axis: 0 at the front (-Y), growing toward +X."""
    return np.arctan2(P[:, 0], -P[:, 1])


def on_round(a, z, r, cx=0.0, cy=0.0, slope=0.0):
    """A point on a round wall at angle a and height z, and its outward normal."""
    p = np.array([cx + r * math.sin(a), cy - r * math.cos(a), z])
    n = unit(math.sin(a), -math.cos(a), slope)
    return p, n


def drum(z0, z1, r0, r1, n=7.0):
    """A deform making the unit sphere into a round drum between heights z0 and z1, its radius r0 below, r1 above."""
    def f(V):
        rxy = np.hypot(V[:, 0], V[:, 1])
        k = (rxy ** n + np.abs(V[:, 2]) ** n) ** (1 / n)
        V = V / np.maximum(k, 1e-6)[:, None]
        t = (V[:, 2] + 1) / 2
        r = r0 + (r1 - r0) * t
        return np.stack([V[:, 0] * r, V[:, 1] * r, z0 + t * (z1 - z0)], 1)
    return f


def stones(k, z0, z1, ch, sl, rfun, on=None, seed=1, cx=0.0, cy=0.0, mortar=0.0028, where=None, base=None):
    """
    Courses of stones round a round wall: each course ch high, stones about sl long, every other course turned half a
    stone, a stone in four lighter, tanner or darker than the wall, and thin dark mortar between them.
    """
    def coords(P):
        x, y, z = P[:, 0] - cx, P[:, 1] - cy, P[:, 2]
        a = np.arctan2(x, -y)
        r = np.hypot(x, y)
        R = rfun(z)
        n = max(6, int(round(2 * math.pi * float(np.mean(rfun(np.array([z0, z1])))) / sl)))
        q = (z - z0) / ch
        row = np.floor(q).astype(np.int64)
        off = (row % 2) * 0.5 + ((row * 37) % 5) * 0.07
        w = (a + math.pi) / (2 * math.pi) * n + off
        col = np.floor(w).astype(np.int64) % n
        band = (z >= z0 - 0.002) & (z <= z1 + 0.002) & (r > R - 0.03)
        if where is not None:
            band &= where(P) > 0.5
        dz = np.minimum(q - np.floor(q), np.ceil(q) - q) * ch
        dw = np.minimum(w - np.floor(w), np.ceil(w) - w) * (2 * math.pi * R / n)
        return row, col, band, np.minimum(dz, dw)
    def pick(P):
        row, col, band, _ = coords(P)
        h = ((row + 101) * 7919 + (col + 31) * 104729 + seed * 3571) % 23
        return h, band
    for colour, keys in ((STONE_LT, (0, 1, 2, 3)), (STONE_TAN, (4, 5, 6)), (STONE_DK, (7, 8)), (base or STONE, ())):
        if not keys:
            continue
        k.paint(lambda P, keys=keys: (np.isin(pick(P)[0], keys) & pick(P)[1]).astype(float), colour, on=on)
    k.paint(lambda P: inside(coords(P)[3] - mortar, 0.0016) * coords(P)[2], MORTAR, on=on)


def roof(k, name, cx, cy, z0, z1, r0, bone, courses=7, sides=14, step=0.012, surface="shell"):
    """A cone of red tiles: courses of flat tiles, each a frustum turned half a tile from the one under it, each
    standing out over the next by step so that its lower edge throws a line, the eave's lip darker underneath."""
    zs = np.linspace(z0, z1, courses + 1)
    for i in range(courses):
        zb, zt = zs[i], zs[i + 1]
        rb = r0 * (1 - (zb - z0) / (z1 - z0)) + step * (1.0 if i else 0.6)
        rt = r0 * (1 - (zt - z0) / (z1 - z0))
        rot = (i % 2) * math.pi / sides
        ang = [rot + 2 * math.pi * j / sides for j in range(sides)]
        pts = [(cx + rb * math.cos(a), cy + rb * math.sin(a), zb) for a in ang]
        if i == courses - 1:
            pts.append((cx, cy, zt))
        else:
            pts += [(cx + max(rt, 0.004) * math.cos(a), cy + max(rt, 0.004) * math.sin(a), zt + 0.002) for a in ang]
        k.add(f"{name}{i}", hull(pts), TILE if i % 2 == 0 else TILE_DK, bone, fuse=False, surface=surface)
    # the underside of the eave, dark, just inside the lowest course's edge
    k.add(f"{name}under", hull([(cx + (r0 - 0.004) * math.cos(a), cy + (r0 - 0.004) * math.sin(a), z0 - 0.004)
                                for a in np.linspace(0, 2 * math.pi, sides, endpoint=False)]
                               + [(cx + (r0 - 0.03) * math.cos(a), cy + (r0 - 0.03) * math.sin(a), z0 + 0.012)
                                  for a in np.linspace(0, 2 * math.pi, sides, endpoint=False)]),
          TILE_UNDER, bone, fuse=False, surface=surface)


IVY_LEAF = [(0.0, 0.0), (0.3, 0.06), (0.62, 0.3), (0.98, 0.46), (0.6, 0.62), (0.46, 0.86), (0.16, 0.86), (0.0, 1.22),
            (-0.16, 0.86), (-0.46, 0.86), (-0.6, 0.62), (-0.98, 0.46), (-0.62, 0.3), (-0.3, 0.06)]


def ivy(k, name, path, rfun, bone, leaves, cx=0.0, cy=0.0, size=0.042, stem=0.0105, seed=5):
    """Ivy climbing a round wall: a stem through (angle, height) points just off the stone, and three-pointed
    leaves along it, each lying on the wall a little lifted at its tip, two greens."""
    pts = [on_round(a, z, float(rfun(z)) + stem * 0.8, cx, cy)[0] for a, z in path]
    k.add(f"{name}stem", outward(tube(pts, [stem] * len(pts))), IVY_STEM, bone, fuse=False, surface="leaf")
    rs = np.random.RandomState(seed)
    out = np.array(path, float)
    tt = np.linspace(0, len(path) - 1, leaves)
    for i, t in enumerate(tt):
        j = min(int(t), len(path) - 2)
        f = t - j
        a = out[j, 0] + (out[j + 1, 0] - out[j, 0]) * f + rs.uniform(-0.12, 0.12)
        z = out[j, 1] + (out[j + 1, 1] - out[j, 1]) * f + rs.uniform(-0.02, 0.02)
        p, nrm = on_round(a, z, float(rfun(z)) + 0.007, cx, cy)
        th = np.array([math.cos(a), math.sin(a), 0.0])           # along the wall, round it
        up = np.array([0, 0, 1.0])
        spin = rs.uniform(-1.3, 1.3) + (0.5 if i % 2 else -0.5)
        ex = th * math.cos(spin) + up * math.sin(spin)
        ez = -th * math.sin(spin) + up * math.cos(spin)
        ez = ez + nrm * 0.35; ez /= np.linalg.norm(ez)               # the tip lifted off the stone
        s = size * rs.uniform(0.8, 1.15)
        k.add(f"{name}leaf{i}", slab([(u * s, v * s) for u, v in IVY_LEAF], p, ex, ez, 0.007),
              IVY if i % 3 else IVY_LT, bone, fuse=False, surface="leaf")


def arch_outline(a_over_b):
    """A window's outline in u, v: straight sides and a round head."""
    pts = [(-1, -1), (1, -1), (1, 1 - a_over_b)]
    for t in np.linspace(0, math.pi, 13)[1:-1]:
        pts.append((math.cos(t), 1 - a_over_b + a_over_b * math.sin(t)))
    pts.append((-1, 1 - a_over_b))
    return polygon(pts)


def pane_look(u, v):
    """The lit window: hot in the middle, orange to its edge, its left and lower reveal in shade."""
    hot, mid, edge = srgb(PANE_HOT), srgb(PANE), srgb(PANE_EDGE)
    r = np.clip(np.hypot(u * 1.1, (v + 0.15) * 0.8), 0, 1)
    t = smoothstep(0.05, 0.95, r)[:, None]
    c = hot[None] * (1 - t) + mid[None] * t
    c[(u < -0.72) | (v < -0.8)] = edge
    return c


def window_eye(k, state, p, n, half, up=(0, 0, 1), flip=False):
    """The window that is an eye: its lit pane in the open state, a wooden shutter with the state's line shut.
    flip: the left eye of a pair, whose outward side is -u."""
    f = eye_look(state, pane_look, srgb(SHUTTER), srgb(INK), line=0.15)
    look = (lambda u, v: f(-u, v)) if flip else f
    k.decal(p, n, half, look, up=up, eps=0.0042, outline=arch_outline(half[0] / half[1]), rings=20, segs=56)


def window_frame(k, p, n, half, sill_bone, up=(0, 0, 1), sill=True, depth=0.022):
    """The stone surround of an arched window (a band of voussoirs over it, jambs at its sides) and its sill."""
    fa, fb = half[0] * 1.55, half[1] * 1.3
    lt, dk = srgb(STONE_LT), srgb(MORTAR)
    def look(u, v):
        c = np.tile(lt, (len(u), 1))
        ang = np.arctan2(v - (1 - fa / fb), u)
        joints = (v > (1 - fa / fb)) & (np.abs(((ang / math.pi * 7) % 1) - 0.5) > 0.42)
        c[joints] = dk
        c[(v <= (1 - fa / fb)) & (np.abs(((v + 1) * 3) % 1 - 0.5) > 0.4)] = dk
        return c
    k.decal(p - n * 0.0005, n, (fa, fb), look, up=up, eps=0.0030, outline=arch_outline(fa / fb), rings=12, segs=48)
    if sill:
        n2 = np.array([n[0], n[1], 0.0]); n2 /= np.linalg.norm(n2)
        side = np.cross(np.array([0, 0, 1.0]), n2)
        b = p - np.array([0, 0, half[1] * 1.08])
        w = fa * 1.05
        pts = []
        for s in (-1, 1):
            for d in (-0.012, depth):
                for h in (-0.018, 0.0):
                    pts.append(b + side * s * w + n2 * d + np.array([0, 0, h]))
        k.add("sill" + str(round(float(p[0]), 3)), hull(pts), STONE_LT, sill_bone, fuse=False, surface="shell")


def slit(k, p, n, half, up=(0, 0, 1), frame=True):
    """A dark slit window (the mouth, an arrow slit), with a lighter lintel and sill round it."""
    if frame:
        k.decal(p - n * 0.0005, n, (half[0] * 1.25, half[1] * 2.0), STONE_LT, up=up, eps=0.0030,
                outline=polygon([(-1, -1), (1, -1), (1, 1), (-1, 1)]), rings=8, segs=40)
    sl, ed = srgb(SLOT), srgb(INK)
    def look(u, v):
        c = np.tile(sl, (len(u), 1))
        c[v > 0.55] = ed
        return c
    k.decal(p, n, half, look, up=up, eps=0.0042, outline=polygon([(-1, -1), (1, -1), (1, 1), (-1, 1)]), rings=8, segs=40)


def moss(k, spots, on=None):
    for c, r in spots:
        c = np.array(c, float)
        k.paint(lambda P, c=c, r=r: inside(np.linalg.norm((P - c) * [1, 1, 0.7], axis=1) - r, 0.008), MOSS, on=on)
        k.paint(lambda P, c=c, r=r: inside(np.linalg.norm((P - c - [0, 0, 0.01]) * [1, 1, 0.7], axis=1) - r * 0.45,
                                           0.006), MOSS_DK, on=on)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f (%.2f, %.2f of it)"
          % (0.853 * w + 0.522 * l, np.ptp(proj), sq, (0.853 * w + 0.522 * l) / sq, np.ptp(proj) / sq))


def turnulet(src, dest):
    k = Kit(src, coat="shell")

    # The tower: its wall, the heavier course of blocks at its foot and a course of stones under its eave
    k.add("wall", ell((0, 0, 0), (1, 1, 1), deform=drum(BASE_Z0 + 0.02, WALL_Z1 + 0.012, R_FOOT, R_TOP), sub=5),
          STONE, "body")
    k.add("base", ell((0, 0, 0), (1, 1, 1), deform=drum(BASE_Z0, BASE_Z1, R_BASE, R_BASE - 0.004, n=9), sub=5),
          STONE, "body")
    k.add("eave", ell((0, 0, 0), (1, 1, 1), deform=drum(EAVE_Z - 0.035, EAVE_Z + 0.02, R_TOP + 0.01, R_TOP + 0.01,
                                                        n=9), sub=4), STONE, "body")
    # The feet: a round stone under each side, a smaller one before it for a toe
    for s, nm in ((1, "R"), (-1, "L")):
        k.add("foot" + nm, outward(ell((s * 0.088, -0.05, 0.042), (0.072, 0.088, 0.044), rot=(0, 0, s * 8), sub=3)),
              STONE_DK, "leg" + nm, fuse=False, surface="shell")
        k.add("toe" + nm, outward(ell((s * 0.1, -0.13, 0.03), (0.056, 0.048, 0.032), rot=(0, 0, -s * 12), sub=3)),
              STONE, "leg" + nm, fuse=False, surface="shell")

    # Stonework: five big courses up the wall, two of great blocks at the foot, one under the eave
    stones(k, WALL_Z0, WALL_Z1 - 0.03, 0.062, 0.1, wall_r, on=["wall"], seed=2)
    stones(k, BASE_Z0, BASE_Z1, 0.055, 0.15, lambda z: np.full_like(np.asarray(z, float), R_BASE), on=["base"], seed=3)
    stones(k, EAVE_Z - 0.035, EAVE_Z + 0.02, 0.055, 0.085, lambda z: np.full_like(np.asarray(z, float), R_TOP + 0.01),
           on=["eave"], seed=4)
    moss(k, [((-0.17, -0.11, 0.18), 0.03), ((-0.2, 0.02, 0.16), 0.024), ((0.12, -0.14, 0.47), 0.022),
             ((0.03, 0.2, 0.19), 0.03), ((-0.1, 0.16, 0.45), 0.024), ((0.17, 0.08, 0.17), 0.026)])

    # The roof that is its hat
    roof(k, "roof", 0.0, 0.0, EAVE_Z, ROOF_TIP, R_EAVE, "head", courses=7, sides=14)

    # Its face: the window eye's surround and sill, the slit mouth; an arrow slit behind
    pe, ne = on_round(EYE_A, EYE_Z, float(wall_r(EYE_Z)))
    window_frame(k, pe, ne, EYE_HALF, "body")
    pm, nm_ = on_round(EYE_A, MOUTH_Z, float(wall_r(MOUTH_Z)))
    slit(k, pm, nm_, (0.066, 0.015))
    pb, nb = on_round(math.pi, 0.36, float(wall_r(0.36)))
    slit(k, pb, nb, (0.014, 0.052), frame=True)

    # Ivy up its +X side from the foot to the eave and round toward the back
    ivy(k, "ivy", [(0.55, 0.06), (0.6, 0.15), (0.72, 0.22), (0.78, 0.3), (0.95, 0.37), (1.15, 0.43), (1.42, 0.47),
                   (1.7, 0.49)], wall_r, "body", leaves=20)
    ivy(k, "ivyb", [(0.72, 0.22), (0.62, 0.29), (0.6, 0.34)], wall_r, "body", leaves=4, seed=9)

    k.build(voxel=VOXEL, smooth=4, band=0.006, wband=0.06)
    board(k.ob)

    def eyes(state):
        window_eye(k, state, pe, ne, EYE_HALF)
    k.eye_states(eyes)
    k.export(dest)


if __name__ == "__main__":
    turnulet(*args())
