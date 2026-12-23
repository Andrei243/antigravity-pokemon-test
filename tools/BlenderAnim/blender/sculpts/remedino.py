# Remedino (No. 2531 of our own, grown from Audino) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/remedino.py -- <the export's Remedino.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2531-Remedino.jpg): Audino grown into a big soft doctor: a broad pink
# body on great furred thighs, a white apron of fur down its front, cream hands and feet and a cream lower face with a
# quiet smile, brown eyes, a red cross of fur on its brow; and its ears, which rise, fall and coil once like the tubes of
# a stethoscope, each to a metal disc at its end. Everything is measured in the model's own height.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, unit, spline, spread, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
states = sibling("raitenko").states
lick = sibling("kirinine").lick
so = sibling("somnarna")

PINK, SHADE, LIGHT, CREAM, CREAM2 = "#F2A0AD", "#DB8798", "#F9B6BF", "#F6E8C2", "#E6CFA2"
WHITE, WHITE2, RED, INK, NOSE, GROIN = "#F9F4F2", "#E6D6D8", "#DE4340", "#3A2220", "#8A5A5C", "#E2C6A4"
H, HR = np.array([0, -0.03, 0.815]), np.array([0.198, 0.188, 0.166])


def add_body(b):
    b.add("head", ell(H, HR), PINK, "head")
    b.add("cheek", ell((0.075, -0.115, 0.752), (0.118, 0.098, 0.083)), PINK, "head", mirror=True)
    b.add("muzzle", ell((0, -0.185, 0.752), (0.07, 0.05, 0.05)), PINK, "head")
    b.add("neck", tube([(0, 0.02, 0.58), (0, 0.0, 0.7)], [0.15, 0.14]), PINK, "body")
    b.add("chest", ell((0, 0.02, 0.57), (0.178, 0.168, 0.14)), PINK, "body")
    b.add("trunk", ell((0, 0.02, 0.43), (0.208, 0.2, 0.22)), PINK, "body")
    b.add("belly", ell((0, -0.05, 0.4), (0.185, 0.182, 0.17)), PINK, "body")
    b.add("sag", ell((0, -0.045, 0.325), (0.16, 0.17, 0.15)), PINK, "body")
    b.add("thigh", ell((0.15, 0.0, 0.225), (0.128, 0.155, 0.145), rot=(0, -8, 0)), PINK, "leg{s}", mirror=True)
    b.add("shin", tube([(0.162, -0.005, 0.15), (0.165, -0.01, 0.1)], [0.1, 0.09]), CREAM, "leg{s}", mirror=True)
    b.add("foot", ell((0.17, -0.055, 0.05), (0.094, 0.128, 0.051)), CREAM, "leg{s}", mirror=True)
    for i, x in enumerate((-0.06, 0.0, 0.06)):
        b.add(f"toe{i}", ell((0.17 + x, -0.16 + 7 * x * x, 0.042), (0.0345, 0.05, 0.042), sub=3), CREAM, "leg{s}", mirror=True)
    T = np.array([0.06, 0.26, 0.335]); b.add("tail", ell(T, (0.078, 0.078, 0.082)), LIGHT, "tail")
    for i, d in enumerate(spread(13, 0.7)):
        b.add(f"tailpuff{i}", ell(T + d * 0.066, (0.041, 0.041, 0.041), sub=3), LIGHT, "tail")
    b.paint(lambda P: 0.34 * smoothstep(0.0, 0.3, inside(np.sort(np.linalg.norm(P[:, None] - (T + spread(13, 0.7) * 0.066)[None], axis=2), axis=1)[:, 1] - np.sort(np.linalg.norm(P[:, None] - (T + spread(13, 0.7) * 0.066)[None], axis=2), axis=1)[:, 0] - 0.006, 0.008)), SHADE, on=["tail"])
    b.paint(lambda P: 0.5 * smoothstep(0.5, 0.2, P[:, 2]), SHADE, on=["trunk", "thigh"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.085, 0.02) * inside(P[:, 1] + 0.02, 0.02) * inside(P[:, 2] - 0.3, 0.02), GROIN, on=["trunk", "belly", "sag"])
    b.paint(lambda P: inside(P[:, 2] - brim(np.arctan2(P[:, 0], -(P[:, 1] + 0.03))) + 0.02, 0.006) * inside(np.abs(np.arctan2(P[:, 0], -(P[:, 1] + 0.03))) - 1.12, 0.03) * inside(0.63 - P[:, 2], 0.01), CREAM, on=["head", "cheek", "muzzle"])


