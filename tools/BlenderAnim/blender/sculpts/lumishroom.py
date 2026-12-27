# Lumishroom (No. 2756 of our own, grown from Shiinotic) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lumishroom.py -- <the export's Lumishroom.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2756-Lumishroom.jpg) and its three-view sheet, whose own pixels the
# places here are written in: Shiinotic grown into a wood spirit under a great violet parasol tipped back so that its
# pale green gills shine round a small round face under a bonnet of veil, with lit green eyes; spots of light all over
# the cap; a ruff of leaves, arms of twisted twig, a round lilac body on two short legs, and round its feet the fairy
# ring: a wreath of root and moss with its children on it, small caps of every size.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
Sheet = sibling("cobaltarch").Sheet
ex = sibling("excavabbit")
so = sibling("somnarna")
orc = sibling("orchimantis")

VIOLET, VIOLETL, VIOLETD = "#6B36A2", "#8450BC", "#43207C"
LILAC, LILACL, LILACD, FOOT = "#BBA6E2", "#C6B7E2", "#9A82C8", "#9675B8"
SPOT, GLOW = "#B4FFAE", (0.36, 1.0, 0.36)
GILL, GILLD, VEIL, VEILD = "#B9EDBE", "#7CBF90", "#C9BFDD", "#8F82B4"
LEAFG, LEAFGL, LEAFP, LEAFPL = "#56785E", "#86AC78", "#74488E", "#9C70AE"
TWIG, TWIGD, ROOT, MOSS, MOSSL = "#8C8098", "#665C7A", "#6A6286", "#4F7358", "#76986A"
INK = "#1D1430"
Q = 0.52 / 655
S = Sheet(703, 725, Q, 1)
G = 1.25                                                                       # the face is larger than drawn, or the game loses it under so wide a cap
HEAD, HR = S(728, 253), np.array([0.061, 0.056, 0.0535]) * G


# --- the parasol -------------------------------------------------------------------------------------------------------
TILT, YAW, R = math.radians(32), math.radians(24), 0.215
FW = np.array([math.sin(YAW), -math.cos(YAW), 0]); CX = np.array([math.cos(YAW), math.sin(YAW), 0])
CF, CU = FW * math.cos(TILT) + np.array([0, 0, math.sin(TILT)]), -FW * math.sin(TILT) + np.array([0, 0, math.cos(TILT)])
CC = np.array([0.004, 0.008, 0.402])
OUT = [(0, 0.9), (0.08, 0.893), (0.18, 0.855), (0.3, 0.765), (0.42, 0.635), (0.55, 0.475), (0.68, 0.325), (0.8, 0.21), (0.9, 0.125), (0.965, 0.065), (0.995, 0.01), (0.99, -0.045)]
OUT = [(r, h * (0.86 if h > 0 else 1)) for r, h in OUT]


def rimwave(a):
    """How far the brim stands out and hangs at each turn: broad waves and two nicks in front."""
    n = np.exp(-((a - 0.95) / 0.07) ** 2) + np.exp(-((a + 1.15) / 0.07) ** 2)
    return 1 + 0.018 * np.sin(3 * a + 0.6) - 0.05 * n, 0.022 * np.sin(2 * a + 1.0) + 0.014 * np.sin(5 * a) + 0.05 * n


def cap_at(r, a, h):
    """A place of the parasol: r and h in shares of its breadth, a round it from its front to its +X side."""
    g, d = rimwave(a); k = np.clip(r, 0, 1) ** 4; x = r * (1 + (g - 1) * k); y = h + d * k
    return CC + R * (np.outer(x * np.sin(a), CX) + np.outer(x * np.cos(a), CF) + np.outer(y, CU))


