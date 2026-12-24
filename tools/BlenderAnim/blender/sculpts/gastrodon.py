# Gastrodon (the West Sea's, brown and pink) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gastrodon.py -- <the export's Gastrodon.glb> <out.glb>
# Held to the games' own 3D picture in its pixels (grotle.py's Photo, the picture turned over, since it shows the other flank):
# a sea slug reared up: a full pink breast that narrows to a slim neck and widens again to a broad flat face, pink up to
# between the eyes; a yellow line that runs over the crown, down each side of the face and the neck, curls round the breast and
# goes back along the flank in slow waves; brown behind it, with two great curved horns of ears, two small feelers under them
# and two knobs and pink spots on the back; three black eyes with white pupils, two on the yellow lines and one on the brow;
# stub feet all round a pink skirt. The East Sea's is gastrodoneast.py, this function with form="East".
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, blade, srgb, inside, smoothstep, unit, spline, outward, sibling, args

g = sibling("grotle"); Bird, ramp, so, cutout = g.Bird, g.ramp, g.so, g.cutout
#            back       its shade  its light  belly      its shade  its light  spots
COLOURS = {"West": ("#A67A62", "#7F5946", "#BB907A", "#F196BC", "#CE7499", "#F8B2D2", "#F6A8CC"), "East": ("#189A5E", "#0D7243", "#2FB87A", "#25A9EA", "#1580BE", "#4FC4F6", "#2FB2EE")}
YELLOW, YELLOWDK, BLACK, WHITE = "#F3D93A", "#C9AC1E", "#141313", "#F2F3F5"

M = g.Photo(40, 12, 0.0015, 215, 462)
px = lambda O: [(512 - X, Y) for X, Y in O]
H, HR = np.array([0, -0.078, 0.437]), np.array([0.112, 0.1, 0.104])


