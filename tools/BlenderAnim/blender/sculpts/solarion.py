# Solarion (No. 2078 of our own, grown from Rapidash) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/solarion.py -- <the export's Solarion.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2078-Solarion.jpg): Rapidash cast in golden bronze and grown a pair
# of wings: a heavier horse with an arched neck, scrolls engraved on its haunch, side and neck, gold greaves over
# hooves of cooling lava, a long horn of ember wound from orange to gold, blank burning eyes under a hard brow; from its
# shoulders two bronze arms rise and carry wings of flame, yellow at the arm and red-orange at the tips; the mane and
# the tail are the same fire, streaming back, tongues of it lie on its breast and shoulders and trail from each hoof.
# The frame of trunk, legs and head is Rapidash's (rapidash.py, which builds as it is read and so is copied, not
# imported), set on this export's joints; the locks and the engraved lines are made as Kirinine's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, lathe, torus, srgb, inside, smoothstep, unit, polygon, eye_look, spline, outward, sibling, args

kin = sibling("kirinine")
lick = kin.lick

BRONZE, LIT, DARK, CUT = "#C9842A", "#E8AC3C", "#985A1C", "#74400F"
GOLD, EDGE, HOOF, LAVA = "#E2A64C", "#A8681F", "#3A211C", "#FF7E1E"
RED, ORANGE, AMBER, YELLOW = "#F0560F", "#FB8416", "#FDB528", "#FFE868"
INK, FIRE, WHITE = "#4A2408", "#FFC21E", "#FFF6B4"

H = np.array([0, -0.352, 0.868])                                     # the head's middle
LEG_X, FORE_Y, HIND_Y = 0.088, -0.19, 0.235


NECK, BIG = np.array([0, -0.318, 0.86]), 1.2                         # the head's growth about the top of the neck


def grown(p):
    """A place on the head as it is laid out, on the grown head (a fifth larger, or the face is lost at the game's size)."""
    return NECK + (np.asarray(p, float) - NECK) * BIG


class Fires:
    """Tongues of flame gathered by bone and colour, so that each is one glowing piece in the file."""

    def __init__(self):
        self.all = {}

    def add(self, bone, colour, pts, radii, axis, f=0.42):
        self.all.setdefault((bone, colour), []).append(lick(pts, radii, axis, f))

    def lay(self, k):
        for i, ((bone, colour), shapes) in enumerate(self.all.items()):
            V, F, n = [], [], 0
            for v, f in shapes:
                V.append(v); F += [[j + n for j in q] for q in f]; n += len(v)
            k.add(f"fire{i}", (np.vstack(V), F), colour, bone, fuse=False, glow=colour)


def tongue(base, d, L, up, bend=1.0, flick=0.2):
    """The line of a tongue of flame from base along d: it sways and flicks up at its point."""
    base, d = np.array(base, float), unit(*d)
    up = np.array(up, float); up = unit(*(up - d * (up @ d)))
    return [base + d * L * t + up * L * h for t, h in ((0, 0), (0.25, -0.05 * bend), (0.5, 0.03 * bend), (0.74, 0.04 * bend), (0.9, 0.04 * bend + flick * 0.45), (1.0, 0.04 * bend + flick))]


SHAPE = (0.6, 1.0, 0.95, 0.66, 0.34, 0.03)


