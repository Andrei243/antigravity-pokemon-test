# Frostbride (No. 2478 of our own, grown from Froslass) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/frostbride.py -- <the export's Frostbride.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2478-Frostbride.jpg): Froslass grown into a bride of the snow: a pale
# mask of a face with violet eyes, a light crown of ice crystals with a slender curling horn at each temple; from under it
# long waving locks of snow for hair that stream out behind; a white and lavender kimono, open at the throat and down the front over a body of ice,
# whose wide sleeves and hem turn to driven snow; Froslass's red sash knotted at the waist, its loops at the hips and its
# two ends falling to the ground in torn curls. No feet: it floats.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, srgb, unit, spline, outward, inside, smoothstep, sibling, args

ux = sibling("uxinous")
Bird, ramp, lobe, streamer, Face, cutout, lay_eyes = ux.Bird, ux.ramp, ux.lobe, ux.streamer, ux.Face, ux.cutout, ux.lay_eyes
share = sibling("carillone").share
tress = sibling("majesthound").tress

FACE, FACEDK, ICE, ICEDK, ICELT = "#E3EEF7", "#A9B6D8", "#B4D2EA", "#7FA9D0", "#DDF0FA"
ROBE, ROBEDK, LAV, LAVDK = "#DAD3EE", "#AC9FD2", "#A596CC", "#7F70AC"
SNOW, SNOWLT, SNOWDK, DEEP = "#C2D6EC", "#EDF5FC", "#8CA4C8", "#7288B0"
RED, REDLT, REDDK, INK = "#B02A48", "#CC4460", "#761A34", "#241A44"
CROWN = ("#D8F2FA", "#9CCFE8", "#74AED4", "#5086B8")          # bluer than the hair, so that the shiny can part the two
VIOLET = "#5A3E9E"

C = np.array([0, -0.02, 0.868])
SNOWS = (SNOWLT, SNOW, SNOWDK)


# ---- the kimono's own shape -------------------------------------------------------------------------------------------------
Z = [0.62, 0.55, 0.46, 0.36, 0.27, 0.2]
RX = [0.062, 0.085, 0.108, 0.13, 0.16, 0.19]


