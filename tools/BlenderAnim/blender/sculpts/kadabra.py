# Kadabra sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kadabra.py -- <the export's Kadabra.glb> <out.glb>
#
# From the 3D picture: a fox of a conjurer squatting like a frog. A great golden pot of a belly hangs between bent legs and
# runs on behind, past a brown band, into a tail as thick as itself that dwindles and flicks up at its end; over it a brown
# breastplate and two brown sleeves that stand open round thin arms; a small pointed head with tall ears, a red star on its
# brow, narrow white eyes and a moustache of two broad locks that sweep back from the nose and hang to the belly; three red
# waves on the belly; big clawed hands, one up and open, the other holding a silver spoon; knobbed knees, long toes.
#
# The head's frame, the claws, the grip, the spoon and the locks are the line's: alakazam.py and the females take them here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, lathe, polygon, srgb, inside, smoothstep, unit, on_ell, spline, frames, outward, sibling, args

r, mp = sibling("riolu"), sibling("machop")
put, ball, sweep, lay_look = r.put, r.ball, r.sweep, mp.lay_look
surface_of = sibling("kirinine").surface_of
steady = sibling("tripluma").steady

GOLD, GOLDDK, GOLDLT = "#D39C12", "#A87608", "#E9B62C"
BROWN, BROWNDK, BROWNLT = "#845C4B", "#5F4136", "#9C715D"
SILVER, SILVERDK, CLAW, STAR, INK = "#C6D0CA", "#93A19B", "#DAD9D3", "#EE7F8C", "#1E1712"
VOXEL, SMOOTH = 0.0082, 4


