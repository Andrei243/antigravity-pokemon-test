# Psyduke (No. 2055 of our own, grown from Golduck) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/psyduke.py -- <the export's Psyduke.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2055-Psyduke.jpg): Golduck drawn up tall and lean and gone to a deep
# navy, lighter down its front from the cheeks to the knees; a long flat bill, a crest of points swept back off the
# crown and on down the nape, yellow eyes with a slit; the red gem on its brow has opened into a third eye that glows,
# and a pale ring of light floats over its head on four thin strands. Ragged fins of sea green spread from its
# forearms, the same webs lie between its fingers and toes, and a long tail with a fin at its end swings out to its
# right. The bill is made as Golduck's (golduck.py, which builds as it is read and so is copied, not imported).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Euler
from sculptkit import Kit, ell, tube, blade, hull, slab, torus, srgb, inside, smoothstep, unit, eye_look, polygon, on_ell, spline, outward, args

NAVY, FRONT, CRESTC = "#2C3D6D", "#435894", "#24335C"
BILL, SEAM, FIN, RIB, CLAW = "#DDB968", "#9A7A3C", "#9FD0CF", "#6FA6AC", "#5C6674"
LIGHT, THIRD, HEART, INK = "#E4F6F2", "#FF5C6E", "#FFE3E0", "#131A30"

H, HR = np.array([0, -0.012, 1.0]), np.array([0.086, 0.096, 0.082])               # the head
NECK, BIG = np.array([0, 0.0, 0.95]), 1.2                                             # the head's growth about the top of the neck, its last step
BC, BR, BROT = np.array([0, -0.178, 0.962]), np.array([0.056, 0.13, 0.031]), (21, 0, 0)       # the bill


def point(k, name, pts, r, bone, mirror=False, colour=CRESTC, axis=(1, 0, 0.2), f=0.6):
    """A point of the crest: a horn flattened a little across axis."""
    n = len(pts)
    k.add(name, outward(blade(pts, [r * g for g in np.interp(np.linspace(0, 1, n), [0, 0.4, 0.75, 1], [1, 0.85, 0.42, 0.04])], axis, f)), colour, bone, fuse=False, mirror=mirror)


def webbed(k, name, root, tips, colour, bone, thick=0.008):
    """A web between a root and the points it is stretched to: a thin plate with a hollow between each two of them."""
    root, tips = np.array(root, float), [np.array(t, float) for t in tips]
    rim = [tips[0]]
    for a, b in zip(tips, tips[1:]):
        rim += [(a + b) / 2 * 0.72 + root * 0.28, b]
    n = np.zeros(3)
    for a, b in zip(tips, tips[1:]):
        n = n + np.cross(a - root, b - root)
    ex = unit(*(tips[-1] - tips[0])); ez = np.cross(unit(*n), ex)
    pts = [root] + rim
    k.add(name, slab([((p - root) @ ex, (p - root) @ ez) for p in pts], root, ex, ez, thick), colour, bone, fuse=False, mirror=True, surface="skin")


