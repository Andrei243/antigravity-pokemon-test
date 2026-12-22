# Ossugard (No. 2105 of our own, grown from Marowak) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ossugard.py -- <the export's Ossugard.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2105-Ossugard.jpg): Marowak grown tall and lean and gone half to the
# dead. Its hide is the brown of old earth with the marks of ribs on it, its helmet a long-faced skull with a ram's great
# coiled horns, pale blue fire standing in the sockets; the raised club is a staff of bone as long as it is tall, borne
# over the shoulder from the hand on -X, with a second horned skull at its head; spines run down its back, and the tail
# is sheathed in vertebrae to a point of bare bone.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, lathe, torus, ribbon, srgb, inside, smoothstep, unit, axes, polygon, on_ell, spline, frames, outward, sibling, args

lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

HIDE, HIDE2, HIDE3 = "#5E554A", "#453E36", "#6E6354"
SKULL, SKULL2, BONE, BONE2, HORN, HORN2, CLAW = "#E9E3D3", "#C9C0A9", "#C4B894", "#9A8D6C", "#BCB092", "#857860", "#A3946F"
WRAP, WRAP2, RAG, SOCKET, FIRE, CORE = "#7F8374", "#64685C", "#4E4438", "#1B262C", "#86DCF4", "#E6FCFF"

HC, HR = np.array([0, -0.052, 0.69]), np.array([0.084, 0.092, 0.07])                 # the skull's brain case
FOOT, TOP = np.array([-0.335, -0.235, 0.335]), np.array([0.235, 0.305, 0.775])       # the staff, from its knob to its head
at = lambda t: FOOT + (TOP - FOOT) * t


def talon(k, name, p, d, L, r, colour, bone, drop=0.25, mirror=False):
    p, d = np.array(p, float), unit(*d)
    k.add(name, outward(tube([p - d * L * 0.15, p + d * L * 0.45, p + d * L - (0, 0, L * drop)], [r, r * 0.78, 0.002], seg=9, per=4)), colour, bone, fuse=False, mirror=mirror, surface="shell")


def add_body(k):
    k.add("chest", ell((0, 0.004, 0.452), (0.115, 0.084, 0.098), rot=(8, 0, 0)), HIDE, "body")
    k.add("waist", tube([(0, 0.004, 0.43), (0, 0.008, 0.36), (0, 0.014, 0.285)], [0.088, 0.071, 0.082]), HIDE, "body")
    k.add("hips", ell((0, 0.018, 0.268), (0.094, 0.084, 0.07)), HIDE, "body")
    k.add("neck", tube([(0, 0.016, 0.5), (0, 0.008, 0.585), (0, -0.018, 0.665)], [0.076, 0.061, 0.062]), HIDE, "head")
    # bent legs: a great thigh forward and out, the hock well back, a long clawed foot
    k.add("thigh", tube([(0.062, 0.018, 0.268), (0.102, -0.028, 0.205), (0.124, -0.055, 0.155)], [0.081, 0.071, 0.05]), HIDE, "leg{s}", mirror=True)
    k.add("shin", tube([(0.124, -0.053, 0.16), (0.13, 0.005, 0.112), (0.133, 0.03, 0.074), (0.135, 0.01, 0.034)], [0.05, 0.04, 0.034, 0.036]), HIDE, "leg{s}", mirror=True)
    k.add("foot", ell((0.137, -0.018, 0.024), (0.043, 0.056, 0.024)), HIDE, "leg{s}", mirror=True)
    for i, a in enumerate((-30, 2, 34)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); b = np.array([0.137, -0.04, 0.0205])
        k.add(f"toe{i}", tube([b, b + d * 0.034, b + d * 0.056], [0.0195, 0.019, 0.0175]), HIDE2, "leg{s}", mirror=True)
        talon(k, f"toeclaw{i}", b + d * 0.064, d, 0.038, 0.0145, CLAW, "leg{s}", drop=0.42, mirror=True)
    talon(k, "kneespur", (0.13, -0.09, 0.172), (0.35, -0.75, 0.55), 0.036, 0.015, HIDE3, "leg{s}", drop=0, mirror=True)
    talon(k, "hipspur", (0.152, -0.02, 0.235), (0.9, 0.1, 0.5), 0.034, 0.015, HIDE3, "leg{s}", drop=0, mirror=True)


