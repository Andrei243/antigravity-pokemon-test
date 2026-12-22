# Matriroo (No. 2115 of our own, grown from Kangaskhan) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/matriroo.py -- <the export's Matriroo.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2115-Matriroo.jpg): Kangaskhan grown tall and straight, a tawny
# matriarch with a wrestler's arms. The cap of hard skin has become a mask of bone, down the bridge of its long muzzle
# and up into two horns, over a scowl; its ears stand out level under it; the great arms hang ready at its sides, the
# tail curls up behind; and the child that looks out of the pouch has grown too, and wears a small helmet of bone of
# its own.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, polygon, srgb, inside, smoothstep, unit, axes, on_ell, spline, outward, sibling, args

ki = sibling("kirinine")
lick = ki.lick
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

FUR, FUR2, FUR3, CREAM, CREAM2 = "#BC8C50", "#9A6D41", "#A87A47", "#ECDDB8", "#CDB690"
BONE, BONE2, CRACK, CLAW, NOSE, INK = "#EADBBA", "#CDB890", "#BBA37C", "#A28C76", "#4E3A2E", "#2A1C14"
CHILD, CHILD2 = "#C99A62", "#A87848"

H, HR = np.array([0, -0.062, 0.94]), np.array([0.108, 0.122, 0.1])                    # the mother's head
B, BR = np.array([0, -0.238, 0.572]), np.array([0.084, 0.08, 0.075])                 # the child's


def claw(k, name, p, d, L, r, colour, bone, drop=0.3, mirror=False, flat=0.72):
    p, d = np.array(p, float), unit(*d)
    q = [p - d * r * 0.8, p + d * L * 0.35 + (0, 0, L * 0.04), p + d * L * 0.72 - (0, 0, L * drop * 0.4), p + d * L - (0, 0, L * drop)]
    a = np.cross(d, (0, 0, 1.0))
    k.add(name, lick(q, [r, r * 0.95, r * 0.62, 0.002], a, flat), colour, bone, fuse=False, mirror=mirror, surface="shell")


TAIL = [(0, 0.13, 0.345), (0.03, 0.28, 0.195), (0.105, 0.4, 0.112), (0.215, 0.475, 0.125), (0.3, 0.495, 0.23), (0.335, 0.49, 0.36), (0.335, 0.48, 0.45)]
TAILR = [0.15, 0.125, 0.098, 0.079, 0.061, 0.038, 0.012]


