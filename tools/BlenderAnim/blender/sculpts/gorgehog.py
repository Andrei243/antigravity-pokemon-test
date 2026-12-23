# Gorgehog (No. 2877 of our own, grown from Morpeko) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gorgehog.py -- <the export's Gorgehog.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2877-Gorgehog.jpg): Morpeko fed until it is round, and its two moods
# in one body: the split hood of the forebear has gone right through it, yellow on its right side and dark purple on its
# left from the crown to the feet, before and behind. A great back of quills, two red cheek pouches as large as its head
# is deep, a scowling bear's face with a gnawer's teeth, a rope for a belt with the seed pouch on it, and a tail like a
# spring in the two colours.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, on_ell, outward, tri, hull, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
cap = sibling("excavarch").cap
so = sibling("somnarna")
states = sibling("raitenko").states
lit = sibling("excavabbit").lit

YEL = ("#B99A1E", "#EBDD2A", "#F8F26E")                                   # shade, coat, light
PUR = ("#251B36", "#382B4E", "#5B4A80")
RED, REDD, REDL = "#D4423E", "#A02C34", "#F0A098"
ROPE, ROPED, POUCH, POUCHD = "#93845F", "#5C5038", "#8C7B59", "#5E5139"
INK, NOSE, TOOTH = "#140E1A", "#3A1A28", "#F3EEDC"

BC, BR = np.array([0, 0.000, 0.098]), np.array([0.090, 0.078, 0.083])      # the belly
HC, HR = np.array([0, -0.020, 0.222]), np.array([0.071, 0.060, 0.055])     # the head
QC, QR = np.array([0, 0.033, 0.180]), np.array([0.088, 0.077, 0.124])      # the back under its quills
SIDE = lambda s: PUR if s > 0 else YEL


# ==== the body, whole and then parted ==========================================================================================
def add_body(b):
    A = lambda n, c, r, bone="body", **kw: b.add(n, ell(c, r, **kw), YEL[1], bone)
    A("belly", BC, BR); A("chest", (0, -0.006, 0.152), (0.075, 0.062, 0.056)); A("back", QC, QR)
    A("head", HC, HR, "head"); A("jowl", (0, -0.030, 0.196), (0.066, 0.050, 0.036), "head")
    b.add("snout", tube([(0, -0.060, 0.214), (0, -0.090, 0.212), (0, -0.102, 0.211)], [0.031, 0.0225, 0.0175]), YEL[1], "head")
    b.add("ear", ell((0.056, -0.030, 0.271), (0.0235, 0.0100, 0.0250), rot=(0, 26, -14)), YEL[1], "head", mirror=True)
    b.add("thigh", ell((0.047, -0.008, 0.050), (0.042, 0.050, 0.040)), YEL[1], "leg{s}", mirror=True)
    b.add("shin", tube([(0.052, -0.010, 0.045), (0.055, -0.012, 0.028)], [0.030, 0.0262]), YEL[1], "leg{s}", mirror=True)
    b.add("foot", ell((0.056, -0.034, 0.0135), (0.027, 0.038, 0.0135)), YEL[1], "leg{s}", mirror=True)
    for i, x in enumerate((-0.0155, 0.0, 0.0155)):
        b.add(f"toe{i}", ell((0.056 + x, -0.066 + abs(x) * 0.35, 0.0115), (0.0092, 0.013, 0.0112), sub=3), YEL[1], "leg{s}", mirror=True)


def add_arms(b):
    b.add("arm", tube([(0.064, -0.018, 0.158), (0.094, -0.024, 0.128), (0.106, -0.036, 0.096)], [0.029, 0.027, 0.021]), YEL[1], "arm{s}", mirror=True)
    b.add("hand", ell((0.107, -0.042, 0.082), (0.018, 0.0195, 0.019)), YEL[1], "arm{s}", mirror=True)
    for i, (x, y) in enumerate(((-0.009, -0.013), (0.0015, -0.016), (0.012, -0.011))):
        b.add(f"finger{i}", tube([(0.107 + x, -0.042 + y * 0.8, 0.078), (0.107 + x * 1.05, -0.042 + y * 1.2, 0.0635)], [0.0072, 0.0060], seg=10, per=4), YEL[1], "arm{s}", mirror=True)


def part(b):
    """The purple half, its edge a run of fur points down the breast, straight on the face."""
    def edge(P):
        z = P[:, 2]; fur = 0.0075 * (0.5 + 0.5 * tri(z / 0.030)) * inside(z - 0.178, 0.006) * inside(0.030 - z, 0.01)
        return -0.004 - fur
    b.paint(lambda P: inside(edge(P) - P[:, 0], 0.0016), PUR[1])


