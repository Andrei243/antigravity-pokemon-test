# Pincerex (No. 2099 of our own, grown from Kingler) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pincerex.py -- <the export's Pincerex.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2099-Pincerex.jpg): Kingler tempered into armour. The low dome has
# become a deep carapace of dark wine red that overhangs the face like a helmet's brim, a crest of five horns over its
# crown, a cluster of broken rock spikes on each shoulder and a row of small ones along its edge; the narrowed eyes sit
# at the brim under heavy lids, over a muzzle of two riveted plates with feelers under it. The great pincer is a gauntlet
# of steel more than half as wide as the shell, held down before it on +X, its two blades edged in red teeth; the small
# one is red, bound in steel, with dark blades. Three legs a side, greaved in two tiers of pointed steel.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, lathe, torus, loop, srgb, inside, unit, polygon, eye_look, outward, sibling, args

steady = sibling("tripluma").steady

SHELL, SHELL2, FACE, FACE2 = "#641D2D", "#7A2636", "#8A444B", "#6B2F38"
STEEL, STEEL2, STEEL3, RIVET = "#848D95", "#6A727C", "#525965", "#A3ABB2"
HORN, HORN2, DARK, EDGE, INK, WHITE = "#8A6E70", "#6B5355", "#4E3C3C", "#86202F", "#1E1012", "#F3EEE4"


def lay_eyes(k, state, places, half, outline, look, lid, rim, up=(0, 0, 1.0), rimwide=1.24, shut=1.12, line=0.18, rings=30, segs=96, lift=0.0, cut=False):
    """
    A pair of eyes in one of the five states: places are the +X eye's middle and normal and the -X one's (steadied on
    the built body), outline the +X eye's own (u outward). Open and Fierce have a dark rim laid under them; the closed
    states are the lid with its line, a little wider than the open eye (shut), whole or in the open eye's own outline
    (cut: a shutter in a socket). lift raises all of it over what was laid there before.
    """
    shown = state in ("Open", "Fierce")
    f = eye_look(state, look, srgb(lid), srgb(rim), line=line)
    for s, (p, n) in zip((1, -1), places):
        o = polygon([(s * u, v) for u, v in outline][::s])
        if shown:
            k.decal(p, n, (half[0] * rimwide, half[1] * rimwide), rim, up=up, eps=0.0035 + lift, rings=8, segs=segs, outline=o)
        h = half if shown else (half[0] * shut, half[1] * shut)
        k.decal(p, n, h, f if s > 0 else (lambda u, v: f(-u, v)), up=up, eps=0.0055 + lift, rings=rings, segs=segs, outline=o if shown or cut else None)


# ---- the carapace ---------------------------------------------------------------------------------------------------
SC, SR = np.array([0, 0.035, 0.285]), np.array([0.222, 0.2, 0.165])


def rim_z(x, y):
    """How far the shell's brim stands over or under its middle: high over the face, falling to the sides and behind."""
    return 0.052 * np.clip(-y, 0, 1) ** 1.5 * (1 - 0.8 * np.abs(x)) - 0.03 * np.abs(x) ** 2 - 0.045 * np.clip(y, 0, 1)


def shell_at(d, lift=0.0):
    """The point of the shell in a direction of the unit sphere (its upper half), lifted off it."""
    d = unit(*d)
    v = d * (1 + lift / 0.18)
    return SC + v * SR + np.array([0, 0, rim_z(d[0], d[1]) * (1 - max(d[2], 0) ** 2)])


def carapace(k):
    def dome(V):
        x, y, z = V[:, 0], V[:, 1], V[:, 2]
        up = np.clip(z, 0, 1)
        o = V.copy()
        o[:, 2] = np.where(z > 0, up, z * 0.16) + rim_z(x, y) * (1 - up ** 2) / SR[2]
        flare = 1 + 0.045 * np.exp(-(z / 0.14) ** 2)                 # the brim turns out a little
        o[:, 0] *= flare; o[:, 1] *= flare
        return o
    k.add("shell", outward(ell(SC, SR, deform=dome, sub=5)), SHELL, "body", fuse=False, surface="shell")
    # a raised ridge each side of the crown, from the brow to the back
    for s in (1, -1):
        L = [shell_at((s * x, y, z), 0.0) for x, y, z in ((0.4, -0.86, 0.32), (0.5, -0.5, 0.7), (0.55, 0.0, 0.83), (0.5, 0.5, 0.7), (0.42, 0.85, 0.3))]
        k.add(f"ridge{s}", outward(tube(L, [0.004, 0.009, 0.01, 0.009, 0.004], seg=8, per=6)), SHELL2, "body", fuse=False, surface="shell")


