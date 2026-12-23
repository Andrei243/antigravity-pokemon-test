# Cantatot (No. 2441 of our own, grown from Chatot) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cantatot.py -- <the export's Cantatot.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2441-Cantatot.jpg) and its three views: Chatot grown into the stout
# soloist of a choir. The quaver on its head has become two quavers under one beam, standing over a navy crown swept up at
# the sides; the pink bill is a parrot's, yellow, open in song under round eyes; the white ruffle a double collar of red
# and white scallops over a white and yellow waistcoat; the wings run from blue through green to yellow points curled up
# behind; and the metronome of a tail has opened into a fan of parchment with the stave and its notes written across it.
# Joints: body (0, 0, 0.253), head (0, -0.052, 0.345), wings (0.084, 0.011, 0.299), tail (0, 0.126, 0.207), legs (0.042, 0, 0.138).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

gl = sibling("glacirune")
Bird, vane, ramp = gl.Bird, gl.vane, gl.ramp
Skin = sibling("raitenko").Skin
cutout = sibling("totemsight").cutout
lock = sibling("lancerow").lock
normals = sibling("atlascross").normals
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

NAVY, NAVY2, TEAL, CREAM = "#26374A", "#3D556E", "#1C9A85", "#F3DAA8"
RED, RED2, WHITE, YELLOW, BEIGE, BEIGE2 = "#D44947", "#B53A3E", "#F5F2E9", "#F8D04C", "#D9BDA2", "#C6A48C"
BLUE, BLUE2, GREEN, GREEN2 = "#1E80C2", "#2C97D6", "#4FB35E", "#3A9A4E"
BILL, BILLTIP, BILLOW, MAW, LEG, LEG2, CLAW = "#F2C245", "#F08A3C", "#D79A38", "#C9524A", "#E8AE4C", "#C98A38", "#A8702C"
SHEET, SHEET2, INKED = "#F3EDD0", "#C9B29C", "#4A3A38"

HC, HR = np.array([0.0, -0.03, 0.532]), np.array([0.09, 0.088, 0.083])


def add_body(b):
    b.add("belly", ell((0, 0.0, 0.262), (0.128, 0.128, 0.115)), BEIGE, "body")
    b.add("breast", ell((0, -0.014, 0.355), (0.118, 0.112, 0.1)), WHITE, "body")
    b.add("back", ell((0, 0.06, 0.285), (0.095, 0.095, 0.09), rot=(-20, 0, 0)), BLUE, "body")
    b.add("rump", ell((0, 0.115, 0.222), (0.068, 0.07, 0.056)), BEIGE, "body")
    b.add("neck", tube([(0, -0.012, 0.4), (0, -0.02, 0.46), HC], [0.09, 0.08, 0.072]), TEAL, "head")
    b.add("head", ell(HC, HR), NAVY, "head")
    b.add("cheek", ell(HC + (0.034, -0.03, -0.032), (0.05, 0.053, 0.046)), CREAM, "head", mirror=True)
    b.add("thigh", ell((0.058, 0.004, 0.172), (0.052, 0.058, 0.052)), BEIGE, "leg{s}", mirror=True)
    b.paint(lambda P: inside(0.03 - P[:, 1] + 0.25 * (P[:, 2] - 0.3), 0.01) * inside(0.235 - P[:, 2], 0.01), BLUE, on=["belly", "breast", "back"])
    b.paint(lambda P: 0.45 * inside(P[:, 2] - 0.19, 0.03), BEIGE2, on=["belly", "rump"])
    # the head's colours, by the way round it: navy above with a peak down to the bill, a cream face, teal behind that
    def way(P):
        return np.degrees(np.abs(np.arctan2(P[:, 0], -(P[:, 1] - HC[1])))), P[:, 2] - HC[2]
    def face(P):
        a, z = way(P)
        return inside(z - np.interp(a, [0, 12, 26, 48, 72, 92, 100], [-0.005, 0.012, 0.046, 0.05, 0.03, -0.015, -0.08]), 0.0035) * inside(a - 97, 2.5)
    def teal(P):
        a, z = way(P)
        return inside(z - np.interp(a, [85, 110, 135, 150], [0.015, 0.02, 0.0, -0.03]), 0.004) * (a > 60) * inside(a - 146, 3)
    b.paint(lambda P: np.ones(len(P)), NAVY, on=["neck"])
    b.paint(teal, TEAL, on=["head", "neck", "cheek"]); b.paint(face, CREAM, on=["head", "neck", "cheek"])


