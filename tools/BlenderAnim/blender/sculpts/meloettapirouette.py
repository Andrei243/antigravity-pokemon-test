# Meloetta in its Pirouette Forme, sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/meloettapirouette.py -- <Meloetta-Pirouette.glb> <out.glb>
#
# The base with changes: Meloetta's own body, head, arms, legs and way of making its eyes (sibling("meloetta_first"): its
# head's frame H, HR and on_head, its white and its grey, its eye's frame; the rest copied here, since the base's
# functions take nothing that reaches what changes). From the pictures: the long green hair is wound up into a tall
# orange turban over the crown, leaning out to +X and back, striped round with darker lines; the headset's prongs
# and clef have moved onto the turban's front on -X, the clef's bulb grown large with two leaf prongs standing up from
# it like a rabbit's ears and a short curl hanging from it to the turban's lower edge. Under the turban the head is
# dark grey round the back and the sides, the white face set in it; the gem on the forehead is orange; the eyes red;
# a small closed smile. The chest is an orange band under the neck; the dress is a short dark grey bodice opening at
# the hips into a wide skirt of six petals, each turned up at its tip. The arms and their paddle hands are the base's,
# carried higher (over the skirt); the legs are the base's.
# Skeleton: the same as Meloetta's (root, body (0, 0, 0.2), arm{s} (0.03, 0, 0.26), head (0, -0.005, 0.26),
# leg{s} (0.02, 0, 0.15)).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, lathe, outward, srgb, inside, unit, eye_look, axes, args, sibling)

mel = sibling("meloetta_first")
WHITE, GREY = mel.WHITE, mel.GREY
H, HR = mel.H, mel.HR
ORANGE, STRIPE, BAND = "#F0834E", "#C8502E", "#F0834E"
IRIS, PUPIL, GLINT, MOUTHC = "#E2384A", "#7E1524", "#FFFFFF", "#5E2228"
GEM, GEM_RIM = "#F27A3C", "#B8442A"

# --- the turban's frame: its axis from inside the crown up, leaning out to +X and back
TB = H + np.array([0.0, 0.022, 0.006])
TD = unit(0.34, 0.46, 1.0)
PROFILE = [(0.0, 0.0), (0.066, 0.0), (0.078, 0.018), (0.088, 0.044), (0.096, 0.072), (0.1, 0.092), (0.094, 0.106),
           (0.07, 0.115), (0.036, 0.119), (0.0, 0.12)]
STRIPES = (0.018, 0.04, 0.062, 0.083, 0.1)


def turban_r(s):
    return float(np.interp(s, [p[1] for p in PROFILE[1:-2]], [p[0] for p in PROFILE[1:-2]]))


def on_turban(s, ang, lift=0.0):
    """A point on the turban's side at s along its axis, ang round it from +X toward the front, and the normal there."""
    # two directions square to the axis: ang 0 toward +X, 90 toward -Y (the front)
    ex = np.array([1.0, 0, 0]) - TD * TD[0]; ex /= np.linalg.norm(ex)
    ey = np.cross(ex, TD)                       # toward -Y for an upright axis
    d = math.cos(math.radians(ang)) * ex + math.sin(math.radians(ang)) * ey
    p = TB + TD * s + d * (turban_r(s) + lift)
    return p, d


def body(k):
    k.add("neck", tube([(0, 0.0, 0.29), (0, 0.0, 0.255)], [0.011, 0.011]), GREY, "head")
    k.add("band", ell((0, 0.0, 0.246), (0.026, 0.022, 0.014)), BAND, "body")
    k.add("bodice", ell((0, 0.002, 0.212), (0.031, 0.027, 0.038)), GREY, "body")
    k.add("hub", ell((0, 0.002, 0.186), (0.07, 0.066, 0.019)), GREY, "body")
    # six petals out from the hips, falling a little and turning up at their tips, one straight to the front
    for i in range(6):
        a = math.radians(-90 + 60 * i)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        c = np.array([0, 0.002, 0.184]) + d * 0.088 + (0, 0, -0.006)
        k.add(f"petal{i}", ell(c, (0.072, 0.056, 0.011), rot=(0, 9, math.degrees(a))), GREY, "body")
        # the tip turned up: a broad lip, not a finger
        t0 = np.array([0, 0.002, 0.184]) + d * 0.152 + (0, 0, -0.006)
        k.add(f"curl{i}", ell(t0, (0.02, 0.036, 0.0115), rot=(0, -40, math.degrees(a))), GREY, "body")
    for s, side in ((1, "R"), (-1, "L")):
        k.add(f"leg{side}", tube([(0.017 * s, 0.004, 0.16), (0.024 * s, -0.002, 0.09), (0.022 * s, -0.01, 0.02),
                                  (0.02 * s, -0.012, 0.009)], [0.013, 0.0115, 0.0085, 0.0075]), WHITE, f"leg{side}")


def head(k):
    k.add("head", ell(H, HR), WHITE, "head")
    k.add("face", ell(H + (0, -0.012, -0.006), (0.054, 0.046, 0.051)), WHITE, "head")

    # the dark grey round the back and the sides of the head under the turban, the white face set in it
    def hood(P):
        y, z = P[:, 1] - H[1], P[:, 2] - H[2]
        # behind a line that stands a little in front of the head's middle at the crown and goes back toward the jaw
        return inside(-0.022 + 0.25 * np.clip(-z, 0, None) - y, 0.0018) * (P[:, 2] > 0.272)
    k.paint(hood, GREY, on=["head", "face"])


