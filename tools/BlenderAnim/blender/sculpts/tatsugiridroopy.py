# Tatsugiri-Droopy sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tatsugiridroopy.py -- <the export's .glb> <out.glb>
#
# A form that is another body of its base (tatsugiri.py, the Curly Form): the same kind of fish on a cushion of rice,
# made the base's way (a centre line of tubes, a round head, eyes that are patches at the snout's front), but its own
# shape. Its colours, its sad face and its parts are those of the Droopy fish of the Megas (tatsugiricurlymega.py's
# DROOPY, droopy_open, D_EYE_HALF, its frill and its fin), so that the form and its Mega are one fish.
#
# From the references: a long hot-pink fish slumped over a tall ruffled cushion of rice. Its round head lies forward of
# the rice, level, two large white eyes at its front with dark pupils under heavy sad lids; its body arches over the
# rice's top and its rear hangs down behind, trailing a tail that ends in a two-lobed fluke near the ground. A white
# curled flipper hooks down from each side of its rear. No mouth, no dorsal fin.
# Largest masses, in the pictures and here: the fish (0.92 of the length, its thickness 0.27 of the height), the rice
# (0.47 of the length, nearly the whole height), the head (0.39 of the height across, a little larger here).
#
# The skeleton: body (0, 0, 0.136), head (0, -0.005, 0.181), tail (0, 0.01, 0.091), finR/L (+-0.035, 0, 0.126).
# The head and the front of the line go on the head, the arch on the body, the hanging rear and the fluke on the tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, srgb, inside, unit, eye_look, outward, lumpy, args, sibling

mega = sibling("tatsugiricurlymega")
C = mega.DROOPY
RICE, INK, WHITE = mega.RICE, mega.INK, mega.WHITE

# The centre line (y, z) with its radius, head to tail tip
LINE = [(-0.155, 0.142, 0.044), (-0.1, 0.165, 0.044), (-0.04, 0.18, 0.043), (0.02, 0.178, 0.041),
        (0.075, 0.16, 0.038), (0.12, 0.128, 0.032), (0.155, 0.094, 0.025), (0.19, 0.072, 0.019), (0.215, 0.064, 0.015)]
HC, HR = np.array([0.0, -0.165, 0.14]), np.array([0.056, 0.064, 0.056])
EYE_N = unit(0.6, -0.78, 0.06)
EYE_AT = HC + EYE_N * HR * 0.97
EYE_HALF = (mega.D_EYE_HALF[0] * 1.1, mega.D_EYE_HALF[1] * 1.15)


class Turned(Kit):
    """A kit whose fish is laid out straight along -Y and turned about Z by yaw degrees as it is added (its parts,
    paints and patches, a mirrored pair mirrored first): the fish then lies along the board's diagonal, head to the
    front-left and tail to the back-right, where both cameras see its length. What is added with turn=False stays."""
    def __init__(self, src, yaw, **kw):
        super().__init__(src, **kw)
        a = math.radians(yaw)
        self.R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])

    def to(self, V):
        return np.asarray(V, float) @ self.R.T

    def add(self, name, shape, color, bone, fuse=True, mirror=False, glow=None, surface=None, carve=False, turn=True):
        V, F = shape
        if not turn:
            return super().add(name, shape, color, bone, fuse=fuse, mirror=mirror, glow=glow, surface=surface, carve=carve)
        if not mirror:
            return super().add(name, (self.to(V), F), color, bone, fuse=fuse, glow=glow, surface=surface, carve=carve)
        for side in (0, 1):
            VV = V if side == 0 else V * np.array([-1, 1, 1.0])
            FF = F if side == 0 else [f[::-1] for f in F]
            super().add(name + "RL"[side], (self.to(VV), FF), color, bone.format(s=self.sides[side]), fuse=fuse,
                        glow=glow, surface=surface, carve=carve)

    def paint(self, mask, color, on=None):
        super().paint(lambda P: mask(P @ self.R), color, on=on)

    def decal(self, center, normal, half, color, up=(0, 0, 1), mirror=False, **kw):
        super().decal(self.to(center), self.to(normal), half, color, up=self.to(up), **kw)
        if mirror:
            m = np.array([-1, 1, 1.0])
            super().decal(self.to(np.array(center, float) * m), self.to(np.array(normal, float) * m), half, color,
                          up=self.to(np.array(up, float) * m), **kw)
            self.decals[-1]["mx"] = True


