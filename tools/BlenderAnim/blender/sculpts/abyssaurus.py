# Abyssaurus (No. 2882 of our own, grown from Dracovish) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/abyssaurus.py -- <the export's Abyssaurus.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2882-Abyssaurus.jpg) and its three views: Dracovish's two halves
# grown into one beast: the armoured fish's head the right way up, jaws agape, on a thick teal neck; under it a green
# drake on two great bent legs, brown and studded down its back, brown beneath; the drake's tail grown long and finned
# along both edges, swept back and round toward +X; and what a player must see first, the gills: three great striped
# fronds a side, swept back from behind its jaw, over a pale furrowed throat.
# For others (glacichthys.py takes them): FishHead (the armoured head of the old fishes in measures of its own length),
# line (a seam laid on any skin), scute (a keeled stud on any skin), frond (a striped gill), rays_on (a fin's rays along
# a bending tail).
# Joints: body (0, 0.044, 0.389), tail (0, 0.176, 0.346), head (0, 0, 0.529), jaw (0, 0.033, 0.637), leg (0.084, 0.044, 0.324).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, sheet, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
gp = sibling("gulpereel"); loft, cling = gp.loft, gp.cling
fang = sibling("devourmaw").fang
cutout = sibling("totemsight").cutout
side = sibling("voltcourser").side
pr = sibling("prismaria"); web = pr.web; pr.RIB = "#1F4A4A"
so, ex = sibling("somnarna"), sibling("excavabbit")

TEAL, TEALDK, TEALLT, NECK, JAW = "#54928F", "#33686C", "#76ACA2", "#3F7378", "#7CA694"
THROAT, THROATDK, MAW, SEAM = "#86A393", "#5C7D6E", "#13242A", "#24484E"
GREEN, GREENDK, GREENLT = "#4F6D43", "#3A5534", "#64834F"
BROWN, BROWNDK, BROWNLT, BELLY, BELLYDK = "#62573C", "#453C29", "#7C6F50", "#80704F", "#5E5139"
FIN = [(0.0, "#2C625F"), (0.45, "#40857A"), (1.0, "#69AC9C")]
TOOTH, CLAW = ("#8E927C", "#C9CBB4", "#E4E4D2"), ("#2C2A25", "#4B473D", "#6E695B")
EYE, INK = "#DDE9E2", "#0E1518"


def line(b, tree, name, pts, w, colour, bone, mirror=False, n=17, lift=0.0008, surface=None):
    """A seam in a hide: through pts, each brought down onto the skin, fine at both ends."""
    P = []
    for q in spline(pts, n=n):
        h = tree.find_nearest(Vector(q)); P.append(np.array(h[0]) + np.array(h[1]) * lift)
    b.add(name, outward(tube(P, w * np.interp(np.linspace(0, 1, n), [0, 0.15, 0.85, 1], [0.4, 1, 1, 0.4]), seg=6, per=1)), colour, bone, fuse=False, mirror=mirror, surface=surface)


def scute(b, tree, name, p, along, L, w, h, tones, bone, mirror=False):
    """A stud of horn: a keeled lump, long along the way it points, standing on the skin nearest p."""
    q = tree.find_nearest(Vector(p)); o, n = np.array(q[0]), np.array(q[1]); t = np.array(along, float); t = unit(*(t - n * (t @ n))); s = np.cross(n, t)
    P = [o + t * L * a + s * w * c + n * h * k for a, c, k in ((-1, 0, -0.3), (-0.6, 0.8, -0.3), (0.3, 1, -0.3), (0.9, 0.5, -0.3), (1, -0.4, -0.3), (0.3, -1, -0.3), (-0.6, -0.8, -0.3),
                                                               (-0.5, 0.5, 0.5), (0.25, 0.66, 0.6), (0.25, -0.66, 0.6), (-0.5, -0.5, 0.5), (-0.45, 0, 0.75), (0.45, 0, 1.0), (0.85, 0, 0.6))]
    V, F = hull(P, 5.0); b.add(name, (V, F), None, bone, tint=ex.lit(V, F, tones), fuse=False, mirror=mirror, surface="shell")


