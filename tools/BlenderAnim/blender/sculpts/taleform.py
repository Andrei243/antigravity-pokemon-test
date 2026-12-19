# What Carpathia's Tale Form scripts share (plan 46 · CP12; plan 48): no species of its own, reached by
# sibling("taleform"). A Tale Form is its species' own Blender sculpt run through variant() with the tale's colours
# and its additions (own(k)); the additions find where to stand from the base's own parts, which own() sees in
# k.parts (variant() calls it just before the body is built, with every part of the base added).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import slab, axes, outward, hull, srgb


def joined(shapes):
    """Several closed shapes as one loose piece: one material and one primitive for a glow, as the kit asks."""
    V, F = [], []
    for v, f in shapes:
        off = len(V)
        V += list(np.asarray(v, float))
        F += [[i + off for i in face] for face in f]
    return np.array(V), F


def star(c, n, r, points=5, depth=0.45, thick=0.006, turn=0.0):
    """A small flat star centred at c facing n (a flower, a spark, a star candle's light)."""
    a, b = axes(n)
    out = []
    for i in range(points * 2):
        t = math.pi * i / points + turn
        rr = r if i % 2 == 0 else r * depth
        out.append((rr * math.cos(t), rr * math.sin(t)))
    return slab(out, np.array(c, float), a, b, thick)


def crystal(c, n, r, thick=0.008):
    """A snow crystal: six arms with a pair of barbs on each, as one flat plate facing n."""
    a, b = axes(n)
    c = np.array(c, float)
    shapes = []
    for i in range(6):
        t = math.pi * i / 3
        d = math.cos(t) * a + math.sin(t) * b
        s = -math.sin(t) * a + math.cos(t) * b
        shapes.append(slab([(-0.09 * r, 0), (0.09 * r, 0), (0.06 * r, r), (-0.06 * r, r)], c, s, d, thick))
        for f in (0.45, 0.7):
            for side in (-1, 1):
                e = d * math.cos(math.radians(55)) + side * s * math.sin(math.radians(55))
                es = np.cross(n / np.linalg.norm(n), e)
                shapes.append(slab([(-0.05 * r, 0), (0.05 * r, 0), (0.03 * r, 0.32 * r), (-0.03 * r, 0.32 * r)],
                                   c + d * f * r, es, e, thick))
    return joined(shapes)


def icicle(top, length, r):
    """An icicle hanging from top: a slim faceted cone pointing down."""
    top = np.array(top, float)
    pts = [top + (r * math.cos(2 * math.pi * i / 6), r * math.sin(2 * math.pi * i / 6), 0) for i in range(6)]
    return hull(pts + [top + (0, 0, -length)])


def points(k, *prefixes, bone=None):
    """Every point of the base's parts whose names begin so (all of them with none), mirrored copies included."""
    P = [p["V"] for p in k.parts
         if (not prefixes or any(p["name"].startswith(s) for s in prefixes)) and (bone is None or p["bone"] == bone)]
    return np.concatenate(P) if P else np.zeros((0, 3))


def box(k, *prefixes, bone=None):
    """The lowest and highest corners of those parts' points, and their middle."""
    P = points(k, *prefixes, bone=bone)
    lo, hi = P.min(axis=0), P.max(axis=0)
    return lo, hi, (lo + hi) / 2


def top_at(k, x, y, *prefixes, reach=0.05):
    """The highest point of those parts within reach of (x, y) seen from above."""
    P = points(k, *prefixes)
    near = P[np.hypot(P[:, 0] - x, P[:, 1] - y) < reach]
    return float(near[:, 2].max()) if len(near) else None


def recolour(k, prefix, color, glow=None):
    """The base's parts whose names begin so in another colour (and glowing, with glow)."""
    for p in k.parts:
        if p["name"].startswith(prefix):
            p["color"] = srgb(color)
            if glow:
                p["glow"] = glow


def names(k):
    """The base's parts' names and bones (for writing a tale script: print it once)."""
    return [(p["name"], p["bone"], p["fuse"]) for p in k.parts]
