# Fulgurex (No. 2880 of our own, grown from Dracozolt) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fulgurex.py -- <the export's Fulgurex.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2880-Fulgurex.jpg): the two halves of Dracozolt grown into one beast.
# The bird that was stuck on the drake's front now has a long curved neck of its own that joins the halves, a hooked grey
# beak and an open, scowling eye; its pale crest has become forked green horns with lightning in them and a fall of orange
# hair; orange feathers lie in a great ruff over the shoulders, its arms reach to the thighs and are fledged at the
# elbows, and the drake below stands on two scaled green legs with a heavy tail that ends in a sheaf of lit crystals.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, unit, spline, frames, smoothstep, outward, tri, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
lit = sibling("excavabbit").lit
crystal = sibling("borealeon").crystal
so = sibling("somnarna")
eyes_of = sibling("excavabbit").eyes_of
ease = sibling("aurelias").ease
cling = sibling("prismaria").cling

ORANGE = ("#A83C16", "#DD5C1C", "#F58A34")                                # shade, feather, light
AMBER, YELLOW, CREAM = "#DE8A34", "#EBB63E", "#E3CE82"
GREEN = ("#4C652B", "#6E873F", "#96AB56")
MARK, BELLY, BELLYD = "#D9C840", "#D0B356", "#A88A3A"
BEAK, CLAW, INK = ("#77725F", "#A8A38C", "#CFCAB4"), ("#4E4B44", "#85807A", "#B5B0A4"), "#1E1712"
SPARK = ("#827C18", "#B0A626", "#D4C83A", "#F2EA80")

H, HR = np.array([0, -0.108, 0.842]), np.array([0.062, 0.076, 0.062])      # the head, written at the drawing's size
BIG = 1.24                                                                 # and grown so, or it is lost on its long neck
NECK = [(0, -0.040, 0.560), (0, -0.064, 0.625), (0, -0.056, 0.695), (0, -0.036, 0.752), (0, -0.046, 0.808), (0, -0.080, 0.834)]
TAIL = [(0, 0.080, 0.360), (0.010, 0.200, 0.285), (0.040, 0.330, 0.185), (0.095, 0.455, 0.105), (0.170, 0.555, 0.085), (0.235, 0.610, 0.135), (0.262, 0.630, 0.190)]
TRAD = [0.112, 0.098, 0.078, 0.064, 0.055, 0.047, 0.036]


def lock(b, name, P, r, axis, stops, bone, f=0.42, tones=None, mirror=False, surface="fur"):
    """A feather or a lock along P, r its half width in the middle, flat across axis; stops its colours from root to tip."""
    n = len(P); V, F = lick(P, r * np.interp(np.linspace(0, 1, n), [0, 0.28, 0.62, 0.85, 1], [0.62, 1.0, 0.86, 0.46, 0.03]), axis, f)
    L = spline(P, per=8); a = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1.0); C = ramp(a, stops); N = lit(V, F, ("#6E6E6E", "#BEBEBE", "#FFFFFF")) / srgb("#BEBEBE")
    b.add(name, (V, F), None, bone, tint=np.clip(C * (0.45 + 0.55 * N), 0, 1), fuse=False, mirror=mirror, surface=surface)


def side_of(tree):
    def at(y, z, l):
        R = []
        for a, c, h in zip(np.ravel(y), np.ravel(z), np.ravel(np.broadcast_to(l, np.shape(y)))):
            t = tree.ray_cast(Vector((0.5, a, c)), Vector((-1.0, 0, 0))); R.append(np.array(t[0]) + np.array(t[1]) * h if t[0] is not None else np.array([0.10, a, c]))
        return np.array(R)
    return at