YAW = -19.0


def rice(k,c=(0.0, 0.02, 0.072), r=(0.09, 0.105, 0.074), name="rice"):
    """The cushion of rice: a lumpy pillow, loose (the base's own way, larger)."""
    k.add(name, outward(ell(c, r, deform=lumpy(7, 3, 0.08), sub=4)), RICE, "root", fuse=False, surface="cloth",
          turn=False)


def body(k):
    pts = [(0, y, z) for y, z, _ in LINE]
    rad = [r for _, _, r in LINE]
    k.add("neck", tube(pts[:3], rad[:3], seg=28), C["body"], "head")
    k.add("trunk", tube(pts[2:6], rad[2:6], seg=28), C["body"], "body")
    k.add("tail", tube(pts[5:], rad[5:], seg=28), C["body"], "tail")
    # the head where the turned line puts it, but itself not turned: its face looks straight ahead, so that the front
    # camera sees both eyes
    k.add("head", ell(head_at(k), HR, sub=5), C["body"], "head", turn=False)

    # the eyes' ground: the body's colour round each eye, so that a shut eye matches it
    def ground(P):
        m = np.zeros(len(P))
        for s in (1, -1):
            c = eye_at(k) * np.array([s, 1, 1]) + head_at(k) * np.array([1 - s, 0, 0])
            m = np.maximum(m, inside(np.linalg.norm(P - c, axis=1) - 0.032, 0.003))
        return m
    Kit.paint(k, ground, C["body"], on=["head"])


def head_at(k):
    return k.to(HC)


def eye_at(k):
    return head_at(k) + EYE_N * HR * 0.97


def flippers(k):
    """The white curled flipper hooking down from each side of the rear."""
    k.add("flipper", tube([(0.03, 0.06, 0.168), (0.05, 0.078, 0.15), (0.056, 0.1, 0.124), (0.046, 0.112, 0.108)],
                          [0.016, 0.015, 0.012, 0.009], seg=16), C["frill"], "body", fuse=False,
          mirror=True)


def fluke(k):
    """The two-lobed fluke at the tail's tip, its plane turned out to +X (the Mega's outline, a little larger)."""
    ex = unit(math.sin(math.radians(40)), math.cos(math.radians(40)), 0)
    fin = [(x * 1.15, z * 1.15) for x, z in [(-0.004, -0.012), (0.03, -0.03), (0.062, -0.034), (0.048, -0.012),
                                              (0.04, 0.0), (0.056, 0.018), (0.066, 0.04), (0.03, 0.026),
                                              (-0.004, 0.012)]]
    k.add("tailfin", slab(fin, (0.0, 0.21, 0.066), ex, (0, 0, 1), 0.013), C["fin"], "tail", fuse=False)


def eyes(k, state):
    look = eye_look(state, mega.droopy_open, srgb(C["body"]), srgb(INK), line=0.16)
    # about the head's own middle (which the turned line has moved off x = 0), not turned
    hx = head_at(k)[0]
    m = np.array([-1, 1, 1.0])
    Kit.decal(k, eye_at(k), EYE_N, EYE_HALF, look, eps=0.0018, rings=20, segs=56)
    Kit.decal(k, eye_at(k) * m + (2 * hx, 0, 0), EYE_N * m, EYE_HALF, look, eps=0.0018, rings=20, segs=56)
    k.decals[-1]["mx"] = True


def droopy(src, dst):
    k = Turned(src, YAW, coat="scales")
    body(k)
    flippers(k)
    fluke(k)
    rice(k)
    k.build(voxel=0.0032, smooth=4, band=0.003, wband=0.02)
    k.eye_states(lambda state: eyes(k, state))
    k.export(dst)


if __name__ == "__main__":
    droopy(*args())
