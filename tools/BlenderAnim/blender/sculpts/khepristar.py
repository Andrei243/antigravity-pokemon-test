# Khepristar (No. 2954 of our own, grown from Rabsca) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/khepristar.py -- <the export's Khepristar.glb> <out.glb>
#
# From its drawing: Rabsca's ball, still by far its largest mass, turned to a glowing gold sphere with rings round it like a planet's
# (the new feature), and its beetle grown to carry it: bent backward in a bow, so that its back looks ahead, a scarab's green
# wing-cases parted over a pale sun, the domed plate and the horned head with its two blank pale eyes above them, the ringed belly
# curling up behind; four long jointed legs hold the sphere and four stand under it. The rings are rolled about the way the front
# camera looks, so that both cameras see the same slanted ring; their high side is over the head.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, smoothstep, spline, sheet, outward, loop, axes, sibling, args
_gl = sibling("glacirune")
Bird, ramp = _gl.Bird, _gl.ramp
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
Limb = sibling("anomalorex").Limb
states = sibling("raitenko").states
eased = sibling("mephitarch").eased

GREEN, GREENLT, GREENDK, NIGHT = "#1D7048", "#41B67A", "#1A4840", "#232B48"
BELLY, BELLYDK, BELLYLT, SUN, EYE, INK = "#35524B", "#22303C", "#869A6A", "#F0E7A6", "#FFF3E2", "#0F1C1C"
BALL, BR = np.array([0.0, 0.0, 0.405]), 0.108                                      # the sphere
C = np.array([0.522, -0.853, 0.0])                                                 # the way to the front camera
LIT = (0.95, 0.62, 0.2)


def globe(c, r, n=40, m=64, d=(0, 0, 1.0)):
    """A ball of rings about the axis d: its shape and each point's direction from its middle."""
    a, e = axes(d); d = unit(*d); t = np.linspace(0, math.pi, n + 1)[1:-1]; f = np.linspace(0, 2 * math.pi, m, endpoint=False)
    D = np.vstack([(math.cos(q) * d + math.sin(q) * (np.cos(f)[:, None] * a + np.sin(f)[:, None] * e)) for q in t] + [d[None], -d[None]]); k = n - 1; F = []
    for i in range(k - 1):
        F += [[i * m + j, i * m + m + j, i * m + m + (j + 1) % m, i * m + (j + 1) % m] for j in range(m)]
    F += [[k * m, j, (j + 1) % m] for j in range(m)] + [[k * m + 1, (k - 1) * m + (j + 1) % m, (k - 1) * m + j] for j in range(m)]
    return outward((np.array(c, float) + D * r, F)), D


def add_sphere(b):
    """The gold sphere, its fire turning in slow clouds, and the two rings."""
    s, D = globe(BALL, BR, 44, 84); q = D * 3.1 + 0.9 * np.sin(D[:, [1, 2, 0]] * 3.7 + 1.0); q = q + 0.7 * np.sin(q[:, [2, 0, 1]] * 1.9 + 0.5)
    h = np.sin(q[:, 0] * 1.3 + 0.4) * np.cos(q[:, 1] * 1.2) + 0.55 * np.sin(q[:, 2] * 2.3 + q[:, 0]); t = np.clip(0.5 + 0.36 * h + 0.16 * D[:, 2], 0, 1)
    b.add("sphere", s, None, "body", tint=ramp(t, [(0, "#D48A2C"), (0.22, "#E6A238"), (0.42, "#F2C04A"), (0.6, "#FAD960"), (0.78, "#FFEC88"), (1, "#FFF7B8")]), fuse=False, glow=LIT)
    X = np.array([0.853, 0.522, 0]); w = math.radians(24); x, n = X * math.cos(w) - np.array([0, 0, 1.0]) * math.sin(w), np.array([0, 0, 1.0]) * math.cos(w) + X * math.sin(w); y = C
    def band(name, R, thick, stops, m=96):
        """A flat ring: R its stations from the inner edge to the outer, each with a colour."""
        a = np.linspace(0, 2 * math.pi, m, endpoint=False); V, col = [], []
        for h_, order in ((thick / 2, range(len(R))), (-thick / 2, range(len(R) - 1, -1, -1))):
            for i in order:
                V.append(BALL + R[i] * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) + n * h_ * (0.35 if i in (0, len(R) - 1) else 1.0)); col.append(np.tile(srgb(stops[i]), (m, 1)))
        k = len(V); F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % k) * m + (j + 1) % m, ((i + 1) % k) * m + j] for i in range(k) for j in range(m)]
        b.add(name, outward((np.vstack(V), F)), None, "body", tint=np.vstack(col), fuse=False, glow=(0.95, 0.7, 0.45))
    band("ringwide", [0.1665, 0.1695, 0.1755, 0.18, 0.186, 0.1895], 0.0095, ["#C08E58", "#E8C294", "#F6E2B8", "#FAECC8", "#E6BE90", "#BC8854"]); band("ringthin", [0.1455, 0.1485, 0.154, 0.157], 0.0085, ["#A8682C", "#F0B24E", "#FBD37C", "#A8682C"])


