# Infernape sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/infernape.py -- <the export's Infernape.glb> <out.glb>
#
# Monferno grown (monferno.py, whose hands, fire and face patches these are). From the 3D picture: a fighter sunk between
# its knees, chest thrown forward, head carried low before it, arms hanging wide to the height of its shins. A crown of
# fire is the largest thing it has: it rises yellow from the brow, swells orange over the skull and streams red to one
# side, as long as two of its heads. The skull and trunk are white fur that breaks into spikes at the brow and in a skirt
# round the waist; a red mask comes to a point between yellow eyes; great pointed ears lined with blue; golden domes,
# each with its spiral, on shoulders, breast, knees and the backs of the wrists, where the gold runs up the forearm like
# a flame; white shins that end in spikes behind the heel; blue hands and feet.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, sheet, polygon, srgb, inside, unit, eye_look, spline, outward, sibling, args

r, m = sibling("riolu"), sibling("monferno")
put, ball, foot, paw = r.put, r.ball, r.foot, r.paw
hand, face_patch, on_round, burn = m.hand, m.face_patch, m.on_round, m.burn
kirinine = sibling("kirinine")
lick = kirinine.lick
steady = sibling("tripluma").steady

ORANGE, WHITE, WHITE2, GOLD, GOLD2, BLUE, RED = "#E8650F", "#ECE8DF", "#D6D1C7", "#F6D23C", "#94701C", "#0D5A9C", "#DE2230"
INK, YELLOW, FLAME, SCARLET = "#231310", "#FFC90A", "#FF7D14", "#FF3218"
VOXEL, SMOOTH = 0.0096, 4

H, HR = np.array([0, -0.115, 0.985]), np.array([0.166, 0.156, 0.152])
JOINTS = {1: dict(S=(0.186, -0.03, 0.8), E=(0.366, 0.035, 0.625), W=(0.466, -0.052, 0.462), C=(0.498, -0.092, 0.396), hip=(0.108, 0.036, 0.398), knee=(0.308, -0.088, 0.345), ankle=(0.302, 0.046, 0.108), yaw=30),
          -1: dict(S=(0.186, -0.036, 0.8), E=(0.37, 0.008, 0.625), W=(0.458, -0.118, 0.486), C=(0.48, -0.17, 0.43), hip=(0.108, 0.026, 0.398), knee=(0.298, -0.132, 0.35), ankle=(0.288, -0.016, 0.108), yaw=20)}


class Grown:
    """The kit seen through a glass: whatever is written on it comes out f times as large about c (a head drawn at one
    size and wanted a tenth larger, its paint, patches and all), and moved by to."""
    def __init__(self, k, c, f, to=(0, 0, 0)):
        self.k, self.c, self.f, self.to = k, np.array(c, float), f, np.array(to, float)

    def __getattr__(self, name):
        return getattr(self.k, name)

    def at(self, p):
        return self.c + (np.asarray(p, float) - self.c) * self.f + self.to

    def add(self, name, shape, *a, **kw):
        self.k.add(name, (self.at(shape[0]), shape[1]), *a, **kw)

    def paint(self, mask, *a, **kw):
        self.k.paint(lambda P: mask(self.c + (P - self.to - self.c) / self.f), *a, **kw)

    def decal(self, c, n, half, *a, **kw):
        self.k.decal(self.at(c), n, (half[0] * self.f, half[1] * self.f), *a, **kw)


GROW, ABOUT = 1.12, (0, -0.07, 0.862)                                  # the head and its fire, against how they are written
SINK = 0.075                                                           # the trunk hangs this much under the skeleton's own height, between the knees


def dome(k, s, name, c, n, R, deep, bone, up=(0, 0, 1.0), turns=1.55, hand=1):
    """A golden dome and the spiral engraved on it, wound out from its middle."""
    c, n = np.array(c, float), unit(*n); x = unit(*np.cross(up, n)); z = np.cross(n, x)
    V, F = ell((0, 0, 0), (R, deep, R), sub=3)
    put(k, s, name, outward((V @ np.stack([x, n, z]) + c, F)), GOLD, bone, fuse=False, surface="metal")
    q = np.linspace(0, 1, 34); t = 0.9 + hand * 2 * math.pi * turns * q; w = 0.14 + 0.6 * q
    P = [c + (x * math.cos(a) + z * math.sin(a)) * R * b + n * (deep * math.sqrt(1 - b * b) + 0.001) for a, b in zip(t, w)]
    put(k, s, name + "line", outward(tube(P, np.interp(q, [0, 0.15, 0.85, 1], [0.003, 0.0068, 0.0068, 0.003]), seg=7, per=1)), GOLD2, bone, fuse=False, surface="skin")


