# Brawlhood (No. 2560 of our own, grown from Scrafty) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/brawlhood.py -- <the export's Brawlhood.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2560-Brawlhood.jpg; it has no sheet, so its back is ours): Scrafty
# grown into a boss: a broad lizard's head, burnt orange over a grey jaw, a heavy brow, half shut eyes and one fang; its
# red crest grown into a great pompadour rolled forward over the brow; its shed skin a long pale coat, the collar turned
# up, the sleeves rolled to the elbow, open on a grey chest and on its trousers and flaring to the ankles; one scaled arm
# hanging, the other hand in its pocket (+X); clawed feet, and a thick tail that comes out under the hem to +X.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
grid = sibling("hexmagistra").grid
rope = sibling("lodestarch").tress
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
ease = sibling("aurelias").ease
dr = sibling("dryadeon")
seen, stroke = dr.seen, dr.stroke

ORANGE, LIT, BURNT = "#A84D19", "#C26326", "#78330E"
GREY, GREYLT, GREYDK = "#62625C", "#7A7A72", "#3F3F3C"
COAT, COATLT, COATDK, LINING = "#CBB47A", "#E2D09A", "#8F7446", "#745C38"
CREASE = "#A88E5A"
HAIR = ("#54121F", "#8E2234", "#B83B4C")
CLAW, INK, WHITE, FANG = "#33262A", "#241513", "#F3ECD6", "#F4ECD2"

HEADC = np.array([0.0, -0.062, 0.566])


