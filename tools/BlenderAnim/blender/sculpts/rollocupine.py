# Rollocupine (No. 2777 of our own, grown from Togedemaru) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rollocupine.py -- <the export's Rollocupine.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2777-Rollocupine.jpg) and its three views: Togedemaru's round
# hedgehog grown into a ball of steel on four stub feet: grey gores and slate ones over a riveted bowl, blunt spines all
# over it, some banded in yellow; a small bear-like steel face in the middle of a ruff of two rounds of broad banded
# spines; two jointed tails; and the spine of its back become a lightning rod, slate and grey sleeves with lit yellow
# rings between them, standing up out of a collar and leaning back.
# Joints: body (0, 0, 0.169), arm (0.091, -0.091, 0.136), leg (0.058, -0.026, 0.065): the forefeet are on arm, the hind
# ones on leg, both in part. No head bone: face and ears are on body.
# Importable: quill (a blunt steel spine of any width and thickness with crisp bands), sleeved (a rod of stacked rings).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, loop, srgb, inside, smoothstep, unit, spline, axes, spread, outward, sibling, args

g_ = sibling("glacirune"); Bird, ramp = g_.Bird, g_.ramp
cutout = sibling("totemsight").cutout; so = sibling("somnarna"); states = sibling("raitenko").states; eased = sibling("mephitarch").eased
seen = sibling("dryadeon").seen; normals = sibling("guillotyne").normals; lick = sibling("kirinine").lick

GREY, SLATE = ("#BAC4C9", "#8A949B", "#5E6870"), ("#5A6A76", "#384755", "#242F3A")
YELLOW, GLOW, INK, SEAM, NOSE = "#F5D72A", "#FFE64E", "#15181E", "#3B4751", "#33302F"
VOXEL = 0.0058
C, R = np.array([0, 0.004, 0.222]), np.array([0.166, 0.163, 0.186])                         # the ball
HC, HR = np.array([0, -0.204, 0.226]), np.array([0.09, 0.066, 0.084])                       # the face


def steel(N, tones):
    """The tone of a metal by the way it looks: lit above, its own to the side, dark below."""
    return ramp(N @ unit(0.2, -0.5, 0.84), [(-1, tones[2]), (-0.45, tones[2]), (0.0, tones[1]), (0.5, tones[1]), (0.92, tones[0]), (1, tones[0])])


def quill(b, name, p, d, L, w, t, face, bone, stops, m=10, square=2.6, sink=0.02, tip=0.86):
    """
    A blunt spine of steel from p along d, L long: w and t its half width and half thickness at the root and at the end,
    its broad side toward face. stops: [(share of the length, tones)...], each tone from there to the next, their edges crisp.
    """
    p, d = np.array(p, float), unit(*d); f = np.array(face, float); f = f - d * (f @ d); f = unit(*f) if np.linalg.norm(f) > 1e-3 else axes(d)[0]; s = np.cross(d, f)
    a = 2 * math.pi * (np.arange(m) + 0.5) / m; e = 2 / square; X, Y = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e
    T = [(-sink / L, 1.0, 0)]
    for i, (g, _) in enumerate(stops):
        if i:
            T += [(g - 0.004, 1.0, i - 1), (g + 0.004, 1.0, i)]
    T += [(0.93, 1.0, len(stops) - 1), (0.985, tip, len(stops) - 1), (1.0, tip * 0.6, len(stops) - 1)]; V, C_ = [], []
    N = X[:, None] * s + Y[:, None] * f; N /= np.linalg.norm(N, axis=1, keepdims=True)
    for g, q, i in T:
        h = np.clip(g, 0, 1); ww, tt = (w[0] + (w[1] - w[0]) * h) * q, (t[0] + (t[1] - t[0]) * h) * q; tone = stops[i][1]
        V.append(p + d * L * g + X[:, None] * ww * s + Y[:, None] * tt * f); C_.append(np.tile(srgb(tone), (m, 1)) * (0.8 + 0.2 * smoothstep(-0.6, 0.3, N[:, 2]))[:, None] if isinstance(tone, str) else steel(N + d * (0.6 if q < 1 else 0.12), tone))
    n = len(V); V = np.vstack(V + [[V[0].mean(0)], [V[-1].mean(0)]]); C_ = np.vstack(C_ + [C_[0][:1], C_[-1][:1]])
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, n * m - m + j, n * m - m + (j + 1) % m] for j in range(m)]
    b.add(name, outward((V, F)), None, bone, tint=np.clip(C_, 0, 1), fuse=False, surface="metal")


