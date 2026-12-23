# Arcanine (No. 59) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/arcanine.py -- <the export's Arcanine.glb> <out.glb>
# From its two pictures: a great orange dog whose front half is fur. A cream mane as wide as half its height that stands
# up in points over the brow, frames the face and falls over the breast to the elbows; an orange mask that runs from the
# nose's bridge round each hard eye into an orange ear; heavy legs set apart on broad paws, black zigzags across them;
# black bars that taper down its flank; cream feathers behind elbow and hock; and a tail as large as its body that rises
# in one mass and falls over in a second. Stripes are paint, fur a fused mass with broad thin tufts that break its edge.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, inside, unit, tri, outward, spline, args, sibling

g = sibling("glacirune"); ramp = g.ramp
rt = sibling("raitenko")
eyes5 = sibling("pharaurum").eyes5
cutout = sibling("totemsight").cutout
poly = sibling("voltcourser").poly
Fur = sibling("dambarel").Fur
swell = sibling("bossquawk").swell

ORANGE, ORANGEDK = "#DF8540", "#C06C30"
CREAM, CREAMDK, CREAMLT = "#E3D5B9", "#C6B495", "#EDE2CC"
STRIPE, INK, NOSE = "#24272C", "#1E1614", "#17161A"
FUR = [(0, CREAM), (0.55, CREAM), (1, CREAMLT)]
FUR2 = [(0, CREAM), (0.5, "#D5C6AA"), (1, "#DACCB2")]

HC = np.array([0, -0.315, 0.695])
BIG = 1.17                                                                     # the head as written, made so much larger
gr = lambda q: HC + (np.asarray(q, float) - HC) * BIG
SK = np.array([0.122, 0.112, 0.112])
OUT, UP = np.array([0.62, 0.785, 0]), np.array([0, 0, 1.0])
T = lambda r, z, o=0.0: np.array([0, 0.27, 0]) + OUT * r + np.array([0.785, -0.62, 0]) * o + UP * z      # the tail's plane


class Coat(Fur):
    """Dambarel's tufts, broad and thin, in tones so near one another that only their tips are seen."""

    def tuft(self, *a, **kw):
        super().tuft(*a, **kw)
        p = self.b.k.parts[-1]; n = len(p["V"]) // 6; w = np.tile([0.72, 0.95, 1.1, 0.95, 0.72, 0.6], n)[:, None]
        p["tint"] = np.clip(p["tint"] / w * np.tile([0.9, 0.98, 1.02, 0.98, 0.9, 0.8], n)[:, None], 0, 1)


