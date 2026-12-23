# Floatzel (No. 419) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/floatzel.py -- <the export's Floatzel.glb> <out.glb>
# From its two pictures: Buizel (buizel.py, whose head and helpers it takes) grown up and sat back on its hips: a pear half
# as wide as it is tall on two small feet, a slim neck, a sly face with a fang, one tall swept pair of ears; the float a
# great yellow collar that stands behind the head, comes down over both shoulders and ends in two horns at the hips; cream
# forearms hooked over it, three blue blades hung from each; a long cream front with an orange drop, and two broad brushes.
# floatzel(src, out, stripes=2): the pale stripes across the back (the female has one, floatzelf.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, inside, smoothstep, unit, spline, outward, srgb, args, sibling

Z = sibling("buizel")
g, ramp, share, eyes5, cast_on, cutout, Place, follow = Z.g, Z.ramp, Z.share, Z.eyes5, Z.cast_on, Z.cutout, Z.Place, Z.follow
ORANGE, ORANGELT, ORANGEDK, CREAM, CREAMDK = Z.ORANGE, Z.ORANGELT, Z.ORANGEDK, Z.CREAM, Z.CREAMDK
YELLOW, YELLOWLT, YELLOWDK, BLUE, BLUEDK, INK = Z.YELLOW, Z.YELLOWLT, Z.YELLOWDK, Z.BLUE, Z.BLUEDK, Z.INK

HC, YAW, BIG = np.array([0.0, -0.045, 0.722]), -26, 1.16
FEET = {1: (0.125, -0.105, 16), -1: (-0.13, -0.135, -18)}
#            shoulder, elbow, wrist, hand
ARMS = {1: [(0.1, 0.0, 0.535), (0.196, 0.02, 0.445), (0.135, -0.125, 0.452), (0.083, -0.152, 0.462)], -1: [(-0.1, 0.0, 0.535), (-0.195, -0.012, 0.465), (-0.125, -0.135, 0.492), (-0.07, -0.15, 0.505)]}


def add_body(b):
    A = lambda n, s, c=ORANGE, bone="body", **kw: b.add(n, s, c, bone, **kw)
    V, F = tube([(0, 0.02, 0.2), (0, 0.01, 0.3), (0, 0.0, 0.4), (0, 0.0, 0.5), (0, -0.004, 0.58)], [0.188, 0.158, 0.115, 0.092, 0.076], seg=32); V[:, 1] *= 0.82; V[:, 2] = 0.2 + (V[:, 2] - 0.2) * np.where(V[:, 2] < 0.2, 0.8, 1)
    A("pear", (V, F))
    A("neck", tube([(0, -0.002, 0.55), (0, -0.014, 0.63), (0, -0.03, 0.7)], [0.08, 0.071, 0.074], seg=24), bone="head")
    A("haunch", ell((0.13, 0.0, 0.165), (0.098, 0.122, 0.112), rot=(0, 0, 10)), bone="leg{s}", mirror=True)
    for s, (x, y, w) in FEET.items():
        t = "R" if s > 0 else "L"; q = math.radians(w); d = np.array([math.sin(q), -math.cos(q), 0]); r = np.array([math.cos(q), math.sin(q), 0]); o = np.array([x, y, 0])
        A("ankle" + t, tube([(0.115 * s, -0.03, 0.11), o - d * 0.02 + (0, 0, 0.04)], [0.066, 0.034], seg=18), bone="leg" + t); A("sole" + t, ell(o + (0, 0, 0.026), (0.042, 0.056, 0.026), rot=(0, 0, w)), bone="leg" + t)
        for i in (-1, 0, 1):
            A(f"toe{t}{i}", ell(o + d * (0.05 - 0.009 * abs(i)) + r * i * 0.026 + (0, 0, 0.019), (0.0165, 0.026, 0.019), rot=(0, 0, w + 14 * i), sub=3), bone="leg" + t)
    A("root", tube([(0, 0.1, 0.15), (0.04, 0.18, 0.14)], [0.085, 0.075]), bone="tail")
    b.paint(lambda P: 0.45 * inside(P[:, 2] - 0.13, 0.06), ORANGEDK); b.paint(lambda P: 0.4 * smoothstep(0.0, 0.1, P[:, 1]) * inside(P[:, 2] - 0.6, 0.04), ORANGEDK, on=["pear", "haunch"])
    half = lambda z: np.interp(z, [0.105, 0.112, 0.13, 0.165, 0.21, 0.26, 0.32, 0.4, 0.5, 0.58, 0.75], [0, 0.03, 0.062, 0.092, 0.107, 0.104, 0.086, 0.064, 0.055, 0.055, 0.06])
    front = lambda P: inside(np.abs(P[:, 0]) - half(P[:, 2]), 0.0055) * (P[:, 1] < 0.0)
    trunk = ["pear", "neck", "haunch"]; b.paint(front, CREAM, on=trunk); b.paint(lambda P: 0.4 * front(P) * np.maximum(inside(P[:, 2] - 0.16, 0.05), smoothstep(0.54, 0.62, P[:, 2])), CREAMDK, on=trunk)


