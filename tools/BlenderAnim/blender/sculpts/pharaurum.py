# Pharaurum (ours, No. 2563, from Cofagrigus) sculpted on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/pharaurum.py -- <the export's Pharaurum.glb> <out.glb>
# From its drawing: a stone sarcophagus bound in gold, open down its front on a dark hollow lit teal in which a small gold
# mummy stands with crossed arms; for a head a gold mask under a great headdress striped blue and gold, two cobras at its
# brow, a braided beard, lappets down over a broad silver collar; six shadow arms from its back with silver claws; wisps
# of shadow where feet would be. Kept of Cofagrigus: the floating gold coffin, the headdress, the black hands.
# For the rest of its family through sibling("pharaurum"): quilt (a thick sheet with its own stations and colours, so that
# stripes are crisp), steps, cast_on (places on any built mesh for cutout), clip and eyes5 (a pair of eyes in five states on
# any mesh, with a glowing glass), hand (a clawed hand of loose fingers).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, sheet, lathe, srgb, inside, smoothstep, unit, boxy, spline, polygon, outward, eye_look, sibling, args

gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
pg = sibling("pugilord")
tone = sibling("guillotyne").tone
tress, lick = sibling("omenblade").tress, sibling("kirinine").lick
loft = sibling("gulpereel").loft

GOLD, BRIGHT = ("#AC8438", "#DCB95E", "#64461F"), ("#CFA443", "#ECD074", "#855C26")
STONE = ("#484A4F", "#666B70", "#2C2C32")
SILVER, IRON = ("#7C828C", "#B4BAC4", "#4A4C56"), ("#484C52", "#6E757C", "#2A2C32")
BLUE, STRIPE = "#3346B4", "#D0A848"
SHADE, HAND, HANDLIT = "#2C2448", "#51478A", "#6A60A4"
VOID, TEAL, PALE = "#23203A", "#34C8B4", "#B8FFF2"
CLAW = ("#A8AEBA", "#DDE2EA", "#62667A")


# --- helpers for the family ---------------------------------------------------------------------------------------------
def steps(edges, e=0.0008):
    """Stations with each inner edge doubled, so that colours change across a hair there."""
    q = [edges[0]]
    for x in edges[1:-1]:
        q += [x - e, x + e]
    return np.array(q + [edges[-1]])


def quilt(at, us, vs, thick, colour):
    """A thick sheet over stations us by vs: at(u, v) its middle surface, colour(u, v) each station's linear colour."""
    us, vs = np.asarray(us, float), np.asarray(vs, float); n, m = len(us), len(vs)
    f = lambda u, v: at(np.interp(u, np.linspace(0, 1, n), us), np.interp(v, np.linspace(0, 1, m), vs))
    V, F = outward(sheet(f, n, m, thick)); U, W = np.meshgrid(us, vs, indexing="ij")
    C = colour(U.ravel(), W.ravel())
    return (V, F), np.vstack([C, C])


def shaded(V, F, C, deep=0.45):
    """Flat colours given the light a carved piece has: darker under, a little lighter above."""
    n = sibling_normals(V, F) @ unit(0.2, -0.5, 0.84)
    return np.clip(C * (1 - deep * (1 - smoothstep(-0.8, 0.2, n)) + 0.12 * smoothstep(0.5, 0.95, n))[:, None], 0, 1)


sibling_normals = sibling("atlascross").normals


def cast_on(tree, n, up=(0, 0, 1.0), o=(0, 0, 0), far=0.4, miss=0.0):
    """Places on a mesh seen along -n from about o: at(u, v, lift) for cutout, u to the viewer's right, v up."""
    n = unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); o = np.array(o, float)
    def at(u, v, lift):
        P = []
        for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(lift, np.shape(u)))):
            q = o + x * a + y * c; t = tree.ray_cast(Vector(q + n * far), Vector(-n))
            P.append((np.array(t[0]) if t[0] is not None else q - n * miss) + n * h)
        return np.array(P)
    return at


def clip(poly, at, slope):
    """What of an outline lies under the line v = at + slope u."""
    out_, m = [], len(poly); f = lambda p: at + slope * p[0] - p[1]
    for i in range(m):
        a, c = np.array(poly[i], float), np.array(poly[(i + 1) % m], float); fa, fc = f(a), f(c)
        if fa >= 0:
            out_.append(a)
        if fa * fc < 0:
            out_.append(a + (c - a) * fa / (fa - fc))
    return [tuple(p) for p in out_]