# ==== the body in the coat ===================================================================================================
def add_body(b):
    k = b.k
    b.add("skull", ell(HEADC, (0.083, 0.082, 0.052)), ORANGE, "head")
    b.add("snout", ell((0, -0.13, 0.553), (0.069, 0.064, 0.034)), ORANGE, "head")
    b.add("socket", ell((0.05, -0.115, 0.582), (0.033, 0.032, 0.026)), ORANGE, "head", mirror=True)
    b.add("jaw", ell((0, -0.112, 0.522), (0.075, 0.082, 0.028)), GREY, "head")
    b.add("jowl", ell((0.056, -0.055, 0.532), (0.032, 0.05, 0.036)), GREY, "head", mirror=True)
    b.add("neck", tube([(0, 0.012, 0.42), (0, -0.012, 0.48), (0, -0.045, 0.53)], [0.078, 0.064, 0.062]), GREY, "head")
    b.add("chest", ell((0, -0.004, 0.41), (0.105, 0.084, 0.085)), GREY, "body")
    b.add("pec", ell((0.036, -0.052, 0.43), (0.042, 0.032, 0.04)), GREY, "body", mirror=True)
    b.add("waist", ell((0, 0.0, 0.27), (0.108, 0.088, 0.1)), GREY, "body")
    # the trousers of skin, bagged over the ankles, and the clawed feet
    b.add("thigh", tube([(0.055, -0.005, 0.225), (0.083, -0.018, 0.155), (0.098, -0.02, 0.1)], [0.074, 0.069, 0.06]), ORANGE, "leg{s}", mirror=True)
    for i, (z, r, t) in enumerate(((0.108, 0.057, 0.017), (0.081, 0.061, 0.0165), (0.056, 0.057, 0.0155))):
        a = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        b.add(f"bag{i}", ell((0.1, -0.021, z), (r, r, t * 1.25), rot=(4 - 5 * i, 6 * (i % 2) - 3, 0)), ORANGE, "leg{s}", mirror=True)
    b.add("foot", tube([(0.105, -0.02, 0.036), (0.11, -0.07, 0.031), (0.114, -0.098, 0.024)], [0.036, 0.034, 0.024]), ORANGE, "leg{s}", mirror=True)
    for i, a in enumerate((-30, 0, 30)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); c = np.array([0.112, -0.078, 0.022])
        b.add(f"toe{i}", tube([c, c + d * 0.036], [0.021, 0.0175]), ORANGE, "leg{s}", mirror=True)
        p = c + d * 0.047; s = np.array([-d[1], d[0], 0])
        b.add(f"claw{i}", outward(tube([p - d * 0.006 + (0, 0, 0.002), p + d * 0.014 + (0, 0, 0.004), p + d * 0.035 - (0, 0, 0.018)], [0.0125, 0.0105, 0.0015], seg=10, per=3)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")
    # grey inside the legs and up behind the head; the jaw's edge
    k.paint(lambda P: inside(np.abs(P[:, 0]) - (0.066 + 0.018 * np.sin(55 * P[:, 2])), 0.004) * inside(0.05 - P[:, 2]) * inside(P[:, 2] - 0.33), GREY, on=["thigh", "bag", "waist"])
    k.paint(lambda P: inside(0.03 - P[:, 1] + 0.012 * np.sin(60 * P[:, 0]), 0.004) * inside(0.05 - P[:, 2]), GREY, on=["thigh", "bag", "skull"])
    lip = lambda P: 0.5385 + 0.010 * smoothstep(0.02, 0.075, np.abs(P[:, 0])) + 0.10 * np.clip(P[:, 1] + 0.1, 0, 0.06)
    k.paint(lambda P: inside(lip(P) - P[:, 2], 0.0022) * (P[:, 2] > 0.48), ORANGE, on=["skull", "snout", "jaw", "jowl", "socket"])
    k.paint(lambda P: inside(P[:, 2] - lip(P), 0.0022) * (P[:, 2] > 0.48) * (P[:, 1] < 0.03), GREY, on=["skull", "snout", "jaw", "jowl", "socket"])


def add_face(b, tree):
    at = seen(tree, (0, -0.15, 0.55), (0, -1, 0.06))
    put = lambda n, o, c, l=0.0025: b.add(n, cutout(at, o, l, sunk=0.007, fine=0.01), c, "head", fuse=False, surface="skin")
    # a mouth that lifts at its +X corner
    put("mouth", stroke([(-0.071, -0.0015), (-0.045, -0.0125), (0, -0.0125), (0.04, -0.012), (0.072, 0.004)], 0.0042), INK)
    for s in (1, -1):
        put(f"nostril{s}", [(s * u, v) for u, v in ((0.017, 0.013), (0.023, 0.019), (0.031, 0.0165), (0.026, 0.0115))][::s], INK, 0.0035)
    p = at(np.array([0.031]), np.array([-0.012]), np.array([0.002]))[0]
    b.add("fang", hull([p + (x, y, z) for x, y, z in ((-0.0085, 0.006, -0.004), (0.0085, 0.006, -0.004), (-0.0085, -0.004, -0.004), (0.0085, -0.004, -0.004), (0.001, 0.0, 0.021))]), FANG, "head", fuse=False, surface="shell")
    # the brows: thick folds that fall to the nose; a crease under each eye
    for s, a in ((1, "R"), (-1, "L")):
        m = lambda L: [np.array(q) * (s, 1, 1) for q in L]
        L = m([(0.016, -0.162, 0.586), (0.036, -0.158, 0.599), (0.06, -0.142, 0.6125), (0.083, -0.112, 0.613), (0.09, -0.085, 0.602)])
        V, F = tube(L, [0.0095, 0.0125, 0.0125, 0.0105, 0.004], seg=10, per=4)
        b.add("brow" + a, outward((V, F)), None, "head", tint=ramp((V[:, 2] - 0.585) / 0.035, [(0, BURNT), (0.45, ORANGE), (1, LIT)]), fuse=False, surface="skin")
        # scales behind the cheek
        side = seen(tree, (s * 0.09, -0.04, 0.565), (s, -0.25, 0.1))
        for i, (u, v) in enumerate(((0.004, 0.01), (0.018, 0.002), (0.004, -0.008), (0.019, 0.019), (0.031, 0.01))):
            r = 0.0068; O = [(s * (u + r * math.cos(t)), v + r * 0.9 * math.sin(t)) for t in np.linspace(math.pi * 0.95, math.pi * 2.05, 9)] + [(s * (u + r * 0.62 * math.cos(t)), v + r * 0.5 * math.sin(t)) for t in np.linspace(math.pi * 2.05, math.pi * 0.95, 9)]
            b.add(f"scale{a}{i}", cutout(side, O[::s], 0.0022, sunk=0.006, fine=0.01), BURNT, "head", fuse=False, surface="skin")


# ==== the pompadour ==========================================================================================================
def add_hair(b):
    """The crest: combed up from the nape, rolled forward into one great swell over the brow, its ends flicked up and back."""
    F0 = (1, 0, 0); A = np.array([0, 0.03, 0.592])
    big = lambda P: [A + (np.array(p) - A) * ((1.15, 1.12, 1.08) if p[2] > 0.6 else (1.06, 1, 1)) for p in P]
    r = lambda n, P, w, f=0.8, s=11, seed=0.0, tw=0.35, m=40: rope(b, n, big(P), np.array(w) * 1.1, "head", F0, f=f, strands=s, twist=tw, n=m, na=42, tones=HAIR, seed=seed)
    r("swell", [(0.0, 0.03, 0.55), (0.0, 0.022, 0.605), (0.004, -0.03, 0.636), (0.0, -0.095, 0.656), (-0.004, -0.158, 0.671), (-0.004, -0.205, 0.67), (-0.004, -0.23, 0.668)], [0.03, 0.05, 0.05, 0.058, 0.066, 0.05, 0.006], f=1.22, s=13)
    r("sideR", [(0.045, 0.022, 0.56), (0.06, 0.01, 0.605), (0.062, -0.04, 0.627), (0.056, -0.1, 0.643), (0.046, -0.16, 0.655), (0.034, -0.205, 0.672), (0.026, -0.218, 0.702)], [0.018, 0.03, 0.031, 0.034, 0.033, 0.021, 0.002], f=0.9, s=7, seed=1)
    r("sideL", [(-0.045, 0.022, 0.56), (-0.06, 0.01, 0.605), (-0.062, -0.04, 0.627), (-0.056, -0.1, 0.643), (-0.05, -0.16, 0.652), (-0.043, -0.21, 0.664), (-0.046, -0.232, 0.697)], [0.018, 0.03, 0.031, 0.034, 0.034, 0.023, 0.002], f=0.9, s=7, seed=2)
    # the roll's top, thrown up and back into a hook
    r("hook", [(0.0, -0.2, 0.665), (0.004, -0.205, 0.703), (0.008, -0.172, 0.733), (0.012, -0.125, 0.733), (0.018, -0.088, 0.717), (0.022, -0.068, 0.73)], [0.03, 0.04, 0.036, 0.026, 0.014, 0.0015], f=1.25, s=9, seed=3)
    r("hook2", [(-0.03, -0.18, 0.69), (-0.034, -0.17, 0.722), (-0.036, -0.13, 0.744), (-0.036, -0.09, 0.755)], [0.022, 0.024, 0.016, 0.0015], f=0.9, s=6, seed=4, m=24)
    r("back", [(0.018, -0.03, 0.655), (0.022, 0.01, 0.668), (0.026, 0.045, 0.665), (0.03, 0.075, 0.675)], [0.024, 0.023, 0.014, 0.0015], f=0.8, s=6, seed=5, m=24)
    r("curl", [(-0.03, -0.2, 0.65), (-0.046, -0.226, 0.643), (-0.06, -0.232, 0.628), (-0.067, -0.222, 0.61)], [0.014, 0.0115, 0.0085, 0.0015], f=0.8, s=5, seed=6, m=20)
    for i, (x, dx) in enumerate(((0.0, 0.0), (0.034, 0.022), (-0.034, -0.022))):
        r(f"nape{i}", [(x, 0.03, 0.59), (x * 1.2, 0.045, 0.555), (x * 1.2 + dx * 0.3, 0.052, 0.532), (x * 1.2 + dx * 0.5, 0.062, 0.52)], [0.028, 0.026, 0.015, 0.0015], f=0.7, s=6, seed=7 + i, m=22)


# ==== the coat ===============================================================================================================
Z = [0.05, 0.09, 0.15, 0.22, 0.29, 0.35, 0.42, 0.47, 0.495, 0.512]
RX = [0.262, 0.232, 0.19, 0.157, 0.139, 0.139, 0.147, 0.135, 0.107, 0.08]
RY = [0.2, 0.182, 0.155, 0.134, 0.118, 0.115, 0.113, 0.104, 0.086, 0.07]


def coat_at(a, z, lift=0.0):
    """A place on the coat: a in degrees from the front toward +X. Its folds deepen as it falls."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); q = np.radians(a); d = np.clip((0.36 - z) / 0.31, 0, 1)
    f = 0.055 * d ** 1.2 * np.cos(8 * q + 0.6 * np.sin(2 * q) + 0.9) + 0.02 * d * np.cos(13 * q + 2) + 0.012 * (1 - d) * np.sin(6 * q + 30 * z)
    x, y = np.interp(z, Z, RX) * (1 + f) + lift, np.interp(z, Z, RY) * (1 + f) + lift
    return np.stack([x * np.sin(q), 0.004 - y * np.cos(q), z], -1)


def tones(G, lo=0.0, extra=0.0):
    """The cloth's colour a place: light where it turns up and to the front, dark in the folds."""
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    c = G - np.array([0, 0.004, 0]); s = np.sign((n[..., 0] * c[..., 0] + n[..., 1] * c[..., 1]).mean()) or 1.0; r = np.hypot(G[..., 0], (G[..., 1] - 0.004) * 1.25)
    k = np.ones(9) / 9; m = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 4, mode="edge"), k, "valid"), 0, r); fold = np.clip((r - m) / 0.0045, -1, 1)
    t = 0.56 + 0.3 * fold + 0.22 * s * n[..., 2] + extra
    return ramp(np.clip(t, lo, 1).ravel(), [(0, COATDK), (0.45, COAT), (0.75, COAT), (1, COATLT)]).reshape(*G.shape)


