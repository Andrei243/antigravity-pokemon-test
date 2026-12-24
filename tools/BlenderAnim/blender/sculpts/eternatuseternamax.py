# Eternatus-Eternamax sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py), with
# eternatus.py's segments, spikes and eye as its worked example (sibling("eternatus_first")):
#   blender --background --factory-startup --python sculpts/eternatuseternamax.py -- <the export's Eternatus-Eternamax.glb> <out.glb>
#
# Another body. From the references, largest mass first: (1) a great pink body like a swollen heart, some third of the
# whole span across, a lower lobe running out to the right into (2) a pink tail that curls up at its end; (3) dark
# navy limbs radiating from it in the picture's own plane, jagged with spikes and clawed: one up and to the left,
# one out to the left, one down to the left, one down to the right, a short horn standing on top; (4) on the front of
# the body the core, a five-pointed dark star round a white glowing heart; (5) out to the right (+X, where the head's
# bone is) the head of Eternatus on a short dark neck, snout to the right, a pink eye, a crest of short spikes; behind
# it two pink tubes ribbed in black curling down to the right. Edges of pink along the limbs as bands.
# What the pictures overrule: the game's sculptor's ring of twelve spikes round a flattened body and two arms above
# are not the design; the limbs lie in one plane, spread like a hand, and the head is a head with a face.
# Left out: the swirling light inside the pink body (one tone, with a paler belly), the purple haze.
# Bones: body (0, 0, 0.262); head (0.25, -0.05, 0.312); arms (+-0.1, 0.05, 0.382).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, outward, ring_band, spline, srgb, unit, eye_look, inside, args, sibling

E = sibling("eternatus_first")

NAVY, DARK = E.NAVY, E.DARK
PINK = "#EE6AA6"
PALE = "#F49AC4"
EDGE = "#E8407A"
WHITE = "#FFF4FA"
HALO = "#F6B6DC"

BODY = np.array([0.0, 0.0, 0.31])
BR = np.array([0.17, 0.15, 0.155])
H = np.array([0.31, -0.035, 0.48])          # the head's middle: out to +X, above the body's shoulder
HR = np.array([0.08, 0.145, 0.084])        # (local: width, length toward the snout, height): a quarter larger than measured
CORE = np.array([-0.035, -0.172, 0.3])


def add_body(k):
    k.add("body", ell(BODY, BR), PINK, "body")
    k.add("lobe", ell(BODY + (0.06, 0.005, -0.09), (0.16, 0.13, 0.1)), PINK, "body")
    k.add("tail", tube([BODY + (0.12, 0.0, -0.09), (0.27, 0.0, 0.2), (0.38, -0.005, 0.22), (0.43, -0.01, 0.29),
                        (0.4, -0.015, 0.345)], [0.075, 0.055, 0.044, 0.036, 0.028]), PINK, "body")
    # A paler belly low on the front
    k.paint(lambda P: inside(P[:, 2] - 0.25, 0.01) * (P[:, 1] < -0.04) * (np.abs(P[:, 0]) < 0.17), PALE,
            on=["body", "lobe"])


