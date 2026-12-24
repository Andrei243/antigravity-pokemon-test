# Staravia sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/staravia.py -- <the export's Staravia.glb> <out.glb>
# Starly grown, held to the games' own 3D picture in its pixels (grotle.py's Photo): one plump pin of a body that narrows to
# a broad head with no neck between, a thick crest that rises from the whole back of the head and curls forward in a hook, a
# pale oval on the brow, a white star of a face round black eyes, an orange beak with a long dark point, a white bib with two
# peaks under a dark hood that hangs in points over a grey belly, wings folded on the flanks in two tones, a tail raised in
# broad blades about one white one, and strong orange feet with dark claws under ragged thighs. The female is staraviaf.py,
# this function with a smaller oval (spot=). Staraptor takes Bust, feet, wing_pad and the eyes from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, outward, sibling, args

pr = sibling("prinplup"); g, Bird, ramp, so = pr.g, pr.Bird, pr.ramp, pr.so
pg = sibling("pidgey"); plume, ease_wings, lock = pg.plume, pg.ease_wings, pg.lock
DARK, DARKDK, DARKLT = "#41463F", "#2D312C", "#555A51"
GREY, GREYDK, GREYLT = "#776F64", "#5A534A", "#8A8175"
WHITE, SHADE, SPOT = "#D6DDE5", "#B9C3CF", "#A89F93"
ORANGE, ORANGEDK, CLAW = "#F2A01E", "#C97A14", "#3E423D"


# ==== the pair's helpers =====================================================================================================
class Bust:
    """Fields of colour drawn on the picture's near half of a bird, from the midline's top out and round to its foot, and painted
    into the body on both halves: each corner is found on the skin and turned into degrees round the bird's axis (at y) and a
    height. Paint, never plates laid on the skin: the game inks every place where two surfaces nearly touch."""

    def __init__(self, b, photo, tree, y=0.0, edge=0.0045):
        self.b, self.m, self.tree, self.y, self.edge = b, photo, tree, y, edge

    def __call__(self, O, colour, low=None, z=(0, 1)):
        H = []
        for i, (X, Y) in enumerate(O):
            p, _ = self.m.hit(self.tree, X, Y); H.append((0.0 if i in (0, len(O) - 1) else math.degrees(math.atan2(max(p[0], 0), self.y - p[1])), p[2]))
        self.field(H, colour, low, z)

    def field(self, H, colour, low=None, z=(0, 1)):
        """The same from (degrees, height) corners; low: the colour it shades to from z[1] down to z[0]."""
        O = [(a * 0.0035, h) for a, h in H + [(-a, h) for a, h in H[-2:0:-1]]]
        def mask(P):
            return inside(g.signed(np.stack([np.degrees(np.arctan2(P[:, 0], self.y - P[:, 1])) * 0.0035, P[:, 2]], 1), O), self.edge)
        self.b.paint(mask, colour)
        if low:
            self.b.paint(lambda P: mask(P) * smoothstep(z[1], z[0], P[:, 2]), low)


def feet(b, at, top, r, long, turn, spreads=(-36, 0, 38), colour=ORANGE, dark=ORANGEDK, claw=CLAW):
    """A stout shank and a broad knuckled foot, three thick toes before and one behind, each with a heavy blunt claw."""
    o = np.array([*at, r * 1.05]); top = np.array(top, float); kw = dict(fuse=False, mirror=True)
    V, F = tube([top, top * 0.45 + o * 0.55 + (0, 0.012, 0), o + (0, 0.006, r * 0.5)], [r * 1.2, r * 1.02, r * 1.35], seg=14, per=5)
    b.add("shank", outward((V, F)), None, "leg{s}", tint=ramp(V[:, 2] / top[2], [(0, colour), (0.8, colour), (1, dark)]), surface="scales", **kw)
    for i, (a, L) in enumerate([(a, 1.0) for a in spreads] + [(180, 0.52)]):
        q = math.radians(a + turn); d = np.array([math.sin(q), -math.cos(q), 0]); L = L * long
        b.add(f"toe{i}", outward(tube([o + (0, 0, r * 0.35), o + d * L * 0.38 + (0, 0, r * 0.45), o + d * L * 0.72 + (0, 0, r * 0.05), o + d * L * 0.96 - (0, 0, r * 0.05)], [r * 1.25, r * 1.08, r * 1.0, r * 0.88], seg=12, per=4)), colour, "leg{s}", surface="scales", **kw)
        e = o + d * L; b.add(f"claw{i}", outward(tube([e, e + d * r * 1.1 + (0, 0, r * 0.12), e + d * r * 2.5 - (0, 0, r * 0.75)], [r * 0.95, r * 0.82, r * 0.12], seg=10, per=4)), claw, "leg{s}", surface="shell", **kw)


