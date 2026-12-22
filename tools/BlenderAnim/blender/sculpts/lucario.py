# Lucario sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lucario.py -- <the export's Lucario.glb> <out.glb>
#
# Riolu grown (riolu.py, whose frame, paws and eyes these are). From the 3D picture: a fighter in a wide stance. A long
# muzzle that runs straight down from the brow, a slate band from the nose through a red eye to the back of the skull,
# a slate stripe over the crown; tall ears; two broad sensors a side hanging back from the skull; a cream vest that
# breaks into spikes round the neck and into tufts over a slate belt; blue shorts that flare to an open hem wider than
# its shoulders; round slate cuffs for shoulders, thin arms that swell to heavy fists, a white spike on the back of
# each and one on its breast; a tail that flares to a slanting end. Knees bent, the left foot before the right.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, lathe, polygon, srgb, inside, unit, axes, tri, on_ell, spline, outward, sibling, args

r = sibling("riolu")
put, ball, sweep, paw, foot = r.put, r.ball, r.sweep, r.paw, r.foot
lick = sibling("kirinine").lick
steady = sibling("tripluma").steady

BLUE, SLATE, CREAM, CREAM2, SPIKE = "#1296DA", "#4D5965", "#F3EA9A", "#E2D688", "#EDEFF1"
INK = r.INK

H, HR = np.array([0, -0.014, 0.96]), np.array([0.114, 0.116, 0.111])
JOINTS = {1: dict(S=(0.132, 0.002, 0.782), E=(0.23, 0.032, 0.678), W=(0.296, -0.052, 0.604), P=(0.316, -0.106, 0.586), hip=(0.075, 0.012, 0.5), hem=(0.152, -0.026, 0.33), knee=(0.172, -0.048, 0.275), ankle=(0.222, 0.036, 0.088), yaw=30),
          -1: dict(S=(0.132, -0.002, 0.782), E=(0.214, 0.016, 0.662), W=(0.262, -0.088, 0.592), P=(0.27, -0.146, 0.58), hip=(0.075, 0.0, 0.5), hem=(0.146, -0.056, 0.336), knee=(0.162, -0.086, 0.28), ankle=(0.206, -0.03, 0.088), yaw=20)}


def cone(c, d, R, L):
    """A blunt white spike: its foot sunk in what it stands on."""
    return lathe(c, d, [(0, -0.2 * L), (R * 0.96, -0.2 * L), (R, 0.0), (R * 0.86, L * 0.26), (R * 0.6, L * 0.56), (R * 0.28, L * 0.86), (R * 0.1, L * 0.98), (0, L)], seg=24)


def add_body(k):
    k.add("chest", ell((0, 0.0, 0.757), (0.1, 0.08, 0.082)), CREAM, "body")
    k.add("vest", tube([(0, 0.0, 0.76), (0, 0.0, 0.69), (0, 0.004, 0.625)], [0.084, 0.066, 0.074]), CREAM, "body")
    k.add("neck", tube([(0, 0.002, 0.79), (0, -0.006, 0.88)], [0.062, 0.058]), CREAM, "body")
    k.add("belt", tube([(0, 0.004, 0.625), (0, 0.007, 0.582), (0, 0.01, 0.54)], [0.076, 0.092, 0.11], per=6), SLATE, "body")
    k.add("hips", ell((0, 0.01, 0.51), (0.138, 0.112, 0.064)), BLUE, "body")
    trunk = lambda P: (np.hypot(P[:, 0], P[:, 1]) < 0.17)
    # the belt, sagging before; the vest ends over it in a clean line, torn a little behind
    sag = lambda P: 0.22 * np.clip(-P[:, 1], 0, 0.1)
    def seam(P):
        a = np.arctan2(P[:, 0], -P[:, 1])
        return 0.627 - sag(P) + 0.007 * tri(a * 9 / (2 * math.pi)) * (np.abs(a) > 1.5)
    k.paint(lambda P: inside(0.553 - sag(P) - P[:, 2], 0.0035) * inside(P[:, 2] - seam(P), 0.0035) * trunk(P), SLATE, on=["belt", "hips", "vest"])
    k.paint(lambda P: inside(seam(P) - P[:, 2], 0.0035) * trunk(P), CREAM, on=["belt", "vest"])
    # the tail of the vest: one bunch of tufts that falls over the belt at the middle of its front
    for i, (x, L, w, t) in enumerate(((-0.038, 0.062, 0.021, -0.3), (0.036, 0.066, 0.021, 0.3), (-0.017, 0.092, 0.024, -0.14), (0.019, 0.084, 0.022, 0.12))):
        b = np.array([x, -0.064 + 5 * x * x, 0.636]); d = unit(t, -0.32, -1)
        k.add(f"tuft{i}", lick([b, b + d * L * 0.4, b + d * L * 0.75, b + d * L], [w * 0.95, w, w * 0.6, 0.002], (0, -1, 0.1), 0.55), CREAM, "body", fuse=False)
    # the ruff: a ring of points round the neck that stand out from under the jaw
    for i in range(11):
        a = 2 * math.pi * (i + 0.5) / 11; o = np.array([math.sin(a), -math.cos(a), 0])
        b = np.array([0, 0.0, 0.822]) + o * 0.046; L = 0.066 + 0.012 * (i % 2)
        up = 0.12 if i % 2 else -0.22
        k.add(f"ruff{i}", lick([b, b + (o + (0, 0, up)) * L * 0.5, b + (o + (0, 0, up * 1.3)) * L], [0.026, 0.021, 0.002], (0, 0, 1), 0.62), CREAM if i % 2 else CREAM2, "body", fuse=False)
    k.add("breastspike", cone((0.0, -0.074, 0.757), unit(0, -1, 0.08), 0.034, 0.078), "#D8DCE1", "body", fuse=False, surface="shell")
    # the tail: thin at its root, out behind and to one side, flaring to a slanting end
    k.add("tail", sweep([(0.0, 0.05, 0.5), (0.03, 0.15, 0.45), (0.095, 0.25, 0.43), (0.18, 0.325, 0.468), (0.262, 0.365, 0.548)], [0.04, 0.046, 0.056, 0.07, 0.09], [0.04, 0.044, 0.046, 0.042, 0.024], (0.5, -0.85, 0.35), slant=0.5), BLUE, "tail")