def spike(root, d, L, r, seed, sides=5):
    """A broken point of rock: a pyramid of uneven sides, a little blunt."""
    rs = np.random.RandomState(seed)
    d = unit(*d); root = np.array(root, float)
    a = unit(*np.cross(d, (0.3, 0.5, 0.8))); b = np.cross(d, a)
    pts = []
    for i in range(sides):
        q = 2 * math.pi * (i + rs.uniform(-0.25, 0.25)) / sides
        o = a * math.cos(q) + b * math.sin(q)
        pts += [root - d * L * 0.25 + o * r, root + d * L * rs.uniform(0.3, 0.42) + o * r * 0.72]
    pts += [root + d * L + a * r * 0.12, root + d * L * 0.97 - a * r * 0.1, root + d * L * 0.95 + b * r * 0.12]
    return hull(pts, merge=6)


def spikes(k):
    # the crest: five horns over the crown, from the brow on one side back to the other
    for i, ((x, y), L, lean) in enumerate((((-0.075, -0.1), 0.12, (-0.24, -0.16)), ((-0.012, -0.085), 0.155, (-0.05, -0.08)), ((0.048, -0.05), 0.135, (0.12, 0.02)),
                                           ((0.085, 0.005), 0.11, (0.26, 0.12)), ((0.03, 0.075), 0.085, (0.1, 0.42)))):
        p = shell_at((x / SR[0], (y - 0.035) / SR[1], math.sqrt(1 - (x / SR[0]) ** 2 - ((y - 0.035) / SR[1]) ** 2)))
        d = np.array([lean[0], lean[1], 1.0]); d /= np.linalg.norm(d)
        k.add(f"horn{i}", outward(tube([p - d * 0.02, p + d * L * 0.45, p + d * L * 0.8 - np.array([lean[0], lean[1], 0]) * 0.04, p + d * L - np.array([lean[0], lean[1], 0]) * 0.09],
                                       [0.0265, 0.02, 0.0115, 0.003], seg=12, per=5)), HORN, "body", fuse=False, surface="shell")
    # the shoulders: great ones, and the row along the brim
    big = [((0.72, -0.34, 0.55), 0.092, 0.034), ((0.72, 0.02, 0.62), 0.118, 0.041), ((0.7, 0.4, 0.55), 0.112, 0.04), ((0.52, 0.72, 0.45), 0.08, 0.032), ((0.0, 0.86, 0.5), 0.062, 0.028)]
    n = 0
    for (x, y, z), L, r in big:
        for s in ((1, -1) if x else (1,)):
            q = np.array([x * s, y, z])
            k.add(f"rock{n}", spike(shell_at(q), q * (1.0, 0.75, 1.15) + (0, 0, 0.25), L, r, 5 + n), HORN if n % 3 else HORN2, "body", fuse=False, surface="shell")
            n += 1
    for i, a in enumerate((-52, -30, -9, 12, 33, 54, 75)):
        for s in (1, -1):
            q = math.radians(a); d = np.array([math.cos(q) * s, math.sin(q), 0.17])
            k.add(f"edge{n}", spike(shell_at(d), d * (1, 1, 1) + (0, 0, 0.25), 0.047 if i % 2 else 0.038, 0.0195, 40 + n), HORN if i % 2 else HORN2, "body", fuse=False, surface="shell")
            n += 1


# ---- the body under it, and the face --------------------------------------------------------------------------------
BC, BR = np.array([0, 0.012, 0.262]), np.array([0.196, 0.178, 0.092])
EC = np.array([0.081, -0.156, 0.336])                                 # an eye's ball, at the brim


