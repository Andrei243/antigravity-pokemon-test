# Glacitusk (No. 2087 of our own, grown from Dewgong) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glacitusk.py -- <the export's Glacitusk.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2087-Glacitusk.jpg): Dewgong grown into a great bull of the ice. The
# sleek white body is a deep barrel, slate blue beneath and running to teal at the flippers and at a tail held up in a
# broad two-lobed fluke; the button of a horn is a long tusk of twisted ivory that leaves the brow forward and up, and
# two short tusks hang from the lip; round its neck lies a mantle of thick fur, falling to a point on the breast, with
# broken floes of ice frozen into it. The face is Dewgong's still: round, mild, with large dark eyes.
# It swims in the game, level and clear of the ground, as its export does.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, cord, srgb, inside, smoothstep, unit, eye_look, on_ell, spread, outward, sibling, args

lick = sibling("kirinine").lick
steady = sibling("tripluma").steady

WHITE, SLATE, PATCH, TEAL, TEAL2 = "#EAF1EC", "#8AAABB", "#A9D3D9", "#4B8E95", "#377780"
FUR, FUR2, FUR3, MUZZLE = "#E2F2F8", "#C9E2ED", "#B0CFDF", "#C9DFE1"
ICE, ICE2, ICE3, IVORY, IVORY2 = "#CBEBF3", "#A9D6E6", "#E6F8FB", "#EFE6CF", "#CDBC98"
NOSE, INK, EYE, SOCKET, EAR = "#4C4650", "#151A26", "#232C3C", "#9DB6C0", "#C9A6AA"

H, HR = np.array([0, -0.135, 0.54]), np.array([0.122, 0.122, 0.112])                  # the head
MC, MR = np.array([0, -0.015, 0.41]), np.array([0.205, 0.185, 0.175])                 # the mantle


def add_body(k):
    k.add("chest", ell((0, -0.05, 0.34), (0.18, 0.165, 0.185)), WHITE, "body")
    k.add("trunk", ell((0, 0.075, 0.295), (0.188, 0.215, 0.168)), WHITE, "body")
    k.add("loin", ell((0.005, 0.22, 0.25), (0.14, 0.15, 0.125)), WHITE, "body")
    k.add("waist", ell((0.002, 0.15, 0.275), (0.167, 0.19, 0.15)), WHITE, "body")
    k.add("neck", ell((0, -0.085, 0.46), (0.115, 0.11, 0.11)), WHITE, "head")
    T = [(0.005, 0.22, 0.245), (0.02, 0.335, 0.228), (0.045, 0.415, 0.285), (0.062, 0.45, 0.385), (0.07, 0.46, 0.46)]
    k.add("tail", tube(T, [0.125, 0.09, 0.066, 0.05, 0.04], seg=28, per=10), WHITE, "tail")
    # the fluke: two lobes that part like a Y, their faces before and behind, turned a little to the right
    a, up = unit(0.9, 0.42, 0), np.array([0, 0.08, 1.0])
    o = np.array(T[-1]) - up * 0.03
    for s, nm in ((1, "R"), (-1, "L")):
        P = [o + a * s * 0.012, o + a * s * 0.05 + up * 0.05, o + a * s * 0.112 + up * 0.105, o + a * s * 0.165 + up * 0.17, o + a * s * 0.188 + up * 0.235]
        k.add(f"fluke{nm}", blade(P, [0.04, 0.064, 0.066, 0.045, 0.014], np.cross(a, up), 0.42), TEAL, "tail")

    # the foreflippers: a heavy shoulder, a fore-arm let down and forward, a broad hand with the fingers' ridges
    k.add("shoulder", ell((0.152, -0.035, 0.285), (0.074, 0.088, 0.092)), WHITE, "leg{s}", mirror=True)
    A = [(0.165, -0.04, 0.27), (0.212, -0.06, 0.2), (0.25, -0.095, 0.145), (0.292, -0.145, 0.112)]
    k.add("flipper", blade(A, [0.07, 0.07, 0.074, 0.05], (0.62, 0.12, 0.78), 0.62), WHITE, "leg{s}", mirror=True)
    for i, (x, y) in enumerate(((0.345, -0.145), (0.333, -0.187), (0.303, -0.212), (0.266, -0.208))):
        k.add(f"finger{i}", tube([(0.262 + (x - 0.262) * 0.3, -0.115 + (y + 0.115) * 0.3, 0.13), (0.262 + (x - 0.262) * 0.75, -0.115 + (y + 0.115) * 0.75, 0.112), (x, y, 0.101)], [0.03, 0.026, 0.017]), TEAL, "leg{s}", mirror=True)

    trunk = ["chest", "trunk", "waist", "loin", "tail", "neck"]
    line = lambda P: 0.262 + 0.013 * np.sin(P[:, 1] * 47 + 1) + 0.008 * np.sin(P[:, 1] * 113) + 0.006 * np.sin(P[:, 0] * 90)
    k.paint(lambda P: inside(P[:, 2] - line(P) - 0.028, 0.004) * (P[:, 1] < 0.36), PATCH, on=trunk)
    k.paint(lambda P: inside(P[:, 2] - line(P) + 0.012, 0.022) * (P[:, 1] < 0.4), SLATE, on=trunk)
    rs = np.random.RandomState(2087)
    # flecks along the line where the white begins, and down the flippers
    for i in range(14):
        y, z, r = -0.06 + 0.034 * i, 0.325 + rs.uniform(-0.02, 0.022) - 0.035 * (i > 9), rs.uniform(0.008, 0.015)
        k.paint(lambda P, y=y, z=z, r=r: inside(np.hypot((P[:, 1] - y) / 1.5, P[:, 2] - z) - r, 0.003), PATCH, on=["trunk", "waist", "loin", "tail"])
    # teal grows toward every end
    reach = lambda P: np.clip((0.27 - P[:, 2]) / 0.17, 0, 1)
    k.paint(lambda P: smoothstep(0.05, 0.42, reach(P)) * (np.abs(P[:, 0]) > 0.12), PATCH, on=["flipper", "finger", "shoulder"])
    k.paint(lambda P: smoothstep(0.4, 0.72, reach(P)) * (np.abs(P[:, 0]) > 0.12), TEAL, on=["flipper", "finger"])
    k.paint(lambda P: smoothstep(0.3, 0.41, P[:, 1] + 0.4 * (P[:, 2] - 0.24)) * 0.9, PATCH, on=["tail"])
    k.paint(lambda P: smoothstep(0.36, 0.5, P[:, 2]) * (P[:, 1] > 0.3), TEAL, on=["tail", "fluke"])
    k.paint(lambda P: smoothstep(0.56, 0.68, P[:, 2]) * (P[:, 1] > 0.3) * 0.7, TEAL2, on=["fluke"])
    for i in range(9):
        t = rs.uniform(0.62, 0.95); q = np.array([0.18 + 0.12 * t, -0.03 - 0.12 * t, 0]) + np.append(rs.uniform(-0.035, 0.035, 2), 0)
        r = rs.uniform(0.008, 0.0135)
        k.paint(lambda P, q=q, r=r: inside(np.hypot(np.abs(P[:, 0]) - q[0], P[:, 1] - q[1]) - r, 0.003) * (P[:, 2] < 0.26), PATCH, on=["flipper"])


