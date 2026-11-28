# Murgila, the brother of dusk (Carpathia No. 10246), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/murgila.py -- <the export's Murgila.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10246-Murgila.jpg) and its brief: a tall dark
# horse of dusk, deep bay red over the barrel and rump, plum on the neck, shoulders and long face, the legs going to
# night indigo and black hooves. Its long face is carried low and forward with a patient, heavy-lidded amber eye;
# long upright ears like a donkey's. Its mane is a great billow of dusk cloud (indigo, violet and grey, with the first
# yellow stars in it) from the poll along the crest and streaming back over the withers; its tail is a cascade of the
# same cloud down behind to the hocks. The last light glows in jagged ember cracks along its back and shoulders.
# The picture's leg in mid-stride is the rest pose here, every hoof down; the drawn sparks in the air are left out.
#
# The horse's frame (trunk, legs, hooves, head, ears, clouds, stars) is written to be shared: miezila.py, zorila.py
# and nazdravan.py take it through sibling("murgila").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, lathe, lumpy, srgb, inside, smoothstep, unit, polygon, eye_look,
                       outward, args)

# --- colours, sampled from the picture --------------------------------------------------------------------------------
BAY, PLUM, FACE, MUZZLE = "#7C2836", "#5A2846", "#4C2A44", "#38223A"
LEG, LEGLOW, HOOF = "#33264A", "#241C36", "#18141F"
CLOUD, CLOUD2, CLOUD3, GREY = "#2C2650", "#43386E", "#584C88", "#4E4C66"
STAR = "#FFF0A0"
EMBER, EMBERCORE = "#FF5A26", "#FFC14E"
EARIN = "#6E3C5C"
NOSTRIL = "#1E1220"

# --- the frame on this skeleton: body (0, 0.02, 0.6), head (0, -0.2, 0.7), legs (+-0.075, -0.22, 0.52),
# hinds (+-0.075, 0.24, 0.52), tail (0, 0.29, 0.67) --------------------------------------------------------------------
LEG_X, FORE_Y, HIND_Y = 0.08, -0.22, 0.24
TRUNK = dict(z=0.54, w=0.128, l=0.3, d=0.21, y=0.02)         # the back at 0.75, the belly at 0.33


def on_ell(c, r, d):
    """The point of an ellipsoid (centre c, radii r) along the direction d from its centre."""
    d = np.array(d, float)
    return np.array(c, float) + d / math.sqrt(((d / np.array(r, float)) ** 2).sum())


def trunk(k, t, barrel, chest, rump, name=""):
    """A deep barrel, a round chest before it and a round rump behind it: one mass from the side and from behind."""
    z, w, L, dd, y = t["z"], t["w"], t["l"], t["d"], t["y"]
    k.add(name + "barrel", ell((0, y, z), (w, L, dd)), barrel, "body")
    k.add(name + "chest", ell((0, y - L * 0.68, z + dd * 0.1), (w * 0.96, L * 0.42, dd * 0.98)), chest, "body")
    k.add(name + "rump", ell((0, y + L * 0.64, z + dd * 0.1), (w * 1.04, L * 0.44, dd * 0.97)), rump, "body")


def legs(k, x, fore, hind, top, col, r=(0.074, 0.054, 0.043, 0.046), shoulder=(0.076, 0.1, 0.17),
         thigh=(0.088, 0.13, 0.19), hock=0.06, name=""):
    """
    Legs that are no stilts: shoulders and thighs fused over their upper halves into the trunk, a forearm and a
    gaskin tapering to a knee and a hock, a short thick cannon to the fetlock.
    """
    k.add(name + "shoulder", ell((x - 0.012, fore + 0.012, top - 0.03), shoulder), col, "leg{s}", mirror=True)
    k.add(name + "fore", tube([(x, fore, top), (x + 0.002, fore - 0.006, top * 0.56), (x + 0.002, fore, top * 0.2),
                               (x + 0.002, fore - 0.004, max(0.05, r[3] + 0.002))], list(r)), col, "leg{s}", mirror=True)
    k.add(name + "thigh", ell((x - 0.008, hind + 0.02, top - 0.02), thigh), col, "hind{s}", mirror=True)
    k.add(name + "hind", tube([(x, hind + 0.01, top), (x + 0.002, hind + hock, top * 0.58),
                               (x + 0.002, hind + 0.018, top * 0.2), (x + 0.002, hind + 0.01, max(0.05, r[3] + 0.002))],
                              [r[0] * 1.06, r[1] * 0.96, r[2], r[3]]), col, "hind{s}", mirror=True)


