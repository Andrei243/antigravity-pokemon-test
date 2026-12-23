# Rhydon (No. 112) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rhydon.py -- <the export's Rhydon.glb> <out.glb>
# From its two pictures: a rhinoceros of stone stood up. Hips as wide as seven tenths of its height, great round thighs on
# short feet with three claws; a barrel of a belly in five pale scutes under a mantle of hide whose edge hangs over them;
# a broad skull with its jaw thrown open, the mouth's corner under the eye; two tall ears, a crest that points forward,
# a torn frill of rock at each side of the nape; a drill for a horn; thick arms held up and out, three claws a hand; and
# a tail as thick as the thigh, ringed like armour, that sweeps out to its left and lifts.
# rhydon(src, out, horn=(length, thickness)): the female's horn is smaller (rhydonf.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, slab, blade, boxy, inside, smoothstep, unit, srgb, spline, frames, torus, outward, args, sibling

g = sibling("glacirune"); ramp = g.ramp
eyes5 = sibling("pharaurum").eyes5
cast_on = sibling("pharaurum").cast_on
only = sibling("abyssaurus").only

GREY, GREYLT, GREYDK, SEAM = "#8893A2", "#9CA7B5", "#6B7686", "#3E4654"
PLATE = [(0, "#A89A82"), (0.25, "#C2B59C"), (1, "#D2C7B0")]
CLAW = [(0, "#B9C2BE"), (0.5, "#DCE3DF"), (1, "#EEF1EE")]
DRILL, GROOVE = "#BCAE97", "#5F5444"
MOUTH, TONGUE, INK = "#A94550", "#D9808A", "#1C1E26"

HC = np.array([0, -0.125, 0.63])


def add_body(b):
    A = lambda n, s, c=GREY, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("belly", ell((0, -0.02, 0.285), (0.19, 0.185, 0.19)))
    A("hips", ell((0, 0.04, 0.215), (0.205, 0.17, 0.14)))
    A("back", ell((0, 0.06, 0.4), (0.17, 0.14, 0.16)))
    A("mantle", ell((0, -0.035, 0.445), (0.205, 0.175, 0.098), rot=(-6, 0, 0)))
    A("nape", ell((0, 0.0, 0.53), (0.135, 0.13, 0.11)))
    A("thigh", ell((0.19, -0.015, 0.18), (0.112, 0.14, 0.15), rot=(0, -8, 0)), bone="leg{s}", mirror=True)
    A("shin", tube([(0.195, -0.02, 0.13), (0.205, -0.045, 0.088)], [0.095, 0.08]), bone="leg{s}", mirror=True)
    A("foot", ell((0.212, -0.085, 0.043), (0.086, 0.118, 0.052), deform=boxy(2.5)), bone="leg{s}", mirror=True)
    A("shoulder", ell((0.205, -0.035, 0.462), (0.088, 0.088, 0.09)), bone="arm{s}", mirror=True)
    A("fore", tube([(0.235, -0.05, 0.448), (0.3, -0.085, 0.462), (0.345, -0.13, 0.525), (0.362, -0.16, 0.578)], [0.068, 0.07, 0.074, 0.066], seg=20), bone="arm{s}", mirror=True)
    A("elbow", torus((0.272, -0.068, 0.454), (0.9, -0.38, 0.12), 0.0675, 0.0042, seg=40, rseg=8), SEAM, bone="arm{s}", mirror=True, fuse=False)
    b.paint(lambda P: 0.55 * inside(P[:, 2] - 0.012, 0.01), GREYDK)


def hem(x):
    """The mantle's lower edge: it hangs lowest at the middle and in a lap over each side."""
    x = np.abs(x); return 0.372 + 0.022 * np.cos(x / 0.17 * 2 * math.pi) * (x < 0.17) - 0.02 * (x >= 0.17) - 0.02 * smoothstep(0.1, 0.2, x) + 0.02


def plate(b, name, at, low, high, x0, x1, lift, thick, stops, rim=0.0, nu=33, nv=7):
    """A lapped plate cast on the trunk from the front: low(x) and high(x) its two edges, x0 and x1 its half width at each."""
    def mid(u, v):
        q = 2 * u - 1; X = q * (x0 + (x1 - x0) * v) * (1 - rim * (2 * v - 1) ** 4); Z = low(X) + (high(X) - low(X)) * v
        l = lift * (1 - 0.75 * smoothstep(0.45, 1, v)) * (1 - 0.6 * np.abs(q) ** 9) - thick / 2
        return at(X.ravel(), Z.ravel(), l.ravel()).reshape(X.shape + (3,))
    V, F = outward(sheet(mid, nu, nv, thick)); t = np.tile(np.tile(np.linspace(0, 1, nv), nu), 2); q = np.tile(np.repeat(np.linspace(-1, 1, nu), nv), 2)
    b.add(name, (V, F), None, "body", tint=ramp(t, stops) * (1 - 0.16 * np.abs(q) ** 3)[:, None], fuse=False, surface="shell")