def add_legs(k):
    for s, J in JOINTS.items():
        hip, hem, kn, an = (np.array(J[n]) for n in ("hip", "hem", "knee", "ankle"))
        d = unit(*(hem - hip)); L = np.linalg.norm(hem - hip)
        # one leg of the shorts: a bell, its hem open round the knee
        put(k, s, "shorts", lathe(hip, d, [(0, -0.036), (0.05, -0.03), (0.082, 0.0), (0.098, L * 0.35), (0.103, L * 0.7), (0.104, L * 0.9), (0.102, L * 0.97), (0.095, L + 0.004), (0.082, L + 0.006), (0, L - 0.02)], seg=40), BLUE, "leg{s}")
        put(k, s, "shin", tube([hem, kn, (kn + an) / 2 + (0.002, 0.012, 0), an, an - (0, 0.004, 0.036)], [0.052, 0.05, 0.045, 0.044, 0.046]), SLATE, "leg{s}")
        foot(k, s, "foot", an[0], an[1], J["yaw"], 0.072, SLATE, "leg{s}")


def add_arms(k):
    for s, J in JOINTS.items():
        S, E, W, C = (np.array(J[n]) for n in "SEWP")
        u = unit(*(E - S)); a = unit(0.86, 0.05, -0.5)
        R = 0.064
        put(k, s, "cuff", lathe(S - a * 0.034, a, [(0, 0), (R * 0.78, 0.0), (R * 0.95, 0.007), (R, 0.018), (R, 0.052), (R * 0.95, 0.063), (R * 0.78, 0.07), (0, 0.07)], seg=36), SLATE, "arm{s}", fuse=False)
        put(k, s, "arm", tube([S, (S + E) / 2 + (0.004, 0.0, 0.002), E, (E + W) / 2 + (0.005, 0.002, -0.004), W, W + (C - W) * 0.4], [0.036, 0.0335, 0.036, 0.046, 0.052, 0.05]), BLUE, "arm{s}")
        f = unit(*(W - E)); up = unit(0.7, -0.05, 0.7); o = unit(*(up - f * (up @ f))); m = np.array([s, 1, 1.0])
        x = np.cross(f, o)
        # the slate of the fist climbs the forearm in points
        def glove(P, W=W * m, f=f * m, o=o * m, x=x * m, s=s):
            q = P - W; a = np.arctan2(q @ o, q @ x)
            return inside(-(q @ f) - 0.018 - 0.026 * tri(a * 4 / (2 * math.pi) + 0.25), 0.0035) * (P[:, 0] * s > 0.15) * (P[:, 2] > 0.47)
        k.paint(glove, SLATE, on=["arm"])
        paw(k, s, "fist", C, unit(*(C - W + (0, 0, -0.012))), up, 0.068, SLATE, "arm{s}", toes=(-0.66, 0.0, 0.66), reach=0.66, thumb=-1)
        put(k, s, "spike", cone((W * 0.55 + C * 0.45) + o * 0.042, unit(*(o - f * 0.22)), 0.036, 0.1), SPIKE, "arm{s}", fuse=False, surface="shell")


