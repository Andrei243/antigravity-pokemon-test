# Ponyta sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ponyta.py -- <the export's Ponyta.glb> <out.glb>
# From its 3D picture: a sturdy foal with a round barrel, a thick neck held up and a head a third as long as the body, its
# muzzle small and blunt. All its hair is fire, one broad mass at a time, yellow at the root and red at the tips: a
# forelock as big as the head that stands up from between the eyes and sweeps back, a mane that runs down the nape in
# tongues, a tail like a torn banner, and a tongue behind each elbow and each hock. Ears laid back, pink within; a black
# eye with one glint; grey hooves. The head is turned a little aside so that both of the game's cameras see its profile.
# rapidash.py is grown from this script (Flame, hooves, coat); the kit with a turned head is luxio.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bmesh
import numpy as np
from sculptkit import Kit, ell, tube, blade, inside, smoothstep, unit, spline, outward, args, sibling

lx = sibling("luxio"); lock, so, ex, cutout = lx.lock, lx.so, lx.ex, lx.cutout
hoof = sibling("hoarsteed").hoof

COAT, NOSTRIL, INK, PINK = "#EFE499", "#8C7C4C", "#17130F", "#E46C7C"
HOOF = ("#6E6A8A", "#8D89AA", "#AFABC8")
FIRE = [(0.0, "#FFC21A"), (0.3, "#FFAE12"), (0.52, "#FF8A12"), (0.74, "#FA5E12"), (1.0, "#EE3A10")]


# ---- fire ---------------------------------------------------------------------------------------------------------------------
class Flame:
    """A flame as one smooth mass that gives its own light: broad licks laid along lines, each flattened across a face,
    fused in a mesh of their own and painted by how far from its root each point is, in streaks that run with the lick."""

    def __init__(self, b, name, face, flat=0.5):
        self.b, self.name, self.face, self.flat, self.n, self.L = b, name, unit(*face), flat, 0, []

    def lick(self, pts, radii, bone, heat=(0.0, 1.0), flat=None, face=None):
        """heat: how far toward red its root and its tip are."""
        f = self.face if face is None else unit(*face)
        V, F = tube(pts, radii, seg=14, per=5); C = spline(pts, per=16); near = C[np.argmin(((V[:, None, :] - C[None]) ** 2).sum(2), axis=1)]
        V = V - np.outer(((V - near) @ f) * (1 - (self.flat if flat is None else flat)), f)
        self.b.add(f"{self.name}{self.n}", outward((V, F)), FIRE[0][1], bone, surface="glow"); self.n += 1
        q = np.linspace(0, 1, len(C)); r = np.interp(q, np.linspace(0, 1, len(radii)), radii)
        self.L.append((self.b.out(C), np.maximum(r, 0.006), heat[0] + (heat[1] - heat[0]) * q))

    def torn(self, spine, half, side, bone, licks, heat=(0.0, 1.0), up=None):
        """A banner of fire: spine its middle line, half its half width at each point; licks (where along it, which edge,
        length, width, how far it leans out of the flow) tear its edges."""
        self.lick(spine, half, bone, heat)
        S = spline(spine, per=16); T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); m = len(S)
        w = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(half)), half)
        for t, e, L, r, lean in licks:
            i = int(round(t * (m - 1))); d = T[i]; o = unit(*np.cross(self.face, d)) * e; a = math.radians(lean); p = S[i] + o * w[i] * 0.45
            q = unit(*(d * math.cos(a) + o * math.sin(a))); h0 = heat[0] + (heat[1] - heat[0]) * t
            self.lick([p, p + q * L * 0.4, p + q * L * 0.72 + d * L * 0.04, p + q * L * 0.88 + d * L * 0.22], [r, r * 0.86, r * 0.46, 0.003], bone, (h0, min(h0 + 0.5, 1.0)))

    def build(self, voxel=0.0075, weigh=None):
        L = self.L
        def heat(P):
            w, s = np.full(len(P), 1e-9), np.zeros(len(P))
            for C, r, h in L:
                D = np.sqrt(((P[:, None] - C[None]) ** 2).sum(2)) / r[None]; i = D.argmin(1); d = D[np.arange(len(P)), i]; k = np.exp(-2.2 * d ** 2)
                w += k; s += k * (h[i] + 0.2 * np.clip(d - 0.4, 0, 1))
            h = s / w; x = P @ unit(0.3, 0.55, -0.75) * 95; y = P @ unit(0.6, 0.6, 0.55) * 30                           # long streaks that run with the wind
            return h + 0.075 * np.sin(x + 1.6 * np.sin(y)) * smoothstep(0.1, 0.35, h)
        cache = {}
        def H(P):
            if "h" not in cache or len(cache["h"]) != len(P):
                cache["h"] = heat(P)
            return cache["h"]
        for (t0, _), (t1, c) in zip(FIRE, FIRE[1:]):
            self.b.k.paint(lambda P, t0=t0, t1=t1: smoothstep(t0, t1, H(P)), c)
        if weigh:
            self.b.k.weigh = weigh
        crumbs(self.b.k.build(voxel=voxel, smooth=2, name=self.name, wband=0.05))