def add_coat(b):
    # one sheet from the opening's +X edge round the back to its -X edge; the opening closes at the waist
    nu, nv = 108, 34; z = np.linspace(0.512, 0.052, nv); t = np.linspace(0, 1, nu)
    gap = np.interp(z, [0.05, 0.12, 0.2, 0.275, 0.3, 0.36, 0.4, 0.45, 0.512], [58, 50, 38, 10, 1, 1, 12, 27, 48]); mid = np.interp(z, [0.05, 0.3, 0.4, 0.5], [-4, -9, -6, 0])
    G = np.zeros((nu, nv, 3))
    for j in range(nv):
        a = mid[j] + gap[j] + (360 - 2 * gap[j]) * t; hem = 0.018 * np.clip((0.16 - z[j]) / 0.11, 0, 1)
        G[:, j] = coat_at(a, z[j]); G[:, j, 2] += hem * (0.8 * np.cos(np.radians(8 * a)) + 0.9 * np.exp(-((a - 140) / 28) ** 2))
    b.add_cloth("coat", G)
    # the two fronts' turned edges: a roll of cloth down each
    for s, i in ((1, 0), (-1, -1)):
        P = G[i, 2:]; b.add("edge" + str(s), outward(tube(P[::3], [0.0062] * len(P[::3]), seg=8, per=3)), COATLT, "body", fuse=False, surface="cloth")
    P = G[:, -1]; b.add("hem", outward(tube(P[::3], [0.0065] * len(P[::3]), seg=8, per=2)), COAT, "body", fuse=False, surface="cloth")
    # the skin gathered below the belt, hanging before the thighs
    nu, nv = 40, 16; G = np.zeros((nu, nv, 3)); t = np.linspace(-1, 1, nu)
    for j, v in enumerate(np.linspace(0, 1, nv)):
        low = 0.302 - v * (0.125 - 0.075 * np.abs(t + 0.15) ** 1.6); g = coat_at(-6 + 46 * t, low, -0.006)
        g[:, 1] -= 0.012 * v + 0.006 * np.cos(9 * t + 5 * v) * v; G[:, j] = g
    b.add_cloth("drape", G)
    for i, (x0, x1, z0, dz) in enumerate(((-42, 40, 0.297, -0.028), (-38, 44, 0.272, -0.035))):
        a = np.linspace(x0, x1, 14); u = np.linspace(-1, 1, 14); P = coat_at(a, z0 + dz * (1 - u * u) + 0.012 * u, 0.007)
        b.add(f"belt{i}", outward(tube(P, 0.0125 - 0.005 * np.abs(u) ** 3, seg=10, per=2)), (COATLT, COAT)[i], "body", fuse=False, surface="cloth")
    # the collar: turned up, high behind and at +X, its points falling open before the chest
    nu, nv = 56, 12; a = np.linspace(38, 322, nu); H = np.interp(a, [38, 62, 100, 180, 250, 300, 322], [0.052, 0.075, 0.108, 0.112, 0.092, 0.062, 0.045]); G = np.zeros((nu, nv, 3)); q = np.radians(a)
    for j, v in enumerate(np.linspace(0, 1, nv)):
        r = 0.082 + 0.034 * v ** 1.3 + 0.012 * np.exp(-((v - 1) / 0.2) ** 2); fr = np.clip(np.cos(q), 0, 1)
        G[:, j] = np.stack([r * 1.12 * np.sin(q) * (1 + 0.1 * fr), 0.006 - r * np.cos(q) * (1.0 + 0.32 * v * fr), 0.488 + H * v + 0.005 * np.sin(5 * q)], -1)
    b.add_cloth("collar", G, lining=COATDK)
    b.add("collarrim", outward(tube(G[::3, -1], [0.0058] * len(G[::3]), seg=8, per=2)), COATLT, "body", fuse=False, surface="cloth")
    # the lapels
    for s in (1, -1):
        O = [(36, 0.502), (66 if s > 0 else 60, 0.492), (58 if s > 0 else 52, 0.455), (44, 0.442), (47, 0.425), (4, 0.37), (12, 0.405), (24, 0.45)]
        c = lambda u, v, l: np.array([coat_at(q, w, h)[()] for q, w, h in zip(np.ravel(u) * 400, np.ravel(v), np.ravel(l))])
        b.add(f"lapel{s}", cutout(c, [((s * q - 5) / 400, w) for q, w in O], 0.0135, sunk=0.016, fine=0.018), COATLT if s > 0 else COAT, "body", fuse=False, surface="cloth")
    # the creases: dark tapering folds drawn on the cloth, from the closing, the shoulders and the belt down into the hem
    c = lambda u, v, l: np.array([coat_at(q, w, h)[()] for q, w, h in zip(np.ravel(u) * 400, np.ravel(v), np.ravel(l))])
    for i, (P, w) in enumerate(((((2, 0.362), (22, 0.372), (48, 0.395)), 1.0), (((3, 0.345), (26, 0.345), (55, 0.36)), 0.9), (((4, 0.33), (24, 0.318), (46, 0.315)), 0.8), (((-20, 0.362), (-34, 0.375), (-52, 0.4)), 0.9), (((-20, 0.34), (-36, 0.34), (-56, 0.352)), 0.8),
                              (((70, 0.24), (74, 0.17), (66, 0.09)), 1.3), (((92, 0.27), (98, 0.18), (92, 0.1)), 1.3), (((56, 0.17), (52, 0.12), (57, 0.08)), 1.0), (((120, 0.3), (126, 0.2), (118, 0.11)), 1.3), (((-75, 0.26), (-80, 0.17), (-72, 0.09)), 1.3), (((-104, 0.3), (-108, 0.2), (-100, 0.1)), 1.3), (((-55, 0.18), (-58, 0.13), (-53, 0.09)), 1.0),
                              (((180, 0.33), (181, 0.2), (180, 0.075)), 1.2), (((152, 0.27), (156, 0.18), (150, 0.1)), 1.3), (((-150, 0.29), (-155, 0.18), (-149, 0.09)), 1.3), (((-128, 0.24), (-131, 0.15), (-126, 0.08)), 1.2), (((172, 0.47), (150, 0.44), (128, 0.4)), 1.1), (((-174, 0.45), (-152, 0.415), (-130, 0.375)), 1.1), (((168, 0.4), (146, 0.36), (126, 0.33)), 1.0), (((-166, 0.37), (-146, 0.34), (-126, 0.32)), 1.0))):
        b.add(f"crease{i}", cutout(c, [(q / 400, z_) for q, z_ in np.array(stroke([(q / 40, z_ * 10) for q, z_ in P], 0.066 * w)) * (40, 0.1)], 0.0072, sunk=0.004, fine=0.02), CREASE, "body", fuse=False, surface="cloth")
    # the pocket's mouth
    P = coat_at(np.linspace(36, 74, 9), np.linspace(0.292, 0.262, 9), 0.006); b.add("pocket", outward(tube(P, [0.0045] + [0.0075] * 7 + [0.0045], seg=8, per=2)), COATDK, "body", fuse=False, surface="cloth")


