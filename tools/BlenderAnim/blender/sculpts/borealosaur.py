# Borealosaur (No. 2699 of our own, grown from Aurorus) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/borealosaur.py -- <the export's Borealosaur.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2699-Borealosaur.jpg): Aurorus gone to the pole: the same tall
# sauropod in slate and rock under hoarfrost, its throat and belly still pale blue; crystals of ice stand on its shoulders,
# back and legs; a crown of ice and two swept horns on its brow over a lit eye; and where the sails were, one ribbon of
# aurora, green with a rose heart, that springs from the crown, waves back over its body and ends in the curl of its tail.
# For others: aurora (a flat streamer of light in an edge, a body and a heart colour), pinned (a loose piece given its own
# weights a point), hoar (a mask of frost that lies where snow would).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, boxy, spline, frames, outward, sibling, args

cr, rt = sibling("cranialith"), sibling("raitenko")
Bird, ramp, steady, lay_eyes, Rocks = cr.Bird, cr.ramp, cr.steady, cr.lay_eyes, cr.Rocks
crystal, cling = sibling("borealeon").crystal, sibling("prismaria").cling

SLATE, BLUE, PALE, DEEP = "#5D8092", "#6BA3B9", "#93C3D3", "#4B6E80"
HEAD = "#637880"
FROST, INK = "#BDD6E2", "#15222C"
ROCK = ("#59646A", "#7E8B90", "#3C464C")
ICE = ("#CFF6FB", "#8FE3EE", "#55BFD6", "#388FAE")
GROW = 1.23
GREEN, EDGE, ROSE = "#8CF5C4", "#38D696", "#F3A2EE"
CAM = unit(0.52, -0.85, 0.17)

LOW = 0.9                  # its body stands a tenth lower than it is written, so that a longer neck keeps the whole its height
NECK = [(0, -0.085, 0.4), (0, -0.16, 0.515), (0, -0.194, 0.665), (0, -0.206, 0.82), (0, -0.23, 0.98)]
NECKR = [0.14, 0.1, 0.073, 0.061, 0.057]
TAIL = [(0, 0.185, 0.38), (0.015, 0.3, 0.285), (0.07, 0.42, 0.2), (0.17, 0.53, 0.15), (0.3, 0.605, 0.15), (0.4, 0.635, 0.22), (0.42, 0.615, 0.33), (0.375, 0.56, 0.42), (0.335, 0.5, 0.48), (0.345, 0.465, 0.555)]
TAILR = [0.116, 0.088, 0.069, 0.056, 0.047, 0.04, 0.033, 0.026, 0.018, 0.007]
HC = np.array([0, -0.275, 1.02])


def noise(P, s=1.0, o=0.0):
    x, y, z = (P * s).T
    return (np.sin(31 * x + 17 * y + o) * np.sin(23 * z - 13 * y + 1.3 + o) + 0.6 * np.sin(57 * x - 41 * z + 2 * o) * np.sin(49 * y + 37 * z + 0.7) + 0.35 * np.sin(113 * y + 97 * x) * np.sin(121 * z - 88 * x + o)) / 1.4


def hoar(P, height, rough=0.03, edge=0.006):
    """Frost over a line of height(P), its border ragged; 0 to 1."""
    d = height - P[:, 2] + rough * noise(P) + rough * 0.45 * noise(P, 2.6, 1.0)
    return inside(d, edge) * (0.72 + 0.28 * smoothstep(0.0, -0.05, d))


