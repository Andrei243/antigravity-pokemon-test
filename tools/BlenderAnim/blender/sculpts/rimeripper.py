# Rimeripper (No. 2461 of our own, grown from Weavile) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rimeripper.py -- <the export's Rimeripper.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2461-Rimeripper.jpg): Weavile grown tall and wild: a lean dark
# beast standing on bent legs, its fan of a crest parted into three red feathers whose ends are frozen white, two long
# ears swept back, pale ice eyes with a slit under a scowl, a smirk with one fang; its ruff a short cape of black fur,
# open on the breast and hung with rime; four claws of ice to a hand, each as long as its forearm; a brush of a tail
# that goes white toward its end.
# For others: talon (a bent ridged claw), tuft (a lock whose colour runs to its tip), plume (a notched feather).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, on_ell, frames, sibling, args

g = sibling("glacirune"); Bird, ramp, vane, lock, steady, lay_eyes = g.Bird, g.ramp, g.vane, g.lock, g.steady, g.lay_eyes
cutout = sibling("totemsight").cutout; Round = sibling("lickolossus").Round

COAT, COAT2, BLUE, BLUE2 = "#333A47", "#282E3A", "#46516B", "#59667F"
CAPE, CAPE2, RIME, ICE, SNOW = "#232833", "#2E3441", "#8CA9B8", "#BCD6E2", "#EAF6FA"
RED, RED2, RED3 = "#7E1C32", "#561224", "#972A42"
INK, EYE, EYE2 = "#0E1118", "#A8F2FC", "#E2FEFF"


def tuft(b, name, p, d, L, w, up, stops, bone, flick=0.14, thick=0.42, mirror=False):
    """A lock from p along d, up out of the fur it lies in, its colour running to its tip."""
    V, F = lock(p, d, L, w, w * thick, up=up, flick=flick)
    t = (V - np.array(p, float)) @ unit(*d) / L
    b.add(name, (V, F), None, bone, tint=ramp(t, stops), fuse=False, mirror=mirror)


def talon(b, name, pts, w, n, bone, stops, thick=0.72, mirror=False, m=9):
    """A claw along pts, w wide at its root, a ridge down its outer face n and its edges sharp."""
    P = spline(pts, n=m); t = np.linspace(0, 1, m); q = w / 2 * np.interp(t, [0, 0.12, 0.45, 0.8, 1], [0.72, 1.0, 0.88, 0.5, 0.02])
    (V, F), f, a, s = vane(P, q, q, n, 0.001)
    T, A, B = frames(P, face=n); i = np.repeat(np.arange(m), 6); h = np.tile([0.18, 1.0, 0.18, -0.12, -0.5, -0.12], m)
    V = P[i] + A[i] * (q[i] * a)[:, None] + B[i] * (q[i] * h * thick * 1.3)[:, None]
    C = ramp(f, stops) * np.tile([0.78, 1.0, 0.92, 0.7, 0.62, 0.6], m)[:, None]
    b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, mirror=mirror, surface="shell")


def plume(b, name, pts, wide, face, bone, stops, nicks=(), thick=0.02, tilt=0.0):
    """A feather along pts, its edges torn at nicks: (share of its length, side -1 or 1)."""
    m = 34; P = spline(pts, n=m); t = np.linspace(0, 1, m); w = np.interp(t, np.linspace(0, 1, len(wide)), wide)
    l, r = w.copy(), w.copy()
    for at, side in nicks:
        d = t - at; cut = np.where((d >= 0) & (d < 0.09), 0.4 * (1 - d / 0.09), 0)
        if side < 0:
            l *= 1 - cut
        else:
            r *= 1 - cut
    shp, f, a, s = vane(P, l, r, face, thick, tilt)
    C = ramp(f, stops); C[a == 0] *= 0.62; C[a > 0.5] *= 0.84
    b.add(name, shp, None, bone, tint=C, fuse=False, surface="fur")


BIG = 1.16
HC = np.array([0, -0.09, 0.805])


def h(x, y, z):
    return HC + np.array([x, y, z]) * BIG


def hr(x, y, z):
    return np.array([x, y, z]) * BIG


