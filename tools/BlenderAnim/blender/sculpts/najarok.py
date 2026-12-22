# Najarok (No. 2024 of our own, grown from Arbok) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/najarok.py -- <the export's Najarok.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2024-Najarok.jpg): Arbok half as heavy again and gone to a deep
# violet, its coils crossed by uneven forked bands of gold, the paler scutes of its belly edged in gold chevrons up the
# whole of the reared neck; its hood a crown: a broad cupped frill, widest near its top, whose rim burns into points.
# On the hood's hollow face, one to each side of the neck, two great lilac eyes with a slit wake and blink with its own
# (they are laid in every one of the five eye states), a gold crown over each and a gold stroke under it. The head is a
# dragon's: horns ringed in gold, a small crown of plates, narrow lilac eyes, jaws open on two fangs. The line through
# the chain of joints is Ekans's (ekans.py), the painted shapes Arbok's (arbok.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, sheet, ring_band, srgb, inside, smoothstep, unit, eye_look, polygon, outward, sibling, args

e = sibling("ekans")
a = sibling("arbok")

BODY, BELLY, HOOD, INNER, SOCKET = "#503B78", "#77609C", "#64498F", "#493569", "#291C3E"
GOLD, HORN, FANG, MAW, INK = "#D0A64E", "#6B5A84", "#F4EFE6", "#8E3E58", "#17101F"
RIB = "#4C3772"
LILAC, LILAC_PALE = "#B595E0", "#E2D6F2"

# the line from the tail's tip round the coil and up the neck, through (or near) the export's joints
LINE = [(0.36, 0.43, 0.27), (0.43, 0.47, 0.21), (0.455, 0.46, 0.12), (0.41, 0.39, 0.06), (0.34, 0.12, 0.075),
        (0.17, -0.225, 0.088), (-0.165, -0.21, 0.094), (-0.24, 0.086, 0.1), (0.0, 0.225, 0.115),
        (0.18, 0.08, 0.17), (0.115, -0.11, 0.2), (-0.055, -0.16, 0.215), (-0.05, -0.2, 0.33),
        (0.0, -0.165, 0.46), (0.0, -0.095, 0.6), (0.0, -0.075, 0.72), (0.0, -0.1, 0.808)]
RADS = [0.008, 0.028, 0.044, 0.056, 0.076, 0.09, 0.096, 0.099, 0.1, 0.1, 0.1, 0.1, 0.1, 0.088, 0.072, 0.064, 0.06]
BONES = ["body", "body", "body", "body", "body", "seg1", "seg2", "seg3", "seg4", "seg5", "seg6", "seg7", "seg7", "seg8", "seg8", "head"]
HC, HS = np.array([0.0, -0.165, 0.832]), 1.42            # the head's middle, and its size over Arbok's drawing

# --- the hood: a cupped shield behind the neck, narrow at the throat and widest near its top ----------------------------
HZ = [0.4, 0.46, 0.54, 0.62, 0.7, 0.78, 0.85, 0.9, 0.925]
HW = [0.055, 0.115, 0.19, 0.242, 0.27, 0.29, 0.287, 0.262, 0.225]
HY = [-0.075, -0.05, -0.022, -0.008, -0.004, -0.004, -0.012, -0.03, -0.045]      # its middle's depth: cupped at the top
CUP, THICK = 0.034, 0.036


def hood_y(x, z):
    """The depth of the hood's middle sheet at x and z."""
    w = np.interp(z, HZ, HW)
    return np.interp(z, HZ, HY) - CUP * np.clip(np.abs(x) / w, 0, 1.2) ** 2 * np.clip(w / 0.2, 0, 1)


def hood_at(u, v):
    z = np.interp(v, np.linspace(0, 1, len(HZ)), HZ)
    x = (2 * u - 1) * np.interp(z, HZ, HW)
    return np.stack([x, hood_y(x, z), z], axis=2)