def aurora(b, name, pts, wide, bone, face=CAM, thick=0.013, n=84, na=15, heart=0.42, seed=0.0, tones=(EDGE, GREEN, ROSE)):
    """A streamer of light along pts, wide its half width there: a thin lens lit of itself, a bright edge, its body and a
    heart that wanders within it. Gives where along it each of its points is."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); T, A, B = frames(L, face=face); w = np.maximum(np.interp(t, np.linspace(0, 1, len(wide)), wide), 0.0012)
    u = np.concatenate([np.linspace(-1, 1, na), np.linspace(1, -1, na)[1:-1]]); side = np.concatenate([np.ones(na), -np.ones(na - 2)]); m = len(u)
    h = side * np.sqrt(np.clip(1 - u * u, 0, 1)) ** 0.5
    V = (L[:, None] + A[:, None] * (u[None] * w[:, None])[..., None] + B[:, None] * (h[None] * np.minimum(thick / 2, w * 0.5)[:, None])[..., None]).reshape(-1, 3)
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    s, x = np.repeat(t, m), np.tile(u, n); q = x - 0.2 * np.sin(9 * s + seed) - 0.1 * np.sin(21 * s + 2 * seed)
    c = srgb(tones[1])[None].repeat(len(s), 0); e = smoothstep(0.7, 0.93, np.abs(x))[:, None]; c = c * (1 - e) + srgb(tones[0]) * e
    k = (1 - smoothstep(heart * 0.55, heart, np.abs(q)))[:, None] * (0.86 + 0.14 * np.sin(17 * s + seed))[:, None]; c = c * (1 - k) + srgb(tones[2]) * k
    b.add(name, outward((V, F)), None, bone, tint=c, glow=(0.3, 0.6, 0.45), fuse=False, surface="skin")
    b.k.parts[-1]["along"] = s


def pinned(b, ob, parts, name, share):
    """The points of a loose piece given weights of their own: share(along) names each bone's share."""
    at = len(b.k.surfaces[b.k.name][0])
    for p in parts:
        n = len(p["V"])
        if p["name"] == name:
            for g in ob.vertex_groups:
                g.remove(list(range(at, at + n)))
            for bone, w in share(p["along"]).items():
                for i in np.nonzero(w > 0.01)[0].tolist():
                    ob.vertex_groups[bone].add([at + i], float(w[i]), "REPLACE")
        at += n


def add_body(k):
    k.add("body", ell((0, 0.05, 0.43), (0.165, 0.25, 0.168)), SLATE, "body")
    k.add("bodychest", ell((0, -0.1, 0.42), (0.15, 0.14, 0.155)), SLATE, "body")
    k.add("bodyrump", ell((0, 0.19, 0.42), (0.148, 0.135, 0.15)), SLATE, "body")
    k.add("neck", tube(NECK, NECKR, seg=20), SLATE, "body")
    k.add("tail", tube(TAIL, TAILR), SLATE, "tail")
    for tag, y, bone, top, r, lean in (("fore", -0.13, "leg{s}", (0.082, 0.1, 0.145), (0.078, 0.066, 0.066), -0.012), ("hind", 0.19, "hind{s}", (0.085, 0.115, 0.15), (0.084, 0.064, 0.064), 0.02)):
        x = 0.125
        k.add(tag + "top", ell((x - 0.008, y, 0.385), top), SLATE, bone, mirror=True)
        k.add(tag, tube([(x + 0.006, y, 0.32), (x + 0.018, y + lean, 0.185), (x + 0.016, y - 0.006, 0.075)], r), SLATE, bone, mirror=True)
        k.add(tag + "foot", ell((x + 0.017, y - 0.018, 0.042), (0.073, 0.082, 0.042), deform=boxy(2.4)), SLATE, bone, mirror=True)
    for p in k.parts:
        if p["name"] not in ("neck", "tail"):
            p["V"] = np.asarray(p["V"]) * LOW
    # the head: a slate skull and snout over a pale jaw
    k.add("skull", ell(HC, (0.08, 0.094, 0.07)), HEAD, "head")
    k.add("snout", ell(HC + (0, -0.09, -0.018), (0.056, 0.078, 0.043), rot=(8, 0, 0), deform=boxy(2.4)), HEAD, "head")
    k.add("jaw", ell(HC + (0, -0.066, -0.054), (0.057, 0.092, 0.03), rot=(6, 0, 0), deform=boxy(2.4)), PALE, "head")
    k.add("cheek", ell(HC + (0.052, -0.005, -0.03), (0.034, 0.05, 0.042)), HEAD, "head", mirror=True)