def add_cap(b):
    m = 112; A = np.linspace(-math.pi, math.pi, m, endpoint=False); rows, C = [], []
    def ring(r, h, c):
        rows.append(cap_at(np.full(m, r) if np.ndim(r) == 0 else r, A, np.full(m, h) if np.ndim(h) == 0 else h)); C.append(np.broadcast_to(c, (m, 3)))
    outs = spline([(r, h, 0) for r, h in OUT], per=2)[1:]
    for r, h, _ in outs:
        ring(r, h, ramp(r, [(0, VIOLETL), (0.3, VIOLET), (0.75, "#5C2C92"), (1, VIOLETD)]))
    fr = 0.5 + 0.5 * np.sin(17 * A + 0.8 * np.sin(5 * A)); ruf = lambda k: ramp(0.25 + 0.6 * fr - k, [(0, VEILD), (0.6, VEIL), (1, LILACL)])
    ring(0.985, -0.05, ruf(0.25)); ring(0.965 + 0.012 * fr, -0.085 - 0.02 * fr, ruf(0.05)); ring(0.925 + 0.02 * fr, -0.125 - 0.035 * fr, ruf(0)); ring(0.88, -0.115 - 0.02 * fr, ruf(0.3)); ring(0.85, -0.075, ruf(0.55)); ring(0.8, 0.0, ruf(0.55))
    ring(0.6, 0.12, srgb(VEILD)); ring(0.2, 0.24, srgb(VEILD)); V, F = ex.solid(np.array(rows)); b.add("cap", (V, F), None, "head", tint=np.clip(np.vstack([np.vstack(C), srgb(VIOLETL)[None], srgb(VEILD)[None]]), 0, 1), fuse=False, surface="leaf")
    # the gills give their own pale light: a pleated bowl of its own under the cap
    rows, C = [], []; pl = np.arange(m) % 2; light, dark = srgb(GILL), srgb(GILLD)
    for r, h in ((0.86, -0.088), (0.76, -0.018), (0.62, 0.055), (0.47, 0.12), (0.34, 0.165), (0.2, 0.2)):
        k = smoothstep(0.86, 0.7, r); ring(r, h + 0.022 * k * pl, np.where(pl[:, None] == 1, dark * (0.75 + 0.25 * r), light * (0.8 + 0.2 * smoothstep(0.2, 0.55, r))))
    ring(0.2, 0.23, dark); ring(0.5, 0.15, dark); ring(0.845, -0.03, dark); N = len(rows)
    F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % N) * m + (j + 1) % m, ((i + 1) % N) * m + j] for i in range(N) for j in range(m)]
    b.add("gills", outward((np.vstack(rows), F)), None, "head", tint=np.clip(np.vstack(C), 0, 1), fuse=False, glow=(0.3, 0.6, 0.34))
    hs = lambda r: np.interp(r, [q[0] for q in outs], [q[1] for q in outs])
    def at(u, v, l):
        u, v, l = [np.ravel(np.asarray(q, float)) for q in np.broadcast_arrays(u, v, l)]; r, a = np.hypot(u, v), np.arctan2(u, v); P = cap_at(r, a, hs(r)); e = 0.01
        N = np.cross(cap_at(np.hypot(u + e, v), np.arctan2(u + e, v), hs(np.hypot(u + e, v))) - P, cap_at(np.hypot(u, v + e), np.arctan2(u, v + e), hs(np.hypot(u, v + e))) - P); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(N @ CU)[:, None]
        return P + N * l[:, None]
    rs = np.random.RandomState(56)
    big = [(0.32, 0.52, 0.16, 0.085, 0.2), (-0.3, 0.6, 0.12, 0.085, 1.0), (0.05, 0.8, 0.075, 0.05, 0), (0.62, 0.42, 0.085, 0.055, -0.5), (-0.62, 0.38, 0.1, 0.06, 1.2), (0.82, 0.12, 0.075, 0.05, 1.3), (-0.02, 0.36, 0.06, 0.045, 0.4), (0.55, 0.72, 0.06, 0.04, -0.7), (-0.52, 0.72, 0.05, 0.035, 0.6),
           (-0.82, 0.0, 0.08, 0.05, 1.5), (-0.42, -0.02, 0.11, 0.075, 0.8), (0.36, 0.04, 0.075, 0.06, 0.2), (0.0, -0.3, 0.12, 0.085, 0.3), (-0.62, -0.44, 0.13, 0.085, 0.7), (0.52, -0.4, 0.12, 0.08, -0.6), (-0.18, -0.72, 0.14, 0.08, 0.1), (0.26, -0.84, 0.07, 0.045, 0.2), (0.82, -0.32, 0.07, 0.05, 1.2), (-0.5, -0.76, 0.055, 0.04, 0.9), (0.55, -0.63, 0.06, 0.045, -0.8)]
    for i, (u, v, p, q, g) in enumerate(big):
        t = np.linspace(0, 2 * math.pi, 20, endpoint=False); w = 1 + 0.16 * np.sin(2 * t + i) + 0.1 * np.sin(3 * t + 2.1 * i); O = [(u + (p * w_ * math.cos(x)) * math.cos(g) - q * w_ * math.sin(x) * math.sin(g), v + p * w_ * math.cos(x) * math.sin(g) + q * w_ * math.sin(x) * math.cos(g)) for x, w_ in zip(t, w)]
        b.add(f"spot{i}", cutout(at, O, 0.0016, 0.005, 0.06), SPOT, "head", fuse=False, glow=GLOW)
    n = 0
    while n < 16:
        u, v = rs.uniform(-0.9, 0.9, 2)
        if np.hypot(u, v) < 0.92 and min(np.hypot(u - p[0], v - p[1]) - p[2] for p in big) > 0.07:
            r = rs.uniform(0.02, 0.034); b.add(f"dot{n}", cutout(at, so.oval(r, r, (u, v), n=10), 0.0016, 0.005, 0.06), SPOT, "head", fuse=False, glow=GLOW); n += 1


