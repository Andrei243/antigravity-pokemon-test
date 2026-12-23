# Faerieon (No. 2700 of our own, grown from Sylveon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/faerieon.py -- <the export's Faerieon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2700-Faerieon.jpg): Sylveon grown into a fawn of the woods: cream,
# with rose and gold scrolls along its flanks; feathered antlers of pale rose; one great ear fledged in green, the other
# in rose, each ending in a curled tendril; a butterfly for a bow at its ear and another at its throat, and from the two
# of them and its shoulders six long ribbons that run from white through rose to a night blue; a tail as large as itself.
# One of the family of the eight: its frame, trunk, paws and head are naiadeon.py's, at a scale of its own (SC).
# Importable: butterfly.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, hull, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

n8 = sibling("naiadeon"); g_ = sibling("glacirune"); Bird, ramp, vane = g_.Bird, g_.ramp, g_.vane
petal = sibling("musadon").petal; cutout = sibling("totemsight").cutout
q_ = sibling("dryadeon"); ear, seen, stroke, CALM = q_.ear, q_.seen, q_.stroke, q_.CALM
ux = sibling("uxinous"); lobe, streamer = ux.lobe, ux.streamer
clean_eyes = sibling("signalmus").clean_eyes; lock = sibling("lancerow").lock

COAT, SHADE, PALE = "#E2CFBE", "#CDB3A6", "#E2D4C9"
ROSE, ROSE2, ROSE3, GOLD = "#E8A7B0", "#D77F93", "#F0C6C6", "#CFA254"
NAVY, NAVY2, VIOLET = "#33407A", "#4A5596", "#8C6FA6"
GREEN, GREEN2, GREEN3 = "#7F9E6C", "#58784F", "#A3BC8E"
SILK, INK, HORN = "#D0CCDE", "#1C1B3C", "#E6B9C5"
CAM = unit(0.52, -0.85, 0.17)
SC, SHIFT = 0.68, (0, -0.004, 0)
F = n8.Frame(leg_x=0.053, fore_y=-0.1, hind_y=0.154, back=0.392, belly=0.202, girth=0.07, head=(0, -0.2, 0.53), size=0.92, stout=0.69, snout=(1.08, 0.72, 0.86))


class Fawn(Bird):
    def decal(self, c, n, half, colour, eps=0.004, **kw):
        self.k.decal(self.out(np.array(c, float)), n, (half[0] * self.s, half[1] * self.s), colour, eps=eps * self.s, **kw)


def sided(b, make):
    """A pair whose two sides are the same shape in different colours: make(side) adds the mirrored pair, one side kept."""
    P = b.k.parts; n = len(P); make("R"); R = P[n:]; del P[n:]; make("L"); L = P[n:]; del P[n:]
    P += [p for p in R if p["bone"].endswith("R")] + [p for p in L if p["bone"].endswith("L")]