def limb(k, name, bone, pts, radii, claw=True, seed=0, first=1):
    """A jagged dark limb: chunky segments, thick spikes out of its two edges in turn (in the picture's plane, leaning
    toward the tip, pink at their points), a claw of three points at its end."""
    pts = [np.array(p, float) for p in pts]
    for i in range(len(pts) - 1):
        k.add(f"{name}{i}", E.chunk(pts[i], pts[i + 1], radii[i], radii[i + 1], seed=seed + i), NAVY if i % 2 else DARK,
              bone, fuse=False, surface="shell")
    side = first
    for i in range(len(pts) - 1):
        d = pts[i + 1] - pts[i]; d /= np.linalg.norm(d)
        across = np.cross((0, 1.0, 0), d); across /= np.linalg.norm(across)
        for t in (0.6,):
            r = radii[i] + (radii[i + 1] - radii[i]) * t
            p = pts[i] + (pts[i + 1] - pts[i]) * t + across * side * r * 0.6
            tip = p + (across * side + d * 0.8) / np.linalg.norm(across * side + d * 0.8) * r * 2.5
            k.add(f"{name}spike{i}{int(t * 10)}", E.spike(p, tip, r * 0.8, r * 0.5), DARK, bone, fuse=False,
                  surface="shell")
            k.add(f"{name}spiketip{i}{int(t * 10)}", E.spike(p + (tip - p) * 0.68, tip + (tip - p) * 0.04, r * 0.26,
                                                            r * 0.2), EDGE, bone, fuse=False, surface="shell")
            side = -side
    if claw:
        tip = pts[-1]
        d = tip - pts[-2]; d /= np.linalg.norm(d)
        a = np.cross(d, (0, 1.0, 0)); a /= np.linalg.norm(a)
        for j, sd in enumerate((-1, 0, 1)):
            end = tip + d * (0.1 - 0.02 * abs(sd)) + a * sd * 0.05
            k.add(f"{name}claw{j}", E.spike(tip, end, 0.028, 0.019), DARK if sd else NAVY, bone, fuse=False,
                  surface="shell")
            k.add(f"{name}clawtip{j}", E.spike(tip + (end - tip) * 0.7, end + (end - tip) * 0.05, 0.012, 0.01),
                  EDGE, bone, fuse=False, surface="shell")


def add_limbs(k):
    R4 = [0.062, 0.055, 0.046, 0.036]
    limb(k, "up", "armL", [(-0.07, 0.0, 0.42), (-0.1, 0.0, 0.5), (-0.14, 0.005, 0.58), (-0.19, 0.01, 0.65)], R4, seed=1)
    limb(k, "left", "armL", [(-0.13, 0.0, 0.37), (-0.22, 0.0, 0.4), (-0.3, 0.0, 0.405), (-0.38, 0.0, 0.43)], R4,
         seed=4, first=-1)
    limb(k, "low", "body", [(-0.11, 0.0, 0.25), (-0.19, 0.0, 0.21), (-0.27, -0.005, 0.18), (-0.34, -0.005, 0.17)], R4,
         seed=7)
    limb(k, "down", "body", [(0.05, -0.01, 0.2), (0.12, -0.015, 0.17), (0.19, -0.02, 0.145), (0.25, -0.025, 0.115)],
         R4, seed=10, first=-1)
    # The short horn standing on top of the body
    k.add("horn", E.spike((0.0, 0.01, 0.43), (0.025, 0.02, 0.57), 0.04, 0.03), DARK, "body", fuse=False,
          surface="shell")
    k.add("horntip", E.spike((0.018, 0.017, 0.53), (0.026, 0.021, 0.58), 0.013, 0.01), EDGE, "body", fuse=False,
          surface="shell")


def snout(V):
    """The skull narrowing and flattening toward its snout (local -Y before it is turned to +X)."""
    return E.wedge(V)