# ==== the drake ================================================================================================================
def add_body(b):
    A = lambda n, c, r, col=GREEN[1], bone="body", **kw: b.add(n, ell(c, r, **kw), col, bone)
    A("pelvis", (0, 0.045, 0.375), (0.108, 0.112, 0.094)); A("belly", (0, 0.000, 0.425), (0.086, 0.080, 0.090), AMBER)
    A("ribs", (0, -0.030, 0.515), (0.094, 0.080, 0.090), AMBER); A("shoulders", (0, -0.026, 0.560), (0.112, 0.070, 0.056), AMBER)
    b.add("neck", tube(NECK, [0.070, 0.058, 0.050, 0.046, 0.046, 0.048], seg=20), AMBER, "head")
    b.add("tail", tube(TAIL, TRAD, seg=20), GREEN[1], "tail")
    # great bent legs: the thigh forward to the knee, the hock high behind, broad three-toed feet
    b.add("thigh", ell((0.106, 0.026, 0.322), (0.074, 0.108, 0.120), rot=(-24, 0, 0)), GREEN[1], "leg{s}", mirror=True)
    b.add("knee", tube([(0.110, 0.010, 0.300), (0.122, -0.030, 0.226), (0.128, 0.022, 0.158), (0.132, 0.052, 0.100), (0.134, 0.030, 0.050)], [0.074, 0.060, 0.047, 0.041, 0.043]), GREEN[1], "leg{s}", mirror=True)
    b.add("foot", ell((0.136, -0.006, 0.030), (0.049, 0.062, 0.030)), GREEN[1], "leg{s}", mirror=True)
    for i, (a, L) in enumerate(((-26, 0.088), (4, 0.100), (34, 0.086))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([0.136, -0.018, 0.026])
        b.add(f"toe{i}", tube([o, o + d * L * 0.55 + (0, 0, 0.006), o + d * L - (0, 0, 0.004)], [0.026, 0.0245, 0.0195]), GREEN[1], "leg{s}", mirror=True)
        P = [o + d * (L - 0.004) + (0, 0, 0.002), o + d * (L + 0.026) + (0, 0, 0.004), o + d * (L + 0.050) - (0, 0, 0.014)]; V, F = outward(tube(P, [0.0165, 0.0125, 0.0012], seg=9, per=4))
        b.add(f"claw{i}", (V, F), None, "leg{s}", tint=lit(V, F, CLAW), fuse=False, mirror=True, surface="shell")
    V, F = outward(tube([(0.134, 0.058, 0.034), (0.134, 0.086, 0.028), (0.134, 0.104, 0.010)], [0.016, 0.012, 0.0012], seg=9, per=4)); b.add("spur", (V, F), None, "leg{s}", tint=lit(V, F, CLAW), fuse=False, mirror=True, surface="shell")


def paint_body(b):
    P_ = np.array(TAIL); L = spline(P_, n=80); T, X, Y = frames(L, face=(0, 0, 1.0)); R = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, 7), TRAD)
    def tail(P):                                                                                    # how high round the tail, and how far along
        j = np.argmin(((P[:, None] - L[None]) ** 2).sum(2), 1); return ((P - L[j]) * Y[j]).sum(1) / R[j] * np.sign(Y[40][2]), j / 79.0
    body = ["pelvis", "belly", "ribs", "shoulders"]
    waist = lambda P: 0.462 + 0.045 * smoothstep(-0.02, 0.06, P[:, 1]) - 0.030 * smoothstep(0.0, -0.06, P[:, 1]) + 0.012 * tri(np.arctan2(P[:, 0], -P[:, 1]) * 3.2)
    b.paint(lambda P: inside(P[:, 2] - waist(P), 0.004), GREEN[1], on=body)
    b.paint(lambda P: inside(waist(P) - P[:, 2], 0.004), AMBER, on=["pelvis"])
    # the pale breast runs down to a yellow belly between the thighs and on along under the tail
    w = lambda z: np.interp(z, [0.27, 0.32, 0.38, 0.44, 0.50, 0.56, 0.62], [0.046, 0.058, 0.066, 0.058, 0.050, 0.042, 0.038])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - w(P[:, 2]) - 0.004 * tri(P[:, 2] / 0.028), 0.003) * inside(P[:, 1] - 0.0, 0.02), BELLY, on=body)
    b.paint(lambda P: inside(P[:, 1] - np.interp(P[:, 2], [0.56, 0.625, 0.695, 0.76, 0.82, 0.86], [-0.052, -0.070, -0.066, -0.048, -0.066, -0.12]), 0.004), CREAM, on=["neck"])
    def under(P):
        h, s = tail(P); return inside(h + 0.30 + 0.05 * tri(s * 13), 0.05)
    b.paint(under, BELLY, on=["tail"])
    b.paint(lambda P: under(P) * inside(np.abs((tail(P)[1] * 13) % 1 - 0.5) - 0.07, 0.03), BELLYD, on=["tail"])
    return L, T, X, Y, R


