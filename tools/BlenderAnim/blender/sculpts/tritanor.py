# Tritanor (Carpathia No. 10069, Water) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tritanor.py -- <the export's Tritanor.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10069-Tritanor.jpg) and its brief (CP-dex-2-mountains, "69"): the great
# crested newt of the mountain lakes, slouched on two thick legs: a wide flat head held almost in profile, gold eyes with a
# slit under heavy brows, dark olive skin rough with warts, flame orange from its lip down throat, belly and the under side
# of the tail with dark spots over it, heavy arms, claws; and its crest, one skin from the brow to the end of the tail, orange
# at its root and olive above, whose rays run out in violet knobs, high as a sail over the back; the tail runs out behind and
# curls round to the front.
#
# Built on tritonel.py's Newt: the mirrored picture on the plane the game's front camera sees, the body one line from the tip
# of the tail to the nape. The sail stands in the plane of the back and hangs on whatever part of the line it grows from.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

t = sibling("tritonel")
b, v = t.b, t.v
SEEN, UPZ, Newt, spots, bead = b.SEEN, b.UPZ, t.Newt, t.spots, t.bead
ramp, mix, tint, build, surface_of, steady, lay_eyes, veil = b.ramp, b.mix, b.tint, b.build, b.surface_of, b.steady, b.lay_eyes, b.veil
finely = sibling("proteu").finely

PAL = dict(skin="#575338", deep="#3E3B29", orange="#F97A1C", shade="#C2561A", spot="#4C462B", ink="#17140E", bead="#848C7C", ring="#3B3726", claw="#8A7A62",
           root="#E07A25", sail="#8C8250", hem="#7E7748", vein="#5E4A2A", violet="#8E4BB8", violetlit="#CF8FEC", violetdark="#6B3392")

# ==== its lines (places of the mirrored picture) ================================================================================
LINE = [(704, 934, 7, 196), (800, 916, 27, 168), (892, 866, 38, 100), (934, 806, 44, -6), (874, 780, 50, -96), (768, 758, 60, -124), (664, 740, 76, -112), (560, 706, 112, -76), (448, 660, 148, -28), (374, 590, 160, 10), (330, 508, 152, 28), (300, 436, 138, 44), (274, 376, 112, 52)]
BACK = {0: (0.3, 1, -0.2), 2: (0.1, 1, -0.1), 3: (0, 1, 0), 6: (0.1, 1, 0), 7: (0.35, 1, -0.1), 8: (0.62, 0.75, -0.42), 9: (0.7, 0.45, -0.55), 12: (0.72, 0.36, -0.58)}
BELLY = {0: (140,), 3: (122,), 5: (118,), 7: (116,), 8.2: (108,), 9.5: (103,), 12: (100,)}
SCALE, MID, GROUND, SIZE = 850.0, 470.0, 938.0, 1.25
# the crest's rays: where each grows from (a place on the line, or degrees round the head from its crown), and its tip
RAYS = [("h", -34, 196, 262), ("h", -22, 212, 188), ("h", -4, 266, 122), ("h", 24, 340, 106), ("h", 56, 432, 110), (11.2, 0, 524, 204), (10.4, 0, 580, 296), (9.6, 0, 602, 386), (8.8, 0, 610, 486), (7.6, 0, 612, 592), (6.75, 0, 666, 590), (5.95, 0, 732, 592), (5.25, 0, 804, 626), (4.5, 0, 878, 664), (3.8, 0, 938, 708), (3.1, 0, 956, 748), (2.2, 0, 878, 782), (1.3, 0, 780, 846), (0.25, 0, 706, 924)]
KNOB = [0, 13, 17, 19, 22, 20, 19, 17, 14, 0, 15, 16, 14, 15, 11, 0, 8, 7, 0]


