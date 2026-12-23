# Bambrawler (No. 2675 of our own, grown from Pangoro) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bambrawler.py -- <the export's Bambrawler.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2675-Bambrawler.jpg): Pangoro grown old and into the boss of the gang:
# a barrel of a panda in dark fur with a cream belly, a white mane that hangs over its shoulders and breast, a long torn
# coat worn open, its forearms bound in strips of cloth, a cut across each eye and a sprig in the corner of a sour mouth;
# and what a player must see first, a whole stalk of bamboo laid across its shoulders, held in one raised fist.
# Everything is measured in the model's own height.
# `bamboo` (a jointed stalk with its hollow ends), `sprig` and `bound` (strips wound round a limb) are used through
# sibling("bambrawler").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, sheet, srgb, unit, spline, smoothstep, inside, outward, tri, axes, sibling, args

ex = sibling("excavabbit")
Bird, ramp, eyes_of, lick, so, lit = ex.Bird, ex.ramp, ex.eyes_of, ex.lick, ex.so, ex.lit
Fur = sibling("dambarel").Fur
eased = sibling("mephitarch").eased

FUR, FURLT, FURDK = "#46444F", "#565462", "#34323C"
WHITE, SHADE, ROOT = "#EFEAE0", "#D3CBC0", "#BDB4A9"; MANE = "#DED7CC"
COAT, COATDK, WRAP, WRAPDK = "#3C3E3B", "#2C2E2B", "#5E5A50", "#3D3A34"
BAM = ("#4C6636", "#6F8E48", "#94AE66"); LEAF = ("#3F5E30", "#5F8040", "#86A45C")
CLAW, INK, SCAR, NOSE = "#A89E8C", "#1A171C", "#A8685C", "#29262C"
H, HR = np.array([0, -0.125, 0.826]), np.array([0.112, 0.106, 0.103])


# --- shared with the lot ---------------------------------------------------------------------------------------------
def bamboo(b, name, p0, p1, r, joints, bone, tones=BAM):
    """A stalk from p0 to p1 with joints knots in it, a ring at each, both its ends cut and hollow."""
    p0, p1 = np.array(p0, float), np.array(p1, float); d = unit(*(p1 - p0)); L = np.linalg.norm(p1 - p0); prof = [(0, 0.035), (r * 0.62, 0.035), (r * 0.68, 0.002), (r * 0.98, 0.0)]
    cuts = [L * (0.5 + i) / joints + L * 0.02 * math.sin(i * 2.3) for i in range(joints)]; prof += [(r * 1.0, 0.006)]
    for c in cuts:
        prof += [(r * 0.95, c - L * 0.055), (r * 0.98, c - 0.016), (r * 1.17, c - 0.007), (r * 1.02, c - 0.0005), (r * 1.02, c + 0.0005), (r * 1.17, c + 0.007), (r * 0.98, c + 0.016), (r * 0.95, c + L * 0.055)]
    prof += [(r, L - 0.006), (r * 0.98, L), (r * 0.68, L - 0.002), (r * 0.62, L - 0.035), (0, L - 0.035)]
    V, F = lathe(p0, d, prof, seg=20); s = (V - p0) @ d; q = np.linalg.norm(V - p0 - np.outer(s, d), axis=1); C = lit(V, F, tones, (0.2, -0.5, 0.84))
    near = np.min(np.abs(s[:, None] - np.array(cuts)[None]), 1); C = C * (1 - 0.45 * (near < 0.001))[:, None] * (1 + 0.12 * ((near > 0.004) & (near < 0.012)))[:, None]
    end = np.minimum(s, L - s); C = np.where((q < r * 0.64)[:, None], srgb("#2C3A20"), np.where(((end < 0.0025) & (q < r * 0.99))[:, None], srgb("#A3B878"), C))
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="leaf")