def add_body(k):
    k.add("belly", ell((0, 0.02, 0.45), (0.208, 0.172, 0.2)), FUR, "body")
    k.add("chest", ell((0, 0.005, 0.69), (0.186, 0.138, 0.145)), FUR, "body")
    k.add("breast", ell((0.066, -0.055, 0.695), (0.088, 0.088, 0.085)), FUR, "body", mirror=True)
    k.add("hips", ell((0, 0.05, 0.33), (0.21, 0.178, 0.15)), FUR, "body")
    k.add("trap", ell((0.1, 0.015, 0.805), (0.1, 0.085, 0.07), rot=(0, 24, 0)), FUR, "body", mirror=True)
    k.add("neck", tube([(0, 0.022, 0.76), (0, 0.006, 0.86), (0, -0.03, 0.945)], [0.128, 0.104, 0.094]), FUR, "head")
    L = spline(TAIL, per=8)
    k.add("tail", tube(TAIL, TAILR, seg=26), FUR, "tail")
    # the pouch: a full sack of the belly's cream, its lip a fold
    def sack(V):
        V = V.copy(); V[:, 2] = np.where(V[:, 2] > 0.55, 0.55 + (V[:, 2] - 0.55) * 0.12, V[:, 2])
        return V
    k.add("pouch", ell((0, -0.105, 0.395), (0.168, 0.142, 0.16), deform=sack), CREAM, "body")
    lipat = lambda a: np.array([0.16 * math.sin(a), -0.092 - 0.137 * math.cos(a), 0.492 + 0.022 * math.sin(a) ** 2])
    k.add("lip", tube([lipat(a) for a in np.linspace(-1.35, 1.35, 13)], [0.012] + [0.0165] * 11 + [0.012], seg=12, per=3), CREAM, "body")
    # the cream of its front: two lobes over the breast, narrow at the waist, down between the thighs
    def front(P):
        x, z = np.abs(P[:, 0]), P[:, 2]
        half = np.interp(z, [0.2, 0.28, 0.36, 0.46, 0.58, 0.66, 0.73, 0.765, 0.785], [0.085, 0.125, 0.158, 0.16, 0.128, 0.132, 0.12, 0.092, 0.05])
        notch = z - (0.728 + 0.75 * np.clip(x, 0, 0.065))
        return inside(x - half, 0.0055) * inside(notch, 0.0055) * (P[:, 1] < 0.0)
    k.paint(front, CREAM, on=["belly", "chest", "breast", "hips", "pouch", "lip"])
    k.paint(lambda P: 0.75 * inside(np.abs(P[:, 2] - 0.522 - 0.022 * (P[:, 0] / 0.16) ** 2) - 0.012, 0.01) * inside(np.abs(P[:, 0]) - 0.155, 0.01) * (P[:, 1] < -0.12), CREAM2, on=["belly", "chest"])
    k.paint(lambda P: 0.55 * inside(np.abs(P[:, 2] - 0.617 + 0.3 * np.abs(np.abs(P[:, 0]) - 0.055)) - 0.004, 0.006) * inside(np.abs(np.abs(P[:, 0]) - 0.06) - 0.045, 0.01) * (P[:, 1] < -0.1), CREAM2, on=["belly", "chest", "breast"])
    k.paint(lambda P: 0.6 * smoothstep(0.33, 0.24, P[:, 2]) * (P[:, 1] < 0.05), CREAM2, on=["pouch"])
    # under the tail, cream to its tip
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    hub = np.array([0.14, 0.27, 0.42]); U = L - hub; U -= T * (U * T).sum(1, keepdims=True); U /= np.linalg.norm(U, axis=1, keepdims=True)
    R = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, len(TAILR)), TAILR)
    def under(P):
        i = np.argmin(((P[:, None] - L[None]) ** 2).sum(2), axis=1)
        h = ((P - L[i]) * U[i]).sum(1) / R[i]
        return inside(0.42 - h, 0.05) * (P[:, 1] > 0.17)
    k.paint(under, CREAM, on=["tail"])
    # darker toward the ground and down the throat
    k.paint(lambda P: 0.7 * smoothstep(0.24, 0.09, P[:, 2]) * (P[:, 1] < 0.16), FUR2, on=["thigh", "shin"])
    k.paint(lambda P: 0.75 * inside(np.abs(P[:, 0]) - 0.075, 0.02) * (P[:, 1] < -0.03) * smoothstep(0.795, 0.83, P[:, 2]), FUR2, on=["neck"])


