# Seasonstag (No. 2586 of our own, grown from Sawsbuck) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/seasonstag.py -- <the export's Seasonstag.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2586-Seasonstag.jpg): Sawsbuck grown into a great stag of one deep
# brown with a white mane down its throat and breast; and its antlers grown into four boughs, a season to each: on its
# left a long bough of blossom and one thick with green leaves, on its right one red and gold with autumn and a long
# black one under snow and hung with ice. Everything is measured in the model's own height, antlers and all.
# `leaves` (a crown of leaves over a fused mass) and `bough` (a limb with its smaller limbs) are used through
# sibling("seasonstag").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, spread, smoothstep, inside, outward, volume, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
states = sibling("raitenko").states
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
so = sibling("somnarna")
wood = sibling("glaciarbor").wood
flap = sibling("muralist").flap
cling = sibling("prismaria").cling

COAT, DARK, LIT, WHITE, SHADE, BUFF = "#644535", "#45302A", "#7A5744", "#F2EDE6", "#CDBFB8", "#CDB8AA"
HOOF, NOSE, INK = "#2B2628", "#2A2224", "#1E1618"
BARK = ("#2E1E1A", "#573929", "#7A543C"); BLACK = ("#15171C", "#30343C", "#565C68")
SNOW, SNOW2, ICE = "#F4F8FD", "#C9D8EA", "#B7DCEE"
X, FY, HY = 0.062, -0.122, 0.148                              # the legs: out, the fore pair's place and the hind pair's
H, HR = np.array([0, -0.205, 0.615]), np.array([0.056, 0.064, 0.054])


