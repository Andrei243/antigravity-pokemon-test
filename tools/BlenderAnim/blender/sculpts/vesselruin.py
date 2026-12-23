# Vesselruin (No. 3003 of our own, Dark/Ground) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/vesselruin.py -- <the export's Vesselruin.glb> <out.glb>
#
# From its own drawing: a hulk between an elk and a bear, earth and wood grown over a grey hide: a dark hump, stone in its shoulders
# with roots that grip it, moss and broken rock down its back, slabs on its breast, legs like trunks on cloven hoofs; and for a head
# a great bronze bell gone green (its own feature), a seal burning on its front, dead boughs for antlers, and from under its rim a
# muzzle and two red eyes. Places are the side view's pixels; the antlers are the front view's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, loop, axes, srgb, inside, unit, spline, smoothstep, outward, sibling, args
_gr = sibling("glacirune"); Bird, ramp = _gr.Bird, _gr.ramp
poly = sibling("voltcourser").poly
cutout = sibling("totemsight").cutout
lit_eyes = sibling("lelenui").lit_eyes

WOOD, HUMP, HIDE, MOSS, STONE = "#46362C", "#2F2824", "#453E3D", "#5C4C2A", "#2C3335"
ROOT, BOUGH, ROCK, HOOF, MUZZLE = "#6A553C", "#655540", ("#3B2B20", "#5B4430", "#77603F"), "#23262D", "#33302F"
BRONZE, RUST, GREEN, RIM, LIT = "#4B4C3A", "#5E442D", "#3C5649", "#6E6F55", "#FF4A3C"
S = 0.0019


def px(X, Y):
    return np.array([(X - 760) * S, (690 - Y) * S])


def p3(x, X, Y):
    return np.array([x, *px(X, Y)])


def add_body(b):
    A = lambda n, c, r, col, bone="body", rot=(0, 0, 0), m=False: b.add(n, ell(c, r, rot=rot), col, bone, mirror=m)
    A("hump", p3(0, 682, 338), (0.165, 0.152, 0.172), HUMP); A("chest", p3(0, 672, 450), (0.17, 0.142, 0.17), WOOD); A("gut", p3(0, 772, 462), (0.176, 0.21, 0.18), HIDE); A("rump", p3(0, 868, 470), (0.156, 0.135, 0.17), HIDE, rot=(-10, 0, 0))
    A("stone", p3(0.128, 684, 412), (0.068, 0.106, 0.118), STONE, m=True); A("withers", p3(0, 740, 370), (0.13, 0.12, 0.12), HUMP)
    b.add("fore", tube([p3(0.148, 690, 455), p3(0.166, 694, 520), p3(0.17, 682, 582), p3(0.172, 668, 628), p3(0.174, 662, 651)], [0.112, 0.092, 0.066, 0.063, 0.071], seg=20), WOOD, "leg{s}", mirror=True)
    b.add("hind", tube([p3(0.112, 862, 490), p3(0.134, 868, 556), p3(0.142, 902, 604), p3(0.142, 892, 640), p3(0.142, 880, 655)], [0.114, 0.084, 0.058, 0.055, 0.063], seg=20), HIDE, "hind{s}", mirror=True)
    b.paint(lambda P: smoothstep(px(0, 590)[1], px(0, 625)[1], P[:, 2]), WOOD, on=["hind"])
    # The forelegs darken toward the ground, lit along the muscle
    b.paint(lambda P: 0.7 * smoothstep(px(0, 560)[1], px(0, 640)[1], P[:, 2]), "#33271F", on=["fore"])
    # Moss down the back, its edge broken; a worn patch on the haunch
    b.paint(poly([(722, 300), (800, 300), (900, 360), (960, 420), (948, 462), (930, 452), (914, 430), (890, 428), (866, 404), (846, 422), (826, 444), (802, 424), (776, 446), (762, 486), (742, 494), (736, 450), (742, 400), (728, 350)], px, 0.006), MOSS, on=["gut", "rump", "withers", "hump"])
    b.paint(poly([(856, 446), (882, 442), (904, 476), (896, 506), (876, 520), (866, 536), (862, 512), (846, 488)], px, 0.004), "#362C27", on=["rump", "hind"])
    b.paint(lambda P: 0.8 * smoothstep(px(0, 500)[1], px(0, 548)[1], P[:, 2]), "#2D272B", on=["gut"])
    # The head within the bell: a broad dark muzzle
    b.add("neck", tube([p3(0, 640, 430), p3(0, 580, 440)], [0.13, 0.1], seg=20), HUMP, "head"); b.add("face", ell(p3(0, 548, 452), (0.078, 0.07, 0.07)), MUZZLE, "head")
    V, F = tube([p3(0, 545, 462), p3(0, 524, 478), p3(0, 512, 484)], [0.058, 0.05, 0.042], seg=20); b.add("muzzle", (V * (1.12, 1, 1), F), MUZZLE, "head")
    b.add("tail", tube([p3(0, 926, 424), p3(0.02, 944, 452), p3(0.045, 952, 490), p3(0.06, 958, 516)], [0.034, 0.022, 0.0165, 0.016], seg=14), "#5E4F34", "tail")


