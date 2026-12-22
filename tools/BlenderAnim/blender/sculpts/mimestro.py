# Mimestro (No. 2122 of our own, grown from Mr. Mime) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mimestro.py -- <the export's Mimestro.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2122-Mimestro.jpg): Mr. Mime become the master of the ring. The round
# body has drawn out tall and narrow in a tailcoat of pink and white, its two tails curled at their ends, epaulettes
# where the pink balls were; the painted face keeps the nose, cheeks and smile, its blue tufts are wings of dark rose
# under a tall striped hat, its shoes still curl. It has no arms: two white gloves in great cuffs float before it, and
# hold between them the wall it used only to mime, a pane of light.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, hull, slab, sheet, loop, polygon, srgb, inside, unit, on_ell, spline, outward, sibling, args

pug = sibling("pugilord")
lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

PINK, PINK2, ROSE, WHITE, WHITE2 = "#EE9DC1", "#D77FA9", "#B95C8A", "#FAF0F5", "#E8D3E0"
VEST, TROUSER, WINE, HAIR, HAIR2 = "#B18AAE", "#B02A70", "#8C1552", "#A03C66", "#812C52"
PAINT, LIPS, INK = "#EF86BE", "#BE4583", "#33202C"
LIGHT, EDGE, GLEAM = "#58C6E2", "#C4F6FF", "#A9ECF7"

TZ = [0.48, 0.55, 0.61, 0.67, 0.73, 0.785, 0.83]
TRUNK = pug.around(TZ, [0.098, 0.096, 0.084, 0.088, 0.112, 0.126, 0.092], [0.08, 0.076, 0.066, 0.07, 0.085, 0.086, 0.066])
H, HR = np.array([0, -0.024, 0.972]), np.array([0.109, 0.103, 0.12])                  # the head


def add_trunk(k):
    a = np.linspace(0, 360, 40, endpoint=False); z = np.linspace(0.5, 0.825, 14)
    V = np.concatenate([TRUNK(a, np.full(40, h)) for h in z])
    F = [[i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j] for i in range(13) for j in range(40)]
    k.add("trunk", outward((V, F + [list(range(40))[::-1], [13 * 40 + j for j in range(40)]])), VEST, "body")
    k.add("shoulder", ell((0.103, 0.002, 0.79), (0.056, 0.054, 0.042), rot=(0, 12, 0)), PINK2, "body", mirror=True)
    k.add("neck", tube([(0, 0.0, 0.8), (0, -0.01, 0.9)], [0.05, 0.046]), WHITE2, "head")
    # the trousers: dark rose, a broad white stripe down the outside of each leg
    k.add("hips", ell((0, 0.004, 0.52), (0.091, 0.076, 0.062)), TROUSER, "body")
    LEG = [(0.047, 0.002, 0.5), (0.063, -0.006, 0.38), (0.072, 0.0, 0.25), (0.08, 0.006, 0.135), (0.083, 0.004, 0.088)]
    k.add("leg", tube(LEG, [0.052, 0.054, 0.046, 0.043, 0.051]), TROUSER, "leg{s}", mirror=True)
    cx = lambda z: np.interp(z, [0.088, 0.135, 0.25, 0.38, 0.5, 0.56], [0.083, 0.08, 0.072, 0.066, 0.058, 0.055])
    k.paint(lambda P: inside(cx(P[:, 2]) + 0.021 - np.abs(P[:, 0]), 0.008) * (P[:, 2] < 0.6) * (P[:, 2] > 0.06), WHITE, on=["leg", "hips"])
    k.paint(lambda P: inside(P[:, 2] - 0.6, 0.004), TROUSER, on=["trunk"])
    # the shoes: white spats, a curl of dark rose at each toe
    q = math.radians(24); f = np.array([math.sin(q), -math.cos(q), 0]); s = np.array([math.cos(q), math.sin(q), 0]); A = np.array([0.086, 0.0, 0.0]); up = np.array([0, 0, 1.0])
    k.add("spat", tube([A + (0, 0, 0.082), A + f * 0.03 + (0, 0, 0.05), A + f * 0.062 + (0, 0, 0.036)], [0.04, 0.042, 0.035]), WHITE, "leg{s}", mirror=True)
    k.add("shoe", outward(tube([A - f * 0.035 + up * 0.031, A + f * 0.03 + up * 0.04, A + f * 0.09 + up * 0.0375, A + f * 0.142 + up * 0.044, A + f * 0.175 + up * 0.083, A + f * 0.163 + up * 0.121, A + f * 0.135 + up * 0.122, A + f * 0.132 + up * 0.105],
                               [0.03, 0.041, 0.0375, 0.0285, 0.0205, 0.0155, 0.0125, 0.009], seg=16, per=5)), TROUSER, "leg{s}", fuse=False, mirror=True, surface="leather")
    k.add("heel", lathe(A - f * 0.034, up, [(0, 0), (0.03, 0), (0.033, 0.03), (0.03, 0.05), (0, 0.05)], seg=18), WINE, "leg{s}", fuse=False, mirror=True, surface="leather")
    for i, a in enumerate((-0.03, 0.0, 0.03)):                                          # the vamp's points up over the spat
        b = A + f * 0.088 + s * a + up * (0.058 - abs(a) * 0.45)
        k.add(f"vamp{i}", lick([b, b - f * 0.02 + up * 0.012, b - f * (0.044 - abs(a) * 0.4) + up * 0.02], [0.02, 0.017, 0.002], up, 0.45), TROUSER, "leg{s}", fuse=False, mirror=True, surface="leather")