def add_hood(k):
    k.add("hood", sheet(hood_at, 41, 33, THICK), HOOD, "hood")
    # its rim's points, burning outward and up like flames: (z on the rim, length, width, which way out and up)
    def flame(name, x, z, d, L, w, bend):
        d = np.array([d[0], 0, d[1]], float); d /= np.linalg.norm(d)
        root = np.array([x, float(hood_y(np.array([x]), np.array([z]))[0]) + 0.007, z])

        up = np.array([0, 0, 1.0])
        P = [root - d * 0.026, root + d * L * 0.25, root + d * L * 0.6 + up * bend * L * 0.35, root + d * L * 0.86 + up * bend * L + (0, -0.006, 0)]
        slope = 2 * CUP * x / max(float(np.interp(z, HZ, HW)), 0.05) ** 2
        k.add(name, outward(blade(P, [w * 0.42, w * 0.46, w * 0.24, 0.003], (slope, 1, 0.0), 0.32)), HOOD, "hood", fuse=False, mirror=x > 0.005)
    for i, (z, L, w, d, bend) in enumerate(((0.5, 0.04, 0.05, (1, 0.05), 0.25), (0.565, 0.05, 0.06, (1, 0.05), 0.4), (0.635, 0.07, 0.07, (1, 0.05), 0.6),
                                            (0.71, 0.085, 0.08, (1, 0.1), 0.7), (0.79, 0.1, 0.09, (1, 0.35), 0.65), (0.865, 0.12, 0.095, (0.75, 0.85), 0.4))):
        flame(f"rim{i}", float(np.interp(z, HZ, HW)) - 0.006, z, d, L, w, bend)
    for i, (x, z, L, w, d) in enumerate(((0.178, 0.92, 0.135, 0.1, (0.25, 1)), (0.098, 0.922, 0.075, 0.08, (0.1, 1)))):
        flame(f"top{i}", x, z, d, L, w, 0.05)
    flame("top2", 0.0, 0.92, (0, 1), 0.07, 0.085, 0.0)
    # ribs down its back, spreading from the spine like a leaf's
    for i, (z, dz) in enumerate(((0.56, 0.12), (0.64, 0.13), (0.72, 0.12), (0.8, 0.08))):
        P = []
        for t in np.linspace(0.0, 0.9, 6):
            zz = z + dz * t ** 0.7
            x = t * float(np.interp(zz, HZ, HW))
            P.append((x + 0.004, float(hood_y(np.array([x]), np.array([zz]))[0]) + THICK / 2 - 0.002, zz))
        k.add(f"rib{i}", tube(P, [0.027, 0.025, 0.022, 0.018, 0.013, 0.007], seg=10, per=4), RIB, "hood", mirror=True)
    k.add("spine", tube([(0, -0.03, 0.44), (0, 0.004, 0.56), (0, 0.016, 0.7), (0, 0.012, 0.86)], [0.036, 0.034, 0.028, 0.014]), RIB, "hood")


EYE_AT = (0.158, 0.632)                       # each hood eye's middle
ALMOND = [(-1.0, -0.16), (-0.62, 0.5), (-0.1, 0.86), (0.45, 0.9), (1.0, 0.72), (0.86, 0.1), (0.45, -0.55), (-0.1, -0.78), (-0.65, -0.62)]


def front(P):
    return (P[:, 1] < hood_y(P[:, 0], P[:, 2]) - 0.004).astype(float) * (P[:, 2] > 0.44)