def add_hoofs(b):
    for nm, bone, x, X, w, qs in (("f", "leg{s}", 0.174, 644, 0.056, (-0.043, 0.043)), ("h", "hind{s}", 0.142, 864, 0.05, (-0.038, 0.038))):
        for i, q in enumerate(qs):
            V, F = ell((0, 0, 0), (1, 1, 1), sub=3); V = np.sign(V) * np.abs(V) ** 0.72; V = V * (w * 0.76, w * 1.05, w * 0.72); V[:, 1] += (V[:, 2] - w * 0.72) * 0.42; V = V + p3(x + q, X, 690) + (0, 0.012, w * 0.72 + 0.001); b.add(f"hoof{nm}{i}", (V, F), HOOF, bone, fuse=False, mirror=True, surface="shell")


def block(b, name, c, r, seed, bone="body", tones=ROCK, n=22, both=False, flat=(1, 1, 1)):
    """A broken stone: a hull of rough places, a tone a face."""
    q = np.random.RandomState(seed); P = q.normal(size=(n, 3)); P /= np.linalg.norm(P, axis=1, keepdims=True); P = np.sign(P) * np.abs(P) ** 0.75 * q.uniform(0.88, 1.06, (n, 1)) * np.array(r)
    for s in ((1, -1) if both else (1,)):
        V, F = hull((P + np.array(c)) * (s, 1, 1), merge=14.0); C = np.zeros((len(V), 3))
        for f in F:
            m = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); m = m / max(np.linalg.norm(m), 1e-12); C[f] = ramp(m @ unit(0.25, -0.4, 0.88) + q.uniform(-0.1, 0.1), [(-0.7, tones[0]), (0.0, tones[1]), (0.9, tones[2])])
        b.add(f"{name}{'R' if s > 0 else 'L'}", (V, F), None, bone, tint=C, fuse=False, surface="shell")


def add_growth(b, tree):
    for i, (x, X, Y, r) in enumerate(((0.012, 776, 322, (0.094, 0.08, 0.066)), (-0.03, 816, 352, (0.088, 0.074, 0.056)), (0.03, 850, 374, (0.076, 0.066, 0.048)), (-0.012, 886, 394, (0.066, 0.058, 0.042)))):
        block(b, f"rock{i}", p3(x, X, Y), r, 40 + i)
    slab = ("#38291D", "#574026", "#6E5636")
    block(b, "plate0", p3(0.064, 624, 505), (0.066, 0.046, 0.05), 52, tones=slab, n=16, both=True); block(b, "plate1", p3(0.058, 640, 542), (0.058, 0.046, 0.034), 55, tones=slab, n=16, both=True)
    # Roots that grip the shoulder: one arch over it, the rest running down from it
    def lay(P, s):
        L = []
        for X, Y in P:
            y, z = px(X, Y); q = tree.ray_cast(Vector((0.6 * s, y, z)), Vector((-s, 0, 0)), 0.6); L.append(np.array(q[0]) + (0.004 * s, 0, 0) if q[0] is not None else np.array([0.08 * s, y, z]))
        return L
    ROOTS = (([(628, 420), (634, 372), (660, 334), (692, 322), (720, 338), (738, 376), (748, 424)], (6, 9, 11, 12, 11, 8, 2)), ([(640, 362), (640, 400), (650, 440), (662, 474)], (9, 8, 6, 1.2)), ([(662, 336), (662, 376), (674, 404), (668, 440)], (9, 7.5, 5.5, 1.2)),
             ([(706, 328), (708, 366), (696, 396), (704, 430)], (9, 7.5, 5.5, 1.2)), ([(722, 340), (762, 372), (796, 376), (822, 396)], (9, 7.5, 5.5, 1.2)), ([(790, 376), (800, 398), (806, 418)], (5, 4, 1)))
    for i, (P, w) in enumerate(ROOTS):
        for s in (1, -1):
            Q = spline(lay(P, s), n=22); b.add(f"root{i}{'R' if s > 0 else 'L'}", outward(tube(Q, np.interp(np.linspace(0, 1, 22), np.linspace(0, 1, len(w)), w) * S, seg=9, per=1)), ROOT, "body", fuse=False, surface="skin")
    # The tail's end: a bud of long leaves
    for i, (dx, dy) in enumerate(((0.0, 0.03), (0.026, -0.004), (-0.022, 0.006))):
        p = p3(0.06, 958, 510); P = [p, p + (dx, dy, -0.04), p + (dx * 1.1, dy * 1.3, -0.09), p + (dx * 0.5, dy * 1.5, -0.14)]; b.add(f"leaf{i}", outward(tube(P, [0.012, 0.0215, 0.0165, 0.001], seg=9, per=4)), "#6E5C3A", "tail", fuse=False, surface="skin")


