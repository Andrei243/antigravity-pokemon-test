# Ferrospire (No. 2598 of our own, grown from Ferrothorn) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ferrospire.py -- <the export's Ferrospire.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2598-Ferrospire.jpg): Ferrothorn grown into an overgrown iron keep: its
# lens a domed helm of overlapping bands gone green with age, two amber eyes in the slit of a peaked visor; its spikes
# cathedral spires, the tallest on its crown; round its foot a skirt of jagged leaves with roots hanging from it; and out
# of the leaves five iron tendrils wound with vine, each ending in a ringed drill, two raised like a scorpion's tail and
# three along the ground. The vine bones all turn about the crown while the tendrils grow from the foot: each takes its
# bone's turn little by little toward its tip.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, srgb, unit, spline, frames, axes, outward, inside, smoothstep, sibling, args

gl = sibling("glacirune")
Bird, ramp, steady, lay_eyes = gl.Bird, gl.ramp, gl.steady, gl.lay_eyes
cutout = sibling("totemsight").cutout
rt = sibling("raitenko")
states, glass = rt.states, rt.glass
tw = sibling("tanglewood")
ropes, twined = tw.ropes, tw.twined
moss = sibling("crinolith").moss
share = sibling("carillone").share

HELM, HELMLT, HELMDK, RUST = "#4B5950", "#71826F", "#2B342F", "#64523F"
SPIRE, STEEL, DARK, VINE = "#50574F", "#697068", "#101416", "#425247"
LEAF, LEAFLT, LEAFDK, MOSS = "#3E6B34", "#5C8C44", "#234524", "#4E7436"
CREEPER, ROOT, ROOTDK = "#5B7A3A", "#6A5238", "#4A3826"
AMBER, INK = "#FFA62A", "#120C06"
LIGHT = unit(0.15, -0.5, 0.85)

C, R = np.array([0.0, 0.012, 0.212]), np.array([0.143, 0.165, 0.165])            # the helm's dome
FC, FR = np.array([0.0, -0.022, 0.222]), np.array([0.14, 0.17, 0.15])               # the visor's own curve


def cast(b, name, shape, colour, bone, low=0.62, high=1.16, **kw):
    """A flat-faced piece of iron, each face toned by the way it looks."""
    V, F = shape; N = np.zeros((len(V), 3))
    for f in F:
        m = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); N[f] += m / (np.linalg.norm(m) + 1e-12)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); g = low + (high - low) * np.clip(N @ LIGHT * 0.5 + 0.5, 0, 1)
    b.add(name, (V, F), None, bone, tint=np.clip(srgb(colour)[None] * g[:, None], 0, 1), fuse=False, surface="metal", **kw)


# ==== the helm ===================================================================================================================
def patina(P, base):
    """Old iron: lighter where the sky wears it, with drifts of rust and of verdigris."""
    a = np.sin(P[:, 0] * 41 + 1.3) * np.sin(P[:, 2] * 37 + P[:, 1] * 19) + 0.5 * np.sin(P[:, 1] * 63 + P[:, 0] * 23 + 2); r = smoothstep(0.55, 1.1, a)[:, None] * 0.55; g = smoothstep(-0.5, -1.1, a)[:, None] * 0.6
    c = base + (srgb(RUST) - base) * r; return c + (srgb("#7E9C8A") - c) * g


def dome_at(phi, y, lift=0.0):
    """phi: round over the helm from its -X rim (0) over the crown (90) to its +X one (180); y: from front to back, -1 to 1."""
    phi, y = np.broadcast_arrays(np.asarray(phi, float), np.asarray(y, float)); q = np.radians(phi); w = np.sqrt(np.clip(1 - np.abs(y) ** 2.3, 0.0, 1)); r = 1 + np.asarray(lift, float) / 0.15
    return C + np.stack([-np.cos(q) * R[0] * w * r, y * R[1] * (1 + np.asarray(lift, float) * np.abs(y) / 0.17), np.sin(q) * R[2] * w * r], -1)