def add_body(k):
    k.add("pelvis", ell((0, 0.034, 0.5), (0.126, 0.108, 0.082)), ORANGE, "body")
    k.add("waist", tube([(0, 0.03, 0.55), (0, 0.006, 0.63), (0, -0.026, 0.7)], [0.106, 0.103, 0.12]), WHITE, "body")
    k.add("chest", ell((0, -0.036, 0.75), (0.158, 0.118, 0.104), rot=(16, 0, 0)), WHITE, "body")
    k.add("trapeze", tube([(0, -0.03, 0.8), (0, -0.075, 0.9)], [0.105, 0.09]), WHITE, "body")
    # the skirt: two rounds of fur spikes standing out from the waist, the upper wider
    for j, (z, n, L, w, out, turn) in enumerate(((0.555, 13, 0.135, 0.04, 0.55, 0.0), (0.592, 13, 0.125, 0.038, 1.15, 0.5))):
        for i in range(n):
            a = 2 * math.pi * (i + turn) / n; o = np.array([math.sin(a), -math.cos(a), 0])
            q = L * (1 + 0.16 * ((i * 5) % 3 - 1))
            b = np.array([0, 0.028, z]) + o * (0.078, 0.07, 0); d = unit(*(o * out + (0, 0, -1)))
            k.add(f"fur{j}{i}", lick([b, b + d * q * 0.4 + o * 0.012, b + d * q * 0.74 + o * 0.014, b + d * q + o * 0.03], [w, w * 1.02, w * 0.6, 0.002], unit(*(o + (0, 0, out))), 0.5), WHITE if j else WHITE2, "body", fuse=False)
    for s in (1, -1):
        dome(k, s, "breast", (0.103, -0.11, 0.704), (0.8, -1, -0.08), 0.062, 0.018, "body", hand=-1, turns=1.2)
    # the tail: out from under the skirt to one side, up, and over at its end
    k.add("tail", tube([(0, 0.1, 0.5), (0.05, 0.215, 0.425), (0.15, 0.32, 0.425), (0.235, 0.37, 0.53), (0.275, 0.385, 0.66), (0.33, 0.39, 0.765), (0.41, 0.375, 0.8)], [0.048, 0.04, 0.037, 0.036, 0.035, 0.034, 0.033], seg=16), ORANGE, "tail")


def add_stripe(k):
    """The gold that joins the two spirals of the breast round behind, and the fur of the back lying in locks over the
    shoulders: laid on the trunk alone, so before the arms are on it."""
    tree = kirinine.surface_of(k, VOXEL, SMOOTH)
    def on(a, z, lift):
        o = np.array([math.sin(a), -math.cos(a), 0.0]); c = np.array([0, -0.01, z - SINK])
        h = tree.ray_cast(Vector(c + o * 0.24), Vector(-o)); q, n = np.array(h[0]), np.array(h[1])
        return q + n * lift, n
    A = np.linspace(math.radians(52), math.radians(308), 45); w = np.array([-1, -0.5, 0, 0.5, 1])
    mid = np.interp(np.degrees(A), [52, 85, 125, 180, 235, 275, 308], [0.708, 0.7, 0.722, 0.735, 0.722, 0.7, 0.708])
    G = np.array([[on(a, z + 0.0215 * t, 0.003)[0] for t in w] for a, z in zip(A, mid)])
    k.add("stripe", outward(sheet(lambda u, v: G, len(A), 5, 0.014)), GOLD, "body", fuse=False, surface="metal")
    for j, (z, row, L, wd) in enumerate(((0.79, (-44, -15, 15, 44), 0.085, 0.03), (0.85, (-52, -18, 18, 52), 0.085, 0.031), (0.905, (-32, 0, 32), 0.08, 0.03))):
        for i, a in enumerate(row):
            p, n = on(math.radians(180 + a), z, 0.0); d = np.array([-0.16 * math.sin(math.radians(a)), 0, -1.0]); d = unit(*(d - n * (n @ d)))
            k.add(f"nape{j}{i}", lick([p - d * L * 0.25 - n * wd * 0.35, p + d * L * 0.25 + n * 0.002, p + d * L * 0.65 + n * 0.006, p + d * L + n * 0.02], [wd * 0.8, wd, wd * 0.66, 0.002], n, 0.5), WHITE if (i + j) % 2 else WHITE2, "body", fuse=False)


