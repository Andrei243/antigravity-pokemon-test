# Reynardine (No. 2828 of our own, grown from Thievul) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/reynardine.py -- <the export's Reynardine.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2828-Reynardine.jpg) and its three views: Thievul grown leaner and longer
# in the leg, its white gone to lilac: a mask of glowing lilac fur swept back from the eyes like a pair of wings, a black
# moustache curled up at both its ends, a black ruff edged in lilac over a lilac breast, black boots to the elbow, and one
# great red tail that sweeps down and out and parts into three, each tip a lilac band and a black flame.
# Joints: body (0, 0, 0.325), head (0, -0.165, 0.51), tail (0, 0.165, 0.348), leg (0.047, -0.11, 0.29), hind (0.047, 0.132, 0.29).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, slab, ell, tube, srgb, unit, spline, smoothstep, inside, outward, boxy, tri, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
so, ex = sibling("somnarna"), sibling("excavabbit")

RED, REDL, REDD = "#9C3F2C", "#B04E35", "#7C2F25"
DARK, DARKL = "#2B1C26", "#453140"
LILAC, LILACL, LILACD = "#BFA3C9", "#D3BCDC", "#9A7FA8"
MASK, IRIS, INK = "#CDB0E4", "#8E5FC4", "#1C1019"


# ==== the body =================================================================================================================
LX, FY, HY = 0.05, -0.108, 0.13


def add_body(b):
    b.add("chest", ell((0, -0.082, 0.348), (0.066, 0.088, 0.088)), RED, "body")
    b.add("waist", ell((0, 0.03, 0.36), (0.055, 0.105, 0.062)), RED, "body")
    b.add("rump", ell((0, 0.112, 0.358), (0.064, 0.078, 0.074)), RED, "body")
    b.add("neck", tube([(0, -0.1, 0.4), (0, -0.135, 0.49)], [0.054, 0.05]), RED, "head")
    b.add("shoulder", ell((LX - 0.004, FY + 0.002, 0.3), (0.038, 0.052, 0.085)), RED, "leg{s}", mirror=True)
    b.add("fore", tube([(LX, FY, 0.25), (LX + 0.004, FY - 0.004, 0.16), (LX + 0.006, FY - 0.002, 0.08), (LX + 0.006, FY - 0.006, 0.03)], [0.034, 0.0265, 0.024, 0.0245]), RED, "leg{s}", mirror=True)
    b.add("thigh", ell((LX, HY - 0.004, 0.305), (0.046, 0.066, 0.092), rot=(-10, 0, 0)), RED, "hind{s}", mirror=True)
    b.add("hock", tube([(LX + 0.002, HY + 0.012, 0.24), (LX + 0.006, HY + 0.044, 0.165), (LX + 0.007, HY + 0.034, 0.085), (LX + 0.007, HY + 0.02, 0.03)], [0.04, 0.0275, 0.0235, 0.0245]), RED, "hind{s}", mirror=True)
    for nm, bone, y in (("paw", "leg{s}", FY - 0.03), ("hpaw", "hind{s}", HY)):
        b.add(nm, ell((LX + 0.007, y, 0.021), (0.031, 0.044, 0.021), deform=boxy(2.3)), DARK, bone, mirror=True)
        for i, x in enumerate((-0.019, 0.0, 0.019)):
            b.add(f"{nm}toe{i}", ell((LX + 0.007 + x, y - 0.032 + abs(x) * 0.4, 0.0175), (0.0115, 0.019, 0.0165), sub=3), DARK, bone, mirror=True)
    # the boots, their tops drawn up in a point before each leg, and the lilac of the breast
    def boot(top, y0, front):
        def m(P):
            d = np.clip((P[:, 1] - y0) * front, -0.035, 0.035); return inside(P[:, 2] - (top + 0.55 * d), 0.003) * inside(np.abs(P[:, 1] - y0) - 0.09, 0.004)
        return m
    b.paint(boot(0.222, FY, -1), DARK, on=["fore", "shoulder", "paw"])
    b.paint(boot(0.2, HY + 0.03, 1), DARK, on=["hock", "thigh", "hpaw"])
    def breast(P):
        x, y, z = P.T; w = np.interp(z, [0.255, 0.3, 0.36, 0.42], [0.0, 0.034, 0.056, 0.062]) + 0.005 * tri(z * 26)
        return inside(np.abs(x) - w, 0.003) * inside(y + 0.1, 0.004) * inside(z - 0.415, 0.004)
    b.paint(breast, LILAC, on=["chest", "neck", "shoulder"])
    b.paint(lambda P: 0.4 * smoothstep(0.32, 0.28, P[:, 2]) * inside(np.abs(P[:, 1]) - 0.1, 0.03), REDD, on=["waist", "chest", "rump"])