def eyes5(b, surface, places, half, outline, look, lid, line, rim=None, rimwide=1.25, glass=None, glow=None, bone="head", up=(0, 0, 1.0), shut=1.12, lw=0.24, cut=(0.25, 0.45), lift=0.0, gin=0.9, gfine=0.4):
    """A pair of eyes in five states on the mesh named surface: places the +X eye's middle and normal, then the -X one's;
    outline in shares of half, u outward; look(u, v) the open eye; glass(u, v) with glow a loose lit lens over the open and
    the fierce eye; cut the brow's line (height at the middle, slope) across the fierce one."""
    k = b.k; P, F, _ = k.surfaces[surface]; tree = BVHTree.FromPolygons(P.tolist(), F)
    def still(p, n):
        p, n = np.array(p, float), unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); r0 = half[0] / 20
        ring = [(0.0, 0.0)] + [(r * math.cos(t), r * math.sin(t)) for r in (r0 * 0.4, r0, r0 * 1.4) for t in (0.0, 0.08, 0.15)]
        for i in range(1500):
            r = 0.0003 * math.sqrt(i); q = p + (x * math.cos(2.4 * i) + y * math.sin(2.4 * i)) * r
            h = [tree.ray_cast(Vector(q + n * 0.35 + x * u + y * v), Vector(-n))[2] for u, v in ring]
            if h[0] is not None and len(set(h)) == 1:
                return q
        return p
    places = [(still(p, n), unit(*n)) for p, n in places]
    def lay(state):
        shown = state in ("Open", "Fierce"); O = clip(outline, *cut) if state == "Fierce" else outline
        R = clip([(u * rimwide, v * rimwide) for u, v in outline], cut[0] + 0.16, cut[1]) if state == "Fierce" else [(u * rimwide, v * rimwide) for u, v in outline]
        f = look if shown else eye_look(state, look, srgb(lid), srgb(line), line=lw)
        for s, (p, n) in zip((1, -1), places):
            if shown and rim:
                k.decal(p, n, half, rim, up=up, eps=0.003 + lift, rings=6, segs=72, outline=polygon([(s * u, v) for u, v in R][::s]))
            h = half if shown else (half[0] * shut, half[1] * shut)
            k.decal(p, n, h, f if s > 0 else (lambda u, v, f=f: f(-u, v)), up=up, eps=0.005 + lift, rings=24, segs=72, outline=polygon([(s * u, v) for u, v in O][::s]) if shown else None)
            if shown and glass:
                at = cast_on(tree, n, up, p)
                G = [(s * u * half[0] * gin, v * half[1] * gin) for u, v in O]
                V, Q = cutout(at, G, 0.0085 + lift, 0.004, half[0] * gfine)
                x = unit(*np.cross(up, n)); y = np.cross(n, x); d = V - p
                b.add(f"glass{'R' if s > 0 else 'L'}", (V, Q), None, bone, tint=glass(s * (d @ x) / half[0], (d @ y) / half[1]), fuse=False, glow=glow)
    plain = k.build
    def coloured(**kw):
        k.build = plain; ob = b.build(**kw); k.build = coloured
        return ob
    k.build = coloured; k.eye_states(lay, surface=surface); k.build = plain


def tinted_tube(pts, radii, stops, seg=12, per=6):
    V, F = outward(tube(pts, radii, seg=seg, per=per)); L = spline(pts, n=60)
    t = np.argmin(((V[:, None] - L[None]) ** 2).sum(2), axis=1) / 59
    return (V, F), ramp(t, stops)


def hand(b, tag, bone, wrist, d, palm, size, thumb, curls=(0.9, 0.7, 0.8, 1.1), colours=(HAND, HANDLIT), metal=CLAW, claw=0.3):
    """A great clawed hand: wrist, the way it points, the way its palm looks, thumb the side the thumb is on (1 or -1); its
    fingers loose, bent toward the palm by curls (radians), each ending in a claw of metal. Its palm is fused."""
    w, d = np.array(wrist, float), unit(*d); p = np.array(palm, float); p = unit(*(p - d * (p @ d))); x = np.cross(d, p) * thumb; g = size
    b.add(f"palm{tag}", tube([w - d * g * 0.12, w + d * g * 0.14, w + d * g * 0.36], [g * 0.15, g * 0.2, g * 0.2]), colours[0], bone)
    for i, (u, L, c) in enumerate(((0.2, 0.52, curls[0]), (0.065, 0.6, curls[1]), (-0.07, 0.56, curls[2]), (-0.19, 0.46, curls[3]))):
        q = w + d * g * (0.38 - 0.05 * abs(i - 1.4)) + x * u * g * 0.92; P = [q - d * g * 0.08, q]; e = 0.12
        for j, h in enumerate((0.42, 0.34, 0.24)):
            P.append(P[-1] + unit(*(d * math.cos(e) + p * math.sin(e) + x * u * 1.1)) * L * g * h); e += c * (0.62, 0.55, 0.3)[j]
        s, C = tinted_tube(P, [g * 0.11, g * 0.108, g * 0.098, g * 0.086, g * 0.072], [(0, colours[0]), (0.6, colours[1]), (1, colours[1])], seg=9, per=3)
        b.add(f"finger{tag}{i}", s, None, bone, tint=C, fuse=False)
        _claw(b, f"claw{tag}{i}", P[-1], unit(*(d * math.cos(e) + p * math.sin(e))), p, g * claw, g * 0.082, bone, metal, e)
    P = [w + d * g * 0.02 + x * g * 0.1, w + d * g * 0.16 + x * g * 0.3 + p * g * 0.08, w + d * g * 0.36 + x * g * 0.4 + p * g * 0.2]
    s, C = tinted_tube(P, [g * 0.11, g * 0.098, g * 0.075], [(0, colours[0]), (1, colours[1])], seg=9, per=3)
    b.add(f"thumb{tag}", s, None, bone, tint=C, fuse=False)
    _claw(b, f"claw{tag}t", P[-1], unit(*(d * 0.8 + p * 0.6)), p, g * claw, g * 0.08, bone, metal, 0.6)