def add_legs(k):
    for s, J in JOINTS.items():
        hip, kn, an = (np.array(J[n]) for n in ("hip", "knee", "ankle")); mi = np.array([s, 1, 1.0])
        put(k, s, "thigh", tube([hip, (hip + kn) / 2 + (0, 0, 0.008), kn], [0.088, 0.077, 0.064]), ORANGE, "leg{s}")
        put(k, s, "shin", tube([kn + (0, 0.008, -0.02), (kn + an) / 2 + (0.004, 0.004, 0), an + (0, 0, 0.01), an - (0, 0.006, 0.03)], [0.056, 0.056, 0.067, 0.068]), WHITE, "leg{s}")
        k.paint(lambda P, c=(kn + (0, 0.008, -0.035)) * mi, s=s: inside((P - c) @ unit(0, -0.35, 1), 0.0035) * ((P[:, 0] - c[0]) * s > -0.066) * (P[:, 2] < 0.4), WHITE, on=["thigh", "shin"])
        d = unit(*(kn - hip))
        dome(k, s, "knee", kn + (0.008, -0.038, 0.004), (0.35, -1, 0.12), 0.08, 0.042, "leg{s}", hand=-1)
        foot(k, s, "foot", an[0], an[1] + 0.02, J["yaw"], 0.097, BLUE, "leg{s}", toes=(-0.74, -0.26, 0.24, 0.72), high=0.56)
        # the shin's fur: a ragged cuff over the foot, long spikes behind the heel
        q0 = math.radians(J["yaw"]); f = np.array([math.sin(q0), -math.cos(q0), 0]); e = np.array([math.cos(q0), math.sin(q0), 0])
        for i, (a, z, L, w, lift) in enumerate(((180, 0.115, 0.115, 0.034, 0.1), (142, 0.075, 0.1, 0.03, -0.1), (218, 0.075, 0.1, 0.03, -0.1), (162, 0.165, 0.095, 0.028, 0.45), (100, 0.082, 0.062, 0.03, -0.75), (260, 0.082, 0.062, 0.03, -0.75), (58, 0.086, 0.052, 0.03, -1.3), (302, 0.086, 0.052, 0.03, -1.3), (0, 0.09, 0.05, 0.032, -1.3))):
            t = math.radians(a); o = f * math.cos(t) + e * math.sin(t); g = unit(*(o + (0, 0, lift)))
            b = np.array([an[0], an[1], z]) + o * 0.04
            put(k, s, f"cuff{i}", lick([b, b + g * L * 0.45, b + g * L * 0.76, b + g * L], [w, w * 0.92, w * 0.52, 0.002], unit(*(np.cross(g, np.cross((0, 0, 1.0), o)))), 0.6), WHITE, "leg{s}", fuse=False)


