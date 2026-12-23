# Beaconwatch (No. 2505 of our own, grown from Watchog) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/beaconwatch.py -- <the export's Beaconwatch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2505-Beaconwatch.jpg) and its three views: Watchog grown tall and lean
# into a sentry of a meerkat, tan with a cream front, a great cream ruff at its neck, ringed red eyes in a dark mask over a
# pale face; Watchog's yellow bands have turned to stripes of light down its back and on its arms; and the tail, thick and
# held up as a mast on its +X side, ends in a lighthouse's lamp: a lit glass in dark iron rings, a collar and a cap, a
# spark at its top. Measures are the drawing's (a thousand of its pixels to one), brought to the skeleton by SCALE.
# Joints: body (0, 0, 0.368), arm (0.043, -0.009, 0.483), tail (0, 0.038, 0.23), head (0, -0.009, 0.529), leg (0.038, 0, 0.207).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, polygon, srgb, inside, unit, tri, on_ell, spline, torus, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp, vane = gl.Bird, gl.ramp, gl.vane
lay_eyes = sibling("pincerex").lay_eyes
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
tress = sibling("omenblade").tress
lick = sibling("kirinine").lick
ball = sibling("riolu").ball
ap = sibling("simisylvan")
line, front_of, round_limb, eyes_at, CAM = ap.line, ap.front_of, ap.round_limb, ap.eyes_at, ap.CAM

TAN, TAN2, CREAM, CREAM2, CREAM3, FACE, DARK, MASK, NOSE = "#B47C49", "#8E5C36", "#EEDFBE", "#D2BB96", "#FAF1DA", "#F1E4CA", "#5A4636", "#4A3B31", "#2C2320"
IRON, IRON2, IRON3, CLAW = "#4A4435", "#665D48", "#332F28", "#3B3330"
YELLOW, GOLD, ORANGE, RED, RED2, RED3, INK = "#FFE24A", "#FFC02A", "#FF8A1C", "#D8382A", "#8E1B18", "#F2695A", "#1E1512"
GLOW = (0.6, 0.4, 0.05)
SCALE = 0.76
H, HR = np.array([0, -0.03, 0.8]), np.array([0.1, 0.1, 0.09])
S, E, W = np.array([0.1, -0.006, 0.612]), np.array([0.137, 0.018, 0.49]), np.array([0.12, -0.082, 0.395])