def frond(b, name, pts, w, face, tones, bone, ribs=5, thick=0.014, mirror=False, cup=0.3, n=22, nv=26):
    """A gill: a broad curved leaf drawn to a point along pts, ridged and striped from its root to its tip."""
    P = spline(pts, n=n); T, A, B = frames(P, face=face); W = w * np.interp(np.linspace(0, 1, n), [0, 0.12, 0.35, 0.6, 0.82, 1], [0.55, 0.85, 1.0, 0.8, 0.45, 0.13])
    def at(u, v):
        i = np.clip(np.round(u * (n - 1)).astype(int), 0, n - 1); s = 2 * v - 1
        return P[i] + A[i] * (s * W[i])[..., None] + B[i] * ((-cup * s * s + 0.09 * np.cos(math.pi * ribs * s)) * W[i])[..., None]
    V, F = outward(sheet(at, n, nv, thick)); u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, nv), indexing="ij")
    s = 2 * v - 1; k = 0.5 + 0.5 * np.cos(math.pi * ribs * s); C = ramp(np.clip(k.ravel() * 0.75 + 0.3 * u.ravel() - 0.05, 0, 1), tones)
    b.add(name, (V, F), None, bone, tint=np.vstack([C, C]), fuse=False, mirror=mirror, surface="skin")