# ==== the head ==================================================================================================================
H, HR = np.array([0, -0.158, 0.56]), np.array([0.092, 0.08, 0.078])


def add_head(b):
    b.add("skull", ell(H, HR), RED, "head")
    b.add("jowl", ell(H + (0, -0.018, -0.032), (0.078, 0.066, 0.046)), RED, "head")
    b.add("muzzle", tube([H + (0, -0.05, -0.022), H + (0, -0.1, -0.033), H + (0, -0.138, -0.037)], [0.05, 0.033, 0.021]), RED, "head")
    b.add("chin", tube([H + (0, -0.06, -0.05), H + (0, -0.118, -0.051)], [0.032, 0.0155]), RED, "head")


def ear(b, s):
    n = unit(0.42 * s, -1, 0.05); m = np.array([s, 1, 1.0]); P = [np.array(p) * m for p in ((0.05, -0.135, 0.6), (0.066, -0.128, 0.655), (0.084, -0.118, 0.708), (0.1, -0.106, 0.768))]
    P = list(spline(P, n=9)); g = lambda r: np.interp(np.arange(9) / 8, np.arange(4) / 3, r) + 0.05 * np.array(r[1]) * np.sin(np.arange(9) / 8 * math.pi)
    V, F = lick(P, g([0.034, 0.037, 0.0265, 0.0015]), n, 0.42); z = V[:, 2] - 0.655 - 0.5 * np.abs(V[:, 0] - (0.066 + (V[:, 2] - 0.655) * 0.3) * s)
    b.add(f"ear{s}", (V, F), None, "head", tint=ramp(z / 0.01, [(0, RED), (1, DARK)]), fuse=False)
    Q = [p + n * f for p, f in zip([P[0], P[3], P[5], P[8]], (0.013, 0.0145, 0.0115, 0.004))]; Q[3] = Q[2] + (Q[3] - Q[2]) * 0.55; Q[0] = Q[0] + (Q[1] - Q[0]) * 0.1
    V, F = lick(spline(Q, n=9), g([0.0225, 0.0265, 0.0185, 0.0015]), n, 0.3); b.add(f"earin{s}", (V, F), None, "head", tint=ramp((V[:, 2] - 0.61) / 0.12, [(0, LILACD), (0.35, LILAC), (1, LILACL)]), fuse=False)
    for i, (x, l) in enumerate(((-0.012, 0.05), (0.006, 0.062))):
        p = Q[0] + np.array([x * s, 0, 0.0]) + n * 0.005; e = p + (P[5] - P[0]) * l / 0.12
        b.add(f"earfur{s}{i}", lick([p, (p + e) / 2 + n * 0.006, e + n * 0.004], [0.009, 0.008, 0.001], n, 0.5), LILACL, "head", fuse=False)


WING = [(-0.034, -0.024), (-0.016, -0.031), (0.006, -0.031), (0.022, -0.041), (0.029, -0.027), (0.044, -0.03), (0.046, -0.012), (0.063, -0.008), (0.058, 0.008), (0.068, 0.024), (0.066, 0.054), (0.047, 0.036), (0.02, 0.034), (-0.012, 0.024), (-0.031, 0.002)]


