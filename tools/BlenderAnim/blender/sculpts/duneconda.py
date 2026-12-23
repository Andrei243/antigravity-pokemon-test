# Duneconda (No. 2844 of our own, grown from Sandaconda) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/duneconda.py -- <the export's Duneconda.glb> <out.glb>
#
# From its drawing: Sandaconda uncoiled and grown long: a thick tan snake with brown diamonds down its spine and a pale seamed belly,
# reared in an S over its own turns, one arch of its body standing beside it; a great rough sack of sand slung under the bend of its
# neck and a second at the foot of it (the new feature); a flat viper's head with a hard grey eye, its mouth rimmed by a string of orange
# scales; a rattle of lumps of baked sand at the end of the tail.
# The skeleton lays its chain (body, seg1 to seg11, head) in a flat coil: here the weights run along this body by the distance along
# it, from the tail on body to the neck on seg11, since the clips only sway each joint a little about the upright.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, facets, srgb, inside, unit, smoothstep, outward, sibling, args
Bird, ramp = sibling("glacirune").Bird, sibling("glacirune").ramp
cutout = sibling("totemsight").cutout
le = sibling("lelenui")
brush, lit_eyes = le.brush, le.lit_eyes
side = sibling("voltcourser").side
build_worn = sibling("scimitail").build_worn
Serpent = sibling("naganapex").Serpent

TAN, TANLT, TANDK, DIAMOND, BELLY, BELLYDK = "#B8935A", "#CBA76E", "#8C6B45", "#5E4429", "#BFB19B", "#85766A"
SAND, SANDLT, SANDDK, ORANGE, ORANGEDK, INK = "#B48C54", "#CDA66C", "#7E5C38", "#F0671C", "#C44A12", "#2A1E16"

# (x, y, z), radius, the way the belly looks: from the head down the neck, round the arch at +X, the low coil at -X, and out to the tail
LINE = [((0, -0.15, 0.49), 0.04, (0, -0.3, -1)), ((0, -0.095, 0.535), 0.042, (0, 0.3, -1)), ((0, -0.03, 0.562), 0.044, (0, 0, -1)), ((0, 0.04, 0.547), 0.044, (0, -0.6, -1)), ((0.002, 0.085, 0.49), 0.045, (0, -1, -0.3)), ((0.004, 0.078, 0.42), 0.046, (0, -1, 0.5)),
        ((0.004, 0.028, 0.362), 0.047, (0, -0.7, 1)), ((0.0, -0.04, 0.312), 0.049, (0, -0.7, 0.9)), ((0.0, -0.095, 0.245), 0.052, (0, -1, 0.4)), ((0.004, -0.128, 0.16), 0.055, (0, -1, -0.1)), ((0.03, -0.118, 0.085), 0.0565, (0, -0.8, -0.8)),
        ((0.082, -0.066, 0.066), 0.0565, (0.2, 0.2, -1)), ((0.13, -0.005, 0.12), 0.055, (0, 0.9, -0.7)), ((0.155, 0.045, 0.21), 0.052, (0, 1, -0.4)), ((0.17, 0.095, 0.28), 0.05, (0, 0.5, -1)), ((0.175, 0.155, 0.29), 0.05, (0, -0.4, -1)),
        ((0.168, 0.205, 0.225), 0.049, (0, -1, -0.3)), ((0.135, 0.212, 0.13), 0.048, (-0.3, -1, 0.1)), ((0.06, 0.185, 0.056), 0.048, (-0.2, -0.3, -1)), ((-0.045, 0.14, 0.05), 0.0485, (0, 0, -1)), ((-0.145, 0.095, 0.05), 0.049, (0, 0, -1)),
        ((-0.205, 0.02, 0.05), 0.049, (0, 0, -1)), ((-0.198, -0.066, 0.049), 0.048, (0, 0, -1)), ((-0.138, -0.105, 0.048), 0.047, (0, 0, -1)), ((-0.085, -0.045, 0.047), 0.046, (0, 0, -1)), ((-0.005, 0.045, 0.045), 0.044, (0, 0, -1)), ((0.1, 0.1, 0.042), 0.041, (0, 0, -1)),
        ((0.185, 0.098, 0.039), 0.038, (0, 0, -1)), ((0.238, 0.118, 0.036), 0.034, (0.2, 0, -1)), ((0.262, 0.175, 0.042), 0.031, (0.5, 0.4, -0.8)), ((0.248, 0.222, 0.082), 0.028, (0.3, 1, -0.3)), ((0.236, 0.232, 0.138), 0.025, (0.2, 1, 0))]
