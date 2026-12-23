# Giratina (Altered Forme) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/giratina.py -- <the export's Giratina.glb> <out.glb>
#
# From the 3D picture: a grey colossus that rears its whole front out of six pillars of legs. The neck is a tower, half
# of its height, with a dark panel down the front barred in five bands of crimson and three pairs of golden crescents
# that clasp it from behind, each ending in a point beside the panel; on it a grey dome in a golden crown: a horn as wide
# as the head out to either side, two spikes up, a visor over red eyes in a black face, a tusk down each cheek. Golden
# crescents clasp each leg too, and a golden star of claws stands on each foot. Dark seams part its shoulders. Two torn
# wings stand from its back, six crimson spikes hung from them; the back falls away to a tail that lies on the ground.
#
# strip, follow, blade3, Place are dialga.py's. The export's joints: body (0, 0.05, 0.44), tail (0, 0.45, 0.44), wings
# (+-0.2, -0.05, 0.62), head (0, -0.36, 0.6) at the neck's foot (so the neck, its crescents and the crown are the head's),
# legs (+-0.16, y, 0.36) at y -0.2 (leg), 0.05 (hind) and 0.3 (hind.001).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, earclip, lathe, srgb, inside, smoothstep, unit, boxy, spline, eye_look, outward, sibling, args

_d = sibling("dialga")
strip, follow, blade3, Place, skin_of = _d.strip, _d.follow, _d.blade3, _d.Place, _d.skin_of

GREY, GREY2, DARK, SEAM = "#BAC4CB", "#87919A", "#4E5256", "#3E4144"
GOLD, GOLD2, GOLD3 = "#F7BC04", "#CF9800", "#FFCE1C"
RED, SPIKE, WING, WING2, BONEW = "#DC0A36", "#EE0B3C", "#4B4F52", "#5C6064", "#3C3F42"
INK, MOUTH, EYE = "#0C0B0E", "#F08C84", "#F01438"

# the neck's line: where its middle stands and how thick it is, at a height
NZ = np.array([0.36, 0.48, 0.6, 0.72, 0.84, 0.94])
NY = np.array([-0.17, -0.225, -0.275, -0.31, -0.33, -0.345])
NR = np.array([0.185, 0.178, 0.156, 0.136, 0.118, 0.104])
ny, nr = (lambda z: np.interp(z, NZ, NY)), (lambda z: np.interp(z, NZ, NR))
LEGS = [("leg{s}", -0.215, (0.04, -0.03)), ("hind{s}", 0.06, (-0.015, 0.03)), ("hind{s}.001", 0.32, (0.02, -0.025))]     # each pair, and how far each of it steps
TAIL = [(0.0, 0.36, 0.37), (0.02, 0.5, 0.28), (0.075, 0.63, 0.165), (0.17, 0.72, 0.08), (0.285, 0.765, 0.042), (0.37, 0.77, 0.03)]
TAIL_R = [0.158, 0.112, 0.08, 0.055, 0.032, 0.005]


def add_body(k):
    k.add("barrel", ell((0, 0.12, 0.38), (0.168, 0.4, 0.185)), GREY, "body")
    k.add("chest", ell((0, -0.13, 0.4), (0.185, 0.19, 0.22)), GREY, "body")
    k.add("withers", ell((0, -0.13, 0.53), (0.15, 0.19, 0.13)), GREY, "body")
    k.add("rump", ell((0, 0.31, 0.375), (0.158, 0.17, 0.175)), GREY, "body")
    k.add("neck", tube([(0, y, z) for y, z in zip(NY[:3], NZ[:3])], NR[:3], seg=24), GREY, "body")
    k.add("tower", tube([(0, y, z) for y, z in zip(NY[2:], NZ[2:])], NR[2:], seg=24), GREY, "head")
    k.add("tail", tube(TAIL, TAIL_R, seg=22), GREY, "tail")
    for i, (bone, y, step) in enumerate(LEGS):
        for s, st in ((1, step[0]), (-1, step[1])):
            b = bone.format(s="R" if s > 0 else "L"); x = 0.182 * s
            k.add(f"haunch{i}{s}", ell((x * 0.96, y + st * 0.3, 0.325), (0.104, 0.098, 0.15)), GREY, b)
            V, F = tube([(x, y + st * 0.4, 0.34), (x * 1.1, y + st * 0.7, 0.21), (x * 1.13, y + st, 0.11), (x * 1.14, y + st, 0.012)], [0.088, 0.078, 0.076, 0.09], seg=20)
            k.add(f"pillar{i}{s}", (np.stack([V[:, 0], V[:, 1], np.maximum(V[:, 2], 0.004)], 1), F), GREY, b)
    k.paint(lambda P: 0.55 * smoothstep(0.55, 0.8, P[:, 1]), GREY2, on=["tail"])
    # the shade between the legs, so that six are counted
    k.paint(lambda P: 0.85 * inside(P[:, 2] - 0.29, 0.05), SEAM, on=["barrel", "chest", "rump"])


