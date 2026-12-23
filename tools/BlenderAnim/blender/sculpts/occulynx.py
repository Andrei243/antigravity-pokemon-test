# Occulynx (No. 2678 of our own, grown from Meowstic) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/occulynx.py -- <the export's Occulynx.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2678-Occulynx.jpg): a tall white cat standing on its hind legs, its ears
# grown into a hood it holds shut with both paws; one ear hangs open at its -X side like a long blade, its dark lining set
# with four glowing eyes, the ears' navy ends hang under its paws; a third lit eye on its brow over two slanted ones; a navy
# saddle with three lit flames on each flank; four long thin tails that rise behind it to +X, each with a navy brush and a
# lit mark. The drawing's white cat marked navy is the FEMALE (occulynxf.py); the male, whom this script builds, is the same
# cat in navy marked white, as Meowstic's male is: COATS has the two. Measures are shares of its height (Bird's scale is the export's height).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, blade, srgb, inside, smoothstep, unit, spline, on_ell, args, outward, sibling, Kit

gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
ph = sibling("pharaurum"); eyes5, cast_on = ph.eyes5, ph.cast_on
grid = sibling("hexmagistra").grid
tinted = sibling("raitenko").tinted
reweigh = sibling("nimbolga").reweigh
lick = sibling("kirinine").lick
sm = sibling("somnarna"); stroke, oval = sm.stroke, sm.oval

SIZE = 0.508
WHITE, SHADE, CLOTH, CLOTHSH = "#D3DAEB", "#A6AECC", "#DADFEE", "#98A1C4"
NAVY, NAVYLT, LINE = "#2E3C66", "#42558A", "#1C2546"
LINING, LINING2, LINING3 = "#1F2A58", "#3A4690", "#56509E"
CYAN, BLUE, PALE, GREY = "#62F2F6", "#2E80BC", "#C4FFFF", "#7D8CB2"
PAWS, PALM, LIPS, LIDS, FLAME = WHITE, SHADE, LINE, LINE, CYAN          # hands and feet, the nose and mouth, a shut eye's line, the lit flames
ENDS = (CLOTHSH, NAVYLT, NAVY, LINE)                                    # down the ears' ends
# What each look calls by those names: the coat is WHITE and CLOTH, its marks NAVY, whatever colour they are
NAMES = ("WHITE", "SHADE", "CLOTH", "CLOTHSH", "NAVY", "NAVYLT", "LINE", "LINING", "LINING2", "LINING3", "GREY", "PAWS", "PALM", "LIPS", "LIDS", "FLAME", "ENDS")
COATS = {"female": tuple(globals()[n] for n in NAMES),
         "male": ("#2B3B7A", "#1B2756", "#2E4184", "#1A2552", "#D3DAEB", "#AEB9D6", "#0E1430", "#121938", "#1C2558", "#2C2C6A", "#1D2A5C", "#D3DAEB", "#A6AECC", "#C2CCE4", "#C2CCE4", "#1FA6D6",
                  ("#1A2552", "#AEB9D6", "#D3DAEB", "#C2CCE4"))}

HC, HR = np.array([0, -0.058, 0.862]), np.array([0.09, 0.082, 0.086])