def paint_hood(k):
    # the hollow darker than the rim
    def hollow(P):
        w = np.interp(P[:, 2], HZ, HW)
        d = np.maximum(np.abs(P[:, 0]) - (w - 0.045), P[:, 2] - 0.885)
        return front(P) * inside(d, 0.008)
    k.paint(hollow, INNER, on=["hood"])
    cx, cz = EYE_AT
    def patch(mid, pts, colour, eps):
        """A mark on the hollow from its corners about the eye's middle, cast straight back: both sides, a mirror pair."""
        for s in (1, -1):
            x, z = cx + mid[0], cz + mid[1]
            c = (s * x, hood_y(np.array([x]), np.array([z]))[0] - THICK / 2, z)
            k.decal(c, (0, -1.0, 0), (1.0, 1.0), colour, eps=eps, rings=10, segs=72,
                    outline=polygon([(s * (p - mid[0]), q - mid[1]) for p, q in pts]))
    # a dark socket drawn out to a point at each end, longer on the outer, upper side
    patch((0, 0), ((-0.084, -0.02), (-0.052, 0.034), (0.0, 0.058), (0.05, 0.062), (0.094, 0.066), (0.082, 0.02), (0.05, -0.032),
          (0.0, -0.056), (-0.05, -0.05)), SOCKET, 0.0035)
    # a crown over it, and a stroke like a painted tear under it
    patch((0.016, 0.092), ((-0.03, 0.078), (-0.044, 0.126), (-0.008, 0.106), (0.016, 0.156), (0.038, 0.106), (0.076, 0.134), (0.062, 0.084), (0.016, 0.076)), GOLD, 0.004)
    patch((0.022, -0.069), ((0.062, -0.036), (0.034, -0.057), (0.002, -0.068), (-0.016, -0.074), (-0.014, -0.096), (0.022, -0.081), (0.05, -0.06)), GOLD, 0.004)
    patch((-0.036, -0.1), ((-0.008, -0.071), (-0.034, -0.08), (-0.054, -0.1), (-0.054, -0.138), (-0.034, -0.112), (-0.006, -0.097)), GOLD, 0.0045)


# --- the body's paint, in the line's own frame ---------------------------------------------------------------------------
def frame_of(line):
    side = np.cross(line.T, line.bel)
    def of(P):
        j = line.near(P)
        rad = P - line.C[j]
        t = (rad * line.T[j]).sum(1)
        phi = np.arctan2((rad * side[j]).sum(1), -(rad * line.bel[j]).sum(1))        # nought along the back, pi at the belly
        r = np.interp(line.S[j], np.arange(len(line.R)), line.R)
        return line.S[j], line.cum[j] + t, phi, r
    return of


def paint_body(k, line):
    of = frame_of(line)
    segs = [f"seg{i}" for i in range(len(BONES))]
    half = lambda S: 0.92 - 0.25 * smoothstep(9.5, 11.5, S) * -1                    # the belly's half width in radians
    k.paint(lambda P: (lambda q: inside((math.pi - np.abs(q[2]) - half(q[0])) * q[3], 0.003) * (q[0] > 2.2))(of(P)), BELLY, on=segs)
    def chevrons(P):
        S, s, phi, r = of(P)
        lat = (math.pi - np.abs(phi)) * r
        every = 0.052
        f = ((s - 0.55 * lat) / every) % 1.0
        d = np.minimum(f, 1 - f) * every
        return inside(d - 0.0056, 0.0042) * inside((math.pi - np.abs(phi) - half(S)) * r - 0.002, 0.003) * (S > 2.2) * (P[:, 2] < 0.79)
    k.paint(chevrons, GOLD, on=segs)
    # the bands over the back: uneven, slanted, some running right across and some dying out half way, some in pairs
    rs = np.random.RandomState(7)
    total = float(line.cum[-1])
    bands, s = [], 0.09
    top = float(line.cum[np.argmin(np.abs(line.S - 12.9))])
    while s < top:
        whole = rs.rand() < 0.5
        lo, hi = (-2.2, 2.2) if whole else ((-2.2, rs.uniform(-0.3, 0.9)) if rs.rand() < 0.5 else (rs.uniform(-0.9, 0.3), 2.2))
        bands.append((s, rs.uniform(-0.28, 0.28), lo, hi, rs.uniform(0.0062, 0.0085)))
        s += rs.uniform(0.05, 0.088) * (0.7 + 0.3 * min(s / 0.6, 1))
    def gold(P):
        S, s, phi, r = of(P)
        out_ = np.zeros(len(P))
        for s0, slant, lo, hi, h in bands:
            near = np.minimum(phi - lo, hi - phi)                                     # how far inside its ends
            w = h * np.clip(near / 0.9, 0, 1) ** 0.6 if hi - lo < 4 else np.full(len(P), h)
            d = np.abs(s - s0 - slant * phi * r - 0.012 * np.sin(phi * 2.1 + s0 * 40)) - w
            out_ = np.maximum(out_, inside(d, 0.0042) * (near > 0))
        return out_ * (math.pi - np.abs(phi) > half(S))
    k.paint(gold, GOLD, on=segs)


