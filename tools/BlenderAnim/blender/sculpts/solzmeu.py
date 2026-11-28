# Solzmeu sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/solzmeu.py -- <the export's Solzmeu.glb> <out.glb>
# Carpathia No. 10239, the sun-stealer (Fire / Dragon), the zmeu of the folk tales. From its picture: a tall,
# long-limbed, man-shaped dragon standing upright, scaled in bronze with burnished gold plates (pauldrons, bracers,
# knee and shin plates, the belly's segmented plates); a proud dragon's head with a long snout, a glaring gold eye
# under a heavy brow and two long horns curving back; a great mane of flame from its crown over its shoulders and down
# its back; a blazing sun-disc caught behind its shoulders in a ring of flame, the halo it stole; broad bat wings of
# bronze membrane that fade to flame at their ragged lower edges, hanging round it like a cloak; one hand on its hip,
# the other hanging clawed; a long thick tail sweeping down and round on the ground, flames along its ridge.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, slab, lathe, srgb, inside, smoothstep, unit, eye_look, polygon, outward, args

# --- colours, sampled from the picture -----------------------------------------------------------------------------
BRONZE, BRONZEDEEP, GOLD, BELLY = "#A8702E", "#7E5020", "#E0B04A", "#D49A48"
MEMBRANE, FLAMEDEEP, FLAME, FLAMEPALE = "#7A4520", "#E86A12", "#FF8A1C", "#FFC23A"
SUN, SUNRING, HORN, INK = "#FFDC5A", "#FFB12A", "#C99A48", "#24160C"

# --- the frame (joints: body (0, 0, 0.95), head (0, -0.04, 1.27), arms (+-0.2, 0, 1.17), wings (+-0.14, 0.1, 1.17),
#     tail (0, 0.1, 0.82), legs (+-0.11, 0, 0.78))
HC = np.array([0.0, -0.075, 1.5])        # the head, a tenth larger than the picture's
HR = np.array([0.096, 0.1, 0.094])
SC = np.array([0.0, -0.19, 1.468])       # the long snout
SR = np.array([0.061, 0.094, 0.05])


def on_ell(c, r, d):
    d = np.array(d, float); c = np.array(c, float); r = np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def join(shapes):
    """Several closed shapes as one piece (one material for a glow)."""
    V, F, off = [], [], 0
    for v, f in shapes:
        V.append(np.asarray(v)); F.extend([[i + off for i in q] for q in f]); off += len(v)
    return np.vstack(V), F


def tongue(base, d, length, r0, flat_axis):
    """A tongue of flame: a tapering blade from its root along d, flattened across flat_axis, its tip curling up."""
    d = unit(*d)
    pts = [base, base + d * length * 0.4, base + d * length * 0.75 + np.array((0, 0, 0.02)),
           base + d * length + np.array((0, 0, 0.045))]
    return outward(blade(pts, [r0, r0 * 0.8, r0 * 0.45, r0 * 0.1], flat_axis, 0.5))


def torus(c, axis, R, r, seg=48, rings=14):
    prof = [(R + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, rings + 1)]
    return lathe(c, axis, prof, seg=seg)


def spike(base, d, length, w):
    """A solid spike or claw: a flat-faced kite hull from its root along d."""
    d = unit(*d)
    a = np.cross(d, (0, 0, 1.0))
    a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-3 else np.array((1.0, 0, 0))
    b = np.cross(d, a)
    base = np.asarray(base, float)
    return hull([base + a * w, base - a * w, base + b * w * 0.7, base - b * w * 0.7, base + d * length * 0.35 + a * w * 0.6,
                 base + d * length * 0.35 - a * w * 0.6, base + d * length])


def board(k):
    V = np.array([v.co[:] for v in k.ob.data.vertices])
    h = V[:, 2].max(); w = np.ptp(V[:, 0]); l = np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    a = math.radians(31.5)
    span = max(np.ptp(V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)), np.ptp(V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a)))
    print(f"KIT: board: square {sq:.3f}; sum {0.853 * w + 0.522 * l:.3f} ({(0.853 * w + 0.522 * l) / sq:.2f});"
          f" true span {span:.3f} ({span / sq:.2f})")


