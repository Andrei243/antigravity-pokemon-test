# Suiseiren (No. 2245 of our own, grown from Suicune) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/suiseiren.py -- <the export's Suiseiren.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2245-Suiseiren.jpg): Suicune gone back to the spring it came from: a
# taller, finer beast in deep blue and white, its flanks a lighter water with waves, bubbles and diamonds in it; the
# lavender mane run clear, a stream that pours off the crown of its head and ripples away over its back; the crest a
# window of cut ice in a splash of water; and its two streamers grown to four, its new feature: a long pair that loops
# before the breast and runs back along either flank, a shorter pair thrown up from the shoulders. A tail like a
# whale's, raised, and a breath of mist at each foot.
# On raitenko.py's frame of the three beasts.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, unit, spline, frames, on_ell, outward, sibling, args

r = sibling("raitenko")
Bird, Skin, cutout = r.Bird, r.Skin, r.cutout
steady, lay_eyes, lick = r.steady, r.lay_eyes, r.lick
lay = sibling("pyreon").lay

BLUE, BLUE2, LIGHT, WHITE, WHITE2 = "#3D67C8", "#4F88D8", "#74BCEC", "#E6F4FB", "#C9DDEE"
WATER, WATER2, WATER3, FOAM = "#96CAE8", "#C6E7F6", "#6CA6D3", "#F6FCFF"
CLAW, NOSE, INK, MIST = "#8FB2DC", "#22355A", "#1B2A4C", "#A9E2FF"

HC, HS = np.array([0.0, -0.352, 0.716]), 0.0865


def h(x, y, z):
    return HC + np.array([x, y, z]) * HS


def hp(shape):
    return np.asarray(shape[0]) * HS + HC, shape[1]


def mix(a, b, t):
    t = np.clip(t, 0, 1)[:, None]
    return srgb(a)[None] * (1 - t) + srgb(b)[None] * t


# ==== the body =====================================================================================================================
def foreline(z):
    return np.interp(z, [0.055, 0.13, 0.23, 0.33], [-0.198, -0.19, -0.176, -0.188])


def hindline(z):
    return np.interp(z, [0.055, 0.15, 0.215, 0.29], [0.262, 0.28, 0.225, 0.182])


def wave(y, amp=0.013, long=0.085):
    """The crest of the water on its side: round troughs, each crest leaning over to a point."""
    q = (y / long) % 1.0
    return amp * (np.abs(np.sin(np.pi * q)) ** 0.6 * -1.6 + 1 + 0.5 * np.exp(-((q - 0.93) / 0.07) ** 2))