# --- the head: a dragon's, flat-browed, horned, its jaws open on two fangs --------------------------------------------------
def hp(p):
    return HC + np.array(p, float) * HS


def add_head(k):
    def wedge(V):
        V = V.copy(); t = np.clip(-V[:, 1], 0, 1)
        V[:, 0] *= 1 - 0.32 * t; V[:, 2] *= 1 - 0.2 * t
        return V
    k.add("skull", ell(hp((0, 0.01, 0.004)), np.array((0.072, 0.086, 0.046)) * HS, rot=(-6, 0, 0), deform=wedge), BODY, "head")
    k.add("snout", ell(hp((0, -0.066, -0.006)), np.array((0.043, 0.05, 0.03)) * HS, rot=(8, 0, 0)), BODY, "head")
    k.add("cheek", ell(hp((0.036, 0.02, -0.03)), np.array((0.036, 0.058, 0.036)) * HS), BODY, "head", mirror=True)
    k.add("chin", ell(hp((0, -0.036, -0.064)), np.array((0.042, 0.062, 0.02)) * HS, rot=(20, 0, 0)), BODY, "head")
    k.add("maw", ell(hp((0, -0.088, -0.04)), np.array((0.04, 0.064, 0.022)) * HS, rot=(12, 0, 0)), MAW, "head", carve=True)
    # the brow, a heavy ridge from the snout out over each eye
    k.add("brow", tube([hp((0.012, -0.075, 0.024)), hp((0.036, -0.045, 0.043)), hp((0.062, -0.004, 0.046)), hp((0.076, 0.03, 0.036))],
                       np.array([0.009, 0.013, 0.013, 0.006]) * HS), HORN, "head", mirror=True)
    k.add("nostril", ell(hp((0.016, -0.108, 0.006)), np.array((0.011, 0.012, 0.01)) * HS), BODY, "head", mirror=True)
    for s, n in ((1, "R"), (-1, "L")):
        A, B = hp((0.022 * s, -0.098, -0.022)), hp((0.024 * s, -0.092, -0.066))
        k.add(f"fang{n}", outward(blade([A, (A + B) / 2 + (0, -0.004, 0), B], [0.0115, 0.0085, 0.002], (0, 1, 0), 0.7)), FANG, "head", fuse=False, surface="shell")
        A, B = hp((0.017 * s, -0.082, -0.07)), hp((0.018 * s, -0.086, -0.05))
        k.add(f"lowfang{n}", outward(blade([A, (A + B) / 2, B], [0.008, 0.006, 0.0015], (0, 1, 0), 0.7)), FANG, "head", fuse=False, surface="shell")
    # the horns: out from behind the brows and curved up, two gold rings each
    P = [hp(p) for p in ((0.05, 0.024, 0.03), (0.082, 0.03, 0.05), (0.096, 0.024, 0.085), (0.088, 0.012, 0.122))]
    k.add("horn", outward(tube(P, np.array([0.017, 0.0145, 0.0095, 0.0015]) * HS, seg=14)), HORN, "head", fuse=False, mirror=True, surface="shell")
    for i, (q, d, r) in enumerate(((P[1], P[2] - P[0], 0.0148 * HS), ((P[1] + P[2]) / 2 + (0.006, 0.002, -0.004), P[2] - P[1], 0.0128 * HS))):
        k.add(f"hornring{i}", ring_band(q, d, r + 0.0025, 0.0095, thick=0.006, nu=33), GOLD, "head", fuse=False, mirror=True, surface="metal")
    # a small crown of plates over the brow, the middle one a tall lozenge
    def plate(x, y, z, w, h, t=0.012):
        c = hp((x, y, z))
        lean = np.array([x * 1.2, 0.03, 1.0]); lean /= np.linalg.norm(lean)
        side = np.array([lean[2], 0, -lean[0]])
        return hull([c - lean * 0.02 + side * w * 0.4, c - lean * 0.02 - side * w * 0.4] + [c + lean * h * f + side * s * w * g + np.array([0, q * t / 2, 0])
                    for f, g in ((0.0, 0.3), (0.42, 0.5)) for s in (1, -1) for q in (1, -1)] + [c + lean * h])
    for i, (x, h, w) in enumerate(((0.0, 0.092, 0.046), (0.026, 0.055, 0.03), (0.047, 0.046, 0.026))):
        k.add(f"crown{i}", plate(x, 0.012, 0.043 - abs(x) * 0.1, w, h), HORN, "head", fuse=False, mirror=x > 0, surface="shell")
    # spines behind the jaw
    for i, (p, d, L) in enumerate((((0.062, 0.03, 0.0), (0.8, 0.45, 0.35), 0.05), ((0.06, 0.03, -0.03), (0.8, 0.5, -0.1), 0.045))):
        q, d = hp(p), unit(*d)
        k.add(f"spine{i}", outward(blade([q - d * 0.01, q + d * L * 0.5, q + d * L + (0, 0, 0.012)], [0.02, 0.014, 0.002], (0, 1, 0), 0.6)), BODY, "head", fuse=False, mirror=True)


