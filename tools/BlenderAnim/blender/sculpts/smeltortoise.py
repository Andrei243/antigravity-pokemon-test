# Smeltortoise (No. 2324 of our own, grown from Torkoal) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/smeltortoise.py -- <the export's Smeltortoise.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2324-Smeltortoise.jpg) and its three views: Torkoal grown into a
# furnace. The shell is a heap of coal alight in its cracks, held in riveted bands of iron over an iron rim, and the holes
# in it have become short chimneys, the tallest at the crown and the widest on the shoulder; the head is carried low and
# forward, awake now, a scowl under an iron helm with a plate at the jaw and another at the nape; iron on the knees, an
# iron plastron under the belly, steel claws. Torkoal's great cloud of smoke is one short curl over the tallest chimney.
# Joints: body (0, 0, 0.242), head (0, -0.194, 0.264), leg (0.13, -0.108, 0.143), hind (0.13, 0.13, 0.143), tail (0, 0.216, 0.198).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, ring_band, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

Bird = sibling("glacirune").Bird
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

ORANGE, LIT, SHADE = "#E4682A", "#F08038", "#B9481E"
IRON, IRON2, EDGE, STUD, BELL = "#4F433D", "#665851", "#352C28", "#7E7069", "#40352F"      # a shade under the drawing's: the game's light lifts iron to pale stone
COAL, COAL2, COAL3 = "#2C2726", "#3B3432", "#1E1A1A"
GLOW, HOT, DIM = "#FF6A1C", "#FFA530", "#D8431A"
RUST, BORE, SMOKE, SMOKE2 = "#6B4B3C", "#1C1615", "#8D7F7A", "#A2958F"
STEEL, INK, IRIS = "#AFABA7", "#1E1210", "#F3D9A0"

SC, SR = np.array([0, 0.045, 0.216]), np.array([0.208, 0.235, 0.308])                # the shell
HC, HR = np.array([0, -0.338, 0.312]), np.array([0.079, 0.092, 0.069])               # the head
RIMZ = 0.19


def crisp(shape, C):
    """A shape whose faces each keep points of their own, so that a strap of iron is lit flat on each side; its colours with it."""
    V, F = outward(shape); q = [i for f in F for i in f]; n = np.cumsum([0] + [len(f) for f in F])
    return (np.asarray(V)[q], [list(range(n[i], n[i + 1])) for i in range(len(F))]), np.asarray(C)[q]


# ---- the shell's own measures -----------------------------------------------------------------------------------------
def dome(a, e, lift=0.0):
    """A place on the shell: a radians round from the front toward +X, e up from its rim to the crown (0..pi/2)."""
    a, e = np.broadcast_arrays(np.asarray(a, float), np.asarray(e, float))
    d = np.stack([np.cos(e) * np.sin(a), -np.cos(e) * np.cos(a), np.sin(e)], -1)
    p = d * SR; n = d / SR; n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    return SC + p + n * np.asarray(lift, float)[..., None], n


def band(b, name, pts, w, lift, bone="body", studs=5, colour=IRON, thick=0.013):
    """A strap of iron over the shell along places (degrees round, degrees up): bevelled, a rivet every so often."""
    L = spline([(p[0] / 57.3, p[1] / 57.3, 0) for p in pts], n=33)
    P, N = dome(L[:, 0], L[:, 1])
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.cross(N, T)
    prof = ((-1, -0.6, 0), (-1, 0.55, 1), (-0.72, 1, 2), (0.72, 1, 2), (1, 0.55, 1), (1, -0.6, 0))
    V, C = [], []
    for i in range(33):
        for x, h, c in prof:
            V.append(P[i] + X[i] * x * w + N[i] * (lift + h * thick)); C.append((srgb(EDGE), srgb(EDGE) * 0.4 + srgb(IRON2) * 0.6, srgb(colour))[c])
    m = 6; F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(32) for j in range(m)] + [list(range(m))[::-1], [32 * m + j for j in range(m)]]
    shape, C = crisp((np.array(V), F), C)
    b.add(name, shape, None, bone, tint=C, fuse=False, surface="metal")
    for i in np.linspace(3, 29, studs).astype(int):
        b.add(f"{name}stud{i}", ell(P[i] + N[i] * (lift + thick), (0.0082, 0.0082, 0.0082), sub=2), STUD, bone, fuse=False, surface="metal")