def add_helm(b):
    b.add("core", ell(C + (0, 0, 0.0), (0.134, 0.155, 0.156), sub=4), HELMDK, "body")
    b.add("face", ell(FC, (0.131, 0.163, 0.139), sub=5), "#241C14", "body")
    b.add("mound", ell((0, 0.01, 0.158), (0.15, 0.152, 0.075)), LEAFDK, "body")
    b.paint(lambda P: inside(0.288 - P[:, 2], 0.002), "#4C5A50", on=["face"]); b.paint(lambda P: smoothstep(0.3, 0.36, P[:, 2]) * 0.6, HELMLT, on=["face"])
    # the bands, each lapped over the one before it, a rolled rim at its fore edge
    E = [(-0.62, -0.18, 0.016), (-0.2, 0.22, 0.011), (0.2, 0.62, 0.012), (0.6, 0.999, 0.012)]
    for i, (y0, y1, l) in enumerate(E):
        nu, nv = 41, 8; ph, yy = np.meshgrid(np.linspace(-8, 188, nu), np.linspace(0, 1, nv), indexing="ij"); G = dome_at(ph, y0 + (y1 - y0) * yy, l * (1 - yy) + 0.002)
        V, F = outward(sheet(lambda a, c: G, nu, nv, 0.009)); n = (V - C) / R ** 2; n /= np.linalg.norm(n, axis=1, keepdims=True); k = np.clip(n @ LIGHT, -0.2, 1)[:, None]
        base = srgb(HELMDK) + (srgb(HELM) - srgb(HELMDK)) * np.clip(k * 1.5 + 0.45, 0, 1); base = base + (srgb(HELMLT) - base) * np.clip(k * 1.6 - 0.85, 0, 1); v = np.tile(np.tile(np.linspace(0, 1, nv), nu), 2)
        b.add(f"band{i}", (V, F), None, "body", tint=np.clip(patina(V, base) * (0.62 + 0.38 * smoothstep(1.0, 0.6, v))[:, None], 0, 1), fuse=False, surface="metal")
        rim = dome_at(np.linspace(-8, 188, 41), y0, l + 0.0045); W = 0.021; Q = np.stack([dome_at(np.linspace(-8, 188, 41), y0 + W * j / R[1] * 0.8, l + h) for j, h in ((-0.35, 0.001), (-0.2, 0.0075), (0.8, 0.0065), (1.0, 0.001))], 1)
        V, F = outward(sheet(lambda a, c: Q, 41, 4, 0.006)); n = (V - C) / R ** 2; n /= np.linalg.norm(n, axis=1, keepdims=True); b.add(f"rim{i}", (V, F), None, "body", tint=np.clip(srgb(STEEL)[None] * (0.62 + 0.42 * np.clip(n @ LIGHT, 0, 1))[:, None], 0, 1), fuse=False, surface="metal")
    # the kerb round its foot, open before the face
    A = np.linspace(math.radians(52), math.radians(308), 60); Q = np.stack([C + np.stack([np.sin(A) * (R[0] + o), -np.cos(A) * (R[1] + o), np.full(60, z - C[2])], -1) for o, z in ((0.004, 0.214), (0.017, 0.21), (0.02, 0.182), (0.008, 0.176))], 1)
    V, F = outward(sheet(lambda a, c: Q, 60, 4, 0.007)); b.add("kerb", (V, F), None, "body", tint=np.clip(patina(V, srgb(HELM)[None] * 1.05) * (0.8 + 0.25 * smoothstep(0.18, 0.21, V[:, 2]))[:, None], 0, 1), fuse=False, surface="metal")


def visor_at(ridge=0.0, wide=0.09, bias=0.0):
    """x, z on the visor's curve; ridge: how far its middle stands before its sides."""
    def at(x, z, l):
        x, z, l = (np.asarray(q, float) for q in (x, z, l)); g = np.sqrt(np.clip(1 - np.abs(x / FR[0]) ** 2.2 - np.abs((z - FC[2]) / FR[2]) ** 2.4, 0.03, 1)); y = FC[1] - FR[1] * g
        return np.stack([x, y - l - ridge * np.clip(1 - np.abs(np.abs(x) - bias) / wide, 0, 1), z], -1)
    return at