def add_body(b):
    b.add("hips", ell((0, 0.014, 0.285), (0.106, 0.09, 0.085)), TAN, "body")
    b.add("trunk", tube([(0, 0.014, 0.28), (0, 0.012, 0.38), (0, 0.006, 0.48), (0, 0.002, 0.58), (0, 0.0, 0.63)], [0.1, 0.09, 0.083, 0.087, 0.084], seg=28), TAN, "body")
    b.add("neck", tube([(0, 0.0, 0.64), (0, -0.01, 0.7), (0, -0.02, 0.77)], [0.074, 0.062, 0.062], seg=20), TAN, "head")
    hip, knee, hock, ank = np.array([0.07, 0.006, 0.275]), np.array([0.108, -0.05, 0.2]), np.array([0.11, 0.05, 0.118]), np.array([0.115, 0.014, 0.036])
    b.add("haunch", ball(hip * 0.62 + knee * 0.38, (0.07, 0.078, 0.095), (1, 0.1, 0), hip - knee), TAN, "leg{s}", mirror=True)
    b.add("thigh", tube([hip, knee + (0, 0.008, 0.012), knee * 0.45 + hock * 0.55, hock], [0.074, 0.062, 0.046, 0.033], seg=18), TAN, "leg{s}", mirror=True)
    b.add("shank", tube([hock, hock * 0.5 + ank * 0.5, ank], [0.034, 0.029, 0.03], seg=14), TAN, "leg{s}", mirror=True)
    q = math.radians(18); f = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); c = np.array([ank[0], ank[1], 0])
    b.add("foot", ball(c + f * 0.044 + (0, 0, 0.025), (0.036, 0.062, 0.024), e, (0, 0, 1)), TAN, "leg{s}", mirror=True)
    for i, t in enumerate((-0.9, -0.3, 0.3, 0.9)):
        p = c + f * (0.1 - 0.012 * t * t) + e * t * 0.029
        b.add(f"toe{i}", ball(p + (0, 0, 0.019), (0.0125, 0.024, 0.018), e, (0, 0, 1), sub=3), TAN, "leg{s}", mirror=True); g = unit(*(f + e * t * 0.2))
        b.add(f"claw{i}", lick([p + g * 0.012 + (0, 0, 0.024), p + g * 0.03 + (0, 0, 0.024), p + g * 0.046 + (0, 0, 0.006)], [0.0095, 0.0085, 0.0014], e, 0.9), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def add_head(b):
    b.add("head", ell(H, HR), TAN, "head")
    b.add("cheek", ell(H + (0.038, -0.03, -0.036), (0.054, 0.06, 0.046)), FACE, "head", mirror=True)
    b.add("muzzle", tube([H + (0, -0.06, -0.014), H + (0, -0.112, -0.028), H + (0, -0.144, -0.034)], [0.062, 0.043, 0.027], seg=18), FACE, "head")
    b.add("chin", tube([H + (0, -0.05, -0.05), H + (0, -0.11, -0.055)], [0.046, 0.025], seg=16), FACE, "head")
    b.add("ear", ell((0.099, 0.0, H[2] + 0.022), (0.034, 0.02, 0.036), rot=(0, 0, 28)), TAN, "head", mirror=True)


def add_face(b, tree):
    at = front_of(tree, H[1] + 0.008, 0.1); z = H[2]; st = dict(fuse=False)
    half = [(0.0, 0.03), (0.012, 0.052), (0.034, 0.068), (0.062, 0.068), (0.088, 0.05), (0.106, 0.024), (0.118, -0.006), (0.116, -0.036), (0.128, -0.05), (0.11, -0.06), (0.112, -0.078), (0.09, -0.082), (0.05, -0.092), (0.0, -0.094)]
    b.add("face", cutout(at, [(x, z + v) for x, v in half] + [(-x, z + v) for x, v in half[-2:0:-1]], 0.0024, 0.01, 0.02), FACE, "head", **st)
    crown = caster(tree, lambda u, v: (H + 0.32 * unit(math.sin(u), -math.cos(u) * math.cos(v), math.sin(v)), -unit(math.sin(u), -math.cos(u) * math.cos(v), math.sin(v))))
    P = [(0.0, 0.42), (0.16, 0.76), (0.42, 0.9), (0.44, 1.4), (0.36, 1.9), (0.0, 2.05)]                       # the dark of the crown, from between the brows back
    b.add("crownmark", cutout(crown, P + [(-u, v) for u, v in P[-2:0:-1]], 0.003, 0.01, 0.18), DARK, "head", **st)
    for s in (1, -1):
        mask = [(0.014, 0.0), (0.026, 0.024), (0.05, 0.043), (0.078, 0.042), (0.1, 0.028), (0.114, 0.006), (0.1, -0.012), (0.082, -0.03), (0.055, -0.033), (0.032, -0.022)]
        b.add(f"mask{s}", cutout(at, [(s * u, z + v) for u, v in mask], 0.0052, 0.011, 0.016), MASK, "head", **st)
        b.add(f"stripe{s}", cutout(at, [(s * u, z + v) for u, v in ((0.112, -0.012), (0.114, -0.03), (0.1, -0.05), (0.08, -0.056), (0.094, -0.04), (0.102, -0.024))], 0.0048, 0.01, 0.014), DARK, "head", **st)
        n = np.array([s * 0.42, -0.9, 0.0]); side = np.array([0.9 * s, 0.42, 0]); c = np.array([s * 0.104, -0.004, z + 0.022])
        ear = caster(tree, lambda u, v, n=unit(*n), side=unit(*side), c=c: (c + side * u + np.array([0, 0, v]) + n * 0.08, -n))
        b.add(f"earin{s}", cutout(ear, [(0.0195 * math.cos(t) + 0.004, 0.0225 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 0.003, 0.008, 0.014), MASK, "head", **st)
    b.add("nose", ell(H + (0, -0.168, -0.022), (0.0215, 0.0165, 0.0165), sub=3), NOSE, "head", fuse=False, surface="shell")

    from mathutils import Vector
    for s in (1, -1):                                                          # the mouth: from under the nose back along each side, down at its end
        pts = []
        for y, h in ((-0.158, -0.05), (-0.13, -0.049), (-0.1, -0.049), (-0.076, -0.056)):
            q = tree.ray_cast(Vector((0.3 * s, H[1] + y, z + h)), Vector((-s, 0, 0)))
            pts.append((np.array(q[0]) if q[0] is not None else np.array([0.004 * s, H[1] + y, z + h])) + np.array([s * 0.0008, 0, 0]))
        b.add(f"lip{s}", outward(tube([np.array([0, H[1] - 0.17, z - 0.048])] + pts, [0.0035, 0.0036, 0.0036, 0.0036, 0.0022], seg=8, per=4)), INK, "head", fuse=False)


def add_ruff(b):
    """The ruff: a collar of cream fur in six rows, round the shoulders and to a point down the breast."""
    ZZ, RX, RY = [0.56, 0.6, 0.64, 0.68, 0.72, 0.76], [0.094, 0.112, 0.122, 0.12, 0.104, 0.082], [0.09, 0.104, 0.112, 0.108, 0.094, 0.076]
    def at(a, z):
        q = math.radians(a); c = np.array([0, -0.004 - 0.012 * max(z - 0.64, 0) / 0.1, z]); return c + np.array([math.sin(q) * np.interp(z, ZZ, RX), -math.cos(q) * np.interp(z, ZZ, RY), 0])
    b.add("ruffmass", ell((0, -0.004, 0.668), (0.106, 0.096, 0.072)), CREAM, "body", fuse=False, surface="fur")
    low = lambda a: np.interp(abs(a), [0, 18, 45, 80, 130, 180], [0.605, 0.628, 0.66, 0.672, 0.662, 0.645]); rs = np.random.RandomState(3); n = 0
    for r, (v, count, L, w) in enumerate(((0.0, 28, 0.08, 0.029), (0.17, 28, 0.084, 0.029), (0.34, 27, 0.084, 0.029), (0.51, 26, 0.084, 0.028), (0.68, 24, 0.086, 0.028), (0.84, 21, 0.078, 0.027), (0.99, 18, 0.066, 0.026))):
        for i in range(count):
            a = -180 + 360 * (i + 0.5 * (r % 2) + rs.uniform(-0.2, 0.2)) / count; z = low(a) + (0.752 - low(a)) * np.clip(v + rs.uniform(-0.05, 0.05), 0, 1); p = at(a, z); q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0.12])
            d = (at(a, z - 0.03) - p) / 0.03 + o * (0.5 if r < 5 else 0.55) + np.array([math.cos(q), math.sin(q), 0]) * rs.uniform(-0.5, 0.5)
            tress(b, f"ruff{n}", p - o * 0.012, d, L * rs.uniform(0.75, 1.25), w * rs.uniform(0.85, 1.25), o, "body", tones=((CREAM2, CREAM, CREAM3), (CREAM2, CREAM, CREAM), (CREAM, CREAM, CREAM3))[n % 3], bend=0.9, flick=0.05, thick=0.7, side=rs.uniform(-0.12, 0.12)); n += 1
    for i, (x, z, L) in enumerate(((0.0, 0.595, 0.08), (0.026, 0.61, 0.066), (-0.026, 0.61, 0.066), (0.012, 0.624, 0.075), (-0.014, 0.626, 0.075))):          # its point on the breast
        tress(b, f"point{i}", (x, -0.088, z), (x * -4, -0.1, -1), L, 0.036, (x * 4, -1, 0.1), "body", tones=(CREAM, CREAM, CREAM3), flick=0.02, bend=0.5)


def lit(b, at, name, pts, w, bone, mirror=False, k_=None, lift=0.0):
    """A stripe of light on the coat: an orange edge and a yellow heart, each its own light. k_: metres to a unit of u and of v."""
    k_ = np.array(k_ if k_ is not None else (1.0, 1.0)); L = spline([(u * k_[0], v * k_[1], 0) for u, v in pts], n=18)[:, :2]
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); g = (0.12 + 0.88 * np.sin(np.linspace(0.05, math.pi, 18)) ** 0.7)[:, None]
    for m, (c, h, l) in enumerate(((ORANGE, w + 0.0032, 0.0028), (YELLOW, w * 0.72, 0.0056))):
        s = slice(0, 18) if m == 0 else slice(1, 17); f = lambda u, v, l_: at(np.asarray(u) / k_[0], np.asarray(v) / k_[1], l_)
        b.add(f"{name}{m}", cutout(f, [tuple(q) for q in (L + N * g * h)[s]] + [tuple(q) for q in (L - N * g * h)[s][::-1]], l + lift, 0.01, 0.016), c, bone, fuse=False, mirror=mirror, glow=(ORANGE, GLOW)[m])


