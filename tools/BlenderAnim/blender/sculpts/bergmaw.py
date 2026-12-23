# Bergmaw (No. 2362 of our own, Ice) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bergmaw.py -- <the export's Bergmaw.glb> <out.glb>
#
# From its own drawing: a hulking ape of night-blue hide that goes on its knuckles, overgrown with ice: great gauntlets over its
# fists, plates hanging from its shoulders, snow and a ridge of peaks down its back; and a head that is a jagged berg (its own
# feature), a hollow of dark with two cold lit eyes between a brow of shards and a jaw of broken teeth, four horns round it.
# Places are the side view's pixels. The ice is loose solids of flat faces, a tone a face: few and broad, since each is outlined.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, unit, spline, smoothstep, outward, sibling, args
Bird, ramp = sibling("glacirune").Bird, sibling("glacirune").ramp
poly = sibling("voltcourser").poly
lit_eyes = sibling("lelenui").lit_eyes

HIDE, HIDE2, HOLLOW = "#252C48", "#1C2238", "#10131F"
ICE = ("#4F86AC", "#83B2CE", "#B4D1E0"); DEEP = ("#40759C", "#6C9FC0", "#A2C6DA"); SNOW, PAW, LIT = "#A9C6D8", "#6FA3C4", "#8FE6F6"
S = 0.00134


def px(X, Y):
    return np.array([(X - 722) * S, (593 - Y) * S])


def p3(x, X, Y):
    return np.array([x, *px(X, Y)])


def toned(V, F, tones, seed=0):
    """A shape cut into flat faces with points of their own, each toned by how it looks at the sky, no two quite alike."""
    r = np.random.RandomState(seed); P, G, C = [], [], []
    for f in F:
        q = np.asarray(V)[f]; n = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1)); n = n / max(np.linalg.norm(n), 1e-12)
        c = ramp(n @ unit(0.25, -0.42, 0.87) + r.uniform(-0.16, 0.16), [(-0.7, tones[0]), (0.0, tones[1]), (0.4, tones[1]), (0.9, tones[2])])
        G.append(list(range(len(P), len(P) + len(f)))); P.extend(q); C.extend([c[0]] * len(f))
    return (np.array(P), G), np.array(C)


class Ice(Bird):
    n = 0

    def solid(self, name, points, bone, tones=ICE, merge=9.0, both=False):
        for s in ((1, -1) if both else (1,)):
            Ice.n += 1; V, F = hull(np.asarray(points) * (s, 1, 1), merge=merge); sh, C = toned(V, F, tones, Ice.n)
            self.add(f"{name}{Ice.n}", sh, None, bone.format(s="R" if s > 0 else "L"), tint=C, fuse=False, surface="shell")

    def shard(self, name, p, d, L, w, t, face, bone, tones=ICE, both=False, belly=0.3, root=1.02):
        """A splinter from p along d: w its half width, t its half depth toward face, fullest at belly."""
        d = unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); a = np.cross(d, f); p = np.array(p, float); r = np.random.RandomState(int(abs(p @ (311, 173, 97)) * 1000) % 9999); P = []
        for u, k in ((0.0, root), (belly, 0.96), (0.66, 0.56)):
            for q in range(6):
                g = q * math.pi / 3 + 0.3; P.append(p + d * L * (u + r.uniform(-0.05, 0.05)) + (a * math.cos(g) * w + f * math.sin(g) * t) * k * r.uniform(0.88, 1.08))
        self.solid(name, P + [p + d * L], bone, tones, 7.0, both)

    def boulder(self, name, c, r, bone, tones=ICE, seed=0, n=26, both=False, rot=0.0):
        q = np.random.RandomState(seed); V = q.normal(size=(n, 3)); V /= np.linalg.norm(V, axis=1, keepdims=True); V = np.sign(V) * np.abs(V) ** 0.8 * q.uniform(0.9, 1.06, (n, 1)) * np.array(r)
        a = math.radians(rot); V = np.stack([V[:, 0], V[:, 1] * math.cos(a) - V[:, 2] * math.sin(a), V[:, 1] * math.sin(a) + V[:, 2] * math.cos(a)], 1); self.solid(name, V + np.array(c), bone, tones, 14.0, both)

    def horn(self, name, pts, radii, bone, tones=ICE):
        """A curved horn cut in six long sides."""
        L = spline(pts, n=9); R = np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, len(radii)), radii)
        for s in (1, -1):
            Ice.n += 1; V, F = tube(L * (s, 1, 1), R, seg=6, per=1); V, F = outward((V, F)); sh, C = toned(V, F, tones, Ice.n)
            self.add(f"{name}{Ice.n}", sh, None, bone, tint=C, fuse=False, surface="shell")