# --- the spirit ----------------------------------------------------------------------------------------------------------
def add_body(b):
    b.add("body", ell(S(703, 520), (0.071, 0.064, 0.098), deform=lambda V: V * np.stack([1 - 0.42 * np.clip(V[:, 2], 0, 1) ** 1.1] * 2 + [np.ones(len(V))], 1)), LILAC, "body")
    b.add("chest", tube([S(705, 500), S(706, 440), S(712, 395)], [0.048, 0.039, 0.03]), LILAC, "body")
    b.add("neck", tube([S(710, 400), S(720, 340), S(726, 290)], [0.027, 0.028, 0.03]), LILAC, "body")
    b.add("leg", tube([(0.036, 0.0, 0.125), (0.0435, -0.001, 0.06), (0.0455, -0.003, 0.03)], [0.036, 0.0275, 0.0275]), LILAC, "legR", mirror=True)
    b.add("sole", ell((0.046, -0.009, 0.019), (0.0295, 0.036, 0.019)), LILAC, "legR", mirror=True)
    b.add("head", ell(HEAD, HR), LILAC, "head"); b.add("muzzle", ell(HEAD + np.array([0, -0.036, -0.018]) * G, np.array([0.034, 0.027, 0.022]) * G), LILAC, "head")
    b.paint(lambda P: smoothstep(0.13, 0.035, P[:, 2]), FOOT)
    belly = lambda P: inside(np.hypot(P[:, 0] / 0.05, (P[:, 2] - 0.19) / 0.084) - 1, 0.09) * (P[:, 1] < 0)
    b.paint(belly, LILACL, on=["body", "chest"])
    b.paint(lambda P: inside(np.hypot(P[:, 0] / 0.056 / G, (P[:, 2] - HEAD[2] + 0.006) / 0.046 / G) - 1, 0.12) * (P[:, 1] < HEAD[1]), LILACL, on=["head", "muzzle"])
    b.paint(lambda P: 0.7 * smoothstep(0.012, 0.045, P[:, 1]), LILACD, on=["body", "chest"])


