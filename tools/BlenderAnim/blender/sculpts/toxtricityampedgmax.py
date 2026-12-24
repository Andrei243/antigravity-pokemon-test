# Toxtricity-Amped-Gmax sculpted from nothing on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/toxtricityampedgmax.py -- <the export's .glb> <out.glb>
#
# Toxtricity (toxtricity.py) as its Gigantamax form, from the two pictures: no longer upright but crouched on all
# fours like a great lizard, the belly close to the ground, elbows and knees bent out to the sides, the limbs thick
# and short; the head a long wedge thrust forward and low with the mouth hanging open and a pale tongue lolling out
# over the lower jaw, a yellow five-pointed star of light over each eye with the eye itself in its middle. The largest
# mass over all is the pink tower that rises from the back's rear like the neck of a guitar: a thick root ringed by
# two rings of short spikes, a spire crossed by three long level bars like an antenna's, a point at the top and the
# crimson clouds either side of it at two thirds of its height. The second is Toxtricity's crest grown into a row of
# tall flat blades of lightning: yellow over the head and shoulders, the tallest a quarter of the height, running
# into pale blue ones toward the tower. Thick arms reach out and forward to big three-fingered hands on the ground, a
# ring of pink spikes at each wrist; the hind legs bend out to vast flat feet like slabs, rimmed pink, pink spikes on
# them. Over the dark navy-purple body glowing pink patches (shoulders, elbows, thighs, knees), the underside and
# lower jaw pink.
# Masses, largest first, from the pictures (as shares of the whole height): the tower from the back (0.45) to the top;
# the crest, its tips at 0.72; the trunk, its back at 0.45 and its belly at 0.15; the head, a third of the length;
# the arms and the feet.
# The joints: body (0, 0, 0.3), head (0, -0.22, 0.34), legR/L (+-0.14, -0.16, 0.22), hindR/L (+-0.14, 0.16, 0.22).
# Written to be grown from: the twin, Toxtricity-Low-Key-Gmax, calls toxtricity_gmax on its own export.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, flame, srgb, inside, unit, eye_look, polygon, outward, args, sibling,
                       max_clouds, MAX_RED)

tx = sibling("toxel")
tt = sibling("toxtricity_first")

NAVY, PINK, BELLY = "#3A2868", "#EC74C0", "#C266B2"
TOWER, TOWER_SPIKE = "#E870B8", "#F49AD0"
JAW, MOUTH, TONGUE = "#B678C4", "#3E1838", "#E0B6E2"
CREST, CREST_HEART, BLUE, BLUE_HEART = "#F5C832", "#FBEB8A", "#7CC4EE", "#CDEBFA"
STAR, STAR_LIGHT, IRIS = "#F6E05A", "#FDF4B0", tt.IRIS


def joined(shapes):
    V, F, off = [], [], 0
    for v, f in shapes:
        V.append(np.array(v)); F.extend([[i + off for i in q] for q in f]); off += len(v)
    return np.vstack(V), F


# --- the trunk: long and low, crouched close to the ground --------------------------------------------------------
def trunk(k):
    k.add("chest", ell((0.0, -0.12, 0.29), (0.2, 0.17, 0.14)), NAVY, "body")
    k.add("hips", ell((0.0, 0.13, 0.28), (0.185, 0.17, 0.13)), NAVY, "body")
    k.add("hump", ell((0.0, 0.0, 0.34), (0.16, 0.21, 0.11)), NAVY, "body")
    k.add("neck", tube([(0.0, -0.18, 0.32), (0.0, -0.27, 0.31), (0.0, -0.33, 0.3)], [0.13, 0.118, 0.105]), NAVY,
          "head")