def add_head(k):
    k.add("head", ell(H, HR), BLUE, "head")
    k.add("jaw", ell((0, -0.05, 0.904), (0.084, 0.092, 0.052)), BLUE, "head")
    k.add("snout", tube([(0, -0.085, 0.948), (0, -0.14, 0.927), (0, -0.196, 0.906), (0, -0.212, 0.903)], [0.056, 0.0445, 0.031, 0.027]), SLATE, "head")
    k.add("chin", tube([(0, -0.09, 0.892), (0, -0.165, 0.89)], [0.044, 0.024]), BLUE, "head")
    k.add("ear", blade([(0.052, 0.01, 1.02), (0.068, 0.012, 1.09), (0.084, 0.02, 1.165), (0.098, 0.03, 1.225), (0.102, 0.032, 1.248)], [0.046, 0.044, 0.034, 0.014, 0.003], (0, 1, 0), 0.62), BLUE, "ear{s}", mirror=True)
    def band(P):
        a = r.round_axis(P, H)
        top = np.interp(a, [0, 0.16, 0.3, 0.55, 0.9, 1.4, 1.9], [0.95, 0.953, 0.967, 0.989, 1.016, 1.042, 1.05])
        low = np.interp(a, [0, 0.14, 0.3, 0.6, 1.0, 1.5, 1.9], [0.893, 0.893, 0.899, 0.908, 0.924, 0.948, 0.962])
        return inside(P[:, 2] - top, 0.003) * inside(low - P[:, 2], 0.003) * inside(a - 1.75, 0.04)
    k.paint(band, SLATE, on=["head", "jaw", "snout", "chin"])
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.0165 - 0.09 * np.clip(0.985 - P[:, 2], 0, 0.2), 0.003) * (P[:, 1] < 0.05) * (P[:, 2] > 0.94), SLATE, on=["head", "snout"])
    k.paint(lambda P: inside(np.linalg.norm(P - (0, -0.236, 0.91), axis=1) - 0.02, 0.004), INK, on=["snout"])
    # the slate slit in each ear
    for s in (1, -1):
        k.decal((0.074 * s, -0.02, 1.108), unit(0.16 * s, -1, 0.0), (0.0145, 0.04), SLATE, up=(0.19 * s, 0, 1), eps=0.0035, rings=10, segs=60, outline=polygon([(0.0, 1.0), (0.75, -0.75), (0.32, -0.42), (0.0, -0.62), (-0.35, -0.42), (-0.7, -0.8)]))
    # the sensors: two a side from the back of the band, broad and blunt
    for s in (1, -1):
        for i, (L, R) in enumerate((([(0.082, 0.04, 0.996), (0.112, 0.066, 0.978), (0.14, 0.092, 0.936), (0.161, 0.113, 0.886), (0.175, 0.128, 0.84), (0.18, 0.133, 0.816)], [0.02, 0.034, 0.048, 0.055, 0.054, 0.048]),
                                    ([(0.06, 0.066, 0.97), (0.082, 0.092, 0.94), (0.102, 0.114, 0.89), (0.116, 0.13, 0.83), (0.122, 0.138, 0.785), (0.123, 0.14, 0.765)], [0.02, 0.031, 0.044, 0.051, 0.048, 0.042]))):
            put(k, s, f"sensor{i}", outward(blade(L, R, unit(0.45, -0.8, 0.25), 0.7)), SLATE, "head", fuse=False)


# a hard narrow eye: the lid climbs straight from the nose to a high outer corner, flat below
STERN = [(-1.0, -0.62), (-0.4, -0.02), (0.2, 0.52), (0.78, 1.0)] + [tuple(p[:2]) for p in spline([(0.78, 1.0, 0), (0.98, 0.5, 0), (0.92, -0.12, 0), (0.62, -0.62, 0), (0.1, -0.84, 0), (-0.45, -0.84, 0), (-1.0, -0.62, 0)], per=4)[1:-1]]


def lucario(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_legs(k)
    add_arms(k)
    add_head(k)
    k.build(voxel=0.0072, smooth=4, band=0.006, wband=0.022)
    E = []
    for s in (1, -1):
        p, n = on_ell(H, HR, (0.56 * s, -0.83, 0.0)); n = unit(0.55 * s, -0.83, 0.04)
        E.append((steady(k, p, n, reach=0.0026), n))
    look = lambda u, v: r.orange_eye(u, v, at=(-0.06, -0.14), r=(0.4, 0.7), pupil=(0.14, 0.42))
    k.eye_states(lambda state: r.lay_pair(k, state, E, (0.0455, 0.0395), STERN, look, SLATE, rimwide=1.15, line=0.2))
    k.export(out)


if __name__ == "__main__":
    lucario(*args())
