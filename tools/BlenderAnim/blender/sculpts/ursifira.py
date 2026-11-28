# Ursifira (Carpathia No. 10237) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/ursifira.py -- <the export's Ursifira.glb> <out.glb>
# The second of the three Fates, built with Ursivia's gown, arms and head (ursivia.py, sibling("ursivia")). From its
# picture (docs/art/reference/gemini/carpathia/10237-Ursifira.jpg) and its brief (CP-dex-6-legends-and-mythicals.md,
# 237): the measurer. Tall in a green robe layered with hanging leaves of two greens, gold vines running down it and
# a gold band at its hem, the hem lifted at the front over slender green doe's legs and dark hooves; a thick shawl of
# leafy tufts round the shoulders; wide bell sleeves edged in gold; a doe's calm, mature green face with its eyes
# always shut, a dark nose, a gold tiara on the brow; broad leaf-shaped ears drooping out to the sides; branching
# olive antlers hung with little chains of gold beads; a long golden thread stretched between her hands, the left
# low and the right raised, three knots glowing like stars on it, its two ends hanging. The sparkles in the air are a
# drawn effect, left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, slab, lathe, outward, srgb, inside, unit, eye_look, polygon, args, sibling

uv = sibling("ursivia")
GC, GR, bell, round_gown, spiral, on_ell = uv.GC, uv.GR, uv.bell, uv.round_gown, uv.spiral, uv.on_ell

ROBE, ROBED, LEAF, LEAFD = "#4C8A46", "#2E6634", "#76B25C", "#3E7A3C"
SKIN, SKIND, GOLD, ANTLER = "#8CB078", "#6E9460", "#E4B64C", "#9C9868"
HOOF, NOSE, INK, STAR = "#3A3A2A", "#2C3826", "#2A3E26", "#FFE79A"

HC = np.array([0.0, -0.04, 1.055])
HR = np.array([0.07, 0.084, 0.086])


def leaf_outline(L, W):
    return [(0, 0), (0.22 * L, 0.42 * W), (0.55 * L, 0.5 * W), (0.85 * L, 0.25 * W), (L, 0), (0.85 * L, -0.25 * W),
            (0.55 * L, -0.5 * W), (0.22 * L, -0.42 * W)]


def gown_leaf(k, name, z, ang, L, W, colour, lift=0.012):
    """A leaf laid on the gown, its root at a height and an angle, hanging down its slope."""
    a = round_gown(z, ang, lift)
    b = round_gown(z - 0.08, ang, lift)
    down = unit(*(b - a))
    across = unit(*(round_gown(z, ang + 0.05, lift) - round_gown(z, ang - 0.05, lift)))
    k.add(name, slab(leaf_outline(L, W), a, down, across, 0.014), colour, "body", fuse=False, surface="leaf")