def crescent(c, r, mid, span, high, low, wide, rise=0.0, n=17, tilt=0.0, blunt=0.25):
    """
    A golden crescent clasping a round thing: about the upright axis at c (radius r), from its point (span to one side of
    mid, degrees from straight ahead toward +X) round to its other end, which stays blunt; high and low its reach up and
    down the thing at its middle, wide how far its edge stands out there; rise: how much higher the blunt end stands.
    """
    t = np.linspace(0, 1, n); a = np.radians(mid - span + 2 * span * t)
    q = np.sin(math.pi * np.clip(t * (1 - blunt * 0.5), 0, 1)) ** 0.9; q[0] = 0.0
    lift = rise * t ** 1.3
    def line(h, out):
        R = r - 0.012 + out * q
        return np.stack([c[0] + R * np.sin(a), c[1] - R * np.cos(a), c[2] + lift + h * q], 1)
    I, O, J = line(high, 0.0), line(-low * 0.1, wide + 0.012), line(-low, 0.0)
    V, F = [], []
    for A, B in ((I, O), (O, J), (J, I)):                                                  # each face with points of its own: hard edges
        at = len(V); V += list(A) + list(B); F += [[at + i, at + n + i, at + n + i + 1, at + i + 1] for i in range(n - 1)]
    for i, turn in ((0, False), (n - 1, True)):
        at = len(V); V += [I[i], O[i], J[i]]; F.append([at, at + 1, at + 2] if turn else [at + 2, at + 1, at])
    return outward((np.array(V), F))


def add_gold(k):
    sh = dict(fuse=False, surface="shell")
    for i, (z, high, wide, bone) in enumerate(((0.79, 0.056, 0.095, "head"), (0.655, 0.058, 0.1, "head"), (0.515, 0.06, 0.108, "head"))):
        r = float(nr(z + 0.03)) + 0.004; c = (0, float(ny(z + 0.03)), z)
        for s in (1, -1):
            V, F = crescent(c, r, 98, 76, high, 0.05, wide, rise=0.085)
            k.add(f"clasp{i}{s}", (V * (s, 1, 1), F if s > 0 else [f[::-1] for f in F]), GOLD, bone, **sh)
    for i, (bone, y, step) in enumerate(LEGS):
        for s, st in ((1, step[0]), (-1, step[1])):
            b = bone.format(s="R" if s > 0 else "L"); m = lambda q: (q[0] * (s, 1, 1), q[1] if s > 0 else [f[::-1] for f in q[1]])
            x, yy = 0.182 * 1.12, y + st * 0.8
            k.add(f"cuff{i}{s}", m(crescent((x, yy, 0.2), 0.088, 75, 78, 0.028, 0.03, 0.05, rise=0.02, n=13)), GOLD, b, **sh)
            k.add(f"cufflow{i}{s}", m(crescent((x, yy, 0.158), 0.088, -62, 62, 0.024, 0.026, 0.044, rise=0.012, n=11, blunt=0.0)), GOLD, b, **sh)
            # the star of claws: a great one ahead, a lesser each side
            cx, cy = 0.182 * 1.14 * s, y + st
            for j, (a, h, w, L) in enumerate(((8, 0.135, 0.045, 0.088), (66, 0.075, 0.036, 0.062), (-50, 0.075, 0.036, 0.062))):
                q = math.radians(a * s); o = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); g = np.array([cx, cy, 0.0])
                k.add(f"claw{i}{s}{j}", hull([g + o * 0.084 + (0, 0, h), g + o * 0.088 + e * w + (0, 0, h * 0.42), g + o * 0.088 - e * w + (0, 0, h * 0.42), g + o * (0.09 + L * 0.55) + (0, 0, h * 0.42), g + o * (0.09 + L), g + o * 0.07 + e * w * 0.5, g + o * 0.07 - e * w * 0.5, g + o * 0.05 + (0, 0, h * 0.42)], merge=1), GOLD, b, **sh)