def sprig(b, name, p, d, leaves, bone, tones=LEAF, r=0.006):
    """A twig out of a stalk with long pointed leaves at its end: leaves are (way, length)."""
    p, d = np.array(p, float), np.array(d, float); e = p + d
    b.add(name, outward(tube([p, p + d * 0.55 + (0, 0, 0.004), e], [r, r * 0.9, r * 0.8], seg=7, per=3)), tones[0], bone, fuse=False, surface="leaf")
    for i, (w, l) in enumerate(leaves):
        w = unit(*w); f = unit(0.45, -0.85, 0.3); q = e - d * (0.1 + 0.18 * i); V, F = lick([q, q + w * l * 0.3 + (0, 0, 0.003), q + w * l * 0.65, q + w * l - (0, 0, 0.1 * l)], [0.006, l * 0.16, l * 0.115, 0.0012], f, 0.3)
        b.add(f"{name}leaf{i}", (V, F), None, bone, tint=ramp((V - q) @ w / l, [(0, tones[0]), (0.4, tones[1]), (1, tones[2])]) * (1, 0.9, 0.96)[i % 3], fuse=False, surface="leaf")


def bound(b, name, pts, r, bone, turns=6, tones=(WRAPDK, WRAP, "#726D60"), seed=0.0, face=(0, -1, 0)):
    """Strips of cloth wound on the slant round a limb: each lap a step over the last, dark along its edge."""
    n, m = turns * 9 + 1, 26; L = spline(pts, n=n); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); t = np.linspace(0, 1, n); R = np.interp(t, np.linspace(0, 1, len(r)), r)
    a = np.linspace(0, 2 * math.pi, m, endpoint=False); V, C = [], []
    for i in range(n):
        x = np.cross(T[i], np.array(face, float)); x = unit(*x); y = np.cross(T[i], x); ph_ = t[i] * turns + 0.34 * np.sin(a + seed) + 0.16 * np.sin(2 * a + seed * 2 + 3 * np.floor(t[i] * turns)); f = ph_ % 1.0
        s = R[i] * (0.975 + 0.075 * f); V.append(L[i] + np.outer(np.cos(a) * s, x) + np.outer(np.sin(a) * s, y)); C.append(ramp(f, [(0, tones[0]), (0.13, tones[1]), (0.75, tones[1]), (1, tones[2])]))
    G = np.array(V); V, F = ex.solid(G); C = np.vstack(C + [srgb(tones[0])[None]] * 2); b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="cloth")


