# Chromeleon (No. 2352 of our own, grown from Kecleon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/chromeleon.py -- <the export's Chromeleon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2352-Chromeleon.jpg): Kecleon grown tall and half gone: a lean mint
# chameleon that stands bent on long hind legs, its hands hanging, a tall smooth casque where the crest was, a great
# pearl of an eye with a pinprick of a pupil on each side and a long glum mouth; its red band grown into a frill round
# the neck, a pleated collar in shifting stripes of violet, magenta and blue that falls to a point on the breast; pale
# swirls on its skin, and its back and its long curled tail fading at their edges into wisps.
# The joints: body (0, 0, 0.354), arms (+-0.067, -0.019, 0.437), tail (0, 0.066, 0.26), head (0, -0.019, 0.496), legs
# (+-0.057, 0, 0.236). The frill hangs half on the head and half on the body, since the neck between them has no bone.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, sheet, srgb, inside, unit, spline, outward, eye_look, sibling, args

def tongue(pts, w, axis, f=0.6):
    """A wisp: a smooth lick of mist, flattened across axis, that swells and thins to a point."""
    return outward(blade(pts, w, axis, f))


gl, ca = sibling("glacirune"), sibling("carillone")
Bird, ramp, steady, stroke, share = gl.Bird, gl.ramp, gl.steady, ca.stroke, ca.share
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster

MINT, MINT_LT, MINT_DK, LINE, WISP = "#AFD8B5", "#DEF4DF", "#7FAE92", "#3F5E50", "#DDEBE1"
VIOLET, PLUM, MAGENTA, BLUE, LILAC, ROSE = "#7238A6", "#4C2478", "#D048CC", "#5E8EE0", "#9C86E8", "#C4699C"
PEARL, RING, PUPIL, GREY = "#C6E0D6", "#5F7E72", "#26302E", "#8FAAA0"

EYE, ER = np.array([0.077, -0.082, 0.606]), 0.0455


def add_head(b):
    b.add("skull", ell((0, -0.05, 0.59), (0.078, 0.094, 0.066)), MINT, "head")
    b.add("snout", tube([(0, -0.08, 0.578), (0, -0.14, 0.565), (0, -0.182, 0.56)], [0.064, 0.05, 0.033]), MINT, "head")
    b.add("jaw", ell((0, -0.085, 0.545), (0.066, 0.088, 0.034), rot=(-7, 0, 0)), MINT, "head")
    b.add("jowl", ell((0, -0.03, 0.545), (0.062, 0.06, 0.045)), MINT, "head")
    # the casque: a tall smooth crown that leans back, flat from side to side
    b.add("casque", tube([(0, -0.05, 0.628), (0, -0.015, 0.662), (0, 0.014, 0.681)], [0.05, 0.049, 0.041]), MINT, "head")
    b.add("nape", tube([(0, 0.012, 0.67), (0, 0.022, 0.6), (0, 0.018, 0.53)], [0.04, 0.05, 0.046]), MINT, "head")
    b.add("turret", ell(EYE + (-0.012, 0, 0), (0.047, 0.047, 0.047)), MINT, "head", mirror=True)
    b.add("brow", tube([(0.022, -0.17, 0.588), (0.036, -0.13, 0.622), (0.062, -0.09, 0.654), (0.066, -0.04, 0.652), (0.04, -0.005, 0.668)], [0.009, 0.013, 0.013, 0.012, 0.01]), MINT, "head", mirror=True)