def add_shell(b):
    k = b.k
    rs = np.random.RandomState(7)
    B = [(rs.uniform(0, 6.28), math.asin(rs.uniform(0.02, 1)), rs.uniform(0.18, 0.4)) for _ in range(60)]
    BD = np.array([[math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)] for a, e, _ in B])
    def lumps(V):                                             # coal: a dome of broken lumps
        d = V / np.linalg.norm(V, axis=1, keepdims=True)
        q = np.sort(np.arccos(np.clip(d @ BD.T, -1, 1)), axis=1)
        h = 0.045 * np.clip((q[:, 1] - q[:, 0]) / 0.16, 0, 1) - 0.028
        V = V * (1 + h * (V[:, 2] > 0.0))[:, None]
        V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.12, V[:, 2])
        return V
    V, F = ell(SC, SR, deform=lumps, sub=5)
    d = (V - SC) / SR; d /= np.linalg.norm(d, axis=1, keepdims=True)
    q = np.sort(np.arccos(np.clip(d @ BD.T, -1, 1)), axis=1); g = np.clip((q[:, 1] - q[:, 0]) / 0.14, 0, 1)[:, None]
    b.add("coal", (V, F), None, "body", tint=srgb(COAL3) * (1 - g) + srgb(COAL2) * g, fuse=False, surface="shell")
    # fire in the cracks: ragged seams that run between the bands, hotter at their hearts, and broken lumps between them
    SEAMS = ((38, 58, 0.17, 0.034, -0.75), (28, 36, 0.16, 0.026, -0.5), (72, 38, 0.17, 0.031, 1.25), (57, 21, 0.11, 0.021, 0.3), (-22, 44, 0.14, 0.024, 0.4), (-48, 26, 0.14, 0.024, 0.2), (-80, 40, 0.15, 0.028, 1.3),
                                           (104, 27, 0.12, 0.023, 0.9), (125, 47, 0.14, 0.027, 1.7), (152, 26, 0.14, 0.026, 1.2), (178, 45, 0.15, 0.026, 1.5), (-152, 27, 0.14, 0.026, 1.8), (-122, 45, 0.13, 0.025, 1.3), (-108, 22, 0.11, 0.02, 0.3), (0, 72, 0.12, 0.022, 0.2), (8, 24, 0.1, 0.018, 0.1))
    SP = [dome(math.radians(a), math.radians(e))[0] for a, e, *_ in SEAMS]
    for j in range(90):
        e = math.asin(1 - (j + 0.5) / 90); a = 2.39996 * j
        p, nr = dome(a, e)
        if min(np.linalg.norm(p - q) for q in SP) < 0.05 or e < 0.12:
            continue
        r2 = np.random.RandomState(900 + j); x = unit(*np.cross((0.1, 0.2, 1.0), nr)); y = np.cross(nr, x); Q = []
        r = r2.uniform(0.022, 0.036)
        for t in np.sort(r2.uniform(0, 2 * math.pi, 9)):
            for g, h in ((1.0, -0.008), (0.95, 0.003), (r2.uniform(0.35, 0.75), r2.uniform(0.006, 0.0115))):
                Q.append(p + (x * math.cos(t) + y * math.sin(t)) * r * g + nr * h)
        b.add(f"lump{j}", hull(np.array(Q), merge=8), ("#383130", COAL, "#433B38")[j % 3], "body", fuse=False, surface="shell")
    for i, (a, e, L, w, turn) in enumerate(SEAMS):
        L, w = L * 1.15, w * 2.15
        o, n = dome(math.radians(a), math.radians(e)); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x)
        x, y = x * math.cos(turn) + y * math.sin(turn), y * math.cos(turn) - x * math.sin(turn)
        r2 = np.random.RandomState(40 + i)
        Q = [0.35 * w * np.sin(3.1 * np.linspace(-1, 1, 9) + i) + r2.uniform(-0.25, 0.25, 9) * w, r2.uniform(0.5, 1.3, 9), np.zeros(9)]
        way, fat, _ = spline(np.stack(Q, 1), per=3).T; t = np.linspace(-1, 1, 25)
        half = w * (1 - np.abs(t) ** 2.2) * fat * 0.5 + 0.0012
        def at(u, v, l, o=o, x=x, y=y):
            q = (o + np.multiply.outer(u, x) + np.multiply.outer(v, y) - SC) / SR; q /= np.linalg.norm(q, axis=1, keepdims=True)
            n = q / SR; n /= np.linalg.norm(n, axis=1, keepdims=True)
            return SC + q * SR + n * np.asarray(l)[:, None]
        for nm, s, l, c in (("ember", 1.32, 0.0055, "#7A2414"), ("seam", 1.0, 0.008, GLOW), ("heart", 0.45, 0.0105, HOT)):
            top = [(t[j] * L / 2 * (0.75 if s < 1 else 1), way[j] + half[j] * s) for j in range(25)]; bot = [(t[j] * L / 2 * (0.75 if s < 1 else 1), way[j] - half[j] * s) for j in range(24, -1, -1)]
            b.add(f"{nm}{i}", cutout(at, top + bot[(0 if s < 1 else 0):], l, 0.012, 0.03), c, "body", fuse=False, glow=None if nm == "ember" else c)
    # the bands: two hoops that cross over the crown, ribs that rise to them, and one low round the shoulder
    H = 0.009
    band(b, "hoopA", [(-86, -2), (-62, 30), (-20, 53), (32, 52), (66, 28), (92, -2)], 0.0205, H + 0.004, studs=7)
    band(b, "hoopB", [(38, -2), (62, 27), (98, 46), (142, 47), (178, 24), (196, -2)], 0.0205, H + 0.002, studs=7)
    band(b, "hoopC", [(-38, -2), (-66, 27), (-102, 46), (-146, 47), (-182, 24), (-200, -2)], 0.0205, H + 0.002, studs=7)
    band(b, "ribA", [(64, -3), (62, 18), (52, 40), (30, 62), (-40, 84)], 0.018, H, studs=5)
    band(b, "ribB", [(-10, 2), (-9, 25), (-8, 52)], 0.018, H, studs=3)
    band(b, "ribC", [(-120, -3), (-121, 20), (-128, 48), (-150, 74), (120, 80), (98, 50)], 0.018, H, studs=6)
    band(b, "ribD", [(122, -3), (124, 20), (134, 44)], 0.018, H, studs=3)
    band(b, "ribE", [(-60, -3), (-64, 18), (-72, 40)], 0.018, H, studs=3)
    # the rim, a heavy flange with rivets, dipped at the neck; the iron plastron under it
    n = 72; prof = ((-0.02, 0.02, 0), (0.012, 0.024, 2), (0.024, 0.014, 1), (0.026, -0.014, 0), (0.012, -0.025, 0), (-0.02, -0.022, 0)); V, C = [], []
    def rim(a):
        up = 0.062 * np.clip(np.cos(a), 0, 1) ** 1.6
        return np.array([math.sin(a) * (SR[0] + 0.006), SC[1] - math.cos(a) * (SR[1] + 0.008), RIMZ + 0.018 + up])
    for i in range(n):
        a = 2 * math.pi * i / n; o = unit(math.sin(a), -math.cos(a), 0); p = rim(a)
        for r, z, c in prof:
            V.append(p + o * r + (0, 0, z)); C.append((srgb(EDGE), srgb(IRON2), srgb(IRON))[c])
    F = [[i * 6 + j, i * 6 + (j + 1) % 6, ((i + 1) % n) * 6 + (j + 1) % 6, ((i + 1) % n) * 6 + j] for i in range(n) for j in range(6)]
    shape, C = crisp((np.array(V), F), C)
    b.add("rim", shape, None, "body", tint=C, fuse=False, surface="metal")
    for i in range(20):
        a = 2 * math.pi * (i + 0.5) / 20; o = unit(math.sin(a), -math.cos(a), 0.3)
        b.add(f"rimstud{i}", ell(rim(a) + o * 0.0235 + (0, 0, -0.004), (0.0088,) * 3, sub=2), STUD, "body", fuse=False, surface="metal")
    k.add("belly", ell((0, 0.03, 0.195), (0.166, 0.205, 0.1)), BELL, "body", surface="metal")


