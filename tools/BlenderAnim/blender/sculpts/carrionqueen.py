# Carrionqueen (No. 2630 of our own, grown from Mandibuzz) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/carrionqueen.py -- <the export's Carrionqueen.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2630-Carrionqueen.jpg) and its three-view sheet, whose own pixels its
# places are written in: Mandibuzz grown into a dark queen of vultures. A bald slate-violet head under a frown and a
# hooked beak wears a crown of bones, a small skull at its front and one tall prong over it; a great ruff of violet-black
# feathers; wings half open like a cloak, torn at their tips; and round its hips a skirt of bones: a pelvis like a mask,
# ribs, and long bones hung from them.
# The wing is glacirune.py's (Wing), the frame (Sheet, Limb) cobaltarch.py's. `long_bone` is used through sibling().
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, unit, spline, smoothstep, inside, outward, sibling, args

cb = sibling("cobaltarch")
gl = sibling("glacirune")
Bird, ramp, states, cutout, caster, lick, so, Fur, Sheet, Limb = cb.Bird, cb.ramp, cb.states, cb.cutout, cb.caster, cb.lick, cb.so, cb.Fur, cb.Sheet, cb.Limb
vane = gl.vane

BROWN, BROWND, BROWNL, BLACK = "#40352F", "#2B2320", "#554840", "#241F1C"
RUFF, RUFFD, RUFFL = "#301F46", "#1E1434", "#4C3868"
SKIN, SKIND, BILL, BILLD, INK = "#574D5D", "#4C4250", "#D4C8A4", "#6A6A58", "#17131A"
BONE, BONED, BONEL, LEG = "#9A8E78", "#635848", "#BDB19A", "#474952"
Q = 0.827 / 650
S = Sheet(690, 695, Q, -1)
HC, HAT, BIG = np.array([645.0, 188.0]), np.array([640.0, 136.0]), 1.26                         # the head as it was drawn, and where its long neck carries it
hd = lambda X, Y, x=0.0: S(HAT[0] + (X - HC[0]) * BIG, HAT[1] + (Y - HC[1]) * BIG, x * BIG)
H, HR = hd(632, 153), np.array((34, 38, 33)) * Q * BIG

TRUNK = Limb(S, [(690, 246, 52, 0, 56), (682, 300, 70, 0, 74), (688, 360, 71, 0, 75), (706, 420, 70, 0, 74), (722, 470, 60, 0, 70), (732, 505, 40, 0, 50)])


def bony(b, name, shape, bone, mirror=False, tones=(BONED, BONE, BONEL)):
    V, F = outward(shape); n = cb.sibling("atlascross").normals(V, F) @ unit(0.2, -0.5, 0.85)
    b.add(name, (V, F), None, bone, tint=ramp(n * 0.5 + 0.5, [(0, tones[0]), (0.5, tones[1]), (1, tones[2])]), fuse=False, mirror=mirror, surface="shell")


def long_bone(b, name, p, q, r, bone, mirror=False, bow=(0, 0, 0)):
    """A long bone from p to q: a shaft a little waisted, two knobs at each end. bow bends its middle."""
    p, q = np.array(p, float), np.array(q, float); d = unit(*(q - p)); s = np.cross(d, unit(0.3, -0.9, 0.2)); s = s / np.linalg.norm(s); m = (p + q) / 2 + np.array(bow)
    bony(b, name, tube([p, (p + m) / 2 + np.array(bow) * 0.4, m, (q + m) / 2 + np.array(bow) * 0.4, q], [r * 1.12, r * 0.86, r * 0.8, r * 0.86, r * 1.12], seg=9, per=2), bone, mirror)
    for i, (e, g) in enumerate(((p, -1), (q, 1))):
        for j in (-1, 1):
            bony(b, f"{name}k{i}{j}", ell(e + d * r * 0.35 * g + s * r * 0.92 * j, (r * 1.22,) * 3, sub=2), bone, mirror)