# ==== the quills ==============================================================================================================
def add_quills(b):
    rs = np.random.RandomState(2877); n = 0
    rows = [(-27, 5, 34, 0.040), (-9, 7, 60, 0.054), (12, 9, 74, 0.060), (36, 8, 78, 0.060), (59, 9, 80, 0.058), (81, 8, 80, 0.056), (102, 9, 78, 0.054), (122, 8, 72, 0.050), (140, 8, 68, 0.048), (155, 6, 56, 0.044)]
    for j, (th, m, wide, L) in enumerate(rows):
        for i in range(m):
            la = -wide + 2 * wide * (i + 0.5) / m + rs.uniform(-3, 3); t, l = math.radians(th + rs.uniform(-4, 4)), math.radians(la)
            d = np.array([math.sin(l), math.cos(l) * math.sin(t), math.cos(l) * math.cos(t)])
            p, nr = on_ell(QC, QR, d)
            if np.linalg.norm((p - (math.copysign(0.054, p[0]), -0.022, 0.272)) * (1, 0.8, 1)) < 0.029:
                continue                                                                           # the ears stand clear of them
            flow = np.array([0.22 * math.sin(l), math.cos(t), -math.sin(t)]); flow = unit(*(flow - nr * (flow @ nr)))
            lift = np.interp(th, [-27, 12, 80, 141], [0.70, 0.80, 0.66, 0.42]); w = unit(*(nr * lift + flow * 0.80)); e = unit(*(nr * lift * 0.45 + flow))
            k = L * rs.uniform(0.88, 1.14); r = 0.0150 * (0.9 if j == 0 else 1.0)
            s = 1 if p[0] > -0.004 else -1; T = SIDE(s)
            P = [p - w * k * 0.30, p + w * k * 0.10, p + w * k * 0.55, p + w * k * 0.75 + e * k * 0.32]
            V, F = lick(P, [r * 0.95, r, r * 0.62, 0.0008], nr, 0.72); a = np.clip(((V - p) @ w) / k, 0, 1)
            C = ramp(a, [(0, T[0]), (0.22, T[1]), (0.62, T[1]), (1, T[2])]); up = lit(V, F, (T[0], T[1], T[2]))
            b.add(f"quill{n}", (V, F), None, "body" if th > 0 else "head", tint=C * 0.6 + up * 0.4, fuse=False, surface="fur"); n += 1


# ==== the face ================================================================================================================
def caster(tree, d=(0, 1.0, 0)):
    d = np.array(d, float)
    def at(x, z, l):
        R = []
        for a, c, h in zip(np.ravel(x), np.ravel(z), np.ravel(np.broadcast_to(l, np.shape(x)))):
            t = tree.ray_cast(Vector(np.array([a, 0, c]) - d * 0.3), Vector(d)); R.append((np.array(t[0]) + np.array(t[1]) * h) if t[0] is not None else np.array([a, -0.03, c]))
        return np.array(R)
    return at