def add_veil(b):
    """The ruffled veil between the gills and the brow, like a bonnet: it hangs lower at the sides and behind."""
    m = 64; A = np.linspace(-math.pi, math.pi, m, endpoint=False); fr = np.sin(9 * A + 0.6 * np.sin(4 * A)); rows, C = [], []
    low = lambda a: 0.0345 - 0.036 * smoothstep(0.7, 1.5, np.abs(a)); scal = 0.0055 * np.cos(9 * A + 0.5)
    for t in (0, 0.25, 0.5, 0.75, 0.9, 1.0):
        r = (0.044 + 0.019 * t ** 1.3 + 0.006 * smoothstep(0.7, 1, t) + 0.0045 * fr * t) * G; z = HEAD[2] + (0.088 + (low(A) - 0.088) * t + scal * t ** 2) * G; rows.append(np.stack([HEAD[0] + r * np.sin(A) * 1.04, HEAD[1] - r * np.cos(A), z], 1)); C.append(ramp(0.5 + 0.5 * fr - 0.4 * (1 - t), [(-0.4, VEILD), (0.35, "#AFA2CE"), (1, "#CFC3EA")]))
    for t in (1.0, 0.6, 0.0):
        r = (0.038 + 0.019 * t ** 1.3 + 0.006 * smoothstep(0.7, 1, t) + 0.0045 * fr * t) * G; z = HEAD[2] + (0.085 + (low(A) - 0.083) * t + scal * t ** 2) * G; rows.append(np.stack([HEAD[0] + r * np.sin(A) * 1.04, HEAD[1] - r * np.cos(A), z], 1)); C.append(np.tile(srgb(VEILD), (m, 1)))
    V, F = ex.solid(np.array(rows)); b.add("veil", (V, F), None, "head", tint=np.vstack(C + [srgb(VEILD)[None]] * 2), fuse=False, surface="leaf")


def add_ruff(b):
    c = S(711, 364); n = 0
    for ring, (count, z, r0, L, w, drop) in enumerate(((9, -0.004, 0.026, 0.066, 0.036, -0.95), (9, 0.006, 0.024, 0.055, 0.032, -0.5), (8, 0.01, 0.022, 0.04, 0.021, 0.55))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (ring % 2)) / count + 0.12 * math.sin(3 * i + ring); o = np.array([math.sin(a), -math.cos(a), 0]); p = c + o * r0 + (0, 0, z); l = L * (1 + 0.14 * math.sin(2.7 * i + ring)); q = p + o * l * 0.5 + (0, 0, drop * l * 0.2); e = p + o * l * 0.88 + (0, 0, drop * l * 0.75)
            col = (LEAFP, LEAFPL, LEAFGL) if (i + ring) % 2 and ring < 2 else (LEAFG, "#64896A", LEAFGL)
            orc.frond(b, f"ruff{n}", [p, q, e], [w * 0.4, w * 0.95, w, w * 0.6, 0.002], o * 0.5 + np.array([0, 0, 0.85]), "body", col, cup=0.35, thick=0.0055, nu=5, nv=7, seed=n, rim=0.72); n += 1
    for s in (1, -1):                                                            # threads with a bud at the end of each, out under the cheeks
        for i, (x, y, z) in enumerate(((0.102, -0.006, 0.002), (0.12, 0.02, 0.022))):
            e = c + np.array([x * s, y, z]); b.add(f"thread{i}{s}", outward(tube([c + (0.024 * s, y * 0.5, 0.008), c + (x * 0.75 * s, y * 0.8, z * 0.45), e], [0.0026, 0.0024, 0.0024], seg=6, per=4)), LEAFG, "body", fuse=False, surface="leaf"); b.add(f"bud{i}{s}", ell(e + (0.002 * s, 0, 0.007), (0.0058, 0.0058, 0.0098), rot=(0, 18 * s, 0), sub=3), LEAFPL, "body", fuse=False, surface="leaf")


def twig(b, name, P, R, bone, shift=0.0055, turns=2.0):
    """An arm of two shoots wound about one another, lilac where it leaves the body and bark-grey at the hand."""
    L = spline(P, n=22); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a = np.array([unit(*np.cross(t, (0.2, 1, 0.1))) for t in T]); c = np.cross(T, a); t = np.linspace(0, 1, 22)
    for i, (ph, k) in enumerate(((0, 1.0), (math.pi, 0.72))):
        q = 2 * math.pi * turns * t + ph; g = np.interp(t, [0, 0.12, 0.9, 1], [0.2, 1, 0.8, 0.2]) * shift; X = L + a * (np.cos(q) * g)[:, None] + c * (np.sin(q) * g)[:, None]
        V, F = tube(X, np.interp(t, np.linspace(0, 1, len(R)), R) * k, seg=9, per=1); f = np.concatenate([[0, 0], t, [1, 1]]); C = ramp(np.concatenate([np.repeat(f, 9), [0, 1]]), [(0, LILAC), (0.3, "#A596C0"), (0.7, TWIG), (1, TWIG if i == 0 else TWIGD)])
        b.add(f"{name}{i}", outward((V, F)), None, bone, tint=C, fuse=False, surface="leaf")