def fingers(k, tag, bone, P, d, side, curl, L=0.062):
    """A hand's three fingers and thumb with claws, from the palm at P along d, fanned toward side and closing along curl."""
    d, side, curl = unit(*d), unit(*side), unit(*curl)
    for i, (w, bend) in enumerate(((-0.85, 0.75), (-0.28, 0.6), (0.32, 0.6), (0.95, 0.95))):
        b = P + side * w * 0.027 + d * 0.014
        m = b + unit(*(d + side * w * 0.62 + curl * 0.15)) * L * 0.5
        t = m + unit(*(d + side * w * 0.2 + curl * bend)) * L * 0.45
        k.add(f"finger{tag}{i}", outward(tube([b, m, t], [0.0165, 0.0165, 0.0145], seg=10, per=5)), HIDE3, bone, fuse=False)
        talon(k, f"claw{tag}{i}", t, t - m + curl * 0.012, 0.03, 0.0115, CLAW, bone, drop=0)


def wrapping(k, tag, bone, a, b, r0, r1, n, colour2=WRAP2):
    """Strips of old cloth wound round a limb from a to b, each a little askew, with a torn end hanging."""
    a, b = np.array(a, float), np.array(b, float); d = unit(*(b - a)); L = np.linalg.norm(b - a) / n
    rs = np.random.RandomState(len(tag) * 7 + n)
    for i in range(n):
        c = a + (b - a) * (i + 0.5) / n; r = r0 + (r1 - r0) * (i + 0.5) / n
        w = unit(*(d + rs.uniform(-0.16, 0.16, 3)))
        k.add(f"wrap{tag}{i}", lathe(c, w, [(0, -L * 0.62), (r * 0.97, -L * 0.62), (r * 1.07, -L * 0.45), (r * 1.09, L * 0.4), (r * 0.98, L * 0.6), (0, L * 0.6)], seg=20), (WRAP, colour2)[i % 2], bone, fuse=False, surface="cloth")