# --- the head: a long wedge forward and low, the mouth open -------------------------------------------------------
def head(k):
    pts = [(0.0, -0.64, 0.26), (0.0, -0.54, 0.295), (0.0, -0.42, 0.335), (0.0, -0.31, 0.37), (0.0, -0.2, 0.42),
           (0.0, -0.1, 0.46)]
    V, F = tube(pts, [0.035, 0.11, 0.135, 0.115, 0.055, 0.016], seg=24)
    V[:, 0] *= np.interp(V[:, 1], [-0.6, -0.42, -0.15], [1.2, 1.3, 0.8])
    k.add("head", (V, F), NAVY, "head")
    # the brows the stars lie on: broad faces over the eyes
    k.add("brow", ell((0.09, -0.44, 0.37), (0.065, 0.09, 0.07), rot=(0, -20, 0)), NAVY, "head", mirror=True)
    # the dark inside of the open mouth, and the pink lower jaw hanging under it
    k.add("mouth", ell((0.0, -0.5, 0.235), (0.085, 0.13, 0.03)), MOUTH, "head")
    k.add("jaw", ell((0.0, -0.47, 0.192), (0.1, 0.16, 0.04), rot=(8, 0, 0)), JAW, "head")
    k.add("throat", ell((0.0, -0.33, 0.23), (0.1, 0.1, 0.06)), JAW, "head")


def tongue(k):
    pts = [(0.0, -0.46, 0.23), (0.0, -0.58, 0.225), (0.0, -0.67, 0.195), (0.0, -0.71, 0.145), (0.0, -0.715, 0.11)]
    V, F = tube(pts, [0.04, 0.046, 0.044, 0.038, 0.026], seg=18)
    V[:, 0] = V[:, 0] * 1.35
    k.add("tongue", outward((V, F)), TONGUE, "head", fuse=False, surface="skin")


# --- the crest of lightning: tall flat blades, yellow over the head and shoulders, pale blue toward the tower ------
def crest(k):
    # (y of the root, x of the root, length, width, lean of the tip)
    blades = [(-0.34, 0.03, 0.17, 0.09, 0.25), (-0.28, -0.04, 0.22, 0.1, -0.2), (-0.21, 0.05, 0.26, 0.11, 0.3),
              (-0.14, -0.04, 0.27, 0.11, -0.25), (-0.07, 0.05, 0.24, 0.1, 0.3), (-0.01, -0.04, 0.23, 0.1, -0.25),
              (0.05, 0.05, 0.21, 0.1, 0.3), (0.1, -0.04, 0.18, 0.09, -0.25)]
    root_z = lambda y: float(np.interp(y, [-0.36, -0.25, -0.1, 0.05, 0.12], [0.43, 0.42, 0.42, 0.42, 0.4]))
    yellow, yheart, blue, bheart = [], [], [], []
    face = np.array((0.52, -0.85, 0.17))
    for y, x, length, width, lean in blades:
        base = np.array([x, y, root_z(y)])
        d = unit(0.0, 0.42, 1.0)
        outer = flame(base, d, length, width, thick=0.03, lean=lean)
        inner = flame(base + unit(*face) * 0.017 + d * 0.01, d, length * 0.62, width * 0.45, thick=0.012,
                      lean=lean * 0.8)
        if y < -0.04:
            yellow.append(outer); yheart.append(inner)
        else:
            blue.append(outer); bheart.append(inner)
    k.add("crestyellow", joined(yellow), CREST, "body", fuse=False, glow=CREST)
    k.add("crestyheart", joined(yheart), CREST_HEART, "body", fuse=False, glow=CREST_HEART)
    k.add("crestblue", joined(blue), BLUE, "body", fuse=False, glow=BLUE)
    k.add("crestbheart", joined(bheart), BLUE_HEART, "body", fuse=False, glow=BLUE_HEART)


# --- the tower: the guitar's neck rising from the back's rear -----------------------------------------------------
TOWER_Z = [0.35, 0.52, 0.68, 0.84, 1.0]
TOWER_R = [0.12, 0.085, 0.058, 0.036, 0.006]


def tower_y(z):
    return float(np.interp(z, [0.35, 1.0], [0.17, 0.2]))