def add_body(k):
    k.add("chest", ell((0, -0.15, 0.55), (0.12, 0.122, 0.152)), BRONZE, "body")
    k.add("barrel", ell((0, 0.035, 0.53), (0.115, 0.2, 0.142)), BRONZE, "body")
    k.add("rump", ell((0, 0.195, 0.565), (0.117, 0.115, 0.122)), BRONZE, "body")
    k.add("pec", ell((0.05, -0.222, 0.548), (0.055, 0.045, 0.062)), BRONZE, "body", mirror=True)
    k.add("neck", tube([(0, -0.15, 0.6), (0, -0.235, 0.715), (0, -0.29, 0.81), (0, -0.312, 0.875)], [0.108, 0.086, 0.071, 0.062]), BRONZE, "head")
    # the legs: broad above, clean bone below
    k.add("shoulder", ell((LEG_X - 0.004, FORE_Y + 0.018, 0.485), (0.062, 0.078, 0.115)), BRONZE, "leg{s}", mirror=True)
    k.add("fore", tube([(LEG_X, FORE_Y, 0.45), (LEG_X + 0.003, FORE_Y - 0.004, 0.36), (LEG_X + 0.004, FORE_Y - 0.008, 0.262), (LEG_X + 0.004, FORE_Y, 0.15), (LEG_X + 0.004, FORE_Y - 0.002, 0.075)], [0.064, 0.053, 0.044, 0.037, 0.038]),
          BRONZE, "leg{s}", mirror=True)
    k.add("thigh", ell((LEG_X - 0.008, HIND_Y - 0.022, 0.455), (0.069, 0.108, 0.13)), BRONZE, "hind{s}", mirror=True)
    k.add("hind", tube([(LEG_X, HIND_Y - 0.02, 0.42), (LEG_X + 0.003, HIND_Y + 0.012, 0.33), (LEG_X + 0.004, HIND_Y + 0.036, 0.265), (LEG_X + 0.004, HIND_Y + 0.022, 0.15), (LEG_X + 0.004, HIND_Y + 0.004, 0.075)],
                       [0.066, 0.05, 0.041, 0.036, 0.037]), BRONZE, "hind{s}", mirror=True)
    # light along the back and shade beneath
    trunk = ["chest", "barrel", "rump", "shoulder", "thigh", "neck"]
    k.paint(lambda P: 0.75 * smoothstep(0.56, 0.69, P[:, 2]) * (P[:, 1] > -0.16), LIT, on=trunk)
    k.paint(lambda P: 0.6 * (1 - smoothstep(0.4, 0.5, P[:, 2])), DARK, on=["chest", "barrel", "rump"])
    k.paint(lambda P: 0.5 * (1 - smoothstep(0.16, 0.36, P[:, 2])), DARK, on=["fore", "hind"])


def add_feet(k, fires):
    for tag, bone, y, knee, ky in (("f", "leg{s}", FORE_Y, 0.262, -0.008), ("h", "hind{s}", HIND_Y + 0.004, 0.25, 0.034)):
        x = LEG_X + 0.004
        # a hoof of dark stone, cloven, lit cracks across it
        out_ = [(x - 0.037, y - 0.014), (x - 0.018, y - 0.053), (x + 0.018, y - 0.053), (x + 0.037, y - 0.014), (x + 0.032, y + 0.03), (x, y + 0.042), (x - 0.032, y + 0.03)]
        foot = [(a + (a - x) * 0.18, b + (b - y) * 0.2, 0.0) for a, b in out_] + [(a, b + 0.004, 0.058) for a, b in out_] + [(x + (a - x) * 0.82, y + (b - y) * 0.8, 0.077) for a, b in out_]
        k.add(f"hoof{tag}", hull(foot), HOOF, bone, fuse=False, mirror=True, surface="shell")
        for i, L in enumerate((((-0.031, -0.05, 0.062), (-0.02, -0.063, 0.045), (-0.027, -0.066, 0.03), (-0.012, -0.0675, 0.012)), ((0.03, -0.049, 0.064), (0.018, -0.063, 0.048), (0.028, -0.064, 0.034), (0.016, -0.0675, 0.014)),
                               ((0.041, -0.016, 0.058), (0.044, 0.0, 0.04), (0.0465, -0.008, 0.022)))):
            k.add(f"crack{tag}{i}", tube([(x + a, y + b, z) for a, b, z in L], [0.0052] * len(L), seg=6, per=1), LAVA, bone, fuse=False, mirror=True, glow=LAVA)
        # the greave, from the knee's plate down to a flared cuff
        lean = np.array([0, (ky - 0.0) / (knee - 0.09), 1.0])
        P = [np.array([x, y, 0.088]) + lean * (z - 0.088) for z in (0.088, 0.115, 0.17, 0.215)]
        k.add(f"greave{tag}", outward(tube(P, [0.05, 0.0425, 0.042, 0.05], seg=16, per=4)), GOLD, bone, fuse=False, mirror=True, surface="metal")
        for i, (q, r) in enumerate(((P[0], 0.05), (P[3], 0.0505))):              # its rims
            k.add(f"cuff{tag}{i}", torus(q, lean, r, 0.0075, seg=20, rseg=6), EDGE, bone, fuse=False, mirror=True, surface="metal")
        c = np.array([x, y + ky - 0.045, knee - 0.01])
        k.add(f"plate{tag}", hull([c + (0, 0, 0.056), c + (0.027, 0.012, 0.0), c + (0, 0, -0.062), c + (-0.027, 0.012, 0.0), c + (0, -0.014, 0.002), c + (0, 0.03, 0)]), LIT, bone, fuse=False, mirror=True, surface="metal")
        # and the fire it leaves behind it
        for s, side in ((1, "R"), (-1, "L")):
            for i, (z, d, L, r, c) in enumerate(((0.075, (0.25, 1, 0.35), 0.15, 0.026, ORANGE), (0.062, (0.35, 1, 0.02), 0.12, 0.022, RED), (0.09, (0.12, 1, 0.75), 0.13, 0.021, RED), (0.075, (0.3, 1, 0.25), 0.095, 0.022, YELLOW))):
                p = (x * s + 0.012 * s * (i == 3), y + 0.018, z)
                fires.add(bone.format(s=side), c, tongue(p, (d[0] * s, d[1], d[2]), L, (0, 0, 1), 1.3, 0.3), [r * g for g in SHAPE], (1, -0.3 * s, 0), 0.55)


