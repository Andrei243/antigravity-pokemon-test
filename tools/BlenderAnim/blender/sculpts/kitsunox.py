# Kitsunox (No. 2038 of our own, grown from Ninetales) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kitsunox.py -- <the export's Kitsunox.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2038-Kitsunox.jpg): Ninetales grown thin-legged and ghostly: a gold
# coat that fades to cream down the legs and under the body, a narrow masked head with very tall ears whose tips fray
# away, blank lilac eyes and two pale spots for brows, the crest gone and the ruff grown into a mantle whose locks
# stream back off the neck like pale fire; nine tails fanned one over another behind it and out to its right, each
# paling from gold through cream to lilac and curling up under a violet flame of its own. A flame hovers over its brow,
# and a thin feeler with a bud of the same light rises beside it. The frame of trunk, legs and head is Ninetales's
# (ninetales.py, which builds as it is read and so is copied, not imported).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, smoothstep, unit, eye_look, polygon, spline, on_ell, outward, args

COAT, CREAM, MANE, LILAC = "#EDBD62", "#F5EDD2", "#F3DFB2", "#DDD0EA"
VIOLET, HEART, RIM = "#9C70E8", "#E0C4FF", "#7B52B4"
NOSE, INK, LINING = "#2A1A14", "#4A3320", "#F6EBCB"

H, HR = np.array([0, -0.215, 0.625]), np.array([0.108, 0.112, 0.096])
LEG_X, FORE_Y, HIND_Y = 0.074, -0.12, 0.2
CAM = unit(0.52, -0.85, 0.1)                          # the front camera's side of things: a flame's face is turned to it


def lick(pts, radii, axis, f=0.55):
    """A lock like a tongue of pale fire: a wavy tube flattened about its own line across axis by f, its end a point
    (the kit's blade with fewer points, since there are some eighty of them)."""
    V, F = tube(pts, radii, seg=10, per=4)
    c = unit(*axis); line = spline(pts, per=16)
    near = line[np.argmin(((V[:, None, :] - line[None]) ** 2).sum(2), axis=1)]
    return outward((V - np.outer(((V - near) @ c) * (1 - f), c), F))


def flame_at(k, name, at, size, bone, lean=0.12):
    """A flame of its own light: a drop drawn up to a flicked point, its pale heart showing on both its faces."""
    at = np.array(at, float)
    side = unit(*np.cross((0, 0, 1.0), CAM))
    P = [at, at + (0, 0, size * 0.2), at + side * size * 0.06 + (0, 0, size * 0.45), at + side * size * -0.05 + (0, 0, size * 0.72), at + side * size * lean + (0, 0, size)]
    k.add(name, lick(P, [size * 0.16, size * 0.26, size * 0.18, size * 0.09, size * 0.012], CAM, 0.62), VIOLET, bone, fuse=False, glow=VIOLET)
    k.add(name + "heart", lick([at + (0, 0, size * 0.02), at + (0, 0, size * 0.18), at + side * size * 0.04 + (0, 0, size * 0.36), at + side * size * 0.02 + (0, 0, size * 0.52)],
                               [size * 0.12, size * 0.19, size * 0.11, size * 0.01], CAM, 1.05), HEART, bone, fuse=False, glow=HEART)


