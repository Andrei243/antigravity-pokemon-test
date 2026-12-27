# Ballerilly (No. 2549 of our own, grown from Lilligant) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ballerilly.py -- <the export's Ballerilly.glb> <out.glb>
# From its drawing and its three views, measured in its own height: a dancer of pale green on the points of her toes, one
# long slim leg crossed behind the other and a tendril wound about each; a small face with large dark eyes and a smile
# (head and all a third larger than drawn, so that it is seen at the game's size) under a crown of three red flowers no
# wider than her hair, leaves falling to her waist behind; a ruff of pale leaves on the shoulders; arms held low and wide
# in long green gloves, tendrils trailing from them; and a skirt in three tiers, cut leaves over broad pink petals over a
# frill. Every tier is one closed sheet whose hem alone is cut (majesthound.py's pelt).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, frames, smoothstep, inside, outward, sibling, args

mh = sibling("majesthound")
ex, lx, so, ramp, lick, eyes_of, pelt, round_ = mh.ex, mh.lx, mh.so, mh.ramp, mh.lick, mh.eyes_of, mh.pelt, mh.round_
cutout = sibling("totemsight").cutout

SKIN, SKINSH = "#B5D092", "#8DB06C"
LEAF, LEAFDK, LEAFLT, HAIR, HAIRDK, HAIRLT = "#5F9A3C", "#3F7028", "#86BC55", "#4F8C3A", "#336427", "#74AC4C"
PINK, PINKLT, PINKDK, ROSE, ROSELT, ROSEDK = "#E58A86", "#F4B4AA", "#BC5A5C", "#D8434C", "#EE7474", "#A02A36"
RUFF, RUFFSH, INK, GOLD = "#CADFA8", "#93B872", "#1B2419", "#F2D27A"
SC = 0.743
UP = np.array([0, 0, 1.0])


NEAR = [(0.03, 0.0, 0.53), (0.016, -0.016, 0.41), (0.0, -0.034, 0.29), (-0.013, -0.026, 0.18), (-0.022, -0.036, 0.085), (-0.025, -0.05, 0.02)]
FAR = [(-0.03, 0.008, 0.53), (-0.008, 0.032, 0.41), (0.018, 0.05, 0.29), (0.048, 0.08, 0.18), (0.068, 0.098, 0.085), (0.074, 0.098, 0.02)]      # crossed behind it