class FishHead:
    """
    The armoured head of the old fishes, the right way up with its jaws agape, in measures of its own length: at(x, y, z)
    from the hinge of the jaw, y -1 at the snout and 0 at the back of its collar; the drawing's own pixels go through hd.
    """
    TOP = [(-0.97, 0.262, 0.185, 0.135), (-0.88, 0.366, 0.172, 0.182), (-0.74, 0.45, 0.115, 0.222), (-0.58, 0.49, 0.03, 0.258), (-0.42, 0.495, -0.03, 0.285), (-0.24, 0.49, -0.04, 0.285)]
    LOW = [(-0.955, -0.095, -0.2, 0.13), (-0.84, -0.115, -0.25, 0.185), (-0.66, -0.095, -0.25, 0.232), (-0.48, -0.03, -0.215, 0.262), (-0.3, 0.04, -0.13, 0.262)]

    def __init__(self, b, back, L, wide=1.0):
        self.b, self.o, self.L, self.w = b, np.array(back, float), L, wide

    def at(self, x, y, z):
        return self.o + np.array([x * self.w, y, z]) * self.L

    def local(self, P):
        return (P - self.o) / self.L / np.array([self.w, 1, 1])

    def hd(self, X, Y):
        """The drawing's head enlarged twice under a grid (a corner at 80, 110): its pixels as a place in the side view."""
        return self.o[1] + (X - 565) / 535 * self.L, self.o[2] + (330 - Y) / 535 * self.L

    def rows(self, R):
        return [(self.at(0, y, (t + l) / 2), (1, 0, 0), (0, 0, 1), w * self.w * self.L, (t - l) / 2 * self.L) for y, t, l, w in R]

    def lip(self, y):
        return np.interp(y, [r[0] for r in self.TOP], [r[2] for r in self.TOP])

    def gum(self, y):
        return np.interp(y, [r[0] for r in self.LOW], [r[1] for r in self.LOW])

    def half(self, y, R):
        return np.interp(y, [r[0] for r in R], [r[3] for r in R])

    def masses(self, skin, jaw, maw, bone="head", jawbone="head", square=2.35):
        b, L = self.b, self.L
        b.add("skull", loft(self.rows(self.TOP), seg=26, per=5, n=square), skin, bone)
        b.add("jaw", loft(self.rows(self.LOW), seg=24, per=5, n=square), jaw, jawbone)
        b.add("gullet", ell(self.at(0, -0.44, 0.0), (0.215 * L, 0.16 * L, 0.13 * L)), maw, bone)
        def roof(P):
            q = self.local(P); return inside(q[:, 2] - self.lip(q[:, 1]) - 0.03, 0.01) * inside(np.abs(q[:, 0]) - self.half(q[:, 1], self.TOP) + 0.05, 0.012) * inside(q[:, 1] + 0.4, 0.02) * inside(-0.93 - q[:, 1], 0.012)
        def floor(P):
            q = self.local(P); return inside(self.gum(q[:, 1]) - 0.03 - q[:, 2], 0.01) * inside(np.abs(q[:, 0]) - self.half(q[:, 1], self.LOW) + 0.05, 0.012) * inside(q[:, 1] + 0.4, 0.02) * inside(-0.92 - q[:, 1], 0.012)
        self.dark = [(roof, maw, ["skull"]), (floor, maw, ["jaw"])]

    def hollow(self):
        for m, c, on in self.dark:
            self.b.paint(m, c, on=on)

    def collar(self, tones, bone="head", surface="shell", grow=1.0, seam=SEAM, mid=0.165, up=0.335, down=0.27, half=0.3, back=None):
        """The shell behind the skull: a broad plate over crown and cheeks, its back edge slanting down and forward, a second under it."""
        L = self.L
        def shell(name, a0, front, back, r0, r1, c, lift, half):
            def at(u, v):
                q = np.radians(a0 + (180 - 2 * a0) * u); s = np.sin(q); f = np.interp(s, *zip(*front)); k = np.interp(s, *zip(*back)); y = f + (k - f) * v
                r = r0 + (r1 - r0) * np.sin(np.clip(v / 0.8, 0, 1) * math.pi / 2) + 0.05 * np.clip(np.sin(q), 0, 1) ** 2 * v - 0.12 * np.clip(v - 0.8, 0, 1); p = np.stack([np.cos(q) * half * r * self.w, y, mid + np.sin(q) * np.where(np.sin(q) > 0, up, down) * r], -1)
                return self.o + p * L
            V, F = outward(sheet(at, 45, 9, 0.052 * L)); self.b.add(name, (V, F), None, bone, tint=ex.lit(V, F, c), fuse=False, surface=surface); return BVHTree.FromPolygons(V.tolist(), F)
        front = [(-1, -0.42), (-0.2, -0.30), (0.5, -0.33), (1, -0.38)]; back = back or [(-1, -0.27), (-0.6, -0.19), (0.0, -0.05), (0.7, 0.0), (1, 0.005)]
        tree = shell("collar", -48, front, back, 1.035, 1.09 * grow, tones, 0, half)
        # its seams: the shade along its front edge, the crown's plate parted from the cheeks', each cheek's in two
        def on(a, v, r=1.2):
            q = math.radians(a); s = math.sin(q); f, k = np.interp(s, *zip(*front)), np.interp(s, *zip(*back))
            return self.at(math.cos(q) * half * r, f + (k - f) * v, mid + s * (up if s > 0 else down) * r)
        w = 0.0105 * L
        line(self.b, tree, "collaredge", [on(a, 0.03) for a in range(-44, 225, 12)], w, seam, bone, n=60, surface=surface)
        line(self.b, tree, "collarseam", [on(38, 0.03), on(42, 0.4), on(36, 0.8)], w, seam, bone, mirror=True, surface=surface)
        line(self.b, tree, "collarseamb", [on(38, 0.42), on(5, 0.5), on(-20, 0.32), on(-40, 0.45)], w, seam, bone, mirror=True, surface=surface)

    def teeth(self, up, low, tones, r=0.03, bone="head", jawbone="head"):
        """up and low: (y, how long, how far in or out) of each tooth of the +X side's rows; the kit gives the other side's."""
        L = self.L
        for i, (y, l) in enumerate(up):
            x = self.half(y, self.TOP) - 0.022; fang(self.b, f"tu{i}", self.at(x, y, self.lip(y) + 0.03), (0.06, -0.1 - 0.1 * (y < -0.9), -1), l * L, (r * 0.55 + l * 0.17) * L, bone, (0, 0.12, 0), tones, mirror=True, m=6)
        for i, (y, l) in enumerate(low):
            x = self.half(y, self.LOW) - 0.026; fang(self.b, f"tl{i}", self.at(x, y, self.gum(y) - 0.03), (0.06, -0.12, 1), l * L, (r * 0.55 + l * 0.17) * L, jawbone, (0, 0.12, 0), tones, mirror=True, m=6)


def rays_on(L, R, js, out_, lengths, lean, root=0.6, bend=0.22):
    """A fin's rays along a line of radii R: at each index of js a ray of three places, out from the line and drawn along it."""
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); rays = []
    for j, l in zip(js, lengths):
        o = np.array(out_(j) if callable(out_) else out_, float); o = unit(*(o - T[j] * (o @ T[j]))); p = L[j] + o * R[j] * root; d = unit(*(o + T[j] * lean))
        rays.append([p, p + d * l * 0.5 + T[j] * l * bend * 0.25, p + d * l + T[j] * l * bend])
    return rays