def add_vest(b, tree):
    S = Skin(tree); R = 0.122
    at = S.of(lambda u, z: (np.array([math.sin(u / R), -math.cos(u / R), 0]) * 0.4 + (0, 0, z), -np.array([math.sin(u / R), -math.cos(u / R), 0])))
    for s in (1, -1):
        q = lambda L: [(s * u, z) for u, z in L]
        b.add(f"vest{s}", cutout(at, q([(0.001, 0.42), (0.13, 0.42), (0.145, 0.34), (0.14, 0.262), (0.112, 0.218), (0.066, 0.192), (0.03, 0.21), (0.001, 0.236)]), 0.0045, 0.012, 0.022), WHITE, "body", fuse=False, surface="cloth")
        b.add(f"gold{s}", cutout(at, q([(0.0015, 0.325), (0.016, 0.318), (0.034, 0.336), (0.036, 0.365), (0.026, 0.4), (0.062, 0.4), (0.07, 0.362), (0.054, 0.33), (0.046, 0.314), (0.064, 0.292), (0.048, 0.288), (0.038, 0.266), (0.062, 0.242), (0.098, 0.254), (0.135, 0.29), (0.14, 0.266), (0.112, 0.22), (0.066, 0.194), (0.03, 0.212), (0.0015, 0.238)]), 0.0075, 0.01, 0.018), YELLOW, "body", fuse=False, surface="cloth")
    for i, (x, z, L) in enumerate(((0.0, 0.37, 0.075), (0.018, 0.375, 0.058), (-0.018, 0.375, 0.058))):          # a tuft from under the collar
        b.add(f"tuft{i}", lock((x, -0.128, z), (x * 3, -0.02, -1), L, 0.036, 0.024, up=(0, -1, 0), flick=-0.02), WHITE, "body", fuse=False)


def add_collar(b):
    """Two rounds of scallops, the red below and longest, drawn down to a point in front, a white one over it, a red band on top."""
    def round_(z0, r0, z1, r1, n, scal, point, back, phase=0.0):
        def at(u, v):
            a = math.pi + 2 * math.pi * (0.004 + 0.994 * u)
            d = np.abs((a - math.pi * 2 + math.pi) % (2 * math.pi) - math.pi)              # from the front
            e = np.abs(np.sin((a * n / 2 + phase))) ** 0.6
            f = np.exp(-(d / 0.3) ** 2)
            v1 = v * (1 - scal * (1 - e) * (1 - f)); r = r0 + (r1 - r0) * v1 ** 0.8 + 0.012 * f * v; z = z0 + (z1 - z0) * v1 - point * f * v ** 1.5
            return np.stack([np.sin(a) * r * 1.02, -0.014 - np.cos(a) * r - back * v * 0, z], -1)
        return outward(sheet(at, 145, 7, 0.0105))
    b.add("ruffred", round_(0.445, 0.085, 0.392, 0.17, 12, 0.34, 0.036, 0), RED, "body", fuse=False, surface="cloth")
    b.add("ruffwhite", round_(0.468, 0.08, 0.415, 0.14, 11, 0.4, 0.028, 0, phase=0.5), WHITE, "body", fuse=False, surface="cloth")
    b.add("ruffband", round_(0.482, 0.077, 0.456, 0.098, 2, 0.0, 0.016, 0), RED, "head", fuse=False, surface="cloth")


# ---- the wings, folded -------------------------------------------------------------------------------------------------------------------
SH, AX, FORE, LONG = np.array([0.0, -0.045, 0.425]), unit(0, 0.5, -0.86), unit(0, -0.86, -0.5), 0.3