def add_body(b):
    b.add("neck", tube([(0, 0.018, 0.55), (0, 0.012, 0.49), (0, 0.004, 0.44)], [0.044, 0.045, 0.055]), MINT, "body")
    b.add("shoulder", ell((0.058, 0.0, 0.434), (0.036, 0.034, 0.034)), MINT, "body", mirror=True)
    b.add("chest", ell((0, 0.004, 0.418), (0.078, 0.066, 0.066)), MINT, "body")
    b.add("trunk", ell((0, 0.004, 0.345), (0.074, 0.068, 0.088)), MINT, "body")
    b.add("belly", ell((0, -0.014, 0.306), (0.068, 0.062, 0.062)), MINT, "body")
    b.add("hips", ell((0, 0.014, 0.25), (0.074, 0.062, 0.05)), MINT, "body")
    b.add("thigh", tube([(0.052, 0.008, 0.25), (0.082, -0.022, 0.2), (0.098, -0.05, 0.148)], [0.052, 0.045, 0.034]), MINT, "leg{s}", mirror=True)
    b.add("shin", tube([(0.098, -0.048, 0.152), (0.1, -0.008, 0.096), (0.099, 0.018, 0.044)], [0.034, 0.027, 0.023]), MINT, "leg{s}", mirror=True)
    b.add("foot", tube([(0.099, 0.02, 0.034), (0.103, -0.025, 0.025), (0.106, -0.058, 0.021)], [0.023, 0.025, 0.022]), MINT, "leg{s}", mirror=True)
    for i, a in enumerate((-30, 2, 34)):
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); p = np.array([0.106, -0.056, 0.019])
        b.add(f"toe{i}", tube([p, p + d * 0.03 + (0, 0, 0.004), p + d * 0.058 + (0, 0, -0.004)], [0.016, 0.0145, 0.0125]), MINT, "leg{s}", mirror=True)
        b.add(f"toeclaw{i}", outward(tube([p + d * 0.058 + (0, 0, -0.002), p + d * 0.076 + (0, 0, -0.006), p + d * 0.088 + (0, 0, -0.013)], [0.0115, 0.008, 0.002], seg=8, per=3)), MINT_DK, "leg{s}", fuse=False, mirror=True, surface="shell")
    b.add("heel", outward(tube([(0.098, 0.03, 0.026), (0.096, 0.056, 0.018), (0.095, 0.07, 0.012)], [0.017, 0.012, 0.003], seg=8, per=3)), MINT_DK, "leg{s}", fuse=False, mirror=True, surface="shell")


def add_arms(b):
    b.add("arm", tube([(0.066, 0.0, 0.436), (0.108, 0.008, 0.392), (0.139, 0.004, 0.33), (0.148, -0.034, 0.275), (0.15, -0.066, 0.238)], [0.033, 0.029, 0.026, 0.022, 0.018]), MINT, "arm{s}", mirror=True)
    b.add("palm", ell((0.15, -0.08, 0.215), (0.02, 0.022, 0.027), rot=(18, 0, 0)), MINT, "arm{s}", mirror=True)
    for i, (dx, dy, L) in enumerate(((-0.3, -0.62, 0.058), (0.02, -0.42, 0.07), (0.34, -0.2, 0.066), (-0.52, 0.1, 0.044))):
        d = unit(dx, dy, -1); p = np.array([0.15 + dx * 0.026, -0.084 + dy * 0.014, 0.198]); q = p + d * L * 0.55; e = p + d * L + (0, 0.008, -0.004)
        b.add(f"finger{i}", tube([p, q, q + (e - q) * 0.45], [0.011, 0.0112, 0.0095]), MINT, "arm{s}", mirror=True)
        b.add(f"nail{i}", outward(tube([q + (e - q) * 0.4, q + (e - q) * 0.75, e], [0.0092, 0.007, 0.002], seg=8, per=3)), MINT_DK, "arm{s}", fuse=False, mirror=True, surface="shell")