def body(k):
    k.add("belly", ell(BC, BR), FACE, "body")
    k.add("snout", ell((0, -0.148, 0.262), (0.085, 0.045, 0.05)), FACE, "body")
    k.add("under", ell((0, 0.02, 0.192), (0.15, 0.14, 0.055)), STEEL3, "body", surface="metal")
    k.add("ball", ell(EC, (0.047, 0.044, 0.045)), HORN, "body", mirror=True)
    k.add("stalk", tube([(0.045, -0.15, 0.285), (0.066, -0.162, 0.306), EC], [0.012, 0.019, 0.03]), HORN2, "body", mirror=True)
    # behind and at the sides, under the brim, it goes dark
    k.paint(lambda P: inside(-P[:, 1] - 0.045 + 0.1 * np.abs(P[:, 0]), 0.02), FACE2, on=["belly"])
    # the breastplate: three lames under the muzzle, one over the other
    for i, (z, w, y) in enumerate(((0.206, 0.128, -0.158), (0.176, 0.115, -0.143), (0.15, 0.092, -0.122))):
        pts = []
        for x, dz, dy in ((1, 0.012, 0.05), (0.62, 0.0, 0.013), (0, -0.01, 0), (-0.62, 0.0, 0.013), (-1, 0.012, 0.05)):
            pts += [(x * w, y + dy, z + dz + 0.016), (x * w * 0.94, y + dy + 0.012, z + dz - 0.022), (x * w * 0.8, y + dy + 0.075, z + dz)]
        k.add(f"lame{i}", hull(pts, merge=1), (STEEL2, STEEL3, STEEL2)[i], "body", fuse=False, surface="metal")
    # the muzzle: an arched lip, two riveted plates, two small jaws and a feeler at each side
    k.add("lip", outward(tube([(x, -0.193 + abs(x) * 0.22, z) for x, z in ((-0.062, 0.252), (-0.04, 0.274), (-0.014, 0.281), (0.014, 0.281), (0.04, 0.274), (0.062, 0.252))],
                              [0.009, 0.0125, 0.012, 0.012, 0.0125, 0.009], seg=8, per=5)), HORN2, "body", fuse=False, surface="shell")
    for s, t in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        pts = [np.array(p) * m for p in ((0.003, -0.204, 0.268), (0.03, -0.206, 0.274), (0.056, -0.192, 0.262), (0.057, -0.19, 0.24), (0.034, -0.204, 0.226), (0.003, -0.204, 0.242),
                                         (0.008, -0.18, 0.27), (0.058, -0.17, 0.262), (0.058, -0.17, 0.236), (0.008, -0.18, 0.232))]
        k.add("plate" + t, hull(pts), STEEL, "body", fuse=False, surface="metal")
        k.add("platerivet" + t, outward(ell(np.array((0.045, -0.198, 0.253)) * m, (0.0055, 0.005, 0.0055), sub=2)), STEEL3, "body", fuse=False, surface="metal")
        k.add("jaw" + t, outward(tube([np.array(p) * m for p in ((0.013, -0.187, 0.244), (0.021, -0.194, 0.215), (0.008, -0.197, 0.189))], [0.013, 0.0165, 0.003], seg=9, per=5)), HORN, "body", fuse=False, surface="shell")
        k.add("feeler" + t, outward(tube([np.array(p) * m for p in ((0.055, -0.178, 0.242), (0.071, -0.19, 0.22), (0.066, -0.202, 0.193), (0.049, -0.204, 0.178))], [0.0125, 0.0155, 0.0115, 0.0025], seg=9, per=5)),
              HORN2, "body", fuse=False, surface="shell")
        # the two little horns between the eyes, and the lid that hoods each eye down toward them
        k.add("feelhorn" + t, outward(tube([np.array(p) * m for p in ((0.022, -0.166, 0.305), (0.026, -0.187, 0.327), (0.034, -0.189, 0.358))], [0.0095, 0.0075, 0.002], seg=8, per=4)), HORN, "body", fuse=False, surface="shell")
        L = [np.array(p) * m for p in ((0.04, -0.192, 0.336), (0.066, -0.201, 0.355), (0.093, -0.192, 0.374), (0.119, -0.163, 0.372))]
        k.add("lid" + t, outward(blade(L, [0.009, 0.0165, 0.0195, 0.01], (0.25 * s, -1, 0.5), 0.9)), HORN, "body", fuse=False, surface="shell")


# ---- the limbs ------------------------------------------------------------------------------------------------------
def greave(a, b, w, face, swell=0.34, deep=0.6):
    """A pointed plate of armour from a down to its point at b, w to each side at its widest, ridged on its face."""
    a, b = np.array(a, float), np.array(b, float)
    d = unit(*(b - a)); f = np.array(face, float); f = unit(*(f - d * (f @ d))); x = np.cross(d, f)
    L = np.linalg.norm(b - a)
    at = lambda t, u, v: a + d * L * t + x * w * u + f * w * v
    return hull([at(0, 0, 0.75), at(0.0, 0.62, 0.1), at(0.0, -0.62, 0.1), at(swell, 1, 0.12), at(swell, -1, 0.12), at(swell, 0.34, deep + 0.32), at(swell, -0.34, deep + 0.32),
                 at(swell, 0.6, -0.45), at(swell, -0.6, -0.45), at(0.04, 0, -0.5), at(0.72, 0.62, 0.08), at(0.72, -0.62, 0.08), at(0.72, 0, deep), at(1, 0, 0.0)], merge=5)