# --- the creature ----------------------------------------------------------------------------------------------------
def add_body(b):
    b.add("belly", ell((0, -0.04, 0.405), (0.192, 0.182, 0.2)), FUR, "body")
    b.add("chest", ell((0, -0.005, 0.6), (0.205, 0.15, 0.125)), FUR, "body")
    b.add("hips", ell((0, 0.025, 0.31), (0.185, 0.16, 0.12)), FUR, "body")
    b.add("neck", tube([(0, -0.02, 0.66), (0, -0.07, 0.77)], [0.12, 0.1]), WHITE, "head")
    b.add("thigh", ell((0.118, -0.012, 0.245), (0.1, 0.122, 0.13)), FUR, "leg{s}", mirror=True)
    b.add("shin", tube([(0.128, -0.006, 0.18), (0.136, -0.008, 0.08)], [0.088, 0.079]), FUR, "leg{s}", mirror=True)
    b.add("foot", ell((0.14, -0.066, 0.042), (0.083, 0.112, 0.042)), FUR, "leg{s}", mirror=True)
    for i, x in enumerate((-0.054, -0.018, 0.018, 0.054)):
        y = -0.155 + 8 * x * x; b.add(f"toe{i}", ell((0.142 + x, y, 0.036), (0.0225, 0.034, 0.032)), FUR, "leg{s}", mirror=True)
        p = np.array([0.142 + x, y - 0.026, 0.04]); V, F = lick([p, p + (x * 0.12, -0.016, 0.001), p + (x * 0.2, -0.032, -0.012), p + (x * 0.2, -0.038, -0.034)], [0.0135, 0.0135, 0.0095, 0.001], (1, 0, 0), 0.9)
        b.add(f"toeclaw{i}", (V, F), None, "leg{s}", tint=lit(V, F, ("#7B7264", CLAW, "#C6BDAA")), fuse=False, mirror=True, surface="shell")
    def belly(P):
        a = np.arctan2(P[:, 0], -(P[:, 1] + 0.02)); z = P[:, 2]; j = 0.008 * tri(a / 0.17)
        top = 0.59 - 0.05 * np.abs(a) + j; low = 0.235 + 0.115 * smoothstep(0.1, 1.1, np.abs(a)) - j
        return inside(z - top, 0.006) * inside(low - z, 0.006) * inside(np.abs(a) - 1.15 + j, 0.02)
    b.paint(belly, WHITE, on=["belly", "chest", "hips", "thigh"])
    b.paint(lambda P: 0.55 * belly(P) * smoothstep(0.36, 0.25, P[:, 2]), SHADE, on=["belly", "hips", "thigh"])
    b.paint(lambda P: 0.5 * smoothstep(0.15, 0.03, P[:, 2]), FURDK, on=["shin", "foot", "toe"])
    # the head: broad and heavy at the cheek, a short square muzzle
    q = lambda *p: H + np.array(p)
    b.add("skull", ell(H, HR), WHITE, "head")
    b.add("cheek", ell(q(0.056, -0.012, -0.045), (0.07, 0.078, 0.062)), WHITE, "head", mirror=True)
    b.add("muzzle", ell(q(0, -0.094, -0.035), (0.058, 0.054, 0.044)), WHITE, "head")
    b.add("lip", ell(q(0.026, -0.112, -0.052), (0.036, 0.036, 0.027)), WHITE, "head", mirror=True)
    b.add("chin", ell(q(0, -0.09, -0.083), (0.045, 0.044, 0.026)), WHITE, "head")
    b.add("brow", tube([q(0.082, -0.066, 0.05), q(0.048, -0.094, 0.042), q(0.014, -0.103, 0.018)], [0.017, 0.022, 0.017]), WHITE, "head", mirror=True)
    b.paint(lambda P: 0.7 * inside(np.abs(P[:, 0]) - 0.0045, 0.005) * inside(np.abs(P[:, 2] - H[2] - 0.018) - 0.02, 0.008) * (P[:, 1] < H[1] - 0.08), ROOT, on=["skull", "brow", "muzzle"])


EYE, EYEN = H + np.array([0.049, -0.087, 0.014]), (0.42, -0.9, 0.06)