def lock(k, name, p, n, t, L, w, colour, bone, flick=0.14, wave=0.05):
    """A lock of fur that lies along t on a surface whose normal is n: sunk at its root, its last quarter lifted."""
    P = [p - t * L * 0.2 - n * w * 0.5, p + t * L * 0.22 + n * w * 0.1, p + t * L * 0.55 + n * w * 0.15 + np.cross(n, t) * L * wave, p + t * L * 0.82 + n * L * flick * 0.45, p + t * L + n * L * flick - np.cross(n, t) * L * wave]
    k.add(name, lick(P, [w * 0.7, w, w * 0.95, w * 0.55, 0.002], n, 0.55), colour, bone, fuse=False)


def add_mantle(k):
    k.add("mantle", ell(MC, MR, rot=(16, 0, 0)), FUR, "body")
    k.add("bib", ell((0, -0.13, 0.34), (0.125, 0.085, 0.13), rot=(-8, 0, 0)), FUR, "body")
    k.add("ruff", ell((0, -0.05, 0.505), (0.155, 0.135, 0.09), rot=(24, 0, 0)), FUR, "head")
    rs = np.random.RandomState(7)
    n = 0
    for d in spread(190, turn=0.4):
        if d[2] < -0.52 or (d[1] < -0.35 and d[2] > 0.5) or d[2] > 0.93:
            continue
        p, nr = on_ell(MC, MR, d)
        t = np.array([0, 0.55 if d[1] > -0.2 else 0.05, -0.85]); t = t - nr * (t @ nr); t = t / np.linalg.norm(t)
        low = d[2] < -0.12
        lock(k, f"fur{n}", p, nr, t, (0.125 if low else 0.105) * rs.uniform(0.9, 1.2), 0.0275, (FUR, FUR2, FUR, FUR3)[n % 4] if not low else (FUR2, FUR3, FUR)[n % 3], "body", flick=0.2 if low else 0.1, wave=rs.uniform(-0.07, 0.07))
        n += 1
    # the bib: from under the chin down the breast to a point
    for i, (x, z, L) in enumerate(((0.0, 0.42, 0.15), (0.05, 0.42, 0.15), (-0.05, 0.42, 0.15), (0.095, 0.4, 0.14), (-0.095, 0.4, 0.14), (0.026, 0.335, 0.15), (-0.026, 0.33, 0.155), (0.075, 0.33, 0.135), (-0.075, 0.33, 0.135),
                                   (0.0, 0.265, 0.13), (0.045, 0.265, 0.105), (-0.045, 0.265, 0.105))):
        y = -0.13 - 0.092 * math.sqrt(max(1 - (x / 0.14) ** 2, 0)) + 0.02 * (z > 0.38)
        nr = unit(x * 5, -1, -0.12)
        t = unit(-x * 0.9, 0.12, -1)
        lock(k, f"bib{i}", np.array([x, y, z]), nr, unit(*(t - nr * (t @ nr))), L, 0.034, (FUR, FUR2, FUR)[i % 3] if i < 9 else FUR2, "body", flick=0.08, wave=0.06 * (-1) ** i)
    # a second, shorter row close round the head
    for i in range(20):
        a = math.radians(-128 + 256 * i / 19 + 180)
        d = np.array([math.sin(a), -math.cos(a), 0])
        p = np.array([0, -0.045, 0.515 + 0.03 * -d[1] * -1]) + d * (0.138, 0.13, 0)
        nr = unit(d[0], d[1], 0.35); t = unit(d[0] * 0.25, 0.35 + 0.3 * d[1], -1)
        lock(k, f"collar{i}", p, nr, unit(*(t - nr * (t @ nr))), 0.1, 0.031, FUR if i % 2 else FUR2, "body", flick=0.16)


