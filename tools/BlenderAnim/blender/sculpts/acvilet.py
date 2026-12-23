# Acvilet, an eaglet (Carpathia No. 10063), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/acvilet.py -- <the export's Acvilet.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10063-Acvilet.jpg) and its brief (CP-dex-2, "63. Acvilet: an
# eaglet"): a fluffy golden eaglet, its head nearly half of it, turned to look past its shoulder: gold down that lies back
# over the crown and breaks away behind in ragged locks, a white mask, two fierce yellow eyes under white brows that run
# down to a great hooked yellow beak; a white bib with a torn edge on a gold breast; the first dark feathers over its back;
# wings held out for balance, gold on the arm, a white row tipped with gold, and long dark fingers; white shaggy trousers
# and yellow feet far too big for it.
#
# The frame of this line and of the birds sculpted with it is here (privigale.py, nightrill.py, pupazoi.py, acviltor.py and
# cormoran.py take it through sibling("acvilet")): look (a feather's colours, its bars crisp), Wing (a spread wing drawn on
# the picture's own places, cupped, its feathers in rows on both faces), plume (a long feather along a curve), coat (falls of
# feathers lying round a body), leg (a bare leg with its toes and claws), beak (one half of a bill) and
# hood (a mane or a nape of feathers laid back over a head). At the end, as they were: talons and board, with g, which
# ciocbit.py and huhurez.py take from here.
import os, sys, math
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

g = sibling("pidgey_first")                        # its helpers, for the scripts that ask for them here
m = sibling("murgila")                       # tint, build, Head, tress, steady
gl = sibling("glacirune")                    # vane, cast
Fur = sibling("lupling").Fur                 # feathers that lie on the skin
Dress = sibling("maiastra").Dress            # the kit seen by a bird turned to one side
lay_eyes = sibling("pincerex").lay_eyes
ramp, mix = m.ramp, m.mix

UP = np.array([0, 0, 1.0])


# ==== the birds' frame =========================================================================================================
# how wide a feather is along its length (share of the length, share of the width)
FINGER = ((0, 0.45), (0.12, 0.72), (0.4, 1), (0.66, 0.97), (0.8, 0.8), (0.9, 0.52), (0.965, 0.24), (1, 0.03))
ROUND = ((0, 0.55), (0.18, 0.86), (0.5, 1), (0.72, 0.96), (0.86, 0.74), (0.95, 0.42), (1, 0.06))
LEAF = ((0, 0.5), (0.22, 0.86), (0.44, 1), (0.66, 0.8), (0.84, 0.46), (0.94, 0.2), (1, 0.02))


def look(stops, bars=(), heart=None, shade=0.15):
    """A feather's colours: stops run along it, bars [(from, to, colour)] cross it with crisp edges, heart runs along its
    shaft; one side of the shaft is a shade darker."""
    def f(t, u, s):
        C = ramp(t, stops)
        for a, b, c in bars:
            C[(t > a) & (t < b)] = srgb(c)
        if heart:
            C[u == 0] = ramp(t, heart)[u == 0]
        return C * (1 - shade * (u > 0.5))[:, None]
    f.cuts = [e for a, b, _ in bars for e in (a, b)]
    return f


def plume(d, name, bone, line, half, colour, face, shape=LEAF, thick=0.012, tilt=0.0, n=0, **kw):
    """A long feather along a curve of places, half its breadth at the broadest; colour is a look."""
    t = np.array([q[0] for q in shape])
    if n:
        t = np.concatenate([t, np.linspace(0, 1, n)])
    t = np.concatenate([t] + [[c - 0.003, c + 0.003] for c in colour.cuts if 0.004 < c < 0.996])
    t = np.unique(np.round(t, 5)); L = spline(line, n=101); q = np.linspace(0, 1, 101)
    P = np.stack([np.interp(t, q, L[:, j]) for j in range(3)], 1); w = half * np.interp(t, *zip(*shape))
    shp, f, u, s = gl.vane(P, w, w, face, thick, tilt)
    d.add(name, shp, None, bone, tint=colour(f, u, s), fuse=False, **kw)


