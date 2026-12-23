# Quadripom (No. 2424 of our own, grown from Ambipom) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/quadripom.py -- <the export's Quadripom.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2424-Quadripom.jpg): Ambipom with four tails, each ending in a great
# cream hand of three thick fingers: two raised beside the head, one low and open, one curled over with its fingers
# hanging; a tuft as tall as the body and head together, dark violet, bent like a sickle with two locks parting from its
# back; a cream heart of a face, sly eyes, and a grin of white teeth from cheek to cheek; a cream belly under a ragged
# bib, thin arms with cream hands, cream feet.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, outward, on_ell, tri, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster

FUR, TUFT, TUFT2, TUFT3, CREAM, EARIN = "#9A6CAB", "#573D78", "#432B62", "#6C4E8E", "#F3E4B2", "#EBD6A4"
INK, WHITE, IRIS = "#2A1838", "#FBFAF4", "#3A2450"

H, HR = np.array([0, -0.012, 0.632]), np.array([0.178, 0.16, 0.16])
CAMR = np.array([0.853, 0.522, 0])                     # sideways on both of the game's boards


def add_body(b):
    b.add("head", ell(H, HR), FUR, "head")
    b.add("muzzle", ell(H + (0, -0.062, -0.052), (0.148, 0.104, 0.1)), FUR, "head")
    b.add("neck", ell((0, 0.004, 0.482), (0.066, 0.06, 0.05)), FUR, "body")
    b.add("chest", ell((0, 0.006, 0.42), (0.086, 0.07, 0.07)), FUR, "body")
    b.add("belly", ell((0, 0.004, 0.33), (0.1, 0.088, 0.115)), FUR, "body")
    # short bent legs, set wide
    b.add("thigh", ell((0.068, 0.002, 0.245), (0.056, 0.064, 0.075)), FUR, "leg{s}", mirror=True)
    b.add("leg", tube([(0.075, 0.0, 0.23), (0.104, -0.012, 0.15), (0.112, 0.004, 0.075), (0.114, 0.0, 0.05)], [0.05, 0.04, 0.03, 0.028]), FUR, "leg{s}", mirror=True)
    b.add("foot", ell((0.12, -0.04, 0.026), (0.042, 0.07, 0.027)), CREAM, "leg{s}", mirror=True)
    for i, x in enumerate((-0.026, 0.0, 0.026)):
        b.add(f"toe{i}", ell((0.123 + x, -0.1 + 9 * x * x, 0.02), (0.0165, 0.027, 0.0185), sub=3), CREAM, "leg{s}", mirror=True)
    # big round ears, hollowed by a cream lining
    b.add("ear", ell((0.216, 0.012, 0.628), (0.074, 0.03, 0.09), rot=(0, 0, 24)), FUR, "ear{s}", mirror=True)


def add_arms(b):
    b.add("arm", tube([(0.07, -0.016, 0.45), (0.128, -0.03, 0.405), (0.166, -0.062, 0.345), (0.178, -0.09, 0.305)], [0.031, 0.027, 0.023, 0.021]), FUR, "arm{s}", mirror=True)
    p = np.array([0.18, -0.097, 0.285])
    b.add("hand", ell(p, (0.024, 0.024, 0.026), sub=3), CREAM, "arm{s}", mirror=True)
    for i, (dx, dy) in enumerate(((-0.014, -0.012), (0.004, -0.02), (0.02, -0.006))):
        b.add(f"digit{i}", outward(tube([p + (dx * 0.6, dy * 0.6, -0.012), p + (dx, dy, -0.034), p + (dx * 1.1, dy * 1.1, -0.05)], [0.0115, 0.011, 0.0095], seg=8, per=3)), CREAM, "arm{s}", fuse=False, mirror=True)