def legs(k):
    for i, (hy, ky, fx, fy) in enumerate(((-0.045, -0.072, 0.212, -0.09), (0.042, 0.05, 0.25, 0.058), (0.115, 0.155, 0.206, 0.186))):
        hip, knee, foot = (0.13, hy, 0.215), (0.205 + (0.02 if i == 1 else 0), ky, 0.232), (fx, fy, 0.0)
        mid = np.array(knee) * 0.46 + np.array(foot) * 0.54 + (0.012, 0, 0)
        out_ = unit(1, 1.5 * (ky - 0.03) / 0.12, 0.1)
        k.add(f"hip{i}", outward(tube([hip, np.array(hip) * 0.45 + np.array(knee) * 0.55 + (0, 0, 0.012), knee], [0.03, 0.0285, 0.0285], seg=12, per=5)), FACE, "leg{s}", fuse=False, mirror=True, surface="shell")
        k.add(f"shin{i}", outward(tube([knee, mid, np.array(foot) + (-0.006, 0, 0.05)], [0.0285, 0.0235, 0.012], seg=12, per=5)), FACE2, "leg{s}", fuse=False, mirror=True, surface="shell")
        k.add(f"greave{i}", greave(np.array(knee) + (0.004, 0, 0.035), mid + out_ * 0.008 - (0, 0, 0.018), 0.043, out_), STEEL, "leg{s}", fuse=False, mirror=True, surface="metal")
        k.add(f"toe{i}", greave(mid + out_ * 0.004 + (0, 0, 0.02), foot, 0.034, out_), STEEL2, "leg{s}", fuse=False, mirror=True, surface="metal")
        h = np.array(hip) * 0.35 + np.array(knee) * 0.65
        k.add(f"cuff{i}", lathe(h, np.array(knee) - hip, [(0, -0.02), (0.033, -0.02), (0.0355, 0.0), (0.034, 0.02), (0, 0.02)], seg=16), STEEL3, "leg{s}", fuse=False, mirror=True, surface="metal")


class Claw:
    """A pincer laid out flat, along x its width and along y its length toward the points, z out of its broad side,
    then set in place: c its palm's middle, d the way it points, face the way its broad side looks."""

    def __init__(self, k, tag, bone, c, d, face, size):
        self.k, self.tag, self.bone, self.c, self.R = k, tag, bone, np.array(c, float), size
        d = unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d)))
        self.M = np.stack([np.cross(d, f), d, f], 1)

    def put(self, shape):
        return outward((np.asarray(shape[0]) * self.R @ self.M.T + self.c, shape[1]))

    def add(self, name, shape, colour, surface="metal"):
        self.k.add(name + self.tag, self.put(shape), colour, self.bone, fuse=False, surface=surface)

    def finger(self, name, side, pts, radii, colour, edge, surface, deep=0.62):
        """A blade of the pincer: flattened, with a run of teeth in another colour along its inner side."""
        pts = np.array(pts, float) * (side, 1, 1)
        V, F = tube(pts, radii, seg=18, per=7)
        self.add(name, (V * (1, 1, deep), F), colour, surface)
        n = len(pts)
        inner = pts + np.array([[-side * radii[i] * (0.62 if 0 < i < n - 1 else 0.4), 0, 0] for i in range(n)])
        V, F = tube(inner, [r * q for r, q in zip(radii, (0.62, 0.6, 0.56, 0.52, 0.3)[:n])], seg=12, per=7)
        self.add(name + "edge", (V * (1, 1, deep * 0.9), F), edge, "shell")
        for i, t in enumerate((0.3, 0.46, 0.61, 0.76)):
            q = t * (n - 1); a = int(q); g = q - a
            p = inner[a] * (1 - g) + inner[a + 1] * g; r = radii[a] * (1 - g) + radii[a + 1] * g
            p = p + (-side * r * 0.42, 0, 0)
            self.add(f"{name}tooth{i}", hull([p + np.array(o) * r for o in ((side * 0.3, -0.42, 0.26), (side * 0.3, 0.42, 0.26), (side * 0.3, -0.42, -0.26), (side * 0.3, 0.42, -0.26), (-side * 0.36, 0.1, 0.05), (-side * 0.36, 0.1, -0.05))]), edge, "shell")