BROW = [(0, 0.352), (0.02, 0.328), (0.046, 0.313), (0.084, 0.338), (0.089, 0.312), (0.102, 0.284), (0.076, 0.272), (0.05, 0.257), (0.022, 0.234), (0.0095, 0.21), (0, 0.176)]
CHEEK = [(0.024, 0.198), (0.05, 0.224), (0.086, 0.243), (0.118, 0.254), (0.124, 0.218), (0.112, 0.17), (0.076, 0.156), (0.048, 0.122), (0.036, 0.158)]
JOWL = [(0.078, 0.19), (0.126, 0.226), (0.133, 0.2), (0.126, 0.15), (0.102, 0.12), (0.08, 0.136)]


def add_visor(b):
    def lay(name, at, o, lift, sunk, base, mirror):
        V, F = cutout(at, o, lift, sunk, 0.016); n = len(V); x, z = V[:, 0], V[:, 2]; k = np.clip(0.72 + 2.2 * (z - 0.2) + 0.25 * (np.abs(x) > 0.004) * np.sign(x + 1e-9) * (0.0 if mirror else -0.55), 0.55, 1.12)
        edge = np.zeros(n); m = len(V); b.add(name, (V, F), None, "body", tint=np.clip(patina(V, srgb(base)[None] * k[:, None]), 0, 1), fuse=False, mirror=mirror, surface="metal")
    lay("jowl", visor_at(), JOWL, 0.008, 0.022, HELM, True)
    lay("cheek", visor_at(0.01, 0.05, 0.075), CHEEK, 0.015, 0.024, "#56665A", True)
    lay("brow", visor_at(0.009, 0.085), BROW + [(-x, z) for x, z in BROW[1:-1]][::-1], 0.0155, 0.026, "#5E6F63", False)
    # worn bright edges along the brow and the cheeks, and the ridge down the middle
    a = visor_at(0.009, 0.085); c = visor_at(0.01, 0.05, 0.075)
    run = lambda at, Q, l: np.array([at(x, z, l) for x, z in Q])
    for s, t in ((1, "R"), (-1, "L")):
        for nm, at, Q, l, r in (("browedge", a, [(0.103, 0.284), (0.076, 0.2725), (0.05, 0.257), (0.022, 0.234), (0.0095, 0.21), (0.001, 0.177)], 0.014, 0.004), ("browtop", a, [(0.001, 0.351), (0.02, 0.328), (0.046, 0.313), (0.084, 0.337)], 0.014, 0.0036), ("cheekedge", c, [(0.024, 0.198), (0.05, 0.224), (0.086, 0.243), (0.118, 0.254)], 0.0135, 0.0038), ("cheekin", c, [(0.024, 0.198), (0.036, 0.158), (0.048, 0.123)], 0.0135, 0.0036)):
            P = run(at, Q, l) * (s, 1, 1); b.add(nm + t, outward(tube(P, [r] * len(P), seg=6, per=2)), STEEL if nm != "browedge" else "#7E8A7E", "body", fuse=False, surface="metal")
    b.add("ridge", outward(tube(run(a, [(0, 0.35), (0, 0.3), (0, 0.24), (0, 0.178)], 0.015), [0.002, 0.0042, 0.0045, 0.002], seg=6, per=4)), "#8A948A", "body", fuse=False, surface="metal")