class Wing:
    """
    A spread wing drawn on the picture's own places: (out, up) from the shoulder in the picture's units, u of which make
    one of the model's; swept back by sweep degrees, raised about the shoulder by lift, cupped forward toward its tip. The
    pair is a mirrored one. Feathers lie on it by an angle from straight out (0) round to straight up (90).
    """

    def __init__(self, d, root, u, sweep=20, lift=0, cup=0.3, stretch=1.0, lean=0.0):
        a, l = math.radians(sweep), math.radians(lift)
        self.d, self.o, self.u, self.cup, self.l, self.k = d, np.array(root, float), u, cup, lift, stretch
        self.ex = np.array([math.cos(a), math.sin(a), 0]); self.ez = unit(*(UP + np.array([0, lean, 0]) - self.ex * (np.array([0, lean, 0]) @ self.ex)))
        self.n = np.cross(self.ex, self.ez)                                                          # toward the front
        self.c, self.s = math.cos(l), math.sin(l)

    def at(self, a, z, off=0.0):
        a, z = a * self.u * self.k, z * self.u
        a, z = a * self.c - z * self.s, a * self.s + z * self.c
        return self.o + self.ex * a + self.ez * z + self.n * (off + self.cup * max(a, 0) ** 2)

    def feather(self, name, root, ang, L, w, colour, shape=FINGER, off=0.0, bow=0.06, tilt=8, thick=0.011, lift=0.0, side=1, **kw):
        """bow: how far it bends toward its upper side; lift: how far its end stands off the wing's face; side: 1 on its
        front, -1 on its back."""
        q = math.radians(ang); e, s = np.array([math.cos(q), math.sin(q)]), np.array([-math.sin(q), math.cos(q)]); r = np.array(root, float)
        P = [self.at(*(r + e * L * t + s * L * bow * (2.4 * t * (1 - t))), (off + lift * t) * side) for t in np.linspace(0, 1, 6)]
        plume(self.d, name, "wing{s}", P, w * self.u / 2, colour, self.n * side, shape, thick, tilt, mirror=True, **kw)

    def row(self, name, n, table, colours, shape=ROUND, off=0.0, step=0.0011, faces=(1,), **kw):
        """n feathers along a table of (out, up, angle, length, width), eased from its first line to its last; colours in
        turn; laid off the wing's middle on the faces asked for (1 the front, -1 the back); the long ones (off 0) each a step
        over the last."""
        T = np.array(table, float); x = np.linspace(0, 1, len(T))
        for i in range(n):
            v = [float(np.interp(i / (n - 1), x, T[:, j])) for j in range(5)]
            for sg in faces:
                self.feather(f"{name}{i}{'fb'[sg < 0]}", v[:2], v[2], v[3], v[4], colours[i % len(colours)], shape, off + step * (i - (n - 1) / 2 if off == 0 else i % 2), side=sg, **kw)

    def arm(self, name, line, radii, colour, fuse=True, **kw):
        """The arm itself, a round limb along places on the wing, radii in the picture's units."""
        self.d.add(name, tube([self.at(*p) for p in line], [r * self.u for r in radii], seg=14), colour, "wing{s}", mirror=True, fuse=fuse, **kw)


def coat(fur, name, rows, out=None, **kw):
    """
    Falls of feathers lying round a body, each over the next: a row is (height in the middle, height at its ends, the
    axis's y there, from and to in degrees round from the front toward +X, points, their length, the shelf's, colour, bone).
    out: turns a place laid out for a bird looking straight ahead into the model's.
    """
    a_ = math.radians(getattr(out, "yaw", 0.0)) if out is not None else 0.0
    for r, (z0, z1, y0, a0, a1, teeth, L, root, colour, bone) in enumerate(rows):
        line = []
        for t in np.linspace(-1, 1, 13):
            p, _ = gl.cast(fur.tree, (a0 + a1) / 2 + (a1 - a0) / 2 * t, z0 + (z1 - z0) * abs(t) ** 1.4, y0)
            if p is not None:
                line.append(p)
        if len(line) > 2:
            fur.tier(f"{name}{r}", line, (0, 0, -1), teeth, L, root, colour, bone, **kw)


