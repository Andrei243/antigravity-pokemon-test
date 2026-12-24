# Meganium sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/meganium.py -- <the export's Meganium.glb> <out.glb>
# From its drawing and its 3D picture: a gentle long-necked dinosaur, its neck stood in the middle of one great flower. A low
# round barrel of a trunk on four short pillars with small white claws, a pointed stub of a tail; the neck a full smooth
# column, thickest at its foot, that rises out of the flower and bends over into a long smooth head with a wide quiet smile;
# six broad petals, each its own cupped sheet, rose with a ruffled white hem, three gold darts lying on them round the
# neck's foot; from the brow two gold feelers that rise, run back over the head in a wave and stand up at their buds.
# His female (meganiumf.py) has short feelers that only rise and curl: feelers(b, LONG or SHORT).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

lx = sibling("luxio"); lock, so, ex, cutout = lx.lock, lx.so, lx.ex, lx.cutout
cloth = sibling("gardevoir").cloth
GREEN, GREENLT, GREENDK, ROSE, ROSEDK, HEM, GOLD, GOLDDK = "#94C452", "#A9D568", "#7DAE42", "#E8457F", "#C92F69", "#E4E8EC", "#F2CB1E", "#D9A514"
CLAW, INK, SMILE, WHITE = "#E6EAEC", "#1C1A12", "#4B7426", "#F4F6F4"
FORE = {"R": (0.112, -0.095), "L": (0.112, -0.06)}
HIND = {"R": (0.112, 0.225), "L": (0.112, 0.19)}
H = np.array([0, -0.225, 0.835])
C0, TILT = np.array([0, -0.165, 0.37]), math.radians(12)            # the flower's heart, and how far it looks up


def add_body(b):
    V, F = tube([(0, -0.08, 0.305), (0, 0.0, 0.3), (0, 0.09, 0.297), (0, 0.18, 0.292), (0, 0.245, 0.29)], [0.122, 0.142, 0.148, 0.14, 0.112], seg=30, per=8); V[:, 0] *= 1.09
    b.add("trunk", (V, F), GREEN, "body")
    lock(b, "tail", [(0, 0.25, 0.32), (0, 0.33, 0.365), (0, 0.39, 0.4), (0, 0.455, 0.45)], [0.09, 0.062, 0.038, 0.002], (1, 0, 0), GREEN, "tail", f=0.85)
    for name, bone, AT, y in (("fore", "leg{s}", FORE, -0.05), ("hind", "hind{s}", HIND, 0.19)):
        b.each(name + "mass", lambda s: ell((0.088, y + 0.4 * (AT[s][1] - y), 0.235), (0.074, 0.088, 0.115)), GREEN, bone)
        b.each(name, lambda s: tube([(0.1, y + 0.4 * (AT[s][1] - y), 0.21), (0.11, y + 0.8 * (AT[s][1] - y), 0.11), (*AT[s], 0.074)], [0.077, 0.069, 0.069], seg=20), GREEN, bone)
        b.each(name + "foot", lambda s: ell((AT[s][0], AT[s][1] - 0.008, 0.032), (0.069, 0.073, 0.032)), GREEN, bone)
        for i in range(3):
            q = i - 1
            b.each(f"{name}claw{i}", lambda s: outward(tube([(AT[s][0] + 0.04 * q, AT[s][1] - 0.066 + 0.013 * abs(q), 0.022), (AT[s][0] + 0.044 * q, AT[s][1] - 0.088 + 0.014 * abs(q), 0.018), (AT[s][0] + 0.047 * q, AT[s][1] - 0.106 + 0.015 * abs(q), 0.006)], [0.0155, 0.013, 0.002], seg=12, per=4)), CLAW, bone, fuse=False, surface="shell")
    # the neck, its foot swelling out over the flower's heart
    b.add("foot", tube([(0, -0.215, 0.352), (0, -0.222, 0.44)], [0.079, 0.0775], seg=24), GREEN, "body")
    b.add("root", ell((0, -0.12, 0.37), (0.08, 0.09, 0.08)), GREEN, "body")
    b.add("neck", tube([(0, -0.222, 0.44), (0, -0.212, 0.55), (0, -0.185, 0.66), (0, -0.165, 0.755), (0, -0.185, 0.835)], [0.0775, 0.075, 0.072, 0.072, 0.078], seg=24), GREEN, "head")
    b.paint(lambda P: 0.75 * smoothstep(0.2, 0.09, P[:, 2]) * (P[:, 2] < 0.3), GREENDK)
    b.paint(lambda P: 0.7 * smoothstep(-0.22, -0.275, P[:, 1]) * (P[:, 2] < 0.76) * (P[:, 2] > 0.3), GREENLT, on=["neck", "foot"])