def add_head(k):
    k.add("skull", ell(H, (0.072, 0.098, 0.079)), BRONZE, "head")
    k.add("jowl", ell(H + (0.02, 0.006, -0.03), (0.053, 0.07, 0.062)), BRONZE, "head", mirror=True)
    k.add("snout", tube([H + (0, -0.05, 0.005), H + (0, -0.115, -0.046), H + (0, -0.17, -0.092)], [0.066, 0.053, 0.047]), BRONZE, "head")
    k.add("lip", ell(H + (0, -0.168, -0.118), (0.041, 0.045, 0.03), rot=(35, 0, 0)), BRONZE, "head")
    shrunk = lambda P: NECK + (P - NECK) / BIG
    blaze = lambda P: (0.55 * smoothstep(0.5, 0.9, -(P[:, 1] - H[1]) * 5.5) * inside(0.05 + 0.9 * (P[:, 1] - H[1]) + 0.02 - (P[:, 2] - H[2]), 0.02) * inside(np.abs(P[:, 0]) - 0.022, 0.012))
    k.paint(lambda P: blaze(shrunk(P)), LIT, on=["skull", "snout"])
    # a hard brow over each eye, and the ears
    k.add("brow", tube([H + (0.036, -0.082, 0.034), H + (0.063, -0.05, 0.05), H + (0.07, 0.0, 0.055)], [0.02, 0.024, 0.016]), BRONZE, "head", mirror=True)
    E = [np.array(p) for p in ((0.04, -0.305, 0.925), (0.056, -0.302, 0.97), (0.066, -0.302, 1.005), (0.068, -0.308, 1.04))]
    k.add("ear", outward(blade(E, [0.028, 0.029, 0.019, 0.003], (0.35, 1, 0), 0.6)), BRONZE, "ear{s}", fuse=False, mirror=True)
    k.add("earin", lick([p + (0.004, -0.0125, 0.0) for p in E[:3]] + [E[3] + (0, -0.006, -0.012)], [0.014, 0.018, 0.012, 0.002], (0.35, 1, 0), 0.45), CUT, "ear{s}", fuse=False, mirror=True)
    # the horn: a long cone of ember, orange at its root and gold at its point, a ridge wound round it
    a, d, L = H + (0, -0.062, 0.062), unit(0, -0.62, 0.78), 0.3
    R = lambda t: 0.033 * (1 - t) ** 0.9 + 0.0015
    cuts = (0.0, 0.3, 0.62, 1.0)
    for i, c in enumerate(("#E8500A", "#F0700F", "#F7A02A")):
        t = np.linspace(cuts[i], cuts[i + 1], 5)
        k.add(f"horn{i}", lathe(a, d, [(0, cuts[i] * L)] + [(R(q), q * L) for q in t] + ([(0, L * 1.004)] if i == 2 else [(0, cuts[i + 1] * L)]), seg=18), c, "head", fuse=False, glow=c)
    u = unit(*np.cross(d, (1.0, 0, 0))); w = np.cross(d, u)
    q = np.linspace(0, 0.93, 46)
    helix = [a + d * L * t + (u * math.cos(t * 2 * math.pi * 4) + w * math.sin(t * 2 * math.pi * 4)) * R(t) for t in q]
    k.add("wind", tube(helix, 0.0115 * (1 - 0.7 * q), seg=8, per=2), "#FFD27A", "head", fuse=False, surface="shell")
    for p in k.parts:
        if p["bone"] in ("head", "earR", "earL") and p["name"] != "neck":
            p["V"] = grown(p["V"])


