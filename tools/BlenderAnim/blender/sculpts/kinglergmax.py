# Gigantamax Kingler sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kinglergmax.py -- <the export's Kingler-Gmax.glb> <out.glb>
#
# Kingler's kin (kingler.py and krabby.py, by sibling): its narrowed eyes on orange bumps, its fan of crown spikes,
# Krabby's knobbed pale legs and its pincer. From the two pictures the form is another body: the great claw has grown
# taller than all the rest, standing on the right (+X) from the ground to the top: a dark brown hood above, its front
# open on a pink grip lined with white crystal bars; an orange middle with a spike on its outer side; and a long cone
# of white crystal tapering down below, ringed by grey lines. The crab itself is small and nearly lost in foam: a
# grey ball of it banded with white, a white cone of it hanging to the ground, only the eyes' bumps and the brown
# crown above it. The small pincer is raised high on the left on a thin grey thorny arm; a grey thorny stump rises
# behind the great claw's top; the legs are long pale arches with orange tips. Two red wisps over the foam.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, srgb, unit, eye_look, args, hull, outward, lumpy, inside, smoothstep, boxy,
                       lathe, loop, on_ell, max_cloud, MAX_RED, sibling)

kr = sibling("krabby_first")
kg = sibling("kingler_first")
ORANGE, INK = kr.ORANGE, kr.INK
BROWN, HOOD, PINK, CRYSTAL, LINE = "#7A3E22", "#6A3418", "#E8A8B8", "#F4F0EC", "#B4B0B4"
DEEP = "#C86A86"
FOAM, FOAMDARK, FOAMWHITE, THORN, LEG = "#8C8A90", "#6E6C72", "#F4F4F6", "#6C6866", "#E6DCCC"

FC, FR = np.array([0.0, 0.01, 0.3]), np.array([0.14, 0.13, 0.12])          # the ball of foam
BUMP_C, BUMP_R = np.array([0.056, -0.088, 0.372]), np.array([0.042, 0.036, 0.04])
EYE_N = unit(0.32, -1, 0.5)


def join(*shapes):
    V, F, off = [], [], 0
    for v, f in shapes:
        V.append(np.asarray(v)); F.extend([[i + off for i in q] for q in f]); off += len(v)
    return np.vstack(V), F