# ==== the spires =================================================================================================================
def spire(b, name, p, d, L, r, bone, grand=1, sides=6, tone=SPIRE):
    """
    A spire of cast iron from p along d: a collar, a shaft with dark lancets, a gallery, a lantern and a long point with
    a knop on it. grand: 2 adds a second storey and a ring of pinnacles, 0 leaves only the point on its collar.
    """
    p, d = np.array(p, float), unit(*d); x, y = axes(d); q0 = 0.4
    ring = lambda h, w, t=0.0: [p + d * h * L + (x * math.cos(q0 + t + 2 * math.pi * i / sides) + y * math.sin(q0 + t + 2 * math.pi * i / sides)) * w * r for i in range(sides)]
    def drum(nm, S, col=tone):
        for i, ((h0, w0), (h1, w1)) in enumerate(zip(S, S[1:])):
            cast(b, f"{name}{nm}{i}", hull(ring(h0, w0) + ring(h1, w1), merge=1), col, bone)
    def lancets(nm, h0, h1, w0, w1):
        for i in range(sides):
            a = q0 + math.pi / sides + 2 * math.pi * i / sides; o = x * math.cos(a) + y * math.sin(a); s = np.cross(d, o); f = math.cos(math.pi / sides); lo, hi = p + d * h0 * L + o * w0 * r * f, p + d * h1 * L + o * w1 * r * f; w = r * w0 * 0.27; m = lo * 0.35 + hi * 0.65
            b.add(f"{name}{nm}{i}", hull([z + o * g for g in (0.0022, -0.004) for z in (lo + s * w, lo - s * w, m + s * w * 0.9, m - s * w * 0.9, hi)], merge=1), DARK, bone, fuse=False, surface="metal")
    if grand == 0:
        drum("c", [(-0.12, 1.25), (0.1, 1.15)], STEEL); drum("p", [(0.06, 0.92), (0.5, 0.5)]); drum("k", [(0.48, 0.62), (0.56, 0.6)], STEEL); drum("t", [(0.56, 0.42), (1.0, 0.02)]); return
    top = 0.5 if grand == 2 else 0.42
    drum("s", [(-0.06, 1.0), (0.22 if grand == 2 else top, 0.86 if grand == 2 else 0.74)]); lancets("w", 0.03, 0.19 if grand == 2 else top - 0.05, 1.0, 0.8)
    if grand == 2:
        drum("g", [(0.215, 1.12), (0.245, 1.14)], STEEL); drum("u", [(0.24, 0.8), (top, 0.62)]); lancets("v", 0.275, 0.46, 0.79, 0.64)
        for j, (h, w, l, z) in enumerate(((0.235, 1.02, 0.17, 0.17), (0.47, 0.66, 0.15, 0.13))):
            for i, o in enumerate(ring(h, w)):
                c = o + d * 0.0; k = r * z; cast(b, f"{name}n{j}{i}", hull([c + x * k, c - x * k, c + y * k, c - y * k, c + d * l * L * 0.45 + x * k * 0.8, c + d * l * L * 0.45 - x * k * 0.8, c + d * l * L * 0.45 + y * k * 0.8, c + d * l * L * 0.45 - y * k * 0.8, c + d * l * L], merge=1), STEEL, bone)
    drum("h", [(top - 0.015, 0.95 if grand == 1 else 0.8), (top + 0.02, 0.92 if grand == 1 else 0.78)], STEEL)
    drum("t", [(top + 0.02, 0.6), (0.8, 0.24)]); drum("k", [(0.785, 0.38), (0.815, 0.4), (0.84, 0.24)], STEEL); drum("e", [(0.835, 0.26), (1.0, 0.012)])


