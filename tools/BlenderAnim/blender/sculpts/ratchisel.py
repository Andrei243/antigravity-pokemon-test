# Ratchisel (No. 2020 of our own, grown from Raticate) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ratchisel.py -- <the export's Ratchisel.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2020-Ratchisel.jpg): Raticate let down on all fours, heavy as a
# beaver: dun brown fur under a shaggy saddle of grizzled grey from the crown to the rump, a great blunt head with small
# round ears and small dark eyes under a heavy brow, a broad pale muzzle with a wide nose and three dark whiskers a
# side, two long chisels of steel hanging from it, cut square, dark clawed feet, and a thick tail curling out behind to
# its right through four rings of steel. The cut eyes and the way the teeth hang are Rattata's (rattata.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, srgb, inside, tri, unit, ring_band, spline, on_ell, outward, sibling, args

r = sibling("rattata")

FUR, GREY, GREY_DARK, PALE, TAIL = "#8E7358", "#8F8B84", "#837F78", "#B49C80", "#84694F"
NOSE, FOOT, CLAW, STEEL, RING = "#58423A", "#614B3D", "#3A3634", "#A9B1B8", "#8C959D"
LINING, WHISKER, INK = "#6E5444", "#35291F", "#1C1410"

BC, BR = np.array([0, 0.09, 0.28]), np.array([0.168, 0.25, 0.18])      # the barrel
H, HR = np.array([0, -0.325, 0.335]), np.array([0.13, 0.128, 0.112])     # the head
PIVOT, BIG = np.array([0, -0.27, 0.315]), 1.13                             # the head's growth, its last step
EC, ER, EA = np.array([0.098, -0.25, 0.43]), np.array([0.042, 0.018, 0.043]), (0, 22, 28)


def lock(base, d, length, w, t, up=(0, 0, 1.0), flick=0.12):
    """A lock of fur: a flat tapering tongue, widest near its root, its point flicked up by flick of its length. Its
    points are shared between its faces, so it is shaded soft, as fur and not as a scale."""
    base = np.array(base, float); d = unit(*d)
    a = np.cross(d, up); a /= np.linalg.norm(a)
    b = np.cross(a, d)
    if np.dot(b, up) < 0:
        b = -b
    V, m = [base - d * t * 0.6], 8
    for f, g in ((0.0, 0.7), (0.22, 1.0), (0.5, 0.78), (0.76, 0.42)):
        c = base + d * length * f + b * length * flick * f * f
        V += [c + a * w / 2 * g * math.cos(q) + b * t / 2 * g * math.sin(q) for q in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    V.append(base + d * length + b * length * flick)
    F = [[0, 1 + (j + 1) % m, 1 + j] for j in range(m)]
    for i in range(3):
        F += [[1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i + 1) * m + (j + 1) % m, 1 + (i + 1) * m + j] for j in range(m)]
    F += [[1 + 3 * m + j, 1 + 3 * m + (j + 1) % m, len(V) - 1] for j in range(m)]
    return outward((np.array(V), F))


def chisel(x, top, w, t, length):
    """One steel tooth: a long bar, its end cut square across and ground to an edge from behind."""
    top = np.array(top, float)
    lean = np.array([0, 0.012, 0])                       # hanging a hair back toward its end
    end = top + (x, 0, -length) + lean
    p = top + (x, 0, 0)
    pts = [p + (s * w / 2, y, 0) for s in (1, -1) for y in (-t / 2, t / 2)]
    pts += [end + (s * w / 2, -t / 2, 0) for s in (1, -1)]
    pts += [end + (s * w / 2, -t / 2 + 0.006, 0) for s in (1, -1)]
    pts += [end + (s * w / 2, t / 2, 0.03) for s in (1, -1)]
    return hull(pts)


