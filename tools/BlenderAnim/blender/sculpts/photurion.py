# Photurion (No. 2313 of our own, grown from Volbeat) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/photurion.py -- <the export's Photurion.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2313-Photurion.jpg) and its three views: Volbeat grown tall and lean,
# its red gone to sea green. It stands on two plated legs with clawed feet; a round teal head under a navy cap, great
# dark eyes and a green muzzle in a deep pale ruff; two jointed feelers whose ends are lit; four long wings, green running
# to cream, with loops of light in them; and the light of its tail grown into a great lantern slung behind its hips,
# held by three dark rings, which hangs to its right (+X) where both of the game's cameras see it.
# Joints: body (0, 0, 0.336), head (0, -0.02, 0.432), ear (0.03, -0.03, 0.588), arm (0.05, -0.02, 0.372), wing (0.02, 0.03,
# 0.372), leg (0.05, 0, 0.144), which is its knee: the thighs are the body's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, hull, slab, torus, srgb, inside, smoothstep, unit, spline, on_ell, axes, eye_look, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
cutout = sibling("totemsight").cutout
steady = sibling("tripluma").steady
lock = sibling("lancerow").lock
caster = sibling("cerberhound").caster

NAVY, NAVY2, TEAL, TEAL2, GREEN, GREEN2 = "#3B3A5C", "#2A2944", "#437A7E", "#35646A", "#7FAA86", "#9CC49A"
RUFF, RUFF2, RUFF3 = "#EDF2A8", "#DCE695", "#C3D285"
LIGHT, LIGHT2, AMBER = "#FFF78A", "#FFE650", "#FFBE3C"
EYE, INK = "#352B44", "#17152A"

HC, HR = np.array([0, -0.024, 0.53]), np.array([0.081, 0.073, 0.073])
LOOSE = dict(fuse=False, surface="shell")


def limb(b, name, bone, pts, radii, colours):
    """A plated limb: one round piece whose colour runs along it."""
    L = spline(pts, per=6); s = np.linspace(0, 1, len(L))
    V, F = tube(L, np.interp(s, *zip(*radii)), seg=14, per=1)
    at = np.concatenate([[0, 0], s, [1, 1]]); at = np.concatenate([np.repeat(at, 14), [0, 1]])
    b.add(name, outward((V, F)), None, bone, tint=ramp(at, colours), mirror=True, **LOOSE)