def add_wings(k, fires):
    O = np.array([0.088, -0.055, 0.652])
    B, Z = unit(0.2, 0.98, 0.0), unit(0.12, 0.05, 1.0)                    # its plane: back and a little out (further out, the far wing stands behind the horn)
    Z = unit(*(Z - B * (Z @ B))); F = np.cross(B, Z)
    at = lambda a, z, o=0.0: O + B * a + Z * z + F * o
    S = 1.1
    ARM = [(0.0, 0.0), (0.045, 0.085), (0.085, 0.2), (0.15, 0.32), (0.255, 0.41)]
    k.add("wingroot", ell(O + (-0.012, 0.0, -0.01), (0.045, 0.062, 0.055)), BRONZE, "wing{s}", mirror=True)
    k.add("arm", outward(blade([at(a * S, z * S, 0.0) for a, z in ARM], [0.05, 0.043, 0.037, 0.028, 0.004], F, 0.85)), BRONZE, "wing{s}", fuse=False, mirror=True)
    k.add("spur", outward(blade([at(0.085 * S, 0.17 * S), at(0.1 * S, 0.27 * S), at(0.112 * S, 0.372 * S)], [0.031, 0.026, 0.003], F, 0.8)), BRONZE, "wing{s}", fuse=False, mirror=True)
    for i, t in enumerate((0.3, 0.45, 0.6)):                                 # the ragged feathers along its lower side
        L = spline([(*p, 0) for p in ARM], n=41)[int(t * 40)][:2] * S
        k.add(f"armtuft{i}", outward(blade([at(L[0] - 0.005, L[1] + 0.02), at(L[0] + 0.045, L[1] - 0.012), at(L[0] + 0.085, L[1] - 0.01)], [0.024, 0.017, 0.002], F, 0.8)), DARK, "wing{s}", fuse=False, mirror=True)
    # the long feathers, each a red tongue with an orange and a yellow one laid along it: from the arm to where it ends
    LONG = [((0.225, 0.375), (0.56, 0.575)), ((0.19, 0.335), (0.585, 0.475)), ((0.16, 0.29), (0.57, 0.38)), ((0.13, 0.245), (0.54, 0.295)), ((0.105, 0.2), (0.495, 0.215)), ((0.085, 0.155), (0.44, 0.14)),
            ((0.065, 0.11), (0.375, 0.075)), ((0.045, 0.07), (0.3, 0.022)), ((0.02, 0.03), (0.21, -0.015))]
    line = spline([(*p, 0) for p in ARM], n=41)[:, :2]
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); bone = f"wing{side}"
        def put(colour, b, e, r, lift, f0, f1, flick, f=0.4):
            b, e = np.array(b) * S, np.array(e) * S
            v = e - b; n = np.array([-v[1], v[0]])
            q = [(f0, 0), (f0 + (f1 - f0) * 0.25, 0.03), (f0 + (f1 - f0) * 0.5, 0.025), (f0 + (f1 - f0) * 0.75, 0.0), (f0 + (f1 - f0) * 0.91, 0.01), (f1, flick)]
            P = [at(*(b + v * t + n * h), lift) * m for t, h in q]
            fires.add(bone, colour, P, [r * g for g in (0.7, 1.0, 1.0, 0.8, 0.48, 0.03)], F * m, f)
        for i, (b, e) in enumerate(LONG):
            o = 0.006 * (i % 2)
            put(RED, b, e, 0.043 - 0.0012 * i, o, 0.0, 1.0, 0.075)
            put(ORANGE, b, e, 0.036 - 0.001 * i, o, 0.0, 0.8, 0.05, f=0.6)
            put(AMBER, b, e, 0.03 - 0.001 * i, o, 0.0, 0.62, 0.05, f=0.85)
            if i < 8:                                                         # a red lick between each two, short of their ends
                e2 = (np.array(e) * 0.5 + np.array(LONG[i + 1][1]) * 0.5) * 0.93 + np.array(b) * 0.07
                put(RED, b, e2, 0.034, -0.004, 0.2, 1.0, 0.06)
        # two rows of short yellow feathers over their roots, under the arm
        for row, (reach, r, lift, c) in enumerate(((0.215, 0.031, 0.0, YELLOW), (0.125, 0.027, 0.0, YELLOW))):
            for i, t in enumerate(np.linspace(0.04, 0.9, 10 if row == 0 else 9)):
                b = line[int(t * 40)]
                e = b + np.array([math.cos(a := math.radians(-14 + 44 * t)), math.sin(a)]) * reach * (0.72 + 0.4 * t)
                put(c if (i + row) % 3 else AMBER, b, e, r, 0.0, 0.0, 1.0, 0.09, f=1.02 + 0.22 * row)