def foam(k):
    """The crab under its foam: a lumpy grey ball banded white, a white cone hanging below, the eyes' bumps over it."""
    k.add("foam", ell(FC, FR, deform=lumpy(4, 3, 0.07)), FOAM, "body")
    k.add("foamcone", tube([(0, -0.0, 0.24), (0.008, -0.012, 0.15), (0.014, -0.02, 0.075), (0.016, -0.022, 0.035)],
                           [0.105, 0.08, 0.042, 0.014]), FOAMWHITE, "body")
    for i, (a, z, r) in enumerate([(200, 0.2, 0.05), (250, 0.17, 0.045), (300, 0.19, 0.05), (20, 0.18, 0.045),
                                   (90, 0.2, 0.05), (140, 0.15, 0.04)]):
        t = math.radians(a)
        k.add(f"puff{i}", ell((math.cos(t) * 0.085, math.sin(t) * 0.08, z), (r, r, r * 0.9)), FOAMWHITE, "body")
    k.add("bump", ell(BUMP_C, BUMP_R), ORANGE, "body", mirror=True)
    # white bands round the ball, their edges wavy
    def bands(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        a = np.arctan2(y, x)
        w = 0.008 * np.sin(5 * a) + 0.005 * np.sin(11 * a + 1)
        b1 = inside(np.abs(z - 0.315 - w) - 0.014, 0.003)
        b2 = inside(np.abs(z - 0.258 + w) - 0.012, 0.003)
        low = inside(z - 0.225 - w, 0.003)
        return np.maximum(np.maximum(b1, b2), low)
    k.paint(bands, FOAMWHITE, on=["foam"])
    k.paint(lambda P: smoothstep(0.36, 0.42, P[:, 2]) * 0.6, FOAMDARK, on=["foam"])


def crown(k, n=5):
    base = np.array([0.0, -0.02, 0.385])
    for i, a in enumerate(np.linspace(-50, 50, n)):
        t = math.radians(a)
        d = unit(math.sin(t), 0.2, math.cos(t))
        L = 0.075 - 0.01 * abs(math.sin(t))
        k.add(f"spike{i}", tube([base + d * 0.015, base + d * (0.015 + L * 0.55), base + d * (0.015 + L)],
                                [0.016, 0.012, 0.006]), BROWN, "body")


def great_claw(k):
    """The great claw on armR, one tall pincer open to the front, all loose shell: the white lower jaw tapering to a
    point, the orange shell, the brown upper jaw hooked over the tall pink slot of its grip."""
    bone = "armR"
    # the cone: crystal segments stacked down to a point, each a little wider at its top than the one under it
    # ends, so the steps between them read as its grey lines
    segs = [(0.47, 0.128, 0.37, 0.112), (0.37, 0.118, 0.285, 0.098), (0.285, 0.103, 0.205, 0.074),
            (0.205, 0.078, 0.07, 0.01)]
    for i, (z0, r0, z1, r1) in enumerate(segs):
        x0, x1 = 0.2 - (0.47 - z0) * 0.06, 0.2 - (0.47 - z1) * 0.06
        y0, y1 = -0.1 - (0.47 - z0) * 0.04, -0.1 - (0.47 - z1) * 0.04
        prof = [(0.0, 0.0), (r0 * 0.9, 0.0), (r0, 0.008), (r1, z0 - z1)] if i < 3 else \
            [(0.0, 0.0), (r0 * 0.9, 0.0), (r0, 0.008), (r0 * 0.55, (z0 - z1) * 0.6), (0.0, z0 - z1)]
        if i < 3:
            prof.append((0.0, z0 - z1))
        d = np.array([x1 - x0, y1 - y0, z1 - z0])
        k.add(f"clawcone{i}", lathe((x0, y0, z0), d, prof, seg=32), CRYSTAL if i % 2 == 0 else "#E6E2E6", bone,
              fuse=False, surface="shell")
    k.add("clawfleck", outward(ell((0.3, -0.145, 0.3), (0.012, 0.01, 0.026), rot=(0, 15, 0))), ORANGE, bone,
          fuse=False, surface="shell")
    # the shell: orange, tall, down both flanks of the grip to the hinge over the white lower jaw
    k.add("clawmid", outward(ell((0.2, -0.08, 0.535), (0.155, 0.13, 0.2))), ORANGE, bone, fuse=False,
          surface="shell")
    # the grip: a tall open slot down the front between the jaws, pink inside and darker deep in
    k.add("clawgrip", outward(ell((0.19, -0.2, 0.55), (0.068, 0.045, 0.135))), PINK, bone, fuse=False,
          surface="skin")
    k.add("clawdeep", outward(ell((0.19, -0.212, 0.53), (0.036, 0.035, 0.1))), DEEP, bone, fuse=False,
          surface="skin")
    # the upper jaw: a brown wedge that arches up from the back and hooks forward and down over the slot
    jaw = [(0.24, 0.06, 0.57), (0.235, 0.01, 0.69), (0.19, -0.07, 0.75), (0.14, -0.165, 0.73), (0.115, -0.222, 0.668)]
    k.add("clawjaw", outward(blade(jaw, [0.135, 0.14, 0.12, 0.075, 0.032], (1, 0, 0), 0.8)), HOOD, bone, fuse=False,
          surface="shell")
    # broad white crystal teeth along the slot's upper edge, pointing down into it
    for i, (x, h) in enumerate(((0.15, 0.05), (0.19, 0.062), (0.23, 0.05))):
        p = np.array([x, -0.243, 0.652])
        k.add(f"clawtooth{i}", hull([p + (-0.021, 0, 0.012), p + (0.021, 0, 0.012), p + (-0.021, 0.03, 0.012),
                                     p + (0.021, 0.03, 0.012), p + (0, 0.008, -h)]), CRYSTAL, bone, fuse=False,
              surface="shell")
    # the spike on the outer side
    k.add("clawspike", hull([(0.33, -0.125, 0.52), (0.33, -0.06, 0.52), (0.33, -0.09, 0.46), (0.335, -0.09, 0.55),
                             (0.45, -0.09, 0.49)]), ORANGE, bone, fuse=False, surface="shell")
    # the stump behind the claw's top: short, thick and knobbed with thorns, rising up and back
    st = [np.array(p) for p in [(0.27, 0.08, 0.66), (0.305, 0.11, 0.715), (0.33, 0.13, 0.76)]]
    parts = [outward(tube(st, [0.05, 0.046, 0.038], seg=16, per=6))]
    for i, (j, d) in enumerate(((1, (1, 0.3, 0.1)), (1, (-0.3, 1, 0.2)), (2, (0.8, 0.4, 0.6)), (2, (-0.6, 0.7, 0.3)),
                                (0, (0.9, 0.6, -0.2)))):
        d = unit(*d)
        c = st[j] + d * 0.04
        parts.append(outward(ell(c, (0.017, 0.017, 0.017), sub=2)))
    k.add("clawstump", join(*parts), THORN, bone, fuse=False, surface="shell")


def small_arm(k):
    """The small pincer raised high on the left on a thin grey arm with thorns."""
    pts = [np.array(p) for p in [(-0.1, -0.04, 0.3), (-0.155, -0.06, 0.38), (-0.17, -0.07, 0.45)]]
    parts = [outward(tube(pts, [0.02, 0.018, 0.016], seg=14, per=6))]
    parts.append(outward(ell(pts[1], (0.024, 0.024, 0.024), sub=2)))
    for p, d in ((pts[0] * 0.5 + pts[1] * 0.5, (-1, -0.2, 0.3)), (pts[1] * 0.4 + pts[2] * 0.6, (-1, 0.1, 0.2)),
                 (pts[1] * 0.7 + pts[2] * 0.3, (0.6, -0.5, 0.4))):
        d = unit(*d)
        a = np.cross(d, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(d, a)
        parts.append(hull([p + a * 0.01, p - a * 0.01, p + b * 0.01, p - b * 0.01, p + d * 0.034]))
    k.add("armL", join(*parts), THORN, "armL", fuse=False, surface="shell")
    kr.pincer(k, -1, centre=(0.175, -0.075, 0.51), rx=0.052, rz=0.058, r=0.036, gap=40.0, opening=205.0,
              color=BROWN, inner="#4A3A36")


LEGS = [  # hip, knee, toe for each side (x signed): long pale arches with orange tips
    ("legfrontL", (-0.1, -0.03, 0.2), (-0.215, -0.065, 0.27), (-0.25, -0.095, 0.03)),
    ("leghindL", (-0.1, 0.05, 0.18), (-0.21, 0.09, 0.24), (-0.235, 0.12, 0.03)),
    ("legfrontR", (0.1, 0.05, 0.2), (0.38, 0.06, 0.37), (0.45, 0.07, 0.03)),
    ("leghindR", (0.09, 0.09, 0.16), (0.27, 0.14, 0.25), (0.31, 0.16, 0.03)),
]


def legs(k):
    for name, *pts in LEGS:
        sn = name[-1]
        P = [np.array(p) for p in pts]
        kr.limb(k, name, P, (0.022, 0.019, 0.015), "leg" + sn, knobs=(1,), knob_r=0.024, color=LEG)
        tip = P[-1] + np.array([0.004 * np.sign(P[-1][0]), -0.004, -0.028])
        k.add(name + "tip", outward(tube([P[-1] + (P[-2] - P[-1]) * 0.22, P[-1], tip], [0.0185, 0.017, 0.004], seg=12, per=4)),
              ORANGE, "leg" + sn, fuse=False, surface="shell")


def clouds(k):
    k.add("cloud0", max_cloud([(-0.15, 0.02, 0.5), (-0.1, 0.0, 0.52), (-0.05, 0.0, 0.535), (-0.01, 0.03, 0.55)],
                              0.036), MAX_RED, "body", fuse=False, glow=MAX_RED)
    k.add("cloud1", max_cloud([(0.04, 0.1, 0.49), (0.0, 0.12, 0.51), (-0.05, 0.13, 0.515), (-0.09, 0.11, 0.535)],
                              0.034), MAX_RED, "body", fuse=False, glow=MAX_RED)


def lay(k):
    """Kingler's eyes (its own shape and states, kingler.py's), on the bumps over the foam."""
    def eyes(state):
        look = kg.eye if state == "Open" else eye_look(state, kg.eye, kg.CO, kg.CK, line=0.17)
        c, n = on_ell(BUMP_C, BUMP_R, EYE_N)
        M = np.array([-1.0, 1, 1])
        k.decal(c, n, kg.EYE_HALF, look, eps=0.0035, rings=20, segs=56, outline=kg.OUT_R)
        k.decal(c * M, n * M, kg.EYE_HALF, lambda u, v: look(-u, v), eps=0.0035, rings=20, segs=56, outline=kg.OUT_L)
    return eyes


def kingler_gmax(src, out):
    k = Kit(src, coat="shell")
    foam(k)
    crown(k)
    great_claw(k)
    small_arm(k)
    legs(k)
    clouds(k)
    k.build(voxel=0.0045, smooth=3, band=0.006)
    k.eye_states(lay(k))
    k.export(out)


if __name__ == "__main__":
    src, out = args()
    kingler_gmax(src, out)
