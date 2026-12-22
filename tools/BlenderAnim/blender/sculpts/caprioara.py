# Caprioara, the roe doe (Carpathia No. 10095), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/caprioara.py -- <the export's Caprioara.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10095-Caprioara.jpg) and its brief (CP-dex-2b-mountains-more.md,
# 95): Capriorel grown (capriorel.py, whose carriage, ears, spots and colours it keeps): a slender doe of the beech
# woods, higher on finer legs, its neck longer and its head smaller, listening with one foreleg bent and only the tip of
# its toe on the ground; long lashes; a buff bib, and the white patch over the back of its thighs. The wood grows on
# it: white anemones with rosy hearts, forget-me-nots and hanging bluebells at the roots of its ears and round the foot
# of its neck, a green spray with buds on its crown, ferns behind its tail and at its hocks and pasterns.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, srgb, smoothstep, unit, sibling, args

r = sibling("capriorel")
c, m = r.c, r.m
mix = c.mix

COAT, BACK, SHADE, BUFF, SPOT, WHITE = "#AE5939", "#94462C", "#83402B", "#D9AE86", "#ECD0A0", "#F2ECE4"
NOSE, INK, HOOF, PINK, TUFT = "#40302C", "#281816", "#4A3730", "#CF9688", "#F0E6DA"
LEAF, LEAFL, LEAFD = "#5E8E42", "#86AE56", "#456F34"
PETAL, ROSE, HEART, BELL, BELLL, FORGET = "#FBF1EC", "#EFB4B4", "#3A2A30", "#5F82DE", "#8FB0F6", "#6E9AEA"
G, HT = 1.5, 0.64
FRONT, BACKC = np.array([0.52, -0.85, 0.3]), np.array([-0.52, 0.85, 0.3])


class Doe(r.Roe):
    head = m.Head((-0.02, -0.288, 0.862), 12, 30, 0.262)
    eye, nrm, half = (0.268, -0.345, 0.045), (0.84, -0.5, 0.1), (0.0315, 0.031)
    legs = {n: tuple((x * G * 0.96, y * G, z * G) for x, y, z in j) for n, j in r.Roe.legs.items()}
    legs["foreL"] = ((-0.06, -0.185, 0.48), (-0.066, -0.318, 0.305), (-0.066, -0.262, 0.112), (-0.066, -0.276, 0.02))      # bent, up on its toe
    neck = (((0, -0.105, 0.48), 0.07, 0.085, 0.07), ((0, -0.16, 0.55), 0.073, 0.1, 0.085), ((0, -0.208, 0.64), 0.058, 0.074, 0.066), ((-0.004, -0.238, 0.735), 0.047, 0.056, 0.053), ((-0.012, -0.272, 0.84), 0.0445, 0.05, 0.052))

    def skin(self, P, C):
        x, y, z = P.T; ax = np.abs(x)
        C = np.tile(srgb(COAT), (len(P), 1))
        C = mix(C, BACK, smoothstep(0.565, 0.63, z) * smoothstep(-0.18, -0.08, y) * 0.85)
        C = mix(C, SHADE, smoothstep(0.42, 0.24, z) * 0.6)
        # a bib under the jaw that ends in a point, a paler breast, the belly and the inner thighs
        a = c.about(P, [(-0.16, 0.55), (-0.208, 0.64), (-0.238, 0.735), (-0.272, 0.84)])
        C = mix(C, BUFF, smoothstep(5, -5, a - np.interp(z, [0.66, 0.70, 0.83], [0, 30, 54])) * (y < -0.15) * (z > 0.64) * smoothstep(0.84, 0.82, z))
        C = mix(C, BUFF, smoothstep(5, -5, a - np.interp(z, [0.4, 0.44, 0.52, 0.56], [0, 34, 28, 0])) * (y < -0.15) * (z < 0.57) * 0.9)
        C = mix(C, BUFF, smoothstep(0.437, 0.42, z + 0.25 * ax) * (y > -0.12) * (y < 0.17) * (z > 0.34) * (ax < 0.07))
        C = mix(C, "#FBEAD2", smoothstep(0.016, 0.0, 0.232 + 0.35 * np.maximum(0.5 - z, 0) + 0.008 * np.abs(((z * 19 + 3 * ax) % 1) * 2 - 1) - y + 0.25 * np.maximum(ax - 0.05, 0)) * smoothstep(0.385, 0.42, z) * smoothstep(0.58, 0.55, z))
        q = c.drawn(self.head, P); f = (q[:, 1] < 0.1) & (np.abs(q[:, 0]) < 0.45) & (q[:, 2] > -0.45) & (z > 0.72)
        C = mix(C, COAT, f * smoothstep(-0.43, -0.39, q[:, 2]))
        return mix(C, BUFF, f * smoothstep(-0.47, -0.56, q[:, 1]) * smoothstep(0.0, -0.05, q[:, 2]))