# ---- the head: a grey dome in its crown ----------------------------------------------------------------------------------
HEAD = dict(c=(-0.004, -0.37, 0.97), g=1.32, yaw=-20.0, pitch=-8.0)
FACE = (np.array([0, -0.052, -0.026]), np.array([0.058, 0.066, 0.05]))


def add_head(k):
    h = Place(k, **HEAD); sh = dict(fuse=False, surface="shell")
    h.add("dome", ell((0, 0.008, 0.01), (0.078, 0.088, 0.082)), GREY)
    h.add("face", ell(*FACE, deform=boxy(2.4)), DARK)
    h.add("chin", ell((0, -0.055, -0.07), (0.044, 0.05, 0.02)), GOLD2)
    h.add("tongue", ell((0, -0.1, -0.055), (0.03, 0.02, 0.009), rot=(-12, 0, 0), sub=3), MOUTH, fuse=False, surface="skin")
    # the horns: a cone as wide as the head to either side, lit above and dark beneath
    h.add("horn", hull([(0.045, -0.072, 0.03), (0.05, -0.02, 0.078), (0.045, 0.06, 0.07), (0.045, 0.092, 0.0), (0.05, 0.05, -0.05), (0.055, -0.03, -0.056), (0.055, -0.075, -0.018),
                        (0.12, -0.05, 0.022), (0.115, 0.0, 0.058), (0.115, 0.05, 0.036), (0.12, 0.03, -0.026), (0.12, -0.035, -0.022), (0.215, 0.022, 0.006)], merge=1), GOLD, both=True, **sh)
    # the spikes that stand up from the visor's ends, and the visor, down to a point between the eyes
    h.add("spire", hull([(0.044, -0.092, 0.01), (0.078, -0.066, 0.02), (0.09, -0.01, 0.055), (0.052, -0.05, 0.03), (0.084, -0.02, 0.085), (0.052, -0.028, 0.142), (0.052, -0.07, 0.07), (0.076, -0.05, 0.075)], merge=1), GOLD3, both=True, **sh)
    h.add("visor", hull([(-0.002, -0.128, -0.026), (-0.002, -0.126, 0.004), (-0.002, -0.1, 0.03), (0.03, -0.112, 0.014), (0.062, -0.088, 0.03), (0.07, -0.07, 0.046), (0.074, -0.066, 0.02), (0.045, -0.1, -0.002), (0.04, -0.07, 0.02)], merge=1), GOLD, both=True, **sh)
    # a tusk down each cheek, curving in under the chin
    h.add("tusk", hull([(0.05, -0.07, -0.02), (0.086, -0.045, -0.02), (0.082, 0.0, -0.04), (0.06, -0.012, -0.03), (0.066, -0.085, -0.065), (0.08, -0.06, -0.085), (0.056, -0.055, -0.08), (0.036, -0.096, -0.142)], merge=1), GOLD3, both=True, **sh)
    return h


