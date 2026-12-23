# Cygnelle (No. 2581 of our own, grown from Swanna) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cygnelle.py -- <the export's Cygnelle.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2581-Cygnelle.jpg): Swanna grown into a queen: a tall white swan on
# slate legs, its long neck in an S; Swanna's three white points grown into a crown of feathers, deep blue, ice and
# turquoise, each with an eye in it, standing up from a silver circlet with a blue gem; a slate bill, black at its root
# as far as the eye; wings half raised whose long quills run from white through sea green to deep blue; and a gown of the
# same feathers from its flanks and rump down to the ground and out behind it. Measured in the model's own height.
# `crown_feather` (a notched plume with an eye in it) may be used through sibling("cygnelle").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, slab, srgb, unit, spline, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp, vane, Wing, ROUND = gl.Bird, gl.ramp, gl.vane, gl.Wing, gl.ROUND
states = sibling("raitenko").states
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
so = sibling("somnarna")
ease = sibling("aurelias").ease

WHITE, SHADE, SHADE2 = "#E9F2FA", "#B9CADD", "#9FB4CC"
MINT, TEAL, BLUE, DEEP = "#8FD6CC", "#4FA9C6", "#2F63BE", "#24459E"
SLATE, SLATE2, BLACK, LEG, LEG2 = "#5A7396", "#3E5474", "#1E2838", "#3B597C", "#2C4362"
ICE, CYAN, ROYAL, SILVER = "#C3E9F3", "#4FDDEA", "#2C58C8", "#A9DDE2"
H, HR = np.array([0, -0.125, 0.782]), np.array([0.053, 0.07, 0.052])
NAPE, BIG = np.array([0, -0.06, 0.768]), 1.17                      # the head is grown from the top of the neck


def add_body(b):
    b.add("breast", ell((0, -0.05, 0.452), (0.108, 0.112, 0.125), rot=(-14, 0, 0)), WHITE, "body")
    b.add("trunk", ell((0, 0.045, 0.385), (0.114, 0.165, 0.118), rot=(-20, 0, 0)), WHITE, "body")
    b.add("rump", ell((0, 0.15, 0.335), (0.092, 0.1, 0.082), rot=(-24, 0, 0)), WHITE, "body")
    b.add("neck", tube([(0, -0.055, 0.49), (0, -0.082, 0.565), (0, -0.055, 0.635), (0, -0.012, 0.695), (0, -0.012, 0.752), (0, -0.055, 0.79), (0, -0.1, 0.788)], [0.088, 0.06, 0.047, 0.042, 0.041, 0.045, 0.05]), WHITE, "head")
    b.add("head", ell(H, HR, rot=(12, 0, 0)), WHITE, "head")
    b.add("cheek", ell(H + (0, -0.028, -0.012), (0.045, 0.05, 0.036)), WHITE, "head")
    b.add("belly", ell((0, -0.012, 0.365), (0.11, 0.138, 0.12), rot=(-20, 0, 0)), WHITE, "body")
    b.add("thigh", ell((0.056, 0.03, 0.28), (0.052, 0.08, 0.075)), WHITE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.062, 0.026, 0.25), (0.066, 0.026, 0.195)], [0.038, 0.026]), WHITE, "leg{s}", mirror=True)
    b.paint(lambda P: 0.8 * smoothstep(0.42, 0.26, P[:, 2]) * (P[:, 2] < 0.45), SHADE, on=["breast", "trunk", "rump", "thigh", "shin", "belly"])
    b.paint(lambda P: 0.5 * smoothstep(-0.055, 0.0, P[:, 1] - np.interp(P[:, 2], [0.49, 0.565, 0.635, 0.695, 0.752], [-0.02, -0.06, -0.04, 0.0, 0.0])) * (P[:, 2] > 0.5) * (P[:, 2] < 0.76), SHADE, on=["neck"])
    # black from the bill's root back to the eye
    shrunk = lambda P: NAPE + (P - NAPE) / BIG
    b.paint(lambda P: (lambda P: inside(P[:, 1] - (-0.176 + 0.016 * np.clip((P[:, 2] - 0.79) / 0.02, -1, 1)), 0.004) * inside(np.abs(P[:, 2] - 0.79) - 0.022, 0.004))(shrunk(P)), BLACK, on=["head", "cheek"])