def _claw(b, name, at, d, p, L, r, bone, metal, e):
    """A curved pointed claw from a finger's end, bent on toward the palm."""
    x = unit(*np.cross(d, p)); q = np.cross(x, d); q = q if q @ p > 0 else -q
    V, F = outward(tube([at - d * r * 0.5, at + d * L * 0.4 - q * L * 0.02, at + d * L * 0.75 + q * L * 0.1, at + d * L + q * L * 0.3], [r, r * 0.9, r * 0.5, r * 0.06], seg=8, per=3))
    b.add(name, (V, F), None, bone, tint=tone(V, F, metal), fuse=False, surface="metal")


# --- the coffin ---------------------------------------------------------------------------------------------------------
S = pg.around([0.22, 0.25, 0.30, 0.40, 0.52, 0.64, 0.74, 0.82, 0.88, 0.92, 0.94], [0.17, 0.168, 0.159, 0.165, 0.194, 0.224, 0.24, 0.234, 0.2, 0.135, 0.1], [0.13, 0.128, 0.12, 0.122, 0.136, 0.15, 0.157, 0.15, 0.128, 0.095, 0.08], cy=0.012)
GAP = 27.0


def on_s(a, z, h=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    return S(a, z) + pg.outer(S, a, z) * np.asarray(h)[..., None]


def metalwork(b, name, shape, metal, bone, C=None, **kw):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=tone(V, F, metal) if C is None else shaded(V, F, C), fuse=False, surface="metal", **kw)


def belt(b, name, z0, z1, metal, lift=0.006, a0=GAP, a1=360 - GAP, n=40, nv=4, thick=0.018):
    """A band of metal round the coffin between two heights (numbers or functions of the angle), from lip to lip."""
    f0, f1 = (z if callable(z) else (lambda a, z=z: np.full_like(a, z)) for z in (z0, z1))
    at = lambda u, v: on_s(a0 + (a1 - a0) * u, f0(a0 + (a1 - a0) * u) * (1 - v) + f1(a0 + (a1 - a0) * u) * v, np.full_like(u, lift))
    metalwork(b, name, sheet(at, n, nv, thick), metal, "body")