def frill(b):
    """The collar: one pleated sheet from under one side of the casque, down round the throat to a point on the breast
    and up the other side, its stripes running out from the neck; s: -1 to 1 along it, 0 the point."""
    IN = spline([(0.0, -0.034, 0.512), (0.024, -0.028, 0.514), (0.04, -0.008, 0.528), (0.046, 0.008, 0.56), (0.042, 0.022, 0.598)], n=41)
    OUT = spline([(0.0, -0.15, 0.352), (0.055, -0.147, 0.392), (0.117, -0.128, 0.432), (0.18, -0.09, 0.485), (0.225, -0.046, 0.56), (0.226, -0.01, 0.635), (0.176, 0.024, 0.705)], n=41)
    N, nv, nu = 7, 169, 12
    def at(u, v):
        s = 2 * v - 1; a = np.abs(s); g = np.sign(s); x = a * 40; i = np.minimum(x.astype(int), 39); f = (x - i)[..., None]
        p, q = IN[i] + (IN[i + 1] - IN[i]) * f, OUT[i] + (OUT[i + 1] - OUT[i]) * f
        bite = np.abs(np.sin(np.pi * N * a)) ** 0.8                                    # the edge is scooped between the ribs
        w = p + (q - p) * (u * (1 - 0.085 * bite))[..., None]
        w[..., 1] += 0.0115 * np.cos(2 * np.pi * N * a) * u ** 0.7 + 0.02 * np.sin(np.pi * u)     # pleats, and a shallow cup
        w[..., 0] *= np.where(g < 0, -1, 1)
        return w
    V, F = outward(sheet(at, nu, nv, 0.0105))
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); a = np.abs(2 * v - 1)
    cols = np.array([srgb(c) for c in (VIOLET, MAGENTA, BLUE, VIOLET, MAGENTA, LILAC, ROSE, VIOLET, BLUE, MAGENTA, VIOLET, LILAC, MAGENTA, BLUE, ROSE, VIOLET, MAGENTA, BLUE, LILAC, VIOLET, MAGENTA, BLUE)])
    n = len(cols) - 1; x = np.clip(a * n + 0.28 * np.sin(u * 7 + a * 30), 0, n); i = np.minimum(np.floor(x).astype(int), n - 1); f = x - i; f = np.clip((f - 0.3) / 0.4, 0, 1)[..., None]
    C = cols[i] * (1 - f) + cols[i + 1] * f
    k = np.clip((np.cos(2 * np.pi * N * a) - 0.86) / 0.1, 0, 1)[..., None]                     # a dark fold down every rib
    C = C * (1 - 0.6 * k) + srgb(PLUM) * 0.6 * k
    h = np.clip(0.35 - u, 0, 0.35)[..., None] / 0.35; C = C * (1 - 0.65 * h) + srgb(PLUM) * 0.65 * h
    C = C.reshape(-1, 3)
    b.add("frill", (V, F), None, "body", tint=np.vstack([C, C]), fuse=False, surface="skin")


def tail(b):
    """Low out of the hips, back and to +X, and up into a coil that faces both cameras; mint within, fading at its outer
    edge, where two wisps rise from it."""
    D = unit(0.8, 0.6, 0); Z = np.array([0, 0, 1.0]); C = np.array([0.0, 0.06, 0.0]) + D * 0.232 + Z * 0.262
    P = [np.array([0, 0.03, 0.262]), np.array([0.022, 0.07, 0.212]), np.array([0.075, 0.118, 0.158])]
    R = [0.054, 0.05, 0.045]
    for i in range(44):
        f = i / 43; th = math.radians(-112) + 2 * math.pi * 1.95 * f; r = 0.137 * (1 - f) ** 1.04 + 0.011
        P.append(C + r * (math.cos(th) * D + math.sin(th) * Z)); R.append(0.042 * (1 - f) ** 0.95 + 0.0115)
    L = spline(P, n=110); W = np.interp(np.linspace(0, 1, 110), np.linspace(0, 1, len(R)), R)
    V, F = outward(tube(L, W, seg=16, per=1))
    j = np.argmin(((V[:, None] - L[None]) ** 2).sum(2), axis=1); s = j / 109
    n = (V - L[j]) / W[j][:, None]; o = L[j] - C; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9
    e = np.clip(((n * o).sum(1) + 0.05 + 0.25 * np.sin(s * 40)) / 0.75, 0, 1) * np.clip((s - 0.1) / 0.14, 0, 1) * np.clip((0.66 - s) / 0.16, 0, 1)
    b.add("tail", (V, F), None, "tail", tint=srgb(MINT) * (1 - e[:, None]) + srgb(WISP) * e[:, None], fuse=False)
    X = np.cross(D, Z)
    def wisp(name, th, r, L, w, back=1):
        t = math.radians(th); o = math.cos(t) * D + math.sin(t) * Z; q = -math.sin(t) * D + math.cos(t) * Z; p = C + o * r
        b.add(name, tongue([p - o * L * 0.1 - q * L * 0.34 * back, p + o * L * 0.16 - q * L * 0.02 * back, p + o * L * 0.42 + q * L * 0.13 * back, p + o * L * 0.68 + q * L * 0.04 * back, p + o * L * 0.88 + q * L * 0.0 * back, p + o * L * 1.06 + q * L * 0.14 * back], [w * 0.9, w, w * 0.8, w * 0.52, w * 0.3, 0.002], X), WISP, "tail", fuse=False)
    wisp("wispA", 68, 0.135, 0.105, 0.025); wisp("wispB", -18, 0.147, 0.115, 0.024, 1); wisp("wispC", -62, 0.15, 0.07, 0.02, 1)