# ---- the line's helpers -----------------------------------------------------------------------------------------------
class Turned:
    """A head written looking straight ahead, laid on the body turned by yaw (degrees, toward +X) and nodded down by nod about
    the place c. at() and to() turn a place and a direction; add() a part, on both sides with mirror=True."""

    def __init__(self, k, c, yaw=0.0, nod=0.0, bone="head"):
        self.k, self.c, self.bone = k, np.array(c, float), bone
        a, b = math.radians(yaw), math.radians(nod)
        self.M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]]) @ np.array([[1.0, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])

    def at(self, P):
        return self.c + (np.asarray(P, float) - self.c) @ self.M.T

    def to(self, d):
        return np.asarray(d, float) @ self.M.T

    def back(self, P):
        return self.c + (np.asarray(P, float) - self.c) @ self.M

    def add(self, name, shape, colour, mirror=False, bone=None, **kw):
        bone = bone or self.bone; V, F = shape; V = np.asarray(V, float)
        self.k.add(name + ("R" if mirror else ""), (self.at(V), F), colour, bone.format(s="R"), **kw)
        if mirror:
            self.k.add(name + "L", (self.at(V * (-1, 1, 1)), [list(f)[::-1] for f in F]), colour, bone.format(s="L"), **kw)

    def paint(self, mask, colour, on=None):
        self.k.paint(lambda P: mask(self.back(P)), colour, on=on)


def claw(k, s, name, p, d, down, L, w, bone, colour=CLAW):
    """A white claw at the end of a toe or a finger: from p along d, hooked toward down."""
    p, d, q = np.array(p, float), unit(*d), np.array(down, float)
    put(k, s, name, outward(tube([p - d * L * 0.2, p + d * L * 0.38 + q * L * 0.03, p + d * L * 0.92 + q * L * 0.32], [w, w * 0.74, w * 0.06], seg=12, per=5)), colour, bone, fuse=False, surface="shell")


def grip(k, s, name, c, h, a, size, colour, bone, claws=0.0, n=3, wide=0.95):
    """A hand closed on a rod that passes through c along h: the palm on the side a of it, n fingers over it and round to the
    far side, and a thumb under it."""
    c, h = np.array(c, float), unit(*h); a = np.array(a, float); a = unit(*(a - h * (a @ h))); b = np.cross(h, a)
    if b[1] > 0:
        b = -b                                                                          # the fingers go over the front
    at = lambda t, u, v: c + (h * t + a * u + b * v) * size
    put(k, s, name, ball(at(0, 0.78, -0.1), (size * wide, size * 0.62, size * 0.62), h, a), colour, bone)
    for i, t in enumerate(np.linspace(-1, 1, n) * wide * 0.78):
        P = [at(t * 0.8, 0.86, 0.0), at(t, 0.86, 0.62), at(t * 1.05, 0.2, 0.84), at(t * 1.05, -0.62, 0.68), at(t * 1.02, -1.05, 0.3)]
        put(k, s, f"{name}finger{i}", outward(tube(P, [size * q for q in (0.27, 0.3, 0.29, 0.26, 0.21)], seg=14, per=5)), colour, bone, fuse=False)
        if claws:
            claw(k, s, f"{name}claw{i}", P[-1], P[-1] - P[-2], -b, claws, size * 0.225, bone)


def spoon(k, s, name, c, h, L, butt, bone, face=(0.52, -0.85, 0.17), bowl=(0.056, 0.026, 0.084)):
    """A silver spoon through c along h: its bowl L ahead (the bowl's middle), its knobbed butt so far behind, the bowl's back
    turned to face."""
    c, h = np.array(c, float), unit(*h); f = np.array(face, float) * (s, 1, 1) if s < 0 else np.array(face, float); f = unit(*(f - h * (f @ h))); x = np.cross(h, f)
    egg = lambda V: V * np.stack([1 + 0.12 * V[:, 2], 1 + 0.12 * V[:, 2], np.ones(len(V))], -1)
    put(k, s, name + "bowl", outward(ball(c + h * L, bowl, x, h, deform=egg)), SILVER, bone, fuse=False, surface="metal")
    put(k, s, name + "rod", outward(tube([c - h * butt, c, c + h * (L - bowl[2] * 1.15), c + h * (L - bowl[2] * 0.8)], [0.0125, 0.0115, 0.012, 0.021], seg=14, per=5)), SILVER, bone, fuse=False, surface="metal")
    put(k, s, name + "butt", lathe(c - h * butt, -h, [(0, -0.012), (0.013, -0.012), (0.024, 0.026), (0.021, 0.036), (0.0, 0.04)], seg=16), SILVER, bone, fuse=False, surface="metal")


def lock(P, half, thick, face, split=0, seg=14, per=7, comb=0.0):
    """A broad lock of hair along P, half its half width at each point, flat toward face, its section a lens; comb cuts two
    furrows down it."""
    P = spline(P, per=per); m = len(P); W, D = (np.interp(np.linspace(0, 1, m), np.linspace(0, 1, 8 * len(q) - 7), np.maximum(spline([(i, w, 0) for i, w in enumerate(q)])[:, 1], min(q))) for q in (half, thick))
    T, A, B = frames(P, face=face); q = np.linspace(0, 2 * math.pi, seg * 2, endpoint=False); cs, sn = np.cos(q), np.sin(q)
    ridge = 1 - comb * (0.5 + 0.5 * np.cos(cs * 3 * math.pi)) * (np.abs(cs) < 0.95)
    V = [P[i] + A[i] * cs[j] * W[i] + B[i] * sn[j] * D[i] * ridge[j] for i in range(m) for j in range(len(q))]; n = len(q)
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)] + [list(range(n))[::-1], [(m - 1) * n + j for j in range(n)]]
    return outward((np.array(V), F))