def add_coffin(b):
    # the shell: dark stone, worn lighter in places, open down its front
    at = lambda u, v: on_s(GAP + (360 - 2 * GAP) * u, 0.245 + 0.66 * v, np.full_like(u, -0.012))
    V, F = outward(sheet(at, 64, 30, 0.026)); c = tone(V, F, STONE)
    worn = smoothstep(0.35, 1.1, np.sin(V[:, 0] * 31 + V[:, 2] * 23) + np.sin(V[:, 1] * 37 - V[:, 2] * 41 + 1.0))[:, None] * 0.55
    b.add("shell", (V, F), None, "body", tint=c * (1 - worn) + srgb("#7E6A50") * worn, fuse=False, surface="shell")
    low = lambda a: np.minimum(a, 360 - a)                                      # degrees from the front, either way round
    curve = lambda a: 0.815 + 0.05 * smoothstep(40, 120, low(a))                # the shoulder's gold line dips to the lips
    belt(b, "foot", 0.238, 0.305, GOLD, 0.014, thick=0.03)
    belt(b, "lowband", 0.44, 0.468, GOLD, 0.008)
    belt(b, "waist", 0.50, 0.535, GOLD, 0.009)
    belt(b, "chestband", 0.625, 0.655, GOLD, 0.009)
    belt(b, "shoulder", lambda a: curve(a) - 0.012, lambda a: curve(a) + 0.014, GOLD, 0.008)
    # the frieze between: teal and gold teeth on dark, and a silver band of feathers over it
    e = np.linspace(GAP, 360 - GAP, 35)
    q = steps(np.linspace(GAP, 360 - GAP, 35), 0.25); cell = lambda u: ((u - GAP) / (360 - 2 * GAP) * 34).astype(int)
    s, C = quilt(lambda a, z: on_s(a, z, np.full_like(a, 0.003)), q, steps([0.655, 0.675, 0.705], 0.001), 0.014, lambda a, z: np.where(((cell(a) % 2 == 0) & (z < 0.7))[:, None], srgb("#2C8C8C"), srgb("#8A6A34")))
    metalwork(b, "frieze", s, None, "body", C)
    s, C = quilt(lambda a, z: on_s(a, z, np.full_like(a, 0.007)), q, steps([0.703, 0.715, 0.745, 0.755], 0.001), 0.016, lambda a, z: np.where(((cell(a) % 2 == 1) & (z > 0.714) & (z < 0.746))[:, None], srgb("#3E9A9C"), srgb("#878D9A")))
    metalwork(b, "feathers", s, None, "body", C)
    # the broad panel under the chest: gold chevrons on the stone
    for i, a in enumerate((60, 92, 124, 156, 204, 236, 268, 300)):
        for j, m in enumerate((1, -1)):
            w = 3.2
            O = [(a, 0.622), (a + w * 1.6, 0.622), (a + m * 14 + w * 0.8, 0.538), (a + m * 14 - w * 0.8, 0.538)]
            metalwork(b, f"chev{i}{j}", cutout(lambda u, v, h: on_s(u, v, np.broadcast_to(h, np.shape(u))), O, 0.005, 0.01, 9), GOLD, "body")
        T = [(a - 5, 0.538), (a + 6, 0.538), (a + 0.6, 0.578)]
        b.add(f"inset{i}", cutout(lambda u, v, h: on_s(u, v, np.broadcast_to(h, np.shape(u))), T, 0.004, 0.01, 9), "#2C8C8C", "body", fuse=False, surface="metal")
    # gems on the shoulders
    for i, (a, c) in enumerate(((52, "#B03038"), (72, "#2FA08C"), (92, "#7E3FA8"), (112, "#2FA08C"))):
        for s in (1, -1):
            p = on_s(a * s, 0.80 + 0.012 * i, 0.0); n = pg.outer(S, a * s, 0.80 + 0.012 * i)
            b.add(f"gem{i}{s}", lathe(p, n, [(0, -0.004), (0.0135, -0.004), (0.0135, 0.005), (0.009, 0.011), (0, 0.013)], seg=12), c, "body", fuse=False, surface="shell")
            b.add(f"set{i}{s}", lathe(p, n, [(0, -0.004), (0.0185, -0.004), (0.0185, 0.005), (0, 0.005)], seg=12), GOLD[0], "body", fuse=False, surface="metal")
    # the lips of the opening: a thick gold frame, wider at two places as in the drawing
    for s in (1, -1):
        def lip(u, v, s=s):
            z = 0.24 + 0.545 * u; wide = 6 + 8 * (smoothstep(0.50, 0.505, z) - smoothstep(0.655, 0.66, z)) + 7 * (1 - smoothstep(0.44, 0.445, z))
            return on_s(s * (GAP - 2 + wide * v), z, np.full_like(u, 0.013))
        metalwork(b, f"lip{s}", sheet(lip, 46, 4, 0.034), GOLD, "body")
    # behind, a gold pillar up the middle that spreads at its head
    P = [(0, 0.30), (15, 0.30), (9, 0.42), (10, 0.56), (24, 0.63), (24, 0.665), (0, 0.665)]
    O = [(180 + a, z) for a, z in P] + [(180 - a, z) for a, z in P[::-1]][1:-1]
    metalwork(b, "pillar", cutout(lambda u, v, h: on_s(u, v, np.broadcast_to(h, np.shape(u))), O, 0.014, 0.02, 10), GOLD, "body")
    I = [(0, 0.325), (9, 0.325), (4.5, 0.43), (5, 0.57), (16, 0.635), (16, 0.647), (0, 0.647)]
    O = [(180 + a, z) for a, z in I] + [(180 - a, z) for a, z in I[::-1]][1:-1]
    b.add("pillarstone", cutout(lambda u, v, h: on_s(u, v, np.broadcast_to(h, np.shape(u))), O, 0.017, 0.01, 10), "#3C3E43", "body", fuse=False, surface="shell")