# --- the back that looks ahead: the wing-cases as one surface over x and z --------------------------------------------
ZT, LONG = 0.243, 0.152


def case(x, z, l=0.0):
    x, z, l = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float), np.asarray(l, float)); t = np.clip((ZT - z) / LONG, -0.1, 1.05); a = np.abs(x) / 0.072
    y = np.interp(t, [-0.1, 0, 0.15, 0.5, 0.85, 1.05], [-0.128, -0.134, -0.148, -0.158, -0.147, -0.124]) + 0.03 * a ** 2 + 0.022 * a ** 6
    return np.stack([x + np.sign(x) * l * 0.5 * a, y - l, z], -1)


def add_cases(b):
    T = [0, 0.1, 0.3, 0.55, 0.78, 0.92, 1.0]; inner = lambda t: np.interp(t, T, [0.0055, 0.003, 0.0035, 0.007, 0.0145, 0.022, 0.029]); outer = lambda t: np.interp(t, T, [0.05, 0.0615, 0.0705, 0.0715, 0.061, 0.0465, 0.034])
    nu, nv = 17, 30; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv) ** 0.95, indexing="ij"); X = inner(v) + (outer(v) - inner(v)) * u; Zz = ZT - LONG * v
    for s in (1, -1):
        V, F = sheet(lambda a, e: case(X * s, Zz), nu, nv, 0.0125); e = np.minimum(np.minimum(u, 1 - u) * 1.35, np.minimum(v * 2.2, (1 - v) * 1.7)).ravel(); g = np.clip(e / 0.5, 0, 1)
        shine = np.exp(-(((X - 0.052) / 0.008) ** 2 + ((Zz - 0.215) / 0.02) ** 2)).ravel(); cc = ramp(g, [(0, NIGHT), (0.2, GREENDK), (0.45, GREEN), (0.8, "#2C8F5C"), (1, "#349E68")]); cc = cc * (1 - 0.8 * shine[:, None]) + srgb("#7FD9A8") * 0.8 * shine[:, None]
        b.add(f"case{s}", outward((V, F)), None, "head", tint=np.vstack([cc, cc * 0.8]), fuse=False, surface="shell")
        # the pale sun, half on either case: a disc and five broad rays
        zs, r = 0.176, 0.034; edge = lambda z: float(inner((ZT - z) / LONG)) + 0.0025; O = []
        for a in np.linspace(90, -90, 17):
            z = zs + r * math.sin(math.radians(a)); O.append((max(r * math.cos(math.radians(a)), edge(z)), z))
        O += [(edge(z), z) for z in np.linspace(zs - r, zs + r, 9)[1:-1]]
        at = lambda p, q, l, s=s: case(np.asarray(p) * s, q, np.asarray(l) + 0.00625)
        b.add(f"sun{s}", cutout(at, O, 0.0022, 0.005, 0.02), SUN, "head", fuse=False, surface="shell")
        for i, (a, l) in enumerate(((70, 0.029), (36, 0.034), (0, 0.032), (-36, 0.032), (-68, 0.028))):
            w, w2 = math.radians(a), math.radians(a + (5 if i % 2 else -5)); d, p = np.array([math.cos(w), math.sin(w)]), np.array([-math.sin(w), math.cos(w)]); o = np.array([0.0, zs]); tip = o + np.array([math.cos(w2), math.sin(w2)]) * (r + 0.006 + l)
            Q = [o + d * (r + 0.0065) + p * 0.0082, o + d * (r + 0.0065) - p * 0.0082, o + d * (r + 0.006 + l * 0.5) - p * 0.0042, tip, o + d * (r + 0.006 + l * 0.5) + p * 0.0042]
            Q = [(min(max(q[0], edge(q[1])), float(outer((ZT - q[1]) / LONG)) - 0.004), q[1]) for q in Q]; b.add(f"ray{i}{s}", cutout(at, Q, 0.0022, 0.005, 0.02), SUN, "head", fuse=False, surface="shell")
    b.add("wedge", lick([case(0, 0.247, 0.006), case(0, 0.232, 0.0085), case(0, 0.213, 0.0055)], [0.014, 0.011, 0.001], (0, 1, 0), 0.5), GREEN, "head", fuse=False, surface="shell")