# ---- the four tails and their hands ------------------------------------------------------------------------------------
def hand(b, n, c, up, face, fingers, r=0.1):
    """A great hand: a ball of a palm, up away from its wrist, and three fingers as thick as sausages, each a (lean from
    up toward the side in degrees, how far it bends on as it goes)."""
    c = np.array(c, float); up = unit(*up); f = np.array(face, float); f = unit(*(f - up * (f @ up))); s = np.cross(f, up)
    b.add(f"palm{n}", ell(c, (r, r * 0.92, r * 0.98)), CREAM, "tail")
    for i, (a, bend, long) in enumerate(fingers):
        d = lambda q: up * math.cos(math.radians(q)) + s * math.sin(math.radians(q))
        p = c + d(a) * r * 0.72 + f * r * 0.12; q = p + d(a) * r * 0.62; e = q + unit(*(d(a + bend) + f * 0.3)) * r * long
        b.add(f"finger{n}{i}", tube([p, q, (q * 0.4 + e * 0.6) + d(a) * r * 0.1, e], np.array([0.33, 0.315, 0.35, 0.385]) * r), CREAM, "tail")


CAM = (0.52, -0.85, 0.1)
def add_tails(b):
    R = [0.03, 0.0275, 0.0265, 0.0265, 0.0275, 0.03]
    root = np.array([0, 0.066, 0.285])
    for n, P in enumerate(([(0.1, 0.13, 0.245), (0.25, 0.135, 0.262), (0.352, 0.1, 0.375), (0.375, 0.07, 0.52), (0.385, 0.05, 0.665)],
                           [(-0.11, 0.13, 0.245), (-0.27, 0.12, 0.275), (-0.37, 0.09, 0.395), (-0.39, 0.075, 0.54), (-0.4, 0.06, 0.685)],
                           [(-0.09, 0.12, 0.175), (-0.24, 0.12, 0.112), (-0.38, 0.09, 0.128), (-0.46, 0.06, 0.2), (-0.49, 0.05, 0.25)],
                           [(0.1, 0.12, 0.175), (0.27, 0.1, 0.09), (0.43, 0.07, 0.115), (0.515, 0.04, 0.23), (0.49, 0.02, 0.335)])):
        g = np.array([np.sign(P[0][0]) * 0.02, 0, 0.012 if n < 2 else -0.02])
        b.add(f"tail{n}", tube([root + g] + P, R), FUR, "tail")
    hand(b, 0, (0.392, 0.03, 0.745), (0.1, 0, 1), CAM, [(-10, -62, 0.72), (-68, 18, 0.5), (46, -34, 0.42)])
    hand(b, 1, (-0.405, 0.04, 0.765), (-0.05, 0, 1), CAM, [(8, 62, 0.72), (68, 36, 0.55), (-48, 30, 0.45)])
    hand(b, 2, (-0.5, 0.035, 0.33), (-0.25, 0, 1), CAM, [(-6, 60, 0.7), (56, 46, 0.62), (112, 30, 0.42)])
    hand(b, 3, (0.425, -0.005, 0.385), (-0.28, 0, -1), CAM, [(-34, 26, 0.32), (2, 4, 0.36), (38, -26, 0.32)], r=0.096)