def add_body(k):
    k.add("chest", ell((0, -0.004, 0.742), (0.116, 0.09, 0.112)), NAVY, "body")
    k.add("shoulder", ell((0.1, -0.002, 0.79), (0.062, 0.06, 0.055)), NAVY, "body", mirror=True)
    k.add("waist", tube([(0, 0.0, 0.72), (0, 0.004, 0.6), (0, 0.008, 0.49)], [0.099, 0.091, 0.092]), NAVY, "body")
    k.add("hips", ell((0, 0.012, 0.49), (0.1, 0.085, 0.078)), NAVY, "body")
    k.add("neck", tube([(0, 0.008, 0.79), (0, 0.006, 0.87), (0, -0.002, 0.96)], [0.08, 0.062, 0.062]), NAVY, "head")

    # the legs: long thighs, the knee forward and the hock back, on long webbed feet
    k.add("thigh", tube([(0.071, 0.002, 0.475), (0.094, -0.03, 0.375), (0.106, -0.034, 0.3)], [0.076, 0.067, 0.05]), NAVY, "leg{s}", mirror=True)
    k.add("shin", tube([(0.106, -0.034, 0.31), (0.11, 0.012, 0.21), (0.112, 0.028, 0.15), (0.114, 0.006, 0.05)], [0.05, 0.043, 0.038, 0.036]), NAVY, "leg{s}", mirror=True)
    k.add("foot", ell((0.118, -0.03, 0.03), (0.046, 0.066, 0.03)), NAVY, "leg{s}", mirror=True)
    tips = []
    for i, a in enumerate((-30, 6, 42)):
        q = math.radians(a)
        d = np.array([math.sin(q), -math.cos(q), 0])
        b0 = np.array([0.118, -0.05, 0.026]) + d * 0.015
        t = b0 + d * (0.1 if i == 1 else 0.088) + (0, 0, -0.008)
        k.add(f"toe{i}", tube([b0, (b0 + t) / 2 + (0, 0, 0.005), t], [0.026, 0.021, 0.0165]), NAVY, "leg{s}", mirror=True)
        k.add(f"toeclaw{i}", outward(blade([t + d * 0.006, t + d * 0.022 + (0, 0, -0.002), t + d * 0.038 + (0, 0, -0.013)], [0.0145, 0.0105, 0.002], (d[1], -d[0], 0), 0.8)), CLAW, "leg{s}", fuse=False,
              mirror=True, surface="shell")
        tips.append(t + d * 0.004)
    webbed(k, "footweb", (0.118, -0.052, 0.024), tips, FIN, "leg{s}", thick=0.018)

    # the arms: let down and a little forward from the shoulder, long hands before the thighs
    k.add("arm", tube([(0.118, -0.004, 0.79), (0.158, 0.012, 0.69), (0.186, 0.0, 0.615), (0.198, -0.045, 0.54), (0.203, -0.078, 0.478)], [0.052, 0.041, 0.039, 0.04, 0.032]), NAVY, "arm{s}", mirror=True)
    P = np.array([0.205, -0.092, 0.446])
    k.add("palm", ell(P, (0.027, 0.04, 0.04), rot=(-15, 0, 0)), NAVY, "arm{s}", mirror=True)
    tips = []
    for i, (dy, dz, L) in enumerate(((-0.8, -0.42, 0.072), (-0.42, -0.95, 0.092), (0.08, -1.0, 0.09), (0.5, -0.85, 0.074))):
        d = unit(0.06, dy, dz)
        b0 = P + d * 0.02 + (0.002, 0, 0)
        t = b0 + d * L + (-0.006, 0, 0)
        k.add(f"finger{i}", tube([b0, (b0 + t) / 2 + (0.007, 0, 0), t], [0.0185, 0.0165, 0.013]), NAVY, "arm{s}", mirror=True)
        k.add(f"claw{i}", outward(blade([t + d * 0.004, t + d * 0.02 + (-0.003, 0, 0), t + d * 0.034 + (-0.011, 0, 0)], [0.012, 0.009, 0.0015], (0, d[2], -d[1]), 0.8)), CLAW, "arm{s}", fuse=False,
              mirror=True, surface="shell")
        tips.append(t)
    webbed(k, "handweb", P, tips, FIN, "arm{s}", thick=0.014)