def add_marks(b, tree):
    at = front_of(tree, 0.01, 0.09, 0.14)
    half = [(0.0, 0.25), (0.028, 0.258), (0.054, 0.285), (0.068, 0.325), (0.066, 0.37), (0.058, 0.42), (0.056, 0.47), (0.06, 0.52), (0.066, 0.58), (0.066, 0.63)]
    O = spline([(x, z, 0) for x, z in half], per=4)[:, :2].tolist()
    b.add("belly", cutout(at, O + [(-x, z) for x, z in O[:0:-1]], 0.0032, 0.012, 0.02), CREAM, "body", fuse=False)
    # the stripes of the back: u metres round from the spine toward +X, v the height
    def ray(u, v):
        a = u / 0.09; d = np.array([math.sin(a), math.cos(a), 0]); return np.array([0, 0.01, v]) + d * 0.25, -d
    back = caster(tree, ray)
    # uneven as a tiger's: the two sides differ, two run over the spine, some fork
    for i, (P, w) in enumerate((([(0.03, 0.6), (0.058, 0.585), (0.082, 0.552), (0.106, 0.54)], 0.0092), ([(0.022, 0.555), (0.052, 0.535), (0.08, 0.49), (0.118, 0.468)], 0.0118), ([(-0.036, 0.482), (0.0, 0.5), (0.044, 0.486), (0.084, 0.44), (0.13, 0.42)], 0.0135), ([(0.07, 0.462), (0.074, 0.43), (0.09, 0.398)], 0.0085),
                                ([(0.03, 0.43), (0.06, 0.405), (0.082, 0.36), (0.12, 0.345)], 0.0118), ([(-0.066, 0.348), (-0.03, 0.39), (0.012, 0.398), (0.044, 0.362), (0.064, 0.318)], 0.0125), ([(0.11, 0.395), (0.126, 0.36), (0.126, 0.318)], 0.0085),
                                ([(-0.034, 0.59), (-0.06, 0.566), (-0.084, 0.528)], 0.0088), ([(-0.018, 0.545), (-0.052, 0.532), (-0.09, 0.492), (-0.124, 0.482)], 0.0112), ([(-0.05, 0.46), (-0.082, 0.45), (-0.112, 0.41), (-0.134, 0.4)], 0.0122), ([(-0.016, 0.446), (-0.05, 0.424), (-0.086, 0.372), (-0.12, 0.36)], 0.0115), ([(-0.078, 0.388), (-0.084, 0.35), (-0.104, 0.318)], 0.0085))):
        lit(b, back, f"glow{i}", P, w, "body", lift=0.0008 * (i % 3))


