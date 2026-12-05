# Shinx sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/shinx.py -- <the export's Shinx.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Euler
from sculptkit import Kit, ell, tube, blade, srgb, inside, unit, eye_look, polygon, on_ell, outward, args

src, out = args()
k = Kit(src, coat="fur")

BLUE, BLACK, YELLOW, NOSE, INK = "#68B6E6", "#2E2E38", "#F7C832", "#E8505A", "#24242E"
# The export's joints: body (0, 0.04, 0.3), head (0, -0.14, 0.4), ears (+-0.136, -0.16, 0.632), tail (0, 0.3, 0.34),
# legs (+-0.1, -0.14, 0.28), hind legs (+-0.1, 0.18, 0.28)
H = np.array([0, -0.2, 0.505])          # the head's centre
HR = np.array([0.24, 0.21, 0.212])

# A big round head on a small low body, blue in front and black behind
CH, CR = np.array([0, -0.085, 0.278]), np.array([0.15, 0.175, 0.16])
k.add("head", ell(H, HR), BLUE, "head")
k.add("chest", ell(CH, CR), BLUE, "body")
k.add("rump", ell((0, 0.14, 0.285), (0.142, 0.172, 0.15)), BLACK, "body")

# The tuft on the crown: one broad lick of fur, a third of the head tall, curling back and aside to a point, and a
# small second point behind it (a needle as tall as half the head made the whole model smaller in its cell)
k.add("tuft", tube([(0, -0.2, 0.69), (-0.008, -0.205, 0.765), (0.01, -0.19, 0.825), (0.05, -0.15, 0.859)],
                   [0.07, 0.056, 0.034, 0.011]), BLUE, "head")
k.add("tuft2", tube([(0, -0.14, 0.685), (0, -0.105, 0.745), (0.01, -0.065, 0.78)], [0.046, 0.027, 0.01]),
      BLUE, "head")

# The cheeks' fur: three short broad points a side, low on the cheek under the ear, their roots well inside the head
# (their tips are kept over a voxel thick: thinner, the remesh frays them)
for i, (a, b, r) in enumerate([((0.165, -0.22, 0.445), (0.278, -0.235, 0.405), 0.052),
                               ((0.15, -0.23, 0.4), (0.25, -0.25, 0.335), 0.047),
                               ((0.125, -0.24, 0.36), (0.2, -0.265, 0.288), 0.04)]):
    k.add(f"cheek{i}", blade([a, b], [r, 0.011], (0, 1, 0), 0.8), BLUE, "head", mirror=True)

# Big oval ears on the head's sides, leaning out, their tops a little over the crown; each a shallow dish open to
# the front with a yellow four-pointed star in it. The inner edge is by the ear's joint
EC = np.array([0.295, -0.15, 0.622])
ER = (0, 30, 15)
def dish(V):
    V = V.copy()
    V[:, 1] += 1.5 * V[:, 1] ** 2       # both faces set back at the middle, none at the rim
    return V
k.add("ear", ell(EC, (0.115, 0.036, 0.158), rot=ER, deform=dish), BLUE, "ear{s}", mirror=True)

# Legs, short and sturdy on their joints: blue in front with a yellow band above the paw, black behind with heavier
# thighs; the paws broader than the legs
k.add("leg", tube([(0.1, -0.14, 0.28), (0.1, -0.15, 0.05)], [0.058, 0.052]), BLUE, "leg{s}", mirror=True)
k.add("paw", ell((0.1, -0.178, 0.038), (0.066, 0.08, 0.038)), BLUE, "leg{s}", mirror=True)
k.add("thigh", ell((0.085, 0.17, 0.25), (0.075, 0.095, 0.105)), BLACK, "hind{s}", mirror=True)
# (the hind legs and paws stand just inside the front ones' outline: a hair wider, they showed from the front as
# black studs on the front legs' bands)
k.add("hind", tube([(0.1, 0.18, 0.25), (0.1, 0.17, 0.05)], [0.054, 0.048]), BLACK, "hind{s}", mirror=True)
k.add("hpaw", ell((0.1, 0.148, 0.037), (0.052, 0.072, 0.037)), BLACK, "hind{s}", mirror=True)
# The band, painted by place with an edge near a voxel (by on= its lower edge blurred where the paw comes in, and
# with an edge far under a voxel it was ragged)
k.paint(lambda P: inside(np.abs(P[:, 2] - 0.097) - 0.019, 0.0045) * (P[:, 1] < -0.07)
        * (np.abs(np.abs(P[:, 0]) - 0.1) < 0.075), YELLOW)

# Black points of fur: one a side on the shoulder where the blue meets the black, and three round the tail's root.
# Short broad cones (as needles they read as whiskers, and long ones as horns from behind), their roots inside the
# body and wide enough to break its surface a little
for i, (a, b, r) in enumerate([((0.075, 0.07, 0.35), (0.13, 0.15, 0.432), 0.045),
                               ((0.07, 0.2, 0.34), (0.13, 0.315, 0.377), 0.058)]):
    k.add(f"spike{i}", blade([a, b], [r, 0.011], (0, 0, 1), 0.85), BLACK, "body", mirror=True)
k.add("spike2", blade([(0, 0.2, 0.375), (0, 0.325, 0.442)], [0.058, 0.011], (1, 0, 0), 0.85), BLACK, "body")
# The black behind meets the blue in a crisp line
# Painted on both sides of the line, over every part there, with an edge under a voxel: the body's two parts blend
# their colours over a band where they meet, and a paint kept to some parts by on= is ragged where others come in
# (a smooth line, leaning forward toward the top; the black spikes make the fur's ragged edge, a zigzag of paint
# only looked torn)
def behind(P):
    return 0.05 - 0.12 * (P[:, 2] - 0.3) - P[:, 1]