def add_scutes(b):
    """Five pale plates across the belly, each lapping the one under it, and the mantle's edge lying over the first."""
    at = cast_on(only(b, ("belly", "hips")), (0, -1, 0.05))
    half = lambda z: 0.16 * float(np.sqrt(np.clip(1 - ((z - 0.265) / 0.19) ** 2, 0.05, 1)))
    Z = [0.42, 0.33, 0.272, 0.214, 0.156, 0.094]; sag = lambda x: 0.7 * x * x
    for i, (z1, z0) in enumerate(zip(Z, Z[1:])):
        plate(b, f"scute{i}", at, lambda x, z=z0: z + 0.0025 + sag(x), lambda x, z=z1: z + sag(x), half(z0 + 0.01), half(z1), 0.013, 0.014, PLATE, rim=0.04)
    at = cast_on(only(b, ("belly", "hips", "mantle", "back")), (0, -1, 0))
    plate(b, "lap", at, hem, lambda x: 0.452 + 0 * x, 0.182, 0.182, 0.02, 0.018, [(0, GREYDK), (0.12, GREYLT), (0.4, GREY), (1, GREY)], nu=61, nv=8)


def claw(b, tag, bone, p, d, L, r, droop=(0, 0, -1)):
    p, d, q = np.array(p, float), unit(*d), np.array(droop, float)
    V, F = outward(tube([p - d * L * 0.3, p + d * L * 0.25 - q * L * 0.04, p + d * L * 0.68 + q * L * 0.02, p + d * L + q * L * 0.2], [r, r, r * 0.66, 0.0015], seg=10, per=4)); t = np.clip((V - p) @ d / L, 0, 1)
    b.add(tag, (V, F), None, bone, tint=ramp(t, CLAW), fuse=False, mirror=True, surface="shell")


def add_claws(b):
    for i, q in enumerate((-0.055, 0.0, 0.055)):
        claw(b, f"toe{i}", "leg{s}", (0.214 + q * 1.05, -0.183 + abs(q) * 0.35, 0.036), (q * 5, -1, -0.1), 0.06, 0.0225)
    H, up = np.array([0.366, -0.168, 0.592]), unit(0.3, -0.45, 0.84)
    for i, (q, w) in enumerate(((-0.044, 0.0), (0.0, 0.012), (0.044, 0.0))):
        s = unit(0.86, 0.5, 0.0); claw(b, f"finger{i}", "arm{s}", H + s * q + up * (0.038 + w), up + s * q * 9, 0.056, 0.0205, droop=(-0.2, -1, 0))


GAPE = ell(HC + (0, -0.168, -0.095), (0.19, 0.135, 0.043), rot=(17, 0, 0))


def clean_lips(b, ob):
    """The kit colours a voxel round a carved hollow: outside the mouth itself the hide takes its own colour back."""
    c, r, a = HC + (0, -0.168, -0.095), np.array([0.19, 0.135, 0.043]), math.radians(17); n = len(b.k.surfaces[b.k.name][0]); me = ob.data
    V = np.array([v.co[:] for v in me.vertices[:n]]) - c; V = np.stack([V[:, 0], V[:, 1] * math.cos(a) + V[:, 2] * math.sin(a), V[:, 2] * math.cos(a) - V[:, 1] * math.sin(a)], 1)
    q = np.linalg.norm(V / r, axis=1); d = q * (q - 1) / (np.linalg.norm(V / r ** 2, axis=1) + 1e-9); m = inside(d - 0.0035, 0.002)[:, None]
    C = srgb(GREY) * (1 - m) + srgb(MOUTH) * m; data = me.color_attributes["Color"].data; near = np.abs(d) < 0.03
    for l in me.loops:
        if l.vertex_index < n and near[l.vertex_index]:
            o = data[l.index].color
            if o[0] > o[1] * 1.12 or m[l.vertex_index] > 0.5:
                data[l.index].color = (*C[l.vertex_index], 1)