def floe(k, name, c, n, along, size, seed, tone):
    """A broken floe of ice frozen flat into the fur: a slab with a ragged outline, bevelled above, a paler sliver on it."""
    rs = np.random.RandomState(seed)
    n = unit(*n); a = np.array(along, float); a = unit(*(a - n * (a @ n))); b = np.cross(n, a)
    L, W, D = size
    m = 9
    th = np.linspace(0, 2 * math.pi, m, endpoint=False) + rs.uniform(-0.16, 0.16, m)
    r = rs.uniform(0.84, 1.12, m)
    ring = [a * L * rr * math.cos(t) + b * W * rr * math.sin(t) for t, rr in zip(th, r)]
    c = np.array(c, float)
    k.add(name, hull([c + q * 0.86 - n * D for q in ring] + [c + q + n * D * rs.uniform(0.1, 0.5) for q in ring] + [c + q * 0.8 + n * D + a * L * 0.05 for q in ring], merge=9), tone, "body", fuse=False, surface="shell")
    if L > 0.045:                                                       # a white vein across it
        V = [c + a * L * x + b * W * y + n * D * 1.03 for x, y in ((-0.62, 0.1), (-0.2, 0.34), (0.1, 0.12), (0.6, 0.3))]
        k.add(name + "vein", outward(tube(V, [0.002, 0.0055, 0.005, 0.002], seg=6, per=2)), "#FFFFFF", "body", fuse=False, surface="shell")


def add_ice(k):
    for i, (d, along, size, tone, out_) in enumerate((((0.86, -0.3, 0.02), (0.1, 0.9, 0.35), (0.108, 0.043, 0.026), ICE, 0.032), ((0.52, 0.58, 0.68), (0.5, -0.6, 0.9), (0.08, 0.056, 0.036), ICE2, 0.028), ((-0.3, 0.75, 0.62), (1, 0.2, 0.5), (0.085, 0.052, 0.036), ICE, 0.028),
                                                      ((0.14, 0.95, 0.12), (1, 0.1, -0.2), (0.066, 0.034, 0.026), ICE2, 0.026), ((-0.78, -0.6, -0.1), (0.1, 0.2, 1), (0.056, 0.036, 0.026), ICE, 0.03), ((-0.85, 0.35, 0.12), (0, 1, 0.3), (0.074, 0.044, 0.03), ICE2, 0.032),
                                                      ((0.8, -0.52, -0.38), (0.2, 0.6, 0.5), (0.034, 0.025, 0.022), ICE2, 0.026), ((0.9, 0.12, -0.36), (0, 1, 0.1), (0.03, 0.022, 0.02), ICE, 0.024))):
        p, n = on_ell(MC, MR, d, lift=out_)
        floe(k, f"ice{i}", p, n, along, size, 40 + i, tone)