def glossy(b, name, shape, bone, lights=(), dark=NIGHT, mirror=False, way=(0.1, -0.75, 0.65)):
    """A piece of the shell: night in its shade, green, a green light on it; lights: (where, how wide, how strong)."""
    V, F = shape; c = (V.max(0) + V.min(0)) / 2; r = (V.max(0) - V.min(0)) / 2; N = (V - c) / np.maximum(r, 1e-6) ** 1.0; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); t = N @ unit(*way)
    cc = ramp(t, [(-0.75, dark), (-0.2, GREENDK), (0.25, GREEN), (0.75, "#2F9862"), (1.0, GREENLT)])
    for p, w, k in lights:
        q = (k * np.exp(-(((V - np.array(p)) / np.array(w)) ** 2).sum(1)))[:, None]; cc = cc * (1 - q) + srgb("#8CE8B8") * q
    b.add(name, shape, None, bone, tint=cc, fuse=False, mirror=mirror, surface="shell")


H = np.array([0.0, -0.118, 0.313])                                                 # the head, a third larger than drawn


def add_front(b):
    P = np.array([0, -0.098, 0.262]); V, F = ell((0, 0, 0), (0.0585, 0.05, 0.039), sub=4); V[:, 2] -= 0.012 * (V[:, 0] / 0.0585) ** 2 * (V[:, 2] < 0) * 1.0; V[:, 0] *= 1 + 0.1 * np.clip(-V[:, 2] / 0.039, -0.6, 1)
    glossy(b, "plate", outward((V + P, F)), "head", [((0.02, -0.146, 0.279), (0.011, 0.02, 0.0065), 0.75), ((-0.024, -0.14, 0.282), (0.008, 0.02, 0.0055), 0.6)])
    seam = lambda z: P[1] - 0.05 * math.sqrt(max(1 - ((z - P[2]) / 0.039) ** 2, 0)) - 0.0006
    b.add("seam", outward(tube([(0, seam(z), z) for z in np.linspace(0.292, 0.232, 7)], [0.0022] * 7, seg=6, per=2)), NIGHT, "head", fuse=False)
    glossy(b, "skull", ell(H, (0.035, 0.031, 0.026), sub=4), "head", [((0.004, -0.147, 0.322), (0.006, 0.02, 0.005), 0.5)]); glossy(b, "muzzle", ell(H + (0, -0.012, -0.014), (0.029, 0.026, 0.016), sub=3), "head"); glossy(b, "crown", ell(H + (0, 0.004, 0.018), (0.024, 0.022, 0.016), sub=3), "head")
    # A three-pointed crest on the brow, the branched horns, the small clubbed feelers
    for i, (x, z, w) in enumerate(((0, 0.05, 0.0085), (0.0135, 0.041, 0.0065), (-0.0135, 0.041, 0.0065))):
        b.add(f"crest{i}", lick([H + (x * 0.8, -0.018, 0.012), H + (x, -0.021, 0.03), H + (x * 1.05, -0.018, z)], [w * 1.2, w, 0.0008], (0, 1, 0), 0.8), GREENLT if not i else "#2F9862", "head", fuse=False, surface="shell")
    kw = dict(fuse=False, mirror=True, surface="shell"); q = lambda x, y, z: H + (x, y, z)
    b.add("horn", outward(tube([q(0.013, -0.006, 0.022), q(0.025, -0.012, 0.043), q(0.041, -0.018, 0.056), q(0.045, -0.02, 0.073), q(0.036, -0.021, 0.089)], [0.0095, 0.0085, 0.0075, 0.0058, 0.0014], seg=10, per=5)), GREEN, "head", **kw)
    b.add("tine", outward(tube([q(0.036, -0.016, 0.053), q(0.052, -0.02, 0.054), q(0.06, -0.022, 0.066)], [0.0066, 0.0056, 0.0014], seg=8, per=4)), GREEN, "head", **kw); b.add("tine2", outward(tube([q(0.043, -0.019, 0.068), q(0.053, -0.021, 0.076), q(0.054, -0.021, 0.086)], [0.005, 0.0042, 0.0012], seg=8, per=4)), GREEN, "head", **kw)
    b.add("feeler", outward(tube([q(0.03, -0.018, 0.012), q(0.055, -0.026, 0.019), q(0.073, -0.028, 0.026)], [0.0046, 0.004, 0.0044], seg=8, per=4)), GREENDK, "head", **kw); b.add("club", outward(tube([q(0.073, -0.028, 0.024), q(0.082, -0.029, 0.034), q(0.081, -0.029, 0.045)], [0.0048, 0.0074, 0.0045], seg=10, per=4)), "#2F9862", "head", **kw)