def sleeved(b, name, p, d, rings, bone, m=20):
    """A rod of turned rings, (how far along, radius, tones or a lit colour) each, a hard edge between any two of another make."""
    d = unit(*d); x, y = axes(d); a = 2 * math.pi * np.arange(m) / m; N = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y; k = 0
    group, last = [], None
    def flush():
        nonlocal k
        if len(group) > 1:
            V = np.vstack([np.array(p) + d * s + N * r for s, r, _ in group] + [[np.array(p) + d * group[0][0]], [np.array(p) + d * group[-1][0]]]); n = len(group); lit = isinstance(group[0][2], str)
            F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, n * m - m + j, n * m - m + (j + 1) % m] for j in range(m)]
            tone = group[0][2]; c = np.tile(srgb(tone), (len(V), 1)) if lit else np.vstack([steel(N, tone)] * n + [srgb(tone[1])[None]] * 2)
            b.add(f"{name}{k}", outward((V, F)), None, bone, tint=c, fuse=False, **(dict(glow="#FFE23A") if lit else dict(surface="metal"))); k += 1
    for g in rings:
        if last is not None and g[2] is not last:
            flush(); group = []
        group.append(g); last = g[2]
    flush()


def ball(d, lift=0.0):
    d = unit(*d); p = C + d / math.sqrt(((d / R) ** 2).sum()); n = (p - C) / R ** 2; n /= np.linalg.norm(n); return p + n * lift, n


def rim(a):
    """How high the bowl stands at the angle a from the front: a low point before and behind, two peaks at the sides' backs."""
    return 0.108 + 0.02 * np.cos(2 * a) ** 2 * (np.cos(a) < 0) + 0.012 * np.cos(a)


GORES = (math.radians(74), math.radians(118))


FEET = (("arm", 0.088, -0.092, 0.036), ("leg", 0.08, 0.085, 0.034))


def add_body(k):
    k.add("ball", ell(C, R), GREY[1], "body")
    k.add("head", ell(HC, HR), GREY[1], "body")
    k.add("neck", tube([HC + (0, 0.03, 0), (0, -0.12, 0.222)], [0.075, 0.09], seg=20), SLATE[1], "body")
    k.add("snout", ell(HC + (0, -0.056, -0.018), (0.043, 0.032, 0.034)), GREY[1], "body")
    k.add("chin", ell(HC + (0, -0.036, -0.046), (0.05, 0.034, 0.03)), GREY[1], "body")
    for nm, x, y, r in FEET:
        for s, side in ((1, "R"), (-1, "L")):
            k.add(f"{nm}hip{side}", ell((x * s * 1.02, y, 0.088), (r * 1.42, r * 1.42, 0.044)), SLATE[1], nm + side)
            k.add(f"{nm}shin{side}", tube([(x * s * 1.05, y - 0.002, 0.075), (x * s * 1.08, y - 0.008, 0.033)], [r, r * 0.94], seg=16), GREY[1], nm + side)
            for j, dx in enumerate((-0.022, 0, 0.022)):
                k.add(f"{nm}toe{side}{j}", ell((x * s * 1.08 + dx, y - 0.036 + 8 * dx * dx, 0.0135), (0.0118, 0.02, 0.0135), sub=3), GREY[1], nm + side)
    def lon(P):
        return np.arctan2(np.abs(P[:, 0]), -(P[:, 1] - C[1]))
    k.paint(lambda P: inside(np.abs(lon(P) - sum(GORES) / 2) - (GORES[1] - GORES[0]) / 2, 0.012), SLATE[1], on=["ball"])
    k.paint(lambda P: inside(P[:, 2] - rim(np.arctan2(P[:, 0], -(P[:, 1] - C[1]))), 0.0025), SLATE[1], on=["ball"])
    k.paint(lambda P: 0.55 * smoothstep(0.3, 0.41, P[:, 2]), GREY[0], on=["ball"])
    k.paint(lambda P: 0.6 * inside(P[:, 2] - 0.05, 0.03), SLATE[2], on=["ball", "armhip", "leghip"])
    k.paint(lambda P: 0.5 * smoothstep(0.02, 0.07, P[:, 2] - HC[2]), GREY[0], on=["head"])
    k.paint(lambda P: 0.45 * inside(P[:, 2] - HC[2] + 0.05, 0.02), GREY[2], on=["head", "chin"])