def add_face(b, tree):
    at = caster(tree)
    # the cheek pouches, full, and the light on them
    for s in (1, -1):
        c, r = np.array([s * 0.0625, -0.050, 0.1985]), np.array([0.0330, 0.0310, 0.0325]); V, F = ell(c, r); q = (V - c) @ unit(0.1, -0.45, 0.85) / 0.032
        b.add(f"cheek{s}", (V, F), None, "head", tint=ramp(q, [(-0.75, REDD), (-0.45, REDD), (-0.36, RED), (0.6, RED), (1, "#E05650")]), fuse=False, surface="skin")
        f = cap(c, r, unit(0.30 * s + 0.12, -0.80, 0.52)); O = [(0.32 * math.cos(t) * 0.8 + 0.10 * math.sin(t), 0.24 * math.sin(t) + 0.10 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
        b.add(f"shine{s}", cutout(f, O, 0.0008, 0.003, 0.12), REDL, "head", fuse=False, surface="skin")
        # the ear's hollow
        o = np.array([s * 0.0575, -0.0405, 0.2715])
        b.add(f"hollow{s}", ell(o, (0.0150, 0.0040, 0.0165), rot=(0, 26 * s, -14 * s), sub=3), PUR[0] if s > 0 else YEL[0], "head", fuse=False, surface="skin")
    V, F = ell((0, -0.1155, 0.2185), (0.0145, 0.0100, 0.0110), sub=3); b.add("nose", (V, F), None, "head", tint=lit(V, F, ("#22101A", NOSE, "#8A5A68")), fuse=False, surface="skin")
    # the mouth: a crooked line under the snout, up into the cheek, a gnawer's two teeth before it and two fangs at its corner
    b.add("mouth", cutout(at, so.stroke([(-0.032, 0.2005), (-0.018, 0.1915), (0.0, 0.1925), (0.018, 0.1890), (0.034, 0.1990)], 0.0046), 0.0022, 0.004, 0.006), INK, "head", fuse=False, surface="skin")
    for i, (x, w, h) in enumerate(((-0.0056, 0.0052, 0.0150), (0.0052, 0.0052, 0.0150))):
        y = at([0.0], [0.190], 0.0)[0][1]
        b.add(f"incisor{i}", hull([(x * 1.12 + u * w * (1 - 0.12 * q), y - 0.0035 + v, 0.1960 - h * q) for u in (-1, 1) for v in (-0.0035, 0.005) for q in (0, 1)]), TOOTH, "head", fuse=False, surface="shell")
    for i, x in enumerate((0.0205, 0.0285, -0.0215)):
        z = np.interp(abs(x), [0.018, 0.034], [0.1905, 0.1985]); b.add(f"fang{i}", cutout(at, [(x - 0.0042, z), (x + 0.0042, z), (x, z - 0.0105)], 0.0042, 0.006, 0.006), TOOTH, "head", fuse=False, surface="shell")
    # the calm side's lamp on the furious one: a drop of yellow over the eye
    b.add("spot", cutout(at, [(0.0215 + 0.0036 * math.cos(t), 0.2615 + 0.0062 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.0022, 0.004, 0.005), YEL[1], "head", fuse=False, surface="fur")


EYE = [(-1.0, -0.10), (-0.62, 0.16), (0.0, 0.46), (0.60, 0.80), (0.98, 0.72), (1.0, 0.10), (0.78, -0.55), (0.30, -0.88), (-0.30, -0.86), (-0.78, -0.55)]


def add_eyes(b, tree):
    a, h = 0.0180, 0.0170; places = [so.Face(tree, (0.0345, -0.075, 0.2425), unit(0.42, -0.90, 0.12), s) for s in (1, -1)]
    big = lambda O, m: [(u * a * m, v * h * m) for u, v in spline([(*q, 0) for q in O], per=4, closed=True)[:, :2]]
    ring = lambda x, y, r, q: [(x * a + r * a * math.cos(t), y * h + q * h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    within = sibling("excavabbit").within
    def lay(state):
        for f, s in zip(places, (1, -1)):
            dark = PUR[1] if s > 0 else YEL[1]; ink = INK; line = "#BBAAE4" if s > 0 else INK; own = big(EYE, 0.99)
            L = [(big(EYE, 1.24), ink, None, 0.0020), (big(EYE, 1.0), "#EFE6EE", None, 0.0030), (within(ring(-0.06, -0.04, 0.70, 0.84), own), "#7A2430", None, 0.0038), (within(ring(-0.08, 0.02, 0.44, 0.54), own), "#1D0C14", None, 0.0046), (within(ring(0.02 + 0.16 * s, 0.22, 0.20, 0.21), own), "#FFFFFF", None, 0.0054)]
            so.eye(b, f, "eye" + "LR"[s > 0], state, L, (a, h), ink if state in ("Open", "Fierce") else line, brow=(0.22, 0.62), line=0.34, fine=0.007)
            if state == "Open":                                                                    # the scowl
                b.add("frown" + "LR"[s > 0], cutout(f.at, so.stroke([(-1.35 * a, 0.12 * h), (-0.4 * a, 0.48 * h), (0.5 * a, 0.98 * h), (1.10 * a, 1.24 * h)], 0.0064), 0.0062, 0.005, 0.007), INK, "head", fuse=False, surface="fur")
    states(b, lay)


# ==== the belt, the pouch and the tail ==========================================================================================
def add_belt(b, tree):
    N = 72; P = []
    for i in range(N):
        a = 2 * math.pi * i / N; d = np.array([math.sin(a), -math.cos(a), 0]); z = 0.0925 + 0.004 * math.sin(a)
        t = tree.ray_cast(Vector(np.array([0, 0, z]) + d * 0.3), Vector(-d)); P.append(np.array(t[0]) + d * 0.0035)
    from sculptkit import loop, frames
    V, F = loop(P, 0.0074, seg=10, per=2); m = len(V) // 10; i, j = np.divmod(np.arange(len(V)), 10); tw = (i / m * 44 + j / 10) % 1
    b.add("rope", (V, F), None, "body", tint=np.where((tw < 0.20)[:, None], srgb(ROPED), srgb(ROPE)), fuse=False, surface="leather")
    at = lambda a, z, h: (lambda d: np.array(tree.ray_cast(Vector(np.array([0, 0, z]) + d * 0.3), Vector(-d))[0]) + d * h)(np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]))
    k = at(16, 0.093, 0.007); b.add("knot", ell(k, (0.0115, 0.0095, 0.0105), sub=3), ROPE, "body", fuse=False, surface="leather")
    for i, (x, l) in enumerate(((-0.006, 0.026), (0.007, 0.022))):
        b.add(f"end{i}", outward(tube([k, k + (x, -0.005, -0.012), k + (x * 1.7, -0.004, -l)], [0.0055, 0.0052, 0.0060], seg=8, per=3)), ROPED if i else ROPE, "body", fuse=False, surface="leather")
    c = at(46, 0.080, 0.010); n = unit(math.sin(math.radians(46)), -math.cos(math.radians(46)), 0.1); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); R = np.stack([x, n, y])
    put = lambda s, o: (s[0] @ R + c + x * o[0] + n * o[1] + y * o[2], s[1])
    bag = lambda V: V * np.stack([1 + 0.18 * np.clip(-V[:, 2], -1, 1), np.ones(len(V)), np.ones(len(V))], 1)
    V, F = outward(put(ell((0, 0, 0), (0.0215, 0.0150, 0.0220), deform=bag, sub=3), (0, 0, -0.004))); b.add("pouch", (V, F), None, "body", tint=lit(V, F, (POUCHD, POUCH, "#A99871")), fuse=False, surface="leather")
    V, F = outward(put(ell((0, 0, 0), (0.0245, 0.0175, 0.0075), sub=3), (0, 0.001, 0.0135))); b.add("lip", (V, F), None, "body", tint=lit(V, F, (POUCHD, ROPE, "#B4A67F")), fuse=False, surface="leather")
    for i, (u, v, w, col) in enumerate(((-0.013, 0.006, 0.0150, "#C33A38"), (-0.003, 0.010, 0.0165, "#E8D23A"), (0.008, 0.009, 0.0160, "#7A3A8C"), (0.0155, 0.004, 0.0140, "#C33A38"), (0.003, 0.003, 0.0205, "#7FA83C"), (-0.008, 0.000, 0.0195, "#8E3A94"))):
        b.add(f"seed{i}", outward(put(ell((0, 0, 0), (0.0063,) * 3, sub=2), (u, v, w))), col, "body", fuse=False, surface="shell")


def add_tail(b):
    """A spring: its axis runs out behind to the left and up, daylight between its turns; yellow without, purple within."""
    A = spline([(0.022, 0.082, 0.056), (0.062, 0.112, 0.064), (0.102, 0.138, 0.090), (0.128, 0.156, 0.128)], n=150); t = np.linspace(0, 1, 150)
    from sculptkit import frames
    T, X, Y = frames(A, face=(0, 0, 1.0)); ph = 2 * math.pi * 5.0 * t + 2.4; r = np.interp(t, [0, 0.08, 0.35, 0.8, 0.94, 1], [0.012, 0.024, 0.027, 0.021, 0.015, 0.006])
    N = X * np.cos(ph)[:, None] + Y * np.sin(ph)[:, None]; L = A + N * r[:, None]
    L = np.vstack([[(0.0, 0.055, 0.060)], L, [L[-1] + (0.004, 0.000, 0.016)]]); R = np.concatenate([[0.010], np.interp(t, [0, 0.1, 0.8, 1], [0.0092, 0.0084, 0.0072, 0.0050]), [0.0010]])
    V, F = outward(tube(L, R, seg=10, per=1)); q = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); M = np.vstack([N[:1], N, N[-1:]])
    out_ = ((V - L[q]) * M[q]).sum(1) / R[q]; b.add("spring", (V, F), None, "tail", tint=np.where((out_ > -0.28)[:, None], srgb(YEL[1]), srgb(PUR[1])), fuse=False, surface="fur")


def gorgehog(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0036)
    add_belt(b, tree); add_face(b, tree); add_quills(b); add_tail(b); part(b)
    b.build(voxel=0.0036, smooth=4, band=0.003, wband=0.02)
    add_arms(b); part(b); b.build(voxel=0.0036, smooth=4, band=0.003, wband=0.02, name="arms")             # their own, or they drag the flanks along
    add_eyes(b, tree)
    k.export(out)


if __name__ == "__main__":
    gorgehog(*args())