def add_spires(b):
    on = lambda phi, y, l=0.0: dome_at(phi, y, l)
    S = [("main", on(90, 0.0, -0.006), (0.0, 0.0, 1.0), 0.262, 0.029, 2), ("left", on(38, -0.08), (-0.72, -0.1, 0.78), 0.19, 0.0215, 1), ("right", on(142, -0.02), (0.68, 0.0, 0.8), 0.196, 0.022, 1),
         ("leftin", on(66, 0.12), (-0.36, 0.12, 1.0), 0.165, 0.0195, 1), ("rightin", on(112, 0.42), (0.34, 0.42, 1.0), 0.142, 0.018, 1), ("rear", on(82, 0.62), (-0.1, 0.72, 0.85), 0.13, 0.018, 1)]
    for nm, p, d, L, r, g in S:
        spire(b, nm, p, d, L, r, "body", g)
    for i, (phi, y, d, L) in enumerate(((14, -0.12, (-1, -0.12, 0.42), 0.074), (164, -0.1, (1, -0.1, 0.5), 0.088), (152, 0.58, (0.8, 0.7, 0.4), 0.075), (28, 0.6, (-0.8, 0.75, 0.42), 0.075), (90, 0.9, (0.0, 1, 0.45), 0.07))):
        spire(b, f"stud{i}", on(phi, y, 0.004), d, L, 0.0185, "body", 0)
    # moss at their feet, and a green seam of it over the crown with thorns in it
    rs = np.random.RandomState(4); n = 0
    for nm, p, d, L, r, g in S:
        for j in range(4 if g < 2 else 7):
            a = 2 * math.pi * j / (4 if g < 2 else 7) + rs.uniform(-0.4, 0.4); x, y = axes(d); o = p + (x * math.cos(a) + y * math.sin(a)) * r * 1.35 + unit(*d) * 0.004; b.add(f"moss{n}", moss(o, d, r * rs.uniform(0.7, 1.0), n, flat=0.55), MOSS if j % 2 else "#5E8440", "body", fuse=False, surface="leaf"); n += 1
    for j in range(13):
        t = j / 12; phi = 88 - 6 * math.sin(3 * t) - 10 * t; y = -0.08 - 0.52 * t; p = dome_at(phi, y, 0.012); m = unit(*((p - C) / R ** 2)); b.add(f"seam{j}", moss(p, m, 0.0135 * (1.15 - 0.45 * t), 40 + j, flat=0.6), MOSS if j % 2 else "#5E8440", "body", fuse=False, surface="leaf")
        if j % 3 == 1:
            s = np.cross(m, (0, 1, 0)); b.add(f"thorn{j}", hull([p + s * 0.004, p - s * 0.004, p + (0, 0.004, 0), p - (0, 0.004, 0), p + m * 0.027 + s * 0.01 * (-1) ** j], merge=0), "#6E9448", "body", fuse=False, surface="leaf")


# ==== the skirt of leaves, the roots =============================================================================================
SERRATE = [(0.0, 0.05), (0.2, 0.16), (0.42, 0.13), (0.3, 0.3), (0.5, 0.4), (0.33, 0.47), (0.42, 0.62), (0.22, 0.66), (0.24, 0.8), (0.1, 0.82), (0.0, 1.0)]


def leaf(b, name, p, d, n, L, w, tone, bend=0.25, bone="body"):
    """A jagged leaf, folded along its rib and bending over toward its point."""
    d = unit(*d); n = np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d)
    O = [(x * w * 1.0, y * L) for x, y in SERRATE] + [(-x * w * 0.94, y * L * 0.985 + 0.02 * L * (0 < y < 1)) for x, y in SERRATE[1:-1]][::-1]
    at = lambda u, v, l: p + s * np.asarray(u)[:, None] + d * np.asarray(v)[:, None] + n * (np.asarray(l) - bend * L * (np.asarray(v) / L) ** 2 - 0.32 * np.abs(np.asarray(u)))[:, None]
    V, F = cutout(at, O, 0.0, 0.0055, 0.06); u, v = (V - p) @ s / w, (V - p) @ d / L; c = srgb(tone)[None] * (0.66 + 0.5 * np.clip(v, 0, 1))[:, None] * (1 - 0.32 * (np.abs(u) < 0.035))[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(c, 0, 1), fuse=False, surface="leaf")


def add_leaves(b):
    rs = np.random.RandomState(2598); n = 0
    for z, r, up, L, count, off in ((0.075, 0.075, -78, 0.07, 9, 0.2), (0.112, 0.118, -66, 0.086, 13, 0.0), (0.142, 0.142, -44, 0.092, 17, 0.5), (0.168, 0.152, -20, 0.094, 19, 0.0), (0.19, 0.15, 12, 0.088, 19, 0.5), (0.206, 0.148, 34, 0.07, 14, 0.2)):
        for i in range(count):
            a = 2 * math.pi * (i + off) / count + rs.uniform(-0.08, 0.08); g = (math.degrees(a) + 180) % 360 - 180; o = np.array([math.sin(a), -math.cos(a) * 1.08, 0]); q = math.radians(up + rs.uniform(-10, 10))
            if abs(g) < 62 and z > 0.15:
                continue
            if abs(g) < 48 and z > 0.12:
                q = math.radians(-68)
            d = o * math.cos(q) + np.array([0, 0, math.sin(q)]); m = -o * math.sin(q) + np.array([0, 0, math.cos(q)]); d = d + np.cross((0, 0, 1.0), o) * rs.uniform(-0.22, 0.22)
            leaf(b, f"leaf{n}", o * r + (0, 0.008, z), d, m, L * rs.uniform(0.9, 1.2), 0.068 * rs.uniform(0.9, 1.15), (LEAF, LEAFLT, LEAF, LEAFDK, "#4A7A3A")[rs.randint(5)] if up > -60 else (LEAFDK, LEAF, LEAF)[rs.randint(3)]); n += 1