def add_body(k):
    k.add("pelvis", ell((0, 0.03, 0.41), (0.098, 0.088, 0.1)), COAT, "body")
    k.add("waist", ell((0, 0.005, 0.5), (0.088, 0.078, 0.1)), COAT, "body")
    k.add("chest", ell((0, -0.02, 0.598), (0.118, 0.096, 0.095)), COAT, "body")
    k.add("mantle", ell((0, 0.004, 0.622), (0.18, 0.12, 0.086), rot=(8, 0, 0)), CAPE, "body")
    k.add("neck", tube([(0, -0.01, 0.62), (0, -0.045, 0.7), (0, -0.072, 0.775)], [0.082, 0.069, 0.074]), COAT, "head")
    # bent legs: a full thigh, a short shin, a long foot
    k.add("thigh", tube([(0.075, 0.025, 0.4), (0.104, -0.025, 0.335), (0.136, -0.088, 0.262)], [0.082, 0.086, 0.062]), COAT, "leg{s}", mirror=True)
    k.add("shin", tube([(0.136, -0.088, 0.262), (0.148, -0.012, 0.18), (0.156, 0.045, 0.118), (0.158, 0.012, 0.055)], [0.06, 0.05, 0.04, 0.039]), COAT, "leg{s}", mirror=True)
    k.add("foot", ell((0.16, -0.032, 0.036), (0.052, 0.088, 0.036)), COAT, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.033, 0.0, 0.033)):
        k.add(f"toe{i}", ell((0.162 + dx, -0.095 + abs(dx) * 0.5, 0.031), (0.02, 0.038, 0.026)), COAT, "leg{s}", mirror=True)
    # the head: a wedge of a skull, broad cheeks, a short square muzzle
    k.add("head", ell(h(0, 0.012, 0.02), hr(0.1, 0.108, 0.082)), COAT, "head")
    k.add("cheek", ell(h(0.052, -0.02, -0.02), hr(0.056, 0.072, 0.052)), COAT, "head", mirror=True)
    k.add("muzzle", ell(h(0, -0.1, -0.03), hr(0.05, 0.062, 0.036)), COAT, "head")
    k.add("bridge", tube([h(0, -0.06, 0.03), h(0, -0.125, -0.008)], hr(0.038, 0.032, 0)[:2]), COAT, "head")
    k.add("chin", ell(h(0, -0.088, -0.056), hr(0.04, 0.05, 0.024)), COAT, "head")
    k.add("tailroot", tube(TAIL[:4], TR[:4]), COAT, "tail"); k.add("tailend", tube(TAIL[3:], TR[3:]), CAPE2, "tail")


TAIL = [(0.0, 0.07, 0.4), (0.05, 0.155, 0.325), (0.13, 0.245, 0.29), (0.21, 0.305, 0.335), (0.255, 0.33, 0.43), (0.275, 0.335, 0.52)]
TR = [0.05, 0.052, 0.056, 0.06, 0.057, 0.036]
BLACK = [(0, CAPE), (0.6, CAPE2), (1, "#3A4252")]
RIMED = [(0, CAPE), (0.56, CAPE2), (0.7, "#6E8797"), (0.8, ICE), (1, SNOW)]


RIMED2 = [(0, CAPE), (0.72, CAPE2), (0.86, "#6E8797"), (1, ICE)]


def add_tail(b):
    L = spline(TAIL, n=80); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, 6), TR)
    X, Y = np.array([0.0, 0, 1.0]), None; rs = np.random.RandomState(3); n = 0
    for r, t in enumerate(np.linspace(0.16, 0.95, 8)):
        i = int(t * 79); a = unit(*np.cross(T[i], (0.5, -0.8, 0.2))); c = np.cross(T[i], a); m = 8
        for j in range(m):
            q = 2 * math.pi * (j + 0.5 * (r % 2)) / m; o = a * math.cos(q) + c * math.sin(q)
            # frozen toward its end, and first along its outer side
            rim = np.interp(t, [0.2, 0.5, 0.75, 1], [-0.2, 0.25, 0.55, 0.95]) + 0.35 * (o @ unit(0.7, 0.3, -0.7)) + rs.uniform(-0.15, 0.15)
            tuft(b, f"brush{n}", L[i] + o * R[i] * 0.66, T[i] + o * (0.24 + 0.14 * rs.rand()), 0.165 * (0.8 + 0.35 * rs.rand()) * (1 - 0.25 * t), 0.058, o, RIMED if rim > 0.42 else BLACK, "tail", flick=0.11); n += 1
    for j, (dx, dz, l) in enumerate(((0.3, 1.0, 0.2), (0.62, 1.0, 0.15), (-0.05, 1.0, 0.15))):
        tuft(b, f"brushend{j}", L[-6], (dx, 0.0, dz), l, 0.07, (0.5, -0.8, 0), [(0, CAPE2), (0.3, RIME), (0.6, ICE), (1, SNOW)], "tail", flick=0.12)