def add_limbs(k):
    k.add("thigh", ell((0.165, -0.004, 0.275), (0.124, 0.152, 0.17), rot=(-8, -6, 0)), FUR, "leg{s}", mirror=True)
    k.add("shin", tube([(0.178, 0.02, 0.2), (0.188, 0.05, 0.125), (0.19, 0.035, 0.066)], [0.1, 0.078, 0.069]), FUR, "leg{s}", mirror=True)
    k.add("foot", ell((0.198, -0.052, 0.05), (0.08, 0.112, 0.05), rot=(0, 0, 8)), FUR, "leg{s}", mirror=True)
    for i, (x, y) in enumerate(((0.145, -0.128), (0.21, -0.148), (0.272, -0.118))):
        d = unit((x - 0.2) * 3.2 + 0.12, -1, 0)
        k.add(f"toe{i}", ell((x, y, 0.036), (0.037, 0.05, 0.036)), FUR, "leg{s}", mirror=True)
        claw(k, f"toeclaw{i}", np.array([x, y, 0.036]) + d * 0.026, d, 0.082, 0.0275, CLAW, "leg{s}", drop=0.34, mirror=True, flat=0.85)
    S, E, W = np.array([0.205, 0.004, 0.772]), np.array([0.292, 0.036, 0.612]), np.array([0.322, -0.072, 0.476])
    k.add("shoulder", ell(S, (0.09, 0.092, 0.098), rot=(0, 18, 0)), FUR, "arm{s}", mirror=True)
    k.add("arm", tube([S, (S + E) / 2 + (0.012, -0.006, 0), E, (E + W) / 2 + (0.008, 0.002, -0.002), W], [0.082, 0.078, 0.071, 0.08, 0.062]), FUR, "arm{s}", mirror=True)
    P = W + (0.0, -0.043, -0.046)
    k.add("paw", ell(P, (0.064, 0.06, 0.06), rot=(30, 0, 0)), FUR, "arm{s}", mirror=True)
    for i, (x, dx) in enumerate(((-0.044, -0.18), (-0.014, -0.02), (0.018, 0.12), (0.046, 0.3))):
        b = P + (x, -0.034 + 6 * x * x, -0.026)
        d = unit(dx, -0.62, -0.72)
        k.add(f"finger{i}", ell(b, (0.0235, 0.03, 0.029)), FUR, "arm{s}", mirror=True)
        claw(k, f"claw{i}", b + d * 0.018, d, 0.074, 0.0225, CLAW, "arm{s}", drop=0.3, mirror=True)
    # hair stands off the elbows, the shoulders and the nape in short points
    for i, (p, d, L, r) in enumerate((((0.335, 0.075, 0.665), (0.5, 0.45, 1.0), 0.085, 0.027), ((0.34, 0.078, 0.61), (0.6, 0.6, 0.75), 0.085, 0.027), ((0.345, 0.06, 0.555), (0.7, 0.6, 0.5), 0.07, 0.024),
                                      ((0.262, 0.03, 0.835), (0.9, 0.2, -0.6), 0.075, 0.03), ((0.288, 0.01, 0.785), (0.7, 0.15, -1.0), 0.07, 0.027), ((0.19, 0.03, 0.862), (1.0, 0.25, -0.35), 0.07, 0.028))):
        d = unit(*d); p = np.array(p) - d * 0.032
        k.add(f"tuft{i}", lick([p, p + d * L * 0.4, p + d * L * 0.75, p + d * (L + 0.012) + (0.004, 0.004, 0.006)], [r * 0.9, r, r * 0.6, 0.002], unit(0.7, -0.5, 0.5), 0.6), FUR3 if i % 2 else FUR, "arm{s}", fuse=False, mirror=True)
    for i, (x, y, z) in enumerate(((0.074, 0.062, 0.915), (0.088, 0.066, 0.865), (0.02, 0.1, 0.9), (0.045, 0.106, 0.85))):
        d = unit(x * 5, 0.62, -0.62); p = np.array([x, y, z]) - d * 0.03
        k.add(f"nape{i}", lick([p, p + d * 0.04, p + d * 0.07, p + d * 0.1 + (0, 0.004, 0.004)], [0.026, 0.0275, 0.017, 0.002], unit(x * 4, 0.7, 0.7), 0.6), FUR3 if i % 2 else FUR, "head", fuse=False, mirror=True)
    # the breast's fur overlaps the cream in a point
    for i, (x, z, a) in enumerate(((0.0, 0.772, 0.0), (0.04, 0.792, 0.35), (0.082, 0.806, 0.55))):
        d = unit(a * 0.35, -0.22, -1); p = np.array([x, -0.112 + 2.2 * x * x + 0.35 * (z - 0.772), z])
        k.add(f"bib{i}", lick([p - d * 0.02, p + d * 0.02, p + d * 0.042, p + d * 0.066], [0.022, 0.025, 0.016, 0.002], unit(a, -1, 0.3), 0.5), FUR, "body", fuse=False, mirror=i > 0)