def hood(fur, H, name, rows, radii, bone="head", **kw):
    """
    Feathers that lie back over a head like a mane, row behind row from the brow: a row is (the depth it is rooted at, from
    and to in degrees round from the crown toward +X, points, their length, the shelf's, how far they stand out, how far they
    fall, colour); radii are the skull's.
    """
    for r, (y, a0, a1, teeth, L, root, stand, fall, colour) in enumerate(rows):
        c = math.sqrt(max(0.04, 1 - (y / radii[1]) ** 2)); Q = np.radians(np.linspace(a0, a1, 13))
        line = [H.at(math.sin(q) * radii[0] * c, y, math.cos(q) * radii[2] * c) for q in Q]
        fur.tier(f"{name}{r}", line, [H.way(math.sin(q) * stand, 1 - 0.7 * max(y, 0) / radii[1], math.cos(q) * stand - fall) for q in Q], teeth, L, root, colour, bone, **kw)


def leg(d, name, side, hip, knee, foot, radii, colour, claws, toes=(-34, 0, 34, 178), L=0.09, r=0.016, claw=0.04, turn=0.0, scutes=0, scute=None, hook=1.0, web=None):
    """
    A bird's bare leg from under its feathers (hip) by the joint (knee, bent back) to the foot's middle, and its toes with
    a knuckle and a hooked claw each; scutes: how many plates cross each toe. side is "R" or "L".
    """
    b = f"leg{side}"; hip, knee, foot = (np.array(p, float) for p in (hip, knee, foot))
    d.add(f"{name}{side}", outward(tube([hip, knee, (knee + foot) / 2 + (0, (knee[1] - foot[1]) * 0.12, 0), foot + (0, 0, r * 0.7)], radii, seg=12, per=5)), colour, b, fuse=False, surface="scales")
    ends = []
    for i, a in enumerate(toes):
        q = math.radians(a + turn); e = np.array([math.sin(q), -math.cos(q), 0]); l = L * (0.62 if abs(a) > 90 else 1.0 if a == 0 else 0.92); f0 = np.array([foot[0], foot[1], 0])
        P = [foot + (0, 0, r * 0.2), f0 + e * l * 0.4 + UP * r * 1.35, f0 + e * l * 0.74 + UP * r * 1.12, f0 + e * l + UP * r * 0.95]
        d.add(f"{name}toe{side}{i}", outward(tube(P, [r * 1.12, r * 0.98, r * 0.86, r * 0.92], seg=10, per=3)), colour, b, fuse=False, surface="scales")
        p = P[3]; ends.append(P[2] - UP * r * 0.55)
        d.add(f"{name}claw{side}{i}", outward(tube([p + e * r * 0.2 + UP * r * 0.2, p + e * claw * 0.42 + UP * claw * 0.12 * hook, p + e * claw * 0.8 - UP * claw * 0.05, p + e * claw * 0.98 - UP * (p[2] - 0.001)], [r * 0.78, r * 0.62, r * 0.36, 0.0012], seg=8, per=4)), claws, b, fuse=False, surface="shell")
        for j in range(scutes if abs(a) < 90 else 0):
            c = P[1] + (P[3] - P[1]) * (0.05 + 0.8 * j / max(scutes - 1, 1)); w = np.array([-e[1], e[0], 0])
            d.add(f"{name}scute{side}{i}{j}", outward(tube([c + w * x * r + UP * z * r for x, z in ((-0.86, 0.36), (0, 1.0), (0.86, 0.36))], [r * 0.2, r * 0.27, r * 0.2], seg=6, per=2)), scute or colour, b, fuse=False, surface="scales")
    if web:                                                            # skin between the toes that point forward
        from sculptkit import hull
        for i in range(2):
            A, B, C_ = foot + UP * r * 0.1, ends[i], ends[i + 1]; M = (B + C_) / 2 * 0.86 + A * 0.14
            d.add(f"{name}web{side}{i}", hull([p + UP * z for p in (A, B, C_, M) for z in (0.003, -0.003)]), web, b, fuse=False, surface="scales")