def paints(k):
    L = spline(NECK, n=80); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    def round_(P):
        j = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); o = P - L[j]; o -= T[j] * (o * T[j]).sum(1, keepdims=True); o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9
        f = np.array([0, -1.0, 0]) - T[j] * T[j][:, 1:2] * -1; f /= np.linalg.norm(f, axis=1, keepdims=True)
        return np.arccos(np.clip((o * f).sum(1), -1, 1)), j
    def throat(P):
        a, j = round_(P)
        return inside(a - 1.22 - 0.13 * noise(P, 1.2) + 1.6 * np.clip(0.45 - P[:, 2], 0, 0.2), 0.05) * inside(P[:, 1] + 0.045, 0.01) * inside(P[:, 2] - 0.98, 0.006) * inside(0.325 - P[:, 2], 0.03)
    laid = lambda f: lambda P: f(P / LOW)                       # what is written of the body before it was lowered
    belly = laid(lambda P: inside(P[:, 2] - (0.385 + 0.02 * noise(P, 1.2) + 0.62 * np.clip(-P[:, 1] - 0.1, 0, 0.2) * inside(np.abs(P[:, 0]) - 0.09, 0.03)), 0.007))
    trunk = ["body", "neck"]
    k.paint(lambda P: np.maximum(throat(P), belly(P) * inside(P[:, 1] - 0.34, 0.03)), PALE, on=trunk)
    def scutes(P):
        a, j = round_(P); s = j / 79 * 6.5 - 0.35 * a * a
        return inside(np.abs(s - np.round(s)) - 0.035, 0.06) * throat(P) * inside(a - 1.1, 0.1) + 0.6 * smoothstep(0.75, 1.3, a) * throat(P)
    k.paint(lambda P: 0.55 * np.clip(scutes(P), 0, 1), BLUE, on=["neck", "bodychest"])
    k.paint(laid(lambda P: 0.7 * smoothstep(0.31, 0.2, P[:, 2])), BLUE, on=["fore", "hind"])
    k.paint(laid(lambda P: 0.5 * inside(P[:, 2] - 0.3, 0.03) * inside(np.abs(P[:, 0]) - 0.075, 0.02)), DEEP, on=["fore", "hind"])
    q = spline(TAIL, n=60)
    under = lambda P: inside(P[:, 2] - q[((P[:, None] - q[None]) ** 2).sum(2).argmin(1)][:, 2] + 0.018 + 0.012 * noise(P), 0.006) * inside(P[:, 2] - 0.42, 0.02)
    k.paint(under, BLUE, on=["tail"])
    # dark crusts of rock, then the frost over all that faces the sky
    k.paint(lambda P: 0.8 * inside(0.6 - noise(P, 0.55, 2.0), 0.08) * (1 - np.clip(throat(P) + belly(P), 0, 1)), ROCK[0], on=["body", "neck", "tail", "foretop", "hindtop"])
    back = lambda P: 0.575 - 1.1 * np.abs(P[:, 0]) ** 1.5 - 0.55 * np.clip(P[:, 1] - 0.16, 0, 1) + 0.02
    k.paint(laid(lambda P: hoar(P, back(P), 0.045) * inside(-0.06 - P[:, 1], 0.02) * inside(P[:, 1] - 0.44, 0.05)), FROST, on=["body", "bodyrump", "tail", "foretop", "hindtop"])
    k.paint(lambda P: inside(1.02 - (P[:, 1] - np.interp(P[:, 2], L[:, 2], L[:, 1])) / np.interp(P[:, 2], L[:, 2], np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, 5), NECKR)) - 0.42 * noise(P, 0.8), 0.06) * inside(0.47 - P[:, 2], 0.03), FROST, on=["neck"])
    def rime(P):                                                 # on the tail's upper side, thinning out as it curls up to its end
        j = ((P[:, None] - q[None]) ** 2).sum(2).argmin(1); return 0.85 * inside(0.024 - (P[:, 2] - q[j][:, 2]) + 0.03 * noise(P, 1.8) + 0.05 * smoothstep(0.42, 0.62, j / 59), 0.006) * inside(0.26 - P[:, 1], 0.02)
    k.paint(rime, FROST, on=["tail"])
    k.paint(laid(lambda P: 0.9 * hoar(P, 0.5 - 0.9 * np.abs(np.abs(P[:, 0]) - 0.15), 0.03)), FROST, on=["foretop", "hindtop"])
    k.paint(lambda P: 0.45 * smoothstep(0.2, 0.8, noise(P, 1.7, 4.0)) * inside(0.05 - P[:, 2], 0.02), FROST, on=["fore", "hind"])
    k.paint(lambda P: 0.8 * hoar(P, 1.072, 0.02), FROST, on=["skull"])