def arms(k):
    """The base's arms and paddle hands, carried a little higher, over the skirt."""
    for s, side in ((1, "R"), (-1, "L")):
        pts = [(0.024 * s, 0.0, 0.262), (0.056 * s, -0.016, 0.25), (0.072 * s, -0.036, 0.236)]
        k.add(f"arm{side}", outward(tube(pts, [0.009, 0.0085, 0.008])), GREY, f"arm{side}", fuse=False,
              surface="cloth")
        k.add(f"hand{side}", ell((0.08 * s, -0.046, 0.226), (0.017, 0.009, 0.021), rot=(-15, 18 * s, 0)), GREY,
              f"arm{side}", fuse=False, surface="cloth")


def turban(k):
    k.add("turban", lathe(TB, TD, PROFILE, seg=56), ORANGE, "head", fuse=False, surface="hair")
    for i, s in enumerate(STRIPES):
        r = turban_r(s)
        k.add(f"stripe{i}", lathe(TB, TD, [(0.0, s - 0.0034), (r + 0.0005, s - 0.0034), (r + 0.0011, s),
                                           (r + 0.0005, s + 0.0034), (0.0, s + 0.0034)], seg=56),
              STRIPE, "head", fuse=False, surface="hair")


def headset(k):
    """The clef's bulb on the turban's front at -X, two leaf prongs up from it, a curl hanging to the lower edge."""
    p, n = on_turban(0.066, 150, lift=0.012)
    k.add("bulb", ell(p, (0.021, 0.017, 0.021)), GREY, "head", fuse=False, surface="plastic")
    for s, tilt in ((1, 0.32), (-1, -0.42)):
        base = p + (0.006 * s, 0.002, 0.016)
        d = unit(tilt, 0.12, 1.0)
        pts = [base, base + d * 0.022, base + d * 0.045 + (0.004 * s, 0, 0), base + d * 0.062 + (0.006 * s, 0, 0)]
        k.add(f"prong{'R' if s > 0 else 'L'}", outward(blade(pts, [0.007, 0.0145, 0.013, 0.005], n, 0.45)), GREY,
              "head", fuse=False, surface="plastic")
    q, _ = on_turban(0.012, 132, lift=0.008)
    pts = [p + (0.004, 0.0, -0.016), p + (0.012, -0.002, -0.034), q + (0.012, -0.004, 0.006), q + (0.002, -0.006, -0.004),
           q + (-0.008, -0.004, 0.002), q + (-0.004, -0.004, 0.011)]
    k.add("clef", outward(tube(pts, [0.0078] * 5 + [0.0072])), GREY, "head", fuse=False, surface="plastic")


# --- the face: red eyes in the base's frame, a small closed smile, the orange gem on the forehead
CI, CP, CG, CW, CM = (srgb(c) for c in (IRIS, PUPIL, GLINT, WHITE, MOUTHC))
OUTL = srgb("#3A3E48")


def eye_open(u, v):
    c = np.tile(CI, (len(u), 1))
    o = u * u + v * v
    c[o > 0.86] = OUTL
    c[((u + 0.02) / 0.46) ** 2 + ((v + 0.06) / 0.52) ** 2 < 1] = CP
    c[((u - 0.2) / 0.22) ** 2 + ((v - 0.3) / 0.24) ** 2 < 1] = CG
    return c


def marks(k):
    p, n = mel.on_head((0, -0.74, -0.6))
    def mouth(u, v):
        c = np.tile(CW, (len(u), 1))
        c[(np.abs(v - (-0.35 + 0.75 * u * u)) < 0.32) & (np.abs(u) < 0.9)] = CM
        return c
    k.decal(p, n, (0.0085, 0.006), mouth, eps=0.0015, rings=10, segs=40)
    p, n = mel.on_head((0, -0.85, 0.4))
    def gem(u, v):
        c = np.tile(srgb(GEM), (len(u), 1))
        c[((u + 0.25) / 0.3) ** 2 + ((v - 0.3) / 0.3) ** 2 < 1] = CW
        c[u * u + v * v > 0.8] = srgb(GEM_RIM)
        return c
    k.decal(p, n, (0.0095, 0.0105), gem, eps=0.002, rings=12, segs=40)


def eyes(k, state):
    look = eye_look(state, eye_open, CW, OUTL, line=0.16)
    for side in (1, -1):
        p, n = mel.on_head((side * 0.44, -0.86, -0.02))
        col = look if side == 1 else (lambda a, b, f=look: f(-a, b))
        k.decal(p, n, (0.018, 0.0225), col, eps=0.002, rings=20, segs=56)


def meloettapirouette(src, out):
    k = Kit(src, coat="fur")
    body(k)
    head(k)
    arms(k)
    turban(k)
    headset(k)
    marks(k)
    k.build(voxel=0.004, smooth=3, band=0.006)
    k.eye_states(lambda state: eyes(k, state))
    k.export(out)


if __name__ == "__main__":
    meloettapirouette(*args())