def add_arms(b):
    # the arm on +X lifts its open hand beside the ruff, the other hangs, held a little forward
    for s, tag, P, fingers, leaves in ((1, "R", [(0.034, 0.0, 0.252), (0.066, -0.012, 0.205), (0.098, -0.03, 0.186), (0.124, -0.044, 0.212), (0.134, -0.05, 0.234)], [((-0.012, -0.004, 0.012), (-0.018, -0.006, 0.036)), ((0.002, -0.006, 0.016), (0.0, -0.01, 0.046)), ((0.012, -0.002, 0.014), (0.02, -0.004, 0.044)), ((0.018, 0.0, 0.004), (0.034, 0.002, 0.018))], [((0.168, -0.047, 0.254), (1, -0.1, 0.3)), ((0.134, -0.026, 0.186), (0.9, 0.3, 0.1))]),
                                       (-1, "L", [(-0.034, 0.0, 0.252), (-0.066, -0.012, 0.215), (-0.096, -0.03, 0.182), (-0.114, -0.046, 0.152)], [((-0.01, -0.004, -0.012), (-0.02, -0.01, -0.036)), ((0.0, -0.007, -0.016), (-0.003, -0.014, -0.046)), ((0.01, -0.006, -0.012), (0.012, -0.014, -0.036)), ((-0.014, 0.0, 0.0), (-0.034, -0.002, -0.012))], [((-0.146, -0.036, 0.176), (-1, 0, 0.1)), ((-0.07, -0.032, 0.166), (0.2, -0.5, -0.8))])):
        bone = "arm" + tag; twig(b, "arm" + tag, P, [0.0125, 0.0092, 0.0088, 0.0095], bone); e = np.array(P[-1])
        b.add("palm" + tag, ell(e, (0.0125, 0.0095, 0.0125), sub=3), TWIG, bone, fuse=False, surface="leaf")
        for i, (p, q) in enumerate(fingers):
            b.add(f"finger{i}{tag}", outward(tube([e + np.array(p) * 0.3, e + p, e + q], [0.0062, 0.0058, 0.0034], seg=7, per=4)), TWIG, bone, fuse=False, surface="leaf")
        for i, (p, d) in enumerate(leaves):
            p = np.array(p); j = min(P, key=lambda w: np.linalg.norm(np.array(w) - p)); b.add(f"stalk{i}{tag}", outward(tube([j, p], [0.0032, 0.0026], seg=5, per=3)), TWIGD, bone, fuse=False, surface="leaf")
            orc.frond(b, f"twigleaf{i}{tag}", [p - unit(*d) * 0.003, p + unit(*d) * 0.014, p + unit(*d) * 0.031], [0.004, 0.017, 0.016, 0.001], (0.2, -0.75, 0.65), bone, (LEAFG, "#64896A", LEAFGL), cup=0.2, thick=0.0045, nu=5, nv=6, seed=i)