def add_beard(b):
    """The leaves that hang thick under the visor, before the dark of its mouth."""
    rs = np.random.RandomState(11)
    for i, (a, z, L) in enumerate(((-64, 0.158, 0.1), (-44, 0.146, 0.1), (-25, 0.15, 0.104), (-6, 0.142, 0.112), (13, 0.15, 0.108), (32, 0.144, 0.104), (52, 0.152, 0.104), (70, 0.16, 0.1), (-34, 0.118, 0.092), (-15, 0.112, 0.098), (4, 0.11, 0.1), (23, 0.114, 0.096), (42, 0.118, 0.09))):
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q) * 1.05, 0]); w = math.radians(-66 + rs.uniform(-6, 6)); r = 0.158 if i < 8 else 0.146
        leaf(b, f"beard{i}", o * r + (0, 0.004, z), o * math.cos(w) + np.array([rs.uniform(-0.12, 0.12), 0, math.sin(w)]), -o * math.sin(w) + np.array([0, 0, math.cos(w)]), L, 0.066, (LEAF, LEAFLT, "#4A7A3A")[i % 3] if i < 8 else LEAF, bend=0.12)


def add_roots(b):
    rs = np.random.RandomState(7); T = []
    for i, a in enumerate((-62, -48, 38, 52, 66, 100, 138, 168, 200, 228, 262, 284)):
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); s = np.array([math.cos(q), math.sin(q), 0]); L = rs.uniform(0.8, 1.1); w = rs.uniform(0.01, 0.018) * (-1) ** i
        T.append(([o * 0.115 + (0, 0, 0.135), o * 0.15 + (0, 0, 0.108), o * 0.158 + s * w + (0, 0, 0.075), o * 0.16 - s * w + (0, 0, 0.045), o * (0.17 + 0.012 * L) + s * w * 0.6 + (0, 0, 0.018), o * (0.19 + 0.012 * L) + s * w * 1.4 + (0, 0, 0.0145)], [0.0105, 0.0098, 0.0082, 0.0066, 0.0048, 0.0012]))
    ropes(b, "roots", T, "body", [ROOT, ROOTDK, "#7A6044"], seg=7, per=4)
    # the dry branch that has grown up past its cheek on the side the front camera sees
    ropes(b, "branch", [([(0.085, -0.155, 0.13), (0.112, -0.17, 0.158), (0.136, -0.166, 0.19), (0.139, -0.158, 0.222), (0.152, -0.15, 0.256)], [0.0125, 0.0118, 0.0098, 0.0075, 0.0015]), ([(0.137, -0.163, 0.2), (0.162, -0.15, 0.216), (0.184, -0.138, 0.214)], [0.0078, 0.006, 0.0012]), ([(0.139, -0.158, 0.224), (0.127, -0.163, 0.246), (0.126, -0.16, 0.264)], [0.0065, 0.0045, 0.001]), ([(0.165, -0.148, 0.216), (0.174, -0.146, 0.235)], [0.005, 0.001])], "body", [ROOT, "#7A6044"], seg=7, per=4)