def ursifira(src, out_path):
    k = Kit(src, coat="cloth")

    # --- the robe: Ursivia's slender gown in green, its hem lifted high at the front over the legs ---------------
    k.add("gown", ell(GC, GR, deform=bell(0.5), sub=5), ROBE, "body", surface="cloth")
    k.add("train", ell((-0.08, 0.12, 0.04), (0.16, 0.15, 0.04), rot=(0, 0, -30)), ROBE, "body", surface="cloth")
    k.add("bodice", ell((0, 0.0, 0.8), (0.095, 0.075, 0.14)), ROBE, "body", surface="cloth")
    k.add("shoulders", ell((0, 0.0, 0.885), (0.125, 0.075, 0.05)), ROBE, "body", surface="cloth")
    # the gold band at the hem, and the dark of the robe's inside under the lifted front
    k.paint(lambda P: inside(P[:, 2] - 0.04, 0.004), GOLD, on=["gown", "train"])
    k.paint(lambda P: inside(-(P[:, 1] + 0.12), 0.01) * inside(P[:, 2] - 0.3, 0.01) * inside(np.abs(P[:, 0]) - 0.1, 0.02)
            * (P[:, 2] > 0.045), ROBED, on=["gown"])

    # --- the doe's legs under the lifted hem, dark hooves -------------------------------------------------------
    for s in (1, -1):
        n = "R" if s > 0 else "L"
        k.add(f"leg{n}", tube([(0.05 * s, -0.08, 0.34), (0.055 * s, -0.13, 0.17), (0.058 * s, -0.15, 0.05)],
                              [0.036, 0.03, 0.024]), SKIN, "root")
        k.add(f"hoof{n}", outward(lathe((0.058 * s, -0.162, 0.008), (0, -0.25, 1), [(0, 0), (0.03, 0), (0.024, 0.042), (0, 0.045)])),
              HOOF, "root", fuse=False, surface="shell")

    # --- leaves layered down the robe in rows, two greens; gold vines running down it -------------------------------
    rows = ((0.62, 9, 0.13, 0.065, 0.0), (0.47, 11, 0.15, 0.072, 0.29), (0.31, 13, 0.16, 0.08, 0.0),
            (0.16, 15, 0.15, 0.08, 0.21))
    for r, (z, n, L, W, off) in enumerate(rows):
        for i in range(n):
            ang = 2 * math.pi * i / n + off
            if r >= 2 and abs(math.atan2(math.sin(ang), math.cos(ang))) < 0.45:
                continue                                   # the lifted front shows the legs
            gown_leaf(k, f"leaf{r}_{i}", z, ang, L, W, LEAF if (i + r) % 2 else LEAFD)
    for i, (a0, a1) in enumerate(((0.5, 1.5), (-0.55, -1.7), (2.6, 3.9), (-2.5, -3.6))):
        path = spiral(0.74, 0.07, a0, a1, n=12, lift=0.022)
        k.add(f"vine{i}", outward(tube(path, [0.01] * len(path), seg=10)), GOLD, "body", fuse=False, surface="metal")

    # --- the shawl of leafy tufts round the shoulders -------------------------------------------------------------
    for i in range(14):
        a = 2 * math.pi * i / 14
        c = (0.1 * math.sin(a), -0.075 * math.cos(a), 0.915 - 0.01 * math.cos(a))
        k.add(f"tuft{i}", ell(c, (0.05, 0.048, 0.042)), LEAF if i % 2 else LEAFD, "body", surface="leaf")
        tip = np.array(c) + np.array([0.06 * math.sin(a), -0.045 * math.cos(a), -0.02])
        k.add(f"shawl{i}", slab(leaf_outline(0.09, 0.05), np.array(c) + (0, 0, 0.01), unit(*(tip - np.array(c))),
                                (math.cos(a), math.sin(a), 0), 0.014), LEAFD if i % 2 else LEAF, "body", fuse=False,
              surface="leaf")
    # the gold-edged opening down the front of the bodice
    k.add("lapel", outward(tube([(0.06, -0.07, 0.9), (0.02, -0.085, 0.8), (0.0, -0.085, 0.7)], [0.01, 0.01, 0.009])),
          GOLD, "body", fuse=False, surface="metal")
    k.add("lapel2", outward(tube([(-0.06, -0.07, 0.9), (-0.02, -0.085, 0.8), (0.0, -0.085, 0.7)], [0.01, 0.01, 0.009])),
          GOLD, "body", fuse=False, surface="metal")

    # --- the arms in wide bell sleeves edged in gold: the left low, the right raised -------------------------------
    hands = {}
    for s, el, hd in ((-1, (-0.19, -0.04, 0.73), (-0.25, -0.17, 0.67)), (1, (0.2, -0.06, 0.79), (0.255, -0.18, 0.865))):
        b = "armR" if s > 0 else "armL"
        sh = np.array((0.1 * s, 0.0, 0.875)); el = np.array(el); hd = np.array(hd)
        k.add(f"sleeve{b}", tube([sh, el], [0.042, 0.04]), ROBE, b, surface="cloth")
        d = unit(*(hd - el))
        k.add(f"bell{b}", lathe(el - d * 0.02, d, [(0, 0), (0.04, 0), (0.08, 0.13), (0.074, 0.135), (0.032, 0.02),
                                                   (0, 0.02)], seg=40), ROBE, b, fuse=False, surface="cloth")
        k.add(f"cuff{b}", lathe(el - d * 0.02 + d * 0.125, d, [(0.066, 0), (0.084, 0), (0.084, 0.016), (0.066, 0.016), (0.066, 0)], seg=40),
              GOLD, b, fuse=False, surface="metal")
        k.add(f"fore{b}", tube([el + d * 0.05, hd], [0.024, 0.021]), SKIN, b)
        k.add(f"hand{b}", ell(hd + (0, -0.006, 0), (0.028, 0.03, 0.03)), SKIN, b)
        hands[s] = hd

    # --- the golden thread stretched between her hands, three knots glowing on it, its ends hanging --------------
    hl, hr = hands[-1] + (0, -0.03, 0), hands[1] + (0, -0.03, 0)
    span = [hl + (hr - hl) * t + np.array([0, -0.02 * math.sin(math.pi * t), -0.05 * math.sin(math.pi * t)])
            for t in np.linspace(0, 1, 9)]
    k.add("thread", outward(tube(span, [0.011] * 9, seg=10)), GOLD, "body", fuse=False, surface="cloth", glow=GOLD)
    for s, h, bone in ((-1, hl, "armL"), (1, hr, "armR")):
        end = [h, h + (0.01 * s, -0.01, -0.12), h + (0.02 * s, -0.005, -0.26)]
        k.add(f"end{bone}", outward(tube(end, [0.011, 0.011, 0.008], seg=10)), GOLD, bone, fuse=False, surface="cloth",
              glow=GOLD)
        k.add(f"endknot{bone}", outward(ell(h + (0.015 * s, -0.008, -0.17), (0.02, 0.02, 0.022), sub=2)), STAR, bone,
              fuse=False, surface="cloth", glow=STAR)
    for t in (0.25, 0.5, 0.75):
        i = int(round(t * 8))
        k.add(f"knot{i}", outward(ell(span[i], (0.024, 0.024, 0.024), sub=2)), STAR, "body", fuse=False,
              surface="cloth", glow=STAR)

    # --- the head: a doe's long calm face, a dark nose, a gold tiara --------------------------------------------
    k.add("neck", tube([(0, 0.0, 0.88), (0, -0.02, 0.99)], [0.04, 0.036]), SKIN, "head")
    k.add("head", ell(HC, HR), SKIN, "head")
    k.add("muzzle", ell(HC + (0, -0.068, -0.05), (0.044, 0.062, 0.048), rot=(20, 0, 0)), SKIN, "head")
    k.add("nose", outward(ell(HC + (0, -0.124, -0.068), (0.016, 0.011, 0.011))), NOSE, "head", fuse=False,
          surface="skin")
    # the broad leaf ears, drooping out to the sides, a paler inside and a vein
    for s in (1, -1):
        b = "earR" if s > 0 else "earL"
        pts = [np.array(p) * (s, 1, 1) for p in ((0.055, -0.0, 1.1), (0.14, -0.025, 1.08), (0.22, -0.04, 1.02),
                                                 (0.255, -0.045, 0.95))]
        k.add(f"ear{b}", blade(pts, [0.035, 0.065, 0.05, 0.012], unit(0.1 * s, -1, 0.35), 0.3), SKIN, b, surface="leaf")
        def inner(P, s=s, pts=pts):
            mid = pts[1] + (pts[2] - pts[1]) * np.clip((P[:, 0] * s - 0.14) / 0.08, 0, 1)[:, None]
            m = (P[:, 0] * s > 0.09) * (P[:, 2] > 0.9) * (P[:, 2] < 1.12)
            return m * inside(P[:, 1] - mid[:, 1] + 0.004, 0.003) * inside(np.linalg.norm(P - mid, axis=1) - 0.046, 0.006)
        k.paint(inner, LEAF, on=[f"ear{b}"])
    # the antlers: a beam each, three tines, olive
    for s in (1, -1):
        def m(p, s=s):
            return np.array(p) * (s, 1, 1)
        beam = [m((0.03, -0.01, 1.12)), m((0.065, 0.0, 1.19)), m((0.095, 0.01, 1.26)), m((0.115, 0.02, 1.32))]
        k.add(f"beam{s}", tube(beam, [0.022, 0.019, 0.016, 0.011]), ANTLER, "head", surface="shell")
        for j, t in enumerate(([m((0.06, 0.0, 1.175)), m((0.1, -0.025, 1.2)), m((0.125, -0.03, 1.215))],
                               [m((0.09, 0.01, 1.245)), m((0.075, -0.012, 1.295)), m((0.07, -0.012, 1.325))],
                               [m((0.105, 0.015, 1.29)), m((0.145, 0.03, 1.31)), m((0.16, 0.035, 1.33))])):
            k.add(f"tine{s}{j}", tube(t, [0.016, 0.013, 0.01]), ANTLER, "head", surface="shell")
        # a little chain of gold beads hung between two tines
        a, c = m((0.125, -0.03, 1.215)), m((0.07, -0.012, 1.3))
        for q, tt in enumerate(np.linspace(0, 1, 5)):
            p = a + (c - a) * tt + np.array([0, -0.01, -0.03 * math.sin(math.pi * tt)])
            k.add(f"bead{s}{q}", outward(ell(p, (0.012, 0.012, 0.012), sub=2)), GOLD, "head", fuse=False, surface="metal")
    # the tiara: a gold point down the brow between two arcs
    tiara = polygon([(-1, 0.6), (-0.4, 0.1), (0, -1), (0.4, 0.1), (1, 0.6), (0.3, 0.35), (0, 0.6), (-0.3, 0.35)])
    tp = on_ell(HC, HR, (0, -0.7, 0.72))
    k.decal(tp, unit(0, -0.7, 0.72), (0.032, 0.02), GOLD, outline=tiara, eps=0.002, rings=10, segs=64)
    CK, CS = srgb(INK), srgb(SKIN)
    def mouth(u, v):
        c = np.tile(CS, (len(u), 1))
        c[np.abs(v - 0.3 * u * u + 0.05) < 0.3] = CK
        return c
    k.decal(HC + (0, -0.112, -0.095), unit(0, -0.75, -0.65), (0.015, 0.006), mouth, eps=0.002, rings=8, segs=40)

    k.build(voxel=0.0072, smooth=4, band=0.006, wband=0.05)

    # --- the eyes, always shut: a dark arc curving down with lashes; Fierce the arc tilted ------------------------
    L, K = srgb(SKIN), srgb(INK)
    def slit(u, v):
        c = np.tile(L, (len(u), 1))
        arc = -0.05 - 0.3 * (1 - u * u)
        c[(np.abs(u) < 0.86) & (np.abs(v - arc) < 0.17)] = K
        c[(u > 0.45) & (u < 0.95) & (np.abs(v - (arc - 0.15 - 0.6 * (u - 0.45))) < 0.12)] = K   # a lash at the corner
        return c
    def fierce(u, v):
        c = np.tile(L, (len(u), 1))
        c[(np.abs(u) < 0.86) & (np.abs(v - (-0.1 + 0.35 * u)) < 0.17)] = K
        return c
    de = unit(0.5, -0.82, 0.12)
    E = on_ell(HC, HR, de)

    def eyes(state):
        if state == "Open":
            f = slit
        elif state == "Fierce":
            f = fierce
        else:
            f = eye_look(state, slit, L, K, line=0.16)
        k.decal(E, de, (0.024, 0.016), f, up=(0, 0, 1), eps=0.0022, rings=20, segs=56, mirror=True)
    k.eye_states(eyes)
    k.export(out_path)


if __name__ == "__main__":
    ursifira(*args())