def add_body(b):
    A = lambda n, s, c=ORANGE, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("chest", ell((0, -0.15, 0.415), (0.138, 0.15, 0.145)))
    A("middle", ell((0, 0.04, 0.42), (0.118, 0.17, 0.115)))
    A("croup", ell((0, 0.2, 0.425), (0.135, 0.13, 0.132)))
    rt.beast_leg(b, "fore", "leg{s}", ORANGE, ((0.098, -0.165, 0.385), (0.08, 0.1, 0.125)), (0, 0, 0), [(0.112, -0.17, 0.37), (0.124, -0.165, 0.25), (0.128, -0.18, 0.15), (0.128, -0.19, 0.07)], [0.08, 0.071, 0.064, 0.062])
    rt.beast_leg(b, "hind", "hind{s}", ORANGE, ((0.108, 0.185, 0.36), (0.094, 0.155, 0.158)), (-18, 0, 0), [(0.12, 0.17, 0.33), (0.13, 0.195, 0.22), (0.134, 0.26, 0.145), (0.134, 0.25, 0.065)], [0.105, 0.085, 0.055, 0.055])
    rt.beast_paw(b, "forepaw", "leg{s}", ORANGE, ORANGE, (0.134, -0.215, 0), (0.084, 0.102, 0.052), toes=3, claws=0)
    rt.beast_paw(b, "hindpaw", "hind{s}", ORANGE, ORANGE, (0.138, 0.225, 0), (0.08, 0.1, 0.048), toes=3, claws=0)
    b.paint(lambda P: inside(P[:, 2] - 0.325 - 0.006 * np.sin(P[:, 1] * 120), 0.01) * inside(np.abs(P[:, 0]) - 0.07, 0.01), CREAM, on=["chest", "middle", "croup"])
    b.paint(lambda P: inside(P[:, 2] - 0.30, 0.02) * inside(np.abs(P[:, 0]) - 0.058, 0.01) * (P[:, 1] > 0.02), CREAM, on=["hind", "croup"])
    # bars that hang from the back and taper, seen from the side
    at = lambda y, z: (y, z)
    for O in ([(-0.10, 0.60), (-0.055, 0.60), (-0.03, 0.47), (0.0, 0.36), (-0.045, 0.42), (-0.085, 0.50)],
              [(-0.01, 0.60), (0.035, 0.60), (0.062, 0.49), (0.075, 0.35), (0.03, 0.43), (0.012, 0.51)],
              [(0.09, 0.60), (0.135, 0.60), (0.157, 0.48), (0.14, 0.325), (0.116, 0.42), (0.104, 0.51)],
              [(0.18, 0.60), (0.225, 0.60), (0.236, 0.47), (0.195, 0.305), (0.19, 0.41), (0.186, 0.50)],
              [(0.262, 0.515), (0.31, 0.50), (0.318, 0.42), (0.225, 0.275), (0.256, 0.385)]):
        b.paint(lambda P, m=poly(O, at, 0.003), c=0.045 if O[0][0] > 0.25 else -1: m(P) * (np.abs(P[:, 0]) > c), STRIPE, on=["chest", "middle", "croup", "hindmass"])
    # zigzags round the legs: one bold tooth to the front, one to the outer side
    def zig(y0, z, w, up):
        def m(P):
            a = np.arctan2(np.abs(P[:, 0]) - 0.126, -(P[:, 1] - y0)); s = tri(a / (2 * math.pi) * 3 + 0.08)
            return inside(np.abs(P[:, 2] - z - up * s) - w * (0.75 + 0.35 * s), 0.0035) * inside(0.02 - P[:, 0] * np.sign(P[:, 0]), 0.01)
        return m
    b.paint(zig(-0.17, 0.195, 0.037, 0.047), STRIPE, on=["fore", "foremass"])



def add_head(b):
    A = lambda n, s, c=CREAM, **kw: b.add(n, s, c, "head", **kw)
    A("skull", ell(HC, SK))
    A("muzzle", ell(HC + (0, -0.105, -0.043), (0.066, 0.052, 0.042)))
    A("lip", ell(HC + (0.03, -0.105, -0.055), (0.043, 0.045, 0.034)), mirror=True)
    A("jaw", ell(HC + (0, -0.085, -0.083), (0.052, 0.048, 0.03)))
    A("cheek", ell(HC + (0.075, -0.03, -0.055), (0.06, 0.065, 0.06)), mirror=True)

    # the mask: from the bridge of the nose round the eye and out to the ear
    at = lambda a, z: (a, z)
    M = poly([(0.012, -0.012), (0.03, -0.034), (0.07, -0.036), (0.108, -0.012), (0.165, 0.028), (0.19, 0.07), (0.15, 0.075), (0.098, 0.052), (0.05, 0.026), (0.02, 0.018)], at, 0.003)
    b.paint(lambda P: M(np.stack([P[:, 0], np.abs(np.arctan2(P[:, 0], -(P[:, 1] - HC[1]))) * 0.122, P[:, 2] - HC[2]], 1)) * (P[:, 1] < HC[1] + 0.02), ORANGE)
    V, F = ell((0, 0, 0), (0.026, 0.019, 0.0185)); V[:, 0] *= 1 + 0.25 * np.clip(V[:, 2] / 0.02, -1, 1)
    A("nose", (V + HC + (0, -0.158, -0.018), F), NOSE, fuse=False, surface="shell")


