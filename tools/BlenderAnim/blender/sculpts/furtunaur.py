# Furtunaur (Carpathia No. 10241, the storm rider: Dragon / Electric) sculpted from nothing on the skeleton and clips of
# the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/furtunaur.py -- <the export's Furtunaur.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10241-Furtunaur.jpg) and its brief (CP-dex-6, "241"): the balaur
# the solomonari ride through the storms: a long slate dragon with three heads on necks that each go their own way (the
# middle one reared highest, its right one arched out and stooping low, its left one curled back and looking over the
# shoulder), pale plated throats that run down one belly and along the inside of the tail, webbed spines down every neck
# and the back with lightning in them, wings torn like storm clouds, small clawed legs let down in flight, and a tail
# that sweeps under it and crosses itself in a curl to a frond. Round its breast a harness of braided lightning on a steel
# ring; at its left flank (+X) the wizard's book, shut and chained. The hailstones are a drawn effect and are left out.
# The tale form (furtunaurtale.py) runs this script and swaps the wings' two greys by their values: WEB and CLOUD stay.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, lathe, torus, cord, srgb, inside, smoothstep, unit, spline, frames, boxy, outward, sibling, args

z_ = sibling("solzmeu")
Frame, tongue, Bird, ramp, lick = z_.Frame, z_.tongue, z_.Bird, z_.ramp, z_.lick
steady, lay_eyes = z_.steady, z_.lay_eyes
fin = sibling("typhonarch").fin

SLATE, DARK, LITE = "#4F5D6B", "#343E4C", "#667685"
BELLY, BELLY2, SEAM = "#D3DBE2", "#A9B7C5", "#5F7186"
WEB, CLOUD, ROOT = "#69748C", "#9AA4BA", "#4A546A"
HORN, GROOVE, CLAW, FANG = "#93A0A8", "#5A6672", "#B9C4CC", "#F0F3F6"
BOLT, BOLT2 = "#5CCBFF", "#A8E8FF"
EYE, INK = "#F0F272", "#0E141C"
STEEL, LEATHER, LEATHER2, PAGE, CHAIN = "#9FACB8", "#674A38", "#836048", "#E6D8B4", "#3C424C"
FINS = ("#343E4C", "#3C4A5B", "#4A5F74", "#6FA9C6")
UPZ = np.array([0, 0, 1.0])
SEEN = lambda r, z, e: (0.853 * r + 0.52 * e, 0.522 * r - 0.85 * e, z)      # a place as the front camera has it: to its right, up, toward it