def add_fins(k):
    # on each forearm a sail of five ragged points, standing out and back from it
    ex, ez, o = unit(0.84, 0.54, 0), np.array([0, 0, 1.0]), np.array([0.172, 0.006, 0.0])
    edge = [(-0.02, 0.725), (0.012, 0.74), (0.042, 0.81), (0.055, 0.735), (0.102, 0.775), (0.097, 0.695), (0.15, 0.71), (0.121, 0.628), (0.163, 0.622), (0.112, 0.562), (0.133, 0.535), (0.075, 0.51),
            (0.024, 0.462), (0.01, 0.5), (0.0, 0.6)]
    k.add("sail", slab(edge, o, ex, ez, 0.01), FIN, "arm{s}", fuse=False, mirror=True, surface="skin")
    for i, (a, b) in enumerate((((0.002, 0.67), (0.041, 0.802)), ((0.004, 0.64), (0.1, 0.768)), ((0.008, 0.605), (0.147, 0.705)), ((0.012, 0.565), (0.159, 0.62)), ((0.016, 0.52), (0.13, 0.535)))):
        k.add(f"ray{i}", blade([o + ex * a[0] + ez * a[1], o + ex * (a[0] + b[0]) / 2 + ez * ((a[1] + b[1]) / 2 - 0.004), o + ex * b[0] + ez * b[1]], [0.0105, 0.009, 0.0035], np.cross(ex, ez), 0.9), RIB, "arm{s}",
              fuse=False, mirror=True, surface="skin")


def add_tail(k):
    T = [(0, 0.05, 0.48), (0.025, 0.14, 0.4), (0.075, 0.25, 0.31), (0.145, 0.355, 0.255), (0.225, 0.43, 0.265), (0.29, 0.48, 0.335), (0.335, 0.515, 0.43)]
    k.add("tail", tube(T, [0.07, 0.064, 0.054, 0.044, 0.033, 0.021, 0.004]), NAVY, "tail")
    # a fin along its upper side near the root, and one before its end
    L = spline(T, n=61)
    face = unit(0.62, -0.75, 0.2)
    def fin(name, i0, i1, rise, points):
        I = np.linspace(i0, i1, 2 * points + 1).round().astype(int)
        base, top = [L[i] for i in I], []
        for j, i in enumerate(I):
            d = unit(*(L[min(i + 1, 60)] - L[i - 1])); up = np.cross(face, d); up = unit(*(up if up[2] > 0 else -up))
            r = float(np.interp(i / 60, np.linspace(0, 1, 7), [0.07, 0.064, 0.054, 0.044, 0.033, 0.021, 0.004]))
            q = j / (2 * points)
            top.append(L[i] + up * (r * 0.8 + rise * math.sin(math.pi * min(q * 0.8 + 0.18, 1)) * (1.0 if j % 2 else 0.55)) + d * (0.02 if j % 2 else 0))
        c, m = np.mean(base, axis=0), np.mean(top, axis=0)
        ex = unit(*(base[-1] - base[0])); nn = unit(*np.cross(ex, m - c)); ez = np.cross(nn, ex)
        pts = base + top[::-1]
        k.add(name, slab([((p - c) @ ex, (p - c) @ ez) for p in pts], c, ex, ez, 0.011), FIN, "tail", fuse=False, surface="skin")
    fin("tailfin", 42, 57, 0.085, 3)
    fin("backfin", 9, 27, 0.05, 4)


def grown(p):
    """A place on the head as it is laid out, on the grown head."""
    return NECK + (np.asarray(p, float) - NECK) * BIG + (0, 0, -0.022)


def bill(V):
    V = V.copy()
    t = np.clip(-V[:, 1], -1, 1)
    V[:, 0] *= 0.66 + 0.4 * smoothstep(-0.7, 0.5, t)
    V[:, 2] *= 1.12 - 0.5 * np.clip(t + 0.2, 0, 1)
    V[:, 2] += 0.35 * V[:, 0] ** 2 * np.clip(0.4 - t, 0, 1)
    return V


def on_bill(U):
    m = np.array(Euler([math.radians(a) for a in BROT]).to_matrix())
    return (bill(np.array(U, float)) * BR) @ m.T + BC


