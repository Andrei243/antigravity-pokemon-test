# Gigantamax Gengar sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gengargmax.py -- <the export's Gengar-Gmax.glb> <out.glb>
# Gengar grown into a mountain (gengar.py builds as it is read, so what it shares is copied here: its purple, its
# fringe of spikes made as it makes them, its wedge eyes high at the outer side slanting down to the middle, its
# loose square teeth along a carved grin). From the two pictures: a great bell of a body, narrow at the crown and
# broad at the foot, purple above and glowing magenta below; nearly all of its front one gaping mouth, a portal of
# rings deepening from pink to black with a dark eye at its bottom, a row of white teeth under the upper lip and a
# thin one along the lower; the eyes small, orange and furious just over the upper teeth; two great horn ears, the
# one on the left the taller; spikes down the back; two small clawed hands at the foot of the mouth, the left one
# raised over its rim; a long pink tongue rolling out to the right and up into a broad paddle; two wisps of red
# cloud over the crown, under the ears' tips.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, srgb, inside, smoothstep, unit, boxy, eye_look, polygon, args, outward,
                       on_ell, max_cloud, MAX_RED)

PURPLE, LOWER, GLOW = "#4C3682", "#9A48AA", "#D45CC2"
TEETH, TONGUE = "#F2F0F6", "#E2629E"
RIM, RING1, RING2, RING3, PIT, EYERED = "#D23C7C", "#AE285E", "#7C1A42", "#4A0F28", "#130810", "#C8283C"

BC, BR = np.array([0.0, 0.02, 0.40]), np.array([0.42, 0.31, 0.40])   # the mound's middle and its radii there
HC, HR = np.array([0.0, -0.03, 0.70]), np.array([0.25, 0.215, 0.15])  # the crown, the eyes' ground
FLARE, SPREAD, FOOT = 0.24, 0.38, -0.94
MC, MR = np.array([0.0, -0.35, 0.36]), np.array([0.3, 0.4, 0.28])   # the mouth's cutter


def profile(zn):
    """The mound's girth at a height (zn: -1 at the ground to 1 at the top) as a share of its middle's: a dome
    above, and below the middle spreading out to its widest where it lies on the floor."""
    zn = np.asarray(zn, float)
    return np.where(zn >= 0, np.sqrt(np.clip(1 - zn * zn, 0, 1)) * (1 - FLARE * zn),
                    1 + SPREAD * np.abs(np.minimum(zn, 0)) ** 1.6)


def bell(V):
    V = V.copy()
    z0 = V[:, 2]
    rr = np.hypot(V[:, 0], V[:, 1])
    zc = np.maximum(z0, FOOT)
    ring = np.sqrt(np.clip(1 - z0 * z0, 1e-9, 1))
    t = np.where(z0 >= FOOT, rr / ring, rr / math.sqrt(1 - FOOT * FOOT))
    new = t * profile(zc)
    s = np.where(rr > 1e-9, new / np.maximum(rr, 1e-9), 0.0)
    V[:, 0] *= s; V[:, 1] *= s
    V[:, 2] = zc
    return V


def girth(z):
    return float(profile((z - BC[2]) / BR[2]))


def body_front(x, z):
    """The mound's front surface (y) at x, z."""
    r = girth(z)
    q = 1 - (x / (BR[0] * r)) ** 2
    return BC[1] - BR[1] * r * math.sqrt(max(q, 0.0))


def front_y(x, z):
    """The front of the bell or the crown, whichever stands further forward."""
    y = body_front(x, z)
    q = 1 - (x / HR[0]) ** 2 - ((z - HC[2]) / HR[2]) ** 2
    if q > 0:
        y = min(y, HC[1] - HR[1] * math.sqrt(q))
    return y