def shell(s, q, off=0.0):
    """The folded wing: s from the shoulder to its lower end, q from its fore edge (1) to its hind edge (-1)."""
    s, q = np.asarray(s, float), np.asarray(q, float)
    w = np.interp(s, [0, 0.08, 0.2, 0.4, 0.65, 0.85, 1.05], [0.028, 0.058, 0.08, 0.1, 0.1, 0.08, 0.045])
    x = np.interp(s, [0, 0.1, 0.25, 0.45, 0.65, 0.85, 1.05], [0.092, 0.124, 0.145, 0.155, 0.152, 0.138, 0.118]) - 0.05 * np.abs(q) ** 2.2 + off
    m = np.interp(s, [0, 0.4, 1.05], [0.0, -0.006, 0.0])
    return SH + AX * (s * LONG)[..., None] + FORE * (m + q * w)[..., None] + np.array([1.0, 0, 0]) * x[..., None]


def plume(b, name, q, dq, s0, s1, off, stops, tip=0.42, thick=0.011):
    """A feather of the folded wing with a round end: its colours run along it, crisp where two stops lie together."""
    t = np.unique(np.concatenate([np.linspace(0, 1 - tip, 5), 1 - tip * np.cos(np.linspace(0, math.pi / 2, 7)) * 0.998, [a for a, _ in stops if 0 < a < 1]]))
    g = np.where(t < 1 - tip, 1.0, np.sqrt(np.clip(1 - ((t - 1 + tip) / tip) ** 2, 0, 1)) * 0.95 + 0.05); j = np.linspace(-1, 1, 9)
    S = np.repeat((s0 + (s1 - s0) * t)[:, None], 9, 1); Q = q + dq * g[:, None] * j[None]
    P = shell(S, Q, off + 0.006 * t[:, None] - 0.0045 * j[None] ** 2)
    V, F = sheet(lambda u, v: P, len(t), 9, thick)
    # the colour's edge follows the feather's own round end
    e = np.repeat(t[:, None], 9, 1) + 0.13 * j[None] ** 2
    C = ramp(e.ravel(), stops) * (1 - 0.1 * (np.abs(np.tile(j, len(t))) > 0.9))[:, None]
    b.add(name, outward((V, F)), None, "wing{s}", tint=np.vstack([C, C]), fuse=False, mirror=True)


def add_wings(b):
    b.add("wingcore", outward((lambda V, F: (V, F))(*sheet(lambda u, v: shell(0.02 + 0.93 * u, 1.86 * v - 0.93, -0.012), 14, 9, 0.024))), BLUE, "wing{s}", fuse=False, mirror=True)
    cut = lambda a, c1, c2: [(0, c1), (a, c1), (a + 0.004, c2), (1.2, c2)]
    n = 0
    # the long ones first: past the rump, their yellow points curled up
    for i, (q, y, z, up, w, c0, c1) in enumerate(((0.35, 0.215, 0.148, 0.028, 0.03, BLUE, BLUE2), (0.1, 0.26, 0.158, 0.045, 0.034, BLUE, GREEN2), (-0.2, 0.285, 0.185, 0.055, 0.035, GREEN2, GREEN), (-0.5, 0.262, 0.225, 0.05, 0.032, GREEN2, GREEN))):
        A = shell(0.55, q, 0.004 + 0.002 * i); B = shell(0.95, q * 0.8, 0.008 + 0.002 * i); E = np.array([0.128 + 0.004 * i, y, z])
        L = spline([A, B, (B + E) / 2 + (0.006, 0, -0.012), E, E + (0.006, up * 0.75, up)], n=22)
        t = np.linspace(0, 1, 22); W = np.interp(t, [0, 0.3, 0.7, 0.9, 1], [0.8, 1.0, 0.85, 0.45, 0.03]) * w
        (V, F), f, u, g = vane(L, W, W, (1, 0.05, 0.25), 0.017)
        C = ramp(f + 0.05 * np.abs(u), [(0, c0), (0.45, c0), (0.6, c1), (0.735, c1), (0.75, YELLOW), (1.1, YELLOW)])
        C = np.where((np.abs(u) < 0.5)[:, None] & (f > 0.5)[:, None], C * 0.75 + srgb(YELLOW) * 0.25, C)
        b.add(f"long{i}", (V, F), None, "wing{s}", tint=C, fuse=False, mirror=True)
    for r, (s0, s1, off, qs, dq, stops) in enumerate(((0.5, 1.04, 0.002, (0.8, 0.45, 0.1, -0.25, -0.6), 0.27, [(0, BLUE), (1.2, BLUE2)]),
                                                      (0.38, 0.82, 0.008, (0.76, 0.26, -0.26, -0.76), 0.36, cut(0.78, GREEN, YELLOW)),
                                                      (0.22, 0.62, 0.014, (0.86, 0.44, 0.0, -0.44, -0.86), 0.31, [(0, GREEN2), (0.7, GREEN), (0.86, GREEN), (0.864, YELLOW), (1.2, YELLOW)]),
                                                      (0.08, 0.44, 0.02, (0.72, 0.22, -0.28, -0.76), 0.37, cut(0.72, BLUE, TEAL)), (-0.01, 0.27, 0.026, (0.66, 0.2, -0.28, -0.7), 0.38, [(0, BLUE), (0.6, BLUE), (1.0, BLUE2)]))):
        for i, q in enumerate(qs):
            d = 0.03 * math.sin(1.7 * i + r)
            plume(b, f"plume{n}", q, dq, s0, s1 + d - 0.08 * abs(q), off + 0.0012 * (i % 2), stops); n += 1