BONES = ["body"] + [f"seg{i}" for i in range(1, 12)]


def along(body, where=None):
    """The weights by the distance along the body, the head's own beyond the first bend of the neck. The turns that lie on the ground
    go with body alone, or they would drag webs of skin between them. where: the distance told by hand, for what hangs on it."""
    def weigh(P, W, bone):
        if where:
            s = where(P)
        else:                                                                       # the nearest places on the line, weighed together, so that no step shows
            s = []
            for i in range(0, len(P), 3000):
                d = np.linalg.norm(P[i:i + 3000, None] - body.P[None], axis=2) - body.r[None]; w = np.exp(-((d - d.min(1, keepdims=True)) / 0.0025) ** 2) * (np.abs(body.cum[None] - body.cum[d.argmin(1)][:, None]) < 0.08); s.append((w * body.cum).sum(1) / w.sum(1))
            s = np.concatenate(s)
        q = np.clip((1 - s / body.knots[18]) * 11.8, 0, 11); i = np.minimum(q.astype(int), 10); f = q - i; W[:] = 0; r = np.arange(len(P))
        idx = np.array([bone[n] for n in BONES]); W[r, idx[i]] = 1 - f; W[r, idx[i + 1]] += f
        h = 0 * s if where else smoothstep(-0.085, -0.135, P[:, 1]) * smoothstep(0.4, 0.44, P[:, 2]) * smoothstep(0.075, 0.03, s); W *= (1 - h)[:, None]; W[:, bone["head"]] += h
        return W
    return weigh


def add_snake(b, body):
    n = len(body.P)
    for j in range(0, n - 1, 20):
        i = slice(j, min(j + 23, n), 2); P = body.P[i]
        if len(P) > 1:
            b.add(f"skin{j}", tube(P, np.interp(body.cum[i], body.cum, body.r), seg=22, per=2), TAN, "body")
    # The belly's strip with its seams, and the diamonds down the spine
    s0, s1, every, w = 0.03, body.long - 0.004, 0.037, 0.0021; st = [s0]
    while st[-1] < s1 - every:
        a = st[-1]; st += [a + w, a + every * 0.5, a + every - w, a + every]
    st = np.array(st); dark = np.arange(len(st)) % 4 == 0; A = np.linspace(-56, 56, 11)
    G = np.array([body.at(A, s, 0.0032 - 0.0018 * d - 0.004 * (np.abs(A) > 50)) for s, d in zip(st, dark)]); V, F = sheet(lambda u, v: G, len(st), 11, 0.007)
    c = np.where(np.repeat(dark, 11)[:, None], srgb(BELLYDK), srgb(BELLY)); b.add("belly", outward((V, F)), None, "body", tint=np.vstack([c, c]), fuse=False)
    s, i, step = 0.075, 0, 0.0825
    while s < body.long - 0.05:
        r = float(np.interp(s, body.cum, body.r)); h = min(0.036, r * 0.8); e = math.degrees(0.9)
        O = [(-e, 0.004), (-e * 0.1, h), (e, -0.003), (e * 0.12, -h)]; rs = np.random.RandomState(i); O = [(u * rs.uniform(0.9, 1.06), v * rs.uniform(0.9, 1.05)) for u, v in O]
        at = lambda u, v, l, s=s, r=r: body.at(np.degrees(np.asarray(u) / r), s + np.asarray(v), l, back=True)
        b.add(f"diamond{i}", cutout(at, [(math.radians(u) * r, v) for u, v in O], 0.0026, 0.009, 0.017), DIAMOND, "body", fuse=False); s += step * (0.55 + 0.45 * r / 0.05); i += 1