# --- the tails: each laid by hand in the fan's plane (how far back, how high, from the rump), and how far out of it --------
ROOT = np.array([0, 0.235, 0.405])
BACK, OUT, SPAN = unit(0.6, 0.8, 0), unit(0.8, -0.6, 0), 1.1
TAILS = [  # points (back, up), out of the plane at the tip, thickness
    ([(0, 0), (-0.005, 0.16), (0.02, 0.29), (0.09, 0.36), (0.175, 0.365), (0.235, 0.385)], -0.02, 0.06),
    ([(0, 0), (-0.06, 0.12), (-0.105, 0.225), (-0.085, 0.31), (-0.045, 0.36)], -0.09, 0.05),
    ([(0, 0), (0.08, 0.13), (0.16, 0.235), (0.25, 0.25), (0.325, 0.225), (0.375, 0.25)], 0.07, 0.056),
    ([(0, 0), (0.035, 0.13), (0.075, 0.235), (0.14, 0.27), (0.195, 0.29)], -0.17, 0.046),
    ([(0, 0), (0.12, 0.08), (0.22, 0.13), (0.31, 0.12), (0.365, 0.14)], -0.1, 0.05),
    ([(0, 0), (0.11, -0.03), (0.22, -0.075), (0.32, -0.06), (0.375, 0.02)], 0.06, 0.054),
    ([(0, 0), (0.09, 0.01), (0.185, -0.005), (0.26, 0.025), (0.285, 0.085)], 0.17, 0.045),
    ([(0, 0), (0.06, -0.08), (0.13, -0.2), (0.23, -0.235), (0.315, -0.185), (0.34, -0.125)], 0.03, 0.052),
    ([(0, 0), (0.07, -0.04), (0.15, -0.11), (0.235, -0.115), (0.29, -0.05)], -0.15, 0.046)]


def add_tails(k):
    lines = []
    for i, (pts, out_, th) in enumerate(TAILS):
        th *= 1.16
        n = len(pts) - 1
        P = [ROOT + BACK * a * SPAN + np.array([0, 0, h]) + OUT * out_ * (j / n) ** 1.2 for j, (a, h) in enumerate(pts)]
        R = np.interp(np.linspace(0, 1, n + 1), [0, 0.2, 0.45, 0.65, 0.85, 1.0], [0.026, th * 0.82, th, th * 0.82, th * 0.45, 0.012])
        k.add(f"tail{i}", tube(P, R), COAT, "tail")
        L = spline(P, n=60)
        lines.append(L)
        # wisps parting from the tail before its end
        d = unit(*(L[44] - L[38])); up = unit(*np.cross(np.cross(d, OUT), d))
        for j, (at, s) in enumerate(((36, 1), (41, -1))):
            b = L[at] + up * s * th * 0.35
            q = d * 0.8 + up * s * 0.5
            k.add(f"wisp{i}_{j}", lick([b, b + q * 0.035, b + q * 0.07 + (0, 0, 0.012), b + q * 0.085 + (0, 0, 0.035)], [0.02, 0.017, 0.01, 0.0015], OUT, 0.6), LILAC,
                  "tail", fuse=False)
        flame_at(k, f"fire{i}", P[-1] - (0, 0, 0.004), 0.125 if i in (0, 2) else 0.11, "tail", lean=0.12 if i % 2 else -0.1)
    k.add("tailroot", ell(ROOT + (0, -0.01, 0), (0.055, 0.05, 0.05)), COAT, "tail")
    # each pales along its length: gold, cream, lilac
    A = np.vstack(lines); T = np.tile(np.linspace(0, 1, 60), len(lines))
    def share(P):
        j = np.concatenate([((P[q:q + 3000, None, :] - A[None]) ** 2).sum(2).argmin(1) for q in range(0, len(P), 3000)])
        return T[j]
    names = [f"tail{i}" for i in range(len(TAILS))]
    k.paint(lambda P: smoothstep(0.3, 0.62, share(P)), "#F2E2BC", on=names)
    k.paint(lambda P: smoothstep(0.55, 0.82, share(P)), LILAC, on=names)