def add_arms(k):
    for s, J in JOINTS.items():
        S, E, W, C = (np.array(J[n]) for n in "SEWC"); mi = np.array([s, 1, 1.0])
        put(k, s, "arm", tube([S, (S + E) / 2 + (0.006, 0, 0.006), E, (E + W) / 2 + (0.006, 0.004, 0), W], [0.062, 0.055, 0.05, 0.05, 0.05]), ORANGE, "arm{s}")
        dome(k, s, "shoulder", S + (0.022, -0.012, 0.022), (0.72, -0.62, 0.42), 0.11, 0.068, "arm{s}", turns=1.45, hand=-1)
        # the fur of the elbow
        back = unit(0.45, 0.85, 0.1)
        for i, (t, L, w) in enumerate(((0.92, 0.085, 0.028), (1.14, 0.07, 0.024))):
            b = (S + (E - S) * t if t <= 1 else E + (W - E) * (t - 1)) + back * 0.024; g = unit(*(back * 0.75 + unit(*(S - E)) * 0.7))
            put(k, s, f"elbow{i}", lick([b, b + g * L * 0.5, b + g * L], [w, w * 0.72, 0.002], np.cross(back, unit(*(E - S))), 0.6), ORANGE, "arm{s}", fuse=False)
        # the bracer: gold round the wrist that climbs the outer forearm in two tongues, the dome at its foot
        u = unit(*(E - W)); o = unit(0.8, -0.55, 0.3); o = unit(*(o - u * (o @ u))); x = np.cross(u, o)
        put(k, s, "bracer", tube([W - u * 0.02, W + u * 0.02, W + u * 0.065], [0.06, 0.067, 0.057]), GOLD, "arm{s}", surface="metal")
        for i, (a, L, w) in enumerate(((0.0, 0.2, 0.046), (0.9, 0.13, 0.034), (-0.95, 0.12, 0.034))):
            g = o * math.cos(a) + x * math.sin(a); b = W + u * 0.03 + g * 0.028
            put(k, s, f"tongue{i}", lick([b, b + u * L * 0.35 + g * 0.012, b + u * L * 0.7 + g * 0.008, b + u * L + g * 0.034], [w, w * 0.92, w * 0.5, 0.002], g, 0.6), GOLD, "arm{s}", fuse=False, surface="metal")
        dome(k, s, "wrist", W + o * 0.038 - u * 0.004, o, 0.073, 0.042, "arm{s}", up=u, hand=-1, turns=1.4)
        d = unit(*(C - W))
        if s > 0:
            hand(k, s, "hand", C, d, o, 0.062, BLUE, "arm{s}", spread=0.6, curl=0.3, long=1.95, thick=0.33, thumb=-1)
        else:
            paw(k, s, "hand", C + d * 0.01, unit(*(d + (0, -0.25, 0))), o, 0.074, BLUE, "arm{s}", toes=(-0.78, -0.27, 0.27, 0.78), reach=0.62, thumb=-1)


def add_head(k):
    k.add("head", ell(H, HR), WHITE, "head")
    k.add("face", ell(H + (0, -0.052, -0.05), (0.132, 0.118, 0.098)), ORANGE, "head")
    k.add("muzzle", ell(H + (0, -0.118, -0.082), (0.088, 0.078, 0.058)), ORANGE, "head")
    a = lambda P: r.round_axis(P, H)
    k.paint(lambda P: inside(a(P) - np.interp(P[:, 2], [0.84, 0.9, 0.96, 1.02], [1.5, 1.12, 0.98, 0.86]), 0.03) * inside(P[:, 2] - 0.968 - 0.09 * a(P), 0.006) * (P[:, 1] < -0.06), ORANGE, on=["head", "face", "muzzle", "trapeze"])
    k.paint(lambda P: (1 - inside(a(P) - np.interp(P[:, 2], [0.84, 0.9, 0.96, 1.02], [1.5, 1.12, 0.98, 0.86]), 0.03)) * (P[:, 2] > 0.86), WHITE, on=["face", "head"])
    # the mask: a red brow each side that falls to one point on the nose
    edge = spline([(0.0, 0.922, 0), (0.2, 0.95, 0), (0.42, 0.983, 0), (0.62, 1.004, 0), (0.82, 1.006, 0), (0.96, 1.03, 0), (0.94, 1.066, 0), (0.78, 1.088, 0), (0.55, 1.08, 0), (0.32, 1.043, 0), (0.14, 1.0, 0), (0.0, 0.972, 0)], per=4)
    edge = [(q[0], q[1]) for q in edge]
    face_patch(k, H, HR * (1.0, 1.03, 1.0), (0.0, 0.955), [(0, 0.908), (0.14, 0.937), (0.22, 0.965), (0.18, 1.006), (0, 0.97), (-0.18, 1.006), (-0.22, 0.965), (-0.14, 0.937)], RED, 0.0042, n=(0, -1, 0))
    for s in (1, -1):
        face_patch(k, H, HR * (1.0, 1.03, 1.0), (0.46, 1.022), edge, RED, 0.005, side=s)
        k.decal((0.019 * s, H[1] - 0.22, 0.913), unit(0.35 * s, -1, 0.5), (0.0075, 0.01), INK, eps=0.004, rings=5, segs=24)
    # the ears: long, pointed, blue within
    for s in (1, -1):
        n = unit(0.42, -0.9, 0.05)
        put(k, s, "ear", blade([(0.135, -0.1, 0.945), (0.186, -0.082, 1.0), (0.222, -0.068, 1.07), (0.243, -0.058, 1.135), (0.253, -0.054, 1.175)], [0.04, 0.066, 0.06, 0.031, 0.004], n, 0.42), ORANGE, "head")
        c = np.array([0.207, -0.092, 1.05]); up = unit(0.31, 0.1, 1.0)
        k.decal(c * (s, 1, 1), n * (s, 1, 1), (0.031, 0.075), BLUE, up=up * (s, 1, 1), eps=0.004, rings=12, segs=60, outline=(lambda o: o if s > 0 else (lambda t: o(math.pi - t)))(polygon([(0.25, 1.0), (0.85, 0.35), (0.95, -0.2), (0.45, -0.8), (-0.1, -1.0), (-0.75, -0.6), (-0.95, 0.0), (-0.55, 0.55)])))
    # the brow's white spikes, thrown up into the fire, and the cheeks' thrown back
    for i, (x, z, d, L, w) in enumerate(((0.0, 1.1, (0.0, 0.06, 1), 0.07, 0.03), (0.052, 1.102, (0.2, 0.15, 1), 0.105, 0.032), (0.1, 1.088, (0.45, 0.25, 1), 0.115, 0.033), (0.135, 1.05, (0.75, 0.45, 0.9), 0.1, 0.03))):
        for s in ((1, -1) if x else (1,)):
            p = np.array([x, H[1] - HR[1] * math.sqrt(max(1 - (x / HR[0]) ** 2 - ((z - H[2]) / HR[2]) ** 2, 0.0)), z]); g = unit(*d)
            put(k, s, f"brow{i}", lick([p - g * 0.03 + (0, 0.022, 0), p + g * L * 0.35, p + g * L * 0.7, p + g * L], [w, w * 0.92, w * 0.5, 0.002], unit(x * 4, -1, 0.3), 0.6), WHITE, "head", fuse=False)
    for i, (p, d, L, w) in enumerate((((0.13, -0.075, 0.9), (0.6, 0.75, -0.5), 0.115, 0.036), ((0.1, -0.03, 0.88), (0.35, 0.8, -0.75), 0.11, 0.036), ((0.145, -0.03, 0.97), (0.5, 0.95, 0.0), 0.11, 0.034))):
        for s in (1, -1):
            p, g = np.array(p), unit(*d)
            put(k, s, f"cheek{i}", lick([p - g * 0.03, p + g * L * 0.4, p + g * L * 0.72, p + g * L], [w, w, w * 0.55, 0.002], unit(*np.cross(g, (0, 0, 1.0))), 0.6), WHITE, "head", fuse=False)