def add_body(b):
    k = b.k
    k.add("chest", ell((0, 0.0, 0.392), (0.073, 0.058, 0.056)), NAVY, "body")
    k.add("waist", tube([(0, 0.0, 0.37), (0, 0.002, 0.335), (0, 0.008, 0.3)], [0.052, 0.046, 0.054], seg=22), TEAL, "body")
    k.add("hips", ell((0, 0.01, 0.288), (0.073, 0.052, 0.044)), GREEN, "body")
    k.add("thigh", tube([(0.042, 0.008, 0.285), (0.052, -0.006, 0.232), (0.057, -0.008, 0.185), (0.058, -0.006, 0.166)], [0.042, 0.044, 0.035, 0.026], seg=20), NAVY, "body", mirror=True)
    k.add("neck", tube([(0, -0.004, 0.42), (0, -0.016, 0.48)], [0.04, 0.04], seg=16), TEAL, "head")
    k.add("ruff", ell((0, -0.004, 0.447), (0.075, 0.064, 0.036)), RUFF2, "head")
    k.add("head", ell(HC, HR), TEAL, "head")
    k.add("muzzle", ell(HC + (0, -0.069, -0.033), (0.036, 0.031, 0.029)), GREEN, "head")
    # the plates: the navy breast over a teal belly that runs down to a point between the green hips
    E = 0.0022
    front = lambda P: (P[:, 1] < 0.012)
    trunk = ["chest", "waist", "hips"]
    k.paint(lambda P: inside(P[:, 2] - (0.352 - 0.014 * np.cos(np.abs(P[:, 0]) / 0.06 * math.pi)), E), TEAL, on=["chest", "waist"])
    k.paint(lambda P: inside((0.352 - 0.014 * np.cos(np.abs(P[:, 0]) / 0.06 * math.pi)) - P[:, 2], E), NAVY, on=["chest", "waist"])
    low = lambda P: np.where(P[:, 1] < 0.012, 0.266 + 1.1 * np.abs(P[:, 0]), 0.31)
    k.paint(lambda P: inside(P[:, 2] - low(P), E) * inside(0.226 + 1.0 * np.abs(P[:, 0]) - P[:, 2], E) * (P[:, 1] < 0.012), GREEN, on=["hips", "thigh"])
    k.paint(lambda P: inside(P[:, 2] - low(P), E), GREEN, on=["waist", "hips"])
    k.paint(lambda P: inside(low(P) - P[:, 2], E) * inside(P[:, 2] - (0.352 - 0.014 * np.cos(np.abs(P[:, 0]) / 0.06 * math.pi)), E), TEAL, on=["waist", "hips"])
    # a thin seam down the breast and the belly
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.0022, 0.0018) * front(P) * (P[:, 2] > 0.28) * (P[:, 2] < 0.42), TEAL2, on=trunk)
    # the thighs: navy, with a green plate down the outer front and a teal one within (round the thigh, nought ahead)
    tree = b.skin(0.0048)
    AX = lambda v: np.array([0.052 + 0.006 * np.clip((0.26 - v) / 0.07, 0, 1), -0.005, v])
    at = caster(tree, lambda u, v: (AX(v) + np.array([math.sin(u), -math.cos(u), 0]) * 0.075, np.array([-math.sin(u), math.cos(u), 0])))
    leafy = lambda c, w, z0, z1: [(c + w * math.sin(t) * (1 + 0.25 * math.cos(t)), (z0 + z1) / 2 - (z1 - z0) / 2 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)]
    for nm, o, c in (("outer", leafy(1.1, 0.62, 0.183, 0.302), GREEN), ("inner", leafy(-0.62, 0.56, 0.176, 0.262), TEAL)):
        k.add("panel" + nm, cutout(at, o, 0.0026, sunk=0.008, fine=0.055), c, "body", mirror=True, **LOOSE)
    # the navy cap: a peak between the eyes, and a broad band down the back of the head
    def cap(P):
        q = (P - HC) / HR; x = np.abs(q[:, 0])
        edge = np.where(q[:, 1] < 0, 0.62 + 1.1 * np.clip(x - 0.18, 0, None) ** 1.2 - 0.3 * np.clip(0.18 - x, 0, 1), 0.62)
        back = np.where(q[:, 1] > -0.05, x - 0.56, 1.0)
        return np.maximum(inside(edge - q[:, 2], 0.03), inside(back, 0.03)) * (P[:, 2] > 0.46)
    k.paint(cap, NAVY, on=["head"])
    # the ruff's locks: lying down and out all round, longest at the breast where they run to a point
    n = 0
    C, R = np.array([0, -0.004, 0.455]), np.array([0.078, 0.067, 0.036])
    for r, (up, count, L, w, lean) in enumerate(((1.0, 14, 0.044, 0.031, 1.3), (0.45, 18, 0.046, 0.03, 0.95), (0.0, 20, 0.046, 0.029, 0.65), (-0.5, 18, 0.044, 0.028, 0.38))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (r % 2) + 0.2 * math.sin(3.7 * i + r)) / count
            p, nr = on_ell(C, R, (math.sin(a), -math.cos(a), up)); flat = unit(nr[0], nr[1], 0)
            fr = max(0.0, math.cos(a)) ** 3
            side = np.array([math.cos(a), math.sin(a), 0]) * 0.3 * math.sin(5.1 * i + 2 * r)
            k.add(f"lock{n}", lock(p - nr * 0.01, flat * lean + side + (0, 0, -1 - 0.4 * fr), L * (1 + 0.2 * fr + 0.22 * math.sin(2.3 * i + r)), w, 0.02, up=nr, flick=0.2), (RUFF, RUFF, RUFF2, RUFF, "#E4EC9F")[(2 * i + r) % 5], "head", fuse=False, surface="fur"); n += 1
    for i, (x, z, L) in enumerate(((0.0, 0.412, 0.05), (0.014, 0.42, 0.045), (-0.014, 0.42, 0.045), (0.03, 0.426, 0.04), (-0.03, 0.426, 0.04))):
        k.add(f"bib{i}", lock((x, -0.062, z), (x * 2.5, 0.05, -1), L, 0.026, 0.018, up=(x * 6, -1, 0), flick=0.12), (RUFF, RUFF2, RUFF, RUFF, RUFF2)[i], "head", fuse=False, surface="fur")