def add_head(k):
    k.add("neck", tube([BODY + (0.12, 0.0, 0.08), H + (-0.09, 0.0, -0.04)], [0.06, 0.05]), NAVY, "head")
    k.add("skull", ell(H, HR, rot=(0, 0, 90), deform=snout), NAVY, "head")
    # A dark ridge over the skull, and the jaw below the snout
    k.add("jaw", E.spike(H + (-0.02, 0.0, -0.045), H + (0.12, -0.01, -0.06), 0.035, 0.025), DARK, "head", fuse=False,
          surface="shell")
    for j, (dy, dz) in enumerate(((-0.025, -0.045), (0.025, -0.045))):
        k.add(f"fang{j}", E.spike(H + (0.06, dy, dz), H + (0.07, dy * 1.2, dz - 0.04), 0.012, 0.01), EDGE, "head",
              fuse=False, surface="shell")
    # The crest of short spikes standing over the head, swept a little back
    for j, (x, dy, ln) in enumerate(((-0.06, 0.0, 0.11), (-0.03, -0.02, 0.13), (0.0, 0.015, 0.12), (0.03, -0.01, 0.1),
                                     (0.055, 0.01, 0.08), (-0.08, 0.02, 0.08))):
        root = H + np.array((x, dy, 0.045))
        k.add(f"crest{j}", E.spike(root, root + unit(-0.35, 0.05, 1) * ln, 0.017, 0.013), DARK if j % 2 else NAVY,
              "head", fuse=False, surface="shell")
    # Behind the head the old spine: a pink tube banded in black curling down to the right, short dark ribs hanging
    # from it and spines standing on it (the pictures' ribbed coil)
    path = [H + (-0.08, 0.06, 0.02), H + (0.06, 0.075, 0.035), H + (0.16, 0.07, 0.0), H + (0.21, 0.05, -0.08),
            H + (0.19, 0.04, -0.15)]
    k.add("coil", outward(tube(path, [0.034, 0.032, 0.028, 0.022, 0.012])), PINK, "armR", fuse=False, surface="shell")
    P = spline(path, n=9)
    T = np.gradient(P, axis=0)
    for i in range(1, 8):
        r = np.interp(i, [0, 2, 4, 6, 8], [0.034, 0.032, 0.028, 0.022, 0.012])
        if i % 2:
            k.add(f"coilband{i}", ring_band(P[i], T[i], r * 1.04, 0.016, thick=0.008), DARK, "armR", fuse=False,
                  surface="shell")
        else:
            out_ = unit(*(np.cross(T[i], (0, 1.0, 0)) / np.linalg.norm(np.cross(T[i], (0, 1.0, 0)))))
            k.add(f"coilrib{i}", E.spike(P[i], P[i] + out_ * 0.065 + (0, 0.02, 0), 0.016, 0.012), DARK, "armR",
                  fuse=False, surface="shell")
            k.add(f"coilspine{i}", E.spike(P[i], P[i] - out_ * 0.06 + (0, 0.02, 0), 0.014, 0.011), EDGE, "armR",
                  fuse=False, surface="shell")


def add_core(k):
    """The five-pointed dark star on the body's front round a white glowing heart."""
    for i in range(5):
        a = math.radians(90 + 72 * i)
        d = np.array([math.cos(a), 0.0, math.sin(a)])
        side = np.array([-math.sin(a), 0.0, math.cos(a)])
        r0 = CORE + d * 0.04
        k.add(f"star{i}", hull([r0 + side * 0.044, r0 - side * 0.044, r0 + (0, 0.045, 0), r0 + d * 0.02 + (0, -0.035, 0),
                                CORE + d * 0.145 + (0, 0.01, 0)]), NAVY if i % 2 else DARK, "body", fuse=False,
              surface="shell")
    k.add("halo", ell(CORE + (0, 0.004, 0), (0.05, 0.02, 0.05), sub=3), HALO, "body", fuse=False, surface="shell",
          glow=HALO)
    k.add("heart", ell(CORE + (0, -0.006, 0), (0.032, 0.018, 0.032), sub=3), WHITE, "body", fuse=False,
          surface="shell", glow=WHITE)


def eyes(k, state):
    look = eye_look(state, E.eye_open, srgb(NAVY), srgb(PALE), line=0.18)
    for sy, flip in ((-1, False), (1, True)):
        p = H + np.array((0.04, sy * 0.062, 0.028))
        n = unit(0.3, sy * 0.92, 0.25)
        col = look if not flip else (lambda a, b, f=look: f(-a, b))
        k.decal(p, n, (0.042, 0.025), col, up=unit(0.3, 0, 1), eps=0.002, rings=20, segs=56)


def eternatuseternamax(src, out):
    k = Kit(src, coat="shell")
    add_body(k)
    add_head(k)
    add_limbs(k)
    add_core(k)
    k.build(voxel=0.006, band=0.004)
    k.eye_states(lambda s: eyes(k, s))
    k.export(out)


if __name__ == "__main__":
    eternatuseternamax(*args())
