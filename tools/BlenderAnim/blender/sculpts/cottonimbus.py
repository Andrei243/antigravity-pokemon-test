# Cottonimbus (No. 2547 of our own, grown from Whimsicott) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cottonimbus.py -- <the export's Cottonimbus.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2547-Cottonimbus.jpg): the cotton imp grown into a small dark green
# lamb with a cream mask, flop ears and two great ram's horns wound with vines, a ruff of cotton at its neck, its paws
# laid on the edge of what a player must see first: the cloud of cotton it rides, wider than it is tall, cream above,
# sage in its folds, pink beneath, tufted with leaves, its end blown out in wisps, small puffs drifting beside it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import bpy
from sculptkit import Kit, ell, tube, srgb, unit, spline, outward, inside, smoothstep, on_ell, polygon, sibling, args

gl = sibling("glacirune")
Bird, ramp, steady, lay_eyes, lick = gl.Bird, gl.ramp, gl.steady, gl.lay_eyes, sibling("kirinine").lick
lobe = sibling("uxinous").lobe
tw = sibling("tanglewood"); twined, ropes = tw.twined, tw.ropes
petal, eased = sibling("musadon").petal, sibling("mephitarch").eased

FUR, FUR_DK, FUR_LT = "#2C5743", "#1D4033", "#3E6E55"
MASK, COTTON, COTTON_LT = "#F0E8C6", "#EDE7C8", "#F8F4DE"
SAGE, SAGE_DK, PINK, PINK_LT, PINK_DK = "#C3CB98", "#A9B67E", "#E8BDB9", "#F5D8D5", "#D3A19D"
HORN, VINE = ("#7F9F5C", "#66874A", "#435F33"), ("#A3BE72", "#8FB062")
LEAF, LEAF_DK, PAW = "#8DAB5C", "#66863F", "#7E9F54"
INK, AMBER, AMBER_LT, NOSE = "#241712", "#B9762B", "#E8B257", "#8C6A5C"

H, HR = np.array([0.0, -0.082, 0.462]), np.array([0.072, 0.066, 0.066])