def add_body(b):
    A = lambda n, c, r, bone="body", rot=(0, 0, 0), m=False: b.add(n, ell(c, r, rot=rot), HIDE, bone, mirror=m)
    A("chest", p3(0, 668, 315), (0.152, 0.13, 0.15), rot=(20, 0, 0)); A("gut", p3(0, 735, 370), (0.142, 0.14, 0.135)); A("rump", p3(0, 805, 400), (0.128, 0.105, 0.125)); A("hump", p3(0, 700, 262), (0.13, 0.13, 0.095))
    A("shoulder", p3(0.145, 682, 300), (0.075, 0.082, 0.088), m=True)
    b.add("arm", tube([p3(0.165, 690, 310), p3(0.192, 700, 385), p3(0.192, 668, 455), p3(0.184, 636, 515)], [0.066, 0.06, 0.056, 0.058], seg=20), HIDE, "leg{s}", mirror=True)
    A("thigh", p3(0.1, 812, 440), (0.07, 0.085, 0.095), "hind{s}", m=True)
    b.add("shin", tube([p3(0.118, 815, 470), p3(0.124, 838, 520), p3(0.124, 828, 556)], [0.062, 0.049, 0.05], seg=18), HIDE, "hind{s}", mirror=True)
    b.add("foot", ell(p3(0.127, 806, 572), (0.057, 0.07, 0.03)), PAW, "hind{s}", mirror=True)
    for i, q in enumerate((-0.036, 0.0, 0.036)):
        b.add(f"toe{i}", ell(p3(0.127 + q, 766 + abs(q) * 260, 578), (0.022, 0.026, 0.02), sub=3), PAW, "hind{s}", mirror=True)
    b.add("face", ell(p3(0, 566, 262), (0.108, 0.088, 0.098)), HOLLOW, "body"); b.add("neck", ell(p3(0, 615, 290), (0.105, 0.1, 0.1)), HIDE2, "body")
    # Snow over the hump and down the back, its edge broken; ice up the hind legs in teeth
    b.paint(poly([(560, 170), (640, 232), (700, 262), (735, 285), (752, 320), (775, 330), (790, 356), (812, 350), (832, 378), (850, 372), (872, 410), (960, 400), (960, 150), (560, 150)], px, 0.004), SNOW, on=["hump", "gut", "rump", "chest"])
    b.paint(poly([(760, 515), (782, 528), (800, 505), (820, 524), (842, 494), (858, 512), (900, 496), (900, 640), (740, 640)], px, 0.004), PAW, on=["shin", "thigh"])