# ---- the fan of a tail -----------------------------------------------------------------------------------------------------------------------
FO = np.array([0.026, 0.146, 0.212]); FX = unit(0.8, 0.6, 0); FZ = unit(-0.24, 0.32, 0.9); FN = np.cross(FX, FZ)          # FN toward the front camera
FN = FN if FN[1] < 0 else -FN


def add_fan(b):
    def leafat(k):
        off = (0.0, 0.007, 0.001, 0.008, 0.0015, 0.0085, 0.002)[k]
        def at(th, r, l):
            th, r, l = np.asarray(th, float), np.asarray(r, float), np.asarray(l, float)
            c = 0.06 * (r / 0.25) ** 2 * 0.25                                       # it dishes a little toward the front
            return FO + FX * (r * np.cos(th))[..., None] + FZ * (r * np.sin(th))[..., None] + FN * (c + off - 0.004 + l)[..., None]
        return at
    A = np.radians([12, 29, 45, 63, 80, 96, 111]); LN = (0.295, 0.315, 0.33, 0.336, 0.326, 0.31, 0.288)
    for i, (a, L) in enumerate(zip(A, LN)):
        h = math.radians(9.4 if i in (0, 6) else 10.6); at = leafat(i)
        O = [(a - h * 0.8, 0.02), (a - h, L * 0.55), (a - h, L * 0.93), (a - h * 0.82, L * 0.985), (a - h * 0.35, L), (a + h * 0.35, L), (a + h * 0.82, L * 0.985), (a + h, L * 0.93), (a + h, L * 0.55), (a + h * 0.8, 0.02)]
        # u in metres at the leaf's outer half, so that its triangles are even
        U = lambda u, r, l, at=at: at(np.asarray(u) / 0.2, r, l)
        V, F = cutout(U, [(t * 0.2, r) for t, r in O], 0.007, 0.014, 0.05)
        r = np.linalg.norm(V - FO, axis=1) / L
        C = ramp(r, [(0, SHEET2), (0.35, "#DCCBB2"), (0.62, SHEET), (1, SHEET)]); C = C * (0.955 if i % 2 else 1.0)
        b.add(f"leaf{i}", (V, F), None, "tail", tint=C, fuse=False, surface="cloth")
        for g, T in ((1, "f"), (-1, "b")):
            W = U if g > 0 else (lambda u, r, l, U=U: U(u, r, -np.asarray(l)))
            ink = lambda nm, P, lift=0.0095: b.add(f"{nm}{T}{i}", cutout(W, P, lift, 0.004, 0.03), INKED, "tail", fuse=False, surface="cloth")
            for j in range(4):                                             # the stave, one arc across every leaf
                q = 0.2 + 0.0225 * j; w = 0.0043; t = np.linspace(a - h * 0.985, a + h * 0.985, 5) * 0.2
                ink(f"stave{j}", [(u, q - w) for u in t] + [(u, q + w) for u in t[::-1]])
            nh = ((0.35, 0.223), (-0.4, 0.258), (0.1, 0.214), (0.4, 0.247), (-0.2, 0.236), (0.2, 0.212), (-0.1, 0.25))[i]      # a note on it, and the blots of a hand that wrote in haste
            u0 = (a + h * nh[0]) * 0.2; q0 = nh[1]
            ink("head", [(u0 + 0.0115 * math.cos(t) + 0.003 * math.sin(t), q0 + 0.0092 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9, endpoint=False)], 0.0105)
            ink("stem", [(u0 + 0.0065, q0), (u0 + 0.0125, q0), (u0 + 0.0125, q0 + 0.044), (u0 + 0.0065, q0 + 0.044)], 0.0105)
            for j, (x, q, s) in enumerate((((-0.2, 0.118, 0.0085), (0.35, 0.09, 0.0065)), ((0.3, 0.125, 0.007), (-0.1, 0.1, 0.0095)), ((-0.3, 0.115, 0.01), (0.25, 0.085, 0.0075)), ((0.2, 0.12, 0.0085), (-0.25, 0.088, 0.006)), ((0.0, 0.122, 0.0065), (0.3, 0.096, 0.0085)), ((-0.2, 0.11, 0.008),), ((0.2, 0.115, 0.007),))[i]):
                u1 = (a + h * x) * 0.2 * (0.4 + 0.6)
                q, s = q * 1.25, s * 1.3
                ink(f"blot{j}", [(u1 + s * (1 + 0.35 * math.sin(3 * t + i + j)) * math.cos(t), q + 0.8 * s * (1 + 0.3 * math.cos(2 * t + j)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9, endpoint=False)])
    b.add("fanroot", ell(FO + (0, 0, 0.004), (0.036, 0.034, 0.034), sub=3), BEIGE, "tail", fuse=False)


# ---- head, bill, note ----------------------------------------------------------------------------------------------------------------------------
def bar(p, q, X, N, w, d, w2=None):
    """A stroke of the note: from p to q, w broad in its plane, d deep, its edges eased."""
    P = []; w2 = w2 or w
    for c, ww in ((np.array(p, float), w), (np.array(q, float), w2)):
        for x, n in ((1, 0.55), (0.6, 1), (-0.6, 1), (-1, 0.55), (-1, -0.55), (-0.6, -1), (0.6, -1), (1, -0.55)):
            P.append(c + X * x * ww / 2 + N * n * d / 2)
    return hull(P, merge=1)


def shine(V, F, base, light, sharp=0.9):
    n = normals(np.asarray(V), F) @ unit(-0.25, -0.62, 0.74); a = smoothstep(sharp, sharp + 0.07, n)[:, None]
    return srgb(base) * (1 - a) + srgb(light) * a


def add_note(b):
    y = math.radians(14); X = np.array([math.cos(y), math.sin(y), 0]); Z = unit(*(np.array([-math.sin(y), math.cos(y), 0]) * 0.4 + (0, 0, 1))); N = np.cross(X, Z)
    o = HC + (-0.004, 0.004, 0.077); at = lambda x, z, n=0.0: o + X * x + Z * z + N * n
    for i, x in enumerate((-0.062, 0.05)):
        V, F = ell((0, 0, 0), (0.0375, 0.034, 0.0325), rot=(0, -18, 0), sub=3); V = V + at(x, 0.006 + 0.006 * i, 0.006)
        b.add(f"notehead{i}", (V, F), None, "head", tint=shine(V, F, NAVY, "#7F9AB6"), fuse=False, surface="shell")
    kw = dict(fuse=False, surface="shell")
    for i, (x0, x1, z1) in enumerate(((-0.034, -0.012, 0.132), (0.078, 0.1, 0.148))):
        V, F = bar(at(x0, 0.006), at(x0 + (x1 - x0) * 0.86, z1 * 0.86), X, N, 0.0235, 0.027)
        b.add(f"notestem{i}", (V, F), None, "head", tint=shine(V, F, NAVY, "#33485E", 0.6), **kw)
    Q = [(-0.0205, 0.096), (0.082, 0.112), (0.1125, 0.15), (-0.006, 0.134)]
    P = [at(x + 0.004 * 0, z, n * 0.0155) for x, z in ((-0.0312, 0.092), (0.1065, 0.109), (0.1135, 0.153), (-0.0235, 0.138)) for n in (-1.05, 1.05)]
    V, F = hull(P, merge=1)
    b.add("notebeam", (V, F), None, "head", tint=shine(V, F, NAVY, "#33485E", 0.6), **kw)


def add_head(b, tree):
    # the crown: feathers combed back, and at each side three points thrown up and back
    for i, (a, e, d, L, w) in enumerate(((0, 40, (0.0, 0.6, 1), 0.05, 0.05), (28, 42, (0.3, 0.7, 0.9), 0.05, 0.046), (-28, 42, (-0.3, 0.7, 0.9), 0.042, 0.046), (12, 66, (0.25, 0.5, 1), 0.06, 0.04), (-15, 66, (-0.15, 0.6, 1), 0.034, 0.04), (0, 100, (0, 1, 0.35), 0.06, 0.05), (45, 80, (0.4, 1, 0.3), 0.06, 0.05), (-45, 80, (-0.4, 1, 0.3), 0.06, 0.05))):
        q, z = math.radians(a), math.radians(e); p, n = on_ell(HC, HR, (math.sin(q) * math.cos(z), -math.cos(q) * math.cos(z), math.sin(z)))
        d = unit(*d); d = unit(*(d - n * (d @ n) * 0.75))
        b.add(f"crown{i}", lock(p - n * 0.012 - d * 0.012, d, L, w, 0.032, up=n, flick=0.16), (NAVY, NAVY2)[i % 3 == 1], "head", fuse=False)
    for i, (y, z, d, L, w) in enumerate(((0.0, 0.035, (0.42, 0.75, 0.85), 0.098, 0.044), (0.014, 0.014, (0.5, 0.95, 0.5), 0.1, 0.044), (0.022, -0.01, (0.48, 1, 0.12), 0.088, 0.04), (0.03, 0.045, (0.2, 0.9, 0.7), 0.075, 0.04))):
        b.add(f"swept{i}", lock(HC + (0.07, y, z), d, L, w, 0.03, up=(0.3, -0.5, 1), flick=0.16), (NAVY, NAVY2, NAVY, NAVY)[i], "head", fuse=False, mirror=True)
    # the bill, open in song
    P = [HC + np.array(p) for p in ((0, -0.066, 0.002), (0, -0.108, 0.011), (0, -0.148, -0.004), (0, -0.17, -0.036), (0, -0.166, -0.068))]
    V, F = tube(P, [0.036, 0.037, 0.0305, 0.018, 0.003], seg=20, per=6); L = spline(P, per=8); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1)
    C = ramp(j, [(0, BILL), (0.5, BILL), (0.72, BILLTIP), (1, BILLTIP)]); a = smoothstep(0.86, 0.95, normals(V, F) @ unit(-0.2, -0.5, 0.84))[:, None] * 0.6
    b.add("bill", outward((V * (1.04, 1, 1), F)), None, "head", tint=C * (1 - a) + srgb("#FFE9A0") * a, fuse=False, surface="shell")
    b.add("billow", outward(tube([HC + np.array(p) for p in ((0, -0.05, -0.05), (0, -0.098, -0.069), (0, -0.13, -0.071), (0, -0.147, -0.06))], [0.032, 0.0285, 0.02, 0.006], seg=16, per=5)), BILLOW, "head", fuse=False, surface="shell")
    b.add("maw", ell(HC + (0, -0.09, -0.037), (0.0305, 0.046, 0.022), rot=(8, 0, 0), sub=3), MAW, "head", fuse=False)
    b.add("tongue", ell(HC + (0, -0.105, -0.05), (0.018, 0.03, 0.0085), rot=(10, 0, 0), sub=3), "#E88A78", "head", fuse=False)
    b.add("nostril", ell(HC + (0.019, -0.1, 0.041), (0.004, 0.0075, 0.0035), rot=(0, 30, 10), sub=2), "#A8702C", "head", fuse=False, mirror=True)