def beak(H, k, name, line, radii, stops, wide=0.86, seg=16, per=6, bone="head", **kw):
    """One half of a bill along places in the head's own measures, its colours running from its root to its point."""
    V, F = tube(line, radii, seg=seg, per=per); V = V * (wide, 1, 1); L = spline(line, per=8)
    j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1)
    V, F = H.put(outward((V, F))); m.tint(k, name, (V, F), ramp(j, stops), bone, surface="shell", **kw)


def eye_places(k, H, place, way):
    """The two eyes' middles and ways out, steadied on the built head."""
    E = []
    for s in (1, -1):
        n = H.way(way[0] * s, way[1], way[2]); E.append((m.steady(k, H.at(place[0] * s, place[1], place[2]), n, reach=0.0024), n))
    return E


def round_eye(iris, pupil, dark, white="#FFFFFF", at=(-0.1, 0.0), size=0.46, glint=((-0.3, 0.3, 0.2), (0.22, -0.36, 0.1)), low=None):
    """An eye's colours: stops from its lower edge to its upper, a round pupil toward the beak, and its glints."""
    def f(u, v):
        C = ramp(np.clip((v + 0.9) / 1.8, 0, 1), iris)
        C[np.hypot(u - at[0], v - at[1]) < size] = srgb(pupil)
        for a, b, r in glint:
            C[np.hypot(u - a, v - b) < r] = srgb(white)
        C[np.hypot(u, v) > 1.02] = srgb(dark)
        return C
    return f


# ==== Acvilet ==================================================================================================================
GOLD, GOLDLT, GOLDDK, WHITE, WHITEDK, BROWN = "#EFBA51", "#F9CF6C", "#C48A3C", "#F3EFE0", "#CDBFAE", "#4A3C2E"
BEAK, BEAKLOW, FOOT, FOOTDK, CLAW = "#F2C233", "#C9952A", "#EDBE34", "#C08A24", "#B07A22"
IRIS, INKH = "#F2C230", "#17120E"
QUILL, QUILL2 = "#4E4233", "#3A2F25"

U = 0.001                                                              # the picture's pixels on the model


def trunk(k):
    k.add("body", ell((0, 0.012, 0.25), (0.116, 0.112, 0.122), rot=(-10, 0, 0)), GOLD, "body")
    k.add("chest", ell((0, -0.045, 0.305), (0.1, 0.082, 0.092)), GOLD, "body")
    k.add("neck", ell((0, -0.03, 0.4), (0.094, 0.086, 0.07)), GOLD, "head")
    k.add("rump", ell((0, 0.1, 0.205), (0.06, 0.06, 0.05)), GOLD, "tail")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"thigh{b}", ell((0.078 * s, (-0.012, -0.045)[s < 0], 0.19), (0.058, 0.064, 0.078), rot=(8, s * 6, 0)), WHITE, f"leg{b}")