def lines(P):
    """How far each point lies from the yellow line: below nought in the pink of the front and the skirt, above in the back's colour;
    and the same for the front's own strip alone."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    # round the neck by its own axis, so that the line is as broad on its side as on its front; over the crown straight back
    Z = [0.1, 0.17, 0.235, 0.32, 0.4, 0.44, 0.5, 0.54]
    r, ya = np.interp(z, Z, [0.14, 0.135, 0.092, 0.075, 0.088, 0.105, 0.088, 0.05]), np.interp(z, Z, [-0.115, -0.113, -0.09, -0.068, -0.07, -0.076, -0.078, -0.078])
    strip = (np.arctan2(x, ya - y) - np.radians(np.interp(z, [0.08, 0.17, 0.25, 0.33, 0.43, 0.48], [84, 76, 64, 58, 49, 46]))) * r
    c = smoothstep(0.455, 0.5, z); strip = strip * (1 - c) + (x - 0.064) * c; low = z - (np.interp(y, [-0.15, 0.0, 0.2, 0.34, 0.46], [0.122, 0.12, 0.106, 0.092, 0.07]) + 0.013 * np.sin(y * 30 + 1.2))
    k = 0.035; h = np.clip(0.5 + 0.5 * (low - strip) / k, 0, 1); return low * (1 - h) + strip * h - k * h * (1 - h), strip


def add_body(b, form):
    top, topdk, toplt, low, lowdk, lowlt, spot = COLOURS[form]
    b.add("breast", ell((0, -0.115, 0.135), (0.138, 0.128, 0.128)), low, "seg2")
    b.add("neck", tube([(0, -0.115, 0.15), (0, -0.09, 0.235), (0, -0.068, 0.32), (0, -0.07, 0.4)], [0.12, 0.088, 0.073, 0.088]), top, "seg3")
    b.add("head", ell(H, HR), top, "head")
    b.add("mantle", ell((0, 0.09, 0.14), (0.146, 0.19, 0.122)), top, "seg1")
    b.add("rear", ell((0, 0.26, 0.112), (0.118, 0.19, 0.096), rot=(-7, 0, 0)), top, "body")
    b.add("skirtf", ell((0, -0.06, 0.062), (0.165, 0.18, 0.06)), low, "seg2")
    b.add("skirt", ell((0, 0.17, 0.057), (0.152, 0.23, 0.055)), low, "body")
    b.add("skirtt", ell((0, 0.38, 0.047), (0.092, 0.1, 0.045)), low, "tail")
    for i, (x, y, r, bone, out) in enumerate(((0.128, -0.195, 0.05, "seg2", (0.55, -0.6)), (0.165, -0.035, 0.054, "seg2", (0.9, -0.25)), (0.152, 0.16, 0.053, "body", (0.95, 0.1)), (0.095, 0.375, 0.047, "tail", (0.7, 0.7)))):
        e = np.array([out[0], out[1], 0]); b.add(f"foot{i}", tube([(x * 0.75, y * 0.92, 0.056), (x, y, 0.05), tuple(np.array([x, y, r * 0.86]) + e * 0.034)], [r * 0.95, r, r * 0.84]), low, bone, mirror=True)
    if form == "West":
        b.add("ear", blade([(0.08, -0.06, 0.455), (0.15, -0.055, 0.463), (0.2, -0.05, 0.5), (0.212, -0.048, 0.555), (0.192, -0.048, 0.602), (0.176, -0.05, 0.63)], [0.045, 0.053, 0.05, 0.038, 0.022, 0.009], (0.15, 1, 0), 0.62), top, "head", mirror=True)
        b.add("feeler", blade([(0.06, -0.05, 0.355), (0.11, -0.045, 0.362), (0.155, -0.042, 0.378), (0.176, -0.04, 0.392)], [0.024, 0.023, 0.024, 0.015], (0, 1, 0), 0.8), top, "head", mirror=True)
        for i, (y, z, r) in enumerate(((0.105, 0.262, 0.038), (0.265, 0.21, 0.035))):
            b.add(f"knob{i}", ell((0, y, z), (r, r, r)), top, "seg1" if i == 0 else "body")
    else:
        b.add("ear", blade([(0.075, -0.05, 0.475), (0.135, -0.035, 0.492), (0.19, -0.01, 0.515), (0.225, 0.02, 0.55), (0.245, 0.055, 0.6)], [0.044, 0.06, 0.06, 0.042, 0.007], (0.3, 1, -0.2), 0.6), top, "head", mirror=True)
    b.paint(lambda P: inside(lines(P)[0], 0.0045), low); b.paint(lambda P: inside(-lines(P)[0], 0.0045), top)
    # the face: the pink ends in an arch between the eyes, the back's colour over it
    arch = lambda P: 0.452 - 0.05 * (np.abs(P[:, 0]) / 0.06) ** 2.4
    b.paint(lambda P: inside(arch(P) - P[:, 2], 0.0045) * (P[:, 1] < 0.1) * (P[:, 2] > 0.36) * inside(lines(P)[1], 0.0045), top)
    b.paint(lambda P: 0.55 * smoothstep(0.075, 0.02, P[:, 2]) * inside(lines(P)[0], 0.01), lowdk)
    b.paint(lambda P: 0.6 * smoothstep(0.1, 0.03, np.hypot(P[:, 0], P[:, 2] - 0.19)) * smoothstep(-0.12, -0.2, P[:, 1]), lowlt)
    b.paint(lambda P: 0.5 * smoothstep(0.2, 0.28, P[:, 2] + 0.2 * np.clip(P[:, 1], 0, 1)) * inside(-lines(P)[0], 0.01) * smoothstep(-0.03, 0.07, P[:, 1]) * (P[:, 2] < 0.33), toplt)
    b.paint(lambda P: 0.45 * smoothstep(0.045, 0.015, lines(P)[0]) * inside(-lines(P)[0], 0.01) * (P[:, 2] < 0.3), topdk)
    w = 0.0115 if form == "West" else 0.0125
    b.paint(lambda P: inside(np.where(P[:, 2] > 0.4, np.abs(lines(P)[1] - 0.004), np.abs(lines(P)[0])) - w, 0.0035) * ((P[:, 1] < 0.0) | (P[:, 2] < 0.3)), YELLOW)
    # spots
    S = [((222, 326), 28, 11.5, -24), ((138, 356), 21, 11, -34), ((182, 311), 22, 6, -24)] if form == "West" else [((222, 312), 20, 9, -20), ((160, 322), 13, 7, -26)]
    for (X, Y), a, c, t in S:
        q = np.linspace(0, 2 * math.pi, 26, endpoint=False); t = math.radians(t); O = [(X + a * math.cos(u) * math.cos(t) - c * math.sin(u) * math.sin(t), Y + a * math.cos(u) * math.sin(t) + c * math.sin(u) * math.cos(t)) for u in q]
        b.paint(M.area(px(O), 0.004, near=(0, 0.17, 0.12)), spot)


def add_frills(b, t):
    """The East Sea's yellow frills: a waved ridge along each side of the back and one down its middle, thick at the foot."""
    for i, (a, y0, y1, h) in enumerate(((52, 0.0, 0.41, 0.037), (0, 0.06, 0.38, 0.033))):
        n = 44; u = np.linspace(0, 1, n); y = y0 + (y1 - y0) * u; q = np.radians(a + 5 * np.sin(u * 17)); P, N = [], []
        for yy, qq in zip(y, q):
            d = np.array([math.sin(qq), 0, math.cos(qq)]); c = np.array([0, yy, 0.09]); r = t.ray_cast(tuple(c + d * 0.4), tuple(-d)); P.append(np.array(r[0])); N.append(d)
        P, N = np.array(P), np.array(N); k = np.sin(np.pi * u) ** 0.4 * h * (0.75 + 0.25 * np.sin(u * 34)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, N); m = 10; w = np.linspace(0, 2 * math.pi, m, endpoint=False)
        R = np.array([P[j] + N[j] * (k[j] * 0.35 + 0) + np.outer(np.cos(w), S[j]) * 0.0085 * (0.4 + 0.6 * math.sin(math.pi * u[j])) + np.outer(np.sin(w), N[j]) * (k[j] * 0.75 + 0.003) for j in range(n)])
        b.add(f"frill{i}", g.solid(R), YELLOW, "seg1" if i else "seg1", fuse=False, mirror=(i == 0))