def ratchisel(src, out):
    k = Kit(src, coat="fur")

    # --- the body: a deep barrel, highest over the loins, its belly low between thick legs ------------------------------
    k.add("body", ell(BC, BR), FUR, "body")
    k.add("belly", ell((0, 0.05, 0.2), (0.135, 0.2, 0.125)), FUR, "body")
    k.add("rump", ell((0, 0.22, 0.27), (0.158, 0.15, 0.158)), FUR, "body")
    k.add("chest", ell((0, -0.13, 0.25), (0.14, 0.13, 0.14)), FUR, "body")
    k.add("nape", ell((0, -0.22, 0.31), (0.12, 0.12, 0.12)), FUR, "body")

    # --- the head: broad and blunt, the muzzle a deep pale block ---------------------------------------------------------
    k.add("head", ell(H, HR), FUR, "head")
    k.add("jowl", ell((0.068, -0.35, 0.29), (0.066, 0.075, 0.064)), FUR, "head", mirror=True)
    k.add("muzzle", ell((0, -0.425, 0.33), (0.075, 0.072, 0.056)), FUR, "head")
    k.add("pad", ell((0.036, -0.44, 0.297), (0.045, 0.052, 0.04)), PALE, "head", mirror=True)
    k.add("chin", ell((0, -0.4, 0.256), (0.05, 0.055, 0.026)), FUR, "head")
    k.add("ear", ell(EC, ER, rot=EA), FUR, "ear{s}", mirror=True)
    k.add("earroot", ell((0.082, -0.245, 0.4), (0.03, 0.022, 0.032)), FUR, "ear{s}", mirror=True)
    r.ear_lining(k, EC, EA, (0.026, 0.027), -0.003, LINING)

    # --- the legs: thick, bent, set wider than the chest, on broad dark feet with four claws -----------------------------
    k.add("shoulder", ell((0.112, -0.14, 0.21), (0.066, 0.085, 0.11)), FUR, "leg{s}", mirror=True)
    k.add("leg", tube([(0.118, -0.14, 0.17), (0.128, -0.155, 0.1), (0.13, -0.16, 0.04)], [0.06, 0.052, 0.044]), FUR,
          "leg{s}", mirror=True)
    k.add("thigh", ell((0.112, 0.22, 0.2), (0.078, 0.115, 0.125)), FUR, "hind{s}", mirror=True)
    k.add("shin", tube([(0.128, 0.24, 0.13), (0.134, 0.255, 0.08), (0.134, 0.235, 0.04)], [0.056, 0.046, 0.042]), FUR,
          "hind{s}", mirror=True)
    for nm, bone, fy in (("paw", "leg{s}", -0.185), ("hpaw", "hind{s}", 0.2)):
        k.add(nm, ell((0.134, fy, 0.025), (0.05, 0.062, 0.027)), FOOT, bone, mirror=True)
        for i, dx in enumerate((-0.033, -0.011, 0.011, 0.033)):
            b0 = np.array([0.134 + dx, fy - 0.045 + abs(dx) * 0.45, 0.022])
            d = unit(dx * 7, -1, -0.05)
            k.add(f"{nm}toe{i}", tube([b0, b0 + d * 0.022], [0.015, 0.014]), FOOT, bone, mirror=True)
            t0 = b0 + d * 0.028 + (0, 0, 0.004)
            k.add(f"{nm}claw{i}", outward(blade([t0, t0 + d * 0.02 + (0, 0, -0.003), t0 + d * 0.036 + (0, 0, -0.02)],
                                                [0.0115, 0.009, 0.002], (d[1], -d[0], 0), 0.75)), CLAW, bone, fuse=False,
                  mirror=True, surface="shell")
    k.paint(lambda P: inside(P[:, 2] - (0.056 + 0.008 * tri(np.arctan2(P[:, 0], P[:, 1]) * 5)), 0.003), FOOT,
            on=["paw", "hpaw", "leg", "shin"])

    # --- the grizzled saddle: grey from the crown to the rump, its edge ragged, in a few thick locks that lift clear ------------------------
    def saddle(P):
        y = P[:, 1]
        edge = 0.335 + 0.05 * np.clip((-0.08 - y) / 0.15, 0, 1) + 0.02 * np.clip((y - 0.2) / 0.15, 0, 1)
        edge = edge - 0.018 + 0.024 * tri(y * 12)
        return inside(edge - P[:, 2], 0.003) * (y > -0.24)
    k.paint(saddle, GREY, on=["body", "rump", "nape", "chest", "thigh", "shoulder"])
    def crown(P):
        P = PIVOT + (P - PIVOT) / BIG
        wide = 0.052 + 0.012 * tri(P[:, 1] * 22) - 0.35 * np.clip(-0.27 - P[:, 1], 0, 1)
        return inside(np.abs(P[:, 0]) - wide, 0.003) * (P[:, 2] > 0.37) * (P[:, 1] < -0.18) * (P[:, 1] > -0.355)
    k.paint(crown, GREY, on=["head", "nape"])
    n = 0
    for row, (phi, ys, L, w) in enumerate(((0.0, (-0.12, 0.0, 0.12, 0.24), 0.165, 0.125),
                                            (0.6, (-0.08, 0.05, 0.18), 0.16, 0.125),
                                            (1.0, (0.0, 0.11, 0.22), 0.14, 0.11))):
        for i, y in enumerate(ys):
            for s in ((1, -1) if phi else (1,)):
                c = BC if y < 0.16 else np.array([0, 0.17, 0.285])
                rr = BR if y < 0.16 else np.array([0.16, 0.19, 0.165])
                q = (y - c[1]) / rr[1]
                if y < -0.1:                              # over the nape the back runs lower
                    c, rr, q = np.array([0, -0.16, 0.29]), np.array([0.13, 0.17, 0.142]), (y + 0.16) / 0.17
                f = math.sqrt(max(1 - q * q, 0.05))
                base = c + np.array([s * math.sin(phi) * rr[0] * f, y - c[1], math.cos(phi) * rr[2] * f])
                nrm = unit(s * math.sin(phi), 0.35 * q, math.cos(phi))
                down = np.array([s * math.cos(phi), 0, -math.sin(phi)]) * (0.3 * phi)
                d = unit(*(np.array([0, 1.0, 0]) + down + nrm * (0.17 + 0.06 * ((i + row) % 2))))
                k.add(f"lock{n}", lock(base - nrm * (0.04 - 0.008 * row), d, L * (1 + 0.12 * ((i * 7 + row * 3) % 3 - 1)), w, 0.05, up=nrm, flick=0.07),
                      GREY if (i + row) % 3 else GREY_DARK, "body", fuse=False)
                n += 1
    # the last of them, falling over the rump
    for i, phi in enumerate((-0.85, 0.0, 0.85)):
        d0 = unit(math.sin(phi), 0.95, math.cos(phi) * 0.95)
        p, nrm = on_ell((0, 0.21, 0.275), (0.16, 0.16, 0.163), d0)
        k.add(f"rumplock{i}", lock(p - nrm * 0.035 - np.array([0, 0.02, 0]), (math.sin(phi) * 0.6, 0.9, -0.22 + 0.1 * abs(phi)), 0.18, 0.11, 0.05, up=nrm),
              GREY if i % 2 else GREY_DARK, "body", fuse=False)
    for i, (x, y, L) in enumerate(((0, -0.31, 0.075), (0.036, -0.28, 0.07), (-0.036, -0.28, 0.07))):
        p, nrm = on_ell(H, HR, (x * 9, (y - H[1]) * 8, 1))
        k.add(f"crown{i}", lock(p - nrm * 0.006, (x * 3, 1, 0.3), L, 0.045, 0.022, up=nrm), GREY, "head", fuse=False)
    # brown tufts breaking the outline behind the cheeks
    for i, (b, d, L, w) in enumerate((((0.105, -0.29, 0.33), (0.62, 1, -0.15), 0.08, 0.055), ((0.1, -0.3, 0.285), (0.55, 1, -0.5), 0.08, 0.055),
                                      ((0.075, -0.3, 0.245), (0.4, 1, -0.9), 0.075, 0.05))):
        k.add(f"tuft{i}", lock(b, d, L, w, 0.035, up=(1, -0.3, 0.2)), FUR, "head", fuse=False, mirror=True)

    # --- the tail: thick, curling out behind to its right, four square rings of steel round it ----------------------------
    TP = [(0, 0.3, 0.215), (0.045, 0.4, 0.165), (0.12, 0.485, 0.115), (0.215, 0.515, 0.08), (0.29, 0.465, 0.06),
          (0.3, 0.375, 0.045), (0.275, 0.29, 0.026)]
    TR = [0.068, 0.055, 0.047, 0.041, 0.035, 0.026, 0.008]
    k.add("tail", tube(TP, TR, seg=18), TAIL, "tail", surface="scales")
    L = spline(TP, n=101)
    R = np.interp(np.linspace(0, 1, 101), np.linspace(0, 1, len(TR)), TR)
    for i, at in enumerate((22, 40, 56, 71)):
        d = L[at + 1] - L[at - 1]
        k.add(f"ring{i}", ring_band(L[at], d, R[at] + 0.006, 0.03, thick=0.02, nu=49), RING, "tail", fuse=False,
              surface="metal")

    # --- the nose, the chisels, the whiskers ------------------------------------------------------------------------------
    k.add("nose", ell((0, -0.49, 0.345), (0.036, 0.02, 0.022), deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)),
          NOSE, "head", fuse=False, surface="skin")
    for s, side in ((1, "R"), (-1, "L")):
        k.add(f"chisel{side}", chisel(s * 0.024, (0, -0.474, 0.285), 0.044, 0.026, 0.165), STEEL, "head", fuse=False,
              surface="metal")
    for i, d in enumerate(((1, -0.12, 0.3), (1, -0.05, 0.0), (1, 0.0, -0.32))):
        r.whisker(k, (0.066, -0.455, 0.305 + 0.008 * (1 - i)), d, 0.1, 0.0062, WHISKER, name=f"whisker{i}")
    # the mouth's line under the pads
    k.decal((0.05, -0.462, 0.268), unit(0.45, -1, -0.35), (0.03, 0.007), INK, eps=0.003, rings=6, segs=36, mirror=True)
    # --- small dark eyes with a glint, cut along the top by a heavy brow ----------------------------------------------------
    CF, CD = srgb(FUR), srgb("#1E1512")
    def look(u, v):
        c = np.tile(CD, (len(u), 1))
        c[((u + 0.28) / 0.27) ** 2 + ((v - 0.12) / 0.27) ** 2 < 1] = (1, 1, 1)
        return c
    de = unit(0.62, -0.74, 0.34)
    E, _ = on_ell(H, HR, de)
    k.decal(E + (0.004, 0, 0.026), unit(0.6, -0.7, 0.6), (0.03, 0.011), PALE, up=(-0.25, 0, 1), eps=0.004, rings=6, segs=40, mirror=True)
    # The head as it stands is the drawing's shape and a tenth too small for it: all of it grown about the nape
    grown = lambda q: PIVOT + (np.array(q, float) - PIVOT) * BIG
    for p in k.parts:
        if p["bone"] in ("head", "earR", "earL"):
            p["V"] = grown(p["V"])
    for q in k.decals:
        q["c"], q["half"] = grown(q["c"]), (q["half"][0] * BIG, q["half"][1] * BIG)
    E = grown(E)
    def eyes(state):
        r.lay_eyes(k, state, E, de, (0.028 * BIG, 0.027 * BIG), look, lambda u: 0.42 + 0.35 * u, lambda u: 0.1 + 0.45 * u, CF, srgb(INK),
                   line=0.18)

    k.build(voxel=0.0066, band=0.008, wband=0.05)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    ratchisel(*args())