def add_mane(k, fires):
    # from the poll back over the neck in a mass that streams, swung out to the right so that it is seen from both sides
    rs = np.random.RandomState(2078)
    root = spline([(0, -0.345, 0.972), (0, -0.27, 0.93), (0, -0.215, 0.84), (0, -0.16, 0.755), (0, -0.1, 0.695)], n=31)
    for layer, (n, L0, r, spread_, colours) in enumerate(((11, 0.52, 0.05, 0.3, (RED, ORANGE, RED, ORANGE)), (10, 0.42, 0.045, 0.42, (ORANGE, AMBER, ORANGE, YELLOW)), (8, 0.28, 0.04, 0.5, (YELLOW, AMBER, YELLOW, YELLOW)))):
        for i in range(n):
            t = (i + 0.3 * layer) / n
            p = root[int(t * 30)]
            x = (rs.uniform(-1, 1)) * 0.032
            sw = 0.3 + spread_ * rs.uniform(-0.9, 0.9)
            d = (sw, 1, 0.36 - 0.42 * t + rs.uniform(-0.08, 0.08))
            L = L0 * (1 - 0.42 * t) * rs.uniform(0.88, 1.1)
            fires.add("mane", colours[i % 4], tongue(p + (x, -0.01, 0), d, L, (0, 0, 1), rs.uniform(0.9, 1.7), rs.uniform(0.12, 0.26)), [r * g for g in SHAPE], (0.85, -0.5, 0.1), 0.6)
    # a few tongues that stand over the poll, and the locks that fall on the far side of the neck
    for i, (x, y, z, d, L, r, c) in enumerate(((0.0, -0.345, 0.955, (0.05, 0.6, 1), 0.13, 0.03, ORANGE), (0.012, -0.315, 0.965, (0.1, 1, 0.8), 0.19, 0.036, YELLOW), (-0.01, -0.29, 0.955, (0.0, 1, 0.6), 0.25, 0.04, ORANGE))):
        fires.add("mane", c, tongue((x, y, z), d, L, (0, 0, 1), 1.0, 0.22), [r * g for g in SHAPE], (1, -0.2, 0), 0.6)
    for i, (y, z, d, L, r, c) in enumerate(((-0.28, 0.89, (-0.75, 0.35, -0.8), 0.26, 0.04, ORANGE), (-0.23, 0.82, (-0.75, 0.35, -0.85), 0.26, 0.042, RED), (-0.18, 0.75, (-0.8, 0.5, -0.7), 0.22, 0.038, ORANGE), (-0.25, 0.85, (-0.8, 0.3, -0.8), 0.17, 0.034, YELLOW))):
        fires.add("mane", c, tongue((-0.02, y, z), d, L, (-1, 0, 0.4), 1.2, 0.2), [r * g for g in SHAPE], (1, 0.6, 0.6), 0.6)