def head(k):
    H = m.Head((0, -0.05, 0.527), 5, 18, 1.13)
    k.add("skull", H.put(ell((0, 0.004, 0.004), (0.117, 0.114, 0.111))), GOLD, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"cheek{b}", H.put(ell((0.046 * s, -0.03, -0.044), (0.068, 0.072, 0.062))), WHITE, "head")
        k.add(f"brow{b}", H.put(tube([(0.012 * s, -0.118, 0.006), (0.044 * s, -0.107, 0.031), (0.08 * s, -0.076, 0.044), (0.1 * s, -0.03, 0.044)], [0.013, 0.0175, 0.016, 0.006])), WHITE, "head")
    k.add("muzzle", H.put(ell((0, -0.094, -0.028), (0.044, 0.034, 0.04))), WHITE, "head")
    beak(H, k, "beaklow", [(0, -0.083, -0.052), (0, -0.12, -0.06), (0, -0.145, -0.066)], [0.031, 0.0235, 0.008], [(0, BEAKLOW), (1, "#D9A62E")], wide=1.05)
    beak(H, k, "beak", [(0, -0.086, -0.018), (0, -0.124, -0.01), (0, -0.158, -0.026), (0, -0.175, -0.058), (0, -0.169, -0.093)], [0.046, 0.0445, 0.0345, 0.0185, 0.0015], [(0, "#EDB92E"), (0.4, "#F7CF4C"), (0.75, BEAK), (1, "#D49E28")], wide=0.78)
    for s in (1, -1):                                                  # the corners of the mouth, back under the eyes
        k.add(f"gape{s}", outward(H.put(tube([(0.03 * s, -0.146, -0.052), (0.041 * s, -0.116, -0.048), (0.054 * s, -0.09, -0.036)], [0.004, 0.0085, 0.0035], seg=10, per=4))), "#E8B832", "head", fuse=False, surface="shell")
        k.add(f"nostril{s}", H.put(ell((0.031 * s, -0.126, 0.002), (0.0045, 0.0085, 0.005), rot=(20, 0, 0), sub=2)), "#6E4A18", "head", fuse=False, surface="shell")
    return H


def skin(H):
    def f(P, C):
        x, y, z = P.T; q = (P - H.o) @ H.M; th = np.arctan2(np.abs(q[:, 0]), -q[:, 1]); up = q[:, 2]; hd = z > 0.415
        rag = 0.011 * tri(th * 5.0 + 0.3)
        top = np.interp(th, [0, 0.35, 0.8, 1.15, 1.6], [0.052, 0.062, 0.07, 0.056, 0.0]) + rag * 1.3                  # the mask's upper edge, and how far round it goes
        mask = inside(up - top, 0.004) * inside(th - (1.3 + 0.16 * tri(up * 24)), 0.04)
        D = mix(C, GOLD, (hd * 1.0) * (1 - mask)); D = mix(D, WHITE, hd * mask)
        D = mix(D, WHITEDK, hd * mask * smoothstep(-0.05, -0.1, up) * 0.8)
        D = mix(D, GOLDDK, smoothstep(0.24, 0.16, z) * smoothstep(0.05, 0.03, np.abs(x)) * 0.8)                          # the shade under it
        D = mix(D, WHITE, (y < 0.0) * inside(np.abs(x) - np.interp(z, [0.32, 0.36, 0.4, 0.44], [0.0, 0.045, 0.07, 0.09]), 0.004) * (z < 0.44))
        back = inside(np.abs(np.arctan2(x, y)) - 1.05 - 0.12 * tri(z * 30), 0.05) * smoothstep(0.415, 0.385, z) * smoothstep(0.2, 0.24, z)
        return mix(D, BROWN, back * (y > 0))
    return f


