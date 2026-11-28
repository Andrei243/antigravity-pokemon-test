# Mascaron sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mascaron.py -- <the export's Mascaron.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10229-Mascaron.jpg) and brief (CP-dex-4b-towns-more.md,
# "229. Mascaron: a winter mask"): Mascuta grown into the masked dancer of the winter customs. Its mask is Mascuta's
# made long and narrow (the same red face, white bands, outline and chips, a small white nose, an open dark mouth),
# its eyeholes only darkness with no glint, two great ram's horns curling up, out and down from its crown, their tips
# flicking out. A thick cream sheepskin cloak hangs from a hood round the mask and from high shoulders to the
# ground, wide as a bell, shaggy in layered locks with a ragged hem; it is open down the front on a dark, woody body
# under the mask, its front hem lifted over the legs with a fleece apron hanging between them. A cord across the
# opening carries three bells, and more bells, brass and silver, hang round the hem. Wooden legs with a knee band,
# each foot three wooden toes with dark claws.
# Grown from Mascuta through sibling("mascuta"): its puck, painted face, eyeholes, mouth, nose and locks.
#
# Skeleton: root, body (0, 0, 0.6), head (0, -0.08, 0.92), legL (-0.12, 0, 0.25), legR (0.12, 0, 0.25). The mask,
# hood and horns on head; the cloak, the woody body, the apron, the cord and the bells on body; each leg on its own.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, args, sibling, lathe, hull, ring_band, smoothstep

mc = sibling("mascuta")

WOOD, WOOD_DK, WOOD_LT = mc.WOOD, mc.WOOD_DK, mc.WOOD_LT
FLEECE, FLEECE_SH = "#EEE5D0", "#CFC2A6"
BODY, BODY_LT = "#454A38", "#5E6449"
HORN, HORN_DK = "#8E7656", "#6E5A40"
BRASS, SILVER, BELL_IN = "#B8923A", "#A6A6AE", "#2A2420"
CORD = "#5A3E28"
CLAW = "#3A2A1C"

MASK = dict(c=(0, -0.17, 0.91), r=(0.162, 0.064, 0.285))
FACE = dict(eye_u=0.5, eye_w=0.15, eye_r=(0.3, 0.26), nose_w=-0.2, mouth_w=-0.52, bold=1.15)
EYE_HALF = (0.05, 0.076)
MOUTH_HALF = (0.054, 0.024)

# The cloak, a bell: from its hem (lifted in front over the legs) to the shoulders
Z1, DOME = 0.98, 0.1
SHIFT = 0.05            # its middle stands this far behind the body's joint, under the mask
YS = 0.78               # its depth against its width


def cloak_r(t):
    return 0.33 + 0.15 * (1 - t) ** 1.5


def hem_z(phi):
    dl = np.angle(np.exp(1j * (phi + np.pi / 2)))      # the angle from straight ahead
    return 0.04 + 0.26 * np.exp(-(dl / 0.75) ** 2), dl


def cloak_shape(V):
    """The unit sphere made the cloak: a flat hem, a bell to the shoulders, a dome, a groove down its front."""
    z = V[:, 2]
    rho = np.sqrt(np.clip(1 - z * z, 0, None))
    phi = np.arctan2(V[:, 1], V[:, 0])
    z0, dl = hem_z(phi)
    lo, hi = -0.72, 0.6
    t = np.clip((z - lo) / (hi - lo), 0, 1)
    s = np.ones_like(z)
    h = z0 + t * (Z1 - z0)
    below = z < lo
    s[below] = rho[below] / math.sqrt(1 - lo * lo)
    h[below] = z0[below]
    above = z > hi
    s[above] = rho[above] / math.sqrt(1 - hi * hi)
    h[above] = Z1 + (z[above] - hi) / (1 - hi) * DOME
    R = cloak_r(t)
    w = 0.28 + 0.42 * (1 - t)
    g = np.exp(-(dl / w) ** 4)
    D = 0.4 * (1 - smoothstep(0.86, 0.97, t)) * (z <= hi)
    f = R * s * (1 - D * g)
    return np.stack([np.cos(phi) * f, np.sin(phi) * f * YS + SHIFT, h], 1)