def wisps(b):
    """The ragged pale edge of its back, from the shoulders to the hips, and a tongue of it off each elbow."""
    for i, (z, y, L, w) in enumerate(((0.452, 0.05, 0.05, 0.021), (0.408, 0.062, 0.062, 0.024), (0.36, 0.066, 0.088, 0.026), (0.312, 0.066, 0.072, 0.024))):
        p = np.array([0.008, y - 0.012, z])
        b.add(f"back{i}", tongue([p - (0, 0.004, L * 0.35), p + (0.004, 0.014, 0), p + (0.012, 0.034, L * 0.35), p + (0.016, 0.034, L * 0.66), p + (0.014, 0.05, L)], [w * 0.7, w, w * 0.78, w * 0.42, 0.002], (0.95, -0.3, 0), f=0.62), WISP, "body", fuse=False)
def elbows(b):
    p = np.array([0.147, 0.012, 0.318])
    b.add("elbow", tongue([p - (0.002, 0.004, 0.022), p + (0.002, 0.01, 0.004), p + (0.004, 0.026, 0.026), p + (0.004, 0.03, 0.044), p + (0.003, 0.044, 0.062)], [0.012, 0.016, 0.011, 0.007, 0.002], (1, 0, 0)), WISP, "arm{s}", fuse=False, mirror=True)


def marks(b, body):
    """Pale swirls that show through the skin: short waved strokes on the belly, the flanks, the back and the thighs."""
    def ray(u, v):                                                          # u: degrees round from ahead toward +X, v: height
        t = math.radians(u); d = np.array([math.sin(t), -math.cos(t), 0]); return np.array([0, 0.004, v]) + d * 0.3, -d
    at = caster(body, ray); at_ = lambda u, v, l: at(np.asarray(u) * 700, v, l)
    S = [[(28, 0.342), (40, 0.362), (58, 0.356), (72, 0.374)], [(12, 0.296), (26, 0.318), (46, 0.31), (62, 0.328)], [(-26, 0.326), (-40, 0.346), (-58, 0.34), (-72, 0.358)],
         [(148, 0.352), (136, 0.376), (142, 0.402), (126, 0.424)], [(146, 0.282), (130, 0.302), (136, 0.324), (114, 0.34)], [(-144, 0.36), (-130, 0.382), (-138, 0.406), (-122, 0.428)],
         [(-150, 0.288), (-134, 0.308), (-138, 0.33), (-116, 0.344)]]
    for i, p in enumerate(S):
        b.add(f"swirl{i}", cutout(at_, stroke([(u / 700, v) for u, v in p], [0.004, 0.012, 0.013, 0.004], n=18), 0.0022, sunk=0.005, fine=0.013), MINT_LT, "body", fuse=False)
    def side(s, y0):
        return lambda y, z: (np.array([s * 0.4, y, z]), np.array([-s * 1.0, 0, 0]))
    for s in (1, -1):
        for j, p in enumerate(([(0.012, 0.238), (-0.004, 0.22), (-0.012, 0.198), (-0.034, 0.178)],)):
            b.add(f"thighmark{s}{j}", cutout(caster(body, side(s, 0)), stroke(p, [0.004, 0.011, 0.01, 0.004], n=12), 0.0022, sunk=0.005, fine=0.012), MINT_LT, "legR" if s > 0 else "legL", fuse=False)