AXIS = unit(0, 0.17, 1); MOUTH = p3(0, 566, 463)
PROFILE = [(0, 62), (74, 60), (84, 34), (99, 6), (104, -2), (110, 0), (111, 6), (106, 15), (93, 30), (87, 40), (91, 43), (92, 49), (88, 53), (84, 57), (82, 92), (78, 126), (82, 129), (83, 135), (79, 139), (74, 144), (64, 160), (50, 173), (42, 180), (40, 187), (49, 192), (52, 198), (49, 204), (40, 206), (0, 206)]


def bell_at(u, v, l):
    """A place on the bell: u pixels round it from its front toward +X, v pixels up it, l out."""
    u, v, l = (np.ravel(np.asarray(q, float)) for q in (u, v, l)); O = np.array(PROFILE[5:]); r = np.interp(v, O[:, 1], O[:, 0]); a = u / 83.0; e = unit(*np.cross(AXIS, (1.0, 0, 0))); e = e if e[1] < 0 else -e
    return MOUTH + AXIS * (v * S)[:, None] + (np.array([1.0, 0, 0]) * np.sin(a)[:, None] + e * np.cos(a)[:, None]) * (r * S + l)[:, None]


def add_bell(b):
    V, F = lathe(MOUTH, AXIS, [(r * S, h * S) for r, h in PROFILE], seg=72); q = V - MOUTH; h = q @ AXIS / S; a = np.arctan2(q[:, 0], -q[:, 1]); d = np.linalg.norm(q - AXIS * (h * S)[:, None], axis=1) / S
    n1 = 0.5 + 0.5 * np.sin(a * 3 + h * 0.035 + 1.3 * np.sin(h * 0.05 + a * 2)); n2 = 0.5 + 0.5 * np.sin(a * 5 - h * 0.05 + 2.1 + np.sin(a * 3)); g = smoothstep(0.62, 0.95, n1)[:, None]; r = smoothstep(0.6, 0.95, n2)[:, None]
    C = srgb(BRONZE) * (1 - r) + srgb(RUST) * r; C = C * (1 - g) + srgb(GREEN) * g; ring = ((np.abs(h - 46) < 5) | (np.abs(h - 132) < 4) | ((h > 190) & (d > 44)) | ((h < 5) & (h > -4)))[:, None]; C = np.where(ring, srgb(RIM) * 0.75 + C * 0.25, C)
    within = (np.arange(len(V)) < 1 + 72 * 3); C = np.where(within[:, None], srgb("#15140F"), C); b.add("bell", (V, F), None, "head", tint=np.clip(C, 0, 1), fuse=False, surface="metal")
    # The seal, a little to the side the front camera stands on: a ring with an eye, two horned arcs, a stroke above and below
    c0, z0, k = 13.0, 90.0, 1.18; put = lambda P: [(c0 + x * k, z0 + y * k) for x, y in P]
    arc = lambda a0, a1, r, w, n=14: [(math.cos(t) * (r + w * math.sin(math.pi * (i + 0.6) / (n + 0.2))), math.sin(t) * (r + w * math.sin(math.pi * (i + 0.6) / (n + 0.2)))) for i, t in enumerate(np.linspace(a0, a1, n))] + [(math.cos(t) * (r - w * 0.7), math.sin(t) * (r - w * 0.7)) for t in np.linspace(a1, a0, n)]
    parts = [arc(-1.05, 1.05, 26, 3.6), arc(math.pi - 1.05, math.pi + 1.05, 26, 3.6), arc(0.03, math.pi - 0.03, 13, 2.8), arc(math.pi + 0.03, 2 * math.pi - 0.03, 13, 2.8), [(math.cos(t) * 5, math.sin(t) * 5) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)],
             [(-2.6, 18), (2.6, 18), (0.4, 35), (-0.4, 35)], [(-2.6, -18), (-0.4, -39), (0.4, -39), (2.6, -18)]] + [[(sx * 28.5, -3), (sx * 28.5, 3), (sx * 40, 0)] for sx in (1, -1)] + [[(sx * 20, 20), (sx * 24, 15.5), (sx * 31, 27)] for sx in (1, -1)]
    for i, P in enumerate(parts):
        b.add(f"seal{i}", cutout(bell_at, put(P), 0.0055, 0.011, 9.0), LIT, "head", fuse=False, glow=LIT, surface="skin")
    for s in (1, -1):                                        # a lug and a ring on either side
        p = bell_at([s * 83 * 1.35], [104], [0.006])[0]; o = unit(p[0], p[1] - MOUTH[1], 0); t = unit(*np.cross(o, (0, 0, 1.0))); q = p + o * 0.012 - (0, 0, 0.03); A = np.linspace(0, 2 * math.pi, 16, endpoint=False)
        b.add(f"lug{s}", ell(p, (0.017, 0.017, 0.02), sub=2), RIM, "head", fuse=False, surface="metal"); b.add(f"ring{s}", loop([q + t * math.cos(x) * 0.03 + np.array([0, 0, 1.0]) * math.sin(x) * 0.032 for x in A], 0.0082, seg=8, per=2), RIM, "head", fuse=False, surface="metal")