def add_body(b):
    b.add("chest", ell((0, -0.115, 0.365), (0.094, 0.115, 0.118)), COAT, "body")
    b.add("barrel", ell((0, 0.02, 0.352), (0.09, 0.17, 0.106)), COAT, "body")
    b.add("rump", ell((0, 0.145, 0.366), (0.09, 0.102, 0.102)), COAT, "body")
    b.add("wither", ell((0, -0.09, 0.44), (0.05, 0.085, 0.05)), COAT, "body")
    b.add("neck", tube([(0, -0.13, 0.415), (0, -0.165, 0.49), (0, -0.185, 0.56), (0, -0.192, 0.61)], [0.094, 0.077, 0.06, 0.05]), COAT, "head")
    b.add("head", ell(H, HR), COAT, "head")
    b.add("face", tube([H + (0, -0.02, -0.004), H + (0, -0.075, -0.02), H + (0, -0.118, -0.034)], [0.046, 0.0365, 0.0295]), COAT, "head")
    b.add("jaw", tube([H + (0, 0.0, -0.026), H + (0, -0.06, -0.042), H + (0, -0.108, -0.05)], [0.036, 0.0275, 0.021]), COAT, "head")
    for nm, bone, y in (("fore", "leg{s}", FY), ("hind", "hind{s}", HY)):
        fore = nm == "fore"
        if fore:
            b.add("shoulder", ell((X - 0.004, y + 0.004, 0.315), (0.05, 0.068, 0.108), rot=(-8, 0, 0)), COAT, bone, mirror=True)
            P, R = [(X, y + 0.004, 0.26), (X + 0.004, y + 0.012, 0.195), (X + 0.005, y + 0.002, 0.148), (X + 0.006, y + 0.004, 0.09), (X + 0.007, y - 0.004, 0.045)], [0.046, 0.0335, 0.0325, 0.0235, 0.026]
        else:
            b.add("thigh", ell((X - 0.004, y + 0.012, 0.305), (0.054, 0.09, 0.115), rot=(14, 0, 0)), COAT, bone, mirror=True)
            P, R = [(X, y - 0.004, 0.25), (X + 0.004, y + 0.03, 0.195), (X + 0.005, y + 0.066, 0.147), (X + 0.006, y + 0.05, 0.09), (X + 0.007, y + 0.03, 0.045)], [0.056, 0.0365, 0.0305, 0.0235, 0.026]
        b.add(nm + "leg", tube(P, R), COAT, bone, mirror=True)
        yy = P[-1][1]
        for g in (-1, 1):                                                         # two toes to a hoof, and a spur behind
            x = X + 0.007 + 0.0125 * g
            b.add(f"{nm}hoof{g}", hull([(x + a * 0.0135, yy + c, z) for a, c, z in ((-1, 0.016, 0.0), (1, 0.016, 0.0), (-1, -0.036, 0.0), (0.7 * -g, -0.048, 0.0), (1, -0.034, 0.0), (-0.85, 0.012, 0.034), (0.85, 0.012, 0.034), (-0.8, -0.022, 0.035), (0.8, -0.022, 0.035))]), HOOF, bone, fuse=False, mirror=True, surface="shell")
            b.add(f"{nm}spur{g}", lick([(x, yy + 0.018, 0.062), (x, yy + 0.03, 0.05), (x, yy + 0.034, 0.036)], [0.0095, 0.0085, 0.002], (1, 0, 0), 0.8), HOOF, bone, fuse=False, mirror=True, surface="shell")
    b.paint(lambda P: 0.4 * smoothstep(0.42, 0.48, P[:, 2]) * (P[:, 1] > -0.1), LIT, on=["barrel", "rump", "wither"])
    b.paint(lambda P: 0.65 * smoothstep(0.22, 0.05, P[:, 2]), DARK, on=["foreleg", "hindleg"])
    b.paint(lambda P: 0.55 * inside(P[:, 1] + 0.115 - 0.35 * (P[:, 2] - 0.42), 0.04) * (P[:, 2] > 0.4) * (P[:, 2] < 0.58), DARK, on=["neck"])
    b.paint(lambda P: inside(P[:, 2] - 0.262 - 0.006 * np.sin(P[:, 1] * 90), 0.006) * inside(np.abs(P[:, 0]) - 0.06, 0.008) * (np.abs(P[:, 1] - 0.02) < 0.16), SHADE, on=["barrel", "chest", "rump"])
    b.paint(lambda P: inside(np.hypot(P[:, 0] / 0.05, (P[:, 2] - 0.34) / 0.075) - 1, 0.1) * (P[:, 1] > 0.19), WHITE, on=["rump", "thigh"])
    # a pale muzzle under a dark nose, and the chin
    q = lambda P: P - H
    b.paint(lambda P: inside(q(P)[:, 1] + 0.108 + 0.55 * np.clip(q(P)[:, 2] + 0.035, -0.05, 0.05), 0.004) * (P[:, 2] < H[2] + 0.02), BUFF, on=["face", "jaw"])
    b.paint(lambda P: inside(q(P)[:, 2] + 0.054 + 0.25 * (q(P)[:, 1] + 0.1), 0.004) * (q(P)[:, 1] < -0.02) * (P[:, 2] > 0.52), WHITE, on=["face", "jaw", "neck", "head"])