def cloak_at(phi, z):
    """A point on the cloak's outer side (no groove) at an angle and height: where its locks and bells go."""
    z0, _ = hem_z(np.array([phi]))
    t = float(np.clip((z - z0[0]) / (Z1 - z0[0]), 0, 1))
    R = cloak_r(t)
    return np.array([math.cos(phi) * R, math.sin(phi) * R * YS + SHIFT, z])


def groove(P):
    """1 inside the cloak's front opening, down to its lifted hem."""
    phi = np.arctan2(P[:, 1] - SHIFT, P[:, 0])
    z0, dl = hem_z(phi)
    t = np.clip((P[:, 2] - z0) / (Z1 - z0), 0, 1)
    w = 0.28 + 0.42 * (1 - t)
    rad = np.hypot(P[:, 0], (P[:, 1] - SHIFT) / YS)
    inner = rad < cloak_r(t) * (1 - 0.4 * (1 - smoothstep(0.86, 0.97, t))) + 0.035
    return inside(np.abs(dl) - w * 0.82, 0.03) * inner * inside(P[:, 2] - 0.86, 0.02)


def bell(k, name, top, size, col, bone="body"):
    """A little bell: a turned body flaring to a lip, its dark mouth, a knob on its crown."""
    top = np.array(top, float); s = size
    k.add(name, lathe(top, (0, 0, -1), [(0, 0), (0.018 * s, 0.002 * s), (0.024 * s, 0.015 * s), (0.026 * s, 0.035 * s),
                                        (0.035 * s, 0.056 * s), (0.032 * s, 0.062 * s), (0, 0.06 * s)], seg=20),
          col, bone, fuse=False, surface="metal")
    k.add(name + "mouth", lathe(top + [0, 0, -0.0625 * s], (0, 0, -1), [(0, 0), (0.026 * s, 0), (0.026 * s, 0.002 * s),
                                                                     (0, 0.002 * s)], seg=20),
          BELL_IN, bone, fuse=False, surface="metal")
    k.add(name + "knob", ell(top + [0, 0, 0.004 * s], (0.009 * s, 0.009 * s, 0.009 * s), sub=2), col, bone, fuse=False,
          surface="metal")


def board(k):
    """The board check over every mesh of the model (the head's and the cloak's)."""
    import bpy
    V = np.vstack([np.array([v.co[:] for v in o.data.vertices]) for o in bpy.data.objects
                   if o.type == "MESH" and not o.name.startswith("eyes.")])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f"
          % (0.853 * w + 0.522 * l, np.ptp(proj), 1.3 * max(h, 0.85 * max(w, l))))