def gengar_gmax(src, out):
    k = Kit(src, coat="fur")

    # The bell and its crown
    k.add("body", ell(BC, BR, deform=bell), PURPLE, "body")
    k.add("head", ell(HC, HR), PURPLE, "head")

    # The ears: two great horns flat front to back, the left one rising taller
    k.add("earL", blade([(-0.15, 0.03, 0.72), (-0.26, 0.035, 0.89), (-0.37, 0.045, 1.02)], [0.115, 0.065, 0.008],
                        (0, 1, 0), 0.45), PURPLE, "head")
    k.add("earR", blade([(0.16, 0.03, 0.7), (0.29, 0.035, 0.83), (0.44, 0.045, 0.92)], [0.105, 0.06, 0.008],
                        (0, 1, 0), 0.45), PURPLE, "head")

    # The fringe: Gengar's spikes, a few over the crown and a row down the back to a long one at its foot
    def spike(name, c, r, d, length, base_r, bone, flat=0.6):
        p, n = on_ell(c, r, d)
        base = p - n * base_r * 0.6
        ax = np.cross((1.0, 0, 0), n)
        if np.linalg.norm(ax) < 1e-3:
            ax = np.array([0, 1.0, 0])
        k.add(name, blade([base, p + n * length * 0.45, p + n * length], [base_r, base_r * 0.5, 0.006], ax, flat),
              PURPLE, bone)
    for i, (d, length, r) in enumerate([((0.0, 0.2, 1.0), 0.09, 0.045), ((0.1, 0.3, 0.9), 0.07, 0.04),
                                        ((-0.1, 0.3, 0.9), 0.07, 0.04)]):
        spike(f"tuft{i}", HC, HR, d, length, r, "head")
    def on_mound(a, z, d, length, base_r, name, flat=0.7):
        """A spike out of the mound at angle a (degrees about its upright axis, 0 at +X, 90 behind) and height z."""
        r = girth(z)
        t = math.radians(a)
        p = np.array([BR[0] * r * math.cos(t), BC[1] + BR[1] * r * math.sin(t), z])
        dr = (girth(z + 0.01) - girth(z - 0.01)) / 0.02
        n = unit(math.cos(t) / BR[0], math.sin(t) / BR[1], -dr * r)
        d = unit(*(n + np.array(d, float)))
        base = p - d * base_r * 0.4
        ax = np.cross((0, 0, 1.0), d)
        if np.linalg.norm(ax) < 1e-3:
            ax = np.array([1.0, 0, 0])
        k.add(name, blade([base, p + d * length * 0.45, p + d * length], [base_r, base_r * 0.5, 0.006], ax, flat),
              PURPLE, "body")
    # down the back: the spines follow the mound's flaring line to the ground, swept toward +X so that both boards see
    # them broadside, not end-on
    for i, (z, dz, length, r) in enumerate([(0.76, 0.9, 0.15, 0.07), (0.66, 0.7, 0.19, 0.08),
                                            (0.55, 0.6, 0.2, 0.085), (0.43, 0.55, 0.2, 0.085),
                                            (0.3, 0.55, 0.21, 0.09), (0.16, 0.55, 0.22, 0.09)]):
        on_mound(90, z, (0.55, 0.0, 0.25 * dz), length, r, f"spine{i}", flat=0.85)
    for s in (1, -1):
        on_mound(90 - 62 * s, 0.17, (0.9 * s, 0.45, 0.12), 0.14, 0.065, "side" + ("R" if s > 0 else "L"))

    # The hands at the foot of the mouth, rising out of the mound with no arm: the left raised over the rim, the
    # right low on the floor under the tongue's curl. Loose, in the glow's own colour, so that the portal's patch is
    # not cast onto the raised one
    for s, sn, palm, up, col in ((-1, "L", (-0.29, -0.275, 0.19), unit(-0.15, -0.3, 1), LOWER),
                                 (1, "R", (0.47, -0.23, 0.06), unit(0.45, -0.25, 1), GLOW)):
        palm = np.array(palm)
        parts = [outward(ell(palm, (0.06, 0.046, 0.055)))]
        side = unit(1, 0, -up[0])
        for j, t in enumerate((-0.6, 0.0, 0.6)):
            d = unit(*(up + side * t * s * 0.9))
            b0 = palm + d * 0.03
            parts.append(outward(blade([b0, b0 + d * 0.05, b0 + d * (0.085 - 0.014 * abs(t))],
                                       [0.028, 0.018, 0.005], (0, 1, 0), 0.65)))
        V, F, off = [], [], 0
        for v, f in parts:
            V.append(v); F.extend([[i + off for i in q] for q in f]); off += len(v)
        k.add("hand" + sn, (np.vstack(V), F), col, "leg" + sn, fuse=False, surface="fur")

    # The mouth: a portal carved deep into the front, its top flat under the eyes, deepest at the middle
    def portal(V):
        V = boxy(2.6)(V)
        V[:, 1] = np.where(V[:, 1] > 0, V[:, 1] * 0.42, V[:, 1])
        # its lower half reaching the floor and widening into a cave
        low = np.clip(-V[:, 2], 0, 1)
        V[:, 0] *= 1 + 0.22 * low
        V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 1.34, V[:, 2])
        return V
    k.add("mouth", ell(MC, MR, deform=portal), RING1, "body", carve=True)

    # The glow below: purple fading to magenta toward the foot
    k.paint(lambda P: smoothstep(0.58, 0.2, P[:, 2]), LOWER)
    k.paint(lambda P: smoothstep(0.24, 0.03, P[:, 2]), GLOW)

    # The portal's rings, each lower than the last as they go in, and the dark eye at its bottom
    def e_of(P, sink):
        x, z = P[:, 0], P[:, 2]
        e = np.sqrt((x / MR[0]) ** 2 + ((z - MC[2]) / MR[2]) ** 2)
        return np.sqrt((x / MR[0]) ** 2 + ((z - MC[2] + sink) / MR[2]) ** 2)
    front = lambda P: inside(P[:, 1] + 0.02, 0.01)
    k.paint(lambda P: inside(e_of(P, 0.0) - 1.12, 0.01) * front(P), RIM)
    # The carve gives the hollow its cutter's colour, so the rings are one patch cast into it from the front
    RINGS = [(0.97, srgb(RING1), 0.015), (0.74, srgb(RING2), 0.045), (0.52, srgb(RING3), 0.068), (0.31, srgb(PIT), 0.088)]
    HU, HV = MR[0] * 1.07, MR[2] * 1.1
    def portal_rings(u, v):
        P = np.stack([u * HU, np.zeros_like(u), MC[2] + v * HV], axis=1)
        c = np.tile(srgb(RIM), (len(u), 1))
        for lo, col, sink in RINGS:
            c[e_of(P, sink) < lo] = col
        c[np.abs(e_of(P, 0.1) - 0.15) < 0.045] = srgb(EYERED)
        return c
    k.decal((0, -0.36, MC[2]), (0, -1, 0), (HU, HV), portal_rings, eps=0.004, rings=34, segs=96)

    # The teeth: a row of tall square ones under the upper lip and a thin row along the lower, each loose
    for row, z0, h, n, w in (("top", 0.6, 0.026, 8, 0.215), ("bot", 0.028, 0.014, 11, 0.31)):
        step = 2 * w / n
        for i in range(n):
            x = (i - (n - 1) / 2) * step
            y = front_y(x, z0) - 0.002 if row == "top" else body_front(x, 0.05) + 0.03
            k.add(f"tooth{row}{i}", ell((x, y, z0), (step * 0.44, 0.012, h), deform=boxy(5)), TEETH,
                  "head" if row == "top" else "jaw", fuse=False, surface="shell")

    # The tongue: out of the portal's floor, over the lower lip, out to the right and up into a broad paddle
    pts = [(0.1, -0.2, 0.08), (0.2, -0.36, 0.055), (0.32, -0.45, 0.075), (0.44, -0.45, 0.16), (0.51, -0.41, 0.28),
           (0.53, -0.38, 0.37)]
    k.add("tongue", outward(blade(pts, [0.042, 0.048, 0.055, 0.075, 0.098, 0.075], unit(0.45, -0.8, 0.4), 0.36)),
          TONGUE, "jaw", fuse=False, surface="skin")

    # The clouds: two wisps over the crown, clear of it and under the ears' tips
    k.add("cloud0", max_cloud([(-0.18, 0.13, 0.93), (-0.12, 0.12, 0.955), (-0.05, 0.13, 0.965), (0.0, 0.16, 0.985)],
                              0.05), MAX_RED, "head", fuse=False, glow=MAX_RED)
    k.add("cloud1", max_cloud([(0.16, 0.1, 0.92), (0.22, 0.12, 0.94), (0.28, 0.15, 0.94), (0.32, 0.19, 0.965)],
                              0.045), MAX_RED, "head", fuse=False, glow=MAX_RED)

    # The eyes: Gengar's wedges, orange now, small and furious just over the upper teeth, a red pupil near the middle
    ORANGE, DEEP, PUP = srgb("#F6B42A"), srgb("#D2661A"), srgb("#9C1426")
    LID, INK = srgb(PURPLE), srgb("#1E1430")
    WEDGE = [(0.97, 0.6), (0.4, 0.22), (-0.3, -0.1), (-0.96, -0.32), (-0.9, -0.48), (-0.6, -0.66), (-0.2, -0.76),
             (0.25, -0.74), (0.62, -0.6), (0.88, -0.36), (0.98, -0.05)]
    def iris(u, v):
        c = np.tile(ORANGE, (len(u), 1))
        top = -0.32 + 0.48 * (u + 0.96)
        w = smoothstep(-0.25, -0.05, v - top)[:, None]
        return c * (1 - w) + DEEP[None] * w
    EW, EH = 0.07, 0.058
    def eyes(state):
        for side in (1, -1):
            c, n = on_ell(HC, HR, (0.47 * side, -0.85, 0.14))
            right = np.cross((0, 0, 1.0), n); right /= np.linalg.norm(right)
            up = np.cross(n, right)
            flip = (lambda f: f) if side == 1 else (lambda f: (lambda u, v: f(-u, v)))
            outline = polygon([(side * u, v) for u, v in (WEDGE if side == 1 else WEDGE[::-1])])
            k.decal(c, n, (EW, EH), flip(eye_look(state, iris, LID, INK, line=0.1)), eps=0.006, outline=outline,
                    rings=20, segs=56)
            if state in ("Open", "Fierce"):
                pc = c + right * side * (-0.3 * EW) + up * (-0.25 * EH)
                k.decal(pc, n, (0.011, 0.017), PUP, eps=0.009, rings=5, segs=20)

    k.build(voxel=0.0095, smooth=3)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    src, out = args()
    gengar_gmax(src, out)