def feathers(k, H, F):
    """The down that lies on it: falls round the body, trousers, bib, cheeks, and the ragged locks of the crown."""
    w = dict(ridge=0.1, flick=0.1, wild=0.4, sharp=0.95, sway=0.06)
    coat(F, "under", [(0.24, 0.25, 0.0, -100, 100, 9, 0.036, 0.034, "#DFA645", "body"), (0.292, 0.302, 0.0, -104, 104, 9, 0.038, 0.036, "#EBB54E", "body"), (0.342, 0.35, 0.0, -100, 100, 8, 0.038, 0.036, GOLD, "body")], **w)
    coat(F, "backfall", [(0.235, 0.235, 0.02, 112, 248, 8, 0.044, 0.03, BROWN, "body"), (0.285, 0.285, 0.02, 108, 252, 8, 0.05, 0.034, QUILL2, "body"), (0.335, 0.335, 0.01, 104, 256, 8, 0.05, 0.034, BROWN, "body"), (0.385, 0.38, 0.0, 100, 260, 8, 0.048, 0.03, QUILL2, "body"), (0.415, 0.41, 0.02, 112, 248, 8, 0.04, 0.03, "#CF9640", "head")], **w)
    coat(F, "bib", [(0.345, 0.405, 0.0, -44, 44, 5, 0.046, 0.034, WHITE, "body"), (0.388, 0.425, 0.0, -58, 58, 6, 0.04, 0.034, "#EDE7D8", "head"), (0.425, 0.44, -0.01, -72, 72, 7, 0.036, 0.034, WHITE, "head")], **w)
    # trousers: gold at the hip, then white to a torn hem
    for s, b, y in ((1, "R", -0.012), (-1, "L", -0.045)):
        for r, (z, n, L, root, c, R) in enumerate(((0.152, 9, 0.042, 0.02, WHITEDK, 0.052), (0.186, 9, 0.042, 0.024, WHITE, 0.06), (0.226, 9, 0.04, 0.024, WHITE, 0.058), (0.262, 7, 0.036, 0.022, GOLD, 0.046))):
            a = np.radians(np.linspace(-84, 116, 13))
            line = [np.array([0.078 * s + s * math.cos(q) * R, y + math.sin(q) * R * 1.08, z]) for q in a]
            F.tier(f"trouser{b}{r}", line, (0.1 * s, 0, -1), n, L, root, c, f"leg{b}", **w)
    # cheeks: white points running back, gold ones behind them
    for s, b in ((1, "R"), (-1, "L")):
        for r, (x, y, zs, n, c, L) in enumerate(((0.112, 0.012, (0.04, -0.09), 5, GOLDDK, 0.05), (0.104, -0.016, (0.034, -0.1), 6, WHITE, 0.046))):
            line = [H.at(s * x * math.sqrt(max(0.05, 1 - (z / 0.135) ** 2)), y, z) for z in np.linspace(*zs, 7)]
            F.tier(f"cheekfall{b}{r}", line, H.way(0.25 * s, 1, -0.45), n, L, 0.014, c, "head", ridge=0.2, flick=0.2, wild=0.3)
    F.tier("beard", [H.at(0.118 * math.sin(q), -0.012 - 0.092 * math.cos(q), -0.072 + 0.012 * abs(math.sin(q))) for q in np.radians(np.linspace(-95, 95, 11))], (0, 0.1, -1), 9, 0.03, 0.016, WHITE, "head", **w)
    # the crown: rows that lie back over it, then the long ragged locks behind
    hood(F, H, "hood", ((0.1, -170, 170, 13, 0.045, 0.04, 0.2, 0.9, "#CF9640"), (0.086, -150, 150, 13, 0.07, 0.034, 0.35, 0.35, "#DDA341"), (0.055, -140, 140, 13, 0.08, 0.03, 0.42, 0.18, GOLD), (0.018, -122, 122, 11, 0.082, 0.028, 0.42, 0.06, "#E3A945"),
                        (-0.024, -100, 100, 10, 0.074, 0.028, 0.4, 0.0, GOLD), (-0.06, -72, 72, 8, 0.06, 0.028, 0.4, 0.0, "#E9B24B"), (-0.088, -58, 58, 7, 0.045, 0.024, 0.3, 0.0, GOLD)), (0.117, 0.114, 0.115), ridge=0.12, flick=0.24, wild=0.45, sharp=0.95, sway=0.1)