def add_cape(b):
    """The cape: three rows of locks from the neck out over the shoulders, the lowest hung with rime, open on the breast."""
    rs = np.random.RandomState(8); C, R = np.array([0, 0.004, 0.622]), np.array([0.18, 0.12, 0.086])
    rows = [(-0.12, 20, 26, 0.135, 0.078, 0.34, RIMED), (0.38, 17, 30, 0.13, 0.076, 0.5, BLACK), (0.95, 13, 30, 0.1, 0.066, 0.75, BLACK)]
    for r, (e, n, a0, L, w, out_, st) in enumerate(rows):
        for i in range(n):
            a = math.radians(a0 + (360 - 2 * a0) * i / (n - 1) + (rs.uniform(-4, 4) if 0 < i < n - 1 else 0)); f = math.cos(a)
            p, nr = on_ell(C, R, (math.sin(a), -f, e)); o = unit(math.sin(a), -f, 0)
            l = L * rs.uniform(0.85, 1.15) * (1 + (0.75 if r == 0 else 0.4) * smoothstep(0.35, 0.95, -f)); down = 1.0
            d = o * out_ * (1 + 0.55 * abs(math.sin(a)) - 0.55 * smoothstep(0.3, 1.0, -f)) + (0, 0, -down)
            if r == 0 and (i % 3 == 1 or i in (0, n - 1)):
                l *= 0.8; st = RIMED2
            tuft(b, f"cape{r}_{i}", p - nr * 0.012, d, l, w * (1 + 0.2 * smoothstep(0.4, 1, -f)), nr, st, "body", flick=0.08 if f < -0.3 else 0.14, thick=0.4)
    # the collar stands up round the neck, white at its points
    for i in range(13):
        a = math.radians(32 + 296 * i / 12); f = math.cos(a); o = unit(math.sin(a), -f, 0)
        tuft(b, f"collar{i}", np.array([0, -0.012, 0.688]) + o * (0.072, 0.066, 0) + (0, 0, 0.012 * -f), o * 0.8 + (0, 0, 0.62), 0.088 * (1.1 if i % 2 else 0.85), 0.056, o + (0, 0, -0.3), RIMED if i % 2 or abs(f) < 0.4 else BLACK, "body", flick=0.1)
    # the two shoulders' points run out sharp, with ice hanging from them
    for s in (1, -1):
        tuft(b, f"point{s}", (0.085 * s, 0.045, 0.672), (0.85 * s, 0.6, -0.12), 0.14, 0.105, (0, 0, 1), RIMED, "body", flick=0.1)
        tuft(b, f"pointb{s}", (0.075 * s, 0.03, 0.682), (0.7 * s, 0.3, 0.35), 0.11, 0.07, (0, 0, 1), RIMED, "body", flick=0.1)
        for j, (t, l) in enumerate(((0.72, 0.05), (0.9, 0.034))):
            p = np.array((0.085 * s, 0.045, 0.68)) + unit(0.85 * s, 0.6, -0.12) * 0.14 * t
            tuft(b, f"drip{s}{j}", p, (0, 0, -1), l, 0.02, (0, -1, 0), [(0, ICE), (1, SNOW)], "body", flick=0.0, thick=0.8)


