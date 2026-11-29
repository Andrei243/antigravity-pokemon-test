# Tatsugiri-Stretchy sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tatsugiristretchy.py -- <the export's .glb> <out.glb>
#
# A form that is another body of its base (tatsugiri.py): the same kind of fish on rice, made the Droopy Form's way
# (tatsugiridroopy.py: its turned kit, its rice, a head not turned so that both eyes face the front camera), with
# the colours, the scowling eyes and the fluke of the Stretchy fish of the Megas (tatsugiricurlymega.py's STRETCHY,
# stretchy_open, its fluke's outline).
#
# From the references: a long yellow fish lying stretched out flat over a small cushion of rice. Its body is broad
# and a little flattened, with a low rounded hump over its middle, a blunt rounded snout at the front with two narrow
# scowling eyes (white, a square black pupil, a heavy lid sloping to the nose), a flat fin like a short wing low on
# each side of its rear pointing back, and a long thin tail ending in a level two-lobed fluke. No spikes (the Mega's
# row of spikes is not in these pictures), no mouth.
# Largest masses, in the pictures and here: the body (2.4 times as long as the whole is tall in the pictures; 2.3
# here), the rice (as wide as the whole is tall, half its height), the side fins, the fluke.
#
# The skeleton: body (0, 0, 0.141), head (0, -0.005, 0.186), tail (0, 0.01, 0.096), finR/L (+-0.035, 0, 0.131).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, srgb, inside, unit, eye_look, args, sibling

droopy = sibling("tatsugiridroopy")
mega = droopy.mega
C = mega.STRETCHY
INK = mega.INK

YAW = -25.0
TAIL = [(0.07, 0.131, 0.04), (0.13, 0.13, 0.03), (0.18, 0.128, 0.021), (0.222, 0.126, 0.015)]
HC, HR = np.array([0.0, -0.162, 0.125]), np.array([0.058, 0.07, 0.049])
EYE_N = unit(0.36, -0.93, 0.08)
EYE_HALF = (0.021, 0.018)


def body(k):
    # one long smooth spindle, a little flattened (rounds laid along it creased into rings)
    k.add("trunkfront", ell((0, -0.1, 0.128), (0.06, 0.08, 0.047), sub=5), C["body"], "head")
    k.add("trunk", ell((0, -0.02, 0.131), (0.063, 0.135, 0.046), sub=5), C["body"], "body")
    # the low rounded hump over its middle
    k.add("hump", ell((0, -0.03, 0.158), (0.04, 0.11, 0.03), sub=4), C["body"], "body")
    pts = [(0, y, z) for y, z, _ in TAIL]
    k.add("tail", tube(pts, [r for _, _, r in TAIL], seg=24), C["body"], "tail")
    k.add("head", ell(k.to(HC), HR, sub=5), C["body"], "head", turn=False)

    def belly(P):
        return inside(P[:, 2] - 0.098, 0.012) * inside(P[:, 1] - 0.12, 0.01)
    k.paint(belly, C["belly"], on=["trunk", "tail", "head"])

    def ground(P):
        m = np.zeros(len(P))
        for s in (1, -1):
            c = eye_at(k) * np.array([s, 1, 1]) + k.to(HC) * np.array([1 - s, 0, 0])
            m = np.maximum(m, inside(np.linalg.norm(P - c, axis=1) - 0.03, 0.003))
        return m
    Kit.paint(k, ground, C["body"], on=["head"])


def eye_at(k):
    return k.to(HC) + EYE_N * HR * 0.97


def fins(k):
    """The flat fin low on each side of the rear, pointing back and a little down, its face tilted to the cameras."""
    out = [(0.0, -0.025), (0.035, -0.006), (0.058, 0.035), (0.062, 0.07), (0.03, 0.058), (0.0, 0.035)]
    ex = unit(1.0, 0.0, -0.4)                   # out to the side and down
    ez = unit(0.0, 1.0, 0.0)                    # back
    k.add("sidefin", slab(out, (0.045, 0.03, 0.112), ex, ez, 0.014), C["body"], "fin{s}", fuse=False, mirror=True)
    # the fluke: two lobes spread level to the sides and back, tipped 35 degrees toward the cameras
    fl = [(0.0, -0.01), (0.03, 0.008), (0.066, 0.038), (0.062, 0.06), (0.03, 0.047), (0.0, 0.03),
          (-0.03, 0.047), (-0.062, 0.06), (-0.066, 0.038), (-0.03, 0.008)]
    a = math.radians(35)
    k.add("fluke", slab(fl, (0, 0.215, 0.126), (math.cos(a), 0, math.sin(a)), (0, 1, 0), 0.014),
          C["body"], "tail", fuse=False)


def eyes(k, state):
    look = eye_look(state, mega.stretchy_open, srgb(C["body"]), srgb(INK), line=0.16)
    hx = k.to(HC)[0]
    m = np.array([-1, 1, 1.0])
    Kit.decal(k, eye_at(k), EYE_N, EYE_HALF, look, eps=0.0018, rings=20, segs=56)
    Kit.decal(k, eye_at(k) * m + (2 * hx, 0, 0), EYE_N * m, EYE_HALF, look, eps=0.0018, rings=20, segs=56)
    k.decals[-1]["mx"] = True


def stretchy(src, dst):
    k = droopy.Turned(src, YAW, coat="scales")
    body(k)
    fins(k)
    droopy.rice(k, c=(0.0, 0.0, 0.05), r=(0.09, 0.1, 0.055))
    k.build(voxel=0.0032, smooth=4, band=0.003, wband=0.02)
    k.eye_states(lambda state: eyes(k, state))
    k.export(dst)


if __name__ == "__main__":
    stretchy(*args())
