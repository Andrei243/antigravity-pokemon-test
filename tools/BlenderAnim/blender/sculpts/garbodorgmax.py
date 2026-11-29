# Gigantamax Garbodor sculpted from nothing on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/garbodorgmax.py -- <the export's Garbodor-Gmax.glb> <out.glb>
# Kin of garbodor.py and trubbish.py (sibling("trubbish")): the line's tan rubbish, its pink and teal blobs, its
# toothed mouth and its way of laying blobs; grey pipes as garbodor.py makes them.
#
# From the two pictures, largest mass first: a great low mound of tan rubbish as wide as the whole (about 1.0 of the
# width, a third of the height), ragged lumps round its foot and darker grey lumps in it; on it a dark green dome, half
# the width, rising to the top, its lower edge running down the mound in lighter green tongues; the +X arm a great lump
# of rubbish out at the side with a huge pale finger lying forward on the mound; the -X arm a thinner lumpy stalk out
# to the side ending in a ball and grey pipes; dark grey puffs of rubbish on the dome's top and at its -X shoulder; a
# row of dark green spikes down its +X shoulder. The face high on the dome: round pink eyes with dark pupils, and
# between them a pink-rimmed dark mouth of white zigzag teeth. Junk stuck in it all: a white ship with two red funnels
# low in front, a blue aeroplane on the dome's front at -X, a green box at the -X side, a yellow toy car over the
# finger, a pink doll, bits of colour. Gigantamax's red clouds circle the puffs on top.
# Left out: nothing drawn in the air but the clouds; the key in front is left out (too small to read).
# The skeleton: body (0, 0, 0.36), head (0, 0, 0.58), armR/armL (+-0.32, 0, 0.4), legR/legL (+-0.1, -0.02, 0.08).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, lathe, slab, ring_band, srgb, inside, unit, eye_look, polygon, args,
                       sibling, on_ell, outward, lumpy, max_clouds, MAX_RED)

t = sibling("trubbish")
TAN, PINK, TEAL = t.TAN, t.PINK, t.TEAL
DOME, DRAPE, GREY, SPIKE = "#26342A", "#2F5E3A", "#6E655C", "#1F2C22"
FINGER, CREASE, NAIL = "#D9D5CC", "#A9A39A", "#ECE9E2"
PIPE, BORE = "#A7ABB2", "#2E3034"
EYE_PINK, EYE_DARK, RIM = "#EE86B6", "#3A1A2A", "#E0679E"
VOXEL = 0.0095

MOUND, MOUNDR = np.array([0.0, 0.0, 0.16]), np.array([0.5, 0.42, 0.24])
DOMEC, DOMER = np.array([0.0, 0.03, 0.56]), np.array([0.28, 0.25, 0.33])


def mound_shape(V):
    V = V.copy()
    V[:, 2] = np.maximum(V[:, 2], -0.66)
    return V