JAWLINE = [(-0.312, 0.886), (-0.295, 0.879), (-0.268, 0.882), (-0.24, 0.874), (-0.21, 0.877), (-0.18, 0.875), (-0.155, 0.88), (-0.135, 0.886)]


def add_head(k):
    k.add("head", ell(H, HR), FUR, "head")
    k.add("cheek", ell(H + (0.05, -0.05, -0.036), (0.066, 0.08, 0.06)), FUR, "head", mirror=True)
    k.add("muzzle", tube([H + (0, -0.08, -0.012), H + (0, -0.165, -0.026), H + (0, -0.225, -0.038)], [0.082, 0.064, 0.05]), FUR, "head")
    k.add("jaw", tube([H + (0, -0.05, -0.07), H + (0, -0.14, -0.074), H + (0, -0.208, -0.072)], [0.066, 0.05, 0.038]), FUR, "head")
    z = lambda y: np.interp(y, [p[0] for p in JAWLINE], [p[1] for p in JAWLINE])
    k.paint(lambda P: inside(P[:, 2] - z(P[:, 1]) + 0.001, 0.003) * inside(P[:, 1] + 0.112 + 0.35 * (P[:, 2] - 0.87), 0.004) * (P[:, 2] > 0.8), BONE, on=["head", "cheek", "muzzle", "jaw"])
    k.add("nose", outward(ell(H + (0, -0.268, -0.018), (0.034, 0.024, 0.023), sub=3)), NOSE, "head", fuse=False, surface="skin")


def add_child(k):
    k.add("childbody", ell((0, -0.182, 0.5), (0.078, 0.06, 0.062)), CHILD, "baby")
    k.add("childhead", ell(B, BR), CHILD, "baby")
    k.add("childmuzzle", tube([B + (0, -0.05, -0.014), B + (0, -0.106, -0.024)], [0.044, 0.03]), CHILD, "baby")
    k.paint(lambda P: inside(np.linalg.norm((np.abs(P) * (1, 0, 0) + P * (0, 1, 1) - (B + (0.066, -0.05, -0.036))) / (0.03, 0.045, 0.026), axis=1) - 1, 0.12), BONE, on=["child"])
    k.add("childnose", outward(ell(B + (0, -0.135, -0.014), (0.0165, 0.012, 0.0125), sub=3)), NOSE, "baby", fuse=False, surface="skin")
    for s in (1, -1):
        k.add(f"smile{s}", outward(tube([B + p for p in ((0.002 * s, -0.139, -0.031), (0.02 * s, -0.1265, -0.041), (0.038 * s, -0.097, -0.038), (0.048 * s, -0.078, -0.028))], [0.003, 0.0038, 0.0036, 0.002], seg=7, per=4)), INK, "baby", fuse=False)
    # its paws over the lip
    k.add("childpaw", ell((0.074, -0.226, 0.511), (0.027, 0.03, 0.022)), CHILD, "baby", mirror=True)
    for i, x in enumerate((-0.016, 0.0, 0.016)):
        claw(k, f"childclaw{i}", (0.074 + x, -0.247, 0.507), (x * 8, -0.75, -0.75), 0.026, 0.0088, CLAW, "baby", drop=0.35, mirror=True, flat=0.9)


def ear(k, tag, bone, c, d, n, L, w, tones):
    """An ear like a long leaf along d, bone-bright above and hollow before."""
    c, d = np.array(c, float), unit(*d); n = np.array(n, float); n = unit(*(n - d * (n @ d))); up = np.cross(n, d); up = up if up[2] > 0 else -up
    line = lambda o, s: [c + n * o + d * L * t * s + up * L * 0.05 * math.sin(math.pi * t) + np.array([0, 0, L * 0.05 * t * t]) for t in (0, 0.25, 0.55, 0.82, 1.0)]
    for nm, o, s, q, col in (("", 0.0, 1.0, 1.0, tones[0]), ("in", 0.3 * w, 0.84, 0.66, tones[1]), ("back", -0.21 * w, 0.92, 0.86, tones[2])):
        k.add(tag + nm, lick(line(o, s), [w * 0.62 * q, w * q, w * 0.92 * q, w * 0.5 * q, 0.002], n, 0.4 if nm == "" else 0.36), col, bone, fuse=False, mirror=True)