def wings(d):
    w = Wing(d, (0.092, -0.004, 0.37), U * 0.9, sweep=24, lift=15, cup=0.5)
    Q = [look([(0, QUILL2), (0.5, c), (0.9, c), (1, "#5E5140")]) for c in (QUILL, "#43382B")]
    W1 = look([(0, WHITEDK), (0.3, WHITE), (0.62, WHITE), (0.7, GOLD), (1, "#D99C3A")]); W2 = look([(0, WHITEDK), (0.3, "#E9E1CF"), (0.66, WHITE), (0.74, GOLDLT), (1, GOLD)])
    G1, G2 = look([(0, "#DDA341"), (0.6, GOLD), (1, "#F5C660")]), look([(0, "#CB9240"), (0.6, "#E3A945"), (1, GOLD)])
    # (out, up, angle, length, width): the dark fingers, from the shoulder out to the hand's end
    w.row("quill", 15, [(40, 0, -92, 118, 46), (80, 26, -88, 150, 48), (130, 52, -80, 178, 50), (178, 74, -68, 196, 52), (212, 80, -50, 214, 50), (232, 78, -32, 206, 44)], Q, FINGER, step=0.0009, bow=0.05, thick=0.012)
    w.row("white", 11, [(28, 12, -96, 72, 48), (90, 44, -86, 88, 52), (160, 78, -72, 108, 54), (212, 86, -48, 138, 52), (236, 80, -30, 140, 42)], [W1, W2], ROUND, off=0.0135, faces=(1, -1), thick=0.011)
    w.row("gold", 9, [(16, 20, -100, 44, 44), (80, 56, -86, 50, 48), (150, 92, -70, 62, 50), (206, 92, -42, 92, 46), (226, 84, -26, 104, 38)], [G1, G2], ROUND, off=0.02, faces=(1, -1), thick=0.008)
    w.row("small", 8, [(10, 30, -84, 40, 44), (90, 78, -66, 44, 44), (165, 106, -40, 60, 42)], [G2, G1], ROUND, off=0.0245, faces=(1, -1), thick=0.008)
    w.arm("arm", [(-26, -14), (30, 24), (86, 60), (140, 90), (184, 94), (222, 80)], [46, 36, 28, 23, 18, 7], GOLD)
    for i, (a, z, q, L) in enumerate(((66, 62, 66, 52), (108, 88, 58, 56), (142, 100, 46, 60))):                               # down lifting off its upper edge
        w.feather(f"tuft{i}", (a - 10, z - 20), q, L, 34, G1 if i % 2 else G2, LEAF, off=0.004 * (i % 2), bow=-0.1, thick=0.022)


def tail(d):
    Q = look([(0, QUILL2), (0.6, QUILL), (1, "#5E5140")])
    for i, (x, dx, dz, L) in enumerate(((-0.028, 0.06, -0.2, 0.135), (-0.01, 0.28, -0.12, 0.145), (0.01, 0.52, -0.02, 0.15), (0.026, 0.78, 0.1, 0.14), (0.0, 0.42, -0.34, 0.12))):
        e = unit(dx, 0.8, dz); o = np.array([x, 0.112, 0.21])
        plume(d, f"tail{i}", "tail", [o, o + e * L * 0.5 + UP * 0.006, o + e * L], 0.025, Q, (0.5, -0.6, 0.62), FINGER, 0.013)
    for i, (x, dx, dz, L) in enumerate(((-0.02, 0.0, -0.25, 0.075), (0.0, 0.3, -0.1, 0.085), (0.022, 0.6, 0.05, 0.085), (0.034, 0.95, 0.2, 0.07), (-0.036, -0.4, -0.2, 0.065))):
        e = unit(dx, 0.8, dz); o = np.array([x, 0.108, 0.222])
        plume(d, f"tailgold{i}", "tail", [o, o + e * L * 0.5 + UP * 0.006, o + e * L - UP * 0.004], 0.024, look([(0, GOLDDK), (1, GOLD)]), (0.3, 0.1, 1), LEAF, 0.02)