def brim(a):
    """The height the cream of the face reaches to, round the head."""
    return np.interp(np.abs(a), [0, 0.1, 0.3, 0.55, 0.85, 1.15, 1.3], [0.79, 0.782, 0.766, 0.772, 0.79, 0.785, 0.75])


def ragged(P, amp, n):
    """An outline of tufts: each side of P broken into n points, every other one drawn out by amp away from its middle."""
    c = np.mean(P, 0); R = []; L = [np.array(p, float) for p in P]
    for p, q, m in zip(L, L[1:] + L[:1], n if isinstance(n, (list, tuple)) else [n] * len(L)):
        d = q - p; o = np.array([d[1], -d[0]]); o = o / max(np.linalg.norm(o), 1e-9); o = o if o @ ((p + q) / 2 - c) > 0 else -o
        for i in range(m):
            t = i / m; R.append(tuple(p + d * t)); R.append(tuple(p + d * (t + 0.72 / m) + o * amp * (1 + 0.35 * math.sin(i * 2.7 + p[0] * 40))))
    return R


def net(at, Z, L, R, lift, sunk, nu=17):
    """A cloth of fur on at(u, z, lift): rows at the heights Z, each from L to R, so its sides may be as ragged as they like."""
    G = []; e = np.linspace(0, 1, nu); k = len(Z)
    for l in (lift, lift - sunk):
        G.append(np.vstack([at(a + (c - a) * e, np.full(nu, z), l - np.maximum(np.abs(e * 2 - 1) - 0.85, 0) * 0.05) for z, a, c in zip(Z, L, R)]))
    g = lambda i, j: i * nu + j; m = k * nu
    F = [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)] for i in range(k - 1) for j in range(nu - 1)]; F += [[m + q for q in f[::-1]] for f in F]
    rim = [g(0, j) for j in range(nu)] + [g(i, nu - 1) for i in range(1, k)] + [g(k - 1, j) for j in range(nu - 2, -1, -1)] + [g(i, 0) for i in range(k - 2, 0, -1)]; n = len(rim)
    F += [[2 * m + i, 2 * m + (i + 1) % n, 2 * m + n + (i + 1) % n, 2 * m + n + i] for i in range(n)]
    return outward((np.vstack([G[0], G[1], G[0][rim], G[1][rim]]), F))


def tips(b, name, places, colour, bone, w=0.03, flat=0.55, off=0.75):
    """Points of fur that break an outline: (place on the skin, the way out, the way it lies, its length) each, the root deep in
    the body and of its very colour, so that only the tip is seen."""
    for i, (p, n, d, l) in enumerate(places):
        p, n, d = np.array(p, float), unit(*n), unit(*d)
        b.add(f"{name}{i}", lick([p - n * w * 0.9 - d * l * 0.35, p - n * w * 0.25 + d * l * 0.15, p + n * w * 0.12 + d * l * 0.6, p + n * w * off + d * l], [w * 0.9, w, w * 0.62, 0.0015], n, flat), colour, bone, fuse=False)