def add_body(b):
    b.add("chest", ell((0, -0.15, 0.435), (0.12, 0.128, 0.15)), BLUE, "body")
    b.add("middle", ell((0, 0.03, 0.44), (0.103, 0.195, 0.12)), BLUE, "body")
    b.add("rump", ell((0, 0.195, 0.45), (0.112, 0.112, 0.124)), BLUE, "body")
    b.add("neck", tube([(0, -0.16, 0.49), (0, -0.232, 0.585), (0, -0.285, 0.665), (0, -0.32, 0.71)], [0.112, 0.083, 0.069, 0.064], seg=20), BLUE, "head")
    r.beast_leg(b, "fore", "leg{s}", BLUE2, ((0.09, -0.168, 0.395), (0.06, 0.09, 0.15)), (6, 0, 0),
                [(0.097, -0.188, 0.33), (0.102, -0.174, 0.23), (0.104, -0.19, 0.13), (0.104, -0.199, 0.055)], [0.056, 0.047, 0.0375, 0.038])
    r.beast_leg(b, "hind", "hind{s}", BLUE2, ((0.09, 0.203, 0.385), (0.066, 0.11, 0.15)), (-12, 0, 0),
                [(0.096, 0.178, 0.3), (0.102, 0.222, 0.218), (0.106, 0.279, 0.15), (0.106, 0.262, 0.055)], [0.066, 0.047, 0.0345, 0.036])
    r.beast_paw(b, "paw", "leg{s}", WHITE, CLAW, (0.106, -0.215, 0.0), (0.051, 0.064, 0.037), claws=0.8)
    r.beast_paw(b, "hpaw", "hind{s}", WHITE, CLAW, (0.108, 0.244, 0.0), (0.047, 0.06, 0.034), claws=0.7)
    # the lighter water over shoulder, flank and thigh, its surface in waves under the back
    trunk = ["chest", "middle", "rump", "foremass", "hindmass", "fore", "hind"]
    def water(P):
        top = 0.492 + wave(P[:, 1]) + 0.02 * np.cos(P[:, 1] * 9)
        return inside(P[:, 2] - top, 0.0045) * inside(0.036 - np.abs(P[:, 0]), 0.01)
    b.paint(water, LIGHT, on=trunk)
    def deep(P):                                                          # it deepens again down the legs
        q = np.clip((0.35 - P[:, 2]) / 0.09, 0, 1)
        return q * q * (3 - 2 * q)
    b.paint(deep, BLUE2, on=["fore", "hind"])
    b.paint(lambda P: inside(P[:, 2] - 0.158 - wave(P[:, 0] + P[:, 1], 0.009, 0.05), 0.004), LIGHT, on=["fore", "hind"])
    b.paint(lambda P: inside(P[:, 2] - 0.128 - wave(P[:, 0] + P[:, 1] + 0.02, 0.009, 0.05), 0.004), WHITE, on=["fore", "hind", "paw", "hpaw"])
    # white: the belly, the breast and the front of the throat to a ragged edge
    b.paint(lambda P: inside(P[:, 2] - 0.365 - 0.02 * np.cos(P[:, 1] * 14) - 0.006 * np.abs(np.sin(55 * P[:, 1])), 0.005), WHITE, on=["middle", "chest", "rump"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.05 - 0.007 * np.abs(((P[:, 2] / 0.035) % 1) - 0.5) * 2, 0.004) * inside(0.225 - P[:, 1], 0.006) * inside(P[:, 2] - 0.56, 0.01), WHITE, on=["rump"])
    def throat(P):
        w = np.interp(P[:, 2], [0.3, 0.42, 0.52, 0.6, 0.68, 0.74], [0.08, 0.088, 0.07, 0.054, 0.05, 0.05]) + 0.007 * np.abs(((P[:, 2] / 0.035) % 1) - 0.5) * 2
        mid = np.interp(P[:, 2], [0.4, 0.49, 0.585, 0.665, 0.72], [-0.17, -0.18, -0.24, -0.29, -0.32])
        return inside(np.abs(P[:, 0]) - w, 0.004) * inside(P[:, 1] - mid, 0.006)
    b.paint(throat, WHITE, on=["chest", "neck"])


def add_fur(b):
    for i, (x, z, L, w) in enumerate(((0.0, 0.445, 0.11, 0.027), (0.036, 0.46, 0.105, 0.026), (0.068, 0.485, 0.09, 0.023), (0.02, 0.5, 0.1, 0.025), (0.05, 0.53, 0.085, 0.022), (0.0, 0.56, 0.09, 0.022), (0.034, 0.585, 0.075, 0.019), (0.018, 0.4, 0.09, 0.024), (0.05, 0.41, 0.085, 0.022))):
        for g in (1, -1) if x else (1,):                                 # the breast's long white fur
            y = np.interp(z, [0.4, 0.45, 0.5, 0.56, 0.6], [-0.262, -0.268, -0.268, -0.29, -0.305]) + abs(x) * 0.55
            lay(b, f"breast{i}{g}", (x * g, y, z), (x * 5 * g, -1, 0.0), (x * 1.5 * g, 0.12, -1), L, w, (WHITE, WHITE2, WHITE)[i % 3], "head" if z > 0.55 else "body", flick=0.16, sway=0.03 * g)
    for i, (bone, x, y, z, L) in enumerate((("leg{s}", 0.1, -0.125, 0.265, 0.06), ("leg{s}", 0.102, -0.13, 0.225, 0.05), ("hind{s}", 0.106, 0.308, 0.175, 0.05), ("hind{s}", 0.107, 0.31, 0.145, 0.042))):
        d = unit(0.12, 0.75, -0.65); p = np.array((x, y, z))
        b.add(f"tuft{i}", lick([p - d * 0.02, p + d * L * 0.4, p + d * L], [0.016, 0.014, 0.0015], (1, 0, 0), 0.6), BLUE2, bone, fuse=False, mirror=True)