# ---- the wings: torn sails with bones in them --------------------------------------------------------------------------------
SAIL = [(0, 40), (75, 80), (135, 85), (165, 145), (190, 200), (245, 235), (270, 270), (262, 298), (232, 312), (190, 350), (238, 335), (285, 320), (350, 326), (400, 275), (440, 266), (520, 250),
        (538, 205), (590, 145), (640, 70), (578, 112), (520, 150), (462, 158), (405, 150), (398, 120), (442, 72), (440, 25), (470, -20), (462, -62), (440, -55), (424, -10), (360, 28), (325, 25), (318, -20),
        (334, -100), (352, -168), (336, -162), (306, -88), (268, -60), (230, -50), (200, -38), (186, -60), (208, -140), (204, -222), (186, -215), (180, -155), (150, -145), (118, -112), (72, -70), (60, -40), (0, -36)]


def add_wings(k):
    U = 0.00093
    o = np.array([0.125, 0.0, 0.61]); b = unit(0.86, 0.3, 0.46); e = unit(*np.cross((0.36, -0.92, 0.1), b)); n = np.cross(b, e)
    # bent like a hand: the sail bellies back at its middle and its fingers reach forward
    def at(p, h=0.0):
        x, y = np.asarray(p, float)[..., 0] * U, np.asarray(p, float)[..., 1] * U
        return o + x[..., None] * b + y[..., None] * e + (h + 0.05 * np.sin(np.clip(x / 0.55, 0, 1) * math.pi * 0.9) * -1 + 0.10 * np.clip(x - 0.36, 0, 1) - 0.12 * np.clip(-y, 0, 1))[..., None] * n
    P = np.array(SAIL, float)
    if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() < 0:
        P = P[::-1]
    T = [list(t) for t in earclip(P)]; Q = P.tolist()
    for _ in range(3):                                                                     # split fine enough to be bent
        seen = {}; N = []
        def half(i, j):
            if (min(i, j), max(i, j)) not in seen:
                seen[(min(i, j), max(i, j))] = len(Q); Q.append([(Q[i][0] + Q[j][0]) / 2, (Q[i][1] + Q[j][1]) / 2])
            return seen[(min(i, j), max(i, j))]
        for a, c, d in T:
            x, y, z = half(a, c), half(c, d), half(d, a); N += [[a, x, z], [x, c, y], [z, y, d], [x, y, z]]
        T = N
    Q = np.array(Q); m = len(Q); count = {}
    for t in T:
        for i in range(3):
            count[(t[i], t[(i + 1) % 3])] = 1
    rim = [(i, j) for i, j in count if (j, i) not in count]
    V = np.concatenate([at(Q, 0.009), at(Q, -0.009)]); F = T + [[m + i for i in t[::-1]] for t in T] + [[i, i + m, j + m, j] for i, j in rim]
    k.add("sail", outward((V, F)), WING, "wing{s}", fuse=False, mirror=True, surface="skin")
    # its bones: an arm along the top and three fingers down to the torn points
    for i, (L, R) in enumerate((([(-40, 10), (90, 40), (200, 100), (290, 225), (420, 205), (530, 185), (628, 78)], [0.05, 0.04, 0.032, 0.026, 0.022, 0.017, 0.003]),
                                ([(290, 225), (262, 300), (196, 348)], [0.024, 0.017, 0.003]), ([(120, 55), (175, -60), (196, -212)], [0.026, 0.021, 0.004]),
                                ([(215, 120), (290, -10), (343, -160)], [0.024, 0.02, 0.004]), ([(400, 205), (420, 60), (466, -55)], [0.022, 0.018, 0.004]))):
        k.add(f"bone{i}", outward(tube(at(np.array(L)), R, seg=10, per=5)), WING2 if i == 0 else BONEW, "wing{s}", fuse=False, mirror=True, surface="skin")
    # the crimson spikes, hung before its lower edge
    for i, ((x, y), (x1, y1)) in enumerate((((133, -62), (150, -180)), ((268, -8), (308, -150)), ((372, 66), (430, -62)))):
        A, B = at(np.array((x, y)), 0.032), at(np.array((x1, y1)), 0.075); d = B - A; L = np.linalg.norm(d)
        k.add(f"spike{i}", lathe(A, d, [(0, -0.014), (0.022, -0.01), (0.036, 0.006), (0.037, 0.02), (0.02, L * 0.55), (0.0, L * 1.12)], seg=14), SPIKE, "wing{s}", fuse=False, mirror=True, surface="shell")