def crumbs(ob, least=60):
    """Takes away the specks the remesh leaves in the air past a lick's thin point."""
    bm = bmesh.new(); bm.from_mesh(ob.data); seen, dead = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        part, todo = [], [v]; seen.add(v.index)
        while todo:
            q = todo.pop(); part.append(q)
            for e in q.link_edges:
                o = e.other_vert(q)
                if o.index not in seen:
                    seen.add(o.index); todo.append(o)
        if len(part) < least:
            dead += part
    bmesh.ops.delete(bm, geom=dead, context="VERTS"); bm.to_mesh(ob.data); bm.free()


def shared(where, frm, to, share):
    """A weigh for build(): of what hangs on one bone, a share by place is handed to another."""
    def f(P, W, bi):
        s = share * np.clip(where(P), 0, 1); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); g = W[:, bi[frm]] * s; W[:, bi[frm]] -= g; W[:, bi[to]] += g
        return W
    return f


# ---- the foal -----------------------------------------------------------------------------------------------------------------
FORE = {"R": (0.088, -0.215), "L": (0.088, -0.135)}
HIND = {"R": (0.09, 0.265), "L": (0.09, 0.165)}


def legs(b, fore, hind, elbow, hock, F, H_, thick=1.0, hoofs=(0.044, 0.056)):
    """F and H_: each side's hoof; the forelegs straight with a knee, the hind legs bent at stifle and hock."""
    for s in ("R", "L"):
        x, y = F[s]; xh, yh = H_[s]; k = thick
        b.each("foremass" + s, lambda q: ell((0.066, fore + 0.0, elbow + 0.035), (0.058 * k, 0.082, 0.12)), COAT, "leg{s}") if s == "R" else None
    b.each("fore", lambda q: tube([(0.074, fore + 0.004, elbow + 0.02), (0.082, fore + 0.35 * (F[q][1] - fore), 0.27), (F[q][0], fore + 0.72 * (F[q][1] - fore) - 0.004, 0.185), (F[q][0], F[q][1] + 0.006, 0.105), (F[q][0], F[q][1], 0.05)],
                                  np.array([0.062, 0.048, 0.041, 0.033, 0.038]) * thick), COAT, "leg{s}")
    b.each("haunch", lambda q: ell((0.066, hind + 0.02 + 0.25 * (H_[q][1] - hind), elbow + 0.045), (0.062 * thick, 0.1, 0.13), rot=(-14, 0, 0)), COAT, "hind{s}")
    b.each("hind", lambda q: tube([(0.074, hind - 0.0 + 0.3 * (H_[q][1] - hind), elbow - 0.0), (0.082, H_[q][1] + 0.022, 0.28), (H_[q][0], H_[q][1] + hock, 0.2), (H_[q][0], H_[q][1] + 0.02, 0.105), (H_[q][0], H_[q][1], 0.05)],
                                  np.array([0.074, 0.054, 0.04, 0.032, 0.037]) * thick), COAT, "hind{s}")
    for q, m in (("R", 1), ("L", -1)):
        for nm, t, bone in (("forehoof", F, "leg"), ("hindhoof", H_, "hind")):
            hoof(b, nm + q, (t[q][0] * m, t[q][1] + 0.004), hoofs[0], hoofs[1], HOOF, bone + q, mirror=False)


def add_body(b):
    b.add("barrel", ell((0, 0.03, 0.445), (0.112, 0.225, 0.118)), COAT, "body")
    b.add("chest", ell((0, -0.145, 0.46), (0.108, 0.108, 0.142)), COAT, "body")
    b.add("croup", ell((0, 0.185, 0.455), (0.115, 0.12, 0.122)), COAT, "body")
    b.add("neck", tube([(0, -0.15, 0.49), (0, -0.19, 0.6), (0, -0.225, 0.7), (0, -0.25, 0.77)], [0.115, 0.093, 0.08, 0.074]), COAT, "head")
    legs(b, -0.155, 0.2, 0.37, 0.05, FORE, HIND)