def add_chimneys(b):
    """Short stacks of iron with a collar, a dark bore and rust at their feet; the tallest smokes."""
    for i, (a, e, L, r, lean) in enumerate(((150, 78, 0.125, 0.034, (0.0, 0.1, 0.5)), (62, 52, 0.112, 0.0375, (0.25, 0, 0.35)), (-52, 56, 0.1, 0.034, (-0.15, 0, 0.7)), (-165, 48, 0.09, 0.029, (0, 0.1, 0.2)), (108, 33, 0.092, 0.029, (0.1, 0, 0.35)), (-112, 36, 0.092, 0.029, (0, 0, 0.35)), (-12, 80, 0.072, 0.024, (0, -0.15, 0.8)))):
        p, n = dome(math.radians(a), math.radians(e)); d = unit(*(n + np.array(lean)))
        p = p - d * 0.022
        prof = [(0, 0), (r * 1.42, 0), (r * 1.4, 0.026), (r * 1.13, 0.036), (r * 0.98, L * 0.74), (r * 1.2, L * 0.76), (r * 1.22, L), (r * 0.86, L + 0.003), (r * 0.8, L * 0.7), (0, L * 0.68)]
        prof = [(q, s + 0.022 * (s > 0)) for q, s in prof]
        V, F = lathe(p, d, prof, seg=20)
        s = (V - p) @ d; q = np.linalg.norm(V - p - np.outer(s, d), axis=1)
        t = smoothstep(L * 0.25, L * 0.75, s)[:, None]
        C = srgb(RUST) * (1 - t) + srgb(IRON) * t
        C[(q > r * 1.15) & (s > L * 0.6)] = srgb(IRON2); C[(q < r * 0.9) & (s > L * 0.5)] = srgb(BORE); C[(q > r * 1.3) & (s < 0.06)] = srgb(EDGE)
        b.add(f"stack{i}", (V, F), None, "body", tint=C, fuse=False, surface="metal")
        x = unit(*np.cross(d, (0.3, 1, 0.1))); y = np.cross(d, x)
        for j in range(5):
            o = x * math.cos(1.257 * j) + y * math.sin(1.257 * j)
            b.add(f"stack{i}stud{j}", ell(p + d * 0.05 + o * r * 1.27, (0.0068,) * 3, sub=1), STUD, "body", fuse=False, surface="metal")
        if i == 0:
            top = p + d * (L + 0.02)
    return top