def add_hollow(b):
    """The dark inside with its teal light, the little gold mummy in it, and the wisps under the foot."""
    zs = np.linspace(0.3, 0.86, 9)
    rows = [((0, 0.012, z), (1, 0, 0), (0, -1, 0), float(S(90, z)[0]) - 0.026, float(-S(0, z)[1]) - 0.018) for z in zs]
    b.add("core", loft(rows, seg=28, per=3, n=2.0), VOID, "body")
    b.add("neck", tube([(0, 0.0, 0.85), (0, -0.015, 0.93)], [0.085, 0.07]), GOLD[0], "head")
    front = lambda u, v, h: np.stack([np.ravel(u), 0.012 + 0.03 - np.interp(np.ravel(v), zs, [r[4] + 0.03 for r in rows]) * np.sqrt(np.clip(1 - (np.ravel(u) / 0.2) ** 2, 0, 1)) - np.ravel(h), np.ravel(v)], -1)
    O = [(-0.085, 0.30), (-0.05, 0.262), (0.05, 0.262), (0.085, 0.30), (0.09, 0.5), (0.095, 0.66), (0.08, 0.785), (-0.08, 0.785), (-0.095, 0.66), (-0.09, 0.5)]
    V, F = cutout(front, O, 0.006, 0.02, 0.034)
    d = np.abs(V[:, 0]) + 0.012 * np.sin(V[:, 2] * 60) + 0.35 * np.clip(0.32 - V[:, 2], 0, 1)
    b.add("light", (V, F), None, "body", tint=ramp(d, [(0.05, "#37D2BC"), (0.072, "#2AA79E"), (0.09, "#2B4A5E")]), fuse=False, glow=(0.03, 0.45, 0.35))
    y = lambda z: float(front([0], [z], [0])[0, 1])
    X, U = (1, 0, 0), (0, -1, 0)
    def gold(name, shape, m=BRIGHT):
        metalwork(b, name, shape, m, "body")
    gold("mbody", loft([((0, y(z) - 0.002, z), X, U, w, h) for z, w, h in ((0.352, 0.05, 0.036), (0.42, 0.047, 0.03), (0.5, 0.055, 0.032), (0.58, 0.064, 0.034), (0.64, 0.066, 0.036), (0.672, 0.05, 0.032), (0.69, 0.028, 0.024))], seg=20, per=3, n=2.6))
    gold("mfeet", hull([(sx * w, y(0.34) - d, z) for sx in (1, -1) for w, d, z in ((0.056, -0.01, 0.325), (0.056, 0.05, 0.325), (0.05, 0.05, 0.362), (0.05, -0.01, 0.375))]))
    gold("mhood", ell((0, y(0.72) - 0.004, 0.722), (0.05, 0.03, 0.046), deform=boxy(2.6), sub=3), GOLD)
    gold("mface", ell((0, y(0.72) - 0.024, 0.722), (0.027, 0.02, 0.034), sub=3))
    gold("mbeard", hull([(sx * 0.006, y(0.68) - 0.03 - e, z) for sx in (1, -1) for e in (0, 0.012) for z in (0.695, 0.662)]), GOLD)
    for s in (1, -1):
        gold(f"marm{s}", tube([(0.058 * s, y(0.63) - 0.018, 0.632), (0.03 * s, y(0.61) - 0.04, 0.604), (-0.022 * s, y(0.62) - 0.046, 0.636)], [0.016, 0.0155, 0.0135], seg=10, per=4))
        gold(f"mline{s}", tube([(0.016 * s, y(0.56) - 0.036, 0.57), (0.014 * s, y(0.45) - 0.033, 0.45), (0.013 * s, y(0.39) - 0.035, 0.385)], [0.0035] * 3, seg=6, per=3), GOLD)
        b.add(f"meye{s}", ell((0.011 * s, y(0.72) - 0.043, 0.727), (0.008, 0.004, 0.0055), sub=2), TEAL, "body", fuse=False, glow=TEAL)
    for i, (x, dy, L, w, side) in enumerate(((0.0, -0.02, 0.165, 0.12, 0.1), (-0.075, -0.04, 0.135, 0.085, -0.16), (0.075, -0.04, 0.135, 0.085, 0.16), (-0.12, 0.02, 0.09, 0.065, 0.16), (0.12, 0.02, 0.09, 0.065, -0.16), (-0.05, 0.07, 0.145, 0.09, 0.14), (0.055, 0.07, 0.145, 0.09, -0.14), (-0.035, -0.09, 0.11, 0.065, 0.2), (0.04, -0.09, 0.125, 0.065, -0.2))):
        tress(b, f"wisp{i}", (x, dy, 0.285), (x * 0.5, 0.0, -1), L, w * 1.25, (x * 2, -1 if dy < 0.05 else 1, 0.05), "body", tones=("#2A2640", "#352F50", "#5A5284"), bend=0.6, flick=0.12, thick=0.7, side=side * 1.5)


def add_collar(b):
    """The broad collar over the shoulders: a blue ring, a gold one, a silver one in blocks, and the scarab at its front."""
    low = lambda a: np.cos(np.radians(a))
    def at(a, v):
        f = np.clip(low(a), 0, 1) ** 1.5; z = 0.93 - (0.075 + 0.05 * f) * v - 0.045 * f
        return S(a, z) + pg.outer(S, a, z) * 0.018
    e = np.linspace(-180, 180, 37); q = steps(e, 0.5)
    def colour(a, v):
        c = np.where((np.floor((a + 180) / 10).astype(int) % 2 == 0)[:, None], srgb("#8F96A2"), srgb("#666B78"))
        c = np.where((v < 0.5)[:, None], srgb(GOLD[0]), c); c = np.where((v < 0.42)[:, None], srgb(BLUE), c); c = np.where((v < 0.26)[:, None], srgb(GOLD[0]), c)
        return np.where((v > 0.93)[:, None], srgb("#5A5E6A"), c)
    s, C = quilt(at, q, steps([0.0, 0.12, 0.26, 0.42, 0.5, 0.93, 1.0], 0.004), 0.016, colour)
    metalwork(b, "collar", s, None, "body", C)
    p = at(np.array(0.0), np.array(0.98)); n = unit(0, -1, 0.3)
    b.add("scarab", ell(p + n * 0.013, (0.0155, 0.012, 0.022), sub=3), "#2C54D0", "body", fuse=False, surface="shell")
    metalwork(b, "scarabset", ell(p + n * 0.004, (0.022, 0.011, 0.028), sub=3), GOLD, "body")
    for s in (1, -1):
        metalwork(b, f"scarabwing{s}", hull([p + np.array(q) * (s, 1, 1) for q in ((0.014, -0.006, -0.02), (0.014, -0.014, 0.018), (0.042, -0.004, 0.03), (0.044, -0.004, -0.012), (0.014, 0.012, 0.0), (0.04, 0.012, 0.01))]), SILVER, "body")