def add_rider(b):
    b.add("body", ell((0, -0.02, 0.36), (0.06, 0.055, 0.07)), FUR, "body")
    b.add("neck", tube([(0, -0.03, 0.38), (0, -0.06, 0.43)], [0.05, 0.046]), FUR, "head")
    b.add("head", ell(H, HR), FUR, "head")
    b.add("cheeks", ell(H + (0, -0.018, -0.024), (0.06, 0.05, 0.041)), FUR, "head")
    b.add("muzzle", ell(H + (0, -0.054, -0.029), (0.03, 0.021, 0.0205)), MASK, "head")
    # the cream mask: a round about each eye, one under them, the dark of the brow coming down between in a point
    def mask(P):
        x, z = np.abs(P[:, 0]), P[:, 2] - H[2]
        a = np.hypot((x - 0.037) / 0.033, (z + 0.006) / 0.0405) - 1; c = np.hypot(x / 0.055, (z + 0.034) / 0.033) - 1
        return inside(np.minimum(a, c), 0.06) * (P[:, 1] < H[1] - 0.012)
    b.paint(mask, MASK, on=["head", "cheeks"])
    # the ruff round the neck, cream above and pink where it turns under
    for i, (a, z, r) in enumerate(((0, 0.392, 0.036), (38, 0.398, 0.032), (-38, 0.396, 0.034), (78, 0.404, 0.031), (-78, 0.402, 0.03), (118, 0.41, 0.032), (-118, 0.41, 0.031), (160, 0.412, 0.032), (-160, 0.412, 0.032), (18, 0.374, 0.026), (-20, 0.372, 0.027))):
        q = math.radians(a); b.add(f"ruff{i}", ell((math.sin(q) * 0.054, -0.052 - math.cos(q) * 0.05, z), (r, r, r * 0.9), sub=3), COTTON, "body")
    b.paint(lambda P: 0.85 * smoothstep(0.386, 0.366, P[:, 2]), PINK_LT, on=["ruff"])
    b.paint(lambda P: 0.7 * smoothstep(0.402, 0.42, P[:, 2]), COTTON_LT, on=["ruff"])
    # the forelegs laid over the cloud's edge, green at the paw
    b.add("arm", tube([(0.05, -0.062, 0.372), (0.068, -0.11, 0.356), (0.074, -0.155, 0.338)], [0.026, 0.023, 0.021]), COTTON, "arm{s}", mirror=True)
    b.add("paw", tube([(0.074, -0.158, 0.336), (0.078, -0.19, 0.318), (0.079, -0.206, 0.29)], [0.0235, 0.0245, 0.019]), PAW, "arm{s}", mirror=True)
    b.paint(lambda P: inside(P[:, 1] + 0.158 + 0.16 * np.abs(np.abs(P[:, 0]) - 0.076), 0.004), PAW, on=["arm", "paw"])
    b.add("split", outward(ell((0.0795, -0.2205, 0.292), (0.003, 0.009, 0.017), sub=2)), LEAF_DK, "arm{s}", fuse=False, mirror=True)
    # the hind legs, under the cloud
    b.add("leg", tube([(0.03, 0.0, 0.16), (0.031, -0.008, 0.11), (0.032, -0.014, 0.092)], [0.027, 0.0245, 0.021]), FUR, "leg{s}", mirror=True)
    b.add("hoof", ell((0.033, -0.022, 0.0855), (0.021, 0.027, 0.0195)), PAW, "leg{s}", mirror=True)
    # a tuft on the crown and one at each cheek
    for i, (x, dx, L) in enumerate(((0.0, 0.006, 0.027), (0.017, 0.018, 0.021), (-0.015, -0.016, 0.023))):
        p = H + (x, -0.028, 0.058)
        b.add(f"tuft{i}", lick([p, p + np.array([dx * 0.5, -0.014, L * 0.6]), p + np.array([dx * 1.3, -0.006, L])], [0.0125, 0.011, 0.0012], (0, 1, 0), 0.7), FUR if i % 2 else FUR_LT, "head", fuse=False, surface="fur")
    for i, (z, L) in enumerate(((0.012, 0.03), (-0.008, 0.03), (-0.024, 0.024))):
        p = H + (0.06, -0.01, z); b.add(f"whisk{i}", lick([p, p + np.array([0.012, -0.004, -0.004]), p + np.array([L, -0.002, -0.016])], [0.012, 0.0105, 0.0012], (0, 1, 0), 0.7), FUR_LT if i % 2 else FUR, "head", fuse=False, mirror=True, surface="fur")


def add_ears(b):
    """Long flop ears held out sideways, dark without and leaf green within, their hems notched."""
    r = H + (0.058, -0.004, 0.022); d = unit(0.9, 0.02, -0.4); n = unit(0.12, -1, 0.35)
    petal(b, "ear", r, d, n, 0.15, 0.07, [(0, FUR), (0.7, FUR_LT), (1, FUR)], "head", curl=-0.1, thick=0.013, mirror=True, shape=(0.42, 0.86, 1.0, 0.72, 0.1), m=9)
    for i, (t, L, w, a) in enumerate(((0.14, 0.12, 0.044, 0.0), (0.2, 0.066, 0.032, -0.42), (0.48, 0.062, 0.03, -0.32))):
        dd = unit(*(d + np.array([0, 0, a]))); petal(b, f"earin{i}", r + d * 0.15 * t + n * (0.0065 + 0.001 * i) + np.array([0, 0, -0.008]), dd, n, L, w, [(0, LEAF_DK), (0.4, LEAF), (1, LEAF)], "head", curl=-0.08, thick=0.01, mirror=True, shape=(0.5, 0.95, 1.0, 0.75, 0.08), m=7)


