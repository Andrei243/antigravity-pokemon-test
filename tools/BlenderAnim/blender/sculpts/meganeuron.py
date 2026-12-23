# Meganeuron (No. 2469 of our own, grown from Yanmega) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/meganeuron.py -- <the export's Meganeuron.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2469-Meganeuron.jpg): Yanmega gone back to the coal forests: its flat
# green broken into plates of green rimmed in red over black, its visors two great crimson domes, a jaw with grey pincers,
# thorns down its back; three pairs of clear veined wings where there were two, the third small and upright between the
# others; and a tail as long again that hangs in one open curve and comes round under it to three long torn fins.
# It hovers. The tail hangs in a plane turned out to its right, so that both of the game's cameras see the curve broad.
# What a later lot may take: pane (an insect's clear wing with veins, a tinted root and a dark spot), segmented (a jointed
# body lofted in one piece with a colour for each place on it) and webfin (a torn web on rays, painted along its pleats).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, frames, srgb, inside, smoothstep, unit, spline, on_ell, loop, outward, sibling, args

gu = sibling("guillotyne")
Bird, lick, lay_eyes, steady = gu.Bird, gu.lick, gu.lay_eyes, gu.steady
ramp = sibling("glacirune").ramp
painted = sibling("dryadeon").painted
cutout = sibling("totemsight").cutout
Skin = sibling("raitenko").Skin
fang = sibling("anomalorex").fang

GREEN, GREEN_LT, GREEN_DK, RED, BLACK = "#56774A", "#789A62", "#3C5635", "#A03A35", "#282524"
GLASS, GLASS2, ROSY, VEIN, SPOT = "#DDE2DC", "#CBD6D8", "#A8736C", "#4A4744", "#231A1A"
WEB, WEB2, WEBRIB = "#A09A8C", "#6F7A60", "#4C6A42"
CLAW, EYE, EYE_DK, INK = "#8B8074", "#B3183F", "#5A1030", "#1A0C14"
CAM = unit(0.52, -0.85, 0.17)

H = np.array([0.0, -0.152, 0.49])
DOME, DR = np.array([0.0485, -0.168, 0.5]), np.array([0.0365, 0.041, 0.0435])