def collar(a):
    """The ruff's ring at an angle round it from the front (radians, toward +X): its place, the ways out and up from it, and how
    thick it is there. It stands high behind the nape and falls to the breast."""
    c, s_ = math.cos(a), math.sin(a); K = lambda c, s_: S(695 - 62 * c, 203 + 66 * c + 8 * c * c, 66 * s_)
    p = K(c, s_); t = unit(*(K(math.cos(a + 0.01), math.sin(a + 0.01)) - K(math.cos(a - 0.01), math.sin(a - 0.01)))); o = np.array([s_, -c, 0.0]); o = unit(*(o - t * (o @ t))); n = np.cross(o, t); n = n if n[2] > 0 else -n
    return p, o, n, 0.049


def plume(b, name, a, q0, L, w, pal, drift=0.0, flick=0.02, over=0.012, leave=0.0, n=8):
    """A long feather of the ruff: it lies over the ring from q0 (degrees up its section, 0 its outer side, 90 its top) outward and
    down, and leaves it at a lower place (leave) straight on, its point lifted. drift: how far round the ring it goes on its way."""
    P, N = [], []; q = math.radians(q0); turn = math.radians(q0 - leave)
    for i in range(n):
        t = i / (n - 1); p, o, u, r = collar(a + drift * t); g = q - min(L * t / (r + over), turn)
        d = o * math.cos(g) + u * math.sin(g); e = o * math.sin(g) - u * math.cos(g); far = max(L * t - (r + over) * turn, 0)
        P.append(p + d * (r + over * (1 - 0.4 * t) + flick * max(t - 0.4, 0) ** 1.5 / 0.46) + e * far); N.append(d)
    P, N = np.array(P), np.array(N); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N -= T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); W = np.cross(T, N)
    t = np.linspace(0, 1, n); h = np.interp(t, [0, 0.22, 0.55, 0.82, 1], [0.45, 1, 0.9, 0.46, 0.02])[:, None] * w / 2; ring = [(-1, 0), (-0.5, 0.36), (0, 0.5), (0.5, 0.36), (1, 0), (0, -0.4)]; k = len(ring)
    V = np.stack([P + W * h * x + N * h * y for x, y in ring], 1).reshape(-1, 3)
    F = [[i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j] for i in range(n - 1) for j in range(k)] + [list(range(k))[::-1], [k * n - k + j for j in range(k)]]
    C = ramp(np.repeat(t, k), pal) * np.tile([0.78, 0.96, 1.08, 0.96, 0.78, 0.6], n)[:, None]
    b.add(name, outward((V, F)), None, "body", tint=np.clip(C, 0, 1), fuse=False, surface="fur")


def add_ruff(b):
    """A full round collar of long feathers, row under row from its lip to its hem, drawn to a point over the breast."""
    rs = np.random.RandomState(2630); pal = [(0, RUFFD), (0.4, RUFF), (0.8, "#3C2C58"), (1, RUFFL)]; n = 0
    for q0, leave, count, L, w, fl in ((8, -6, 15, 0.122, 0.058, 0.034), (46, 20, 15, 0.12, 0.06, 0.036), (84, 44, 13, 0.112, 0.058, 0.034), (124, 82, 11, 0.1, 0.052, 0.026)):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (n % 2) + rs.uniform(-0.12, 0.12)) / count; g = max(math.cos(a), 0) ** 3; h = max(-math.cos(a), 0) ** 2
            plume(b, f"ruff{n}_{i}", a, q0 + rs.uniform(-6, 6), L * rs.uniform(0.9, 1.16) * (1 + (0.3 * g + 0.3 * h if n == 0 else 0.12 * g)), w, pal, drift=-0.22 * math.sin(a) * g + rs.uniform(-0.07, 0.07), flick=fl * (1 - 0.75 * g) * rs.uniform(0.75, 1.25), leave=leave - 10 * g)
        n += 1
    for i, a in enumerate((-0.44, -0.15, 0.16, 0.45)):
        plume(b, f"bib{i}", a, -30, 0.17 - 0.09 * abs(a), 0.056, pal, drift=-0.45 * a, flick=0.006, leave=-46)