def box(c, size, rot=(0, 0, 0)):
    """A box as a flat-faced hull: centre, full sizes, a turn in degrees."""
    from mathutils import Euler
    m = np.array(Euler([math.radians(a) for a in rot]).to_matrix())
    pts = [np.array([sx, sy, sz]) * np.array(size) / 2 for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    return hull([np.array(c, float) + m @ p for p in pts])


def pipe(k, name, base, d, length, r, bone):
    d = unit(*d)
    k.add(name, lathe(base, d, [(0, 0), (r, 0), (r, length), (r * 0.62, length), (r * 0.62, length - r * 0.5),
                                (0, length - r * 0.5)], seg=24), PIPE, bone, fuse=False, surface="metal")
    k.add(name + "bore", lathe(np.array(base) + d * (length - r * 0.55), d,
                               [(0, 0), (r * 0.63, 0), (r * 0.63, r * 0.4), (0, r * 0.4)], seg=24), BORE, bone,
          fuse=False, surface="metal")


def puffs(k, name, c, r, colour, bone, n=5):
    """A dark cloud of rubbish: a middle ball and lumps round it."""
    c = np.array(c, float)
    k.add(name, ell(c, (r, r * 0.9, r * 0.85), deform=lumpy(3, 2, 0.12)), colour, bone, surface="fur")
    for i in range(n):
        a = 2 * math.pi * i / n
        p = c + np.array([math.cos(a) * r * 0.8, math.sin(a) * r * 0.6, 0.25 * r * math.sin(2 * a)])
        k.add(f"{name}{i}", ell(p, (r * 0.55, r * 0.55, r * 0.5)), colour, bone, surface="fur")


def drape(P):
    """The dome's lighter green tongues running down over the mound: 1 inside a tongue."""
    th = np.degrees(np.arctan2(P[:, 0], -P[:, 1]))
    edge = np.full(len(P), 9.0)
    for a, low, w in ((-55, 0.16, 11), (-25, 0.2, 9), (8, 0.24, 8), (30, 0.12, 10), (62, 0.18, 10), (100, 0.22, 12),
                      (-100, 0.2, 12), (150, 0.2, 13), (-150, 0.18, 13), (180, 0.24, 10), (-180, 0.24, 10)):
        dth = (th - a + 180) % 360 - 180
        b = np.sqrt(np.clip(1 - (dth / w) ** 2, 0, 1))
        edge = np.minimum(edge, np.where(b > 0, 0.44 - (0.44 - low) * b, 9.0))
    return t.inside(edge - P[:, 2], 0.004) * inside(P[:, 2] - 0.47, 0.004)


def garbodorgmax(src, out):
    k = Kit(src, coat="fur")

    # ---- the mound: wide and low, ragged lumps round its foot, darker grey lumps in it
    k.add("mound", ell(MOUND, MOUNDR, deform=mound_shape), TAN, "body")
    rim = ((15, 0.47, 0.07, 0.1, TAN), (50, 0.44, 0.06, 0.09, GREY), (85, 0.42, 0.08, 0.11, TAN),
           (120, 0.4, 0.06, 0.09, TAN), (160, 0.36, 0.07, 0.1, GREY), (200, 0.38, 0.07, 0.1, TAN),
           (240, 0.44, 0.06, 0.09, TAN), (275, 0.45, 0.07, 0.1, GREY), (310, 0.46, 0.06, 0.1, TAN),
           (340, 0.46, 0.08, 0.09, TAN))
    for i, (a, rr, z, sz, col) in enumerate(rim):
        r = math.radians(a)
        k.add(f"rim{i}", ell((rr * math.cos(r), rr * 0.86 * math.sin(r), z), (sz, sz * 0.9, sz * 0.75)), col, "body")
    for i, (x, y, z, r) in enumerate(((-0.32, -0.22, 0.27, 0.07), (0.18, -0.3, 0.3, 0.06), (-0.05, 0.3, 0.3, 0.08),
                                      (0.35, 0.2, 0.26, 0.07))):
        k.add(f"heap{i}", ell((x, y, z), (r, r, r * 0.8)), GREY, "body")
    for s, side in ((1, "R"), (-1, "L")):
        k.add(f"foot{side}", ell((0.17 * s, -0.33, 0.07), (0.11, 0.09, 0.07)), TAN, f"leg{side}")

    # ---- the dome, its lower edge running down the mound in tongues
    k.add("dome", ell(DOMEC, DOMER), DOME, "body")
    k.add("crown", ell(DOMEC + (0, 0.0, 0.16), (0.2, 0.19, 0.16)), DOME, "head")
    k.paint(drape, DRAPE, on=["mound", "rim", "foot", "dome"])

    # ---- dark puffs of rubbish on the top and at the -X shoulder
    puffs(k, "puffL", (-0.13, 0.06, 0.88), 0.075, GREY, "head")
    puffs(k, "puffR", (0.12, 0.04, 0.9), 0.08, GREY, "head")
    puffs(k, "puffS", (-0.27, 0.04, 0.72), 0.065, GREY, "body", n=4)

    # ---- the spikes down the +X shoulder: flat-faced wedges of dark green
    for j, (z, y, ln) in enumerate(((0.74, 0.02, 0.09), (0.66, -0.03, 0.1), (0.58, 0.04, 0.085), (0.69, 0.1, 0.07))):
        root = np.array([0.2, y, z])
        d = unit(1, y * 1.5 + 0.1, 0.45 - 0.1 * j)
        a = np.cross(d, (0, 0, 1.0)); a /= np.linalg.norm(a)
        b = np.cross(a, d)
        w = 0.035
        k.add(f"spike{j}", hull([root + a * w + b * w * 0.6, root - a * w + b * w * 0.6, root + a * w - b * w * 0.6,
                                 root - a * w - b * w * 0.6, root - d * w, root + d * (ln + 0.06)]), SPIKE, "body",
              fuse=False, surface="shell")

    # ---- the +X arm: a great lump of rubbish at the side, a huge pale finger lying forward on the mound
    t.rubbish(k, "armR", [(0.22, 0.0, 0.5), (0.38, -0.02, 0.48), (0.5, -0.05, 0.42), (0.53, -0.08, 0.34)],
              [0.13, 0.13, 0.12, 0.1], "armR", mirror=False,
              lumps=[(0.4, 0.04, 0.56, 0.08), (0.52, 0.0, 0.48, 0.07), (0.31, -0.08, 0.42, 0.07),
                     (0.56, -0.04, 0.3, 0.07)])
    FIN = [(0.5, -0.12, 0.31), (0.43, -0.25, 0.27), (0.35, -0.36, 0.23), (0.29, -0.43, 0.21)]
    k.add("finger", tube(FIN, [0.085, 0.082, 0.076, 0.07], seg=24), FINGER, "armR")
    for i, (p, q) in enumerate(((FIN[1], FIN[2]), (FIN[2], FIN[3]))):
        p, q = np.array(p), np.array(q)
        k.add(f"crease{i}", ring_band((p + q) / 2, q - p, 0.079 - 0.004 * i, 0.012, thick=0.006), CREASE, "armR",
              fuse=False, surface="skin")
    tip, along = np.array(FIN[3]), unit(*(np.array(FIN[3]) - np.array(FIN[2])))
    side = np.cross(along, (0, 0, 1.0)); side /= np.linalg.norm(side)
    k.add("nail", slab([(-0.042, 0), (0.042, 0), (0.038, 0.06), (0.0, 0.075), (-0.038, 0.06)],
                       tip - along * 0.06 + np.array([0, 0, 0.074]), side, along, 0.012), NAIL, "armR", fuse=False,
          surface="shell")

    # ---- the -X arm: a lumpy stalk out to the side, a ball, grey pipes
    t.rubbish(k, "armL", [(-0.24, 0.0, 0.47), (-0.38, -0.02, 0.43), (-0.48, -0.04, 0.38)], [0.075, 0.065, 0.06],
              "armL", mirror=False, lumps=[(-0.34, -0.04, 0.47, 0.05), (-0.44, 0.0, 0.4, 0.045)])
    k.add("handL", ell((-0.52, -0.05, 0.36), (0.075, 0.07, 0.07), deform=lumpy(3, 2, 0.1)), TAN, "armL",
          surface="fur")
    pipe(k, "pipe0", (-0.55, -0.05, 0.4), (-0.35, -0.1, 1), 0.13, 0.024, "armL")
    pipe(k, "pipe1", (-0.56, -0.08, 0.32), (-0.35, -0.55, -0.6), 0.1, 0.022, "armL")

    # ---- junk stuck in it
    # the ship low in front: a white hull, a grey band, a cabin, two red funnels
    S0 = np.array([0.04, -0.37, 0.26])
    k.add("shiphull", box(S0, (0.24, 0.11, 0.07), (0, 0, -8)), "#F2F2EE", "body", fuse=False, surface="plastic")
    k.add("shipband", box(S0 + (0, -0.001, -0.012), (0.244, 0.114, 0.018), (0, 0, -8)), "#8A97A6", "body",
          fuse=False, surface="plastic")
    k.add("shipcabin", box(S0 + (-0.01, 0.01, 0.06), (0.16, 0.08, 0.055), (0, 0, -8)), "#F7F7F4", "body", fuse=False,
          surface="plastic")
    k.add("shipwin", box(S0 + (-0.01, -0.012, 0.064), (0.15, 0.06, 0.016), (0, 0, -8)), "#3B4656", "body",
          fuse=False, surface="plastic")
    for j, x in enumerate((-0.04, 0.03)):
        base = S0 + (x, 0.012, 0.085)
        k.add(f"funnel{j}", lathe(base, (0, 0, 1), [(0, 0), (0.026, 0), (0.026, 0.06), (0, 0.06)], seg=20), "#D8283A",
              "body", fuse=False, surface="plastic")
        k.add(f"funneltop{j}", lathe(base + (0, 0, 0.045), (0, 0, 1),
                                     [(0, 0), (0.0275, 0), (0.0275, 0.017), (0, 0.017)], seg=20), "#1E1E22", "body",
              fuse=False, surface="plastic")
    # the blue aeroplane on the dome's front at -X, nose to -X
    P0, P1 = np.array([-0.06, -0.2, 0.43]), np.array([-0.27, -0.16, 0.47])
    k.add("plane", tube([P0, (P0 + P1) / 2, P1], [0.03, 0.038, 0.026], seg=16), "#3D7FD6", "body", fuse=False,
          surface="plastic")
    k.add("wing", slab([(-0.03, -0.11), (0.03, -0.11), (0.05, 0.11), (-0.02, 0.11)], (P0 + P1) / 2 + (0, -0.012, 0),
                       unit(*(P1 - P0)), unit(0.1, -0.6, -0.8), 0.012), "#5C9BE6", "body", fuse=False,
          surface="plastic")
    k.add("tailfin", slab([(0, 0), (0.06, 0), (0.02, 0.06), (-0.01, 0.06)], P0 + (0, -0.01, 0.01), unit(*(P0 - P1)),
                          (0, 0, 1), 0.01), "#5C9BE6", "body", fuse=False, surface="plastic")
    k.add("canopy", ell((P0 + P1) / 2 + (-0.03, -0.024, 0.016), (0.04, 0.018, 0.016)), "#E8EEF6", "body",
          fuse=False, surface="plastic")
    # the green box at the -X side
    B0 = np.array([-0.4, -0.12, 0.4])
    k.add("box", box(B0, (0.13, 0.11, 0.13), (0, 12, -25)), "#3E9A55", "body", fuse=False, surface="plastic")
    k.add("boxpanel", box(B0 + (0.02, -0.052, 0.0), (0.085, 0.012, 0.09), (0, 12, -25)), "#2F5FBF", "body",
          fuse=False, surface="plastic")
    # the yellow car over the finger
    C0 = np.array([0.3, -0.26, 0.42])
    k.add("car", box(C0, (0.08, 0.06, 0.04), (0, -10, 20)), "#F2C81E", "armR", fuse=False, surface="plastic")
    k.add("carwin", box(C0 + (0, -0.005, 0.03), (0.05, 0.055, 0.024), (0, -10, 20)), "#2E3440", "armR", fuse=False,
          surface="plastic")
    # the pink doll low at -X
    D0 = np.array([-0.21, -0.36, 0.21])
    k.add("doll", ell(D0, (0.045, 0.04, 0.045)), "#F2A3C4", "body", fuse=False, surface="plastic")
    for s in (1, -1):
        e = D0 + (0.03 * s, 0, 0.035)
        k.add(f"dollear{'R' if s > 0 else 'L'}", hull([e + (0.012, -0.01, 0), e + (-0.012, -0.01, 0),
                                                       e + (0.012, 0.01, 0), e + (-0.012, 0.01, 0),
                                                       e + (0.012 * s, 0, 0.035)]), "#F2A3C4", "body", fuse=False,
              surface="plastic")

    # ---- bits of colour over the mound
    for d, h, col in (((-0.6, -0.75, 0.1), (0.03, 0.026), PINK), ((-0.2, -0.95, 0.5), (0.028, 0.024), TEAL),
                      ((0.45, -0.85, -0.1), (0.03, 0.026), "#5BBE4A"), ((-0.85, -0.4, 0.2), (0.03, 0.025), "#3D7FD6"),
                      ((0.1, -0.97, -0.3), (0.026, 0.022), "#5BBE4A"), ((-0.4, -0.88, -0.25), (0.028, 0.024), PINK),
                      ((0.8, 0.5, 0.2), (0.03, 0.026), TEAL), ((-0.6, 0.75, 0.3), (0.03, 0.026), PINK),
                      ((0.2, 0.95, 0.3), (0.03, 0.026), "#3D7FD6")):
        p, n = on_ell(MOUND, MOUNDR, d)
        t.blob(k, p, n, h, col, mirror=False)

    # ---- the mouth: a pink rim, dark within, white zigzag teeth from its top and its floor
    mp, mn = on_ell(DOMEC, DOMER, (0, -1, 0.3))
    k.decal(mp, mn, (0.085, 0.064), RIM, eps=0.0025, rings=16, segs=56)
    t.mouth(k, mp, mn, (0.068, 0.05), upper=(4, 0.75, 0.92, 0.94), lower=(4, 0.7, -0.92, 0.94))

    # ---- the red clouds circling the puffs on top
    for i, cl in enumerate(max_clouds((0.0, 0.05, 0.83), 0.35, 0.045, n=3, sweep=55, arc=270, turn=35)):
        k.add(f"cloud{i}", cl, MAX_RED, "head", fuse=False, glow=MAX_RED)

    k.build(voxel=VOXEL, smooth=4, band=0.008)

    # ---- the eyes: round and pink with a dark pupil and rim, high on the dome either side of the mouth
    ep, en = on_ell(DOMEC, DOMER, (0.55, -0.72, 0.42))
    CP, CD, CL = srgb(EYE_PINK), srgb(EYE_DARK), srgb(DOME)
    def eye_open(u, v):
        c = np.tile(CP, (len(u), 1))
        c[u * u + v * v > 0.84 ** 2] = CD
        c[(u + 0.08) ** 2 + v * v < 0.36 ** 2] = CD
        return c
    def eyes(state):
        look = eye_look(state, eye_open, CL, srgb(EYE_PINK), line=0.16)
        k.decal(ep, en, (0.05, 0.05), look, eps=0.004, rings=20, segs=56, mirror=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    garbodorgmax(*args())