# --- the fairy ring --------------------------------------------------------------------------------------------------------
def add_ring(b):
    RR = 0.158; on = lambda a, r=RR: np.array([r * math.sin(a), -r * math.cos(a), 0.0]); rs = np.random.RandomState(9)
    open_ = lambda a: min(abs((a - g + math.pi) % (2 * math.pi) - math.pi) for g in (0.55, -2.6)) < 0.45      # before each of the game's cameras the wreath lies low, so that the legs are seen
    for i, (r0, w, k, col) in enumerate(((0.0095, 0.008, 4, ROOT), (0.0075, 0.011, 5, TWIGD), (0.006, 0.013, 7, ROOT))):
        a = np.linspace(0, 2 * math.pi, 72, endpoint=False); P = np.array([on(q, RR + w * math.sin(k * q + 2 * i)) + (0, 0, 0.0095 + 0.004 * math.cos(k * q + 2 * i)) for q in a])
        from sculptkit import loop
        b.add(f"root{i}", loop(P, r0, seg=8, per=1), col, "root", fuse=False, surface="leaf")
    for i in range(34):                                                                 # tufts of moss, in patches with bare root between them
        a = 2 * math.pi * i / 34 + rs.uniform(-0.06, 0.06)
        if math.sin(3 * a + 1.1) < -0.55:
            continue
        for j in range(3):
            q = a + rs.uniform(-0.07, 0.07); p = on(q, RR + rs.uniform(-0.013, 0.013)) + (0, 0, 0.011); o = unit(*(on(q) * rs.choice([-1, 1]) * rs.uniform(1, 4) + (rs.uniform(-0.3, 0.3), rs.uniform(-0.3, 0.3), 0.8))); L = rs.uniform(0.016, 0.028) * (0.5 if open_(a) else 1)
            b.add(f"moss{i}{j}", lick([p, p + o * L * 0.5, p + o * L], [0.0085, 0.0075, 0.001], (0, 0, 1), 0.7), MOSS if j else MOSSL, "root", fuse=False, surface="leaf")
    # the children: (turn from the front to +X, how far out, height of stalk, breadth of cap, lean out)
    kids = [(0.4, 0.002, 0.006, 0.0125, 0.2), (0.72, 0.006, 0.01, 0.0135, 0.2), (-0.08, 0.0, 0.028, 0.019, -0.05), (-0.5, 0.0, 0.046, 0.0265, 0.2), (-0.86, 0.01, 0.022, 0.0145, 0.3), (-1.22, 0.004, 0.068, 0.0345, 0.3), (-1.62, 0.0, 0.03, 0.019, 0.2), (-1.96, 0.004, 0.056, 0.029, 0.25),
            (-2.42, 0.002, 0.008, 0.0125, 0.2), (-2.76, 0.006, 0.01, 0.0135, 0.2), (2.95, 0.0, 0.042, 0.024, 0.1), (2.5, 0.002, 0.07, 0.0335, 0.2), (2.08, 0.0, 0.03, 0.019, 0.2), (1.68, 0.004, 0.066, 0.034, 0.3), (1.36, 0.01, 0.024, 0.0155, 0.3), (1.12, 0.0, 0.044, 0.026, 0.2)]
    for i, (a, dr, h, r, lean) in enumerate(kids):
        p = on(a, RR + dr); o = unit(*on(a)); top = p + o * h * lean + np.array([0, 0, 0.012 + h]); up = unit(*(o * lean * 0.8 + (0, 0, 1))); x = unit(*np.cross(up, (0.3, 1, 0))); y = np.cross(up, x)
        b.add(f"kidstalk{i}", outward(tube([p + (0, 0, 0.0115), p + o * h * lean * 0.25 + (0, 0, 0.008 + h * 0.5), top + up * r * 0.25], [r * 0.34, r * 0.26, r * 0.28], seg=9, per=4)), LILAC, "root", fuse=False, surface="leaf")
        hv = 0.98; shape = lambda V, hv=hv: np.stack([V[:, 0], V[:, 1], np.where(V[:, 2] > 0, V[:, 2] * hv, V[:, 2] * 0.3)], 1)
        V, F = ell((0, 0, 0), (1, 1, 1), sub=3); U = V.copy(); W = shape(V) * r; P = top + W[:, :1] * x + W[:, 1:2] * y + W[:, 2:] * up
        b.add(f"kidcap{i}", (P, F), None, "root", tint=np.where((U[:, 2] < -0.12)[:, None], srgb("#A9D8B4"), ramp(U[:, 2], [(0, VIOLETD), (0.45, VIOLET), (1, VIOLETL)])), fuse=False, surface="leaf")
        fr = (x, y, up)
        for j in range(6 if r > 0.022 else 4):
            t, g = 2.4 * j + 1.7 * i, 0.5 + 0.72 * ((j * 0.618 + 0.13 * i) % 1); d = unit(math.cos(t) * math.sin(g), math.sin(t) * math.sin(g), math.cos(g)); e1 = unit(*np.cross((0.1, 0.2, 1), d)); e2 = np.cross(d, e1); z = (0.24 if j % 3 == 0 else 0.16)
            def at(u, v, l, d=d, e1=e1, e2=e2, r=r, fr=fr, top=top):
                Z = []
                for p_, q_, m in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u)))):
                    w = unit(*(d + e1 * p_ + e2 * q_)); w = np.array([w[0], w[1], w[2] * 0.98]) * r + w * m; Z.append(top + fr[0] * w[0] + fr[1] * w[1] + fr[2] * w[2])
                return np.array(Z)
            b.add(f"kidspot{i}_{j}", cutout(at, so.oval(z, z * 0.8, n=12), 0.0011, 0.003, 0.2), SPOT, "root", fuse=False, glow=GLOW)


