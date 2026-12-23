# Chromagnash (No. 2779 of our own, grown from Bruxish) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/chromagnash.py -- <the export's Chromagnash.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2779-Chromagnash.jpg): Bruxish grown to a brute: a great blunt head
# whose mouth hangs open on two rows of teeth, brows drawn out into horns over eyes that turn like a spiral, a crown of
# spines on its forehead, a pink body painted with navy scrolls edged in yellow and ringed spots, a lilac belly; and the
# sails: every fin grown tall and striped from its pink spine as a rainbow is, red first and violet last.
# Its places are the sheet's side view in pixels (X back, Z down), Q the size of one; the midline's fins are swung to +X
# from their roots, so that both of the game's cameras see a face. The joints: body (0, 0, 0.292), tail (0, 0.18, 0.292).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl, so, gu = sibling("glacirune"), sibling("somnarna"), sibling("gulpereel")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
eyes5 = sibling("pharaurum").eyes5

PINK, PINK_DK, PINK_LT, BELLY, NAVY, GOLD, VIOLET = "#D6448E", "#A82E74", "#EC6FAE", "#C39ABE", "#3D489E", "#F4CF48", "#9A46B4"
GUM, GUM_DK, TONGUE, TOOTH, TOOTH2, INK = "#8A2C52", "#4E1636", "#C2607A", "#EFE6D2", "#C4AE98", "#35102E"
BOW = ("#E5403A", "#F5832A", "#F7D838", "#52B648", "#3493D8", "#8842BC")
Q = 0.00108


def at2(X, Z):
    return (np.asarray(X, float) - 668) * Q, 0.292 + (432 - np.asarray(Z, float)) * Q


# ---- the body -----------------------------------------------------------------------------------------------------------
def add_body(b):
    rows = [(545, 352, 548, 0.076), (600, 344, 540, 0.086), (655, 344, 538, 0.084), (705, 356, 526, 0.071), (752, 383, 499, 0.053), (792, 399, 474, 0.037), (832, 402, 463, 0.033), (842, 408, 458, 0.03)]
    S = []
    for X, t, l, w in rows:
        y, z0 = at2(X, t); _, z1 = at2(X, l); S.append(((0, float(y), float(z0 + z1) / 2), (1, 0, 0), (0, 0, 1), w, float(z0 - z1) / 2))
    b.add("trunk", gu.loft(S, seg=28, per=4, n=2.15), PINK, "body")
    b.add("skull", ell((0, -0.115, 0.321), (0.083, 0.098, 0.083)), PINK, "body")
    b.add("snout", ell((0, -0.172, 0.297), (0.074, 0.069, 0.052)), PINK, "body")
    b.add("nose", ell((0, -0.205, 0.306), (0.045, 0.036, 0.032)), PINK, "body")
    b.add("jaw", ell((0, -0.137, 0.216), (0.078, 0.094, 0.05)), PINK, "body")
    b.add("cheek", ell((0.045, -0.085, 0.262), (0.048, 0.07, 0.07)), PINK, "body", mirror=True)
    b.add("socket", ell((0.05, -0.158, 0.312), (0.033, 0.036, 0.036)), PINK, "body", mirror=True)
    # the gape, cut right across the head from its corners forward
    c = [(-0.098, 0.232), (-0.14, 0.253), (-0.19, 0.2645), (-0.29, 0.268), (-0.29, 0.168), (-0.205, 0.199), (-0.15, 0.213)]
    from sculptkit import slab
    b.k.add("gape", slab(c, (0, 0, 0), (0, 1, 0), (0, 0, 1), 0.4), GUM, "body", carve=True)
    b.add("finball", ell((0.079, -0.054, 0.247), (0.02, 0.022, 0.02)), PINK_LT, "body", mirror=True); b.add("ventball", ell((0.06, -0.064, 0.203), (0.022, 0.024, 0.022)), PINK, "body", mirror=True)
    # the belly's lilac, along a line that rises toward the jaw's corner and runs out before the tail
    line = lambda y: np.interp(y, [-0.24, -0.15, -0.1, -0.05, 0.0, 0.06, 0.12, 0.17], [0.176, 0.182, 0.198, 0.212, 0.216, 0.226, 0.247, 0.25])
    b.paint(lambda P: inside(P[:, 2] - line(P[:, 1]) - 0.003 * np.sin(P[:, 1] * 130), 0.004), BELLY, on=["trunk", "jaw", "cheek"])
    b.paint(lambda P: 0.75 * smoothstep(0.34, 0.41, P[:, 2]), PINK_LT, on=["trunk", "skull"])
    deep = lambda P: smoothstep(-0.2, -0.13, P[:, 1]) * inside(np.abs(P[:, 0]) - 0.055, 0.02) * inside(np.abs(P[:, 2] - 0.234) - 0.034, 0.004) * inside(P[:, 1] + 0.1, 0.004)
    b.paint(lambda P: 0.8 * deep(P), GUM_DK)