def add_horns(b):
    """A ram's horn a side: up from the brow, out over the top, down and in on itself, vines wound round it."""
    e, up = unit(0.8, 0.6, 0), np.array([0, 0, 1.0]); o = np.array([0.036, -0.062, 0.52]); c = o + e * 0.071 + up * 0.01; P = []
    for t in np.linspace(0, 1, 15):
        q = math.radians(200 - 560 * t); r = 0.07 * (1 - t) ** 0.72 + 0.013
        P.append(c + e * r * math.cos(q) * 0.98 + up * r * math.sin(q) + np.cross(e, up) * 0.012 * t)
    R = [0.0275, 0.029, 0.0275, 0.0245, 0.021, 0.017, 0.0125, 0.007]
    lobe(b, "horn", P, R, HORN, seg=16, n=44, mirror=True)
    L = spline(P, n=44)
    ropes(b, "vine", twined(L[:32], [0.0285, 0.0305, 0.029, 0.026, 0.022], 0.0046, 1, 21.0, seed=4, n=60), "head", VINE, seg=6, per=1, mirror=True)
    lit = np.cross(e, up)
    for i, (j, d, S) in enumerate(((12, (0.1, 0, 1), 0.036), (12, (0.75, -0.1, 0.75), 0.028), (24, (1, 0.6, 0.35), 0.032), (24, (0.8, 0.7, -0.35), 0.026), (4, (-0.75, -0.2, 0.8), 0.028))):
        p = L[j] + unit(*(L[j] - c)) * np.interp(j, [0, 14, 44], [0.026, 0.0255, 0.012])
        petal(b, f"hornleaf{i}", p, d, lit if lit[1] < 0 else -lit, S, S * 0.5, [(0, LEAF_DK), (1, LEAF)], "head", mirror=True, m=5)


# the cloud: (middle, radii, its kind: 0 cream, 1 pink)
PUFFS = [((0.0, -0.066, 0.288), (0.092, 0.07, 0.058), 0), ((0.03, -0.118, 0.232), (0.118, 0.092, 0.083), 0), ((-0.112, -0.09, 0.236), (0.098, 0.096, 0.088), 0), ((0.14, -0.066, 0.246), (0.1, 0.1, 0.095), 0),
         ((0.186, 0.036, 0.276), (0.082, 0.1, 0.098), 0), ((-0.178, 0.02, 0.258), (0.084, 0.1, 0.096), 0), ((0.02, 0.105, 0.33), (0.125, 0.095, 0.115), 0),
         ((0.108, 0.098, 0.362), (0.092, 0.085, 0.094), 0), ((-0.098, 0.1, 0.335), (0.094, 0.088, 0.094), 0), ((0.03, 0.118, 0.415), (0.08, 0.068, 0.058), 0),
         ((-0.04, -0.176, 0.215), (0.052, 0.042, 0.047), 0), ((-0.056, -0.144, 0.268), (0.05, 0.05, 0.04), 0), ((0.075, -0.16, 0.268), (0.056, 0.046, 0.044), 0), ((-0.15, -0.06, 0.306), (0.052, 0.052, 0.044), 0), ((0.168, -0.02, 0.334), (0.054, 0.058, 0.044), 0), ((0.205, -0.075, 0.226), (0.045, 0.05, 0.05), 0), ((-0.216, -0.028, 0.224), (0.04, 0.052, 0.05), 0),
         ((0.005, -0.045, 0.165), (0.15, 0.122, 0.066), 1), ((0.115, 0.03, 0.17), (0.115, 0.105, 0.07), 1), ((-0.105, 0.03, 0.17), (0.11, 0.105, 0.068), 1), ((0.17, 0.1, 0.225), (0.08, 0.075, 0.075), 1), ((0.075, 0.15, 0.24), (0.09, 0.07, 0.08), 1), ((-0.06, 0.15, 0.225), (0.095, 0.072, 0.085), 1), ((0.0, 0.05, 0.128), (0.105, 0.095, 0.044), 1),
         ((-0.055, -0.135, 0.152), (0.06, 0.05, 0.046), 1), ((0.07, -0.13, 0.15), (0.064, 0.054, 0.046), 1), ((-0.16, -0.02, 0.165), (0.052, 0.056, 0.046), 1), ((0.01, 0.196, 0.285), (0.05, 0.04, 0.05), 1), ((0.12, 0.165, 0.178), (0.056, 0.05, 0.05), 1)]