def add_shell(b):
    """The seams of the ball, its bowl's lip and rivets."""
    def meridian(a, top=1.32, low=0.112):
        P = []
        for e in np.linspace(-1.2, top, 26):
            q, _ = ball((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)), 0.0005)
            if q[2] > low:
                P.append(q)
        return P
    for i, a in enumerate((GORES[0], GORES[1], -GORES[0], -GORES[1])):
        P = meridian(a); b.add(f"seam{i}", outward(tube(P, [0.0031] * len(P), seg=6, per=1)), SEAM, "body", fuse=False, surface="metal")
    def lip(z0, lift):
        P = []
        for a in np.linspace(0, 2 * math.pi, 72, endpoint=False):
            z = float(rim(np.array(a))) + z0; q = math.sqrt(max(1 - ((z - C[2]) / R[2]) ** 2, 0)); P.append((math.sin(a) * (R[0] * q + lift), C[1] - math.cos(a) * (R[1] * q + lift), z))
        return P
    b.add("lip", loop(lip(-0.002, 0.001), 0.0062, seg=8, per=1), SLATE[0], "body", fuse=False, surface="metal")
    b.add("lipshade", loop(lip(0.006, 0.0), 0.0034, seg=6, per=1), SEAM, "body", fuse=False, surface="metal")
    for i, a in enumerate((68, 84, 96, 112, 152, 208, 248, 264, 276, 292)):
        a = math.radians(a); z = float(rim(np.array(a))) - 0.02; q = math.sqrt(1 - ((z - C[2]) / R[2]) ** 2); p = np.array([math.sin(a) * R[0] * q, C[1] - math.cos(a) * R[1] * q, z]); b.add(f"rivet{i}", outward(ell(p, (0.0072, 0.0072, 0.0072), sub=2)), GREY[0], "body", fuse=False, surface="metal")
    for s in (1, -1):                                                              # the join of the bowl's two halves
        P = []
        for z in np.linspace(0.1, 0.05, 8):
            q = math.sqrt(1 - ((z - C[2]) / R[2]) ** 2); P.append((s * (R[0] * q + 0.0005) * math.sin(math.radians(90)), C[1], z))
        b.add(f"join{s}", outward(tube(P, [0.003] * 8, seg=6, per=1)), SEAM, "body", fuse=False, surface="metal")


def add_ruff(b):
    c = np.array([0, -0.148, HC[2] - 0.004]); m = 13
    for layer, (dy, back, r0, w, k_) in enumerate(((-0.012, 0.10, 0.055, (0.0235, 0.0165), 1.0), (0.018, 0.34, 0.06, (0.0215, 0.0145), 0.93))):
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * layer) / m; d = unit(math.sin(a), back, math.cos(a)); g = 0.142 if i == 0 and layer == 0 else (0.112, 0.124, 0.116)[i % 3] * k_
            ww = (0.031, 0.0205) if i == 0 and layer == 0 else w; o = c + (0, dy + 0.004 * (i % 2), 0) + d * r0
            quill(b, f"ruff{layer}{i}", o, d, g, ww, (0.0125, 0.0095), (0, -1, 0.0), "body", [(0, SLATE), (0.56, YELLOW), (0.76, GREY if layer == 0 else SLATE)], m=12, square=3.2)


