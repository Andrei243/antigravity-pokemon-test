# Lunacolac sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lunacolac.py -- <the export's Lunacolac.glb> <out.glb>
# Carpathia No. 10240, the moon-eater (Dark / Sound), the varcolac. From its picture: a vast wolf of night-blue fur
# flecked with white stars; a thick shaggy mane like the night sky, darker than the coat, its largest mass, over the
# neck, the shoulders and down the chest to the elbows and over the withers; the head raised to howl, the jaws open
# round a glowing silver crescent, a bite of the moon; white fangs, a black nose; two small full moons for eyes; tall
# pointed ears; strong legs on broad paws with pale claws; a big bushy tail swept up behind. The rings of its howl
# drawn in the air are left out (a drawn effect); the howl is kept as a head raised some 38 degrees, the jaws open
# round the moon, so that the face still reads from the front.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, slab, srgb, inside, smoothstep, unit, eye_look, lumpy, outward, args

# --- colours, sampled from the picture -----------------------------------------------------------------------------
NIGHT, MANE, MANEDEEP, LOCKTIP = "#2E3560", "#1C2142", "#151933", "#2A315A"
STAR, MOON, CRATER, MOUTH = "#E8EEFF", "#E9EEFA", "#AEB6CC", "#3A1828"
FANG, CLAW, NOSE, INK = "#F2F2F6", "#9EA4BA", "#0E0F18", "#0C0D16"

# --- the frame (joints: body (0, 0.04, 0.66), head (0, -0.4, 0.95), jaw (0, -0.56, 1.06), ears (+-0.08, -0.44, 1.2),
#     legs (+-0.16, -0.3, 0.55), hinds (+-0.16, 0.38, 0.55), tail (0, 0.44, 0.74))
HC = np.array([0.0, -0.63, 1.12])         # the skull, raised and carried clear of the mane's front
HR = np.array([0.18, 0.185, 0.17])
UP = unit(0, -0.72, 0.7)                  # the howl: the upper jaw up 44 degrees
SC = HC + UP * 0.19 + np.array((0, 0, 0.01))
HINGE = HC + np.array((0, -0.06, -0.085))
DOWN = unit(0, -0.94, -0.34)              # the lower jaw dropped wide, 20 degrees down
TIPCOL = "#3E4980"                        # the locks' paler tips
LX = 0.165


def on_ell(c, r, d):
    d = np.array(d, float); c = np.array(c, float); r = np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def spike(base, d, length, w):
    """A solid claw, fang or lock tip: a flat-faced kite hull from its root along d."""
    d = unit(*d)
    a = np.cross(d, (0, 0, 1.0))
    a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-3 else np.array((1.0, 0, 0))
    b = np.cross(d, a)
    base = np.asarray(base, float)
    return hull([base + a * w, base - a * w, base + b * w * 0.7, base - b * w * 0.7, base + d * length * 0.35 + a * w * 0.6,
                 base + d * length * 0.35 - a * w * 0.6, base + d * length])


def lock(base, d, length, r0):
    """A thick tapered lock of fur from its root along d, its tip lifting clear, flattened across the way it hangs."""
    d = unit(*d)
    flat = np.cross(d, (0, 0, 1.0))
    if np.linalg.norm(flat) < 1e-3:
        flat = np.array((1.0, 0, 0))
    lift = np.array((0, 0, 0.25 * length))
    pts = [base, base + d * length * 0.45, base + d * length * 0.8 + lift * 0.3, base + d * length + lift]
    return outward(blade(pts, [r0, r0 * 0.85, r0 * 0.5, r0 * 0.12], np.cross(d, flat), 0.55))


def flatlock(base, d, n, length, w, start=0.0, end=1.0, lift=0.0):
    """A broad flat lock of fur lying along the surface (outward normal n) from base along d: wide at its root,
    tapering to a point that lifts clear; start and end cut it to a part of its length (a dark root, a pale tip)."""
    n = unit(*n); d = np.array(d, float); d = d - n * (d @ n); d = unit(*d)
    a = np.cross(d, n)
    def at(t):
        return np.asarray(base, float) + d * length * t + n * (0.03 + 0.14 * t * t) * length + n * lift
    def half(t):
        return w * (1.0 - 0.35 * t) * (1 - t ** 3) + 1e-4
    # a smooth tapered blade flattened across the surface's normal (round, not faceted: fur, not slate)
    ts = np.linspace(start, min(end, 0.96), 4)
    pts = [at(t) for t in ts]
    radii = [max(half(t), 0.006) * (1.04 if start > 0 else 1.0) for t in ts]
    return outward(blade(pts, radii, n, 0.38))