def lining(u, v):
    """Rosy, with a tuft of pale down along its inner side."""
    return TUFT if u < 0.68 and v < 0.12 - 0.45 * u + 0.17 * abs(((u * 8) % 2) - 1) and v > -0.72 else PINK


def hit(tree, o, d, out=0.0):
    """Where the hide is met from outside on the way to o against d, and the way off it."""
    d = unit(*d); h = tree.ray_cast(Vector(np.array(o, float) + d * 0.5), Vector(-d)); n = np.array(h[1])
    return np.array(h[0]) + n * out, n


def posy(b, p, n, big=0.036, blue=(0.9, -0.55), bells=(), leaves=((1, 0.2), (0.4, 1), (-0.6, 0.9), (-1, -0.1), (-0.3, -1), (0.7, -0.8)), turn=0.0):
    """A nosegay on the hide at p, off it along n: leaves, an anemone, a forget-me-not beside it and bells on bent stalks."""
    n = unit(*n); u = unit(*(np.array([0, 0, 1.0]) - n * n[2])); w = np.cross(u, n)
    for i, (x, y) in enumerate(leaves):
        d = w * x + u * y
        b.leaf(p + d * big * 0.35, d + n * 0.35, big * (1.5 - 0.2 * (i % 2)), big * 0.62, LEAFL, LEAF, face=n)
    b.flower(p + n * big * 0.32, n, big, None, PETAL, ROSE, HEART, count=6, turn=turn, wide=0.84)
    q = p + (w * blue[0] + u * blue[1]) * big * 1.05 + n * big * 0.42
    b.flower(q, n, big * 0.55, None, FORGET, BELLL, "#F6DC78", count=5, wide=0.8)
    for x, y, z in bells:                                             # each: how far off along w, along u, and how far off the hide
        t = p + w * x * big + u * y * big + n * z * big
        b.stalk([p + n * big * 0.2, p + (w * x * 0.55 + u * (y + 0.7)) * big + n * z * 0.6 * big, t + (0, 0, big * 0.18), t], big * 0.075, LEAF, seg=6, per=4)
        b.bell(t, (0, 0, -1) + 0.25 * n, big * 0.34, big * 0.95, BELLL, BELL)


def spray(k, H):
    """The green spray on its crown with buds on fine stalks beside it."""
    b = c.Bunch(); o = H.at(0, -0.14, 0.275); X = np.array([0.853, 0.522, 0])
    b.fern(o - (0, 0, 0.012), (0, 0, 1), 0.205, 0.068, LEAFL, LEAF, face=FRONT, pairs=4, bend=0.12, r=0.0068, stem=LEAF)
    for x, z in ((-0.062, 0.115), (0.07, 0.092), (-0.075, 0.055), (0.05, 0.142)):
        t = o + X * x + (0, 0, z); b.stalk([o + (0, 0, 0.012), o + X * x * 0.7 + (0, 0, z * 0.5), t], [0.0035, 0.003, 0.003], LEAF, seg=6, per=3)
        b.add(ell(t, (0.0095, 0.0095, 0.012), sub=2), ROSE); b.leaf(t - (0, 0, 0.008), (0, 0, 1), 0.016, 0.013, LEAFL, LEAF, face=-FRONT, n=5)
    b.put(k, "spray", "head")