def add_spines(b):
    """Blunt studs over the ball: grey ones, and slate ones banded in yellow, thickest over the back."""
    rows = [(e, a, k) for e, A in ((58, (62, 118, 180)), (36, (42, 74, 104, 136, 165)), (14, (56, 84, 112, 142, 168)), (-8, (66, 95, 124, 153, 180)), (-27, (82, 112, 138))) for k, a in enumerate(A)]; n = 0
    for e, a, k in rows:
        for s in (1, -1):
            if s < 0 and a > 176:
                continue
            q, z = math.radians(a + 5 * math.sin(3 * a + e)), math.radians(e + 4 * math.sin(2 * a)); d = np.array([s * math.sin(q) * math.cos(z), -math.cos(q) * math.cos(z), math.sin(z)]); p, nr = ball(d)
            banded = (k + (e in (58, 14, -27))) % 2 == 0; L = (0.077 if banded else 0.056) * (1 + 0.1 * math.sin(7 * a + e)); r = 0.0215 if banded else 0.0185; w = unit(*(nr + np.array([0, 0.22, 0.1])))
            quill(b, f"stud{n}", p, w, L, (r * 1.08, r * 0.47), (r * 1.08, r * 0.47), (0, 0, 1), "body", [(0, SLATE), (0.5, YELLOW), (0.72, GREY)] if banded else [(0, GREY)], m=14, square=2.0); n += 1
    for i, (x, y, L) in enumerate(((0.0, -0.045, 0.075), (0.062, -0.02, 0.066), (-0.062, -0.02, 0.066), (0.03, -0.085, 0.05), (-0.034, -0.088, 0.052))):                # those on its crown, before the rod
        z = C[2] + R[2] * math.sqrt(1 - (x / R[0]) ** 2 - ((y - C[1]) / R[1]) ** 2); quill(b, f"top{i}", (x, y, z), (x * 4, -0.12, 1), L, (0.022, 0.013), (0.022, 0.013), (0, -1, 0), "body", [(0, GREY), (0.52, YELLOW), (0.76, GREY)] if i < 1 else ([(0, SLATE), (0.5, YELLOW), (0.72, GREY)] if i in (1, 2) else [(0, GREY)]), m=14, square=2.0)


def add_rod(b):
    p = np.array([0.0, 0.055, 0.385]); d = unit(0.17, 0.26, 1)
    sleeved(b, "collar", p, d, [(-0.03, 0.062, SLATE), (0.012, 0.0565, SLATE), (0.026, 0.047, SLATE), (0.03, 0.036, SLATE)], "body", m=12)
    r = lambda s: 0.0315 - 0.0135 * s; S = []; n = 5; h = 0.036
    for i in range(n):
        s0 = 0.028 + i * h; t = i / n; tone = tuple(GREY)
        S += [(s0, r(t) * 0.92, tone), (s0 + 0.003, r(t), tone), (s0 + h * 0.63, r(t) * 0.95, tone), (s0 + h * 0.68, r(t) * 0.86, tone)]
        if i < n - 1:
            S += [(s0 + h * 0.6, r(t) * 0.84, GLOW), (s0 + h * 1.06, r(t) * 0.82, GLOW)]
    e = 0.028 + n * h - h * 0.36
    S += [(e, r(1) * 0.8, SLATE), (e + 0.004, r(1) * 0.94, SLATE), (e + 0.017, r(1) * 0.5, SLATE), (e + 0.02, r(1) * 0.42, SLATE)]
    top = tuple(GREY[:]); needle = [(e + 0.016, r(1) * 0.44, list(top)), ]; T = list(top); needle = [(e + 0.016, r(1) * 0.46, T), (e + 0.045, r(1) * 0.34, T), (e + 0.078, r(1) * 0.2, T), (e + 0.081, r(1) * 0.08, T)]
    sleeved(b, "rod", p, d, S + needle, "body", m=16)


def add_tails(b):
    for s in (1, -1):
        p = np.array([0.074 * s, 0.128, 0.112]); d = unit(0.75 * s, 1, -0.3)
        sleeved(b, f"tail{s}a", p, d, [(-0.02, 0.031, GREY), (0.05, 0.0265, GREY), (0.054, 0.021, GREY), (0.05, 0.0245, SLATE), (0.069, 0.0235, SLATE), (0.072, 0.017, SLATE)], "body", m=12)
        q = p + d * 0.064; w = unit(0.8 * s, 0.8, 0.66)
        sleeved(b, f"tail{s}b", q, w, [(-0.006, 0.017, SLATE), (0.016, 0.016, SLATE), (0.018, 0.013, SLATE), (0.014, 0.0145, GREY), (0.108, 0.012, GREY), (0.116, 0.008, GREY), (0.118, 0.003, GREY)], "body", m=10)