def add_float(b):
    """The collar: one fat tube from hip to hip by way of the nape, its two ends drawn to blunt horns."""
    H = [(0.0, 0.1, 0.706), (0.068, 0.08, 0.702), (0.113, 0.022, 0.655), (0.121, -0.032, 0.565), (0.124, -0.055, 0.47), (0.148, -0.058, 0.375), (0.186, -0.02, 0.28), (0.212, 0.05, 0.215)]
    P = [(-x, y, z) for x, y, z in H[:0:-1]] + H; R = [0.047, 0.051, 0.052, 0.051, 0.05, 0.047, 0.039, 0.016]; R = R[:0:-1] + R
    V, F = outward(tube(P, R, seg=22, per=7)); L = spline(P, n=240); j = np.argmin(((V[:, None] - L[None]) ** 2).sum(2), 1); n = V - L[j]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    b.add("float", (V, F), None, "body", tint=ramp(n @ unit(0.15, -0.5, 0.8), [(-1, YELLOWDK), (-0.2, YELLOW), (0.7, YELLOWLT), (1, "#FCE75E")]), fuse=False, surface="plastic")


def add_ears(b, h):
    """One tall pair, swept back together like a crest."""
    P = [(0.034, 0.012, 0.06), (0.043, 0.04, 0.115), (0.044, 0.078, 0.168), (0.036, 0.112, 0.212)]
    for s, t in ((1, "R"), (-1, "L")):
        V, F = blade([(x * s, y, z) for x, y, z in P], [0.042, 0.038, 0.0245, 0.005], (0.8 * s, -0.6, 0.0), 0.62); h.add("ear" + t, (V, F), ORANGE, bone="ear" + t)


def add_arms(b):
    for s, P in ARMS.items():
        t = "R" if s > 0 else "L"; S, E, W, H = [np.array(p) for p in P]; A = "arm" + t
        b.add("sleeve" + t, tube([S * (0.75, 1, 1), S, (S + E) / 2 + (0.012 * s, 0.004, 0.01), E], [0.045, 0.048, 0.044, 0.041], seg=18), ORANGE, A)
        b.add("fore" + t, tube([E, (E + W) / 2 + (0.008 * s, 0, 0), W, H], [0.0415, 0.042, 0.035, 0.034], seg=20), CREAM, A); cut = E - (W - E) * 0.16
        b.paint(lambda P, c=cut, s=s: inside(np.linalg.norm(P - c, axis=1) - 0.066, 0.004) * (P[:, 0] * s > 0), ORANGE, on=["fore" + t])
        f = unit(*(H - W)); up = np.array([0, 0, 1.0]); fw = unit(*(np.array([0, -1.0, 0]) - f * (-f[1])))
        for i, z in enumerate((0.021, 0.001, -0.019)):                                        # three blunt fingers hooked over the float's edge
            p = H + up * z + f * 0.006; b.add(f"finger{t}{i}", outward(tube([p, p + f * 0.026 + fw * 0.006, p + f * 0.041 - fw * 0.008], [0.0155, 0.0145, 0.011], seg=12, per=4)), CREAM, A, fuse=False, surface="fur")
        g_ = unit(*(W - E))
        n = unit(*np.cross(g_, up)); n = n if n @ np.array([0.4 * s, -0.9, 0]) > 0 else -n
        for i, (q, L, lean) in enumerate(((0.14, 0.142, 0.05), (0.42, 0.168, 0.0), (0.7, 0.15, -0.04))):   # the blades: three broad leaves, the middle one longest
            p = E + (W - E) * q + n * (0.03 + 0.004 * (i == 1)) + (0, 0, -0.012); d = unit(*(np.array([0, 0, -1.0]) + n * 0.2 - g_ * lean)); w = np.array([0.6, 1, 0.92, 0.55, 0.08]) * 0.037
            X = np.array([p, p + d * L * 0.3, p + d * L * 0.6, p + d * L * 0.86, p + d * L]); sh = outward(blade(X, w, n, 0.26)); v = np.clip((sh[0] - p) @ d / L, 0, 1)
            b.add(f"blade{t}{i}", sh, None, A, tint=ramp(v, [(0, BLUEDK), (0.25, BLUE if i != 1 else "#2C98CB"), (1, "#5AC2EA" if i != 1 else "#46B2E0")]), fuse=False, surface="skin")