def add_ice(b, tree):
    """The crystals: great flat gems on the shoulders and thighs, spires on the shoulders and down the back."""
    def at(p, d):
        h = tree.ray_cast(Vector(np.array(p) * LOW), Vector(unit(*d))); return np.array(h[0]), np.array(h[1])
    n = 0
    def gem(y, z, L, w, bone, x0=0.5, up=(0, 0.06, 1), lift=0.0):
        nonlocal n
        p, m = at((x0, y, z), (-1, 0, 0)); u = unit(*(np.array(up) - m * (np.array(up) @ m)))
        crystal(b, f"gem{n}", p - u * L * 0.42 + m * lift, u, m, L, w, bone, seed=n + 3, thick=0.62, peak=0.6, root=0.3, sink=0.1, mirror=True, tones=ICE); n += 1
    for y, z, L, w in ((-0.13, 0.41, 0.13, 0.066), (-0.185, 0.385, 0.062, 0.034), (-0.075, 0.375, 0.07, 0.036), (-0.17, 0.325, 0.04, 0.024), (-0.11, 0.315, 0.04, 0.024)):
        gem(y, z, L, w, "leg{s}")
    for y, z, L, w in ((0.17, 0.435, 0.07, 0.038), (0.15, 0.37, 0.085, 0.044), (0.215, 0.38, 0.058, 0.032), (0.2, 0.315, 0.05, 0.028)):
        gem(y, z, L, w, "hind{s}")
    for y, z, L, w in ((-0.16, 0.215, 0.055, 0.03), (-0.125, 0.175, 0.062, 0.032)):
        gem(y, z, L, w, "leg{s}")
    crystal(b, "shinspire", at((0.5, -0.14, 0.24), (-1, 0, 0))[0], (0.75, 0.1, 0.75), (0.6, -0.8, 0), 0.085, 0.034, "leg{s}", seed=31, mirror=True, tones=ICE)
    for i, (x, y, d, L, w) in enumerate(((0.13, -0.15, (0.5, 0.05, 1), 0.13, 0.055), (0.15, -0.09, (0.75, 0.25, 0.9), 0.1, 0.046), (0.115, -0.09, (0.3, 0.5, 1), 0.075, 0.038))):
        p, m = at((x, y, 0.9), (0, 0, -1)); crystal(b, f"shoulderspire{i}", p, d, (0.5, -0.85, 0.2), L, w, "leg{s}", seed=40 + i, mirror=True, tones=ICE)
    for i, (x, y, d, L, w) in enumerate(((0.0, 0.015, (0.0, 0.25, 1), 0.14, 0.066), (0.03, 0.055, (0.4, 0.5, 0.9), 0.085, 0.045), (-0.035, 0.05, (-0.4, 0.4, 0.9), 0.09, 0.045), (0.0, 0.12, (0.1, 0.5, 1), 0.085, 0.045), (0.075, 0.12, (0.6, 0.3, 0.9), 0.066, 0.036), (-0.07, 0.14, (-0.6, 0.4, 0.9), 0.066, 0.036),
                                             (0.01, 0.2, (0.05, 0.7, 1), 0.07, 0.038), (-0.05, 0.24, (-0.4, 0.8, 0.9), 0.055, 0.03), (0.055, 0.225, (0.5, 0.8, 0.9), 0.055, 0.03),
                                             (-0.005, 0.285, (0.0, 0.9, 0.8), 0.065, 0.038), (0.045, 0.325, (0.5, 0.9, 0.7), 0.048, 0.029), (-0.03, 0.36, (-0.4, 0.8, 0.8), 0.048, 0.029))):
        p, m = at((x, y, 0.72 if y > -0.0 else 0.9), (0, 0, -1)); crystal(b, f"backspire{i}", p, d, (0.5, -0.85, 0.2), L, w, "body", seed=50 + i, tones=ICE)
    for i, (z, L) in enumerate(((0.93, 0.05), (0.865, 0.06), (0.795, 0.062), (0.72, 0.056), (0.645, 0.05))):            # down the neck's back
        p, m = at((0.012, 0.3, z / LOW), (0, -1, 0)); crystal(b, f"neckspire{i}", p, (0.1, 1, 0.75), (0.8, 0, 0.6), L, 0.034, "body", seed=70 + i, tones=ICE)