class Spine:
    """A round body along a curve that carries its belly with it: points, radii, and the way its belly looks where it
    begins."""

    def __init__(self, pts, radii, belly, n=161, turn=None):
        self.pts, self.radii = pts, radii
        self.C = spline(pts, n=n); self.n = n
        cum = lambda Q: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        D = spline(pts, per=12); s = cum(D); self.L = s[-1]
        self.k = np.interp(np.linspace(0, s[-1], n), s, np.linspace(0, len(pts) - 1, len(D)))       # the point number at each station
        self.R = np.interp(self.k, np.arange(len(pts)), radii)
        self.T = np.gradient(self.C, axis=0); self.T /= np.linalg.norm(self.T, axis=1, keepdims=True)
        b = np.array(belly, float); self.B = np.empty_like(self.C)
        for i, t in enumerate(self.T):                                                      # turn: {point number: the way its belly looks there}
            if turn:
                b = b + np.array([np.interp(self.k[i], list(turn), [v[c] for v in turn.values()]) for c in range(3)]) * 0.12
            b = b - t * (b @ t); b = b / np.linalg.norm(b); self.B[i] = b
        self.S = np.cross(self.T, self.B)

    def tube(self, a, b, seg=20):
        """The piece from share a to share b of its length."""
        i = np.unique(np.linspace(a * (self.n - 1), b * (self.n - 1), max(int((b - a) * 26), 4)).round().astype(int))
        return tube(self.C[i], self.R[i], seg=seg, per=3)

    def at(self, t):
        i = int(round(np.clip(t, 0, 1) * (self.n - 1)))
        return self.C[i], self.T[i], self.B[i], self.S[i], self.R[i]

    def near(self, P):
        j = np.concatenate([((q[:, None] - self.C[None]) ** 2).sum(2).argmin(1) for q in np.array_split(P, max(len(P) // 4000, 1))])
        q = P - self.C[j]
        return j, (q * self.B[j]).sum(1) / self.R[j], (q * self.S[j]).sum(1) / self.R[j]

    def paint(self, k, on, b=1.0):
        """The dark of its back; the bed its plates lie on."""
        t = np.linspace(0, 1, self.n)
        k.paint(lambda P: 0.85 * inside(self.near(P)[1] + 0.5, 0.2), DARK, on=on)
        def bed(P):
            j, h, s = self.near(P)
            return inside(0.55 - h, 0.06) * (t[j] <= b)
        k.paint(bed, "#BCC7D1", on=on)

    def scutes(self, b, tree, name, bone, a, c, count, half=66, reach=1.4):
        """Its belly's plates from share a to share c, each lapping over the next with a pale lip: laid on the skin itself."""
        A = np.radians(np.linspace(-half, half, 9)); q = np.cos(A / A[-1] * math.pi / 2)              # 1 down the middle, 0 at its sides
        edge = np.linspace(a, c, count + 1); step = (c - a) / count
        for i in range(count):
            t0, t1 = edge[i], edge[i + 1] + step * 0.12; rows = []
            for f, lift in ((-0.02, -0.007), (0.12, 0.0015), (0.6, 0.005), (0.94, 0.0092), (1.0, 0.0055), (0.97, -0.007)):
                row = []
                for w, m in zip(A, q):
                    p, tt, bb, ss, r = self.at(t0 + (t1 - t0) * f + step * 0.34 * (m - 0.5)); d = bb * math.cos(w) + ss * math.sin(w)
                    h = tree.ray_cast(Vector(p), Vector(d))[0]
                    far = min((np.array(h) - p) @ d, r * reach) if h is not None else r
                    row.append(p + d * (far + lift * min(m * 2.4, 1) - 0.006 * (1 - min(m * 2.4, 1))))
                rows.append(row)
            m, n = len(rows), len(A); V = np.array(rows).reshape(-1, 3)
            F = [(u * n + v, u * n + v + 1, (u + 1) % m * n + v + 1, (u + 1) % m * n + v) for u in range(m) for v in range(n - 1)]
            F += [tuple(u * n for u in q4) for q4 in ((0, 1, 4, 5), (1, 2, 3, 4))] + [tuple(u * n + n - 1 for u in q4) for q4 in ((5, 4, 1, 0), (4, 3, 2, 1))]
            F = [[int(j) for j in f] for f in F]
            tone = np.repeat([0.0, 0.0, 0.2, 0.7, 0.95, 1.0], n)
            col = ramp(tone, [(0, BELLY), (0.3, BELLY), (0.8, BELLY2), (1, SEAM)])
            b.add(f"{name}{i}", outward((V, F)), None, bone, tint=col, fuse=False, surface="shell")

    def spines(self, b, name, bone, a, c, count, high, lean=0.8, turn=(0, 0, 0), cut=0.52):
        """A webbed row of spines down its back, leaning to its end; turn: a way the row is bent toward."""
        rays, H = [], []
        for i, t in enumerate(np.linspace(a, c, count)):
            p, tt, bb, ss, r = self.at(t); o = unit(*(-bb + np.array(turn, float) - tt * (np.array(turn, float) @ tt)))
            h = high * (0.62 + 0.5 * math.sin(math.pi * (i + 0.8) / (count + 0.4))) * (1.0, 1.14, 0.88)[i % 3]
            rays.append([p + o * r * 0.8, p + o * (r + h * 0.5) + tt * h * lean * 0.28, p + o * (r + h) + tt * h * lean]); H.append(h)
        fin(b.k, name, bone, rays, cut=cut, tones=FINS, thick=0.0085, rib=0.0078, n=3)
        return rays


def zag(b, name, pts, r, bone, colour=BOLT, seed=0, jig=0.35, steps=3, mirror=False):
    """A thread of lightning through points, broken into short straight runs."""
    rs = np.random.RandomState(seed); P = [np.array(pts[0], float)]
    for p, q in zip(pts, pts[1:]):
        p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p)
        for i in range(1, steps + 1):
            w = rs.normal(size=3); w -= (q - p) / L * (w @ (q - p) / L); w /= np.linalg.norm(w)
            P.append(p + (q - p) * i / steps + (w * L / steps * jig if i < steps else 0))
    V, F, n = [], [], 0
    m = len(P) - 1
    for i in range(m):                                                                    # each run a flat-ended prism, so that its corners stay sharp
        a, c = P[i], P[i + 1]; r0, r1 = (r * (1 - 0.75 * (j / m) ** 1.5) for j in (i, i + 1))
        t = unit(*(c - a)); u = unit(*np.cross(t, (0.3, 0.2, 0.93) if abs(t[2]) < 0.8 else (1, 0, 0.1))); w = np.cross(t, u)
        Vi, Fi = hull([q + o * t * rr * 0.5 + (u * math.cos(e) + w * math.sin(e)) * rr for q, rr, o in ((a, r0, -1), (c, r1, 1)) for e in (0.6, 2.7, 4.8)], merge=0)
        V.append(Vi); F += [[q + n for q in f] for f in Fi]; n += len(Vi)
    b.k.add(name, (np.vstack(V), F), colour, bone, fuse=False, glow=colour, mirror=mirror)


# ==== the body ===============================================================================================================
TRUNK = Spine([(0.0, -0.13, 0.81), (0.0, -0.12, 0.725), (0.0, -0.055, 0.67), (0.015, 0.07, 0.655), (0.05, 0.2, 0.645), (0.125, 0.315, 0.62), (0.25, 0.375, 0.54), (0.345, 0.355, 0.42), (0.34, 0.255, 0.315), SEEN(0.27, 0.252, -0.04), SEEN(0.1, 0.237, -0.02),
               SEEN(-0.06, 0.272, -0.02), SEEN(-0.18, 0.333, -0.06), SEEN(-0.29, 0.335, -0.095), SEEN(-0.337, 0.255, -0.11), SEEN(-0.255, 0.187, -0.13), SEEN(-0.13, 0.215, -0.14), SEEN(-0.03, 0.3, -0.12), SEEN(0.05, 0.355, -0.08), SEEN(0.13, 0.355, -0.04)],
              [0.095, 0.125, 0.136, 0.122, 0.115, 0.104, 0.094, 0.087, 0.081, 0.075, 0.068, 0.06, 0.054, 0.049, 0.044, 0.039, 0.034, 0.028, 0.021, 0.013], (0, -1, -0.1), n=281,
              turn={0: (0, -1, 0), 2: (0, -0.3, -1), 5: (-0.3, -0.3, -1), 7: (-1, -0.6, -0.3), 9: (-0.2, -0.6, 0.8), 11: SEEN(-0.2, -0.5, 0.9), 12: SEEN(0, -1, 0.5), 14: SEEN(1, 0, 0.5), 15: SEEN(0, 1, 0.5), 19: SEEN(0, 0.6, 0.6)})
NECKS = {"head": Spine([(0.0, -0.13, 0.7), (0.0, -0.185, 0.83), (0.0, -0.16, 0.97), (0.005, -0.13, 1.08), (0.0, -0.165, 1.175), (-0.03, -0.24, 1.2)], [0.105, 0.082, 0.066, 0.058, 0.053, 0.05], (0, -1, -0.2), n=81),
         "headL": Spine([(-0.045, -0.12, 0.695), (-0.14, -0.2, 0.8), (-0.21, -0.235, 0.92), (-0.285, -0.3, 1.0), (-0.38, -0.385, 0.98), (-0.44, -0.445, 0.89)], [0.1, 0.08, 0.066, 0.058, 0.053, 0.05], (0.2, -1, -0.2), n=81),
         "headR": Spine([(0.045, -0.12, 0.695), (0.15, -0.21, 0.765), (0.255, -0.225, 0.86), (0.31, -0.2, 0.965), (0.29, -0.25, 1.045), (0.225, -0.335, 1.035)], [0.1, 0.08, 0.066, 0.058, 0.053, 0.05], (0, -1, -0.2), n=81)}
HEADS = {"head": Frame((-0.055, -0.285, 1.195), size=0.8, yaw=-34, pitch=-10), "headL": Frame((-0.462, -0.487, 0.835), size=0.8, yaw=-28, pitch=-34), "headR": Frame((0.195, -0.385, 0.995), size=0.8, yaw=-36, pitch=-20)}


def add_body(b):
    k = b.k
    k.add("trunk", TRUNK.tube(0.0, 0.3), SLATE, "body")
    k.add("tailone", TRUNK.tube(0.28, 0.54), SLATE, "tail")
    k.add("tailtwo", TRUNK.tube(0.52, 1.0), SLATE, "tail2")
    k.add("breast", ell((0, -0.115, 0.69), (0.14, 0.115, 0.115)), SLATE, "body")
    for s in (1, -1):
        k.add(f"withers{s}", ell((0.07 * s, 0.03, 0.735), (0.062, 0.095, 0.06), rot=(0, 25 * s, 0)), SLATE, "body")
    for bone, N in NECKS.items():
        k.add(f"{bone}neck", N.tube(0.0, 1.0), SLATE, bone)
    TRUNK.paint(k, ["trunk", "tail", "breast"], b=0.93)
    for bone, N in NECKS.items():
        N.paint(k, [f"{bone}neck"])
    k.paint(lambda P: inside(np.linalg.norm((P - (0.0, -0.215, 0.79)) / (0.13, 0.1, 0.1), axis=1) - 1, 0.25), "#BCC7D1")      # the breast between them
    # the little legs, let down as it flies: a round shoulder, a bent arm, a hand of three claws and a thumb
    for s, side in ((1, "R"), (-1, "L")):
        for nm, bone, J, r in (("fore", "leg" + side, ((0.115, -0.115, 0.635), (0.19, -0.045, 0.545), (0.19, -0.155, 0.47)), 0.051), ("hind", "hind" + side, ((0.115, 0.215, 0.61), (0.19, 0.14, 0.515), (0.19, 0.245, 0.45)), 0.057)):
            H, E, W = (np.array(p) * (s, 1, 1) + ((0.03 if nm == "hind" else 0), 0, 0) for p in J)
            k.add(f"{nm}top{side}", ell(H, (0.058, 0.082, 0.085) if nm == "hind" else (0.052, 0.068, 0.08), rot=(-20, 0, 0)), SLATE, bone)
            k.add(f"{nm}arm{side}", tube([H, E, W], [r, r * 0.8, r * 0.52], seg=14), SLATE, bone)
            f = unit(0.06 * s, -0.55, -0.83)
            k.add(f"{nm}hand{side}", ell(W + f * 0.018, (0.031, 0.03, 0.028)), DARK, bone)
            x = unit(*np.cross(f, (0, 1, 0.3)))
            for i, a in enumerate((-0.7, 0.0, 0.7)):
                d = unit(*(f + x * a)); p = W + f * 0.03 + x * a * 0.026
                k.add(f"{nm}toe{side}{i}", tube([p, p + d * 0.03], [0.0165, 0.0145], seg=9), DARK, bone)
                q = p + d * 0.036; bk = np.array([0, 0.5, -0.6])
                k.add(f"{nm}claw{side}{i}", outward(tube([q, q + d * 0.022 + bk * 0.004, q + d * 0.036 + bk * 0.026], [0.0135, 0.0095, 0.0012], seg=8, per=3)), CLAW, bone, fuse=False, surface="shell")
            # a point of scale at the elbow
            if nm == "fore":
                k.add(f"spur{side}", outward(tube([E - (0, 0.004, 0.0), E + (0.015 * s, 0.045, 0.015), E + (0.02 * s, 0.085, 0.045)], [0.026, 0.016, 0.0012], seg=8, per=3)), DARK, bone, fuse=False, surface="scales")


def add_spines(b):

    R = [NECKS["head"].spines(b, "crestm", "head", 0.3, 0.86, 6, 0.085, lean=-0.55, turn=(0.35, 0, 0)), NECKS["headL"].spines(b, "crestl", "headL", 0.3, 0.88, 6, 0.09, lean=-0.55, turn=(0.1, 0, 0.1)),
         NECKS["headR"].spines(b, "crestr", "headR", 0.36, 0.9, 6, 0.09, lean=-0.55, turn=(0.35, 0, 0.1))]
    R += [TRUNK.spines(b, "ridge", "body", 0.215, 0.29, 3, 0.075, turn=(0.4, 0, 0)), TRUNK.spines(b, "ridge2", "tail", 0.31, 0.48, 7, 0.09, turn=(0.4, 0, 0)), TRUNK.spines(b, "ridge3", "tail2", 0.53, 0.63, 4, 0.045)]
    bones = ("head", "headL", "headR", "body", "tail", "tail2")
    # lightning that runs from spine to spine
    for j, (ray, bone) in enumerate(zip(R, bones)):
        for i in range(0, len(ray) - 1, 2):                                               # up one spine, down into the web, up the next
            a, c = ray[i], ray[i + 1]
            zag(b, f"spark{j}{i}", [a[2] * 0.55 + a[1] * 0.45, a[1] * 0.8 + a[0] * 0.2, (a[1] + c[1]) * 0.35 + (a[0] + c[0]) * 0.15, c[1], c[2] * 0.8 + c[1] * 0.2], 0.0064, bone, BOLT2 if i % 4 else BOLT, seed=j * 7 + i, steps=1)
    # the frond at the tail's end, turned broad to both cameras
    e, t = TRUNK.C[-1], TRUNK.T[-1]; x = unit(0.853, 0.522, 0)
    P = lambda u, w: e + x * u + UPZ * w
    fin(b.k, "frond", "tail2", [[P(-0.03, -0.02), P(-0.045, 0.045), P(-0.075, 0.075)], [P(-0.015, -0.01), P(-0.005, 0.07), P(-0.015, 0.125)], [P(0.0, 0.0), P(0.05, 0.075), P(0.075, 0.135)], [P(0.0, -0.005), P(0.085, 0.06), P(0.15, 0.085)], [P(0.0, -0.012), P(0.09, 0.025), P(0.175, -0.01), P(0.19, -0.05)]],
        cut=0.3, tones=FINS, thick=0.009, rib=0.0095, n=4)


# ==== the wings ==============================================================================================================
WS, WE, WW = (0.07, 0.06, 0.765), (0.2, 0.17, 0.92), (0.275, 0.135, 1.14)
RAYS = [[(0.285, 0.14, 1.14), (0.365, 0.185, 1.285), (0.46, 0.225, 1.375), (0.575, 0.255, 1.42)],
        [(0.29, 0.147, 1.127), (0.42, 0.225, 1.18), (0.53, 0.28, 1.13), (0.61, 0.31, 1.01)],
        [(0.283, 0.152, 1.1), (0.385, 0.25, 1.015), (0.47, 0.325, 0.86), (0.505, 0.365, 0.685)],
        [(0.205, 0.176, 0.915), (0.285, 0.255, 0.835), (0.335, 0.315, 0.72), (0.35, 0.345, 0.585)],
        [(0.085, 0.085, 0.775), (0.11, 0.165, 0.745), (0.13, 0.225, 0.715), (0.145, 0.27, 0.685)]]
HOLES = [(0.42, 0.79, 0.12, 0.045), (0.6, 0.86, 0.1, 0.035), (1.45, 0.77, 0.13, 0.05), (1.66, 0.6, 0.07, 0.03), (2.4, 0.76, 0.13, 0.05)]      # over the fingers, down them, their halves


def add_wings(b):
    k = b.k; rs = np.random.RandomState(241)
    R = np.stack([spline(r, n=25) for r in RAYS]); m = len(R); per = 18
    nv = per * (m - 1) + 1
    v0 = np.linspace(0, m - 1, nv); i0 = np.minimum(v0.astype(int), m - 2); g0 = v0 - i0
    # the hem: drawn in between the fingers and torn into rags
    rag = np.abs(((v0 * 4.5) % 1.0) * 2 - 1) * np.repeat(rs.uniform(0.05, 0.2, nv // 4 + 2), 4)[:nv]
    end = 1 - np.sin(np.pi * g0) ** 0.7 * (0.13 + rag)
    puff = lambda base, amp, f, ph: base - amp * np.abs(np.sin(np.pi * (v0 * f + ph))) ** 0.7
    c1, c2 = np.minimum(puff(0.36, 0.12, 2.0, 0.1), end - 0.05), np.minimum(puff(0.8, 0.17, 2.5, 0.3), end - 0.03)      # cloud banks across the skin
    def at(u, v, lo, hi):
        j = np.round(v * (nv - 1)).astype(int); q = np.clip(lo[j] + (hi[j] - lo[j]) * u, 0, 1)
        A = np.stack([np.stack([np.interp(q * 24, np.arange(25), r[:, c]) for c in range(3)], -1) for r in R]); i, gg = i0[j], g0[j]
        a, c = np.take_along_axis(A, i[None, ..., None], 0)[0], np.take_along_axis(A, i[None, ..., None] + 1, 0)[0]
        p = a + (c - a) * gg[..., None]
        return p + np.array([-0.35, 0.9, 0.1]) * (0.035 * np.sin(np.pi * gg) * np.clip(q * 1.7, 0, 1))[..., None]
    def skin(name, lo, hi, nu, colour):
        V, F = outward(sheet(lambda u, v: at(u, v, lo, hi), nu, nv, 0.0095))
        u = np.repeat(np.linspace(0, 1, nu), nv); j = np.tile(np.arange(nv), nu)
        d = np.tile(lo[j] + (hi[j] - lo[j]) * u, 2); vv = np.tile(v0[j], 2)
        gone = np.zeros(len(V), bool)
        for hv, hd, a, c in HOLES:
            gone |= np.hypot((vv - hv) / a, (d - hd) / c) < 1
        F = [f for f in F if not gone[f].any()]
        k.add(name, (V, F), colour, "wing{s}", fuse=False, mirror=True, surface="leather")
    zero = np.zeros(nv)
    skin("webroot", zero, c1, 5, ROOT)
    skin("web", c1, c2, 9, WEB)
    skin("cloud", c2, end, 7, CLOUD)
    arm = [np.array(p) for p in (WS, WE, WW)]
    k.add("wingupper", outward(tube([arm[0] - (0.02, 0.01, 0.02), (arm[0] + arm[1]) / 2 + (0.0, 0.012, -0.01), arm[1]], [0.041, 0.032, 0.027], seg=12)), DARK, "wing{s}", fuse=False, mirror=True, surface="scales")
    k.add("wingfore", outward(tube([arm[1] - (0.0, 0, 0.012), (arm[1] + arm[2]) / 2 + (0.012, 0.0, 0.0), arm[2]], [0.029, 0.024, 0.026], seg=12)), DARK, "wing{s}", fuse=False, mirror=True, surface="scales")
    k.add("wingclaw", outward(tube([arm[2], arm[2] + (-0.012, -0.01, 0.05), arm[2] + (-0.04, -0.025, 0.095)], [0.025, 0.018, 0.0012], seg=10)), HORN, "wing{s}", fuse=False, mirror=True, surface="shell")
    for j, r0 in enumerate((0.0185, 0.016, 0.015, 0.014)):
        w = np.interp(np.linspace(0, 1, 25), [0, 0.6, 1], [r0, r0 * 0.72, 0.0015])
        k.add(f"bone{j}", outward(tube(R[j][::2], w[::2], seg=8, per=1)), DARK, "wing{s}", fuse=False, mirror=True, surface="scales")
    # lightning in the clouds: a flat thread that lies on the skin itself, on each of its faces
    def on(v, q):
        i = min(int(v), m - 2); g = v - i
        a, c = (np.array([np.interp(q * 24, np.arange(25), R[u][:, x]) for x in range(3)]) for u in (i, i + 1))
        return a + (c - a) * g + np.array([-0.35, 0.9, 0.1]) * 0.035 * math.sin(math.pi * g) * min(q * 1.7, 1)
    def thread(name, line, r):
        """line: places on the skin (over the fingers, down them); broken runs between them, thin at both ends."""
        line = np.array(line); t = np.linspace(0, len(line) - 1, (len(line) - 1) * 3 + 1)
        vq = np.stack([np.interp(t, np.arange(len(line)), line[:, x]) for x in (0, 1)], 1)
        P = np.array([on(*w) for w in vq]); T = np.gradient(P, axis=0)
        for face in (1, -1):
            rows = []
            for i, (v, q) in enumerate(vq):
                n = unit(*np.cross(on(v + 0.02, q) - on(v - 0.02, q), on(v, q + 0.01) - on(v, q - 0.01))) * face; x = unit(*np.cross(n, T[i]))
                w = r * min(1, 0.35 + 0.65 * min(i, len(vq) - 1 - i) / 3)
                rows += [P[i] + n * 0.004 - x * w, P[i] + n * 0.0095, P[i] + n * 0.004 + x * w]
            z = len(rows) - 3
            F = [[a + e, a + (e + 1) % 3, a + 3 + (e + 1) % 3, a + 3 + e] for a in range(0, z, 3) for e in range(3)] + [[2, 1, 0], [z, z + 1, z + 2]]
            k.add(f"{name}{face}", outward((np.array(rows), F)), BOLT2, "wing{s}", fuse=False, glow=BOLT2, mirror=True)
    for n, (v, d0, d1, dv) in enumerate(((0.35, 0.16, 0.76, 0.22), (1.3, 0.14, 0.7, 0.1), (1.98, 0.3, 0.78, -0.1), (2.35, 0.2, 0.74, 0.28), (3.3, 0.25, 0.64, 0.2))):
        L = [(v + dv * i / 6 + (0.085 if i % 2 else -0.085) * (0 < i < 6) * (1.4 if i in (2, 3) else 0.75), d0 + (d1 - d0) * (i + (0.35 if i % 2 else 0) * (i < 6)) / 6) for i in range(7)]
        thread(f"crack{n}", L, 0.0068)
        o = 1 if n % 2 else -1; a = np.array(L[3])
        thread(f"crackfork{n}", [a, a + (0.11 * o, 0.06), a + (0.1 * o, 0.12), a + (0.24 * o, 0.17)], 0.005)


# ==== a head =================================================================================================================
def add_head(b, bone):
    k, h, z = b.k, HEADS[bone], HEADS[bone].size
    st = dict(fuse=False, surface="shell")
    def crown(V):
        V = V.copy(); t = np.clip(-V[:, 1], 0, 1); V[:, 0] *= 1 - 0.18 * t; V[:, 2] *= 1 - 0.2 * t * (V[:, 2] > 0)
        return V
    k.add(f"skull{bone}", h.put(ell((0, 0.0, 0.002), (0.072, 0.086, 0.064), deform=crown)), SLATE, bone)
    def bill(V):
        V = boxy(2.6)(V); t = np.clip(-V[:, 1], -1, 1); V[:, 0] *= 0.86 - 0.17 * t; V[:, 2] *= 0.92 - 0.1 * t
        return V
    k.add(f"muzzle{bone}", h.put(ell((0, -0.115, -0.012), (0.052, 0.094, 0.036), rot=(5, 0, 0), deform=bill)), SLATE, bone)
    k.add(f"nose{bone}", h.put(ell((0, -0.186, -0.008), (0.037, 0.026, 0.029))), SLATE, bone)
    k.add(f"jaw{bone}", h.put(tube([(0, 0.0, -0.04), (0, -0.09, -0.056), (0, -0.158, -0.057)], [0.05, 0.039, 0.028])), DARK, bone)
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        T = lambda name, pts, r, col, seg=10, per=4: k.add(f"{name}{bone}{s}", outward(h.put(tube([np.array(p) * m for p in pts], r, seg=seg, per=per))), col, bone, **st)
        k.add(f"cheek{bone}{s}", h.put(ell((0.046 * s, -0.01, -0.028), (0.033, 0.056, 0.038))), SLATE, bone)
        V, F = lick([np.array(p) * m for p in ((0.018, -0.156, 0.026), (0.034, -0.1, 0.037), (0.056, -0.054, 0.053), (0.08, 0.004, 0.076), (0.098, 0.05, 0.1))], [0.011, 0.0175, 0.0205, 0.0155, 0.0015], (0.35 * s, -0.2, 1), 0.8)
        k.add(f"brow{bone}{s}", h.put((V, F)), DARK, bone, **st)
        P = [(0.034, -0.004, 0.046), (0.052, 0.03, 0.095), (0.07, 0.066, 0.145), (0.078, 0.076, 0.195), (0.07, 0.06, 0.245)]; R = [0.0265, 0.025, 0.0205, 0.0145, 0.0012]
        T("horn", P, R, HORN, seg=12, per=5)
        L = spline([np.array(p) * m for p in P], n=41); rr = np.interp(np.linspace(0, 1, 41), np.linspace(0, 1, 5), R)
        for i, j in enumerate((7, 14, 21)):
            k.add(f"hornring{bone}{s}{i}", h.put(torus(L[j], L[j + 1] - L[j - 1], rr[j] + 0.0002, 0.004, seg=14, rseg=5)), GROOVE, bone, **st)
        T("spikea", [(0.062, 0.018, 0.012), (0.094, 0.07, 0.02), (0.118, 0.115, 0.045)], [0.02, 0.015, 0.0012], DARK, seg=8)
        T("spikeb", [(0.06, 0.012, -0.026), (0.088, 0.058, -0.034), (0.108, 0.1, -0.024)], [0.0185, 0.0135, 0.0012], LITE, seg=8)
        T("spikec", [(0.048, 0.004, -0.056), (0.066, 0.036, -0.074), (0.076, 0.07, -0.08)], [0.016, 0.0115, 0.0012], DARK, seg=8)
        T("barb", [(0.018, -0.16, -0.076), (0.023, -0.156, -0.108), (0.021, -0.138, -0.142)], [0.0155, 0.0105, 0.0012], DARK, seg=8)
        T("nostril", [(0.022, -0.194, 0.006), (0.028, -0.18, 0.011)], [0.0065, 0.0048], INK, seg=7, per=2)
        T("mouth", [(0.004, -0.211, -0.032), (0.028, -0.197, -0.035), (0.0445, -0.148, -0.033), (0.05, -0.1, -0.03), (0.057, -0.064, -0.027), (0.069, -0.034, -0.018)], [0.0032, 0.0046, 0.0052, 0.0052, 0.0046, 0.0012], INK, seg=6)
        for i, (x, y, z0, up, l) in enumerate(((0.03, -0.193, -0.028, -1, 0.032), (0.0455, -0.14, -0.028, -1, 0.024), (0.04, -0.166, -0.045, 1, 0.026))):
            T(f"fang{i}", [(x, y, z0 - up * 0.006), (x + 0.0035, y - 0.002, z0 + up * l * 0.5), (x + 0.003, y, z0 + up * l)], [0.0085, 0.006, 0.0008], FANG, seg=7, per=2)
        # the light that runs back from its eye
        q = [np.array(p) * m for p in ((0.066, -0.04, 0.032), (0.081, -0.008, 0.042), (0.079, 0.016, 0.034), (0.092, 0.05, 0.056))]
        zag(b, f"eyebolt{bone}{s}", [h(p) for p in q], 0.0062, bone, BOLT, seed=3, steps=1)
    # its mane: hair of storm grey swept back from between the horns down the nape
    n = 0
    for i, (x, y, z1, d, L, r) in enumerate(((0.0, -0.045, 0.052, (0, 0.75, 0.75), 0.12, 0.022), (0.024, -0.01, 0.058, (0.15, 1, 0.6), 0.15, 0.026), (-0.024, -0.005, 0.058, (-0.15, 1, 0.6), 0.15, 0.026), (0.0, 0.035, 0.06, (0, 1, 0.42), 0.17, 0.028),
                                             (0.04, 0.04, 0.046, (0.3, 1, 0.25), 0.165, 0.027), (-0.04, 0.045, 0.046, (-0.3, 1, 0.25), 0.165, 0.027), (0.02, 0.07, 0.038, (0.1, 1, 0.05), 0.175, 0.028), (-0.024, 0.07, 0.036, (-0.1, 1, 0.0), 0.17, 0.028),
                                             (0.052, 0.05, 0.012, (0.38, 1, -0.1), 0.15, 0.025), (-0.052, 0.05, 0.012, (-0.38, 1, -0.1), 0.15, 0.025))):
        p, d = np.array((x, y, z1)), unit(*d); u = unit(*(UPZ - d * d[2]))
        pts = [p - d * r, p + d * L * 0.3 + u * L * 0.03, p + d * L * 0.62 - u * L * 0.01, p + d * L * 0.88 + u * L * 0.05, p + d * L + u * L * 0.16]
        tongue(b, f"hair{bone}{i}", [h(q) for q in pts], np.array([r * 0.75, r, r * 0.8, r * 0.42, 0.0012]) * z, h.way((1, 0, 0)), [(0, DARK), (0.5, ("#4A5868", "#5A6A7E", "#405064")[i % 3]), (1, "#8FA6BC")], bone, f=0.65, glow=None)


# ==== the harness and the book ===============================================================================================
def add_harness(b):
    k = b.k; tree = z_.surface_of(k, VOXEL, 4)
    TRUNK.scutes(b, tree, "scute", "body", 0.075, 0.27, 7, half=50, reach=1.12)
    TRUNK.scutes(b, tree, "scutetail", "tail", 0.27, 0.53, 11)
    TRUNK.scutes(b, tree, "scutetip", "tail2", 0.53, 0.93, 18)
    for bone, N in NECKS.items():
        N.scutes(b, tree, f"throat{bone}", bone, 0.2 if bone == "head" else 0.27, 0.97, 10 if bone == "head" else 9, half=66 if bone == "head" else 60, reach=1.1)
    def on(p, c, lift):
        """The point of the body from inside it at c toward p, lifted."""
        p, c = np.array(p, float), np.array(c, float); d = unit(*(p - c))
        h = tree.ray_cast(Vector(c), Vector(d))
        return np.array(h[0]) + d * lift if h[0] is not None else p
    c0, c1 = np.array((0.0, -0.09, 0.69)), np.array((0, 0.0, 0.68))
    ring = on(c0 + (0.004, -1, -0.12), c0, 0.014)
    up = lambda s: [ring + (0.028 * s, 0.004, 0.016), on(c0 + (0.55 * s, -1, 0.0), c0, 0.011), on(c0 + (1 * s, -0.75, 0.12), c0, 0.012), on(c0 + (1 * s, 0.05, 0.42), c0, 0.013), on(c1 + (0.62 * s, 0.05, 1), c1, 0.014), on(c1 + (0.02 * s, 0.1, 1), c1, 0.016)]
    paths = [up(1), up(-1), [ring + (0.006, 0.004, -0.03), on(c0 + (0.25, -1, -0.75), c0, 0.012), on(c0 + (0.5, -0.45, -1), c0, 0.013), on(c1 + (0.6, 0.1, -1), c1, 0.013), on(c1 + (1, 0.35, -0.2), c1, 0.013)]]
    for i, p in enumerate(paths):
        for j, s in enumerate(cord(p, 0.0175, strands=3, turns=(6, 6, 4.5)[i], seg=5, per=3)):
            k.add(f"braid{i}{j}", outward(s), (BOLT, "#2F9BD6", BOLT2)[j], "body", fuse=False, glow=(BOLT, "#2F9BD6", BOLT2)[j])
    n = unit(*(ring - np.array((0, -0.12, 0.66))))
    k.add("ring", torus(ring + n * 0.006, n, 0.036, 0.0115, seg=20, rseg=7), STEEL, "body", fuse=False, surface="metal")
    # the book: boards and pages, corners and two clasps of steel, on its chain
    F = Frame((0.165, 0.075, 0.605), yaw=58, pitch=0, roll=-7)                                  # its cover looks out and forward
    w, h, t = 0.076, 0.096, 0.027
    box = lambda x0, x1, y0, y1, z0, z1: hull(F(np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])), merge=4)
    k.add("pages", box(-w * 0.93, w * 0.93, -t * 0.72, t * 0.72, -h * 0.94, h * 0.94), PAGE, "body", fuse=False)
    for nm, y in (("cover", -t), ("coverb", t)):
        k.add(nm, box(-w, w, y - 0.007, y + 0.007, -h, h), LEATHER, "body", fuse=False, surface="leather")
    k.add("bookspine", box(-w - 0.008, -w + 0.008, -t - 0.007, t + 0.007, -h, h), LEATHER, "body", fuse=False, surface="leather")
    k.add("panel", box(-w * 0.62, w * 0.62, -t - 0.0105, -t, -h * 0.66, h * 0.66), LEATHER2, "body", fuse=False, surface="leather")
    k.add("panelin", box(-w * 0.44, w * 0.44, -t - 0.013, -t, -h * 0.5, h * 0.5), LEATHER, "body", fuse=False, surface="leather")
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        k.add(f"corner{i}", hull(F([(sx * w * 1.05, y, sz * h * 1.05) for y in (-t - 0.012, -t + 0.002)] + [(sx * w * 0.62, y, sz * h * 1.05) for y in (-t - 0.012, -t + 0.002)] + [(sx * w * 1.05, y, sz * h * 0.68) for y in (-t - 0.012, -t + 0.002)]), merge=4), STEEL, "body", fuse=False, surface="metal")
    k.add("clasp", box(w * 0.5, w * 1.1, -t - 0.013, t + 0.01, -0.012, 0.012), STEEL, "body", fuse=False, surface="metal")
    for j, (dy, dz) in enumerate(((-0.35, 0.0), (0.35, 0.0))):
        q = [F((x, -t - 0.017, z0)) for x, z0 in ((dy * w * 1.0, h * 1.1), (dy * w * 0.9, h * 0.35), (dy * w * 1.0, -h * 0.35), (dy * w * 1.1, -h * 1.1))]
        y0 = float(F((dy * w, 0, 0))[1])
        up = [on((a[0], y0, a[1]), (0.02, y0, 0.65), 0.012) for a in ((0.35, 0.95), (0.05, 1.2), (-0.35, 0.9))]
        dn = [on((a[0], y0, a[1]), (0.02, y0, 0.65), 0.012) for a in ((-0.35, 0.6), (-0.1, 0.35), (0.14, 0.35))]
        L = spline([*up[::-1], *q, *dn[::-1]], n=31)
        for i in range(len(L) - 1):
            d = L[i + 1] - L[i]; s = unit(*np.cross(d, (0.8, -0.55, 0.1) if i % 2 else (0.3, 0.3, 1)))
            V, Fc = torus((0, 0, 0), (0, 0, 1), 0.0098, 0.0042, seg=8, rseg=4)
            e = unit(*d); nn = np.cross(e, s); V = V * (1.45, 1, 1)
            k.add(f"link{j}{i}", outward((V @ np.stack([e, s, nn]) + (L[i] + L[i + 1]) / 2, Fc)), CHAIN, "body", fuse=False, surface="metal")


VOXEL = 0.0132
ALMOND = [(-1.0, -0.6), (-0.5, 0.0), (0.05, 0.38), (0.6, 0.66), (1.02, 0.8), (0.9, 0.05), (0.45, -0.6), (-0.1, -0.88), (-0.65, -0.9)]


def eye(u, v):
    """Yellow as a flash seen through cloud, a slit in it."""
    c = np.tile(srgb(EYE), (len(u), 1))
    c[np.hypot(u / 0.98, (v + 0.08) / 0.85) > 0.82] = srgb("#B9D25A")
    c[np.hypot((u + 0.08) / 0.15, (v + 0.08) / 0.62) < 1] = srgb(INK)
    return c


def held(k, reach, to="body"):
    """The outer part of a limb held back by the body: reach {bone: (near, far, share)}, a point of that bone gives up to share
    of its hold to `to`, none within near of the joint and all of it from far on, so that a long wing beats in the game's
    square cell. Nothing moves at rest."""
    import bpy
    joint = {n: np.array(k.arm.matrix_world @ k.arm.data.bones[n].head_local) for n in reach}
    for o in bpy.data.objects:
        if o.type != "MESH" or not len(o.data.vertices) or to not in o.vertex_groups: continue
        g, names = o.vertex_groups[to], {v.index: v.name for v in o.vertex_groups}; gain = {}
        for v in o.data.vertices:
            for q in v.groups:
                n = names[q.group]
                if n in reach and q.weight > 0:
                    a, z, share = reach[n]; w = q.weight * share * float(smoothstep(a, z, np.linalg.norm(np.array(o.matrix_world @ v.co) - joint[n])))
                    if w > 1e-4: q.weight -= w; gain[v.index] = gain.get(v.index, 0.0) + w
        for i, w in gain.items(): g.add([i], w, "ADD")


def furtunaur(src, out):
    k = Kit(src, coat="scales")
    b = Bird(k)
    add_body(b)
    for bone in HEADS:
        add_head(b, bone)
    add_harness(b)
    add_spines(b)
    add_wings(b)
    b.build(voxel=VOXEL, smooth=4, band=0.007, wband=0.035)
    E = []
    for bone, h in HEADS.items():
        pair = []
        for s in (1, -1):
            n = h.way((0.86 * s, -0.42, 0.28))
            pair.append((steady(k, h((0.0535 * s, -0.06, 0.02)), n, reach=0.0025), n))
        E.append(pair)
    def lay(state):
        for pair in E:
            lay_eyes(k, state, pair, (0.0275, 0.0185), ALMOND, eye, DARK, INK if state in ("Open", "Fierce") else "#AEBBC8", rimwide=1.32, shut=1.0, line=0.2, rings=10, segs=36)
    k.eye_states(lay)
    held(k, {"wingL": (0.2, 0.85, 0.52), "wingR": (0.2, 0.85, 0.52)})
    k.export(out)


if __name__ == "__main__":
    furtunaur(*args())
