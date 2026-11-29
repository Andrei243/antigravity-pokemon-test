# Gigantamax Orbeetle sculpted from nothing on the skeleton and clips of the game's own export of the form
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/orbeetlegmax.py -- <Orbeetle-Gmax.glb> <out.glb>
#
# Orbeetle's colours, face and way of making its eyes (sibling("orbeetle"), which builds under __main__); the body is
# another altogether, as the two pictures draw it: a flying saucer. The masses largest first: a broad red disc as
# wide as the whole, its rim a rolled lip of brighter red, tilted so that its front edge rises and its underside
# faces the front camera; on it a dark red dome over the back half, a target of cyan rings on a navy disc high on its
# back; under it a dark floor with six cups of yellow light ringed in orange, a blob of cyan light at the middle and
# cyan lines running out between the cups; and Orbeetle itself perched on the rim at the front, its dark head, white
# mask, cyan eyes, horn and gold feelers looking out, its thin dark arms gripping the rim and its two gold-clawed
# pods hanging over the edge. The red clouds trail over the dome behind it. The skeleton is one bone (body), which
# carries everything.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, lathe, torus, ribbon, srgb, inside, unit, eye_look, polygon, axes, args,
                       sibling, on_ell, max_cloud, MAX_RED)

ob = sibling("orbeetle")
RED, DARK, MASK, CYAN, RING, GOLD, MOUTH = ob.RED, ob.DARK, ob.MASK, ob.CYAN, ob.RING, ob.GOLD, ob.MOUTH
LIP, DOMEC, FLOOR, NAVY = "#EE4A3E", "#8A1828", "#4A2830", "#2A2C62"
DISC, DOMEDEEP = "#A41E30", "#5C0E1C"       # the pictures' crimson: the disc's top, the dome darker toward its middle
LIGHT, AMBER, CYANGLOW = "#FFD84E", "#E8902C", "#74E8EE"

C = np.array([0.0, 0.0, 0.215])           # the disc's middle
TILT = 26.0                               # its front edge raised, degrees
RD = 0.43                                 # its radius
BONE = "body"


def tilt(p):
    """A point of the saucer's own frame (its plane z = 0, front -Y) into the model's: front edge raised by TILT."""
    p = np.atleast_2d(np.asarray(p, float))
    a = math.radians(TILT)
    y = p[:, 1] * math.cos(a) + p[:, 2] * math.sin(a)
    z = -p[:, 1] * math.sin(a) + p[:, 2] * math.cos(a)
    return np.stack([p[:, 0], y, z], axis=1) + C


def tdir(d):
    return tilt(d)[0] - C


def shape_tilted(shape):
    V, F = shape
    return tilt(V), F


UP = tdir((0, 0, 1))


def saucer(k):
    """The disc, its lip, the dark floor under it, the six cups of light, the cyan blob and lines."""
    disc = lathe((0, 0, 0), (0, 0, 1), [(0, -0.028), (0.3, -0.034), (0.39, -0.024), (RD, -0.004), (RD, 0.012),
                                         (0.38, 0.034), (0.2, 0.046), (0, 0.05)], seg=72)
    k.add("disc", shape_tilted(disc), DISC, BONE, fuse=False, surface="shell")
    k.add("lip", shape_tilted(torus((0, 0, 0.004), (0, 0, 1), RD - 0.008, 0.022, seg=72)), LIP, BONE, fuse=False,
          surface="shell")
    floor = lathe((0, 0, 0), (0, 0, 1), [(0, -0.046), (0.35, -0.044), (0.37, -0.03), (0, -0.03)], seg=72)
    k.add("floor", shape_tilted(floor), FLOOR, BONE, fuse=False, surface="shell")
    for i in range(6):
        a = math.radians(30 + 60 * i)
        p = np.array([0.235 * math.cos(a), 0.235 * math.sin(a), 0.0])
        cup = lathe(p, (0, 0, 1), [(0, -0.052), (0.068, -0.052), (0.074, -0.046), (0, -0.046)], seg=36)
        k.add(f"cup{i}", shape_tilted(cup), LIGHT, BONE, fuse=False, glow=LIGHT, surface="shell")
        k.add(f"cupring{i}", shape_tilted(torus(p + (0, 0, -0.05), (0, 0, 1), 0.074, 0.011, seg=36, rseg=8)), AMBER,
              BONE, fuse=False, surface="shell")
        k.add(f"cupin{i}", shape_tilted(torus(p + (0, 0, -0.053), (0, 0, 1), 0.04, 0.008, seg=32, rseg=8)), AMBER,
              BONE, fuse=False, surface="shell")
        # a cyan line out between this cup and the next, from the blob to the floor's edge
        b = math.radians(60 * i)
        q0 = np.array([0.13 * math.cos(b), 0.13 * math.sin(b), -0.05])
        q1 = np.array([0.34 * math.cos(b), 0.34 * math.sin(b), -0.05])
        k.add(f"line{i}", shape_tilted(ribbon([q0, (q0 + q1) / 2, q1], 0.016, thick=0.008, face=(0, 0, -1))),
              CYANGLOW, BONE, fuse=False, glow=CYANGLOW, surface="shell")
    k.add("blob", shape_tilted(ell((0, 0.01, -0.05), (0.13, 0.1, 0.03), deform=lambda V: V * (1 + 0.12 * np.sin(
        3 * np.arctan2(V[:, 1], V[:, 0])))[:, None])), CYANGLOW, BONE, fuse=False, glow=CYANGLOW, surface="shell")