# ==== Abyssaurus =============================================================================================================
TAIL = [(0.0, 0.15, 0.375), (0.012, 0.27, 0.315), (0.06, 0.37, 0.25), (0.15, 0.425, 0.19), (0.255, 0.4, 0.145), (0.325, 0.31, 0.122), (0.352, 0.2, 0.116), (0.352, 0.1, 0.122), (0.345, 0.025, 0.13)]
TR = [0.122, 0.102, 0.08, 0.062, 0.048, 0.037, 0.027, 0.017, 0.005]
TL = spline(TAIL, n=121); TT = np.interp(np.linspace(0, 1, 121), np.linspace(0, 1, 9), TR)
KNEE, HOCK, ANKLE = np.array((0.142, -0.012, 0.222)), np.array((0.146, 0.122, 0.132)), np.array((0.15, 0.068, 0.045))


def add_body(b):
    row = lambda y, z, w, h, a: ((0, y, z), (1, 0, 0), (0, math.sin(math.radians(a)), math.cos(math.radians(a))), w, h)
    # breast to rump, and the thick neck that rises from it
    b.add("trunk", loft([row(-0.135, 0.36, 0.085, 0.075, -30), row(-0.09, 0.375, 0.118, 0.118, -18), row(-0.01, 0.382, 0.132, 0.14, -6), row(0.08, 0.382, 0.13, 0.138, 4), row(0.17, 0.368, 0.115, 0.118, 12)], seg=30, per=5), GREEN, "body")
    b.add("shoulder", ell((0.098, -0.095, 0.4), (0.05, 0.06, 0.062)), GREEN, "body", mirror=True)
    b.add("neck", loft([((0, -0.075, 0.39), (1, 0, 0), (0, 1, 0.35), 0.108, 0.098), ((0, -0.092, 0.455), (1, 0, 0), (0, 1, 0.2), 0.1, 0.094), ((0, -0.1, 0.53), (1, 0, 0), (0, 1, 0.05), 0.093, 0.087), ((0, -0.1, 0.605), (1, 0, 0), (0, 1, -0.05), 0.095, 0.093), ((0, -0.095, 0.68), (1, 0, 0), (0, 1, 0), 0.094, 0.094), ((0, -0.105, 0.73), (1, 0, 0), (0, 1, 0), 0.07, 0.074)], seg=28, per=5), NECK, "head")
    b.add("tail", tube(TL[::6], TT[::6], seg=22, per=3), GREEN, "tail")
    b.add("haunch", ell((0.108, 0.075, 0.325), (0.074, 0.1, 0.122), rot=(-14, 0, 0)), GREEN, "leg{s}", mirror=True)
    b.add("thigh", tube([(0.115, 0.06, 0.32), (0.132, 0.022, 0.262), KNEE + (0, 0.012, 0.006)], [0.085, 0.076, 0.056], seg=20), GREEN, "leg{s}", mirror=True)
    b.add("shin", tube([KNEE, KNEE * 0.5 + HOCK * 0.5 + (0, -0.004, 0.004), HOCK], [0.058, 0.055, 0.042], seg=20), GREEN, "leg{s}", mirror=True)
    b.add("meta", tube([HOCK + (0, 0.002, 0.004), (0.148, 0.096, 0.088), ANKLE], [0.043, 0.042, 0.044], seg=20), GREEN, "leg{s}", mirror=True)
    b.add("foot", ell((0.152, 0.03, 0.03), (0.054, 0.066, 0.03)), GREEN, "leg{s}", mirror=True)
    for i, a in enumerate((-22, 3, 28)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); p = np.array([0.152, 0.03, 0.026]) + d * 0.035
        b.add(f"toe{i}", tube([p, p + d * 0.035 + (0, 0, 0.005), p + d * 0.062 - (0, 0, 0.002)], [0.0255, 0.0245, 0.019]), GREEN, "leg{s}", mirror=True)
        fang(b, f"toeclaw{i}", p + d * 0.068 + (0, 0, 0.001), d + (0, 0, -0.1), 0.045, 0.0155, "leg{s}", (0, 0, -0.32), CLAW, mirror=True)
    fang(b, "dewclaw", (0.152, 0.108, 0.05), (0, 0.8, -0.5), 0.045, 0.0145, "leg{s}", (0, -0.1, -0.2), CLAW, mirror=True)
    # the little arms, held before the breast
    SH, EL, WR = np.array((0.128, -0.11, 0.388)), np.array((0.165, -0.095, 0.31)), np.array((0.15, -0.158, 0.246))
    b.add("upper", tube([SH, SH * 0.4 + EL * 0.6 + (0.005, 0, 0), EL], [0.045, 0.04, 0.033], seg=16), GREEN, "body", mirror=True)
    b.add("fore", tube([EL, EL * 0.5 + WR * 0.5 + (0.004, 0, 0), WR], [0.033, 0.032, 0.024], seg=16), GREEN, "body", mirror=True)
    b.add("palm", ell(WR + (0, -0.014, -0.014), (0.024, 0.024, 0.026)), GREEN, "body", mirror=True)
    for i, x in enumerate((-0.018, 0.001, 0.02)):
        p = WR + (x, -0.024, -0.028); q = p + (x * 0.4, -0.012, -0.024); b.add(f"finger{i}", tube([p, q], [0.0125, 0.0105], seg=10), GREEN, "body", mirror=True)
        fang(b, f"nail{i}", q - (0, 0, 0.004), (x * 4, -0.35, -1), 0.03, 0.0092, "body", (0, 0.3, 0), CLAW, mirror=True)
    web(b, "armfin", [[EL + np.array(p) * 0.001 for p in r] for r in (((12, 14, 26), (26, 34, 40), (30, 52, 62)), ((14, 18, 6), (30, 40, 10), (40, 62, 18)), ((12, 10, -14), (26, 30, -18), (32, 50, -18)), ((8, -4, -32), (18, 10, -40), (22, 26, -46)))], "body", FIN, cut=0.25, thick=0.008, mirror=True, n=4, nu=8)