# ==== the body ==================================================================================================================
def add_body(b):
    b.add("chest", ell((0, -0.004, 0.61), (0.082, 0.074, 0.105)), WHITE, "body")
    b.add("waist", tube([(0, 0.0, 0.62), (0, 0.016, 0.53), (0, 0.03, 0.44)], [0.07, 0.064, 0.072]), WHITE, "body")
    b.add("hips", ell((0, 0.034, 0.405), (0.092, 0.078, 0.075)), WHITE, "body")
    b.add("neck", tube([(0, -0.012, 0.68), (0, -0.03, 0.75), (0, -0.045, 0.82)], [0.058, 0.05, 0.05]), WHITE, "head")
    # a cat's hind legs: a full thigh, the hock behind, a slim shank, a round paw
    b.add("thigh", tube([(0.062, 0.03, 0.41), (0.083, 0.008, 0.33), (0.092, 0.012, 0.25)], [0.08, 0.072, 0.047]), WHITE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.09, 0.012, 0.26), (0.095, 0.045, 0.185), (0.097, 0.034, 0.11), (0.098, 0.022, 0.042)], [0.046, 0.034, 0.031, 0.032]), WHITE, "leg{s}", mirror=True)
    b.add("paw", ell((0.099, 0.0, 0.025), (0.036, 0.047, 0.025)), PAWS, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.021, 0.0, 0.021)):
        b.add(f"toe{i}", ell((0.099 + dx, -0.036 + 12 * dx * dx, 0.019), (0.0135, 0.019, 0.018), sub=3), PAWS, "leg{s}", mirror=True)
    # the navy saddle: from under the hood down the back to the tails, its edge running out in flames down the flank
    def saddle(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        t = np.clip((z - 0.36) / 0.24, 0, 1); q = ((0.62 - z) * 13) % 1
        edge = 0.044 - 0.05 * t - 0.03 * (1 - np.abs(2 * q - 1)) ** 1.4 * (z < 0.57)
        low = 0.36 + 0.045 * np.abs(((P[:, 0] * 17 + 0.5) % 1) * 2 - 1) + 0.25 * np.clip(x - 0.05, 0, 1)
        return inside(edge - y, 0.004) * inside(low - z, 0.004) * inside(z - 0.69, 0.004)
    b.paint(saddle, NAVY, on=["waist", "hips", "chest", "thigh"])
    # shade in the folds of the coat
    b.paint(lambda P: 0.55 * inside(P[:, 2] - 0.41 - 0.6 * np.abs(P[:, 0]), 0.05) * inside(np.abs(P[:, 0]) - 0.055, 0.02) * inside(P[:, 1] - 0.02, 0.02), SHADE, on=["hips", "waist", "thigh"])
    b.paint(lambda P: 0.7 * inside(np.abs(P[:, 2] - 0.79) - 0.02, 0.015) * inside(-P[:, 1] - 0.115, 0.01), SHADE, on=["neck"])


def add_arms(b):
    """Its elbows out under the hood's hem, both paws before the breast on the hood's edges."""
    b.add("arm", tube([(0.07, -0.01, 0.645), (0.128, -0.022, 0.57), (0.105, -0.092, 0.556), (0.06, -0.142, 0.583)], [0.036, 0.035, 0.032, 0.028]), WHITE, "arm{s}", mirror=True)
    b.add("fist", ell((0.05, -0.154, 0.592), (0.033, 0.026, 0.033)), PALM, "arm{s}", mirror=True)
    for i in range(3):
        b.add(f"finger{i}", outward(tube([(0.074, -0.166, 0.618 - 0.0215 * i), (0.05, -0.184, 0.615 - 0.0215 * i), (0.028, -0.176, 0.61 - 0.0215 * i)], [0.012, 0.013, 0.0115], seg=10, per=3)), PAWS, "arm{s}", fuse=False, mirror=True)


def add_head(b):
    b.add("head", ell(HC, HR), WHITE, "head")
    b.add("cheeks", ell((0, -0.082, 0.835), (0.078, 0.06, 0.05)), WHITE, "head")
    b.add("muzzle", ell((0, -0.132, 0.822), (0.04, 0.034, 0.028)), WHITE, "head")
    b.add("bridge", tube([(0, -0.118, 0.885), (0, -0.142, 0.852), (0, -0.156, 0.834)], [0.022, 0.02, 0.014]), WHITE, "head")
    b.add("chin", ell((0, -0.122, 0.8), (0.026, 0.026, 0.015)), WHITE, "head")
    # the brow in the hood's shade, clear of the bridge and the cheeks
    b.paint(lambda P: 0.92 * smoothstep(0.852, 0.872, P[:, 2] + 0.75 * np.minimum(np.abs(P[:, 0]), 0.045)) * inside(P[:, 1] + 0.05, 0.02), GREY, on=["head", "bridge", "cheeks"])


def add_face(b, tree):
    F = cast_on(tree, (0, -1, 0.0))
    def lay(name, pts, colour, lift=0.0025, both=False, **kw):
        for s in ((1, -1) if both else (1,)):
            b.add(f"{name}{s}", cutout(F, [(s * u, v) for u, v in pts], lift, 0.005, 0.014), colour, "head", fuse=False, **kw)
    lay("nose", [(-0.013, 0.847), (0.013, 0.847), (0.007, 0.835), (0, 0.829), (-0.007, 0.835)], LIPS)
    lay("lip", stroke([(0, 0.83), (0.004, 0.816), (0.018, 0.81), (0.034, 0.815)], 0.0052), LIPS, both=True)
    lay("brow", stroke([(0.019, 0.94), (0.02, 0.918), (0.034, 0.906), (0.05, 0.914), (0.062, 0.93)], 0.0105), NAVY, both=True)
    lay("cheek", stroke([(0.052, 0.838), (0.066, 0.84), (0.08, 0.854)], 0.009), NAVY, both=True)
    glyph(b, F, "third", (0, 0.919), 0.0165, 0.034, 0.0, "head", 0.0025, 0.012)


def glyph(b, at, name, c, w, h, tilt, bone, lift, fine):
    """The mark of an eye: a tall blue lozenge with its lit points above and below, a lit ring and a dark middle."""
    a = math.radians(tilt); R = lambda P: [(c[0] + u * math.cos(a) + v * math.sin(a), c[1] - u * math.sin(a) + v * math.cos(a)) for u, v in P]
    side = [(0, h), (0.16 * w, 0.66 * h), (0.62 * w, 0.42 * h), (w, 0.0), (0.62 * w, -0.42 * h), (0.16 * w, -0.66 * h), (0, -h)]
    top = [(0, 0.97 * h), (0.13 * w, 0.66 * h), (0.6 * w, 0.4 * h), (0.36 * w, 0.44 * h), (0, 0.5 * h)]
    full = side + [(-u, v) for u, v in side[1:-1][::-1]]; tip = top + [(-u, v) for u, v in top[1:-1][::-1]]
    r = min(w * 0.66, h * 0.4)
    L = [("a", full, BLUE, None), ("b", tip, CYAN, CYAN), ("c", [(u, -v) for u, v in tip], CYAN, CYAN), ("d", oval(r, r, n=18), CYAN, CYAN), ("e", oval(r * 0.45, r * 0.45, n=12), LINING, None)]
    for i, (n, O, col, g) in enumerate(L):
        q = lift * (1 + 0.6 * (0 if i == 0 else 1 if i < 4 else 2))
        b.add(f"{name}{n}", cutout(at, R(O), q, lift * 1.3, fine), col, bone, fuse=False, glow=g)


# ==== the hood ==================================================================================================================
ROWS = np.array([  # height, half width, half depth, its middle's y, the gap in front (degrees either side)
    (0.996, 0.0006, 0.0006, -0.03, 0), (0.99, 0.045, 0.055, -0.032, 0), (0.972, 0.078, 0.092, -0.038, 0), (0.95, 0.1, 0.116, -0.04, 2),
    (0.93, 0.112, 0.12, -0.036, 30), (0.9, 0.122, 0.118, -0.028, 46), (0.86, 0.128, 0.115, -0.018, 58), (0.81, 0.13, 0.108, -0.006, 64),
    (0.76, 0.132, 0.104, 0.0, 62), (0.71, 0.142, 0.106, 0.0, 54), (0.66, 0.158, 0.114, -0.004, 43), (0.615, 0.173, 0.128, -0.008, 29), (0.575, 0.18, 0.138, -0.01, 24)])


def add_hood(b):
    nz, na = 40, 97; z0 = np.linspace(0, len(ROWS) - 1, nz); T = np.stack([np.interp(z0, np.arange(len(ROWS)), ROWS[:, j]) for j in range(5)], 1)
    G, O = np.zeros((nz, na, 3)), np.zeros((nz, na, 3))
    for i, (z, rx, ry, cy, g) in enumerate(T):
        a = np.radians(np.linspace(g, 360 - g, na)); low = smoothstep(0.84, 0.6, z)
        f = np.sin(6 * a + 1.1 + 5 * (0.8 - z)) + 0.5 * np.sin(11 * a + 0.6)
        k = 1 + low * 0.075 * f
        G[i] = np.stack([rx * k * np.sin(a), cy - ry * k * np.cos(a), z - 0.022 * low ** 3 * (1 - np.cos(a)) * 0.5 - low ** 2 * 0.012 * np.sin(3 * a + 0.5)], -1)
        t = np.clip(smoothstep(0.95, 0.7, z) * smoothstep(0.1, 1.0, 0.5 - 0.5 * f), 0, 1)[:, None]
        O[i] = srgb(CLOTH) * (1 - t) + srgb(CLOTHSH) * t
    grid(b, "hood", G, O, LINING, "head", thick=0.013, axis=(0, -0.02))


OX, OZ = 300, 1716                                    # the drawing's crop at twice its size: 1682 of its pixels to the height
OUT = np.array([(300, 118), (262, 190), (190, 312), (100, 470), (34, 640), (10, 760), (20, 880), (72, 1010), (182, 1116)], float)
INN = np.array([(330, 118), (330, 230), (322, 340), (304, 480), (262, 640), (240, 770), (214, 880), (196, 1000), (184, 1116)], float)
E, N, O0 = unit(0.9, 0.36, 0), unit(0.36, -0.9, 0.0), np.array([-0.098, -0.098, 0])


def blade_at(u, v, lift=0.0):
    """The open ear's inner face in the drawing's own pixels, its two long edges rolled forward."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    a, c = np.interp(v, OUT[:, 1], OUT[:, 0]), np.interp(v, INN[:, 1], INN[:, 0]); t = np.clip((u - (a + c) / 2) / np.maximum((c - a) / 2, 1), -1.3, 1.3)
    d = 0.026 * np.abs(t) ** 2.2 * smoothstep(118, 330, v) * smoothstep(1130, 900, v) + 0.02 * np.sin((v - 118) / 1000 * math.pi) + lift
    return O0 + E * ((u - OX) / 1682)[..., None] + np.array([0, 0, 1.0]) * ((OZ - v) / 1682)[..., None] + N * d[..., None]


def add_blade(b):
    nv, nu = 60, 15; v = np.linspace(118, 1113, nv); s = np.linspace(-1, 1, nu)
    a, c = np.interp(v, OUT[:, 1], OUT[:, 0]), np.interp(v, INN[:, 1], INN[:, 0]); mid, h = (a + c) / 2, np.maximum((c - a) / 2, 1.5)
    U = mid[:, None] + h[:, None] * s[None]; W = np.repeat(v[:, None], nu, 1); G = blade_at(U, W, -0.008)
    flame = 850 + 70 * np.sin(s[None] * 7 + 1.0) + 45 * np.sin(s[None] * 15)
    t = smoothstep(-6, 6, W - flame)[..., None]; C = srgb(CLOTH) * (1 - t) + srgb(NAVY) * t
    f = (0.35 * smoothstep(0.2, 1, np.sin(s[None] * 6 + W * 0.006)))[..., None] * (1 - t); C = C * (1 - f) + srgb(CLOTHSH) * f
    from sculptkit import sheet
    V, F = sheet(lambda p, q: G, nv, nu, 0.015); b.add("blade", outward((V, F)), None, "earL", tint=np.vstack([C.reshape(-1, 3)] * 2), fuse=False, surface="cloth")
    # the lining, dark by the head and violet down the ear, and the four eyes set in it
    at = lambda u, w, l: blade_at(u, w, np.asarray(l, float))
    L = [(x + 24 * smoothstep(118, 300, y), y) for x, y in OUT[1:-1]] + [(180, 1050)] + [(x - 12, y) for x, y in INN[1:-1][::-1]]
    q = cutout(at, L, 0.0035, 0.008, 42); zz = q[0][:, 2]
    b.add("lining", q, None, "earL", tint=ramp((0.98 - zz) / 0.6, [(0, LINING), (0.3, LINING), (0.6, LINING2), (1, LINING3)]), fuse=False, surface="cloth")
    for i, (c, w, hh, tilt) in enumerate((((250, 412), 52, 112, 17), ((139, 590), 40, 88, 14), ((246, 566), 34, 74, 14), ((146, 782), 57, 150, 6))):
        glyph(b, at, f"eye{i}", c, w, hh, tilt, "earL", 0.0055, 36)


def add_ends(b):
    """The ears' ends hanging under the paws that hold them."""
    for i, (P, R) in enumerate((([(0.05, -0.152, 0.57), (0.056, -0.152, 0.52), (0.074, -0.148, 0.46), (0.112, -0.14, 0.405)], [0.024, 0.031, 0.026, 0.002]),
                                ([(0.052, -0.146, 0.56), (0.08, -0.142, 0.51), (0.104, -0.134, 0.47), (0.128, -0.126, 0.446)], [0.018, 0.02, 0.014, 0.002]),
                                ([(0.045, -0.156, 0.56), (0.034, -0.158, 0.51), (0.036, -0.154, 0.465), (0.05, -0.15, 0.43)], [0.018, 0.021, 0.016, 0.002]))):
        V, F = lick(P, R, (0, 1, 0.1), 0.6); b.add(f"end{i}", (V, F), None, "arm{s}", tint=ramp((0.57 - V[:, 2]) / 0.15, list(zip((0, 0.12, 0.4, 1), ENDS))), fuse=False, mirror=True, surface="cloth")


# ==== the tails =================================================================================================================
TAILS = [
    [(0, 0.085, 0.42), (0.0, 0.17, 0.335), (-0.015, 0.27, 0.35), (-0.04, 0.325, 0.47), (-0.055, 0.34, 0.6), (-0.045, 0.35, 0.69), (-0.02, 0.37, 0.75)],
    [(0.01, 0.085, 0.41), (0.03, 0.19, 0.305), (0.065, 0.3, 0.325), (0.085, 0.34, 0.47), (0.075, 0.35, 0.63), (0.095, 0.385, 0.735), (0.15, 0.43, 0.785), (0.185, 0.45, 0.775)],
    [(0.02, 0.085, 0.4), (0.055, 0.18, 0.28), (0.12, 0.29, 0.275), (0.165, 0.335, 0.4), (0.185, 0.35, 0.51), (0.225, 0.375, 0.585), (0.28, 0.4, 0.6), (0.315, 0.41, 0.565)],
    [(0.02, 0.085, 0.385), (0.06, 0.17, 0.24), (0.12, 0.27, 0.17), (0.19, 0.33, 0.195), (0.225, 0.355, 0.28), (0.2, 0.355, 0.365), (0.14, 0.345, 0.395)]]
DARK = (0.66, 0.68, 0.68, 0.64)


def add_tails(b):
    for i, (P, d) in enumerate(zip(TAILS, DARK)):
        w, l, n = srgb(WHITE), srgb(SHADE), srgb(NAVY)
        def tone(t, a, d=d):
            k = 0.35 * smoothstep(0.55, 0.9, 0.5 - 0.5 * np.cos(2 * math.pi * (a + 0.25)))[:, None]; C = w * (1 - k) + l * k
            q = smoothstep(-0.008, 0.008, t - d - 0.07 * (0.5 + 0.5 * np.cos(2 * math.pi * 3 * a)) ** 1.5)[:, None]
            return C * (1 - q) + n * q
        L = tail(b, i, P, tone)
        # the brush's points, and the lit mark on its outer side
        T = unit(*(L[-1] - L[-6])); side = unit(*np.cross(T, (0.52, -0.85, 0.17)))
        for j, (q, s, ln) in enumerate(((-16, 0.35, 0.15), (-22, 1.0, 0.13), (-28, -1.0, 0.13))):
            m0 = lambda f: L[min(int(q + 95 + f * ln / 0.0085), 94)] + (T * max(0, (q + f * ln / 0.0085) * 0.0085) if q + f * ln / 0.0085 > 0 else 0)
            r = 0.017
            b.add(f"tip{i}{j}", lick([m0(0), m0(0.3) + side * s * 0.014, m0(0.65) + side * s * 0.024, m0(1.0) + side * s * 0.042], [r, r * 1.05, r * 0.8, 0.0015], (0.52, -0.85, 0.17), 0.75), NAVY if j else NAVYLT, "tail", fuse=False, surface="fur")
        m = int((d + 0.17) * 94); o, g = L[m], unit(*(L[m + 1] - L[m - 1]))
        for s, c in ((1, (0.52, -0.85, 0.1)), (-1, (-0.52, 0.85, 0.1))):
            c = np.array(c); c = unit(*(c - g * (c @ g))); x = np.cross(g, c); M = np.stack([x, c, g], 1); V, F = ell((0, 0, 0), (0.0115, 0.006, 0.036), sub=2)
            V[:, 0] *= 1 - 0.45 * np.clip(V[:, 2] / 0.036, 0, 1); b.add(f"spark{i}{s}", outward((V @ M.T + o + c * 0.0245, F)), FLAME, "tail", fuse=False, glow=FLAME)


def tail(b, i, P, tone):
    return tinted(b, f"tail{i}", P, [0.026, 0.0205, 0.019, 0.0195, 0.022, 0.028, 0.025, 0.004], tone, "tail", seg=20, n=95)


def add_drape(b, tree):
    """The hood's two edges gathered down over the shoulders into the paws, and the fur of the breast between them."""
    for i, (P, w, c) in enumerate((([(0.118, -0.03, 0.8), (0.106, -0.078, 0.72), (0.084, -0.118, 0.655), (0.054, -0.15, 0.605)], 0.032, CLOTH), ([(0.136, -0.03, 0.75), (0.13, -0.085, 0.675), (0.095, -0.128, 0.63), (0.056, -0.152, 0.6)], 0.036, CLOTH),
                                   ([(0.158, -0.03, 0.695), (0.148, -0.09, 0.64), (0.108, -0.132, 0.605), (0.06, -0.152, 0.592)], 0.036, CLOTH))):
        V, F = lick(P, [w * 0.12, w * 0.95, w * 0.85, w * 0.5], (-0.3, 0.8, 0.5), 0.5); b.add(f"drape{i}", (V, F), None, "body", tint=ramp((0.8 - V[:, 2]) / 0.2, [(0, CLOTH), (0.55, c), (1, CLOTHSH)]), fuse=False, mirror=True, surface="cloth")
    at = cast_on(tree, (0, -1, 0))
    for i, (u, v, l, g) in enumerate(((-0.004, 0.69, 0.055, -0.3), (-0.028, 0.675, 0.045, 0.5), (0.02, 0.665, 0.045, -0.5))):
        b.add(f"tuft{i}", cutout(at, stroke([(u, v), (u + g * l * 0.4, v - l * 0.5), (u + g * l * 0.3, v - l)], 0.0065), 0.002, 0.005, 0.014), SHADE, "body", fuse=False)


def add_flames(b, tree):
    """The lit flames that run out of the saddle on each flank."""
    for s in (1, -1):
        at = cast_on(tree, (s, 0, 0.0), o=(0, 0, 0))
        for i, (u, v, k) in enumerate(((0.026, 0.54, 0.62), (0.037, 0.487, 0.72), (0.052, 0.43, 0.78))):

            u = u * s; O = [(0.006, 0.034), (0.014, 0.012), (0.012, -0.012), (0.018, -0.032), (-0.004, -0.02), (-0.013, 0.0), (-0.008, 0.02)]
            b.add(f"flame{i}{s}", cutout(at, [(u + s * a * k, v + c * k) for a, c in O], 0.003, 0.005, 0.014), FLAME, "body", fuse=False, glow=FLAME)


# ==== the whole =================================================================================================================
ALMOND = [(-1.0, -0.75), (-0.55, 0.0), (0.03, 0.46), (0.55, 0.72), (1.02, 0.86), (0.95, 0.2), (0.55, -0.5), (0.04, -0.86), (-0.6, -0.96)]


def look(u, v):
    C = np.tile(srgb(CYAN), (len(u), 1)); r = np.hypot(u, v)
    C = np.where((r < 0.42)[:, None], srgb(PALE), C)
    return np.where((((u + 0.05) / 0.13) ** 2 + (v / 0.62) ** 2 < 1)[:, None], srgb("#157A9C"), C)


lit = look


def occulynx(src, out, look="male"):
    """look: "male", navy marked white, or "female", white marked navy as the drawing has it (occulynxf.py)."""
    globals().update(zip(NAMES, COATS[look]))
    k = Kit(src, coat="fur"); b = Bird(k, SIZE)
    add_body(b); add_head(b)
    tree = b.skin(0.0085)
    add_face(b, tree); add_flames(b, tree); add_drape(b, tree)
    add_arms(b); add_hood(b); add_blade(b); add_ends(b); add_tails(b)
    parts = [dict(p) for p in k.parts]
    ob = b.build(voxel=0.0082, smooth=3, band=0.004, wband=0.026)
    # the hood follows the head at its crown and the shoulders at its hem
    def cloth(P):
        h = smoothstep(0.66, 0.83, P[:, 2]); return {"head": h, "body": 1 - h}
    reweigh(b, ob, parts, ("hood",), cloth)
    def ear(P):
        h = smoothstep(0.96, 0.84, P[:, 2]); return {"earL": 0.4 * h, "head": 1 - 0.4 * h}
    reweigh(b, ob, parts, ("blade", "lining", "eye"), ear)
    P, F, _ = k.surfaces[k.name]
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(P.tolist(), F); places = []
    for s in (1, -1):
        h = t.ray_cast(Vector(b.out((s * 0.043, -0.6, 0.866))), Vector((0, 1, 0))); places.append((np.array(h[0]), unit(s * 0.42, -0.9, 0.05)))
    eyes5(Bird(k), k.name, places, (0.0335 * SIZE, 0.0225 * SIZE), ALMOND, lit, GREY, LIDS, rim=LINE, rimwide=1.3, glass=lit, glow=CYAN, cut=(0.18, 0.5), lift=-0.001, gfine=0.13, lw=0.18)
    k.export(out)


if __name__ == "__main__":
    occulynx(*args())