def add_smirk(k):
    """The line of the mouth, low on the muzzle, climbing one cheek: traced on the fused face, so that it lies on it."""
    tree = kirinine.surface_of(k, VOXEL, SMOOTH)
    P = []
    for t in np.linspace(-0.75, 1.0, 15):
        x = 0.112 * t; z = 0.878 - SINK + 0.02 * t * t + (0.034 * max(t - 0.35, 0) ** 1.5 / 0.52 if t > 0.35 else 0)
        o = Vector((x, -1.0, z)); h = tree.ray_cast(o, Vector(unit(0, 1, 0.0)))
        if h[0] is not None:
            P.append(np.array(h[0]) + np.array(h[1]) * 0.0015)
    k.add("smirk", outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.2, 0.85, 1], [0.002, 0.0052, 0.0052, 0.002]), seg=7, per=2)), INK, "head", fuse=False)


FIRE = [(0.012, -0.07, 1.185), (0.05, 0.04, 1.18), (0.11, 0.16, 1.165), (0.18, 0.27, 1.17), (0.25, 0.365, 1.17), (0.325, 0.45, 1.205), (0.395, 0.52, 1.265)]


def add_fire(k):
    """The crown of fire, a mesh of its own: a river of flame over the skull and away to one side. The clips swell and
    shrink the flame's bone to between a half and one and a half about the crown, so what sits on the brow is the head's."""
    face = unit(0.4, -0.75, 0.35)
    gl = dict(surface="glow")
    k.add("river", blade(FIRE, [0.118, 0.115, 0.1, 0.092, 0.074, 0.046, 0.008], face, 0.8), YELLOW, "flame", **gl)
    k.add("front", blade([(0.0, -0.205, 1.1), (0.0, -0.165, 1.15), (0.012, -0.07, 1.18)], [0.05, 0.09, 0.118], face, 0.8), YELLOW, "head", **gl)
    k.add("cap", ell((0, -0.085, 1.09), (0.148, 0.128, 0.105)), YELLOW, "head", **gl)
    side = lambda P, R, bone="flame": k.add(f"lick{len(k.parts)}", blade(P, R, face, 0.6), YELLOW, bone, **gl)
    side([(0.03, -0.02, 1.21), (0.055, 0.03, 1.27), (0.085, 0.085, 1.295), (0.13, 0.145, 1.335)], [0.075, 0.055, 0.03, 0.008])
    side([(0.0, -0.13, 1.185), (0.005, -0.09, 1.245), (0.03, -0.04, 1.275)], [0.06, 0.045, 0.008], "head")
    side([(0.19, 0.28, 1.21), (0.24, 0.34, 1.265), (0.305, 0.39, 1.3)], [0.06, 0.036, 0.008])
    side([(0.24, 0.36, 1.13), (0.31, 0.43, 1.105), (0.39, 0.48, 1.125)], [0.06, 0.036, 0.008])
    side([(0.12, 0.19, 1.11), (0.16, 0.255, 1.06), (0.21, 0.305, 1.045)], [0.065, 0.042, 0.008])
    side([(-0.06, 0.0, 1.1), (-0.075, 0.08, 1.05), (-0.06, 0.15, 1.035)], [0.075, 0.05, 0.008], "head")
    side([(0.04, 0.04, 1.08), (0.05, 0.115, 1.02), (0.075, 0.165, 1.0)], [0.08, 0.05, 0.008], "head")
    L = spline([(0.0, -0.205, 1.1), (0.0, -0.15, 1.15)] + FIRE, per=10); c = np.linspace(0, 1, len(L))
    def along(P):
        return np.concatenate([c[np.argmin(((Q[:, None] - L[None]) ** 2).sum(2), axis=1)] for Q in np.array_split(P, 40)]) + 0.9 * np.clip(P[:, 2] - 1.21, 0, 1)
    burn(k, along, [(0, YELLOW), (0.12, YELLOW), (0.36, FLAME), (0.56, SCARLET)])
    k.build(voxel=0.0105, smooth=3, band=0.01, wband=0.09, name="Fire")


