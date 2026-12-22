# Sandspire (No. 2028 of our own, grown from Sandslash) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sandspire.py -- <the export's Sandspire.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2028-Sandspire.jpg): Sandslash turned to stone and hunched on its
# knuckles: a dozen great spines of banded sandstone in place of its quills, tallest over the shoulders and dwindling to
# the tail, a boss of the same rock on each shoulder, a low head carried forward under a heavy helm of brown rock with a
# jaw of grey rock below and an ember of an eye between, forearms thicker than its thighs with a spur of rock at each
# elbow and one great dark pick and a thumb on each hand, thick bent legs, and a short tail roofed in banded plates.
# Every spine is a stack of flat-faced slices, one a band, cut through one tapering stone, so its bands are the rock's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, axes, srgb, inside, unit, eye_look, polygon, on_ell, outward, args

SAND, PALE, SHADE = "#BE9663", "#D3B68C", "#A07C50"
BAND, RUST, STONE = "#6F4A36", "#A9653F", "#C49B66"
HELM, HELM_DARK, HELM_LIGHT, JAW, SPUR = "#826F5E", "#6F5D4E", "#8F7C69", "#86796B", "#77685A"
PICK, INK, EMBER = "#4F4A44", "#1E130E", "#E0702A"


def banded(k, name, root, d, length, w, cuts, bone, seed, flat=0.8, profile=None, tilt=0.12, face=None, bend=0.0, mirror=False):
    """
    A stone in slices: a prism of seven uneven corners w wide at its root, tapering along d by profile(t), cut across at
    each of cuts [(where along it a slice ends, its colour)...], every cut a little slanted, so that its layers show as
    the rock's own. flat: its depth over its width; face: the way its broad side looks; bend: its tip set back.
    """
    rs = np.random.RandomState(seed)
    root = np.array(root, float); d = unit(*d)
    if face is None:
        A, B = axes(d)
    else:
        B = np.array(face, float); B = B - d * np.dot(B, d); B /= np.linalg.norm(B)
        A = np.cross(B, d)
    n = 7
    th = (np.arange(n) + rs.uniform(-0.28, 0.28, n)) * 2 * math.pi / n
    far = rs.uniform(0.84, 1.08, n)
    profile = profile or (lambda t: (1 - t) ** 0.85 * 0.88 + 0.23)
    slant, turn = tilt * w / length, rs.uniform(0, 2 * math.pi)
    def ring(t):
        out_ = []
        for q, f in zip(th, far):
            tt = min(max(t + (slant * math.cos(q - turn) if 0.001 < t < 0.999 else (0.45 * w * profile(1) / length * math.cos(q - turn) if t > 0.5 else 0)), 0), 1.06)
            r = w * f * profile(min(tt, 1))
            out_.append(root + d * length * tt + A * r * math.cos(q) + B * r * flat * math.sin(q) + np.array([0, bend * tt * tt, 0]))
        return out_
    last = 0.0
    for i, (t, colour) in enumerate(cuts):
        k.add(f"{name}_{i}", hull(ring(last) + ring(t), merge=1.0), colour, bone, fuse=False, mirror=mirror, surface="shell")
        last = t


def rock(points):
    return hull(points, merge=8.0)


def pick(pts, radii, flat=0.72):
    """A pick of dark horn: a curved spike, deeper than it is wide, its point drawn out."""
    return outward(blade(pts, radii, (1.0, 0.15, 0), flat))


HC, HR = np.array([0, -0.285, 0.45]), np.array([0.108, 0.11, 0.085])


