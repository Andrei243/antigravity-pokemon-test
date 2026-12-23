# Felinelle (No. 2301 of our own, grown from Delcatty) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/felinelle.py -- <the export's Felinelle.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2301-Felinelle.jpg): Delcatty with its two colours changed about: a
# long sleek cat all in lilac, the cream gone to its feet, its belly and a great ruff that stands round the neck and falls
# to a point between the forelegs. The purple cap has drawn up into two tall ears tipped with cream, the tail has parted
# in two and each half ends in a plume, and on its brow it carries a crescent moon that gives its own light. The frame of
# trunk, legs and head is the cats' and foxes' of this wave (naiadeon.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, smoothstep, tri, unit, on_ell, spline, outward, sibling, args

fam = sibling("naiadeon")
Bird = sibling("glacirune").Bird
lick, lay, cutout = sibling("kirinine").lick, sibling("pyreon").lay, sibling("totemsight").cutout

LILAC, LILAC_DARK, LILAC_LIGHT, LINING = "#CFB8CF", "#AC91AF", "#DFCEDF", "#A287A9"
CREAM, CREAM_LIGHT, CREAM_DARK, HEART = "#F1E6CB", "#FBF4E2", "#DCC9AC", "#C2A8C6"
MOON, NOSE, INK = "#FFFBE2", "#8D6E92", "#2C2138"
IRIS, IRIS_LOW, PUPIL = "#8494C6", "#EFC3CB", "#33304F"

CAT = fam.Frame(leg_x=0.054, fore_y=-0.1, hind_y=0.132, back=0.388, belly=0.205, girth=0.073, head=(0, -0.178, 0.507), size=0.9, stout=0.78, snout=(0.72, 0.84, 0.84))
FRONT = np.array([0.52, -0.85, 0.12])                                             # the way to the game's front camera