def great_claw(k):
    # the arm: a red joint between two steel cuffs
    A = [np.array(p) for p in ((0.15, -0.055, 0.262), (0.215, -0.07, 0.296), (0.268, -0.105, 0.31))]
    k.add("armR", outward(tube([*A, (0.282, -0.14, 0.28)], [0.05, 0.052, 0.054, 0.05], seg=16)), FACE, "armR", fuse=False, surface="shell")
    k.add("pauldronR", lathe(A[0] * 0.45 + A[1] * 0.55, A[1] - A[0], [(0, -0.034), (0.057, -0.034), (0.066, -0.026), (0.066, 0.026), (0.057, 0.034), (0, 0.034)], seg=26), STEEL2, "armR", fuse=False, surface="metal")
    g = Claw(k, "R", "armR", (0.262, -0.178, 0.258), (-0.2, -0.46, -1), (0.42, -0.9, 0.0), 0.122)
    # the gauntlet: an egg of steel, its open end a hard rim
    V, F = lathe((0, -1.0, 0), (0, 1, 0), [(0, 0), (0.42, 0.0), (0.7, 0.16), (0.93, 0.48), (1.03, 0.86), (1.02, 1.2), (0.93, 1.5), (0.85, 1.56), (0, 1.5)], seg=44)
    g.add("palm", (V * (1, 1, 0.8), F), STEEL)
    V, F = lathe((0, -1.0, 0), (0, 1, 0), [(0, 1.3), (1.045, 1.3), (1.075, 1.36), (1.02, 1.52), (0.95, 1.56), (0, 1.56)], seg=44)
    g.add("palmrim", (V * (1, 1, 0.8), F), STEEL2)
    g.finger("thumb", 1, [(0.44, 0.35, 0), (0.75, 0.86, 0), (0.71, 1.36, 0), (0.42, 1.76, 0), (0.02, 1.98, 0)], [0.5, 0.45, 0.37, 0.22, 0.03], STEEL, EDGE, "metal", deep=0.74)
    g.finger("blade", -1, [(0.4, 0.35, 0), (0.79, 0.85, 0), (0.83, 1.4, 0), (0.6, 1.86, 0), (0.18, 2.12, 0)], [0.55, 0.52, 0.42, 0.25, 0.03], STEEL, EDGE, "metal", deep=0.74)
    # the seam between its plates, and a few bold rivets
    S = [(x, y, 0.8 * math.sqrt(max(1.04 ** 2 - x * x, 0)) * w) for x, y, w in ((0.6, -0.42, 0.86), (0.36, -0.16, 0.97), (0.08, 0.12, 0.985), (-0.12, 0.33, 0.985))]
    g.add("seam", tube([np.array(p) + (0, 0, -0.012) for p in S], [0.022, 0.03, 0.03, 0.022], seg=6, per=4), STEEL3)
    for i, (x, y) in enumerate(((0.62, -0.05), (0.36, 0.2), (0.1, -0.22), (-0.2, 0.06), (-0.5, 0.2), (-0.36, -0.36), (0.42, -0.5))):
        rr = float(np.interp(y, [-0.84, -0.52, -0.14, 0.2], [0.7, 0.93, 1.03, 1.02]))
        z = 0.8 * math.sqrt(max(rr ** 2 - x * x, 0))
        g.add(f"rivet{i}", ell((x, y, z), (0.062, 0.062, 0.05), sub=2), RIVET)
    for i, (x, y, z) in enumerate(((0.83, 0.95, 0.325), (0.72, 1.4, 0.26), (-0.9, 0.95, 0.37), (-0.86, 1.42, 0.3), (-0.62, 1.8, 0.185))):
        g.add(f"finrivet{i}", ell((x, y, z), (0.052, 0.052, 0.04), sub=2), RIVET)


