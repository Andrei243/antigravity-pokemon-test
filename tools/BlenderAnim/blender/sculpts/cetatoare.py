# Cetatoare sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cetatoare.py -- <the export's Cetatoare.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10202-Cetatoare.jpg) and brief (CP-dex-4-folk-and-
# legends.md, "202. Cetatoare: the castle on the crag"): a whitewashed castle on a crag that walks on four thick legs
# of cliff rock, splayed out and knuckled into rounded toes. A keep of white plaster, grey stone showing through at its
# corners and foot, battlements along its top; behind it a tall round tower under a great red cone (its head) with a
# slim spire beside it, a red gabled hall roof, and round turrets under red cones at the four corners, the +X ones the
# more and the taller as in the picture. On the keep's front two arched windows lit warm (its eyes), a small turret on a
# stone corbel between and above them, and under them the gate (its mouth): a dark wooden door in a stone arch, the
# drawbridge let down before it on two chains. Ivy and moss climb the whitewash, most up the +X front turret.
# Grown from Turnulet's script (sibling("turnulet")): the same stone, red tile courses, window eyes and ivy.
# The picture's mist and bats are drawn effects and are left out; every other window is dark, so that it has two eyes.
#
# Skeleton: root, body (0, 0, 0.6), head (0, 0.06, 0.84), jaw (0, -0.21, 0.46), legs (-+0.23, -0.13, 0.38) and hinds
# (-+0.23, 0.14, 0.38). The keep, crag and turrets on body, the tall tower and its spire on head, the drawbridge and
# its chains on jaw, each crag leg on its bone. Height 1.386, as the export.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, srgb, inside, unit, outward, facets, boxy, polygon, axes, args, sibling

tu = sibling("turnulet")

PLASTER, PLASTER_SH = "#EEEAE0", "#D8D2C4"
ROCK, ROCK_DK, ROCK_LT = "#9E9686", "#7C766A", "#B2AA98"
WOOD, WOOD_DK, IRON = "#7A5232", "#5E3E24", "#3C3834"
GATE, GATE_LINE, ARCH = "#3A2A1E", "#22180F", "#6E665A"
CRENEL = "#4A4640"
IVY_PAINT, IVY_PAINT_DK = "#6E8E46", "#4E7034"

KEEP_C, KEEP_H = np.array([0.0, -0.01, 0.64]), np.array([0.27, 0.19, 0.20])
FRONT_Y = KEEP_C[1] - KEEP_H[1]
EYE_X, EYE_Z, EYE_HALF = 0.10, 0.665, (0.046, 0.066)
VOXEL = 0.011

# (name, x, y, wall from, eave, radius, roof tip, bone)
TOWERS = [("main", 0.0, 0.06, 0.78, 1.12, 0.128, 1.386, "head"),
          ("spire", 0.15, 0.17, 0.86, 1.14, 0.05, 1.30, "head"),
          ("left", -0.14, 0.07, 0.78, 0.98, 0.062, 1.13, "body"),
          ("fl", -0.32, -0.13, 0.42, 0.85, 0.082, 1.03, "body"),
          ("fr", 0.31, -0.13, 0.42, 0.89, 0.092, 1.09, "body"),
          ("rr", 0.33, 0.16, 0.45, 0.81, 0.074, 0.98, "body"),
          ("rl", -0.31, 0.15, 0.45, 0.86, 0.078, 1.04, "body")]