def add_cloud(b):
    """What it rides, a mesh of its own: great billows, no two alike, each lit above and coloured beneath, their folds drawn."""
    for i, (c, r, kind) in enumerate(PUFFS):
        b.add(("pink" if kind else "cream") + str(i), ell(c, r, sub=3), PINK if kind else COTTON, "body")
    # its end blown out in wisps to the +X side behind
    b.add("pinkwisp0", tube([(0.17, 0.11, 0.225), (0.235, 0.12, 0.212), (0.282, 0.11, 0.232), (0.294, 0.096, 0.276), (0.274, 0.088, 0.312)], [0.06, 0.044, 0.03, 0.019, 0.005]), PINK, "body")
    b.add("pinkwisp1", tube([(0.11, 0.14, 0.17), (0.175, 0.15, 0.135), (0.222, 0.142, 0.118), (0.258, 0.126, 0.116)], [0.05, 0.034, 0.021, 0.005]), PINK, "body")
    C, R = np.array([p[0] for p in PUFFS]), np.array([p[1] for p in PUFFS]); K = np.array([p[2] for p in PUFFS])
    out_ = lambda P: (np.linalg.norm((P[:, None] - C[None]) / R[None], axis=2) - 1) * R.mean(1)[None]
    def own(P):
        i = out_(P).argmin(1); return (P[:, 2] - C[i, 2]) / R[i, 2], i
    def by(f, kind):
        def m(P):
            h, i = own(P); return f(h, P) * (K[i] == kind)
        return m
    b.paint(by(lambda h, P: 0.95 * smoothstep(0.0, -0.45, h + 0.1 * np.sin(P[:, 0] * 45)), 0), SAGE, on=["cream"])
    b.paint(by(lambda h, P: 0.9 * smoothstep(0.35, 0.8, h), 0), COTTON_LT, on=["cream"])
    b.paint(by(lambda h, P: 0.85 * smoothstep(0.0, -0.7, h), 1), PINK_DK, on=["pink"])
    b.paint(by(lambda h, P: 0.8 * smoothstep(0.1, 0.7, h), 1), PINK_LT, on=["pink"])
    def folds(kind):
        def m(P):
            D = out_(P); j = np.argsort(D, axis=1)[:, :2]; d = np.take_along_axis(D, j, 1)
            return 0.75 * inside(d[:, 1] - d[:, 0] - 0.0045, 0.008) * (K[j[:, 0]] == kind)
        return m
    b.paint(folds(0), SAGE_DK, on=["cream"]); b.paint(folds(1), PINK_DK, on=["pink"])
    # tufts of leaf standing out of it
    tree = b.skin(0.0095, 4)
    from mathutils import Vector
    for i, (p, d, S) in enumerate((((-0.13, -0.17, 0.33), (-0.5, -0.3, 1), 0.044), ((-0.24, -0.06, 0.29), (-1, -0.2, 0.5), 0.046), ((0.19, -0.13, 0.33), (0.7, -0.4, 0.9), 0.044), ((0.27, 0.0, 0.31), (1, 0.1, 0.6), 0.048), ((0.24, -0.1, 0.185), (1, -0.5, -0.2), 0.046), ((-0.17, -0.16, 0.18), (-0.7, -0.7, -0.6), 0.046), ((0.06, -0.21, 0.185), (0.6, -0.7, -0.6), 0.05),
                                   ((-0.07, -0.2, 0.175), (-0.4, -0.7, -0.7), 0.04), ((0.15, 0.17, 0.42), (0.5, 0.6, 0.8), 0.048), ((-0.1, 0.19, 0.4), (-0.5, 0.6, 0.8), 0.048), ((0.05, 0.24, 0.31), (0.3, 1, 0.3), 0.044), ((-0.16, 0.17, 0.27), (-0.7, 0.8, 0.1), 0.046), ((-0.02, 0.24, 0.2), (-0.2, 1, -0.4), 0.044))):
        q = tree.find_nearest(Vector(p)); c, n = np.array(q[0]), np.array(q[1]); d = unit(*(unit(*d) + n * 0.5)); s = unit(*np.cross(d, n))
        for j, (a, l) in enumerate(((0.0, 1.0), (0.75, 0.72), (-0.75, 0.66))):
            petal(b, f"sprig{i}{j}", c - n * 0.008, unit(*(d + s * a)), n, S * l * 1.4, S * 0.55, [(0, LEAF_DK), (0.35, LEAF), (1, "#A8C274")], "body", curl=0.18, m=5)
    # small puffs adrift beside and behind it, each with a wisp for a tail
    for i, (c, r) in enumerate((((0.262, 0.03, 0.418), 0.026), ((0.285, -0.055, 0.352), 0.018), ((0.215, 0.17, 0.375), 0.029), ((-0.235, 0.115, 0.37), 0.023), ((0.285, 0.0, 0.135), 0.022))):
        c = np.array(c)
        for j, (dx, dy, dz, q) in enumerate(((0, 0, 0.32, 0.86), (0.6, 0.1, -0.18, 0.74), (-0.6, -0.1, -0.12, 0.78), (0.05, -0.35, -0.3, 0.7))):
            b.add(f"adrift{i}{j}", outward(ell(c + np.array([dx, dy, dz]) * r, (q * r, q * r, q * r * 0.92), sub=2)), COTTON_LT if j == 0 else COTTON if j < 3 else PINK_LT, "body", fuse=False)
        b.add(f"adrifttail{i}", outward(tube([c + (0, 0, -0.5 * r), c + (0.1 * r, 0, -1.2 * r), c + (-0.25 * r, 0, -1.65 * r)], [0.42 * r, 0.24 * r, 0.03 * r], seg=8, per=3)), PINK_LT, "body", fuse=False)