def add_belly(b):
    """The ringed underside, bowed back and up: each ring laps the next, its edge caught by the light."""
    P = [(0, -0.075, 0.222), (0, -0.045, 0.186), (0, -0.005, 0.166), (0, 0.045, 0.172), (0, 0.085, 0.205), (0, 0.108, 0.248), (0, 0.112, 0.285)]
    L = Limb(P, [0.04, 0.046, 0.047, 0.045, 0.039, 0.029, 0.008], [0.046, 0.052, 0.054, 0.052, 0.045, 0.034, 0.009], (0, -0.3, 1), n=90); nt, na = 82, 32; t = np.linspace(0, 1, nt); a = np.linspace(0, 360, na, endpoint=False); f = (t * 9.0) % 1.0; bump = 0.0052 * f ** 1.6 - 0.0025
    V, F = L.solid(nt=nt, na=na); V[:nt * na] = L.at(a[None].repeat(nt, 0), t[:, None].repeat(na, 1), (bump * np.clip((1 - t) * 6, 0, 1))[:, None]).reshape(-1, 3); g = np.concatenate([np.repeat(f, na), [0.5, 0.5]]); z = np.concatenate([np.tile(np.cos(np.radians(a)), nt), [0, 0]])
    c = ramp(g, [(0, BELLYDK), (0.12, BELLYDK), (0.3, BELLY), (0.78, "#41665A"), (0.9, BELLYLT), (1, BELLYLT)]) * (0.86 + 0.2 * z)[:, None]; b.add("belly", (V, F), None, "head", tint=c, fuse=False, surface="shell")
    for s in (90, -90):
        b.add(f"keel{s}", outward(tube([L.at(s, q, 0.0035) for q in np.linspace(0.12, 0.97, 16)], np.interp(np.linspace(0, 1, 16), [0, 0.5, 1], [0.0062, 0.0075, 0.003]), seg=8, per=2)), "#2A6B4C", "head", fuse=False, surface="shell")


