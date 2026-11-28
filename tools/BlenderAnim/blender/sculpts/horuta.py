# Horuta (Carpathia No. 10192) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/horuta.py -- <the export's Horuta.glb> <out.glb>
#
# The design, from the project's picture (docs/art/reference/gemini/carpathia/10192-Horuta.jpg): three small round
# cream bear-like creatures alike in all but their clothes, dancing the hora in a ring, each holding its neighbours'
# hands: a big round head (some two fifths of each), small round ears with a tan lining, a small dark nose, rosy
# cheeks, a wide open smiling mouth; a round body on short thick legs; one in a red waistcoat open over an embroidered
# white shirt (on `body`, at the front), one in a yellow top and one in a blue one, each with an embroidered hem.
# Two of the three have happy closed eyes and the blue one round open eyes. A little glowing point floats in the
# middle of the ring. The picture shows them mid-step; here every foot is down.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, eye_look, args

# The picture's colours, sampled
FUR, SHADE, LINING, NOSE, CHEEK = "#F6E9C7", "#E9D7B2", "#D9A88E", "#5E4034", "#EFA88C"
MOUTH, MOUTHIN, TONGUE, INK, GLINT = "#5A2222", "#8E3434", "#E97C7C", "#2A1C18", "#FFFFFF"
SHIRT, GOLD, GREEN, RED2, GLOW = "#F7F1E6", "#E2B23A", "#3E8E4A", "#C8393B", "#FFD86A"
# Each dancer: (bone, its colour, its hem's trim, its embroidery, eyes open in the open state)
DANCERS = [("body", "#88212C", GOLD, GREEN, False), ("dancer1", "#295093", GOLD, RED2, True),
           ("dancer2", "#F5C42A", RED2, GREEN, False)]
BODY_R = np.array([0.112, 0.104, 0.118])    # each dancer's body (side, front, up)
HEAD_R = np.array([0.122, 0.112, 0.106])
BZ, HZ = 0.15, 0.318
RING, LEAN = 0.148, 0.2           # the ring's radius at the feet; how far each leans in, a share of the height


def hit(shape, o, d):
    V, F = shape
    h = BVHTree.FromPolygons(V.tolist(), F).ray_cast(Vector(o), Vector(unit(*d)))
    return np.array(h[0])


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    s = 0.853 * w + 0.522 * l
    span = max(np.ptp(V @ np.array([0.853, 0.522, 0])), np.ptp(V @ np.array([0.853, -0.522, 0])))
    reach = 2 * np.hypot(V[:, 0], V[:, 1]).max()
    seen = 2 * np.abs(V @ np.array([0.853, 0.522, 0])).max()
    print(f"BOARD: height {h:.3f} width {w:.3f} length {l:.3f}; corners {s:.3f} of square {sq:.3f} = {s / sq:.2f};"
          f" true span {span:.3f} = {span / sq:.2f}; twice the farthest reach from the origin {reach:.3f} = {reach / sq:.2f};"
          f" twice the farthest reach from the origin along the camera's right {seen:.3f} = {seen / sq:.2f}")


def round_eye(ink=INK, glint=GLINT):
    K, G = srgb(ink), srgb(glint)
    def look(u, v):
        c = np.tile(K, (len(u), 1))
        c[((u - 0.25) / 0.33) ** 2 + ((v - 0.3) / 0.33) ** 2 < 1] = G
        return c
    return look