def add_limbs(b):
    k = b.k
    # arms: a teal shoulder plate, a green upper arm, a teal forearm flared at the elbow, a navy hand
    limb(b, "upperarm", "arm{s}", [(0.07, -0.004, 0.408), (0.093, 0.0, 0.37), (0.106, -0.002, 0.333)], [(0, 0.019), (0.5, 0.0185), (1, 0.0165)], [(0, GREEN2), (0.4, GREEN), (1, GREEN)])
    k.add("pauldron", outward(ell((0.081, -0.002, 0.402), (0.027, 0.032, 0.036), rot=(0, 24, 0), sub=3)), TEAL, "arm{s}", mirror=True, **LOOSE)
    limb(b, "forearm", "arm{s}", [(0.104, 0.007, 0.346), (0.11, -0.005, 0.315), (0.118, -0.024, 0.268), (0.12, -0.036, 0.238)], [(0, 0.012), (0.2, 0.0215), (0.6, 0.0185), (1, 0.014)], [(0, NAVY), (0.13, NAVY), (0.17, TEAL), (1, TEAL)])
    k.add("cuff", outward(ell((0.1205, -0.038, 0.234), (0.0195, 0.0195, 0.0125), sub=2)), GREEN, "arm{s}", mirror=True, **LOOSE)
    k.add("palm", outward(ell((0.121, -0.042, 0.216), (0.014, 0.019, 0.019), sub=2)), NAVY, "arm{s}", mirror=True, **LOOSE)
    for i, (y, dy, L) in enumerate(((-0.06, -0.26, 0.034), (-0.045, -0.08, 0.04), (-0.03, 0.12, 0.037))):
        p = np.array([0.122, y, 0.208]); d = unit(-0.12, dy, -1)
        k.add(f"finger{i}", outward(tube([p, p + d * L * 0.5, p + d * L + (-0.004, -0.003, 0)], [0.0085, 0.0078, 0.003], seg=8, per=3)), NAVY, "arm{s}", mirror=True, **LOOSE)
    # the shins: a green knee, a long navy greave with spurs behind it, a teal foot, navy claws
    limb(b, "knee", "leg{s}", [(0.058, -0.007, 0.178), (0.061, 0.0, 0.15), (0.064, 0.009, 0.124)], [(0, 0.022), (0.5, 0.0205), (1, 0.021)], [(0, TEAL), (0.25, TEAL), (0.45, GREEN), (1, GREEN)])
    limb(b, "greave", "leg{s}", [(0.0635, 0.007, 0.132), (0.065, 0.012, 0.105), (0.067, 0.012, 0.07), (0.068, 0.008, 0.045)], [(0, 0.0275), (0.25, 0.029), (0.6, 0.0245), (1, 0.021)], [(0, NAVY), (1, NAVY)])
    for i, z in enumerate((0.108, 0.086, 0.065)):
        p = np.array([0.067, 0.03 - 0.002 * i, z])
        k.add(f"spur{i}", hull([p + (0, -0.006, 0.013), p + (0.01, -0.004, -0.002), p + (-0.01, -0.004, -0.002), p + (0, -0.006, -0.012), p + (0.008, 0.03, 0.012)]), NAVY2, "leg{s}", mirror=True, **LOOSE)
    k.add("foot", outward(ell((0.069, -0.008, 0.024), (0.026, 0.036, 0.0235), sub=3)), TEAL, "leg{s}", mirror=True, **LOOSE)
    for i, (a, L) in enumerate(((-30, 0.05), (2, 0.056), (34, 0.05), (180, 0.036))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); s = np.array([d[1], -d[0], 0]); p = np.array([0.069, -0.008, 0.0]) + d * 0.026
        P = [p + s * 0.0125 + (0, 0, 0.012), p - s * 0.0125 + (0, 0, 0.012), p + (0, 0, 0.03), p + s * 0.011, p - s * 0.011, p + d * L * 0.55 + s * 0.0085 + (0, 0, 0.0095), p + d * L * 0.55 - s * 0.0085 + (0, 0, 0.0095), p + d * L * 0.5 + (0, 0, 0.022), p + d * L]
        k.add(f"claw{i}", hull(P), NAVY, "leg{s}", mirror=True, **LOOSE)