def board(k):
    V = np.array([v.co[:] for v in k.ob.data.vertices])
    h = V[:, 2].max(); w = np.ptp(V[:, 0]); l = np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    a = math.radians(31.5)
    span = max(np.ptp(V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)), np.ptp(V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a)))
    print(f"KIT: board: square {sq:.3f}; sum {0.853 * w + 0.522 * l:.3f} ({(0.853 * w + 0.522 * l) / sq:.2f});"
          f" true span {span:.3f} ({span / sq:.2f})")


def lunacolac(src, out):
    k = Kit(src, coat="fur")

    # --- the trunk: deep in the chest, the belly within a quarter of the height of the ground at most
    k.add("trunk", ell((0, 0.06, 0.62), (0.21, 0.44, 0.215)), NIGHT, "body")
    k.add("rump", ell((0, 0.34, 0.66), (0.2, 0.17, 0.2)), NIGHT, "body")
    k.add("withers", ell((0, -0.12, 0.74), (0.2, 0.2, 0.18)), NIGHT, "body")

    # --- legs: thick, a little bent, fused shoulder and thigh masses, broad paws, pale claws
    for s, nm in ((1, "R"), (-1, "L")):
        fb, hb = "leg" + nm, "hind" + nm
        k.add("shoulder" + nm, ell((LX * s, -0.3, 0.5), (0.1, 0.13, 0.17)), NIGHT, fb)
        k.add("fore" + nm, tube([(LX * s, -0.31, 0.42), (0.17 * s, -0.27, 0.22), (0.17 * s, -0.33, 0.07)],
                                [0.085, 0.07, 0.065]), NIGHT, fb)
        k.add("paw" + nm, ell((0.17 * s, -0.37, 0.05), (0.085, 0.11, 0.05)), NIGHT, fb)
        k.add("thigh" + nm, ell((LX * s, 0.36, 0.5), (0.11, 0.15, 0.19)), NIGHT, hb)
        k.add("hindleg" + nm, tube([(LX * s, 0.4, 0.42), (0.17 * s, 0.47, 0.22), (0.17 * s, 0.42, 0.07)],
                                   [0.085, 0.068, 0.062]), NIGHT, hb)
        k.add("hpaw" + nm, ell((0.17 * s, 0.38, 0.049), (0.08, 0.105, 0.048)), NIGHT, hb)
        for bone, y in ((fb, -0.465), (hb, 0.29)):
            for j, dx in enumerate((-0.05, -0.017, 0.017, 0.05)):
                k.add(f"claw{bone}{j}", spike((0.17 * s + dx, y, 0.04), (dx * 2.5, -1, -0.5), 0.06, 0.016), CLAW, bone,
                      fuse=False, surface="shell")

    # --- the great mane, the largest mass: over the neck and shoulders, down the chest to the elbows, over the withers
    k.add("mane", ell((0, -0.33, 0.88), (0.27, 0.29, 0.3), deform=lumpy(7, 4, 0.08)), MANE, "body")
    k.add("bib", ell((0, -0.44, 0.58), (0.2, 0.14, 0.22), deform=lumpy(6, 3, 0.1)), MANE, "body")
    k.add("maneback", ell((0, -0.06, 0.85), (0.19, 0.2, 0.13), deform=lumpy(5, 3, 0.08)), MANE, "body")
    # fifteen thick tapered locks, flat-faced so they keep their points: a dark root and a paler tip each, lying
    # back and down round the mane's rim, the longest over the withers, their tips lifting clear
    LOCKS = [  # (direction from the mane's middle where it roots, the way it runs, length, width)
        ((0.0, -0.1, 1.0), (0.0, 0.85, 0.55), 0.32, 0.085), ((0.45, 0.0, 0.9), (0.35, 0.85, 0.45), 0.3, 0.08),
        ((-0.45, 0.0, 0.9), (-0.35, 0.85, 0.45), 0.3, 0.08), ((0.0, 0.5, 0.85), (0.0, 1.0, 0.25), 0.3, 0.08),
        ((0.85, -0.2, 0.5), (0.7, 0.6, 0.2), 0.25, 0.075), ((-0.85, -0.2, 0.5), (-0.7, 0.6, 0.2), 0.25, 0.075),
        ((1.0, -0.3, 0.0), (0.75, 0.5, -0.35), 0.24, 0.075), ((-1.0, -0.3, 0.0), (-0.75, 0.5, -0.35), 0.24, 0.075),
        ((0.85, -0.4, -0.5), (0.6, 0.3, -0.8), 0.22, 0.07), ((-0.85, -0.4, -0.5), (-0.6, 0.3, -0.8), 0.22, 0.07),
        ((0.75, 0.45, 0.4), (0.6, 0.8, 0.0), 0.24, 0.075), ((-0.75, 0.45, 0.4), (-0.6, 0.8, 0.0), 0.24, 0.075),
        ((0.4, -0.75, -0.6), (0.3, -0.2, -1.0), 0.2, 0.07), ((-0.4, -0.75, -0.6), (-0.3, -0.2, -1.0), 0.2, 0.07),
        ((0.0, -0.8, -0.65), (0.0, -0.1, -1.0), 0.2, 0.07)]
    roots, tips = [], []
    for at, d, ln, w in LOCKS:
        base, n = on_ell((0, -0.33, 0.88), (0.25, 0.27, 0.28), unit(*at))
        roots.append(flatlock(base, d, n, ln * 1.05, w * 1.25, 0.0, 0.72))
        tips.append(flatlock(base, d, n, ln * 1.05, w * 1.25, 0.6, 1.0, lift=0.006))
    for nm, group, col in (("locks", roots, MANEDEEP), ("locktips", tips, TIPCOL)):
        V, F, off = [], [], 0
        for v, f in group:
            V.append(v); F.extend([[i + off for i in q] for q in f]); off += len(v)
        k.add(nm, (np.vstack(V), F), col, "body", fuse=False, surface="fur")

    # --- the tail, big and bushy, swept up behind and out toward +X, darker than the coat
    # a long bushy plume: out of the rump, low behind, then swept up and out toward +X
    tp = [(0, 0.44, 0.76), (0.03, 0.58, 0.74), (0.1, 0.71, 0.84), (0.17, 0.79, 1.0), (0.2, 0.81, 1.16)]
    k.add("tail", tube(tp, [0.07, 0.11, 0.135, 0.12, 0.06]), MANE, "tail")
    PLUME = (((0.09, 0.7, 0.83), (0.14, 0.14, 0.13)), ((0.16, 0.78, 0.97), (0.135, 0.12, 0.15)),
             ((0.19, 0.81, 1.11), (0.1, 0.09, 0.11)))
    for j, (c, r) in enumerate(PLUME):
        k.add(f"plume{j}", ell(c, r, rot=(-25, 0, -25), deform=lumpy(5, 3, 0.09)), MANE, "tail")
    troots, ttips = [], []
    # broad locks lying along the plume toward its tip, on all its sides
    for j, (pi, at, ln, w) in enumerate(((0, (0.8, 0.1, 0.3), 0.2, 0.06), (0, (-0.8, 0.2, 0.3), 0.2, 0.06),
                                         (0, (0.0, 0.8, -0.3), 0.2, 0.06), (1, (0.9, 0.0, 0.2), 0.2, 0.06),
                                         (1, (-0.8, 0.3, 0.2), 0.19, 0.055), (1, (0.2, 0.9, 0.1), 0.19, 0.055),
                                         (2, (0.6, 0.2, 0.7), 0.17, 0.05), (2, (-0.5, 0.4, 0.7), 0.16, 0.05),
                                         (2, (0.0, -0.9, 0.3), 0.15, 0.045))):
        c, r = PLUME[pi]
        base, n = on_ell(c, r, unit(*at))
        d = (0.25, 0.3, 1.0)          # toward the plume's tip
        troots.append(flatlock(base, d, n, ln, w * 1.2, 0.0, 0.72))
        ttips.append(flatlock(base, d, n, ln, w * 1.2, 0.6, 1.0, lift=0.006))
    for nm, group, col in (("taillocks", troots, MANEDEEP), ("tailtips", ttips, TIPCOL)):
        V, F, off = [], [], 0
        for v, f in group:
            V.append(v); F.extend([[i + off for i in q] for q in f]); off += len(v)
        k.add(nm, (np.vstack(V), F), col, "tail", fuse=False, surface="fur")

    # --- the head: raised, the long upper jaw toward the sky, the lower jaw dropped, the mouth open round the moon
    k.add("skull", ell(HC, HR), NIGHT, "head")
    k.add("snout", ell(SC, (0.088, 0.19, 0.074), rot=(-44, 0, 0)), NIGHT, "head")
    # the mane's ruff round the back of the head, framing it from behind
    k.add("cheekfur", ell(HC + (0, 0.09, -0.07), (0.215, 0.14, 0.16), deform=lumpy(6, 3, 0.1)), MANE, "head")
    jc = HINGE + DOWN * 0.15
    k.add("lowerjaw", ell(jc, (0.075, 0.15, 0.046), rot=(20, 0, 0)), NIGHT, "jaw")
    k.add("gullet", ell(HINGE + unit(0, -0.95, 0.12) * 0.08, (0.07, 0.1, 0.07)), MOUTH, "head")
    k.add("nose", ell(SC + UP * 0.182, (0.036, 0.032, 0.03)), NOSE, "head", fuse=False, surface="skin")
    up_under = np.cross(UP, (1.0, 0, 0))            # the upper jaw's underside, square to its length
    for s in (1, -1):
        up_tip = SC + UP * 0.14 - up_under * 0.06 + np.array((0.05 * s, 0, 0))
        k.add(f"fang{'R' if s > 0 else 'L'}", spike(up_tip, (0.1 * s, -0.25, -1), 0.065, 0.018), FANG, "head",
              fuse=False, surface="shell")
        lo_tip = jc + DOWN * 0.11 + np.array((0.045 * s, 0, 0.035))
        k.add(f"lfang{'R' if s > 0 else 'L'}", spike(lo_tip, (0.05 * s, -0.2, 1), 0.05, 0.016), FANG, "jaw",
              fuse=False, surface="shell")
    # the crescent, the creature itself: a large glowing silver sickle held across the open jaws in front of the
    # teeth, its two horns up, its face turned to the front camera's three-quarter
    mc = HINGE + unit(0, -0.95, 0.1) * 0.27 + np.array((0, 0, 0.06))
    cn = unit(0.52, -0.85, 0.17)
    ex = unit(*np.cross((0, 0, 1.0), cn)); ez = np.cross(cn, ex)
    outer = [(0.12 * math.cos(t), 0.12 * math.sin(t)) for t in np.linspace(math.pi - 0.57, 2 * math.pi + 0.57, 40)]
    inner = [(0.1 * math.cos(t), 0.057 + 0.1 * math.sin(t)) for t in np.linspace(2 * math.pi + 0.06, math.pi - 0.06, 40)]
    k.add("moon", slab(outer + inner, mc, ex, ez, 0.04), MOON, "jaw", fuse=False, glow=MOON, surface="shell")

    # --- the ears: tall and pointed, up and a little back and out
    for s, nm in ((1, "R"), (-1, "L")):
        b0 = HC + np.array((0.095 * s, 0.05, 0.13))
        tip = b0 + np.array((0.06 * s, 0.05, 0.15))
        k.add("ear" + nm, blade([b0, (b0 + tip) / 2, tip], [0.055, 0.035, 0.006], unit(0, 1, -0.3), 0.45), NIGHT,
              "ear" + nm)
        k.add("earfur" + nm, lock(b0 + (0.0, 0.03, 0.0), (0.5 * s, 0.8, 0.3), 0.12, 0.04), MANEDEEP, "head",
              fuse=False, surface="fur")

    # --- stars flecked through the coat, the mane and the tail
    rs = np.random.RandomState(240)
    stars = []
    for c, r, n in (((0, -0.33, 0.88), (0.27, 0.29, 0.3), 12), ((0, 0.06, 0.62), (0.21, 0.44, 0.215), 10),
                    ((0.09, 0.7, 0.83), (0.14, 0.14, 0.13), 4), ((0.16, 0.78, 0.97), (0.135, 0.12, 0.15), 5)):
        for _ in range(n):
            d = rs.normal(size=3); d[2] = abs(d[2]) * 1.2 + 0.5
            p, _n = on_ell(c, r, d)
            stars.append((p, 0.017 + 0.007 * rs.rand()))
    def starry(P):
        m = np.zeros(len(P))
        for p, rr in stars:
            m = np.maximum(m, inside(np.linalg.norm(P - p, axis=1) - rr, 0.003))
        return m
    k.paint(starry, STAR)

    k.build(voxel=0.0132, smooth=4, band=0.008, wband=0.08)
    board(k)

    # --- the eyes: two small full moons, pale silver with grey seas, a dark rim
    Lid, Ink, Mo, Cr = srgb(NIGHT), srgb(INK), srgb(MOON), srgb(CRATER)
    def eye(u, v):
        c = np.tile(Mo, (len(u), 1))
        for cu, cv, cr in ((-0.22, 0.12, 0.3),):
            c[np.hypot(u - cu, v - cv) < cr] = Cr
        c[np.hypot(u, v) > 0.86] = Ink
        return c
    dE = unit(0.5, -0.72, 0.46)
    E, nE = on_ell(HC, HR, dE)
    def lay(state):
        f = eye_look(state, eye, Lid, Ink, line=0.16)
        for side in (1, -1):
            col = f if side == 1 else (lambda a, b, g=f: g(-a, b))
            k.decal(E * (side, 1, 1), nE * (side, 1, 1), (0.046, 0.043), col, eps=0.0018, rings=20, segs=56)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    lunacolac(*args())