def caprioara(src, out):
    k = Kit(src, coat="fur"); d = Doe(fine=0.92, fat=0.94); H = d.head
    d.body(k, [tuple(v * G * (0.92 if i == 2 else 1) for i, v in enumerate(q)) for q in r.ROWS], COAT, HT)
    g = HT / r.HT
    for n, j in d.legs.items():
        bone = ("leg" if n[0] == "f" else "hind") + n[-1]; bent = n == "foreL"
        c.foot(k, "hoof" + n, (j[-1][0], j[-1][1] + (0.012 if bent else 0), 0.0145 if bent else 0), 0.0265, 0.045, HOOF, bone, pitch=38 if bent else 0)
        k.add("claw" + n, ell(np.array(j[-2]) + np.array((0, 0.02, -0.022 if bent else -0.027)), (0.0155, 0.0085, 0.014), sub=2), HOOF, bone, fuse=False, surface="shell")
    c.deer_head(k, H, c.FAWN, COAT, NOSE)
    tree = m.tree_of(k._fuse(0.0088, 4))
    c.ring(k, H, (0.27, -0.355, 0.03), d.nrm, (0.0455, 0.042), BUFF)
    c.mouth(k, H, tree, INK)
    d.ears(k, 0.248, 0.13, math.radians(52), lining, coat=COAT, foot=0.022)
    spray(k, H)
    k.add("tail", c.tress([(0, 0.25, 0.575), (0.01, 0.298, 0.598), (0.026, 0.326, 0.645), (0.034, 0.32, 0.692)], [0.02, 0.026, 0.022, 0.004], None, 1.0, seg=12)[0], COAT, "tail", fuse=False)
    # the ferns and leaves behind the tail, on both faces
    b = c.Bunch(); o = np.array([0.018, 0.315, 0.612])
    for f in (FRONT, BACKC):
        r.tuft(b, o, [(0.75, 0.5, 0.75), (0.95, 0.55, 0.2), (0.9, 0.6, -0.35), (0.5, 0.5, 1.0), (0.3, 0.9, -0.3), (-0.3, 0.8, 0.35), (0.6, 0.6, -0.8)][:: 1 if f[1] < 0 else -1], 0.098, 0.042, LEAFL, LEAF, face=f)
        b.fern(o, (0.6, 0.42, 1.0), 0.225, 0.066, LEAFL, LEAF, face=f, pairs=6, bend=0.16 if f[1] < 0 else -0.16, r=0.0055, stem=LEAF)
        b.fern(o, (0.95, 0.55, 0.42), 0.18, 0.052, LEAFL, LEAF, face=f, pairs=5, bend=-0.14 if f[1] < 0 else 0.14, r=0.005, stem=LEAF)
    b.put(k, "ferns", "tail")
    # nosegays at the roots of the ears and round the foot of the neck
    b = c.Bunch()
    p, n = hit(tree, H.at(0.12, 0.0, 0.16), H.way(0.7, -0.35, 1.1) + (0.15, 0, 0)); posy(b, p, unit(*n) + FRONT * 0.8, 0.036, blue=(-0.8, 0.85), bells=((1.3, -1.0, 0.7), (2.0, -0.45, 0.6)))
    p, n = hit(tree, H.at(-0.13, -0.06, 0.12), H.way(-0.8, -0.3, 0.9)); posy(b, p, unit(*n) + (-0.25, -0.5, 0), 0.034, blue=(0.75, 0.95), bells=((-1.35, -0.9, 0.7), (-2.0, -0.5, 0.5)), turn=0.5)
    b.put(k, "wreath", "head")
    b = c.Bunch(); T = [((0.5, -0.8, 0), 0.6), ((-0.62, -0.75, 0), 0.605), ((0.97, 0.12, 0), 0.665), ((-0.95, 0.35, 0), 0.665)]
    for i, (w, z) in enumerate(T):
        p, n = hit(tree, (0, np.interp(z, [0.55, 0.64, 0.735], [-0.16, -0.208, -0.238]), z), w)
        posy(b, p, unit(*n) + np.array(w) * 0.4, (0.04, 0.036, 0.034, 0.038)[i], blue=((1.0, -0.6), (-1.0, -0.4), (0.9, 0.7), (-0.6, 0.95))[i], bells=(((-1.5, -0.6, 0.6),), ((-1.4, 0.3, 0.7), (-1.9, -0.6, 0.6)), ((1.3, 0.2, 0.6),), ((1.4, -0.5, 0.6), (-1.5, -0.7, 0.5)))[i], turn=i * 0.4)
    b.put(k, "garland", "head")
    for n, z, long in (("hindR", 0.315, 0.13), ("hindR", 0.115, 0.15), ("hindL", 0.1, 0.1), ("foreR", 0.095, 0.08)):
        b = c.Bunch(); bone = ("leg" if n[0] == "f" else "hind") + n[-1]; J = np.array(d.legs[n]); s = 1 if n[-1] == "R" else -1
        i = int(np.argmin(np.abs(J[:, 2] - z))); p = np.array([J[i][0] + 0.006 * s, J[i][1] + 0.02, z - 0.03])
        for f in (FRONT, BACKC):
            r.tuft(b, p, [(0.4 * s, 0.35, 1.0), (0.7 * s + 0.2, 0.8, 0.55), (0.3 * s + 0.2, 1.0, 0.05), (0.8 * s, 0.2, 0.7)], 0.075, 0.03, LEAFL, LEAF, face=f)
            if long > 0.12:
                b.fern(p, (0.35 * s + 0.1, 0.45, 1.0), long, 0.05, LEAFL, LEAF, face=f, pairs=5, bend=0.12 if f[1] < 0 else -0.12, r=0.0045, stem=LEAF)
        b.put(k, f"sprig{n}{i}", bone)
    S = [(y * G, a, q * G * 0.92, e) for y, a, q, e in r.SPOTS]
    c.spots(k, tree, S + [(y + 0.01, -a - 3, q, e) for y, a, q, e in S], 0.345 * G, SPOT, eps=0.003)
    m.build(k, skin=d.skin, voxel=0.0076, smooth=4, band=0.01, wband=0.046)
    c.eyes(k, H, d.eye, d.nrm, d.half, c.soft_eye(), COAT, INK, lash=0.0056, lift=0.0056, lashes=LASHES)
    k.export(out)


LASHES = dict(c.LASH)
LASHES["Open"] = c.LASH["Open"] + (((0.55, 0.95), (0.8, 1.2), (0.95, 1.55)), ((0.95, 0.7), (1.35, 0.95), (1.6, 1.25)))
LASHES["Shut"] = (((0.4, -0.3), (0.55, -0.6), (0.7, -0.85)), ((0.72, -0.2), (1.1, -0.4), (1.35, -0.75)))


if __name__ == "__main__":
    caprioara(*args())