# --- the head -----------------------------------------------------------------------------------------------------------
CROWN = np.array([(0, 0.0, 1.141), (0.062, 0.0, 1.134), (0.112, 0.0, 1.106), (0.145, -0.004, 1.062), (0.16, -0.012, 1.01), (0.176, -0.018, 0.955), (0.19, -0.022, 0.905), (0.197, -0.024, 0.87)])
BROW = np.array([(0, -0.128, 1.058), (0.034, -0.122, 1.057), (0.066, -0.1, 1.052), (0.086, -0.074, 1.035), (0.092, -0.06, 1.0), (0.094, -0.056, 0.95), (0.096, -0.056, 0.905), (0.097, -0.056, 0.872)])
NAPE = np.array([0, 0.135, 0.872])
FC, FR = np.array([0, -0.052, 0.978]), np.array([0.083, 0.074, 0.092])


def add_headdress(b):
    """Every stripe runs from the brow or the cheek out to the hood's edge and back down to the knot at the nape."""
    t = np.linspace(0, 1, 200); cr, br = spline(CROWN, n=200), spline(BROW, n=200)
    # both curves met place for place by the crown's own length
    c0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(spline(CROWN, per=8), axis=0), axis=1))]); br2 = spline(BROW, per=8)
    br = np.stack([np.interp(t * c0[-1], c0, br2[:, i]) for i in range(3)], -1)
    def at(q, s):
        a = np.abs(q); m = np.where(q < 0, -1.0, 1.0)
        R = np.stack([np.interp(a, t, cr[:, i]) for i in range(3)], -1); I = np.stack([np.interp(a, t, br[:, i]) for i in range(3)], -1)
        f = np.clip(s, 0, 1)[..., None]; dome = (1 - smoothstep(0.25, 0.55, a))[..., None]
        P = I + (R - I) * f + dome * np.array([0, -0.022, 0.03]) * np.sin(np.pi * f)
        w = np.clip(s - 1, 0, 1)[..., None] * math.pi / 2; c, h = np.cos(w) ** 0.8, np.sin(w)
        K = NAPE + np.stack([a * 0.0, a * 0.0, a * 0.0], -1); Q = np.stack([K[..., 0] + (R[..., 0] - K[..., 0]) * c[..., 0], R[..., 1] + (K[..., 1] - R[..., 1]) * h[..., 0], K[..., 2] + (R[..., 2] - K[..., 2]) * c[..., 0]], -1)
        P = np.where(f < 1, P, Q); P = P * np.stack([m, np.ones_like(m), np.ones_like(m)], -1)
        return P
    n = 17                                                                      # seventeen blue stripes from edge to edge
    e = [-1.0]; w = 2.0 / (n + (n + 1) * 0.72)
    for i in range(n):
        e += [e[-1] + w * 0.72, e[-1] + w * 1.72]
    e.append(1.0); q = steps(e, 0.0012)
    fine = np.unique(np.concatenate([q, [0.0]])); edges = np.array(e)
    def colour(u, s):
        c = np.where((np.searchsorted(edges, u) % 2 == 0)[:, None], srgb(BLUE), srgb(STRIPE))
        return np.where((np.abs(s - 1) < 0.055)[:, None], srgb("#D8B050"), c)   # a gold hem along the hood's edge
    s = np.concatenate([[0, 0.25, 0.5, 0.75, 0.94, 0.945], [0.999, 1.05, 1.056], np.linspace(1.16, 2.0, 9)])
    shp, C = quilt(at, fine, s, 0.014, colour)
    V, F = shp; b.add("hood", (V, F), None, "head", tint=shaded(V, F, C, 0.3), fuse=False, surface="cloth")
    b.add("skull", ell((0, 0.02, 0.975), (0.105, 0.1, 0.12)), "#2A3A8C", "head")
    metalwork(b, "knot", tube([NAPE + (0, -0.02, 0.02), NAPE + (0, 0.02, -0.01)], [0.036, 0.034], seg=14, per=3), BRIGHT, "head")
    P = [NAPE + (0, 0.018, -0.008), NAPE + (0, 0.036, -0.04), NAPE + (0, 0.036, -0.085)]
    s, C = tinted_tube(P, [0.026, 0.031, 0.022], [(0, BLUE), (0.2, BLUE), (0.21, STRIPE), (0.42, STRIPE), (0.43, BLUE), (0.66, BLUE), (0.67, STRIPE), (0.84, STRIPE), (0.85, BLUE), (1, BLUE)], seg=14, per=16)
    b.add("queue", s, None, "head", tint=C, fuse=False, surface="cloth")
    # the lappets over the collar
    for g in (1, -1):
        L = spline([(0.13, -0.06, 0.915), (0.128, -0.098, 0.885), (0.121, -0.147, 0.84), (0.112, -0.176, 0.785), (0.108, -0.18, 0.762)], n=40)
        def lap(u, v, g=g):
            c = np.stack([np.interp(u, np.linspace(0, 1, 40), L[:, i]) for i in range(3)], -1); w = (v - 0.5) * (0.082 - 0.016 * u)
            return (c + np.stack([w * 0.93, w * 0.42, 0 * w], -1)) * (g, 1, 1)
        e2 = np.linspace(0, 1, 12); shp, C = quilt(lap, steps(e2, 0.002), [0, 0.09, 0.1, 0.5, 0.9, 0.91, 1], 0.02, lambda u, v: np.where(((np.floor(np.clip(u, 0, 0.999) * 11).astype(int) % 2 == 1) & (v > 0.095) & (v < 0.905))[:, None], srgb(BLUE), srgb(STRIPE)))
        V, F = shp; b.add(f"lappet{g}", (V, F), None, "head", tint=shaded(V, F, C, 0.3), fuse=False, surface="cloth")