def add_body(b):
    a = np.linspace(0, 2 * math.pi, 26, endpoint=False)
    T = [(0.52, 0.058, 0.05, 0.004), (0.575, 0.054, 0.044, 0.002), (0.625, 0.041, 0.034, 0), (0.665, 0.047, 0.036, -0.003), (0.7, 0.057, 0.041, -0.005), (0.728, 0.058, 0.036, 0), (0.746, 0.042, 0.03, 0.003), (0.757, 0.026, 0.024, 0.004)]
    b.add("trunk", ex.solid(np.array([np.stack([x * np.cos(a), y0 + y * np.sin(a), np.full(26, z)], 1) for z, x, y, y0 in T])), SKIN, "body")
    b.add("neck", tube([(0, 0.004, 0.735), (0, 0.0, 0.8)], [0.0215, 0.0195], seg=16), SKIN, "head")
    P = [(0.05, 0.002, 0.722), (0.095, -0.004, 0.703), (0.165, -0.022, 0.66), (0.235, -0.056, 0.628), (0.288, -0.085, 0.606)]
    b.add("arm", tube(P, [0.0235, 0.0215, 0.0195, 0.0175, 0.0145], seg=16), SKIN, "arm{s}", mirror=True)
    h = np.array([0.308, -0.095, 0.598]); b.add("palm", ell(h, (0.0235, 0.0165, 0.0125), rot=(0, 18, -26)), SKIN, "arm{s}", mirror=True)
    for i, (d, l) in enumerate((((0.9, -0.05, -0.05), 0.05), ((0.92, -0.3, -0.25), 0.054), ((0.8, -0.5, -0.45), 0.048), ((0.15, -0.75, -0.6), 0.034))):
        d = unit(*d); b.add(f"finger{i}", tube([h, h + d * l * 0.55, h + d * l - UP * 0.004], [0.0105, 0.0093, 0.0065], seg=10), SKIN, "arm{s}", mirror=True)
    # her legs: the near one straight down on its point, the other crossed behind it
    for bone, L, r in (("legR", NEAR, (0.041, 0.034, 0.0255, 0.025, 0.018, 0.0145)),
                       ("legL", FAR, (0.041, 0.034, 0.0255, 0.025, 0.018, 0.0145))):
        b.add(bone + "limb", tube(L, r, seg=18), SKIN, bone)
    legs = ["legRlimb", "legLlimb"]
    b.paint(lambda P: smoothstep(0.125, 0.115, P[:, 2] + 0.9 * np.abs(P[:, 0] - np.where(P[:, 1] > 0.03, 0.068, -0.022)) * (P[:, 2] > 0.04)), LEAF, on=legs)
    b.paint(lambda P: 0.45 * smoothstep(0.36, 0.44, P[:, 2]), SKINSH, on=legs)
    t = lambda P: np.abs(P[:, 0]); b.paint(lambda P: smoothstep(0.125, 0.14, t(P) - 0.6 * (P[:, 2] - np.interp(t(P), [0.05, 0.165, 0.288], [0.722, 0.66, 0.606]))) * smoothstep(0.283, 0.262, t(P) + 0.5 * (P[:, 2] - 0.606)), LEAF, on=["arm"])
    b.paint(lambda P: 0.5 * smoothstep(0.62, 0.57, P[:, 2]), SKINSH, on=["trunk"])


def add_bodice(b, tree):
    """A leaf cut like a V over the breast."""
    f = so.Face(tree, (0, -0.04, 0.668), unit(0, -1, 0)); H = [(0.0, -0.054), (0.012, -0.032), (0.024, -0.014), (0.036, 0.002), (0.0375, 0.012), (0.048, 0.036), (0.034, 0.021), (0.026, 0.021), (0.021, 0.008), (0.011, -0.004), (0.004, -0.018), (0.0, -0.028)]
    b.add("bodice", cutout(f.at, H + [(-u, v) for u, v in H[-2:0:-1]], 0.003, 0.006, 0.014), "#7DB04F", "body", fuse=False, surface="leaf")


def leaf_tone(c, dk, lt, group=1, half=0):
    """A tier's colours: its root in shade, its hem light, a dark furrow where two leaves (of group teeth each) part."""
    def tone(u, w, s, i):
        C = ramp(w, [(0, dk), (0.3, c), (0.7, c), (1, lt)]); q = ((i + (s + 1) / 2 + half) / group) % 1.0; e = smoothstep(0.86, 1.0, np.abs(q * 2 - 1)) * smoothstep(0.25, 0.6, w); r = 0.4 * smoothstep(0.09, 0.0, np.abs(q * 2 - 1)) * smoothstep(0.3, 0.5, w)
        C = C * (1 - 0.75 * e[:, None]) + srgb(dk) * 0.75 * e[:, None]; return C * (1 - r[:, None]) + srgb(lt) * r[:, None]
    return tone


def flare(z0, r0, z1, r1, bend=1.5, y0=0.0, squash=0.94):
    """A skirt's tier: out from the waist and down to its hem, z0 and r0 its root, z1 and r1 its hem."""
    def at(u, w):
        a = 2 * math.pi * u; q = np.clip(w, 0, 1.4); r = r0 + (r1 - r0) * q ** 0.86; z = z0 + (z1 - z0) * q ** bend; return np.stack([r * np.sin(a), y0 - r * np.cos(a) * squash, z], -1)
    return at