def add_smoke(k, top):
    P = spline([top + np.array(q) for q in ((0, 0, -0.03), (0.004, 0.012, 0.008), (-0.006, 0.038, 0.024), (0.012, 0.07, 0.03), (0.03, 0.108, 0.043))], n=9)
    k.add("smoke", tube(P, np.linspace(0.021, 0.0085, 9), seg=12), SMOKE, "body")
    for i, (j, dx, dz, r) in enumerate(((2, 0.014, 0.0, 0.025), (4, -0.013, 0.006, 0.026), (5, 0.012, 0.004, 0.022), (7, -0.006, 0.006, 0.0165))):
        k.add(f"puff{i}", ell(P[j] + (dx, 0, dz), (r, r, r * 0.85), sub=3), (SMOKE, SMOKE2)[i % 2], "body")
    k.build(voxel=0.0055, smooth=3, name="smoke")


def add_flesh(k):
    k.add("trunk", ell((0, 0.0, 0.228), (0.15, 0.2, 0.068)), ORANGE, "body")
    k.add("breast", ell((0, -0.165, 0.232), (0.105, 0.09, 0.075)), ORANGE, "body")
    k.add("neck", tube([(0, -0.15, 0.25), (0, -0.225, 0.275), (0, -0.295, 0.3)], [0.088, 0.075, 0.066], seg=20), ORANGE, "head")
    k.add("head", ell(HC, HR), ORANGE, "head")
    k.add("snout", ell(HC + (0, -0.062, -0.013), (0.058, 0.046, 0.046)), ORANGE, "head")
    k.add("jaw", ell(HC + (0, -0.03, -0.043), (0.063, 0.068, 0.028)), ORANGE, "head")
    for nm, bone, x, y in (("leg", "leg{s}", 0.152, -0.132), ("hind", "hind{s}", 0.142, 0.165)):
        s = -1 if nm == "leg" else 1
        k.add(nm + "top", ell((x * 0.9, y * 0.94, 0.185 if s < 0 else 0.155), (0.07, 0.079, 0.072 if s < 0 else 0.06)), ORANGE, bone, mirror=True)
        k.add(nm, tube([(x * 0.98, y, 0.17), (x * 1.09, y + s * 0.012, 0.1), (x * 1.12, y + s * 0.01, 0.059)], [0.062, 0.057, 0.058]), ORANGE, bone, mirror=True)
        k.add(nm + "foot", ell((x * 1.13, y + s * 0.012 - 0.012, 0.031), (0.064, 0.066, 0.032)), ORANGE, bone, mirror=True)
        for i, dx in enumerate((-0.036, 0.0, 0.036)):
            t = np.array([x * 1.13 + dx, y + s * 0.012 - 0.062 + 9 * dx * dx, 0.03])
            k.add(f"{nm}claw{i}", lick([t + (0, 0.018, 0.006), t + (0, -0.006, 0.005), t + (0, -0.025, -0.002), t + (0, -0.04, -0.021)], [0.013, 0.016, 0.0125, 0.002], (1, 0, 0), 0.9), STEEL, bone, fuse=False, mirror=True, surface="shell")
    k.add("tail", tube([(0, 0.19, 0.155), (0.016, 0.26, 0.142), (0.05, 0.312, 0.152), (0.08, 0.338, 0.19)], [0.05, 0.042, 0.027, 0.007]), ORANGE, "tail")
    k.paint(lambda P: 0.85 * inside(P[:, 2] - 0.2, 0.03) * inside(np.abs(P[:, 0]) - 0.09, 0.02), SHADE, on=["trunk", "breast", "neck"])
    k.paint(lambda P: 0.55 * inside(P[:, 2] - 0.035, 0.025), SHADE, on=["leg", "hind"])
    k.paint(lambda P: 0.6 * inside(np.linalg.norm((P - HC - (0, -0.05, 0.0)) / (0.075, 0.07, 0.03), axis=1) - 1, 0.3), LIT, on=["head", "snout"])
    # creases of old hide on the neck
    for i, y in enumerate((-0.2, -0.228)):
        k.paint(lambda P, y=y: 0.7 * inside(np.abs(P[:, 1] - y + 0.25 * (P[:, 2] - 0.25)) - 0.002, 0.004) * inside(P[:, 2] - 0.285, 0.015) * inside(0.2 - P[:, 2], 0.01), SHADE, on=["neck", "breast"])