def add_mask(k):
    """The mother's mask of bone and the child's helmet: one piece apart from the body, so its edge stands clean."""
    def cap(V):                                                                        # a dome that ends in a brim a little under its middle
        V = V.copy(); V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.16, V[:, 2])
        V[:, 2] -= 0.2 * np.clip(V[:, 1], 0, 1) ** 2 * np.clip(1 - V[:, 2], 0, 1)
        return V
    c = H + (0, 0.004, 0.034)
    k.add("skull", ell(c, (0.122, 0.134, 0.088), deform=cap), BONE, "head")
    k.add("brow", tube([H + (0.034, -0.152, 0.02), H + (0.068, -0.118, 0.034), H + (0.106, -0.068, 0.05), H + (0.121, -0.004, 0.044)], [0.02, 0.0265, 0.026, 0.019]), BONE, "head", mirror=True)
    k.add("bridge", tube([H + (0, -0.085, 0.052), H + (0, -0.15, 0.036), H + (0, -0.21, 0.013), H + (0, -0.247, -0.004)], [0.056, 0.047, 0.041, 0.028]), BONE, "head")
    k.add("knob", ell(H + (0, -0.19, 0.036), (0.034, 0.045, 0.026)), BONE, "head")
    # two horns that leave the crown apart and sweep up and back, broad at the root
    P = [H + p for p in ((0.052, -0.01, 0.085), (0.071, 0.028, 0.136), (0.084, 0.082, 0.174), (0.088, 0.142, 0.196))]
    k.add("horn", ki.lick(P, [0.054, 0.046, 0.029, 0.006], unit(1, -0.25, -0.1), 0.72), BONE, "head", mirror=True)
    k.add("saddle", ell(H + (0, 0.02, 0.098), (0.062, 0.066, 0.034)), BONE, "head")
    k.paint(lambda P: 0.5 * smoothstep(1.02, 1.1, P[:, 2]), BONE2, on=["horn"])
    # the child's
    k.add("childskull", ell(B + (0, 0.002, 0.026), (0.093, 0.09, 0.063), deform=cap), BONE, "baby")
    k.add("childbridge", tube([B + (0, -0.05, 0.036), B + (0, -0.092, 0.018), B + (0, -0.122, 0.001)], [0.034, 0.0275, 0.0165]), BONE, "baby")
    k.add("childbrow", tube([B + (0.02, -0.086, 0.016), B + (0.055, -0.07, 0.025), B + (0.084, -0.028, 0.025)], [0.011, 0.0145, 0.011]), BONE, "baby", mirror=True)
    tree = ki.surface_of(k, 0.0074, 3)
    def crack(nm, L, r, bone, mirror=False):
        q = []
        for p in spline(L, n=11):
            a, n, _, _ = tree.find_nearest(Vector(p)); q.append(np.array(a) + np.array(n) * r * 0.25)
        k.add(nm, outward(tube(q, [0.0012] + [r * 0.85] * 9 + [0.0012], seg=7, per=2)), CRACK, bone, fuse=False, mirror=mirror)
    crack("seam0", [H + p for p in ((0.03, -0.17, 0.07), (0.05, -0.12, 0.09), (0.04, -0.07, 0.12), (0.06, -0.03, 0.13))], 0.0036, "head", True)
    crack("seam1", [H + p for p in ((0.04, -0.07, 0.12), (0.08, -0.06, 0.1), (0.1, -0.02, 0.1), (0.13, 0.02, 0.08))], 0.0034, "head", True)
    crack("seam2", [H + p for p in ((0.0, -0.13, 0.09), (0.008, -0.09, 0.12), (-0.006, -0.05, 0.14), (0.0, 0.0, 0.15))], 0.0034, "head")
    crack("cseam0", [B + p for p in ((0.0, -0.09, 0.06), (0.03, -0.06, 0.08), (0.034, -0.01, 0.1), (0.024, 0.05, 0.09))], 0.0032, "baby", True)
    crack("cseam1", [B + p for p in ((0.034, -0.015, 0.1), (0.07, -0.02, 0.07), (0.1, 0.0, 0.04))], 0.0032, "baby", True)
    ear(k, "ear", "head", H + (0.088, 0.035, 0.03), (1, 0.42, 0.13), (0.1, -0.8, -0.62), 0.185, 0.05, (BONE, "#7A5434", FUR3))
    ear(k, "childear", "baby", B + (0.058, 0.02, 0.042), (0.72, 0.3, 0.72), (0.2, -1, 0.0), 0.09, 0.032, (CHILD, "#8A6140", CHILD2))