def add_skirt(b):
    rs = np.random.RandomState(4); petals = flare(0.613, 0.034, 0.445, 0.258, 1.2)
    def over(reach, lift):
        """A tier laid on the petals: it goes down them for a share of their length, lift over them."""
        def at(u, w):
            P = petals(u, w * reach); a = 2 * math.pi * u; return P + np.stack([np.sin(a) * 0.45, -np.cos(a) * 0.45, np.full(np.shape(a), 0.89)], -1) * (lift * smoothstep(0.0, 0.8, w))[..., None]
        return at
    pelt(b, "frill", flare(0.585, 0.045, 0.392, 0.215, 1.2), [(1 + 0.2 * (i % 2), 1.0 + 0.045 * (i % 2) + 0.02 * rs.rand(), 0.0) for i in range(22)], "body", leaf_tone("#D47877", PINKDK, PINK), nu=7, nv=12, valley=0.95, thick=0.012, puff=0.012, furrow=(0.45, 1.0), tip=1.8, surface="leaf")
    pelt(b, "petals", petals, [(1, 1.0 + 0.05 * (i % 2), 0.12 * (1 if i % 2 else -1)) for i in range(9)], "body", leaf_tone(PINK, "#CB6466", PINKLT), nu=17, nv=15, valley=0.79, thick=0.014, puff=0.016, flick=0.012, start=-0.5 / 9, furrow=(0.25, 0.9), tip=1.9, surface="leaf")
    teeth = lambda n, l: [(1, l * q, k) for i in range(n) for q, k in ((0.74, -0.45), (0.88, -0.35), (1.0, 0.0), (0.88, 0.35), (0.74, 0.45))]
    gap = lambda L, deep: [(*q, deep if i % 5 == 4 else 0.72 + 0.1 * (i % 5 in (1, 2))) for i, q in enumerate(L)]
    pelt(b, "leaves", over(0.64, 0.02), gap(teeth(6, 1.08), 0.56), "body", leaf_tone(LEAF, LEAFDK, LEAFLT, 5), nu=7, nv=13, thick=0.014, puff=0.004, flick=0.006, start=-0.5 / 6, furrow=(0.4, 0.9), surface="leaf")
    pelt(b, "waist", over(0.37, 0.038), gap(teeth(6, 1.08), 0.52), "body", leaf_tone("#6CA845", LEAFDK, "#93C660", 5), nu=6, nv=10, thick=0.013, puff=0.004, flick=0.008, furrow=(0.4, 0.9), surface="leaf")


def add_ruff(b):
    R = round_([(0, -0.028, 0.765), (0.028, 0.0, 0.768), (0, 0.03, 0.772)]); H = round_([(0, -0.05, 0.712), (0.05, -0.044, 0.725), (0.098, 0.0, 0.733), (0.055, 0.042, 0.728), (0, 0.048, 0.725)])
    pelt(b, "ruff", mh.cape(R, H, out=0.95, drop=1.3), [(1.0 + 0.3 * (i % 2), 1.0 + 0.12 * (i % 2), 0.25 * (1 if i < 5 else -1)) for i in range(10)], "body", leaf_tone(RUFF, RUFFSH, "#DCEBC2"), nu=9, nv=10, valley=0.72, thick=0.012, puff=0.006, flick=0.01, start=-0.05, furrow=(0.4, 0.9), surface="leaf")


