# Frillish-Female sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/frillishfemale.py -- <the export's Frillish-Female.glb> <out.glb>
#
# The base with changes: frillish.py (the male) built whole through the kit's variant, its colours swapped and a few
# of its parts left out, with the female's own laid on. From her one picture (the 3D model): pink where he is blue,
# a paler pink cap with the same zigzag edge and the same small crown; the same round eyes in his places, but rimmed
# in maroon round a red ring and a blue middle, with a curled lash at each outer corner; an open smile where he frowns;
# under the head a bow of round pearls in place of his ruffled collar; the two side tentacles his, pink, their wavy
# paddles a deeper pink in a pale rim; the three hanging ones white feathers with notched edges and a pale pink core.
#
# Written to be grown from: jellicent-female's script takes the lash, the smile, the pearls and the feathers from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, srgb, smoothstep, unit, variant, sibling, args

f = sibling("frillish")

PINK, CAP, CROWN = "#F2A4C8", "#F9CDE1", "#FAD9E8"
RIB, EDGE = "#EA8CBB", "#FADDEA"
FEATHER, FEATHER_EDGE = "#F6D2E2", "#FFF5F9"
PEARL = "#F8DCE8"
MAROON, RED, BLUE = "#8A1E46", "#E23A5E", "#3E78D8"
LASH = "#6E1638"

RECOLOR = {f.BLUE: PINK, f.CAP: CAP, f.CROWN: CROWN, f.RIB: RIB, f.EDGE: EDGE,
           f.NAVY: MAROON, f.IRIS: RED, f.RED: BLUE}


def smile(k, c, d, half, ground, ink=LASH, mouth="#C93A62"):
    """An open smile: a half moon, its flat top a little curved, a rosy inside under a dark rim."""
    g, i, m = srgb(ground), srgb(ink), srgb(mouth)
    def look(u, v):
        col = np.tile(g, (len(u), 1))
        top = 0.38 - 0.18 * u * u
        moon = ((u / 0.86) ** 2 + ((v - top) / 1.05) ** 2 < 1) & (v < top)
        col[moon] = i
        col[((u / 0.6) ** 2 + ((v - top + 0.12) / 0.62) ** 2 < 1) & (v < top - 0.14)] = m
        return col
    k.decal(c, d, half, look, eps=0.0042, rings=14, segs=64)


def lash(k, c, d, half, side, ground, ink=LASH, up=(0, 0, 1)):
    """A lash curling out and up from an eye's outer corner (u outward on both sides): one bold stroke."""
    g, i = srgb(ground), srgb(ink)
    def look(u, v):
        u = u * side
        col = np.tile(g, (len(u), 1))
        r = np.hypot(u + 0.55, v - 0.85)
        col[(np.abs(r - 1.12) < 0.42) & (u > -0.4) & (v < 0.95)] = i
        return col
    k.decal(c, d, half, look, eps=0.003, rings=10, segs=40, up=up)


def pearls(k, c, R, z, radii, colour=PEARL, bone="body"):
    """A bow of round pearls round the neck, the largest in front: (angle from the front in degrees, radius)."""
    for i, (a, r) in enumerate(radii):
        for s in ((1, -1) if a else (1,)):
            th = math.radians(a) * s
            p = np.array([c[0] + R * math.sin(th), c[1] - R * math.cos(th), z + 0.004 * math.cos(th)])
            k.add(f"pearl{i}{'L' if s < 0 else 'R'}", ell(p, (r, r * 0.92, r * 0.9), sub=3), colour, bone, fuse=False,
                  surface="skin")


def notched(width, teeth=7, depth=0.28, start=0.12):
    """A feather's width: the width given, its edges notched into teeth from start on."""
    def w(t):
        saw = (t * teeth) % 1.0
        return width(t) * (1 - depth * saw * smoothstep(start, start + 0.12, t))
    return w


def feather(k, name, bone, pts, width, normal, core=FEATHER, edge=FEATHER_EDGE, thick=0.02):
    """A hanging tentacle as a white feather: frillish's ribbon, its edges notched, a pale pink core."""
    return f.tentacle(k, name, bone, pts, notched(width), normal, core, edge, thick=thick)


def own(k):
    # --- the open smile over the frown ----------------------------------------------------------------------------------
    d = f.head_dir(0.0, f.MOUTH_Z - 0.004)
    smile(k, f.on_ell(f.H, f.HR, d), d, (0.028, 0.018), PINK)
    # --- a lash at each eye's outer corner, in every state -------------------------------------------------------------
    for s in (1, -1):
        d = f.head_dir((f.EYE_ARC + 0.029) * s, f.EYE_Z + 0.017)
        lash(k, f.on_ell(f.H, f.HR, d), d, (0.017, 0.015), s, PINK)
    # --- the bow of pearls under the head ------------------------------------------------------------------------------
    pearls(k, (0, 0.0), 0.054, 0.37, [(0, 0.025), (30, 0.032), (72, 0.027), (115, 0.022), (155, 0.019)])
    # --- the three hanging tentacles, white feathers --------------------------------------------------------------------
    def hang_w(t):
        return (0.018 + 0.036 * math.sin(math.pi * min(t / 0.85, 1) ** 0.8)) * (1 - smoothstep(0.7, 1.0, t) * 0.9)

    def mid_w(t):
        return (0.03 + 0.016 * math.sin(math.pi * t)) * (1 - smoothstep(0.55, 1.0, t) * 0.93)
    for s, bfront in ((1, "tentacle4"), (-1, "tentacle0")):
        m = np.array([s, 1, 1.0])
        hang = [(0.02, -0.02, 0.33), (0.065, -0.045, 0.24), (0.11, -0.055, 0.15), (0.125, -0.05, 0.075),
                (0.1, -0.04, 0.025)]
        feather(k, f"plume{s}", bfront, [np.array(p) * m for p in hang], hang_w, unit(0.4 * s, -0.92, 0.0))
    mid = [(0.0, 0.0, 0.3), (0.0, -0.012, 0.2), (0.005, -0.012, 0.11), (0.0, -0.002, 0.03)]
    feather(k, "plumemid", "tentacle2", mid, mid_w, unit(0, -1, 0))


def frillish_female(src, out):
    variant("frillish", "frillish", src, out, recolor=RECOLOR, skip=("collar", "hang*", "mid*"), own=own)


if __name__ == "__main__":
    frillish_female(*args())