class Dancer:
    """One of the three, placed by its foot's middle and the way it faces; every part on its own bone."""
    def __init__(self, k, i, bone, at, f):
        self.k, self.p, self.bone = k, f"c{i}", bone
        self.at = np.array([at[0], at[1], 0.0])
        self.f = unit(f[0], f[1], 0)
        self.r = np.cross((0, 0, 1.0), self.f)          # its own right (u of a patch laid facing f)
        yaw = math.degrees(math.atan2(self.f[0], -self.f[1]))
        self.rot = (0, 0, yaw)

    def P(self, side, fwd, up):
        # Each leans in toward the ring's middle, a little more the higher the point
        inward = -self.at / max(np.linalg.norm(self.at), 1e-9)
        return self.at + self.r * side + self.f * fwd + np.array([0, 0, up]) + inward * LEAN * up

    def build(self, colour, trim, stitch):
        k, p, b = self.k, self.p, self.bone
        # The body: round, fullest low; short thick legs fused under it; a little tail
        def pear(V):
            V = V.copy()
            s = 1 + 0.07 * np.clip(-V[:, 2], 0, 1) - 0.08 * np.clip(V[:, 2], 0, 1)
            V[:, 0] *= s; V[:, 1] *= s
            return V
        k.add(p + "body", ell(self.P(0, 0, BZ), BODY_R[[0, 1, 2]], rot=self.rot, deform=pear), FUR, b)
        k.add(p + "tail", ell(self.P(0, -0.1, 0.1), (0.03, 0.03, 0.03)), FUR, b)
        for s in (1, -1):
            k.add(p + "thigh", ell(self.P(0.055 * s, 0.005, 0.07), (0.052, 0.054, 0.058)), FUR, b)
            k.add(p + "foot", ell(self.P(0.054 * s, 0.03, 0.024), (0.042, 0.054, 0.025), rot=self.rot), FUR, b)
        # The head: big and round, round ears on its corners
        self.HEAD = ell(self.P(0, 0.008, HZ), HEAD_R, rot=self.rot)
        k.add(p + "head", self.HEAD, FUR, b)
        for s in (1, -1):
            E = ell(self.P(0.088 * s, -0.004, HZ + 0.082), (0.036, 0.022, 0.034), rot=self.rot)
            k.add(p + "ear", E, FUR, b)
            # The lining is paint on the ear's own front, so that it lands on no neighbour behind it
            n = unit(*(self.r * 0.25 * s + self.f))
            ec = hit(E, self.P(0.088 * s, -0.004, HZ + 0.082) + n * 0.2, -n)
            k.paint(lambda P, ec=ec: inside(np.linalg.norm(P - ec, axis=1) - 0.019, 0.003), LINING, on=[p + "ear"])
        # Paint the clothes: a waistcoat or top from the shoulders to the hem, the hem's trim and a row of embroidery
        at, f, r = self.at, self.f, self.r
        def local(P):
            q = P - at
            return q @ r, q @ f, P[:, 2]
        def clothes(P):
            x, y, z = local(P)
            near = inside(np.hypot(x, y) - 0.17)
            return near * inside(z - 0.252, 0.003) * inside(0.083 - z, 0.003)
        k.paint(clothes, colour, on=[p + "body"])
        def hem(P):
            x, y, z = local(P)
            return inside(np.hypot(x, y) - 0.17) * inside(np.abs(z - 0.09) - 0.006, 0.002)
        k.paint(hem, trim, on=[p + "body"])
        def motifs(P):
            x, y, z = local(P)
            a = np.arctan2(x, y)
            row = inside(np.abs(z - 0.112) - 0.009, 0.002) * (np.cos(a * 11) > 0.35)
            return inside(np.hypot(x, y) - 0.17) * row
        k.paint(motifs, stitch, on=[p + "body"])
        self.colour = colour

    def shirt(self):
        """The red waistcoat open at the front over a white shirt with a row of embroidery down its middle."""
        k, p = self.k, self.p
        at, f, r = self.at, self.f, self.r
        def local(P):
            q = P - at
            return q @ r, q @ f, P[:, 2]
        def opening(P):
            x, y, z = local(P)
            w = 0.012 + 0.32 * np.clip(z - 0.09, 0, 1)
            return inside(np.abs(x) - w, 0.002) * (y > 0.04) * inside(z - 0.252, 0.003) * inside(0.098 - z, 0.003)
        k.paint(opening, SHIRT, on=[p + "body"])
        def flowers(P):
            x, y, z = local(P)
            m = np.zeros(len(P))
            for zz, col in ((0.2, 0), (0.16, 1), (0.125, 0)):
                m = np.maximum(m, inside(np.hypot(x, z - zz) - 0.0085, 0.002) * (y > 0.04))
            return m
        k.paint(flowers, GREEN, on=[p + "body"])
        k.paint(lambda P: inside(np.abs((P - at) @ r) - 0.004, 0.0015) * ((P - at) @ f > 0.04)
                * inside(np.abs(P[:, 2] - 0.165) - 0.012, 0.002), RED2, on=[p + "body"])
        def trim(P):
            x, y, z = local(P)
            w = 0.012 + 0.32 * np.clip(z - 0.09, 0, 1)
            return inside(np.abs(np.abs(x) - w - 0.005) - 0.004, 0.0015) * (y > 0.04) * inside(z - 0.252, 0.003) \
                * inside(0.083 - z, 0.003)
        k.paint(trim, GOLD, on=[p + "body"])

    def arms(self, hands):
        """Short thick arms from the shoulders to the hands it holds."""
        k, p, b = self.k, self.p, self.bone
        for j, h in enumerate(hands):
            h = np.array(h, float)
            d = h - self.P(0, 0, 0.2)
            d[2] = 0; d /= np.linalg.norm(d)
            sh = self.P(0, 0, 0.205) + d * 0.078
            mid = (sh + h) / 2 + (0, 0, -0.012)
            k.add(f"{p}arm{j}", tube([sh, mid, h], [0.038, 0.034, 0.031]), FUR, b)

    def face(self):
        k, p, b = self.k, self.p, self.bone
        H = self.P(0, 0.008, HZ)
        # A small dark nose, rosy cheeks and a wide open smiling mouth (in every state)
        n = unit(*(self.f + np.array([0, 0, -0.05])))
        NC = hit(self.HEAD, H + n * 0.4, -n)
        k.add(p + "nose", ell(NC - n * 0.003, (0.014, 0.01, 0.009), rot=self.rot), NOSE, b, fuse=False,
              surface="plastic")
        for s in (1, -1):
            d = unit(*(self.f + self.r * 0.62 * s + np.array([0, 0, -0.32])))
            k.decal(hit(self.HEAD, H + d * 0.4, -d), d, (0.021, 0.014), CHEEK, eps=0.003, rings=8, segs=40)
        d = unit(*(self.f + np.array([0, 0, -0.52])))
        def mouth(u, v):
            c = np.tile(srgb(MOUTH), (len(u), 1))
            inner = (v < 0.62 - 0.0 * u) & (np.hypot(u / 0.82, (v - 0.55) / 1.25) < 1)
            c[~((v < 0.75) & (np.hypot(u, (v - 0.55) / 1.45) < 1))] = srgb(FUR)
            c[inner] = srgb(MOUTHIN)
            c[inner & (np.hypot(u / 0.5, (v + 0.45) / 0.35) < 1)] = srgb(TONGUE)
            return c
        k.decal(hit(self.HEAD, H + d * 0.4, -d), d, (0.03, 0.026), mouth, eps=0.0032, rings=12, segs=48,
                up=unit(*(np.array([0, 0, 1.0]) + self.f * 0.5)))
        # Where the eyes go
        self.eyes = []
        for s in (1, -1):
            d = unit(*(self.f + self.r * 0.46 * s + np.array([0, 0, 0.14])))
            self.eyes.append((s, hit(self.HEAD, H + d * 0.4, -d), d))

    def lay(self, state, open_eyes):
        look = round_eye()
        if state == "Open" and not open_eyes:
            f = eye_look("Smile", look, srgb(FUR), srgb(INK), line=0.22)
        else:
            f = eye_look(state, look, srgb(FUR), srgb(INK), line=0.2)
        for s, C, d in self.eyes:
            fn = (lambda u, v, f=f: f(u, v)) if s > 0 else (lambda u, v, f=f: f(-u, v))
            self.k.decal(C, d, (0.026, 0.028), fn, eps=0.0035, rings=20, segs=56)


