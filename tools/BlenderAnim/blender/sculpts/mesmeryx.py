# Mesmeryx (No. 2097 of our own, grown from Hypno) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mesmeryx.py -- <the export's Mesmeryx.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2097-Mesmeryx.jpg): Hypno drawn out tall and lean and gone half into
# the night. Its yellow has paled, its fore-arms, flanks and back are the dark of ink; the droop of its nose is a long
# tapir's snout, its ears are tufted, and the white collar has grown into a mane of great curling locks as high as its
# whole trunk that stands up behind the head. Its eyes are open now, blank and lilac, with a crooked mark of light behind
# them. The one pendulum has become three coins that circle its raised hand on a ring of chain. A long tail with a dark
# plume swings out to its right.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, loop, torus, srgb, inside, smoothstep, tri, unit, axes, polygon, eye_look, on_ell, spline, outward, sibling, args

lick = sibling("kirinine").lick
steady = sibling("tripluma").steady

YELLOW, YELLOW2, INKY, INKY2, MAUVE = "#E8DB90", "#CDBE74", "#302D49", "#3E3A5E", "#8C6C96"
WHITE, WHITE2, WHITE3, INNER, TIP = "#F5F3F8", "#E4DEEC", "#CEC5DD", "#A98B94", "#B8979A"
CLAW, COIN, COIN2, CHAIN, MARK, RIM = "#1F1D30", "#4C4756", "#958DA6", "#80669F", "#B98AEA", "#3B2459"

H, HR = np.array([0, -0.088, 0.915]), np.array([0.087, 0.098, 0.08])                  # the head