# ---- the head -------------------------------------------------------------------------------------------------------------
def add_head(b):
    A = lambda n, s, c=GREY, **kw: b.add(n, s, c, "head", **kw)
    A("skull", ell(HC + (0, 0.01, 0.015), (0.138, 0.14, 0.12), deform=boxy(2.3)))
    A("snout", tube([HC + (0, -0.06, 0.0), HC + (0, -0.13, -0.022), HC + (0, -0.195, -0.044)], [0.108, 0.092, 0.07], seg=22))
    A("lip", ell(HC + (0.052, -0.135, -0.045), (0.052, 0.085, 0.036), rot=(12, 0, 0)), mirror=True)
    A("cheek", ell(HC + (0.092, -0.01, -0.075), (0.056, 0.095, 0.09)), mirror=True)
    A("jaw", ell(HC + (0, -0.088, -0.15), (0.106, 0.128, 0.043), rot=(12, 0, 0), deform=boxy(2.5)))
    A("chin", ell(HC + (0, -0.163, -0.164), (0.07, 0.056, 0.036)))
    A("brow", tube([HC + (0.028, -0.15, 0.036), HC + (0.075, -0.13, 0.052), HC + (0.118, -0.07, 0.078)], [0.014, 0.022, 0.018]), mirror=True)
    A("gape", GAPE, MOUTH, carve=True)
    A("tongue", ell(HC + (0, -0.105, -0.122), (0.064, 0.092, 0.02), rot=(12, 0, 0), sub=3), TONGUE, fuse=False, surface="skin")
    A("ear", blade([HC + (0.075, 0.005, 0.075), HC + (0.094, 0.018, 0.145), HC + (0.118, 0.052, 0.215), HC + (0.138, 0.09, 0.262)], [0.05, 0.043, 0.026, 0.004], (0.35, -0.85, 0.3), 0.5), mirror=True)
    A("crest", blade([HC + (0, 0.02, 0.095), HC + (0, -0.085, 0.142), HC + (0, -0.185, 0.182)], [0.066, 0.046, 0.006], (0, 0.3, 1), 0.55))
    b.paint(lambda P: 0.75 * inside(np.linalg.norm((np.abs(P) * (1, 0, 1) + P * (0, 1, 0) - (HC + (0.098, -0.03, 0.135))) * (1, 0.35, 0.5), axis=1) - 0.022, 0.012) * (P[:, 1] < HC[1] + 0.055), GREYDK, on=["ear"])
    # nostrils, a fang at each corner of the lip and a small one beside the snout's tip
    for s in (1, -1):
        A(f"nostril{s}", ell(HC + (0.024 * s, -0.252, -0.052), (0.0095, 0.007, 0.0065), rot=(0, 25 * s, 0), sub=2), INK, fuse=False)
        for j, (p, L) in enumerate((((0.084, -0.142, -0.056), 0.036),)):
            o = HC + np.array(p) * (s, 1, 1); A(f"fang{s}{j}", outward(tube([o + (0, 0, 0.012), o - (0, 0, L * 0.5), o - (-0.002 * s, -0.004, L)], [0.0125, 0.0095, 0.0015], seg=9, per=3)), "#ECEFEC", fuse=False, surface="shell")


FRILL = [(-0.03, -0.075), (-0.03, 0.065), (0.022, 0.078), (0.052, 0.118), (0.066, 0.078), (0.112, 0.098), (0.1, 0.052), (0.142, 0.032), (0.1, 0.004), (0.122, -0.04), (0.072, -0.038), (0.052, -0.085), (0.02, -0.06)]


def add_rocks(b):
    """The torn frill at each side of the nape and the plates down the spine: stone, flat of face."""
    V, F = slab(FRILL, HC + (0.112, 0.06, -0.012), (0.84, 0.54, 0.06), (0, 0.1, 1), 0.022)
    r = np.linalg.norm(V - (HC + (0.112, 0.06, -0.012)), axis=1); b.add("frill", (V, F), None, "head", tint=ramp(np.clip(r / 0.13, 0, 1), [(0, GREYDK), (0.5, GREY), (1, GREYLT)]), fuse=False, mirror=True, surface="shell")
    for i, (y, z, d, L, w) in enumerate(((0.13, 0.555, (0, 0.75, 0.66), 0.085, 0.055), (0.185, 0.455, (0, 0.88, 0.48), 0.095, 0.062), (0.2, 0.345, (0, 0.93, 0.36), 0.08, 0.055))):
        p, d = np.array([0, y, z]), unit(*d); u = unit(*np.cross((1, 0, 0), d))
        P = [p - d * 0.03 + (x, 0, 0) + u * v for x, v in ((-w * 0.6, 0), (w * 0.6, 0), (0, w), (0, -w), (-w * 0.45, w * 0.6), (w * 0.45, w * 0.6), (-w * 0.45, -w * 0.6), (w * 0.45, -w * 0.6))] + [p + d * L + u * w * 0.55, p + d * L * 0.55 + (w * 0.22, 0, 0), p + d * L * 0.55 - (w * 0.22, 0, 0)]
        V, F = hull(P, merge=4); C = np.zeros((len(V), 3))
        for f in F:
            n = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); C[f] = ramp([n @ unit(0.3, -0.2, 0.9)], [(-0.8, GREYDK), (0.2, GREY), (1, GREYLT)])[0]
        b.add(f"spine{i}", (V, F), None, "body", tint=C, fuse=False, surface="shell")