def add_mouth(b, tree):
    """Lips, a tongue and two rows of teeth above and below, set along the edge the gape has cut."""
    def edge(a, z, y0=-0.12):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); h = tree.ray_cast(Vector(np.array([0, y0, z]) + d * 0.3), Vector(-d)); return np.array(h[0]) if h[0] is not None else None, d
    up_z = lambda y: np.interp(y, [-0.25, -0.19, -0.14, -0.1], [0.268, 0.2645, 0.253, 0.232]); lo_z = lambda y: np.interp(y, [-0.25, -0.205, -0.15, -0.098], [0.181, 0.199, 0.213, 0.232])
    for tag, f, up, A, L in (("up", up_z, 1, 92, 0.029), ("low", lo_z, -1, 88, 0.027)):
        rim = []
        for a in np.linspace(-A, A, 27):
            z = f(-0.2)
            for _ in range(4):
                p, d = edge(a, z + 0.006 * up); z = float(f(p[1]))
            rim.append((p, d, z))
        P = np.array([[*(p[:2] - d[:2] * 0.004), z + 0.0055 * up] for p, d, z in rim]); b.add("lip" + tag, tube(P, [0.0075] + [0.0105] * 25 + [0.0075], seg=10, per=2), PINK, "body")
        for row, (inset, n, s, col) in enumerate(((0.009, 13, 1.0, TOOTH), (0.022, 12, 1.0, TOOTH2))):
            for i, a in enumerate(np.linspace(-A * 0.86, A * 0.86, n)):
                k = np.interp(a, np.linspace(-A, A, 27), np.arange(27)); j = min(int(k), 25); g = k - j; p = rim[j][0] * (1 - g) + rim[j + 1][0] * g; z = rim[j][2] * (1 - g) + rim[j + 1][2] * g; q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); t = np.array([math.cos(q), math.sin(q), 0])
                l = L * s * (0.72 + 0.28 * math.sin(i * 2.6 + row + up)) * (1.22 if i in (n // 2 - 3, n // 2 + 3) and not row else 1) * np.interp(abs(a), [0, 55, 90], [1, 0.95, 0.55]); w = 0.0088 * (0.9 + 0.2 * math.sin(i * 1.9)); o = np.array([*(p[:2] - d[:2] * inset), z + 0.004 * up])
                tip = o - np.array([0, 0, up]) * l + d * 0.004; ring = [o + t * w * math.cos(x) + d * w * 0.8 * math.sin(x) for x in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
                b.add(f"tooth{tag}{row}{i}", hull(ring + [(r + tip) / 2 + (r - o) * 0.12 for r in ring] + [tip], merge=0), col, "body", fuse=False, surface="shell")
    b.add("tongue", outward(tube([(0, -0.11, 0.222), (0, -0.15, 0.222), (0, -0.185, 0.213), (0, -0.203, 0.207)], [0.026, 0.028, 0.023, 0.012], seg=14)), TONGUE, "body", fuse=False, surface="skin")


# ---- the sails ----------------------------------------------------------------------------------------------------------
def sail(b, name, bone, root, tips, bow, colours, turn, lean, spines=(0,), bite=0.1, thick=0.0095, spine=0.011, side=0, lift=(0, 0, 0), n=11, base=None):
    """
    A fin striped across from spine to spine: root and tips are lines of pixels from its first edge to its last, bow how far
    (in shares of its length) its rays bend; each colour a band of rays, bitten back at the edge between them. Its rays leave
    the root turned toward +X (degrees), leaning outward by lean. side: 1 for a mirrored pair, base the pair's root in x.
    """
    R, E = spline([(*p, 0) for p in root], per=8)[:, :2], spline([(*p, 0) for p in tips], per=8)[:, :2]; m = len(colours); e = 0.004
    pick = lambda L, s: np.stack([np.interp(s, np.linspace(0, 1, len(L)), L[:, i]) for i in (0, 1)], -1)
    S = np.concatenate([(i + np.array([e, 0.17, 0.35, 0.5, 0.65, 0.83, 1 - e])) / m for i in range(m)]); f = np.tile([0, 0.17, 0.35, 0.5, 0.65, 0.83, 1], m); band = np.repeat(np.arange(m), 7); t = np.linspace(0, 1, n)
    A, B = pick(R, S), pick(E, S); D = B - A; N = np.stack([-D[:, 1], D[:, 0]], 1); T = t[None, :] * (1 - bite * np.sin(np.pi * f)[:, None] ** 0.8)
    X = A[:, None] + D[:, None] * T[..., None] + N[:, None] * (bow * np.sin(np.pi * T * 0.9))[..., None]; q = math.radians(turn); W = X - A[:, None]
    y0, z0 = at2(A[:, 0], A[:, 1]); d, h = W[..., 0] * Q, -W[..., 1] * Q; x0 = np.zeros(len(A)) if base is None else np.interp(S, np.linspace(0, 1, len(base)), base)
    cup = 0.35 * (d ** 2 + h ** 2)
    G = np.stack([x0[:, None] + d * math.sin(q) + np.abs(h) * lean + cup * 0, y0[:, None] + d * math.cos(q) + cup, z0[:, None] + h], -1) + np.array(lift)
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1); nr = np.cross(du, dv); nr /= np.linalg.norm(nr, axis=2, keepdims=True) + 1e-12
    for i in range(len(S)):                                                 # the seams between bands share one way out
        if i % 7 == 6 and i + 1 < len(S):
            v = nr[i] + nr[i + 1]; nr[i] = nr[i + 1] = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-12)
    th = thick / 2 * np.interp(t, [0, 0.7, 1], [1.25, 0.9, 0.55]); ridge = 0.0022 * np.sin(np.pi * f)[:, None] * np.sin(np.pi * np.minimum(t * 1.2, 1))[None]
    V = np.vstack([(G + nr * (th + ridge)[..., None]).reshape(-1, 3), (G - nr * (th + ridge)[..., None]).reshape(-1, 3)]); M, k = len(S), n; o = M * k; g = lambda i, j: i * k + j; F = []
    for i in range(M - 1):
        for j in range(k - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [o + g(i, j), o + g(i, j + 1), o + g(i + 1, j + 1), o + g(i + 1, j)]]
        for j in (0, k - 1):
            c = [g(i, j), o + g(i, j), o + g(i + 1, j), g(i + 1, j)]; F.append(c if j == 0 else c[::-1])
    for i in (0, M - 1):
        for j in range(k - 1):
            c = [g(i, j), g(i, j + 1), o + g(i, j + 1), o + g(i, j)]; F.append(c if i == 0 else c[::-1])
    shade = (0.8 + 0.3 * np.sin(np.pi * f))[:, None] * np.interp(t, [0, 0.12, 0.5, 1], [0.7, 0.92, 1.0, 1.05])[None]; C = np.array([srgb(c) for c in colours])[band][:, None] * shade[..., None]; C = np.clip(C, 0, 1).reshape(-1, 3)
    anchor = np.repeat(G[:, 0], k, 0); kw = dict(fuse=False, surface="skin", mirror=bool(side))
    def add(nm, shape, tint, anc):
        b.add(nm, shape, None, bone, tint=tint, **kw)
        for i, p in enumerate(b.k.parts[-(2 if side else 1):]):
            p["anchor"] = anc * (np.array([-1, 1, 1.0]) if i else 1)
    add(name, outward((V, F)), np.vstack([C, C]), np.tile(anchor, (2, 1)))
    for i, s in enumerate(spines):                                          # the pink spines it hangs from, their points past its edge
        j = 0 if s == 0 else M - 1; L = G[j]; L = np.vstack([L, L[-1] + (L[-1] - L[-2]) * 0.3]); r = spine * np.interp(np.linspace(0, 1, len(L)), [0, 0.25, 0.75, 1], [1.0, 0.95, 0.5, 0.1])
        P, H = tube(L, r, seg=9, per=2); w = np.clip((P[:, 2] - P[:, 2].min()) / (np.ptp(P[:, 2]) + 1e-9), 0, 1); add(f"{name}spine{i}", outward((P, H)), ramp(w, [(0, PINK_DK), (0.5, PINK), (1, PINK_LT)]) if L[-1][2] > L[0][2] else ramp(w, [(0, PINK_DK), (1, PINK)]), np.tile(G[j, 0], (len(P), 1)))
    return G


def add_sails(b):
    up, back = list(BOW), list(BOW[::-1])
    sail(b, "dorsal", "body", [(603, 352), (650, 350), (700, 362), (738, 384)], [(752, 128), (752, 176), (762, 218), (772, 262), (770, 312), (754, 356)], -0.1, up, 46, 0.12)
    sail(b, "dorsalfront", "body", [(576, 352), (600, 352)], [(588, 222), (616, 226), (646, 236)], -0.05, up[:3], 40, 0.1, spine=0.008)
    sail(b, "dorsalback", "body", [(748, 388), (788, 404)], [(822, 326), (828, 350), (824, 378), (806, 400)], -0.08, up[:5], 46, 0.12, spine=0.007, n=8)
    sail(b, "tailfin", "tail", [(836, 410), (842, 433), (836, 457)], [(980, 200), (980, 250), (972, 300), (964, 352), (928, 418), (948, 462), (960, 500), (970, 540), (970, 586)], -0.0, up + back[1:], 44, 0.05, spines=(0, 1), spine=0.0095, bite=0.12)
    # the pairs: a breast fin that stands out and up, a ventral one that hangs out and back, a small one before the tail
    sail(b, "breastfin", "body", [(622, 462), (622, 484)], [(714, 402), (714, 436), (700, 474), (666, 504)], -0.07, up, 58, 0.25, side=1, base=(0.088, 0.086), spine=0.0075, n=8, thick=0.0085)
    sail(b, "ventral", "body", [(604, 520), (624, 508)], [(736, 656), (742, 616), (730, 574), (694, 534)], 0.08, up, 58, 0.22, side=1, base=(0.06, 0.066), spine=0.0088, n=9, thick=0.0085)
    sail(b, "rearfin", "tail", [(742, 494), (776, 480)], [(828, 550), (828, 520), (808, 490)], 0.06, up[:5], 56, 0.2, side=1, base=(0.024, 0.024), spine=0.007, n=7, thick=0.008)


def add_crown(b):
    """The spines on its forehead, a small web between them, painted at their roots; and the brows drawn out into horns."""
    R = [((495, 392), (484, 330)), ((506, 386), (497, 306)), ((520, 382), (514, 268)), ((536, 376), (546, 308)), ((554, 368), (574, 338))]; q = math.radians(44); L = []
    for (X0, Z0), (X1, Z1) in R:
        y, z = at2(X0, Z0); d, h = (X1 - X0) * Q * 1.5, (Z0 - Z1) * Q * 1.15; o = np.array([0.0, y, z - 0.006]); s = 1.0; e = o + np.array([d * math.sin(q) * s + h * 0.1, d * math.cos(q), h + 0.006]); L.append(np.array(spline([o, o + (e - o) * 0.5 + (0.0, -0.006, 0.0), e], n=5)))
    # the root line itself is turned a little across the brow, so that the crown faces the eye that meets it
    for i, l in enumerate(L):
        l += np.array([(i - 2) * 0.016, -abs(i - 2) * 0.0, 0]) * np.array([1, 1, 1])
    wb = sibling("prismaria").web
    wb(b, "crown", L, "body", [(0, PINK_DK), (0.25, VIOLET), (0.5, "#F08A4A"), (0.72, PINK_LT), (1, PINK)], cut=0.24, n=5, nu=9, thick=0.0125, ribs=False)
    b.k.parts[-1]["anchor"] = np.tile(np.array([[0, -0.15, 0.36]]), (len(b.k.parts[-1]["V"]), 1))
    for i, l in enumerate(L):
        b.add(f"crownspine{i}", outward(tube(np.vstack([l, l[-1] + (l[-1] - l[-2]) * 0.3]), [0.0078, 0.0072, 0.006, 0.0046, 0.003, 0.0008], seg=8, per=2)), PINK, "body", fuse=False, surface="skin"); b.k.parts[-1]["anchor"] = np.tile(l[0], (len(b.k.parts[-1]["V"]), 1))
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        P = np.array([(0.034, -0.212, 0.314), (0.058, -0.196, 0.336), (0.078, -0.165, 0.354), (0.09, -0.128, 0.372), (0.098, -0.096, 0.401)]); V, F = tube(P, [0.009, 0.0165, 0.0185, 0.014, 0.0012], seg=12, per=5); b.add("brow" + "LR"[s > 0], outward((V * m, F)), PINK, "body", fuse=False, surface="skin")
        P = np.array([(0.07, -0.14, 0.366), (0.074, -0.112, 0.394), (0.079, -0.094, 0.428)]); V, F = tube(P, [0.013, 0.0095, 0.001], seg=10, per=4); b.add("spur" + "LR"[s > 0], outward((V * m, F)), PINK_LT, "body", fuse=False, surface="skin")


# ---- what is painted on it ------------------------------------------------------------------------------------------------
def line(P, w, n=26, ends=(0.35, 0.35)):
    L = spline([(u, v, 0) for u, v in P], n=n)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * (w / 2 * np.interp(np.linspace(0, 1, n), [0, 0.2, 0.8, 1], [ends[0], 1, 1, ends[1]]))[:, None]
    return [tuple(q) for q in L + N] + [tuple(q) for q in (L - N)[::-1]]


def curl(c, r0, r1, a0, a1, n=12):
    return [(c[0] + (r0 + (r1 - r0) * t) * math.cos(math.radians(a0 + (a1 - a0) * t)), c[1] - (r0 + (r1 - r0) * t) * math.sin(math.radians(a0 + (a1 - a0) * t))) for t in np.linspace(0, 1, n)]


def add_paint(b, tree):
    for s, side in ((1, "R"), (-1, "L")):
        def ray(X, Z, s=s):                                                 # square to the flank's own round, so that nothing smears over the back
            y, z = at2(X, Z); c = 0.29; h = float(np.clip((z - c) / 0.11, -0.95, 0.98)); d = unit(s * math.sqrt(1 - h * h), 0, h * 0.8); return np.array([0, float(y), c + (z - c) * 0.35]) + d * 0.2, -d
        at = caster(tree, ray); put = lambda nm, O, col, lift=0.0032: b.add(f"{nm}{side}", cutout(at, O, lift, 0.006, 13), col, "body", fuse=False, surface="skin")
        put("scroll0", line(curl((626, 402), 5, 25, 20, 430) + [(668, 402), (690, 392), (714, 398), (738, 416)], 10.5, n=44), NAVY)
        put("scroll1", line([(606, 366), (634, 352), (668, 354), (692, 372), (716, 374), (742, 392), (770, 404)], 10, n=30), NAVY)
        put("scroll2", line([(640, 446), (664, 436), (688, 446), (712, 440), (738, 446), (766, 436)], 8.5, n=26), NAVY)
        put("gold0", line(curl((626, 402), 14, 17, 215, 20), 5.5, n=16), GOLD, 0.0046); put("gold1", line([(652, 372), (674, 376), (692, 388)], 6, n=10), GOLD); put("gold2", line([(676, 424), (700, 420), (722, 428)], 6, n=10), GOLD)
        for i, (X, Z, r, t) in enumerate(((716, 472, 13, 0.3), (752, 462, 8.5, 0.2), (694, 492, 7, 0), (764, 420, 9, 0.2), (796, 432, 11, 0.1), (818, 418, 7, 0), (820, 446, 6.5, 0), (786, 456, 7, 0))):
            put(f"spot{i}", so.oval(r * 0.82, r * 1.15, (X, Z), n=16), NAVY); put(f"eye{i}", so.oval(r * 0.4, r * 0.62, (X, Z - r * 0.12), n=10), GOLD, 0.0046)
        for i, (X, Z) in enumerate(((664, 470), (680, 462), (700, 462), (734, 478), (640, 478), (752, 442))):
            put(f"dot{i}", so.oval(3.6, 3.6, (X, Z), n=8), GOLD)
        # the cheek: a navy sweep under the eye, gold inside it, a violet one behind; cast square to the cheek
        n = unit(0.86 * s, -0.5, -0.04); f = so.Face(tree, (0.09, -0.108, 0.27), (0.88, -0.47, 0.0), s); face = lambda nm, O, col, lift=0.0032: b.add(f"{nm}{side}", cutout(f.at, O, lift, 0.006, 0.013), col, "body", fuse=False, surface="skin")
        face("cheek0", line([(-0.056, 0.004), (-0.034, -0.006), (-0.008, 0.002), (0.012, 0.022), (0.018, 0.05)], 0.0115), NAVY); face("cheek1", line([(-0.04, -0.021), (-0.012, -0.017), (0.012, -0.002), (0.028, 0.02)], 0.0062, n=14), GOLD)
        face("cheek2", line([(0.026, -0.03), (0.042, -0.008), (0.046, 0.022), (0.036, 0.048)], 0.0095), NAVY); face("cheek3", so.oval(0.0062, 0.01, (0.036, 0.004), n=12), GOLD)
    # the mark on its brow, seen from ahead and above: a navy arrow with a gold one in it
    fr = caster(tree, lambda u, v: (np.array([u, -0.36, v]) + np.array([0, 0, 0.09]), unit(0, 1, -0.5)))
    def arrow(w, h, t, z):
        return [(0, z - h), (w, z), (w - t * 0.2, z + t * 1.2), (0, z - h + t * 1.5), (-w + t * 0.2, z + t * 1.2), (-w, z)]
    b.add("mark0", cutout(fr, arrow(0.04, 0.034, 0.012, 0.35), 0.0032, 0.006, 0.012), NAVY, "body", fuse=False, surface="skin"); b.add("mark1", cutout(fr, arrow(0.022, 0.018, 0.0085, 0.36), 0.0034, 0.006, 0.01), GOLD, "body", fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"nostril{s}", cutout(caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0]))), so.oval(0.0052, 0.0036, (0.019 * s, 0.31), n=10), 0.003, 0.005, 0.01), INK, "body", fuse=False, surface="skin")