def add_body(b):
    b.add("trunk", TRUNK.shape(28), BROWN, "body")
    m = 40; an = np.arange(m) * 2 * math.pi / m; n_ = 14; V = np.vstack([collar(a)[0] + collar(a)[3] * (math.cos(q) * collar(a)[1] + math.sin(q) * collar(a)[2])[None] for a in an for q in np.arange(n_) * 2 * math.pi / n_])
    b.add("collar", outward((V, [[i * n_ + j, i * n_ + (j + 1) % n_, (i + 1) % m * n_ + (j + 1) % n_, (i + 1) % m * n_ + j] for i in range(m) for j in range(n_)])), RUFF, "body")
    b.add("crop", ell(S(694, 236), np.array((62, 72, 44)) * Q, rot=(-32, 0, 0)), RUFFD, "body")
    b.add("neck", tube([S(690, 246), S(660, 216), S(638, 182), S(630, 148), H + (0, 0.008, -0.01)], np.array([40, 33, 28.5, 29, 33]) * Q, seg=20), SKIN, "head")
    b.add("skull", ell(H, HR), SKIN, "head"); b.add("face", ell(hd(606, 162), np.array((20, 24, 19)) * Q * BIG), SKIN, "head")
    b.add("frown", tube([hd(590, 150, 5), hd(604, 141, 17), hd(620, 137, 28), hd(638, 137, 33)], np.array([6, 8.5, 8, 5]) * Q * BIG), SKIND, "head", mirror=True)
    b.add("thigh", ell(S(706, 496, 50), np.array((50, 58, 66)) * Q, rot=(-10, 0, 0)), BROWN, "leg{s}", mirror=True)
    b.add("ham", tube([S(712, 520, 54), S(726, 556, 60), S(732, 584, 63)], np.array([44, 34, 24]) * Q), BROWN, "leg{s}", mirror=True)
    b.add("shank", tube([S(732, 578, 63), S(722, 622, 67), S(710, 664, 70)], np.array([18, 16, 17]) * Q), LEG, "leg{s}", mirror=True)
    b.paint(lambda P: 0.55 * smoothstep(S(0, 330)[2], S(0, 480)[2], P[:, 2]) * (P[:, 1] < 0.02), BROWND, on=["trunk"])
    f = S(706, 676, 71)
    for i, (a, L) in enumerate(((-30, 78), (4, 90), (38, 78), (176, 54))):                      # the feet: three broad toes and one behind
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); l = L * Q; r = 15.5 * Q
        b.add(f"toe{i}", tube([f, f + d * l * 0.5 + (0, 0, 0.004), f + d * l * 0.92 - (0, 0, 0.003)], [r * 1.1, r, r * 0.86]), LEG, "leg{s}", mirror=True)
        c = f + d * l * 0.98; bony(b, f"claw{i}", lick([c - d * 0.01 + (0, 0, 0.004), c + d * l * 0.2 + (0, 0, 0.003), c + d * l * 0.42 - (0, 0, 0.012), c + d * l * 0.46 - (0, 0, 0.022)], [r * 0.82, r * 0.72, r * 0.42, 0.001], np.cross(d, (0, 0, 1)), 0.8), "leg{s}", True)


def add_feathers(b, tree):
    f = Fur(b, tree); rs = np.random.RandomState(2630); st = [(0, BROWND), (0.5, BROWN), (1, BROWNL)]
    for r, (Y, wide, count) in enumerate(((392, 72, 7), (358, 76, 7))):                        # the breast's feathers lie flat, two rows under the ruff
        for i in range(count):
            a = math.radians(-wide + 2 * wide * (i + 0.5 * (r % 2)) / (count - 0.5)); f.tuft("breast", S(688, Y) + np.array([math.sin(a), -math.cos(a), 0]) * 0.1, (0, 0, -1), 0.07, 0.044, st, "body", flick=0.004, thick=0.26, sink=0.006)
    for r, (Y, count) in enumerate(((384, 5), (352, 6))):                                        # and the back's, broad, two rows
        for i in range(count):
            a = math.radians(180 - 58 + 116 * (i + 0.25 + 0.0 * r) / (count - 0.5)); f.tuft("backf", S(690, Y) + np.array([math.sin(a), -math.cos(a), 0]) * 0.1, (0, 0, -1), 0.078, 0.056, st, "body", flick=0.006, thick=0.24, sink=0.006)
    for i, a in enumerate((-60, 0, 60, 125, 180, 235)):                                           # shallow points where the thigh ends
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0])
        b.add(f"cuff{i}", lick([S(730, 566, 62) + o * 0.026, S(731, 580, 63) + o * 0.027, S(732, 602, 64) + o * 0.028], [0.017, 0.016, 0.0012], o, 0.5), (BROWN, BROWND)[i % 2], "leg{s}", fuse=False, mirror=True)