TAIL = [(0.0, 0.06, 0.262), (0.04, 0.155, 0.222), (0.115, 0.25, 0.228), (0.176, 0.305, 0.3), (0.2, 0.318, 0.4), (0.21, 0.318, 0.5), (0.222, 0.32, 0.6)]


def add_tail(b):
    b.add("tail", tube(TAIL, [0.05, 0.053, 0.05, 0.045, 0.039, 0.034, 0.031], seg=20), TAN, "tail")
    L = spline(TAIL, n=61); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); r = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 7), [0.05, 0.053, 0.05, 0.045, 0.039, 0.034, 0.031])
    # the pale fringe under it
    for i, j in enumerate(range(4, 40, 3)):
        o = unit(*(np.cross(np.cross(T[j], unit(0.42, 0.62, -0.75)), T[j]))); e = L[min(j + 8, 60)] + unit(*(np.cross(np.cross(T[min(j + 8, 60)], unit(0.42, 0.62, -0.75)), T[min(j + 8, 60)]))) * (r[min(j + 8, 60)] + 0.014)
        for s in (-1, 0, 1):
            x = np.cross(T[j], o); p = L[j] + (o + x * s * 0.42) * r[j] * 0.84
            tress(b, f"fringe{i}{s}", p, e - p + x * s * 0.012, 0.088 * (1.1 if s == 0 else 0.92), 0.034, o, "tail", tones=(CREAM2, CREAM, CREAM3), flick=0.03, bend=0.6, thick=0.5)