def lit_tube(b, name, pts, radii, bone, cols, seg=16, per=5, wave=0.0, surface="cloth"):
    L = spline(pts, per=per); m = len(L); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(radii)), radii); g = np.cos(np.arange(m) * 1.55) * wave
    V, F = tube(L, r * (1 + g), seg=seg, per=1); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); n = V - L[j]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    t = 0.5 + 0.4 * (n @ unit(0.2, -0.45, 0.85)) + (1.4 * g[j] if wave else 0)
    b.add(name, outward((V, F)), None, bone, tint=ramp(np.clip(t, 0, 1), cols), fuse=False, surface=surface)


def add_arms(b):
    CT = [(0, COATDK), (0.45, COAT), (0.75, COAT), (1, COATLT)]
    ARMS = {"R": [(0.112, 0.004, 0.462), (0.165, 0.016, 0.415), (0.205, 0.016, 0.352), (0.188, -0.045, 0.312), (0.138, -0.102, 0.288)],
            "L": [(-0.112, 0.004, 0.462), (-0.162, 0.008, 0.415), (-0.19, 0.002, 0.355), (-0.198, -0.028, 0.295), (-0.193, -0.055, 0.243)]}
    for a, P in ARMS.items():
        s = 1 if a == "R" else -1; bone = "arm" + a; P = [np.array(p) for p in P]
        lit_tube(b, "sleeve" + a, [P[0] - (0.03 * s, 0, -0.004), P[0], P[1], P[2] * 0.7 + P[1] * 0.3], [0.05, 0.066, 0.065, 0.063], bone, CT, seg=22, per=6, wave=0.045)
        d = unit(*(P[2] - P[1])); c = P[2] * 0.72 + P[1] * 0.28
        for i, (o, r, w) in enumerate(((-0.004, 0.064, 0.017), (0.017, 0.062, 0.016))):
            x = unit(*np.cross(d, (0.3, 1, 0.2))); y = np.cross(d, x); q = np.linspace(0, 2 * math.pi, 18, endpoint=False)
            from sculptkit import loop
            V, F = loop([c + d * (o + 0.006 * math.cos(2 * t + i)) + (x * math.cos(t) + y * math.sin(t)) * r * 0.8 for t in q], w, seg=10, per=2)
            b.add(f"cuff{a}{i}", (V, F), None, bone, tint=ramp(np.clip(0.5 + (V - c) @ unit(0.2, -0.5, 0.85) / 0.13, 0, 1), CT), fuse=False, surface="cloth")
        # the forearm: orange before, grey scale behind and outside
        Q = [P[2] * 0.85 + P[1] * 0.15, (P[2] + P[3]) / 2 + (0.006 * s, 0.006, 0), P[3], P[4]]; L = spline(Q, per=6); m = len(L); r = np.interp(np.linspace(0, 1, m), [0, 0.35, 0.75, 1], [0.045, 0.047, 0.036, 0.029])
        V, F = tube(L, r, seg=18, per=1); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); n = V - L[j]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        out_ = unit(s * 0.9, 0.5, -0.1) if s > 0 else unit(s * 0.35, 0.9, 0.0); w = smoothstep(-0.03, 0.03, n @ out_ - 0.22 + 0.12 * np.sin(j * 1.1))[:, None]; up = np.clip(0.5 + 0.5 * (n @ unit(0.2, -0.5, 0.8)), 0, 1)
        b.add("fore" + a, outward((V, F)), None, bone, tint=ramp(up, [(0, BURNT), (0.5, ORANGE), (1, LIT)]) * (1 - w) + ramp(up, [(0, GREYDK), (0.5, GREY), (1, GREYLT)]) * w, fuse=False, surface="scales")
        rs = np.random.RandomState(3)
        for i in range(12):
            u = 0.2 + 0.62 * (i // 3) / 3.4; g = (i % 3 - 1) * 0.75 + (0.35 if (i // 3) % 2 else 0); jj = int(u * (m - 1)); T = unit(*(L[jj + 1] - L[jj])); e = unit(*(out_ - T * (out_ @ T))); f = np.cross(T, e)
            nr = e * math.cos(g) + f * math.sin(g); sd = np.cross(T, nr); c0 = L[jj] + nr * r[jj]; h = 0.0145
            b.add(f"scute{a}{i}", hull([c0 + T * h * p + sd * h * q + nr * z for p, q, z in ((-0.9, -0.5, -0.003), (-0.9, 0.5, -0.003), (0.2, 0.8, -0.003), (0.2, -0.8, -0.003), (1.05, 0, -0.002), (-0.6, -0.35, 0.0055), (-0.6, 0.35, 0.0055), (0.25, 0.5, 0.0065), (0.25, -0.5, 0.0065), (0.75, 0, 0.006))]), (GREYLT, GREY)[i % 2], bone, fuse=False, surface="scales")
        # the hands
        if s < 0:
            h = np.array([-0.192, -0.066, 0.218]); D = [(-0.022, -0.012, 0.1), (-0.006, -0.026, 0.0), (0.012, -0.02, -0.05)]
            b.add("palmL", outward(ell(h, (0.03, 0.028, 0.034), sub=3)), ORANGE, bone, fuse=False, surface="skin")
            for i, (dx, dy, _) in enumerate(D):
                p = h + (dx, dy, -0.012); lit_tube(b, f"fingerL{i}", [p, p + (dx * 0.3, dy * 0.35 - 0.004, -0.026), p + (dx * 0.25, dy * 0.2, -0.05)], [0.0145, 0.0145, 0.0115], bone, [(0, GREY), (0.35, ORANGE), (1, LIT)], seg=10, surface="skin")
                e = p + (dx * 0.25, dy * 0.2, -0.05); b.add(f"nailL{i}", outward(tube([e + (0, -0.002, 0.004), e + (0.003, -0.008, -0.014), e + (0.012, -0.004, -0.032)], [0.0098, 0.008, 0.0012], seg=9, per=3)), CLAW, bone, fuse=False, surface="shell")
            p = h + (0.024, -0.012, 0.008); lit_tube(b, "thumbL", [p, p + (0.016, -0.014, -0.014), p + (0.018, -0.018, -0.034)], [0.0135, 0.013, 0.0105], bone, [(0, GREY), (0.35, ORANGE), (1, LIT)], seg=10, surface="skin")
            e = p + (0.018, -0.018, -0.034); b.add("nailLt", outward(tube([e + (0, 0, 0.004), e + (0.003, -0.006, -0.012), e + (-0.003, -0.006, -0.028)], [0.009, 0.0075, 0.0012], seg=9, per=3)), CLAW, bone, fuse=False, surface="shell")
        else:
            h = np.array([0.122, -0.118, 0.281])                              # sunk in the pocket to its knuckles, the thumb hooked outside
            b.add("palmR", outward(ell(h, (0.033, 0.024, 0.029), rot=(0, 30, 0), sub=3)), ORANGE, bone, fuse=False, surface="skin")
            p = h + (-0.016, -0.016, 0.016); lit_tube(b, "thumbR", [p, p + (-0.024, -0.008, 0.004), p + (-0.043, -0.004, -0.004)], [0.0145, 0.0135, 0.0105], bone, [(0, GREY), (0.35, ORANGE), (1, LIT)], seg=10, surface="skin")
            e = p + (-0.043, -0.004, -0.004); b.add("nailRt", outward(tube([e + (0.004, 0, 0), e + (-0.013, -0.003, -0.003), e + (-0.028, 0.0, -0.014)], [0.0095, 0.008, 0.0012], seg=9, per=3)), CLAW, bone, fuse=False, surface="shell")


def add_tail(b):
    L = spline([(0.03, 0.06, 0.14), (0.085, 0.15, 0.075), (0.15, 0.215, 0.05), (0.225, 0.232, 0.055), (0.27, 0.205, 0.1), (0.272, 0.185, 0.155), (0.25, 0.18, 0.187)], per=6); m = len(L); r = np.interp(np.linspace(0, 1, m), [0, 0.3, 0.55, 0.75, 0.9, 1], [0.062, 0.055, 0.043, 0.033, 0.018, 0.0015])
    L[:, 2] = np.maximum(L[:, 2], r + 0.001)
    V, F = tube(L, r, seg=18, per=1); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    O = np.cross(np.cross(T, (0.25, 0.35, 1.0)), T); O /= np.linalg.norm(O, axis=1, keepdims=True)                       # its back, out of the curl
    n = V - L[j]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q = (n * O[j]).sum(1); w = smoothstep(-0.25, -0.1, q)[:, None]; up = np.clip(0.5 + 0.5 * n[:, 2], 0, 1)
    b.add("tail", outward((V, F)), None, "tail", tint=ramp(up, [(0, GREYDK), (0.5, GREY), (1, GREYLT)]) * (1 - w) + ramp(up, [(0, BURNT), (0.5, ORANGE), (1, LIT)]) * w, fuse=False, surface="scales")
    for i, u in enumerate(np.linspace(0.42, 0.9, 7)):
        jj = int(u * (m - 1)); c = L[jj] + O[jj] * r[jj] * 0.9; s = np.cross(T[jj], O[jj]); h = 0.024 * (1.15 - 0.6 * u)
        b.add(f"spine{i}", hull([c + T[jj] * h * 0.8 * p + s * h * 0.36 * q for p in (-1, 1) for q in (-1, 1)] + [c + O[jj] * h * 0.95 + T[jj] * h * 0.5]), GREYDK, "tail", fuse=False, surface="shell")


ALMOND = [(-1.0, -0.45), (-0.5, 0.0), (0.0, 0.36), (0.5, 0.66), (0.95, 0.72), (1.02, 0.15), (0.7, -0.48), (0.1, -0.8), (-0.55, -0.78)]


def look(u, v):
    C = np.tile(srgb(WHITE), (len(u), 1)); C[np.hypot((u + 0.12) / 0.27, (v - 0.0) / 0.5) < 1] = srgb(INK)
    return C


class Coated(Bird):
    def add_cloth(self, name, G, lining=LINING, thick=0.0115):
        grid(self, name, G, tones(G), lining, "body", thick=thick)


def brawlhood(src, out):
    k = Kit(src, coat="scales"); b = Coated(k)
    add_body(b)
    al = k.parts[:]; k.parts = [p for p in al if p["bone"] == "head"]; head = b.skin(0.006, 3); k.parts = al
    add_face(b, head); add_hair(b); add_coat(b); add_arms(b); add_tail(b)
    b.build(voxel=0.0068, smooth=3, band=0.005, wband=0.04)
    ease(k.ob, {"arm": 0.6, "tail": 0.45, "leg": 0.6})
    n = unit(0.42, -0.9, 0.1); p = np.array([0.0515, -0.148, 0.586])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0245, 0.0175), ALMOND, look, ORANGE, INK, rimwide=1.2, shut=1.0, line=0.24, rings=15, segs=60, cut=True))
    k.export(out)


if __name__ == "__main__":
    brawlhood(*args())