DOME_C = np.array([0.0, 0.07, 0.02])      # in the saucer's frame
DOME_R = np.array([0.27, 0.26, 0.17])


def dome(k):
    """The dark red dome over the disc's back half (fused: the body the eyes' patches lie on is this and the head)."""
    half = lambda V: V * np.where(V[:, 2:] < 0, np.array([1, 1, 0.12]), 1)
    k.add("dome", shape_tilted(ell(DOME_C, DOME_R, deform=half, sub=5)), DOMEC, BONE, surface="shell")
    # darker toward its middle: by the distance from the dome's own upright axis
    mid = tilt(DOME_C)[0]
    def deep(P):
        q = P - mid
        rho = np.linalg.norm(q - np.outer(q @ UP, UP), axis=1)
        return 0.85 * np.clip(1 - rho / DOME_R[0], 0, 1) ** 0.7
    k.paint(deep, DOMEDEEP, on=["dome"])


def target(k):
    """The target high on the dome's back: a navy disc with two cyan rings and a cyan middle."""
    d = unit(0, 0.62, 0.78)
    p, n = on_ell(DOME_C, DOME_R, d)
    P, N = tilt(p)[0], tdir(n)
    nv, cy = srgb(NAVY), srgb(CYAN)
    def look(u, v):
        r = np.hypot(u, v)
        c = np.tile(nv, (len(u), 1))
        for lo, hi in ((0.0, 0.18), (0.36, 0.52), (0.7, 0.86)):
            c[(r >= lo) & (r < hi)] = cy
        return c
    k.decal(P, N, (0.1, 0.1), look, up=tdir((0, 1, 0)), eps=0.002, rings=18, segs=64)


# --- Orbeetle on the rim: its own frame (front -Y, up +Z) turned FACE degrees to +X, scaled and set on the rim -------
FACE = 32.0
SCALE = 0.8
HEAD = np.array([0.0, 0.0, 0.0])
HR = np.array([0.097, 0.084, 0.086]) * SCALE


def seat():
    """Where Orbeetle's head sits: on the disc's top by the rim, at FACE degrees round from the front."""
    a = math.radians(FACE)
    return tilt((0.33 * math.sin(a), -0.33 * math.cos(a), 0.13))[0]


def place(p):
    """A point of Orbeetle's own frame (its head's middle at nought) into the model's."""
    p = np.atleast_2d(np.asarray(p, float)) * SCALE
    a = math.radians(FACE)
    x = p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a)
    y = p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)
    return np.stack([x, y, p[:, 2]], axis=1) + seat()


def pdir(d):
    a = math.radians(FACE)
    d = np.asarray(d, float)
    return np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), d[2]])


def spike(k, name, root, d, length, w, color, t=None):
    """A solid point (a horn, a feeler, a claw) in Orbeetle's frame: a kite-sectioned hull from its root along d."""
    root = np.array(root, float); d = unit(*d)
    a, b = axes(d)
    t = w * 0.7 if t is None else t
    pts = [root - d * w * 0.4 + a * w / 2, root - d * w * 0.4 - a * w / 2, root - d * w * 0.4 + b * t / 2,
           root - d * w * 0.4 - b * t / 2, root + d * length * 0.35 + a * w * 0.38,
           root + d * length * 0.35 - a * w * 0.38, root + d * length]
    k.add(name, hull(place(pts)), color, BONE, fuse=False)