def add_scales(b, tree, tail):
    """Yellow marks on flank, thigh and foot; along the spine a row of scutes to the tail's end."""
    at = side_of(tree); st = dict(fuse=False, mirror=True, surface="scales")
    for i, (y, z, w, h, t) in enumerate(((0.052, 0.402, 0.0125, 0.0085, 30), (0.074, 0.374, 0.0135, 0.0095, 40), (0.040, 0.366, 0.0105, 0.0085, 20), (0.082, 0.336, 0.0130, 0.0090, 60), (0.056, 0.332, 0.0130, 0.0095, 40), (0.070, 0.300, 0.0115, 0.0085, 50), (0.030, 0.334, 0.0085, 0.0070, 20), (0.020, 0.184, 0.0115, 0.0080, 40), (0.044, 0.166, 0.0115, 0.0080, 60), (0.030, 0.148, 0.0085, 0.0065, 40))):
        a = math.radians(t); O = [(y + w * math.cos(q) * math.cos(a) - h * math.sin(q) * math.sin(a), z + w * math.cos(q) * math.sin(a) + h * math.sin(q) * math.cos(a)) for q in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
        b.add(f"spot{i}", cutout(at, O, 0.0028, 0.006, 0.012), MARK, "leg{s}", **st)
    for i, P in enumerate(([(-0.052, 0.352), (-0.030, 0.338), (-0.010, 0.350), (0.008, 0.336)], [(-0.058, 0.318), (-0.036, 0.304), (-0.014, 0.316), (0.006, 0.302)], [(-0.058, 0.284), (-0.038, 0.270), (-0.018, 0.282), (0.004, 0.268)])):
        b.add(f"scale{i}", cutout(at, so.stroke(P, 0.0072), 0.0026, 0.006, 0.012), "#A6BC52", "leg{s}", **st)
    top = lambda x, y: (lambda t: (np.array(t[0]), np.array(t[1])) if t[0] is not None else (None, None))(tree.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, -1.0))))
    for i, (a, d) in enumerate(((-26, 0), (4, 0), (34, 0))):
        q = math.radians(a); e = np.array([math.sin(q), -math.cos(q)]); s = np.array([-e[1], e[0]])
        for j in range(4):
            c = np.array([0.136, -0.018]) + e * (0.012 + 0.0195 * j); w = 0.0105 + 0.001 * j
            def on(u, v, l, c=c, e=e, s=s):
                R = []
                for x, y, h in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u)))):
                    p = c + s * x + e * y; t = tree.ray_cast(Vector((p[0], p[1], 0.075)), Vector((0, 0, -1.0))); R.append(np.array(t[0]) + np.array(t[1]) * h if t[0] is not None else np.array([p[0], p[1], 0.03]))
                return np.array(R)
            b.add(f"band{i}{j}", cutout(on, [(-w, -0.0055), (w, -0.0055), (w * 0.9, 0.006), (-w * 0.9, 0.006)], 0.0026, 0.006, 0.012), MARK, "leg{s}", **st)
    L, T, X, Y, R = tail; up = Y * np.sign(Y[40][2]); X = X * np.sign(X[40][0])
    # the marks down the tail's side, and the scutes
    for i in range(9):
        j = int(15 + i * 6.2); c = L[j]; o = unit(*(X[j] * 0.90 + up[j] * 0.40)); t = T[j]; n = np.cross(t, o)
        for s in (1, -1):
            o_ = unit(*(X[j] * 0.90 * s + up[j] * 0.40)); m = np.cross(t, o_); q = tree.ray_cast(Vector(c + o_ * R[j] * 2.0), Vector(-o_)); p = np.array(q[0]) if q[0] is not None else c + o_ * R[j]
            k = 0.0195 * (1 - 0.035 * i); V, F = hull([p + t * k * u + m * k * v + o_ * h for u, v, h in ((-1.1, 0, -0.004), (0, 0.62, -0.004), (1.1, 0, -0.004), (0, -0.62, -0.004), (-0.6, 0, 0.0032), (0, 0.32, 0.0036), (0.6, 0, 0.0032), (0, -0.32, 0.0036))]); b.add(f"mark{i}{s}", (V, F), MARK, "tail", fuse=False, surface="scales")
    S = [(np.array([0, 0.105 - 0.028 * i, 0.470 + 0.016 * i]), unit(0, 0.75, 0.66), 0.026 - 0.002 * i, unit(0, -0.6, 0.7)) for i in range(2)]
    S += [(L[j] + up[j] * R[j] * 0.97, unit(*(up[j] + T[j] * 0.9)), 0.029 * (1 - 0.35 * j / 79), -T[j]) for j in range(8, 74, 5)]
    for i, (p, d, r, f) in enumerate(S):
        x = unit(*np.cross(d, f)); h = r * 2.0; V, F = hull([p + x * r * 0.75 - d * r * 0.4, p - x * r * 0.75 - d * r * 0.4, p - f * r * 1.2 - d * r * 0.5, p + f * r * 1.0 - d * r * 0.5, p + d * h]); b.add(f"scute{i}", (V, F), None, "tail" if i > 3 else "body", tint=lit(V, F, ("#7D8C2E", "#B5B83C", "#DDD65A")), fuse=False, surface="scales")