def butterfly(b, name, c, n, up, size, bone):
    """A bow in the shape of a butterfly: night-blue wings with rose panes and pale spots, and a body for its knot."""
    n = unit(*n); y = np.array(up, float); y = unit(*(y - n * (n @ y))); x = np.cross(y, n); c = np.array(c, float); z = size
    U = [(0.02, 0.03), (0.2, 0.3), (0.42, 0.5), (0.56, 0.52), (0.6, 0.4), (0.56, 0.16), (0.42, 0.02), (0.2, -0.05)]
    D = [(0.02, 0.0), (0.22, -0.04), (0.42, -0.1), (0.46, -0.24), (0.38, -0.36), (0.33, -0.48), (0.24, -0.38), (0.1, -0.2)]
    pU = [[(0.09, 0.1), (0.24, 0.27), (0.36, 0.38), (0.4, 0.3), (0.3, 0.17)], [(0.12, 0.05), (0.32, 0.14), (0.45, 0.27), (0.48, 0.2), (0.44, 0.09), (0.28, 0.01)]]
    pD = [[(0.09, -0.05), (0.24, -0.09), (0.37, -0.15), (0.38, -0.23), (0.28, -0.27), (0.16, -0.18)]]
    for s in (1, -1):
        a = math.radians(24) * s; ex = x * math.cos(a) * s + n * abs(math.sin(a)); tag = "R" if s > 0 else "L"
        sm = lambda O: [tuple(q * z) for q in spline([(*q, 0) for q in O], closed=True, per=3)[:, :2]]
        b.add(f"{name}low{tag}", slab(sm(D), c, ex, y, 0.05 * z), NAVY, bone, fuse=False, surface="cloth")
        b.add(f"{name}up{tag}", slab(sm(U), c + n * 0.012 * z, ex, y, 0.055 * z), NAVY, bone, fuse=False, surface="cloth")
        for i, O in enumerate(pU + pD):
            b.add(f"{name}pane{tag}{i}", slab(sm(O), c + n * (0.012 * z if i < 2 else 0), ex, y, 0.085 * z), (ROSE, "#DE8FA4", ROSE)[i], bone, fuse=False, surface="cloth")
        for i, (u, v) in enumerate(((0.5, 0.42), (0.555, 0.3), (0.42, -0.26))):
            b.add(f"{name}spot{tag}{i}", slab([(z * (u + 0.026 * math.cos(q)), z * (v + 0.034 * math.sin(q))) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)], c + n * (0.012 * z if i < 2 else 0), ex, y, 0.085 * z), "#EAD9A6", bone, fuse=False, surface="cloth")
    b.add(name + "body", outward(tube([c + n * 0.05 * z + y * 0.2 * z, c + n * 0.065 * z, c + n * 0.05 * z - y * 0.24 * z], [0.035 * z, 0.062 * z, 0.022 * z], seg=9, per=4)), "#E6CD9C", bone, fuse=False, surface="cloth")
    for s in (1, -1):
        b.add(f"{name}horn{s}", outward(tube([c + n * 0.05 * z + y * 0.2 * z, c + n * 0.06 * z + y * 0.36 * z + x * s * 0.06 * z, c + n * 0.06 * z + y * 0.44 * z + x * s * 0.14 * z], [0.016 * z, 0.014 * z, 0.018 * z], seg=6, per=3)), GOLD, bone, fuse=False, surface="cloth")


def add_coat(b):
    legs = ["leg", "paw", "hind", "hpaw"]
    b.paint(lambda P: 0.55 * smoothstep(F.back - 0.04, F.back + 0.0, P[:, 2]), ROSE3, on=["middle", "chest", "rump", "neck"])
    b.paint(lambda P: 0.5 * inside(P[:, 2] - F.belly - 0.02, 0.02), PALE, on=["middle", "chest"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.034, 0.012) * (P[:, 1] < F.fore_y - 0.03) * (P[:, 2] < 0.5), PALE, on=["neck", "chest"])
    b.paint(lambda P: 0.75 * smoothstep(0.14, 0.05, P[:, 2]), ROSE3, on=legs)
    b.paint(lambda P: inside(P[:, 2] - 0.026 - 0.12 * (np.where(P[:, 1] > 0.03, F.hind_y, F.fore_y) - 0.03 - P[:, 1]), 0.004), ROSE2, on=["paw", "hpaw"])
    b.paint(lambda P: inside(P[:, 2] - 0.0085, 0.003), NAVY2, on=["paw", "hpaw"])
    b.paint(lambda P: 0.6 * inside(P[:, 2] - (F.H[2] - 0.028) - 0.12 * (P[:, 1] - F.H[1]), 0.016), PALE, on=["head", "muzzle", "cheek"])