def add_feelers(b):
    P = [(0.028, -0.04, 0.588), (0.037, -0.036, 0.632), (0.052, -0.04, 0.676), (0.073, -0.052, 0.71), (0.098, -0.066, 0.728)]
    limb(b, "feeler", "ear{s}", P, [(0, 0.0095), (0.36, 0.0115), (0.385, 0.0085), (0.64, 0.0105), (0.665, 0.0075), (1, 0.0085)], [(0, NAVY), (0.37, NAVY), (0.38, TEAL), (0.65, TEAL), (0.66, GREEN), (0.85, "#B9CF7E"), (1, LIGHT2)])
    d = unit(0.9, -0.42, 0.16); a, u = axes(d)
    V, F = lathe(np.array(P[-1]) - d * 0.006, d, [(0, 0), (0.0095, 0.002), (0.0135, 0.012), (0.02, 0.024), (0.0225, 0.036), (0.0195, 0.048), (0.0115, 0.056), (0, 0.059)], seg=18)
    t = (V - np.array(P[-1])) @ d / 0.055
    b.add("bulb", outward((V, F)), None, "ear{s}", tint=ramp(t, [(0, "#E8E060"), (0.4, LIGHT2), (0.8, LIGHT), (1, "#FFFBC0")]), glow=(0.6, 0.55, 0.2), mirror=True, **LOOSE)


# ---- the wings: along the wing from its root (1 is its tip) and up from its line ------------------------------------------
UPPER = [(0, 0.02), (0.18, 0.06), (0.42, 0.1), (0.66, 0.115), (0.85, 0.095), (0.96, 0.05), (1.0, -0.01), (0.96, -0.075), (0.84, -0.14), (0.64, -0.19), (0.42, -0.195), (0.22, -0.145), (0.08, -0.075), (0, -0.035)]
LOWER = [(0, 0.03), (0.2, 0.09), (0.46, 0.13), (0.72, 0.125), (0.9, 0.08), (1.0, -0.0), (0.93, -0.095), (0.74, -0.165), (0.48, -0.175), (0.24, -0.12), (0.08, -0.06), (0, -0.03)]
LOOPS = {"wingU": (0.31, [[(0.05, 0.0), (0.25, 0.028), (0.47, 0.048), (0.57, 0.02), (0.5, -0.03), (0.3, -0.045), (0.06, -0.018)], [(0.62, -0.02), (0.78, 0.03), (0.93, 0.03)], [(0.6, -0.075), (0.76, -0.055), (0.93, -0.06)], [(0.5, -0.1), (0.62, -0.125), (0.78, -0.12)], [(0.14, -0.06), (0.32, -0.1), (0.52, -0.155)], [(0.1, -0.06), (0.22, -0.1), (0.33, -0.145)]]),
         "wingD": (0.215, [[(0.06, 0.0), (0.3, 0.045), (0.55, 0.055), (0.66, 0.01), (0.54, -0.04), (0.3, -0.045), (0.07, -0.02)], [(0.7, 0.045), (0.82, 0.045), (0.92, 0.015)], [(0.66, -0.065), (0.78, -0.075), (0.88, -0.055)], [(0.2, -0.065), (0.4, -0.11), (0.6, -0.125)]])}


def add_wings(b):
    k = b.k
    for name, outline, root, ex, up in (("wingU", UPPER, (0.03, 0.05, 0.408), unit(0.76, 0.27, 0.6), (-0.55, -0.1, 0.83)), ("wingD", LOWER, (0.032, 0.052, 0.378), unit(0.88, 0.4, 0.0), (0, -0.16, 1.0))):
        L, loops = LOOPS[name]
        ez = np.array(up, float); ez = unit(*(ez - ex * (ez @ ex))); n = np.cross(ex, ez); o = np.array(root, float)
        at = lambda u, v, lift: o + np.outer(np.atleast_1d(u) * L, ex) + np.outer(np.atleast_1d(v) * L, ez) + np.outer(np.atleast_1d(lift), n)
        q = spline([(x, y, 0) for x, y in outline], per=4, closed=True)[:, :2]
        V, F = cutout(at, q, 0.0045, sunk=0.009, fine=0.1)
        u = (V - o) @ ex / L; v = (V - o) @ ez / L
        t = np.clip(u + 0.35 * np.clip(-v, 0, 1), 0, 1)
        C = ramp(t, [(0, "#8DB8A8"), (0.3, "#9BD8A6"), (0.55, "#A9E29C"), (0.8, "#D2E288"), (1, "#E6DC88")])
        b.add(name, (V, F), None, "wing{s}", tint=C, fuse=False, mirror=True, surface="leaf")
        # the dark leading edge, thickest at the root
        m = 4 * (5 if name == "wingU" else 4) + 1
        e = q[:m]; w = np.interp(np.linspace(0, 1, m), [0, 0.5, 1], [0.05, 0.03, 0.004])
        k.add(name + "edge", outward(cutout(at, np.vstack([e + (0, 0.008), (e - np.stack([0 * w, w], 1))[::-1]]), 0.0075, sunk=0.015, fine=0.2)), TEAL, "wing{s}", fuse=False, mirror=True, surface="leaf")
        for i, P in enumerate(loops):
            S = spline([(x, y, 0) for x, y in P], n=26 if i == 0 else 10)[:, :2]
            T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
            h = (0.0125 if name == "wingU" else 0.0165) * np.interp(np.linspace(0, 1, len(S)), [0, 0.2, 0.8, 1], [0.35, 1, 1, 0.35])[:, None]
            k.add(f"{name}vein{i}", slab(np.vstack([S + N * h, (S - N * h)[::-1]]) * L, o, ex, ez, 0.0135), "#FBFBB4", "wing{s}", fuse=False, mirror=True, surface="leaf", glow=(0.5, 0.5, 0.3))