def add_sacks(b, body):
    """The two sacks of sand and the rattle, a mesh of their own: each sack one rough lopsided bag, darker where it sags."""
    rs = np.random.RandomState(4)
    S1, S2 = (np.array([0.004, -0.042, 0.452]), np.array([0.122, 0.09, 0.083])), (np.array([0.006, -0.128, 0.226]), np.array([0.118, 0.088, 0.09]))
    for j, (c, r) in enumerate((S1, S2)):
        b.add(f"sack{j}", ell(c, r, sub=5), SAND, "body")
        for i in range(17):
            d = unit(*rs.normal(size=3)); R = rs.uniform(0.032, 0.056); b.add(f"sack{j}lump{i}", ell(c + r * d * (1.0 - R * 6.0), (R * 1.15, R, R * 0.95), sub=3), SAND, "body")
    # a loose fold on the lower one's shoulder and the upper one's keel, so that neither is a ball
    b.add("sack0keel", ell(S1[0] + (-0.018, -0.02, -0.05), (0.082, 0.062, 0.045), rot=(0, 10, 0)), SAND, "body"); b.add("sack1keel", ell(S2[0] + (0.036, -0.012, -0.04), (0.078, 0.07, 0.058), rot=(0, -14, 0)), SAND, "body"); b.add("sack1top", ell(S2[0] + (-0.03, 0.01, 0.05), (0.066, 0.06, 0.05)), SAND, "body")
    P = body.P[-1]; z = 0.0
    for i, (R, h) in enumerate(((0.032, 0.038), (0.0385, 0.037), (0.034, 0.032), (0.03, 0.03), (0.0265, 0.028), (0.022, 0.027), (0.015, 0.034))):
        z += h * 0.5; c = P + (0.004 * math.sin(2 * i) - 0.1 * z, 0.012 * z, z - 0.004); b.add(f"rattle{i}", ell(c, (R, R * 0.95, h * (0.6 if i < 6 else 0.95)), rot=(rs.uniform(-8, 8), rs.uniform(-8, 8), rs.uniform(0, 180)), deform=facets(9, 0.55, 40 + i, depth=(0.84, 1.0)), sub=3), SANDLT if i % 2 else SAND, "body"); z += h * 0.5
    C = np.array([c for c, _ in (S1, S2)])
    def speck(P, k, t):
        g = np.sin(k * P[:, 0] + 2.1 * np.sin(k * 0.7 * P[:, 2])) * np.sin(k * 0.9 * P[:, 1] + 1.7 * np.sin(k * 0.8 * P[:, 0]) + 1) + 0.6 * np.sin(1.9 * k * P[:, 2] + 2 * np.sin(1.3 * k * P[:, 1])); return smoothstep(t, t + 0.35, g)
    sag = lambda P: np.where(P[:, 2] > 0.345, (P[:, 2] - 0.452) / 0.09, (P[:, 2] - 0.226) / 0.095)
    n = ["sack"]; b.paint(lambda P: 0.75 * smoothstep(0.25, 0.75, sag(P)), SANDLT, on=n); b.paint(lambda P: 0.85 * smoothstep(-0.3, -0.75, sag(P) + 0.12 * np.sin(40 * P[:, 0])), SANDDK, on=n)
    b.paint(lambda P: 0.55 * speck(P, 95, 0.55) * smoothstep(-0.6, 0.0, sag(P)), "#8F6A3E", on=n); b.paint(lambda P: 0.5 * speck(P + 0.3, 120, 0.7), "#DCB97F", on=n)
    b.paint(lambda P: 0.7 * smoothstep(0.35, 0.9, np.sin((P[:, 2] - 0.152) * 235)) , "#8F6A3E", on=["rattle"])
    b.k.weigh = along(body, lambda P: np.where((P[:, 0] > 0.17) & (P[:, 1] > 0.12), body.long, np.where(P[:, 2] > 0.345, body.knots[3], body.knots[8]))); b.build(voxel=0.0095, smooth=3, band=0.006, wband=0.05, name="sacks")


HC, HS = np.array([0.0, -0.184, 0.492]), 0.072


def add_head(b):
    h = lambda x, y, z: HC + np.array([x, y, z]) * HS; r = lambda *a: tuple(np.array(a) * HS)
    b.add("headskull", ell(h(0, 0.1, 0.12), r(0.98, 1.05, 0.66), rot=(8, 0, 0)), TAN, "head"); b.add("headcheek", ell(h(0.52, 0.15, -0.08), r(0.5, 0.75, 0.5)), TAN, "head", mirror=True)
    b.add("headsnout", ell(h(0, -0.86, -0.06), r(0.74, 0.86, 0.5), rot=(12, 0, 0)), TAN, "head"); b.add("headjaw", ell(h(0, -0.52, -0.38), r(0.76, 1.12, 0.36)), BELLY, "head"); b.add("headbrow", tube([h(0.3, -0.98, 0.36), h(0.58, -0.68, 0.52), h(0.76, -0.12, 0.48)], np.array([0.13, 0.19, 0.15]) * HS, seg=14), TANLT, "head", mirror=True)
    lip = lambda y: np.interp(y, [-1.75, -1.3, -0.7, -0.1, 0.4], [-0.24, -0.33, -0.34, -0.18, 0.1])
    b.paint(lambda P: inside(((P - HC) / HS)[:, 2] - lip(((P - HC) / HS)[:, 1]), 0.05) * inside(((P - HC) / HS)[:, 1] - 0.5, 0.08), BELLY, on=["head"])
    return h, lip