def add_fronts(b, tree, head):
    r = 0.2; at = caster(tree, lambda u, z: (np.array([math.sin(u / r) * 0.6, -0.02 - math.cos(u / r) * 0.6, z]), np.array([-math.sin(u / r), math.cos(u / r), 0])))
    tone = lambda P: ramp((P[:, 2] - 0.19) / 0.24, [(0, "#DCC8CD"), (0.45, "#EFE4E5"), (1, WHITE)])
    Z = np.linspace(0.668, 0.222, 38); W = np.interp(Z, [0.222, 0.25, 0.3, 0.38, 0.46, 0.54, 0.6, 0.668], [0.085, 0.135, 0.185, 0.214, 0.2, 0.16, 0.13, 0.122]); j = np.array([0.0, 0.006, 0.016, 0.003] * 10)[:38]
    P, F = net(at, Z, -W - np.roll(j, 1), W + j, 0.018, 0.034); b.add("apron", (P, F), None, "body", tint=tone(P), fuse=False)
    for i, (u, z, l, a) in enumerate([(0.0, 0.245, 0.075, 0), (0.05, 0.25, 0.07, 0.15), (-0.05, 0.25, 0.066, -0.15), (0.095, 0.265, 0.07, 0.35), (-0.095, 0.265, 0.072, -0.35), (0.138, 0.29, 0.068, 0.6), (-0.138, 0.29, 0.064, -0.6), (0.172, 0.33, 0.062, 0.8), (-0.172, 0.33, 0.066, -0.8)]
                                    + [(s * x, z, 0.055, s * 0.75) for s in (1, -1) for x, z in ((0.2, 0.385), (0.196, 0.44), (0.178, 0.5), (0.146, 0.56))]):
        q, q2 = at(np.array([u, u + a * 0.02]), np.array([z, z - 0.02]), np.full(2, 0.02)); d = unit(*(q2 - q)); o = unit(q[0], q[1], 0)                # its hem and sides in locks
        V, F = lick([q - d * 0.045, q + d * l * 0.25, q + d * l * 0.7 + o * 0.004, q + d * l * 1.1 + o * 0.008], [0.026, 0.03, 0.021, 0.0015], o, 0.42); b.add(f"hem{i}", (V, F), None, "body", tint=tone(V), fuse=False)
    bib = ragged([(-0.115, 0.668), (0.115, 0.668), (0.085, 0.585), (0.0, 0.535), (-0.085, 0.585)], 0.016, [1, 2, 3, 3, 2])
    P, F = cutout(at, [(u, min(v, 0.672)) for u, v in bib], 0.026, 0.04, 0.05); b.add("bib", (P, F), None, "body", tint=ramp((P[:, 2] - 0.53) / 0.13, [(0, CREAM), (0.6, CREAM), (1, CREAM2)]), fuse=False)
    # the cream of the face, its upper edge in tufts at the cheeks
    g = caster(head, lambda a, z: (np.array([math.sin(a) * 0.6, -0.03 - math.cos(a) * 0.6, z]), np.array([-math.sin(a), math.cos(a), 0])))
    e = np.linspace(-1.16, 1.16, 33); b.add("mask", net(lambda t, a, l: g(a, brim(a) - 0.052 * t, l), e, np.zeros(33), np.ones(33), 0.0035, 0.012, nu=5), CREAM, "head", fuse=False)
    for s in (1, -1):
        L = []
        for a, z, dz, l in ((1.12, 0.784, 0.2, 0.045), (1.15, 0.762, 0.0, 0.052), (1.15, 0.74, -0.25, 0.054), (1.12, 0.718, -0.45, 0.05), (1.04, 0.698, -0.7, 0.045)):
            q = g(np.array([a * s]), np.array([z]), np.zeros(1))[0]; L.append((q, (math.sin(a) * s, -math.cos(a), 0), (math.cos(a) * s, math.sin(a), dz), l))
        tips(b, f"whisker{s}", L, CREAM, "head", w=0.021)
    # the cross of fur, high on the brow
    c = so.Face(head, (0, -0.15, 0.915), (0, -0.72, 0.69)); w, l = 0.031, 0.1; t = np.linspace(-1, 1, 6); lobe = [(w * (1 + 0.28 * (1 - x * x)) * x, l * (0.86 + 0.14 * math.cos(1.4 * x) + (0.06 if i % 2 else 0.0))) for i, x in enumerate(t)]
    O = []
    for q in range(4):
        a = -q * math.pi / 2; O += [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in [(-w * 1.0, w * 1.0), (-w * 1.22, l * 0.62), (-w * 1.0, l * 0.7)] + lobe + [(w * 1.0, l * 0.7), (w * 1.22, l * 0.62)]]
    P, F = cutout(c.at, O[::-1], 0.012, 0.022, 0.03); b.add("cross", (P, F), RED, "head", fuse=False)
    # nose, and the smile
    b.add("nose", ell((0, -0.238, 0.781), (0.028, 0.016, 0.018), deform=lambda V: V * np.stack([1 + 0.45 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="skin")
    m = so.Face(head, (0, -0.22, 0.745), (0, -1, 0.02))
    for i, L in enumerate(([(0, 0.022), (0, 0.008), (0, -0.004)], [(0, -0.004), (0.02, -0.016), (0.05, -0.012), (0.078, 0.01)], [(0, -0.004), (-0.02, -0.016), (-0.05, -0.012), (-0.078, 0.01)])):
        Q = spline([(*p, 0) for p in L], n=14); b.add(f"smile{i}", outward(tube(m.at(Q[:, 0], Q[:, 1], np.full(14, 0.001)), 0.0052 * np.interp(np.linspace(0, 1, 14), [0, 0.5, 1], [0.7, 1, 0.75]), seg=7, per=1)), INK, "head", fuse=False, surface="skin")


def add_coat(b, tree):
    """Pink tufts where the outline is broken in the drawing: nape, cheeks, hips and the hems over the feet."""
    skin = lambda p: [np.array(q) for q in tree.find_nearest(Vector(p))[:2]]
    def on(places, lie, l):
        R = []
        for i, p in enumerate(places):
            q, n = skin(p); d = np.array(lie, float) * (1, 1, 1) + n * 0.12; d = d - n * (n @ d) * 0.8; R.append((q, n, d, l * (1 + 0.18 * math.sin(i * 2.3))))
        return R
    for s, sd in ((1, "R"), (-1, "L")):
        tips(b, "nape" + sd, on([(0.2 * s, 0.0, 0.79), (0.19 * s, 0.02, 0.74), (0.17 * s, 0.04, 0.7), (0.15 * s, 0.12, 0.7)], (0.35 * s, 0.1, -1), 0.06), PINK, "head")
        tips(b, "hemleg" + sd, on([(0.155 * s + 0.16 * math.sin(math.radians(-70 + 36 * i)) * s, -0.17 * math.cos(math.radians(-70 + 36 * i)), 0.15) for i in range(10)], (0, 0, -1), 0.036), "#E693A2", "leg" + sd, w=0.04, off=0.35)
        tips(b, "hip" + sd, on([(0.3 * s, 0.0, 0.26), (0.3 * s, 0.05, 0.21), (0.29 * s, -0.04, 0.2), (0.24 * s, 0.14, 0.24)], (0.2 * s, 0, -1), 0.04), "#EE9BA9", "leg" + sd, off=0.35)
        tips(b, "back" + sd, on([(0.1 * s, 0.2, 0.55), (0.06 * s, 0.24, 0.45)], (0.15 * s, 0, -1), 0.036), "#EE9BA9", "body", off=0.3)


EAR = [(0.07, 0.0, 0.925), (0.135, 0.008, 0.978), (0.225, 0.02, 0.985), (0.315, 0.034, 0.93), (0.368, 0.046, 0.835), (0.366, 0.044, 0.742), (0.318, 0.026, 0.682), (0.254, 0.0, 0.692), (0.226, -0.02, 0.752), (0.258, -0.034, 0.806), (0.328, -0.044, 0.82), (0.4, -0.046, 0.782), (0.448, -0.044, 0.7), (0.456, -0.042, 0.62), (0.444, -0.042, 0.572)]
EARR = [0.062, 0.07, 0.066, 0.058, 0.05, 0.043, 0.0375, 0.0345, 0.033, 0.0315, 0.03, 0.0285, 0.0265, 0.0245, 0.022]


def add_ears(b):
    V, F = tube(EAR, EARR, seg=16, per=6); L = spline(EAR, n=200); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / 199
    C = ramp(j, [(0, PINK), (0.3, PINK), (0.45, "#EE98A8"), (0.8, "#EC94A6"), (1, "#E08A9E")]); up = (V - L[(j * 199).astype(int)])[:, 2]; C = C * (0.93 + 0.1 * np.clip(up / 0.04, -1, 1))[:, None]
    b.add("ear", outward((V, F)), None, "ear{s}", tint=np.clip(C, 0, 1), fuse=False, mirror=True, surface="skin")
    p, d = np.array([0.436, -0.048, 0.522]), unit(0.3, -0.94, 0.12); e = unit(*(np.array(EAR[-1]) - p))
    b.add("collar", outward(tube([p + e * 0.062, p + e * 0.05, p + e * 0.03], [0.0225, 0.024, 0.021], seg=12, per=1)), "#A58C93", "ear{s}", fuse=False, mirror=True, surface="metal")
    rows = [(0, -0.02, "#8E767E"), (0.044, -0.02, "#8E767E"), (0.058, -0.012, "#A78F97"), (0.0605, 0.004, "#CDBCC2"), (0.055, 0.0155, "#E9DEE1"), (0.047, 0.017, "#DDCFD4"), (0.0385, 0.0125, "#A78F97"), (0.034, 0.0115, "#927A82"), (0.031, 0.0135, "#D8CACF"), (0.022, 0.0165, "#E9E0E2"), (0, 0.0175, "#EFE7E9")]
    V, F = lathe(p, d, [(r, h) for r, h, _ in rows], seg=26); C = np.vstack([np.tile(srgb(c), (1 if r < 1e-9 else 26, 1)) for r, _, c in rows])
    b.add("disc", (V, F), None, "ear{s}", tint=C, fuse=False, mirror=True, surface="metal")
    for i, (t, a, l) in enumerate(((0.04, 0.5, 0.05), (0.09, 0.1, 0.05), (0.13, -0.3, 0.045), (0.05, 2.4, 0.045))):                    # fur at the ear's root, lying along it
        k = int(t * 199); c, g = L[k], unit(*(L[k + 4] - L[k])); n = unit(*(np.array([0, math.sin(a) * -1, math.cos(a)]) - g * (g @ np.array([0, -math.sin(a), math.cos(a)])))); r = np.interp(t, np.linspace(0, 1, 15), EARR)
        b.add(f"eartuft{i}", lick([c + n * r * 0.75, c + n * r * 1.02 + g * l * 0.45, c + n * r * 1.32 + g * l], [0.024, 0.021, 0.002], n), PINK, "ear{s}", fuse=False, mirror=True)


def add_arms(b):
    A = [(0.165, 0.015, 0.6), (0.225, 0.01, 0.515), (0.27, -0.015, 0.42), (0.288, -0.05, 0.335)]
    b.add("arm", tube(A, [0.082, 0.09, 0.0885, 0.078]), PINK, "arm{s}", mirror=True)
    p = np.array([0.296, -0.08, 0.268]); b.add("hand", ell(p, (0.064, 0.074, 0.08), rot=(18, 0, 0)), CREAM, "arm{s}", mirror=True)
    for i, (x, y) in enumerate(((-0.032, -0.05), (0.014, -0.058), (0.053, -0.034), (0.062, 0.014))):
        q = p + (x, y, -0.035); b.add(f"finger{i}", tube([q, q + (0.0, -0.01, -0.032), q + (-0.006, 0.0, -0.056)], [0.028, 0.0265, 0.0225], seg=12), CREAM, "arm{s}", mirror=True)
    q = p + (-0.052, -0.03, 0.0); b.add("thumb", tube([q, q + (-0.012, -0.022, -0.02), q + (-0.01, -0.03, -0.042)], [0.028, 0.027, 0.022], seg=12), CREAM, "arm{s}", mirror=True)
    tree = b.skin(0.0125); skin = lambda p: [np.array(q) for q in tree.find_nearest(Vector(p))[:2]]
    for s, sd in ((1, "R"), (-1, "L")):
        L = []
        for i, p in enumerate(((0.27, 0.0, 0.6), (0.33, 0.01, 0.53), (0.36, 0.0, 0.46), (0.37, -0.02, 0.4), (0.33, 0.09, 0.49), (0.35, 0.06, 0.41))):
            q, n = skin(np.array(p) * (s, 1, 1)); L.append((q, n, (0.25 * s, 0.0, -1), 0.038 + 0.008 * (i % 2)))
        tips(b, "sleeve" + sd, L, "#EE9BA9", "arm" + sd, off=0.35); L = []
        for i in range(9):                                                              # the pink ends in points over the cream
            a = 2 * math.pi * i / 9; q, n = skin(np.array([0.284 * s, -0.05, 0.35]) + np.array([math.cos(a) * s, math.sin(a), 0]) * 0.1); L.append((q, n, (0.03 * s, -0.3, -1), 0.04))
        tips(b, "cuff" + sd, L, PINK, "arm" + sd, w=0.034, flat=0.4)


def remedino(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.54)
    for nm, *a in (("chest", (0, 0.02, 0.57), (0.178, 0.168, 0.14)), ("trunk", (0, 0.02, 0.43), (0.208, 0.2, 0.22)), ("belly", (0, -0.05, 0.4), (0.185, 0.182, 0.17)), ("sag", (0, -0.045, 0.325), (0.16, 0.17, 0.15)), ("neck", (0, 0.0, 0.66), (0.145, 0.145, 0.09))):
        b.add(nm, ell(*a), PINK, "body")
    trunk = b.skin(0.014); k.parts.clear()
    add_body(b); whole = b.skin(0.0125)
    add_fronts(b, trunk, whole); add_coat(b, whole); add_ears(b)
    b.build(voxel=0.0125, smooth=5, band=0.008, wband=0.035)
    add_arms(b); b.build(voxel=0.0125, smooth=5, band=0.008, wband=0.03, name="arms")
    E = [so.Face(whole, (0.088, -0.185, 0.818), (0.46, -0.88, 0.1), s) for s in (1, -1)]
    a, h = 0.043, 0.052; iris = lambda u, v: ramp((v + h) / (2 * h), [(0, "#A98488"), (0.3, "#7E595C"), (0.65, "#54383A"), (1, "#3E2728")])
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            c = -0.15 * a
            so.eye(b, f, "eye" + sd, state, [(so.oval(a * 1.13, h * 1.13, (0, 0.003)), INK, None, 0.0045), (so.oval(a, h), "#FFFDFB", None, 0.007), (so.oval(a * 0.85, h * 0.985, (c, 0)), iris, None, 0.0095), (so.oval(a * 0.36, h * 0.5, (c, 0.04 * h), n=18), "#2A1718", None, 0.012),
                                              (so.oval(a * 0.27, h * 0.27, (c - 0.24 * a * (1 - 2 * i), 0.42 * h), n=14), "#FFFFFF", None, 0.0145), (so.oval(a * 0.12, h * 0.11, (c + 0.34 * a * (1 - 2 * i), -0.42 * h), n=10), "#F4CDD0", None, 0.0145)],
                   (a, h), INK, brow=(0.3, 0.5), line=0.24, fine=0.03)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    remedino(*args())