def add_sheaf(b, tail):
    """The crystals at the tail's end: one tall, the rest crowding down round it, all lit."""
    L, T, X, Y, R = tail; e = L[-1]; up = unit(0.10, 0.18, 1.0); s = unit(0.853, 0.522, 0); f = np.array([0.52, -0.85, 0.15]); n0 = len(b.k.parts)
    for i, (a, c, k, w, h, d) in enumerate(((0.02, 0.02, 0.245, 0.074, 0.000, 0.06), (0.36, 0.05, 0.180, 0.060, -0.010, 0.0), (-0.34, 0.08, 0.175, 0.058, -0.014, 0.0), (0.70, 0.10, 0.140, 0.052, -0.030, -0.1), (-0.66, 0.12, 0.128, 0.048, -0.034, -0.1), (0.18, 0.75, 0.140, 0.052, -0.030, 0.0), (-0.22, 0.80, 0.128, 0.050, -0.040, 0.0), (0.55, 0.70, 0.112, 0.046, -0.048, 0.0), (0.12, -0.70, 0.150, 0.052, -0.020, 0.0), (-0.30, -0.75, 0.125, 0.048, -0.034, 0.0), (0.52, -0.62, 0.115, 0.046, -0.044, 0.0), (1.05, 0.15, 0.096, 0.040, -0.052, 0.0))):
        g_ = unit(*(up + s * a + f * c * 0.55)); p = e + up * (h - 0.012) + s * a * 0.026 + f * c * 0.026; crystal(b, f"spark{i}", p, g_, f, k * 1.12, w * 1.14, "tail", seed=i * 7 + 1, tones=SPARK[::-1], thick=0.72)
    for p in b.k.parts[n0:]:
        p["glow"] = "#E8DC40"