def add_limbs(b):
    """The gauntlets: a tall block of ice up each forearm, two broken peaks behind it, a fist of four square knuckles."""
    n = np.array([0.0, -0.62, 0.35])
    b.boulder("gaunt", p3(0.188, 645, 482), (0.084, 0.082, 0.118), "leg{s}", seed=4, n=44, both=True, rot=-24)
    for x, X, Y, d, L, w in ((0.212, 675, 435, (0.16, 0.42, 1), 0.155, 0.047), (0.165, 690, 455, (-0.1, 0.72, 0.8), 0.13, 0.042), (0.25, 662, 470, (0.62, 0.35, 0.75), 0.1, 0.034)):
        b.shard("gpeak", p3(x, X, Y), d, L, w, w * 0.8, (0.3, -1, 0.3), "leg{s}", both=True)
    for i, q in enumerate((-0.053, -0.018, 0.018, 0.053)):
        c = p3(0.186 + q, 602 + abs(q) * 180, 552); P = [c + np.array([a * 0.0178, e * 0.036, g * 0.053]) * (1 - 0.18 * (abs(a) + abs(e) + abs(g) - 2)) for a in (-1, 0, 1) for e in (-1, 0, 1) for g in (-1, 0, 1) if abs(a) + abs(e) + abs(g) > 1]; b.solid("knuckle", np.maximum(P, (-9, -9, 0.001)), "leg{s}", DEEP, 12.0, True)
    b.boulder("fist", p3(0.186, 638, 540), (0.076, 0.07, 0.068), "leg{s}", DEEP, seed=9, both=True); b.boulder("thumb", p3(0.112, 622, 545), (0.022, 0.032, 0.036), "leg{s}", DEEP, seed=11, n=18, both=True)
    # Plates over the shoulders, hanging in points
    b.boulder("plate", p3(0.152, 678, 262), (0.088, 0.1, 0.06), "body", seed=17, n=30, both=True)
    for X, Y, x, L, w, dy in ((622, 272, 0.165, 0.1, 0.036, -0.25), (656, 282, 0.21, 0.115, 0.04, -0.1), (696, 282, 0.216, 0.12, 0.042, 0.06), (734, 270, 0.185, 0.1, 0.038, 0.25)):
        b.shard("pend", p3(x, X, Y - 12), (0.1, dy, -1), L, w, 0.024, (1, -0.2, 0.2), "body", both=True, belly=0.35)


def add_ridge(b):
    """The peaks down its back, the greatest behind the head, each lower than the last; smaller ones leaning out either side."""
    for x, X, Y, U, V, w, t in ((0.012, 690, 250, 752, 78, 0.082, 0.062), (0.0, 768, 285, 822, 146, 0.066, 0.055), (0.0, 812, 325, 868, 230, 0.054, 0.045), (0.0, 842, 372, 900, 318, 0.042, 0.036)):
        p, q = p3(x, X, Y), p3(x, U, V); b.shard("peak", p, q - p, np.linalg.norm(q - p), w, t, (1, 0, 0) if False else (0.5, -0.8, 0.2), "body", DEEP, belly=0.28, root=0.95)
    for x, X, Y, d, L, w in ((0.07, 720, 262, (0.42, 0.3, 1), 0.13, 0.044), (0.078, 782, 306, (0.5, 0.42, 1), 0.112, 0.04), (0.07, 832, 350, (0.5, 0.6, 0.8), 0.085, 0.034)):
        b.shard("side", p3(x, X, Y), d, L, w, w * 0.8, (0.5, -0.8, 0.2), "body", DEEP, both=True, root=0.95)
    b.boulder("tail", p3(0, 886, 420), (0.036, 0.034, 0.03), "body", seed=23, n=20); b.shard("tailp", p3(0, 886, 418), (0, 0.8, 0.6), 0.062, 0.022, 0.02, (1, 0, 0), "body")