def share(P, W, bi):
    """The neck bends all along: the body's at its foot, the head's only from its middle up."""
    P = P / 0.8; t = smoothstep(0.52, 0.74, P[:, 2]) * (P[:, 1] < 0.09)
    m = W[:, bi["head"]] > 0; W[m] = 0; W[m, bi["head"]] = t[m]; W[m, bi["body"]] = 1 - t[m]
    return W


def add_legs(b):
    foot = [(0, 0.045), (0.018, 0.03), (0.05, -0.088), (0.046, -0.112), (0.028, -0.088), (0.012, -0.115), (0.0, -0.128), (-0.012, -0.115), (-0.028, -0.088), (-0.046, -0.112), (-0.05, -0.088), (-0.018, 0.03)]
    for s, sd in ((1, "R"), (-1, "L")):
        x = 0.066 * s
        V, F = outward(tube([(x, 0.024, 0.205), (x, 0.028, 0.15), (x, 0.03, 0.118), (x, 0.022, 0.08), (x, 0.012, 0.026)], [0.0205, 0.0185, 0.0225, 0.017, 0.0185], seg=12, per=4))
        b.add("shank" + sd, (V, F), None, "leg" + sd, tint=ramp((V[:, 2]) / 0.2, [(0, LEG2), (0.5, LEG), (1, "#4A6A90")]), fuse=False, surface="scales")
        q = math.radians(16 * s); ex, ez = np.array([math.cos(q), math.sin(q), 0]), np.array([-math.sin(q), math.cos(q), 0])
        b.add("web" + sd, slab([(u, v) for u, v in foot], (x, 0.0, 0.011), ex, ez, 0.018), LEG2, "leg" + sd, fuse=False, surface="scales")
        for i, u in enumerate((-0.046, 0.0, 0.046)):
            p = np.array([x, 0.0, 0.0]) + ex * u + ez * (-0.112 if u else -0.126); r = np.array([x, 0.01, 0.026])
            b.add(f"toe{sd}{i}", outward(tube([r, r * 0.45 + p * 0.55 + (0, 0, 0.012), p + (0, 0, 0.0125)], [0.0145, 0.0115, 0.009], seg=9, per=3)), LEG, "leg" + sd, fuse=False, surface="scales")
        for i in range(7):                                                        # the white ends in points over the shank
            a = 2 * math.pi * i / 7; o = np.array([math.sin(a), -math.cos(a), 0]); p = np.array([x, 0.024, 0.215]) + o * 0.022
            b.add(f"cuff{sd}{i}", lick([p + (0, 0, 0.02), p + o * 0.006 - (0, 0, 0.012), p + o * 0.008 - (0, 0, 0.034), p + o * 0.012 - (0, 0, 0.05)], [0.015, 0.0165, 0.01, 0.0015], o, 0.5), "#BACBDE", "leg" + sd, fuse=False)


def quill(b, name, P, w, face, stops, bone, thick=0.013, tilt=8.0, dark=0.86, n=9, shape=None, mirror=False, tone=1.0):
    """One feather along a curve, its colours running to its tip, one half of its vane a tone down."""
    shape = shape or [(0, 0.5), (0.18, 0.8), (0.45, 1), (0.7, 0.94), (0.86, 0.66), (0.96, 0.28), (1, 0.03)]
    L = spline(P, n=n); t = np.linspace(0, 1, n); g = w / 2 * np.interp(t, [q[0] for q in shape], [q[1] for q in shape])
    (V, F), f, u, s = vane(L, g, g * 0.92, face, thick, tilt)
    b.add(name, (V, F), None, bone, tint=np.clip(ramp(f, stops) * np.where(u > 0.5, dark, np.where(u == 0, 0.97, 1.0))[:, None] * tone, 0, 1), fuse=False, mirror=mirror)


LONG = [(0, "#CDE6EC"), (0.3, MINT), (0.52, "#6CC3C8"), (0.72, TEAL), (0.88, BLUE), (1, DEEP)]
MIDS = [(0, "#E1EFF5"), (0.35, "#C2E6E2"), (0.68, MINT), (1, "#63BFC4")]
PALE = [(0, "#D3E0EC"), (0.6, "#DDE9F3"), (1, WHITE)]