def add_face(b, tree):
    E = [so.Face(tree, EP, EN, s) for s in (1, -1)]
    for s, f in zip((1, -1), E):
        b.add(f"mask{s}", cutout(f.at, WING, 0.0035, 0.009, 0.014), MASK, "head", fuse=False, glow=MASK)
        b.add(f"lid{s}", cutout(f.at, so.stroke([(-0.02, 0.005), (0.004, 0.0215), (0.036, 0.024)], 0.0045), 0.0055, 0.006, 0.01), LILACD, "head", fuse=False)
    tip = H + (0, -0.158, -0.026)
    b.add("nose", ell(tip, (0.0165, 0.0125, 0.0125), sub=3), INK, "head", fuse=False, surface="skin")
    b.add("noselight", ell(tip + (0.003, -0.0095, 0.007), (0.0065, 0.0045, 0.003), sub=2), "#6E5A6C", "head", fuse=False, surface="skin")
    side = caster(tree, lambda u, v: (H + np.array([0, -0.06, -0.04]) + unit(math.sin(u), -math.cos(u), 0) * 0.25 + (0, 0, v), -unit(math.sin(u), -math.cos(u), 0)))
    for s in (1, -1):
        b.add(f"smile{s}", cutout(side, so.stroke([(0.08 * s, -0.015), (0.5 * s, -0.021), (0.95 * s, -0.015), (1.25 * s, 0.002)], 0.007), 0.0025, 0.007, 0.03), INK, "head", fuse=False)
        m = np.array([s, 1, 1.0]); L = np.array([H + np.array(p) for p in ((0.003, -0.151, -0.044), (0.028, -0.144, -0.043), (0.054, -0.128, -0.058), (0.084, -0.11, -0.064), (0.112, -0.1, -0.053), (0.118, -0.098, -0.031), (0.103, -0.1, -0.022), (0.094, -0.101, -0.032))]) * m
        b.add(f"tash{s}", outward(tube(L, [0.0075, 0.0098, 0.0098, 0.0086, 0.0078, 0.0068, 0.0056, 0.003], seg=10, per=5)), DARK, "head", fuse=False, surface="hair")
        for i, (p, d, l, r) in enumerate((((0.07, 0.0, -0.022), (0.62, 0.42, -0.42), 0.075, 0.03), ((0.064, -0.012, -0.045), (0.5, 0.4, -0.85), 0.066, 0.022), ((0.074, 0.01, 0.006), (0.7, 0.62, -0.1), 0.066, 0.022))):
            p, d = H + np.array(p) * m, unit(*(np.array(d) * m)); e = p + d * l
            V, F = lick([p - d * 0.02, p + d * l * 0.35, p + d * l * 0.72 - (0, 0, 0.003), e + (0, 0, 0.006)], [r * 0.8, r, r * 0.55, 0.0012], (0, 1, 0.3), 0.5); b.add(f"cheek{s}{i}", (V, F), None, "head", tint=ex.lit(V, F, (REDD, RED, REDL)), fuse=False)