def add_arms(b):
    k = b.k
    k.add("upper", tube([(0.108, 0.0, 0.6), (0.166, 0.004, 0.535), (0.212, -0.012, 0.462)], [0.058, 0.05, 0.045]), COAT, "arm{s}", mirror=True)
    k.add("fore", tube([(0.215, -0.012, 0.462), (0.236, -0.07, 0.405), (0.246, -0.115, 0.36)], [0.046, 0.044, 0.042]), COAT, "arm{s}", mirror=True)
    k.add("hand", ell((0.248, -0.128, 0.342), (0.052, 0.046, 0.04)), COAT, "arm{s}", mirror=True)
    for i, (dx, y, L, sx) in enumerate(((-0.036, -0.15, 0.2, -0.05), (0.002, -0.164, 0.228, 0.04), (0.04, -0.148, 0.198, 0.15))):
        r = np.array([0.248 + dx, y, 0.342]); d = unit(sx, -0.42, -1)
        talon(b, f"claw{i}", [r + (0, 0.012, 0.022), r + d * L * 0.3 + (0, -0.012, 0), r + d * L * 0.68 + (0, -0.01, 0), r + d * L + (0, 0.014, 0)], 0.05, (0.25, -1, 0.35), "arm{s}", [(0, RIME), (0.2, "#A9C7D4"), (0.55, ICE), (1, SNOW)], mirror=True)
        k.add(f"knuckle{i}", ell(r + (0, 0.006, 0.006), (0.021, 0.022, 0.022)), COAT, "arm{s}", mirror=True)
    r = np.array([0.204, -0.128, 0.345])
    talon(b, "thumb", [r + (0.01, 0.005, 0.02), r + (-0.018, -0.02, -0.03), r + (-0.022, -0.035, -0.08), r + (-0.008, -0.04, -0.13)], 0.044, (-0.5, -1, 0.2), "arm{s}", [(0, RIME), (0.3, "#A9C7D4"), (0.6, ICE), (1, SNOW)], mirror=True)


def add_crest(b):
    """Three feathers from the brow, back over the crown: the middle one the longest; their faces look out to the front three-quarter."""
    st = [(0, RED2), (0.2, RED), (0.5, RED3), (0.6, "#8A5264"), (0.7, RIME), (0.86, ICE), (1, SNOW)]
    W = np.array([0.006, 0.02, 0.034, 0.04, 0.038, 0.03, 0.018, 0.001]) * BIG
    face = (0.42, -0.82, 0.3)
    for i, (P, big, nk) in enumerate((([(0.0, -0.075, 0.05), (0.01, -0.058, 0.13), (0.056, 0.0, 0.215), (0.15, 0.085, 0.29)], 1.1, ((0.42, 1), (0.55, -1), (0.66, 1))),
                                      ([(-0.012, -0.074, 0.052), (-0.055, -0.055, 0.12), (-0.066, -0.01, 0.196), (-0.022, 0.045, 0.268)], 0.8, ((0.5, 1),)),
                                      ([(0.014, -0.073, 0.05), (0.052, -0.042, 0.1), (0.118, 0.015, 0.152), (0.215, 0.085, 0.188)], 0.86, ((0.45, 1), (0.62, -1))))):
        plume(b, f"crest{i}", [h(*p) for p in P], W * big, face, "head", st, nk, thick=0.024)


def add_ears(b):
    """Long ears swept back and out, blue within, their lower edge ragged."""
    m = 26; P = spline([h(0.066, 0.02, 0.05), h(0.112, 0.07, 0.088), h(0.172, 0.135, 0.132), h(0.235, 0.2, 0.192)], n=m)
    t = np.linspace(0, 1, m); w = np.interp(t, [0, 0.15, 0.4, 0.75, 1], [0.034, 0.05, 0.046, 0.027, 0.001]) * BIG
    r = w * (1 - 0.28 * (((t * 6.5) % 1.0) * (t < 0.8)))
    shp, f, a, s = vane(P, w * 0.8, r, (0.25, -0.75, -0.5), 0.034)
    C = np.where((s > 0)[:, None], ramp(f, [(0, CAPE), (0.3, BLUE), (1, "#39435A")]), ramp(f, [(0, COAT), (1, COAT2)])); C[a < -0.5] = srgb(COAT)
    b.add("ear", shp, None, "head", tint=C, fuse=False, mirror=True)