# ==== the bird =================================================================================================================
def add_head(b):
    b.add("skull", ell(H, HR), YELLOW, "head"); b.add("cheek", ell(H + (0.026, -0.020, -0.020), (0.038, 0.050, 0.036)), CREAM, "head", mirror=True); b.add("bridge", ell(H + (0, -0.052, 0.012), (0.036, 0.036, 0.034)), YELLOW, "head")
    hd = ["skull", "cheek", "bridge"]; plain = b.paint; small = lambda P: H + (P - H) / BIG
    class b_:
        paint = staticmethod(lambda m, c, on: plain(lambda P: m(small(P)), c, on=on))
    b_.paint(lambda P: inside(P[:, 2] - (H[2] - 0.010 + 0.006 * tri(P[:, 1] / 0.02)), 0.003) * inside(P[:, 1] - H[1] - 0.045, 0.01), CREAM, on=hd)
    b_.paint(lambda P: inside((H[2] + 0.034 + 0.30 * (-(P[:, 1] - H[1]) - 0.02).clip(0, 1) + 0.006 * tri(P[:, 0] / 0.02)) - P[:, 2], 0.004), ORANGE[1], on=hd)
    b_.paint(lambda P: inside(H[1] + 0.036 - P[:, 1], 0.006), ORANGE[1], on=hd)
    g.beak(b, H, lambda t: ramp(t, [(0, BEAK[1]), (0.35, BEAK[2]), (0.7, BEAK[1]), (1, BEAK[0])]), BEAK[0], size=0.86)
    for s in (1, -1):
        b.add(f"nostril{s}", ell(H + (s * 0.0235, -0.098, 0.014), (0.0050, 0.0085, 0.0042), rot=(12, 0, 0), sub=2), INK, "head", fuse=False, surface="shell")
        V, F = outward(tube([H + np.array(p) * (s, 1, 1) for p in ((0.028, -0.090, -0.030), (0.041, -0.066, -0.026), (0.050, -0.040, -0.014))], [0.0036, 0.0036, 0.0010], seg=7, per=4)); b.add(f"gape{s}", (V, F), INK, "head", fuse=False, surface="skin")


def add_crest(b):
    """The orange hair, off the brow and down the nape, over the ears two sprigs of green."""
    st = [(0, ORANGE[0]), (0.35, ORANGE[1]), (0.8, ORANGE[1]), (1, ORANGE[2])]; n = 0
    for z, y, x, d, L, r in ((0.056, -0.030, 0.000, (0, 0.80, 0.62), 0.082, 0.021), (0.052, 0.006, 0.026, (0.22, 0.90, 0.42), 0.092, 0.022), (0.050, 0.020, 0.0, (0, 1, 0.38), 0.105, 0.023), (0.034, 0.036, 0.034, (0.34, 0.92, 0.10), 0.102, 0.023), (0.026, 0.052, 0.0, (0.0, 1, 0.02), 0.115, 0.024),
                             (0.010, 0.046, 0.032, (0.30, 0.86, -0.32), 0.110, 0.023), (-0.004, 0.056, 0.0, (0, 0.86, -0.50), 0.120, 0.024), (-0.020, 0.044, 0.030, (0.24, 0.64, -0.70), 0.112, 0.022), (-0.044, 0.060, 0.0, (0, 0.55, -0.85), 0.115, 0.022), (-0.060, 0.056, 0.024, (0.16, 0.40, -0.90), 0.100, 0.020), (0.010, 0.020, 0.052, (0.52, 0.80, -0.20), 0.080, 0.018), (-0.016, 0.022, 0.050, (0.42, 0.70, -0.52), 0.084, 0.018)):
        for s in ((1, -1) if x else (1,)):
            p, d_ = H + np.array([x * s, y, z]), unit(d[0] * s, d[1], d[2]); o = unit(*(p - H + np.array([0, 0.0, 0.01]))); o = unit(*(o - d_ * (o @ d_))); lock(b, f"hair{n}", [p - d_ * L * 0.28 - o * 0.012, p, p + d_ * L * 0.5 + o * 0.006, p + d_ * L + o * 0.002 - np.array([0, 0, L * 0.12])], r, o, st, "head", f=0.5); n += 1
    for s in (1, -1):
        for i, (z, L) in enumerate(((-0.012, 0.052), (-0.028, 0.040))):
            p = H + (s * 0.050, -0.004 + 0.012 * i, z); d = unit(0.45 * s, 0.9, 0.12 - 0.3 * i); lock(b, f"sprig{s}{i}", [p - d * 0.012, p + d * L * 0.4, p + d * L], 0.0130, unit(s, -0.2, 0.1), [(0, GREEN[0]), (0.6, GREEN[1]), (1, GREEN[2])], "head", f=0.5)