def add_tail(k, fires):
    # out of the rump a little up, over, and down behind in a full fall, swung out to the right
    B, Z = unit(0.5, 0.87, 0), np.array([0, 0, 1.0]); F = np.cross(B, Z)
    O = np.array([0, 0.275, 0.0])
    at = lambda b, z, o: O + B * b + Z * z + F * o
    mid = [(0.0, 0.625), (0.09, 0.66), (0.17, 0.6), (0.2, 0.48), (0.195, 0.35), (0.215, 0.24)]
    w = [0.02, 0.05, 0.095, 0.115, 0.105, 0.075]
    rs = np.random.RandomState(78)
    n = 0
    for colour, lanes, depth, r, stop in ((RED, (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0), 0.0, 0.043, 1.0), (ORANGE, (-0.85, -0.42, 0.0, 0.42, 0.85), 0.02, 0.04, 0.88), (AMBER, (-0.65, -0.2, 0.25, 0.65), 0.034, 0.036, 0.72), (YELLOW, (-0.5, 0.0, 0.5), 0.044, 0.034, 0.52)):
        for lane in lanes:
            for face in ((0,) if depth == 0 else (1, -1)):
                g = lane * 1.0 + rs.uniform(-0.08, 0.08)
                end = stop * rs.uniform(0.88, 1.06)
                c = spline([(b, z, 0) for b, z in mid], n=51)[:, :2]
                T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
                P = []
                J = np.linspace(0, min(end, 1) * 50, 7).round().astype(int)
                for m_, j in enumerate(J):
                    q = c[j] + N[j] * np.interp(j / 50, np.linspace(0, 1, 6), w) * g + N[j] * 0.012 * math.sin(m_ * 1.7 + n)
                    P.append(at(q[0], q[1], face * depth * min(1, m_ / 2)))
                e = P[-1] - P[-2]; e /= np.linalg.norm(e)
                P[-1] = P[-1] + e * 0.03 + B * 0.035 * (1 if g < 0.2 else -0.6)             # the point flicks aside
                fires.add("tail", colour, P, [r * h for h in (0.6, 0.85, 1.0, 1.0, 0.85, 0.5, 0.03)], F, 0.55)
                n += 1


def add_marks(k, fires):
    """The fire that lies on its breast and shoulders."""
    for s in (1, -1):
        for i, (p, d, L, r, c) in enumerate((((0.008, -0.268, 0.53), (0.42, 0.14, 1), 0.15, 0.026, RED), ((0.1, -0.215, 0.52), (0.0, 0.1, 1), 0.23, 0.028, RED), ((0.118, -0.165, 0.5), (0.05, 0.5, 1), 0.19, 0.026, ORANGE),
                                             ((0.113, -0.19, 0.51), (0.0, 0.25, 1), 0.17, 0.021, AMBER), ((0.148, -0.13, 0.425), (-0.12, 0.3, 1), 0.15, 0.021, ORANGE))):
            P = tongue(np.array(p) * (s, 1, 1), (d[0] * s, d[1], d[2]), L, (0, 1, 0), 1.0, 0.18)
            fires.add("body" if i < 4 else ("legR" if s > 0 else "legL"), c, P, [r * g for g in SHAPE], (s if i else 0.3 * s, -0.55 if i else -1, 0), 0.6)