def add_rocks(b, tree, rocks):
    for p, up, a, c, h, bone in (((0.17, -0.02, 0.46), (0, -0.4, 1), 0.044, 0.05, 0.02, "body"), ((0.17, 0.055, 0.5), (0, -0.7, 1), 0.036, 0.036, 0.016, "body"), ((0.12, 0.07, 0.6), (0, 1, 0.3), 0.036, 0.034, 0.016, "body"), ((0.09, -0.02, 0.62), (0, 1, 0.3), 0.034, 0.03, 0.016, "body"),
                                  ((0.17, 0.03, 0.42), (0, -0.4, 1), 0.026, 0.026, 0.013, "body"), ((0.1, 0.27, 0.5), (0, 1, -0.4), 0.032, 0.036, 0.014, "body")):
        rocks.slab(np.array(p) * LOW, up, a, c, h, ROCK, bone, sides=6, jag=0.16, mirror=True, name="crust")
    for p, a, c in (((0.1, -0.11, 0.57), 0.028, 0.04), ((0.08, -0.12, 0.655), 0.02, 0.028), ((0.07, -0.15, 0.76), 0.016, 0.024)):
        rocks.slab(p, (0, 0, 1), a, c, 0.014, ROCK, "body", sides=6, jag=0.16, mirror=True, name="neckcrust")
    for p, a, c, bone in (((0.2, -0.2, 0.13), 0.034, 0.03, "leg{s}"), ((0.23, -0.09, 0.26), 0.026, 0.026, "leg{s}"), ((0.23, 0.2, 0.2), 0.028, 0.032, "hind{s}"), ((0.2, 0.13, 0.25), 0.022, 0.024, "hind{s}")):
        rocks.slab(np.array(p) * LOW, (0, 0, 1), a, c, 0.013, ROCK, bone, sides=6, jag=0.16, mirror=True, name="legcrust")
    for x, y, bone in ((0.142, -0.148, "leg{s}"), (0.142, 0.172, "hind{s}")):                       # four nails of ice on each foot
        for i, dx in enumerate((-0.05, -0.018, 0.018, 0.05)):
            yy = y - 0.078 + 0.35 * abs(dx) ** 1.0 * 0.9
            crystal(b, f"nail{bone[0]}{i}", np.array((x + dx, yy + 0.012, 0.03)) * LOW, (dx * 5, -1, -0.42), (0, -0.4, 1), 0.052, 0.03, bone, seed=90 + i, peak=0.45, root=0.9, mirror=True, tones=ICE)


def add_head(b, tree, rocks):
    k = b.k; H = HC
    # the crown of ice: a tall spire in the middle and three each side fanned from it, all leaning a little back
    for i, (x, y, d, L, w) in enumerate(((0.0, -0.02, (0, 0.05, 1), 0.185, 0.058), (0.034, -0.012, (0.32, 0.1, 1), 0.145, 0.046), (0.056, 0.004, (0.72, 0.2, 1), 0.13, 0.042), (0.02, -0.045, (0.16, -0.2, 1), 0.085, 0.034), (0.028, 0.035, (0.3, 0.6, 1), 0.12, 0.044), (0.055, -0.03, (0.6, -0.05, 1), 0.07, 0.03))):
        p = H + np.array((x, y, 0.058)); crystal(b, f"crown{i}", p, d, (0.35, -0.9, 0.2), L * 0.68, w * 0.9, "head", seed=110 + i, mirror=x > 0, tones=ICE)
    # the horns: out from the temples, back, and up at their points
    Q = [H + np.array(q) for q in ((0.045, 0.02, 0.028), (0.098, 0.045, 0.032), (0.142, 0.095, 0.05), (0.158, 0.135, 0.1), (0.155, 0.14, 0.148))]
    rt.tinted(b, "horn", Q, [0.024, 0.0225, 0.019, 0.012, 0.002], lambda t, a: ramp(t, [(0, "#6FA9BF"), (0.35, "#9AD3E3"), (1, "#CDF3F9")]) * (0.8 + 0.2 * np.cos(2 * np.pi * (a - 0.1)))[:, None], "head", seg=9, n=26, mirror=True, surface="shell")
    # rock over the eyes, ice at the jaw's hinge
    for s in (1, -1):
        P = [H + np.array(q) * (s, 1, 1) for q in ((0.018, -0.108, 0.032), (0.022, -0.085, 0.052), (0.06, -0.062, 0.062), (0.09, -0.012, 0.062), (0.092, 0.01, 0.042), (0.086, -0.028, 0.036), (0.055, -0.092, 0.024), (0.02, -0.05, 0.045))]
        rocks.put("brow", P, ROCK, "head", merge=4.0)
    for i, (p, d, L) in enumerate((((0.075, 0.02, -0.04), (0.8, 0.75, -0.1), 0.06), ((0.07, -0.002, -0.058), (0.8, 0.45, -0.5), 0.046), ((0.068, 0.045, -0.02), (0.7, 1, 0.25), 0.05))):
        crystal(b, f"hinge{i}", H + np.array(p), d, (0.6, -0.8, 0.2), L, 0.027, "head", seed=130 + i, mirror=True, tones=ICE)
    cast = lambda o, d: np.array(tree.ray_cast(Vector(o), Vector(unit(*d)))[0])
    P = [cast((x, -0.8, H[2] - 0.043), (0, 1, 0)) for x in (0.0, 0.03, 0.05)] + [cast((0.4, H[1] + y, H[2] + z), (-1, 0, 0)) for y, z in ((-0.09, -0.04), (-0.05, -0.036), (-0.022, -0.028))]
    for s in (1, -1):
        k.add(f"mouth{s}", outward(tube([p * (s, 1, 1) for p in P], [0.0065, 0.0065, 0.0065, 0.0065, 0.006, 0.003], seg=7, per=3)), INK, "head", fuse=False)
    k.decal(H + (0.026, -0.165, 0.002), unit(0.6, -1, 0.35), (0.0105, 0.0065), INK, eps=0.003, mirror=True, rings=6, segs=24)
    big = b.grow((0, -0.235, 0.985), GROW)
    for d in k.decals:
        d["c"] = big(d["c"]); d["half"] = tuple(GROW * h for h in d["half"])
    return big