def skirt(a, z, lift=0.0):
    """A place on the skirt: a degrees from the front toward +X, at a height; it drifts to +X and back as it falls."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); q = np.radians(a)
    r = np.interp(z, Z[::-1], RX[::-1]); d = np.clip((0.56 - z) / 0.36, 0, 1.3)
    r = r * (1 + 0.075 * d * np.cos(9 * q + 0.8)) + lift
    return np.stack([r * np.sin(q) + 0.05 * d ** 1.7, 0.004 - 0.92 * r * np.cos(q) + 0.055 * d ** 1.6, z], -1)


def grid(b, name, G, outer, inner, bone, thick=0.011):
    """A thick cloth over a grid of places, a colour a place on each of its sides."""
    nu, nv = G.shape[:2]; V, F = sheet(lambda u, v: G, nu, nv, thick); m = nu * nv
    d = lambda P: np.linalg.norm(P[:, :2] - G[..., :2].reshape(-1, 2).mean(0), axis=1).mean()
    A, B = outer.reshape(-1, 3), inner.reshape(-1, 3)
    b.add(name, outward((V, F)), None, bone, tint=np.vstack([A, B] if d(V[:m]) >= d(V[m:]) else [B, A]), fuse=False, surface="cloth")


def mix(a, c, t):
    t = np.asarray(t, float)[..., None]
    return (srgb(a) if isinstance(a, str) else a) * (1 - t) + (srgb(c) if isinstance(c, str) else c) * t


def drift(b, name, curves, bone, seed, tear=0.3, ripple=0.011, thick=0.012, nv=34, per=9, waves=2.2):
    """
    A sheet of driven snow: one surface through curves (its folds, in order from edge to edge, each run from its root to
    its end), rippled more the further it blows, torn at its end into tongues that keep most of their valleys.
    """
    rs = np.random.RandomState(seed); K = np.array([spline(c, n=nv) for c in curves]); m = len(curves)
    G = np.stack([spline(K[:, j], per=per) for j in range(nv)], 1); nu = len(G); x = np.arange(nu) / per
    # how far each column runs: long at the folds and at a few places between, in points of uneven length
    knots = np.arange(0, m - 1 + 0.01, 0.5); reach = np.where(np.arange(len(knots)) % 2 == 0, 1.0 - 0.1 * rs.rand(len(knots)), 1.0 - tear * (0.7 + 0.5 * rs.rand(len(knots)))); reach[[0, -1]] = 1 - tear * 0.5
    i = np.clip((x / 0.5).astype(int), 0, len(knots) - 2); w = x / 0.5 - i; up = reach[i + 1] > reach[i]; w = np.where(up, w ** 1.35, 1 - (1 - w) ** 1.35)
    L = reach[i] * (1 - w) + reach[i + 1] * w; v = np.linspace(0, 1, nv); H = np.empty_like(G)
    for a in range(nu):
        for d in range(3):
            H[a, :, d] = np.interp(v * L[a], v, G[a, :, d])
    N = lambda Q: (lambda n: n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9))(np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)))
    X, Y = np.meshgrid(x, v, indexing="ij"); fold = 0.7 * np.cos(2 * np.pi * X + 1.6 * np.sin(waves * 2.4 * Y + X)) + 0.3 * np.cos(waves * 6 * Y + 2.1 * X)
    H = H + N(H) * (ripple * fold * smoothstep(0.02, 0.4, Y))[..., None]; n = N(H)
    def tone(s):
        q = (s * n) @ ux.LIGHT + 0.3 * s * fold * smoothstep(0.02, 0.4, Y); c = ramp(q.ravel(), [(-1, SNOWDK), (-0.35, SNOWDK), (0.2, "#AEC6E2"), (0.7, SNOW), (1.0, "#D6E5F4"), (1.25, SNOWLT)]).reshape(nu, nv, 3)
        c[:, -1:] = srgb(SNOWLT)
        return c.reshape(-1, 3)
    V, F = sheet(lambda a, c: H, nu, nv, thick)
    side = 1 if ((V[:nu * nv] - H.reshape(-1, 3)) * n.reshape(-1, 3)).sum() > 0 else -1
    b.add(name, outward((V, F)), None, bone, tint=np.vstack([tone(side), tone(-side)]), fuse=False, surface="skin")


def add_body(b):
    b.add("head", ell(C, (0.086, 0.08, 0.088)), FACE, "head")
    b.add("cheeks", ell(C + (0, -0.016, -0.032), (0.071, 0.064, 0.054)), FACE, "head")
    b.add("chin", tube([C + (0, -0.026, -0.05), C + (0, -0.036, -0.076)], [0.046, 0.026]), FACE, "head")
    b.add("nose", tube([C + (0, -0.076, -0.006), C + (0, -0.084, -0.03)], [0.007, 0.0105]), FACE, "head")
    b.add("neck", tube([(0, -0.004, 0.72), (0, -0.01, 0.8)], [0.034, 0.029]), ICE, "body")
    b.add("chest", ell((0, -0.004, 0.695), (0.092, 0.056, 0.05)), ICE, "body")
    b.add("trunk", tube([(0, 0, 0.69), (0, 0.002, 0.63), (0, 0.004, 0.55)], [0.058, 0.048, 0.054]), ICE, "body")
    for s in (1, -1):
        b.add(f"leg{s}", tube([(0.024 * s, -0.012, 0.55), (0.032 * s, -0.042, 0.44), (0.034 * s + 0.01, -0.05, 0.33), (0.03 * s + 0.03, -0.03, 0.225), (0.022 * s + 0.05, -0.01, 0.165)], [0.036, 0.046, 0.039, 0.026, 0.008]), ICE, "tail")
    b.paint(lambda P: 0.65 * inside(P[:, 2] - 0.8, 0.02) * inside(0.755 - P[:, 2], 0.03), ICEDK, on=["neck"])


def add_face(b, f):
    z = C[2]; sc = 0.0013; at = lambda u, v, l: f.at(np.asarray(u) / sc, v, l)
    # the mask's edge: one pale shadow down the jaw
    J = [(48, -0.022), (62, 0.0), (72, 0.0), (66, -0.04), (44, -0.066), (30, -0.078), (36, -0.05)]
    for s in (1, -1):
        b.add(f"jawline{s}", cutout(at, [(a * s * sc, z + h) for a, h in J], 0.0015, 0.007, 0.01), "#C4D2EA", "head", fuse=False, surface="skin")
    L = [(-13, -0.0525), (-5, -0.0485), (0, -0.05), (5, -0.0485), (13, -0.0525), (6, -0.0585), (0, -0.06), (-6, -0.0585)]
    b.add("lips", cutout(at, [(a * sc, z + h) for a, h in L], 0.0025, 0.007, 0.006), "#6C80B4", "head", fuse=False, surface="skin")


def ice(b, name, root, tip, r, bone="head", n=5, waist=0.3, turn=0.3, flat=1.0):
    """A crystal: six or so sides from its root to a point, every facet its own tone of ice."""
    root, tip = np.array(root, float), np.array(tip, float); d = tip - root; w = unit(*d); e1 = unit(*np.cross(w, (0.2, -1, 0.1))); e2 = np.cross(w, e1)
    P = [tip] + [root + d * t + r * g * (math.cos(q) * e1 + math.sin(q) * e2 * flat) for t, g in ((0, 0.8), (waist, 1.0), (0.7, 0.56)) for q in 2 * math.pi * np.arange(n) / n + turn]
    V, F = hull(np.array(P), merge=5); Q, G, K = [], [], []
    for q in F:
        nr = unit(*np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]])); g = nr @ unit(-0.35, -0.6, 0.7)
        G.append(list(range(len(Q), len(Q) + len(q)))); Q += [V[i] for i in q]; K += [srgb(CROWN[0 if g > 0.72 else 1 if g > 0.3 else 2 if g > -0.25 else 3])] * len(q)
    b.add(name, (np.array(Q), G), None, bone, tint=np.array(K), fuse=False, surface="shell")


def add_crown(b):
    c = C + (0, 0.004, 0); on = lambda a, r, z: c + np.array([r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)), z])
    # the band: a ring of ice whose lower edge is cut in points over the brow
    u, v = np.meshgrid(np.linspace(0, 1, 97), np.linspace(0, 1, 4), indexing="ij"); a = 360 * u + 180; q = np.radians(a)
    saw = np.abs(((a / 24) % 1) * 2 - 1); r = 0.0845 + 0.004 * np.sin(np.pi * v)
    G = np.stack([c[0] + r * np.sin(q), c[1] - r * np.cos(q), c[2] + 0.078 - (0.018 + 0.016 * saw) * (1 - v)], -1)
    K = mix(CROWN[1], CROWN[2], np.abs(np.sin(q * 7.5)) * 0.9); K[:, 0] = srgb(CROWN[0])
    grid(b, "band", G, K, np.tile(srgb(CROWN[3]), (*u.shape, 1)), "head", 0.009)
    for i, (a, h, r, lean) in enumerate(((0, 0.232, 0.019, 0.004), (30, 0.158, 0.0135, 0.016), (-30, 0.158, 0.0135, 0.016), (58, 0.184, 0.014, 0.028), (-58, 0.17, 0.014, 0.028), (96, 0.13, 0.012, 0.026), (-96, 0.13, 0.012, 0.026), (140, 0.146, 0.0125, 0.02), (-140, 0.146, 0.0125, 0.02), (180, 0.168, 0.014, 0.014))):
        ice(b, f"spire{i}", on(a, 0.081, 0.055), on(a, 0.081 + lean, h), r, turn=0.3 + i)
    # the horns: out from the temples, then up in a curl, dripping
    T = (CROWN[0], CROWN[1], CROWN[3])
    lobe(b, "horn", [(0.062, -0.02, 0.925), (0.106, -0.018, 0.908), (0.137, -0.006, 0.928), (0.132, 0.0, 0.972), (0.121, 0.002, 1.01), (0.138, 0.0, 1.048), (0.166, 0.0, 1.074)], [0.015, 0.0165, 0.017, 0.0145, 0.011, 0.0075, 0.001], T, mirror=True, seg=10, n=30)
    for i, (x, y, z, l) in enumerate(((0.1, -0.017, 0.899, 0.034), (0.128, -0.008, 0.905, 0.046))):
        for s in (1, -1):
            ice(b, f"drip{i}{s}", (x * s, y, z + 0.012), (x * s, y, z - l), 0.008, n=4, waist=0.15)


def add_hair(b):
    """Snow for hair: long locks from under the crown, each waving as it falls, all carried off behind and to her +X side."""
    b.add("scalp", outward(ell(C + (0, 0.022, 0.012), (0.087, 0.078, 0.09), sub=3)), SNOW, "head", fuse=False, surface="skin")
    PALE = [(0, "#98B2D4"), (0.2, "#B0C0E2"), (0.5, SNOW), (0.8, "#D8E7F6"), (1, SNOWLT)]
    def lock(i, a, end, wide, amp, turns, phase, tone=1.0, rise=0.03, thick=0.55, top=0.066):
        """From under the crown at a (degrees round from the front toward +X) to end, its tip flicked up; it waves in the hair's
        own face, more the further it falls."""
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); E = np.array(end, float); c = C + (0, 0.012, 0)
        p1 = c + o * 0.1 - (0, 0, 0.012); d = E - p1; out_ = unit(*(o * 0.6 + np.array([0.0, 0.8, 0.0])))
        L = spline([c + o * top + (0, 0, 0.06), p1, p1 + d * 0.36 + out_ * 0.03 + (0, 0, 0.012), p1 + d * 0.72 + out_ * 0.024, E, E + unit(d[0], d[1], 0) * 0.034 + (0, 0, rise * 0.8)], n=26)
        t = np.linspace(0, 1, 26); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, out_); S /= np.linalg.norm(S, axis=1, keepdims=True)
        w = amp * smoothstep(0.12, 0.6, t); L = L + S * (w * np.sin(2 * np.pi * turns * t + phase))[:, None] + out_ * (0.45 * w * np.cos(2 * np.pi * turns * t + phase + 0.6))[:, None]
        W = wide * np.array([0.62, 0.9, 1.0, 0.98, 0.9, 0.72, 0.44, 0.1])
        tress(b, f"veil{i}", L, W, W * thick, "head", stops=PALE, ridges=3, face=out_, n=44 if i >= 10 else 30, m=20 if i >= 10 else 16, seed=1.7 * i, deep=0.16, tone=tone)
    # the mane, a layer under and a layer over, longest on the wind's side
    for i, (a, E, w, ph) in enumerate(((78, (0.285, 0.13, 0.76), 0.044, 0.4), (112, (0.31, 0.185, 0.7), 0.05, 2.1), (146, (0.25, 0.215, 0.64), 0.052, 3.7), (180, (0.155, 0.215, 0.595), 0.052, 5.2), (214, (0.06, 0.18, 0.59), 0.05, 0.9), (248, (-0.03, 0.135, 0.605), 0.047, 2.6), (280, (-0.095, 0.075, 0.655), 0.04, 4.4))):
        lock(i, a, E, w, 0.021, 1.15, ph, 0.88)
    for i, (a, E, w, ph, r) in enumerate(((62, (0.33, 0.13, 0.815), 0.032, 1.2, 0.05), (90, (0.385, 0.185, 0.755), 0.038, 3.3, 0.03), (120, (0.36, 0.225, 0.675), 0.04, 5.0, 0.045), (150, (0.29, 0.25, 0.6), 0.042, 0.5, 0.02), (178, (0.205, 0.25, 0.545), 0.042, 2.2, 0.04), (206, (0.11, 0.225, 0.53), 0.04, 4.0, 0.015),
                                          (234, (0.02, 0.18, 0.545), 0.038, 5.7, 0.035), (262, (-0.06, 0.12, 0.575), 0.035, 1.6, 0.02), (290, (-0.13, 0.05, 0.63), 0.03, 3.1, 0.03))):
        lock(i + 10, a, E, w, 0.0275, 1.35, ph, (1.04, 0.95)[i % 2], rise=r, top=0.072)


def add_robe(b):
    # the bodice: off the shoulders, open to the breastbone
    u, v = np.meshgrid(np.linspace(0, 1, 73), np.linspace(0, 1, 9), indexing="ij"); a = 360 * u + 180; q = np.radians(a)
    f = np.abs((a - 360 + 180) % 360 - 180)
    hi = np.interp(f, [0, 14, 40, 75, 180], [0.672, 0.69, 0.722, 0.738, 0.742]); z = hi + (0.628 - hi) * v
    r = np.interp(z, [0.625, 0.655, 0.69, 0.725, 0.745], [0.058, 0.075, 0.103, 0.116, 0.108]); d = np.interp(z, [0.625, 0.655, 0.69, 0.725, 0.745], [0.057, 0.071, 0.082, 0.074, 0.066])
    G = np.stack([r * np.sin(q), 0.002 - d * np.cos(q), z], -1)
    grid(b, "bodice", G, mix(ROBE, ROBEDK, np.clip(v * 0.7 + 0.3 * np.cos(6 * q), 0, 1)), np.tile(srgb(LAVDK), (*u.shape, 1)), "body", 0.011)
    # the collar: a broad lavender band round the shoulders, its ends crossed over the breast
    st = [(0, LAV), (1, LAV)]; W = [0.036, 0.046, 0.05, 0.05, 0.046, 0.036]
    for i, s in enumerate((1, -1)):
        o = 0.006 if s > 0 else 0.0
        streamer(b, f"collar{i}", [(-0.036 * s, -0.074 - o, 0.647), (0.022 * s, -0.09 - o, 0.69), (0.082 * s, -0.064, 0.732), (0.114 * s, -0.012, 0.756), (0.09 * s, 0.05, 0.762), (0.0, 0.072, 0.76)], W, [0.009], st, "body", face=(0.0, -1, 0.45), dark=0.74, n=40)
    # the skirt, parted in front over the ice, white at the waist and snow at its torn hem
    def panel(name, a0, a1, z1, tones, lining, lift, nu, seed, jag, nv=18):
        rs = np.random.RandomState(seed); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
        w = np.clip(v * 1.15, 0, 1); a = (a0[0] + (a0[1] - a0[0]) * w) * (1 - u) + (a1[0] + (a1[1] - a1[0]) * w) * u
        teeth = np.interp(np.arange(nu), np.arange(0, nu + 3, 3), np.where(np.arange(len(np.arange(0, nu + 3, 3))) % 2, 0.12, 1.0) * (0.55 + 0.45 * rs.rand(len(np.arange(0, nu + 3, 3)))))[:, None]
        z = 0.625 + (z1 - jag * teeth - 0.625) * v
        G = skirt(a, z, lift); q = np.radians(a); fold = np.cos(9 * q + 0.8)
        K = ramp(v.ravel(), tones).reshape(nu, nv, 3) * (1 - 0.2 * np.clip(-fold, 0, 1) * v ** 0.6)[..., None]
        L = ramp(v.ravel(), lining).reshape(nu, nv, 3); grid(b, name, G, K, L, "body", 0.011)
    panel("lowunder", (2, 26), (358, 333), 0.225, [(0, SNOWDK), (0.6, SNOWDK), (1, SNOW)], [(0, DEEP), (1, SNOWDK)], -0.02, 91, 5, 0.075)
    panel("lowrobe", (1, 33), (358, 326), 0.31, [(0, ROBE), (0.3, "#CFC6E8"), (0.52, "#BFC0E4"), (0.7, SNOW), (0.93, SNOW), (1, SNOWLT)], [(0, LAVDK), (0.5, SNOWDK), (1, SNOWDK)], 0.0, 121, 3, 0.07)
    # the snow it turns into: tongues that hang from the hem, and a train that blows off to her +X side
    T = (SNOWLT, SNOW, SNOWDK)
    for i, (a, z, L, w) in enumerate(((-58, 0.33, 0.17, 0.024), (-84, 0.31, 0.15, 0.026), (-112, 0.32, 0.16, 0.026), (-140, 0.31, 0.16, 0.028), (-168, 0.32, 0.17, 0.028), (165, 0.31, 0.16, 0.028), (140, 0.31, 0.15, 0.026), (-39, 0.3, 0.14, 0.02), (43, 0.31, 0.15, 0.022), (62, 0.31, 0.16, 0.026))):
        P = [skirt(a, z, -0.004), skirt(a, z - L * 0.35, 0.006), skirt(a + 5, z - L * 0.7, 0.012), skirt(a + 11, max(z - L, 0.2), 0.02) - (0, 0, max(0.2 - (z - L), 0))]
        lobe(b, f"lowtongue{i}", P, [w * 0.8, w, w * 0.7, 0.001], T, axis=skirt(a, z, 1.0) - skirt(a, z), f=0.5, seg=8, n=16)
    drift(b, "lowtrain", [[(0.105, -0.02, 0.4), (0.18, 0.03, 0.36), (0.265, 0.09, 0.335), (0.35, 0.145, 0.33), (0.42, 0.19, 0.365)], [(0.11, 0.02, 0.37), (0.195, 0.07, 0.315), (0.285, 0.12, 0.28), (0.36, 0.165, 0.265), (0.405, 0.19, 0.285)],
                          [(0.105, 0.06, 0.34), (0.185, 0.11, 0.27), (0.265, 0.155, 0.225), (0.33, 0.185, 0.2), (0.375, 0.205, 0.212)], [(0.085, 0.09, 0.32), (0.155, 0.145, 0.235), (0.225, 0.19, 0.185), (0.28, 0.215, 0.16), (0.32, 0.225, 0.165)],
                          [(0.04, 0.12, 0.32), (0.085, 0.18, 0.24), (0.14, 0.225, 0.185), (0.185, 0.25, 0.155), (0.22, 0.255, 0.155)]], "body", 9, tear=0.26)


def add_sleeves(b):
    A = [(0, "#EAE5F6"), (0.45, ROBE), (0.8, ROBEDK), (0.975, LAV), (0.98, DEEP), (1, DEEP)]
    streamer(b, "sleeveR", [(0.088, 0.0, 0.722), (0.135, -0.012, 0.668), (0.178, -0.026, 0.6), (0.216, -0.036, 0.53), (0.244, -0.04, 0.475)], [0.062, 0.076, 0.11, 0.158, 0.186], [0.066, 0.068, 0.078, 0.088, 0.088], A, "armR", face=(0.2, -0.95, 0.25), dark=0.7, n=40)
    streamer(b, "sleeveL", [(-0.088, 0.0, 0.722), (-0.13, -0.014, 0.665), (-0.165, -0.032, 0.595), (-0.19, -0.05, 0.52), (-0.202, -0.06, 0.465)], [0.062, 0.076, 0.108, 0.146, 0.162], [0.066, 0.068, 0.078, 0.088, 0.088], A, "armL", face=(-0.2, -0.95, 0.25), dark=0.7, n=40)
    # what drives out of the right sleeve streams away from her, what falls out of the left hangs
    drift(b, "flurryR", [[(0.262, -0.036, 0.53), (0.315, -0.02, 0.515), (0.365, 0.01, 0.525), (0.415, 0.035, 0.515), (0.45, 0.055, 0.545)], [(0.255, -0.044, 0.5), (0.315, -0.036, 0.475), (0.375, 0.0, 0.47), (0.435, 0.035, 0.445), (0.478, 0.062, 0.46)],
                         [(0.23, -0.05, 0.495), (0.28, -0.05, 0.44), (0.34, -0.022, 0.42), (0.395, 0.01, 0.395), (0.43, 0.032, 0.405)], [(0.19, -0.05, 0.5), (0.225, -0.055, 0.425), (0.27, -0.04, 0.375), (0.315, -0.015, 0.35), (0.35, 0.002, 0.362)]], "armR", 12, tear=0.3, ripple=0.012)
    drift(b, "flurryL", [[(-0.145, -0.06, 0.5), (-0.155, -0.075, 0.43), (-0.14, -0.085, 0.37), (-0.118, -0.09, 0.325), (-0.09, -0.092, 0.318)], [(-0.185, -0.07, 0.5), (-0.2, -0.085, 0.415), (-0.192, -0.09, 0.34), (-0.165, -0.092, 0.28), (-0.13, -0.092, 0.262)],
                         [(-0.225, -0.066, 0.5), (-0.256, -0.076, 0.42), (-0.252, -0.08, 0.34), (-0.228, -0.08, 0.275), (-0.195, -0.08, 0.245)], [(-0.262, -0.052, 0.5), (-0.302, -0.054, 0.42), (-0.304, -0.054, 0.345), (-0.286, -0.054, 0.285), (-0.255, -0.054, 0.262)]], "armL", 21, tear=0.26, ripple=0.012)
    wisp = lambda key, i, p, w: lobe(b, f"flurry{key}{i}", p, [w * 0.6, w, w * 0.6, 0.001], SNOWS, bone="arm" + key, axis=(0.25, -0.9, 0.3), f=0.6, seg=8, n=20)
    wisp("R", 1, [(0.3, -0.03, 0.51), (0.352, 0.0, 0.545), (0.405, 0.02, 0.553), (0.428, 0.03, 0.592)], 0.016)
    wisp("L", 1, [(-0.28, -0.06, 0.45), (-0.33, -0.056, 0.4), (-0.325, -0.056, 0.34), (-0.345, -0.056, 0.3)], 0.014)


def add_sash(b):
    u, v = np.meshgrid(np.linspace(0, 1, 61), np.linspace(0, 1, 9), indexing="ij"); q = 2 * np.pi * u + np.pi
    r = 0.068 + 0.004 * np.sin(np.pi * v) + 0.0035 * np.cos(v * 6 * np.pi)
    G = np.stack([r * np.sin(q), 0.002 - 0.96 * r * np.cos(q), 0.597 + 0.062 * v], -1)
    grid(b, "sashband", G, mix(REDDK, REDLT, 0.5 + 0.42 * np.cos(v * 6 * np.pi)), np.tile(srgb(REDDK), (*u.shape, 1)), "body", 0.011)
    b.add("knot", outward(ell((-0.014, -0.081, 0.626), (0.026, 0.02, 0.026), rot=(0, 12, 0), sub=3)), REDLT, "body", fuse=False, surface="cloth")
    on = lambda a, z, l=0.014: skirt(a, z, l)
    S = [(0, RED), (0.5, RED), (0.8, "#BC3450"), (1, REDDK)]
    band = lambda name, p, w, tw=None, n=60: streamer(b, name, p, w, [0.0095], S, "body", twist=tw, dark=0.6, n=n)
    # the loops that hang at the hips and go round behind
    band("lowloopR", [(-0.004, -0.1, 0.617), on(34, 0.55), on(62, 0.48, 0.02), on(84, 0.455, 0.028), on(120, 0.5, 0.018), on(150, 0.57, 0.012), (0.03, 0.082, 0.62)], [0.03, 0.036, 0.042, 0.044, 0.04, 0.034, 0.03])
    band("lowloopL", [(-0.02, -0.1, 0.617), on(-26, 0.545), on(-54, 0.475, 0.022), on(-86, 0.455, 0.028), on(-122, 0.5, 0.018), on(-150, 0.57, 0.012), (-0.03, 0.082, 0.62)], [0.03, 0.036, 0.042, 0.044, 0.04, 0.034, 0.03])
    # the two ends: down over the robe to the ground, blown out at the last
    band("lowendR", [(-0.002, -0.102, 0.612), on(26, 0.53), on(46, 0.43, 0.014), on(55, 0.33, 0.02), (0.262, -0.08, 0.245), (0.262, -0.12, 0.178), (0.19, -0.16, 0.145), (0.11, -0.178, 0.144), (0.06, -0.18, 0.166)], [0.026, 0.03, 0.034, 0.038, 0.042, 0.048, 0.054, 0.04, 0.002], [0, 0, 0, 0, 15, 20, 0, 0, 0], 76)
    band("lowendL", [(-0.026, -0.102, 0.612), on(-26, 0.52), on(-44, 0.42, 0.014), on(-54, 0.33, 0.02), (-0.16, -0.12, 0.255), (-0.186, -0.13, 0.2), (-0.235, -0.13, 0.192), (-0.29, -0.115, 0.222), (-0.318, -0.108, 0.25)], [0.026, 0.03, 0.033, 0.036, 0.04, 0.046, 0.05, 0.036, 0.002], None, 76)
    for i, (p, w) in enumerate((([(0.215, -0.15, 0.156), (0.155, -0.174, 0.146), (0.095, -0.186, 0.139), (0.04, -0.188, 0.144), (0.0, -0.186, 0.166)], 0.04), ([(-0.205, -0.13, 0.186), (-0.26, -0.122, 0.177), (-0.315, -0.109, 0.186), (-0.355, -0.1, 0.216)], 0.036))):
        streamer(b, f"lowcurl{i}", p, [w * 0.8, w, w * 0.62, 0.002], [0.0095], S, "body", dark=0.6, n=24)


def add_cracks(b, tree):
    """The ice of her body: a few broad facets, paler and deeper, on the breast and down the legs."""
    at = ux.caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))
    for i, (O, c) in enumerate((([(-0.03, 0.54), (-0.012, 0.5), (-0.022, 0.42), (-0.036, 0.47)], ICELT), ([(0.012, 0.5), (0.034, 0.47), (0.03, 0.4), (0.016, 0.43)], ICEDK), ([(-0.03, 0.4), (-0.014, 0.37), (-0.016, 0.3), (-0.028, 0.34)], ICEDK), ([(0.03, 0.38), (0.046, 0.35), (0.046, 0.28), (0.034, 0.31)], ICELT),
                                  ([(-0.03, 0.722), (-0.008, 0.706), (-0.02, 0.69)], ICELT), ([(0.012, 0.724), (0.04, 0.722), (0.022, 0.704)], ICEDK))):
        b.add(f"lowfacet{i}" if i < 4 else f"facet{i}", cutout(at, O, 0.002, 0.007, 0.012), c, "tail" if i < 4 else "body", fuse=False, surface="shell")


EYE = [(-1.0, -0.34), (-0.5, 0.26), (0.05, 0.58), (0.6, 0.7), (1.14, 0.78), (0.96, 0.15), (0.55, -0.36), (0.0, -0.74), (-0.55, -0.8)]


def look(u, v):
    c = np.tile(srgb("#F4F2FF"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.6, (v - 0.0) / 0.9)
    c[q < 1] = srgb("#3A2478"); c[q < 0.82] = srgb(VIOLET); c[(q < 0.82) & (v < -0.2)] = srgb("#8E6CD6"); c[np.hypot((u + 0.02) / 0.2, v / 0.42) < 1] = srgb(INK)
    c[np.hypot((u + 0.22) / 0.13, (v - 0.26) / 0.2) < 1] = srgb("#FFFFFF")
    return c


def frostbride(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.0052); f = Face(tree, C)
    add_face(b, f); add_cracks(b, tree); add_crown(b); add_hair(b); add_robe(b); add_sleeves(b); add_sash(b)
    parts = [dict(q) for q in k.parts if not q["fuse"]]
    low = lambda P: 0.62 * smoothstep(0.52, 0.3, P[:, 2])                # how much what hangs goes with the tail's bone
    def weigh(P, W, bi):
        w = P[:, 2] < 0.58; g = low(P); W[w] = 0; W[w, bi["tail"]] = g[w]; W[w, bi["body"]] = 1 - g[w]
        return W
    k.weigh = weigh
    ob = b.build(voxel=0.0052, smooth=4, band=0.005, wband=0.03)
    share(b, ob, parts, ("low",), {"tail": low, "body": lambda P: 1 - low(P)})
    # the hair leaves the head's bone as it leaves the head
    far = lambda P: 0.7 * smoothstep(0.88, 0.7, P[:, 2])
    share(b, ob, parts, ("veil",), {"body": far, "head": lambda P: 1 - far(P)})
    for s, n in ((1, "R"), (-1, "L")):
        root = lambda P, s=s: np.maximum(smoothstep(0.085, 0.15, P[:, 0] * s), smoothstep(0.66, 0.58, P[:, 2]))
        share(b, ob, parts, ("sleeve" + n,), {"arm" + n: root, "body": lambda P, r=root: 1 - r(P)})
    E = ux.eye_places(k, f, 29, C[2] - 0.001, 0.02)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0275, 0.0185), EYE, look, "#D3DDEF", INK, rimwide=1.17, line=0.19, lift=0.003, rings=32, segs=112))
    k.export(out)


if __name__ == "__main__":
    frostbride(*args())