# ---- the lantern -------------------------------------------------------------------------------------------------------------
def add_lantern(b):
    k = b.k
    d = unit(0.6, 0.72, -0.42); o = np.array([0.012, 0.045, 0.308])
    prof = [(0.0, 0.0), (0.045, 0.004), (0.074, 0.03), (0.094, 0.07), (0.102, 0.115), (0.099, 0.16), (0.084, 0.205), (0.057, 0.236), (0.026, 0.252), (0, 0.256)]
    S = spline([(r, 0, z) for r, z in prof], n=26); S[0, 0] = S[-1, 0] = 0; S[:, 0] = np.maximum(S[:, 0], 0)
    V, F = lathe(o, d, [(p[0], p[2]) for p in S], seg=40)
    t = (V - o) @ d
    rings = (0.062, 0.125, 0.19)
    near = np.min(np.abs(t[:, None] - np.array(rings)[None]), axis=1)
    y, a = srgb(LIGHT), srgb(AMBER)
    g = np.clip(1 - (near - 0.008) / 0.02, 0, 1)[:, None] * 0.75
    b.add("lantern", outward((V, F)), None, "body", tint=y * (1 - g) + a * g, glow=(0.6, 0.55, 0.2), **LOOSE)
    # the navy cup that holds it to the hips
    cup = [(0, -0.03), (0.032, -0.026), (0.052, -0.006), (0.079, 0.026), (0.0945, 0.054), (0.09, 0.058), (0, 0.05)]
    k.add("cup", lathe(o, d, cup, seg=36), NAVY, "body", **LOOSE)
    for i, z in enumerate(rings):
        r = np.interp(z, S[:, 2], S[:, 0])
        k.add(f"ring{i}", torus(o + d * z, unit(*(d + np.array([0, 0, 0.12]))), r + 0.0055, 0.0122, seg=44, rseg=10), NAVY, "body", **LOOSE)


OVAL = [(math.cos(t) * (1.0 - 0.06 * math.sin(t)), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]


def look(u, v):
    """A great dark eye, lighter low down, one large glint and a small one."""
    t = np.clip(0.5 - 0.62 * v, 0, 1)[:, None] ** 1.6
    C = srgb(EYE) * (1 - t) + srgb("#7E6C92") * t
    C[np.hypot((u + 0.12) / 0.32, (v - 0.46) / 0.25) < 1] = srgb("#F6F4FF")
    C[np.hypot((u - 0.42) / 0.13, (v + 0.42) / 0.12) < 1] = srgb("#CFC4E4")
    return C


def photurion(src, out):
    k = Kit(src, coat="shell")
    b = Bird(k)
    add_body(b)
    add_limbs(b)
    add_feelers(b)
    add_wings(b)
    add_lantern(b)
    b.build(voxel=0.0048, smooth=4, band=0.004, wband=0.025)
    p, n = on_ell(HC, HR, unit(0.62, -0.78, 0.1)); n = unit(0.66, -0.75, 0.08)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.002), n * (s, 1, 1)) for s in (1, -1)]
    lay = sibling("pincerex").lay_eyes
    k.eye_states(lambda state: lay(k, state, E, (0.0345, 0.0385), OVAL, look, TEAL, INK, rimwide=1.09, shut=0.98, line=0.15, rings=36, segs=110))
    k.export(out)


if __name__ == "__main__":
    photurion(*args())