def add_horns(b):
    """Two forked horns a side, drawn like lightning: green at the root, yellow at the point, a bolt of light down each."""
    up = np.array([0, 0, 1.0])
    A = [(0, 0), (4, 42), (48, 74), (122, 122), (118, 90), (150, 94), (300, 206), (166, 40), (150, 54), (98, 56), (62, 24), (44, -22), (20, -26)]
    B = [(0, 0), (8, 22), (70, 42), (96, 10), (240, 74), (106, -30), (92, -12), (52, -8), (20, -30)]
    for nm, O, line, k, root, ex, ez in (("horn", A, [(22, -8), (40, 40), (98, 88), (112, 72), (150, 72), (232, 146), (280, 188)], 0.00044, (0.028, -0.026, 0.048), (0.88, 0.47, 0.0), (0.06, 0.42, 1.0)),
                                         ("prong", B, [(14, -6), (56, 18), (92, -4), (160, 26), (216, 58)], 0.00047, (0.050, 0.002, 0.022), (0.80, 0.60, 0.0), (0.10, 0.06, 1.0))):
        for s in (1, -1):
            m = np.array([s, 1, 1.0]); x = unit(*ex) * m; z = np.array(ez) * m; z = unit(*(z - x * (z @ x))); n = np.cross(x, z); n = n * -np.sign(n[1]); o = H + np.array(root) * m
            at = lambda u, v, l, o=o, x=x, z=z, n=n: o + np.ravel(u)[:, None] * k * x + np.ravel(v)[:, None] * k * z + n * np.ravel(np.broadcast_to(l, np.shape(u)))[:, None]
            far = max(p[0] for p in O); V, F = cutout(at, O, 0.0085, 0.017, 26); t = np.clip(((V - o) @ x) / k / far, 0, 1); C = ramp(t, [(0, GREEN[0]), (0.18, GREEN[1]), (0.48, "#A3AE46"), (0.75, MARK), (1, "#F6EE7A")]); b.add(f"{nm}{s}", (V, F), None, "head", tint=C, fuse=False, surface="shell")
            W = so.stroke(line, 15)
            for q in (1, -1):
                V, F = cutout(lambda u, v, l, q=q: at(u, v, np.ravel(l) * q), W, 0.0104, 0.004, 26); b.add(f"{nm}bolt{s}{q}", (V, F), "#FFF06A", "head", fuse=False, glow="#FFF06A", surface="shell")