# ---- the tuft: a sickle of hair turned broad to both cameras -----------------------------------------------------------
def add_tuft(b):
    o = np.array([0, 0.012, 0.0]); g = unit(0.52, -0.85, 0)
    def lockof(name, pts, wide, tones, off=0.0, deep=0.5, n=26, seg=16):
        L = spline([o + CAMR * s + np.array([0, 0, z]) + g * (off * math.sin(math.pi * min(i / (len(pts) - 1), 1)) ** 0.5) for i, (s, z) in enumerate(pts)], n=n)
        W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(wide)), wide)
        V, F = tube(L, W, seg=seg, per=1)
        j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); q = (V - L[j]) @ g
        V = V - np.outer(q * (1 - deep), g)
        T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(g, T)      # across it, on the board
        u = ((V - L[j]) * S[j]).sum(1) / np.maximum(W[j], 1e-3)
        C = np.tile(srgb(tones[0]), (len(V), 1)); C[u > 0.5] = srgb(tones[1]); C[u < -0.45] = srgb(tones[2])
        b.add(name, outward((V, F)), None, "head", tint=C, fuse=False)
    lockof("sickle", [(0.0, 0.735), (0.045, 0.84), (0.066, 0.94), (0.042, 1.045), (-0.03, 1.125), (-0.125, 1.15)], [0.074, 0.102, 0.108, 0.092, 0.055, 0.002], (TUFT, TUFT3, TUFT2), deep=0.62)
    lockof("lockA", [(0.075, 0.755), (0.142, 0.85), (0.168, 0.95), (0.15, 1.04), (0.118, 1.1)], [0.05, 0.06, 0.05, 0.03, 0.002], (TUFT2, TUFT, TUFT2), off=0.006, deep=0.7)
    lockof("lockB", [(0.055, 0.8), (0.112, 0.92), (0.12, 1.03), (0.082, 1.115), (0.04, 1.165)], [0.045, 0.055, 0.046, 0.026, 0.002], (TUFT, TUFT3, TUFT2), off=-0.012, deep=0.8)
    # strands that part over its broad face, front and back
    for sg in (1, -1):
        for i, (P, w) in enumerate((([(0.035, 0.76), (0.09, 0.85), (0.105, 0.935), (0.085, 1.01)], 0.026), ([(-0.03, 0.755), (0.015, 0.86), (0.03, 0.96), (0.0, 1.05)], 0.024))):
            L = spline([o + CAMR * s + np.array([0, 0, z]) + g * sg * d for (s, z), d in zip(P, (0.046, 0.062, 0.06, 0.044))], n=14)
            V, F = tube(L, np.interp(np.linspace(0, 1, 14), [0, 0.35, 0.8, 1], [w * 0.7, w, w * 0.6, 0.002]), seg=10, per=1)
            j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); V = V - np.outer((V - L[j]) @ g * 0.55, g)
            b.add(f"strand{i}{'fb'[sg < 0]}", outward((V, F)), (TUFT2, TUFT3)[i], "head", fuse=False)