GLARE = [(-1.0, -0.72), (-0.35, -0.1), (0.3, 0.46), (0.86, 0.92)] + [tuple(p[:2]) for p in spline([(0.86, 0.92, 0), (1.0, 0.4, 0), (0.86, -0.22, 0), (0.48, -0.68, 0), (-0.05, -0.88, 0), (-0.55, -0.9, 0), (-1.0, -0.72, 0)], per=4)[1:-1]]


def eye(u, v):
    c = np.tile(srgb("#FBDC3A"), (len(u), 1))
    q = np.hypot((u - 0.1) / 0.42, (v + 0.12) / 0.62)
    for d, col, e in ((q - 1, "#0B3F70", 0.08), (q - 0.78, "#1C6FBE", 0.08), (q - 0.42, INK, 0.08), (np.hypot((u - 0.0) / 0.14, (v - 0.08) / 0.18) - 1, "#FFFFFF", 0.12)):
        w = inside(d, e)[:, None]
        c = c * (1 - w) + srgb(col) * w
    return c


def infernape(src, out):
    k = Kit(src, coat="fur")
    low = Grown(k, (0, 0, 0), 1.0, (0, 0, -SINK))
    add_body(low)
    add_stripe(k)
    add_legs(k)
    add_arms(low)
    head = Grown(k, ABOUT, GROW, (0, 0, -SINK))
    add_head(head)
    add_smirk(k)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.007, wband=0.028)
    add_fire(head)
    E = []
    for s in (1, -1):
        p = head.at(on_round(H, HR, 0.5, 0.968, side=s)); n = unit(0.5 * s, -0.86, 0.02)
        E.append((steady(k, p, n, reach=0.003), n))
    def lay(state):
        shown = state in ("Open", "Fierce")
        f = eye_look(state, eye, srgb(ORANGE), srgb(INK), line=0.17)
        for s, (p, n) in zip((1, -1), E):
            o = polygon([(s * u, v) for u, v in GLARE][::s])
            if shown:
                k.decal(p, n, (0.0595, 0.047), INK, eps=0.0065, rings=24, segs=72, outline=o)
            k.decal(p, n, (0.052, 0.04), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.0085, rings=26, segs=80, outline=o)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    infernape(*args())