def sandspire(src, out):
    k = Kit(src, coat="shell")

    # --- the body: a hump of a back, highest over the shoulders, the chest hung low and forward ------------------------------
    k.add("hips", ell((0, 0.09, 0.26), (0.135, 0.13, 0.125)), SAND, "body")
    k.add("trunk", ell((0, 0.0, 0.355), (0.155, 0.19, 0.15), rot=(24, 0, 0)), SAND, "body")
    k.add("hump", ell((0, -0.06, 0.44), (0.155, 0.13, 0.11)), SAND, "body")
    k.add("chest", ell((0, -0.13, 0.36), (0.13, 0.1, 0.105)), SAND, "body")
    k.add("neck", tube([(0, -0.1, 0.44), (0, -0.19, 0.45), (0, -0.26, 0.45)], [0.105, 0.095, 0.085]), SAND, "head")
    # the pale front: throat, chest and belly
    def pale(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        return inside((np.sqrt((x / 0.105) ** 2 + ((z - 0.31) / 0.135) ** 2) - 1) * 0.1, 0.006) * (y < -0.02)
    k.paint(pale, PALE, on=["trunk", "chest", "hips", "neck"])

    # --- the head: low and forward, a skull that fills its helm of rock -----------------------------------------------------
    k.add("head", ell(HC, HR), SAND, "head")
    k.add("snout", ell((0, -0.375, 0.43), (0.068, 0.058, 0.048), rot=(10, 0, 0)), SAND, "head")
    rs = np.random.RandomState(3)
    # the brow: a long lip over the eyes, jutting past the snout; the crown over it; the nape's slab, broken off behind
    lip = [(x, y, z + dz) for x, y, z in ((0.0, -0.43, 0.468), (0.055, -0.425, 0.472), (0.1, -0.375, 0.478), (0.124, -0.3, 0.488)) for dz in (0, 0.036)]
    lip += [(-x, y + 0.004, z + 0.002) for x, y, z in lip if x > 0] + [(0.09, -0.27, 0.535), (-0.09, -0.27, 0.537), (0.05, -0.38, 0.532), (-0.045, -0.385, 0.53)]
    k.add("helmlip", rock(lip), HELM, "head", fuse=False, surface="shell")
    crown = [(0.06, -0.37, 0.52), (-0.055, -0.375, 0.522), (0.112, -0.3, 0.52), (-0.114, -0.295, 0.518), (0.075, -0.32, 0.562), (-0.07, -0.325, 0.564),
             (0.035, -0.25, 0.612), (-0.045, -0.245, 0.608), (0.1, -0.22, 0.59), (-0.098, -0.215, 0.592), (0.135, -0.215, 0.515), (-0.134, -0.21, 0.518),
             (0.05, -0.165, 0.606), (-0.04, -0.16, 0.61), (0.1, -0.2, 0.46), (-0.1, -0.2, 0.46)]
    k.add("helmcrown", rock(crown), HELM_LIGHT, "head", fuse=False, surface="shell")
    for i, (x0, x1, y0, y1, top, col) in enumerate(((0.05, 0.145, -0.27, -0.15, 0.6, HELM), (-0.145, -0.06, -0.265, -0.145, 0.594, HELM_DARK), (-0.035, 0.06, -0.3, -0.185, 0.632, HELM))):
        pts = [(x0, y0, top - 0.035), (x1, y0 + 0.02, top - 0.05), (x0 + 0.012, y1, top - 0.02), (x1 - 0.01, y1 + 0.012, top - 0.045),
               ((x0 + x1) / 2, (y0 + y1) / 2 + 0.01, top), (x0 + 0.02, y0 + 0.03, top - 0.006), (x1 - 0.028, y1 - 0.03, top - 0.012),
               (x0, y1 - 0.02, top - 0.085), (x1, y1 - 0.02, top - 0.09), (x0, y0, top - 0.075), (x1, y0 + 0.02, top - 0.08)]
        k.add(f"helmslab{i}", rock(pts), col, "head", fuse=False, surface="shell")
    # the jaw: grey rock round the chin, its upper edge broken, a point rising at each side
    k.add("jawfront", rock([(s * x, y, z) for s in (1, -1) for x, y, z in ((0.03, -0.437, 0.413), (0.066, -0.41, 0.41), (0.056, -0.428, 0.372), (0.03, -0.42, 0.352),
                                                                       (0.07, -0.36, 0.365), (0.07, -0.36, 0.41), (0.05, -0.34, 0.35))]), JAW, "head", fuse=False, surface="shell")
    k.add("jawside", rock([(0.058, -0.415, 0.408), (0.075, -0.385, 0.432), (0.092, -0.345, 0.415), (0.118, -0.29, 0.448), (0.124, -0.26, 0.44), (0.115, -0.265, 0.395),
                           (0.088, -0.325, 0.36), (0.06, -0.39, 0.362), (0.05, -0.36, 0.37), (0.06, -0.27, 0.39)]), JAW, "head", fuse=False, mirror=True, surface="shell")

    # --- the arms: upper arms fused in the shoulder, forearms like clubs, a spur at the elbow, a pick and a thumb ------------------
    k.add("upper", tube([(0.13, -0.08, 0.44), (0.19, -0.095, 0.38), (0.225, -0.11, 0.315)], [0.085, 0.072, 0.066]), SAND, "arm{s}", mirror=True)
    k.add("fore", tube([(0.232, -0.1, 0.32), (0.235, -0.165, 0.275), (0.222, -0.235, 0.232)], [0.07, 0.08, 0.074]), SAND, "arm{s}", mirror=True)
    k.add("fist", ell((0.212, -0.262, 0.212), (0.07, 0.056, 0.056)), SAND, "arm{s}", mirror=True)
    k.add("spur", rock([(0.262, -0.19, 0.235), (0.29, -0.17, 0.3), (0.3, -0.11, 0.27), (0.27, -0.11, 0.24), (0.262, -0.09, 0.345), (0.302, -0.075, 0.33), (0.286, -0.075, 0.385),
                        (0.3, -0.03, 0.455), (0.232, -0.15, 0.31), (0.295, -0.05, 0.345)]), SPUR, "arm{s}", fuse=False, mirror=True, surface="shell")
    k.add("spurplate", rock([(0.268, -0.245, 0.215), (0.294, -0.225, 0.25), (0.302, -0.17, 0.268), (0.285, -0.15, 0.29), (0.286, -0.17, 0.225), (0.25, -0.2, 0.2), (0.27, -0.235, 0.26)]),
          HELM_DARK, "arm{s}", fuse=False, mirror=True, surface="shell")
    k.add("pick", pick([(0.236, -0.268, 0.222), (0.244, -0.322, 0.176), (0.236, -0.345, 0.105), (0.214, -0.332, 0.045), (0.186, -0.305, 0.006)],
                       [0.05, 0.05, 0.04, 0.024, 0.003]), PICK, "arm{s}", fuse=False, mirror=True, surface="shell")
    k.add("thumb", pick([(0.168, -0.275, 0.205), (0.158, -0.312, 0.17), (0.15, -0.312, 0.125), (0.144, -0.295, 0.09)], [0.03, 0.029, 0.019, 0.002]), PICK, "arm{s}",
          fuse=False, mirror=True, surface="shell")

    # --- the legs: thick, bent and set wide, three claws a foot -------------------------------------------------------------------
    k.add("thigh", ell((0.128, 0.075, 0.2), (0.088, 0.11, 0.12), rot=(-14, 0, 0)), SAND, "leg{s}", mirror=True)
    k.add("knee", ell((0.142, 0.01, 0.15), (0.062, 0.062, 0.06)), SAND, "leg{s}", mirror=True)
    k.add("shin", tube([(0.145, 0.055, 0.14), (0.15, 0.065, 0.08), (0.15, 0.045, 0.05)], [0.066, 0.06, 0.055]), SAND, "leg{s}", mirror=True)
    k.add("foot", ell((0.152, 0.0, 0.036), (0.068, 0.085, 0.037)), SAND, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.042, 0.0, 0.042)):
        y = -0.066 + abs(dx) * 0.35
        k.add(f"claw{i}", outward(blade([(0.152 + dx, y, 0.034), (0.152 + dx * 1.15, y - 0.03, 0.032), (0.152 + dx * 1.25, y - 0.056, 0.006)], [0.025, 0.021, 0.004],
                                        (1, 0, 0), 0.8)), PICK, "leg{s}", fuse=False, mirror=True, surface="shell")
    # a few darker scales on the thigh's outer side
    for i, (y, z, w, h) in enumerate(((0.045, 0.225, 0.024, 0.022), (0.092, 0.24, 0.02, 0.021), (0.07, 0.185, 0.023, 0.018), (0.115, 0.195, 0.018, 0.018), (0.035, 0.18, 0.013, 0.015))):
        c, n = on_ell((0.128, 0.075, 0.2), (0.088, 0.11, 0.12), (1.0, (y - 0.075) / 0.11 * 1.75, (z - 0.2) / 0.12 * 1.7))
        k.decal(c, n, (w, h), SHADE, eps=0.003, rings=5, segs=30, mirror=True, outline=polygon([(0.95, 0.2), (0.3, 1.0), (-0.75, 0.7), (-1.0, -0.2), (-0.35, -0.95), (0.7, -0.75)]))

    # --- the ridge of sandstone: (root, way, length, width, bands from the root up) -------------------------------------------------
    S, D, R = STONE, BAND, RUST
    tall = [(0.1, D), (0.2, S), (0.34, D), (0.4, S), (0.52, D), (0.57, S), (0.61, R), (1.0, S)]
    mid = [(0.24, D), (0.36, S), (0.5, D), (0.56, S), (0.64, R), (1.0, S)]
    warm = [(0.3, D), (0.42, R), (0.52, S), (0.66, R), (1.0, S)]
    small = [(0.4, D), (0.55, S), (0.7, R), (1.0, S)]
    for i, (root, d, L, w, cuts) in enumerate((
            ((0.02, -0.02, 0.475), (0.1, 0.26, 1), 0.36, 0.1, tall), ((-0.095, -0.055, 0.475), (-0.22, 0.12, 1), 0.265, 0.075, mid),
            ((0.096, -0.095, 0.48), (0.24, 0.02, 1), 0.19, 0.062, small), ((0.105, 0.045, 0.44), (0.46, 0.55, 1), 0.285, 0.086, warm),
            ((-0.145, 0.0, 0.44), (-0.55, 0.3, 1), 0.175, 0.052, warm), ((-0.075, 0.07, 0.43), (-0.3, 0.68, 1), 0.26, 0.076, mid),
            ((0.025, 0.115, 0.4), (0.08, 0.85, 0.85), 0.2, 0.066, warm), ((0.115, 0.135, 0.345), (0.45, 0.95, 0.72), 0.17, 0.052, small),
            ((-0.11, 0.14, 0.33), (-0.45, 1.0, 0.65), 0.155, 0.05, small), ((-0.015, 0.185, 0.315), (-0.05, 1.0, 0.5), 0.12, 0.045, small),
            ((0.0, -0.12, 0.5), (0.0, -0.1, 1), 0.08, 0.05, [(0.5, SHADE), (1.0, S)]))):
        banded(k, f"spine{i}", root, d, L, w, cuts, "body", seed=11 + i, bend=0.03 * L / 0.3)

    # a boss of the same rock on each shoulder, its layers slanting
    dome = lambda t: 0.62 + 0.38 * math.sin(math.pi * min(t * 1.05 + 0.08, 1.0)) - 0.16 * t
    banded(k, "boss", (0.184, -0.108, 0.365), (0.14, 0.1, 1), 0.2, 0.104, [(0.18, R), (0.4, D), (0.5, S), (0.68, R), (0.82, D), (1.0, R)], "arm{s}", seed=5, flat=0.62,
           profile=dome, face=(1, -0.35, 0), tilt=0.5, mirror=True)
    # broken plates of the back showing between the spines and the flank
    for i, (c, s) in enumerate((((0.142, 0.06, 0.38), 0.05), ((0.135, 0.15, 0.3), 0.042), ((0.06, 0.2, 0.28), 0.04))):
        c = np.array(c); rr = np.random.RandomState(40 + i)
        for m in (1, -1):
            pts = [c * (m, 1, 1) + rr.uniform(0.75, 1.05) * s * np.array([m * a, b, e]) for a, b, e in
                   ((1, 0, 0), (0.5, 0.8, -0.5), (0.5, -0.8, -0.3), (0.4, 0.6, 0.8), (0.3, -0.7, 0.8), (-0.6, 0.5, 0.6), (-0.6, -0.5, 0.6), (0.6, 0.1, -1.0), (0, 0, 1.0))]
            k.add(f"plate{i}{'R' if m > 0 else 'L'}", rock(pts), (R, D, D)[i], "body", fuse=False, surface="shell")

    # --- the tail: short and thick, out to the right, pale beneath and roofed in overlapping plates ------------------------------------
    TP = np.array([(0, 0.15, 0.235), (0.035, 0.25, 0.17), (0.09, 0.335, 0.145), (0.15, 0.4, 0.165)])
    k.add("tail", tube(TP, [0.088, 0.066, 0.045, 0.014]), PALE, "tail")
    way = np.gradient(TP, axis=0)
    for i, (t, w, L, col) in enumerate(((0.35, 0.082, 0.1, STONE), (0.95, 0.07, 0.092, D), (1.45, 0.06, 0.084, R), (1.95, 0.05, 0.08, STONE), (2.45, 0.036, 0.075, D))):
        j = min(int(t), 2); f = t - j
        c = TP[j] * (1 - f) + TP[j + 1] * f
        rad = np.interp(t, range(4), [0.088, 0.066, 0.045, 0.014])
        d = unit(*(way[j] * (1 - f) + way[j + 1] * f)); side = unit(*np.cross(d, (0, 0, 1))); up = np.cross(side, d)
        pts = []
        for along, wide, lift in ((-0.5, 0.92, 0.0), (0.45, 1.0, 0.016), (0.62, 0.35, 0.03)):
            pts += [c + d * L * along + side * s * w * wide * q + up * (rad * h + lift) for s in (1, -1) for q, h in ((1, 0.15), (0.72, 0.82), (0.2, 1.05), (0.9, 0.0))]
        k.add(f"roof{i}", rock(pts), col, "tail", fuse=False, surface="shell")

    # --- the eyes: embers in the shadow between the helm and the jaw ---------------------------------------------------------------------
    CE, CD, CI, CY = srgb(EMBER), srgb("#6A2A14"), srgb(INK), srgb("#FFD38A")
    def look(u, v):
        c = np.tile(CE, (len(u), 1))
        c[u * u + v * v > 0.8 ** 2] = CI
        c[((u + 0.16) / 0.34) ** 2 + ((v + 0.1) / 0.44) ** 2 < 1] = CI
        c[((u + 0.3) / 0.16) ** 2 + ((v - 0.12) / 0.16) ** 2 < 1] = CY
        return c
    E, _ = on_ell(HC, HR, (0.72, -0.62, 0.05))
    de = unit(0.66, -0.75, 0.05)
    k.decal(E, de, (0.045, 0.029), "#5E3A28", eps=0.003, rings=8, segs=44, mirror=True)
    cut = lambda th: min(1.0, 0.16 / (math.sin(th) - 0.45 * math.cos(th))) if math.sin(th) - 0.45 * math.cos(th) > 1e-6 else 1.0
    def eyes(state):
        k.decal(E, de, (0.0335, 0.0265), eye_look(state, look, srgb("#5E3A28"), CE if state != "Fierce" else CI, line=0.17), eps=0.006, rings=20, segs=56, outline=cut,
                mirror=True, mirror_outline=True)

    k.build(voxel=0.0072, smooth=4, band=0.008)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    sandspire(*args())