def add_mask(b):
    """The gold face, a mesh of its own; returns where its eyes are."""
    g = GOLD[0]; b_ = "head"
    def jaw(V):
        V = V.copy(); t = np.clip(-V[:, 2], 0, 1); V[:, 0] *= 1 - 0.38 * t ** 1.5; V[:, 1] *= 1 - 0.1 * t
        return V
    b.add("face", ell(FC, FR, deform=jaw), "#C89E46", b_)
    b.add("cheek", ell(FC + (0.036, -0.036, -0.026), (0.03, 0.028, 0.026)), "#C89E46", b_, mirror=True)
    b.add("nose", tube([FC + (0, -0.066, 0.03), FC + (0, -0.08, 0.0), FC + (0, -0.09, -0.022)], [0.011, 0.012, 0.0155]), "#D2AA50", b_)
    b.add("nostril", ell(FC + (0.012, -0.078, -0.024), (0.009, 0.011, 0.008)), "#C89E46", b_, mirror=True)
    b.add("chin", ell(FC + (0, -0.052, -0.076), (0.026, 0.024, 0.02)), "#C89E46", b_)
    b.add("lipu", ell(FC + (0, -0.071, -0.046), (0.027, 0.013, 0.0065)), "#A87C34", b_)
    b.add("lipl", ell(FC + (0, -0.069, -0.057), (0.022, 0.013, 0.0075)), "#B88A3C", b_)
    b.add("ear", ell(FC + (0.088, 0.014, 0.0), (0.013, 0.022, 0.033), rot=(0, 0, 25)), "#C89E46", b_, mirror=True)
    b.paint(lambda P: inside(np.abs(P[:, 2] - (FC[2] - 0.0515)) - 0.0022, 0.0015) * inside(np.abs(P[:, 0]) - 0.024, 0.002) * (P[:, 1] < FC[1] - 0.05), "#5E3E1C")
    tree = b.skin(0.0052, 3); at = cast_on(tree, (0, -1, 0))
    for s in (1, -1):
        A = cast_on(tree, (0.28 * s, -1, 0.05), o=FC + (0.036 * s, 0, 0.013))
        # a blue brow and the painted line back from the eye's corner
        def on(name, L, w, c, lift=0.0045):
            L = np.array(L, float); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); w = np.array(w)[:, None]
            O = [tuple(q) for q in np.vstack([L + N * w, (L - N * w)[::-1]]) * (s, 1)]
            b.add(f"{name}{s}", cutout(A, O, lift, 0.006, 0.012), c, b_, fuse=False, surface="metal")
        on("brow", [(-0.028, 0.029), (-0.005, 0.037), (0.022, 0.035), (0.05, 0.024)], [0.0045, 0.006, 0.0052, 0.002], "#2F3F8A")
        on("kohl", [(0.026, 0.0), (0.04, 0.0), (0.054, 0.002)], [0.003, 0.0045, 0.0035], "#2F3F8A")
    metalwork(b, "band", outward(tube([(x * g, y - 0.006, z - 0.006) for g, P in ((-1, BROW[4:0:-1]), (1, BROW[:5])) for x, y, z in P], [0.013] * 9, seg=8, per=4)), BRIGHT, b_)
    # the two cobras
    for i, x in enumerate((-0.021, 0.021)):
        P = [(x, -0.128, 1.045), (x, -0.15, 1.062), (x * 1.05, -0.143, 1.085), (x * 1.05, -0.152, 1.108), (x * 1.05, -0.17, 1.107)]
        metalwork(b, f"cobra{i}", outward(tube(P, [0.01, 0.013, 0.014, 0.0135, 0.0085], seg=10, per=4)), IRON, b_)
        metalwork(b, f"cobrahood{i}", ell((x * 1.05, -0.141, 1.084), (0.0205, 0.008, 0.025), sub=3), IRON, b_)
        for s in (1, -1):
            b.add(f"cobraeye{i}{s}", ell((x * 1.05 + 0.008 * s, -0.163, 1.113), (0.0035, 0.004, 0.0035), sub=1), TEAL, b_, fuse=False, glow=TEAL)
    # the braided beard
    P = [FC + (0, -0.07, -0.082), FC + (0, -0.082, -0.12), FC + (0, -0.09, -0.16), FC + (0, -0.102, -0.182)]
    s, C = tinted_tube(P, [0.0165, 0.0185, 0.0205, 0.0125], [(t, "#5C6268" if i % 2 else "#34373C") for i, t in enumerate(np.linspace(0, 1, 13))], seg=12, per=8)
    b.add("beard", s, None, b_, tint=C, fuse=False, surface="metal")
    b.build(name="mask", voxel=0.0052, smooth=3, band=0.004)
    n = unit(0.3, -1, 0.04)
    return [(FC + (0.038 * s, -0.062, 0.012), n * (s, 1, 1)) for s in (1, -1)]


