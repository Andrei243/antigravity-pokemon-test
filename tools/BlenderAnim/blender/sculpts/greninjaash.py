# Ash-Greninja sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/greninjaash.py -- <Greninja-Ash.glb> <out.glb>
#
# The base with changes: Greninja's body, crouch, hands, feet, spots and eyes (greninja.py, copied, since its function
# takes nothing that reaches the parts; through it froakie.py's digits, sibling("froakie")). From the pictures: the
# body a brighter, deeper blue; the head's crest grown into Ash's cap: a broad pale cyan crest over the crown between
# a tall blue horn on -X and a great black blade sweeping up and out on +X (where Greninja's cream blade was), a red
# slash from the crest's top down the -X side of the face to the cheek, and black spiky tufts at both cheeks; the
# eyes larger, red in white. The pink tongue is wound round the neck over the mouth as before, but its end rises
# behind the head and arcs out to +X like a plume. On its back a great water shuriken of four pale cyan blades.
# Skeleton: the same as Greninja's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, slab, polygon, srgb, inside, unit, eye_look, args, sibling

fk = sibling("froakie")
gr = sibling("greninja_first")
BLUE, CREAM, CYAN, PINK, WHITE, RED, INK = ("#2A5EC4", "#EDE2A6", "#8ED6F2", "#EE8CA0", "#E8ECF4", "#D8303C",
                                            "#1A1C26")
BLACK, SLASH, WATER = "#1C1E26", "#D8402E", "#86D4F2"
web, splay = gr.web, gr.splay