def add_mouth(b):
    tree = b.skin(0.0095, 3)
    for s in (1, -1):
        P = []
        for x, z in ((0.0, -0.0705), (0.025, -0.0735), (0.052, -0.071), (0.08, -0.064), (0.102, -0.052)):
            d = unit(x * s * 5.5, -1, 0); o = HC + (0, -0.06, z); h = tree.ray_cast(Vector(o + d * 0.3), Vector(-d)); P.append(np.array(h[0]) + d * 0.0008)
        b.add(f"mouth{s}", outward(tube(P, [0.0032, 0.0042, 0.0042, 0.0036, 0.001], seg=6, per=4)), INK, "head", fuse=False)
        x, z = 0.05 * s, -0.071; h = tree.ray_cast(Vector(HC + (x, -0.35, z)), Vector((0, 1, 0))); p = np.array(h[0])
        b.add(f"fang{s}", hull([p + (-0.007, 0.004, -0.002), p + (0.007, 0.004, -0.002), p + (0, -0.005, -0.001), p + (0.001 * s, -0.004, 0.017)], merge=1), "#F2F0EA", "head", fuse=False, surface="shell")
    b.add("philtrum", outward(tube([HC + (0, -0.163, -0.036), HC + (0, -0.153, -0.066)], [0.0035, 0.0035], seg=6, per=2)), INK, "head", fuse=False)


EAR = [(-0.02, -0.03), (0.03, -0.043), (0.08, -0.04), (0.125, -0.022), (0.168, 0.004), (0.12, 0.034), (0.07, 0.048), (0.02, 0.044), (-0.02, 0.026)]


def add_ears(b):
    """Cupped leaves that stand straight out over the mane, orange with a cream hollow."""
    o, d = HC + (0.103, -0.02, 0.058), unit(1, -0.03, 0.3); n = unit(0.2, -1, 0.12); n = unit(*(n - d * (n @ d))); v_ = np.cross(n, d)
    def at(u, v, l):
        u, v, l = np.ravel(u)[:, None], np.ravel(v)[:, None], np.ravel(np.broadcast_to(l, np.shape(u)))[:, None]
        return gr(o + d * u + v_ * v + n * (l + 9.0 * v * v + 0.9 * u * u))
    small = [(0.015 + (u - 0.015) * 0.78, 0.002 + (v - 0.002) * 0.66) for u, v in EAR]
    b.add("ear", cutout(at, EAR, 0.0, 0.016, 0.022), ORANGE, "ear{s}", fuse=False, mirror=True, surface="fur")
    b.add("earin", cutout(at, small, 0.003, 0.004, 0.022), CREAM, "ear{s}", fuse=False, mirror=True, surface="fur")


def add_fur(b):
    """The masses first; then tufts that follow them and lift at their tips."""
    b.add("mane", ell(HC + (0, 0.075, 0.018), (0.176, 0.118, 0.186)), CREAM, "head")
    b.add("crown", ell(HC + (0, 0.062, 0.135), (0.115, 0.095, 0.1)), CREAM, "head")
    b.add("ruff", ell(HC + (0, 0.05, -0.105), (0.158, 0.13, 0.12)), CREAM, "head")
    b.add("bib", ell((0, -0.225, 0.465), (0.156, 0.128, 0.175)), CREAM, "body")
    b.add("tailroot", tube([T(-0.03, 0.47), T(0.06, 0.53), T(0.12, 0.62)], [0.05, 0.085, 0.12]), CREAM, "tail")
    b.add("tailmass", tube([T(0.09, 0.57), T(0.15, 0.69), T(0.185, 0.81), T(0.2, 0.91)], [0.115, 0.15, 0.125, 0.06], seg=32), CREAM, "tail")
    b.add("tailfall", tube([T(0.17, 0.78), T(0.275, 0.75), T(0.355, 0.64), T(0.4, 0.57)], [0.1, 0.115, 0.09, 0.035], seg=32), CREAM, "tail")
    # the fold between the tail's two masses
    def fold(P):
        r, z = (P - np.array([0, 0.27, 0])) @ OUT, P[:, 2]; d = np.abs((r - 0.2) * 0.94 - (z - 0.62) * 0.33) * inside(z - 0.84, 0.03) + (z > 0.86)
        return 0.75 * inside(d - 0.004, 0.011)
    b.paint(fold, CREAMDK, on=["tail"])