def add_head(k):
    k.add("head", ell(H, HR), NAVY, "head")
    k.add("cheek", ell(H + (0.036, -0.045, -0.034), (0.046, 0.05, 0.04)), NAVY, "head", mirror=True)
    k.add("brow", tube([H + (0.034, -0.088, 0.03), H + (0.056, -0.072, 0.036), H + (0.082, -0.03, 0.036)], [0.017, 0.019, 0.012]), NAVY, "head", mirror=True)
    k.add("bill", ell(BC, BR, rot=BROT, deform=bill), BILL, "head", fuse=False, surface="shell")
    a = np.radians(np.linspace(-124, 124, 33))
    k.add("seam", tube(on_bill(np.stack([np.sin(a), -np.cos(a), np.full_like(a, -0.16)], 1)) + (0, 0, -0.001), [0.0052] * len(a), seg=8, per=2), SEAM, "head", fuse=False, surface="shell")
    k.add("nostril", ell(on_bill([(0.3, -0.12, 0.95)])[0] + (0, 0, -0.001), (0.0055, 0.012, 0.004), rot=(18, 0, 8)), SEAM, "head", fuse=False, mirror=True, surface="shell")
    # the crest: points swept back off the crown, and shorter ones down the nape
    k.add("crown", ell(H + (0, 0.035, 0.045), (0.066, 0.068, 0.05)), NAVY, "head")
    ax = (1, 0, 0.1)
    point(k, "crest0", [H + (0, -0.024, 0.066), H + (0.0, 0.04, 0.106), H + (0.0, 0.11, 0.128), H + (0.0, 0.185, 0.136)], 0.044, "head", axis=ax)
    point(k, "crest1", [H + (0.042, -0.03, 0.05), H + (0.062, 0.035, 0.088), H + (0.084, 0.115, 0.108), H + (0.1, 0.19, 0.108)], 0.042, "head", mirror=True, axis=ax)
    point(k, "crest2", [H + (0.062, 0.0, 0.018), H + (0.092, 0.05, 0.04), H + (0.124, 0.115, 0.05), H + (0.146, 0.175, 0.042)], 0.04, "head", mirror=True, axis=(0.6, 0, 1))
    point(k, "nape0", [H + (0.034, 0.045, 0.0), H + (0.05, 0.1, -0.012), H + (0.062, 0.15, -0.045)], 0.038, "head", mirror=True, axis=ax)
    point(k, "nape1", [H + (0.0, 0.05, -0.02), H + (0.0, 0.105, -0.045), H + (0.0, 0.145, -0.09)], 0.038, "head", axis=ax)
    point(k, "nape2", [H + (0.026, 0.045, -0.055), H + (0.034, 0.085, -0.09), H + (0.038, 0.105, -0.135)], 0.03, "head", mirror=True, axis=ax)

    # the third eye: a tall lens of red light in a dark socket on the brow, its heart near white
    n = unit(0, -0.86, 0.51)
    c = on_ell(H, HR, n)[0] + n * 0.009
    up = np.cross(n, (1.0, 0, 0)); up = up if up[2] > 0 else -up
    side = np.cross(up, n)
    def lens(at, w, h, deep):
        rim = [at + side * w * math.cos(t) * (abs(math.cos(t)) ** 0.25) + up * h * math.sin(t) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
        return hull(rim + [at + (p - at) * 0.62 + n * deep * 0.75 for p in rim] + [at + n * deep, at - n * deep], merge=1.0)
    k.add("socket", lens(c - n * 0.003, 0.034, 0.044, 0.012), INK, "head", fuse=False, surface="skin")
    k.add("third", lens(c + n * 0.004, 0.027, 0.036, 0.014), THIRD, "head", fuse=False, glow=THIRD, surface="shell")
    k.add("thirdheart", lens(c + n * 0.0125, 0.0125, 0.0195, 0.009), HEART, "head", fuse=False, glow=HEART, surface="shell")

    # all of it but the neck a fifth larger than the drawing has it, or the face is lost at the game's size
    for p in k.parts:
        if p["bone"] == "head" and p["name"] != "neck":
            p["V"] = grown(p["V"])

    # the ring of light, tipped toward whoever faces it, and the four strands it floats on, let down to the temples
    hc, hd = np.array([0, -0.066, 1.192]), unit(0.1, -0.22, 1)
    k.add("halo", torus(hc, hd, 0.112, 0.0155, seg=44, rseg=10), LIGHT, "head", fuse=False, glow=LIGHT)
    for i, (x, y, foot) in enumerate(((0.086, -0.072, (0.064, -0.05, 0.045)), (-0.086, -0.072, (-0.064, -0.05, 0.045)), (0.108, 0.03, (0.078, 0.0, 0.03)), (-0.108, 0.03, (-0.078, 0.0, 0.03)))):
        top = hc + (x, y, -(hd[0] * x + hd[1] * y) / hd[2])
        f, w = grown(H + foot), 0.016 * (1 if x > 0 else -1)
        k.add(f"strand{i}", tube([top, top * 0.7 + f * 0.3 + (w, 0, 0), top * 0.3 + f * 0.7 - (w * 0.4, 0, 0), f], [0.0078] * 4, seg=8, per=5), LIGHT, "head", fuse=False, glow=LIGHT)


def psyduke(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    add_fins(k)
    add_tail(k)
    add_head(k)

    # --- the lighter front, from the cheeks down the breast and on to the knees ----------------------------------------------------------
    def front(P):
        w = np.interp(P[:, 2], [0.38, 0.47, 0.53, 0.62, 0.72, 0.79, 0.84, 0.93, 1.0], [0.05, 0.09, 0.076, 0.062, 0.09, 0.083, 0.045, 0.042, 0.07])
        y = np.interp(P[:, 2], [0.45, 0.6, 0.75, 0.84, 0.93, 1.0], [-0.015, -0.025, -0.025, -0.02, -0.02, -0.045])
        return inside(np.abs(P[:, 0]) - w, 0.004) * inside(P[:, 1] - y, 0.006) * (P[:, 2] > 0.43) * inside(P[:, 2] - 0.968, 0.004)
    k.paint(front, FRONT, on=["chest", "waist", "hips", "neck", "cheek", "head", "shoulder"])
    def thighs(P):
        x = np.abs(P[:, 0])
        z = P[:, 2]
        return inside(np.abs(x - np.interp(z, [0.3, 0.45], [0.1, 0.07])) - np.interp(z, [0.29, 0.34, 0.47], [0.02, 0.05, 0.062]), 0.004) * inside(P[:, 1] + 0.03, 0.005) * (z > 0.29) * (z < 0.56)
    k.paint(thighs, FRONT, on=["thigh", "hips"])
    k.decal((0.045, -0.12, 0.7), unit(0.25, -1, -0.1), (0.044, 0.0042), "#37497F", up=(-0.12, 0, 1), eps=0.003, rings=4, segs=40, mirror=True)       # the breast's line

    k.build(voxel=0.0082, smooth=4, band=0.007, wband=0.05)

    # --- the eyes: narrow, yellow, a slit in each, under a level brow -----------------------------------------------------------------------
    CY, CO, CI = srgb("#F2DA62"), srgb("#D0A63A"), srgb(INK)
    ALMOND = [(-1.0, -0.5), (-0.5, 0.3), (0.05, 0.6), (0.55, 0.68), (1.0, 0.5), (0.8, -0.1), (0.35, -0.62), (-0.15, -0.8), (-0.65, -0.78)]
    de = unit(0.74, -0.66, 0.08)
    E = grown(on_ell(H, HR, (0.66, -0.74, 0.14))[0])
    def eye(u, v):
        c = np.tile(CY, (len(u), 1))
        c[np.hypot(u / 0.95, (v + 0.02) / 0.75) > 1] = CO
        c[np.hypot((u + 0.06) / 0.15, (v + 0.04) / 0.62) < 1] = CI
        return c
    def eyes(state):
        shown = state in ("Open", "Fierce")
        if shown:
            k.decal(E, de, (0.062, 0.058), CI, eps=0.0035, rings=8, segs=56, outline=polygon(ALMOND), mirror=True, mirror_outline=True)
        ink = CI if shown else srgb("#8FA3D8")
        k.decal(E, de, (0.052, 0.048) if shown else (0.059, 0.055), eye_look(state, eye, srgb(NAVY), ink, line=0.17), eps=0.0055, rings=20, segs=56, outline=polygon(ALMOND), mirror=True, mirror_outline=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    psyduke(*args())