def add_scrolls(b, tree):
    """The scrolls: rose in a line of gold, night-blue licks between them, on both sides."""
    n = 0
    def at(u, v, lift):                                                     # u along the body, v up its side and on round its back
        P = []
        for y, h, l in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(lift, np.shape(u)))):
            a = max(h - 0.3, 0) / 0.085; d = np.array([math.cos(a), 0, math.sin(a)]); o = np.array([0, y, min(h, 0.3)]); q = tree.ray_cast(Vector(o + d * 0.3), Vector(-d)); P.append((np.array(q[0]) if q[0] is not None else o + d * 0.06) + d * l)
        return np.array(P)
    def spiral(c, r0, r1, a0, turns):
        t = np.linspace(0, 1, 15); a = np.radians(a0) + turns * 2 * math.pi * t; r = r0 + (r1 - r0) * t; return [(c[0] + r[i] * math.cos(a[i]), c[1] + r[i] * math.sin(a[i])) for i in range(15)]
    def band(L, w, bone, gold=0.0052, col=ROSE):
        nonlocal n
        S = spline([(*q, 0) for q in L], n=max(len(L) * 3, 33))[:, :2]; T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); t = np.linspace(0, 1, len(S))
        for nm, g, lift, c in (("gold", gold, 0.002, GOLD), ("rose", 0.0, 0.0036, col)):
            if nm == "gold" and not gold:
                continue
            W = (w * np.interp(t, [0, 0.12, 0.5, 0.88, 1], [0.12, 0.7, 1, 0.7, 0.06]) + g)[:, None]
            b.add(f"{nm}{n}", cutout(at, np.vstack([S + N * W, (S - N * W)[::-1]]).tolist(), lift, 0.008, 0.021), c, bone, fuse=False, mirror=True, surface="fur")
        n += 1
    band(spiral((0.157, 0.318), 0.009, 0.034, 200, -1.15), 0.0085, "body")
    band([(0.192, 0.345), (0.15, 0.372), (0.1, 0.376), (0.055, 0.352), (0.015, 0.33), (-0.025, 0.336), (-0.055, 0.358)], 0.0125, "body")
    band([(0.085, 0.336), (0.045, 0.312), (0.0, 0.298), (-0.035, 0.31), (-0.05, 0.33)], 0.0085, "body", col=ROSE3)
    band(spiral((-0.088, 0.306), 0.007, 0.03, 20, 1.1), 0.0078, "body")
    for L, w in (([(0.19, 0.285), (0.155, 0.268), (0.12, 0.236)], 0.0068), ([(0.196, 0.262), (0.165, 0.247), (0.135, 0.212)], 0.0062), ([(0.198, 0.236), (0.176, 0.222), (0.155, 0.188)], 0.005)):
        band(L, w, "hind{s}", 0, NAVY)
    at = seen(tree, (0.0, 0, 0), (1, -0.1, 0.05))
    for L, w in (([(-0.095, 0.425), (-0.118, 0.4), (-0.122, 0.365)], 0.0062), ([(-0.075, 0.41), (-0.096, 0.388), (-0.098, 0.355)], 0.0052)):
        band(L, w, "body", 0, NAVY)
    band([(-0.115, 0.5), (-0.128, 0.47), (-0.12, 0.44)], 0.0045, "head", 0, GOLD)
    at = seen(tree, (0, F.fore_y, 0), unit(0.8, -0.6, 0.0))
    band([(0.05, 0.205), (0.038, 0.17), (0.046, 0.135), (0.038, 0.1)], 0.0055, "leg{s}", 0.0036)
    band([(0.034, 0.185), (0.026, 0.15), (0.032, 0.112)], 0.0036, "leg{s}", 0, VIOLET)


def add_feet(b):
    """A wisp of feathers at each heel."""
    for tag, bone, y in (("f", "leg{s}", F.fore_y + 0.02), ("h", "hind{s}", F.hind_y + 0.03)):
        for i, (dx, dz, L, z, st) in enumerate(((0.5, 1.0, 0.075, 0.05, [(0, ROSE), (0.45, ROSE2), (0.75, NAVY2), (1, NAVY)]), (0.75, 0.6, 0.058, 0.046, [(0, ROSE), (0.5, ROSE2), (1, NAVY2)]), (0.2, 1.0, 0.055, 0.056, [(0, ROSE3), (0.5, ROSE), (1, ROSE2)]))):
            petal(b, f"wisp{tag}{i}", (F.leg_x + 0.012, y - 0.008, z), (dx, 0.75, dz), (0.8, -0.6, 0.2), L, 0.024, st, bone, curl=0.2, thick=0.01, mirror=True)


