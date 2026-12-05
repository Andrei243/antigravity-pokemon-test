# Bidoof sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bidoof.py -- <the export's Bidoof.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, boxy, eye_look, outward, args

src, out = args()
k = Kit(src, coat="fur")

BROWN, CREAM, MUZZLE, RED, WHITE, FOOT, BELLY = "#A8763E", "#F0DC9A", "#5C4538", "#D8404A", "#FAFAF4", "#3A3030", "#D9C9A0"

# The export's joints: body (0, 0.02, 0.3), head (0, -0.1, 0.3), tail (0, 0.3, 0.22), ears (+-0.18, -0.06, 0.54),
# legs (+-0.17, -0.16, 0.1), hind legs (+-0.17, 0.16, 0.1)

# A fat hump whose back stands over the head and comes down behind to the tail (the upper rear half is lowered, the
# more the further back, so the rump's top is within the tail's reach of its joint), and a broad head with a flattish face
def slope(V):
    V = V.copy()
    up = (V[:, 2] > 0) & (V[:, 1] > 0)
    V[up, 2] *= 1 - 0.7 * V[up, 1] ** 2
    return V
k.add("body", ell((0, 0.09, 0.35), (0.27, 0.295, 0.27), deform=slope), BROWN, "body")
k.add("head", ell((0, -0.165, 0.31), (0.225, 0.21, 0.215), deform=boxy(2.6)), BROWN, "head")
# The cheeks' fur: three big lobes a side run together and a small one under the jaw, framing the face
for i, (x, y, z, r) in enumerate([(0.18, -0.175, 0.41, 0.08), (0.215, -0.185, 0.295, 0.105), (0.185, -0.195, 0.175, 0.09),
                                  (0.105, -0.22, 0.135, 0.062)]):
    k.add(f"puff{i}", ell((x, y, z), (r, r, r)), BROWN, "head", mirror=True)
k.add("ear", ell((0.178, -0.10, 0.53), (0.07, 0.064, 0.07)), BROWN, "ear{s}", mirror=True)

# The muzzle, a broad low mound that stands on the face with an edge of its own; the nose a rounded triangle
k.add("muzzle", ell((0, -0.285, 0.24), (0.18, 0.13, 0.105), deform=boxy(2.4)), MUZZLE, "head", fuse=False)
def wedge(V):
    V = V.copy()
    V[:, 0] *= 0.6 + 0.4 * (V[:, 2] + 1) / 2
    return V
k.add("nose", ell((0, -0.397, 0.305), (0.042, 0.024, 0.032), deform=wedge), RED, "head", fuse=False, surface="skin")
# Two teeth and the line between them
for s in (1, -1):
    k.add(f"tooth{s}", ell((0.034 * s, -0.375, 0.14), (0.033, 0.024, 0.055), deform=boxy(5)), WHITE, "head", fuse=False,
          surface="shell")
k.add("toothline", ell((0, -0.398, 0.137), (0.004, 0.004, 0.047), deform=boxy(4)), "#A39E94", "head", fuse=False,
      surface="shell")

# Stubs of legs on their joints, each with a flat dark paw of three short toes
k.add("leg", tube([(0.16, -0.15, 0.15), (0.165, -0.165, 0.062)], [0.064, 0.056]), BROWN, "leg{s}", mirror=True)
k.add("legpaw", ell((0.168, -0.195, 0.034), (0.062, 0.072, 0.034)), FOOT, "leg{s}", mirror=True)
k.add("hind", tube([(0.165, 0.17, 0.17), (0.17, 0.18, 0.062)], [0.068, 0.058]), BROWN, "hind{s}", mirror=True)
k.add("hindpaw", ell((0.175, 0.15, 0.034), (0.064, 0.075, 0.034)), FOOT, "hind{s}", mirror=True)
k.paint(lambda P: inside(P[:, 2] - 0.05, 0.004), FOOT, on=["leg", "hind"])
def toes(name, c, r, bone, splay):
    # Three short pointed toes from the paw's front rim, fanned and turned a little outward
    for i, a in enumerate((-34, 0, 34)):
        a = math.radians(a + splay)
        base = (c[0] + r[0] * 0.72 * math.sin(a), c[1] - r[1] * 0.72 * math.cos(a), 0.027)
        tip = (c[0] + r[0] * 1.14 * math.sin(a), c[1] - r[1] * 1.14 * math.cos(a), 0.017)
        k.add(f"{name}{i}", outward(tube([base, tip], [0.024, 0.011], seg=10, per=4)), FOOT, bone, fuse=False, mirror=True)
toes("legtoe", (0.168, -0.195), (0.062, 0.072), "leg{s}", 12)
toes("hindtoe", (0.175, 0.15), (0.064, 0.075), "hind{s}", 22)

# The tail: three lobes in a clover on the back of the rump, up to its top. They stay within 0.2 of the tail's joint,
# which is low in the rump: the clips turn that bone from 22 degrees down (tired) to 33 up (cheer), and a clover set
# higher, where the drawing has it, is carried into the back by one and off the rump by the other
for i, (x, y, z, r) in enumerate([(0, 0.39, 0.39, 0.085), (0.08, 0.405, 0.295, 0.078), (-0.08, 0.405, 0.295, 0.078)]):
    k.add(f"tail{i}", ell((x, y, z), (r, r, r)), BROWN, "tail")
k.paint(lambda P: inside(P[:, 2] - 0.172), BELLY, on=["body"])

# The pale mask round the eyes: a lobe round each eye and a higher one between them, its foot under the muzzle.
# Each lobe is an ellipse in the patch's plane (x, z from its middle); the outline is the farthest of them along a ray
MASK = (0, -0.375, 0.33)
LOBES = [((0.12, 0.035), (0.072, 0.07)), ((-0.12, 0.035), (0.072, 0.07)), ((0, 0.07), (0.082, 0.066)), ((0, -0.02), (0.18, 0.06)),
         ((0.14, -0.005), (0.05, 0.05)), ((-0.14, -0.005), (0.05, 0.05))]
def mask_edge(th):
    d = np.array([math.cos(th), math.sin(th)])
    far = 0.02
    for c, r in LOBES:
        dc, cc = d / np.array(r), np.array(c) / np.array(r)
        a, b, q = dc @ dc, dc @ cc, cc @ cc - 1
        if b * b - a * q >= 0:
            far = max(far, (b + math.sqrt(b * b - a * q)) / a)
    return far / 0.1
k.decal(MASK, unit(0, -1, 0.1), (0.1, 0.1), CREAM, eps=0.003, outline=mask_edge, rings=18, segs=120)

BLACK, LID = srgb("#17130F"), srgb(CREAM)
def eye(u, v):
    c = np.tile(BLACK, (len(u), 1))
    c[((u - 0.1) / 0.36) ** 2 + ((v - 0.4) / 0.3) ** 2 < 1] = (1, 1, 1)
    return c
de = unit(0.3, -0.95, 0.1)
def eyes(state):
    k.decal((0.12, -0.356, 0.358), de, (0.024, 0.034), eye_look(state, eye, LID, BLACK, line=0.2), eps=0.007, rings=20, segs=56,
            mirror=True)

k.build(voxel=0.008, smooth=8)
k.eye_states(eyes)
k.export(out)