def ruffs(b, at, r, z, colours, n=9, L=0.09):
    """The thighs' ragged ends over the bare shanks."""
    for i in range(n):
        q = 2 * math.pi * i / n + 0.3; o = np.array([math.sin(q), -math.cos(q), 0])
        b.add(f"ruff{i}", lock(np.array([*at, z]) + o * r * 0.7, unit(o[0] * 0.55, o[1] * 0.55, -1), L * (1 + 0.15 * math.sin(2.3 * i)), r * 1.05, 0.024, up=o, flick=0.08), colours[i % len(colours)], "leg{s}", fuse=False, mirror=True)


def wing_pad(b, side, A, B, tones, fields=(), h=0.045, low=0.03):
    """A folded wing: one smooth cushion on the flank between its upper edge A and its lower edge B; side(y, z, off) is the flank,
    fields the outlines of its other colours, which are colours of its own points."""
    s, uv, d = pr.cushion(side, A, B, h, low, n=80, m=41); C = ramp(d, tones)
    for F, t in fields:
        m = inside(g.signed(uv, F), 0.005)[:, None]; C = C * (1 - m) + ramp(uv[:, 1], t) * m
    b.add("wing", s, None, "wing{s}", tint=C, fuse=False, mirror=True)


# ==== Staravia ===============================================================================================================
M = g.Photo(36, 9, 0.0028, 215, 468)
BODY = [(0.125, 0.03, 0.05, 0.05), (0.15, 0.03, 0.155, 0.17), (0.205, 0.03, 0.222, 0.24), (0.3, 0.022, 0.26, 0.278), (0.39, 0.012, 0.26, 0.272), (0.48, 0.0, 0.238, 0.25), (0.57, -0.014, 0.208, 0.218), (0.66, -0.028, 0.186, 0.195), (0.745, -0.034, 0.173, 0.182),
        (0.82, -0.022, 0.157, 0.168), (0.88, 0.01, 0.13, 0.145), (0.925, 0.045, 0.09, 0.105), (0.945, 0.06, 0.04, 0.045)]


def add_body(b):
    b.add("body", pr.barrel(BODY), DARK, "body")
    b.add("rump", ell((0, 0.17, 0.31), (0.19, 0.19, 0.15), rot=(12, 0, 0)), DARK, "body")
    C = [(0, 0.02, 0.86), (0, 0.095, 0.915), (0, 0.15, 0.975), (0, 0.162, 1.035), (0, 0.128, 1.082), (0, 0.062, 1.1), (0, 0.0, 1.082), (0, -0.034, 1.036), (0, -0.026, 0.992)]
    b.add("crest", tube(C, [0.13, 0.1, 0.078, 0.062, 0.054, 0.045, 0.036, 0.025, 0.012], per=8), DARK, "head")
    b.add("thigh", ell((0.098, 0.0, 0.165), (0.082, 0.09, 0.06)), GREYDK, "leg{s}", mirror=True)
    # the hood's points hang over a grey belly
    def edge(P):
        th = np.degrees(np.arctan2(np.abs(P[:, 0]), -(P[:, 1] - 0.02))); return np.interp(th, [0, 30, 36, 45, 51, 57, 66, 74, 95, 130, 180], [0.36, 0.36, 0.33, 0.235, 0.3, 0.26, 0.31, 0.27, 0.3, 0.26, 0.2])
    b.paint(lambda P: inside(P[:, 2] - edge(P), 0.007), GREY)
    b.paint(lambda P: 0.7 * smoothstep(0.24, 0.14, P[:, 2]), GREYDK)
    b.paint(lambda P: 0.5 * smoothstep(0.62, 0.85, P[:, 2]) * smoothstep(0.1, -0.12, P[:, 1]), DARKLT)
    b.paint(lambda P: 0.5 * smoothstep(0.02, 0.2, P[:, 1]) * (P[:, 2] < 0.8), DARKDK)