def add_fluff(b):
    H = F.at
    for i, (x, y, z, d, L, w) in enumerate(((0.074, -0.012, -0.022, (0.8, 0.55, -0.4), 0.05, 0.034), (0.068, 0.006, -0.046, (0.62, 0.7, -0.75), 0.055, 0.034), (0.07, 0.01, -0.052, (0.6, 0.75, -0.8), 0.06, 0.036))):
        b.add(f"cheekfur{i}", lock(H(x, y, z), d, L, w, 0.018, up=(1, -0.2, 0.2), flick=0.12), PALE if i < 3 else COAT, "head", fuse=False, mirror=True, surface="fur")
    for i in range(9):                                                      # the breast's shag, to a point between the forelegs
        t = (i - 4) / 4; b.add(f"bib{i}", lock((0.045 * t, F.fore_y - 0.082 + 0.03 * t * t, 0.29 + 0.012 * (i % 2)), (0.35 * t, -0.12, -1), 0.075 - 0.02 * abs(t), 0.036, 0.018, up=(0.5 * t, -1, 0), flick=0.08), (PALE, "#E2D2C6")[i % 2], "body", fuse=False, surface="fur")



def add_ears(b):
    E = [F.at(0.046, 0.018, 0.05), F.at(0.077, 0.042, 0.1), F.at(0.116, 0.074, 0.165), F.at(0.15, 0.1, 0.235)]; face = unit(0.42, -0.88, 0.12)
    b.add("earroot", ell(F.at(0.05, 0.012, 0.05), (0.036, 0.03, 0.032)), COAT, "ear{s}", mirror=True)
    wide = [(0, 0.024), (0.14, 0.044), (0.36, 0.057), (0.6, 0.05), (0.8, 0.032), (0.92, 0.016), (1, 0.004)]
    flat = lambda c, m: np.tile(srgb(c), (m, 1))
    def make(side):
        A, B, C = (GREEN, GREEN2, GREEN3) if side == "R" else (ROSE, ROSE2, ROSE3)
        def back(a, t):
            w = smoothstep(0.3, 0.75, t + 0.2 * a)[:, None]; return flat(COAT, len(a)) * (1 - w) + flat(A, len(a)) * w
        def front(a, t):
            C_ = ramp(t, [(0, "#C77F8E"), (0.4, ROSE), (0.8, ROSE3 if side == "R" else ROSE), (1, A)]); rim = np.abs(a) > np.interp(t, [0, 0.3, 0.8, 1], [0.7, 0.8, 0.7, 0.1])
            C_[rim & (a < 0)] = srgb(COAT); C_[rim & (a > 0)] = srgb(A if side == "R" else ROSE2); C_[rim & (t > 0.62)] = srgb(A if side == "R" else ROSE2); return C_
        ear(b, E, wide, face, 0.3, front, back, thick=0.012, nu=31, nv=33)
        L = spline(E, n=41); T = unit(*(L[-1] - L[0])); s = np.cross(face, T); s = s * np.sign(s[0])
        for i in range(7):                                                  # fledged along its outer edge
            t = 0.1 + 0.78 * i / 6; p = L[int(t * 40)] + s * np.interp(t, *zip(*wide)) * 0.72 - face * 0.004
            petal(b, f"fledge{i}", p, T * (0.35 + 0.75 * t) + s * (1.1 - 0.75 * t) + (0, 0.25, 0), face, 0.085 - 0.012 * abs(i - 2.5), 0.034, [(0, A), (0.5, A), (1, B if i % 2 else C)], "ear{s}", curl=0.1, thick=0.0105, mirror=True, shape=(0.6, 1.0, 0.9, 0.55, 0.03))
        for i, (t, a, l) in enumerate(((0.18, 0.1, 0.085), (0.3, -0.15, 0.075), (0.12, 0.45, 0.07))):
            p = L[int(t * 40)] + s * a * 0.05 + face * 0.004; petal(b, f"down{i}", p, T + s * (0.25 * a + 0.1), face, l, 0.026, [(0, ROSE3), (1, PALE)], "ear{s}", curl=0.12, thick=0.009, mirror=True)
        # the tendril its tip runs out in, curled over
        u = unit(*(L[-1] - L[-6])); v = unit(*(s * 1.0 + np.array([0, 0.5, 0]) - u * ((s + np.array([0, 0.5, 0])) @ u))); q = np.linspace(0, 1, 26); a = 2 * math.pi * 1.25 * q ** 0.9; r = 0.024 * (1 - 0.72 * q); o = L[-1] + u * 0.018 + v * 0.024
        P = [L[-4]] + [o + u * r[j] * math.sin(a[j]) - v * r[j] * math.cos(a[j]) for j in range(26)]
        b.add("tendril", outward(tube(P, np.interp(np.arange(27), [0, 8, 26], [0.0085, 0.0082, 0.0062]), seg=8, per=1)), A if side == "R" else ROSE2, "ear{s}", fuse=False, mirror=True, surface="leaf")
    sided(b, make)