def greninjaash(src, out):
    k = Kit(src, coat="scales")
    V = 0.0058
    LEAN = -0.53

    # --- the trunk (Greninja's) ---
    k.add("pelvis", ell((0, 0.04, 0.2), (0.08, 0.07, 0.062)), BLUE, "body")
    k.add("waist", ell((0, 0.0, 0.272), (0.058, 0.052, 0.062), rot=(-25, 0, 0)), BLUE, "body")
    k.add("chest", ell((0, -0.048, 0.358), (0.088, 0.068, 0.078), rot=(-25, 0, 0)), BLUE, "body")
    k.add("neck", ell((0, -0.088, 0.425), (0.046, 0.044, 0.042), rot=(-25, 0, 0)), BLUE, "body")
    k.add("shoulder", ell((0.075, -0.058, 0.4), (0.042, 0.044, 0.042)), BLUE, "arm{s}", mirror=True)
    def bib(P):
        z = P[:, 2]
        front = P[:, 1] - LEAN * (z - 0.272)
        return (inside(np.abs(P[:, 0]) - 0.056 * np.clip((z - 0.22) / 0.19, 0, 1), 0.003)
                * inside(front + 0.035, 0.006) * inside(z - 0.43, 0.004))
    k.paint(bib, CREAM, on=["chest", "waist", "neck"])

    # --- the head (Greninja's) ---
    HC = np.array([0.0, -0.11, 0.475])
    k.add("head", ell(HC, (0.084, 0.08, 0.07)), BLUE, "head")
    k.add("snout", ell((0, -0.163, 0.452), (0.06, 0.05, 0.038)), BLUE, "head")
    T = np.array([0.0, -0.075, -0.075])
    # the broad pale cyan crest over the crown, wider and taller than Greninja's plate
    k.add("crest", hull(np.array([(-0.03, -0.056, 0.6), (0.03, -0.056, 0.6), (0.1, 0.03, 0.682),
                                  (-0.088, 0.03, 0.69), (0.0, 0.0, 0.708),
                                  (-0.03, -0.038, 0.6), (0.03, -0.038, 0.6), (0.1, 0.046, 0.682),
                                  (-0.088, 0.046, 0.69), (0.0, 0.02, 0.712)]) + T), CYAN, "head", fuse=False)
    # the red slash: from the crest's top down the -X side of the face to the cheek
    # a strip lying on the crest's front face, then paint on the head itself
    cn = unit(0, -0.89, 0.47)
    top, low = np.array([0.008, -0.004, 0.703]) + T, np.array([-0.03, -0.06, 0.6]) + T
    across = np.cross(cn, low - top); across /= np.linalg.norm(across)
    sl = [top + across * 0.011, top - across * 0.011, low + across * 0.014, low - across * 0.014]
    k.add("slash", hull(np.vstack([np.array(sl) + cn * 0.0055, np.array(sl) + cn * 0.0015])), SLASH, "head",
          fuse=False)
    a0, a1 = np.array([-0.026, 0.534]), np.array([-0.084, 0.47])
    ad = (a1 - a0) / np.linalg.norm(a1 - a0)
    def slash(P):
        q = np.stack([P[:, 0], P[:, 2]], axis=1) - a0
        along = q @ ad
        dist = np.abs(q[:, 0] * ad[1] - q[:, 1] * ad[0])
        return (inside(dist - 0.011, 0.0018) * inside(-along, 0.002) * inside(along - np.linalg.norm(a1 - a0), 0.004)
                * (P[:, 1] < -0.1) * (P[:, 2] > 0.516))
    k.paint(slash, SLASH, on=["head"])
    # the two great black fins, a matched pair sweeping up, out and back from the head's sides
    bl = np.array([(0.04, -0.045, 0.585), (0.088, -0.01, 0.565), (0.08, -0.055, 0.625), (0.18, 0.1, 0.7),
                   (0.12, 0.05, 0.655)]) + T
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        off = 0.011 * unit(0.35 * s, -1, 0.1)
        k.add("blade" + ("R" if s > 0 else "L"), hull(np.vstack([bl * m + off, bl * m - off])), BLACK, "head",
              fuse=False)
    # the red fin down the middle of the head, from the brow over the face to the nose
    def ridge(c, r, angles, half=0.0045, rise=0.011):
        pts = []
        for th in np.radians(angles):
            p = c + np.array([0.0, -r[1] * math.sin(th), r[2] * math.cos(th)])
            n = unit(0.0, -math.sin(th) / r[1], math.cos(th) / r[2])
            for x in (half, -half):
                pts += [p + (x, 0, 0) - n * 0.004, p + (x * 0.7, 0, 0) + n * rise]
        return hull(np.array(pts))
    k.add("finHead", ridge(HC, (0.084, 0.08, 0.07), (12, 30, 50, 68, 82)), SLASH, "head", fuse=False)
    k.add("finSnout", ridge(np.array([0.0, -0.163, 0.452]), (0.06, 0.05, 0.038), (25, 45, 65, 80), rise=0.009),
          SLASH, "head", fuse=False)
    # black spiky tufts at both cheeks, beside the eyes
    for s in (1, -1):
        for i, (tip, w) in enumerate((((0.128, -0.12, 0.5), 0.016), ((0.118, -0.135, 0.455), 0.014),
                                      ((0.1, -0.15, 0.43), 0.012))):
            root = np.array([0.07 * s, -0.135, 0.48 - 0.018 * i])
            tp = np.array(tip) * np.array([s, 1, 1.0])
            d = tp - root; d /= np.linalg.norm(d)
            side = np.cross(d, (0, -1.0, 0)); side /= np.linalg.norm(side)
            k.add(f"tuft{i}{'R' if s > 0 else 'L'}",
                  hull([root + side * w, root - side * w, root + (0, -0.012, 0), root + (0, 0.012, 0), tp]),
                  BLACK, "head", fuse=False)

    # --- the tongue: wound round the neck under the chin; its end rises behind the head and arcs out to +X ---
    NC = np.array([0.0, -0.082, 0.418])
    ring = []
    for a in np.linspace(0, 2 * math.pi, 19)[:-1]:
        th = math.radians(50) + a
        x, y = 0.072 * math.sin(th), NC[1] + 0.068 * math.cos(th)
        z = NC[2] + 0.02 * math.cos(th)
        ring.append((x, y, z))
    ring.append(ring[0]); ring.append(ring[1])
    k.add("scarf", tube(ring, [0.024] * len(ring), seg=20), PINK, "head", fuse=False, surface="skin")
    r0 = np.array(ring[0])
    trail = [r0, r0 + (0.03, 0.03, 0.05), r0 + (0.055, 0.05, 0.13), r0 + (0.1, 0.06, 0.2), r0 + (0.155, 0.055, 0.23),
             r0 + (0.2, 0.04, 0.22)]
    k.add("trail", blade(trail, [0.022, 0.024, 0.025, 0.024, 0.022, 0.02], unit(0.52, -0.85, 0.1), 0.6), PINK,
          "head", fuse=False, surface="skin")

    # --- the water shuriken on its back: four pale cyan blades about a hub, its face to the back ---
    HUB = np.array([0.0, 0.09, 0.42])
    nb = unit(0.15, 1, 0.12)
    ea = np.array([1.0, 0, 0]) - nb * nb[0]; ea /= np.linalg.norm(ea)
    eb = np.cross(nb, ea)
    k.add("hub", ell(HUB, (0.03, 0.018, 0.03)), WATER, "body", fuse=False, surface="skin", glow="#38C0F0")
    for i in range(4):
        a = math.radians(45 + 90 * i)
        d = math.cos(a) * ea + math.sin(a) * eb
        q = np.cross(nb, d)
        k.add(f"shuriken{i}", slab([(0.0, -0.03), (0.08, -0.036), (0.25, 0.0), (0.14, 0.024), (0.0, 0.03)],
                                   HUB, d, q, 0.016), WATER, "body", fuse=False, surface="skin", glow="#38C0F0")

    # --- arms (Greninja's) ---
    SH, EL, WR = np.array((0.078, -0.06, 0.405)), np.array((0.14, -0.075, 0.335)), np.array((0.12, -0.155, 0.255))
    k.add("upper", tube([SH, (0.115, -0.065, 0.38), EL], [0.03, 0.027, 0.024]), BLUE, "arm{s}", mirror=True)
    k.add("fore", tube([EL, (0.138, -0.12, 0.29), WR], [0.024, 0.021, 0.019]), BLUE, "arm{s}", mirror=True)
    HB = np.array((0.118, -0.172, 0.24))
    k.add("hand", ell(HB, (0.022, 0.024, 0.016)), BLUE, "arm{s}", mirror=True)
    fd, fs = (0.15, -0.75, -0.6), (0.06, 0, -0.01)
    fk.digits(k, "finger", HB, fd, fs, 0.06, 0.009, BLUE, "arm{s}", tip=BLUE, tip_r=0.0155)
    web(k, "palmweb", HB, splay(HB, fd, fs, 0.06), np.cross(unit(*fd), unit(*fs)), CREAM, "arm{s}")

    # --- legs (Greninja's) ---
    HIP, KN, AN = np.array((0.055, 0.03, 0.2)), np.array((0.19, -0.09, 0.15)), np.array((0.17, 0.0, 0.035))
    k.add("thigh", tube([HIP, (0.13, -0.02, 0.19), KN], [0.074, 0.068, 0.052]), BLUE, "leg{s}", mirror=True)
    k.add("shin", tube([KN, (0.192, -0.06, 0.085), AN], [0.045, 0.035, 0.027]), BLUE, "leg{s}", mirror=True)
    FB = np.array((0.172, -0.03, 0.022))
    k.add("foot", ell(FB + (0, 0.02, 0.004), (0.026, 0.04, 0.02)), BLUE, "leg{s}", mirror=True)
    td, ts = (0.3, -1.0, -0.08), (0.075, 0, 0)
    fk.digits(k, "toe", FB, td, ts, 0.085, 0.01, BLUE, "leg{s}", tip=BLUE, tip_r=0.017)
    web(k, "footweb", FB, splay(FB, td, ts, 0.085), (0, 0, 1), CREAM, "leg{s}")

    k.decal((0.2, -0.135, 0.17), unit(0.4, -1, 0.4), (0.032, 0.026), WHITE, eps=0.002, rings=12, segs=48,
            mirror=True)
    k.decal((0.118, -0.088, 0.385), unit(0.5, -1, 0.35), (0.018, 0.015), WHITE, eps=0.002, rings=12, segs=48,
            mirror=True)

    k.build(voxel=V, smooth=4, band=0.008, wband=0.04)

    # --- the eyes: Greninja's almond, larger and rounder, red in white ---
    CW, CR, CK, CN = srgb(WHITE), srgb(RED), srgb(INK), srgb(BLUE)
    cut = polygon([(-1.3, -1.3), (1.3, -1.3), (1.3, 0.85), (-1.3, 0.35)])
    def almond(th):
        return min(1.0, cut(th))
    def eye(u, v):
        c = np.tile(CW, (len(u), 1))
        c[((u + 0.1) / 0.6) ** 2 + ((v + 0.05) / 0.8) ** 2 < 1] = CR
        c[((u + 0.1) / 0.28) ** 2 + ((v + 0.05) / 0.4) ** 2 < 1] = CK
        c[((u - 0.12) / 0.13) ** 2 + ((v - 0.22) / 0.15) ** 2 < 1] = CW
        return c
    E = np.array([0.038, -0.18, 0.49])
    de = unit(0.4, -1, 0.15)
    def eyes(state):
        k.decal(E, de, (0.029, 0.024), eye_look(state, eye, CN, CK, line=0.15), eps=0.002, rings=20, segs=56,
                mirror=True, outline=almond)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    greninjaash(*args())