def add_vines(b):
    w = np.array([0.285, -0.083, 0.607]) * SC
    def own(side):
        def f(P, nb, bi):
            k = 1 - 0.6 * smoothstep(0.03, 0.3, np.linalg.norm(P - w * (side, 1, 1), axis=1)); W = np.zeros((len(P), nb)); W[:, bi["armR" if side > 0 else "armL"]] = k; W[:, bi["body"]] = 1 - k; return W
        return f
    def vine(name, pts, leaves, end, side):
        L = spline(np.array(pts, float) * (side, 1, 1), n=40); V, F = tube(L, np.interp(np.linspace(0, 1, 40), [0, 0.7, 1], [0.0128, 0.0118, 0.008]), seg=9, per=1); b.add(name, outward((V, F)), LEAF, own(side), fuse=False, surface="leaf"); T = np.gradient(L, axis=0)
        for i, (t, q) in enumerate(leaves):
            j = int(t * 39); d = unit(*T[j]); x = unit(*np.cross((0.5 * side, -0.85, 0.1), d)) * q; e = unit(*(d * 0.7 + x)); leaf_at(b, f"{name}leaf{i}", L[j], e, (0.5 * side, -0.85, 0.15), 0.052, 0.0165, own(side))
        leaf_at(b, name + "end", L[-1] - unit(*T[-1]) * 0.012, unit(*T[-1]), (0.5 * side, -0.85, 0.15), end, end * 0.26, own(side))
    for s, sd in ((1, "R"), (-1, "L")):
        vine("vine" + sd, [(0.262, -0.07, 0.618), (0.318, -0.052, 0.575), (0.343, -0.05, 0.5), (0.322, -0.045, 0.42), (0.318, -0.04, 0.34), (0.35, -0.035, 0.265)], ((0.26, 1), (0.42, -1), (0.58, 1), (0.76, -1)), 0.082, s)
        vine("spray" + sd, [(0.17, -0.012, 0.66), (0.215, 0.03, 0.642), (0.272, 0.058, 0.642), (0.33, 0.066, 0.612), (0.366, 0.062, 0.55)], ((0.32, 1), (0.52, -1), (0.72, 1)), 0.066, s)


def leaf_at(b, name, p, d, face, l, w, bone):
    """A leaf: a flat lens with a ridge along its middle, from its stalk to its point."""
    d = unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n); t = np.linspace(0, 1, 11); r = w * np.sin(np.pi * t ** 0.8) ** 0.85 * (1 - 0.15 * t); r[0], r[-1] = w * 0.2, 0.0006
    L = np.array(p) + np.outer(t * l, d) + np.outer(-0.12 * l * t ** 2, n)
    m = 10; a = np.linspace(0, 2 * math.pi, m, endpoint=False); V = (L[:, None] + x * (np.cos(a)[None] * r[:, None])[..., None] + n * (np.sin(a)[None] * r[:, None] * 0.36)[..., None]).reshape(-1, 3); F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(10) for j in range(m)] + [list(range(m))[::-1], [10 * m + j for j in range(m)]]
    C = ramp(np.repeat(t, m), [(0, LEAFDK), (0.35, LEAF), (1, LEAFLT)]); b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, surface="leaf")


def add_twine(b):
    for bone in ("legR", "legL"):
        z = np.linspace(0.1, 0.385, 46); T = np.array((NEAR if bone == "legR" else FAR)[::-1]); x, y = (np.interp(z, T[:, 2], T[:, j]) for j in (0, 1)); r = np.interp(z, [0.085, 0.18, 0.29, 0.41], [0.019, 0.026, 0.0265, 0.035]); a = (z - 0.1) / 0.285 * 2 * math.pi * 1.6 + (2.2 if bone == "legR" else 0.4)
        L = np.stack([x + r * np.sin(a), y - r * np.cos(a), z], 1); b.add("twine" + bone, outward(tube(L, np.full(46, 0.0092), seg=8, per=1)), LEAFDK, bone, fuse=False, surface="leaf")
        q = L[-1]; leaf_at(b, "twineleaf" + bone, q, (0.7, -0.4, 0.75), (0.3, -0.9, 0.2), 0.05, 0.0155, bone)
        h = np.array((NEAR if bone == "legR" else FAR)[4]) + (0.012, 0.018, 0.012)
        for i, d in enumerate(((0.75, 0.3, 0.75), (0.2, 0.75, 0.8))):
            leaf_at(b, f"heel{bone}{i}", h, d, (0.4, -0.85, 0.2), 0.045, 0.0145, bone)