def add_antlers(b):
    P = [F.at(*q) for q in ((0.03, -0.04, 0.072), (0.036, -0.052, 0.108), (0.052, -0.046, 0.15), (0.05, -0.05, 0.196), (0.06, -0.058, 0.226))]; L = spline(P, n=41)
    b.add("antler", outward(tube(P, [0.0125, 0.0105, 0.009, 0.008, 0.006], seg=8, per=5)), HORN, "head", fuse=False, mirror=True, surface="shell")
    for i, (t, d, l) in enumerate(((0.16, (0.7, -0.5, 0.75), 0.062), (0.26, (-0.55, -0.35, 0.9), 0.045), (0.4, (0.75, -0.2, 0.8), 0.07), (0.52, (-0.5, -0.4, 1), 0.05), (0.68, (0.7, -0.2, 0.9), 0.056))):
        petal(b, f"twig{i}", L[int(t * 40)], d, (0.3, -1, 0.1), l, 0.023, [(0, HORN), (0.6, "#E9C2CC"), (1, "#EBCAD4")], "head", curl=-0.12, thick=0.011, mirror=True, shape=(0.6, 0.85, 1.0, 0.75, 0.06))
    petal(b, "antlertip", L[-3], (0.1, -0.12, 1), (0.3, -1, 0.1), 0.062, 0.028, [(0, HORN), (1, "#EBCAD4")], "head", curl=0.0, thick=0.012, mirror=True, shape=(0.4, 0.8, 1.0, 0.8, 0.06))
    petal(b, "antlerlit", L[-3] + (0, -0.0035, 0.018), (0.1, -0.12, 1), (0.3, -1, 0.1), 0.036, 0.014, [(0, "#FFB8DC"), (1, "#FFE2F0")], "head", curl=0.0, thick=0.0165, mirror=True, shape=(0.2, 0.8, 1.0, 0.8, 0.05))