# ---- the face ------------------------------------------------------------------------------------------------------------
def add_face(b, tree):
    front = lambda R: (lambda u, v: (np.array([R * math.sin(u / R), H[1] - R * math.cos(u / R), v]) * 1.0 + np.array([math.sin(u / R), -math.cos(u / R), 0]) * 0.2, np.array([-math.sin(u / R), math.cos(u / R), 0.0])))
    at = caster(tree, front(0.16)); st = dict(fuse=False)
    # the heart of the face, its edge exact
    half = [(0.0, 0.7), (0.03, 0.722), (0.07, 0.732), (0.112, 0.718), (0.14, 0.68), (0.152, 0.625), (0.146, 0.57), (0.118, 0.528), (0.075, 0.505), (0.03, 0.498)]
    O = spline([(x, z, 0) for x, z in half], per=4)[:, :2].tolist()
    b.add("mask", cutout(at, O + [(-x, z) for x, z in O[:0:-1]], 0.003, 0.01, 0.022), CREAM, "head", **st)
    # the grin: a dark line round a band of seven white teeth
    top = lambda u: 0.561 + 1.9 * u * u; low = lambda u: 0.505 + 5.3 * u * u
    W = 0.121; U = np.linspace(-W, W, 23); g = 0.0062
    b.add("lips", cutout(at, [(u, max(top(u), low(u)) + g) for u in U] + [(W + 0.012, top(W) + 0.008)] + [(u, low(u) - g) for u in U[::-1]] + [(-W - 0.012, top(W) + 0.008)], 0.0055, 0.011, 0.018), INK, "head", **st)
    E = np.array([-0.114, -0.086, -0.0535, -0.018, 0.018, 0.0535, 0.086, 0.114])
    for i in range(7):
        a, z = E[i] + 0.0021, E[i + 1] - 0.0021; q = np.linspace(a, z, 4)
        b.add(f"tooth{i}", cutout(at, [(u, top(u) - 0.001) for u in q] + [(u, min(low(u) + 0.001, top(u) - 0.004)) for u in q[::-1]], 0.0085, 0.01, 0.018), WHITE, "head", fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", cutout(at, [(s * 0.012, 0.6), (s * 0.02, 0.605), (s * 0.026, 0.598), (s * 0.019, 0.5925)], 0.0062, 0.01, 0.01), "#5E3C58", "head", **st)
        # the brow's crease, down to the nose
        b.add(f"crease{s}", cutout(at, [(s * 0.031, 0.665), (s * 0.05, 0.679), (s * 0.075, 0.6925), (s * 0.073, 0.6995), (s * 0.046, 0.688), (s * 0.028, 0.673)], 0.0065, 0.01, 0.012), "#6B4478", "head", **st)
        # the ears' cream hollows
        n = np.array([s * 0.36, -0.93, 0.0]); side = np.array([0.93 * s, 0.36, 0]); c = np.array([s * 0.223, 0.012, 0.624])
        ear = caster(tree, lambda u, v, n=unit(*n), side=unit(*side), c=c: (c + side * u + np.array([0, 0, v]) + n * 0.09, -n))
        b.add(f"earin{s}", cutout(ear, [(-0.004 + 0.045 * math.cos(t), 0.061 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)], 0.0025, 0.01, 0.018), EARIN, "ear" + ("R" if s > 0 else "L"), **st)



def add_belly(b, tree):
    ray = lambda u, v: (np.array([math.sin(u / 0.09), -math.cos(u / 0.09), 0]) * 0.13 + np.array([0, 0.004, v]), -np.array([math.sin(u / 0.09), -math.cos(u / 0.09), 0]))
    at = caster(tree, ray)
    half = [(0.0, 0.232), (0.04, 0.238), (0.072, 0.265), (0.084, 0.31), (0.076, 0.365), (0.058, 0.41)]
    O = spline([(x, z, 0) for x, z in half], per=4)[:, :2].tolist()
    bib = [(0.044, 0.418), (0.034, 0.394), (0.02, 0.412), (0.008, 0.382), (-0.006, 0.408), (-0.02, 0.384), (-0.032, 0.41), (-0.044, 0.394), (-0.05, 0.42)]
    b.add("bellymark", cutout(at, O + bib + [(-x, z) for x, z in O[:0:-1]], 0.0055, 0.012, 0.014), CREAM, "body", fuse=False)


EYE = [(-1.0, -0.3), (-0.82, 0.1), (-0.3, 0.46), (0.3, 0.82), (0.82, 0.86), (1.0, 0.4), (0.92, -0.3), (0.5, -0.82), (-0.1, -0.95), (-0.65, -0.78)]


def look(u, v):
    q = np.hypot((u + 0.06) / 0.52, (v + 0.02) / 0.68)
    c = np.tile(srgb(WHITE), (len(u), 1)); c[q < 1] = srgb(IRIS); c[q < 0.62] = srgb("#1C0F2A")
    c[np.hypot((u + 0.22) / 0.17, (v - 0.22) / 0.2) < 1] = 1
    return c


def quadripom(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0085)
    add_arms(b); add_tails(b); add_face(b, tree); add_belly(b, tree); add_tuft(b)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.026)
    E = []
    for s in (1, -1):
        n = unit(0.42 * s, -0.9, 0.08); p = on_ell(H, HR, unit(0.45 * s, -0.88, 0.1))[0]
        E.append((steady(k, p, n, reach=0.003), n))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.042, 0.037), EYE, look, CREAM, INK, rimwide=1.2, line=0.22, lift=0.004))
    k.export(out)


if __name__ == "__main__":
    quadripom(*args())