def add_marks(k, tree):
    t = dict(thick=0.009, lift=0.002); g = dict(fuse=False, surface="scales")
    # the dark panel down the throat and breast, and the crimson bands across it
    zs = np.array([0.91, 0.84, 0.74, 0.64, 0.54, 0.44, 0.36, 0.29, 0.235]); hw = np.array([0.052, 0.057, 0.063, 0.07, 0.077, 0.082, 0.08, 0.063, 0.033])
    k.add("panel", strip(tree, [(0, ny(z), z) for z in zs], [(0, -1, 0)] * len(zs), hw, across=13, **t), DARK, "head", **g)
    for i, (a, b) in enumerate(((0.855, 0.8), (0.76, 0.707), (0.662, 0.6), (0.55, 0.478), (0.425, 0.35))):
        z = np.linspace(a, b, 4)
        k.add(f"band{i}", strip(tree, [(0, ny(q), q) for q in z], [(0, -1, 0)] * 4, np.interp(z, zs[::-1], hw[::-1]) + 0.001, per=3, across=13, thick=0.009, lift=0.007), RED, "head", **g)
    # the seams: over the back and down before each leg
    for s in (1, -1):
        for i, (y, w, low) in enumerate(((-0.345, 0.012, 2.0), (-0.035, 0.0125, 2.25), (0.23, 0.0125, 2.25))):
            Q = np.array([0.0, 0.45, 0.9, 1.25, 1.55, low]); A = (0.26, 0.235, 0.17, 0.09, 0.03, 0.0) if i == 0 else (0.19, 0.17, 0.115, 0.05, 0.01, 0.0)
            c = np.array([[0, y + a, 0.4] for a in A])
            k.add(f"seam{i}{s}", strip(tree, c, [(math.sin(q) * s, 0, math.cos(q)) for q in Q], (w, w, w * 0.9, w * 0.55, w * 0.5, 0.002), far=0.4, **t), SEAM, "body", **g)
    # the tail's rings
    from sculptkit import ring_band
    L = spline(TAIL, per=8); T = np.gradient(L, axis=0); R = np.interp(np.linspace(0, 5, 41), np.arange(6), TAIL_R)
    for i, j in enumerate((13, 19, 25)):
        k.add(f"tailring{i}", ring_band(L[j], T[j], R[j] + 0.0015, 0.0115, thick=0.008, nu=37), SEAM, "tail", **g)


ALMOND = [(-1.0, -0.72), (-0.45, -0.2), (0.15, 0.3), (0.8, 0.85), (1.02, 0.85), (1.0, 0.1), (0.7, -0.5), (0.15, -0.8), (-0.45, -0.95), (-0.85, -0.95)]


def eye(u, v):
    c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u - 0.02) / 0.46, (v + 0.22) / 0.56)
    c[q < 1] = srgb(EYE); c[q < 0.34] = srgb(INK)
    c[np.hypot((u - 0.2) / 0.12, (v + 0.02) / 0.14) < 1] = (1, 1, 1)
    return c


def giratina(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    h = add_head(k)
    vs = dict(voxel=0.0098, smooth=4)
    add_marks(k, skin_of(k, **vs))
    add_gold(k)
    add_wings(k)
    follow(k, lambda: k.build(band=0.005, wband=0.05, **vs), ("panel", "band", "seam", "tailring"))
    steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
    E = []
    for s in (1, -1):
        n = h.way((0.62 * s, -0.78, -0.05)); p = h.at((0.04 * s, -0.095, -0.023))
        E.append((steady(k, p, n, reach=0.0024), n))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.047, 0.035), ALMOND, eye, DARK, INK if st in ("Open", "Fierce") else EYE, rimwide=1.1, shut=1.0, line=0.18, rings=26, segs=80))
    k.export(out)


if __name__ == "__main__":
    giratina(*args())