def silk(b, name, P, bone, kind, w=0.044, tip=True, face=CAM, twist=None):
    """One of the six ribbons: white at its root, rose along it, night blue at its end (or rose to the end), its end forked,
    gold threads and a few stars in the blue."""
    st = {"night": [(0, SILK), (0.22, SILK), (0.45, ROSE), (0.62, VIOLET), (0.78, NAVY), (1, NAVY)], "rose": [(0, SILK), (0.4, SILK), (0.62, ROSE3), (0.8, ROSE), (1, ROSE2)], "curl": [(0, SILK), (0.2, ROSE3), (0.42, VIOLET), (0.55, NAVY), (0.72, NAVY2), (0.88, ROSE), (1, ROSE2)], "ear": [(0, ROSE), (0.35, ROSE), (0.55, VIOLET), (0.72, NAVY), (1, NAVY)]}[kind]
    L, T, A, B = streamer(b, name, P, [w * 0.55, w * 0.9, w, w, w * 1.05, w * 1.1, w * 1.05, w * 0.9, w * (0.6 if tip else 0.06)], [0.0095] * 9, st, bone, face=face, twist=twist, dark=0.8, n=54)
    j0 = {"rose": 26, "night": 24, "ear": 16, "curl": 16}[kind]; Q = L[j0:53:3] + A[j0:53:3] * (w * 0.14 * np.sin(np.arange(len(L[j0:53:3])) * 0.75))[:, None]          # a thread of gold on both faces
    (V, Fc), *_ = vane(Q, np.full(len(Q), 0.0024), np.full(len(Q), 0.0024), B[len(L) // 2], 0.001); i = np.repeat(np.arange(len(Q)), 6); g = np.tile([-1.0, 0, 1, 1, 0, -1], len(Q)); u = np.tile([0.5, 1, 0.5, -0.5, -1, -0.5], len(Q)); V = Q[i] + A[j0:53:3][i] * (g * 0.0026)[:, None] + B[j0:53:3][i] * (u * 0.0066)[:, None]
    b.add(f"{name}thread", outward((V, Fc)), "#D9B263", bone, fuse=False, surface="cloth")
    end = {"night": NAVY, "ear": NAVY}.get(kind, ROSE2); e, t, s = L[-1], T[-1], A[-1]
    if tip:
        for i, (j, g, l, q) in enumerate(((53, 0.1, 0.105, 0.66), (47, -0.34, 0.075, 0.42))):       # torn into wisps
            petal(b, f"{name}fork{i}", L[j] + A[j] * w * 0.24 * np.sign(g) * (i > 0) - T[j] * 0.022, T[j] + A[j] * g, B[j], l, w * q, [(0, end), (1, end if kind != "night" else NAVY2)], bone, curl=0.1, thick=0.0095, shape=(0.95, 1.0, 0.8, 0.45, 0.03), sway=0.08 * np.sign(g))
    if kind in ("night", "ear", "curl"):                                  # stars, on both faces
        for i, (f, g) in enumerate(((0.62, 0.22), (0.7, -0.24), (0.78, 0.2), (0.86, -0.15), (0.94, 0.2))):
            if kind == "curl" and f > 0.8:
                continue
            j = int(f * 53); p = L[j] + A[j] * g * 1.3 * w; r = 0.0052 if i % 2 else 0.0068; q = B[j] * 0.0084
            b.add(f"{name}star{i}", hull([p + q, p - q, p + A[j] * r, p - A[j] * r, p + T[j] * r * 1.2, p - T[j] * r * 1.2], merge=0), "#E7C56E", bone, fuse=False)


def add_ribbons(b):
    silk(b, "silkA", [(0.015, -0.195, 0.345), (0.1, -0.165, 0.275), (0.142, -0.03, 0.25), (0.158, 0.09, 0.315), (0.185, 0.18, 0.45), (0.23, 0.27, 0.56), (0.29, 0.35, 0.565), (0.322, 0.39, 0.485)], "body", "rose")
    silk(b, "silkB", [(-0.03, -0.075, 0.355), (-0.095, -0.035, 0.42), (-0.115, 0.06, 0.55), (-0.075, 0.165, 0.625), (-0.005, 0.255, 0.6), (0.045, 0.3, 0.5), (0.075, 0.315, 0.41)], "body", "night")
    silk(b, "silkC", [(0.02, -0.195, 0.335), (0.11, -0.15, 0.215), (0.165, -0.03, 0.182), (0.225, 0.065, 0.2), (0.285, 0.12, 0.17), (0.312, 0.13, 0.12), (0.29, 0.115, 0.075)], "body", "night")
    silk(b, "silkD", [(-0.015, -0.195, 0.34), (-0.075, -0.235, 0.275), (-0.128, -0.22, 0.205), (-0.158, -0.14, 0.14), (-0.13, -0.075, 0.075), (-0.11, -0.12, 0.034), (-0.142, -0.2, 0.034), (-0.165, -0.235, 0.08)], "body", "curl", tip=False, w=0.042)
    silk(b, "silkE", [F.at(0.075, 0.0, 0.02), F.at(0.13, 0.065, -0.03), F.at(0.2, 0.14, -0.07), F.at(0.262, 0.2, -0.03), F.at(0.305, 0.235, 0.015)], "head", "ear", w=0.04)
    silk(b, "silkF", [F.at(-0.06, 0.02, 0.015), F.at(-0.125, 0.06, -0.03), F.at(-0.175, 0.08, -0.1), F.at(-0.195, 0.115, -0.185), F.at(-0.235, 0.165, -0.24)], "head", "ear", w=0.04)
    butterfly(b, "throatbow", (0.0, F.fore_y - 0.112, 0.35), unit(0.12, -1, 0.12), (0, 0, 1), 0.135, "body")
    butterfly(b, "earbow", F.at(0.108, -0.004, 0.06), unit(0.66, -0.74, 0.16), (-0.18, 0, 1), 0.108, "head")


TAIL = [(0.0, 0.18, 0.345), (0.05, 0.285, 0.375), (0.125, 0.365, 0.335), (0.178, 0.405, 0.245), (0.185, 0.4, 0.15), (0.15, 0.36, 0.08), (0.09, 0.31, 0.052)]
def add_tail(b):
    """A tail as large as its body: a mass that rises, falls and runs forward along the ground, its locks peeling off it,
    cream at the root and rose at the tips, its end a curl of night blue."""
    L = spline(TAIL, n=81); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.linspace(0, 1, 81), [0, 0.12, 0.35, 0.6, 0.85, 1], [0.03, 0.05, 0.075, 0.078, 0.06, 0.036])
    lobe(b, "tailcore", L[::8], R[::8] * 0.86, ("#E6D0C9", "#E0BDBB", "#C58796"), "tail", seg=16, n=40, along=((0.55, "#E6BFC0"), (0.8, ROSE2), (1, NAVY)))
    side = unit(*np.cross(CAM, (0, 0, 1.0))); rs = np.random.RandomState(4); n = 0
    LIGHTS, MIDS = ("#E6D5CA", "#DEC6BB", "#C69B9E"), ("#E8C2C2", "#E0A8B0", "#BC7789")
    def tress(s0, s1, a, r, peel, w, tones, along):
        nonlocal n
        i0, i1 = int(s0 * 80), int(s1 * 80); P = []
        for q in np.linspace(0, 1, 6):
            i = int(i0 + (i1 - i0) * q); X = unit(*(CAM - T[i] * (CAM @ T[i]))); Y = np.cross(T[i], X); o = X * math.cos(a) + Y * math.sin(a)
            p = L[i] + o * R[i] * (0.15 + 0.85 * min(q * 2.5, 1)) * r + o * peel * max(q - 0.55, 0) ** 1.6 * 2.4; P.append((p[0], p[1], max(p[2], w * 1.05)))
        lobe(b, f"tress{n}", P, np.array([0.35, 0.8, 1.0, 0.95, 0.6, 0.05]) * w, tones, "tail", axis=None, seg=9, n=17, along=along); n += 1
    for i in range(11):                                                     # the long ones, all round
        a = 2 * math.pi * i / 11 + 0.2; tress(0.02 + 0.05 * (i % 3), 0.72 + 0.1 * (i % 3), a, 1.0, 0.05, 0.03, LIGHTS, ((0.3, "#E1C9BE"), (0.6, "#EBC4C4" if i % 2 else ROSE), (1, ROSE2)))
    for i, (s0, s1, a, peel) in enumerate(((0.0, 0.3, 1.4, 0.1), (0.05, 0.42, 1.9, 0.12), (0.12, 0.5, 1.6, 0.11), (0.2, 0.6, 1.75, 0.1), (0.32, 0.74, 1.5, 0.09), (0.02, 0.34, 2.6, 0.09), (0.15, 0.52, 2.9, 0.09), (0.1, 0.45, -0.3, 0.07), (0.3, 0.7, -0.6, 0.07), (0.42, 0.84, 1.9, 0.08), (0.42, 0.8, -1.4, 0.06), (0.2, 0.55, -2.2, 0.06))):
        tress(s0, s1, a, 1.02, peel, 0.026, LIGHTS, ((0.2, "#E1C9BE"), (0.6, "#EDC0C2" if i % 3 else "#E9CFC8"), (1, ROSE2)))
    # its end runs forward along the ground and curls up, night blue
    for i, (P, w) in enumerate((([(0.17, 0.38, 0.11), (0.115, 0.315, 0.045), (0.12, 0.225, 0.03), (0.185, 0.175, 0.03), (0.255, 0.195, 0.03), (0.27, 0.25, 0.034)], 0.034), ([(0.185, 0.395, 0.13), (0.19, 0.325, 0.05), (0.215, 0.27, 0.04), (0.275, 0.255, 0.05), (0.325, 0.29, 0.085)], 0.03), ([(0.13, 0.36, 0.09), (0.06, 0.3, 0.04), (0.04, 0.22, 0.026), (0.075, 0.16, 0.022)], 0.026))):
        lobe(b, f"tailend{i}", P, np.array([0.6, 1.0, 0.95, 0.75, 0.4, 0.05][:len(P)] if len(P) == 6 else [0.6, 1, 0.9, 0.5, 0.05][:len(P)] if len(P) == 5 else [0.7, 1, 0.7, 0.05]) * w, MIDS, "tail", seg=11, n=30, along=((0.0, ROSE2), (0.22, VIOLET), (0.42, NAVY), (1, NAVY)))


def add_face(b, tree):
    H = F.at; L_ = F.snout[0]
    b.add("nose", outward(ell(H(0, -0.17, -0.02), (0.0125, 0.0095, 0.0098), sub=3)), NAVY, "head", fuse=False, surface="skin")
    n8.add_mouth(b, F, "#5B3B55", wide=0.032, z=-0.048, smile=0.5)
    at = seen(tree, H(0.085, -0.04, -0.03), (0.92, -0.38, 0.0))
    for i, (P, w) in enumerate((([(-0.03, 0.012), (-0.01, 0.002), (0.012, 0.004)], 0.004), ([(-0.024, -0.002), (-0.006, -0.01), (0.012, -0.007)], 0.0036))):
        b.add(f"blush{i}", cutout(at, stroke(P, w), 0.0022, 0.007, 0.012), ROSE, "head", fuse=False, mirror=True, surface="fur")
    at = seen(tree, H(0, -0.075, 0.05), (0, -0.8, 0.6))
    for i, (P, w) in enumerate((([(0.0, -0.028), (0.0, 0.0), (0.0, 0.026)], 0.0052), ([(0.012, -0.012), (0.017, 0.008), (0.013, 0.028)], 0.004), ([(0.03, 0.004), (0.044, 0.012), (0.056, 0.01)], 0.0042))):
        b.add(f"brow{i}", cutout(at, stroke(P, w), 0.0022, 0.007, 0.012), (ROSE, ROSE, "#CFA98C")[i], "head", fuse=False, mirror=bool(i), surface="fur")


ED = (0.62, -0.77, 0.07)
def look(u, v):
    """A deep blue eye, lighter low in it, two glints."""
    C = ramp(v, [(-1, "#5A78C8"), (-0.45, "#3A4FA0"), (0.1, "#232A6A"), (1, "#14143E")]); C[np.hypot((u) / 0.46, (v - 0.04) / 0.6) < 1] = srgb("#10102E"); C[np.hypot(u / 0.98, v / 0.86) > 0.93] = srgb(INK)
    C[np.hypot((u + 0.24) / 0.23, (v - 0.32) / 0.25) < 1] = (1, 1, 1); C[np.hypot((u - 0.34) / 0.13, (v + 0.3) / 0.14) < 1] = srgb("#C9D6F6")
    return C


def faerieon(src, out):
    k = Kit(src, coat="fur"); b = Fawn(k, SC, SHIFT)
    n8.add_trunk(b, F, COAT); n8.add_paws(b, F, COAT, NAVY, claws=False); n8.add_head(b, F, COAT)
    tree = b.skin(0.0068)
    b.add("tailroot", ell((0, 0.2, 0.352), (0.036, 0.04, 0.034)), COAT, "tail")
    add_coat(b); add_scrolls(b, tree); add_face(b, tree); add_fluff(b); add_feet(b); add_ears(b); add_antlers(b); add_ribbons(b); add_tail(b)
    b.build(voxel=0.0068, smooth=4, band=0.004, wband=0.027)
    n = unit(*ED); p = b.out(on_ell(F.H, F.HR, ED)[0]); h = (0.036 * F.size * SC, 0.033 * F.size * SC)
    clean_eyes(b, p, n, h, CALM, look, INK, rim=INK, rimwide=1.17, cut=(0.35, 0.45), line=0.26)
    k.export(out)


if __name__ == "__main__":
    faerieon(*args())