def add_legs(b):
    K, M, T = np.array([0.062, 0.006, 0.142]), np.array([0.07, 0.022, 0.09]), np.array([0.078, 0.004, 0.026])
    for i in range(7):
        a = 2 * math.pi * i / 7; o = np.array([math.sin(a), -math.cos(a), 0])
        b.add(f"cuff{i}", lock(K + o * 0.026 + (0, 0, 0.012), o * 0.28 + (0, 0, -1), 0.05, 0.036, 0.022, up=o, flick=0.08), (BEIGE, "#E6D2B4")[i % 2], "leg{s}", fuse=False, mirror=True)
    V, F = tube([K, M, T + (0, 0, 0.012)], [0.02, 0.0175, 0.0195], seg=12, per=6)
    b.add("shank", outward((V, F)), None, "leg{s}", tint=np.where((np.sin(V[:, 2] * 330) > 0.86)[:, None], srgb(LEG2), srgb(LEG)), fuse=False, mirror=True, surface="scales")
    for i, (a, L) in enumerate(((-34, 0.066), (2, 0.075), (38, 0.066), (184, 0.05))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        P = [T + (0, 0, 0.004), T + d * L * 0.4 + (0, 0, 0.004), T + d * L * 0.8 - (0, 0, 0.007), T + d * L - (0, 0, 0.011)]
        b.add(f"toe{i}", outward(tube(P, [0.019, 0.016, 0.0165, 0.0135], seg=10, per=3)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
        b.add(f"claw{i}", outward(tube([P[3] + (0, 0, 0.004), P[3] + d * 0.014 + (0, 0, 0.002), P[3] + d * 0.024 - (0, 0, 0.009)], [0.0105, 0.0085, 0.0015], seg=8, per=3)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


ROUND = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)]


def look(u, v):
    C = np.tile(srgb("#FBFAF4"), (len(u), 1))
    C[np.hypot((u + 0.12) / 0.6, v / 0.72) < 1] = srgb("#3C5C66")
    C[np.hypot((u + 0.14) / 0.4, (v - 0.02) / 0.52) < 1] = srgb("#141C24")
    C[np.hypot((u - 0.04) / 0.2, (v - 0.32) / 0.22) < 1] = srgb("#FFFFFF")
    return C


def cantatot(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0068)
    add_vest(b, tree); add_collar(b); add_wings(b); add_fan(b); add_note(b); add_head(b, tree); add_legs(b)
    b.build(voxel=0.0068, smooth=4, band=0.005, wband=0.04)
    E = []
    for s in (1, -1):
        n = unit(0.72 * s, -0.69, 0.06); p = HC + np.array([0.0615 * s, -0.062, 0.012])
        E.append((steady(k, p, n, reach=0.0022), n))
    CUT = [(u, min(v, 0.12 + 0.42 * u)) for u, v in ROUND]               # a glare: the round eye cut slantwise, no lid drawn in it
    k.eye_states(lambda st: lay_eyes(k, "Open" if st == "Fierce" else st, E, (0.0285, 0.0305), CUT if st == "Fierce" else ROUND, look, CREAM, "#5C6468" if st == "Open" else "#1C2630", rimwide=1.17 if st == "Open" else 1.24, shut=1.0, line=0.2 if st != "Squeeze" else 0.16))
    k.export(out)


if __name__ == "__main__":
    cantatot(*args())