def add_lamp(b):
    """The lamp at the head of the mast: a collar of iron that grips the tail, a lit glass, five rings, a cap and a spark."""
    c = np.array(TAIL[-1], float); d = unit(0.13, 0.05, 1); cc = lambda q: srgb(q)
    def turned(name, rows, seg=32, **kw):
        P = [(0, rows[0][1])] + [(r, h) for r, h, _ in rows] + [(0, rows[-1][1])]; V, F = lathe(c, d, P, seg=seg)
        b.add(name, (V, F), None, "tail", tint=np.vstack([cc(rows[0][2])[None]] + [np.tile(cc(q), (seg, 1)) for _, _, q in rows] + [cc(rows[-1][2])[None]]), fuse=False, **kw)
    top = 0.285; rows = []
    for i in range(4):                                                         # each pane yellow in its middle, orange by the iron
        h0 = 0.03 + i * 0.0638
        rows += [(0.0405, h0, "#FF7414"), (0.0412, h0 + 0.012, ORANGE), (0.0418, h0 + 0.022, GOLD), (0.042, h0 + 0.032, YELLOW), (0.0418, h0 + 0.043, GOLD), (0.0412, h0 + 0.053, ORANGE), (0.0405, h0 + 0.0635, "#FF7414")]
    turned("glass", rows, glow=GLOW)
    turned("collar", [(0.03, -0.045, IRON3), (0.045, -0.04, IRON), (0.049, -0.01, IRON2), (0.0565, 0.008, IRON2), (0.058, 0.022, IRON), (0.052, 0.032, IRON3)], surface="metal")
    turned("cap", [(0.052, top - 0.006, IRON3), (0.0555, top + 0.004, IRON2), (0.0525, top + 0.016, IRON), (0.041, top + 0.022, IRON3), (0.039, top + 0.036, IRON2), (0.03, top + 0.048, IRON), (0.012, top + 0.053, IRON3)], surface="metal")
    for i in range(3):
        b.add(f"hoop{i}", torus(c + d * (0.03 + (i + 1) * 0.0638), d, 0.046, 0.0088, seg=36, rseg=10), IRON2 if i % 2 else IRON, "tail", fuse=False, surface="metal")
    # the collar's claws down the tail, and a window lit between two of them
    x = unit(*np.cross(d, (0.3, -0.9, 0))); y = np.cross(d, x)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3; o = x * math.cos(a) + y * math.sin(a); L_ = 0.088 if i % 2 else 0.066
        b.add(f"grip{i}", outward(tube([c - d * 0.02 + o * 0.036, c - d * 0.05 + o * 0.0355, c - d * L_ + o * 0.034], [0.0135, 0.0125, 0.007], seg=8, per=3)), IRON, "tail", fuse=False, surface="metal")
    n = unit(*(CAM - d * (CAM @ d)))
    for g in (1, -1):
        b.add(f"window{g}", ell(c - d * 0.017 + n * g * 0.044, (0.012, 0.012, 0.019), sub=3), GOLD, "tail", fuse=False, glow=GLOW)
    e = c + d * (top + 0.04); s = unit(*np.cross(CAM, d)) * -1
    for m, (k_, off) in enumerate(((1.0, 0.0), (0.6, 0.007), (0.6, -0.007))):
        for i, (a, L_, w) in enumerate(((14, 0.1, 0.034), (-26, 0.066, 0.028), (46, 0.07, 0.028), (-58, 0.046, 0.022), (78, 0.045, 0.022))):
            g = d * math.cos(math.radians(a)) + s * math.sin(math.radians(a)); P = [e - g * 0.008 + CAM * off + g * L_ * k_ * t for t in (0, 0.3, 0.6, 1.0)]
            (V, F), t, u, _ = vane(P, np.array([0.7, 1.0, 0.6, 0.02]) * w / 2 * (k_ ** 0.5), np.array([0.7, 1.0, 0.6, 0.02]) * w / 2 * (k_ ** 0.5), CAM, 0.013)
            b.add(f"spark{m}{i}", (V, F), None, "tail", tint=ramp(t, [(0, YELLOW), (0.5, GOLD if m == 0 else YELLOW), (1, ORANGE if m == 0 else GOLD)]), fuse=False, glow=GLOW)