H = np.array([0, -0.29, 0.775])


def add_head(b):
    b.look((0, -0.215, 0.7), yaw=-27, pitch=4)
    b.add("skull", ell(H, (0.082, 0.1, 0.086)), COAT, "head")
    b.add("jaw", ell(H + (0, 0.0, -0.045), (0.068, 0.085, 0.062)), COAT, "head")
    b.add("muzzle", tube([H + (0, -0.05, -0.012), H + (0, -0.13, -0.05), H + (0, -0.175, -0.068)], [0.071, 0.054, 0.05]), COAT, "head")
    for m in ("ear",):                                                                             # laid back, hollow and pink within
        A = [H + (0.05, 0.045, 0.06), H + (0.085, 0.095, 0.088), H + (0.115, 0.155, 0.102), H + (0.135, 0.205, 0.104)]
        lock(b, "ear", A, [0.03, 0.042, 0.032, 0.003], (0.5, -0.25, 0.8), COAT, "head", f=0.42, fuse=False, mirror=True, seg=14)
        B = [p + unit(0.5, -0.35, 0.62) * 0.0125 for p in A]
        lock(b, "earin", [B[1] * 0.75 + B[2] * 0.25, B[1] * 0.25 + B[2] * 0.75, B[2] * 0.35 + B[3] * 0.65], [0.02, 0.0215, 0.003], (0.5, -0.25, 0.8), PINK, "head", f=0.5, fuse=False, mirror=True, seg=12, surface="skin")
    b.ahead()


def add_face(b, tree):
    for s in (1, -1):
        n = so.Face(tree, H + (0.03, -0.21, -0.05), (0.75, -0.8, 0.25), s)
        b.add(f"nostril{s}", cutout(n.at, so.oval(0.0075, 0.0125), 0.003, 0.008, 0.01), NOSTRIL, "head", fuse=False, surface="skin")
        m = so.Face(tree, H + (0.045, -0.165, -0.093), (0.9, -0.5, -0.25), s)
        b.add(f"mouth{s}", cutout(m.at, so.stroke([(-0.042, 0.003), (-0.015, -0.004), (0.018, -0.002), (0.034, 0.007)], 0.0065), 0.003, 0.008, 0.012), NOSTRIL, "head", fuse=False, surface="skin")


def add_eyes(b, tree):
    O = [(-1.05, -0.3), (-0.75, 0.38), (-0.15, 0.86), (0.5, 0.95), (1.05, 0.78), (0.95, 0.2), (0.6, -0.5), (0.0, -0.86), (-0.6, -0.72)]
    ex.eyes_of(b, tree, H + (0.074, -0.055, 0.014), unit(0.86, -0.5, 0.1), (0.031, 0.034), O, [(None, INK, None), (so.oval(0.24, 0.32, (-0.25, 0.32)), "#FFFFFF", None)], INK, brow=(0.2, 0.7), rim=1.05, line=0.3, fine=0.014)