def tower(k):
    pts = [(0.0, tower_y(z), z) for z in TOWER_Z]
    k.add("tower", outward(tube(pts, TOWER_R, seg=20)), TOWER, "body", fuse=False, glow=TOWER, surface="shell")
    pieces = []
    # three long level bars across its upper half, like an antenna's
    for z, half in ((0.62, 0.155), (0.72, 0.13), (0.88, 0.095)):
        y = tower_y(z)
        pieces.append(outward(tube([(-half, y, z), (-half * 0.5, y, z), (0.0, y, z), (half * 0.5, y, z), (half, y, z)],
                                   [0.009, 0.017, 0.021, 0.017, 0.009], seg=12,
                                   per=2)))
    # two rings of short spikes round its root
    radius = lambda z: float(np.interp(z, TOWER_Z, TOWER_R))
    for z, n in ((0.46, 8), (0.56, 7)):
        y = tower_y(z)
        R = radius(z)
        for j in range(n):
            t = 2 * math.pi * (j + 0.5 * (z > 0.5)) / n
            out = np.array([math.cos(t), math.sin(t), -0.12])
            out /= np.linalg.norm(out)
            root = np.array([0.0, y, z]) + np.array([math.cos(t), math.sin(t), 0]) * (R + 0.012)
            pieces.append(tt.spike(root, root + out * 0.085, 0.03, 0.028))
    k.add("towerspikes", joined(pieces), TOWER_SPIKE, "body", fuse=False, glow=TOWER_SPIKE, surface="shell")
    # the clouds either side of the spire at two thirds of its height, clear of it and of the bars
    for i, sh in enumerate(max_clouds((0.0, tower_y(0.8), 0.8), 0.17, 0.045, n=2, sweep=70, turn=35, arc=360,
                                      rise=0.15)):
        k.add(f"cloud{i}", sh, MAX_RED, "body", fuse=False, glow=MAX_RED)


# --- the limbs: thick and short, elbows and knees bent out to the sides -------------------------------------------
def arms(k):
    SH, EL, WR = np.array((0.17, -0.15, 0.3)), np.array((0.31, -0.2, 0.27)), np.array((0.33, -0.32, 0.07))
    k.add("upper", tube([SH, (0.25, -0.17, 0.3), EL], [0.095, 0.088, 0.08]), NAVY, "leg{s}", mirror=True)
    k.add("fore", tube([EL, (0.33, -0.25, 0.17), WR], [0.08, 0.072, 0.064]), NAVY, "leg{s}", mirror=True)
    H = np.array((0.33, -0.38, 0.032))
    k.add("hand", ell(H, (0.075, 0.085, 0.032)), NAVY, "leg{s}", mirror=True)
    for i, (a, l) in enumerate(((-0.045, 0.07), (0.0, 0.085), (0.045, 0.07))):
        b0 = H + np.array((a, -0.04, 0.0))
        k.add(f"finger{i}", tube([b0, b0 + (a * 0.5, -l * 0.6, -0.004), b0 + (a * 0.8, -l, -0.01)],
                                 [0.028, 0.026, 0.023]), NAVY, "leg{s}", mirror=True)
    # a ring of pink spikes round each wrist
    for s, side in ((1, "R"), (-1, "L")):
        w = WR * np.array([s, 1, 1]) + np.array([0.0, 0.0, 0.03])
        sh = []
        for ang in (0, 72, 144, 216, 288):
            t = math.radians(ang)
            out = np.array([math.cos(t) * s, math.sin(t), 0.25])
            out /= np.linalg.norm(out)
            sh.append(tt.spike(w + out * 0.045, w + out * 0.11, 0.028))
        k.add(f"wrist{side}", joined(sh), PINK, f"leg{side}", fuse=False, surface="shell")


FOOT = np.array((0.27, 0.17, 0.03))


def hind(k):
    HIP, KN, AN = np.array((0.16, 0.16, 0.26)), np.array((0.31, 0.12, 0.26)), np.array((0.28, 0.22, 0.06))
    k.add("thigh", tube([HIP, (0.24, 0.14, 0.28), KN], [0.11, 0.1, 0.085]), NAVY, "hind{s}", mirror=True)
    k.add("shin", tube([KN, (0.31, 0.17, 0.15), AN], [0.08, 0.072, 0.064]), NAVY, "hind{s}", mirror=True)
    # the vast flat foot, rimmed pink, reaching forward and out
    k.add("foot", ell(FOOT, (0.13, 0.2, 0.032), rot=(0, 0, -12)), NAVY, "hind{s}", mirror=True)
    for s, side in ((1, "R"), (-1, "L")):
        sh = []
        for p, d, l in (((0.28, 0.09, 0.05), (0.2, -0.3, 1.0), 0.075), ((0.33, 0.21, 0.05), (0.5, 0.1, 1.0), 0.07),
                        ((0.23, 0.25, 0.05), (-0.2, 0.4, 1.0), 0.065), ((0.33, 0.17, 0.1), (1.0, 0.0, 0.5), 0.06)):
            root = np.array(p) * np.array([s, 1, 1])
            dd = unit(d[0] * s, d[1], d[2])
            sh.append(tt.spike(root, root + dd * l, 0.03))
        k.add(f"footspikes{side}", joined(sh), PINK, f"hind{side}", fuse=False, surface="shell")