FACE = [(170, 199), (212, 197), (232, 194), (255, 189), (238, 213), (220, 232), (229, 250), (247, 276), (219, 268), (195, 259), (182, 278), (171, 293)]
CHEST = [(172, 323), (183, 313), (195, 304), (213, 332), (226, 350), (214, 363), (200, 371), (183, 375), (166, 376)]
OVAL = [(176, 145), (205, 153), (220, 160), (223, 169), (213, 183), (200, 194), (172, 196)]
#        the wing on the flank, (y, z)
WINGA = [(-0.155, 0.38), (-0.145, 0.46), (-0.11, 0.545), (-0.03, 0.585), (0.07, 0.565), (0.15, 0.5), (0.24, 0.4), (0.33, 0.33), (0.395, 0.31)]
WINGB = [(-0.155, 0.38), (-0.13, 0.29), (-0.05, 0.19), (0.06, 0.14), (0.17, 0.125), (0.28, 0.155), (0.365, 0.225), (0.395, 0.31)]
PALEW = [(0.112, 0.527), (0.125, 0.46), (0.19, 0.335), (0.07, 0.33), (0.02, 0.25), (-0.03, 0.195), (0.05, 0.155), (0.15, 0.142), (0.225, 0.158), (0.285, 0.23), (0.292, 0.33), (0.225, 0.4)]


def side(u, v, l):
    u, v = np.asarray(u, float), np.asarray(v, float)
    x = 0.262 - 1.0 * np.maximum(u - 0.03, 0) ** 1.9 - 0.75 * np.maximum(-u - 0.02, 0) ** 1.7 - 1.15 * (v - 0.33) ** 2 + np.asarray(l); return np.stack([x, u, v], -1)


def add_tail(b, o, d, items, bone="tail"):
    """Broad blades raised behind, turned to +X; items (sideways, up, length, half width, colours, forward)."""
    d = unit(*d); s = unit(0.3, -0.45, 0.84); s = unit(*(s - d * (s @ d))); f = np.cross(s, d)
    for i, (a, L, w, st, off) in enumerate(items):
        e = unit(*(d + s * a)); q = np.array(o, float) + s * a * 0.07 + f * off
        plume(b, f"tail{i}", [q, q + e * L * 0.4 + f * 0.004, q + e * L * 0.78, q + e * L], np.array([0.5, 0.75, 0.95, 1.05, 1.0, 0.8, 0.4, 0.04]) * w, st, bone, tuple(f), thick=0.03, n=16, dark=0.12, keel=0.0)


EYE = [(-0.98, 0.1), (-0.93, 0.62), (0.0, 0.76), (0.95, 0.92), (1.0, 0.2), (0.86, -0.45), (0.5, -0.88), (0.0, -1.0), (-0.5, -0.88), (-0.86, -0.45)]


def turn_head(k, deg, z0, z1, y):
    """The finished head turned toward -X, eyes and all, the neck wound evenly from z0 to z1: its profile, the beak's length and
    the crest's shape, then stands before both of the game's cameras. The wings and the tail stay as they are."""
    import bpy
    for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
        still = {q.index for q in ob.vertex_groups if q.name.startswith(("wing", "tail", "leg"))}
        for v in ob.data.vertices:
            if v.co.z > z0 and not any(q.group in still and q.weight > 0.3 for q in v.groups):
                a = -math.radians(deg) * float(smoothstep(z0, z1, v.co.z)); x, w = v.co.x, v.co.y - y; v.co.x, v.co.y = x * math.cos(a) - w * math.sin(a), y + x * math.sin(a) + w * math.cos(a)
        ob.data.update()