def turned(L, R, C, seg):
    """A round body along the line L, a radius and a colour a station; its ends drawn to points."""
    T_, X, Y = frames(L); a = np.linspace(0, 2 * math.pi, seg, endpoint=False); V = np.concatenate([(L[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None])).reshape(-1, 3), L[:1], L[-1:]]); n = len(L)
    F = [[i * seg + j, i * seg + (j + 1) % seg, i * seg + seg + (j + 1) % seg, i * seg + seg + j] for i in range(n - 1) for j in range(seg)] + [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    return outward((V, F)), a


def add_horn(b, long=1.0, wide=1.0):
    """The drill: a cone with one dark thread cut round it from root to point."""
    p, d = HC + (0, -0.192, 0.0), unit(0, -0.82, 0.57); L, r = 0.175 * long, 0.053 * wide; n, seg = 74, 30
    t = np.linspace(0, 1, n); P = p + d * ((t * 1.18 - 0.18) * L)[:, None]; R = r * np.clip(1 - t, 0.012, 1) ** 0.82
    (V, F), a = turned(P, R, None, seg); th = np.tile(a / (2 * math.pi), n); s = np.repeat(t, seg); q = np.abs(((s * 4.6 * long + th) % 1.0) - 0.5) * 2; cut = 1 - smoothstep(0.1, 0.26, q); cut[s > 0.93] = 0
    ax = np.repeat(P, seg, 0); V[:-2] = ax + (V[:-2] - ax) * (1 - 0.09 * cut)[:, None]
    C = srgb(DRILL)[None] * (1 - cut[:, None]) * np.interp(s, [0, 0.3, 1], [0.86, 1.0, 1.1])[:, None] + srgb(GROOVE)[None] * cut[:, None]
    b.add("horn", (V, F), None, "head", tint=np.concatenate([C, C[:1], C[-1:]]), fuse=False, surface="shell")


def add_tail(b):
    """A cone of rings, each a little wider at its hind edge than the next one's root, dark where they meet."""
    K = [(0, 0.05, 0.215), (0.015, 0.2, 0.2), (0.055, 0.31, 0.165), (0.13, 0.38, 0.165), (0.21, 0.4, 0.22), (0.28, 0.392, 0.305), (0.335, 0.375, 0.375)]
    L = spline(K, n=97); t = np.linspace(0, 1, 97); R = np.interp(t, np.linspace(0, 1, 7), [0.145, 0.142, 0.116, 0.092, 0.07, 0.044, 0.008]); C = np.tile(srgb(GREY), (97, 1))
    for i in range(1, 8):
        c = 0.17 + 0.108 * i; j = int(round(c * 96))
        if j > 93:
            break
        R[j] *= 0.95; C[j] = srgb(SEAM); R[j - 1] *= 1.02; R[j - 2] *= 1.018; C[j - 1] = srgb(GREYLT) * 0.94; C[j + 1] = srgb(GREYDK); C[j + 2] = srgb(GREYDK) * 0.5 + srgb(GREY) * 0.5
        R[j - 1:j] = R[j - 1:j]
    (V, F), a = turned(L, R, C, 28); C = np.repeat(C, 28, 0); C = np.concatenate([C, C[:1], C[-1:]])
    b.add("tail", (V, F), None, "tail", tint=C, fuse=False, surface="shell")


EYE = [(-1.0, -0.5), (-0.8, 0.02), (-0.2, 0.36), (0.45, 0.72), (0.95, 1.0), (1.0, 0.2), (0.72, -0.5), (0.1, -0.86), (-0.6, -0.84)]


def look(u, v):
    c = np.tile(srgb("#EFEDEA"), (len(u), 1)); d = np.hypot((u + 0.18) / 0.46, (v + 0.06) / 0.66)
    c[d < 1] = srgb("#C3242C"); c[d < 0.52] = srgb("#2A0A10"); c[np.hypot((u - 0.02) / 0.15, (v - 0.22) / 0.17) < 1] = 1.0
    return c


def rhydon(src, out, horn=(1.0, 1.0)):
    k = Kit(src, coat="shell"); b = g.Bird(k)
    add_body(b); add_scutes(b); add_claws(b); add_head(b); add_rocks(b); add_horn(b, *horn); add_tail(b)
    clean_lips(b, b.build(voxel=0.0088, smooth=4, band=0.006, wband=0.035))
    p, n = HC + (0.083, -0.12, 0.006), unit(0.62, -1, 0.1)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.034, 0.028), EYE, look, GREY, INK, rim=INK, rimwide=1.17, cut=(0.12, 0.5), shut=1.0, lw=0.22)
    k.export(out)


if __name__ == "__main__":
    rhydon(*args())