# ---- the head, written looking straight ahead -------------------------------------------------------------------------------
C0 = np.array([0, -0.004, 0.843])


def add_head(b):
    def shape(V):
        V = V.copy(); d = np.clip(-V[:, 2], 0, 1); V[:, 0] *= 1 - 0.44 * d ** 1.5; V[:, 1] *= 1 - 0.3 * d ** 1.6 * (V[:, 1] > 0); return V
    b.add("skull", ell(C0, (0.0625, 0.0605, 0.0695), deform=shape), SKIN, "head"); b.add("nosetip", ell((0, -0.0645, 0.815), (0.0065, 0.0065, 0.0068), sub=2), SKIN, "head")
    b.paint(lambda P: 0.35 * smoothstep(0.79, 0.775, P[:, 2] + 0.25 * P[:, 1]), SKINSH, on=["skull"])


def add_face(b, tree):
    near = lambda x, z: np.array(tree.ray_cast(Vector((x, -0.4, z)), Vector((0, 1, 0)))[0])
    b.add("smile", outward(tube(spline([near(x, z) - (0, 0.0006, 0) for x, z in ((-0.0135, 0.7985), (-0.007, 0.7955), (0, 0.7945), (0.007, 0.7955), (0.0135, 0.7985))], n=13), np.interp(np.linspace(0, 1, 13), [0, 0.5, 1], [0.0009, 0.0024, 0.0009]), seg=6, per=1)), "#3E5A2C", "head", fuse=False, surface="skin")
    for s in (1, -1):                                                          # a leaf for a brow, two small ones on the cheek
        f = so.Face(tree, (0.03 * s, -0.05, 0.873), unit(0.42 * s, -0.9, 0.1)); k = s
        O = [(-0.022, -0.012), (-0.012, 0.0), (0.004, 0.006), (0.02, 0.0065), (0.031, 0.014), (0.028, 0.002), (0.016, -0.006), (0.0, -0.0065), (-0.012, -0.0115), (-0.021, -0.019)]
        b.add(f"browleaf{s}", cutout(f.at, [(u * k, v) for u, v in O], 0.003, 0.006, 0.012), LEAF, "head", fuse=False, surface="leaf")
        f = so.Face(tree, (0.05 * s, -0.035, 0.815), unit(0.75 * s, -0.65, -0.05))
        for i, (u, v, l) in enumerate(((-0.002, 0.004, 0.011), (0.001, -0.008, 0.009))):
            b.add(f"cheekleaf{s}{i}", cutout(f.at, [((u + l * p) * k, v + l * q) for p, q in ((-1, -0.1), (-0.2, 0.32), (1, 0.42), (0.35, -0.12), (-0.3, -0.36))], 0.003, 0.006, 0.012), LEAF, "head", fuse=False, surface="leaf")