def add_ruff(b):
    """Feathers over the shoulders: short ones down to a point on the breast, long ones thrown back behind in three layers."""
    for i in range(10):                                                                             # what they are rooted in
        a = 2 * math.pi * (i + 0.5) / 10; k = (1 - math.cos(a)) / 2; b.add(f"mane{i}", ell((math.sin(a) * 0.080, -0.036 - math.cos(a) * 0.058, 0.540 + 0.090 * k ** 0.8), (0.044, 0.040, 0.044), sub=3), ORANGE[1], "body")
    b.add("bib", ell((0, -0.084, 0.505), (0.056, 0.030, 0.056), rot=(-8, 0, 0)), ORANGE[1], "body")
    st, br = [(0, ORANGE[0]), (0.3, ORANGE[1]), (0.8, ORANGE[1]), (1, ORANGE[2])], [(0, ORANGE[1]), (0.4, ORANGE[1]), (0.75, ORANGE[2]), (1, "#F9A848")]; n = 0
    rows = [  # degrees round from the front, height, how far out and up it goes, length, half width
        ((0, 0.548, 0.10, -1.0, 0.118, 0.030), (17, 0.560, 0.14, -1.0, 0.108, 0.031), (38, 0.572, 0.26, -1.0, 0.092, 0.031), (60, 0.580, 0.46, -1.0, 0.090, 0.032), (82, 0.586, 0.66, -1.0, 0.098, 0.034), (104, 0.592, 0.72, -1.0, 0.118, 0.036), (126, 0.594, 0.70, -1.0, 0.144, 0.038), (149, 0.594, 0.66, -1.0, 0.160, 0.039), (172, 0.594, 0.64, -1.0, 0.168, 0.039)),
        ((10, 0.588, 0.20, -1.0, 0.082, 0.028), (30, 0.594, 0.32, -1.0, 0.078, 0.029), (52, 0.602, 0.56, -0.90, 0.078, 0.030), (75, 0.610, 0.85, -0.66, 0.086, 0.032), (98, 0.616, 0.95, -0.56, 0.108, 0.035), (120, 0.620, 0.95, -0.54, 0.134, 0.037), (143, 0.622, 0.95, -0.56, 0.148, 0.038), (164, 0.622, 0.95, -0.60, 0.154, 0.038)),
        ((40, 0.616, 0.60, -0.60, 0.056, 0.025), (66, 0.624, 1.0, -0.36, 0.062, 0.026), (92, 0.632, 1.0, -0.26, 0.084, 0.029), (115, 0.638, 1.0, -0.26, 0.108, 0.032), (137, 0.642, 1.0, -0.32, 0.120, 0.034), (158, 0.642, 1.0, -0.40, 0.124, 0.035), (180, 0.642, 1.0, -0.44, 0.126, 0.035))]
    for r, row in enumerate(rows):
        for i, (a, z, out_, up, L, w) in enumerate(row):
            for s in ((1, -1) if 0 < a < 178 else (1,)):
                q = math.radians(a) * s; o = np.array([math.sin(q), -math.cos(q), 0]); z_ = z - 0.054 * ((1 + math.cos(q)) / 2) ** 1.3 + 0.022 * (1 - math.cos(q)) / 2; p = np.array([0, -0.034, z_]) + o * (0.092, 0.074, 0) * (1.0 - 0.10 * r); d = unit(*(o * out_ + np.array([0, 0.0, up]))); up_ = np.array([0, 0, 1.0]); f = unit(*np.cross(np.cross(d, o + up_ * 0.35), d))
                P = [p - d * L * 0.30 - f * 0.010, p + f * 0.004, p + d * L * 0.52 + f * 0.012, p + d * L * 1.0 + f * (0.004 if i % 2 else 0.020)]
                lock(b, f"ruff{n}", P, w, f, br if (i + r) % 3 == 0 else st, "body", f=0.46); n += 1