def add_leg(b, name, bone, root, knee, ankle, tip, claw, r=1.0):
    """A long jointed leg: thigh, a spined shin, a foot of four beads and two hooks."""
    root, knee, ankle, tip, claw = (np.array(p, float) for p in (root, knee, ankle, tip, claw)); kw = dict(fuse=False, mirror=True, surface="shell"); R = 0.0088 * r
    def lit(shape, k=1.0):
        V, F = outward(shape); c = V.mean(0); return (V, F), ramp(np.clip((V - c)[:, 2] * 0 + (V[:, 1] * -0.5 + V[:, 2] * 0.5 + np.abs(V[:, 0])) % 1.0, 0, 1), [(0, GREEN), (1, GREEN)]) * k
    for nm, (p, q, r0, r1, r2) in (("thigh", (root, knee, 1.0, 1.35, 0.95)), ("shin", (knee, ankle, 0.95, 0.88, 1.15))):
        s, c = lit(tube([p, (p + q) / 2 + (0, 0, 0.003), q], [R * r0, R * r1, R * r2], seg=12, per=4)); b.add(name + nm, s, None, bone, tint=c * (0.95 if nm == "thigh" else 1.1), **kw)
    b.add(name + "knee", outward(ell(knee, (R * 1.22,) * 3, sub=2)), "#2F9862", bone, **kw); b.add(name + "hip", outward(ell(root, (R * 1.7,) * 3, sub=2)), GREENDK, bone, **kw)
    d = unit(*(ankle - knee)); o = np.array([1.0, -0.35, 0.15]); o = unit(*(o - d * (o @ d)))
    for i, f in enumerate((0.42, 0.68, 0.95)):
        p = knee + (ankle - knee) * f + o * R * 0.6; b.add(f"{name}spine{i}", lick([p - d * 0.004, p + o * R * 0.9 + d * 0.005, p + o * R * 1.7 + d * 0.014], [R * 0.62, R * 0.45, 0.0006], np.cross(o, d), 0.9), "#2F9862", bone, **kw)
    L = spline([ankle, (ankle + tip) / 2 + (claw - tip) * -0.25, tip], n=9)
    for i in range(4):
        p, q = L[i * 2], L[i * 2 + 2]; b.add(f"{name}bead{i}", outward(tube([p, q], [R * 0.56, R * 0.86 - i * 0.0004], seg=9, per=2)), GREEN if i % 2 else GREENDK, bone, **kw)
    e = unit(*(claw - tip)); w = unit(*np.cross(e, o))
    for s in (1, -1):
        b.add(f"{name}hook{s}", lick([tip, tip + e * 0.011 + w * 0.006 * s, claw + w * 0.0055 * s], [R * 0.6, R * 0.5, 0.0007], w, 0.9), INK, bone, **kw)


def add_legs(b):
    add_leg(b, "hold", "body", (0.043, -0.082, 0.252), (0.114, -0.108, 0.283), (0.119, -0.104, 0.348), (0.091, -0.076, 0.392), (0.081, -0.067, 0.412)); add_leg(b, "lift", "body", (0.046, 0.05, 0.196), (0.142, 0.05, 0.268), (0.143, 0.038, 0.352), (0.113, 0.026, 0.408), (0.1, 0.022, 0.428))
    add_leg(b, "fore", "leg{s}", (0.045, -0.052, 0.186), (0.094, -0.1, 0.176), (0.108, -0.122, 0.102), (0.129, -0.152, 0.065), (0.139, -0.164, 0.057), 1.08); add_leg(b, "hind", "hind{s}", (0.047, 0.022, 0.176), (0.138, 0.058, 0.2), (0.158, 0.082, 0.112), (0.186, 0.106, 0.066), (0.198, 0.115, 0.057), 1.08)


