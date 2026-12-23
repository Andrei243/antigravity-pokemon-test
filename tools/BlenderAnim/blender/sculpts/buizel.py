# Buizel (No. 418) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/buizel.py -- <the export's Buizel.glb> <out.glb>
# From its two pictures: a weasel made for water. A head two fifths of its length that runs smoothly down to a black nose,
# cream below, tall white eyes and three whisker marks; the yellow float a fat ring behind it; a plump lithe body on short
# round limbs, a fan of blue at each forearm; and two tails from one root that swing up and apart, each dipped in cream. The
# pictures have it leaping: here it prowls, as its skeleton stands, its breast up and its feet apart.
# buizel(src, out, stripes=2): the pale stripes across the back (the female has one, buizelf.py). Floatzel grows from this
# script's helpers: skull, face, ear, tails, fan, strokes and spots.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, slab, torus, inside, smoothstep, unit, spline, frames, outward, srgb, args, sibling

G = sibling("gabite")
g, ramp, loft, share, over = G.g, G.ramp, G.loft, G.share, G.over
eyes5 = sibling("pharaurum").eyes5
cast_on = sibling("pharaurum").cast_on
cutout = sibling("totemsight").cutout
Place, follow = sibling("dialga").Place, sibling("dialga").follow

ORANGE, ORANGELT, ORANGEDK = "#EF8810", "#F9A02A", "#CF6F10"
CREAM, CREAMDK = "#EFDC9F", "#D3B56C"
YELLOW, YELLOWLT, YELLOWDK = "#F3CC16", "#FADF3E", "#CF9A0C"
BLUE, BLUEDK, SPOKE = "#35A8DA", "#2280B4", "#17587F"
INK, TOE = "#17120F", "#9C4E0A"


# ---- the family's head, in its own measures: y back, z up; its skull is 0.2 across -------------------------------------------------
SKULL = [(-0.166, 0.014, -0.05, -0.036, -0.022, 2.0), (-0.15, 0.03, -0.064, -0.04, -0.008, 2.1), (-0.105, 0.058, -0.078, -0.032, 0.028, 2.2), (-0.045, 0.088, -0.087, -0.012, 0.072, 2.2), (0.02, 0.1, -0.085, 0.0, 0.091, 2.1), (0.072, 0.083, -0.068, 0.0, 0.078, 2.0), (0.104, 0.045, -0.04, 0.0, 0.045, 2.0)]
CHEEK = lambda y: np.interp(y, [-0.17, -0.13, -0.08, -0.03, 0.02, 0.04], [-0.03, -0.03, -0.034, -0.03, -0.012, 0.004])


def skull(b, h, names=("skull",)):
    """The head's mass with its cream below a line from the nose to behind the cheek."""
    loc = lambda P: (P - h.c) @ h.M / h.g
    h.add("skull", loft(SKULL, seg=40), ORANGE)
    h.add("jowl", ell((0.05, -0.028, -0.045), (0.05, 0.07, 0.042)), ORANGE, both=True)
    b.paint(lambda P: 0.55 * smoothstep(0.02, 0.09, loc(P)[:, 2]), ORANGELT, on=["skull"])
    b.paint(lambda P: inside(loc(P)[:, 2] - CHEEK(loc(P)[:, 1]), 0.0045) * inside(loc(P)[:, 1] - 0.032, 0.0045), CREAM, on=["skull", "jowl"])
    b.paint(lambda P: 0.45 * inside(loc(P)[:, 2] + 0.066, 0.02) * inside(loc(P)[:, 1] - 0.03, 0.01), CREAMDK, on=["skull", "jowl"])
    h.add("nose", ell((0, -0.17, -0.03), (0.0165, 0.0145, 0.013), sub=3), INK, fuse=False, surface="skin")
    return loc