def add_armour(b, tree):
    k = b.k
    def rays(ray):
        def at(u, v, l):
            o_ = []
            for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                o, d = ray(a, c); q = tree.ray_cast(Vector(o), Vector(d))
                o_.append((np.array(q[0]) if q[0] is not None else o + d * 0.3) - d * h)
            return np.array(o_)
        return at
    def plate(name, at, O, lift, bone, mirror=False, studs=(), colour=IRON):
        c = np.mean(O, axis=0)
        b.add(name + "rim", cutout(at, [tuple(c + (np.array(p) - c) * 1.1) for p in O], lift - 0.005, 0.016, 0.018), EDGE, bone, fuse=False, mirror=mirror, surface="metal")
        b.add(name, cutout(at, O, lift, 0.016, 0.018), colour, bone, fuse=False, mirror=mirror, surface="metal")
        P = at(np.array([q[0] for q in studs]), np.array([q[1] for q in studs]), np.full(len(studs), lift + 0.001))
        for i, p in enumerate(P):
            b.add(f"{name}stud{i}", ell(p, (0.0066,) * 3, sub=2), STUD, bone, fuse=False, mirror=mirror, surface="metal")
    # the helm: a cap over the crown that comes down to a scowl at the nose (u round from the front, v up)
    def skull(u, v):
        a, e = u / 0.09, v / 0.09
        d = np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])
        return HC + (0, -0.012, 0) + d * 0.3, -d
    at = rays(skull)
    O = [(0.0, 0.018), (0.034, 0.03), (0.066, 0.041), (0.098, 0.047), (0.142, 0.041), (0.158, 0.062), (0.14, 0.088), (0.09, 0.1), (0.045, 0.092)]
    cap = O + [(-u, v) for u, v in O[:0:-1]]
    # over the crown the two ways round meet: the helm is a shell of rows instead
    th = np.linspace(-1, 1, 41); low = np.interp(np.abs(th) * 0.165, [0, 0.034, 0.066, 0.098, 0.145, 0.165], [0.021, 0.031, 0.041, 0.046, 0.04, 0.05])
    G = []
    for lift in (0.0145, 0.002):
        for f in (0, 0.06, 0.3, 0.6, 0.88):
            G.append(at(th * 0.165, low + (0.141 - low) * f, np.full(41, lift - 0.006 * (f == 0 and lift > 0.01))))
    m = 41; V = np.concatenate(G); F = []
    for i in range(4):
        for j in range(m - 1):
            F.append([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j]); q = 5 * m
            F.append([q + i * m + j, q + (i + 1) * m + j, q + (i + 1) * m + j + 1, q + i * m + j + 1])
    for j in range(m - 1):
        F.append([5 * m + j, 5 * m + j + 1, j + 1, j]); F.append([4 * m + j, 4 * m + j + 1, 9 * m + j + 1, 9 * m + j])
    for i in range(4):
        F.append([i * m, (i + 1) * m, 5 * m + (i + 1) * m, 5 * m + i * m]); F.append([i * m + m - 1, 5 * m + i * m + m - 1, 5 * m + (i + 1) * m + m - 1, (i + 1) * m + m - 1])
    C = np.tile(srgb(IRON), (len(V), 1)); C[:m] = srgb(EDGE); C[m:2 * m] = srgb(IRON2); C[5 * m:] = srgb(EDGE)
    b.add("helm", outward((V, F)), None, "head", tint=C, fuse=False, surface="metal")
    b.add("helmcrown", ell(HC + (0, 0.008, 0.064), (0.036, 0.056, 0.0165), sub=3), IRON, "head", fuse=False, surface="metal")
    for i, u in enumerate((-0.135, -0.1, -0.066, -0.032, 0.032, 0.066, 0.1, 0.135)):
        p = at([u], [np.interp(abs(u), [0.03, 0.066, 0.1, 0.14], [0.042, 0.054, 0.059, 0.055])], [0.0155])[0]
        b.add(f"helmstud{i}", ell(p, (0.0066,) * 3, sub=2), STUD, "head", fuse=False, surface="metal")
    side = rays(lambda y, z: (np.array([0.4, y, z]), np.array([-1.0, 0, 0])))
    plate("jawplate", side, [(-0.352, 0.262), (-0.33, 0.252), (-0.302, 0.262), (-0.29, 0.285), (-0.298, 0.314), (-0.318, 0.32), (-0.334, 0.3), (-0.35, 0.284)], 0.011, "head", True, ((-0.313, 0.303), (-0.306, 0.277)))
    plate("nape", side, [(-0.268, 0.282), (-0.214, 0.276), (-0.206, 0.33), (-0.256, 0.345)], 0.011, "head", True, ((-0.254, 0.292), (-0.226, 0.29)))
    # the knees: an eight-sided plate and its strap
    for x, y, bone in ((0.166, -0.14, "leg{s}"),):
        front = rays(lambda u, v: (np.array([x + u * 0.8 + 0.16, y - 0.4 + u * 0.55, v]), unit(-0.38, 0.92, 0)))
        plate("knee", front, [(-0.03, 0.112), (0.0, 0.1), (0.03, 0.112), (0.042, 0.14), (0.034, 0.176), (0.012, 0.194), (-0.02, 0.19), (-0.042, 0.158)], 0.014, bone, True, ((-0.024, 0.13), (0.028, 0.132), (0.018, 0.175), (-0.02, 0.168)), IRON2)
        b.add("strap", ring_band((0.1555, -0.1375, 0.146), (0.24, -0.17, -1), 0.0595, 0.027, thick=0.009, nu=49), BELL, bone, fuse=False, mirror=True, surface="metal")