def hooves(k, x, fore, hind, r, h, col, name=""):
    """A hoof under each leg: a short drum flaring a little to the ground, loose so its rim stays crisp."""
    for nm, y, bone in ((name + "hoof", fore - 0.004, "leg{s}"), (name + "hhoof", hind + 0.01, "hind{s}")):
        k.add(nm, lathe((x + 0.002, y - 0.006, 0.0), (0, 0, 1), [(0, 0.0), (r * 1.02, 0.0), (r * 1.04, 0.008),
                                                                 (r * 0.93, h * 0.75), (r * 0.82, h), (0, h)],
                        seg=32), col, bone, fuse=False, mirror=True, surface="shell")


def ear(k, root, tip, r0, col, bone="head", name="ear", flat=0.5):
    """A long ear standing up from the poll, flattened front to back so its cup faces forward."""
    root, tip = np.array(root, float), np.array(tip, float)
    mid = root + (tip - root) * 0.45 + np.array([0.006, -0.004, 0])
    k.add(name, blade([root, mid, tip], [r0, r0 * 0.86, r0 * 0.3], (0, 1, 0), flat), col, bone, mirror=True)


def puffs(k, name, pts, radii, cols, bone, seed, jitter=0.25, lump=0.05, squash=(1.0, 1.0, 0.88)):
    """
    Cloud: a fused ball at each point, jittered and lumpy, colours taken in turn from cols so the billows mottle,
    with a core through them so no puff floats apart from the next.
    """
    rs = np.random.RandomState(seed)
    pts = [np.array(p, float) for p in pts]
    bones = list(bone) if isinstance(bone, (list, tuple)) else [bone] * len(pts)
    # Densified: a puff between each two given, so the chain is one billowing mass and never a string of beads
    P, R, Bn = [], [], []
    for i in range(len(pts)):
        P.append(pts[i]); R.append(radii[i]); Bn.append(bones[i])
        if i + 1 < len(pts):
            P.append((pts[i] + pts[i + 1]) / 2); R.append((radii[i] + radii[i + 1]) / 2 * 0.95); Bn.append(bones[i])
    for i, (p, r) in enumerate(zip(P, R)):
        j = rs.uniform(-1, 1, 3) * r * jitter * np.array([0.6, 1, 0.8])
        s = r * rs.uniform(0.9, 1.1)
        k.add(f"{name}{i}", ell(p + j, (s * squash[0], s * squash[1], s * squash[2]), deform=lumpy(3, 2, lump),
                                rot=(0, 0, rs.uniform(0, 90))), cols[i % len(cols)], Bn[i])
        # a smaller billow riding on its flank, to one side or the other, so the outline curls
        if i % 2 == 0:
            a = rs.uniform(0, 2 * math.pi)
            off = np.array([math.cos(a) * 0.75, math.sin(a) * 0.3, abs(math.sin(a)) * 0.5]) * r
            s2 = r * rs.uniform(0.55, 0.7)
            k.add(f"{name}b{i}", ell(p + off, (s2, s2, s2 * 0.9), sub=3), cols[(i + 1) % len(cols)], Bn[i])
    core = tube(pts, [r * 0.6 for r in radii], seg=14, per=4)
    k.add(name + "core", core, cols[-1], bones[0])


STAR4 = polygon([(math.cos(a) * (1 if i % 2 == 0 else 0.34), math.sin(a) * (1 if i % 2 == 0 else 0.34))
                 for i, a in enumerate(np.linspace(math.pi / 2, math.pi / 2 + 2 * math.pi, 8, endpoint=False))])