# --- the arms -----------------------------------------------------------------------------------------------------------
# (bone, side, path from the back to the wrist, the way the hand points, the way its palm looks, the thumb's side, curls)
ARMS = [("armR", [(0.13, 0.1, 0.80), (0.25, 0.1, 0.79), (0.36, 0.06, 0.83), (0.42, 0.01, 0.92), (0.41, -0.02, 0.985)], (-0.2, -0.25, 1), (-0.75, -0.65, 0), 1, (0.8, 0.7, 0.8, 1.0)),
        ("armL", [(-0.13, 0.1, 0.80), (-0.25, 0.1, 0.78), (-0.35, 0.06, 0.81), (-0.42, 0.01, 0.875), (-0.45, -0.02, 0.935)], (-0.42, -0.35, 0.85), (-0.1, -0.85, -0.5), 1, (0.8, 0.7, 0.8, 1.0)),
        ("midArmR", [(0.13, 0.1, 0.64), (0.27, 0.1, 0.665), (0.39, 0.06, 0.655), (0.47, -0.01, 0.60)], (0.45, -0.5, -0.75), (-0.35, -0.55, -0.5), -1, (0.5, 0.45, 0.55, 0.7)),
        ("midArmL", [(-0.13, 0.1, 0.64), (-0.27, 0.1, 0.665), (-0.39, 0.06, 0.645), (-0.47, -0.01, 0.59)], (-0.5, -0.45, -0.72), (0.35, -0.55, -0.5), 1, (0.5, 0.45, 0.55, 0.7)),
        ("lowArmR", [(0.12, 0.1, 0.47), (0.24, 0.1, 0.47), (0.34, 0.06, 0.42), (0.38, 0.0, 0.33)], (0.05, -0.35, -1), (-0.5, -0.8, 0), -1, (0.45, 0.4, 0.5, 0.65)),
        ("lowArmL", [(-0.12, 0.1, 0.47), (-0.24, 0.1, 0.46), (-0.34, 0.06, 0.40), (-0.385, 0.0, 0.315)], (-0.1, -0.35, -1), (0.5, -0.8, 0), 1, (0.45, 0.4, 0.5, 0.65))]


def add_arms(b):
    for bone, P, d, palm, thumb, curls in ARMS:
        P = [np.array(p) for p in P]; r = [0.05, 0.042, 0.036, 0.031, 0.026][-len(P):] if len(P) == 5 else [0.05, 0.041, 0.034, 0.027]
        b.add(f"arm{bone}", tube(P, r), HAND, bone)
        hand(b, bone, bone, P[-1], d, palm, 0.155, thumb, curls)
        # loose strands of shadow run along the arm and part from it
        L = spline(P, n=20); s = 1 if P[0][0] > 0 else -1
        high = bone.startswith("arm")
        for i, (t0, t1, up, dn) in enumerate(((1, 13, 0.05, 0.03), (4, 17, 0.056, 0.05)) if high else ((1, 13, -0.05, -0.03), (4, 17, -0.054, -0.046))):
            Q = [L[t0], L[(t0 * 2 + t1) // 3] + (-0.012 * s, 0.004, up), L[(t0 + 2 * t1) // 3] + (-0.016 * s if high else 0, 0.004, up), L[t1] + (-0.045 * s if high else 0, 0.0, dn)]
            V, F = lick(Q, [0.02, 0.0165, 0.013, 0.002], (0, 1, 0), 0.7)
            b.add(f"strand{bone}{i}", (V, F), None, bone, tint=ramp(np.abs(V[:, 0]), [(0.15, SHADE), (0.34, "#4A4080")]), fuse=False)
    b.paint(lambda P: 1 - smoothstep(0.17, 0.38, np.abs(P[:, 0]) + 0.02 * np.sin(P[:, 2] * 70)), SHADE)
    b.build(name="arms", voxel=0.0105, smooth=3, band=0.01, wband=0.02)


def pharaurum(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_coffin(b); add_hollow(b); add_collar(b); add_headdress(b)
    b.build(voxel=0.0115, smooth=3, band=0.006, wband=0.02)
    add_arms(b)
    places = add_mask(b)
    O = [(-1.0, -0.42), (-0.55, 0.38), (0.0, 0.66), (0.55, 0.62), (1.0, 0.2), (0.6, -0.4), (0.0, -0.62), (-0.6, -0.6)]
    eyes5(b, "mask", places, (0.031, 0.022), O, lambda u, v: np.tile(srgb(TEAL), (len(u), 1)), "#C89E46", "#3A2814", rim="#20284E", glass=lambda u, v: ramp(np.hypot(u, v * 1.4), [(0, PALE), (0.45, "#8FF6E6"), (1, "#3ED8C4")]), glow="#5CECD8", cut=(0.3, 0.42))
    k.export(out)


if __name__ == "__main__":
    pharaurum(*args())
