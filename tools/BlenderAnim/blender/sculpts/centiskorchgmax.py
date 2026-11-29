# Centiskorch-Gmax sculpted from nothing on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/centiskorchgmax.py -- <the export's .glb> <out.glb>
#
# Centiskorch (centiskorch.py, grown from sizzlipede.py: its red, its yellow eyes cut by an angry brow, its dark
# claws) as its Gigantamax form, from the two pictures: no longer round, its body is one immense flat band, a belt of
# fire some eight times as long as the model is tall, wider than tall overall. Its face is gold-orange marked with
# yellow rings, one set to every few segments, its back and its edges red, thin dark seams across it between the
# segments, yellow flecks on the back, and short dark spikes all along both edges. From the tail's end, which trails
# low in waves, it runs into a coil and rises through it to the small hooded head at the top, the mouth open and
# glowing, dark spikes on the hood. Masses, largest first, from the pictures (shares of the height): the coil (the
# band some 0.12 wide), the waving tail (nearly half the width), the head (twice the band's width), the spikes. The
# crimson clouds hang in open air over the low coil, inside the footprint (the pictures trail them from the tail
# tip, past the footprint, and the game's sculptor has them on the head). Left out: the lightning and the flames.
# Skeleton: body and tail (0.3, 0.2, 0.06), seg1 to seg10 a rising spiral, head (0, -0.12, 0.86): the band runs
# through each joint in turn, the length from a joint to the next on that joint's bone, the tail's waves on "tail".
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, ribbon, spline, frames, srgb, inside, unit, outward, args,
                       sibling, max_cloud, MAX_RED)

sz = sibling("sizzlipede")
ck = sibling("centiskorch")
RED, EDGE, GOLD, RING, SEAM, SPIKE = "#D8322A", "#B0201E", "#F2A52A", "#FCE25A", "#8E1C1A", ck.LEG
MOUTH = "#FF6A1E"

# the band's centre line, from the tail's tip to the neck: the tail waving out to +X, then through each joint of the
# skeleton's rising spiral in turn (each point within a band's width of its joint, a little out from the spiral's axis)
TAIL = [(0.79, 0.1, 0.14), (0.71, 0.12, 0.078), (0.63, 0.14, 0.16), (0.54, 0.16, 0.08), (0.44, 0.2, 0.13)]
JOINTS = [("body", (0.3, 0.2, 0.085)), ("seg1", (0.214, 0.064, 0.08)), ("seg2", (0.062, -0.06, 0.085)),
          ("seg3", (-0.16, -0.08, 0.15)), ("seg4", (-0.26, 0.02, 0.29)), ("seg5", (-0.2, 0.135, 0.41)),
          ("seg6", (0.0, 0.17, 0.5)), ("seg7", (0.2, 0.085, 0.57)), ("seg8", (0.25, -0.025, 0.67)),
          ("seg9", (0.17, -0.1, 0.79)), ("seg10", (0.05, -0.14, 0.84))]
LINE = TAIL + [p for _, p in JOINTS] + [(0.0, -0.15, 0.85)]
WIDTH, THICK = 0.145, 0.038
FACE = (0.52, -0.85, 0.17)
BONES = ["tail"] + [b for b, _ in JOINTS]
HC, HR = np.array([0.0, -0.21, 0.865]), np.array([0.105, 0.12, 0.08])