def add_head(b):
    b.look((0, -0.17, 0.76), yaw=-9, size=1.1)
    b.add("skull", ell(H, (0.084, 0.1, 0.082), rot=(4, 0, 0)), GREEN, "head")
    b.add("snout", tube([H + (0, -0.04, -0.012), H + (0, -0.09, -0.02), H + (0, -0.112, -0.024)], [0.072, 0.06, 0.05], seg=22), GREEN, "head")
    b.add("cheek", ell(H + (0.036, -0.02, -0.036), (0.046, 0.075, 0.042)), GREEN, "head", mirror=True)


# ---- the flower -----------------------------------------------------------------------------------------------------------------
def petal(turn, k):
    """One petal: u across, v from the heart to the hem. Its hem ruffles in the sheet and out of it; k lays the petals over one another."""
    a = math.radians(turn); d, s = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
    c, t = math.cos(TILT), math.sin(TILT); X = np.array([[1, 0, 0], [0, c, -t], [0, t, c]]).T
    def at(u, v):
        w = 2 * u - 1; wave = np.sin(w * 13 + turn) * smoothstep(0.55, 1.0, np.maximum(v, 0.93 * np.abs(w) * smoothstep(0.15, 0.4, v)))
        half = 0.034 + 0.086 * np.sin(np.clip(v, 0, 1) ** 0.85 * math.pi * 0.62) ** 0.9 * (1 - 0.1 * v ** 4) + 0.0045 * np.sin(v * 24 + turn) * smoothstep(0.25, 0.5, v)
        long = 0.286 * v * (1 - 0.24 * np.abs(w) ** 2.6 * v) + 0.0065 * wave * v
        deep = 0.028 * v * (1 - v) * 4 * 0.6 - 0.036 * v ** 2 + 0.024 * np.abs(w) ** 2 * v + 0.011 * wave - 0.0045 * k          # out of the sheet, toward the front where it is below nought
        P = half[..., None] * w[..., None] * s + long[..., None] * d; P[..., 1] += deep
        return P @ X.T + C0
    return at


def add_flower(b):
    def face(u, v):
        w = np.abs(2 * u - 1); e = np.minimum((1 - w) * 0.62, (1 - v) * 1.0 + 0.0) + 0.018 * np.sin(u * 34) * (v > 0.5) + 0.018 * np.sin(v * 30) * (v > 0.2)
        hem = smoothstep(0.155, 0.115, e) * smoothstep(0.2, 0.42, v); hem = hem[:, None]; r = smoothstep(0.75, 0.1, v)[:, None] * 0.75; vein = (np.exp(-(w / 0.09) ** 2) * smoothstep(0.85, 0.3, v) * 0.5)[:, None]
        C = srgb(ROSE) * (1 - r) + srgb(ROSEDK) * r; C = C * (1 - vein) + srgb(ROSEDK) * vein; return C * (1 - hem) + srgb(HEM) * hem
    for i, (turn, k) in enumerate(((0, 0), (60, 2), (120, 1), (180, 3), (240, 2), (300, 1))):
        at = petal(turn, k)
        front = lambda u, v: face(u, v)
        # the side that looks forward is the painted one: the sheet's own way round decides which that is
        cloth(b, f"petal{i}", at, 34, 24, 0.0095, front, front, "body", surface="leaf")
    # the darts: a gold arrow's head with two barbs lying on the flower at either side of the neck and one behind it
    for i, turn in enumerate((-118, 118, 38, -38)):
        a = math.radians(turn); d, s = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]); y = np.array([0, -1.0, 0]); o = C0 + (0, -0.004, 0)
        for j, (p, q, r) in enumerate(((0.06, 0.158, 0.0155), (0.066, 0.126, 0.012), (0.066, 0.126, 0.012))):
            side = (0, 1, -1)[j]; lock(b, f"dart{i}{j}", [o + d * p + s * side * 0.006 + y * 0.018, o + d * (p + q) / 2 + s * side * 0.018 + y * 0.022, o + d * q + s * side * 0.036 + y * 0.024], [r * 0.8, r, 0.0015], y, GOLD, "body", f=0.5, fuse=False, seg=10, surface="leaf")