def khepristar(src, out):
    k = Kit(src, coat="shell"); b = Bird(k); b.add("core", ell((0, -0.07, 0.232), (0.036, 0.03, 0.03), sub=3), GREENDK, "head")
    add_sphere(b); add_belly(b); add_cases(b); add_front(b); add_legs(b); parts = [p for p in k.parts if not p["fuse"]]; ob = b.build(voxel=0.006, smooth=3)
    eased(ob, "head", "body", 0.35)                                                # the bearer nods with the sphere it holds, and little more
    at = len(k.surfaces[k.name][0])
    for p in parts:                                                                # a standing leg leaves the body at its hip and is its own by the knee
        n = len(p["V"]); g = p["bone"]
        if g[:3] in ("leg", "hin"):
            for i in range(at, at + n):
                v = ob.data.vertices[i].co; w = float(smoothstep(0.05, 0.1, abs(v[0]) + 0.35 * max(0.18 - v[2], 0))); ob.vertex_groups[g].add([i], max(w, 0.02), "REPLACE"); ob.vertex_groups["body"].add([i], 1 - max(w, 0.02), "REPLACE")
        at += n
    r = 0.0162; pale = lambda u, v: ramp(np.hypot(u, v), [(0, "#FFFFFF"), (0.55, EYE), (0.85, "#F6CFC4"), (1.0, "#C98F92")])
    def lay(state):
        lines = {"Shut": [[(-0.84, -0.02), (-0.45, -0.27), (0, -0.36), (0.45, -0.27), (0.84, -0.02)]], "Smile": [[(-0.84, -0.24), (-0.45, 0.08), (0, 0.2), (0.45, 0.08), (0.84, -0.24)]], "Squeeze": [[(-0.8, 0.0), (0, 0.24), (0.78, 0.5)], [(-0.8, 0.0), (0, -0.24), (0.78, -0.5)]], "Fierce": [[(-0.9, -0.24), (-0.45, 0.0), (0, 0.23), (0.45, 0.44), (0.72, 0.58)]]}.get(state, [])
        for s in (1, -1):
            d = unit(0.62 * s, -0.76, 0.1); p = H + np.array([0.0315 * s, -0.0165, 0.001]); shape, D = globe(p, r, 30, 44, d); x = unit(*np.cross((0, 0, 1.0), d)) * s; y = np.cross(d, x) * s; u, v = D @ x, D @ y; f = D @ d
            cc = pale(u, v) if state in ("Open", "Fierce") else np.tile(srgb("#2A8658"), (len(u), 1)); cc[(v > 0.23 + 0.5 * u) & (state == "Fierce")] = srgb("#2A8658"); cc[f < 0.12] = srgb(GREENDK); lit = state in ("Open", "Fierce"); b.add(f"eye{s}", shape, None, "head", tint=cc, fuse=False, surface="shell", glow=(0.9, 0.85, 0.75) if lit else None)
            for j, L in enumerate(lines):                                            # a closed eye's line, drawn on the ball itself
                Q = [p + (x * a + y * c + d * math.sqrt(max(1 - a * a - c * c, 0))) * r * 1.01 for a, c in spline([(a, c, 0) for a, c in L], per=5)[:, :2]]; b.add(f"line{s}{j}", outward(tube(Q, np.interp(np.linspace(0, 1, len(Q)), [0, 0.3, 0.7, 1], [0.0013, 0.0027, 0.0027, 0.0013]), seg=7, per=1)), INK, "head", fuse=False)
            if not lit:
                continue
            q = np.linspace(0, 2 * math.pi, 28, endpoint=False); b.add(f"eyerim{s}", outward(loop([p + d * r * 0.16 + (x * math.cos(a) + y * math.sin(a)) * r * 1.0 for a in q], 0.0028, seg=8, per=1)), GREENDK, "head", fuse=False, surface="shell")
    states(b, lay)
    for o in (o for o in bpy.data.objects if o.name.startswith("eyes.")):
        eased(o, "head", "body", 0.35)
    k.export(out)


if __name__ == "__main__":
    khepristar(*args())