def star(k, at, n, size, col=STAR, eps=0.004):
    """A little four-pointed star laid on the surface (a decal with corners): the first stars in the dusk."""
    k.decal(at, unit(*n), (size, size), col, up=(0, 0, 1) if abs(unit(*n)[2]) < 0.8 else (0, 1, 0), eps=eps,
            outline=STAR4, rings=4, segs=48)


def cracks(k, lines, side, width, col, core, ztop=0.5, on=None):
    """
    Ember cracks down a flank: each a polyline of (y, z) points on the side `side` (+1 or -1), painted where a point's
    (y, z) lies within width of the line, a hotter core along its middle.
    """
    def dist(P, line):
        q = P[:, 1:3]
        best = np.full(len(P), 9.0)
        for a, b in zip(line[:-1], line[1:]):
            a, b = np.array(a, float), np.array(b, float)
            e = b - a
            t = np.clip(((q - a) @ e) / (e @ e), 0, 1)
            best = np.minimum(best, np.linalg.norm(q - (a + t[:, None] * e), axis=1))
        return best
    def mask(w):
        def m(P):
            d = np.min([dist(P, ln) for ln in lines], axis=0)
            return inside(d - w, 0.0025) * inside(0.01 - side * P[:, 0], 0.004) * inside(ztop - P[:, 2], 0.01)
        return m
    k.paint(mask(width), col, on=on)
    k.paint(mask(width * 0.38), core, on=on)


# --- the eye: amber under a heavy drooping lid, patient (u runs toward the back of the head) ------------------------
def dusk_eye(skin, lid, iris="#E8922E", irisd="#A3501C", pupil="#24100A", white="#F2D8C0"):
    SK, LI, IR, ID, PU, WH = srgb(skin), srgb(lid), srgb(iris), srgb(irisd), srgb(pupil), srgb(white)
    def top(u):
        return 0.16 - 0.18 * u - 0.12 * u * u            # the lid line, lower toward the outer (back) corner
    def bottom(u):
        return -0.6 + 0.34 * u * u
    def look(u, v):
        c = np.tile(SK, (len(u), 1))
        inn = (np.abs(u) < 0.92) & (v < top(u)) & (v > bottom(u))
        c[inn] = WH
        ir = ((u + 0.04) / 0.5) ** 2 + ((v + 0.2) / 0.56) ** 2
        c[inn & (ir < 1)] = ID
        c[inn & (ir < 0.62)] = IR
        c[inn & (((u + 0.04) / 0.18) ** 2 + ((v + 0.22) / 0.27) ** 2 < 1)] = PU
        c[inn & (((u + 0.26) / 0.12) ** 2 + ((v + 0.02) / 0.12) ** 2 < 1)] = (1, 1, 1)
        c[(v > top(u) - 0.03) & (v < top(u) + 0.22) & (np.abs(u) < 0.98)] = LI
        c[(np.abs(v - bottom(u)) < 0.06) & (np.abs(u) < 0.84)] = LI
        return c
    return look


def nostrils(k, c, n, col, half=(0.012, 0.009)):
    k.decal(c, n, half, col, eps=0.003, rings=5, segs=24, mirror=True)