def coat(b, H):
    """The colours: teal to the shoulders, green, a brown saddle, a brown belly, the pale throat to a point on the breast."""
    wob = lambda P, a=0.012: a * (np.sin(P[:, 1] * 46 + P[:, 0] * 30) + 0.6 * np.sin(P[:, 1] * 97 + 1.3))
    ty, tz = np.array(TL[:, 1]), np.array(TL[:, 2])
    def near(P):
        out_ = np.empty(len(P), int)
        for a in range(0, len(P), 4000):
            out_[a:a + 4000] = ((P[a:a + 4000, None] - TL[None, ::2]) ** 2).sum(2).argmin(1) * 2
        return out_
    b.paint(lambda P: 0.75 * smoothstep(0.2, 0.09, P[:, 2]), GREENDK, on=["shin", "meta", "foot", "toe", "thigh"])
    b.paint(lambda P: 0.5 * smoothstep(0.44, 0.49, P[:, 2]) * smoothstep(0.03, 0.08, np.abs(P[:, 0])), GREENLT, on=["trunk", "haunch", "shoulder"])
    # brown beneath, along the breast, the belly and the tail
    b.paint(lambda P: inside(P[:, 2] - np.interp(P[:, 1], [-0.2, -0.13, -0.05, 0.05, 0.16], [0.41, 0.39, 0.352, 0.325, 0.31]) - 0.3 * wob(P), 0.004) * inside(np.abs(P[:, 0]) - 0.115, 0.004), BELLY, on=["trunk"])
    b.paint(lambda P: inside(P[:, 2] - 0.368 + 0.5 * np.clip(np.abs(P[:, 0]) - 0.07, 0, 1), 0.006) * inside(np.abs(P[:, 0]) - 0.112, 0.004) * inside(P[:, 1] + 0.03, 0.01), BELLY, on=["shoulder"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.078, 0.004) * inside(P[:, 1] - 0.04, 0.01) * inside(0.262 - P[:, 2], 0.004) * inside(P[:, 2] - 0.335, 0.006), BELLY, on=["haunch", "thigh"])
    def under(P):
        j = near(P); o = P - TL[j]; r = TT[j]; return inside(o[:, 2] / r + 0.45, 0.06) * smoothstep(118, 100, j) * inside(0.1 - P[:, 1], 0.01)
    b.paint(under, BELLY, on=["tail"])
    # the saddle: down to a ragged edge on the flanks, narrowing down the tail to its middle
    def saddle(P):
        j = near(P); r = np.where(P[:, 1] > 0.16, (P[:, 2] - TL[j, 2]) / TT[j] - np.interp(j, [0, 30, 55, 66], [0.55, 0.62, 0.86, 1.3]), (P[:, 2] - np.interp(P[:, 1], [-0.1, 0.0, 0.12, 0.17], [0.5, 0.462, 0.452, 0.45])) / 0.1)
        return inside(-r + 6 * wob(P, 0.018), 0.04) * inside(-0.06 - P[:, 1], 0.004)
    b.paint(saddle, BROWN, on=["trunk", "tail", "haunch"])
    edge = lambda P: P[:, 2] - np.interp(P[:, 1], [-0.19, -0.12, -0.06, 0.0], [0.405, 0.435, 0.48, 0.52])
    b.paint(lambda P: inside(-edge(P) + 0.4 * wob(P, 0.01), 0.004) * inside(P[:, 1] - 0.03, 0.004), NECK, on=["neck", "trunk", "shoulder"])
    b.paint(lambda P: inside(edge(P) - 0.4 * wob(P, 0.01), 0.004) * inside(P[:, 1] + 0.0, 0.004), GREEN, on=["neck"])
    b.paint(lambda P: inside(P[:, 2] - 0.35, 0.006), BELLY, on=["neck"])
    # the throat, furrowed, down to a point
    lap = lambda P: np.abs(P[:, 0]) - np.interp(P[:, 2], [0.352, 0.41, 0.47, 0.6], [0.0, 0.052, 0.064, 0.07])
    b.paint(lambda P: inside(lap(P), 0.004) * inside(P[:, 1] + 0.1, 0.01) * inside(P[:, 2] - 0.62, 0.01), THROAT, on=["neck", "trunk"])
    b.paint(lambda P: 0.85 * inside(lap(P) + 0.004, 0.004) * inside(P[:, 1] + 0.1, 0.01) * inside(-np.cos(P[:, 0] / 0.0125 * math.pi + 9 * (P[:, 2] - 0.45) * np.sign(P[:, 0])) + 0.45, 0.3) * inside(P[:, 2] - 0.6, 0.02), THROATDK, on=["neck", "trunk"])
    b.paint(lambda P: inside(lap(P) - 0.012, 0.004) * inside(P[:, 2] - 0.415, 0.006) * inside(P[:, 1] + 0.1, 0.01) * inside(-lap(P), 0.003), BELLY, on=["trunk", "neck"])
    # the head: darker over the brow, pale along the lips
    b.paint(lambda P: 0.7 * inside(H.local(P)[:, 2] - H.lip(H.local(P)[:, 1]) - 0.085, 0.03), JAW, on=["skull"])
    b.paint(lambda P: 0.55 * smoothstep(0.36, 0.47, H.local(P)[:, 2]), TEALDK, on=["skull"])
    H.hollow()