POINT = ((0, 0.5, 0.5), (0.18, 0.88, 0.88), (0.42, 1, 1), (0.66, 0.84, 0.8), (0.85, 0.46, 0.42), (1, 0.02, 0.02))
FINGER = ((0, 0.5, 0.5), (0.14, 0.85, 0.85), (0.36, 1, 1), (0.52, 1, 0.96), (0.6, 0.72, 0.9), (0.68, 0.55, 0.74), (0.82, 0.46, 0.55), (0.93, 0.26, 0.3), (1, 0.02, 0.02))
TORN = ((0, 0.5, 0.5), (0.16, 0.8, 0.8), (0.4, 1, 1), (0.6, 1, 0.98), (0.655, 1, 0.55), (0.7, 0.98, 0.86), (0.77, 0.55, 0.82), (0.82, 0.78, 0.72), (0.89, 0.55, 0.34), (0.92, 0.46, 0.42), (1, 0.02, 0.02))
WHOLE = ((0, 0.5, 0.5), (0.2, 0.85, 0.85), (0.5, 1, 1), (0.78, 0.86, 0.84), (0.93, 0.45, 0.42), (1, 0.02, 0.02))


def add_wings(b):
    w = gl.Wing(b, S(700, 278, 68), grow=0.86); w.arm(BROWN, radii=(0.07, 0.055, 0.04, 0.034, 0.031, 0.02))
    shade = lambda f, g, s, st: ramp(f, st) * (1 - 0.22 * (g > 0.5) - 0.12 * (g == 0))[:, None]
    long_ = lambda f, g, s: shade(f, g, s, [(0, "#3A302C"), (0.36, "#352C2A"), (0.74, "#2B2523"), (1, "#3A302E")])
    for i, (t, L, a) in enumerate(((0.12, 0.24, -5), (0.3, 0.29, -4), (0.48, 0.34, -3), (0.66, 0.38, -3), (0.84, 0.42, -3))):       # the arm's, longer and longer outward
        w.feather(w.on(t) + (0, -0.015), a, L, 0.092, long_, WHOLE, off=-0.007 + 0.0012 * i, bow=0.1)
    for i, (a, L) in enumerate(((-4, 0.46), (0, 0.53), (5, 0.605), (10, 0.675), (15, 0.66), (20, 0.57), (25, 0.45))):                 # the hand's: fingers, the fourth the longest
        w.feather(w.on(1.0) + np.array([0.002 + 0.036 * i / 6, -0.012 - 0.005 * i / 6]), a, L, 0.084, long_, FINGER, off=0.001 + 0.0017 * i, bow=0.13)
    mid = lambda f, g, s: shade(f, g, s, [(0, BROWND), (0.5, BROWN), (1, BROWNL)])
    w.coverts((0.22, 0.39), 0.106, mid, 7, 0.014, POINT, far=22.0, near=-3.0)
    w.coverts((0.14, 0.26), 0.104, lambda f, g, s: shade(f, g, s, [(0, "#4A3E37"), (0.6, "#453A33"), (1, "#5C4E42")]), 7, 0.025, POINT, far=30.0, near=-5.0, thick=0.02)
    w.coverts((0.085, 0.15), 0.092, lambda f, g, s: shade(f, g, s, [(0, "#4A3E37"), (0.6, "#4B4038"), (1, "#665645")]), 7, 0.036, POINT, far=40.0, near=-6.0, drop=-0.026, thick=0.02)
    for i, (t, L, a) in enumerate(((0.62, 0.08, 118), (0.8, 0.085, 104), (0.98, 0.085, 82), (1.0, 0.08, 55))):       # points that break the wrist's edge
        w.feather(w.on(t) + (0.0, 0.012), a, L, 0.05, mid, POINT, off=0.0, thick=0.026)