# ==== the ruff =====================================================================================================================
def add_ruff(b):
    b.add("ruff", ell((0, -0.118, 0.448), (0.078, 0.07, 0.042), rot=(-14, 0, 0)), DARK, "body")
    b.add("ruffront", ell((0, -0.166, 0.4), (0.05, 0.03, 0.055), rot=(-14, 0, 0)), DARK, "body")
    c = np.array([0, -0.118, 0.45])
    def fall(tag, rows, tones, f):
        for i, (a, up, l, r) in enumerate(rows):
            for s in ((1, -1) if a not in (0, 180) else (1,)):
                q = math.radians(a) * s; o = np.array([math.sin(q), -math.cos(q), 0]); p = c + o * (0.056, 0.05, 0) * 1.0 + (0, 0, 0.006 - 0.2 * max(math.cos(q), 0) * 0.12); d = unit(*(o * 1.0 + (0, 0, up))); e = p + d * l
                k = np.array([0, 0, 0.018 if up > -0.6 else 0.0]) + o * (0.0 if up > -0.6 else -0.006)
                V, F = lick([p - d * 0.012, p + d * l * 0.38 + o * 0.006, p + d * l * 0.75, e + k], [r * 0.8, r, r * 0.6, 0.0012], unit(*np.cross(d, np.cross((0, 0, 1.0), o))), f); b.add(f"{tag}{i}{s}", (V, F), None, "body", tint=ex.lit(V, F, tones), fuse=False)
    # lilac beneath, black over it: at the shoulders the locks flick up and out, before the breast they fall to a point
    fall("under", ((22, -2.2, 0.122, 0.026), (50, -0.85, 0.112, 0.028), (78, -0.12, 0.11, 0.027), (100, 0.22, 0.102, 0.024)), (LILACD, LILAC, LILACL), 0.5)
    fall("over", ((0, -1.7, 0.13, 0.036), (17, -1.6, 0.108, 0.036), (38, -0.95, 0.092, 0.036), (64, -0.25, 0.084, 0.035), (92, 0.12, 0.08, 0.031), (118, 0.15, 0.076, 0.028), (146, 0.1, 0.074, 0.028), (180, 0.05, 0.074, 0.028)), (DARK, DARK, DARKL), 0.6)
    # the lilac flame at the throat
    O = [(0.0, -0.04), (0.012, -0.018), (0.024, -0.01), (0.021, -0.002), (0.034, 0.014), (0.024, 0.014), (0.02, 0.032), (0.009, 0.019), (0.0, 0.026)]
    b.add("flame", slab(O + [(-u, v) for u, v in O[-2:0:-1]], (0, -0.222, 0.404), (1, 0, 0), (0, 0.16, 1), 0.016), LILAC, "body", fuse=False)


# ==== the tail =====================================================================================================================
TD, TN = unit(0.56, 0.83, 0), unit(0.83, -0.56, 0)
TO = np.array([0.0, 0.145, 0.0])
TIPS = {"a": ([(0.09, 0.27), (0.158, 0.215), (0.196, 0.3), (0.186, 0.4), (0.19, 0.47), (0.24, 0.575)], -0.012), "b": ([(0.13, 0.21), (0.215, 0.18), (0.262, 0.265), (0.262, 0.36), (0.276, 0.425), (0.345, 0.505)], 0.012), "c": ([(0.15, 0.17), (0.25, 0.14), (0.316, 0.2), (0.34, 0.275), (0.356, 0.33), (0.4, 0.42)], -0.01)}


def tail_at(s, z, off=0.0):
    return TO + TD * s + TN * off + np.array([0, 0, z])