def add_face(b, tree, h, lip):
    # The string of scales round the mouth: large in the middle of each side, small at the nose and the corners
    B = [(0.0, -1.7, 0.155), (0.27, -1.62, 0.165), (0.5, -1.4, 0.18), (0.64, -1.1, 0.195), (0.73, -0.77, 0.205), (0.82, -0.42, 0.205), (0.9, -0.08, 0.195), (0.95, 0.22, 0.175), (0.92, 0.46, 0.15)]
    for i, (x, y, R) in enumerate(B):
        z = float(lip(y)); p = np.array(tree.find_nearest(tuple(h(x, y, z)))[0]); n = p - h(0, y * 0.7, z); n = unit(n[0], n[1], 0.0); y0, y1 = B[max(i - 1, 0)], B[min(i + 1, len(B) - 1)]; a = math.degrees(math.atan2(y1[1] - y0[1], y1[0] - y0[0])) if i else 0
        V, F = ell(p + n * R * HS * 0.2, (R * HS * 1.12, R * HS * 0.95, R * HS), rot=(0, 0, a), sub=3); t = ramp((V[:, 2] - p[2]) / (R * HS), [(-1, ORANGEDK), (-0.2, "#E25A16"), (0.5, ORANGE), (1, "#FA8A45")]); b.add(f"bead{i}", (V, F), None, "head", tint=t, fuse=False, mirror=i > 0, surface="shell")
    at = side(tree); L = lambda P: [(HC[1] + y * HS, HC[2] + z * HS) for y, z in P]
    b.add("nostril", cutout(at, L(le.ring((-1.22, 0.07), (0.085, 0.055), 12)), 0.0018, 0.006, 0.01), INK, "head", fuse=False, mirror=True)
    b.add("eyeline", cutout(at, L([(-0.98, 0.0), (-0.8, 0.04), (-0.62, 0.2), (-0.36, 0.28), (-0.12, 0.33), (-0.28, 0.2), (-0.36, 0.0), (-0.56, -0.13), (-0.8, -0.04)]), 0.0014, 0.006, 0.012), "#917149", "head", fuse=False, mirror=True)


EYE = [(-1.12, -0.35), (-0.7, 0.3), (-0.2, 0.64), (0.4, 0.82), (0.95, 0.7), (1.05, 0.1), (0.75, -0.62), (0.15, -0.98), (-0.5, -0.86)]


def look(u, v):
    """A hard pale eye, grey gold, with an upright slit."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = ramp(np.hypot(u, v), [(0, "#EFE6C8"), (0.5, "#D8CBA4"), (1.0, "#A08E6C")])
    w = smoothstep(1.2, 0.8, np.hypot((u - 0.05) / 0.2, v / 0.86))[:, None]; c = c * (1 - w) + srgb("#16110D") * w; w = smoothstep(1.2, 0.8, np.hypot((u + 0.42) / 0.2, (v - 0.26) / 0.2))[:, None]
    return c * (1 - w) + w


def duneconda(src, out):
    k = Kit(src, coat="scales"); b = Bird(k); body = Serpent([p for p, *_ in LINE], [r for _, r, _ in LINE], [d for *_, d in LINE])
    add_snake(b, body); h, lip = add_head(b); tree = b.skin(0.0076, 4); add_face(b, tree, h, lip)
    k.weigh = along(body); build_worn(b, ("belly", "diamond"), voxel=0.0076, smooth=4, band=0.005, wband=0.05)
    y, z = HC[1] - 0.56 * HS, HC[2] + 0.1 * HS; p = np.array(tree.ray_cast((0.3, float(y), float(z)), (-1, 0, 0))[0])
    lit_eyes(b, p, unit(0.8, -0.58, 0.14), (0.0215, 0.0175), EYE, look, INK, rim=INK, rimwide=1.22, cut=(0.2, 0.45), thick=0.22, lift=0.0008)
    add_sacks(b, body)
    k.export(out)


if __name__ == "__main__":
    duneconda(*args())