def drawn(k, tree, name, L, half, colour, bone, o=None, lift=0.0012, deep=0.0042, n=None, far=0.4):
    """A flat stroke laid on the fused skin along the places L, each cast along the direction in o (one, or one a place)."""
    P = []; o = np.broadcast_to(np.array(o, float), (len(L), 3))
    for p, d in zip(np.array(L, float), o):
        d = unit(*d); h = tree.ray_cast(Vector(p - d * far), Vector(d)); P.append(np.array(h[0]) + np.array(h[1]) * lift if h[0] is not None else p)
    H = np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, len(half)), half)
    k.add(name, sweep(P, H, np.full(9, deep), -o[len(o) // 2], seg=10, per=5), colour, bone, fuse=False)


# ---- Kadabra ------------------------------------------------------------------------------------------------------------
H, HR = np.array([0, -0.02, 0.862]), np.array([0.108, 0.106, 0.09])
YAW, NOD, NECK = -20.0, 6.0, np.array([0, 0.0, 0.8])
# each side's joints, written on +X: S E W the arm's, C the hand's; the left hand is open, the right holds the spoon
JOINTS = {1: dict(S=(0.152, 0.004, 0.722), E=(0.262, 0.03, 0.598), W=(0.318, -0.062, 0.7), C=(0.326, -0.088, 0.764), hip=(0.1, 0.01, 0.4), knee=(0.262, -0.1, 0.335), ankle=(0.246, 0.012, 0.085), yaw=34),
          -1: dict(S=(0.152, -0.006, 0.722), E=(0.26, -0.022, 0.592), W=(0.306, -0.142, 0.652), C=(0.314, -0.186, 0.7), hip=(0.1, -0.006, 0.4), knee=(0.25, -0.148, 0.34), ankle=(0.236, -0.052, 0.085), yaw=26)}
TAIL = [(0.0, 0.03, 0.37), (0.02, 0.14, 0.365), (0.068, 0.255, 0.33), (0.13, 0.345, 0.25), (0.186, 0.405, 0.16), (0.246, 0.452, 0.122), (0.296, 0.482, 0.165), (0.312, 0.49, 0.245)]
FAT = [0.17, 0.182, 0.176, 0.146, 0.102, 0.062, 0.034, 0.006]
# his moustache in the head's own frame, on +X: its line, its half widths, and the way its broad side looks
MOUSTACHE = [(0.012, -0.232, 0.826), (0.05, -0.226, 0.812), (0.096, -0.206, 0.772), (0.13, -0.196, 0.7), (0.145, -0.2, 0.615), (0.142, -0.21, 0.545), (0.13, -0.217, 0.49)]
MWIDE, MFACE = [0.009, 0.017, 0.026, 0.031, 0.028, 0.018, 0.002], (0.62, -0.78, 0.1)


def add_body(k):
    k.add("belly", ell((0, -0.012, 0.36), (0.172, 0.158, 0.185)), GOLD, "body")
    k.add("waist", ell((0, 0.0, 0.52), (0.118, 0.105, 0.09)), GOLD, "body")
    k.add("tail", tube(TAIL, FAT, seg=22), GOLD, "tail")
    k.add("neck", tube([(0, 0.0, 0.7), (0, -0.01, 0.84)], [0.075, 0.068]), GOLD, "body")
    # the breastplate: a brown barrel whose lower edge stands clear of the belly
    k.add("plate", outward(lathe((0, -0.004, 0.0), (0, 0, 1), [(0, 0.51), (0.098, 0.51), (0.117, 0.519), (0.137, 0.545), (0.154, 0.59), (0.16, 0.635), (0.153, 0.685), (0.132, 0.73), (0.1, 0.765), (0.076, 0.785), (0.0, 0.79)], seg=56)), BROWN, "body", fuse=False, surface="shell")
    V = k.parts[-1]["V"]; V[:, 2] -= 0.045 * np.exp(-(V[:, 0] / 0.07) ** 2) * np.clip((0.62 - V[:, 2]) / 0.09, 0, 1) * (V[:, 1] < 0.02)     # its lower edge comes to a point before
    V[:, 1] = (V[:, 1] + 0.004) * 0.84 - 0.008 - 0.022 * np.exp(-((V[:, 2] - 0.63) / 0.06) ** 2) * (V[:, 1] < 0)


def add_arms(k, J, sleeve=True):
    for s, j in J.items():
        S, E, W, C = (np.array(j[n]) for n in "SEWC")
        put(k, s, "upper", tube([S, (S + E) / 2, E], [0.036, 0.032, 0.03]), GOLD, "arm{s}")
        put(k, s, "elbow", ball(E, (0.037, 0.037, 0.037), (1, 0, 0), (0, 0, 1), sub=3), GOLD, "arm{s}")
        put(k, s, "fore", tube([E, (E + W) / 2, W, W * 0.4 + C * 0.6], [0.029, 0.035, 0.029, 0.028]), GOLD, "arm{s}")
        if sleeve:                                                                      # a brown puff over the shoulder, open below round the arm
            d = unit(*(E - S)); q = S + d * -0.045; L = 0.158
            shell = [(0, -0.052), (0.045, -0.042), (0.078, -0.008), (0.094, 0.04), (0.094, 0.095), (0.084, L - 0.01), (0.08, L), (0.068, L), (0.06, L - 0.03), (0, L - 0.034)]
            put(k, s, "sleeve", lathe(q, d, shell, seg=32), BROWN, "arm{s}", fuse=False, surface="shell")


def open_hand(k, s, C, d, back, size, colour, bone, claws=0.034):
    """An open hand: a palm, three long fingers fanned and bent a little, a claw to each, and a clawed thumb."""
    C, d = np.array(C, float), unit(*d); x = unit(*np.cross(d, back)); z = np.cross(x, d)
    put(k, s, "palm", ball(C, (size, size * 1.05, size * 0.62), x, z), colour, bone)
    for i, (t, L) in enumerate(((-0.85, 1.85), (0.0, 2.1), (0.85, 1.85))):
        e = unit(*(d + x * t * 0.62)); b = C + x * t * size * 0.55 + d * size * 0.55
        P = [b, b + e * size * L * 0.5 + z * size * 0.12, b + e * size * L * 0.95 - z * size * 0.35]
        put(k, s, f"finger{i}", tube(P, [size * 0.4, size * 0.38, size * 0.33], seg=12, per=5), colour, bone)
        claw(k, s, f"fclaw{i}", P[-1] + unit(*(P[-1] - P[-2])) * size * 0.24, P[-1] - P[-2] * 0.75 - P[-3] * 0.25, -z, claws, size * 0.28, bone)
    for t in (-1,):
        b = C + x * t * size * 0.7 - d * size * 0.2; e = unit(*(x * t + d * 0.45 - z * 0.3)); P = [b, b + e * size * 0.7, b + e * size * 1.25 + d * size * 0.25]
        put(k, s, "thumb", tube(P, [size * 0.38, size * 0.36, size * 0.3], seg=12, per=5), colour, bone)
        claw(k, s, "tclaw", P[-1] + unit(*(P[-1] - P[-2])) * size * 0.2, P[-1] - P[-2], -z, claws * 0.9, size * 0.26, bone)


def foot(k, s, an, yaw, L, w, colour, bone, claws=0.052, spread=(-34, 0, 34), heel=0.5, broad=1.65):
    """A clawed foot flat on the ground under the ankle an: long toes fanned about yaw (degrees out), and a spur behind."""
    an = np.array(an, float); g = np.array([an[0], an[1], w * 0.9])
    way = lambda a: np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.0])
    f = way(yaw); put(k, s, "instep", ball(g + f * L * 0.2 + (0, 0, w * 0.35), (w * broad, L * 0.42, w * 1.15), np.array([-f[1], f[0], 0]), (0, 0, 1)), colour, bone)
    for i, a in enumerate(spread):
        d = way(yaw + a); l = L * (1.0 if a == 0 else 0.92); P = [g + d * L * 0.08 + (0, 0, w * 0.2), g + d * l * 0.55 + (0, 0, w * 0.28), g + d * l]
        put(k, s, f"toe{i}", tube(P, [w * 1.05, w, w * 0.86], seg=14, per=5), colour, bone)
        claw(k, s, f"toeclaw{i}", P[-1] + d * w * 0.6, d, (0, 0, -1), claws, w * 0.72, bone)
    if heel:
        d = -f; P = [g, g + d * L * heel * 0.6, g + d * L * heel]; put(k, s, "heel", tube(P, [w * 1.05, w * 0.95, w * 0.72], seg=12, per=5), colour, bone)


def add_legs(k):
    for s, J in JOINTS.items():
        hip, kn, an = (np.array(J[n]) for n in ("hip", "knee", "ankle"))
        put(k, s, "thigh", tube([hip + (0.0, 0.0, -0.01), hip * 0.45 + kn * 0.55 + (0, 0, 0.0), kn], [0.085, 0.07, 0.044]), GOLD, "leg{s}")
        put(k, s, "knee", tube([kn + (0.004, -0.012, 0.045), kn, kn + (0, 0.012, -0.03)], [0.028, 0.051, 0.038]), GOLD, "leg{s}")
        put(k, s, "shin", tube([kn, kn * 0.6 + an * 0.4 + (0, 0.016, 0), kn * 0.25 + an * 0.75, an + (0, 0, -0.03)], [0.036, 0.053, 0.031, 0.033]), GOLD, "leg{s}")
        foot(k, s, an, J["yaw"], 0.165, 0.029, GOLD, "leg{s}", heel=0.42)


def add_head(k):
    t = Turned(k, NECK, YAW, NOD)
    t.add("head", ell(H, HR), GOLD)
    t.add("jowl", ell((0, -0.03, 0.828), (0.102, 0.1, 0.06)), GOLD)
    t.add("snout", tube([(0, -0.07, 0.856), (0, -0.14, 0.845), (0, -0.2, 0.832), (0, -0.238, 0.823)], [0.076, 0.055, 0.032, 0.0165]), GOLD)
    t.add("brow", tube([(0.02, -0.135, 0.879), (0.058, -0.106, 0.899), (0.094, -0.05, 0.915)], [0.013, 0.019, 0.011]), GOLD, mirror=True)
    # the ears: broad three-sided blades that stand back and out from the corners of the skull
    t.add("ear", blade([(0.064, 0.01, 0.915), (0.093, 0.03, 0.985), (0.122, 0.052, 1.055), (0.143, 0.068, 1.108)], [0.064, 0.05, 0.027, 0.004], unit(-0.35, -0.9, 0.2), 0.62), GOLD, mirror=True, bone="ear{s}")
    return t


def moustache(t, line=MOUSTACHE, wide=MWIDE):
    """His two locks; the female's script lays a shorter pair in their place."""
    t.add("moustache", lock(line, wide, [q * 0.36 + 0.004 for q in wide], unit(*MFACE), comb=0.45), GOLDLT, mirror=True, fuse=False)
    # a second, narrower lock under it, so that its end is ragged
    n = len(line); L = np.array(line[2:], float) + np.linspace(0, 1, n - 2)[:, None] * np.array([0.03, 0.028, 0.045]) + np.array([0.004, 0.012, -0.004])
    t.add("moustacheb", lock(L, [q * 0.62 for q in wide[2:]], [q * 0.24 + 0.003 for q in wide[2:]], unit(*MFACE)), GOLD, mirror=True, fuse=False)


def add_marks(k, t, tree):
    # three waves on the belly
    for i, x in enumerate((-0.046, 0.0, 0.046)):
        z = np.linspace(0.462, 0.352, 9); L = [(x + 0.03 + 0.0085 * math.sin((0.462 - q) / 0.11 * 2 * math.pi * 1.25), -0.2, q) for q in z]
        drawn(k, tree, f"wave{i}", L, [0.004, 0.0105, 0.011, 0.0105, 0.004], STAR, "body", o=(-0.12, 1, 0))
    # the star on the brow, the dark lines from the eyes down to the nose, the nostrils
    p, n = on_ell(H, HR, (0, -0.76, 0.65)); n = unit(0, -0.8, 0.6); star = [(math.cos(math.radians(90 + 36 * i)) * (1.0 if i % 2 == 0 else 0.46), math.sin(math.radians(90 + 36 * i)) * (1.0 if i % 2 == 0 else 0.46)) for i in range(10)]
    k.decal(t.at(p), t.to(n), (0.036, 0.036), STAR, up=t.to((0, 0, 1)), eps=0.004, rings=12, segs=120, outline=polygon(star))
    for s in (1, -1):
        L = t.at([(s * a, b, c) for a, b, c in ((0.036, -0.15, 0.868), (0.024, -0.185, 0.853), (0.014, -0.214, 0.842))]); drawn(k, tree, f"crease{s}", L, [0.004, 0.0032, 0.0012], GOLDDK, "head", lift=-0.001, o=t.to((-s * 0.5, 0.35, -0.8)))
        k.add(f"nostril{s}", outward((t.at(ell((s * 0.0095, -0.243, 0.8265), (0.0042, 0.004, 0.0052), sub=2)[0]), ell((0, 0, 0), (1, 1, 1), sub=2)[1])), INK, "head", fuse=False)


def shades(k):
    # the band where the tail leaves the belly, a plane across the tail's line
    a, b = np.array(TAIL[1]) + (0.002, 0.012, 0), unit(*(np.array(TAIL[2]) - TAIL[1]) * (1, 1, 0.4))
    k.paint(lambda P: 0.55 * smoothstep(0.34, 0.2, P[:, 2]), GOLDDK, on=["belly", "tail"])
    k.paint(lambda P: 0.6 * np.exp(-((P[:, 2] - 0.44) / 0.06) ** 2) * (P[:, 1] < 0), GOLDLT, on=["belly", "waist"])
    k.paint(lambda P: inside(np.abs((P - a) @ b) - 0.03, 0.0048), BROWN, on=["belly", "tail"])


# the eye: narrow, its top a straight line down to the nose, its lower side round
SLY = [(-1.0, -0.62), (-0.3, -0.06), (0.4, 0.48)] + [tuple(p[:2]) for p in spline([(1.0, 0.98, 0), (0.97, 0.25, 0), (0.72, -0.42, 0), (0.22, -0.84, 0), (-0.42, -0.94, 0), (-1.0, -0.62, 0)], per=4)[:-1]]


def eye(u, v):
    c = np.tile(srgb("#F6F6F2"), (len(u), 1)); m = inside(np.hypot((u + 0.1) / 0.17, (v + 0.12) / 0.6) - 1, 0.12)[:, None]
    return c * (1 - m) + srgb(INK) * m


def kadabra(src, out, tache=moustache):
    k = Kit(src, coat="skin")
    add_body(k)
    t = add_head(k)
    tree = surface_of(k, VOXEL, SMOOTH)
    add_marks(k, t, tree)
    tache(t)
    add_legs(k)
    shades(k)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.007, wband=0.03)
    E = []
    for s in (1, -1):
        p = np.array([s * 0.062, -0.12, 0.874]); n = unit(0.66 * s, -0.74, 0.12)
        E.append((steady(k, t.at(p), t.to(n), up=t.to((0, 0, 1)), reach=0.0024), t.to(n)))
    k.eye_states(lambda state: lay_look(k, state, E, (0.043, 0.028), SLY, eye, GOLD, rim=0.0052, line=0.17, cut=(0.15, 0.42), up=t.to((0, 0, 1)), closed=INK))
    # the arms are a mesh of their own, made after the eyes, which would be cast on the raised hand
    add_arms(k, JOINTS)
    J = JOINTS[1]; h = unit(0.3, 0.22, 0.93); C = np.array(J["C"])
    grip(k, 1, "hand", C, h, (0.35, 0.6, -0.1), 0.055, GOLD, "arm{s}", claws=0.034)
    spoon(k, 1, "spoon", C, h, 0.27, 0.14, "arm{s}", face=(0.52, -0.85, 0.1))
    J = JOINTS[-1]; open_hand(k, -1, J["C"], (0.12, -0.3, 0.95), (0.35, 0.92, 0.2), 0.055, GOLD, "arm{s}", claws=0.04)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.007, wband=0.03, name="arms")
    k.export(out)


if __name__ == "__main__":
    kadabra(*args())