class Band:
    def __init__(self):
        self.P = spline(LINE, per=12)
        T = np.gradient(self.P, axis=0)
        self.T = T / np.linalg.norm(T, axis=1, keepdims=True)
        # the face looks at the front camera where the band rises, and where it lies low it lies nearly flat, tilted
        # some 35 degrees up toward the cameras (never along the band, so it never turns edge-on)
        cam, low = np.array(FACE) / np.linalg.norm(FACE), unit(0.3, -0.5, 0.81)
        w = np.clip((self.P[:, 2] - 0.16) / 0.2, 0, 1)[:, None]
        w = w * w * (3 - 2 * w)
        Fd = low * (1 - w) + cam * w
        B = Fd - self.T * (Fd * self.T).sum(1, keepdims=True)
        self.B = B / np.linalg.norm(B, axis=1, keepdims=True)
        self.A = np.cross(self.B, self.T)
        self.cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.P, axis=0), axis=1))])
        self.L = float(self.cum[-1])
        # the width narrows toward the tail's tip and a little toward the neck
        s = self.cum / self.L
        self.W = WIDTH * np.interp(s, [0, 0.06, 0.25, 0.9, 1.0], [0.55, 0.8, 1.0, 1.0, 0.85])
        # where each bone's length begins: at the line's nearest point to its joint (the tail's at the tip)
        self.cuts = [0.0] + [float(self.cum[int(np.argmin(((self.P - np.array(p)) ** 2).sum(1)))]) for _, p in JOINTS]
        self.cuts.append(self.L)

    def at(self, d):
        """Point, tangent, side, face and width at the arc length d."""
        i = int(np.clip(np.searchsorted(self.cum, d), 0, len(self.P) - 1))
        return self.P[i], self.T[i], self.A[i], self.B[i], float(self.W[i])

    def place(self, Q):
        j = np.concatenate([((Q[a:a + 3000, None, :] - self.P[None]) ** 2).sum(2).argmin(1)
                            for a in range(0, len(Q), 3000)])
        R = Q - self.P[j]
        return j, (R * self.A[j]).sum(1), (R * self.B[j]).sum(1), self.cum[j] + (R * self.T[j]).sum(1)

    def add(self, k):
        edges = self.cuts
        for i, bone in enumerate(BONES):
            sel = (self.cum >= edges[i] - 0.03) & (self.cum <= edges[i + 1] + 0.03)
            idx = np.nonzero(sel)[0]
            P = self.P[idx]
            # ribbon's own frame along this length, and the twist that turns it to the band's face at each point
            T, A, B = frames(P)
            tw = np.degrees(np.arctan2(-(A * self.B[idx]).sum(1), (B * self.B[idx]).sum(1)))
            k.add(f"band{i:02d}", ribbon(P, self.W[idx], thick=THICK, twist=tw, per=1), RED, bone)

    def bone_at(self, d):
        return BONES[int(np.clip(np.searchsorted(self.cuts, d, side="right") - 1, 0, len(BONES) - 1))]


def paints(k, band):
    def face(Q):
        j, a, b, d = band.place(Q)
        w = band.W[j]
        return inside(-b + THICK * 0.18, 0.003) * inside(np.abs(a) - (w / 2 - 0.014), 0.003)
    k.paint(face, GOLD, on=["band"])
    def edge_line(Q):
        j, a, b, d = band.place(Q)
        w = band.W[j]
        return inside(-b + THICK * 0.18, 0.003) * inside(np.abs(np.abs(a) - (w / 2 - 0.018)) - 0.004, 0.002)
    k.paint(edge_line, EDGE, on=["band"])
    def seams(Q):
        j, a, b, d = band.place(Q)
        f = (d / 0.105) % 1.0
        g = np.minimum(f, 1 - f) * 0.105
        return inside(g - 0.0028, 0.0012) * (d > 0.06) * (d < band.L - 0.04)
    k.paint(seams, SEAM, on=["band"])
    def flecks(Q):
        """The yellow flecks on the red back, one to two segments, each side of the middle in turn."""
        j, a, b, d = band.place(Q)
        w = band.W[j]
        f = (d / 0.42) % 1.0
        side = np.where(f < 0.5, 1.0, -1.0)
        du = (np.where(f < 0.5, f - 0.25, f - 0.75)) * 0.42
        r = np.sqrt(du ** 2 + (a - side * w * 0.2) ** 2)
        return inside(b + THICK * 0.18, 0.003) * inside(r - 0.011, 0.003) * (d > 0.15)
    k.paint(flecks, RING, on=["band"])


def rings(k, band):
    """The yellow rings on the face, two to a ring mark and a dot in the middle, every few segments."""
    G, Y = srgb(GOLD), srgb(RING)
    def look(u, v):
        r = np.sqrt(u * u + v * v)
        c = np.tile(G, (len(u), 1))
        c[(r > 0.72) & (r < 0.92)] = Y
        c[(r > 0.36) & (r < 0.54)] = Y
        c[r < 0.16] = Y
        return c
    for d in np.arange(0.22, band.L - 0.15, 0.21):
        p, t, a, b, w = band.at(d)
        # only where the face is flat over the ring's whole reach, or its patch streaks onto another coil
        if min(np.dot(b, band.at(d + e)[3]) for e in (-0.05, 0.05)) < 0.96:
            continue
        # nor where another coil lies over the face (the patch is cast from out along its normal and lands on the
        # first surface its rays meet)
        ray = p[None] + b[None] * np.linspace(0.01, 0.4, 30)[:, None]
        far = np.abs(band.cum - d) > 0.2
        if (np.linalg.norm(ray[:, None, :] - band.P[far][None], axis=2) < WIDTH * 0.75).any():
            continue
        k.decal(p + b * THICK * 0.5, b, (w * 0.36, w * 0.36), look, up=t, eps=0.003, rings=18, segs=56)