def tower(k, name, x, y, z0, z1, r, tip, bone):
    """A round turret of whitewash: its wall a little wider below, a ring of dark crenels under its red cone."""
    rf = lambda z, r=r, z0=z0, z1=z1: r * (1.08 - 0.08 * np.clip((np.asarray(z, float) - z0) / (z1 - z0), 0, 1))
    k.add("tw" + name, ell((x, y, 0), (1, 1, 1), deform=tu.drum(z0, z1 + 0.012, r * 1.08, r), sub=4), PLASTER, bone)
    n = max(8, int(round(2 * math.pi * r / 0.065)))
    def crenels(P):
        a = np.arctan2(P[:, 0] - x, -(P[:, 1] - y))
        rr = np.hypot(P[:, 0] - x, P[:, 1] - y)
        f = ((a + math.pi) / (2 * math.pi) * n) % 1
        band = (P[:, 2] > z1 - 0.05) & (P[:, 2] < z1 - 0.018) & (rr > rf(P[:, 2]) - 0.02)
        return (band & (f < 0.45)).astype(float)
    k.paint(crenels, CRENEL, on=["tw" + name])
    k.paint(lambda P: inside(np.abs(P[:, 2] - (z1 - 0.058)) - 0.005, 0.003)
            * (np.hypot(P[:, 0] - x, P[:, 1] - y) > rf(P[:, 2]) - 0.02), tu.MORTAR, on=["tw" + name])
    tu.roof(k, "rf" + name, x, y, z1, tip, r + 0.034 + 0.1 * r, bone, courses=6 if tip - z1 > 0.15 else 5,
            sides=14 if r > 0.07 else 12)
    return rf


def box_stones(k, where, seed, on=None):
    """Grey stone showing through the whitewash: courses of blocks where where(P) is 1."""
    def pick(P):
        row = np.floor(P[:, 2] / 0.045).astype(np.int64)
        w = (P[:, 0] + P[:, 1]) / 0.08 + (row % 2) * 0.5
        col = np.floor(w).astype(np.int64)
        h = ((row + 101) * 7919 + (col + 31) * 104729 + seed * 3571) % 7
        q = P[:, 2] / 0.045
        dz = np.minimum(q - np.floor(q), np.ceil(q) - q) * 0.045
        dw = np.minimum(w - np.floor(w), np.ceil(w) - w) * 0.08
        return h, np.minimum(dz, dw)
    k.paint(lambda P: where(P), tu.STONE, on=on)
    k.paint(lambda P: where(P) * (pick(P)[0] < 2), tu.STONE_LT, on=on)
    k.paint(lambda P: where(P) * (pick(P)[0] == 3), tu.STONE_TAN, on=on)
    k.paint(lambda P: where(P) * inside(pick(P)[1] - 0.004, 0.002), tu.MORTAR, on=on)


def blob(c, r, sq=(1, 1, 1)):
    c = np.array(c, float); sq = np.array(sq, float)
    return lambda P: inside(np.linalg.norm((P - c) / sq, axis=1) - r, 0.01)


def crag_leg(k, s, y, bone, front):
    """A leg of cliff rock: thick, splayed out, a knee bulge, a broad foot knuckled into rounded toes."""
    m = np.array([s, 1, 1.0])
    dy = -1 if front else 1
    top, knee, ankle = (np.array(p) * m for p in ((0.24, y, 0.44), (0.33, y + 0.035 * dy, 0.25), (0.355, y + 0.05 * dy, 0.13)))
    nm = ("leg" if front else "hind") + ("R" if s > 0 else "L")
    k.add(nm, tube([top, knee, ankle], [0.13, 0.122, 0.11]), ROCK, bone)
    k.add(nm + "knob", ell(knee + np.array([0.06 * s, 0.04 * dy, 0.02]), (0.08, 0.075, 0.09),
                           deform=facets(10, 0.5, 7 + int(s > 0) + 2 * int(front))), ROCK, bone)
    k.add(nm + "foot", ell(np.array([0.36 * s, y + 0.07 * dy, 0.066]), (0.16, 0.16, 0.06),
                           deform=facets(12, 0.35, 11 + int(s > 0))), ROCK, bone)
    for t in (-1, 0, 1):
        toe = np.array([0.36 * s + 0.085 * t, y + 0.2 * dy if front else y + 0.19 * dy, 0.048])
        if not front:
            toe = np.array([0.36 * s + 0.085 * t, y + 0.18, 0.048])
        k.add(nm + f"toe{t + 1}", ell(toe, (0.048, 0.05, 0.04)), ROCK_LT, bone)