# ---- the eyes --------------------------------------------------------------------------------------------------------
SCOWL = [(-1.0, -0.62), (-0.55, 0.0), (0.05, 0.42), (0.62, 0.74), (1.02, 0.72), (0.98, 0.05), (0.6, -0.6), (0.0, -0.88), (-0.6, -0.9)]
ROUND = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]


def eye(u, v):
    c = np.tile(srgb("#F6F0E4"), (len(u), 1))
    c[np.hypot((u - 0.04) / 0.54, (v + 0.08) / 0.72) < 1] = srgb("#9A5F2C")
    c[np.hypot((u - 0.02) / 0.3, (v + 0.08) / 0.48) < 1] = srgb(INK)
    c[np.hypot((u - 0.18) / 0.17, (v - 0.16) / 0.2) < 1] = (1, 1, 1)
    return c


def childeye(u, v):
    c = np.tile(srgb(INK), (len(u), 1))
    c[np.hypot(u / 0.72, (v + 0.3) / 0.5) < 1] = srgb("#6B4424")
    c[np.hypot(u / 0.4, (v + 0.05) / 0.5) < 1] = srgb(INK)
    c[np.hypot((u - 0.28) / 0.28, (v - 0.36) / 0.27) < 1] = (1, 1, 1)
    return c


def matriroo(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_limbs(k)
    add_head(k)
    add_child(k)
    tree = ki.surface_of(k, 0.0098, 4)
    ki.inlay(k, tree, "mouth", spline([(*p, 0) for p in JAWLINE], n=24)[:, :2], np.interp(np.linspace(0, 1, 24), [0, 0.1, 0.8, 1], [0.0022, 0.0034, 0.0034, 0.0012]), INK, "head", thick=0.007)
    k.build(voxel=0.0098, smooth=4, band=0.006, wband=0.03)
    n = unit(0.74, -0.66, 0.06)
    p = H + np.array([0.09, -0.091, -0.001])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.003), n * (s, 1, 1)) for s in (1, -1)]
    m = unit(0.62, -0.78, 0.02)
    q = on_ell(B, BR, (0.6, -0.78, -0.02))[0]
    C = [(steady(k, q * (s, 1, 1), m * (s, 1, 1), reach=0.003), m * (s, 1, 1)) for s in (1, -1)]
    add_mask(k)
    k.build(voxel=0.0074, smooth=3, band=0.006, wband=0.02, name="Mask")
    def lay(state):
        lay_eyes(k, state, E, (0.041, 0.032), SCOWL, eye, FUR, INK, rimwide=1.18, shut=1.0, line=0.2)
        lay_eyes(k, state, C, (0.0235, 0.0275), ROUND, childeye, CHILD, INK, rimwide=1.0, shut=1.0, line=0.2)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    matriroo(*args())