def add_arms(k):
    # the one on +X let down at its side, the hand hooked before the thigh
    S, E, W = np.array([0.112, 0.006, 0.498]), np.array([0.188, 0.028, 0.405]), np.array([0.223, -0.062, 0.325])
    k.add("shoulderR", ell((0.128, 0.006, 0.497), (0.056, 0.055, 0.053)), HIDE, "armR")
    k.add("armR", tube([S, (S + E) / 2 + (0.012, 0, 0.008), E], [0.05, 0.046, 0.036]), HIDE, "armR")
    k.add("foreR", tube([E, (E + W) / 2, W], [0.037, 0.04, 0.028]), HIDE, "armR")
    P = W + (0.004, -0.026, -0.028)
    k.add("palmR", ell(P, (0.032, 0.032, 0.036)), HIDE, "armR")
    fingers(k, "R", "armR", P, (0.12, -0.35, -1), (0.75, -0.62, 0.1), (-0.5, -0.75, 0.1), L=0.082)
    wrapping(k, "R", "armR", E * 0.42 + W * 0.58, W * 1.02 - E * 0.02, 0.0375, 0.033, 3)
    # the one on -X bent up, closed round the staff
    H = at(0.245)
    S, E = np.array([-0.112, 0.006, 0.498]), np.array([-0.196, 0.02, 0.392])
    k.add("shoulderL", ell((-0.128, 0.006, 0.497), (0.056, 0.055, 0.053)), HIDE, "armL")
    k.add("armL", tube([S, (S + E) / 2 + (-0.012, 0, 0.008), E], [0.05, 0.046, 0.037]), HIDE, "armL")
    W = H + (0.012, 0.03, -0.035)
    k.add("foreL", tube([E, (E + W) / 2 + (-0.006, 0, -0.008), W], [0.037, 0.039, 0.028]), HIDE, "armL")
    k.add("palmL", ell(H + (0.008, 0.012, -0.016), (0.034, 0.034, 0.032)), HIDE, "armL")
    d = unit(*(TOP - FOOT))
    wrapping(k, "L", "armL", E * 0.45 + W * 0.55, W * 0.95 + E * 0.05, 0.0375, 0.033, 3)
    x = unit(*np.cross(d, (0, 0, 1.0)))                                                 # away from the body and forward
    x = x if x[1] < 0 else -x
    z = np.cross(x, d); z = z if z[2] > 0 else -z
    for i, t in enumerate((-0.03, -0.01, 0.011, 0.031)):                                # the fingers over the shaft
        c = H + d * t
        P = [c - z * 0.026 + x * 0.02, c + x * 0.04 + z * 0.002, c + z * 0.036 + x * 0.018, c + z * 0.036 - x * 0.01]
        k.add(f"fingerL{i}", outward(tube(P, [0.0125, 0.0142, 0.0138, 0.0115], seg=10, per=5)), HIDE3, "armL", fuse=False)
        talon(k, f"clawL{i}", P[3], (-x * 0.9 - z * 0.45), 0.026, 0.0105, CLAW, "armL", drop=0)
    for s, bone, E in ((1, "armR", (0.188, 0.028, 0.405)), (-1, "armL", (-0.196, 0.02, 0.392))):
        for i, (d_, L) in enumerate((((0.35 * s, 0.9, 0.25), 0.062), ((0.7 * s, 0.7, -0.35), 0.046), ((0.55 * s, 0.6, 0.75), 0.05))):
            talon(k, f"elbow{s}{i}", np.array(E) + unit(*d_) * 0.028, d_, L, 0.016, BONE2, bone, drop=-0.2)
        talon(k, f"cap{s}", (0.158 * s, 0.0, 0.535), (0.7 * s, 0.15, 0.7), 0.045, 0.019, BONE2, bone, drop=0)