def add_tail(b):
    b.add("trunk", tube([tail_at(*p) for p in ((0.0, 0.372), (0.04, 0.352), (0.085, 0.282), (0.13, 0.205), (0.185, 0.158), (0.24, 0.158))], [0.034, 0.042, 0.054, 0.064, 0.062, 0.045], seg=22), RED, "tail")
    lines = {}
    for n, (L, off) in TIPS.items():
        P = [tail_at(s, z, off * min(i / 2, 1)) for i, (s, z) in enumerate(L)]; e = P[4] + (P[5] - P[4]) * 0.3
        b.add(f"tip{n}", tube(P[:5] + [e], [0.04, 0.043, 0.04, 0.036, 0.034, 0.02], seg=18), RED, "tail"); lines[n] = np.array(P)
    for n, P in lines.items():
        L = spline(P[:5], n=60); A = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
        def band(Q, L=L, A=A):
            D = np.linalg.norm(Q[:, None] - L[None], axis=2); i = D.argmin(1); o = Q - L[i]; a = np.arctan2(o @ TN, o @ TD)
            return inside(A[-1] - 0.088 + 0.024 * tri(a / (2 * math.pi) * 5) - A[i], 0.003)
        b.paint(band, LILAC, on=[f"tip{n}"])
    b.paint(lambda Q: 0.4 * smoothstep(0.17, 0.11, Q[:, 2]), REDD, on=["trunk", "tip"])
    # the black flames: locks out of the lilac, one of them the tip
    for n, P in lines.items():
        d0 = unit(*(P[4] - P[3])); p = P[4]; e = P[5]; out = unit(*(e - p)); side = unit(*(TD - d0 * (TD @ d0)))
        for i, (o, h, l, r, bend) in enumerate(((0.0, 0.0, 1.0, 0.038, 0.026), (0.016, 0.006, 0.6, 0.026, 0.026), (0.02, -0.006, 0.36, 0.02, 0.022), (-0.012, 0.0, 0.7, 0.026, 0.006), (0.0, 0.016, 0.62, 0.025, 0.014), (0.0, -0.016, 0.66, 0.025, 0.012))):
            q = p + side * o * 0.8 + TN * h - d0 * 0.026; t = p + side * o + TN * h * 0.9 + (e - p) * l + side * bend
            L = [q, p + side * o + TN * h + d0 * 0.03 * l, p + side * o * 0.9 + TN * h + (e - p) * l * 0.62 - side * 0.006, t]
            V, F = lick(L, [r * 0.6, r, r * 0.66, 0.0012], TN, 0.8); b.add(f"brush{n}{i}", (V, F), None, "tail", tint=ex.lit(V, F, (DARK, DARK, DARKL)), fuse=False)


def add_tail_fur(b, tree):
    P = []
    for s, z, way, l in ((0.085, 0.2, (0.55, -0.8), 0.05), (0.13, 0.12, (0.8, -0.45), 0.055), (0.185, 0.075, (1, -0.1), 0.06), (0.25, 0.08, (1, 0.35), 0.055), (0.16, 0.36, (-0.25, 1), 0.045), (0.33, 0.16, (0.7, 0.7), 0.05), (0.045, 0.27, (0.3, -1), 0.045)):
        q = tree.find_nearest(Vector(tail_at(s, z))); P.append((np.array(q[0]), np.array(q[1]), TD * way[0] + np.array([0, 0, way[1]]), l))
    sibling("remedino").tips(b, "tailfur", P, RED, "tail", w=0.022, off=0.35)


EP, EN = H + (0.047, -0.07, 0.008), (0.52, -0.86, 0.1)
ALMOND = [(-1.0, -0.42), (-0.5, 0.22), (0.05, 0.56), (0.6, 0.66), (1.0, 0.6), (0.82, -0.12), (0.4, -0.62), (-0.15, -0.78), (-0.65, -0.66)]


def reynardine(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_head(b); add_tail(b); tree = b.skin(0.0068)
    add_face(b, tree); ear(b, 1); ear(b, -1); add_ruff(b); add_tail_fur(b, tree)
    b.build(voxel=0.0068, smooth=4, band=0.005, wband=0.04)
    ex.eyes_of(b, tree, EP, EN, (0.0262, 0.0195), ALMOND,
               [(None, "#EFE6F6", None), (so.oval(0.56, 0.8, (0.02, -0.06), n=20), IRIS, None), (so.oval(0.17, 0.62, (0.02, -0.06), n=12), "#24102E", None), (so.oval(0.17, 0.21, (0.24, 0.2), n=10), "#FFFFFF", None)], INK,
               brow=(-0.02, 0.5), line=0.32, fine=0.01, rim=1.14, base=0.0055, lashes=([(-1.35, -0.62), (-0.6, 0.24), (0.05, 0.66), (0.7, 0.84), (1.4, 0.9)], 0.0068))
    k.export(out)


if __name__ == "__main__":
    reynardine(*args())