def lay_eyes(b, tree, p, n, half, outline, layers, ink, **kw):
    g.eyes_of(b, tree, p, n, half, outline, layers, ink, **kw)


def add_beak(b, y, z, s, colour, dark, tip, bend=0.0):
    """A stout beak, its long point dark and drooped, the mouth's line along it."""
    P = lambda *q: (0, y - q[0] * s, z + q[1] * s)
    b.add("beak", outward(tube([P(-0.05, 0.008), P(0.02, 0.014), P(0.075, 0.008), P(0.118, 0.0)], np.array([0.062, 0.056, 0.04, 0.03]) * s, seg=20)), colour, "head", fuse=False, surface="shell")
    b.add("point", outward(tube([P(0.095, 0.004), P(0.125, 0.0), P(0.19, -0.016), P(0.262, -0.045 - bend)], np.array([0.033, 0.03, 0.021, 0.005]) * s, seg=16)), tip, "head", fuse=False, surface="shell")
    b.add("lowbeak", outward(tube([P(-0.04, -0.026), P(0.02, -0.028), P(0.07, -0.026), P(0.105, -0.016)], np.array([0.05, 0.043, 0.026, 0.008]) * s, seg=16)), dark, "head", fuse=False, surface="shell")


def staravia(src, out, spot=1.0):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); t = b.skin(0.0076, 4); lay = Bust(b, M, t, 0.02)
    lay(FACE, WHITE); lay(CHEST, WHITE, SHADE, (0.2, 0.42))
    c = np.array([172.0, 197.0]); lay([tuple(c + (np.array(q) - c) * (spot, 0.45 + 0.55 * spot)) for q in OVAL], SPOT)
    wing_pad(b, side, WINGA, WINGB, [(0, DARKDK), (0.45, DARK), (1, DARKLT)], [(PALEW, [(0.14, GREYDK), (0.3, GREY), (0.5, GREYLT)])])
    add_beak(b, -0.2, 0.755, 1.0, ORANGE, ORANGEDK, CLAW)
    ruffs(b, (0.1, -0.01), 0.075, 0.155, (GREYDK, GREY)); feet(b, (0.115, -0.04), (0.1, -0.005, 0.15), 0.0265, 0.135, 12)
    dk, wh = [(0, DARKDK), (0.5, DARK), (1, DARKLT)], [(0, SHADE), (0.55, "#C9D2DC"), (1, "#DEE4EA")]
    add_tail(b, (0.02, 0.25, 0.3), (0.42, 0.78, 0.55), [(0.16, 0.5, 0.062, wh, 0.016), (0.42, 0.44, 0.06, dk, -0.004), (-0.12, 0.47, 0.066, dk, 0.004), (-0.4, 0.4, 0.064, dk, -0.01)])
    b.build(voxel=0.0076, smooth=4, band=0.006, wband=0.03)
    g.follow(k.ob, lambda P: smoothstep(0.52, 0.72, P[:, 2] - 0.25 * np.clip(P[:, 1], 0, 0.3)) * (P[:, 1] < 0.3)); ease_wings(k, 0.4)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); p, n = M.hit(tree, 218, 206)
    lay_eyes(b, tree, p, n, (0.037, 0.051), EYE, [(None, "#141512", None), (so.oval(0.36, 0.34, (-0.12, 0.2), n=16), "#FFFFFF", None)], "#141512", brow=(0.15, 0.6), line=0.24, fine=0.014, rim=1.02, base=0.006)
    turn_head(k, 14, 0.48, 0.74, 0.0)
    k.export(out)


if __name__ == "__main__":
    staravia(*args())