def add_arms(b):
    b.add("shoulder", ell(S + (-0.012, 0, -0.004), (0.045, 0.046, 0.056)), TAN, "arm{s}", mirror=True)
    b.add("arm", tube([S, S * 0.5 + E * 0.5 + (0.004, 0.004, 0), E, E * 0.5 + W * 0.5, W], [0.046, 0.041, 0.034, 0.03, 0.024], seg=18), TAN, "arm{s}", mirror=True)
    d = unit(-0.05, -0.35, -1); x = unit(1, -0.2, 0); y = np.cross(d, x); y = y if y[1] < 0 else -y
    b.add("paw", ball(W + d * 0.026, (0.027, 0.02, 0.032), x, d), TAN, "arm{s}", mirror=True)
    tree = b.skin(0.0085)
    for i, t in enumerate((-0.75, -0.25, 0.25, 0.75)):
        p = W + d * 0.044 + x * t * 0.025
        b.add(f"digit{i}", outward(tube([p, p + d * 0.018 + y * 0.004, p + d * 0.031 + y * 0.002], [0.0088, 0.0088, 0.0075], seg=8, per=3)), TAN, "arm{s}", fuse=False, mirror=True)
        b.add(f"nail{i}", lick([p + d * 0.028 + y * 0.004, p + d * 0.042 + y * 0.003, p + d * 0.058 - y * 0.008], [0.0074, 0.0066, 0.0012], x, 0.9), CLAW, "arm{s}", fuse=False, mirror=True, surface="shell")
    at = round_limb(tree, S, E, (0.9, 0.35, 0.1), 0.1); k_ = (math.radians(1) * 0.045, float(np.linalg.norm(E - S)))
    for i, P in enumerate(([(58, 0.02), (10, 0.02), (-30, 0.2), (-62, 0.22)], [(62, 0.34), (15, 0.34), (-28, 0.54), (-58, 0.56)], [(40, 0.68), (8, 0.7), (-24, 0.88)])):
        lit(b, at, f"armglow{i}", P, (0.0092, 0.0088, 0.0066)[i], "arm{s}", mirror=True, k_=k_)
    for i in range(2):
        tress(b, f"elbow{i}", E + (0.004 + 0.008 * i, 0.018, 0.012 - 0.006 * i), (0.1, 0.25 + 0.15 * i, -1), 0.05, 0.032, (0.4, 0.8, 0.2), "arm{s}", tones=(TAN, TAN, TAN), mirror=True, thick=0.5)


EYE = [(math.cos(t), min(math.sin(t), 0.44 + 0.34 * math.cos(t))) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]


def look(u, v):
    r = np.hypot(u, v); c = np.tile(srgb(RED), (len(u), 1)); c[r < 0.8] = srgb(RED3); c[r < 0.66] = srgb(RED); c[r < 0.42] = srgb(RED2)
    c[np.hypot(u / 0.24, v / 0.27) < 1] = srgb("#140A0A"); c[np.hypot((u + 0.28) / 0.17, (v - 0.2) / 0.15) < 1] = 1
    return c


def beaconwatch(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, SCALE)
    add_body(b)
    trunk = b.skin(0.0085); add_marks(b, trunk)
    add_head(b); b.add("tailroot", ell((0.008, 0.075, 0.262), (0.058, 0.055, 0.056)), TAN, "body"); add_tail(b)
    add_face(b, b.skin(0.0085)); add_ruff(b); add_lamp(b)
    b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.026)
    E_ = eyes_at(b, 0.054, H[2] + 0.005, 31)
    k.eye_states(lambda st: lay_eyes(k, st, E_, (0.0325 * SCALE, 0.031 * SCALE), EYE, look, MASK, INK if st in ("Open", "Fierce") else "#D9B79A", rimwide=1.16, line=0.2, lift=0.0044, rings=30, segs=96))
    add_arms(b)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.024, name="arms")
    k.export(out)


if __name__ == "__main__":
    beaconwatch(*args())