# ==== the tendrils ===============================================================================================================
TENDRILS = [  # bone, its line, how much of its bone's turn its tip takes, where along it small spires stand
    ("vine0", [(-0.1, 0.02, 0.135), (-0.17, 0.03, 0.118), (-0.235, 0.025, 0.15), (-0.252, 0.01, 0.215), (-0.222, -0.005, 0.285), (-0.23, -0.02, 0.35), (-0.276, -0.035, 0.374), (-0.318, -0.05, 0.345), (-0.334, -0.06, 0.302)], 0.55, (0.76,)),
    ("vine1", [(-0.07, -0.08, 0.125), (-0.115, -0.13, 0.09), (-0.148, -0.172, 0.062), (-0.18, -0.196, 0.049), (-0.222, -0.202, 0.047)], 0.2, (0.7, 0.8)),
    ("vine2", [(0.055, -0.095, 0.125), (0.085, -0.155, 0.1), (0.1, -0.215, 0.066), (0.078, -0.262, 0.05), (0.03, -0.285, 0.047), (-0.02, -0.29, 0.047)], 0.2, (0.8,)),
    ("vine3", [(0.095, 0.05, 0.128), (0.15, 0.1, 0.092), (0.186, 0.138, 0.062), (0.226, 0.154, 0.049), (0.264, 0.144, 0.047)], 0.2, (0.66, 0.78)),
    ("vine4", [(0.1, 0.0, 0.14), (0.17, 0.005, 0.12), (0.232, 0.0, 0.15), (0.25, -0.005, 0.215), (0.218, 0.0, 0.29), (0.216, 0.005, 0.362), (0.258, 0.005, 0.402), (0.306, -0.005, 0.388), (0.334, -0.012, 0.356)], 0.55, (0.72,)),
]


def drill(b, name, p, d, L, r, bone):
    """The end of a tendril: a ringed iron drill, collar on collar down to its point, a few thorns round the first."""
    p, d = np.array(p, float), unit(*d); x, y = axes(d); m = 9
    ring = lambda h, w: [p + d * h * L + (x * math.cos(2 * math.pi * i / m) + y * math.sin(2 * math.pi * i / m)) * w * r for i in range(m)]
    for i, (h0, w0, h1, w1) in enumerate(((-0.1, 1.0, 0.05, 1.3), (0.05, 1.42, 0.13, 1.42), (0.11, 1.12, 0.26, 1.02), (0.25, 1.2, 0.32, 1.16), (0.3, 0.92, 0.45, 0.82), (0.44, 0.96, 0.5, 0.92), (0.49, 0.7, 0.62, 0.58), (0.61, 0.68, 0.655, 0.64), (0.65, 0.46, 1.0, 0.012))):
        cast(b, f"{name}{i}", hull(ring(h0, w0) + ring(h1, w1), merge=1), STEEL if i % 2 else "#585E58", bone, low=0.55, high=1.25)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3; o = x * math.cos(a) + y * math.sin(a); s = np.cross(d, o); c = p + d * 0.09 * L + o * r * 1.3; cast(b, f"{name}t{i}", hull([c + s * r * 0.32, c - s * r * 0.32, c + d * r * 0.36, c - d * r * 0.36, c + o * r * 1.05 - d * r * 0.5], merge=0), "#666C66", bone)