def only(b, names, voxel=0.0075):
    """The skin of a few of the fused parts alone, so that nothing cast at them lands on a limb before them."""
    k = b.k; keep = k.parts; k.parts = [p for p in keep if p["name"].startswith(names)]; t = b.skin(voxel, 3); k.parts = keep
    return t


def add_marks(b, tree, H):
    hd = lambda X, Y, x=0.2: np.array([x, *H.hd(X, Y)])
    # the seams of the armour: over the eye from the nostril to the collar, and round the cheek's plate
    line(b, tree, "browseam", [hd(178, 116, 0.08), hd(230, 106, 0.09), hd(300, 118, 0.1), hd(402, 160, 0.11)], 0.0044, SEAM, "head", mirror=True)
    cheek = [hd(*q) for q in ((262, 235), (330, 172), (398, 178), (432, 232), (440, 285), (405, 332), (352, 338), (300, 292))]
    at = side(tree); P = [(p[1], p[2]) for p in cheek]
    b.add("cheekplate", cutout(at, spline([(y, z, 0) for y, z in P], per=3, closed=True)[:, :2], 0.0075, 0.012, 0.02), TEALLT, "head", fuse=False, mirror=True, surface="shell")
    for i, (X, Y, x) in enumerate(((52, 190, 0.03), (145, 194, 0.07))):
        p = hd(X, Y, x); q = tree.find_nearest(Vector(p)); o, n = np.array(q[0]), np.array(q[1]); b.add(f"nostril{i}", outward(ell(o, (0.0055, 0.0055, 0.0055), sub=2)), INK, "head", fuse=False, mirror=True, surface="skin")
    b.add("socket", cutout(so.Face(tree, (0.095, *H.hd(232, 172)), (0.8, -0.58, 0.16)).at, so.oval(0.038, 0.037, n=24), 0.0018, 0.006, 0.015), TEALDK, "head", fuse=False, mirror=True, surface="skin")
    # studs down the back: a crest of points in the middle, rows of keeled lumps either side, lesser down the tail
    for i, y in enumerate(np.linspace(0.012, 0.15, 7)):
        q = tree.ray_cast(Vector((0, y, 0.9)), Vector((0, 0, -1))); p = np.array(q[0]); g = 1 - 0.25 * abs(i - 3) / 3
        fang(b, f"crest{i}", p - (0, 0, 0.004), (0, 0.55, 0.85), 0.04 * g, 0.0175 * g, "body", (0, 0.3, 0), (BROWNDK, BROWN, BROWNLT), m=5)
    for r, (x, z, ys, g) in enumerate(((0.045, 0.52, np.linspace(-0.045, 0.15, 7), 1.0), (0.09, 0.49, np.linspace(-0.055, 0.14, 6), 1.08))):
        for i, y in enumerate(ys):
            for s in (1, -1):
                scute(b, tree, f"scute{r}{i}{s}", (x * s, y + 0.006 * s, z), (0, 1, -0.1), 0.0165 * g, 0.012 * g, 0.012 * g, (BROWNDK, BROWN, BROWNLT), "body")
    T = np.gradient(TL, axis=0)
    for i, j in enumerate(range(4, 66, 7)):
        t = unit(*T[j]); sd = unit(*np.cross(t, (0, 0, 1.0))); up = np.cross(sd, t); g = 1 - j / 90
        if j < 26:
            fang(b, f"tailcrest{i}", TL[j] + up * TT[j] * 0.96, up + t * 0.7, 0.036 * g, 0.0165 * g, "tail", t * 0.3, (BROWNDK, BROWN, BROWNLT), m=5)
        for s in (1, -1):
            scute(b, tree, f"tailscute{i}{s}", TL[j] + (sd * s * 0.72 + up * 0.68) * TT[j], t, 0.0165 * g, 0.012 * g, 0.012 * g, (BROWNDK, BROWN, BROWNLT), "tail")
    # the plates of its thighs, each over the next one down, and the rings on its shoulders
    f = unit(0.72, -0.7, 0); e = unit(0.7, 0.72, 0); c = np.array((0.145, 0.015, 0.0)); at = sibling("cerberhound").caster(only(b, ("haunch", "thigh")), lambda u, v: (c + e * u + np.array([0, 0, v]) + f * 0.2, -f))
    for i, (z, w, y) in enumerate(((0.392, 0.03, 0.03), (0.352, 0.037, 0.018), (0.31, 0.038, 0.008), (0.27, 0.035, 0.0))):
        O = [(-w + y, z + 0.022), (y, z + 0.03), (w + y, z + 0.022), (w * 1.05 + y, z - 0.012), (0.35 * w + y, z - 0.015), (y - 0.1 * w, z - 0.027), (-0.6 * w + y, z - 0.013), (-w * 1.04 + y, z - 0.012)]
        b.add(f"plate{i}", cutout(at, O, 0.0075 - 0.0013 * i, 0.016, 0.022), (BROWNLT, BROWN)[i % 2], "leg{s}", fuse=False, mirror=True, surface="shell")
    for i, (y, z, r) in enumerate(((-0.105, 0.425, 0.0085), (-0.088, 0.41, 0.0075), (-0.112, 0.403, 0.0085), (-0.092, 0.39, 0.006))):
        b.add(f"spot{i}", cutout(side(tree), so.oval(r, r * 0.85, (y, z), n=12), 0.0045, 0.006, 0.02), BROWN, "body", fuse=False, mirror=True, surface="skin")