def add_marks(b, tree):
    """What drifts in the water of its side: diamonds, bubbles, a curl of foam."""
    at = Skin(tree).side(); st = dict(fuse=False, mirror=True)
    dia = lambda y, z, a, c, lean=0.12: [(y + a * lean, z + c), (y + a, z + c * 0.1), (y - a * lean, z - c), (y - a, z - c * 0.1)]
    fore = Skin(tree).limb(0.06, lambda z: -0.17, 0.09)                   # u from the shoulder's outer side toward the front
    for i, (u, z, a, c) in enumerate(((0.03, 0.405, 0.023, 0.044), (0.038, 0.322, 0.014, 0.027))):
        b.add(f"shoulder{i}", cutout(fore, dia(u, z, a, c), 0.0045, 0.012, 0.016), FOAM, "leg{s}", **st)
    for i, (bone, y, z, a, c) in enumerate((("hind{s}", 0.205, 0.41, 0.026, 0.047), ("hind{s}", 0.2, 0.322, 0.0145, 0.03))):
        b.add(f"diamond{i}", cutout(at, dia(y, z, a, c), 0.0045, 0.012, 0.016), FOAM, bone, **st)
    disc = lambda y, z, q, m=14: [(y + q * math.cos(t), z + q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    for i, (bone, y, z, q) in enumerate((("leg{s}", -0.13, 0.36, 0.0115), ("leg{s}", -0.118, 0.44, 0.0085), ("body", -0.02, 0.43, 0.0125), ("body", 0.03, 0.46, 0.0085), ("body", 0.075, 0.42, 0.011), ("hind{s}", 0.165, 0.36, 0.012), ("hind{s}", 0.255, 0.37, 0.011), ("hind{s}", 0.158, 0.44, 0.0085))):
        b.add(f"bubble{i}", cutout(at, disc(y, z, q), 0.004, 0.012, 0.02), WHITE, bone, **st)
        if q > 0.0105:
            b.add(f"bubblein{i}", cutout(at, disc(y - q * 0.08, z - q * 0.08, q * 0.58), 0.0065, 0.012, 0.02), LIGHT, bone, **st)


# ==== water that holds its shape ===================================================================================================
def stream(b, name, pts, width, face, colour, bone, f=0.42, n=70, seg=14, mirror=False, twist=None, **kw):
    """A ribbon of water: a flattened round strand along a smooth line; colour(t, a) by the place along it and round it
    (a in degrees: 90 its face, 0 and 180 its edges, 270 its back)."""
    P = spline(pts, n=n); t = np.linspace(0, 1, n); W = np.interp(t, np.linspace(0, 1, len(width)), width)
    T, A, B = frames(P, face=face)
    if twist is not None:
        q = np.radians(np.interp(t, np.linspace(0, 1, len(twist)), twist))[:, None]; A, B = A * np.cos(q) + B * np.sin(q), B * np.cos(q) - A * np.sin(q)
    an = np.arange(seg) * 2 * math.pi / seg; V = []
    for i in range(n):
        V.append(P[i] + W[i] * (np.outer(np.cos(an), A[i]) + np.outer(np.sin(an), B[i]) * max(f, min(0.0085 / max(W[i], 1e-4), 1.0))))
    V = np.vstack(V + [P[:1] - T[:1] * W[0] * 0.5, P[-1:] + T[-1:] * W[-1] * 0.7])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    tt = np.concatenate([np.repeat(t, seg), [0, 1]]); aa = np.concatenate([np.tile(np.degrees(an), n), [90, 90]])
    b.add(name, outward((V, F)), None, bone, tint=colour(tt, aa), fuse=False, mirror=mirror, surface="skin", **kw)
    return P, W


def silk(t, a):
    """The streamers' colours: clear water, a white light along the upper edge, deeper behind (white in shade is a muddy rose in the game)."""
    s = np.cos(np.radians(a) - 1.15)
    C = np.tile(srgb("#82C6F0"), (len(t), 1)); C[np.cos(np.radians(a) - 0.35) > 0.93] = srgb(FOAM); C[s < -0.3] = srgb("#5DA6DE")
    return C


def spring(t, a):
    """The mane's: clear water, a pale light along its top, deeper below."""
    s = np.cos(np.radians(a) - 1.35)
    C = np.tile(srgb(WATER), (len(t), 1)); C[s > 0.86] = srgb(WATER2); C[(np.cos(np.radians(a) - 0.6) > 0.95) & (t > 0.12)] = srgb(FOAM); C[s < -0.4] = srgb(WATER3)
    end = np.clip((t - 0.7) / 0.14, 0, 1)[:, None]
    return C * (1 - end) + (np.where((s > 0.1)[:, None], srgb(FOAM), srgb(WATER2))) * end


def add_streamers(b):
    out_ = (0.9, -0.42, 0.25)
    # the long pair: a loop before the breast, up over the shoulder, down along the flank, up and curled behind
    stream(b, "long", [(0.004, -0.36, 0.395), (0.08, -0.362, 0.42), (0.15, -0.305, 0.5), (0.172, -0.215, 0.575), (0.178, -0.11, 0.55), (0.19, 0.0, 0.46), (0.2, 0.11, 0.425), (0.205, 0.22, 0.475), (0.2, 0.31, 0.57), (0.185, 0.375, 0.64), (0.16, 0.425, 0.64), (0.15, 0.425, 0.58), (0.155, 0.39, 0.555)],
           [0.016, 0.019, 0.022, 0.024, 0.025, 0.025, 0.024, 0.023, 0.021, 0.019, 0.017, 0.013, 0.008], out_, silk, "body", mirror=True, n=90, f=0.36)
    # the short pair: from behind the shoulders up and back, clear of the back
    stream(b, "short", [(0.07, -0.13, 0.545), (0.12, -0.075, 0.6), (0.152, 0.01, 0.625), (0.165, 0.1, 0.615), (0.172, 0.18, 0.66), (0.168, 0.24, 0.735), (0.15, 0.285, 0.75), (0.137, 0.3, 0.705)],
           [0.014, 0.021, 0.023, 0.023, 0.021, 0.018, 0.014, 0.008], out_, silk, "body", mirror=True, n=64, f=0.36)
    for i, (p, d) in enumerate((((0.2, 0.31, 0.6), (0.02, 0.03, 0.05)), ((0.207, 0.2, 0.44), (0.0, 0.05, -0.02)), ((0.166, 0.235, 0.765), (0.0, 0.0, 0.035)))):     # threads of water torn off their edges
        p, d = np.array(p), np.array(d)
        b.add(f"thread{i}", outward(tube([p - d * 0.7, p, p + d * 0.75, p + d * 1.25], [0.011, 0.0095, 0.008, 0.0075], seg=8, per=4)), WATER2, "body", fuse=False, mirror=True)


def add_mane(b):
    P, W = stream(b, "mane", [h(0, 0.0, 0.85), h(0.05, 0.75, 1.5), (0.03, -0.205, 0.883), (0.055, -0.115, 0.84), (0.075, -0.03, 0.735), (0.09, 0.07, 0.72), (0.105, 0.16, 0.8), (0.12, 0.255, 0.885), (0.13, 0.345, 0.9), (0.13, 0.405, 0.84), (0.12, 0.395, 0.775), (0.11, 0.35, 0.765)],
                  [0.05, 0.075, 0.078, 0.066, 0.05, 0.04, 0.035, 0.032, 0.029, 0.025, 0.018, 0.009], (0.8, -0.3, 0.6), spring, "head", f=0.62, n=96, seg=18)
    T, A, B = frames(P)
    # drips and drops flung from it
    for i, (q, d, L, w) in enumerate(((16, (0.35, 0.35, 0.9), 0.085, 0.012), (24, (0.5, 0.7, 0.6), 0.09, 0.013), (32, (0.85, 0.5, -0.45), 0.075, 0.012), (38, (0.5, 0.9, 0.3), 0.075, 0.011), (30, (-0.8, 0.4, 0.5), 0.07, 0.012), (66, (0.3, -0.4, 0.95), 0.055, 0.01), (76, (0.3, 0.75, 0.75), 0.05, 0.01))):
        d = unit(*d); p = P[q] + d * W[q] * 0.72; bend = np.array([0, 0.02, -0.012])
        b.add(f"drip{i}", outward(tube([p - d * 0.02, p + d * L * 0.4, p + d * L * 0.75 + bend * 0.5, p + d * L + bend], [w * 1.9, w * 1.05, w * 0.8, w * 0.75], seg=8, per=4)), WATER2, "head", fuse=False)


# ==== the head =====================================================================================================================
def add_head(b):
    A = lambda n, s, c, **kw: b.add(n, hp(s), c, "head", **kw)
    A("skull", ell((0, 0, 0.02), (0.84, 1.0, 0.82)), BLUE)
    A("snout", tube([(0, -0.55, -0.06), (0, -1.12, -0.26), (0, -1.6, -0.4)], [0.56, 0.41, 0.285], seg=18), BLUE)
    A("jaw", tube([(0, -0.15, -0.5), (0, -0.9, -0.64), (0, -1.46, -0.66)], [0.46, 0.31, 0.2], seg=16), WHITE)
    A("cheekw", ell((0.42, -0.28, -0.38), (0.4, 0.56, 0.36)), WHITE, mirror=True)
    # white below a line from the nose up over the cheek; the bridge stays blue, and a blue blot lies under the eye
    def pale(P):
        Q = (P - HC) / HS; line = np.interp(Q[:, 1], [-1.9, -1.4, -0.9, -0.45, 0.1, 0.5], [-0.3, -0.24, -0.1, -0.02, 0.06, -0.4])
        return inside(Q[:, 2] - line, 0.045) * inside(0.16 - np.abs(Q[:, 0]) - np.clip(-0.42 - Q[:, 2], 0, 1) * 3, 0.03) * inside(np.linalg.norm(Q * (1, 0.6, 1), axis=1) - 1.5, 0.05)
    b.paint(pale, WHITE, on=["skull", "snout", "jaw", "cheekw"])
    b.k.decal(h(0.62, -0.62, -0.27), unit(0.8, -0.58, -0.1), (0.0235, 0.0115), BLUE, up=(0.1, -0.15, 1), eps=0.003, rings=10, segs=40, mirror=True)
    kw = dict(fuse=False, surface="shell")
    A("nose", hull([(-0.22, -1.84, -0.23), (0.22, -1.84, -0.23), (0, -1.98, -0.5), (-0.15, -1.64, -0.07), (0.15, -1.64, -0.07), (0, -1.6, -0.03), (-0.17, -1.97, -0.33), (0.17, -1.97, -0.33), (0, -1.62, -0.45)], merge=1), NOSE, **kw)
    for s in (1, -1):
        A(f"lip{s}", outward(tube([(0.0, -1.87, -0.52), (0.13 * s, -1.74, -0.6), (0.27 * s, -1.38, -0.58), (0.38 * s, -1.0, -0.52), (0.47 * s, -0.74, -0.42)], [0.022, 0.03, 0.033, 0.03, 0.012], seg=8, per=5)), INK, fuse=False)
    # the white fur of its cheeks, swept back
    for i, (x, y, z, d, L, w, c) in enumerate(((0.72, 0.0, -0.18, (0.55, 1, 0.1), 0.75, 0.17, WHITE), (0.68, -0.05, -0.45, (0.5, 1, -0.25), 0.72, 0.17, WHITE2), (0.52, -0.1, -0.68, (0.35, 1, -0.5), 0.62, 0.15, WHITE))):
        p, d = np.array((x, y, z)), unit(*d)
        A(f"ruff{i}", lick([p - d * 0.3, p + d * L * 0.25, p + d * L * 0.65, p + d * L + (0, 0, 0.05)], [w * 1.1, w, w * 0.6, 0.008], (1, -0.4, 0.2), 0.5), c, fuse=False, mirror=True)
    # great ears laid back and out, pale within
    root, d = np.array([0.6, 0.12, 0.45]), unit(0.72, 0.62, 0.55)
    f = np.array([0.55, -0.75, 0.1]); f = unit(*(f - d * (f @ d))); up = np.cross(d, f); up = up if up[2] > 0 else -up
    for nm, g, off, T in (("ear", 1.0, 0.0, (BLUE, "#3459B4")), ("earin", 0.7, 0.1, (WHITE2, "#A9BEDC"))):
        def lap(V):
            V = V.copy(); t = (V[:, 0] + 1) / 2; w = np.sin(np.pi * np.clip(t, 0.0, 1) ** 0.62) ** 0.9 + 0.3 * (1 - t) * (nm == "ear")
            V[:, 2] *= np.maximum(w, 0.02); V[:, 1] *= 0.25 + 0.75 * np.clip(w, 0, 1)
            return V
        V, F = ell((0, 0, 0), (1, 1, 1), deform=lap, sub=3); t = (V[:, 0] + 1) / 2; L = 1.75 if nm == "ear" else 1.25
        x = t * L + (0 if nm == "ear" else 0.24)
        P = root + np.outer(x, d) + np.outer(V[:, 2] * 0.44 * g + 0.1 * x ** 2 * 0.4, up) + np.outer(V[:, 1] * (0.13 if nm == "ear" else 0.08) + off, f)
        b.add(nm, outward(hp((P, F))), None, "head", tint=mix(T[0], T[1], t), fuse=False, mirror=True)
    for i, (x, w) in enumerate(((0.35, 0.09), (0.62, 0.085))):           # fur at the ear's root
        p = root + d * x - up * 0.36 + f * 0.06
        A(f"earfur{i}", lick([p - d * 0.1, p + d * 0.12 - up * 0.1, p + d * 0.28 - up * 0.36], [w * 1.5, w, 0.008], f, 0.6), BLUE, fuse=False, mirror=True)


def add_crown(b):
    """A splash over its brow that has frozen in the act: a window of cut ice standing in it, arms of water round that."""
    def cap(V):
        V = V.copy(); a = np.arctan2(V[:, 0], -V[:, 1]); lift = 0.16 * np.cos(5 * a) * np.clip(-V[:, 2] + 0.35, 0, 1)
        V[:, 2] = np.where(V[:, 2] < -0.25, -0.25 + (V[:, 2] + 0.25) * 0.2, V[:, 2]) - lift
        return V
    V, F = ell((0, -0.06, 0.5), (0.8, 0.98, 0.46), rot=(12, 0, 0), deform=cap, sub=4)
    b.add("cap", outward(hp((V, F))), None, "head", tint=mix(WATER3, WATER2, (V[:, 2] - 0.3) * 1.5 + 0.12 * np.sin(9 * V[:, 0]) * np.sin(7 * V[:, 1])), fuse=False)
    # the window: a tall six-sided frame, a ridge down its front and back
    ez, ey = unit(0, 0.24, 1), None
    ex = np.array([1.0, 0, 0]); ey = np.cross(ez, ex)
    o = h(0, -0.5, 0.62)
    out_ = np.array([(0, -0.03), (0.052, 0.05), (0.059, 0.142), (0.0, 0.232), (-0.059, 0.142), (-0.052, 0.05)])
    mid = np.array([0, 0.103]); inn = mid + (out_ - mid) * (0.56, 0.62); ri = (out_ + inn) / 2
    at = lambda q, y: o + ex * q[0] + ez * q[1] + ey * y
    V, C, F = [], [], []
    for i in range(6):
        j = (i + 1) % 6
        for (p, q, c) in ((((out_, 0.0), (ri, -0.019)), None, "#DDF3FB"), (((ri, -0.019), (inn, 0.0)), None, "#5E9CCB"), (((inn, 0.0), (ri, 0.019)), None, WATER), (((ri, 0.019), (out_, 0.0)), None, WATER3)):
            (a, ya), (e, ye) = p
            F.append(list(range(len(V), len(V) + 4))); V += [at(a[i], ya), at(a[j], ya), at(e[j], ye), at(e[i], ye)]
            shade = 1.08 if i in (0, 5, 2) else 0.95
            C += [np.clip(srgb(c) * shade, 0, 1)] * 4
    b.add("window", outward((np.array(V), F)), None, "head", tint=np.array(C), fuse=False, surface="shell")
    # arms of water: up beside the window, and thrown back along the head
    for i, (P, w) in enumerate((([(0.42, -0.55, 0.62), (0.72, -0.62, 1.0), (0.74, -0.45, 1.6), (0.92, -0.35, 2.05)], 0.13), ([(0.66, -0.45, 0.4), (1.0, -0.6, 0.72), (1.04, -0.55, 1.15)], 0.1),
                                ([(0.5, 0.1, 0.8), (0.78, 0.55, 1.25), (0.95, 1.15, 1.5), (1.15, 1.75, 1.95), (1.25, 2.3, 2.0)], 0.15), ([(0.6, -0.1, 0.62), (0.95, 0.4, 0.95), (1.2, 0.85, 1.05)], 0.11))):
        P = np.array(P); n = len(P)
        b.add(f"arm{i}", hp(outward(tube(P, w * np.interp(np.linspace(0, 1, n), [0, 0.35, 0.8, 1], [1.6, 1.05, 0.78, 0.7]), seg=10, per=5))), (WATER2, WATER, WATER2, WATER)[i], "head", fuse=False, mirror=True)


def add_tail(b):
    P = [(0.0, 0.25, 0.5), (0.0, 0.325, 0.535), (0.0, 0.365, 0.62), (0.0, 0.36, 0.72), (0.0, 0.345, 0.79)]
    def coat(t, a):
        s = np.cos(2 * np.pi * (a - 0.5)); C = np.tile(srgb(BLUE), (len(t), 1))
        return C
    L = spline(P, n=40); T, A, B = frames(L, face=(0, 1, 0)); seg = 18; an = np.arange(seg) * 2 * math.pi / seg
    W = np.interp(np.linspace(0, 1, 40), [0, 0.25, 0.6, 1], [0.082, 0.061, 0.043, 0.03])
    V = np.vstack([L[i] + W[i] * (np.outer(np.cos(an), A[i]) + np.outer(np.sin(an), B[i])) for i in range(40)] + [L[:1], L[-1:]])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(39) for j in range(seg)] + [[40 * seg, (j + 1) % seg, j] for j in range(seg)] + [[40 * seg + 1, 39 * seg + j, 39 * seg + (j + 1) % seg] for j in range(seg)]
    t = np.concatenate([np.repeat(np.linspace(0, 1, 40), seg), [0, 1]]); s = np.concatenate([np.tile(np.sin(an), 40), [0, 0]])
    C = np.tile(srgb(BLUE), (len(t), 1)); C[(s > 0.45 + 0.35 * t + 0.12 * np.abs(((t * 7) % 1) - 0.5)) & (t < 0.86)] = srgb(WHITE)          # white behind, to a ragged point
    b.add("tail", outward((V, F)), None, "tail", tint=C, fuse=False)
    # the flukes, their points turned up
    for s in (1, -1):
        Q = [(0.0, 0.347, 0.785), (0.035 * s, 0.352, 0.805), (0.078 * s, 0.362, 0.824), (0.118 * s, 0.378, 0.862), (0.13 * s, 0.388, 0.908)]
        stream(b, f"fluke{s}", Q, [0.034, 0.05, 0.047, 0.028, 0.002], (0.35 * s, 0.85, 0.35), lambda t, a: np.where((np.sin(np.radians(a)) > -0.25)[:, None], srgb("#BFE2F6"), srgb(WATER3)), "tail", f=0.34, n=26, seg=12)


def add_mist(b):
    """A breath of mist behind each foot, small and close: curls that give a little light."""
    for tag, bone, x, y, g in (("mf", "leg{s}", 0.145, -0.165, 1.0), ("mh", "hind{s}", 0.145, 0.3, 1.0)):
        o = np.array([x, y, 0.0])
        for i, (P, w) in enumerate((([(0, 0.0, 0.02), (0.012, 0.03, 0.035), (0.016, 0.036, 0.066), (0.012, 0.014, 0.08), (0.01, 0.0, 0.064)], 0.0125), ([(0.004, -0.03, 0.016), (0.02, -0.012, 0.04), (0.018, -0.016, 0.075), (0.01, -0.004, 0.1)], 0.0095))):
            b.add(f"{tag}{i}", outward(tube([o + np.array(p) * g for p in P], w * np.linspace(1.35, 0.4, len(P)), seg=9, per=4)), MIST, bone, fuse=False, mirror=True, glow=MIST)
        b.add(f"{tag}puff", ell(o + (0.002, 0.004, 0.018), (0.024, 0.034, 0.018), sub=2), MIST, bone, fuse=False, mirror=True, glow=MIST)


def ease(b, ob, parts, names, share):
    """Loose pieces whose names begin so shared out between head and body after the build: share(P) is the head's part, so
    that a long mane bends as the head bows, where on one bone it would swing up like a pole."""
    at = len(b.k.surfaces[b.k.name][0]); head, body = ob.vertex_groups["head"], ob.vertex_groups["body"]
    for p in parts:
        n = len(p["V"])
        if p["name"].startswith(names):
            for i, w in enumerate(np.round(share(p["V"]), 3).tolist()):
                head.remove([at + i]); body.remove([at + i])
                if w > 0.01:
                    head.add([at + i], w, "REPLACE")
                if w < 0.99:
                    body.add([at + i], 1 - w, "REPLACE")
        at += n


EYE = [(-1.0, -0.6), (-0.6, 0.05), (-0.05, 0.5), (0.5, 0.72), (1.0, 0.62), (0.85, 0.0), (0.45, -0.55), (-0.1, -0.76), (-0.6, -0.8)]


def look(u, v):
    q = np.hypot((u + 0.02) / 0.66, (v - 0.02) / 0.88)
    C = np.tile(srgb("#F4FAFF"), (len(u), 1)); C[q < 1] = srgb("#6E8FB4"); C[q < 0.55] = srgb(INK)
    C[np.hypot((u + 0.2) / 0.17, (v - 0.26) / 0.2) < 1] = 1
    return C


def suiseiren(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_head(b)
    tree = b.skin(0.0082)
    add_marks(b, tree); add_fur(b); add_streamers(b); add_mane(b); add_crown(b); add_tail(b); add_mist(b)
    parts = [p for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(voxel=0.0082, smooth=4, band=0.005, wband=0.05)
    ease(b, ob, parts, ("mane", "drip"), lambda P: 1 - np.clip((P[:, 1] + 0.27) / 0.33, 0, 1) ** 0.9)
    E = []
    for s in (1, -1):
        n = unit(0.72 * s, -0.68, 0.1); p = h(0.55 * s, -0.68, 0.14)
        E.append((steady(k, p, n, reach=0.0025), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0325, 0.0235), EYE, look, BLUE, INK, rimwide=1.22, shut=1.0, line=0.2 if state == "Squeeze" else 0.3))
    k.export(out)


if __name__ == "__main__":
    suiseiren(*args())