def lights(k):
    """The pink glowing patches over the dark body, the pink underside and the pink rim of the feet."""
    blobs = [((0.18, -0.13, 0.35), (0.08, 0.09, 0.07)), ((0.31, -0.2, 0.28), (0.065, 0.065, 0.065)),
             ((0.26, 0.14, 0.29), (0.07, 0.08, 0.07)), ((0.31, 0.12, 0.27), (0.055, 0.055, 0.055)),
             ((0.12, 0.04, 0.4), (0.06, 0.08, 0.05))]
    def mask(P):
        m = np.zeros(len(P))
        x = np.abs(P[:, 0])
        for c, r in blobs:
            d = np.sqrt(((x - c[0]) / r[0]) ** 2 + ((P[:, 1] - c[1]) / r[1]) ** 2 + ((P[:, 2] - c[2]) / r[2]) ** 2)
            m = np.maximum(m, inside(d - 1, 0.02))
        return m
    k.paint(mask, PINK, on=["chest", "hips", "hump", "upper", "fore", "thigh", "shin"])
    # the underside
    k.paint(lambda P: inside(P[:, 2] - 0.2, 0.01) * inside(np.abs(P[:, 0]) - 0.15, 0.01), BELLY,
            on=["chest", "hips", "neck"])
    # the feet's rim
    k.paint(lambda P: inside(P[:, 2] - 0.022, 0.003), PINK, on=["foot"])


# --- the eyes: a yellow star with the eye in its middle -----------------------------------------------------------
EYE_AT = np.array([0.105, -0.45, 0.39])
EYE_N = unit(0.62, -0.5, 0.6)
STAR_HALF = (0.092, 0.092)
STAR_OUT = polygon([(math.cos(math.radians(90 + 36 * i)) * (1.0 if i % 2 == 0 else 0.46),
                     math.sin(math.radians(90 + 36 * i)) * (1.0 if i % 2 == 0 else 0.46)) for i in range(10)])


def star_look(state):
    S, SL = srgb(STAR), srgb(STAR_LIGHT)
    eye = tx.sullen_eye(STAR, lid_edge=lambda u: 0.1 + 0.28 * u, iris=(-0.05, -0.12), iris_r=0.46, pupil_r=0.22,
                        iris_col=IRIS)
    f = eye_look(state, eye, S, tx.CLL, line=0.16)
    def look(u, v):
        c = np.tile(S, (len(u), 1))
        r = np.sqrt(u * u + v * v)
        c[r < 0.62] = SL
        ue, ve = u / 0.56, (v + 0.02) / 0.38
        m = ue * ue + ve * ve < 1.0
        if m.any():
            c[m] = f(ue[m], ve[m])
        return c
    return look


def lay(k, state):
    k.decal(EYE_AT, EYE_N, STAR_HALF, star_look(state), up=(0, 0.3, 1.0), eps=0.003, outline=STAR_OUT, rings=20,
            segs=80, mirror=True, mirror_outline=True)


def toxtricity_gmax(src, out_path):
    k = Kit(src, coat="scales")
    trunk(k)
    head(k)
    arms(k)
    hind(k)
    lights(k)
    tongue(k)
    crest(k)
    tower(k)
    k.build(voxel=0.007, smooth=4, band=0.006)
    k.eye_states(lambda state: lay(k, state))
    k.export(out_path)


if __name__ == "__main__":
    toxtricity_gmax(*args())