def add_tendrils(b):
    shares = []
    for i, (bone, P, most, stand) in enumerate(TENDRILS):
        n = 60; L = spline(P, n=n); q = np.linspace(0, 1, n); T, A, B = frames(L); rad = np.interp(q, [0, 0.25, 0.7, 1], [0.0285, 0.026, 0.0215, 0.0195]); nm = f"t{i}_"
        V, F = tube(L, rad, seg=14, per=1); k = np.concatenate([np.repeat(np.concatenate([[0, 0], np.arange(n), [n - 1, n - 1]]), 14), [0, n - 1]]).astype(int); m = (V - L[k]) / rad[k][:, None]
        s = np.cumsum(np.linalg.norm(np.diff(L, axis=0, prepend=L[:1]), axis=1)); joint = np.abs((s[k] / 0.052 + 0.5) % 1 - 0.5) < 0.05; c = patina(V, srgb(VINE)[None] * 1.0) * (0.72 + 0.42 * np.clip(m @ LIGHT, -0.4, 1))[:, None]; c[joint] *= 0.5
        b.add(nm + "stem", outward((V, F)), None, bone, tint=np.clip(c, 0, 1), fuse=False, surface="metal")
        drill(b, nm + "drill", L[-1], T[-1], 0.108 if most > 0.3 else 0.1, 0.0205, bone)
        for j, f in enumerate(stand):
            g = int(f * (n - 1)); up = np.array([0, 0, 1.0]); up = unit(*(up - T[g] * (up @ T[g]) * 0.7)); spire(b, f"{nm}sp{j}", L[g] + up * rad[g] * 0.7, up, 0.066 - 0.018 * j, 0.0125 - 0.003 * j, bone, 0)
        # creepers wound round it, with small leaves and thorns
        W = twined(L[3:-3:6], [0.031, 0.029, 0.0265, 0.0245], 0.0052, 2, 7.5 if most > 0.3 else 6.0, seed=30 + i, n=26); ropes(b, nm + "creeper", W, bone, [CREEPER, "#46642E"], seg=6, per=2)
        rs = np.random.RandomState(60 + i); X = []
        for j in range(15 if most > 0.3 else 10):
            Q = np.array(W[j % 2][0]); g = int((j + 1) / 17 * 24) if most > 0.3 else int((j + 1) / 12 * 24); p = Q[g]; near = np.argmin(((L - p) ** 2).sum(1)); o = unit(*(p - L[near])); d = unit(*(o + T[near] * rs.uniform(-0.9, 0.9) + (0, 0, 0.3)))
            s_ = unit(*np.cross(d, (0.52, -0.85, 0.17))); v = np.cross(s_, d); l = rs.uniform(0.022, 0.032); X.append(hull([p, p + d * l * 0.45 + s_ * l * 0.34, p + d * l * 0.45 - s_ * l * 0.34, p + d * l * 0.5 + v * l * 0.12, p + d * l * 0.5 - v * l * 0.1, p + d * l], merge=0))
        Vs, Fs, at = [], [], 0
        for x, f in X:
            Vs.append(x); Fs += [[z + at for z in g] for g in f]; at += len(x)
        b.add(nm + "leaflets", (np.vstack(Vs), Fs), LEAFLT, bone, fuse=False, surface="leaf")
        shares.append((nm, bone, L, most))
    return shares


def hang(b, ob, parts, shares):
    for nm, bone, L, most in shares:
        w = lambda V, L=L, most=most: most * smoothstep(0.12, 0.85, np.argmin(((V[:, None] - L[None]) ** 2).sum(2), axis=1) / (len(L) - 1))
        share(b, ob, parts, (nm,), {"body": lambda V, w=w: 1 - w(V), bone: w})


ALMOND = [(-1.0, -0.35), (-0.45, 0.35), (0.2, 0.85), (0.8, 0.85), (1.0, 0.3), (0.65, -0.55), (0.0, -0.95), (-0.6, -0.85)]


def look(u, v):
    r = np.sqrt((u - 0.05) ** 2 + (v * 0.75) ** 2); C_ = ramp(r, [(0, "#FFF0A0"), (0.32, "#FFD04A"), (0.62, AMBER), (1.0, "#E0701A")]); return C_


def ferrospire(src, out):
    k = Kit(src, coat="metal"); b = Bird(k); VOX = 0.0062
    add_helm(b); add_visor(b); add_spires(b); add_leaves(b); add_beard(b); add_roots(b); S = add_tendrils(b)
    parts = [dict(name=p["name"], V=p["V"]) for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(voxel=VOX, smooth=3, band=0.005, wband=0.03); hang(b, ob, parts, S)
    E = []
    for s in (1, -1):
        n = unit(0.16 * s, -1, 0.0); E.append((steady(k, np.array([0.0535 * s, -0.17, 0.2475]), n, reach=0.0024), n))
    def lay(state):
        lay_eyes(k, state, E, (0.0285, 0.0185), ALMOND, look, "#241C14", "#0A0603" if state in ("Open", "Fierce") else AMBER, rimwide=1.2, shut=1.0, line=0.26)
        glass(b, state, E, (0.0285, 0.0185), ALMOND, look, scale=0.94)
        for p in k.parts:
            p["bone"] = "body"                          # the glass is made for a head's bone; this face is the body's
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    ferrospire(*args())