DROP = [(0, 1.0), (0.2, 0.55), (0.5, 0.05)] + [(0.62 * math.cos(a), -0.38 + 0.6 * math.sin(a)) for a in np.linspace(0.25, -math.pi - 0.25, 15)] + [(-0.5, 0.05), (-0.2, 0.55)]
EYE = [(-0.95, -0.3), (-0.85, 0.22), (-0.45, 0.6), (0.1, 0.84), (0.66, 1.0), (0.95, 0.7), (1.0, 0.0), (0.8, -0.62), (0.35, -0.96), (-0.2, -0.98), (-0.7, -0.75)]
EYE = [tuple(p) for p in spline([(*p, 0) for p in EYE], per=4, closed=True)[:, :2]]


def eye(u, v):
    mix = lambda c, d, col, e: c * (1 - inside(d - 1, e)[:, None]) + srgb(col)[None] * inside(d - 1, e)[:, None]
    c = mix(np.tile(srgb("#F4F3F0"), (len(u), 1)), np.hypot((u + 0.2) / 0.55, (v + 0.06) / 0.84), "#15100E", 0.06)
    return mix(c, np.hypot((u + 0.26) / 0.22, (v - 0.26) / 0.22), "#FFFFFF", 0.15)


def floatzel(src, out, stripes=2):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    add_body(b); h = Place(b, HC, g=BIG, yaw=YAW, pitch=-1); Z.skull(b, h); add_ears(b, h); tree = b.skin(0.0085, 4)
    for s in (1, -1):
        Z.spot(b, h, tree, f"dot{s}", (0.04 * s, -0.062, 0.072), (0.4 * s, -0.75, 0.52), Z.oval(0.0265, 0.0175, 20 * s))
        for i, (a0, a1, z0, z1, r) in enumerate(((72, 104, -0.003, 0.012, 0.0068), (80, 112, -0.03, -0.024, 0.0068))):      # two dark barbs behind the cheek
            Z.strokes(b, h, tree, f"barb{i}{s}", [(s * a0, z0), (s * (a0 + a1) / 2, (z0 + z1) / 2 - 0.003), (s * a1, z1)], r, y0=-0.02, ends=0.12)
        Z.strokes(b, h, tree, f"lip{s}", [(0, -0.056), (22 * s, -0.0655), (44 * s, -0.063), (62 * s, -0.05), (68 * s, -0.041)], 0.0031, colour="#4A2C14", y0=-0.085)
        q = tree.ray_cast(Vector(h.at((0.3 * s, -0.112, -0.062))), Vector(h.way((-s, 0, 0)))); p = np.array(q[0]) + h.way((s, 0, 0)) * 0.001
        b.add(f"fang{s}", outward(tube([p + (0, 0, 0.004), p - (0, 0, 0.011), p - (0, 0, 0.024)], [0.0078, 0.006, 0.001], seg=9, per=3)), "#F6F6F4", "head", fuse=False, surface="shell")
    for i in range(stripes):
        Z.stripe(b, tree, f"stripe{i}", (0, 0.0, (0.5, 0.415)[i]), (0, 0, 1), (0, 1, 0), 0.0195, a=66, lift=0.003)
    at = cast_on(tree, (0, -1, 0.12), o=(0, -0.15, 0.24)); b.add("drop", cutout(at, [(u * 0.053, v * 0.072) for u, v in DROP], 0.0032, 0.008, 0.02), ORANGE, "body", fuse=False, surface="fur")
    add_float(b)
    A = [(0, 0.11, 0.15), (0.095, 0.195, 0.125), (0.19, 0.255, 0.165), (0.265, 0.295, 0.25), (0.33, 0.315, 0.355)]; B = [(0, 0.11, 0.15), (0.03, 0.225, 0.155), (0.075, 0.315, 0.225), (0.115, 0.36, 0.325), (0.165, 0.385, 0.44)]
    Z.tails(b, (A, B), [0.068, 0.064, 0.0615, 0.05, 0.004], ((-0.3, 0, 1), (-0.5, 0, 0.9)), dip=0.62, teeth=0.13)
    ob = follow(k, lambda: b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.03), ("stripe", "drop"))
    P = [h.at((0.066 * s, -0.082, 0.012)) for s in (1, -1)]; N = [h.way((0.8 * s, -0.62, 0.14)) for s in (1, -1)]
    eyes5(b, k.name, list(zip(P, N)), (0.0335, 0.0405), EYE, eye, ORANGE, INK, rim=INK, rimwide=1.15, cut=(0.22, 0.6), shut=0.95, lw=0.15)
    add_arms(b); ob = b.build(voxel=0.0078, smooth=4, band=0.004, wband=0.03, name="arms"); share(ob, "armR", "body", 0.5); share(ob, "armL", "body", 0.5)
    k.export(out)


if __name__ == "__main__":
    floatzel(*args())