EYE = so.oval(1, 1, n=26)


def gastrodon(src, out, form="West"):
    k = Kit(src, coat="scales"); b = Bird(k); top = COLOURS[form][0]
    add_body(b, form); t = b.skin(0.0062, 4)
    if form == "East":
        add_frills(b, t)
    h = t.ray_cast((0, -1, 0.507), (0, 1, 0)); f = so.Face(t, h[0], unit(*(np.array(h[1]) * 0.7 + (0, -0.4, 0)))); r = 0.034
    for nm, O, c, l in (("browball", so.oval(r, r, n=28), BLACK, 0.007), ("browpupil", so.oval(r * 0.42, r * 0.5, (0.0, r * 0.06), n=18), WHITE, 0.0095)):
        b.add(nm, cutout(f.at, O, l, 0.007, 0.012), c, "head", fuse=False, surface="shell")
    b.build(voxel=0.0062, smooth=4, band=0.006, wband=0.07)
    P, F, W = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); d = unit(0.62, -0.78, 0); h = tree.ray_cast(tuple(np.array([0, -0.078, 0.468]) + d * 0.5), tuple(-d))
    g.eyes_of(b, tree, h[0], unit(*(np.array(h[1]) * 0.6 + d * 0.5)), (0.0255, 0.0345), EYE, [(None, BLACK, None), (so.oval(0.42, 0.5, (-0.05, 0.05), n=18), WHITE, None)], BLACK, brow=(0.2, 0.5), line=0.3, fine=0.014, rim=1.02, base=0.005)
    k.export(out)


if __name__ == "__main__":
    gastrodon(*args())