def add_body(k):
    k.add("chest", ell((0, 0.0, 0.638), (0.112, 0.08, 0.105)), YELLOW, "body")
    k.add("waist", tube([(0, 0.0, 0.62), (0, 0.004, 0.545), (0, 0.008, 0.46)], [0.088, 0.071, 0.08]), YELLOW, "body")
    k.add("hips", ell((0, 0.01, 0.452), (0.103, 0.08, 0.07)), YELLOW, "body")
    k.add("neck", tube([(0, 0.005, 0.7), (0, -0.01, 0.8), (0, -0.05, 0.89)], [0.075, 0.058, 0.058]), YELLOW, "head")
    # the legs, long and bent: the knee forward and out, the hock back, on long clawed feet
    k.add("thigh", tube([(0.064, 0.005, 0.435), (0.098, -0.035, 0.345), (0.113, -0.055, 0.275)], [0.075, 0.064, 0.046]), YELLOW, "leg{s}", mirror=True)
    k.add("shin", tube([(0.113, -0.052, 0.285), (0.118, 0.0, 0.205), (0.12, 0.036, 0.14), (0.123, 0.012, 0.06), (0.125, -0.012, 0.032)], [0.047, 0.037, 0.032, 0.029, 0.031]), YELLOW, "leg{s}", mirror=True)
    k.add("foot", ell((0.128, -0.04, 0.027), (0.042, 0.058, 0.026)), YELLOW, "leg{s}", mirror=True)
    for i, a in enumerate((-34, 4, 42)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        b = np.array([0.128, -0.058, 0.024]) + d * 0.012; t = b + d * (0.078 if i == 1 else 0.066) + (0, 0, -0.005)
        k.add(f"toe{i}", tube([b, (b + t) / 2 + (0, 0, 0.004), t], [0.023, 0.0185, 0.0175]), YELLOW, "leg{s}", mirror=True)
        k.add(f"toeclaw{i}", outward(tube([t + d * 0.006, t + d * 0.024 + (0, 0, 0.001), t + d * 0.042 + (0, 0, -0.014)], [0.0155, 0.0115, 0.002], seg=10, per=4)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def hand(k, tag, bone, P, d, up, spread_, curls, L, r):
    """A long dark hand at P: fingers along d fanned toward up, each bent by its curl, and a claw at each end."""
    d, up = unit(*d), np.array(up, float); up = unit(*(up - d * (up @ d))); n = np.cross(d, up)
    k.add(f"palm{tag}", ell(P, (0.033, 0.033, 0.036)), INKY, bone)
    for i, (a, c) in enumerate(zip(spread_, curls)):
        q = math.radians(a)
        e = d * math.cos(q) + up * math.sin(q)
        b = P + e * 0.02
        m = b + e * L * 0.5
        f = unit(*(e + n * c))
        t = m + f * L * 0.5
        k.add(f"finger{tag}{i}", tube([b, m, t], [r * 1.1, r, r * 0.85]), INKY, bone)
        g = unit(*(f + n * c * 0.8))
        k.add(f"claw{tag}{i}", outward(tube([t + f * 0.004, t + g * 0.022, t + g * 0.042 + n * c * 0.008], [r * 0.88, r * 0.62, 0.0015], seg=8, per=4)), CLAW, bone, fuse=False, surface="shell")


def add_arms(k):
    # the right one raised at its side with the coins, below the chin; the left let down
    R = [(0.108, 0.0, 0.672), (0.172, 0.018, 0.605), (0.208, 0.005, 0.54), (0.246, -0.075, 0.585), (0.268, -0.135, 0.648)]
    Lh = [(-0.108, 0.0, 0.672), (-0.168, 0.02, 0.605), (-0.2, 0.02, 0.525), (-0.23, -0.025, 0.458), (-0.246, -0.065, 0.407)]
    for tag, P, bone in (("R", R, "armR"), ("L", Lh, "armL")):
        k.add(f"arm{tag}", tube(P[:3], [0.05, 0.039, 0.036]), YELLOW, bone)
        k.add(f"fore{tag}", tube([np.array(P[2]) * 0.8 + np.array(P[3]) * 0.2, P[3], P[4]], [0.0355, 0.032, 0.026]), INKY, bone)
        # the dark climbs past the elbow in points, and a tuft stands off it
        e = np.array(P[2]); u = unit(*(np.array(P[1]) - e)); s = 1 if tag == "R" else -1
        for i, a in enumerate((0, 1.25, 2.5, 3.75, 5.0)):
            x, y = axes(u)
            o = x * math.cos(a) + y * math.sin(a)
            k.add(f"point{tag}{i}", lick([e + o * 0.031 - u * 0.02, e + o * 0.036 + u * 0.015, e + o * 0.036 + u * 0.045, e + o * 0.036 + u * (0.066 + 0.014 * (i % 2))], [0.016, 0.019, 0.012, 0.002], o, 0.4), INKY if i % 3 else MAUVE, bone, fuse=False)
        for i, (dx, dy, dz, L) in enumerate(((0.45, 0.75, -0.35, 0.075), (0.3, 0.9, 0.2, 0.065), (0.7, 0.45, -0.7, 0.06))):
            f = unit(dx * s, dy, dz)
            k.add(f"tuft{tag}{i}", lick([e - f * 0.005, e + f * L * 0.45, e + f * L * 0.8 + (0, 0, 0.006), e + f * L * 1.05 + (0, 0, 0.018)], [0.024, 0.021, 0.012, 0.002], (0.6 * s, -0.5, 0.6), 0.6), INKY, bone, fuse=False)
    hand(k, "R", "armR", np.array([0.276, -0.155, 0.673]), (0.15, -0.35, 1), (-0.75, -0.55, 0), (-46, -12, 20, 62), (0.35, 0.5, 0.6, 0.35), 0.095, 0.0152)
    hand(k, "L", "armL", np.array([-0.25, -0.082, 0.384]), (-0.14, -0.45, -1), (-0.85, -0.5, 0.1), (-44, -12, 18, 54), (-0.3, -0.35, -0.3, -0.15), 0.1, 0.0152)


def add_coins(k):
    """Three coins on a ring of chain that hangs in the air round the raised hand, its face to whoever looks at it."""
    c, n, R = np.array([0.292, -0.185, 0.692]), unit(0.62, -0.72, 0.42), 0.142
    a, b = axes(n)
    b = b if b[2] > 0 else -b
    at = lambda q: c + R * (a * math.cos(q) * 1.0 + b * math.sin(q))
    m = 60
    k.add("chain", loop([at(q) for q in np.linspace(0, 2 * math.pi, m, endpoint=False)], [0.0118 if i % 2 else 0.0066 for i in range(m)], seg=8, per=2), CHAIN, "armR", fuse=False, surface="metal")
    face = unit(0.5, -0.85, 0.22)
    for i, q in enumerate(np.radians((62, 182, 302))):
        p, f = at(q), unit(*(face + (0.22 * (i - 1), 0, 0.12 * (1 - i))))
        r, h = 0.05, 0.0105
        p = p + f * 0.014                                                 # before the chain, which runs behind it
        k.add(f"coin{i}", lathe(p, f, [(0, -h), (r * 0.93, -h), (r, -h * 0.5), (r, h * 0.5), (r * 0.93, h), (r * 0.78, h), (r * 0.74, h * 0.55), (0, h * 0.55)], seg=28), COIN, "armR", fuse=False, surface="metal")
        x, y = axes(f)
        for s in (1, -1):                                                 # a raised rim, and a sign worn smooth: a half moon and a star's four points
            k.add(f"coinrim{i}{s}", torus(p + f * h * 0.8 * s, f, r * 0.87, 0.0048, seg=28, rseg=6), COIN2, "armR", fuse=False, surface="metal")
            o = p + f * h * 0.75 * s
            moon = [o + (x * math.cos(t) + y * math.sin(t)) * r * 0.45 for t in np.radians(np.linspace(20, 250, 7))]
            k.add(f"coinmoon{i}{s}", outward(tube(moon, [0.002, 0.005, 0.0068, 0.0075, 0.0068, 0.005, 0.002], seg=8, per=3)), COIN2, "armR", fuse=False, surface="metal")
            k.add(f"coindot{i}{s}", outward(ell(o + (x * 0.12 - y * 0.1) * r, (0.0085, 0.0085, 0.0085), sub=2)), COIN2, "armR", fuse=False, surface="metal")


def big_lock(k, name, p, d, L, w, nrm, colour, bone, curl=0.16, side=0.0):
    """A great lock of the mane: broad, laid along d, its point curling up off the mass."""
    p, d, n = np.array(p, float), unit(*d), np.array(nrm, float)
    n = unit(*(n - d * (n @ d))); s = np.cross(n, d)
    P = [p - d * L * 0.25 - n * w * 0.3, p + d * L * 0.15 + n * w * 0.12, p + d * L * 0.48 + n * w * 0.2 + s * L * side, p + d * L * 0.78 + n * L * curl * 0.4 + s * L * side * 1.3, p + d * L + n * L * curl + s * L * side]
    k.add(name, lick(P, [w * 0.7, w, w * 0.98, w * 0.58, 0.003], n, 0.5), colour, bone, fuse=False)


MC, MR = np.array([0, 0.085, 0.91]), np.array([0.172, 0.12, 0.185])                   # the mane that stands behind the head
CC, CR = np.array([0, -0.005, 0.725]), np.array([0.158, 0.125, 0.085])                # the collar


def add_mane(k):
    k.add("mane", ell(MC, MR, rot=(-8, 0, 0)), WHITE, "head")
    k.add("collar", ell(CC, CR), WHITE, "body")
    k.add("bib", ell((0, -0.072, 0.678), (0.082, 0.05, 0.075)), WHITE, "body")
    # over the back: rows of locks that point up and out, the lowest down
    n = 0
    ROWS = [(-0.82, 5, 0.17, 0.05, -1), (-0.45, 7, 0.17, 0.056, 0.25), (-0.05, 8, 0.19, 0.06, 1), (0.36, 7, 0.2, 0.06, 1), (0.74, 5, 0.18, 0.056, 1)]
    for r, (z, count, L, w, way) in enumerate(ROWS):
        for i in range(count):
            a = math.radians(-118 + 236 * i / (count - 1)) if r < 4 else math.radians(-75 + 150 * i / (count - 1))
            q = math.sqrt(1 - z * z)
            d = np.array([math.sin(a) * q, math.cos(a) * q, z])
            p, nr = on_ell(MC, MR, d)
            t = np.array([math.sin(a) * 0.55, math.cos(a) * 0.35, 1.0 * way]) if way > 0 else np.array([math.sin(a) * 0.4, 0.25, -1.0])
            t = t - nr * (t @ nr) * 0.85
            big_lock(k, f"mane{n}", p, t, L * (1 + 0.1 * ((n * 5) % 3 - 1)), w, nr, (WHITE, WHITE2, WHITE, WHITE3)[n % 4] if r else WHITE2, "head", curl=0.2, side=0.05 * (1 if a > 0 else -1))
            n += 1
    # over the brow, between the ears and outside them
    for i, (x, z, d, L, w, c) in enumerate(((0.0, 1.0, (0.12, 0.1, 1), 0.17, 0.05, WHITE2), (0.055, 0.985, (0.3, 0.1, 1), 0.2, 0.05, WHITE), (-0.055, 0.985, (-0.3, 0.1, 1), 0.2, 0.05, WHITE), (0.105, 0.98, (0.5, 0.1, 1), 0.18, 0.048, WHITE2), (-0.105, 0.98, (-0.5, 0.1, 1), 0.18, 0.048, WHITE2))):
        big_lock(k, f"crownlock{i}", (x, -0.012 + 0.02 * (i % 2), z), d, L, w, (0, -1, 0.3), c, "head", curl=-0.08, side=0.05)
    # beside the face: longer ones that sweep out and up from the shoulders
    for i, (x, y, z, d, L, w, c) in enumerate(((0.125, -0.045, 0.79, (0.75, -0.1, 0.75), 0.2, 0.05, WHITE), (0.135, 0.0, 0.85, (0.62, 0.05, 1), 0.23, 0.054, WHITE2), (0.115, 0.01, 0.95, (0.45, 0.1, 1), 0.2, 0.048, WHITE),
                                               (0.13, -0.045, 0.735, (0.95, -0.1, 0.25), 0.155, 0.046, WHITE2), (0.115, -0.065, 0.69, (0.8, -0.15, -0.55), 0.13, 0.042, WHITE))):
        for s in (1, -1):
            big_lock(k, f"wing{i}{s}", (x * s, y, z), (d[0] * s, d[1], d[2]), L, w, (0.35 * s, -1, 0.1), c, "head" if z > 0.76 else "body", curl=0.05, side=0.1 * s)
    # the collar's fall over the breast, to a point
    for i, (x, z, L, dx, c) in enumerate(((0.05, 0.765, 0.13, 0.25, WHITE), (-0.05, 0.765, 0.13, -0.25, WHITE), (0.09, 0.735, 0.13, 0.35, WHITE2), (-0.09, 0.735, 0.13, -0.35, WHITE2), (0.0, 0.75, 0.13, 0.0, WHITE), (0.034, 0.705, 0.125, -0.05, WHITE2), (-0.034, 0.705, 0.125, 0.05, WHITE), (0.0, 0.675, 0.13, 0.0, WHITE))):
        y = -0.005 - 0.118 * math.sqrt(1 - (x / 0.16) ** 2) - (0.004 if z < 0.74 else -0.006)
        big_lock(k, f"fall{i}", (x, y, z), (dx, -0.06 if z > 0.7 else 0.12, -1), L, 0.041, (x * 4, -1, 0.0), c, "body", curl=0.1, side=0.06 * (-1) ** i)
    # and behind, over the shoulder blades
    for i, (x, L) in enumerate(((0.0, 0.17), (0.06, 0.15), (-0.06, 0.15), (0.11, 0.12), (-0.11, 0.12))):
        big_lock(k, f"nape{i}", (x, 0.115 - abs(x) * 0.35, 0.73), (x * 1.2, 0.05, -1), L, 0.046, (x * 3, 1, 0), WHITE if i % 2 else WHITE2, "body", curl=0.1)


def add_head(k):
    k.add("head", ell(H, HR), YELLOW, "head")
    S = [H + p for p in ((0, -0.045, -0.004), (0, -0.108, -0.022), (0, -0.162, -0.062), (0, -0.19, -0.106))]
    k.add("snout", tube(S, [0.07, 0.056, 0.0425, 0.034]), YELLOW, "head")
    k.add("jaw", tube([H + (0, -0.02, -0.045), H + (0, -0.09, -0.07), H + (0, -0.135, -0.098)], [0.052, 0.037, 0.02]), YELLOW, "head")
    k.paint(lambda P: inside(np.linalg.norm(P - S[3] - (0, -0.012, -0.012), axis=1) - 0.041, 0.008), TIP, on=["snout"])
    for s in (1, -1):
        k.add(f"nostril{s}", outward(ell(S[3] + (0.017 * s, -0.029, 0.003), (0.006, 0.006, 0.009), rot=(0, 25 * s, 0), sub=2)), RIM, "head", fuse=False)
        # the thin smile, back along the cheek
        k.add(f"smile{s}", outward(tube([H + (x * s, y, z) for x, y, z in ((0.026, -0.158, -0.112), (0.042, -0.118, -0.077), (0.055, -0.075, -0.062), (0.068, -0.045, -0.044))], [0.003, 0.0048, 0.0048, 0.002], seg=7, per=4)), RIM, "head", fuse=False)
        # the crooked light behind the eye
        L = [on_ell(H, HR, d, lift=0.001)[0] for d in ((0.94 * s, -0.14, 0.2), (0.93 * s, -0.04, 0.4), (0.98 * s, 0.05, 0.22), (0.9 * s, 0.17, 0.42), (0.9 * s, 0.26, 0.56))]
        k.add(f"mark{s}", outward(tube(L, [0.004, 0.0068, 0.0065, 0.0062, 0.002], seg=8, per=4)), MARK, "head", fuse=False)
        # the dark tuft behind the jaw
        for i, (p, d, L) in enumerate((((0.078 * s, -0.045, 0.892), (0.5 * s, 0.6, -0.25), 0.075), ((0.074 * s, -0.045, 0.865), (0.45 * s, 0.5, -0.75), 0.07))):
            p, d = np.array(p), unit(*d)
            k.add(f"jowl{s}{i}", lick([p, p + d * L * 0.4, p + d * L * 0.75, p + d * L], [0.018, 0.022, 0.014, 0.002], (s, -0.6, 0), 0.6), INKY, "head", fuse=False)
    # the ears: tall leaves, mauve within, running out in dark tufts
    E = [np.array(p) for p in ((0.045, -0.052, 0.965), (0.063, -0.036, 1.022), (0.078, -0.022, 1.075), (0.09, -0.012, 1.118))]
    ax = (0.3, -1, 0.15)
    k.add("ear", lick(E, [0.029, 0.0365, 0.03, 0.017], ax, 0.42), YELLOW, "ear{s}", fuse=False, mirror=True)
    f = unit(*ax)
    k.add("earin", lick([p + f * 0.0125 for p in E[:3]] + [E[3] + f * 0.006], [0.011, 0.0195, 0.0155, 0.004], ax, 0.25), INNER, "ear{s}", fuse=False, mirror=True)
    for i, (dx, dy, L, w) in enumerate(((0.12, 0.1, 0.095, 0.021), (0.62, 0.3, 0.06, 0.016), (-0.42, 0.25, 0.055, 0.015))):
        d = unit(0.2 + dx, dy, 1); b = E[2] * 0.35 + E[3] * 0.65
        k.add(f"eartuft{i}", lick([b - d * 0.02, b + d * L * 0.35, b + d * L * 0.72, b + d * L + (0.006, 0, 0)], [w, w * 1.05, w * 0.65, 0.002], ax, 0.7), INKY, "ear{s}", fuse=False, mirror=True)


def add_tail(k):
    T = [(0, 0.055, 0.452), (0.03, 0.135, 0.355), (0.085, 0.235, 0.262), (0.165, 0.325, 0.232), (0.232, 0.382, 0.3), (0.236, 0.392, 0.395), (0.225, 0.395, 0.475)]
    k.add("tail", tube(T, [0.044, 0.033, 0.026, 0.0225, 0.021, 0.0195, 0.018]), YELLOW, "tail")
    L = spline(T, n=80)
    def upper(P):                                                             # dark along its upper side as far as the bend
        d = P[:, None, :] - L[None]
        j = np.argmin((d ** 2).sum(2), axis=1)
        q = d[np.arange(len(P)), j]
        return np.where(j < 9, 1.0, inside(-(q[:, 2] + 0.55 * q[:, 1]) + 0.003 + 0.02 * smoothstep(34, 52, j), 0.004)) * (j < 52)
    k.paint(upper, INKY, on=["tail"])
    k.paint(lambda P: inside(np.linalg.norm(P - (0.012, 0.1, 0.42), axis=1) - 0.062, 0.006) * (P[:, 2] > 0.375), INKY, on=["tail", "hips", "waist"])
    e = np.array(T[-1])
    face = (0.52, -0.85, 0.17)
    for i, (dx, dz, w, c, lift) in enumerate(((0.55, 1, 0.19, INKY, 0), (0.95, 0.62, 0.15, INKY2, 0.01), (0.1, 1, 0.14, INKY2, -0.01), (1.0, 0.22, 0.105, INKY, 0.0), (-0.3, 0.85, 0.09, INKY, 0.008))):
        d = unit(dx * 0.85, dx * 0.5, dz); b = e - d * 0.02 + np.array(face) * lift
        s = np.cross(d, unit(*face)); s = s if s[0] > 0 else -s
        k.add(f"plume{i}", lick([b, b + d * w * 0.35 - s * w * 0.03, b + d * w * 0.7 + s * w * 0.02, b + d * w * 0.92 + s * w * 0.1, b + d * w + s * w * 0.2], [0.021, 0.037, 0.03, 0.015, 0.002], face, 0.6), c, "tail", fuse=False)


def paint_night(k):
    """The dark of its back, that comes round the flanks and down the thighs in points."""
    def back(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        a = np.degrees(np.arctan2(x, -(y - 0.005)))
        edge = np.interp(z, [0.36, 0.42, 0.5, 0.55, 0.6, 0.7], [104, 62, 74, 92, 80, 112]) + 11 * tri(z * 15 + 0.2)
        return inside((edge - a) * 0.0014, 0.0035) * (z > 0.37)
    k.paint(back, INKY, on=["chest", "waist", "hips", "thigh"])
    def flank(P):                                                             # the points down the outside of each thigh
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        low = 0.335 + 0.045 * np.abs(tri(y * 13 + 0.15))
        return inside(low - z, 0.004) * inside(0.098 + 0.12 * np.clip(0.42 - z, 0, 0.1) - x, 0.005) * (z < 0.47)
    k.paint(flank, INKY, on=["thigh", "hips"])
    for y0, z0 in ((-0.02, 0.4), (0.012, 0.455)):
        k.paint(lambda P, y0=y0, z0=z0: inside(np.abs((P[:, 1] - y0) * 0.75 + (P[:, 2] - z0) * 0.35) - 0.006 * np.clip(1 - np.abs(P[:, 2] - z0) / 0.034, 0, 1), 0.0025) * (np.abs(P[:, 2] - z0) < 0.034) * (np.abs(P[:, 0]) > 0.09), MAUVE, on=["thigh", "hips"])


ALMOND = [(-1.0, -0.62), (-0.55, -0.02), (-0.05, 0.36), (0.45, 0.62), (1.0, 0.86), (0.86, 0.1), (0.48, -0.48), (0.0, -0.8), (-0.55, -0.88)]


def eye(u, v):
    """Blank and lit from within: white at its heart, violet toward its edge, a ghost of a pupil."""
    c = np.tile(srgb("#FBF2FF"), (len(u), 1))
    c[np.hypot(u / 0.98, (v + 0.06) / 0.76) > 0.8] = srgb("#C08BF0")
    c[np.hypot((u + 0.06) / 0.25, (v + 0.08) / 0.34) < 1] = srgb("#8A4FD0")
    return c


def mesmeryx(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_arms(k)
    add_mane(k)
    add_head(k)
    add_tail(k)
    add_coins(k)
    paint_night(k)
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.004 * np.clip(1 - np.abs(P[:, 2] - 0.53) / 0.06, 0, 1), 0.002) * (P[:, 1] < -0.03) * (np.abs(P[:, 2] - 0.53) < 0.06), YELLOW2, on=["waist", "chest", "hips"])
    k.build(voxel=0.0085, smooth=4, band=0.006, wband=0.026)          # narrow: the hand let down hangs close by the thigh, and must not drag it along

    de = unit(0.72, -0.68, 0.14)
    E = on_ell(H, HR, (0.69, -0.7, 0.17))[0]
    E = [steady(k, E * (s, 1, 1), de * (s, 1, 1)) for s in (1, -1)]
    CR_, CY = srgb(RIM), srgb(YELLOW)
    def eyes(state):
        shown = state in ("Open", "Fierce")
        for s, p in zip((1, -1), E):
            o = polygon([(s * u, v) for u, v in (ALMOND if s > 0 else ALMOND[::-1])])
            if shown:
                k.decal(p, de * (s, 1, 1), (0.0475, 0.0385), CR_, eps=0.0035, rings=8, segs=56, outline=o)
            look = eye_look(state, eye, CY, CR_, line=0.18)
            k.decal(p, de * (s, 1, 1), (0.0385, 0.0295) if shown else (0.041, 0.032), look if s > 0 else (lambda u, v, f=look: f(-u, v)), eps=0.0055, rings=24, segs=64, outline=o if shown else None)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    mesmeryx(*args())