CUT = [(-1.0, -0.42), (-0.5, -0.04), (0.0, 0.28), (0.5, 0.56), (0.9, 0.7), (1.02, 0.2), (0.88, -0.4), (0.52, -0.82), (0.0, -0.98), (-0.5, -0.9), (-0.86, -0.7)]


def acvilet(src, out):
    k = Kit(src, coat="fur"); d = Dress(k, 0.0)
    trunk(k); H = head(k)
    F = Fur(k, 0.0065, 4, seed=63)
    feathers(k, H, F)
    wings(d); tail(d)
    leg(d, "shin", "R", (0.09, -0.012, 0.16), (0.094, 0.004, 0.1), (0.098, -0.012, 0.022), [0.031, 0.029, 0.0275, 0.029], FOOT, CLAW, L=0.09, r=0.0195, claw=0.05, turn=4, scutes=2, scute="#D9A52E")
    leg(d, "shin", "L", (-0.09, -0.05, 0.16), (-0.094, -0.036, 0.1), (-0.098, -0.056, 0.022), [0.031, 0.029, 0.0275, 0.029], FOOT, CLAW, L=0.09, r=0.0195, claw=0.05, turn=-6, scutes=2, scute="#D9A52E")
    m.build(k, skin(H), voxel=0.0065, smooth=4, band=0.008, wband=0.035)
    E = eye_places(k, H, (0.063, -0.097, 0.0), (0.55, -0.835, 0.02))
    eye = round_eye([(0, "#FBDD6E"), (0.55, IRIS), (1, "#C98A22")], INKH, INKH, at=(-0.2, -0.12), size=0.4, glint=((-0.4, 0.06, 0.17), (0.3, -0.5, 0.1)))
    k.eye_states(lambda s: lay_eyes(k, s, E, (0.0345, 0.03), CUT, eye, WHITE, INKH, rimwide=1.2, shut=1.0, line=0.18, rings=24, segs=72))
    k.export(out)


# ==== what ciocbit.py and huhurez.py take from here, kept to the letter ==========================================================


def talons(k, F, foot="#EFC44A", claw="#B88426"):
    """Short thick shins under the thighs; three toes forward and one back, each with a big curved talon."""
    for s, side in ((1, "R"), (-1, "L")):
        x = F.LEGX * s
        top = np.array([x, F.LEGY, F.LEGTOP])
        ank = np.array([x * 1.06, F.LEGY - 0.01, F.ANKLE])
        k.add(f"shin{side}", tube([top, (top + ank) / 2, ank], [F.LEGR[0], F.LEGR[0] * 0.96, F.LEGR[1]]), foot,
              f"leg{side}", fuse=False, surface="scales")
        for j, ang in enumerate((-34, 0, 34, 180)):
            rr = math.radians(ang + 6 * s)
            dd = np.array([math.sin(rr), -math.cos(rr), 0])
            ln = F.TOE if ang != 180 else F.HEEL
            tip = ank + dd * ln + np.array([0, 0, -F.ANKLE + F.TOER * 0.95])
            k.add(f"toe{side}{j}", tube([ank, (ank + tip) / 2 + np.array([0, 0, 0.004]), tip],
                                        [F.TOER * 1.25, F.TOER * 1.05, F.TOER * 0.9]), foot, f"leg{side}",
                  fuse=False, surface="scales")
            cd = unit(*(dd * 0.55 + np.array([0, 0, -1.0])))
            k.add(f"claw{side}{j}", g.spike(tip - dd * F.TOER * 0.4 + np.array([0, 0, F.TOER * 0.3]),
                                            tip + dd * F.CLAWLEN * 0.55 + cd * F.CLAWLEN * 0.6,
                                            F.TOER * 1.7, F.TOER * 1.5, side=np.cross(dd, (0, 0, 1.0))), claw,
                  f"leg{side}", fuse=False, surface="shell")


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f"
          % (0.853 * w + 0.522 * l, np.ptp(proj), 1.3 * max(h, 0.85 * max(w, l))))


if __name__ == "__main__":
    acvilet(*args())