def solzmeu(src, out):
    k = Kit(src, coat="scales")

    # --- the trunk: a broad chest, a pinched waist, the hips; the belly's gold plates in segments
    k.add("chest", ell((0, -0.015, 1.12), (0.18, 0.125, 0.145), rot=(-6, 0, 0)), BRONZE, "body")
    for s in (1, -1):
        k.add(f"pec{'R' if s > 0 else 'L'}", ell((0.07 * s, -0.08, 1.14), (0.085, 0.06, 0.07)), BRONZE, "body")
    k.add("waist", ell((0, 0.0, 0.96), (0.118, 0.092, 0.13)), BRONZE, "body")
    k.add("hips", ell((0, 0.01, 0.81), (0.14, 0.1, 0.095)), BRONZE, "body")
    k.add("neck", tube([(0, 0.0, 1.2), (0, -0.035, 1.33), (0, -0.06, 1.44)], [0.07, 0.062, 0.06]), BRONZE, "head")
    def belly(P):
        return inside(np.abs(P[:, 0]) - (0.075 - 0.02 * smoothstep(1.2, 0.8, P[:, 2])), 0.004) \
            * inside(P[:, 1] + 0.02) * inside(P[:, 2] - 1.22) * inside(0.76 - P[:, 2])
    k.paint(belly, BELLY, on=["chest", "waist", "hips", "pec"])
    def plates(P):
        z = P[:, 2] + 0.5 * np.abs(P[:, 0])
        return belly(P) * inside(np.abs(np.mod(z - 0.78, 0.07) - 0.035) - 0.0045, 0.002)
    k.paint(plates, BRONZEDEEP, on=["chest", "waist", "hips", "pec"])
    # the neck's throat a paler gold
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.035, 0.004) * inside(P[:, 1] + 0.04) * inside(np.abs(P[:, 2] - 1.33) - 0.1),
            BELLY, on=["neck"])

    # --- the legs: long but strong, thighs fused into the hips, digitigrade shins, three gold-clawed toes
    for s, nm in ((1, "R"), (-1, "L")):
        bone = "leg" + nm
        hip, knee, ankle, toe = (0.11 * s, 0.0, 0.8), (0.13 * s, -0.05, 0.47), (0.14 * s, 0.035, 0.13), (0.15 * s, -0.09, 0.046)
        k.add("thigh" + nm, tube([hip, knee], [0.11, 0.074]), BRONZE, bone)
        k.add("calf" + nm, ell((0.135 * s, -0.005, 0.37), (0.06, 0.06, 0.1)), BRONZE, bone)
        k.add("shin" + nm, tube([knee, ankle], [0.07, 0.05]), BRONZE, bone)
        k.add("foot" + nm, tube([ankle, toe], [0.046, 0.04]), BRONZE, bone)
        k.add("pad" + nm, ell((0.15 * s, -0.07, 0.04), (0.055, 0.075, 0.036)), BRONZE, bone)
        for j, dx in enumerate((-0.035, 0.0, 0.035)):
            k.add(f"toe{nm}{j}", spike((0.15 * s + dx, -0.135, 0.04), (dx * 2, -1, -0.35), 0.075, 0.018), GOLD, bone,
                  fuse=False, surface="metal")
        k.add("knee" + nm, spike((0.13 * s, -0.1, 0.48), (0.15 * s, -0.5, 1), 0.13, 0.04), GOLD, bone, fuse=False,
              surface="metal")
        k.add("greave" + nm, hull([(0.105 * s, -0.08, 0.42), (0.165 * s, -0.08, 0.42), (0.1 * s, -0.04, 0.2),
                                   (0.17 * s, -0.04, 0.2), (0.135 * s, -0.11, 0.33), (0.135 * s, -0.06, 0.18),
                                   (0.135 * s, -0.035, 0.42)]), GOLD, bone, fuse=False, surface="metal")
        k.add("heel" + nm, spike((0.14 * s, 0.07, 0.15), (0, 1, 0.5), 0.08, 0.02), GOLD, bone, fuse=False,
              surface="metal")

    # --- the arms: one hand on the hip (+X), the other hanging clawed before the thigh; gold pauldrons, bracers
    for s, nm, elbow, hand in ((1, "R", (0.31, 0.04, 0.99), (0.175, -0.035, 0.85)),
                                (-1, "L", (-0.27, -0.02, 0.98), (-0.225, -0.085, 0.77))):
        bone = "arm" + nm
        sh = (0.2 * s, 0.0, 1.18)
        k.add("delt" + nm, ell((0.19 * s, 0.0, 1.17), (0.078, 0.075, 0.075)), BRONZE, bone)
        k.add("upper" + nm, tube([sh, elbow], [0.072, 0.058]), BRONZE, bone)
        k.add("fore" + nm, tube([elbow, hand], [0.058, 0.045]), BRONZE, bone)
        k.add("hand" + nm, ell(hand, (0.04, 0.045, 0.05)), BRONZE, bone)
        dfa = unit(*(np.array(hand) - np.array(elbow)))
        mid = np.array(elbow) + (np.array(hand) - np.array(elbow)) * 0.45
        k.add("bracer" + nm, outward(blade([mid - dfa * 0.06, mid + dfa * 0.07], [0.058, 0.05], (0, -1, 0), 0.8)),
              GOLD, bone, fuse=False, surface="metal")
        k.add("pauldron" + nm, hull([(0.13 * s, -0.07, 1.25), (0.13 * s, 0.07, 1.25), (0.27 * s, -0.07, 1.19),
                                     (0.27 * s, 0.07, 1.19), (0.2 * s, 0.0, 1.29), (0.29 * s, 0.0, 1.11),
                                     (0.2 * s, -0.09, 1.2), (0.2 * s, 0.09, 1.2)]), GOLD, bone, fuse=False,
              surface="metal")
        k.add("elbowspike" + nm, spike(np.array(elbow) + (0.02 * s, 0.03, 0), (0.4 * s, 1, -0.3), 0.08, 0.022), GOLD,
              bone, fuse=False, surface="metal")
        down = (0, -0.3, -1) if s < 0 else (-0.8, -0.3, -0.6)
        for j, off in enumerate((-0.025, 0.0, 0.025)):
            base = np.array(hand) + np.array((0.0, off - 0.02, -0.035)) if s < 0 else np.array(hand) + np.array((-0.02, off, -0.02))
            k.add(f"claw{nm}{j}", spike(base, down, 0.065, 0.014), GOLD, bone, fuse=False, surface="metal")

    # --- the head: a proud dragon's head, a long snout, a pale lower jaw, a heavy gold brow, two long horns back
    k.add("skull", ell(HC, HR), BRONZE, "head")
    k.add("snout", ell(SC, SR, rot=(6, 0, 0)), BRONZE, "head")
    k.add("jaw", ell((0, -0.165, 1.432), (0.05, 0.075, 0.027), rot=(-4, 0, 0)), BELLY, "head")
    k.add("cheek", ell((0, -0.06, 1.46), (0.095, 0.07, 0.06)), BRONZE, "head")
    k.paint(lambda P: inside(P[:, 2] - 1.447, 0.003) * (P[:, 1] < -0.09) * inside(P[:, 2] - 1.6), BELLY,
            on=["snout", "jaw", "cheek"])
    for s, nm in ((1, "R"), (-1, "L")):
        k.add("brow" + nm, spike((0.04 * s, -0.135, 1.545), (0.5 * s, 0.85, 0.15), 0.1, 0.022), GOLD, "head",
              fuse=False, surface="metal")
        hp = [(0.055 * s, -0.035, 1.585), (0.09 * s, 0.01, 1.655), (0.13 * s, 0.08, 1.7), (0.155 * s, 0.16, 1.71),
              (0.15 * s, 0.22, 1.69)]
        k.add("horn" + nm, outward(tube(hp, [0.032, 0.026, 0.019, 0.012, 0.005])), HORN, "head", fuse=False,
              surface="shell")
        for j, (z, ln) in enumerate(((1.46, 0.08), (1.42, 0.07))):
            k.add(f"frill{nm}{j}", spike((0.075 * s, -0.02 + 0.02 * j, z), (0.7 * s, 0.8, -0.1 - 0.2 * j), ln, 0.02),
                  GOLD, "head", fuse=False, surface="metal")
        k.add("nostril" + nm, ell((0.024 * s, -0.272, 1.488), (0.009, 0.008, 0.006), sub=2), INK, "head", fuse=False,
              surface="skin")

    # --- the mane of flame: a fused orange mass behind the head and down the neck, glowing tongues lifting from it
    k.add("manecore", ell((0, 0.04, 1.47), (0.13, 0.11, 0.14)), FLAMEDEEP, "head", surface="hair")
    k.add("manenape", ell((0, 0.07, 1.3), (0.15, 0.1, 0.14)), FLAMEDEEP, "body", surface="hair")
    head_tongues, body_tongues, pale = [], [], []
    for j, (dx, dy, dz, ln) in enumerate(((0.0, 0.9, 0.6, 0.2), (0.6, 0.7, 0.5, 0.2), (-0.6, 0.7, 0.5, 0.2),
                                          (1.0, 0.4, 0.2, 0.19), (-1.0, 0.4, 0.2, 0.19), (0.3, 1.0, 0.4, 0.2),
                                          (-0.3, 1.0, 0.4, 0.2), (0.9, 0.6, -0.4, 0.17), (-0.9, 0.6, -0.4, 0.17),
                                          (0.0, 1.0, -0.1, 0.18))):
        d = unit(dx, dy, dz)
        base = np.array((0, 0.04, 1.47)) + d * np.array((0.11, 0.09, 0.12))
        head_tongues.append(tongue(base, d + (0, 0.25, 0.25), ln * 1.25, 0.062, np.cross(d, (0, 0, 1)) + (0, 1e-3, 0)))
        if j < 5:
            pale.append(tongue(base + d * 0.01, d + (0, 0.3, 0.35), ln * 0.6, 0.034, np.cross(d, (0, 0, 1)) + (0, 1e-3, 0)))
    for j, (x, z, dx, dz, ln) in enumerate(((0.13, 1.3, 0.8, -0.2, 0.17), (-0.13, 1.3, -0.8, -0.2, 0.17),
                                            (0.08, 1.24, 0.5, -0.6, 0.18), (-0.08, 1.24, -0.5, -0.6, 0.18),
                                            (0.0, 1.22, 0.1, -0.7, 0.2), (0.16, 1.36, 0.9, 0.3, 0.15),
                                            (-0.16, 1.36, -0.9, 0.3, 0.15))):
        base = np.array((x, 0.1, z))
        d = unit(dx, 0.7, dz)
        body_tongues.append(tongue(base, d, ln * 1.2, 0.06, (0, 0, 1.0) if abs(dz) < 0.5 else (1.0, 0, 0)))
    k.add("flames", join(head_tongues), FLAME, "head", fuse=False, glow=FLAME, surface="hair")
    k.add("flamespale", join(pale), FLAMEPALE, "head", fuse=False, glow=FLAMEPALE, surface="hair")
    k.add("flamesback", join(body_tongues), FLAME, "body", fuse=False, glow=FLAME, surface="hair")

    # --- the stolen sun behind its shoulders, a little to +X: a blazing disc in a gold ring, flames round its rim
    sc = np.array((0.07, 0.25, 1.42)); sn = unit(0.25, -1, 0.05)
    k.add("sun", lathe(sc, sn, [(0, -0.02), (0.165, -0.02), (0.17, 0.0), (0.165, 0.02), (0, 0.02)], seg=56), SUN,
          "body", fuse=False, glow=SUN, surface="shell")
    k.add("sunring", torus(sc, sn, 0.19, 0.022), SUNRING, "body", fuse=False, glow=SUNRING, surface="metal")
    a_ = np.cross(sn, (0, 0, 1.0)); a_ /= np.linalg.norm(a_); b_ = np.cross(sn, a_)
    rays = []
    for i in range(14):
        t = 2 * math.pi * i / 14 + 0.1
        e = math.cos(t) * a_ + math.sin(t) * b_
        f = -math.sin(t) * a_ + math.cos(t) * b_
        L = 0.3 if i % 2 == 0 else 0.26
        r0 = sc + e * 0.2
        rays.append(hull([r0 + f * 0.045 + sn * 0.015, r0 + f * 0.045 - sn * 0.015, r0 - f * 0.045 + sn * 0.015,
                          r0 - f * 0.045 - sn * 0.015, sc + e * L + f * 0.012]))
    k.add("sunrays", join(rays), FLAME, "body", fuse=False, glow=FLAME, surface="shell")

    # --- the wings: broad bronze membranes hanging round it like a cloak, faces to the front and the back, fading to
    #     flame at their ragged lower edges; a gold claw at each wrist, bronze fingers
    ex, ez = unit(0.93, 0.37, 0), np.array((0, 0, 1.0))
    root = np.array((0.14, 0.12, 1.17))
    WING = [(0.0, 0.06), (0.25, 0.34), (0.3, 0.42), (0.33, 0.3), (0.35, -0.1), (0.37, -0.55), (0.37, -0.95),
            (0.3, -0.76), (0.24, -0.9), (0.18, -0.68), (0.11, -0.74), (0.05, -0.45), (0.0, -0.12)]
    LOW = [(0.2, -0.43), (0.36, -0.48), (0.37, -0.95), (0.3, -0.76), (0.24, -0.9), (0.18, -0.68), (0.11, -0.74),
           (0.07, -0.52)]
    k.add("wing", slab(WING, root, ex, ez, 0.02), MEMBRANE, "wing{s}", fuse=False, mirror=True, surface="leather")
    k.add("wingflame", slab(LOW, root, ex, ez, 0.028), FLAMEDEEP, "wing{s}", fuse=False, mirror=True, surface="leather")
    def W(a, b):
        return root + ex * a + ez * b
    k.add("wingarm", outward(tube([W(0, 0.04), W(0.14, 0.24), W(0.27, 0.36)], [0.04, 0.034, 0.03])), BRONZE,
          "wing{s}", fuse=False, mirror=True, surface="scales")
    for j, (a, b) in enumerate(((0.37, -0.95), (0.24, -0.9), (0.11, -0.74))):
        k.add(f"finger{j}", outward(tube([W(0.27, 0.36), W((0.27 + a) / 2 + 0.03, (0.36 + b) / 2), W(a, b + 0.03)],
                                         [0.028, 0.022, 0.014])), BRONZE, "wing{s}", fuse=False, mirror=True,
              surface="scales")
    k.add("wingclaw", spike(W(0.27, 0.36), (0.25, 0.1, 1), 0.13, 0.028), GOLD, "wing{s}", fuse=False, mirror=True,
          surface="metal")

    # --- the tail: thick at the root, down behind and round on the ground toward +X, flames along its ridge
    tp = [(0, 0.11, 0.86), (0, 0.28, 0.58), (0.04, 0.42, 0.26), (0.14, 0.47, 0.095), (0.32, 0.36, 0.078),
          (0.43, 0.14, 0.07), (0.41, -0.06, 0.072), (0.31, -0.12, 0.095)]
    tr = [0.085, 0.075, 0.064, 0.055, 0.047, 0.04, 0.032, 0.02]
    k.add("tail", tube(tp, tr), BRONZE, "tail")
    k.paint(lambda P: inside(P[:, 2] - 0.045, 0.004) * (np.hypot(P[:, 0], P[:, 1]) > 0.3), BELLY, on=["tail"])
    tailflames = []
    for i in range(2, 7):
        p = np.array(tp[i]); q = np.array(tp[i + 1])
        m = (p + q) / 2 + np.array((0, 0, tr[i] * 0.85))
        dd = unit(*(q - p))
        tailflames.append(tongue(m, dd * 0.5 + (0, 0, 1.0), 0.09 - 0.008 * i, 0.03, np.cross(dd, (0, 0, 1)) + (0, 1e-3, 0)))
    tailflames.append(tongue(np.array(tp[-1]) + (0, 0, 0.01), (-0.5, -0.3, 1), 0.12, 0.034, (0.5, -0.8, 0)))
    k.add("tailflames", join(tailflames), FLAME, "tail", fuse=False, glow=FLAME, surface="hair")

    k.build(voxel=0.0115, smooth=4, band=0.008, wband=0.08)
    board(k)

    # --- the eyes: glaring gold with a dark slit, their tops cut by the brow sloping down to the snout
    Lid, Ink, Ir, Pu = srgb(BRONZE), srgb(INK), srgb("#FFC52C"), srgb("#2A1406")
    def eye(u, v):
        c = np.tile(Ir, (len(u), 1))
        c[np.hypot(u - 0.65, v + 0.55) < 0.0] = Ir
        c[(np.abs(u + 0.05) < 0.17) & (np.abs(v) < 0.8)] = Pu
        c[np.hypot(u - 0.35, v - 0.25) < 0.16] = (1, 1, 1)
        r = np.hypot(u, v)
        c[r > 0.86] = Ink
        return c
    cut = [(math.cos(t), min(math.sin(t), 0.2 + 0.42 * math.cos(t))) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
    dE = unit(0.56, -0.76, 0.32)
    E, nE = on_ell(HC, HR, dE)
    def lay(state):
        f = eye_look(state, eye, Lid, Ink, line=0.16)
        for side in (1, -1):
            o = polygon([(side * a, b) for a, b in cut]) if state in ("Open", "Fierce") else None
            col = f if side == 1 else (lambda a, b, g=f: g(-a, b))
            k.decal(E * (side, 1, 1), nE * (side, 1, 1), (0.03, 0.024), col, eps=0.0018, outline=o, rings=20, segs=56)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    solzmeu(*args())