def add_engraving(k, voxel, smooth):
    """The scrolls cut in the bronze: a branching line over the haunch and side, another on the neck."""
    tree = kin.surface_of(k, voxel, smooth)
    def line(name, pts, w, bone):
        L = spline([(*p, 0) for p in pts], n=5 * len(pts))[:, :2]
        kin.inlay(k, tree, name, L, np.maximum(w * np.sin(np.pi * np.linspace(0.06, 0.97, len(L))) ** 0.5, 0.001), CUT, bone, thick=0.006)
    for i, (bone, pts, w) in enumerate((("body", ((-0.02, 0.56), (0.03, 0.605), (0.085, 0.612), (0.125, 0.585), (0.115, 0.55), (0.09, 0.565)), 0.008), ("body", ((0.13, 0.6), (0.18, 0.635), (0.235, 0.625), (0.268, 0.58), (0.25, 0.53), (0.215, 0.545)), 0.0085),
                                        ("hind{s}", ((0.262, 0.545), (0.275, 0.49), (0.25, 0.435), (0.215, 0.45), (0.222, 0.485)), 0.008), ("body", ((0.13, 0.6), (0.142, 0.55), (0.122, 0.51)), 0.007))):
        line(f"cut{i}", pts, w, bone)
    for i, (w, *pts) in enumerate(((0.008, (-0.225, 0.8), (-0.215, 0.755), (-0.235, 0.72), (-0.265, 0.735), (-0.255, 0.765)), (0.007, (-0.27, 0.87), (-0.248, 0.83), (-0.262, 0.795)),
                                   (0.0075, (-0.21, 0.725), (-0.19, 0.69), (-0.215, 0.655)))):
        line(f"neckcut{i}", pts, w, "head")


def solarion(src, out):
    k = Kit(src, coat="fur")
    fires = Fires()
    add_body(k)
    add_feet(k, fires)
    add_head(k)
    add_wings(k, fires)
    add_mane(k, fires)
    add_tail(k, fires)
    add_marks(k, fires)
    fires.lay(k)
    add_engraving(k, 0.0116, 4)

    # --- nostrils, the mouth, and the lines of the cheek and the brow ---------------------------------------------------------------
    k.decal(H + (0.031, -0.196, -0.083), unit(0.62, -1, 0.15), (0.0115, 0.0165), INK, up=(-0.25, 0, 1), eps=0.0035, rings=6, segs=28, mirror=True)
    k.decal(H + (0.037, -0.172, -0.125), unit(1, -0.45, -0.1), (0.04, 0.0055), INK, up=(0.0, -0.45, 1), eps=0.0035, rings=5, segs=32, mirror=True)
    for d in k.decals:
        d["c"], d["half"] = grown(d["c"]), (d["half"][0] * BIG, d["half"][1] * BIG)
    k.build(voxel=0.0116, smooth=4, band=0.008, wband=0.055)

    # --- the eyes: blank fire, narrow under the brow, dark-rimmed -------------------------------------------------------------------------
    CI, CF, CO, CW = srgb(INK), srgb(FIRE), srgb("#FF7A12"), srgb(WHITE)
    ALMOND = [(-1.0, -0.62), (-0.45, 0.02), (0.1, 0.45), (0.6, 0.72), (1.0, 0.74), (0.85, 0.0), (0.4, -0.58), (-0.15, -0.82), (-0.7, -0.86)]
    de = unit(0.86, -0.5, 0.06)
    E = grown(H + (0.062, -0.052, 0.016))
    def eye(u, v):
        c = np.tile(CF, (len(u), 1))
        c[np.hypot(u / 0.92, (v + 0.1) / 0.66) > 1] = CO
        c[np.hypot((u + 0.1) / 0.5, (v + 0.12) / 0.36) < 1] = CW
        return c
    def eyes(state):
        shown = state in ("Open", "Fierce")
        if shown:
            k.decal(E, de, (0.062, 0.054), CI, up=(0, 0.12, 1), eps=0.0035, rings=8, segs=56, outline=polygon(ALMOND), mirror=True, mirror_outline=True)
        k.decal(E, de, (0.051, 0.0415) if shown else (0.06, 0.052), eye_look(state, eye, srgb(BRONZE), CI, line=0.17), up=(0, 0.12, 1), eps=0.0055, rings=20, segs=56, outline=polygon(ALMOND), mirror=True,
                mirror_outline=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    solarion(*args())