def add_fins(b):
    # the gills, what a player must see first: three great fronds a side, spread out from the neck
    tones = [(0.0, "#3D7470"), (0.5, "#6FA497"), (1.0, "#A3CDBB")]
    for i, (P, w) in enumerate(((((0.08, -0.155, 0.615), (0.13, -0.09, 0.618), (0.158, -0.03, 0.628), (0.172, 0.03, 0.652)), 0.034), (((0.08, -0.17, 0.575), (0.13, -0.115, 0.562), (0.158, -0.062, 0.562), (0.174, -0.008, 0.572)), 0.034), (((0.072, -0.18, 0.54), (0.115, -0.145, 0.512), (0.141, -0.103, 0.499), (0.158, -0.055, 0.498)), 0.029))):
        frond(b, f"gill{i}", P, w, (0.8, -0.6, 0.12), tones, "head", mirror=True)
    # the small fin down the nape, leaning toward +X so that both cameras find it
    N = [(0.0, 0.0), (0.0, 0.03), (0.003, 0.036), (0.004, 0.03)]; zs = (0.735, 0.68, 0.625, 0.575); ls = (0.03, 0.062, 0.06, 0.036)
    web(b, "napefin", [[(0.0, -0.03, z), (0.018 * l / 0.06, -0.03 + l * 0.6, z + 0.006), (0.04 * l / 0.06, -0.022 + l, z - 0.012)] for z, l in zip(zs, ls)], "head", FIN, cut=0.3, n=4, nu=9)
    up = lambda j: np.array([0.0, 0, 1.0]) + np.array([0.3, 0, 0]) * (j < 40)
    js = list(range(36, 119, 9)); ls = np.interp(js, [36, 50, 66, 84, 104, 117], [0.055, 0.092, 0.088, 0.088, 0.11, 0.1])
    web(b, "tailfin", rays_on(TL, TT, js, up, ls, 0.55), "tail", FIN, cut=0.3, n=5, nu=10)
    js = list(range(80, 120, 6)); ls = np.interp(js, [80, 92, 106, 117], [0.045, 0.078, 0.092, 0.085])
    web(b, "tailkeel", rays_on(TL, TT, js, (0, 0, -1.0), ls, 0.6), "tail", FIN, cut=0.3, n=5, nu=9)