EYE = [(-1.0, -0.62), (-0.4, -0.1), (0.2, 0.36), (0.75, 0.72), (1.0, 0.5), (0.95, -0.15), (0.6, -0.72), (0.0, -0.95), (-0.6, -0.92)]


def look(u, v):
    C = np.tile(srgb(IRIS), (len(u), 1))
    C[np.hypot((u + 0.18) / 0.4, (v + 0.2) / 0.52) < 1] = srgb(INK)
    C[np.hypot((u + 0.02) / 0.13, (v + 0.02) / 0.15) < 1] = (1, 1, 1)
    return C


def smeltortoise(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_flesh(k)
    tree = b.skin(0.0075)
    add_armour(b, tree)
    add_shell(b)
    top = add_chimneys(b)
    # a sullen mouth, its corners down, and two nostrils
    L = [(-0.062, -0.066, -0.047), (-0.044, -0.096, -0.034), (0, -0.111, -0.025), (0.044, -0.096, -0.034), (0.062, -0.066, -0.047)]
    P = []
    for q in spline([HC + np.array(p) for p in L], n=15):
        d = unit(q[0] * 1.0, -1, 0); h = tree.ray_cast(Vector(q - np.array(d) * -0.2), Vector(-np.array(d))); P.append(np.array(h[0]) if h[0] is not None else q)
    b.add("mouth", outward(tube(P, np.interp(np.arange(15), [0, 2, 12, 14], [0.0015, 0.0038, 0.0038, 0.0015]), seg=8, per=2)), INK, "head", fuse=False)
    big = b.grow((0, -0.235, 0.27), 1.13)
    k.decal(big(HC + (0.017, -0.105, 0.002)), unit(0.4, -1, 0.25), (0.0058, 0.008), INK, up=(-0.4, 0, 1), eps=0.003, rings=6, segs=24, mirror=True)
    b.build(voxel=0.0084, smooth=4, band=0.006, wband=0.045)
    n = unit(0.72, -0.69, 0.05); p = big(HC + (0.059, -0.058, 0.0135))
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0245, 0.02), EYE, look, ORANGE if state != "Fierce" else INK, INK, rimwide=1.22, shut=1.0, line=0.22, rings=40, segs=128))
    add_smoke(k, top)
    k.export(out)


if __name__ == "__main__":
    smeltortoise(*args())