def kitsunox(src, out):
    k = Kit(src, coat="fur")

    # --- the trunk, a deep chest and a tucked waist, and long tapering legs under broad shoulders ------------------------------
    k.add("chest", ell((0, -0.1, 0.355), (0.103, 0.115, 0.13)), COAT, "body")
    k.add("middle", ell((0, 0.04, 0.36), (0.09, 0.14, 0.105)), COAT, "body")
    k.add("rump", ell((0, 0.18, 0.355), (0.1, 0.098, 0.115)), COAT, "body")
    k.add("shoulder", ell((LEG_X - 0.004, FORE_Y + 0.006, 0.285), (0.06, 0.074, 0.115)), COAT, "leg{s}", mirror=True)
    k.add("leg", tube([(LEG_X - 0.003, FORE_Y + 0.006, 0.3), (LEG_X, FORE_Y, 0.17), (LEG_X + 0.002, FORE_Y - 0.004, 0.045)], [0.055, 0.044, 0.038]), COAT, "leg{s}", mirror=True)
    k.add("paw", ell((LEG_X + 0.002, FORE_Y - 0.02, 0.028), (0.045, 0.058, 0.029)), COAT, "leg{s}", mirror=True)
    k.add("thigh", ell((LEG_X - 0.002, HIND_Y + 0.0, 0.28), (0.068, 0.092, 0.125)), COAT, "hind{s}", mirror=True)
    k.add("hind", tube([(LEG_X, HIND_Y + 0.01, 0.27), (LEG_X + 0.002, HIND_Y + 0.042, 0.17), (LEG_X + 0.002, HIND_Y + 0.03, 0.095), (LEG_X + 0.002, HIND_Y + 0.008, 0.04)],
                       [0.058, 0.045, 0.039, 0.038]), COAT, "hind{s}", mirror=True)
    k.add("hpaw", ell((LEG_X + 0.002, HIND_Y - 0.01, 0.028), (0.045, 0.058, 0.029)), COAT, "hind{s}", mirror=True)
    legs = ["leg", "paw", "hind", "hpaw", "shoulder", "thigh"]
    k.paint(lambda P: 1 - smoothstep(0.06, 0.2, P[:, 2]), CREAM, on=legs)
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.062, 0.012) * inside(P[:, 2] - (0.292 + 0.025 * np.cos((P[:, 1] - 0.04) * 14)), 0.012) * (P[:, 1] > -0.1) * (P[:, 1] < 0.22),
            CREAM, on=["middle", "chest", "rump"])
    for i, dx in enumerate((-0.014, 0.014)):            # the toes, two short lines a forepaw (a hind paw's patch would land on the foreleg before it)
        k.decal((LEG_X + 0.002 + dx, FORE_Y - 0.071, 0.034), unit(dx * 6, -1, 0.5), (0.0045, 0.014), "#A8926A", eps=0.003, rings=4, segs=24, mirror=True)

    # --- the head: narrow, a long fox's muzzle, cream from the cheeks down ---------------------------------------------------------
    k.add("neck", tube([(0, -0.1, 0.42), (0, -0.15, 0.5), (0, -0.19, 0.58)], [0.09, 0.076, 0.07]), COAT, "head")
    k.add("head", ell(H, HR), COAT, "head")
    def snout(V):
        V = V.copy(); t = np.clip(-V[:, 1], 0, 1)
        V[:, 0] *= 1 - 0.25 * t; V[:, 2] *= 1 - 0.2 * t
        return V
    k.add("muzzle", ell(H + (0, -0.12, -0.036), (0.05, 0.098, 0.042), rot=(9, 0, 0), deform=snout), COAT, "head")
    for i, (z, d, L) in enumerate(((-0.03, (1, 0.55, -0.05), 0.085), (-0.058, (0.85, 0.5, -0.45), 0.075))):
        b = H + (0.056, -0.02, z); d = unit(*d); L += 0.03
        k.add(f"cheek{i}", lick([b, b + d * L * 0.4, b + d * L * 0.75 - (0, 0, 0.003), b + d * L + (0, 0, 0.008)], [0.03, 0.031, 0.019, 0.002], (0.5, -1, 0.0), 0.55), CREAM, "head", mirror=True, fuse=False)
    def mask(P):
        line = H[2] - 0.034 + 0.16 * np.clip(np.abs(P[:, 0]) - 0.02, 0, 0.1) - 0.14 * np.clip(-P[:, 1] - 0.28, 0, 0.2)
        return inside(P[:, 2] - line, 0.003) * (P[:, 1] < -0.1) * (P[:, 2] > 0.5)
    k.paint(mask, CREAM, on=["head", "muzzle"])
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.045, 0.006) * (P[:, 1] < -0.16) * (P[:, 2] < 0.6), CREAM, on=["neck"])

    # the ears: twice Ninetales's, upright and out, paler within, their tips fraying into wisps
    E0 = [(0.056, -0.2, 0.68), (0.088, -0.186, 0.765), (0.118, -0.166, 0.85), (0.15, -0.14, 0.925)]
    k.add("ear", outward(blade(E0, [0.05, 0.049, 0.029, 0.002], (0.12, 1, 0), 0.4)), COAT, "ear{s}", fuse=False, mirror=True)
    k.add("earroot", ell((0.054, -0.195, 0.69), (0.045, 0.026, 0.035)), COAT, "ear{s}", mirror=True)
    k.add("earin", lick([np.array(p) + (0.002, -0.0135, 0) for p in ((0.066, -0.2, 0.7), (0.09, -0.186, 0.765), (0.117, -0.168, 0.838), (0.141, -0.149, 0.9))],
                        [0.024, 0.032, 0.019, 0.002], (0.12, 1, 0), 0.3), LINING, "ear{s}", fuse=False, mirror=True)
    for i, (b, d) in enumerate((((0.128, -0.17, 0.81), (0.75, 0.1, 1)), ((0.118, -0.18, 0.765), (0.95, 0.1, 0.8)))):
        b, d = np.array(b), unit(*d)
        k.add(f"earwisp{i}", lick([b, b + d * 0.035, b + d * 0.062 + (-0.006, 0, 0.014), b + d * 0.075 + (0, 0, 0.034)], [0.016, 0.013, 0.008, 0.0015], (0, 1, 0), 0.55),
              LINING, "ear{s}", fuse=False, mirror=True)

    # --- the mantle: a full cream breast run to a point, and long locks streaming back off the neck like pale fire -----------------
    def bib(V):
        V = V.copy(); t = np.clip(-V[:, 2], 0, 1)
        V[:, 0] *= 1 - 0.6 * t ** 1.5; V[:, 1] *= 1 - 0.35 * t ** 1.5
        return V
    k.add("ruff", ell((0, -0.185, 0.44), (0.12, 0.092, 0.16), deform=bib), CREAM, "body")
    k.add("collar", ell((0, -0.13, 0.52), (0.105, 0.092, 0.085)), MANE, "body")
    k.add("mantle", ell((0.0, -0.07, 0.47), (0.118, 0.1, 0.09)), MANE, "body")
    for i, (a, z, L) in enumerate(((0.0, 0.35, 0.145), (0.42, 0.385, 0.105), (0.95, 0.405, 0.12), (1.45, 0.46, 0.1))):
        b = np.array([0.095 * math.sin(a), -0.185 - 0.066 * math.cos(a), z])
        d = unit(0.45 * math.sin(a), -0.22 * math.cos(a), -1)
        k.add(f"bib{i}", lick([b, b + d * L * 0.5, b + d * L * 0.85 + (0.01 * math.sin(a), 0, 0), b + d * L + (0.02 * math.sin(a), 0, 0.006)], [0.036, 0.03, 0.013, 0.002],
                              (math.sin(a), -math.cos(a), 0), 0.55), CREAM, "body", fuse=False, mirror=a > 0)
    LOCKS = [([(0.055, -0.14, 0.545), (0.085, -0.06, 0.6), (0.1, 0.02, 0.625), (0.115, 0.075, 0.7), (0.13, 0.075, 0.79)], 0.05),
             ([(0.08, -0.13, 0.51), (0.112, -0.05, 0.545), (0.13, 0.04, 0.545), (0.15, 0.115, 0.6), (0.165, 0.13, 0.685)], 0.054),
             ([(0.095, -0.13, 0.465), (0.122, -0.04, 0.48), (0.138, 0.05, 0.465), (0.155, 0.135, 0.5), (0.17, 0.175, 0.575)], 0.052),
             ([(0.095, -0.14, 0.42), (0.12, -0.06, 0.415), (0.132, 0.01, 0.395), (0.148, 0.08, 0.41), (0.16, 0.12, 0.465)], 0.046)]
    for i, (P, r) in enumerate(LOCKS):
        k.add(f"lock{i}", lick(P, [r * 0.8, r, r * 0.8, r * 0.45, 0.002], (1, 0.15, 0.1), 0.6), MANE if i % 2 == 0 else CREAM, "body", fuse=False, mirror=True)
        P = np.array(P); b = P[1] * 0.35 + P[2] * 0.65 + (0.008, 0, 0.004)
        d = unit(*(P[2] - P[1])) + np.array([0.3, 0, 0.25 if i < 3 else -0.25])
        k.add(f"lick{i}", lick([b, b + d * 0.05, b + d * 0.085 + (0, 0, 0.012), b + d * 0.1 + (0, 0, 0.045)], [r * 0.5, r * 0.48, r * 0.28, 0.0015], (1, 0.15, 0.1), 0.6),
              CREAM if i % 2 == 0 else MANE, "body", fuse=False, mirror=True)
    k.add("lockmid", lick([(0, -0.12, 0.57), (0.0, -0.03, 0.605), (0.012, 0.045, 0.66), (0.03, 0.08, 0.735)], [0.045, 0.05, 0.028, 0.002], (1, 0, 0), 0.8), CREAM, "body", fuse=False)

    add_tails(k)

    # --- the flame over its brow and the feeler with its bud ---------------------------------------------------------------------------
    flame_at(k, "brow", (0.0, -0.235, 0.755), 0.115, "crest", lean=0.12)
    F = [H + (-0.022, -0.075, 0.075), H + (-0.034, -0.125, 0.115), H + (-0.05, -0.135, 0.18), H + (-0.056, -0.115, 0.225)]
    k.add("feeler", tube(F, [0.0085, 0.0075, 0.0065, 0.006], seg=10), COAT, "crest", fuse=False)
    flame_at(k, "bud", F[-1] - (0, 0, 0.004), 0.07, "crest", lean=-0.1)

    # --- the face: a black nose, a quiet mouth, two pale spots, and blank lilac eyes -------------------------------------------------------
    k.add("nose", ell(H + (0, -0.212, -0.037), (0.0165, 0.012, 0.0125)), NOSE, "head", fuse=False, surface="skin")
    CI = srgb(INK)
    k.decal(H + (0.03, -0.165, -0.058), unit(0.9, -0.42, -0.35), (0.032, 0.0055), CI, up=(0, -0.12, 1), eps=0.003, rings=5, segs=36, mirror=True)
    c, n = on_ell(H, HR, (0.34, -0.8, 0.56))
    k.decal(c, n, (0.013, 0.0085), "#FBF3DA", up=(-0.5, 0, 1), eps=0.004, rings=5, segs=30, mirror=True)
    CR, CV, CW = srgb(RIM), srgb("#CDA8F6"), srgb("#F6ECFF")
    def eye(u, v):
        c = np.tile(CV, (len(u), 1))
        c[((u + 0.05) / 0.45) ** 2 + ((v - 0.02) / 0.42) ** 2 < 1] = CW
        return c
    de = unit(0.62, -0.77, 0.1)
    E, _ = on_ell(H, HR, de)
    ALMOND = [(-1.0, -0.62), (-0.6, 0.12), (0.0, 0.62), (0.6, 0.86), (1.0, 0.8), (0.86, 0.1), (0.45, -0.5), (-0.1, -0.78), (-0.65, -0.8)]
    def eyes(state):
        # the violet line round the eye stays, whatever the lids do, only in the open states
        if state in ("Open", "Fierce"):
            k.decal(E, de, (0.05, 0.0335), CR, eps=0.004, rings=10, segs=56, outline=polygon(ALMOND), mirror=True, mirror_outline=True)
        look = eye_look(state, eye, srgb(COAT), CR, line=0.2)
        k.decal(E, de, (0.0405, 0.0245) if state in ("Open", "Fierce") else (0.048, 0.031), look, eps=0.0062, rings=20, segs=56, outline=polygon(ALMOND), mirror=True,
                mirror_outline=True)

    k.build(voxel=0.0084, band=0.006)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    kitsunox(*args())