def add_head(b):
    H = p3(0, 566, 262)
    def ring(a, z, k=1.0):
        """A place round the head at a from straight ahead (degrees), z over its middle, k out."""
        a = math.radians(a); return H + np.array([math.sin(a) * 0.116 * k, -math.cos(a) * 0.1 * k, z])
    b.boulder("crown", H + (0, 0.034, 0.078), (0.118, 0.108, 0.078), "body", seed=33, n=60)
    # The brow: broad shards lapped from the crown forward, their points a frown over the eyes
    for a, z, L, w in ((-88, 0.085, 0.105, 0.036), (-56, 0.09, 0.1, 0.037), (-27, 0.094, 0.1, 0.034), (0, 0.098, 0.128, 0.034), (27, 0.094, 0.1, 0.034), (56, 0.09, 0.1, 0.037), (88, 0.085, 0.105, 0.036)):
        o = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); b.shard("brow", ring(a, z, 0.9), o * 0.42 + (0, 0, -1), L, w, 0.02, o + (0, 0, 0.35), "body", belly=0.4)
    for a, z, L, w in ((-62, 0.122, 0.075, 0.034), (-22, 0.128, 0.085, 0.036), (20, 0.13, 0.082, 0.036), (60, 0.122, 0.075, 0.034)):
        o = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); b.shard("tuft", ring(a, z - 0.04, 0.74), o * 0.62 + (0, 0.25, 1), L * 1.25, w * 1.15, 0.026, o * -0.5 + (0, 0, 1), "body", belly=0.35)
    # The jaw: a broad broken bowl, teeth up along its rim, icicles hanging from it, the longest in the middle
    b.boulder("jaw", H + (0, -0.012, -0.108), (0.128, 0.112, 0.062), "body", seed=41, n=36)
    for a, L, w in ((-92, 0.082, 0.03), (-62, 0.072, 0.03), (-36, 0.08, 0.029), (-12, 0.066, 0.027), (12, 0.074, 0.027), (36, 0.08, 0.029), (62, 0.072, 0.03), (92, 0.082, 0.03)):
        o = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); b.shard("tooth", ring(a, -0.118, 1.0), o * 0.12 + (0, 0, 1), L * 1.12, w * 1.12, 0.026, o, "body", belly=0.35)
    for a, L, w in ((-74, 0.085, 0.034), (-38, 0.105, 0.036), (0, 0.145, 0.042), (38, 0.105, 0.036), (74, 0.085, 0.034)):
        o = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); b.shard("beard", ring(a, -0.1, 0.99), o * 0.04 + (0, 0.05, -1), L * 1.1, w * 1.22, 0.034, o, "body", belly=0.3)
    b.horn("horn", [H + q for q in ((0.075, 0.02, 0.075), (0.125, 0.012, 0.1), (0.162, 0.006, 0.15), (0.168, 0.0, 0.205), (0.148, -0.008, 0.262))], [0.041, 0.037, 0.029, 0.018, 0.001], "body")
    b.horn("low", [H + q for q in ((0.095, 0.01, 0.012), (0.145, 0.0, 0.02), (0.186, -0.008, 0.052), (0.198, -0.012, 0.106))], [0.03, 0.027, 0.018, 0.001], "body")


EYE = [(-1.05, -0.62), (-0.55, 0.02), (0.1, 0.5), (0.7, 0.8), (1.08, 0.84), (1.0, 0.1), (0.6, -0.6), (0.0, -0.86), (-0.6, -0.86)]


def look(u, v):
    """A cold light: pale at its heart, blue at its rim."""
    return ramp(np.clip(np.hypot(np.asarray(u, float) - 0.05, np.asarray(v, float)), 0, 1.2), [(0, "#EAFCFF"), (0.4, LIT), (0.85, "#4FBFE0"), (1.2, "#2C86B4")])


def bergmaw(src, out):
    k = Kit(src, coat="shell"); b = Ice(k); Ice.n = 0
    add_body(b); add_limbs(b); add_ridge(b); add_head(b)
    def weigh(P, W, bi):
        w = smoothstep(px(0, 330)[1], px(0, 420)[1], P[:, 2])                        # shoulders and hips stay with the trunk
        for g in ("legL", "legR", "hindL", "hindR"):
            W[:, bi["body"]] += W[:, bi[g]] * (1 - w); W[:, bi[g]] *= w
        return W
    k.weigh = weigh
    b.build(voxel=0.0076, smooth=5, band=0.006, wband=0.05)
    lit_eyes(b, p3(0.046, 505, 262), (0.4, -0.91, 0.06), (0.029, 0.0205), EYE, look, "#5CA9C8", rim="#06080F", rimwide=1.3, glow="#8FE6F6", cut=(0.2, 0.42), bone="body")
    k.export(out)


if __name__ == "__main__":
    bergmaw(*args())