def add_ribbon(b):
    pts = [(0.0, -0.225, 1.105), (0.035, -0.13, 1.135), (0.09, -0.035, 1.07), (0.11, 0.025, 0.95), (0.092, 0.012, 0.825), (0.11, 0.09, 0.715), (0.16, 0.2, 0.725), (0.205, 0.29, 0.655), (0.225, 0.35, 0.545), (0.245, 0.43, 0.425), (0.265, 0.51, 0.315), (0.275, 0.57, 0.225)]
    aurora(b, "ribbon", pts, [0.028, 0.05, 0.062, 0.062, 0.058, 0.058, 0.06, 0.056, 0.047, 0.034, 0.018, 0.002], "body")
    end = [(0.315, 0.575, 0.225), (0.36, 0.565, 0.325), (0.335, 0.51, 0.43), (0.295, 0.455, 0.51), (0.295, 0.43, 0.59), (0.335, 0.455, 0.655), (0.35, 0.47, 0.71)]
    aurora(b, "wisp", end, [0.004, 0.024, 0.031, 0.03, 0.026, 0.016, 0.002], "tail", n=44, na=11, seed=2.0)


EYE = [(-1.0, -0.25), (-0.4, 0.1), (1.0, 0.62), (1.0, 0.0), (0.7, -0.55), (0.1, -0.78), (-0.6, -0.65)]


def look(u, v):
    r = np.hypot(u + 0.1, (v + 0.1) * 1.2)
    return ramp(np.clip(r, 0, 1), [(0, "#F4FFFF"), (0.35, "#C4FBFF"), (0.7, "#6EE4F6"), (1, "#38B4D8")])


def borealosaur(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(k); paints(k)
    tree = b.skin(0.0088, 4); rocks = Rocks(b, tree, 11)
    add_ice(b, tree); add_rocks(b, tree, rocks); big = add_head(b, tree, rocks); add_ribbon(b)
    def weigh(P, W, bones):                                     # the neck bends along its whole length
        m = inside(P[:, 1] + 0.02, 0.05) * smoothstep(0.47, 0.55, P[:, 2]); a = smoothstep(0.51, 0.99, P[:, 2])[:, None]
        N = np.zeros_like(W); N[:, bones["body"]] = 1 - a[:, 0]; N[:, bones["head"]] = a[:, 0]
        return W / W.sum(1, keepdims=True) * (1 - m[:, None]) + N * m[:, None]
    k.weigh = weigh
    parts = [p for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0088, smooth=4, band=0.008, wband=0.07)
    cling(b, ob, parts, ("neckspire", "neckcrust", "backspire"))
    pinned(b, ob, parts, "ribbon", lambda t: {"head": 1 - smoothstep(0.1, 0.42, t), "body": smoothstep(0.1, 0.42, t) * (1 - smoothstep(0.62, 1.0, t)), "tail": smoothstep(0.62, 1.0, t)})
    N = [unit(0.78 * s, -0.62, 0.08) for s in (1, -1)]
    E = [(steady(k, big(HC + np.array((0.066 * s, -0.052, 0.012))), n, reach=0.0024), n) for s, n in zip((1, -1), N)]
    half = (0.042, 0.036)
    def lay(state):
        lay_eyes(k, state, E, half, EYE, look, HEAD, INK, rimwide=1.34, shut=1.0, line=0.17, rings=26, segs=72)
        rt.glass(b, state, E, half, EYE, look, scale=0.95, lift=0.0075)
    rt.states(b, lay)
    k.export(out)


if __name__ == "__main__":
    borealosaur(*args())