def add_tufts(b, tree):
    f = Coat(b, tree); r = np.random.RandomState(59)
    def tuft(tag, p, d, L, w, bone, flick=0.03, st=None, **kw):
        f.tuft(tag, p, d, L * r.uniform(0.88, 1.14), w * r.uniform(0.9, 1.1), st or (FUR2 if r.rand() < 0.3 else FUR), bone, flick=flick, thick=0.17, stem=0.7, sink=0.022, **kw)
    # round the face and behind it: 0 is over the brow
    for y, rad, m, L, w, fl, a1 in ((-0.055, 0.105, 8, 0.15, 0.085, 0.045, 150), (0.02, 0.14, 9, 0.16, 0.095, 0.055, 156), (0.085, 0.15, 8, 0.16, 0.105, 0.04, 158), (0.16, 0.11, 5, 0.17, 0.11, 0.016, 150)):
        for i in range(m):
            for s in (1, -1):
                q = (i + 0.5 * (y in (0.02, 0.16))) / (m - 0.5)
                if q == 0 and s < 0:
                    continue
                a = math.radians(a1 * q) * s; e = np.array([math.sin(a), 0, math.cos(a)])
                if y < 0 and 0.36 < q < 0.6:
                    continue                                                    # the mask and the ear's root
                tuft("mane", gr(HC + e * rad * (1, 1, 1.05 + 0.25 * max(math.cos(a), 0)) + (0, y, 0.01)), e + np.array([0, 0.25 + max(y, 0) * 5, 0]) - np.array([0, 0, 0.35 * q]), L, w, "head", flick=fl)
    # over the brow: the tall points
    for x, L, lean in ((0, 0.17, 0.05), (0.045, 0.16, 0.35), (-0.045, 0.16, -0.35), (0.085, 0.15, 0.75), (-0.085, 0.15, -0.75)):
        tuft("crest", gr(HC + (x, -0.085, 0.128)), (lean, 0.1, 1), L + 0.03, 0.085, "head", flick=0.075)
    # the breast, row under row, longer to its point
    for z, m, L, w, fl in ((0.56, 5, 0.17, 0.1, 0.03), (0.47, 4, 0.17, 0.105, 0.034), (0.4, 4, 0.17, 0.095, 0.045), (0.345, 4, 0.16, 0.1, 0.035)):
        for i in range(m):
            for s in (1, -1):
                q = (i + 0.5 * (m % 2)) / m; a = math.radians(118 * q) * s
                if m % 2 == 0 and i == 0 and s < 0:
                    continue
                if z > 0.35 and q < 0.62:
                    continue                                                    # the breast itself is smooth: rows of tufts on it were inked one by one, a pinecone
                tuft("bib", (math.sin(a) * 0.17, -0.22 - math.cos(a) * 0.14, z), (math.sin(a) * 0.45, 0.12, -1), L, w, "body", flick=fl)
    # the tail's points: broad free locks out of its two ends, and tufts along its edges
    for p, d in (((0.02, 0.62), (-0.3, 1)), ((0.03, 0.74), (-0.35, 1)), ((0.3, 0.84), (0.8, 0.5)), ((0.36, 0.76), (1, -0.05)), ((0.22, 0.63), (0.5, -0.8)), ((0.3, 0.6), (0.5, -1))):
        tuft("tail", T(*p), OUT * d[0] + UP * d[1], 0.12, 0.085, "tail", flick=0.035)
    F = (0.55, -0.82, 0.12)
    for P, w in (([(0.19, 0.82), (0.17, 0.92), (0.15, 1.0)], 0.062), ([(0.17, 0.78), (0.11, 0.88), (0.075, 0.95)], 0.055), ([(0.21, 0.82), (0.225, 0.92), (0.235, 0.985)], 0.06), ([(0.23, 0.8), (0.275, 0.88), (0.315, 0.93)], 0.055),
                 ([(0.33, 0.7), (0.42, 0.6), (0.5, 0.52)], 0.066), ([(0.33, 0.72), (0.44, 0.67), (0.535, 0.62)], 0.058), ([(0.31, 0.68), (0.37, 0.56), (0.42, 0.47)], 0.06), ([(0.29, 0.68), (0.31, 0.57), (0.33, 0.5)], 0.05)):
        for o in (0.035, -0.035):
            spike(b, "tip", [T(r_, z, o * (1 - 0.35 * n_)) for n_, (r_, z) in enumerate(P)], w, "tail", np.array(F) * np.sign(o))
    # feathers behind elbow and hock: they sweep back, out and up
    for s in (1, -1):
        S = "LR"[s > 0]
        for dx, dy, dz, w in ((0.03, 0.12, 0.05, 0.042), (0.045, 0.13, 0.0, 0.046), (0.04, 0.11, -0.05, 0.042), (0.02, 0.08, -0.085, 0.034)):
            p = np.array([0.128 * s, -0.12, 0.275 + dz * 0.3]); spike(b, "elbow", [p, p + (dx * 0.5 * s, dy * 0.55, dz * 0.4), p + (dx * s, dy, dz)], w, "leg" + S, (s, 0.1, 0.25))
        for dx, dy, dz, w in ((0.07, 0.11, 0.17, 0.052), (0.105, 0.15, 0.12, 0.058), (0.12, 0.165, 0.05, 0.058), (0.1, 0.145, -0.02, 0.052), (0.06, 0.1, -0.065, 0.044)):
            p = np.array([0.134 * s, 0.25, 0.165 + dz * 0.25]); spike(b, "hock", [p, p + (dx * 0.45 * s, dy * 0.55, dz * 0.35), p + (dx * s, dy, dz)], w, "hind" + S, (s, 0.5, 0.45))