def bony(k, name, L, r, c, rr, bone="body"):
    """A line of bone showing through the hide of an ellipsoid (c, rr): directions L, half its breadth at each r."""
    P = [on_ell(c, rr, d, lift=0.0015)[0] for d in L]
    k.add(name, outward(blade(P, r, on_ell(c, rr, L[len(L) // 2])[1], 0.55)), BONE2, bone, fuse=False, surface="shell")


def add_bones(k):
    c, rr = (0, 0.004, 0.452), (0.117, 0.088, 0.1)
    for s in (1, -1):
        bony(k, f"collar{s}", ((0.05 * s, -0.8, 0.5), (0.35 * s, -0.75, 0.6), (0.7 * s, -0.5, 0.62)), [0.006, 0.0095, 0.006], c, rr)
        for i, (z, a, b) in enumerate(((-0.14, 0.3, 0.86), (-0.42, 0.32, 0.8), (-0.68, 0.4, 0.68))):
            bony(k, f"rib{s}{i}", ((a * s, -0.9, z - 0.04), ((a + b) / 2 * s, -0.7, z), (b * s, -0.32, z + 0.13)), [0.0035, 0.0088, 0.0035], c, rr)
    bony(k, "sternum", ((0, -1, 0.52), (0, -1, 0.3), (0, -1, 0.1), (0, -1, -0.1)), [0.003, 0.0135, 0.0085, 0.003], c, rr)
    bony(k, "sternumarm", ((-0.24, -1, 0.36), (0, -1, 0.26), (0.24, -1, 0.36)), [0.003, 0.0095, 0.003], c, rr)
    wrapping(k, "ankle", "legR", (0.133, 0.03, 0.088), (0.1355, 0.014, 0.042), 0.0385, 0.0395, 2)
    # the spines down the back, and a fan of them on each shoulder blade
    for i, (y, z, dy, dz, L, r) in enumerate(((0.052, 0.655, 1, 0.7, 0.05, 0.0165), (0.068, 0.595, 1, 0.55, 0.06, 0.019), (0.088, 0.53, 1, 0.6, 0.085, 0.024), (0.092, 0.465, 1, 0.4, 0.08, 0.024),
                                              (0.082, 0.4, 1, 0.25, 0.068, 0.022), (0.082, 0.34, 1, 0.3, 0.058, 0.0205), (0.096, 0.285, 1, 0.45, 0.054, 0.02))):
        talon(k, f"spine{i}", (0, y, z), (0, dy, dz), L, r, BONE, "head" if i < 2 else "body", drop=-0.3)
    for s in (1, -1):
        for i, (x, z, d, L) in enumerate(((0.068, 0.52, (0.5, 0.75, 0.9), 0.1), (0.09, 0.48, (0.8, 0.8, 0.45), 0.085), (0.06, 0.458, (0.45, 1, 0.15), 0.066))):
            p = on_ell(c, rr, (x * s / 0.117, 0.8, (z - 0.452) / 0.1))[0]
            talon(k, f"blade{s}{i}", p, (d[0] * s, d[1], d[2]), L, 0.023, BONE, "body", drop=-0.18)


def add_tail(k):
    T = [(0, 0.075, 0.25), (0.022, 0.16, 0.155), (0.085, 0.25, 0.088), (0.175, 0.292, 0.082), (0.245, 0.29, 0.152), (0.262, 0.268, 0.25), (0.252, 0.25, 0.33), (0.268, 0.236, 0.392)]
    R = [0.072, 0.06, 0.05, 0.042, 0.034, 0.027, 0.0225, 0.017]
    k.add("tail", tube(T, R), HIDE2, "tail")
    P = spline(T, per=12); rad = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R)
    D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True)
    up = np.array([0, 0.5, 1.0])
    ups = []
    for d in D:                                                                       # carried along the tail, and leaning to the outside of its curl
        up = up - d * (up @ d); up = up / np.linalg.norm(up); ups.append(up)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s, i = 0.035, 0
    while s < cum[-1] - 0.02:
        j = int(np.searchsorted(cum, s)); p, d, u, r = P[j], D[j], ups[j], rad[j]
        x = np.cross(d, u); w = 0.0115 + r * 0.24
        pts = []
        for a, q in ((-88, 0.5), (-45, 0.95), (0, 1.0), (45, 0.95), (88, 0.5)):            # a saddle over its upper half
            t = math.radians(a); o = u * math.cos(t) + x * math.sin(t)
            for e in (-1, 1):
                pts += [p + d * w * q * e + o * (r + 0.0075), p + d * w * q * e * 0.9 + o * r * 0.86]
        k.add(f"vert{i}", hull(pts, merge=4), BONE, "tail", fuse=False, surface="shell")
        talon(k, f"vertspine{i}", p + u * (r + 0.003), u * 0.8 + d * 0.65, 0.032 + r * 0.5, 0.009 + r * 0.17, BONE, "tail", drop=-0.1)
        s += 2 * w + 0.0135; i += 1
    e, d = np.array(T[-1]), unit(0.5, -0.25, 1)
    k.add("tailtip", outward(tube([e - d * 0.02, e + d * 0.03, e + d * 0.075 + (0.012, 0, 0), e + d * 0.115 + (0.04, 0, -0.004)], [0.021, 0.0165, 0.0105, 0.002], seg=10, per=5)), BONE, "tail", fuse=False, surface="shell")


def ram_horn(k, name, pts, radii, bone, rings, colour=HORN):
    """A ram's horn along its coil, ringed."""
    k.add(name, outward(tube(pts, radii, seg=18, per=7)), colour, bone, fuse=False, surface="shell")
    P = spline(pts, per=16); rad = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(radii)), radii)
    D = np.gradient(P, axis=0)
    for i, t in enumerate(np.linspace(0.12, 0.84, rings)):
        j = int(t * (len(P) - 1))
        k.add(f"{name}ring{i}", torus(P[j], D[j], rad[j] * 0.985, max(rad[j] * 0.115, 0.0026), seg=22, rseg=6), HORN2, bone, fuse=False, surface="shell")


def add_head(k):
    k.add("skull", ell(HC, HR), SKULL, "head", surface="shell")
    S = [HC + p for p in ((0, -0.04, -0.006), (0, -0.105, -0.028), (0, -0.165, -0.058), (0, -0.212, -0.09))]
    k.add("muzzle", tube(S, [0.062, 0.05, 0.037, 0.0245]), SKULL, "head", surface="shell")
    k.add("cheek", ell(HC + (0.052, -0.052, -0.028), (0.034, 0.05, 0.022), rot=(24, 0, -14)), SKULL, "head", mirror=True, surface="shell")
    k.add("browbone", tube([HC + p for p in ((0.022, -0.088, 0.036), (0.052, -0.078, 0.046), (0.078, -0.036, 0.034))], [0.018, 0.021, 0.015]), SKULL, "head", mirror=True, surface="shell")
    # the jaw of dark hide hung open under it, set with teeth of bone
    J = [HC + p for p in ((0, 0.02, -0.062), (0, -0.06, -0.102), (0, -0.125, -0.143), (0, -0.178, -0.17))]
    k.add("jaw", tube(J, [0.054, 0.043, 0.032, 0.022]), HIDE, "head")
    k.add("hinge", ell(HC + (0, 0.012, -0.055), (0.064, 0.056, 0.05)), HIDE, "head")
    for s in (1, -1):
        for i, t in enumerate((0.36, 0.52, 0.68, 0.84)):
            q = spline(S, n=40)[int(t * 39)]; r = np.interp(t, [0, 1 / 3, 2 / 3, 1], [0.062, 0.05, 0.037, 0.0245])
            p = q + np.array([s * r * 0.7, 0, -r * 0.62])
            k.add(f"tooth{s}{i}", hull([p + (0, -0.012, 0.01), p + (0, 0.012, 0.01), p + (s * 0.008, 0, 0.009), p + (-s * 0.006, 0, 0.009), p + (-s * 0.001, -0.001, -0.022 - 0.004 * (i % 2))]), SKULL, "head", fuse=False, surface="shell")
            if i:
                q = spline(J, n=40)[int((t - 0.02) * 39)]; r = np.interp(t, [0, 1 / 3, 2 / 3, 1], [0.054, 0.043, 0.032, 0.022])
                p = q + np.array([s * r * 0.72, 0, r * 0.6])
                k.add(f"lowtooth{s}{i}", hull([p + (0, -0.0105, -0.009), p + (0, 0.0105, -0.009), p + (s * 0.0075, 0, -0.009), p + (-s * 0.0055, 0, -0.009), p + (0, 0, 0.018)]), BONE, "head", fuse=False, surface="shell")
        # the nose's long dark hole at each side of the muzzle's end
        p = S[2] * 0.45 + S[3] * 0.55
        k.decal(p + (0.016 * s, -0.012, 0.02), (0.55 * s, -0.55, 0.62), (0.0095, 0.03), SOCKET, up=(0, -0.55, -0.35), eps=0.0035, outline=polygon([(0, 1), (0.8, 0.3), (0.9, -0.5), (0, -1), (-0.9, -0.5), (-0.6, 0.4)]), rings=8, segs=48)
        ram_horn(k, f"horn{s}", [HC + np.array(p) * (s, 1, 1) for p in ((0.04, 0.012, 0.034), (0.088, 0.04, 0.094), (0.15, 0.096, 0.107), (0.196, 0.132, 0.04), (0.204, 0.116, -0.052), (0.192, 0.05, -0.106), (0.205, -0.018, -0.103), (0.232, -0.066, -0.076))],
                 [0.043, 0.0425, 0.041, 0.0375, 0.0325, 0.025, 0.0155, 0.002], "head", 10)
        for i, (y, z) in enumerate(((0.03, -0.03), (0.045, -0.075))):
            talon(k, f"jowl{s}{i}", HC + (0.052 * s, y, z), (0.9 * s, 0.7, 0.1), 0.036, 0.0145, HIDE3, "head", drop=0)


def fire(k, name, p, up, H, w, bone, face=(0.52, -0.85, 0.17), lean=0.25):
    """Pale blue fire standing in a socket: a waving tongue, a smaller one beside it, and the white of its heart."""
    p, f, up = np.array(p, float), unit(*face), unit(*up)
    s = np.cross(up, f) * (1 if lean > 0 else -1)
    def tongue(tag, o, h, r, wag, colour, reach=1.0):
        L = [o - up * h * 0.06, o + up * h * 0.16 + s * h * 0.03 * wag, o + up * h * 0.42 - s * h * 0.075 * wag, o + up * h * 0.7 + s * h * 0.045 * wag, o + up * h * reach + s * h * 0.17 * wag]
        k.add(name + tag, lick(L, [r * 0.75, r, r * 0.72, r * 0.42, 0.0015], f, 0.45), colour, bone, fuse=False, glow=colour)
    tongue("a", p, H, w * 0.5, 1, FIRE)
    tongue("b", p + s * w * 0.42 - f * 0.005, H * 0.55, w * 0.27, 1.6, FIRE)
    tongue("c", p + f * 0.008, H * 0.52, w * 0.27, 1, CORE)


def add_staff(k):
    d = unit(*(TOP - FOOT))
    b = "armL"
    k.add("shaft", outward(tube([at(-0.0), at(0.06), at(0.5), at(0.94), at(1.0)], [0.031, 0.0225, 0.0205, 0.0225, 0.028], seg=16)), BONE, b, fuse=False, surface="shell")
    x = unit(*np.cross(d, unit(0.52, -0.85, 0.17)))
    for s in (1, -1):
        k.add(f"knob{s}", outward(ell(FOOT + x * 0.029 * s - d * 0.012, (0.036, 0.036, 0.036), sub=3)), BONE, b, fuse=False, surface="shell")
        k.add(f"knobtop{s}", outward(ell(at(0.985) + x * 0.022 * s, (0.029, 0.029, 0.029), sub=3)), BONE, b, fuse=False, surface="shell")
    for j, (t0, n) in enumerate(((0.115, 2), (0.83, 3))):
        for i in range(n):
            c = at(t0 + 0.028 * i)
            k.add(f"rag{j}{i}", lathe(c, d + x * 0.16 * (-1) ** i, [(0, -0.012), (0.026, -0.012), (0.0285, 0), (0.026, 0.012), (0, 0.012)], seg=18), RAG, b, fuse=False, surface="cloth")
            if i < 2:
                L = 0.085 + 0.045 * (i if j else 1 - i)
                p = c + (0, 0, -0.02)
                k.add(f"tatter{j}{i}", ribbon([p, p + (0.004, -0.003, -L * 0.5), p + (-0.004, 0, -L)], [0.017, 0.019, 0.008], thick=0.009, face=(0.52, -0.85, 0.17)), RAG, b, fuse=False, surface="cloth")
    # the skull at its head: laid out facing -Y about nought, then turned to look forward and to +X, its nose down
    a, e = math.radians(28), math.radians(30)
    M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(e), -math.sin(e)], [0, math.sin(e), math.cos(e)]])
    c = TOP + d * 0.042 + (0, 0, 0.012)
    put = lambda shape: outward((np.asarray(shape[0]) @ M.T + c, shape[1]))
    pt = lambda p: c + M @ np.array(p, float)
    k.add("sk", put(ell((0, 0, 0), (0.056, 0.056, 0.05))), SKULL2, b, fuse=False, surface="shell")
    k.add("sknose", put(tube([(0, -0.02, -0.006), (0, -0.068, -0.014), (0, -0.108, -0.022), (0, -0.135, -0.03)], [0.044, 0.034, 0.025, 0.013], seg=14)), SKULL2, b, fuse=False, surface="shell")
    k.add("skjaw", put(tube([(0, 0.0, -0.036), (0, -0.055, -0.052), (0, -0.108, -0.062)], [0.026, 0.018, 0.009], seg=12)), BONE2, b, fuse=False, surface="shell")
    for s in (1, -1):
        k.add(f"skhole{s}", put(ell((0.036 * s, -0.034, 0.01), (0.02, 0.021, 0.018), sub=3)), SOCKET, b, fuse=False)
        k.add(f"sknostril{s}", put(ell((0.012 * s, -0.118, -0.008), (0.0065, 0.016, 0.0075), sub=2)), SOCKET, b, fuse=False)
        ram_horn(k, f"skhorn{s}", [pt((x * s, y, z)) for x, y, z in ((0.028, 0.006, 0.026), (0.06, 0.028, 0.066), (0.102, 0.044, 0.062), (0.122, 0.048, 0.014), (0.112, 0.024, -0.026), (0.112, -0.012, -0.032))],
                 [0.025, 0.0245, 0.0225, 0.019, 0.013, 0.002], b, 6)
        fire(k, f"skfire{s}", pt((0.041 * s, -0.045, 0.008)), (0.1 * s, 0.12, 1), 0.088, 0.034, b, lean=0.2 * s)