class Raised(Wing):
    """The wing half raised: the arm up and out to a high wrist, the long quills falling from it and swept back."""
    EX = unit(0.88, 0.47, 0)
    ARM = [(-0.055, -0.03), (0.02, -0.01), (0.075, 0.05), (0.12, 0.14), (0.155, 0.215), (0.192, 0.2)]


def add_wings(b):
    w = Raised(b, (0.09, 0.03, 0.505)); w.arm(WHITE, radii=(0.05, 0.05, 0.04, 0.034, 0.035, 0.022))
    c = lambda stops, dark=0.86: (lambda f, g, s: ramp(f, stops) * np.where(g > 0.5, dark, 1.0)[:, None])
    w.quills(c(LONG), long=0.56, width=0.068, far=31, near=2, primaries=8, secondaries=6, bow=0.1)
    w.coverts((0.16, 0.34), 0.064, c(MIDS), 10, 0.011, far=24, near=0, bow=0.08)
    w.coverts((0.1, 0.2), 0.062, c(PALE, 0.88), 10, 0.019, far=20, near=0, thick=0.019)
    w.coverts((0.06, 0.1), 0.056, c(PALE, 0.93), 9, 0.026, far=16, near=0, thick=0.018, drop=-0.012)


def add_gown(b, tree):
    """Rows of feathers round the flanks and the rump, each longer than the one above it, that fall to the ground and trail out behind."""
    rows = [(14, 60, 0.31, 0.0, 1.0, 0.092, LONG, 0.02), (13, 62, 0.33, 0.012, 0.74, 0.096, [(0, "#D9EBF1"), (0.35, "#BDE5E0"), (0.7, MINT), (1, "#5DB9C4")], 0.018), (12, 50, 0.355, 0.024, 0.5, 0.094, [(0, SHADE), (0.5, "#D8E5F0"), (1, WHITE)], 0.018)]
    for r, (n, a0, z, out, far, w, stops, thick) in enumerate(rows):
        for i in range(n):
            q = i / (n - 1); a = math.radians(a0 + (360 - 2 * a0) * q); o = np.array([math.sin(a), -math.cos(a), 0]); back = max(-math.cos(a), 0) ** 0.8
            p = np.array([0, 0.075, z]) + o * np.array([0.085, 0.13, 0]) + (0, 0, 0.03 * back)
            end = np.array([o[0] * 0.225 + 0.1 * back, 0.075 + 0.13 * o[1] + 0.34 * back - 0.03 * (1 - back), 0.022 + 0.012 * (i % 2)]); m = np.array([o[0] * 0.185 + 0.03 * back, 0.08 + 0.16 * o[1] + 0.1 * back, 0.155])
            tail = end + np.array([0.045 * o[0] + 0.05 * back, 0.07 * back, 0.006 + 0.028 * back * (i % 3 == 1)])
            L = spline([p, m, end, tail], n=60); L = L[:max(int(60 * far * (1 + 0.04 * math.sin(i * 2.7 + r))), 8)] if far < 1 else L
            f = unit(o[0], o[1] * 0.8 - 0.0, 0.55)
            quill(b, f"gown{r}_{i}", [L[0], L[len(L) // 3], L[2 * len(L) // 3], L[-1]], w * (1 + 0.12 * back), f, stops, "body", thick, tilt=(6 if i % 2 else -4), n=11, tone=(1.0, 0.955)[i % 2])
            L[:] = L + 0
    # the lining, so that no light is seen under it from before: dark blue panels behind the legs
    for i, x in enumerate((-0.12, -0.04, 0.04, 0.12)):
        quill(b, f"lining{i}", [(x * 0.6, 0.13, 0.32), (x, 0.17, 0.2), (x * 1.5 + 0.01, 0.235, 0.035)], 0.13, (0, -1, 0.1), [(0, "#6FBFC0"), (0.5, "#3F93B4"), (1, "#234A9C")], "body", 0.016, n=7, shape=[(0, 0.6), (0.4, 1), (1, 0.9)])
    # scrolls of white down on each flank
    for i, (y, z, d, l, wd, cl) in enumerate(((0.03, 0.46, (0.62, -0.78), 0.15, 0.024, 0), (0.0, 0.42, (0.62, -0.78), 0.15, 0.024, 1), (-0.03, 0.38, (0.62, -0.78), 0.14, 0.023, 0), (-0.05, 0.335, (0.66, -0.75), 0.12, 0.021, 1), (0.06, 0.43, (0.75, -0.66), 0.17, 0.022, 1))):
        P = []
        for k, h in ((0, 0), (0.3, -0.04), (0.6, 0.0), (0.85, 0.06), (1.0, 0.16), (0.94, 0.24)):
            yy, zz = y + d[0] * l * k - d[1] * h * l * -1 * -1, z + d[1] * l * k + d[0] * h * l; q = tree.find_nearest(Vector((0.17, yy, zz)))
            P.append(np.array(q[0]) + np.array(q[1]) * 0.008)
        b.add(f"scroll{i}", lick(P, [wd * 0.6, wd, wd * 0.9, wd * 0.6, wd * 0.36, 0.002], (1, 0, 0.15), 0.5), (WHITE, "#CFDDEB")[cl], "body", fuse=False, mirror=True)
    for i, (x, l) in enumerate(((0, 0.09), (0.04, 0.085), (-0.04, 0.085), (0.075, 0.075), (-0.075, 0.075), (0.02, 0.07), (-0.02, 0.07))):      # the ruff where the neck springs from the back
        p = np.array([x, 0.0 + 1.6 * x * x * 0 + (0.03 if i > 4 else 0.012), 0.545 - 2.2 * x * x - (0.03 if i > 4 else 0)]); d = unit(x * 5, 1, 0.12)
        b.add(f"ruff{i}", lick([p - d * 0.03, p + d * l * 0.3 + (0, 0, 0.004), p + d * l * 0.7, p + d * l + (0, 0, 0.012)], [0.02, 0.024, 0.016, 0.0015], (0, -0.2, 1), 0.5), ("#D3E0EC", SHADE)[i % 2], "body", fuse=False)


# --- the crown -------------------------------------------------------------------------------------------------------
def crown_feather(b, name, p, d, L, w, face, stops, eye, bone="head", thick=0.013, bow=0.0):
    """A stiff plume, its edge notched, a line of light down it and an eye of another colour near its tip."""
    p, d = np.array(p, float), unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f)
    t = np.array([0, 0.12, 0.26, 0.38, 0.4, 0.54, 0.64, 0.66, 0.8, 0.9, 0.97, 1.0]); g = np.array([0.22, 0.4, 0.66, 0.86, 0.68, 0.96, 1.0, 0.84, 0.86, 0.56, 0.22, 0.02]) * w / 2
    P = [p + d * L * q + s * bow * L * q * q for q in t]
    (V, F), a, u, k = vane(P, g, np.interp(t + 0.05, t, g), f, thick)
    b.add(name, (V, F), None, bone, tint=ramp(a, stops) * np.where(u > 0.5, 0.86, np.where(u == 0, 1.0, 0.95))[:, None], fuse=False, surface="skin")
    q = np.array([0, 0.25, 0.5, 0.75, 1.0]); h = np.array([0.03, 0.62, 1.0, 0.6, 0.03]) * w * 0.2
    E = [p + d * L * (0.56 + 0.36 * x) + s * bow * L * (0.56 + 0.36 * x) ** 2 for x in q]
    (V, F), a, u, k = vane(E, h, h, f, thick * 1.75); b.add(name + "eye", (V, F), eye, bone, fuse=False, surface="skin")
    (V, F), a, u, k = vane([p + d * L * x + s * bow * L * x * x for x in (0.05, 0.35, 0.62)], [0.0032, 0.0028, 0.001], [0.0032, 0.0028, 0.001], f, thick * 1.7); b.add(name + "rib", (V, F), eye, bone, fuse=False, surface="skin")


def add_crown(b):
    C = H + np.array([0, 0.012, 0.03]); royal, ice, sea = [(0, DEEP), (0.5, ROYAL), (1, "#3A6BDA")], [(0, "#8CC9D8"), (0.5, "#B9E4EE"), (1, "#DDF4F8")], [(0, "#2F8FB2"), (0.5, "#45B9CE"), (1, "#6FDCE2")]
    back = [(-78, 0.12, royal, CYAN), (-52, 0.155, ice, "#8FD3E2"), (-29, 0.185, royal, CYAN), (-9, 0.2, ice, "#8FD3E2"), (12, 0.212, royal, CYAN), (33, 0.2, ice, "#8FD3E2"), (55, 0.182, royal, CYAN), (78, 0.155, ice, "#8FD3E2"), (102, 0.125, royal, CYAN)]
    for i, (a, l, st, e) in enumerate(back):
        q = math.radians(a - 6); d = unit(math.sin(q), 0.34 + 0.3 * abs(math.sin(q)), math.cos(q)); crown_feather(b, f"crownb{i}", C + np.array([math.sin(q) * 0.03, 0.022, math.cos(q) * 0.012]) + (0, 0.004 * (i % 2), 0), d, l, 0.074, (0.25, -0.95, 0.25), st, e, bow=0.06 * math.sin(q))
    for i, (a, l, st, e) in enumerate(((-58, 0.095, sea, ICE), (-34, 0.112, royal, CYAN), (-12, 0.124, sea, ROYAL), (12, 0.126, sea, ROYAL), (36, 0.118, ice, "#8FD3E2"), (62, 0.108, sea, ICE))):
        q = math.radians(a); d = unit(math.sin(q), 0.08, math.cos(q)); crown_feather(b, f"crownf{i}", C + np.array([math.sin(q) * 0.034, -0.008 - 0.004 * (i % 2), math.cos(q) * 0.012]), d, l, 0.06, (0.25, -0.95, 0.2), st, e)
    for i, (a, l) in enumerate(((140, 0.12), (168, 0.13), (196, 0.13), (224, 0.12))):               # and four that fall down the nape
        q = math.radians(a); d = unit(math.sin(q) * 0.9, 0.9, -0.25 + 0.25 * (i % 2)); crown_feather(b, f"crownn{i}", C + np.array([math.sin(q) * 0.03, 0.03, 0.006]), d, l, 0.062, (0.1, 0.3, 1), (royal, sea)[i % 2], CYAN)
    # the circlet: a band of points round the brow, a gem at the front of it
    for i, a in enumerate(range(-96, 97, 24)):
        q = math.radians(a); o = np.array([math.sin(q) * 0.052, -math.cos(q) * 0.058 + 0.012, 0]); c = H + o + (0, 0, 0.022); n = unit(o[0], o[1], 0.4); x = unit(*np.cross((0, 0, 1.0), n)); h = 0.05 if i == 4 else 0.036 if i % 2 == 0 else 0.028
        up = unit(*(np.array([0, 0, 1.0]) + n * 0.18)); b.add(f"circlet{i}", hull([c + x * 0.0155 - up * 0.012 + n * 0.004, c - x * 0.0155 - up * 0.012 + n * 0.004, c + n * 0.011, c + up * h, c + x * 0.0135 - n * 0.008, c - x * 0.0135 - n * 0.008]), (SILVER, "#7CBFD0")[i % 2], "head", fuse=False, surface="metal")
    c = H + np.array([0, -0.058, 0.043]); b.add("gem", hull([c + (0, -0.006, 0.024), c + (0.0105, -0.002, 0), c - (0.0105, 0.002, 0), c + (0, 0.0, -0.022), c + (0, -0.011, 0.002)]), "#2458D0", "head", fuse=False, surface="metal")


def add_bill(b):
    P = [H + np.array(p) for p in ((0, -0.045, 0.002), (0, -0.083, -0.006), (0, -0.12, -0.034), (0, -0.158, -0.068), (0, -0.172, -0.082))]
    V, F = tube(P, [0.032, 0.0245, 0.0175, 0.0145, 0.0065], seg=16, per=5); L = spline(P, per=8); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1); d = V - L[(j * (len(L) - 1)).astype(int)]
    n = unit(0, -0.62, 0.78); V = V - np.outer(d @ n, n) * (0.35 * smoothstep(0.3, 0.8, j))[:, None]
    b.add("bill", outward((V, F)), None, "head", tint=ramp(j, [(0, BLACK), (0.2, BLACK), (0.25, SLATE), (0.7, SLATE), (0.92, SLATE2), (0.95, "#25303F"), (1, "#25303F")]) * (0.9 + 0.16 * np.clip((d @ n) / 0.02, -1, 1))[:, None], fuse=False, surface="shell")
    b.add("knob", ell(H + (0, -0.074, 0.019), (0.0145, 0.019, 0.0135), sub=3), BLACK, "head", fuse=False, surface="shell")
    for s in (1, -1):
        Q = spline([H + np.array(p) * (s, 1, 1) for p in ((0.024, -0.072, -0.012), (0.0195, -0.1, -0.026), (0.0135, -0.134, -0.053), (0.007, -0.158, -0.074))], n=12)
        b.add(f"gape{s}", outward(tube(Q, np.interp(np.linspace(0, 1, 12), [0, 0.5, 1], [0.0028, 0.0034, 0.002]), seg=6, per=1)), "#26344A", "head", fuse=False)
        b.add(f"nostril{s}", ell(H + np.array([0.0145 * s, -0.103, -0.012]), (0.0035, 0.0085, 0.004), rot=(38, 0, 0), sub=2), "#26344A", "head", fuse=False)


def cygnelle(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.8)
    add_body(b); whole = b.skin(0.0095)
    add_legs(b); add_wings(b); add_gown(b, whole); add_crown(b); add_bill(b)
    k.weigh = share; grown = b.grow(NAPE, BIG, keep=("neck",))
    ob = b.build(voxel=0.0095, smooth=5, band=0.008, wband=0.04)
    ease(ob, {"wing": 0.72}); P, F, _ = k.surfaces[k.name]; whole = BVHTree.FromPolygons(b.back(P).tolist(), F)
    a, h = 0.0345, 0.0285; iris = lambda u, v: ramp((v + h) / (2 * h), [(0, "#8FE6E4"), (0.45, "#3FA9BC"), (1, "#1F5F88")])
    E = [so.Face(whole, grown((0.046, -0.153, 0.796)), (0.84, -0.54, 0.12), s) for s in (1, -1)]
    almond = lambda g, c=(0, 0): [(c[0] + x * a * g, c[1] + y * h * g) for x, y in [(-1.0, -0.42), (-0.7, 0.2), (-0.25, 0.62), (0.3, 0.8), (0.8, 0.72), (1.02, 0.55), (0.9, 0.05), (0.5, -0.55), (0.0, -0.82), (-0.55, -0.78)]]
    lid = so.stroke([(-a * 1.12, -0.34 * h), (-a * 0.55, 0.5 * h), (0.15 * a, 0.9 * h), (a * 0.9, 0.85 * h), (a * 1.45, 1.05 * h)], 0.0115)
    shade = [(-a * 1.0, 0.0), (-a * 0.5, 0.75 * h), (0.2 * a, 1.2 * h), (a * 1.1, 1.25 * h), (a * 1.5, 1.5 * h), (a * 1.05, 1.85 * h), (0.2 * a, 1.65 * h), (-a * 0.6, 1.15 * h)]
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            g = 1 - 2 * i
            b.add("shadow" + sd, cutout(f.at, shade, 0.002, 0.006, 0.02), "#7CC3CE", "head", fuse=False, surface="skin")
            so.eye(b, f, "eye" + sd, state, [(almond(1.16), "#122038", None, 0.0035), (almond(0.95), "#F4FBFF", None, 0.0055), (so.oval(a * 0.6, h * 0.76, (0.04 * a, 0.0)), iris, None, 0.0072), (so.oval(a * 0.27, h * 0.42, (0.02 * a, 0.02 * h), n=16), "#10203A", None, 0.0088), (so.oval(a * 0.17, h * 0.2, ((0.02 - 0.24 * g) * a, 0.32 * h), n=12), "#FFFFFF", None, 0.0104)],
                   (a, h), "#122038", brow=(0.2, 0.55), line=0.32, fine=0.02)
            if state == "Open":
                b.add("lid" + sd, cutout(f.at, lid, 0.0085, 0.007, 0.02), "#122038", "head", fuse=False, surface="skin")
            if state in ("Open", "Fierce"):
                for j, (u, v, x, y) in enumerate(((0.95, 0.75, 0.62, 0.62), (0.6, 0.85, 0.42, 0.85))):
                    b.add(f"lash{sd}{j}", cutout(f.at, [(a * u - 0.004, h * v + 0.004), (a * (u + x), h * (v + y)), (a * u + 0.005, h * v - 0.004)], 0.007, 0.006, 0.02), "#122038", "head", fuse=False, surface="skin")
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    cygnelle(*args())