BOUGHS = (([(262, 306), (292, 284), (326, 262), (360, 234), (384, 196), (388, 154), (376, 112), (342, 84)], (15, 15.5, 14.5, 13, 12, 9.5, 6, 0.8)), ([(380, 204), (408, 184), (430, 158), (440, 128), (430, 96), (408, 72)], (10, 9.5, 8.5, 7, 4.5, 0.8)), ([(418, 178), (452, 180), (468, 170), (480, 152)], (7, 6, 4, 0.7)),
          ([(330, 262), (372, 252), (410, 262), (440, 242), (458, 212)], (10, 9, 7.5, 5, 0.7)), ([(300, 280), (338, 284), (362, 308), (390, 304), (416, 292)], (9, 8.5, 7, 5, 0.7)), ([(322, 262), (342, 226), (342, 190), (330, 156)], (8.5, 8, 6, 0.7)), ([(342, 208), (320, 188), (312, 160)], (5.5, 4.5, 0.7)),
          ([(284, 286), (302, 252), (300, 230), (288, 204)], (7.5, 6.5, 4.5, 0.7)), ([(388, 160), (404, 138), (398, 106)], (5.5, 4.5, 0.7)))


def add_antlers(b):
    """Dead boughs, thick at their forks, darker in their clefts, swept a little back as they rise."""
    K = 0.8; o = bell_at([83 * 1.35], [148], [-0.012])[0]
    for i, (P, w) in enumerate(BOUGHS):
        Q = spline([o + np.array([(x - 268) * S * K, 0.03 * math.sin(x * 0.07 + i) + (302 - y) * S * K * 0.2, (302 - y) * S * K]) for x, y in P], n=34); t = np.linspace(0, 1, 34); R = np.interp(t, np.linspace(0, 1, len(w)), w) * S * 0.98
        V, F = tube(Q, R * (1 + 0.05 * np.sin(t * 23 + i)), seg=11, per=1); g = ((V[:, None] - Q[None]) ** 2).sum(2).argmin(1); a = np.arctan2(V[:, 1] - Q[g][:, 1], (V - Q[g]) @ unit(1, 0, 0.4))
        b.add(f"bough{i}", outward((V, F)), None, "head", tint=ramp(t[g], [(0, BOUGH), (0.6, BOUGH), (1, "#8A7656")]) * (1 - 0.26 * smoothstep(0.55, 0.95, np.sin(a * 3 + t[g] * 5)))[:, None], fuse=False, mirror=True, surface="skin")


EYE = [(-1.1, -0.55), (-0.6, 0.0), (0.1, 0.46), (0.7, 0.76), (1.1, 0.86), (0.95, 0.05), (0.5, -0.62), (-0.1, -0.84), (-0.7, -0.8)]


def look(u, v):
    return ramp(np.clip(np.hypot(np.asarray(u, float), np.asarray(v, float)), 0, 1.1), [(0, "#FFC0AE"), (0.4, "#FF5A48"), (1.1, "#C41E1C")])


def vesselruin(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0115, 5); add_hoofs(b); add_growth(b, tree); add_bell(b); add_antlers(b)
    for s in (1, -1):
        k.decal(p3(0.022 * s, 505, 480), unit(0.5 * s, -0.85, 0.1), (0.0105, 0.0075), "#0F0E10", eps=0.003, rings=5, segs=24)
    def weigh(P, W, bi):
        w = smoothstep(px(0, 470)[1], px(0, 560)[1], P[:, 2])
        for g in ("legL", "legR", "hindL", "hindR"):
            W[:, bi["body"]] += W[:, bi[g]] * (1 - w); W[:, bi[g]] *= w
        return W
    k.weigh = weigh
    b.build(voxel=0.0108, smooth=5, band=0.008, wband=0.06)
    lit_eyes(b, p3(0.045, 518, 462), (0.55, -0.83, -0.02), (0.031, 0.0215), EYE, look, "#B0342C", rim="#0F0E10", rimwide=1.3, glow=LIT, cut=(0.2, 0.42))
    k.export(out)


if __name__ == "__main__":
    vesselruin(*args())