def add_face(b, tree):
    k = b.k; on = Round(tree, y=HC[1])
    for s in (1, -1):
        # the pale mark over each eye's inner end
        O = [h(x * s, 0, z)[[0, 2]] for x, z in ((0.016, 0.03), (0.024, 0.052), (0.032, 0.066), (0.044, 0.056), (0.046, 0.036), (0.034, 0.025))]
        k.add(f"mark{s}", cutout(on.front, O, 0.004, 0.01, 0.012), BLUE2, "head", fuse=False)
        # the smirk, up to the cheek
        L = [on.front([h(x * s, 0, z)[0]], [h(x * s, 0, z)[2]], [0.001])[0] for x, z in ((0.0, -0.04), (0.018, -0.047), (0.038, -0.042), (0.054, -0.026), (0.064, -0.006))]
        k.add(f"lip{s}", tube(L, [0.005, 0.0055, 0.006, 0.006, 0.003], seg=8, per=4), INK, "head", fuse=False)
    p = on.front([h(0.036, 0, 0)[0]], [h(0, 0, -0.044)[2]], [0.002])[0]
    talon(b, "fang", [p + (0, 0.004, 0.006), p + (0.001, -0.004, -0.01), p + (0, 0, -0.03)], 0.02, (0.4, -1, 0), "head", [(0, ICE), (1, SNOW)])
    k.add("nose", ell(h(0, -0.152, -0.01), hr(0.024, 0.017, 0.016), deform=lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), INK, "head", fuse=False, surface="skin")
    # the cheeks' points
    for i, (x, y, z, d, L) in enumerate(((0.094, -0.012, -0.002, (1, 0.45, 0.28), 0.062), (0.092, 0.0, -0.03, (1, 0.5, -0.12), 0.066), (0.08, 0.005, -0.054, (0.8, 0.45, -0.6), 0.056))):
        tuft(b, f"jowl{i}", h(x, y, z) - unit(*d) * 0.03, d, L * BIG, 0.044 * BIG, (0.3, -1, 0.2), [(0, BLUE), (0.5, BLUE), (1, COAT)], "head", mirror=True)
    for i, (x, y, d) in enumerate(((0.03, 0.09, (0.3, 1, -0.6)), (0.0, 0.1, (0, 1, -0.7)), (0.055, 0.07, (0.6, 1, -0.6)))):
        tuft(b, f"nape{i}", h(x, y, -0.005), d, 0.09, 0.055, (0, 0.6, 1), BLACK, "head", mirror=x > 0)


SLIT = [(-1.0, -0.62), (-0.5, -0.1), (0.05, 0.36), (0.6, 0.74), (1.0, 0.98), (0.92, 0.3), (0.55, -0.42), (0.0, -0.82), (-0.6, -0.92)]


def look(u, v):
    f = np.clip(0.5 - v * 0.6, 0, 1)[:, None]; c = srgb(EYE) * (1 - f) + srgb(EYE2) * f
    c[(np.abs(u - 0.02) / 0.13) ** 2 + ((v + 0.12) / 0.62) ** 2 < 1] = srgb("#17324A")
    return c


def rimeripper(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(k)
    front = lambda P: P[:, 1] < 0.0
    k.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.33, 0.38, 0.47, 0.6, 0.72], [0.03, 0.062, 0.06, 0.064, 0.05]), 0.004) * inside(P[:, 1] + 0.01, 0.01) * (P[:, 2] < 0.76) * (P[:, 2] > 0.325), BLUE, on=["pelvis", "waist", "chest", "neck", "mantle"])
    # the lower face paler, the bridge dark
    q = lambda P: (P - HC) / BIG
    k.paint(lambda P: (lambda Q: inside(Q[:, 2] - np.interp(np.abs(Q[:, 0]), [0.0, 0.03, 0.05, 0.1], [-0.032, -0.03, 0.004, 0.012]), 0.004) * inside(Q[:, 1] + 0.0, 0.01))(q(P)), BLUE, on=["head", "cheek", "muzzle", "chin", "bridge"])
    tree = b.skin(0.0072, 4)
    add_tail(b); add_cape(b); add_crest(b); add_ears(b); add_face(b, tree)
    for i, dx in enumerate((-0.033, 0.0, 0.033)):
        r = np.array([0.162 + dx, -0.118 + abs(dx) * 0.5, 0.036])
        talon(b, f"toeclaw{i}", [r + (0, 0.015, 0.006), r + (dx * 0.15, -0.022, 0.002), r + (dx * 0.3, -0.052, -0.03)], 0.032, (0, -0.4, 1), "leg{s}", [(0, RIME), (0.4, ICE), (1, SNOW)], mirror=True)
    b.build(voxel=0.0072, smooth=4, band=0.008, wband=0.045)
    n = unit(0.42, -0.9, 0.14); p = h(0.05, -0.085, 0.012)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.002), n * (s, 1, 1)) for s in (1, -1)]
    k_eyes = lambda state: lay_eyes(k, state, E, (0.038, 0.0265), SLIT, look, COAT, INK if state in ("Open", "Fierce") else "#86B8C8", rimwide=1.26, line=0.15)
    k.eye_states(k_eyes)
    add_arms(b); b.build(name="arms", voxel=0.0072, smooth=4)
    k.export(out)


if __name__ == "__main__":
    rimeripper(*args())