def skull(u, v, lift=0.0):
    """The brow's surface: u to the right of the middle and v up from the skull's middle, in radians."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    d = np.stack([np.sin(u) * np.cos(v), -np.cos(u) * np.cos(v), np.sin(v)], -1)
    p = d / np.sqrt(((d / CAT.HR) ** 2).sum(-1, keepdims=True)); n = p / CAT.HR ** 2; n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return CAT.H + p + n * np.asarray(lift, float)[..., None]


def crescent(c, R, turn, fat=0.8, off=0.36, m=15):
    """The outline of a moon: a disc of R less a disc of fat R moved off it by off R toward turn degrees."""
    t = math.radians(turn); r, e = fat * R, off * R
    a = math.acos((R * R + e * e - r * r) / (2 * R * e)); g = math.acos((r * r + e * e - R * R) / (2 * r * e))
    outer = [(R * math.cos(q), R * math.sin(q)) for q in np.linspace(a, 2 * math.pi - a, 2 * m)]
    inner = [(e + r * math.cos(q), r * math.sin(q)) for q in np.linspace(math.pi + g, math.pi - g, m)][1:-1]
    return [(c[0] + x * math.cos(t) - y * math.sin(t), c[1] + x * math.sin(t) + y * math.cos(t)) for x, y in outer + inner]


def add_coat(k):
    f = CAT
    fam.add_trunk(k, f, LILAC)
    k.add("back", tube([(0, -0.06, 0.332), (0, 0.03, 0.334), (0, 0.11, 0.332), (0, 0.15, 0.318)], [0.056, 0.054, 0.058, 0.056], seg=20), LILAC, "body")      # one clean line from withers to croup
    fam.add_paws(k, f, LILAC, CREAM, claws=False)
    fam.add_head(k, f, LILAC)
    # cream under the belly, cream feet whose edge climbs the legs in points
    k.paint(lambda P: inside(P[:, 2] - f.belly - 0.02 - 0.012 * np.sin(P[:, 1] * 24), 0.004) * inside(np.abs(P[:, 0]) - 0.05, 0.006) * inside(np.abs(P[:, 1] - 0.02) - 0.085, 0.006), CREAM, on=["chest", "middle", "rump"])
    def feet(P):
        a = np.arctan2(np.abs(P[:, 0]) - f.leg_x, -(P[:, 1] - np.where(P[:, 1] < 0.02, f.fore_y, f.hind_y + 0.02)))
        return inside(P[:, 2] - 0.096 - 0.017 * tri(a / (2 * math.pi) * 5), 0.004)
    k.paint(feet, CREAM, on=["leg", "hind", "paw", "hpaw", "thigh", "shoulder"])
    k.paint(lambda P: 0.4 * smoothstep(f.back - 0.05, f.back + 0.015, P[:, 2]) * (P[:, 1] > -0.05), LILAC_LIGHT, on=["chest", "middle", "rump"])
    # the brow deepens round the moon, which is laid on it
    m = skull(0.0, 0.76)
    k.paint(lambda P: 0.75 * (1 - smoothstep(0.03, 0.062, np.linalg.norm(P - m, axis=1))), LILAC_DARK, on=["head"])
    k.paint(lambda P: 0.55 * inside(np.hypot((np.abs(P[:, 0]) - 0.043) / 0.03, (P[:, 2] - f.H[2] + 0.004) / 0.024) - 1, 0.3) * (P[:, 1] < -0.22), LILAC_DARK, on=["head", "muzzle", "cheek"])


def add_ears(k):
    """Tall ears that lean out from the crown, hollow in front, a tuft in each and a brush of cream at the tip."""
    f = CAT
    E = [f.at(0.045, 0.022, 0.046), f.at(0.071, 0.026, 0.098), f.at(0.098, 0.03, 0.15), f.at(0.12, 0.034, 0.196), f.at(0.132, 0.036, 0.222)]
    ax = unit(0.42, -0.9, 0.05)
    k.add("ear", outward(blade(E, [0.035, 0.0465, 0.037, 0.0195, 0.004], ax, 0.4)), LILAC, "ear{s}", fuse=False, mirror=True)
    side = unit(*np.cross(ax, unit(*(E[3] - E[0]))))
    L = [p + ax * d for p, d in zip(E, (0.0095, 0.0135, 0.0105, 0.004, 0.0))]
    k.add("earhollow", outward(blade(L[:4], [0.024, 0.034, 0.0245, 0.003], ax, 0.32)), LINING, "ear{s}", fuse=False, mirror=True)
    for i, (t, x, L_, r) in enumerate(((0.0, -0.014, 0.062, 0.0125), (0.0, 0.002, 0.082, 0.014), (0.0, 0.017, 0.06, 0.012))):
        o = E[0] + ax * 0.012 + side * x + (E[1] - E[0]) * 0.2; d = unit(*(unit(*(E[2] - E[0])) + side * x * 14))
        k.add(f"eartuft{i}", lick([o, o + d * L_ * 0.35 + ax * 0.007, o + d * L_ * 0.7 + ax * 0.006, o + d * L_], [r * 0.7, r, r * 0.7, 0.0012], ax, 0.6), CREAM, "ear{s}", fuse=False, mirror=True)
    d = unit(*(E[4] - E[2])); o = E[2] + (E[3] - E[2]) * 0.42
    for i, (x, L_, r) in enumerate(((-0.0145, 0.046, 0.0115), (0.0, 0.092, 0.0195), (0.0145, 0.05, 0.0115))):
        b = o + side * x + d * (0.0 if i == 1 else 0.004); e = unit(*(d + side * x * 9))
        k.add(f"eartip{i}", lick([b - d * 0.006, b + e * L_ * 0.3, b + e * L_ * 0.7, b + e * L_], [r * 0.6, r, r * 0.66, 0.0012], ax, 0.78), CREAM, "ear{s}", fuse=False, mirror=True)


RC, RR = np.array([0, -0.128, 0.372]), np.array([0.112, 0.098, 0.112])


def add_ruff(k):
    k.add("ruff", ell(RC, RR, rot=(16, 0, 0)), CREAM, "ruff")
    k.add("bib", ell((0, -0.178, 0.312), (0.074, 0.06, 0.098)), CREAM, "ruff")
    k.add("collar", ell((0, -0.112, 0.442), (0.093, 0.082, 0.052)), CREAM, "ruff")
    rs = np.random.RandomState(2301); n = 0
    # rows from the hem up, each over the one below: every lock leaves the neck, falls, and flicks at its end
    for r, (el, count, L, w) in enumerate(((-36, 14, 0.105, 0.027), (-10, 15, 0.115, 0.029), (16, 15, 0.115, 0.029), (42, 13, 0.1, 0.027))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (r % 2) + rs.uniform(-0.14, 0.14)) / count; e = math.radians(el); front = math.cos(a)
            if (r == 0 and front < -0.2) or (r == 3 and front > 0.35):
                continue
            p, nr = on_ell(RC, RR, (math.sin(a) * math.cos(e), -front * math.cos(e), math.sin(e)))
            t = np.array([math.sin(a) * 0.5, -front * 0.1 + 0.5 * (front < 0), -1.0]); q = rs.rand()
            lay(k, f"ruff{n}", p, nr, t, L * rs.uniform(0.86, 1.18), w * rs.uniform(0.9, 1.12), CREAM_LIGHT if q < 0.3 else CREAM if q < 0.86 else CREAM_DARK, "ruff", flick=0.27 if r < 3 else 0.2, sway=rs.uniform(-0.13, 0.13)); n += 1
    # the breast: long locks that meet in a point between the forelegs
    for i, (x, z, L, c) in enumerate(((0.0, 0.262, 0.1, CREAM), (0.032, 0.272, 0.09, CREAM_DARK), (0.06, 0.298, 0.085, CREAM), (0.0, 0.328, 0.115, CREAM_LIGHT), (0.036, 0.342, 0.11, CREAM), (0.068, 0.358, 0.1, CREAM_LIGHT), (0.022, 0.405, 0.115, CREAM_LIGHT), (0.056, 0.42, 0.11, CREAM))):
        y = -0.178 - 0.062 * math.sqrt(max(1 - (x / 0.092) ** 2 - ((z - 0.318) / 0.135) ** 2, 0.02))
        for s in ((1, -1) if x else (1,)):
            lay(k, f"bib{i}{'R' if s > 0 else 'L'}", (x * s, y, z), (x * s * 7, -1, 0.05), (-0.22 * s * (x > 0) * (z < 0.31), 0.12, -1), L, 0.03, c, "ruff", flick=0.09, sway=0.06 * s)
    # tufts that stand off the shoulders and the nape
    for i, (p, d, L) in enumerate((((0.092, -0.11, 0.43), (0.9, 0.25, 0.1), 0.075), ((0.1, -0.1, 0.375), (0.85, 0.35, -0.5), 0.08), ((0.055, -0.052, 0.46), (0.5, 0.85, 0.15), 0.075))):
        lay(k, f"flick{i}", p, (d[0] * 0.3, d[1] * 0.3, 1), d, L, 0.027, CREAM_LIGHT if i % 2 else CREAM, "ruff", flick=0.2, mirror=True)


STEM = [(0.0, 0.165, 0.352), (0.012, 0.212, 0.29), (0.04, 0.25, 0.226), (0.082, 0.262, 0.196)]
TAILS = [([(0.082, 0.262, 0.196), (0.142, 0.25, 0.208), (0.186, 0.23, 0.262), (0.194, 0.218, 0.33)], unit(-0.02, -0.03, 1), 0.285, 0.27), ([(0.05, 0.256, 0.213), (0.072, 0.29, 0.216), (0.078, 0.306, 0.262), (0.066, 0.306, 0.33)], unit(-0.16, 0.05, 1), 0.27, -0.16)]


def add_tails(k):
    k.add("stem", tube(STEM, [0.03, 0.022, 0.0185, 0.0165], seg=14), LILAC, "tail")
    for j, (P, d, L, lean) in enumerate(TAILS):
        k.add(f"branch{j}", tube(P, [0.016, 0.0145, 0.0145, 0.0155], seg=12), LILAC, "tail")
        n = unit(*(FRONT - d * (FRONT @ d))); s = np.cross(d, n); s = s * np.sign(s[0]); o = np.array(P[-1]) - d * 0.012
        bow = lambda t: o + d * L * t + s * L * lean * t ** 2.6
        # the plume: a full cream blade, a lilac heart on both its faces, and points that break its edge
        k.add(f"plume{j}", lick([bow(t) for t in (0, 0.18, 0.42, 0.66, 0.85, 1.0)], [0.0145, 0.034, 0.0455, 0.036, 0.0185, 0.0015], n, 0.52), CREAM, "tail", fuse=False)
        for q, r0, L1 in ((0.0, 0.0275, 0.74), (0.62, 0.0155, 0.58), (-0.62, 0.0155, 0.52)):
            H_ = [bow(t * L1) + s * q * 0.029 * math.sin(math.pi * min(t, 0.75) / 1.5) for t in (0, 0.3, 0.65, 1.0)]
            k.add(f"heart{j}{q}", lick(H_, [0.0165 * (1 if q == 0 else 0.6), r0, r0 * 0.8, 0.0015], n, 1.18 if q == 0 else 1.6), HEART, "tail", fuse=False)
        for i, (t, side, l) in enumerate(((0.12, 1, 0.075), (0.28, 1, 0.09), (0.46, 1, 0.095), (0.64, 1, 0.08), (0.16, -1, 0.08), (0.34, -1, 0.09), (0.52, -1, 0.09), (0.7, -1, 0.07))):
            w = np.interp(t, [0, 0.18, 0.42, 0.66, 0.85, 1], [0.0145, 0.034, 0.0455, 0.036, 0.0185, 0.0015]); b = bow(t) + s * side * w * 0.62; e = unit(*(d + s * (side * 0.42 + lean * 0.8 * t)))
            k.add(f"barb{j}{i}", lick([b - e * l * 0.12, b + e * l * 0.3, b + e * l * 0.68, b + e * l + s * side * l * 0.12], [0.0105, 0.0165, 0.0105, 0.0012], n, 0.7), (CREAM, CREAM_LIGHT, CREAM_DARK)[i % 3], "tail", fuse=False)


def add_face(k):
    f = CAT
    k.add("moon", cutout(skull, crescent((0.0, 0.76), 0.4, 62, fat=0.78, off=0.42), 0.0056, sunk=0.012, fine=0.09), MOON, "head", fuse=False, glow=MOON)
    for s in (1, -1):
        k.add(f"browdot{s}", cutout(skull, [(s * 0.36 + 0.09 * math.cos(q) + s * 0.03 * math.sin(q), 0.38 + 0.06 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.0032, sunk=0.008, fine=0.09), CREAM_LIGHT, "head", fuse=False)
    k.add("nose", outward(ell(f.at(0, -0.1475, -0.018), (0.0115, 0.008, 0.0075), sub=3)), NOSE, "head", fuse=False)
    # two strokes of cream on each cheek
    for i, (y, z, a, b) in enumerate(((-0.052, -0.026, 0.036, 0.0062), (-0.046, -0.046, 0.027, 0.0056))):
        k.decal(f.at(0.094, y, z), unit(1, -0.5, -0.1), (a, b), CREAM_LIGHT, up=(0, 0.42, 1), eps=0.0028, rings=6, segs=40, mirror=True)
    k.decal(f.at(0.024, -0.138, -0.046), unit(0.55, -0.85, -0.1), (0.0225, 0.0026), INK, up=(-0.06, 0, 1), eps=0.0025, rings=5, segs=32, mirror=True)
    k.decal(f.at(0, -0.15, -0.036), (0, -1, 0), (0.0023, 0.0085), INK, eps=0.0025, rings=5, segs=20)


def look(u, v):
    c = np.tile(srgb(IRIS), (len(u), 1)); low = srgb(IRIS_LOW)
    k = smoothstep(0.1, -0.5, v + 0.12 * u)[:, None]
    c = c * (1 - k) + low * k
    c[v > 0.52 + 0.2 * u] = srgb("#5C6796")
    c[np.hypot((u + 0.04) / 0.24, (v - 0.0) / 0.72) < 1] = srgb(PUPIL)
    c[np.hypot((u + 0.26) / 0.16, (v - 0.3) / 0.2) < 1] = (1, 1, 1)
    return c


def felinelle(src, out):
    k = Kit(src, coat="fur")
    add_coat(k)
    add_ears(k)
    add_ruff(k)
    add_tails(k)
    add_face(k)
    k.build(voxel=0.0062, smooth=4, band=0.005, wband=0.04)
    fam.family_eyes(k, CAT, look, LILAC, INK, half=(0.0345, 0.0265), d=(0.56, -0.82, 0.06), rimwide=1.2, line=0.17)
    k.export(out)


if __name__ == "__main__":
    felinelle(*args())