def gold(u, w):
    c = ramp(np.hypot(u, w), [(0, "#FFD84A"), (0.55, "#F2B51E"), (1.0, "#B97410")]); c[np.abs(u) < 0.2 * np.sqrt(np.clip(1 - (w / 0.86) ** 2, 0, 1))] = srgb("#17100A")
    c[np.hypot((u + 0.34) / 0.2, (w - 0.42) / 0.2) < 1] = 1.0; return c


def tritanor(src, out):
    k = Kit(src, coat="scales"); c = PAL; px = 1 / SCALE; rs = np.random.RandomState(7)
    n = Newt(k, c, SCALE, MID, GROUND, 52, LINE, BACK, BELLY); at, cord = n.at, n.cord
    k.add("trunk", cord.tube(0, 12, seg=30, step=4), c["skin"], "body"); n.bind([(3.6, "tail"), (6.8, "body"), (9.8, "body"), (11.6, "head")], ["body"], still=0.5); line = k.weigh
    def weigh(P, W, bi):                                                                          # a third of an arm's swing stays with the body, or its shoulder tears the belly
        W = line(P, W, bi)
        for o in "RL": W[:, bi["body"]] += W[:, bi[f"arm{o}"]] * 0.3; W[:, bi[f"arm{o}"]] *= 0.7
        return W
    k.weigh = weigh
    for s, o, P, R, foot in ((1, "R", [(524, 690, 40), (528, 760, 88), (520, 836, 104), (534, 896, 100)], (92, 80, 62, 54), (540, 912, 112)), (-1, "L", [(330, 716, -84), (268, 756, -110), (276, 818, -104), (290, 862, -92)], (92, 72, 54, 47), (272, 880, -84))):
        n.limb(f"leg{o}", P, R, f"leg{o}", guard=1.22); p = at(*foot); p[2] = 0.05
        n.hand(f"foot{o}", p + n.f * 0.03, n.f + n.side * 0.12 * s, UPZ, 58, 70, 46, f"leg{o}", fingers=4, thick=0.3, palm=(1.0, 1.2, 0.68), curl=0.2, claw=(c["claw"], 42))
    for s, o, P, R, d in ((1, "R", [(404, 486, 118), (446, 566, 176), (396, 640, 214)], (70, 58, 42), (-0.62, -0.6, 0.3)), (-1, "L", [(208, 500, -76), (160, 566, -84), (150, 622, -46)], (62, 50, 37), (-0.1, -1, 0.45))):
        Q = n.limb(f"arm{o}", P, R, f"arm{o}", guard=1.22); p = Q[-1] + SEEN(*d) * 0.03; k.add(f"wrist{o}", ell(Q[-1], (0.05,) * 3), c["skin"], f"arm{o}")
        n.hand(f"hand{o}", p, SEEN(*d), SEEN(-0.35, 0.35, 0.8), 40, 58, 38, f"arm{o}", fingers=4, thick=0.29, curl=0.25, claw=(c["claw"], 18), hold=0.7)
    # the head: broad, flat, its brows heavy over the eyes
    f = n.face(222, 352, 66, -36, 1); h = f.h; h.size = 0.9
    k.add("skull", h.put(ell((0, 0.03, 0.012), (150 * px, 128 * px, 74 * px))), c["skin"], "head")
    k.add("muzzle", h.put(ell((0, -0.115, -0.018), (126 * px, 82 * px, 54 * px))), c["skin"], "head")
    k.add("jaw", h.put(ell((0, -0.07, -0.082), (136 * px, 112 * px, 52 * px))), c["skin"], "head")
    k.add("throat", h.put(ell((0, 0.0, -0.13), (122 * px, 112 * px, 66 * px))), c["skin"], "head")
    for s in (1, -1):
        k.add(f"orbit{s}", h.put(ell((0.12 * s, -0.078, 0.034), (0.066, 0.07, 0.054))), c["skin"], "head"); k.add(f"nose{s}", h.put(ell((0.042 * s, -0.178, 0.01), (0.034, 0.032, 0.022))), c["skin"], "head")
        k.add(f"brow{s}", outward(tube([h((x * s, y, z)) for x, y, z in ((0.07, -0.134, 0.066), (0.112, -0.134, 0.078), (0.155, -0.1, 0.077), (0.17, -0.045, 0.06))], [0.009, 0.013, 0.014, 0.009], seg=10, per=4)), c["skin"], "head")
    # warts: over the back, the flanks, the arms, the thighs and the head
    W = []
    for q, a in [(q, a) for q in np.linspace(3.6, 11.6, 19) for a in (-1, 1)]:
        for j in range(3):
            q_ = q + rs.uniform(-0.25, 0.25); W.append((*cord.on(q_, a * (20 + 26 * j + rs.uniform(-11, 11))), rs.choice([7, 9, 11, 14, 18]) * (0.6 if q_ < 6.5 else 1), None))
    for Q, R in n.capsules:
        if len(Q) < 12: continue
        T = np.gradient(Q, axis=0)
        for i in np.linspace(3, len(Q) - 5, 5).astype(int):
            e = unit(*T[i]); near = unit(*np.cross(np.cross(e, SEEN(0.35, 0.2, 1)), e)); far = np.cross(e, near)
            for g in (-1.0, 0.0, 0.9): d = unit(*(near * math.cos(g + rs.uniform(-0.2, 0.2)) + far * math.sin(g))); W.append((Q[i] + d * R[i] / 1.22, d, rs.choice([8, 10, 13]), True)) if rs.rand() < 0.75 else None
    tree = surface_of(k, 0.0085, 4)
    lines = dict(zip(("legR", "legL", "armR", "armL"), [Q for Q, R in n.capsules if len(Q) >= 12]))
    bone_at = lambda P: min((np.linalg.norm(Q - P, axis=1).min(), nm) for nm, Q in lines.items())[1]
    for i, (p, d, r, limb) in enumerate(W):
        q = tree.ray_cast(Vector(p + d * 0.12), Vector(-d)); 
        if q[0] is None or np.linalg.norm(np.array(q[0]) - p) > 0.05: continue
        if limb is None and any((np.linalg.norm(Q - np.array(q[0]), axis=1) < R + 0.004).any() for Q, R in n.capsules): continue
        k.add(f"wart{i}", ell(np.array(q[0]) + d * r * px * 0.3, (r * px,) * 3, sub=2), c["skin"], bone_at(np.array(q[0])) if limb else "body")
    for i, (x, y, z, r) in enumerate(((0.03, 0.02, 0.1, 11), (0.08, 0.05, 0.09, 13), (0.13, 0.02, 0.075, 12), (0.1, -0.02, 0.09, 9), (0.05, -0.06, 0.09, 9), (0.16, 0.06, 0.045, 13), (0.17, 0.03, 0.02, 10), (0.12, 0.1, 0.07, 14), (0.04, 0.1, 0.095, 12), (0.03, -0.12, 0.06, 8), (0.07, -0.16, 0.04, 8), (0.16, 0.1, 0.02, 12))):
        for s in (1, -1):
            o = h((0, 0, 0)); w = h.way((x * s, y, z)); q = tree.ray_cast(Vector(o + w / np.linalg.norm(w) * 0.5), Vector(-w))
            if q[0] is not None: k.add(f"hwart{i}{s}", ell(np.array(q[0]), (r * px,) * 3, sub=2), c["skin"], "head")
    edgeof = lambda x: np.interp(np.abs(x), [0, 0.05, 0.1, 0.14, 0.17, 0.2], [-0.046, -0.048, -0.053, -0.052, -0.045, -0.05])

    def face(P, C, low):
        q = (P - h.c) @ h.M / h.size; x, y, z = q.T; hd = (np.linalg.norm(q * (1, 0.9, 1.2), axis=1) < 0.24) & (z > -0.24)
        lip = inside(z - edgeof(x), 0.0035) * inside(y - 0.035 - 0.35 * np.clip(-0.05 - z, 0, 1), 0.006) * hd
        C = mix(C, c["skin"], hd * (1 - lip) * (z > -0.075)); C = mix(C, c["orange"], lip); C = mix(C, c["shade"], lip * smoothstep(-0.13, -0.17, z) * 0.6)
        for s in (1, -1): C = mix(C, c["ring"], 0.85 * inside(np.linalg.norm(q - (0.15 * s, -0.112, 0.036), axis=1) - 0.05, 0.006))
        return C
    tree = surface_of(k, 0.0075, 4)
    def on(x, z, s=1):
        d = unit(x * 3.2 * s, -1, 0); p = h(np.array((x * s, -0.07, z)) + d * 0.4); return np.array(tree.ray_cast(Vector(p), Vector(-h.way(d)))[0])
    for s in (1, -1):
        X = np.linspace(0, 0.172, 26); k.add(f"lip{s}", outward(tube([on(x, float(edgeof(x)), s) for x in X], np.interp(np.linspace(0, 1, 26), [0, 0.9, 1], [0.0055, 0.0055, 0.0015]), seg=8, per=1)), c["ink"], "head", fuse=False)
        k.add(f"nostril{s}", outward(tube([on(0.04, 0.006, s), on(0.046, 0.012, s), on(0.054, 0.011, s)], [0.004, 0.0085, 0.0035], seg=8, per=3)), c["ink"], "head", fuse=False)
    spots(n, tree, "throat", [(205, 396, 6, 6), (254, 406, 9, 8), (292, 420, 7, 6), (316, 407, 5, 5), (142, 410, 7, 6), (168, 420, 6, 6), (214, 436, 8, 7), (250, 457, 9, 8), (194, 455, 10, 9), (152, 444, 6, 6)], c["spot"], "head")
    spots(n, tree, "spots", [(222, 496, 8, 7), (256, 498, 7, 7), (282, 538, 10, 14), (308, 510, 8, 10), (232, 560, 9, 10), (325, 557, 9, 9), (249, 546, 6, 6), (288, 588, 7, 7), (318, 613, 9, 11), (276, 619, 7, 9), (250, 634, 9, 12), (294, 665, 12, 15), (346, 668, 6, 6), (300, 705, 9, 8), (335, 717, 8, 7), (376, 733, 10, 8), (420, 740, 12, 11), (436, 676, 9, 12), (362, 752, 10, 7), (320, 740, 8, 7), (212, 527, 7, 9), (602, 766, 11, 10), (650, 786, 9, 7), (692, 790, 7, 6), (742, 792, 6, 5)], c["spot"], "body", share=lambda V: n.share(cord.k[cord.near(V)[0]]))
    # the crest, one skin
    a0, side = math.radians(52), n.side; mid = at(300, 436, 44)
    def flat(x, y):                                                                              # a place of the picture on the plane of its back, drawn half way to the picture's own
        return at(x, y, 44 - (x - 300) * 0.5)
    R, K = [], []
    for q, a, x, y in RAYS:
        if q == "h":
            g = math.radians(a); p = h((0, 0.03 + 128 * px * math.sin(g) * 0.92, 0.012 + 74 * px * math.cos(g) * 0.92)); K.append(13.0 if a < 40 else 12.0); tip = flat(x, y)
        else:
            p, d = cord.on(q, 0, -0.012); K.append(q); e = 44 - (x - 300) * 0.5
            if q < 8: e = (p + d * 0.1) @ SEEN(0, 0, 1) * SCALE                                       # over the tail it stands on the tail
            tip = at(x, y, e)
        m = p + (tip - p) * 0.5; R.append([p, m + SEEN(-0.02, 0.012, 0) * min(np.linalg.norm(tip - p) * 3, 1), tip])
    cut = [0.35, 0.26, 0.2, 0.2, 0.24, 0.24, 0.24, 0.26, 0.2, 0.24, 0.3, 0.3, 0.3, 0.26, 0.2, 0.2, 0.2, 0.2]
    G, C, u = veil(R, (c["root"], c["sail"], c["hem"], c["vein"]), cut=cut, valley=None, thick=0.026, nq=13)
    tips = np.array([r[-1] for r in R]); V = np.array(G[0]); root = np.stack([np.interp(u, np.arange(len(R)), [r[0][i] for r in R]) for i in range(3)], 1); up = np.linalg.norm(V - root, axis=1); full = np.interp(u, np.arange(len(R)), [np.linalg.norm(r[-1] - r[0]) for r in R])
    C = mix(C, c["root"], (1 - smoothstep(0.3, 0.62, up / full)) * 0.95); gr = np.abs(u - np.round(u)); C = mix(C, c["vein"], 0.75 * (gr < 0.02) * smoothstep(0.0, 0.1, up / full) * (up / full < 0.85))
    D = np.min([np.linalg.norm(V - q, axis=1) / max(0.016 + g * px * 2.7, 0.034) for q, g in zip(tips, KNOB) if g], axis=0); C = mix(C, c["violet"], inside(D - 1.0, 0.18))
    sh = n.share(np.interp(u, np.arange(len(R)), K)); tint(k, "sail", G, C, "body", share=sh, surface="skin")
    for i, (r, g) in enumerate(zip(R, KNOB)):
        if not g: continue
        d = unit(*(r[-1] - r[-2])); w = {q: float(z[0]) for q, z in cord.share(np.array([K[i]])).items()}; r0 = g * px
        sn = np.linspace(-2.4, 1.0, 18); S = tube([r[-1] + d * r0 * a for a in sn], [r0 * max(math.sqrt(max(1 - a * a, 0)) if a > -0.5 else 0, 0.74 - 0.5 * max(-a - 1.2, 0), 0.02) if a < 0.99 else r0 * 0.05 for a in sn], seg=14, per=1); P = np.array(S[0]); z = (P - r[-1]) @ unit(*SEEN(-0.35, 0.75, 0.6)) / r0
        tint(k, f"knob{i}", outward(S), ramp(z, [(-1.6, c["violetdark"]), (-0.3, c["violet"]), (0.45, c["violet"]), (0.8, c["violetlit"])]), "body", share=lambda P, w=w: {q: np.full(len(P), z) for q, z in w.items()}, surface="shell")
    for i, (x, y, r) in enumerate(((330, 356, 12), (384, 366, 17), (524, 552, 18), (720, 728, 13), (926, 846, 12))):
        near = SEEN(0, 0, 1); q = tree.ray_cast(Vector(at(x, y, 0) + near * 1.5), Vector(-near))
        if q[0] is None: continue
        p = np.array(q[0]); w = {q_: float(z[0]) for q_, z in cord.share(cord.k[cord.near(p[None])[0]]).items()} if i else None
        bead(k, f"bead{i}", p, q[1], r * px, c["bead"], "body" if w else "head", share=(lambda P, w=w: {q: np.full(len(P), z) for q, z in w.items()}) if w else None)
    fins = [p for p in k.parts if p["name"] == "sail"]
    build(k, skin=n.skin(face), voxel=0.0078, smooth=4, band=0.006, wband=0.034); [finely(p) for p in fins]
    E = []
    for s in (1, -1):
        w = h.way((0.72 * s, -0.68, 0.1)); E.append((steady(k, h((0.15 * s, -0.112, 0.036)), w, reach=0.0025), w))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.031, 0.028), t.DISC, gold, c["skin"], c["ink"], up=h.way((0, 0, 1)), rimwide=1.16, shut=1.05, line=0.18, rings=26, segs=72))
    v.at_size(k, SIZE); k.export(out)


if __name__ == "__main__":
    tritanor(*args())