def add_skirt(b, tree):
    ahead = caster(tree, lambda x, Y: (S(560, Y, x), np.array([0, 1.0, 0])))
    lay = lambda nm, O, l, col, sunk=0.02, f=9.0: b.add(nm, cutout(ahead, O, l, sunk, f), col, "body", fuse=False, surface="shell")
    full = lambda H_: H_ + [(-x, y) for x, y in H_[::-1] if x > 0.5]
    # the pelvis: a mask with a socket each side, hollow eyes, a tongue of bone hanging under it
    lay("tongue", full([(0, 545), (10, 526), (22, 505), (24, 470), (12, 462)][::-1]), 0.012, "#8E7F72"); lay("pelvis", full([(0, 416), (12, 410), (22, 416), (34, 408), (48, 412), (52, 426), (44, 440), (36, 446), (30, 462), (18, 470), (8, 466), (0, 470)]), 0.02, BONE, 0.03)
    for s in (1, -1):
        g = lambda O: [(x * s, y) for x, y in O]
        lay(f"socket{s}", g([(x, y) for x, y in so.oval(9, 8, (38, 425), n=14)]), 0.024, BONED, 0.01, 6.0); lay(f"hollow{s}", g([(8, 452), (8, 436), (17, 426), (24, 432), (20, 446)]), 0.024, "#2A2320", 0.01, 6.0); lay(f"pit{s}", g([(x, y) for x, y in so.oval(4, 4.5, (11, 460), n=10)]), 0.024, "#2A2320", 0.01, 6.0)
        # bones hung before it: short ones in the middle, long ones out over the thighs
        long_bone(b, f"short{s}", S(626, 470, 25 * s), S(622, 528, 31 * s), 0.0095, "body"); long_bone(b, f"femur{s}", S(636, 452, 50 * s), S(638, 528, 84 * s), 0.0118, "body", bow=(0, -0.006, 0))
        long_bone(b, f"low{s}", S(646, 538, 90 * s), S(712, 556, 118 * s), 0.0115, "body", bow=(0.012 * s, 0, 0)); long_bone(b, f"back{s}", S(724, 552, 116 * s), S(778, 500, 84 * s), 0.011, "body", bow=(0.012 * s, 0.006, 0))
        long_bone(b, f"belt{s}", S(640, 420, 62 * s), S(690, 408, 88 * s), 0.0105, "body", bow=(0.008 * s, -0.004, 0)); long_bone(b, f"belta{s}", S(700, 408, 88 * s), S(768, 420, 56 * s), 0.0105, "body", bow=(0.01 * s, 0.004, 0))
        for i, (X, x, dx) in enumerate(((664, 84, 26), (686, 92, 28), (708, 94, 26), (730, 88, 24), (752, 74, 20))):            # ribs, sprung out over the haunch
            P = [S(X, 416, x * s), S(X - 2, 446, (x + dx) * s), S(X - 8, 482, (x + dx + 5) * s), S(X - 18, 516 - 5 * i, (x + dx - 6) * s)]; bony(b, f"rib{i}{s}", tube(P, [0.0085, 0.0092, 0.0082, 0.0025], seg=8, per=4), "body")
        for i, X in enumerate((674, 690, 706, 722)):
            bony(b, f"knuckle{i}{s}", ell(S(X, 418, (90 - 3 * abs(i - 1)) * s), (0.0125, 0.0135, 0.0115), sub=2), "body")
    long_bone(b, "yoke", S(772, 410, -58), S(772, 410, 58), 0.0115, "body", bow=(0, 0.012, 0))
    for s in (1, -1):                                                                          # behind: ribs from the spine out over the haunch
        for i, (Y, k_) in enumerate(((432, 1.0), (456, 0.86))):
            bony(b, f"backrib{i}{s}", tube([S(784 - 3 * i, Y, 8 * s), S(780 - 4 * i, Y + 10, 42 * k_ * s), S(764 - 4 * i, Y + 30, 76 * k_ * s), S(742, Y + 58, 98 * k_ * s)], [0.0088, 0.0092, 0.008, 0.003], seg=8, per=4), "body")
    for i in range(4):
        bony(b, f"vertebra{i}", ell(S(786 - i * 2, 418 + 17 * i, 0), (0.0195 - 0.002 * i, 0.012, 0.0105), sub=2), "body")