def add_face(b, tree):
    b.add("nose", ell(H + (0, -0.137, -0.018), (0.0245, 0.0165, 0.0165), deform=lambda V: V * np.stack([1 + 0.25 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        Q = spline([np.array(tree.find_nearest(Vector(H + np.array(p) * (s, 1, 1)))[0]) for p in ((0.001, -0.15, -0.05), (0.018, -0.14, -0.052), (0.032, -0.11, -0.046), (0.036, -0.085, -0.036))], n=12)
        b.add(f"mouth{s}", outward(tube(Q, np.interp(np.linspace(0, 1, 12), [0, 0.5, 1], [0.0026, 0.0032, 0.0014]), seg=6, per=1)), "#33201E", "head", fuse=False)
    # the ears, held out to the sides, pale within
    P = [(0.04, -0.188, 0.638), (0.072, -0.182, 0.652), (0.11, -0.176, 0.657), (0.146, -0.172, 0.65)]; n = unit(0.1, -0.88, 0.42)
    V, F = flap(P, [0.014, 0.028, 0.03, 0.0225, 0.002], 0.0085, (0, 0.4, 1)); b.add("ear", (V, F), COAT, "ear{s}", fuse=False, mirror=True)
    V, F = flap([np.array(p) + n * 0.0062 for p in ((0.056, -0.186, 0.644), (0.08, -0.182, 0.652), (0.11, -0.177, 0.655), (0.136, -0.173, 0.651))], [0.009, 0.0175, 0.02, 0.013, 0.002], 0.0055, (0, 0.4, 1)); b.add("lining", (V, F), BUFF, "ear{s}", fuse=False, mirror=True)
    for i, (x, z, l) in enumerate(((0.062, 0.64, 0.04), (0.074, 0.634, 0.036), (0.056, 0.652, 0.034))):
        p = np.array([x, -0.192, z]); b.add(f"earfur{i}", lick([p, p + (l * 0.5, -0.006, 0.002), p + (l, -0.004, 0.006 - 0.004 * i)], [0.0065, 0.006, 0.0012], (0, -1, 0.3), 0.6), WHITE, "ear{s}", fuse=False, mirror=True)


def add_mane(b, tree):
    """The white beard: rows of locks from the throat down the breast to between the forelegs, each row over the one below."""
    n = 0
    for r, (z, wide, count, l, w) in enumerate(((0.3, 26, 3, 0.1, 0.026), (0.345, 38, 5, 0.125, 0.027), (0.4, 48, 6, 0.135, 0.028), (0.455, 54, 7, 0.135, 0.027), (0.505, 58, 7, 0.115, 0.025), (0.545, 58, 5, 0.085, 0.022))):
        for i in range(count):
            z = z + 0.011 * math.sin(n * 4.1); a = math.radians(-wide + 2 * wide * (i + (0.25 if r % 2 else 0)) / (count - 1 + (0.25 if r % 2 else 0))); y0 = np.interp(z, [0.29, 0.42, 0.55], [-0.11, -0.13, -0.185]); o = np.array([math.sin(a), -math.cos(a), 0]); q = tree.ray_cast(Vector(np.array([0, y0, z]) + o * 0.4), Vector(-o))
            if q[0] is None:
                continue
            p, m = np.array(q[0]), np.array(q[1]); d = np.array([math.sin(a) * 0.25, -0.02, -1.0]); d = unit(*(d - m * (d @ m))); L = l * (1 + 0.14 * math.sin(n * 2.3)); e = abs(a) / math.radians(wide)
            V, F = lick([p - d * L * 0.3 - m * 0.004, p + d * L * 0.15 + m * 0.012, p + d * L * 0.6 + m * 0.013, p + d * L + m * (0.012 + 0.008 * e) + np.array([math.sin(a), 0, 0]) * 0.012 * e], [w * 0.7, w, w * 0.72, 0.0014], m, 0.5)
            k = np.clip((V - p) @ d / L, 0, 1); b.add(f"mane{n}", (V, F), None, "head" if z > 0.44 else "body", tint=ramp(k, [(0, "#C6C0B2"), (0.35, "#EAE5D8"), (1, "#F6F3E9")]) * (0.92, 1.0, 0.965)[n % 3], fuse=False); n += 1
    for i, (y, z, d, l) in enumerate(((-0.128, 0.575, (0.25, 0.6, -0.7), 0.05), (-0.118, 0.535, (0.3, 0.7, -0.7), 0.055), (-0.095, 0.49, (0.2, 0.8, -0.55), 0.055), (-0.06, 0.475, (0.2, 1, -0.2), 0.05))):      # dark points down the nape to the withers
        for s in (1, -1):
            p = np.array(tree.find_nearest(Vector((0.012 * s, y + 0.03, z)))[0]); d_ = unit(d[0] * s * 0.6, d[1], d[2]); b.add(f"nape{i}{s}", lick([p - d_ * 0.02, p + d_ * l * 0.4 + (0, 0.004, 0.002), p + d_ * l + (0, 0.008, 0.004)], [0.014, 0.014, 0.0014], (0, 0.7, 0.6), 0.6), "#543A2F", "head" if i < 2 else "body", fuse=False)
    T = [((0, 0.225, 0.425), (0, 0.262, 0.415), (0.004, 0.28, 0.37), (0.006, 0.276, 0.32)), ]
    b.add("tail", lick(T[0], [0.026, 0.032, 0.027, 0.002], (0, 1, 0.2), 0.6), COAT, "tail", fuse=False)
    for s in (1, -1):
        b.add(f"tailside{s}", lick([(0.008 * s, 0.232, 0.418), (0.022 * s, 0.257, 0.4), (0.024 * s, 0.266, 0.36), (0.012 * s, 0.268, 0.328)], [0.018, 0.021, 0.016, 0.002], (0, 1, 0.2), 0.6), "#543A2E", "tail", fuse=False)


# --- the boughs ------------------------------------------------------------------------------------------------------
def bough(b, name, limbs, bone, tones, twist=0.5):
    """A limb and its smaller limbs: rows of (points, radii); gives each one's line, radii and tangents."""
    return [wood(b, f"{name}{i}", P, R, bone, ridges=5 if i == 0 else 4, twist=twist, seg=16 if i == 0 else 12, per=5, tones=tones, seed=i) for i, (P, R) in enumerate(limbs)]


def leaves(b, name, masses, tones, core, bone, size, per, seed, sharp=0.62, wide=0.36, lift=0.55, voxel=0.013, extra=()):
    """A crown of leaves: masses (middle, radius) fused into one lobed body, dark in its folds, and leaves strewn over it
    that lie outward and up, their colour going from the first of tones low and within to the last high and without."""
    C, R = np.array([m[0] for m in masses], float), np.array([m[1] for m in masses]); rs = np.random.RandomState(seed)
    for i, (c, r) in enumerate(masses):
        V, F = ell(c, (r, r * 0.82, r), sub=3); k = np.clip(((V - c) / r) @ unit(0.15, -0.5, 0.85) * 0.5 + 0.5, 0, 1)
        b.add(f"{name}mass{i}", (V, F), None, bone, tint=srgb(core) * (0.65 + 0.5 * k)[:, None], fuse=False, surface="leaf")
    Vs, Fs, Cs, at, kept = [], [], [], 0, []; lo, mid, hi = (srgb(t) for t in tones); z0, z1 = (C[:, 2] - R).min(), (C[:, 2] + R).max()
    def put(p, m, l):
        nonlocal at
        w = m * 0.55 + np.array([rs.uniform(-0.8, 0.8), rs.uniform(-0.5, 0.3), rs.uniform(-0.1, 0.9)]); w = unit(*(w - m * (w @ m) * (1 - lift))); x = np.cross(w, m); x = unit(*x) if np.linalg.norm(x) > 1e-3 else np.array([1.0, 0, 0]); u = np.cross(x, w); h = l * wide; p = p - m * l * 0.14
        V = np.array([p, p + w * l * 0.32 + x * h * 0.9, p + w * l * 0.32 - x * h * 0.9, p + w * l * sharp + x * h * 0.78, p + w * l * sharp - x * h * 0.78, p + w * l - u * l * 0.06, p + w * l * 0.45 + u * l * 0.16, p + w * l * 0.45 - u * l * 0.09])
        F = [[0, 1, 6], [1, 3, 6], [3, 5, 6], [5, 4, 6], [4, 2, 6], [2, 0, 6], [1, 0, 7], [3, 1, 7], [5, 3, 7], [4, 5, 7], [2, 4, 7], [0, 2, 7]]
        if volume(V, F) < 0:
            F = [f[::-1] for f in F]
        k = np.clip(0.5 * (m[2] * 0.5 + 0.5) + 0.35 * (p[2] - z0) / (z1 - z0) - 0.2 * m[1] + rs.uniform(-0.32, 0.32), 0, 1); c = lo + (mid - lo) * k * 2 if k < 0.5 else mid + (hi - mid) * (k * 2 - 1)
        Vs.append(V); Fs.extend([[q + at for q in f] for f in F]); at += 8; Cs.append(np.stack([c * 0.72, c * 0.95, c * 0.95, c, c, c * 1.12, c * 0.84, c * 0.7]))
    for i, (c, r) in enumerate(masses):
        for d in spread(int(per * (r / R.max()) ** 2), i * 1.3):
            p = np.array(c) + d * (r, r * 0.82, r); m = unit(*(d / (1, 0.82, 1)))
            if any(np.linalg.norm((p - C[j]) / (R[j], R[j] * 0.82, R[j])) < 0.93 for j in range(len(R)) if j != i) or any(((p - q) ** 2).sum() < (size * 0.3) ** 2 for q in kept):
                continue
            kept.append(p); put(p, m, size * rs.uniform(0.8, 1.25))
    for p, m in extra:
        put(np.array(p, float), unit(*m), size * 1.05)
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="leaf")


def flower(b, name, p, n, r, bone, turn):
    """A cherry blossom of five broad petals, rose at its heart."""
    p, n = np.array(p, float), unit(*n); x = np.cross(n, (0, 0, 1.0)); x = unit(*x) if np.linalg.norm(x) > 1e-3 else np.array([1.0, 0, 0]); y = np.cross(n, x); Vs, Fs, Cs, at = [], [], [], 0
    for i in range(5):
        a = turn + 2 * math.pi * i / 5; d = x * math.cos(a) + y * math.sin(a); s = np.cross(n, d)
        V, F = hull([p + d * r * 0.06, p + d * r * 0.55 + s * r * 0.44 + n * r * 0.14, p + d * r * 0.55 - s * r * 0.44 + n * r * 0.14, p + d * r + s * r * 0.26 + n * r * 0.22, p + d * r - s * r * 0.26 + n * r * 0.22, p + d * r * 0.55 - n * r * 0.06, p + d * r * 0.5 + n * r * 0.27], merge=0)
        k = np.clip((V - p) @ d / r, 0, 1); Vs.append(V); Fs += [[q + at for q in f] for f in F]; at += len(V); Cs.append(ramp(k, [(0, "#E06A8C"), (0.45, "#F5A9BE"), (1, "#FCD6DE")]))
    V, F = ell(p + n * r * 0.2, (r * 0.2,) * 3, sub=1); Vs.append(V); Fs += [[q + at for q in f] for f in F]; Cs.append(np.tile(srgb("#D8486E"), (len(V), 1)))
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.vstack(Cs), fuse=False, surface="leaf")


def add_antlers(b):
    hb = "head"
    # spring: the long bough out on the left, in blossom
    S = bough(b, "spring", [([(-0.026, -0.19, 0.65), (-0.075, -0.176, 0.672), (-0.18, -0.168, 0.684), (-0.285, -0.165, 0.705), (-0.365, -0.165, 0.757), (-0.392, -0.16, 0.832), (-0.37, -0.155, 0.95)], [0.0235, 0.0215, 0.019, 0.0165, 0.0145, 0.0115, 0.005]), ([(-0.185, -0.168, 0.682), (-0.265, -0.185, 0.652), (-0.345, -0.195, 0.64)], [0.0135, 0.011, 0.005]), ([(-0.27, -0.166, 0.699), (-0.37, -0.18, 0.698), (-0.47, -0.19, 0.725)], [0.0135, 0.0115, 0.005]),
                            ([(-0.36, -0.165, 0.752), (-0.435, -0.17, 0.79), (-0.485, -0.175, 0.868)], [0.0135, 0.0115, 0.005]), ([(-0.388, -0.162, 0.81), (-0.335, -0.17, 0.85), (-0.308, -0.17, 0.91)], [0.0115, 0.0095, 0.005]), ([(-0.14, -0.168, 0.68), (-0.175, -0.175, 0.715), (-0.185, -0.175, 0.742)], [0.011, 0.009, 0.0045])], hb, BARK)
    for i, (l, t, r, o) in enumerate(((0, 0.42, 0.032, (0.1, -1, 0.5)), (0, 0.56, 0.034, (0.3, -1, 0.1)), (0, 0.66, 0.031, (0.5, -1, 0.5)), (0, 0.78, 0.035, (0.2, -1, 0.1)), (0, 0.9, 0.032, (0.1, -1, 0.3)), (1, 0.45, 0.031, (0.1, -1, -0.2)), (1, 0.92, 0.033, (0, -1, 0.1)), (2, 0.5, 0.034, (0.1, -1, 0.3)), (2, 0.85, 0.033, (-0.2, -1, 0.2)), (3, 0.42, 0.034, (0.1, -1, 0.2)), (3, 0.8, 0.034, (-0.2, -1, 0.2)), (4, 0.6, 0.031, (0.3, -1, 0.2)), (5, 0.85, 0.031, (0.2, -1, 0.4)),
                                      (0, 0.5, 0.032, (-0.2, 1, 0.3)), (0, 0.7, 0.034, (0, 1, 0.2)), (0, 0.86, 0.033, (0.1, 1, 0.1)), (1, 0.7, 0.032, (0, 1, 0)), (2, 0.65, 0.034, (0, 1, 0.3)), (3, 0.6, 0.034, (-0.1, 1, 0.2)))):
        P, R, T = S[l]; j = int(t * (len(P) - 1)); o = unit(*o); o = unit(*(o - T[j] * (o @ T[j]) * 0.6)); flower(b, f"flower{i}", P[j] + o * (R[j] * 0.8 + 0.004) + (0, 0, 0.016 * (-1) ** i), o, r * 0.86, hb, i * 0.9)
    for i, (P, R, T) in enumerate(S):
        p, d = P[-1], T[-1]; b.add(f"bud{i}", lick([p - d * 0.008, p + d * 0.008, p + d * 0.03], [0.0085, 0.0105, 0.0012], (0, 1, 0), 0.9), "#86B24A", hb, fuse=False, surface="leaf")
    # summer: the inner bough of the left, thick with leaves
    bough(b, "summer", [([(-0.07, -0.176, 0.672), (-0.125, -0.155, 0.73), (-0.165, -0.14, 0.81), (-0.165, -0.135, 0.9)], [0.0185, 0.0165, 0.0135, 0.006]), ([(-0.118, -0.158, 0.722), (-0.16, -0.17, 0.765), (-0.195, -0.172, 0.79)], [0.0115, 0.0095, 0.004])], hb, BARK)
    leaves(b, "green", [((-0.09, -0.135, 0.742), 0.034), ((-0.13, -0.128, 0.77), 0.04), ((-0.172, -0.125, 0.805), 0.045), ((-0.196, -0.123, 0.852), 0.046), ((-0.186, -0.122, 0.9), 0.047), ((-0.15, -0.12, 0.94), 0.044), ((-0.112, -0.12, 0.958), 0.034)], ("#1E4A26", "#357A35", "#6DB04A"), "#1B4022", hb, 0.044, 95, 3, extra=[((-0.21, -0.12, 0.945), (-0.5, 0, 1)), ((-0.085, -0.12, 0.975), (0.8, 0, 0.7)), ((-0.245, -0.12, 0.86), (-1, 0, 0.3)), ((-0.21, -0.12, 0.775), (-1, 0, -0.3)), ((-0.055, -0.13, 0.765), (0.7, -0.2, 0.8))])
    # autumn: the inner bough of the right
    bough(b, "autumn", [([(0.05, -0.18, 0.664), (0.09, -0.16, 0.73), (0.118, -0.145, 0.8), (0.092, -0.135, 0.89)], [0.0195, 0.0165, 0.0135, 0.006]), ([(0.116, -0.146, 0.79), (0.155, -0.15, 0.84), (0.168, -0.15, 0.895)], [0.0115, 0.0095, 0.004])], hb, BARK)
    leaves(b, "red", [((0.1, -0.13, 0.745), 0.034), ((0.132, -0.122, 0.782), 0.04), ((0.152, -0.12, 0.828), 0.043), ((0.172, -0.12, 0.876), 0.042), ((0.182, -0.12, 0.925), 0.036), ((0.106, -0.12, 0.856), 0.036), ((0.078, -0.123, 0.9), 0.037), ((0.062, -0.125, 0.942), 0.028)], ("#A82A1C", "#DB5420", "#F2A32E"), "#8E2418", hb, 0.046, 90, 8, sharp=0.6, wide=0.42, extra=[((0.04, -0.12, 0.975), (-0.5, 0, 1)), ((0.195, -0.12, 0.965), (0.3, 0, 1)), ((0.222, -0.12, 0.89), (1, 0, 0.3)), ((0.195, -0.12, 0.8), (1, 0, 0.1)), ((0.035, -0.12, 0.9), (-1, 0, 0.3))])
    # winter: the long black bough out on the right, under snow and hung with ice
    W = bough(b, "winter", [([(0.026, -0.19, 0.65), (0.085, -0.176, 0.672), (0.175, -0.15, 0.69), (0.275, -0.1, 0.73), (0.34, -0.07, 0.8), (0.34, -0.055, 0.87), (0.295, -0.055, 0.955)], [0.0235, 0.022, 0.0205, 0.019, 0.017, 0.0135, 0.005]), ([(0.17, -0.151, 0.69), (0.26, -0.155, 0.665), (0.35, -0.15, 0.69)], [0.015, 0.0135, 0.0045]), ([(0.268, -0.1, 0.728), (0.37, -0.08, 0.752), (0.44, -0.07, 0.82)], [0.0165, 0.014, 0.0045]),
                            ([(0.342, -0.066, 0.81), (0.41, -0.055, 0.862), (0.455, -0.05, 0.93)], [0.0155, 0.013, 0.0045]), ([(0.415, -0.055, 0.868), (0.425, -0.052, 0.93), (0.41, -0.05, 0.98)], [0.0115, 0.0095, 0.004]), ([(0.2, -0.143, 0.7), (0.235, -0.15, 0.755), (0.262, -0.15, 0.8)], [0.0125, 0.0105, 0.004]), ([(0.344, -0.057, 0.855), (0.366, -0.057, 0.905), (0.362, -0.057, 0.965)], [0.0115, 0.0095, 0.004])], hb, BLACK)
    for i, (l, a, c) in enumerate(((0, 0.2, 0.42), (0, 0.47, 0.63), (0, 0.7, 0.8), (1, 0.12, 0.68), (2, 0.1, 0.62), (3, 0.12, 0.58), (5, 0.35, 0.8), (6, 0.2, 0.7), (4, 0.15, 0.6))):       # snow lying along the upper side
        P, R, T = W[l]; m = len(P) - 1; j = np.linspace(a * m, c * m, 9); q = np.stack([np.interp(j, np.arange(m + 1), P[:, e]) for e in range(3)], 1); r = np.interp(j, np.arange(m + 1), R); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
        up = np.array([-0.1, -0.35, 1.0]); u = up - t * (t @ up)[:, None]; u /= np.linalg.norm(u, axis=1, keepdims=True); g = np.array([0.35, 0.95, 1.1, 0.88, 1.12, 0.95, 1.08, 0.85, 0.35]) * r * 1.02 + 0.002
        V, F = tube(q + u * (r * 0.62)[:, None], g, seg=10, per=2); k = np.clip(0.5 + (V - np.repeat(q[4:5], len(V), 0)) @ np.array([0, -0.3, 0.9]) / 0.04, 0, 1); b.add(f"snow{i}", outward((V, F)), None, hb, tint=srgb(SNOW2) * (1 - k)[:, None] + srgb(SNOW) * k[:, None], fuse=False, surface="skin")
    for i, (l, t, L) in enumerate(((1, 0.35, 0.05), (1, 0.55, 0.066), (1, 0.75, 0.042), (0, 0.42, 0.046), (2, 0.35, 0.05), (2, 0.6, 0.06), (3, 0.35, 0.046), (3, 0.62, 0.055), (0, 0.72, 0.04), (3, 0.85, 0.04))):
        P, R, T = W[l]; j = int(t * (len(P) - 1)); p = P[j] - np.array([0, 0, R[j] * 0.5]); V, F = tube([p, p - (0, 0, L * 0.45), p - (0, 0, L)], [0.0088, 0.0066, 0.001], seg=7, per=2)
        b.add(f"ice{i}", outward((V, F)), None, hb, tint=ramp((p[2] - V[:, 2]) / L, [(0, SNOW2), (0.5, ICE), (1, "#E6F6FC")]), fuse=False, surface="shell")
    # and the bare brow tines, one to a side
    for s, tn in ((-1, BARK), (1, BARK)):
        for i, (P, R) in enumerate((([(0.034, -0.196, 0.655), (0.062, -0.225, 0.69), (0.066, -0.23, 0.74), (0.046, -0.215, 0.782)], [0.0155, 0.0135, 0.01, 0.0035]), ([(0.085, -0.178, 0.672), (0.102, -0.21, 0.71), (0.1, -0.215, 0.755), (0.088, -0.205, 0.79)], [0.0125, 0.0115, 0.0085, 0.003]))):
            wood(b, f"tine{s}{i}", [np.array(p) * (s, 1, 1) for p in P], R, hb, ridges=4, seg=12, per=5, tones=tn, seed=i)
        b.add(f"burr{s}", ell((0.027 * s, -0.192, 0.652), (0.0275, 0.027, 0.013), sub=3), BARK[1], hb, fuse=False, surface="shell")


def seasonstag(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 1.46)
    add_body(b); whole = b.skin(0.0085)
    add_face(b, whole); add_mane(b, whole); add_antlers(b)
    parts = [p for p in k.parts if not p["fuse"]]; ob = b.build(voxel=0.0085, smooth=5, band=0.006, wband=0.035)
    cling(b, ob, parts, ("mane", "nape"))                             # the beard bends with the neck under it
    a, h = 0.0215, 0.0185; E = [so.Face(whole, H + (0.047, -0.034, 0.012), (0.8, -0.58, 0.14), s) for s in (1, -1)]
    smooth = lambda O: [tuple(q) for q in spline([(u, v, 0) for u, v in O], per=4, closed=True)[:, :2]]
    ring = smooth([(x * a, y * h) for x, y in [(-1.75, -0.75), (-1.2, 0.35), (-0.5, 1.2), (0.4, 1.5), (1.2, 1.15), (1.6, 0.35), (1.1, -0.75), (0.2, -1.35), (-0.9, -1.35)]])
    almond = lambda g: smooth([(x * a * g, y * h * g) for x, y in [(-1.12, -0.5), (-0.75, 0.2), (-0.2, 0.62), (0.4, 0.68), (0.9, 0.42), (1.05, 0.0), (0.7, -0.6), (0.0, -0.9), (-0.7, -0.85)]])
    lid = so.stroke([(-a * 1.15, -0.35 * h), (-a * 0.6, 0.45 * h), (0.2 * a, 0.8 * h), (a * 0.9, 0.55 * h), (a * 1.3, 0.0 * h)], 0.0095)
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            g = 1 - 2 * i
            b.add("ring" + sd, cutout(f.at, ring, 0.0018, 0.005, 0.015), "#B39C8E", "head", fuse=False)
            so.eye(b, f, "eye" + sd, state, [(almond(1.12), INK, None, 0.0032), (almond(0.9), lambda u, v: ramp((v + h) / (2 * h), [(0, "#A8703E"), (0.5, "#6A4028"), (1, "#3A231C")]), None, 0.0048), (so.oval(a * 0.42, h * 0.55, (0, 0.02 * h), n=16), "#140E10", None, 0.0062), (so.oval(a * 0.24, h * 0.27, (-0.26 * a * g, 0.34 * h), n=12), "#FFFFFF", None, 0.0076)],
                   (a, h), INK, brow=(0.2, 0.5), line=0.34, fine=0.014)
            if state == "Open":
                b.add("lid" + sd, cutout(f.at, lid, 0.0065, 0.005, 0.015), INK, "head", fuse=False, surface="skin")
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    seasonstag(*args())