def mouth(b, tree):
    """The long glum line, cast on to the muzzle from round it, its corners hooked down behind the eyes."""
    P = []
    for a in np.linspace(-1, 1, 33):
        t = a * math.radians(80); d = np.array([math.sin(t), -math.cos(t), 0]); z = 0.559 - 0.006 * math.cos(a * math.pi * 1.5) - 0.009 * max(abs(a) - 0.8, 0) / 0.2
        h = tree.ray_cast(Vector(np.array([0, -0.085, z]) + d * 0.3), Vector(-d))[0]
        P.append(np.array(h) + d * 0.0005)
    b.add("mouth", outward(tube(P, [0.0014] + [0.0036] * 31 + [0.0014], seg=6, per=1)), LINE, "head", fuse=False)
    for s in (1, -1):
        n = unit(s * 0.55, -0.7, 0.45); h = tree.ray_cast(Vector(np.array([s * 0.016, -0.185, 0.58]) + n * 0.1), Vector(-n))[0]
        b.add(f"nostril{s}", ell(np.array(h), (0.0045, 0.0065, 0.0035), sub=2), LINE, "head", fuse=False)


def look(u, v):
    r = np.sqrt(u * u + v * v); c = np.tile(srgb(PEARL), (len(u), 1))
    c[(u + 0.35) ** 2 + (v + 0.42) ** 2 > 1.35] = srgb("#F4FBF7")
    q = np.sqrt(((u + 0.12) / 0.86) ** 2 + ((v - 0.02) / 1.0) ** 2)
    c[q < 0.44] = srgb(GREY); c[q < 0.32] = srgb(PUPIL)
    c[(u + 0.02) ** 2 + (v - 0.17) ** 2 < 0.011] = srgb("#FFFFFF")
    c[r > 0.86] = srgb(RING)
    return c


def chromeleon(src, out):
    b = Bird(Kit(src, coat="scales"))
    add_head(b); add_body(b)
    body = b.skin(0.0055, 3)
    marks(b, body); mouth(b, body)
    frill(b); tail(b); wisps(b)
    parts = [dict(q) for q in b.k.parts if not q["fuse"]]
    ob = b.build(voxel=0.0055, smooth=3, band=0.006, wband=0.028)
    share(b, ob, parts, ("frill",), {"head": lambda P: np.full(len(P), 0.5), "body": lambda P: np.full(len(P), 0.5)})
    add_arms(b); elbows(b)                                                # a mesh of their own, or the hands drag a web off the thighs
    b.build(voxel=0.0055, smooth=3, band=0.006, wband=0.028, name="arms")
    n = unit(0.72, -0.68, 0.12); E = []
    for s in (1, -1):
        m = np.array([s, 1, 1]); E.append((steady(b.k, (EYE + (-0.012, 0, 0) + n * 0.047) * m, n * m, reach=0.0024), n * m))
    def lay(state):
        f = eye_look(state, look, srgb(MINT), srgb(LINE), line=0.115)
        def g(u, v):
            c = f(u, v)
            if state in ("Open", "Fierce"):
                c[np.sqrt(u * u + v * v) > 0.86] = srgb(RING)
            return c
        for s, (p, d) in zip((1, -1), E):
            b.k.decal(p, d, (ER, ER), g if s > 0 else (lambda u, v, g=g: g(-u, v)), eps=0.005, rings=40, segs=112)
    b.k.eye_states(lay)
    b.k.export(out)


if __name__ == "__main__":
    chromeleon(*args())