def add_face(b):
    k = b.k
    k.decal(H + (0, -0.076, -0.021), unit(0, -1, 0.25), (0.0105, 0.0072), NOSE, eps=0.0036, outline=polygon([(-1, 0.75), (1, 0.75), (0.75, 0.1), (0.16, -0.35), (0.16, -1), (-0.16, -1), (-0.16, -0.35), (-0.75, 0.1)]), rings=8, segs=60)
    top = [(x, 0.5 * x * x - 0.1 + 0.3 * (1 - 0.6 * x * x)) for x in np.linspace(-1, 1, 15)]; low = [(x, 0.5 * x * x - 0.1 - 0.3 * (1 - 0.6 * x * x)) for x in np.linspace(1, -1, 15)]
    k.decal(H + (0, -0.074, -0.0365), unit(0, -1, -0.1), (0.0205, 0.0082), "#5A3C34", eps=0.0036, outline=polygon(top + low), rings=8, segs=80)
    for s in (1, -1):                                                # a spot of green over each eye
        k.decal(H + (0.023 * s, -0.058, 0.031), unit(0.35 * s, -0.9, 0.4), (0.0052, 0.0082), FUR_LT, up=(0.35 * s, 0, 1), eps=0.0036, rings=6, segs=28)


def cottonimbus(src, out):
    k = Kit(src, coat="fur")
    b = Bird(k)
    add_rider(b); add_face(b); add_ears(b); add_horns(b)
    b.build(voxel=0.006, smooth=4, band=0.0055, wband=0.03)

    CW, CK, CA, CL = srgb("#FBF8EC"), srgb(INK), srgb(AMBER), srgb(AMBER_LT)
    def look(u, v):
        c = np.tile(CW, (len(u), 1)); r = np.hypot((u + 0.08) / 0.78, (v + 0.04) / 0.94)
        w = np.clip((0.35 - v) / 1.1, 0, 1)[:, None]
        c = np.where((r < 1)[:, None], CA * (1 - w) + CL * w, c)
        c[np.hypot((u + 0.08) / 0.34, (v - 0.02) / 0.52) < 1] = CK
        c[np.hypot((u + 0.3) / 0.2, (v - 0.4) / 0.24) < 1] = (1, 1, 1)
        return c
    EYE = [(math.cos(t) * (1 + 0.06 * math.sin(t)), math.sin(t) + 0.1 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    E = []
    for s in (1, -1):
        n = unit(0.42 * s, -0.9, 0.02); E.append((steady(k, H + (0.034 * s, -0.06, -0.008), n, reach=0.0022), n))
    GLARE = [(u, min(v, 0.16 + 0.55 * u)) for u, v in EYE]           # fierce: the open eye, ring and all, cut by the brow
    k.eye_states(lambda state: lay_eyes(k, "Open" if state == "Fierce" else state, E, (0.018, 0.0238), GLARE if state == "Fierce" else EYE, look, MASK, INK, rimwide=1.17, shut=1.1, line=0.2, rings=24, segs=80, lift=-0.0008))
    # its head bows only in part, or its face goes down into the cloud as it strikes
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
        eased(ob, "head", "body", 0.55)
    add_cloud(b)
    b.build(voxel=0.0095, smooth=5, band=0.008, name="cloud")
    k.export(out)


if __name__ == "__main__":
    cottonimbus(*args())