def add_hair(b):
    def fall(P, nb, bi):
        k = smoothstep(0.6 * SC, 0.76 * SC, P[:, 2]); W = np.zeros((len(P), nb)); W[:, bi["head"]] = 0.35 + 0.65 * k; W[:, bi["body"]] = 0.65 * (1 - k); return W
    def mane(prof, span):
        """prof: the hair's fall in steps (w, how far from the head's middle, how high, how far back)."""
        T = np.array(prof, float)
        def at(u, w):
            a = np.radians(span) * (2 * u - 1); r, z, y = (np.interp(w, T[:, 0], T[:, j]) for j in (1, 2, 3)); return np.stack([r * np.sin(a) * 1.02, 0.004 + y + r * np.cos(a), z + 0.02 * (1 - np.cos(a)) * np.clip(w, 0, 1)], -1)
        return at
    way = lambda n, a, e: [(1 + 0.35 * (i % 2), a + e * (i % 2) + 0.05 * math.sin(2.2 * i), 0.3 * (1 if i >= n / 2 else -1)) for i in range(n)]
    K = dict(nu=9, closed=False, surface="leaf")
    pelt(b, "hair0", mane([(0, 0.02, 0.908, 0), (0.14, 0.055, 0.893, 0), (0.28, 0.0705, 0.855, 0), (0.45, 0.078, 0.8, 0.006), (0.75, 0.085, 0.71, 0.02), (1.1, 0.082, 0.6, 0.034)], 108), way(9, 0.95, 0.12), fall, leaf_tone(HAIR, HAIRDK, HAIRLT), nv=20, valley=0.8, thick=0.018, puff=0.013, flick=0.012, furrow=(0.35, 0.8), **K)
    pelt(b, "hair1", mane([(0, 0.02, 0.914, 0), (0.2, 0.058, 0.899, 0), (0.42, 0.0785, 0.856, 0), (0.7, 0.092, 0.795, 0.01), (1.1, 0.106, 0.705, 0.024)], 116), way(8, 0.95, 0.14), fall, leaf_tone("#589740", HAIRDK, HAIRLT), nv=16, valley=0.72, thick=0.018, puff=0.012, flick=0.022, furrow=(0.35, 0.8), **K)
    pelt(b, "hair2", mane([(0, 0.02, 0.92, 0), (0.3, 0.06, 0.904, 0), (0.6, 0.083, 0.862, 0), (1.1, 0.104, 0.795, 0.01)], 122), way(7, 0.94, 0.12), "head", leaf_tone("#62A145", HAIRDK, "#86BC58"), nv=12, valley=0.7, thick=0.016, puff=0.01, flick=0.022, furrow=(0.35, 0.8), **K)
    b.add("haircap", ell((0, 0.004, 0.905), (0.046, 0.046, 0.024), sub=3), "#589740", "head", fuse=False, surface="leaf")      # closes the leaves' roots over the crown
    # over the brow: three short leaves, the middle one a point between the eyes
    def fringe(u, w):
        a = np.radians(62) * (2 * u - 1); r = np.interp(w, [0, 0.4, 1.1], [0.03, 0.06, 0.0685]); z = np.interp(w, [0, 0.4, 1.1], [0.918, 0.902, 0.868]); return np.stack([r * np.sin(a) * 1.0, -0.004 - r * np.cos(a) * 0.98, z], -1)
    pelt(b, "fringe", fringe, [(1.1, 1.05, -0.2), (1, 0.85, -0.2), (1.2, 1.2, 0.0), (1, 0.85, 0.2), (1.1, 1.05, 0.2)], "head", leaf_tone("#62A145", HAIRDK, HAIR), nv=9, valley=0.6, thick=0.01, puff=0.004, furrow=(0.4, 0.9), **K)
    for i, (P, r) in enumerate((([(0.055, -0.022, 0.888), (0.071, -0.03, 0.846), (0.074, -0.03, 0.8), (0.066, -0.036, 0.757)], 0.0155), ([(0.06, -0.006, 0.888), (0.08, -0.012, 0.84), (0.09, -0.006, 0.785), (0.1, -0.012, 0.738)], 0.017))):      # the locks beside the face
        L = spline(np.array(P), n=12); lx.lock(b, f"side{i}", L, r * np.interp(np.linspace(0, 1, 12), [0, 0.3, 0.6, 1], [0.7, 1.0, 0.9, 0.04]), (0.75, -0.6, 0.1), HAIR if i else "#589740", "head", f=0.55, fuse=False, mirror=True, seg=9, surface="leaf")