def beetle(k):
    """Orbeetle's head and thorax (fused), its horn, feelers, arms gripping the rim and the two pods over the edge."""
    k.add("head", (place(ell(HEAD, HR / SCALE)[0]), ell(HEAD, HR / SCALE)[1]), DARK, BONE)
    th = ell((0, 0.085, -0.06), (0.06, 0.07, 0.05))
    k.add("thorax", (place(th[0]), th[1]), DARK, BONE)
    r = np.array([0, -0.05, 0.055])
    k.add("horn", hull(place([r + (-0.032, 0, -0.01), r + (0.032, 0, -0.01), r + (0, 0.035, -0.01),
                              r + (0, -0.012, -0.02), r + (0, -0.03, 0.125), r + (0, -0.012, 0.125)])), DARK, BONE,
          fuse=False)
    for s in (1, -1):
        root = np.array([0.07 * s, -0.055, -0.015])
        spike(k, "feeler" + ("R" if s > 0 else "L"), root, (0.84 * s, 0.25, 0.48), 0.19, 0.034, GOLD, t=0.024)
        spike(k, "stroke" + ("R" if s > 0 else "L"), root, (-0.6 * s, -0.12, 0.8), 0.08, 0.026, GOLD, t=0.018)
        # a thin dark arm down to the rim and three claws gripping it
        sh, el, hand = (np.array([0.06 * s, 0.06, -0.07]), np.array([0.15 * s, 0.0, -0.06]),
                        np.array([0.17 * s, -0.06, -0.12]))
        k.add("arm" + ("R" if s > 0 else "L"), (place(tube([sh, el, hand], [0.022, 0.021, 0.019])[0]),
                                                 tube([sh, el, hand], [0.022, 0.021, 0.019])[1]), DARK, BONE, fuse=False)
        for j, d in enumerate(((0.5 * s, -0.5, -1), (-0.2 * s, -0.7, -1), (0.1 * s, 0.3, -1))):
            spike(k, f"claw{'R' if s > 0 else 'L'}{j}", hand + (0, 0, -0.01), d, 0.05, 0.022, DARK)
        # a pod hanging over the rim's edge with its red band and gold claw
        top, low = np.array([0.05 * s, -0.08, -0.08]), np.array([0.07 * s, -0.16, -0.19])
        w = 0.045
        k.add("pod" + ("R" if s > 0 else "L"), hull(place([top + (w * s, 0, 0.02), top + (-w * s, 0, 0.02),
                                                           top + (0, -w, 0), top + (0, w, 0),
                                                           low + (w * 0.8 * s, 0, 0), low + (-w * 0.6 * s, 0, 0),
                                                           low + (0, -w * 0.8, 0), low + (0, w * 0.6, 0.0)])),
              DARK, BONE, fuse=False)
        b = low + (0, 0, 0.035)
        k.add("band" + ("R" if s > 0 else "L"), hull(place([b + (w * 0.86 * s, 0, 0.02), b + (-w * 0.68 * s, 0, 0.02),
                                                            b + (0, -w * 0.86, 0.02), b + (0, w * 0.68, 0.02),
                                                            b + (w * 0.82 * s, 0, -0.018), b + (-w * 0.64 * s, 0, -0.018),
                                                            b + (0, -w * 0.82, -0.018), b + (0, w * 0.64, -0.018)])),
              RED, BONE, fuse=False)
        spike(k, "podclaw" + ("R" if s > 0 else "L"), low + (0, 0, 0.01), (-0.3 * s, -0.4, -1), 0.09, 0.04, GOLD,
              t=0.03)
    # the white mask, its top cut down to the horn, and a small red mouth
    for d, half, col, eps, outline in (((0, -1, 0.05), (0.074, 0.05), MASK, 0.002,
                                        polygon([(-1.1, -0.85), (1.1, -0.85), (1.1, 0.75), (0.3, 1.0), (0, 0.55),
                                                 (-0.3, 1.0), (-1.1, 0.75)])),
                                       ((0, -1, -0.62), (0.016, 0.014), MOUTH, 0.004, polygon([(-1, 0.8), (1, 0.8), (0, -1)]))):
        p, n = on_ell(HEAD, HR / SCALE, d)
        k.decal(place(p)[0], pdir(n), (half[0] * SCALE, half[1] * SCALE), srgb(col), eps=eps, rings=16, segs=64,
                outline=outline)


def eyes(k, state):
    look = eye_look(state, ob.eye_open, srgb(MASK), srgb(RING), line=0.17)
    for s in (1, -1):
        d = np.array(ob.EYE_D) * (s, 1, 1)
        p, n = on_ell(HEAD, HR / SCALE, d)
        half = (ob.EYE_HALF[0] * SCALE * 1.1, ob.EYE_HALF[1] * SCALE * 1.1)
        if s > 0:
            k.decal(place(p)[0], pdir(n), half, look, eps=0.004, rings=20, segs=56, outline=ob.cut)
        else:
            k.decal(place(p)[0], pdir(n), half, (lambda f: lambda u, v: f(-u, v))(look), eps=0.004, rings=20, segs=56,
                    outline=lambda th: ob.cut(math.pi - th))


def clouds(k):
    """Two wisps trailing over the dome behind Orbeetle, clear of its face and under the dome's top."""
    for i, pts in enumerate(([(0.17, -0.02, 0.22), (0.21, 0.06, 0.23), (0.22, 0.14, 0.215), (0.18, 0.2, 0.2)],
                             [(-0.13, 0.04, 0.22), (-0.19, 0.1, 0.23), (-0.21, 0.18, 0.21), (-0.16, 0.23, 0.19)])):
        k.add(f"cloud{i}", shape_tilted(max_cloud(pts, 0.022)), MAX_RED, BONE, fuse=False, glow=MAX_RED)


def orbeetlegmax(src, dst):
    k = Kit(src, coat="shell")
    saucer(k)
    dome(k)
    target(k)
    beetle(k)
    clouds(k)
    k.build(voxel=0.005, smooth=4, band=0.004, wband=0.05)
    k.eye_states(lambda s: eyes(k, s))
    k.export(dst)


if __name__ == "__main__":
    orbeetlegmax(*args())