def strokes(b, h, tree, name, P, r, colour=INK, y0=-0.05, ends=0.15, per=3, sink=0.2):
    """A line drawn on the head: places (degrees round from the front about y0, height) cast at its skin, r thick at its middle."""
    Q = []
    for a, z in spline([(a, z, 0) for a, z in P], per=per)[:, :2]:
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); o = np.array([0, y0, z]); q = tree.ray_cast(Vector(h.at(o + d * 0.3)), Vector(h.way(-d)))
        if q[0] is not None:
            Q.append(np.array(q[0]) + np.array(q[1]) * r * h.g * sink)
    R = r * h.g * np.interp(np.linspace(0, 1, len(Q)), [0, 0.3, 0.7, 1], [ends, 1, 1, ends])
    b.add(name, outward(tube(Q, R, seg=6, per=2)), colour, h.bone, fuse=False, surface="skin")


def spot(b, h, tree, name, at, d, O, colour=CREAM, fine=0.012, lift=0.0028):
    """A flat mark of any outline laid on the head's skin, seen along d."""
    n = h.way(d); f = cast_on(tree, n, up=tuple(h.way((0, 0, 1))), o=h.at(at), far=0.25 * h.g)
    b.add(name, cutout(f, [(u * h.g, v * h.g) for u, v in O], lift * h.g, 0.006 * h.g, fine * h.g), colour, h.bone, fuse=False, surface="fur")