def weigh(P, W, bi):
    """The neck passes from the body to the head along its length; the long tail, whose bone would whip it through the legs, follows by a share."""
    legs = W[:, bi["legL"]] + W[:, bi["legR"]]; tot = np.maximum(W.sum(1), 1e-9); lg = legs / tot; rest = 1 - lg; h = smoothstep(0.42, 0.57, P[:, 2]) * (P[:, 1] < 0.14)
    d = np.empty(len(P), int)
    for a in range(0, len(P), 4000):
        d[a:a + 4000] = ((P[a:a + 4000, None] - TL[None]) ** 2).sum(2).argmin(1)
    tail = W[:, bi["tail"]] / tot; t = np.where(tail > 0.02, 0.42 * smoothstep(4, 46, d), 0.0) * (P[:, 1] > 0.0); R = np.zeros_like(W); R[:, bi["legL"]] = W[:, bi["legL"]] / tot; R[:, bi["legR"]] = W[:, bi["legR"]] / tot
    j = W[:, bi["jaw"]] / tot * smoothstep(-0.12, -0.33, P[:, 1]) * 0.3
    R[:, bi["head"]] = rest * h * (1 - j); R[:, bi["jaw"]] = rest * h * j; R[:, bi["tail"]] = rest * (1 - h) * t; R[:, bi["body"]] = rest * (1 - h) * (1 - t)
    return R


ROUND = so.oval(1.0, 1.0, n=20)


def abyssaurus(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    H = FishHead(b, (0, -0.024, 0.616), 0.342)
    add_body(b); H.masses(TEAL, JAW, MAW, jawbone="jaw"); coat(b, H)
    tree = b.skin(0.0075, 3)
    H.collar((TEALDK, "#4A8483", "#5F9A95"), seam="#2E5C60"); add_marks(b, tree, H); add_fins(b)
    H.teeth([(-0.945, 0.1), (-0.875, 0.06), (-0.81, 0.055), (-0.735, 0.165), (-0.65, 0.05), (-0.585, 0.055), (-0.525, 0.045)], [(-0.925, 0.115), (-0.845, 0.055), (-0.76, 0.14), (-0.675, 0.05), (-0.61, 0.065), (-0.55, 0.045)], TOOTH)
    b.add("tongue", ell(H.at(0, -0.62, -0.085), (0.13 * H.L, 0.22 * H.L, 0.035 * H.L)), "#2E5458", "jaw", fuse=False, surface="skin")
    k.weigh = weigh
    cling(b, voxel=0.0075, smooth=3, band=0.006, wband=0.05)
    P, F, _ = k.surfaces[k.name]
    skin = BVHTree.FromPolygons(P.tolist(), F)
    disc = lambda r, c=(0, 0), n=16: so.oval(r, r, c, n=n)
    ex.eyes_of(b, skin, (0.095, *H.hd(232, 172)), (0.8, -0.58, 0.16), (0.026, 0.026), ROUND, [(None, EYE, None), (disc(0.45), INK, None), (disc(0.17, (-0.14, 0.18), 9), "#FFFFFF", None)], INK, brow=(0.18, 0.5), line=0.26, rim=1.16, fine=0.012)
    k.export(out)


if __name__ == "__main__":
    abyssaurus(*args())