def merlons(k, a, b, n, z, bone="body"):
    """A row of merlons from a to b along the top of a wall."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    side = np.array([-d[1], d[0], 0])
    for i in range(n):
        c = a + (b - a) * (i + 0.5) / n
        pts = [c + d * sx * 0.024 + side * sy * 0.026 + np.array([0, 0, sz]) for sx in (-1, 1) for sy in (-1, 1)
               for sz in (-0.02, 0.048)]
        k.add(f"merlon{round(float(c[0]), 3)}_{round(float(c[1]), 3)}", hull(pts), PLASTER, bone, fuse=False,
              surface="shell")


def chain(k, name, a, b, bone, links=7):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a; L = np.linalg.norm(d); d /= L
    e1, e2 = axes(d)
    for i in range(links):
        c = a + (b - a) * (i + 0.5) / links
        sh = (0.012, 0.02) if i % 2 else (0.02, 0.012)
        V, F = ell((0, 0, 0), (sh[0], sh[1], L / links * 0.62), sub=2)
        V = V[:, :1] * e1 + V[:, 1:2] * e2 + V[:, 2:] * d + c
        k.add(f"{name}{i}", outward((V, F)), IRON, bone, fuse=False, surface="metal")


def cetatoare(src, dest):
    k = Kit(src, coat="shell")

    # The keep and the crag under it
    k.add("keep", ell(KEEP_C, KEEP_H, deform=boxy(6)), PLASTER, "body")
    k.add("crag", ell((0, 0.0, 0.405), (0.42, 0.28, 0.13), deform=facets(16, 0.45, 3)), ROCK, "body")
    k.add("cragfront", ell((0.0, -0.2, 0.39), (0.3, 0.12, 0.09), deform=facets(10, 0.4, 5)), ROCK_DK, "body")
    for s in (1, -1):
        crag_leg(k, s, -0.13, "leg" + ("R" if s > 0 else "L"), True)
        crag_leg(k, s, 0.14, "hind" + ("R" if s > 0 else "L"), False)
    # crevices down the rock
    k.paint(lambda P: inside(0.46 - np.abs(((np.arctan2(P[:, 0], -P[:, 1]) * 5 + P[:, 2] * 3) % 1) - 0.5), 0.008)
            * (P[:, 2] < 0.5), ROCK_DK, on=["crag", "leg", "hind"])

    # The towers, their roofs
    walls = {}
    for t in TOWERS:
        walls[t[0]] = (t, tower(k, *t))
    # The red gabled roof of the hall behind the front wall
    k.add("hall", hull([(sx * 0.19, y, 0.84) for sx in (-1, 1) for y in (-0.15, 0.04)]
                       + [(sx * 0.19, -0.055, 0.95) for sx in (-1, 1)]), tu.TILE, "body", fuse=False, surface="shell")
    k.add("hallridge", hull([(sx * 0.2, -0.055 + dy, 0.95 + dz) for sx in (-1, 1) for dy in (-0.012, 0.012)
                             for dz in (-0.012, 0.012)]), tu.TILE_DK, "body", fuse=False, surface="shell")
    # Battlements round the keep's top
    zt = KEEP_C[2] + KEEP_H[2]
    xa, ya, yb = KEEP_H[0] - 0.03, FRONT_Y + 0.025, KEEP_C[1] + KEEP_H[1] - 0.025
    merlons(k, (-xa, ya, zt), (xa, ya, zt), 7, zt)
    merlons(k, (-xa, yb, zt), (xa, yb, zt), 7, zt)
    for s in (1, -1):
        merlons(k, (s * (KEEP_H[0] - 0.025), ya + 0.07, zt), (s * (KEEP_H[0] - 0.025), yb - 0.07, zt), 3, zt)
    # The small turret on its corbel between and above the eyes: loose, so nothing catches the eyes' patches
    oc = np.array([0.0, FRONT_Y - 0.035, 0.0])
    k.add("corbel", lathe(oc + [0, 0, 0.765], (0, 0, 1), [(0, 0), (0.02, 0.0), (0.065, 0.05), (0.07, 0.06), (0, 0.06)],
                          seg=24), tu.STONE, "body", fuse=False, surface="shell")
    k.add("oriel", lathe(oc + [0, 0, 0.82], (0, 0, 1), [(0, 0), (0.06, 0.0), (0.06, 0.11), (0, 0.11)], seg=24),
          PLASTER, "body", fuse=False, surface="shell")
    tu.roof(k, "rforiel", oc[0], oc[1], 0.93, 1.04, 0.082, "body", courses=4, sides=12)

    # Whitewash worn to the stone at the keep's corners and foot, and on the turrets' feet
    worn = lambda P: np.maximum.reduce([blob((-0.25, -0.2, 0.5), 0.07, (1, 1, 1.2))(P),
                                        blob((0.24, -0.2, 0.47), 0.06, (1, 1, 1.4))(P),
                                        blob((-0.08, -0.2, 0.45), 0.05, (1.6, 1, 0.6))(P),
                                        blob((0.27, 0.15, 0.55), 0.07)(P),
                                        blob((-0.05, 0.18, 0.5), 0.08, (1.5, 1, 0.8))(P),
                                        blob((-0.32, -0.13, 0.47), 0.07, (1, 1, 1))(P),
                                        blob((0.31, -0.13, 0.47), 0.08, (1, 1, 1))(P),
                                        blob((0.0, 0.06, 0.82), 0.06, (1, 1, 0.8))(P)]) * (P[:, 2] > 0.4)
    box_stones(k, worn, 3, on=["keep", "tw"])
    # Ivy and moss over the whitewash, streaming up
    for c, r, sq in [((-0.21, -0.2, 0.58), 0.06, (0.7, 1, 1.6)), ((0.2, -0.2, 0.62), 0.05, (0.7, 1, 1.8)),
                     ((0.31, -0.2, 0.6), 0.06, (0.8, 1, 2.2)), ((-0.32, -0.2, 0.55), 0.05, (0.8, 1, 2)),
                     ((0.06, 0.06, 0.95), 0.05, (0.8, 1, 2.2)), ((0.15, 0.2, 0.6), 0.07, (0.8, 1, 1.8)),
                     ((-0.25, 0.2, 0.62), 0.06, (0.8, 1, 1.8)), ((0.27, 0.0, 0.62), 0.07, (1, 0.8, 1.8)),
                     ((-0.27, 0.0, 0.6), 0.06, (1, 0.8, 1.6))]:
        # a tangle climbing from below: three blots each smaller and a little aside of the one under it
        c = np.array(c, float)
        for j, (dx, dz, f) in enumerate(((0.0, -0.06, 1.0), (0.025, 0.02, 0.7), (-0.02, 0.085, 0.45))):
            k.paint(lambda P, c=c, dx=dx, dz=dz, f=f, r=r: inside(np.linalg.norm((P - c - [dx, 0, dz]) / [1, 1, 1.3],
                                                                                 axis=1) - r * f, 0.018),
                    IVY_PAINT, on=["keep", "tw"])
        k.paint(blob(c + [0, 0, -0.07], r * 0.55, (1, 1, 1.2)), IVY_PAINT_DK, on=["keep", "tw"])
    tu.moss(k, [((-0.2, -0.24, 0.48), 0.05), ((0.18, -0.25, 0.45), 0.05), ((0.0, 0.25, 0.47), 0.06),
                ((0.33, 0.0, 0.44), 0.05), ((-0.35, 0.05, 0.44), 0.05)], on=["crag"])

    # Ivy climbing the +X front turret, round its front
    t, rf = walls["fr"]
    tu.ivy(k, "ivy", [(-0.6, 0.44), (-0.3, 0.52), (0.1, 0.6), (0.4, 0.68), (0.8, 0.76), (1.2, 0.82)], rf, "body",
           leaves=16, cx=t[1], cy=t[2], size=0.055, stem=0.014)
    t2, rf2 = walls["fl"]
    tu.ivy(k, "ivyl", [(-0.2, 0.44), (0.1, 0.52), (-0.1, 0.62)], rf2, "body", leaves=6, cx=t2[1], cy=t2[2], size=0.05,
           stem=0.014, seed=8)
    t3, rf3 = walls["rr"]
    tu.ivy(k, "ivyr", [(2.2, 0.46), (2.6, 0.56), (2.9, 0.66), (3.2, 0.72)], rf3, "body", leaves=8, cx=t3[1], cy=t3[2],
           size=0.05, stem=0.014, seed=11)

    # The face: two lit arched windows, the gate in its arch; dark windows elsewhere
    for s in (1, -1):
        tu.window_frame(k, np.array([s * EYE_X, FRONT_Y, EYE_Z]), np.array([0, -1.0, 0]), EYE_HALF, "body", depth=0.03)
    def arch_look(u, v):
        c = np.tile(srgb(ARCH), (len(u), 1))
        a = np.arctan2(v + 0.3, u)
        c[(np.abs(((a / math.pi * 9) % 1) - 0.5) > 0.43) & (v > -0.3)] = srgb(tu.MORTAR)
        return c
    k.decal((0, FRONT_Y, 0.505), (0, -1, 0), (0.118, 0.075), arch_look, eps=0.0045, outline=tu.arch_outline(0.118 / 0.075 * 0.62),
            rings=14, segs=56)
    def gate_look(u, v):
        c = np.tile(srgb(GATE), (len(u), 1))
        c[np.abs(((u + 1) * 2.5) % 1 - 0.5) > 0.42] = srgb(GATE_LINE)
        c[np.abs(v + 0.2) < 0.06] = srgb(GATE_LINE)
        return c
    k.decal((0, FRONT_Y, 0.495), (0, -1, 0), (0.074, 0.06), gate_look, eps=0.0065, outline=tu.arch_outline(0.74),
            rings=12, segs=48)
    for nm in ("fl", "fr", "rr", "rl", "main"):
        t, rf = walls[nm]
        z = t[4] - 0.12
        sg = 1.0 if t[1] >= 0 else -1.0          # each turret's slits on its outer side, never toward the keep
        front = t[2] < 0
        for a in (((0.3 * sg,) if front else (2.4 * sg,)) if nm != "main" else (0.0, math.pi)):
            p, n = tu.on_round(a, z, float(rf(z)), t[1], t[2])
            tu.slit(k, p, n, (0.012, 0.04), frame=False)
    for s in (1, -1):
        tu.slit(k, np.array([s * 0.12, KEEP_C[1] + KEEP_H[1], 0.66]), np.array([0, 1.0, 0]), (0.016, 0.05), frame=True)

    # The drawbridge let down before the gate, its planks and battens, hung on two chains
    hinge = np.array([0, FRONT_Y - 0.004, 0.445])
    fwd = unit(0, -1, -0.3)
    side = np.array([1.0, 0, 0]); nrm = np.cross(side, fwd)
    for i in range(5):
        x0 = -0.13 + i * 0.053
        pts = [hinge + side * (x0 + dx) + fwd * d + nrm * h for dx in (0.002, 0.05) for d in (0.0, 0.2)
               for h in (-0.024, 0.0)]
        k.add(f"plank{i}", hull(pts), WOOD if i % 2 else WOOD_DK, "jaw", fuse=False, surface="leather")
    for d in (0.05, 0.16):
        pts = [hinge + side * dx + fwd * (d + dd) + nrm * h for dx in (-0.14, 0.14) for dd in (-0.014, 0.014)
               for h in (0.0, 0.014)]
        k.add(f"batten{d}", hull(pts), WOOD_DK, "jaw", fuse=False, surface="leather")
    for s in (1, -1):
        chain(k, "chain" + ("R" if s > 0 else "L"), (s * 0.105, FRONT_Y - 0.01, 0.57),
              hinge + side * s * 0.125 + fwd * 0.185 + nrm * 0.01, "jaw")

    k.build(voxel=VOXEL, smooth=3, band=0.008, wband=0.08)
    tu.board(k.ob)

    def eyes(state):
        for s in (1, -1):
            tu.window_eye(k, state, np.array([s * EYE_X + 0.001, FRONT_Y, EYE_Z]), np.array([0, -1.0, 0]), EYE_HALF,
                          flip=s < 0)
    k.eye_states(eyes)
    k.export(dest)


if __name__ == "__main__":
    cetatoare(*args())