def small_claw(k):
    A = [np.array(p) * (-1, 1, 1) for p in ((0.15, -0.045, 0.262), (0.196, -0.055, 0.282), (0.21, -0.085, 0.278))]
    k.add("armL", outward(tube([*A, (-0.208, -0.1, 0.25)], [0.044, 0.04, 0.04, 0.037], seg=16)), FACE, "armL", fuse=False, surface="shell")
    k.add("pauldronL", lathe(A[0] * 0.4 + A[1] * 0.6, A[1] - A[0], [(0, -0.028), (0.045, -0.028), (0.053, -0.02), (0.053, 0.022), (0.045, 0.03), (0, 0.03)], seg=24), STEEL2, "armL", fuse=False, surface="metal")
    g = Claw(k, "L", "armL", (-0.205, -0.112, 0.208), (0.07, -0.22, -1), (0.28, -0.95, 0.1), 0.0725)
    V, F = lathe((0, -1.0, 0), (0, 1, 0), [(0, 0), (0.42, 0), (0.72, 0.18), (0.95, 0.55), (1.02, 1.0), (0.96, 1.5), (0, 1.52)], seg=36)
    g.add("palm", (V * (1, 1, 0.86), F), FACE, "shell")
    # a plate of the shell's own red over its back, bordered in steel
    for nm, c, s, col, lift in (("trim", STEEL, 1.13, STEEL, 0.0), ("cover", SHELL, 0.93, SHELL, 0.07)):
        pts = []
        for x, y in ((-0.72, -0.62), (0.72, -0.62), (0.86, 0.12), (0.42, 0.48), (-0.42, 0.48), (-0.86, 0.12)):
            x, y = x * s, (y + 0.1) * s - 0.1
            z = 0.86 * math.sqrt(max(1.06 ** 2 - x * x, 0.02))
            pts += [(x, y, z + 0.04 + lift), (x, y, z - 0.3)]
        g.add(nm, hull(pts, merge=8), col, "metal" if nm == "trim" else "shell")
    g.add("band", tuple(outward((np.asarray(lathe((0, 0.3, 0), (0, 1, 0), [(0, 0), (1.05, 0), (1.09, 0.1), (1.03, 0.24), (0, 0.24)], seg=36)[0]) * (1, 1, 0.86), lathe((0, 0.3, 0), (0, 1, 0), [(0, 0), (1.05, 0), (1.09, 0.1), (1.03, 0.24), (0, 0.24)], seg=36)[1]))), STEEL)
    g.finger("thumb", 1, [(0.44, 0.4, 0), (0.66, 0.95, 0), (0.62, 1.5, 0), (0.44, 1.95, 0), (0.2, 2.25, 0)], [0.46, 0.41, 0.32, 0.19, 0.03], DARK, EDGE, "shell", deep=0.8)
    g.finger("blade", -1, [(0.44, 0.4, 0), (0.72, 0.95, 0), (0.75, 1.55, 0), (0.58, 2.08, 0), (0.28, 2.45, 0)], [0.48, 0.44, 0.35, 0.21, 0.03], DARK, EDGE, "shell", deep=0.8)
    for i, (y, L) in enumerate(((-0.5, 0.055), (0.02, 0.042))):
        p = g.c + g.M @ np.array([-0.62 + 0.0 * i, y, 0.62]) * g.R
        k.add(f"clawspike{i}", spike(p, g.M @ np.array([-0.75, -0.7, 0.5]), L, 0.019, 90 + i), HORN, "armL", fuse=False, surface="shell")


# ---- the eyes: narrow and mean, cut by the lid ----------------------------------------------------------------------
LID = [(-1.0, -0.2), (-0.4, 0.12), (0.2, 0.42), (0.95, 0.74), (1.0, 0.1), (0.72, -0.62), (0.15, -0.96), (-0.45, -0.88), (-0.86, -0.58)]


def eye(u, v):
    c = np.tile(srgb(WHITE), (len(u), 1))
    c[((u + 0.2) / 0.36) ** 2 + ((v + 0.2) / 0.62) ** 2 < 1] = srgb(INK)
    c[((u + 0.08) / 0.13) ** 2 + ((v + 0.02) / 0.16) ** 2 < 1] = (1, 1, 1)
    return c


def pincerex(src, out):
    k = Kit(src, coat="shell")
    body(k)
    carapace(k)
    spikes(k)
    legs(k)
    great_claw(k)
    small_claw(k)
    k.build(voxel=0.006, smooth=3, band=0.006)
    n = unit(0.38, -1, 0.12)
    E = [(steady(k, (EC + n * 0.04 - (0, 0, 0.001)) * (s, 1, 1), n * (s, 1, 1), reach=0.0022), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0325, 0.0295), LID, eye, HORN, INK, rimwide=1.2))
    k.export(out)


if __name__ == "__main__":
    pincerex(*args())