def mascaron(src, dest):
    k = Kit(src, coat="fur")
    c, r = MASK["c"], MASK["r"]

    # The mask on its head, a fleece hood round it, the ram's horns
    k.add("mask", ell(c, r, deform=mc.puck(), sub=5), WOOD, "head", surface="shell")
    mc.nose(k, MASK, FACE, (0.022, 0.02, 0.034), "head")
    k.add("hood", ell((0, -0.02, 1.0), (0.19, 0.15, 0.2)), FLEECE, "head", surface="fur")
    for i in range(9):
        th = math.radians(-100 + 200 * i / 8)
        d = (math.sin(th) * 0.9, 0.35, math.cos(th))
        root = np.array([0, -0.02, 1.0]) + unit(*d) * np.array([0.16, 0.12, 0.17])
        mc.lock(k, f"hoodlock{i}", root, d, 0.09, 0.06, 0.03, FLEECE, "head", droop=0.6)
    for s in (1, -1):
        pts = [(s * 0.095, -0.08, 1.1), (s * 0.15, -0.06, 1.21), (s * 0.22, -0.03, 1.29), (s * 0.31, 0.0, 1.31),
               (s * 0.38, 0.02, 1.26), (s * 0.405, 0.0, 1.17), (s * 0.385, -0.04, 1.11), (s * 0.42, -0.07, 1.08)]
        k.add(f"horn{'R' if s > 0 else 'L'}", tube(pts, [0.044, 0.042, 0.039, 0.035, 0.031, 0.027, 0.023, 0.02]),
              HORN, "head", surface="shell")
    mc.paint_face(k, MASK, FACE, on=["mask", "nose"])
    mc.grain(k, (0.03, -0.11, 0.86), (0.02, 0.04), on=["mask"])
    for s in (1, -1):
        tip = np.array([s * 0.41, -0.05, 1.095])
        k.paint(lambda P, tip=tip: inside(np.linalg.norm(P - tip, axis=1) - 0.06, 0.02), HORN_DK, on=["horn"])
    mc.mouth(k, MASK, FACE, MOUTH_HALF)
    # The mask, its hood and horns: the mesh the eyes lie on, at the voxel the face's paint needs
    k.build(voxel=0.0068, smooth=3, band=0.006, wband=0.05)

    # The cloak: a bell open down the front, high shoulders beside the mask, layered locks, a ragged hem
    k.add("cloak", ell((0, 0, 0), (1, 1, 1), deform=cloak_shape, sub=5), FLEECE, "body", surface="fur")
    for s in (1, -1):
        k.add(f"shoulder{'R' if s > 0 else 'L'}", ell((s * 0.2, 0.03, 0.98), (0.17, 0.17, 0.13)), FLEECE, "body", surface="fur")
    n = 0
    def flock(at, d, length, r0, r1, droop=0.3):
        """A lock of the fleece, shortened where its tip would reach under the ground."""
        nonlocal n
        d = unit(*d)
        reach = -(d[2] - droop * 0.5)
        if reach > 0:
            length = min(length, (at[2] - 0.015 - r1) / reach)
        mc.lock(k, f"lock{n}", at, d, length, r0, r1, FLEECE, "body", droop=droop); n += 1
    def on_cloak(phi, z, inset=0.9):
        p = cloak_at(phi, z)
        return np.array([p[0] * inset, SHIFT + (p[1] - SHIFT) * inset, z])
    for i in range(15):                                    # the hem, round all but the front opening
        phi = math.radians(-90 + 40 + 280 * i / 14)
        z0 = float(hem_z(np.array([phi]))[0][0])
        flock(on_cloak(phi, z0 + 0.1, 0.94), (math.cos(phi) * 0.45, math.sin(phi) * 0.45, -1), 0.15, 0.07, 0.022, droop=0.1)
    for row, z in enumerate((0.86, 0.64, 0.42)):          # tiers of locks over the sides and back, lifting clear
        for i in range(8):
            phi = math.radians(-35 + 250 * i / 7 + 15 * row)
            flock(on_cloak(phi, z, 0.88), (math.cos(phi) * 0.75, math.sin(phi) * 0.75, -0.7), 0.17, 0.075, 0.022, droop=0.25)
    for s in (1, -1):                                      # the opening's two fleece edges
        for j, z in enumerate((0.84, 0.66, 0.48)):
            t = (z - 0.25) / (Z1 - 0.25)
            phi = -math.pi / 2 + s * (0.28 + 0.42 * (1 - t)) * 0.95
            flock(on_cloak(phi, z, 0.86), (s * 0.45, -0.5, -0.75), 0.14, 0.065, 0.02, droop=0.2)
        for j, (dx, z) in enumerate(((0.3, 1.04), (0.38, 0.9))):    # the shoulders' outline
            flock((s * dx, 0.04, z), (s * 0.8, 0.15, -0.55), 0.13, 0.07, 0.022, droop=0.3)
    # The fleece apron hanging over the legs in the opening
    k.add("apron", tube([(0, -0.2, 0.47), (0, -0.215, 0.34), (0, -0.21, 0.22)], [0.07, 0.06, 0.03]), FLEECE, "body", surface="fur")
    for s in (1, -1):
        k.add(f"apronside{'R' if s > 0 else 'L'}", tube([(s * 0.05, -0.19, 0.44), (s * 0.07, -0.2, 0.32), (s * 0.075, -0.195, 0.25)],
                                                       [0.04, 0.035, 0.016]), FLEECE, "body", surface="fur")

    # The legs: wood, a band at the knee, three toes with dark claws
    for s, bone in ((1, "legR"), (-1, "legL")):
        k.add(f"leg{bone}", tube([(s * 0.13, 0.0, 0.36), (s * 0.155, -0.025, 0.19), (s * 0.165, -0.035, 0.07)],
                                 [0.052, 0.047, 0.043]), WOOD, bone, surface="shell")
        k.add(f"foot{bone}", ell((s * 0.168, -0.06, 0.035), (0.058, 0.07, 0.035)), WOOD, bone, surface="shell")
        for j, dx in enumerate((-0.035, 0.0, 0.035)):
            a, b = np.array([s * 0.168 + s * dx * 0.5, -0.07, 0.03]), np.array([s * 0.168 + s * dx * 1.4, -0.145, 0.022])
            k.add(f"toe{bone}{j}", tube([a, b], [0.024, 0.02]), WOOD, bone, surface="shell")
            d = unit(*(b - a)); p = np.array([-d[1], d[0], 0])
            k.add(f"claw{bone}{j}", hull([b + d * 0.045 + [0, 0, -0.012], b + p * 0.017 - d * 0.004, b - p * 0.017 - d * 0.004,
                                          b + [0, 0, 0.017] - d * 0.004, b + [0, 0, -0.019]]), CLAW, bone, fuse=False, surface="shell")
        k.add(f"kneeband{bone}", ring_band((s * 0.152, -0.02, 0.21), unit(s * 0.15, -0.15, 1), 0.05, 0.035, thick=0.012),
              WOOD_LT, bone, fuse=False, surface="shell")

    # The cord across the opening with its three bells, and bells round the hem
    th = np.linspace(-1, 1, 9)
    cord = [(0.25 * t, -0.345 + 0.075 * (1 - t * t), 0.5 - 0.075 * (1 - t * t)) for t in th]
    k.add("cord", tube(cord, [0.017] * 9), CORD, "body", fuse=False, surface="leather")
    for x, col, sz in ((-0.095, SILVER, 1.1), (0.0, BRASS, 1.35), (0.095, BRASS, 1.1)):
        t = x / 0.25
        bell(k, f"bell{int(x * 1000)}", (x, -0.345 + 0.075 * (1 - t * t) - 0.004, 0.5 - 0.075 * (1 - t * t) - 0.016),
             sz, col)
    for i, deg in enumerate((-35, 8, 50, 130, 172, 215)):
        phi = math.radians(deg)
        z0 = float(hem_z(np.array([phi]))[0][0])
        at = cloak_at(phi, z0 + 0.2) + np.array([math.cos(phi), math.sin(phi) * YS, 0]) * 0.025
        bell(k, f"hembell{i}", at, 1.15, BRASS if i % 2 == 0 else SILVER)

    # Paint: the woody body in the opening and the cloak's underside, shading in the fleece
    k.paint(groove, BODY, on=["cloak"])
    def roots(P):
        x = P[:, 0]; z = P[:, 2]
        g = np.zeros(len(P))
        for a, b in ((0.06, 3.0), (-0.05, -2.6), (0.0, 1.2), (0.09, -4.0)):
            g = np.maximum(g, inside(np.abs(x - a - 0.02 * np.sin(z * b * 6)) - 0.008, 0.003))
        return g * groove(P)
    k.paint(roots, BODY_LT, on=["cloak"])
    k.paint(lambda P: inside(P[:, 2] - (hem_z(np.arctan2(P[:, 1] - SHIFT, P[:, 0]))[0] + 0.012), 0.006)
            * inside(np.hypot(P[:, 0], (P[:, 1] - SHIFT) / YS) - 0.44, 0.02), BODY, on=["cloak"])
    k.paint(lambda P: inside(P[:, 2] - 0.16, 0.06) * 0.6, FLEECE_SH, on=["lock", "cloak"])

    # The cloak, the legs and the bells a mesh of their own at a coarser voxel than the face's
    k.build(voxel=0.0108, smooth=3, band=0.008, wband=0.06, name="cloak")
    board(k)
    k.eye_states(mc.eyeholes(k, MASK, FACE, EYE_HALF, glint=False))
    k.export(dest)


if __name__ == "__main__":
    mascaron(*args())