# ----------------------------------------------------------------------------------------------------------------------
def murgila(src, out):
    k = Kit(src, coat="fur")
    trunk(k, TRUNK, BAY, PLUM, BAY)
    legs(k, LEG_X, FORE_Y, HIND_Y, 0.5, PLUM)
    hooves(k, LEG_X, FORE_Y, HIND_Y, 0.046, 0.055, HOOF)
    # the legs going to night indigo below the belly, to black at the fetlocks; plum over the chest's foot
    k.paint(lambda P: inside(P[:, 2] - 0.36, 0.05), LEG, on=["fore", "hind", "shoulder", "thigh"])
    k.paint(lambda P: inside(P[:, 2] - 0.15, 0.03), LEGLOW, on=["fore", "hind"])
    k.paint(lambda P: inside(P[:, 2] - 0.42, 0.04) * inside(P[:, 1] + 0.05, 0.08), PLUM, on=["barrel", "chest"])

    # --- the neck reaching forward to the long face carried low ---------------------------------------------------
    k.add("neck", tube([(0, -0.18, 0.62), (0, -0.3, 0.73), (0, -0.39, 0.8), (0, -0.44, 0.84)],
                       [0.118, 0.096, 0.08, 0.072]), PLUM, "head")
    C, CR = np.array([0.0, -0.46, 0.83]), np.array([0.078, 0.09, 0.084])
    k.add("cranium", ell(C, CR), FACE, "head")
    k.add("face", ell((0, -0.525, 0.715), (0.066, 0.067, 0.14), rot=(-27, 0, 0)), FACE, "head")
    MZ = np.array([0.0, -0.585, 0.615])
    k.add("muzzle", ell(MZ, (0.058, 0.062, 0.062), rot=(-27, 0, 0)), MUZZLE, "head")
    k.add("jowl", ell((0, -0.47, 0.75), (0.066, 0.07, 0.07)), FACE, "head")
    # the long ears, standing up from the poll and a little back
    ear(k, (0.038, -0.435, 0.9), (0.078, -0.37, 1.06), 0.04, FACE, flat=0.42)
    k.decal((0.06, -0.418, 0.975), unit(0.35, -1, 0.05), (0.015, 0.05), EARIN, up=unit(0.3, 0.45, 0.85), eps=0.003,
            rings=6, segs=28, mirror=True)
    nostrils(k, MZ + np.array([0.03, -0.05, -0.012]), unit(0.45, -0.85, -0.2), NOSTRIL)
    k.decal(MZ + np.array([0.036, -0.022, -0.05]), unit(0.6, -0.6, -0.5), (0.026, 0.0045), NOSTRIL, eps=0.003,
            rings=3, segs=20, mirror=True)

    # --- the mane: a great billow of dusk cloud from the poll along the crest, streaming back over the withers ------
    crest = [(0, -0.43, 0.92), (0, -0.37, 0.92), (0, -0.3, 0.9), (0, -0.23, 0.87), (0.005, -0.16, 0.84),
             (0.015, -0.08, 0.82), (0.03, 0.0, 0.81), (0.045, 0.07, 0.8)]
    puffs(k, "mane", crest, [0.062, 0.078, 0.088, 0.094, 0.092, 0.085, 0.075, 0.06],
          [CLOUD, CLOUD2, CLOUD3, CLOUD, GREY, CLOUD2, CLOUD, CLOUD3],
          ["head"] * 4 + ["body"] * 4, seed=5, jitter=0.15)
    # billows hanging down the +X side of the neck (the picture's near side) and a few on the far side
    puffs(k, "maneside", [(0.07, -0.37, 0.84), (0.085, -0.3, 0.79), (0.095, -0.22, 0.76), (0.095, -0.14, 0.75)],
          [0.06, 0.066, 0.064, 0.055], [GREY, CLOUD2, CLOUD, GREY], "head", seed=8, jitter=0.15)
    puffs(k, "manefar", [(-0.065, -0.34, 0.85), (-0.08, -0.26, 0.81), (-0.08, -0.17, 0.78)],
          [0.055, 0.06, 0.054], [CLOUD2, GREY, CLOUD], "head", seed=9, jitter=0.15)
    k.add("forelock", ell((0.008, -0.47, 0.905), (0.048, 0.044, 0.038), deform=lumpy(3, 2, 0.05)), CLOUD2, "head")

    # --- the tail: a cascade of dusk cloud from the croup down behind to the hocks, swept toward +X -----------------
    tp = [(0, 0.31, 0.68), (0.015, 0.39, 0.68), (0.04, 0.46, 0.62), (0.07, 0.51, 0.52), (0.09, 0.53, 0.41),
          (0.1, 0.52, 0.3), (0.1, 0.49, 0.2), (0.09, 0.46, 0.13)]
    puffs(k, "tail", tp, [0.05, 0.072, 0.088, 0.096, 0.1, 0.095, 0.085, 0.07],
          [CLOUD, CLOUD2, GREY, CLOUD, CLOUD3, CLOUD2, GREY, CLOUD], "tail", seed=12)
    puffs(k, "tailside", [(0.13, 0.49, 0.5), (0.15, 0.47, 0.36), (0.035, 0.56, 0.36), (0.02, 0.53, 0.22),
                          (0.15, 0.45, 0.22)],
          [0.06, 0.06, 0.065, 0.058, 0.05], [GREY, CLOUD2, CLOUD, CLOUD3, GREY], "tail", seed=13)

    # --- ember cracks of the last light along the back and the shoulders, more on the +X side -------------------
    # jagged, of uneven length and lean, forking here and there (even, level zigzags read as stripes)
    near = [[(-0.27, 0.8), (-0.25, 0.75), (-0.275, 0.72), (-0.255, 0.66)],
            [(-0.15, 0.77), (-0.17, 0.72), (-0.13, 0.69), (-0.155, 0.63), (-0.12, 0.58)],
            [(-0.13, 0.69), (-0.09, 0.67)],
            [(-0.02, 0.755), (0.0, 0.73), (-0.03, 0.7)],
            [(0.06, 0.75), (0.1, 0.71), (0.075, 0.68), (0.11, 0.63)],
            [(0.075, 0.68), (0.04, 0.65)],
            [(0.2, 0.755), (0.215, 0.72), (0.19, 0.69), (0.205, 0.66)]]
    far = [[(-0.21, 0.78), (-0.19, 0.73), (-0.215, 0.69)], [(-0.04, 0.75), (-0.01, 0.71), (-0.04, 0.68), (-0.02, 0.63)],
           [(0.13, 0.75), (0.15, 0.72), (0.12, 0.69)]]
    cracks(k, near, 1, 0.011, EMBER, EMBERCORE, ztop=0.58, on=["barrel", "chest", "rump", "neck", "shoulder", "thigh"])
    cracks(k, far, -1, 0.011, EMBER, EMBERCORE, ztop=0.6, on=["barrel", "chest", "rump", "neck", "shoulder", "thigh"])

    # --- the first stars caught in the mane and the tail ---------------------------------------------------------
    for i, (c, r, d, s) in enumerate((((0, -0.3, 0.9), 0.088, (0.6, -0.3, 0.75), 0.016),
                                      ((0.005, -0.16, 0.84), 0.092, (0.7, 0.1, 0.7), 0.015),
                                      ((0.03, 0.0, 0.81), 0.075, (0.6, 0.2, 0.8), 0.014),
                                      ((0.07, 0.51, 0.52), 0.096, (0.8, 0.3, 0.3), 0.016),
                                      ((0.1, 0.52, 0.3), 0.095, (0.7, 0.6, -0.1), 0.015),
                                      ((0.04, 0.46, 0.62), 0.088, (-0.3, 0.8, 0.5), 0.015),
                                      ((0.09, 0.53, 0.41), 0.1, (-0.6, 0.7, 0.1), 0.014))):
        star(k, on_ell(c, (r, r, r * 0.88), unit(*d)), d, s)

    k.build(voxel=0.0078, smooth=4, band=0.01)

    # --- the eyes: patient amber under heavy drooping lids, on the head's sides -----------------------------------
    look = dusk_eye(FACE, "#2A1426")
    de = unit(0.8, -0.5, 0.25)
    E = on_ell(np.array([0, -0.484, 0.79]), (0.074, 0.082, 0.078), de)
    def eyes(state):
        k.decal(E, de, (0.041, 0.032), eye_look(state, look, srgb(FACE), srgb("#2A1426"), line=0.16),
                up=unit(0, 0.3, 1), eps=0.0045, rings=20, segs=56, mirror=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    murgila(*args())