def spike(b, tag, pts, w, bone, face):
    """A broad free lock with a point, its flat side turned to face."""
    P = spline(pts, n=9); V, C = swell(P, [face] * 9, w * np.array([0.75, 0.95, 1, 0.98, 0.88, 0.7, 0.48, 0.24, 0.01]), w * 0.55 * np.array([1, 1, 1, 0.95, 0.85, 0.65, 0.45, 0.25, 0.02]), FUR, comb=0.05)
    b.add(f"{tag}{len(b.k.parts)}", V, None, bone, tint=C, fuse=False, surface="fur")


EYE = [(-1.0, -0.55), (-0.7, 0.08), (-0.1, 0.42), (0.55, 0.78), (1.0, 1.0), (1.02, 0.1), (0.75, -0.6), (0.1, -0.9), (-0.6, -0.88)]


def look(u, v):
    c = np.tile(ramp([0], [(0, "#F4F2EE"), (1, "#F4F2EE")]), (len(u), 1)); d = np.hypot((u + 0.12) / 0.5, (v + 0.12) / 0.72)
    c[d < 1] = ramp([0], [(0, "#4A3A34"), (1, "#4A3A34")]); c[d < 0.74] = ramp([0], [(0, "#141014"), (1, "#141014")])
    c[np.hypot((u - 0.1) / 0.17, (v - 0.2) / 0.2) < 1] = 1.0
    return c


def arcanine(src, out):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    add_body(b); add_head(b); add_mouth(b); add_ears(b); add_fur(b)
    b.grow(HC, BIG); tree = b.skin(0.0095, 3); add_tufts(b, tree)
    b.build(voxel=0.0092, smooth=3, band=0.005, wband=0.03)
    p, n = gr(HC + (0.047, -0.1, -0.004)), unit(0.36, -1, 0.05)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.039, 0.0305), EYE, look, ORANGE, INK, rim=INK, rimwide=1.16, cut=(0.12, 0.55), shut=1.0, lw=0.22)
    k.export(out)


if __name__ == "__main__":
    arcanine(*args())