def add_face(b, tree):
    f = so.Face(tree, HEAD + np.array([0, -0.06, -0.02]) * G, (0, -1, 0)); flat = dict(fuse=False, surface="skin")
    b.add("nose", cutout(f.at, so.oval(0.0052, 0.0034, (0, 0.0085), n=12), 0.0014, 0.004, 0.004), "#7F58A6", "head", **flat)
    for s in (1, -1):
        b.add(f"mouth{s}", cutout(f.at, so.stroke([(0, -0.0045), (0.005 * s, -0.0085), (0.0098 * s, -0.0083), (0.0128 * s, -0.0058)], 0.0038), 0.0014, 0.004, 0.004), INK, "head", **flat)
        e = so.Face(tree, HEAD + np.array([0.041 * s, -0.045, -0.021]) * G, (0.62, -0.78, -0.05), 1 if s > 0 else -1) if s > 0 else so.Face(tree, HEAD + np.array([0.041, -0.045, -0.021]) * G, (0.62, -0.78, -0.05), -1)
        b.add(f"cheek{s}", cutout(e.at, so.oval(0.0095 * G, 0.0052 * G, n=16), 0.0012, 0.004, 0.005), "#A4EFB4", "head", **flat)
        e = so.Face(tree, HEAD + np.array([0.021, -0.05, 0.0275]) * G, (0.38, -0.88, 0.3), s); b.add(f"brow{s}", cutout(e.at, so.oval(0.0064 * G, 0.0044 * G, n=14), 0.0014, 0.004, 0.004), "#3F7A62", "head", **flat)


def lumishroom(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k)
    add_body(b); tree = b.skin(0.0048)
    add_face(b, tree); add_cap(b); add_veil(b); add_ruff(b); add_arms(b); add_ring(b)
    b.build(voxel=0.0048, smooth=4, band=0.006, wband=0.03)
    look = lambda u, v: ramp(-v * 0.75 + 0.2 * np.hypot(u, v), [(-0.6, "#0F7A52"), (-0.05, "#25C873"), (0.55, "#6BEF99"), (1.0, "#A2FFBE")])
    almond = [(-0.98, -0.3), (-0.8, 0.36), (-0.35, 0.86), (0.25, 0.98), (0.76, 0.66), (1.0, 0.06), (0.76, -0.6), (0.2, -0.95), (-0.45, -0.92), (-0.86, -0.66)]
    ex.eyes_of(b, tree, HEAD + np.array([0.0275, -0.05, 0.001]) * G, (0.44, -0.88, 0.05), (0.0192 * G, 0.0175 * G), almond,
               [(None, look, None), (so.oval(0.2, 0.26, (-0.18, 0.36), n=14), "#FFFFFF", None), (so.oval(0.12, 0.14, (0.42, -0.36), n=10), "#E4FFE9", None)], INK, brow=(0.3, 0.5), line=0.3, rim=1.17, fine=0.007)
    k.export(out)


if __name__ == "__main__":
    lumishroom(*args())