# ==== what others may take =====================================================================================================
def pane(b, name, bone, o, d, face, L, W, veins, root=ROSY, spot=(0.8, 0.93), glass=(GLASS2, GLASS), thick=0.0072, mirror=True):
    """A long clear wing from o along d, its face looking along face: a dark rim, pale glass that takes the root's colour
    near the body, dark veins (each a line of (along 0..1, across -1..1) places) and a dark spot on its leading edge."""
    o, d = np.array(o, float), unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); e = np.cross(n, d); e = e * np.sign(e[2] + 1e-6)
    t = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, 36)); w = W * np.interp(t, [0, 0.05, 0.2, 0.45, 0.7, 0.88, 0.96, 1], [0.2, 0.34, 0.62, 0.92, 1.0, 0.82, 0.5, 0.06]); up, dn = 0.62 * w, 1.1 * w
    up = np.minimum(up, W * np.interp(t, [0, 0.3, 0.9, 1], [0.25, 0.42, 0.5, 0.06]))
    O = lambda g, a0=0.0: [(L * (a0 + x * (1 - 2 * a0)), u * g) for x, u in zip(t, up)] + [(L * (a0 + x * (1 - 2 * a0)), -v * g) for x, v in list(zip(t, dn))[::-1][1:-1]]
    b.add(name, outward(slab(O(1.0), o, d, e, thick)), VEIN, bone, fuse=False, mirror=mirror, surface="skin")
    V, F = outward(slab(O(0.93, 0.01), o, d, e, thick * 1.4)); k = np.clip((V - o) @ d / L, 0, 1); h = (V - o) @ e / W
    C = ramp(k, [(0, root), (0.16, root), (0.34, glass[0]), (1, glass[1])]); C = np.clip(C + 0.05 * np.sin(9 * k + 5 * h)[:, None] * np.array([0.6, -0.4, 0.8]), 0, 1)
    b.add(name + "glass", (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="skin")
    at = lambda s, g: o + d * L * s + e * (np.interp(s, t, up if g > 0 else dn) * g)
    def rib(nm, q, r0, r1, th, col):
        P = spline([at(*x) for x in q], n=9); r = np.linspace(r0, r1, 9)[:, None]; T = np.gradient(P, axis=0); A = np.cross(n, T); A /= np.linalg.norm(A, axis=1, keepdims=True)
        V = np.concatenate([np.stack([p + a * g + n * th / 2, p - a * g + n * th / 2, p - a * g - n * th / 2, p + a * g - n * th / 2]) for p, a, g in zip(P, A, r)])
        F = [[j * 4 + c, j * 4 + (c + 1) % 4, j * 4 + 4 + (c + 1) % 4, j * 4 + 4 + c] for j in range(8) for c in range(4)] + [[3, 2, 1, 0], [32, 33, 34, 35]]
        b.add(name + nm, outward((V, F)), col, bone, fuse=False, mirror=mirror, surface="skin")
    rib("lead", [(0.0, 0.0), (0.1, 0.7), (0.45, 0.93), (0.8, 0.95), (0.97, 0.85)], 0.0046, 0.0018, thick * 1.7, "#3C4634")
    rib("spot", [(spot[0], 0.72), ((spot[0] + spot[1]) / 2, 0.76), (spot[1], 0.7)], W * 0.12, W * 0.09, thick * 2.7, SPOT)
    for i, q in enumerate(veins):
        rib(f"vein{i}", q, 0.0021, 0.0013, thick * 2.0, VEIN)


def segmented(b, name, P, R, count, bone, colour, face, flare=0.1, per=12, na=48):
    """A jointed body in one piece along P: count rings that each swell to their hinder edge and step in again; colour(ring
    and place in it as one number, degrees round from the side face looks to) gives N x 3 linear colours."""
    n = count * per + 1; L = spline(P, n=n); T, A, B = frames(L, face=face); q = np.linspace(0, count, n); f = q % 1.0; f[-1] = 1.0
    r = np.interp(q / count, np.linspace(0, 1, len(R)), R) * (1 - flare * 0.55 + flare * np.where(f < 0.06, 0.0, f) ** 0.8); a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    V = (L[:, None] + (B[:, None] * np.cos(a)[None, :, None] + A[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]).reshape(-1, 3)
    F = [[i * na + j, i * na + (j + 1) % na, i * na + na + (j + 1) % na, i * na + na + j] for i in range(n - 1) for j in range(na)] + [list(range(na))[::-1], [(n - 1) * na + j for j in range(na)]]
    b.add(name, outward((V, F)), None, bone, tint=np.clip(colour(np.repeat(q, na), np.tile(np.degrees(a), n)), 0, 1), fuse=False, surface="shell")
    return L, T, B, r


def webfin(b, name, bone, rays, cut=0.3, rib=0.0075, thick=0.0095, web=(GREEN, WEB2, WEB), line=GREEN_DK, n=8, mirror=False):
    """A torn fin: a web hung on long rays that run on past it, bitten back between them, fine dark pleats along it."""
    R = [spline(r, n=21) for r in rays]; m = len(R)
    def at(u, v):
        x = np.clip(v, 0, 1) * (m - 1); i = np.minimum(x.astype(int), m - 2); g = x - i
        q = np.clip(u * (0.9 - cut * np.sin(np.pi * g) ** 0.7 - 0.05 * np.abs(np.sin(3 * np.pi * g))), 0, 1) * 20
        C = np.stack([np.stack([np.interp(q, np.arange(21), r[:, c]) for c in range(3)], -1) for r in R])
        a = np.take_along_axis(C, i[None, ..., None], 0)[0]; c = np.take_along_axis(C, i[None, ..., None] + 1, 0)[0]
        return a + (c - a) * g[..., None]
    def tone(u, v):
        x = v * (m - 1) % 1.0; C = ramp(u, [(0, web[0]), (0.3, web[1]), (0.75, web[2]), (1, web[2])]); p = np.abs(np.sin(4 * np.pi * x)) < 0.16
        C[p & (u < 0.94)] = C[p & (u < 0.94)] * 0.45 + srgb(line) * 0.4; return C
    painted(b, name, lambda u, v: at(0.02 + 0.98 * u, 0.002 + 0.996 * v), 12, n * 2 * (m - 1) + 1, thick, tone, tone, bone, mirror=mirror)
    for j, r in enumerate(R):
        b.add(f"{name}rib{j}", outward(tube(r[::2], np.interp(np.linspace(0, 1, 11), [0, 0.6, 1], [rib, rib * 0.75, 0.0012]), seg=7, per=1)), WEBRIB, bone, fuse=False, mirror=mirror, surface="skin")


# ==== the body =================================================================================================================
def blot(u, v, ru, rv, turn=0.0, seed=0, n=22, wild=0.13):
    """A plate's outline round (u, v): an uneven oval, turned by degrees."""
    rs = np.random.RandomState(seed); a = np.linspace(0, 2 * math.pi, n, endpoint=False); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    p1, p2 = rs.uniform(0, 6.3, 2); g = 1 + wild * np.sin(2 * a + p1) + wild * 0.7 * np.sin(3 * a + p2); x, y = ru * g * np.cos(a), rv * g * np.sin(a)
    return np.stack([u + x * c - y * s, v + x * s + y * c], 1)


def add_thorax(b):
    b.add("thorax", ell((0, -0.05, 0.503), (0.074, 0.088, 0.066)), BLACK, "body")
    b.add("shoulders", ell((0, -0.055, 0.53), (0.06, 0.07, 0.05)), BLACK, "body")
    b.add("waist", ell((0, 0.03, 0.502), (0.046, 0.055, 0.045)), BLACK, "body")
    b.add("nape", tube([(0, -0.1, 0.5), (0, -0.14, 0.492)], [0.045, 0.04]), GREEN_DK, "body")
    skin = Skin(b.skin(0.0055)); at = skin.trunk(z=0.505, r=0.07)
    # plates: (round from the spine, along, half round, half along, turn, seed)
    P = [(0.0, -0.098, 0.028, 0.02, 0, 1), (0.043, -0.088, 0.02, 0.03, 18, 2), (0.0, -0.046, 0.023, 0.026, 0, 3), (0.05, -0.03, 0.024, 0.024, -24, 4), (0.093, -0.082, 0.026, 0.019, 28, 5), (0.098, -0.035, 0.026, 0.0195, 20, 6),
         (0.0, 0.01, 0.022, 0.021, 0, 7), (0.052, 0.018, 0.027, 0.0165, 14, 8), (0.1, 0.012, 0.022, 0.0165, 16, 9), (0.14, -0.06, 0.018, 0.022, 10, 10), (0.138, -0.012, 0.0165, 0.018, 8, 11), (0.03, 0.052, 0.026, 0.0125, 0, 12), (0.085, 0.052, 0.024, 0.0125, 6, 13)]
    for i, (u, v, ru, rv, turn, sd) in enumerate(P):
        for tag, g, lift, c in (("r", 1.12, 0.0022, RED), ("g", 0.84, 0.0052, GREEN)):
            V, F = cutout(at, blot(u + (0.0035 if tag == "g" and u else 0), v - (0.003 if tag == "g" else 0), ru * g, rv * g, turn, sd), lift, sunk=0.007, fine=0.011)
            C = np.tile(srgb(c), (len(V), 1)) * (0.94 + 1.5 * np.clip(V[:, 2] - 0.5, -0.05, 0.06))[:, None]
            b.add(f"plate{i}{tag}", (V, F), None, "body", tint=np.clip(C, 0, 1), fuse=False, mirror=u > 0, surface="shell")
    # the thorns of its back
    for i, (y, z, L, r) in enumerate(((-0.112, 0.557, 0.034, 0.012), (-0.077, 0.571, 0.046, 0.0145), (-0.035, 0.571, 0.05, 0.015), (0.01, 0.553, 0.04, 0.0135))):
        fang(b, f"thorn{i}", (0, y, z), (0, 0.6, 1), L, r, GREEN_DK, "body", side=(0, 1, 0), hook=0.28)
    for i, (y, z, x) in enumerate(((-0.095, 0.548, 0.034), (0.0, 0.545, 0.034))):
        fang(b, f"sidethorn{i}", (x, y, z), (0.45, 0.5, 1), 0.026, 0.0105, GREEN_DK, "body", side=(0, 1, 0), hook=0.28, mirror=True)
    for i, (x, y, z, r) in enumerate(((0.047, -0.07, 0.55, 0.018), (0.05, -0.022, 0.545, 0.0175), (0.032, -0.046, 0.562, 0.014))):
        b.add(f"hinge{i}", outward(ell((x, y, z), (r, r * 1.1, r * 0.8), sub=2)), "#7E3A33", "body", fuse=False, mirror=True, surface="shell")


TB = unit(0.64, 0.77, 0)
TAIL = [(-0.03, 0.0, 0.503), (0.052, 0.0, 0.478), (0.105, 0.0, 0.43), (0.142, 0.0, 0.36), (0.147, 0.0, 0.288), (0.122, 0.0, 0.226), (0.072, 0.0, 0.186), (0.012, 0.0, 0.172), (-0.022, 0.0, 0.176)]


def tail_at(a, z, o=0.0):
    return np.array([0, 0.04, z]) + TB * a + np.cross(TB, (0, 0, 1.0)) * o


def add_tail(b):
    P = [tail_at(a, z) for a, _, z in TAIL]
    g, l, d, r, k = (srgb(c) for c in (GREEN, GREEN_LT, GREEN_DK, RED, BLACK))
    def colour(q, a):
        f, s = q % 1.0, np.floor(q); x = np.abs((a + 180) % 360 - 180)                       # x: 0 along its inner side, 180 along its back
        C = np.tile(g, (len(q), 1)); C[(f > 0.1) & (f < 0.34)] = l * 0.6 + g * 0.4
        def lay(m, c):
            C[:] = C * (1 - m[:, None]) + c * m[:, None]
        mid = 92 + 16 * np.sin(2.3 * s)                                                          # a red tongue on each flank, and a red saddle over the back
        lay(smoothstep(1.12, 0.88, np.hypot((f - 0.6) / (0.3 + 0.04 * np.sin(1.7 * s)), (x - mid) / 46)), r)
        lay(smoothstep(1.15, 0.85, np.hypot((f - 0.72) / 0.36, (x - 180) / 30)), r)
        lay(smoothstep(0.62, 0.7, f + 0.07 * np.cos(np.radians(a) * 4 + s)) + (f < 0.05), k)
        lay(smoothstep(8, 5, 180 - x), k)
        return C
    L, T, B, R = segmented(b, "tail", P, [0.055, 0.053, 0.046, 0.039, 0.034, 0.0305, 0.0275, 0.024, 0.021], 12, "tail", colour, None, flare=0.17)
    cen = tail_at(0.03, 0.33)
    for i, j in enumerate((10, 18, 26, 34)):
        out = L[j] - cen; out = unit(*(out - T[j] * (out @ T[j]))); fang(b, f"tailthorn{i}", L[j] + out * R[j] * 0.85, out + T[j] * 0.7, 0.032 - 0.004 * i, 0.011 - 0.001 * i, GREEN_DK, "tail", side=T[j], hook=0.2)
    # the cuff at its end, and the three fins that open from it, broad to both cameras
    e, t = L[-1], T[-1]
    b.add("cuff", outward(tube([e - t * 0.012, e + t * 0.006, e + t * 0.022], [0.0215, 0.0265, 0.0185], seg=14, per=3)), GREEN_DK, "tail", fuse=False, surface="shell")
    for i, (o_, dz) in enumerate(((1, 0.8), (-1, 0.8), (1, -0.9), (-1, -0.9))):
        fang(b, f"cuffspur{i}", e + t * 0.004 + np.array([0, 0, 0.014 * dz]) + np.cross(TB, (0, 0, 1.0)) * 0.014 * o_, np.cross(TB, (0, 0, 1.0)) * o_ * 0.5 + np.array([0, 0, dz]) + t * 0.5, 0.026, 0.009, RED if i < 2 else GREEN, "tail", side=t, hook=0.2)
    f = -TB; z = np.array([0, 0, 1.0]); c = e + t * 0.014; o = np.cross(TB, z)
    def ray(ang, L_, bend, off=0.0):
        q = math.radians(ang); d = f * math.cos(q) + z * math.sin(q); m = -f * math.sin(q) + z * math.cos(q)
        return [c + d * 0.006 + o * off * 0.3, c + d * L_ * 0.34 + m * L_ * bend * 0.75 + o * off, c + d * L_ * 0.68 + m * L_ * bend + o * off, c + d * L_ - m * L_ * bend * 0.1 + o * off]
    webfin(b, "finA", "tail", [ray(76, 0.12, 0.1), ray(55, 0.185, 0.12), ray(36, 0.225, 0.13), ray(21, 0.235, 0.12)], cut=0.3)
    webfin(b, "finB", "tail", [ray(27, 0.11, 0.05, 0.012), ray(9, 0.2, 0.1, 0.012), ray(-5, 0.175, 0.0, 0.012)], cut=0.26)
    webfin(b, "finC", "tail", [ray(-9, 0.12, -0.02, -0.01), ray(-25, 0.185, -0.08, -0.01), ray(-44, 0.13, -0.1, -0.01)], cut=0.28)


BROAD = (((0.05, 0.3), (0.4, 0.55), (0.78, 0.6), (0.96, 0.4)), ((0.05, 0.05), (0.35, 0.2), (0.7, 0.1), (0.95, -0.25)), ((0.06, -0.15), (0.3, -0.12), (0.6, -0.36), (0.84, -0.85)), ((0.07, -0.3), (0.26, -0.45), (0.5, -0.62), (0.62, -0.93)), ((0.08, -0.45), (0.2, -0.7), (0.34, -0.93)),
         ((0.46, 0.52), (0.48, -0.25)), ((0.62, 0.56), (0.66, -0.42)), ((0.8, 0.55), (0.8, -0.55)), ((0.34, 0.2), (0.36, -0.5)), ((0.5, -0.05), (0.72, -0.35), (0.92, -0.55)), ((0.38, 0.92), (0.4, 0.5)), ((0.24, 0.1), (0.25, -0.42)))
SMALL = (((0.06, 0.2), (0.45, 0.45), (0.92, 0.3)), ((0.06, 0.0), (0.45, 0.0), (0.9, -0.4)), ((0.08, -0.25), (0.34, -0.5), (0.58, -0.92)), ((0.5, 0.42), (0.54, -0.6)), ((0.72, 0.4), (0.74, -0.55)), ((0.3, 0.3), (0.32, -0.42)))


def add_wings(b):
    pane(b, "fore", "wing{s}", (0.045, -0.068, 0.555), (0.83, 0.12, 0.54), (0.16, -1.0, 0.1), 0.405, 0.055, BROAD)
    pane(b, "hind", "wing2{s}", (0.05, -0.016, 0.545), (0.91, 0.32, 0.24), (0.1, -0.86, 0.5), 0.34, 0.052, BROAD)
    pane(b, "third", "wing3{s}", (0.03, -0.044, 0.566), (0.4, 0.5, 0.9), (0.5, -0.86, 0.2), 0.185, 0.036, SMALL)


def add_legs(b):
    """Six thorny legs, hung bent under it as a hunter's basket."""
    for nm, bone, P in (("a", "leg{s}", [(0.03, -0.105, 0.452), (0.076, -0.142, 0.424), (0.082, -0.158, 0.368), (0.07, -0.188, 0.334)]), ("b", "hind{s}", [(0.036, -0.062, 0.444), (0.094, -0.066, 0.41), (0.1, -0.052, 0.342), (0.09, -0.078, 0.3)]),
                        ("c", "hind{s}", [(0.034, -0.012, 0.448), (0.09, 0.022, 0.42), (0.098, 0.06, 0.352), (0.09, 0.05, 0.302)])):
        P = [np.array(p) for p in P]; g = 1.0 if nm == "a" else 1.12
        b.add(f"hip{nm}", outward(ell(P[0] + (0.004, 0, 0.004), (0.018, 0.02, 0.018), sub=2)), GREEN_DK, bone, fuse=False, mirror=True, surface="shell")
        b.add(f"femur{nm}", outward(tube([P[0], (P[0] + P[1]) / 2 + (0, 0, 0.007), P[1]], [0.0115 * g, 0.0135 * g, 0.0105 * g], seg=9, per=4)), GREEN, bone, fuse=False, mirror=True, surface="shell")
        b.add(f"tibia{nm}", outward(tube([P[1] + (0, 0, 0.004), (P[1] + P[2]) / 2, P[2]], [0.0115 * g, 0.01 * g, 0.0085 * g], seg=9, per=4)), GREEN, bone, fuse=False, mirror=True, surface="shell")
        b.add(f"foot{nm}", outward(tube([P[2], (P[2] + P[3]) / 2 + (0.002, 0, 0), P[3]], [0.0092 * g, 0.0085 * g, 0.007 * g], seg=8, per=3)), GREEN_DK, bone, fuse=False, mirror=True, surface="shell")
        w = unit(*(P[2] - P[1])); back = np.array([0.25, 1.0, 0.0]); back = unit(*(back - w * (back @ w)))
        for i, t in enumerate((0.25, 0.55, 0.85)):
            fang(b, f"barb{nm}{i}", P[1] + (P[2] - P[1]) * t + back * 0.007, back + w * 0.6, 0.018, 0.0055, GREEN_DK, bone, side=w, hook=0.1, mirror=True, n=5)
        e = unit(*(P[3] - P[2]))
        for i, s in enumerate((1, -1)):
            fang(b, f"claw{nm}{i}", P[3] - e * 0.002 + (0.004 * s, 0, 0), e + np.array([0.35 * s, -0.15, 0]), 0.026, 0.0066, CLAW, bone, side=(0, 0.6, -0.8), hook=0.45, mirror=True, n=5)


# ==== the head =================================================================================================================
def add_head(b):
    k = b.k
    k.add("skull", ell(H + (0, 0.012, 0.004), (0.05, 0.042, 0.045)), GREEN_DK, "head")
    k.add("dome", ell(DOME, DR), "#2E3A28", "head", mirror=True)
    k.add("front", ell((0, -0.192, 0.493), (0.0245, 0.026, 0.037)), GREEN, "head")
    k.add("muzzle", ell((0, -0.2, 0.468), (0.029, 0.028, 0.0215)), GREEN, "head")
    k.add("jaw", ell((0, -0.186, 0.443), (0.026, 0.026, 0.019)), GREEN_DK, "head")
    # the face's plates, one over the next, a seam down them
    for i, (z, w, h, y, c) in enumerate(((0.497, 0.0235, 0.0175, -0.2095, GREEN), (0.472, 0.0275, 0.0165, -0.2185, GREEN))):
        b.add(f"faceplate{i}", outward(ell((0, y, z), (w, 0.013, h), rot=(-8 + 14 * i, 0, 0), sub=3)), c if i else GREEN_LT, "head", fuse=False, surface="shell")
    b.add("brow", outward(tube([(-0.026, -0.2, 0.516), (0, -0.21, 0.521), (0.026, -0.2, 0.516)], [0.006, 0.0095, 0.006], seg=8, per=4)), GREEN_DK, "head", fuse=False, surface="shell")
    b.add("maw", outward(ell((0, -0.2135, 0.4485), (0.0215, 0.0105, 0.0085), sub=3)), "#3A1518", "head", fuse=False)
    for i, x in enumerate((-0.0145, -0.005, 0.005, 0.0145)):
        fang(b, f"tooth{i}", (x, -0.2235 + 0.3 * abs(x), 0.4565), (0, 0, -1), 0.0125, 0.0042, "#CFC6A6", "head", hook=0.0, n=5)
    # the pincers at its mouth, bone grey, and the feelers
    b.add("pincer", lick([(0.031, -0.182, 0.458), (0.043, -0.204, 0.443), (0.041, -0.222, 0.422), (0.022, -0.23, 0.408)], [0.0125, 0.0125, 0.0092, 0.0012], (0.4, -0.7, 0.5), 0.85), CLAW, "head", fuse=False, mirror=True, surface="shell")
    F = [(0.013, -0.195, 0.522), (0.023, -0.206, 0.55), (0.033, -0.2, 0.582), (0.039, -0.182, 0.61)]
    b.add("feeler", outward(tube(F, [0.0068, 0.0062, 0.0048, 0.0012], seg=8, per=5)), GREEN_DK, "head", fuse=False, mirror=True, surface="shell")
    for i, t in enumerate((12, 22)):
        p = spline(F, n=31)[t]; fang(b, f"feelerbarb{i}", p, (0.9, -0.2, 0.6), 0.014, 0.0045, GREEN_DK, "head", hook=0.1, mirror=True, n=5)
    # the ring of green that holds each eye
    d = unit(0.7, -0.68, 0.06); c = DOME - d * 0.007
    x = unit(*np.cross((0, 0, 1.0), d)); y = np.cross(d, x); P = [c + (x * math.cos(a) * 0.0395 + y * math.sin(a) * 0.043) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]

    b.add("socket", loop(P, 0.0045, seg=8, per=2), "#26301F", "head", fuse=False, mirror=True, surface="shell")


def look(u, v):
    """A dome of a thousand lenses: hot crimson above, violet through its middle, sea blue at its foot, one broad light."""
    t = np.clip(0.5 - 0.5 * v + 0.12 * u, 0, 1); C = ramp(t, [(0, "#A81A42"), (0.32, "#C42046"), (0.55, "#7E1A4C"), (0.76, "#4A2A70"), (1, "#2C5C82")])
    q = np.hypot(u, v); C = C * (1 - 0.45 * smoothstep(0.72, 1.0, q))[:, None]
    dots = (np.sin(24 * u) * np.sin(24 * v) > 0.35) & (q < 0.8); C[dots] = np.clip(C[dots] * 1.35 + 0.02, 0, 1)
    g = smoothstep(1.0, 0.35, np.hypot((u + 0.25) / 0.3, (v - 0.42) / 0.26))[:, None]
    return np.clip(C * (1 - g) + srgb("#FFE3D8") * g, 0, 1)


def meganeuron(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_thorax(b)
    add_tail(b)
    add_wings(b)
    add_legs(b)
    add_head(b)
    b.build(voxel=0.0055, smooth=3, band=0.004, wband=0.03)
    sibling("ocellwing").ease_wings(k, 0.5)
    d = unit(0.7, -0.7, 0.08); p, n = on_ell(DOME, DR, d); E = [(steady(k, p * (s, 1, 1), d * (s, 1, 1), reach=0.002), d * (s, 1, 1)) for s in (1, -1)]
    OVAL = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0345, 0.0385), OVAL, look, "#7E1A3C", INK, rimwide=1.05, shut=1.0, line=0.16, rings=34, segs=110))
    k.export(out)


if __name__ == "__main__":
    meganeuron(*args())