def najarok(src, out):
    k = Kit(src, coat="scales")
    line = e.Line(LINE, RADS, rise=(0.24, 0.36))
    line.tubes(k, BONES, BODY)
    k.add("nape", tube([LINE[-2], LINE[-1], HC + (0, 0.05, -0.02)], [0.062, 0.062, 0.06]), BODY, "head")
    add_hood(k)
    add_head(k)
    paint_hood(k)
    paint_body(k, line)

    # --- the eyes, its own and the hood's: they open, blink and glare together ----------------------------------------------
    CI, CL, CP, CS = srgb(INK), srgb(LILAC), srgb(LILAC_PALE), srgb(SOCKET)
    def hood_eye(u, v):
        c = np.tile(CL, (len(u), 1))
        c[((u - 0.02) / 0.62) ** 2 + ((v - 0.05) / 0.72) ** 2 < 1] = CP
        return c
    def own_eye(u, v):
        c = np.tile(srgb("#D9B8FF"), (len(u), 1))
        c[((u + 0.12) / 0.2) ** 2 + (v / 0.95) ** 2 < 1] = CI
        return c
    top = lambda th: min(1.0, 0.1 / max(math.sin(th) - 0.5 * math.cos(th), 1e-6)) if math.sin(th) - 0.5 * math.cos(th) > 0 else 1.0
    EC, de = hp((0.046, -0.044, 0.02)), unit(0.6, -0.76, 0.16)

    def eyes(state):
        x, z = EYE_AT
        n = np.array([0, -1.0, 0])
        for s in (1, -1):
            c = np.array([s * x, hood_y(np.array([x]), np.array([z]))[0] - THICK / 2, z])
            look = eye_look(state, hood_eye, CS, srgb(LILAC), line=0.13)
            k.decal(c, n, (0.066, 0.043), look if s > 0 else (lambda u, v, f=look: f(-u, v)), eps=0.0055, rings=20, segs=56,
                    outline=polygon([(s * p, q) for p, q in ALMOND]))
            if state in ("Open", "Fierce"):              # the slit, a patch of its own so that its edge is clean
                low = state == "Fierce"
                k.decal(c + (0, 0, -0.009 if low else 0.002), n, (0.0105, 0.02 if low else 0.029), CI, eps=0.0075, rings=6, segs=40)
        look = eye_look(state, own_eye, srgb(BODY), CI, line=0.2)
        k.decal(EC, de, (0.027, 0.0225), look, eps=0.004, rings=20, segs=56, outline=top, mirror=True, mirror_outline=True)

    k.build(voxel=0.0088,
 smooth=4, band=0.008)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    najarok(*args())