def add_fire(b):
    # the forelock: as large as the head, from between the eyes up and over the crown and away behind it
    b.again()
    f = Flame(b, "flame.forelock", (1, 0, 0), flat=0.78); q = lambda y, z, x=0.0: H + (x, y, z)
    f.lick([q(-0.088, 0.03), q(-0.1, 0.105), q(-0.05, 0.165), q(0.05, 0.19), q(0.15, 0.185)], [0.046, 0.088, 0.1, 0.068, 0.02], "head", (0.0, 0.62))
    f.lick([q(-0.03, 0.12), q(0.03, 0.18), q(0.11, 0.215), q(0.175, 0.235), q(0.205, 0.275)], [0.075, 0.07, 0.048, 0.024, 0.003], "head", (0.15, 1))
    f.lick([q(0.0, 0.1), q(0.07, 0.125), q(0.135, 0.14), q(0.195, 0.185)], [0.07, 0.056, 0.032, 0.003], "head", (0.25, 1))
    f.lick([q(0.0, 0.06), q(0.06, 0.08), q(0.11, 0.075), q(0.15, 0.1)], [0.06, 0.045, 0.026, 0.003], "head", (0.3, 0.95))
    for s in (1, -1):
        f.lick([q(-0.075, 0.05, 0.02 * s), q(-0.06, 0.115, 0.05 * s), q(0.02, 0.15, 0.055 * s), q(0.1, 0.165, 0.045 * s), q(0.15, 0.205, 0.05 * s)], [0.034, 0.05, 0.05, 0.03, 0.003], "head", (0.0, 0.95))
    b.ahead()
    f.build(0.0085, weigh=shared(lambda P: smoothstep(0.93, 1.03, P[:, 2]), "head", "mane", 0.4))
    # the mane: down the nape to the withers, tongues that lean back; it stands on the neck's own bones
    f = Flame(b, "flame.mane", (1, 0, 0), flat=0.7)
    N = np.array([(0.012, -0.165, 0.83), (0.006, -0.128, 0.755), (0, -0.1, 0.67), (0, -0.075, 0.6), (0, -0.03, 0.555), (0, 0.05, 0.55)])
    f.lick(N, [0.036, 0.044, 0.044, 0.042, 0.032, 0.008], "head", (0.0, 0.12))
    for i, (t, L, r) in enumerate(((0.02, 0.13, 0.036), (0.2, 0.145, 0.04), (0.38, 0.14, 0.04), (0.55, 0.13, 0.038), (0.72, 0.11, 0.034), (0.9, 0.09, 0.028))):
        p = spline(N, n=101)[int(t * 100)]; x = 0.018 * (-1) ** i; d = unit(x * 6, 1, 0.12 + 0.5 * t)
        f.lick([p, p + d * L * 0.45, p + d * L * 0.75 + (0, 0, L * 0.12), p + d * L * 0.85 + (x * 0.5, 0, L * 0.45)], [r, r * 0.9, r * 0.5, 0.003], "head" if t < 0.75 else "body", (0.08, 0.95))
    f.build(0.0075, weigh=lambda P, W, bi: neck_share(P, W, bi, 0.54, 0.68))
    # the tail: one torn banner, up and back and out to its right, where both cameras see its face
    f = Flame(b, "flame.tail", (0.72, -0.69, 0.06), flat=0.42)
    A = lambda u, z: np.array([0.62 * u, 0.27 + 0.78 * u, z])
    f.torn([A(-0.03, 0.505), A(0.06, 0.55), A(0.16, 0.615), A(0.25, 0.69), A(0.31, 0.77), A(0.335, 0.87)], [0.044, 0.084, 0.1, 0.086, 0.052, 0.004], None, "tail",
           ((0.16, 1, 0.09, 0.034, 58), (0.33, 1, 0.13, 0.046, 40), (0.52, 1, 0.15, 0.044, 27), (0.72, 1, 0.1, 0.028, 22), (0.2, -1, 0.09, 0.034, 58), (0.36, -1, 0.12, 0.042, 48), (0.52, -1, 0.15, 0.046, 40), (0.68, -1, 0.12, 0.034, 40), (0.82, -1, 0.08, 0.022, 34)), (0.0, 0.95))
    f.build(0.0085)
    # a tongue behind each elbow and each hock
    for s, m in (("R", 1), ("L", -1)):
        f = Flame(b, "flame.leg" + s, (0.8, -0.59, 0.05), flat=0.48); y, yh = FORE[s][1], HIND[s][1]
        p = np.array([0.084 * m, -0.115 + 0.3 * (y + 0.15), 0.335]); add_tongue(f, p, m, 0.115, "leg" + s)
        p = np.array([0.086 * m, yh + 0.058, 0.3]); add_tongue(f, p, m, 0.12, "hind" + s)
        f.build(0.0075)


def neck_share(P, W, bi, low, high):
    """What stands on the nape bends with it: of the body below, of the head above."""
    s = smoothstep(low, high, P[:, 2]); W = np.zeros_like(W); W[:, bi["head"]] = s; W[:, bi["body"]] = 1 - s
    return W


def add_tongue(f, p, m, L, bone):
    """A tongue of fire that clings behind a leg and licks back and up in three points."""
    for dy, dz, l, r, z0 in ((1, 0.5, 1.0, 0.3, 0.02), (1, 0.12, 0.85, 0.27, -0.025), (1, -0.25, 0.6, 0.22, -0.06)):
        d = unit(0.6 if m > 0 else 0.35, dy, dz); q = p + (0, -0.015, z0)
        f.lick([q, q + d * L * l * 0.45, q + d * L * l * 0.75 + (0, 0, L * 0.12), q + d * L * l * 0.85 + (0, 0, L * 0.4)], [L * r * 0.8, L * r, L * r * 0.55, 0.003], bone, (0.05, 0.95))


def ponyta(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_head(b)
    b.again(); tree = b.skin(0.0075); add_face(b, tree); b.ahead()
    b.build(voxel=0.0075, smooth=5)
    b.again(); add_eyes(b, tree); b.ahead()
    add_fire(b)
    k.export(out)


if __name__ == "__main__":
    ponyta(*args())