def rose(b, name, c, n, r, turn=0.0):
    """An open flower: five broad petals, four that still stand about its heart, a few golden threads."""
    n = unit(*n); x = unit(*np.cross(UP + (0.1, 0, 0), n)); y = np.cross(n, x); c = np.array(c, float)
    def cup(P):
        T = np.array(P, float)
        def at(u, w):
            a = 2 * math.pi * u + turn; q, h = (np.interp(w, T[:, 0], T[:, j]) * r for j in (1, 2)); return c + (x * np.sin(a)[..., None] + y * np.cos(a)[..., None]) * q[..., None] + n * h[..., None]
        return at
    tone = leaf_tone(ROSE, ROSEDK, ROSELT); K = dict(nu=9, tip=2.2, surface="leaf")
    pelt(b, name + "out", cup([(0, 0.12, -0.1), (0.4, 0.6, -0.04), (0.8, 0.98, 0.12), (1.1, 1.14, 0.22)]), [(1, 1, 0)] * 5, "head", tone, nv=9, valley=0.7, thick=0.2 * r, puff=0.06 * r, furrow=(0.3, 0.9), **K)
    pelt(b, name + "in", cup([(0, 0.1, 0.0), (0.4, 0.52, 0.14), (0.8, 0.74, 0.4), (1.1, 0.72, 0.68)]), [(1, 1, 0)] * 4, "head", tone, nv=9, valley=0.76, thick=0.18 * r, puff=0.05 * r, start=0.1, furrow=(0.3, 0.9), **K)
    b.add(name + "heart", ell(c + n * r * 0.22, (r * 0.34,) * 3, sub=2), ROSEDK, "head", fuse=False, surface="leaf")
    for i in range(3):
        a = 2.1 * i + 0.4; p = c + (x * math.cos(a) + y * math.sin(a)) * r * 0.16 + n * r * 0.58; b.add(f"{name}gold{i}", ell(p, (r * 0.1,) * 3, sub=2), GOLD, "head", fuse=False, surface="leaf")


def add_crown(b):
    rose(b, "rose0", (0.0, -0.066, 0.925), (0.0, -0.8, 0.6), 0.046, 0.3)
    rose(b, "rose1", (0.077, -0.04, 0.9), (0.74, -0.6, 0.3), 0.039, 0.8); rose(b, "rose2", (-0.077, -0.04, 0.9), (-0.74, -0.6, 0.3), 0.039, 0.1)
    for i, (x, d) in enumerate(((0.032, (0.35, -0.1, 0.9)), (-0.032, (-0.35, -0.1, 0.9)))):
        leaf_at(b, f"crownleaf{i}", (x, -0.012, 0.915), d, (0.2, -0.95, 0.1), 0.045, 0.0135, "head")


def ballerilly(src, out):
    k = Kit(src, coat="leaf"); b = mh.Hound(k, SC)
    add_body(b); add_skirt(b); add_ruff(b); add_vines(b); add_twine(b)
    b.look((0, 0.0, 0.776), yaw=15, size=1.32); add_head(b); tree = b.skin(0.0062); add_face(b, tree); add_hair(b); add_crown(b); b.ahead(); add_bodice(b, b.skin(0.0075))
    b.build(voxel=0.0062, smooth=4, band=0.005, wband=0.03)
    b.again()
    eyes_of(b, tree, (0.0272, -0.052, 0.8385), unit(0.36, -0.93, 0.02), (0.0168, 0.0223), [(-0.92, -0.1), (-0.7, 0.62), (0.0, 1.0), (0.7, 0.78), (1.14, 0.6), (0.98, 0.05), (0.7, -0.68), (0.0, -1.0), (-0.68, -0.72)],
            [(None, "#F4F8EC", None), (so.oval(0.86, 0.97, (-0.07, -0.02), n=22), lambda u, v: ramp(v, [(-0.9, "#4A5A44"), (0.0, "#22291F"), (0.8, "#141914")]), None), (so.oval(0.22, 0.24, (-0.24, 0.38), n=12), "#FFFFFF", None), (so.oval(0.12, 0.13, (0.16, -0.42), n=10), "#A9BCA0", None)],
            INK, brow=(0.25, 0.5), line=0.26, rim=1.12, base=0.001, lashes=([(-0.95, 0.5), (-0.4, 0.98), (0.2, 1.1), (0.8, 0.95), (1.45, 0.95)], 0.0042))
    b.ahead(); k.export(out)


if __name__ == "__main__":
    ballerilly(*args())