def add_face(b, tree):
    q = lambda *p: H + np.array(p)
    b.add("nose", ell(q(0, -0.146, -0.017), (0.028, 0.0165, 0.0185), deform=lambda V: V * np.stack([1 + 0.45 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="skin")
    land = lambda p: np.array(tree.find_nearest(Vector(q(*p)))[0])
    for s in (1, -1):                                                            # a sour mouth, down at its corners and heavier on the +X side
        L = [(0, -0.155, -0.056), (0.022 * s, -0.152, -0.058), (0.046 * s, -0.128, -0.066), (0.062 * s, -0.1, -0.08)]
        b.add(f"mouth{s}", outward(tube(spline([land(p) for p in L], n=12), np.interp(np.linspace(0, 1, 12), [0, 0.5, 0.85, 1], [0.0042, 0.0052, 0.008 if s > 0 else 0.006, 0.002]), seg=6, per=1)), INK, "head", fuse=False, surface="skin")
        g = so.Face(tree, EYE, EYEN, s); O = [(u * 0.05, v * 0.044) for u, v in spline([(*p, 0) for p in ((-0.86, -0.12), (-0.3, 0.5), (0.4, 0.86), (0.95, 0.72), (1.12, 0.1), (0.95, -0.7), (0.4, -1.15), (-0.15, -0.95), (-0.6, -0.55))], per=4, closed=True)[:, :2]]
        b.add(f"patch{s}", so.cutout(g.at, O, 0.0045, 0.01, 0.014), "#3A3842", "head", fuse=False)
        for i, S in enumerate((((0.044, 0.078), (0.052, 0.063), (0.058, 0.044)), ((0.068, -0.014), (0.076, -0.036), (0.078, -0.06)))):      # the cut across the eye, over it and under
            Q = [np.array(tree.ray_cast(Vector(q(x * s, -0.4, z)), Vector((0, 1, 0)))[0]) - (0, 0.0035, 0) for x, z in S]
            b.add(f"scar{s}{i}", outward(tube(spline(Q, n=9), np.interp(np.linspace(0, 1, 9), [0, 0.5, 1], [0.0024, 0.0046, 0.0022]), seg=7, per=1)), SCAR, "head", fuse=False, surface="skin")
        b.add(f"ear{s}", ell((0.092 * s, -0.075, 0.915), (0.043, 0.025, 0.045), rot=(0, 24 * s, 18 * s), sub=3), FUR, "earR" if s > 0 else "earL", fuse=False)
        b.add(f"earin{s}", ell((0.096 * s, -0.093, 0.915), (0.027, 0.014, 0.029), rot=(0, 24 * s, 18 * s), sub=3), FURDK, "earR" if s > 0 else "earL", fuse=False)
        for i, (x, y, z, l) in enumerate(((0.112, -0.06, -0.02, 0.045), (0.112, -0.05, -0.05, 0.05), (0.096, -0.06, -0.08, 0.045))):
            t = tree.find_nearest(Vector(q(x * s, y, z))); p, n = np.array(t[0]), np.array(t[1]); d = unit(0.45 * s, 0.1, -0.85)
            b.add(f"jowl{s}{i}", lick([p - n * 0.02 - d * 0.02, p - n * 0.004 + d * l * 0.25, p + n * 0.003 + d * l * 0.65, p + n * 0.01 + d * l], [0.022, 0.024, 0.016, 0.0015], n, 0.6), "#E6E0D5", "head", fuse=False)
    # the sprig in the corner of its mouth
    p = land((-0.034, -0.143, -0.058)); e = p + np.array([-0.075, -0.075, -0.018])
    b.add("stem", outward(tube([p + (0.012, 0.014, 0.002), p + (-0.03, -0.035, 0.0), e], [0.0062, 0.006, 0.0055], seg=7, per=4)), "#5C7A3A", "head", fuse=False, surface="leaf")
    sprig(b, "mouthsprig", e - (-0.012, -0.012, 0), (-0.02, -0.02, -0.004), (((-0.9, -0.3, 0.25), 0.062), ((-0.45, -0.6, -0.75), 0.055), ((-0.2, -0.7, 0.55), 0.045)), "head")


def add_mane(b):
    b.add("ruff", ell((0, 0.02, 0.725), (0.24, 0.185, 0.105)), MANE, "body")
    b.add("ruffback", ell((0, 0.125, 0.665), (0.17, 0.095, 0.14)), MANE, "body")
    b.add("ruffbib", ell((0, -0.12, 0.67), (0.135, 0.085, 0.115)), MANE, "body")
    b.add("crest", ell((0, -0.055, 0.882), (0.1, 0.115, 0.085), rot=(-14, 0, 0)), MANE, "head")
    b.add("nape", ell((0, 0.045, 0.815), (0.125, 0.115, 0.115)), MANE, "head")
    tree = b.skin(0.0115, 5); F = Fur(b, tree); n = 0; st = [(0, "#C9C1B6"), (0.25, "#DDD6CB"), (0.55, "#ECE7DD"), (1, "#F8F5EE")]
    def put(p, way, L, w, bone, **kw):
        nonlocal n
        F.tuft("lock", p, way, L * (1 + 0.15 * math.sin(n * 2.3)), w, st, bone, **{**dict(flick=0.045, bend=0.35 * (-1) ** n, stem=0.9, thick=0.38, sink=0.022, n=9), **kw}); n += 1
    # over the shoulders and the back, two rows, and a third over the nape
    for r, (z, R, c, a0, a1, L, w) in enumerate(((0.665, 0.32, 13, -140, 140, 0.18, 0.082), (0.73, 0.3, 13, -146, 146, 0.19, 0.082), (0.785, 0.27, 12, -140, 140, 0.19, 0.08), (0.835, 0.2, 9, -112, 112, 0.18, 0.076), (0.89, 0.18, 7, -80, 80, 0.17, 0.07))):
        for i in range(c):
            a = math.radians(a0 + (a1 - a0) * (i + 0.5 * (r % 2)) / (c - 1 + 0.5 * (r % 2))); o = np.array([math.sin(a), math.cos(a), 0]); put(np.array([0, 0.03, z]) + o * R, o * 0.45 + np.array([0, 0.12, -0.9]), L, w, "body" if r < 3 else "head")
    # the breast, falling to a point
    for r, (z, c, wide, L) in enumerate(((0.62, 3, 0.05, 0.13), (0.665, 5, 0.11, 0.16), (0.715, 6, 0.13, 0.17), (0.755, 5, 0.12, 0.17))):
        for i in range(c):
            u = (i + 0.5) / c * 2 - 1; put((u * wide, -0.3, z + 0.03 * abs(u) + 0.02 * math.sin(n * 2.9)), (-u * 0.18, -0.02, -1), L, 0.074, "body", flick=0.022)
    # the crown, brushed up and back
    for r, (y, z, c, L) in enumerate(((0.05, 0.92, 4, 0.16), (-0.02, 0.98, 5, 0.16), (-0.085, 1.0, 5, 0.15), (-0.135, 0.99, 3, 0.13))):
        for i in range(c):
            u = (i + 0.5) / c * 2 - 1; put((u * 0.09, y, z), (u * 0.45, 1, 0.1), L, 0.062, "head", flick=0.05)
    b.build(voxel=0.0115, smooth=5, band=0.02, wband=0.09, name="mane")


def add_coat(b):
    """The long coat, worn open: down from under the mane, round the back, to the shin; its hem torn in a few deep places."""
    rs = np.random.RandomState(2675); m = 19; ku = np.linspace(0, 1, m); ku[1:-1] += rs.uniform(-0.25, 0.25, m - 2) / m; kv = np.where(np.arange(m) % 2 == 0, 1.0 - 0.05 * rs.rand(m), 0.86 + 0.09 * rs.rand(m)); kv[0] = kv[-1] = 0.97; kv[5] = 0.8; kv[13] = 0.78
    def at(u, v):
        w = v * np.interp(u, ku, kv); z = 0.665 - 0.545 * w; e = np.interp(z, [0.12, 0.35, 0.6], [46, 47, 40]); a = np.radians(e + (360 - 2 * e) * u)
        rx = np.interp(z, [0.12, 0.3, 0.45, 0.6, 0.67], [0.285, 0.252, 0.232, 0.222, 0.2]); rf = np.interp(z, [0.12, 0.3, 0.45, 0.6, 0.67], [0.24, 0.235, 0.232, 0.175, 0.14]); rb = np.interp(z, [0.12, 0.3, 0.45, 0.6, 0.67], [0.27, 0.235, 0.19, 0.17, 0.15])
        f = 1 + 0.045 * w * np.sin(a * 9 + 1) ; c, s = np.cos(a), np.sin(a); r = np.where(c > 0, rf, rb)
        return np.stack([-rx * s * f, -r * c * f, z], -1)
    nu, nv = 121, 15; V, F = sheet(at, nu, nv, 0.0145); u, v = (x.ravel() for x in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"))
    k = 0.5 + 0.5 * np.sin(np.radians(46 + 268 * u) * 9 + 1) * v; C = ramp(k, [(0, COATDK), (0.6, COAT), (1, "#454841")]); edge = (np.minimum(u, 1 - u) < 0.012) | (v > 0.96)
    C = np.where(edge[:, None], srgb("#4D5049"), C); b.add("coat", outward((V, F)), None, "body", tint=np.vstack([C, C]) , fuse=False, surface="cloth")
    b.add("tail", ell((0.06, 0.268, 0.262), (0.055, 0.056, 0.055), sub=3), FUR, "body", fuse=False); p = np.array([0.075, 0.3, 0.29]); b.add("tailtip", lick([p, p + (0.008, 0.02, 0.02), p + (0.012, 0.022, 0.05)], [0.034, 0.026, 0.002], (1, 0, 0), 0.9), FUR, "body", fuse=False)


STAFF = np.array([-0.27, -0.205, 0.765]), unit(0.62, 0.72, 0.245)               # the place it is held at, and its way


def add_staff(b):
    p, d = STAFF; a, e = p - d * 0.27, p + d * 0.76; bamboo(b, "staff", a, e, 0.034, 5, "body")
    s = lambda t: p + d * t
    sprig(b, "sprig0", s(-0.13) + (0, 0, 0.03), (-0.03, -0.01, 0.028), (((-1, -0.2, 0.35), 0.085), ((-0.3, -0.4, 1), 0.07)), "body")
    sprig(b, "sprig1", s(-0.16) - (0, 0, 0.03), (0.005, -0.02, -0.04), (((-0.35, -0.3, -1), 0.1), ((0.35, -0.3, -1), 0.085), ((-0.9, -0.2, -0.5), 0.07)), "body")
    sprig(b, "sprig2", s(0.55) + (0, 0, 0.03), (0.0, 0.01, 0.03), (((-1, -0.3, 0.2), 0.085), ((0.15, 0.1, 0.55), 0.06), ((0.9, 0.3, 0.05), 0.07)), "body")
    sprig(b, "sprig3", s(0.6) - (0, 0, 0.03), (0.045, 0.02, -0.03), (((0.9, 0.2, -0.45), 0.105), ((0.25, 0.1, -1), 0.1), ((1, 0.1, 0.15), 0.075)), "body")


def claw(b, name, p, d, l, bone, r=0.0125):
    d = unit(*d); V, F = lick([p, p + d * l * 0.45, p + d * l], [r, r * 0.85, 0.0012], (0, 0, 1), 0.95); b.add(name, (V, F), None, bone, tint=lit(V, F, ("#7B7264", CLAW, "#C6BDAA")), fuse=False, surface="shell")


def add_arms(b):
    # the right one, hanging, a great fist at its end
    b.add("deltR", ell((0.243, 0.0, 0.592), (0.094, 0.105, 0.1)), FUR, "armR")
    b.add("upperR", tube([(0.25, 0.0, 0.58), (0.305, 0.012, 0.48), (0.325, 0.0, 0.41)], [0.094, 0.09, 0.076]), FUR, "armR")
    b.add("foreR", tube([(0.325, 0.0, 0.41), (0.33, -0.03, 0.34), (0.318, -0.062, 0.25)], [0.076, 0.082, 0.062]), FUR, "armR")
    bound(b, "wrapR", [(0.331, -0.014, 0.372), (0.33, -0.036, 0.31), (0.318, -0.062, 0.238)], [0.088, 0.083, 0.069], "armR", turns=5)
    b.add("fistR", ell((0.31, -0.082, 0.195), (0.058, 0.066, 0.054)), FUR, "armR")
    for i in range(4):
        y = -0.03 - 0.034 * i; c = np.array([0.302, y, 0.168 + 0.006 * abs(i - 1.5)]); b.add(f"fingR{i}", tube([c + (0.03, 0, 0.012), c + (0.012, 0, -0.018), c + (-0.022, 0, -0.012)], [0.0215, 0.0215, 0.019], seg=10), FUR, "armR")
        claw(b, f"clawR{i}", c + (-0.03, 0, -0.004), (-0.8, -0.1, 0.5), 0.036, "armR")
    b.add("thumbR", tube([(0.275, -0.115, 0.222), (0.262, -0.14, 0.2), (0.268, -0.142, 0.178)], [0.022, 0.022, 0.019], seg=10), FUR, "armR"); claw(b, "thumbclawR", np.array([0.268, -0.148, 0.17]), (0.1, -0.5, -0.8), 0.036, "armR")
    # the left one, bent up to the staff
    b.add("deltL", ell((-0.243, -0.005, 0.592), (0.094, 0.105, 0.1)), FUR, "armL")
    b.add("upperL", tube([(-0.25, -0.005, 0.58), (-0.305, -0.05, 0.52), (-0.33, -0.1, 0.495)], [0.094, 0.09, 0.08]), FUR, "armL")
    b.add("foreL", tube([(-0.33, -0.1, 0.495), (-0.325, -0.145, 0.58), (-0.295, -0.185, 0.68)], [0.08, 0.08, 0.058]), FUR, "armL")
    bound(b, "wrapL", [(-0.328, -0.142, 0.572), (-0.315, -0.165, 0.625), (-0.293, -0.188, 0.69)], [0.0855, 0.079, 0.065], "armL", turns=4, seed=2.0)
    p, d = STAFF; up = np.array([0, 0, 1.0]); n = unit(*(np.array([0.72, -0.62, 0.0]))); b.add("palmL", ell(p - (0.0, -0.004, 0.048) - n * 0.012, (0.06, 0.06, 0.042)), FUR, "armL")
    R = 0.034 + 0.02
    for i in range(4):                                                          # four fingers over the stalk, their claws down its front
        c = p + d * (-0.052 + 0.0355 * i); A = np.radians((200, 140, 80, 25)); q = [c + (n * math.cos(a) + up * math.sin(a)) * R for a in A]; b.add(f"fingL{i}", tube(q, [0.022, 0.0235, 0.0235, 0.0205], seg=10), FUR, "armL")
        claw(b, f"clawL{i}", q[-1] + n * 0.006 - up * 0.006, n * 0.12 - up, 0.05, "armL", r=0.0135)
    b.add("thumbL", tube([p + n * 0.03 - up * 0.062 + d * 0.06, p + n * 0.052 - up * 0.04 + d * 0.03, p + n * 0.056 - up * 0.032 - d * 0.005], [0.022, 0.0225, 0.019], seg=10), FUR, "armL")
    b.paint(lambda P: 0.45 * smoothstep(0.6, 0.68, P[:, 2]) * (np.abs(P[:, 0]) > 0.2) * (P[:, 1] > -0.13), FURLT, on=["delt"])
    # shag at the elbows, close to the coat
    for s, bone, L in ((1, "armR", ((0.375, 0.055, 0.43, 0.06), (0.392, 0.01, 0.41, 0.055), (0.345, 0.075, 0.46, 0.05))), (-1, "armL", ((-0.37, -0.08, 0.455, 0.055), (-0.335, -0.07, 0.43, 0.055), (-0.35, -0.13, 0.44, 0.05)))):
        for i, (x, y, z, l) in enumerate(L):
            p_ = np.array([x, y, z]); d_ = unit(0.25 * s, 0.25, -1); b.add(f"shag{bone}{i}", lick([p_ - d_ * 0.03 - (0.022 * s, 0.01, 0), p_ - (0.012 * s, 0.004, 0), p_ + d_ * l * 0.55 - (0.004 * s, 0, 0), p_ + d_ * l], [0.026, 0.028, 0.019, 0.0015], (s, 0.2, 0), 0.6), FUR, bone, fuse=False)


GLARE = [(-1.08, -0.5), (-0.5, -0.12), (0.1, 0.26), (0.7, 0.62), (1.1, 0.7), (0.95, 0.0), (0.5, -0.62), (-0.1, -0.86), (-0.7, -0.82)]


def bambrawler(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.838)
    add_body(b); tree = b.skin(0.0095)
    add_face(b, tree); add_coat(b); add_staff(b)
    b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.05)
    eyes_of(b, tree, EYE + (0.002, 0, 0), EYEN, (0.03, 0.0235), GLARE,
            [(None, "#F3EFE2", None), (so.oval(0.46, 0.66, (-0.08, -0.14), n=16), "#6B6872", None), (so.oval(0.25, 0.4, (-0.08, -0.12), n=14), INK, None), (so.oval(0.13, 0.17, (0.08, 0.06), n=10), "#FFFFFF", None)], "#201E26", brow=(0.02, 0.55), line=0.3, rim=1.15, shut="#CFC9C4", base=0.0025)
    add_mane(b); add_arms(b)
    ob = b.build(voxel=0.0105, smooth=4, band=0.006, wband=0.03, name="arms"); eased(ob, "armL", "body", 0.12)
    k.export(out)


if __name__ == "__main__":
    bambrawler(*args())