def add_face(b, tree):
    for s in (1, -1):                                                              # round ears, hollow in front
        c = HC + np.array([0.079 * s, 0.012, 0.062]); n = unit(0.42 * s, -0.9, 0.1); x = unit(*np.cross((0, 0, 1), n)); y = np.cross(n, x); M = np.stack([x, y, n], 1)
        V, F = ell((0, 0, 0), (0.0315, 0.0315, 0.0125), sub=3); V, F = outward((V @ M.T + c, F)); b.add(f"ear{s}", (V, F), None, "body", tint=steel(normals(V, F), GREY), fuse=False, surface="metal")
        b.add(f"earrim{s}", loop([c + (x * math.cos(t) + y * math.sin(t)) * 0.0245 + n * 0.0085 for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)], 0.0072, seg=8, per=1), GREY[1], "body", fuse=False, surface="metal")
        V, F = ell((0, 0, 0), (0.0205, 0.0205, 0.004), sub=3); b.add(f"earin{s}", outward((V @ M.T + c + n * 0.0112, F)), SLATE[1], "body", fuse=False, surface="metal")
    at = seen(tree, HC + (0, -0.06, 0), (0, -1, 0))
    b.add("nose", outward(ell(HC + (0, -0.0855, -0.0035), (0.0155, 0.0095, 0.0105), sub=3)), NOSE, "body", fuse=False, surface="plastic"); b.add("noselit", outward(ell(HC + (0.003, -0.0915, 0.0015), (0.0062, 0.0044, 0.003), sub=2)), "#8D8A88", "body", fuse=False, surface="plastic")
    for i, (L, w, c) in enumerate((([(0, -0.012), (0.0, -0.0245)], 0.0026, INK), ([(0, -0.0235), (0.012, -0.034), (0.028, -0.032), (0.0395, -0.0215)], 0.0031, INK), ([(0, -0.0235), (-0.012, -0.034), (-0.028, -0.032), (-0.0395, -0.0215)], 0.0031, INK),
                                  ([(0.012, 0.004), (0.02, 0.03), (0.028, 0.055), (0.03, 0.074)], 0.0022, SEAM), ([(-0.012, 0.004), (-0.02, 0.03), (-0.028, 0.055), (-0.03, 0.074)], 0.0022, SEAM))):
        b.add(f"mark{i}", cutout(at, so.stroke(L, w), 0.0016, 0.005, 0.008), c, "body", fuse=False)
    for s in (1, -1):                                                              # a round plate on each cheek
        f = so.Face(tree, HC + (0.061, -0.038, -0.028), unit(0.75, -0.62, -0.12), s); disc = lambda r: [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
        b.add(f"cheekrim{s}", cutout(f.at, disc(0.0215), 0.0018, 0.006, 0.01), SEAM, "body", fuse=False); b.add(f"cheek{s}", cutout(f.at, disc(0.0187), 0.0042, 0.006, 0.01), "#A9B3B9", "body", fuse=False, surface="metal")


def add_claws(b):
    for nm, x, y, r in FEET:
        for s, side in ((1, "R"), (-1, "L")):
            for j, dx in enumerate((-0.022, 0, 0.022)):
                p = np.array([x * s * 1.08 + dx, y - 0.053 + 8 * dx * dx, 0.0145]); b.add(f"{nm}claw{side}{j}", lick([p + (0, 0.008, 0.001), p + (0, -0.004, 0.001), p + (0, -0.017, -0.0125)], [0.0078, 0.0078, 0.0012], (1, 0, 0), 0.9), "#C9D1D6", nm + side, fuse=False, surface="metal")


def rollocupine(src, out):
    import bpy
    k = Kit(src, coat="metal"); b = Bird(k)
    add_body(k)
    tree = b.skin(VOXEL, 4)
    add_shell(b); add_ruff(b); add_spines(b); add_rod(b); add_tails(b); add_face(b, tree); add_claws(b)
    ob = b.build(voxel=VOXEL, smooth=4, band=0.005, wband=0.03)
    for side in "RL":
        eased(ob, "arm" + side, "body", 0.4)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); half = (0.02, 0.0245)
    ring = lambda g, h_=None, c=(0, 0): [(c[0] + g * half[0] * math.cos(t), c[1] + (h_ or g) * half[1] * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)]
    def lay(state):
        for s in (1, -1):
            f = so.Face(tree, HC + (0.0415, -0.055, 0.0175), unit(0.4, -0.9, 0.12), s); g = 1 if s > 0 else -1
            so.eye(b, f, f"eye{s}", state, [(ring(1.0), INK, None, 0.003), (ring(0.36, 0.34, (-0.004 * g, 0.0075)), "#FFFFFF", None, 0.005), (ring(0.17, 0.15, (0.005 * g, -0.0085)), "#C9D3DA", None, 0.005)], half, INK, brow=(0.35, 0.5), bone="body", line=0.27, fine=0.008, width=0.95)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    rollocupine(*args())