LONG = [(0.02, -0.108, 0.012), (0.026, -0.112, 0.07), (0.036, -0.082, 0.128), (0.05, -0.015, 0.158), (0.064, 0.06, 0.15), (0.076, 0.125, 0.132), (0.084, 0.168, 0.148), (0.087, 0.178, 0.195)]
SHORT = [(0.02, -0.108, 0.012), (0.03, -0.118, 0.06), (0.043, -0.105, 0.108), (0.058, -0.068, 0.145), (0.072, -0.03, 0.163)]


def feelers(b, line):
    P = [H + np.array(q) for q in line]; d = unit(*(P[-1] - P[-2]))
    b.add("feeler", outward(tube(P, np.linspace(0.0085, 0.0075, len(P)), seg=10, per=6)), GOLD, "head", fuse=False, mirror=True, surface="leaf")
    b.add("bud", outward(tube([P[-1] - d * 0.01, P[-1] + d * 0.004, P[-1] + d * 0.02, P[-1] + d * 0.036, P[-1] + d * 0.047], [0.008, 0.014, 0.0185, 0.0155, 0.007], seg=16, per=3)), GOLD, "head", fuse=False, mirror=True, surface="leaf")


def add_face(b, tree):
    for s in (1, -1):
        p = so.Face(tree, H + (0.058, -0.075, -0.045), unit(0.85, -0.5, -0.1), s); b.add(f"smile{s}", cutout(p.at, so.stroke([(-0.062, -0.012), (-0.03, -0.014), (0.004, -0.006), (0.034, 0.008), (0.056, 0.03)], 0.006), 0.003, 0.008, 0.009), SMILE, "head", fuse=False, surface="skin")
        p = so.Face(tree, H + (0.02, -0.155, -0.008), unit(0.35, -0.93, 0.1), s); b.add(f"nostril{s}", cutout(p.at, so.oval(0.0042, 0.0055), 0.003, 0.008, 0.006), SMILE, "head", fuse=False, surface="skin")


EYE = [(-0.85, -0.95), (-1.02, -0.2), (-0.9, 0.55), (-0.45, 1.0), (0.2, 0.85), (0.8, 0.25), (1.08, -0.4), (0.5, -0.72), (-0.2, -0.98)]


def add_eyes(b, tree):
    ex.eyes_of(b, tree, H + (0.064, -0.058, 0.02), unit(0.85, -0.52, 0.1), (0.0315, 0.042), EYE, [(None, WHITE, None), (so.oval(0.52, 0.98, (-0.4, -0.1)), GOLD, None), (so.oval(0.27, 0.58, (-0.42, -0.08)), INK, None), (so.oval(0.15, 0.17, (-0.5, 0.34)), "#FFFFFF", None)],
               INK, brow=(0.12, 0.5), rim=1.11, line=0.2, fine=0.016, shut="#2F4A17", base=0.005)


def meganium(src, out, line=LONG):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_body(b); add_head(b); feelers(b, line); tree = b.skin(0.0078); add_face(b, tree); b.ahead()
    b.build(voxel=0.0078, smooth=5, band=0.006, wband=0.07)
    add_flower(b); b.build(name="flower")
    b.again(); add_eyes(b, tree); b.ahead()
    k.export(out)


if __name__ == "__main__":
    meganium(*args())