# ---- the coat ---------------------------------------------------------------------------------------------------------------
FRONT = lambda z: np.interp(z, [0.545, 0.575, 0.61, 0.65, 0.69, 0.73, 0.77, 0.82], [96, 74, 50, 32, 24, 30, 28, 22])     # the angle its open edge stands at
BACKW = lambda z: np.interp(z, [0.545, 0.61, 0.7, 0.8], [36, 26, 34, 46])


def add_coat(k):
    st = dict(fuse=False, surface="cloth")
    lift = lambda z: 0.013 + 0.014 * np.clip(0.62 - z, 0, 1) / 0.07
    def panel(u, v, s):
        z = 0.822 - 0.277 * v; a = FRONT(z) + (180 - BACKW(z) - FRONT(z)) * u
        return TRUNK(a, z) + pug.outer(TRUNK, a, z) * lift(z)[..., None]
    k.add("coat", outward(sheet(lambda u, v: panel(u, v, 1), 15, 13, 0.017)), PINK, "body", mirror=True, **st)
    def white(u, v):
        z = 0.822 - 0.277 * v; a = 180 - BACKW(z) + 2 * BACKW(z) * u
        return TRUNK(a, z) + pug.outer(TRUNK, a, z) * lift(z)[..., None]
    k.add("coatback", outward(sheet(white, 11, 13, 0.017)), WHITE, "body", **st)
    z = np.linspace(0.822, 0.549, 15); L = TRUNK(FRONT(z), z) + pug.outer(TRUNK, FRONT(z), z) * lift(z)[:, None]
    k.add("coatedge", outward(tube(L, [0.0088] * 15, seg=8, per=2)), ROSE, "body", mirror=True, **st)
    # the waistcoat's two points, the white facings with a scroll on each, the cravat, two buttons
    k.add("vest", pug.plate(TRUNK, [(0.5, 0.775), (24, 0.775), (30, 0.69), (34, 0.63), (19, 0.583), (0.5, 0.628)], 0.007), VEST, "body", mirror=True, **st)
    face = [(16, 0.812), (34, 0.822), (57, 0.775), (46, 0.735), (29, 0.7), (24, 0.735)]
    k.add("facing", pug.plate(TRUNK, face, 0.029, bevel=0.92), WHITE, "body", mirror=True, **st)
    k.add("facingrim", pug.edge(TRUNK, face, 0.0068, 0.026, closed=True, per=3), PINK2, "body", mirror=True, **st)
    k.add("curl", pug.edge(TRUNK, [(35, 0.772), (31.5, 0.778), (31, 0.79), (37, 0.796), (43.5, 0.787), (43, 0.77), (37, 0.754), (33, 0.735), (30.5, 0.718)], 0.0058, 0.0315), PINK2, "body", mirror=True, **st)
    k.add("cravat", pug.plate(TRUNK, [(-17, 0.83), (17, 0.83), (17, 0.785), (8, 0.738), (0, 0.757), (-10, 0.728), (-18, 0.783)], 0.036, bevel=0.7), WHITE, "body", **st)
    k.add("knot", outward(ell((0, -0.094, 0.822), (0.025, 0.02, 0.018), sub=2)), WHITE2, "body", **st)
    n = pug.outer(TRUNK, 33, 0.678); p = TRUNK(33, 0.678)
    k.add("button", lathe(p + n * 0.02, n, [(0, 0), (0.0145, 0), (0.0145, 0.006), (0.009, 0.0105), (0, 0.0105)], seg=16), ROSE, "body", fuse=False, mirror=True, surface="plastic")
    n = pug.outer(TRUNK, 152, 0.61); p = TRUNK(152, 0.61)
    k.add("backbutton", lathe(p + n * 0.02, n, [(0, 0), (0.0135, 0), (0.0135, 0.006), (0.008, 0.0105), (0, 0.0105)], seg=16), ROSE, "body", fuse=False, mirror=True, surface="plastic")
    # the tails: from the waist back and down, parted behind, each drawn in to a curl
    C = spline([(0.064, 0.052, 0.575), (0.084, 0.108, 0.49), (0.112, 0.165, 0.405), (0.155, 0.215, 0.325), (0.212, 0.246, 0.275), (0.272, 0.254, 0.278), (0.304, 0.248, 0.325), (0.29, 0.244, 0.36)], n=41)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.array([unit(*(m - t * (m @ t))) for m, t in zip(np.linspace((0.45, 0.9, 0.25), (0.1, 1.0, 0.25), 41), T)])
    S = np.cross(N, T); S *= np.sign((S @ (1.0, 0.1, 0.4))[20])
    W = np.interp(np.linspace(0, 1, 41), [0, 0.15, 0.32, 0.5, 0.68, 0.82, 0.93, 1], [0.135, 0.158, 0.155, 0.13, 0.092, 0.058, 0.034, 0.012])
    def tail(d, w0, w1):
        def at(u, v):
            i = v * 40; g = lambda A: np.stack([np.interp(i, np.arange(41), A[:, c]) for c in range(3)], -1)
            w = np.interp(i, np.arange(41), W); q = w0 + (w1 - w0) * u
            wrap = np.clip(q, 0, 1) ** 2 * np.clip(1 - v * 2.2, 0, 1) * 0.095                # at the hip it comes round to the side
            return g(C) + g(S) * (q * w * 0.5)[..., None] + g(N) * (d - wrap - 0.03 * q * q * w / 0.15)[..., None]
        return at
    k.add("tailpink", outward(sheet(tail(0.0, 0.0, 1.0), 8, 33, 0.014)), PINK, "body", mirror=True, **st)
    k.add("tailwhite", outward(sheet(tail(0.0, -1.0, 0.0), 8, 33, 0.014)), WHITE, "body", mirror=True, **st)
    k.add("tailin", outward(sheet(tail(-0.0105, -0.97, 0.97), 11, 33, 0.011)), ROSE, "body", mirror=True, **st)
    for i, q in enumerate((-1.0, 1.0)):
        v = np.linspace(0, 1, 27); L = tail(-0.004, q, q)(np.zeros(27), v)
        k.add(f"tailrim{i}", outward(tube(L, [0.0078] * 24 + [0.0072, 0.0065, 0.005], seg=6, per=2)), PINK2, "body", mirror=True, **st)
    # a standing collar, wine within, open under the chin
    def collar(u, v, d=0.0, g=0.0):
        a = 36 + g + (324 - 36 - 2 * g) * u; q = np.radians(a); away = np.abs(np.abs(a - 180) / 144)
        r = 0.066 + d + (0.052 + 0.014 * away ** 4) * v ** 1.2
        return np.stack([r * 1.04 * np.sin(q), 0.006 - r * 0.92 * np.cos(q), 0.798 + (0.098 + 0.014 * away ** 3) * v], -1)
    k.add("collar", outward(sheet(collar, 41, 7, 0.013)), PINK, "body", **st)
    k.add("collarin", outward(sheet(lambda u, v: collar(u, v * 0.96, -0.01, 1.5), 41, 7, 0.009)), WINE, "body", **st)
    e = lambda n: np.linspace(0, 1, n)
    U, Z = np.concatenate([np.zeros(5), e(33)[1:-1], np.ones(5)]), np.concatenate([e(5), np.ones(31), e(5)[::-1]])
    k.add("collarrim", outward(tube(collar(U, Z), [0.0085] * len(U), seg=8, per=1)), PINK2, "body", **st)
    # epaulettes: a cushion, a rope round it, a fringe
    E = np.array([0.136, 0.0, 0.829])
    k.add("cushion", outward(ell(E, (0.057, 0.052, 0.021), rot=(0, 10, 0), sub=3)), PINK, "body", mirror=True, **st)
    R = [E + (0.058 * math.cos(t), 0.053 * math.sin(t), -0.004 - 0.0105 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    k.add("rope", loop(R, [0.0112, 0.0084] * 10, seg=8, per=2), PINK2, "body", mirror=True, **st)
    for i, t in enumerate(np.radians((-92, -62, -36, -12, 12, 36, 62, 92))):
        o = np.array([math.cos(t), math.sin(t), 0]); b = E + o * (0.055, 0.05, 0) + (0, 0, -0.012 - 0.0105 * math.cos(t)); w = 0.0145
        x = np.array([-o[1], o[0], 0])
        k.add(f"fringe{i}", hull([b + x * w * 0.75 * g + o * 0.008 * h for g in (1, -1) for h in (1, -1)] + [b + x * w * 1.05 * g + o * (0.021 + 0.008 * h) - (0, 0, 0.056 + 0.006 * (i % 2)) for g in (1, -1) for h in (1, -1)], merge=1), PINK2 if i % 2 else PINK, "body", mirror=True, **st)


# ---- the hands, and the pane ---------------------------------------------------------------------------------------------------
def hand(k, tag, bone, P, d, n, cuff, fingers, size=1.0):
    """A white glove afloat in its cuff: a palm at P, its fingers along d fanned about the palm's normal n, each (angle,
    length, curl toward n); cuff: the way the arm would come from."""
    P, d = np.array(P, float), unit(*d); n = np.array(n, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n); c = unit(*cuff)
    V, F = ell((0, 0, 0), (0.043 * size, 0.021 * size, 0.046 * size)); k.add(f"palm{tag}", outward((V @ np.stack([x, n, d]) + P, F)), WHITE, bone, surface="cloth")
    k.add(f"wrist{tag}", tube([P, P + c * 0.062 * size], [0.029 * size, 0.029 * size]), WHITE, bone, surface="cloth")
    for i, (a, L, curl) in enumerate(fingers):
        q = math.radians(a); e = d * math.cos(q) + x * math.sin(q)
        b = P + e * (0.03 if abs(a) < 60 else 0.022) * size; m = b + unit(*(e + n * curl * 0.35)) * L * 0.52; t = m + unit(*(e + n * curl)) * L * 0.48
        k.add(f"finger{tag}{i}", tube([b, m, t], [0.0168 * size, 0.0152 * size, 0.0125 * size]), WHITE, bone, surface="cloth")
        g = P + e * 0.012 - n * 0.0205 * size
        if abs(a) < 30:                                                                 # the three darts on a glove's back
            k.add(f"dart{tag}{i}", outward(tube([g, g + e * 0.022 * size - n * 0.001], [0.0032, 0.0032], seg=6, per=2)), PINK2, bone, fuse=False)
    O = P + c * 0.04 * size; r = size
    k.add(f"cuff{tag}", lathe(O, c, [(0, 0.012 * r), (0.046 * r, 0.006 * r), (0.053 * r, 0.0), (0.0575 * r, 0.006 * r), (0.066 * r, 0.05 * r), (0.066 * r, 0.082 * r), (0.059 * r, 0.09 * r), (0.054 * r, 0.082 * r), (0.054 * r, 0.05 * r), (0, 0.05 * r)], seg=32), PINK, bone, fuse=False, surface="cloth")
    k.add(f"cuffin{tag}", lathe(O, c, [(0, 0.046 * r), (0.0545 * r, 0.046 * r), (0.0545 * r, 0.054 * r), (0, 0.054 * r)], seg=28), WINE, bone, fuse=False)
    k.add(f"cuffrim{tag}", loop(ring(O + c * 0.007 * r, c, 0.0565 * r), 0.0072, seg=8, per=1), ROSE, bone, fuse=False, surface="cloth")


def ring(c, d, r, n=28):
    d = unit(*d); a = unit(*np.cross(d, (0.3, 0.2, 1.0))); b = np.cross(d, a)
    return [c + (a * math.cos(t) + b * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


PC, PX, PZ = np.array([-0.19, -0.262, 0.712]), unit(0.955, 0.297, -0.035), unit(0.035, 0.0, 1.0)       # the pane: its middle, its right and its up
PW, PH = 0.198, 0.122


def add_pane(k):
    n = np.cross(PX, PZ); n = n if n[1] < 0 else -n
    at = lambda a, b, h=0.0: PC + PX * a * PW + PZ * b * PH + n * h
    st = dict(fuse=False)
    # a paler heart, a little proud of the rest (the glow pales both again)
    for i, (q, c) in enumerate(((0.0, LIGHT), (0.026, "#78D6EB"))):
        k.add(f"pane{i}", slab([(-PW + q, -PH + q), (PW - q, -PH + q), (PW - q, PH - q), (-PW + q, PH - q)], PC, PX, PZ, 0.012 + 0.004 * i), c, "body", glow=c, **st)
    for i, (a, b) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))):
        k.add(f"paneedge{i}", outward(tube([at(*a), at(*b)], [0.0068, 0.0068], seg=8, per=2)), EDGE, "body", glow=EDGE, **st)
    # two bars of gleam across it, on both faces
    for i, (x, w) in enumerate(((-0.4, 0.05), (-0.1, 0.02))):
        P = lambda q, y, h: PC + PX * (q + y * 0.62) + PZ * y + n * h
        x *= PW; y = PH * 0.8
        k.add(f"gleam{i}", hull([P(x + g * w * 0.5, z, h) for g in (1, -1) for z in (y, -y) for h in (0.0125, -0.0125)], merge=1), GLEAM, "body", glow=GLEAM, **st)


# ---- the head -------------------------------------------------------------------------------------------------------------------
def add_head(k):
    def heart(V):
        V = V.copy(); t = np.clip(-V[:, 2], 0, 1)
        V[:, 0] *= 1 - 0.4 * t ** 1.5; V[:, 1] *= 1 - 0.12 * t
        return V
    k.add("face", ell(H, HR, deform=heart), WHITE, "head", surface="skin")
    k.add("hairback", ell(H + (0, 0.032, 0.022), (0.107, 0.082, 0.092)), HAIR, "head")
    # the hairline: white before it, the hair behind
    line = lambda P: P[:, 1] - (H[1] - 0.012 + 0.03 * np.clip((H[2] + 0.02 - P[:, 2]) / 0.05, 0, 1))
    k.paint(lambda P: inside(line(P), 0.004) * (P[:, 2] > 0.85), WHITE, on=["hairback", "face"])
    # its forebear's two tufts: wings of hair, swept out and up from under the brim, a lesser one below
    for i, (pts, r, c) in enumerate((([(0.075, 0.005, 1.0), (0.135, 0.008, 0.98), (0.19, 0.012, 1.0), (0.24, 0.016, 1.07)], [0.052, 0.056, 0.038, 0.002], HAIR), ([(0.08, 0.016, 0.965), (0.128, 0.018, 0.947), (0.168, 0.018, 0.945), (0.197, 0.018, 0.968)], [0.036, 0.035, 0.024, 0.002], HAIR2),
                                     ([(0.085, 0.045, 0.985), (0.13, 0.05, 0.975), (0.165, 0.052, 0.99), (0.19, 0.052, 1.025)], [0.044, 0.044, 0.03, 0.002], HAIR2))):
        k.add(f"wing{i}", lick([np.array(p) for p in pts], r, (0.12, -1, 0.1), 0.62), c, "head", fuse=False, mirror=True, surface="hair")
    # the paint: a shade over each eye, a dart above and below it, a heart on each cheek, the nose, the lips, the smile
    for s in (1, -1):
        on = lambda x, z, l=0.0: on_ell(H, HR, (x * s / HR[0], -math.sqrt(max(1 - (x / HR[0]) ** 2 - (z / HR[2]) ** 2, 0.05)), z / HR[2]), lift=l)
        fl = lambda P: polygon([(s * u, v) for u, v in P])
        p, n = on(0.043, 0.036)
        k.decal(p, n, (0.048, 0.052), PAINT, eps=0.003, rings=8, segs=48, outline=fl([(-0.72, -1.0), (-0.95, 0.0), (-0.5, 0.75), (0.15, 1.0), (0.75, 0.62), (1.0, -0.1), (0.9, -0.55), (0.2, -0.8)]))
        p, n = on(0.047, 0.062)
        k.decal(p, n, (0.012, 0.022), LIPS, eps=0.0048, rings=5, segs=36, outline=fl([(-1, -0.8), (0.1, 1.0), (1, -0.8)]))
        p, n = on(0.047, -0.0345)
        k.decal(p, n, (0.0125, 0.0165), LIPS, eps=0.0045, rings=5, segs=36, outline=fl([(-1, 0.75), (0.0, -1.0), (1, 0.75)]))
        p = on(0.079, -0.038)[0]                                                       # (cast forward, clear of the glove beside it)
        k.decal(p, unit(0.5 * s, -1, 0), (0.0205, 0.024), PAINT, eps=0.004, rings=6, segs=48, outline=fl([(0.0, 0.5), (0.45, 0.95), (0.95, 0.55), (0.75, -0.2), (0.0, -1.0), (-0.75, -0.2), (-0.95, 0.55), (-0.45, 0.95)]))
        q = [on(x, z, 0.001)[0] for x, z in ((0.012, -0.0665), (0.03, -0.064), (0.047, -0.053), (0.058, -0.0395))]
        k.add(f"smile{s}", outward(tube([p + (0, 0.004, 0) for p in q], [0.0032, 0.0036, 0.0034, 0.002], seg=7, per=3)), INK, "head", fuse=False, surface="skin")
    k.add("nose", outward(ell(H + (0, -0.101, -0.026), (0.0165, 0.0165, 0.0145), sub=3)), PAINT, "head", fuse=False, surface="skin")
    p, n = on_ell(H, HR, (0, -0.82, -0.56))
    k.decal(p, n, (0.024, 0.0135), LIPS, eps=0.0045, rings=7, segs=52, outline=polygon([(-1, 0.25), (-0.45, 0.85), (0, 0.5), (0.45, 0.85), (1, 0.25), (0.55, -0.75), (0, -1.0), (-0.55, -0.75)]))


def add_hat(k):
    """A tall hat, waisted, tipped a little back: panels of pink and white that lean round it, a wine band, a brim curled up
    at its sides."""
    O, d = H + (0, 0.004, 0.078), unit(0.0, 0.05, 1)
    a = np.array([1.0, 0, 0]); b = np.cross(d, a); HT = 0.256
    rad = lambda t: 0.0805 + 0.0135 * np.clip(0.3 - t, 0, 1) + 0.034 * np.clip(t - 0.22, 0, 1) ** 1.35 / 0.78 ** 1.35
    def wall(q, t, l=0.0):
        r = rad(t) + l
        return O + a * (r * np.sin(q))[..., None] - b * (r * np.cos(q))[..., None] + d * (t * HT)[..., None]
    n = 6
    for i in range(n):                                                                   # each panel narrow at the band and broad above, or the other way
        def at(u, v, i=i):
            w = 0.27 * np.sin(np.pi * 0.5 * v) * (1 if i % 2 == 0 else -1)
            lo, hi = 2 * math.pi * (i / n) - w - 0.5, 2 * math.pi * ((i + 1) / n) + w - 0.5
            return wall(lo + (hi - lo) * u, 0.18 + 0.82 * v)
        k.add(f"hatpanel{i}", outward(sheet(at, 9, 9, 0.013)), PINK if i % 2 == 0 else WHITE, "head", fuse=False, surface="cloth")
    k.add("hatlid", lathe(O, d, [(0, 0.95 * HT), (rad(1.0) - 0.004, 0.95 * HT), (rad(1.0) + 0.003, 0.985 * HT), (rad(1.0) - 0.004, 1.006 * HT), (0, 1.02 * HT)], seg=40), PINK, "head", fuse=False, surface="cloth")
    k.add("hatcore", lathe(O, d, [(0, 0), (0.079, 0), (0.077, 0.25 * HT), (0.1, 0.96 * HT), (0, 0.96 * HT)], seg=30), PINK2, "head", fuse=False, surface="cloth")
    k.add("hatband", lathe(O, d, [(0, 0.02), (0.0925, 0.02), (0.0935, 0.03), (0.0895, 0.078), (0.087, 0.084), (0, 0.084)], seg=44), WINE, "head", fuse=False, surface="cloth")
    def brim(u, v):
        q = 2 * math.pi * u; r = 0.08 + 0.066 * v
        lift = 0.045 * np.abs(np.sin(q)) ** 2.2 * v ** 1.6 - 0.012 * np.cos(q) ** 2 * v
        return O + np.stack([r * 1.04 * np.sin(q), -r * 0.98 * np.cos(q), 0.018 + lift], -1)
    k.add("brim", outward(sheet(brim, 57, 7, 0.013)), WHITE, "head", fuse=False, surface="cloth")
    k.add("brimunder", outward(sheet(lambda u, v: brim(u, v) - (0, 0, 0.0095), 57, 7, 0.008)), PINK, "head", fuse=False, surface="cloth")
    t = np.linspace(0, 1, 44, endpoint=False)
    k.add("brimrim", loop(brim(t, np.ones(44)) - (0, 0, 0.003), 0.0098, seg=8, per=1), PINK, "head", fuse=False, surface="cloth")


# ---- the eyes: its forebear's round ones, wide open, a lash at the outer corner ---------------------------------------------------
ROUND = [(-1.0, -0.2), (-0.8, 0.45), (-0.3, 0.88), (0.25, 0.95), (0.78, 0.6), (1.12, 0.22), (0.92, -0.3), (0.5, -0.72), (-0.1, -0.9), (-0.68, -0.7)]


ROUND = [tuple(p[:2]) for p in spline([(*p, 0) for p in ROUND], per=5, closed=True)]


def eye(u, v):
    c = np.tile(srgb("#FFFFFF"), (len(u), 1))
    c[np.hypot((u + 0.12) / 0.47, (v + 0.02) / 0.62) < 1] = srgb("#6B5566")
    c[np.hypot((u + 0.12) / 0.33, (v + 0.02) / 0.46) < 1] = srgb(INK)
    c[np.hypot((u - 0.06) / 0.17, (v - 0.24) / 0.2) < 1] = (1, 1, 1)
    return c


def mimestro(src, out):
    k = Kit(src, coat="cloth")
    add_trunk(k)
    add_coat(k)
    at = lambda a, b: PC + PX * a * PW + PZ * b * PH
    # the right glove hangs from the pane's upper corner, the left holds up the lower one across from it
    hand(k, "L", "armL", at(-0.9, 1.0) + (-0.01, -0.012, 0.052), (-0.42, -0.4, -0.85), (0.45, 0.6, -0.4), (0.42, 0.32, 0.6), [(-34, 0.085, 0.1), (-8, 0.096, 0.15), (16, 0.092, 0.3), (42, 0.08, 0.45), (92, 0.062, 0.5)])
    hand(k, "R", "armR", at(1.0, -0.92) + (0.052, -0.006, -0.014), (-0.86, -0.36, -0.3), (0.1, 0.25, 1), (0.74, 0.42, 0.3), [(-30, 0.085, 0.3), (-6, 0.095, 0.25), (18, 0.092, 0.15), (44, 0.08, 0.05), (-88, 0.064, 0.9)])
    add_pane(k)
    add_head(k)
    add_hat(k)
    k.build(voxel=0.0078, smooth=4, band=0.005, wband=0.025)
    n = unit(0.4, -0.91, 0.06)
    p = on_ell(H, HR, (0.43, -0.9, 0.085))[0]
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0025), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0385, 0.0365), ROUND, eye, PAINT, INK, rimwide=1.11, shut=1.0, line=0.17, rings=24, segs=72, lift=0.003))
    k.export(out)


if __name__ == "__main__":
    mimestro(*args())