def add_tail(b):
    for i, (x, L) in enumerate(((-0.62, 0.2), (0.7, 0.215), (-0.4, 0.23), (0.5, 0.25), (-0.12, 0.255), (0.24, 0.27))):
        o = S(752, 486 - 2 * i, 26 * x); d = unit(x * 0.75 + 0.1, 0.72, -0.86); t = np.array([q[0] for q in TORN]); P = [o + d * L * f - np.array([0, 0, 0.03]) * f * f for f in t]; W = 0.062
        (V, F), a, g, sd = vane(P, np.array([q[1] for q in TORN]) * W / 2, np.array([q[2] for q in TORN]) * W / 2, unit(0.1, 0.75, 0.66), 0.014)
        b.add(f"tail{i}", (V, F), None, "body", tint=ramp(a, [(0, "#2B2625"), (0.5, BLACK), (1, "#332C2C")]) * (1 - 0.2 * (g > 0.5) - 0.1 * (g == 0))[:, None], fuse=False)


def add_spurs(b):
    for i, (X, Y, x, d, L, r) in enumerate(((724, 648, 82, (0.5, 0.15, 1), 0.07, 0.0115), (722, 640, 84, (1, 0.1, 0.45), 0.034, 0.009), (720, 660, 82, (0.8, 0.5, 0.75), 0.045, 0.01), (704, 634, 54, (-0.9, -0.3, 0.6), 0.03, 0.0085))):
        d = unit(*d); p = S(X, Y, x); bony(b, f"spur{i}", lick([p - d * 0.012, p + d * L * 0.35 + (0.004, 0, 0), p + d * L * 0.7, p + d * L + (-0.004, 0, 0.004)], [r, r * 1.05, r * 0.65, 0.001], (0, 1, 0), 0.8), "leg{s}", True)