BODY = lambda P: (P[:, 2] > 0.12) * (P[:, 2] < 0.49) * (P[:, 1] > -0.12)
k.paint(lambda P: inside(behind(P), 0.0025) * BODY(P), BLACK)
k.paint(lambda P: inside(-behind(P), 0.0025) * BODY(P) * (P[:, 1] < 0.12), BLUE)

# The thin black tail: it sags from its root, then sweeps back, out to the right and up to a yellow four-pointed
# star held at the head's mid height
# The star is beside the body on the +X side, behind the ear and the cheek from the front and clear of them from
# both boards (raised straight up it stood behind the head and showed over it from the front). It lies on the
# diagonal both board cameras see broad, so its reach is what the board measures: it is taller than wide, as the
# ears' stars are
S = np.array([0.242, 0.42, 0.478])     # the star's middle
k.add("tail", tube([(0, 0.27, 0.36), (0.035, 0.37, 0.345), (0.105, 0.44, 0.355), (0.18, 0.45, 0.405),
                    S + (-0.012, -0.008, -0.022)], [0.026, 0.024, 0.022, 0.019, 0.014]), BLACK, "tail")
# Four broad flat cones from one middle, the upright pair longer, the whole leaning out a little, and a low dome
# over the middle where their roots cross: straight edges to four sharp tips, as the ears' stars have (one ball
# pinched into a star had a knife's rim that the light frayed)
sh, sn = np.array([0.819, 0.574, 0]), np.array([0.574, -0.819, 0])     # the star's level direction and its normal
lean = math.radians(10)
su = math.cos(lean) * np.array([0, 0, 1.0]) + math.sin(lean) * sh
so = math.cos(lean) * sh - math.sin(lean) * np.array([0, 0, 1.0])
for i, (d, n) in enumerate([(su, 0.116), (-su, 0.116), (so, 0.086), (-so, 0.086)]):
    k.add(f"star{i}", outward(blade([S, S + d * n], [0.048, 0.005], sn, 0.55)), YELLOW, "tail", fuse=False,
          surface="shell")
k.add("star4", ell(S, (0.029, 0.05, 0.05), rot=(-10, 0, -55)), YELLOW, "tail", fuse=False, surface="shell")

# The ears' stars, crisp
STAR = polygon([(0, 1), (0.22, 0.22), (0.8, 0), (0.22, -0.22), (0, -1), (-0.22, -0.22), (-0.8, 0), (-0.22, 0.22)])
m = np.array(Euler([math.radians(a) for a in ER]).to_matrix())
en = m @ np.array([0, -1.0, 0]); eu = m @ np.array([0, 0, 1.0])
k.decal(EC + en * 0.03, en, (0.085, 0.122), YELLOW, up=eu, eps=0.003, outline=STAR, rings=10, segs=64, mirror=True)

# The black collar under the chin: a band across the chest with three shallow points below it
# One patch, so its outline must be seen whole from the patch's own middle (polygon takes the first edge a ray
# from there meets): the middle is in the band, well above the notches, and the points are shallow. With the
# middle down among the points, the centre point hid the two beside it and the collar was a band and one tooth
COLLAR = polygon([(-1, 0.3), (1, 0.3), (1, -0.35), (0.74, -0.95), (0.34, -0.55), (0, -1), (-0.34, -0.55),
                  (-0.74, -0.95), (-1, -0.35)])
pc, _ = on_ell(CH, CR, (0, -1, 0.1))
k.decal(pc, unit(0, -1, -0.12), (0.118, 0.072), BLACK, eps=0.004, outline=COLLAR, rings=12, segs=96)

# The face as the design lays it out: a tiny red nose between the eyes at their middle's height, and a thin smile
# level with their lower edge
pn, _ = on_ell(H, HR, (0, -1, -0.08))
k.add("nose", ell(pn, (0.018, 0.009, 0.012)), NOSE, "head", fuse=False, surface="skin")
CB, CI = srgb(BLUE), srgb(INK)
def smile(u, v):
    c = np.tile(CB, (len(u), 1))
    c[(np.abs(v - (-0.3 + 0.7 * u * u)) < 0.19) & (np.abs(u) < 0.92)] = CI
    return c
pm, nm = on_ell(H, HR, (0, -1, -0.32))
k.decal(pm, nm, (0.05, 0.024), smile, eps=0.003, rings=16, segs=64)

# The eyes: tall ovals set wide, a thin dark rim, the big yellow iris filling the eye but for a crescent of white on
# the outer side, a darker ring in it. The ring is round the patch's own middle, not the iris's a hair inward of it:
# it then runs along the patch's rings of points and is drawn clean, where across them it wobbled
WHITE, IRIS, RING = np.array([1.0, 1.0, 1.0]), srgb(YELLOW), srgb("#C08A18")
def eye(u, v):
    c = np.tile(WHITE, (len(u), 1))
    rp = np.sqrt(u * u + v * v)
    c[((u + 0.17) / 0.75) ** 2 + (v / 0.87) ** 2 < 1] = IRIS
    c[(rp > 0.39) & (rp < 0.56)] = RING
    c[rp > 0.927] = CI
    return c
E, de = on_ell(H, HR, (0.54, -0.84, -0.02))
def eyes(state):
    k.decal(E, de, (0.05, 0.068), eye_look(state, eye, CB, CI), eps=0.007, rings=24, segs=64, mirror=True)

k.build(voxel=0.0075)
k.eye_states(eyes)
k.export(out)