def horuta(src, out):
    k = Kit(src, coat="fur")
    # A tight ring round the origin: the red one at the front a little left of the middle, facing the front
    # camera, the blue behind it on the right, the yellow behind on the left, so that no head stands behind another
    cam, right = np.array([0.522, -0.853]), np.array([0.853, 0.522])
    places = {bone: RING * (math.cos(math.radians(a)) * cam + math.sin(math.radians(a)) * right)
              for bone, a in (("body", -12.0), ("dancer1", 108.0), ("dancer2", -132.0))}
    dancers = []
    for i, (bone, colour, trim, stitch, opens) in enumerate(DANCERS):
        at = np.array(places[bone])
        out_ = at / np.linalg.norm(at)
        f = out_ + cam * 1.1
        d = Dancer(k, i, bone, at, f)
        d.build(colour, trim, stitch)
        dancers.append(d)
    dancers[0].shirt()
    # The paws meet close between each pair, at chest height, a little out from the middle of the two chests
    hand = {}
    for a, b in ((0, 1), (1, 2), (2, 0)):
        ca, cb = dancers[a].P(0, 0, 0.2), dancers[b].P(0, 0, 0.2)
        m = (ca + cb) / 2
        m[:2] *= 1.18
        hand[(a, b)] = m
    for i, d in enumerate(dancers):
        mine = [hand[key] for key in hand if i in key]
        d.arms(mine)
    for (a, b), h in hand.items():
        k.add(f"hands{a}{b}", ell(h, (0.036, 0.034, 0.034)), FUR, dancers[a].bone)
    for d in dancers:
        d.face()
    # The little glowing point in the ring's middle
    k.add("light", ell((0.0, -0.01, 0.235), (0.024, 0.024, 0.03)), GLOW, "root", fuse=False, glow=GLOW,
          surface="plastic")

    k.build(voxel=0.0055, band=0.004, wband=0.04)
    board(k.ob)

    def lay(state):
        for d, (_, _, _, _, opens) in zip(dancers, DANCERS):
            d.lay(state, opens)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    horuta(*args())