# ---- the eyes ---------------------------------------------------------------------------------------------------------------
def look(u, v):
    r = np.hypot(u, v); a = np.arctan2(v, u) / (2 * math.pi); c = np.tile(srgb("#C22A7C"), (len(u), 1)); w = (r * 2.3 - a) % 1.0
    c[(w < 0.42) & (r < 0.94)] = srgb("#FBE08A"); c[r < 0.13] = srgb("#FBE08A"); return c


def chromagnash(src, out):
    b = Bird(Kit(src, coat="scales")); add_body(b)
    tree = b.skin(0.0052, 3); add_mouth(b, tree); add_paint(b, tree); add_sails(b); add_crown(b)
    def weigh(P, W, bi):
        t = smoothstep(0.07, 0.2, P[:, 1]); W = np.zeros_like(W); W[:, bi["tail"]] = t; W[:, bi["body"]] = 1 - t; return W
    b.k.weigh = weigh
    gu.cling(b, voxel=0.0052, smooth=3, band=0.004)
    n = unit(0.7, -0.71, 0.03); P, F, _ = b.k.surfaces[b.k.name]
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons(P.tolist(), F); p = np.array(T.ray_cast(Vector(np.array([0.06, -0.168, 0.3085]) + n * 0.2), Vector(-n))[0]); m = np.array([-1, 1, 1.0])
    O = [(math.cos(t), min(math.sin(t), 0.62 + 0.36 * math.cos(t))) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    eyes5(b, b.k.name, [(p, n), (p * m, n * m)], (0.0265, 0.0265), O, look, PINK, INK, rim=INK, rimwide=1.15, bone="body", lw=0.2, cut=(0.12, 0.6))
    b.k.export(out)


if __name__ == "__main__":
    chromagnash(*args())