# --- the head ----------------------------------------------------------------------------------------------------------
def add_beak(b):
    P = [hd(604, 163), hd(576, 160), hd(550, 162), hd(534, 178), hd(532, 202)]; R = np.array([17.5, 17, 14.5, 9, 0.8]) * Q * BIG; V, F = tube(P, R, seg=16, per=5); V = V * (0.84, 1, 1); L = spline(P, per=8); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1)
    b.add("beak", outward((V, F)), None, "head", tint=np.where((j < 0.34)[:, None], srgb(BILLD), ramp(j, [(0.34, "#B8A97E"), (0.6, BILL), (1, "#EAE1C6")])), fuse=False, surface="shell")
    V, F = tube([hd(604, 176), hd(576, 178), hd(554, 180)], np.array([11, 8.5, 2.5]) * Q * BIG, seg=12, per=4); b.add("lowbeak", outward((V * (0.84, 1, 1), F)), "#AC9A68", "head", fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", ell(hd(580, 156, 12.5 * s), (0.0035, 0.0085, 0.0045), rot=(18, 0, 0), sub=2), INK, "head", fuse=False)


def add_crown(b):
    """The crown of bones: a band that dips behind, prongs crooked like antlers, a small skull before the tallest."""
    c = hd(637, 126); R = np.array((35, 40)) * Q * BIG; z = lambda a: (0.004 * math.cos(3 * a) - 0.004) * BIG
    at = lambda a, dz=0.0, k=1.0: c + np.array([math.sin(a) * R[0] * k, -math.cos(a) * R[1] * k, dz * Q * BIG + z(a)])
    from sculptkit import loop
    A = np.linspace(0, 2 * math.pi, 18, endpoint=False); bony(b, "band", loop([at(a) for a in A], 0.0125, seg=9, per=2), "head"); bony(b, "bandlow", loop([at(a, -8, 1.01) for a in A], 0.0095, seg=8, per=2), "head")
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 9, endpoint=False) + 0.35):                # teeth under the band
        p = at(a, -10, 1.03); bony(b, f"fang{i}", lick([p + (0, 0, 0.008), p - (0, 0, 0.008), p - (0, 0, 0.022)], [0.008, 0.007, 0.001], (math.sin(a), -math.cos(a), 0), 0.8), "head") if abs(math.sin(a)) > 0.5 or math.cos(a) < 0 else None
    for i, (a, L, r, k) in enumerate(((0.0, 76, 7.5, 0.12), (0.78, 42, 6.5, 0.5), (-0.78, 42, 6.5, 0.5), (1.45, 33, 5.8, 0.45), (-1.45, 33, 5.8, 0.45), (2.1, 40, 6.2, 0.42), (-2.1, 40, 6.2, 0.42), (2.8, 34, 6, 0.3), (-2.8, 34, 6, 0.3))):
        o = np.array([math.sin(a), -math.cos(a), 0]); l = L * Q * BIG; u = np.array([0, 0, 1.0]); r = r * Q * BIG; t = np.array([-o[1], o[0], 0]) * (0.028 if i % 2 else -0.028); p = at(a, 2)
        P = [p, p + u * l * 0.25 + o * l * 0.1 * k * 2 + t * l, p + u * l * 0.5 + o * l * 0.18 * k * 2 - t * l, p + u * l * 0.75 + o * l * 0.16 * k * 2 + t * l, p + u * l + o * l * 0.02]
        bony(b, f"prong{i}", tube(P, [r * 1.25, r, r * 0.92, r * 0.62, 0.001], seg=8, per=3), "head")
        if i in (1, 2, 5, 6):
            q = P[2]; bony(b, f"tine{i}", tube([q, q + u * l * 0.18 + o * l * 0.2, q + u * l * 0.4 + o * l * 0.24], [r * 0.75, r * 0.6, 0.001], seg=7, per=3), "head")
    p = at(0, 11, 1.06); w = Q * BIG; bony(b, "skullet", ell(p, np.array((15, 11, 13)) * w, sub=3), "head"); bony(b, "skulljaw", ell(p + np.array((0, -0.003, -13 * w)), np.array((9.5, 9, 8)) * w, sub=3), "head")
    for s in (1, -1):
        b.add(f"skulleye{s}", ell(p + np.array((6.2 * s, -9, -1)) * w, np.array((4.4, 3.5, 5)) * w, sub=2), "#2A2320", "head", fuse=False)
    b.add("skullnose", ell(p + np.array((0, -11.2, -9)) * w, np.array((1.8, 1.8, 2.8)) * w, sub=2), "#2A2320", "head", fuse=False)


def carrionqueen(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0085); whole = k.parts[:]; k.parts = [p for p in whole if p["name"] == "trunk"]; trunk = b.skin(0.0085); k.parts = whole
    add_feathers(b, tree); add_ruff(b); add_wings(b); add_skirt(b, trunk); add_tail(b); add_spurs(b); add_beak(b); add_crown(b)
    b.build(voxel=0.0085, smooth=4, band=0.0035, wband=0.04)
    a, h = 0.0285, 0.0235; E = [so.Face(tree, hd(610, 157, 22), (0.72, -0.68, 0.04), s) for s in (1, -1)]
    shape = lambda g: so.clip(so.oval(a * g, h * g, n=26), 0.32 * h * g, 0.5)
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            g = 1 - 2 * i
            if state in ("Open", "Fierce"):
                b.add("ring" + sd, cutout(f.at, so.oval(a * 1.42, h * 1.42, n=26), 0.0018, 0.008, 0.016), "#2A2321", "head", fuse=False)
            so.eye(b, f, "eye" + sd, state, [(shape(1.0), "#F1EDE6", None, 0.005), (so.clip(so.oval(a * 0.42, h * 0.5, (-0.12 * a, -0.12 * h), n=18), 0.3 * h, 0.5), "#B03A3A", None, 0.0066), (so.oval(a * 0.2, h * 0.28, (-0.12 * a, -0.14 * h), n=12), INK, None, 0.0082)], (a, h), INK, brow=(-0.02, 0.6), line=0.34, fine=0.014)
            if state == "Open":
                b.add("lid" + sd, cutout(f.at, so.stroke([(-a * 1.2, -0.3 * h), (0, 0.33 * h), (a * 1.25, 0.95 * h)], 0.0105), 0.0085, 0.005, 0.014), INK, "head", fuse=False)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    carrionqueen(*args())