def oval(a, c, turn=0.0, n=18):
    q = math.radians(turn); return [(a * math.cos(t) * math.cos(q) - c * math.sin(t) * math.sin(q), a * math.cos(t) * math.sin(q) + c * math.sin(t) * math.cos(q)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def eye(u, v):
    mix = lambda c, d, col, e: c * (1 - inside(d - 1, e)[:, None]) + srgb(col)[None] * inside(d - 1, e)[:, None]
    c = mix(np.tile(srgb("#F4F3F0"), (len(u), 1)), np.hypot((u + 0.14) / 0.58, (v + 0.02) / 0.76), "#15100E", 0.06)
    return mix(c, np.hypot((u + 0.26) / 0.22, (v - 0.34) / 0.22), "#FFFFFF", 0.15)


def tails(b, lines, radii, tips, bone="tail", dip=0.68, teeth=0.0):
    """Two tails out of one root, each dipped in cream from a slanting line to its point."""
    for i, (L, s) in enumerate(zip(lines, tips)):
        # its rows of points bend with the edge of the dip, so that the edge is exact at any size
        seg = 40; P = spline(L, n=121); T, X, Y = frames(P, face=s); u = np.linspace(0, 1, 121); th = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        edge = dip + (teeth * np.abs(((th / (2 * math.pi) * 5) % 1) - 0.5) * 2 - teeth / 2 if teeth else 0.03 * np.sin(th))
        t = np.stack([np.r_[np.linspace(0, e - 0.004, 16), np.linspace(e + 0.004, 1, 13)] for e in edge], 1); n = len(t)
        at = lambda A: np.stack([np.interp(t, u, A[:, q]) for q in range(3)], -1); D = at(X) * np.cos(th)[None, :, None] + at(Y) * np.sin(th)[None, :, None]; D /= np.linalg.norm(D, axis=2, keepdims=True)
        rad = np.interp(u, np.linspace(0, 1, len(radii)), radii); rad = np.convolve(np.pad(rad, 6, mode="edge"), np.ones(13) / 13, "valid"); rad[-14:] = np.interp(u[-14:], [u[-14], 1], [rad[-14], radii[-1]])
        V = (at(P) + D * np.interp(t, u, rad)[..., None]).reshape(-1, 3); shade = np.clip(0.5 + 0.5 * D.reshape(-1, 3)[:, 2], 0, 1); m = np.repeat(np.arange(n) >= 16, seg)[:, None]
        F = [[q * seg + j, q * seg + (j + 1) % seg, q * seg + seg + (j + 1) % seg, q * seg + seg + j] for q in range(n - 1) for j in range(seg)] + [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]; V, F = outward((V, F))
        C = ramp(shade, [(0, ORANGEDK), (0.45, ORANGE), (1, ORANGELT)]) * (1 - m) + ramp(shade, [(0, CREAMDK), (0.4, CREAM), (1, "#F6E8B8")]) * m
        b.add(f"brush{i}", (V, F), None, bone, tint=C, fuse=False, surface="fur")


def fan(b, name, bone, a, c, out_, R, thick, spokes=3, n=22, bulge=1.0):
    """A blue fin along a limb from a to c, its round edge toward out_, with darker spokes on both faces."""
    a, c = np.array(a, float), np.array(c, float); ex = unit(*(c - a)); ez = np.array(out_, float); ez = unit(*(ez - ex * (ez @ ex))); m = (a + c) / 2; w = np.linalg.norm(c - a) / 2; nn = np.cross(ex, ez)
    e = lambda t: (w * 1.12 * math.cos(t), R * bulge * math.sin(t) * (1 + 0.05 * math.cos(2 * (spokes + 1) * t)))
    O = [e(t) for t in np.linspace(math.pi, 0, n)] + [(w * 0.7, -0.15 * R), (-w * 0.7, -0.15 * R)]
    V, F = slab(O, m, ex, ez, thick); r = np.clip((V - m) @ ez / R, 0, 1); b.add(name, (V, F), None, bone, tint=ramp(r, [(0, BLUEDK), (0.45, BLUE), (1, "#58BFE8")]), fuse=False, surface="skin")
    for i in range(spokes):
        t = math.pi * (i + 1) / (spokes + 1); x, z = e(t); p = m + ex * x * 0.22; q = m + ex * x * 0.94 + ez * z * 0.94
        for f in (1, -1):
            b.add(f"{name}s{i}{f}", outward(tube([p + nn * f * thick * 0.45, (p + q) / 2 + nn * f * thick * 0.5, q + nn * f * thick * 0.45], np.array([0.7, 1, 0.5]) * thick * 0.34, seg=6, per=2)), SPOKE, bone, fuse=False, surface="skin")


def toes(b, name, bone, c, w, size, k=2, colour=TOE, mirror=False):
    """The dark clefts between a paw's toes: short lines over its front edge."""
    q = math.radians(w); d = np.array([math.sin(q), -math.cos(q), 0]); r = np.array([math.cos(q), math.sin(q), 0]); c = np.array(c, float)
    for i in range(k):
        x = (i - (k - 1) / 2) * 0.62; P = [c + r * size[0] * x * (1 if j else 0.8) + d * size[1] * math.cos(t) * math.sqrt(1 - (x * 0.9) ** 2) * 1.01 + np.array([0, 0, size[2] * math.sin(t) * math.sqrt(1 - (x * 0.9) ** 2) * 1.02]) for j, t in enumerate(np.radians([58, 38, 15, -10]))]
        b.add(f"{name}{i}", outward(tube(P, np.array([0.3, 1, 1, 0.4]) * size[2] * 0.12, seg=6, per=3)), colour, bone, fuse=False, surface="skin", mirror=mirror)


# ---- Buizel ----------------------------------------------------------------------------------------------------------------------
HC, YAW = np.array([0.0, -0.225, 0.372]), -24
FORE = {1: [(0.066, -0.105, 0.2), (0.093, -0.085, 0.128), (0.09, -0.128, 0.062), (0.09, -0.152, 6)], -1: [(-0.066, -0.115, 0.2), (-0.1, -0.12, 0.13), (-0.1, -0.175, 0.065), (-0.1, -0.2, -10)]}
HIND = {1: [(0.066, 0.115, 0.165), (0.09, 0.08, 0.105), (0.088, 0.142, 0.062), (0.092, 0.108, 10)], -1: [(-0.066, 0.12, 0.165), (-0.092, 0.115, 0.1), (-0.09, 0.18, 0.062), (-0.096, 0.15, -14)]}


def add_body(b):
    A = lambda n, s, c=ORANGE, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("trunk", tube([(0, 0.13, 0.19), (0, 0.05, 0.205), (0, -0.04, 0.21), (0, -0.11, 0.228), (0, -0.155, 0.27)], [0.088, 0.094, 0.088, 0.08, 0.068], seg=28))
    A("rump", ell((0, 0.13, 0.182), (0.092, 0.088, 0.08)))
    A("neck", tube([(0, -0.14, 0.255), (0, -0.19, 0.325)], [0.07, 0.066]), bone="head")
    for s in (1, -1):
        t = "R" if s > 0 else "L"
        S, E, W, (x, y, w) = FORE[s]; A("fore" + t, tube([S, E, W, (x, y + 0.012, 0.034)], [0.05, 0.037, 0.0315, 0.031], seg=18), bone="leg" + t)
        A("paw" + t, ell((x, y - 0.014, 0.029), (0.034, 0.047, 0.029), rot=(0, 0, w)), bone="leg" + t)
        S, E, W, (x, y, w) = HIND[s]; A("haunch" + t, ell(np.array(S) * (1.06, 1, 0.93), (0.052, 0.074, 0.074), rot=(20, 0, 0)), bone="hind" + t)
        A("hock" + t, tube([S, E, W, (x, y + 0.02, 0.034)], [0.05, 0.043, 0.031, 0.03], seg=18), bone="hind" + t); A("sole" + t, ell((x, y - 0.014, 0.028), (0.034, 0.052, 0.028), rot=(0, 0, w)), bone="hind" + t)
    A("root", tube([(0, 0.15, 0.2), (0.004, 0.225, 0.222)], [0.06, 0.045]), bone="tail")
    b.paint(lambda P: 0.4 * inside(P[:, 2] - 0.15 - 0.3 * np.clip(-P[:, 1] - 0.05, 0, 1), 0.04), ORANGEDK)
    b.paint(lambda P: 0.45 * smoothstep(0.24, 0.3, P[:, 2]), ORANGELT, on=["trunk", "rump"])
    # the cream of breast and belly: from the float back between the legs
    b.paint(lambda P: inside(((P[:, 0] / 0.066) ** 2 + ((P[:, 1] + 0.04) / 0.16) ** 2 - 1) * 0.05, 0.004) * inside(P[:, 2] - 0.19 + 0.35 * (P[:, 1] + 0.05), 0.004), CREAM, on=["trunk", "rump", "neck"])


def stripe(b, tree, name, c, along, ref, w, a=62, lift=0.0022):
    """A pale stripe across the back, broad at the spine and drawn to a point down each flank: cast from ref round the
    body's axis, which runs along through c."""
    n = 25; c, r, l = np.array(c, float), unit(*ref), unit(*along); sd = np.cross(l, r)
    f = lambda A, Z, up: np.array([(lambda h: np.array(h[0]) + np.array(h[1]) * u)(tree.ray_cast(Vector(c + l * z + (r * math.cos(q) + sd * math.sin(q)) * 0.3), Vector(-(r * math.cos(q) + sd * math.sin(q))))) for q, z, u in zip(np.ravel(A), np.ravel(Z), np.ravel(up))]).reshape(np.shape(A) + (3,))
    t = np.linspace(-1, 1, n); h = w * np.sqrt(np.clip(1 - t ** 2, 0.004, 1)); b.add(name, sibling("pyropaladin").hem(f, np.radians(t * a), -h, h, lift, 0.005), CREAM, "body", fuse=False, surface="fur")


def add_float(b):
    c, d = np.array([0, -0.163, 0.285]), unit(0, -0.62, 0.66); V, F = torus(c, d, 0.0915, 0.0425, seg=56, rseg=18); q = V - c; q = q - np.outer(q @ d, d); m = c + q / np.linalg.norm(q, axis=1, keepdims=True) * 0.0915; n = (V - m) / 0.0425
    b.add("float", (V, F), None, "body", tint=ramp(n @ unit(0.2, -0.3, 0.9), [(-1, YELLOWDK), (-0.2, YELLOW), (0.7, YELLOWLT), (1, "#FCE75E")]), fuse=False, surface="plastic")


def add_ears(b, h, L=1.0):
    """Leaf-shaped ears that lean back and out."""
    h.add("ear", blade([(0.05, 0.02, 0.055), (0.068, 0.034, 0.115), (0.085, 0.062, 0.115 + 0.052 * L), (0.096, 0.09, 0.115 + 0.092 * L)], [0.034, 0.038, 0.026, 0.005], (0.55, -0.8, 0.2), 0.5), ORANGE, both=False, bone="earR")
    V, F = blade([(0.05, 0.02, 0.055), (0.068, 0.034, 0.115), (0.085, 0.062, 0.115 + 0.052 * L), (0.096, 0.09, 0.115 + 0.092 * L)], [0.034, 0.038, 0.026, 0.005], (0.55, -0.8, 0.2), 0.5)
    h.add("earl", (V * (-1, 1, 1), [f[::-1] for f in F]), ORANGE, bone="earL")


OVALEYE = [(math.cos(t) * (0.94 if math.sin(t) > 0 else 1), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]


def buizel(src, out, stripes=2):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    add_body(b); h = Place(b, HC, yaw=YAW, pitch=2); skull(b, h); add_ears(b, h, 0.72)
    tree = b.skin(0.0055, 4)
    for s in (1, -1):
        spot(b, h, tree, f"dot{s}", (0.043 * s, -0.055, 0.075), (0.42 * s, -0.75, 0.5), oval(0.02, 0.0125, 18 * s))
        for i, z in enumerate((-0.036, -0.051, -0.066)):
            strokes(b, h, tree, f"whisker{i}{s}", [(s * a, z + dz) for a, dz in ((66 - 2 * i, 0.0), (80, 0.002), (95 - i, 0.005))], 0.0042, y0=-0.035)
        strokes(b, h, tree, f"lip{s}", [(0, -0.055), (24 * s, -0.063), (43 * s, -0.0625), (52 * s, -0.057)], 0.0032, colour="#5A3A1C", y0=-0.09)
    for i in range(stripes):
        stripe(b, tree, f"stripe{i}", (0, (0.0, 0.075)[i], 0.2), (0, 1, 0), (0, 0, 1), 0.0155)
    add_float(b)
    A = [(0, 0.185, 0.21), (0.045, 0.245, 0.228), (0.1, 0.29, 0.292), (0.135, 0.31, 0.38), (0.178, 0.325, 0.462)]; B = [(0, 0.185, 0.21), (-0.012, 0.25, 0.255), (-0.03, 0.283, 0.34), (-0.03, 0.27, 0.43), (-0.06, 0.225, 0.498)]
    tails(b, (A, B), [0.042, 0.034, 0.03, 0.0275, 0.003], ((0, 0, 1), (0, -1, 0.2)), dip=0.71)
    for s in (1, -1):
        t = "R" if s > 0 else "L"; S, E, W, (x, y, w) = FORE[s]; E, W = np.array(E), np.array(W); e = E + (np.array(S) - E) * 0.25
        o = np.array([0.028 * s, 0.006, 0]); fan(b, "fan" + t, "leg" + t, e + o, W + o * 0.8, (0.8 * s, 0.6, 0.12), 0.062, 0.0125)
        toes(b, "cleft" + t, "leg" + t, (x, y - 0.014, 0.029), w, (0.034, 0.047, 0.029)); x, y, w = HIND[s][3]; toes(b, "claw" + t, "hind" + t, (x, y - 0.014, 0.028), w, (0.034, 0.052, 0.028))
    ob = follow(k, lambda: b.build(voxel=0.0055, smooth=4, band=0.004, wband=0.02), ("stripe",))
    P = [h.at((0.066 * s, -0.082, 0.014)) for s in (1, -1)]; N = [h.way((0.8 * s, -0.62, 0.16)) for s in (1, -1)]
    eyes5(b, k.name, list(zip(P, N)), (0.0285, 0.038), OVALEYE, eye, ORANGE, INK, rim=INK, rimwide=1.13, cut=(0.3, 0.55), shut=0.95, lw=0.15)
    k.export(out)


if __name__ == "__main__":
    buizel(*args())