def spikes(k, band):
    groups = {}
    for d in np.arange(0.05, band.L - 0.06, 0.1):
        p, t, a, b, w = band.at(d)
        bone = band.bone_at(d)
        for sg in (1, -1):
            root = p + a * sg * (w / 2 - 0.006)
            tip = root + unit(*(a * sg * 0.9 - t * 0.35 - b * 0.15)) * 0.062
            groups.setdefault(bone, []).append(hull([root + t * 0.02, root - t * 0.02, root + b * 0.016,
                                                      root - b * 0.016, tip]))
    for bone, shapes in groups.items():
        k.add(f"spikes{bone}", ck.joined(shapes), SPIKE, bone, fuse=False, surface="shell")


def head(k):
    def hood(V):
        V = V.copy()
        V[:, 2] -= 0.22 * np.clip(-V[:, 1], 0, 1) ** 2
        V[:, 0] *= 1 - 0.12 * np.clip(-V[:, 1], 0, 1)
        return V
    k.add("head", ell(HC, HR, deform=hood), RED, "head")
    k.add("nape", ell((0.0, -0.13, 0.85), (0.08, 0.07, 0.06)), RED, "head")
    # the open jaw under the snout, and the glowing mouth between
    k.add("jaw", ell((0.0, -0.25, 0.79), (0.07, 0.08, 0.025), rot=(-15, 0, 0)), RED, "head")
    k.add("mouth", outward(ell((0.0, -0.27, 0.815), (0.06, 0.06, 0.02), rot=(-10, 0, 0))), MOUTH, "head",
          fuse=False, glow=MOUTH)
    for sg, nm in ((1, "R"), (-1, "L")):
        m = np.array([sg, 1, 1.0])
        P = np.array([(0.045, -0.29, 0.81), (0.07, -0.315, 0.78), (0.08, -0.31, 0.75)]) * m
        k.add(f"fang{nm}", outward(tube(P, [0.02, 0.016, 0.007], seg=12, per=6)), ck.ORANGE, "head", fuse=False,
              surface="shell")
    # the dark spikes of the hood, swept back and out, as the band's own
    horns = []
    for sg in (1, -1):
        for base, d, l in (((0.06, -0.2, 0.925), (0.5, 0.75, 0.45), 0.09),
                           ((0.095, -0.15, 0.89), (0.85, 0.5, 0.15), 0.07)):
            b0 = np.array(base) * np.array([sg, 1, 1])
            dd = unit(d[0] * sg, d[1], d[2])
            a = np.cross(dd, (0, 0, 1.0)); a /= np.linalg.norm(a)
            c = np.cross(dd, a)
            horns.append(hull([b0 + a * 0.022, b0 - a * 0.022, b0 + c * 0.017, b0 - c * 0.017, b0 + dd * l]))
    k.add("horns", ck.joined(horns), SPIKE, "head", fuse=False, surface="shell")


def clouds(k):
    """The crimson wisps in open air over the low coil where the tail leaves it, well inside the footprint."""
    for i, pts in enumerate(([(0.54, 0.06, 0.28), (0.48, 0.07, 0.295), (0.41, 0.08, 0.28), (0.34, 0.09, 0.295),
                              (0.28, 0.1, 0.285)],
                             [(0.52, 0.26, 0.34), (0.46, 0.26, 0.355), (0.39, 0.25, 0.34), (0.32, 0.25, 0.355)])):
        k.add(f"cloud{i}", max_cloud(pts, 0.042), MAX_RED, "tail", fuse=False, glow=MAX_RED)


def centiskorch_gmax(src, out_path):
    k = Kit(src, coat="shell")
    band = Band()
    band.add(k)
    head(k)
    paints(k, band)
    rings(k, band)
    spikes(k, band)
    clouds(k)
    k.build(voxel=0.006, smooth=3, band=0.005, wband=0.05)
    k.eye_states(sz.eyes(k, HC, HR, (0.5, -0.74, 0.44), (0.034, 0.029), RED, eps=0.003))
    k.export(out_path)


if __name__ == "__main__":
    centiskorch_gmax(*args())