ALMOND = [(-1.0, -0.35), (-0.5, 0.16), (0.1, 0.5), (0.72, 0.72), (1.0, 0.25), (0.86, -0.42), (0.35, -0.9), (-0.3, -0.92), (-0.8, -0.7)]


def ember(u, v):
    """Fire looked at end on: white at its heart, blue at its edge."""
    t = smoothstep(0.3, 0.92, np.hypot(u + 0.05, (v + 0.12) / 0.85))[:, None]
    return srgb(CORE) * (1 - t) + srgb(FIRE) * t


def ossugard(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    add_arms(k)
    add_bones(k)
    add_tail(k)
    add_head(k)
    add_staff(k)
    n = unit(0.72, -0.72, 0.16)
    p = on_ell(HC, HR, (0.66, -0.75, -0.02))[0]
    o = polygon(ALMOND)
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        k.decal(p * m, n * m, (0.0475, 0.042), SOCKET, eps=0.0025, outline=polygon([(s * a, b) for a, b in ALMOND][::s]), rings=10, segs=64)
        fire(k, f"fire{s}", (p + n * 0.013 + (0.012, 0.012, 0.036)) * m, np.array([0.22 * s, 0.3, 1]), 0.16, 0.044, "head", lean=0.22 * s)
    k.paint(lambda P: inside(P[:, 1] + 0.052 + 0.5 * np.clip(P[:, 2] - 0.42, 0, 1), 0.012) * inside(np.abs(P[:, 0]) - 0.05, 0.012) * (P[:, 2] > 0.25) * (P[:, 2] < 0.41), HIDE3, on=["waist", "hips", "chest"])
    k.build(voxel=0.0068, smooth=4, band=0.004, wband=0.025)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0022), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0365, 0.0315), ALMOND, ember, SOCKET, FIRE, rimwide=0.12, shut=1.0, lift=0.0035, cut=True))
    k.export(out)


if __name__ == "__main__":
    ossugard(*args())