def add_head(k):
    k.add("head", ell(H, HR), WHITE, "head")
    k.add("muzzle", ell(H + (0, -0.085, -0.04), (0.08, 0.07, 0.055)), MUZZLE, "head")
    k.add("bridge", ell(H + (0, -0.108, -0.006), (0.052, 0.042, 0.036)), MUZZLE, "head")
    k.add("lip", ell(H + (0.036, -0.112, -0.05), (0.046, 0.044, 0.04)), MUZZLE, "head", mirror=True)
    k.add("chin", ell(H + (0, -0.09, -0.083), (0.05, 0.045, 0.032)), "#A9CBD3", "head")
    # a socket of cool grey under and behind each eye
    sc = H + (0.082, -0.088, 0.012)
    k.paint(lambda P: inside(np.linalg.norm((np.abs(P) * (1, 0, 0) + P * (0, 1, 1) - sc) / (0.045, 0.05, 0.036), axis=1) - 1, 0.1), SOCKET, on=["head", "muzzle"])
    k.add("nose", outward(ell(H + (0, -0.147, 0.006), (0.035, 0.02, 0.021), sub=3, deform=lambda V: V * np.stack([1 + 0.28 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        for i, (x, z) in enumerate(((0.036, -0.044), (0.058, -0.034), (0.053, -0.058))):
            k.decal(H + (x * s, -0.15, z), unit(0.45 * s, -1, 0), (0.0042, 0.0042), "#6E8490", eps=0.003, rings=3, segs=14)
    # the lip's line, from under the nose out to the tusks
    for s in (1, -1):
        L = [H + p for p in ((0.0, -0.15, -0.014), (0.004 * s, -0.151, -0.058), (0.03 * s, -0.146, -0.083), (0.064 * s, -0.125, -0.076), (0.082 * s, -0.1, -0.06))]
        k.add(f"lipline{s}", tube(L, [0.0045, 0.005, 0.0052, 0.005, 0.002], seg=8, per=5), "#5E7480", "head", fuse=False, surface="skin")
    k.add("tusk", outward(tube([H + p for p in ((0.047, -0.118, -0.062), (0.052, -0.137, -0.11), (0.054, -0.139, -0.16), (0.05, -0.128, -0.205))], [0.0185, 0.0175, 0.0125, 0.002], seg=14, per=5)), IVORY, "head", fuse=False, mirror=True, surface="shell")
    k.add("ear", outward(ell(H + (0.114, 0.018, 0.026), (0.013, 0.021, 0.019), rot=(0, 0, 10), sub=3)), WHITE, "head", fuse=False, mirror=True)
    k.add("earin", outward(ell(H + (0.121, 0.01, 0.025), (0.0095, 0.0125, 0.011), rot=(0, 0, 10), sub=2)), EAR, "head", fuse=False, mirror=True, surface="skin")
    # the great tusk: two strands of ivory twisted round one another to a point, in a collar of skin on the brow
    b, d = H + (0, -0.078, 0.082), unit(0, -1, 0.92)
    P = [b + d * t for t in (-0.02, 0.08, 0.17, 0.26, 0.335)]
    Rr = [0.0335, 0.0275, 0.02, 0.0125, 0.003]
    k.add("horncore", outward(tube(P, [r * 0.8 for r in Rr], seg=14, per=5)), IVORY, "head", fuse=False, surface="shell")
    for i, c in enumerate(cord(P, Rr, strands=2, turns=4.2, seg=10)):
        k.add(f"horn{i}", outward(c), (IVORY, IVORY2)[i], "head", fuse=False, surface="shell")
    k.add("hornfoot", ell(b + d * 0.002, (0.043, 0.04, 0.036)), WHITE, "head")


def eye(u, v):
    c = np.tile(srgb(EYE), (len(u), 1))
    c[np.hypot(u, v) > 0.8] = srgb(INK)
    c[np.hypot((u + 0.1) / 0.3, (v - 0.38) / 0.28) < 1] = (1, 1, 1)
    c[np.hypot((u - 0.3) / 0.16, (v + 0.36) / 0.14) < 1] = srgb("#8FA9C0")
    return c


def glacitusk(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_mantle(k)
    add_ice(k)
    add_head(k)
    k.build(voxel=0.0076, smooth=4, band=0.006, wband=0.05)
    de = unit(0.6, -0.79, 0.12)
    E = on_ell(H, HR, (0.6, -0.76, 0.2))[0]
    E = steady(k, E, de), steady(k, E * (-1, 1, 1), de * (-1, 1, 1))
    def eyes(state):
        look = eye_look(state, eye, srgb(SOCKET), srgb(INK), line=0.17)
        for s, p in zip((1, -1), E):
            k.decal(p, de * (s, 1, 1), (0.026, 0.028), look if s > 0 else (lambda u, v: look(-u, v)), eps=0.0045, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    glacitusk(*args())