def add_arms(b):
    """Long arms, bent, fledged from the elbow; four long grey claws to a hand."""
    S, E, W = np.array([0.096, -0.030, 0.545]), np.array([0.142, 0.000, 0.440]), np.array([0.150, -0.092, 0.345])
    b.add("upper", tube([S, (S + E) / 2 + (0.006, 0.002, 0), E], [0.047, 0.043, 0.038]), AMBER, "arm{s}", mirror=True)
    b.add("fore", tube([E, (E + W) / 2 + (0.003, -0.002, -0.006), W], [0.038, 0.037, 0.0265]), AMBER, "arm{s}", mirror=True)
    b.add("palm", tube([W, W + (0.001, -0.014, -0.028), W + (0.001, -0.020, -0.046)], [0.027, 0.029, 0.026]), YELLOW, "arm{s}", mirror=True)
    d = unit(*(W - E)); b.paint(lambda P: smoothstep(0.03, 0.10, (P * np.where(P[:, :1] < 0, -1.0, 1.0) @ np.array([1.0, 0, 0])) * 0 + ((np.abs(P[:, 0]) - E[0]) * d[0] + (P[:, 1] - E[1]) * d[1] + (P[:, 2] - E[2]) * d[2])), YELLOW, on=["fore"])
    o = W + (0.001, -0.020, -0.044)
    for i, (x, y, L) in enumerate(((-0.021, -0.006, 0.040), (-0.004, -0.013, 0.046), (0.014, -0.009, 0.044), (0.026, 0.006, 0.036))):
        p = o + (x, y, 0); e = unit(x * 6, -0.22 + y * 4, -1.0); q = p + e * L; b.add(f"finger{i}", tube([p, p + e * L * 0.55 + (0, -0.004, 0), q], [0.0135, 0.0130, 0.0110], seg=12, per=4), YELLOW, "arm{s}", mirror=True)
        V, F = outward(tube([q - e * 0.004, q + e * 0.018 + (0, -0.002, 0), q + e * 0.036 + (0, 0.008, 0)], [0.0105, 0.0082, 0.0010], seg=8, per=4)); b.add(f"talon{i}", (V, F), None, "arm{s}", tint=lit(V, F, CLAW), fuse=False, mirror=True, surface="shell")
    st = [(0, AMBER), (0.35, "#E89A38"), (0.7, YELLOW), (1, "#F6E070")]                              # the elbow's fan
    for i in range(7):
        t = i / 6; p = E + (W - E) * (t * 0.72) + (0.012, 0.016, 0.004); e = unit(0.34, 1.0, 0.52 - 0.95 * t); L = 0.118 - 0.040 * t
        lock(b, f"quill{i}", [p - e * 0.026, p + e * L * 0.10, p + e * L * 0.6 + (0.003, 0, 0.002), p + e * L], 0.0195, (0.90, -0.42, 0.10), st, "arm{s}", f=0.36, mirror=True)
    for i, (t, L) in enumerate(((0.05, 0.060), (0.26, 0.062), (0.50, 0.056), (0.74, 0.046))):
        p = E + (W - E) * t + (0.028, 0.006, 0.006); e = unit(0.18, 0.85, 0.10 - 0.5 * t); lock(b, f"covert{i}", [p - e * 0.022 - (0.008, 0, 0), p, p + e * L * 0.55 + (0.006, 0, 0), p + e * L + (0.004, 0, 0)], 0.0160, (0.96, -0.2, 0.1), [(0, AMBER), (0.6, AMBER), (1, YELLOW)], "arm{s}", f=0.36, mirror=True)
    ob = b.build(voxel=0.0072, smooth=4, band=0.006, wband=0.02, name="arms"); ease(ob, {"arm": 0.68})


EYE = [(-1.0, -0.46), (-0.55, -0.02), (0.0, 0.34), (0.55, 0.60), (1.0, 0.66), (0.98, 0.05), (0.6, -0.55), (0.05, -0.84), (-0.55, -0.82)]


def fulgurex(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); tail = paint_body(b); add_head(b); add_crest(b); add_horns(b); grown = b.grow(H, BIG, keep=("neck",)); add_ruff(b)
    tree = b.skin(0.0100)
    add_scales(b, tree, tail); add_sheaf(b, tail)
    parts = [p for p in k.parts if not p["fuse"]]
    def weigh(P, W, bi):                                                                            # neck and tail pass into the body along their length
        w = W[:, bi["head"]].copy(); s = smoothstep(0.575, 0.680, P[:, 2]); W[:, bi["head"]] = w * s; W[:, bi["body"]] += w * (1 - s)
        w = W[:, bi["tail"]].copy(); s = smoothstep(0.13, 0.34, P[:, 1]); W[:, bi["tail"]] = w * s; W[:, bi["body"]] += w * (1 - s); return W
    k.weigh = weigh
    ob = b.build(voxel=0.0100, smooth=4, band=0.007, wband=0.05)
    cling(b, ob, parts, ("mark", "scute", "spot", "scale"))
    add_arms(b)
    ring = lambda x, y, r, q: [(x + r * math.cos(t), y + q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    eyes_of(b, tree, grown(H + (0.050, -0.046, 0.010)), unit(0.72, -0.68, 0.06), (0.0410, 0.0325), EYE, [(None, "#EEF0EA", None), (ring(-0.06, -0.12, 0.42, 0.56), "#8A8F92", None), (ring(-0.06, -0.12, 0.20, 0.40), INK, None), (ring(-0.24, 0.12, 0.13, 0.16), "#FFFFFF", None)], INK, brow=(0.16, 0.55), rim=1.20,
            lashes=([(-1.25, -0.48), (-0.55, 0.10), (0.2, 0.60), (1.0, 0.96), (1.5, 1.12)], 0.0105))
    k.export(out)


if __name__ == "__main__":
    fulgurex(*args())
