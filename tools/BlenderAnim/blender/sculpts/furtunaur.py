# Furtunaur sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/furtunaur.py -- <the export's Furtunaur.glb> <out.glb>
# Carpathia No. 10241, the storm-dragon (Dragon / Electric), the balaur the solomonari ride. From its picture: a long
# dragon flying with three heads on long serpentine necks, storm-grey scales with cloud-white bellies (the necks'
# fronts, the chest and the underside of the tail); each head long-snouted, a ragged crest of dark spikes swept back
# and two pale horns, glowing yellow eyes with a streak of blue lightning, fangs; two great bat wings raised high, torn
# like storm clouds, paler cloud patches and veins of lightning in them; lightning in the spines down its back and
# tail; a rider's harness of braided lightning round its chest, a ring at its front and an old wizard's book chained
# to its +X flank; four short clawed legs hanging; a long tail bending out to +X, a tuft of spines at its tip. The
# hailstones round it are a drawn effect and are left out. It hovers; the three heads are the skeleton's head,
# headL and headR, their necks fused to the chest, each on its own bone.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Euler
from sculptkit import Kit, ell, tube, blade, hull, slab, lathe, srgb, inside, unit, eye_look, polygon, outward, args

# --- colours, sampled from the picture -----------------------------------------------------------------------------
GREY, DARK, CLOUD, MEMBRANE = "#545C70", "#363B4C", "#DCE0EA", "#69748C"
PATCH, BOLT, HORN, MOUTH = "#9AA4BA", "#86D4FF", "#BFC4D0", "#2A1C26"
LEATHER, PAGE, IRON, FANG = "#7C4B2A", "#E6D8B8", "#A9AFBE", "#EEEEF2"
EYE, PUPIL, INK = "#FFE04E", "#1A1406", "#141620"

# --- the frame (joints: body (0, 0, 0.671), heads (0 and +-0.07, -0.16, 0.721), wings (+-0.08, 0.05, 0.771),
#     legs (+-0.09, -0.12, 0.621), hinds (+-0.09, 0.12, 0.621), tail (0, 0.2, 0.651), tail2 (0.06, 0.28, 0.231))
# Each head: (bone, the neck's points, the head's middle, yaw (+ turns the snout toward +X), pitch)
HEADS = [("head", [(0.0, -0.15, 0.75), (0.0, -0.22, 0.88), (0.0, -0.21, 1.0), (0.0, -0.235, 1.08)],
          (0.0, -0.28, 1.115), 0.0, 10.0),
         ("headR", [(0.07, -0.17, 0.73), (0.17, -0.25, 0.81), (0.26, -0.29, 0.88), (0.31, -0.31, 0.92)],
          (0.34, -0.345, 0.94), 30.0, 6.0),
         ("headL", [(-0.07, -0.17, 0.73), (-0.17, -0.25, 0.81), (-0.26, -0.29, 0.88), (-0.31, -0.31, 0.92)],
          (-0.34, -0.345, 0.94), -30.0, 6.0)]
SKULL = np.array([0.068, 0.074, 0.06])


def on_ell(c, r, d):
    d = np.array(d, float); c = np.array(c, float); r = np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def spike(base, d, length, w):
    """A solid spike, claw or fang: a flat-faced kite hull from its root along d."""
    d = unit(*d)
    a = np.cross(d, (0, 0, 1.0))
    a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-3 else np.array((1.0, 0, 0))
    b = np.cross(d, a)
    base = np.asarray(base, float)
    return hull([base + a * w, base - a * w, base + b * w * 0.7, base - b * w * 0.7, base + d * length * 0.35 + a * w * 0.6,
                 base + d * length * 0.35 - a * w * 0.6, base + d * length])


def torus(c, axis, R, r, seg=32, rings=12):
    prof = [(R + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, rings + 1)]
    return lathe(c, axis, prof, seg=seg)


def join(shapes):
    V, F, off = [], [], 0
    for v, f in shapes:
        V.append(np.asarray(v)); F.extend([[i + off for i in q] for q in f]); off += len(v)
    return np.vstack(V), F


def board(k):
    V = np.array([v.co[:] for v in k.ob.data.vertices])
    h = V[:, 2].max(); w = np.ptp(V[:, 0]); l = np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    a = math.radians(31.5)
    span = max(np.ptp(V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)), np.ptp(V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a)))
    print(f"KIT: board: square {sq:.3f}; sum {0.853 * w + 0.522 * l:.3f} ({(0.853 * w + 0.522 * l) / sq:.2f});"
          f" true span {span:.3f} ({span / sq:.2f})")


class Head:
    """One of the three storm heads, in its own frame (yaw, pitch) about its middle c."""

    def __init__(self, k, bone, c, yaw, pitch):
        self.k, self.bone, self.c = k, bone, np.array(c, float)
        self.M = np.array(Euler((math.radians(pitch), 0, math.radians(yaw))).to_matrix())
        self.yaw, self.pitch = yaw, pitch

    def at(self, v):
        return self.c + self.M @ np.array(v, float)

    def dir(self, v):
        return self.M @ unit(*v)

    def build(self):
        k, b, rot = self.k, self.bone, (self.pitch, 0, self.yaw)
        k.add(f"skull{b}", ell(self.c, SKULL, rot=rot), GREY, b)
        k.add(f"snout{b}", ell(self.at((0, -0.1, -0.012)), (0.044, 0.075, 0.034), rot=(self.pitch + 4, 0, self.yaw)),
              GREY, b)
        k.add(f"jaw{b}", ell(self.at((0, -0.088, -0.05)), (0.038, 0.068, 0.02), rot=(self.pitch - 10, 0, self.yaw)),
              CLOUD, b)
        k.add(f"gape{b}", ell(self.at((0, -0.09, -0.034)), (0.034, 0.06, 0.012), rot=(self.pitch - 4, 0, self.yaw)),
              MOUTH, b)
        k.add(f"brows{b}", ell(self.at((0, -0.025, 0.035)), (0.07, 0.05, 0.028), rot=rot), DARK, b)
        k.add(f"nose{b}", ell(self.at((0, -0.172, 0.01)), (0.022, 0.016, 0.014), sub=2), INK, b, fuse=False,
              surface="skin")
        for s in (1, -1):
            # fangs down from the upper jaw, the pale horns back and up, dark spikes back from the cheeks
            k.add(f"fang{b}{s}", spike(self.at((0.03 * s, -0.135, -0.035)), self.dir((0.1 * s, -0.2, -1)), 0.045, 0.011),
                  FANG, b, fuse=False, surface="shell")
            k.add(f"horn{b}{s}", outward(tube([self.at((0.035 * s, 0.02, 0.045)), self.at((0.06 * s, 0.08, 0.09)),
                                               self.at((0.075 * s, 0.15, 0.1))], [0.02, 0.014, 0.004])), HORN, b,
                  fuse=False, surface="shell")
            for j, (z, ln) in enumerate(((-0.01, 0.08), (-0.04, 0.065))):
                k.add(f"cheek{b}{s}{j}", spike(self.at((0.055 * s, 0.03, z)), self.dir((0.8 * s, 0.7, -0.15 * j)), ln, 0.018),
                      DARK, b, fuse=False, surface="scales")
        # the blue lightning streaking back from each eye: a small glowing blade laid along the skull
        sparks = [spike(self.at((0.058 * s, 0.025, 0.018)), self.dir((0.35 * s, 1, 0.15)), 0.07, 0.013) for s in (1, -1)]
        k.add(f"spark{b}", (np.vstack([sparks[0][0], sparks[1][0]]),
                            sparks[0][1] + [[i + len(sparks[0][0]) for i in f] for f in sparks[1][1]]),
              BOLT, b, fuse=False, glow=BOLT, surface="shell")
        # the ragged crest of dark spikes swept back over the head and down the nape, lightning between them
        for j in range(5):
            base = self.at((0.0, 0.0 + 0.03 * j, 0.05 - 0.012 * j))
            d = self.dir((0.25 * (1 if j % 2 else -1), 1, 0.7 - 0.12 * j))
            k.add(f"crest{b}{j}", spike(base, d, 0.11 - 0.008 * j, 0.022), DARK if j % 2 == 0 else BOLT, b, fuse=False,
                  surface="scales" if j % 2 == 0 else "shell")


    def eye_point(self, s):
        p, n = on_ell((0, 0, 0), SKULL, (0.6 * s, -0.62, 0.42))
        return self.c + self.M @ p, self.M @ n

    def lay(self, state, look, cut):
        f = eye_look(state, look, srgb(DARK), srgb(INK), line=0.16)
        for s in (1, -1):
            p, n = self.eye_point(s)
            o = polygon([(s * a, b) for a, b in cut]) if state in ("Open", "Fierce") else None
            col = f if s == 1 else (lambda a, b, g=f: g(-a, b))
            self.k.decal(p, n, (0.022, 0.018), col, eps=0.0016, outline=o, rings=20, segs=56, up=self.dir((0, 0, 1)))


def furtunaur(src, out):
    k = Kit(src, coat="scales")

    # --- the trunk, level: a deep chest, the belly behind it, cloud-white beneath
    k.add("chest", ell((0, -0.07, 0.7), (0.14, 0.16, 0.135)), GREY, "body")
    k.add("belly", ell((0, 0.09, 0.665), (0.125, 0.17, 0.115)), GREY, "body")
    k.add("shoulders", ell((0, -0.02, 0.78), (0.12, 0.13, 0.07)), GREY, "body")
    k.paint(lambda P: inside(P[:, 2] - 0.65, 0.004) * inside(np.abs(P[:, 0]) - 0.12) * inside(P[:, 1] - 0.24),
            CLOUD, on=["chest", "belly"])
    k.paint(lambda P: inside(P[:, 1] + 0.17, 0.004) * inside(np.abs(P[:, 0]) - 0.09) * inside(P[:, 2] - 0.8)
            * inside(0.58 - P[:, 2]), CLOUD, on=["chest"])

    # --- the necks, long and serpentine, cloud-white down their fronts; the heads
    heads = []
    for bone, pts, c, yaw, pitch in HEADS:
        k.add(f"neck{bone}", tube(pts + [tuple(np.array(c) + (0, 0.035, -0.03))], [0.068, 0.06, 0.054, 0.05, 0.048]),
              GREY, bone)
        P0 = np.array(pts + [tuple(c)])
        line = np.vstack([P0[i] + (P0[i + 1] - P0[i]) * t for i in range(len(P0) - 1) for t in np.linspace(0, 1, 30)])
        def front(P, line=line):
            near = np.argmin(((P[:, None, :] - line[None]) ** 2).sum(2), axis=1)
            off = P - line[near]
            dist = np.linalg.norm(off, axis=1) + 1e-9
            facing = (off[:, 1] - 0.4 * off[:, 2]) / dist
            return inside(dist - 0.09, 0.01) * inside(facing + 0.4, 0.08)
        k.paint(front, CLOUD, on=[f"neck{bone}"])
        h = Head(k, bone, c, yaw, pitch)
        h.build()
        heads.append(h)

    # --- spines down the back and the tail: dark blades with lightning between them
    for j, (y, z) in enumerate(((-0.06, 0.84), (0.02, 0.84), (0.1, 0.82), (0.18, 0.79), (0.26, 0.74))):
        k.add(f"spine{j}", spike((0, y, z - 0.02), (0.3 if j % 2 else -0.3, 0.8, 1), 0.09, 0.024),
              DARK if j % 2 == 0 else BOLT, "body", fuse=False, surface="scales" if j % 2 == 0 else "shell")

    # --- the legs: four short legs hanging tucked, clawed
    for s, nm in ((1, "R"), (-1, "L")):
        for bone, hip, knee, paw in (("leg" + nm, (0.09 * s, -0.12, 0.64), (0.11 * s, -0.17, 0.51), (0.115 * s, -0.12, 0.41)),
                                     ("hind" + nm, (0.09 * s, 0.13, 0.63), (0.115 * s, 0.21, 0.5), (0.115 * s, 0.17, 0.4))):
            k.add("thigh" + bone, ell(hip, (0.06, 0.075, 0.08)), GREY, bone)
            k.add("shin" + bone, tube([hip, knee, paw], [0.05, 0.04, 0.034]), GREY, bone)
            k.add("paw" + bone, ell(np.array(paw) + (0, -0.015, -0.01), (0.036, 0.045, 0.026)), GREY, bone)
            for j, dx in enumerate((-0.022, 0.0, 0.022)):
                k.add(f"claw{bone}{j}", spike(np.array(paw) + (dx, -0.05, -0.012), (dx * 3, -0.6, -1), 0.045, 0.011),
                      HORN, bone, fuse=False, surface="shell")

    # --- the tail: down behind from the rump, then bending out toward +X, white beneath, spines and a tuft
    t1 = [(0, 0.22, 0.65), (0.0, 0.33, 0.52), (0.035, 0.35, 0.36), (0.06, 0.29, 0.235)]
    t2 = [(0.06, 0.29, 0.235), (0.18, 0.31, 0.175), (0.31, 0.25, 0.16), (0.4, 0.14, 0.19)]
    k.add("tail", tube(t1, [0.085, 0.07, 0.058, 0.05]), GREY, "tail")
    k.add("tailtwo", tube(t2, [0.05, 0.042, 0.032, 0.02]), GREY, "tail2")
    k.paint(lambda P: inside(P[:, 2] - (0.2 + 0.25 * np.clip(0.32 - P[:, 1], 0, 1)), 0.006)
            * inside(0.45 - P[:, 1]) * (P[:, 1] > -0.0) * inside(P[:, 2] - 0.55), CLOUD, on=["tail"])
    for j, i in enumerate((1, 2)):
        p = np.array(t1[i]); k.add(f"tailspine{j}", spike(p + (0, 0.05, 0.0), (0.2, 1, 0.3), 0.08, 0.02),
                                   BOLT if j else DARK, "tail", fuse=False, surface="shell")
    for j, (d, ln) in enumerate((((0.6, -0.4, 0.8), 0.1), ((0.9, -0.2, 0.3), 0.09), ((0.4, -0.9, 0.4), 0.085),
                                 ((0.8, 0.3, 0.7), 0.08))):
        k.add(f"tuft{j}", spike(np.array(t2[-1]) + unit(*d) * 0.01, d, ln, 0.02), BOLT if j % 2 else DARK, "tail2",
              fuse=False, surface="shell")

    # --- the wings: raised high, faces to the front and the back, torn storm cloud: grey membrane, paler cloud
    #     patches, veins of lightning, dark struts and a claw at the wrist
    root = np.array((0.08, 0.06, 0.78))
    ex = unit(0.74, 0.3, 0.6)
    ez = np.array((0, 0, 1.0)) - ex * ex[2]; ez /= np.linalg.norm(ez)
    WING = [(0.0, 0.03), (0.34, 0.06), (0.58, 0.14), (0.53, -0.04), (0.57, -0.2), (0.46, -0.16), (0.47, -0.33),
            (0.36, -0.27), (0.31, -0.44), (0.22, -0.31), (0.13, -0.37), (0.06, -0.17), (0.0, -0.06)]
    k.add("wing", slab(WING, root, ex, ez, 0.02), MEMBRANE, "wing{s}", fuse=False, mirror=True, surface="leather")
    for j, (cu, cv, r) in enumerate(((0.4, -0.05, 0.075), (0.2, -0.15, 0.06), (0.33, -0.25, 0.05))):
        blob = [(cu + r * math.cos(t) * (1 + 0.25 * math.sin(3 * t + j)), cv + r * 0.75 * math.sin(t))
                for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
        k.add(f"cloud{j}", slab(blob, root, ex, ez, 0.026), PATCH, "wing{s}", fuse=False, mirror=True,
              surface="leather")
    for j, pts in enumerate((((0.25, 0.02), (0.31, -0.06), (0.28, -0.1), (0.36, -0.2)),
                             ((0.45, 0.06), (0.49, -0.03), (0.46, -0.07), (0.52, -0.14)))):
        # a jagged vein of lightning: a zigzag strip, thicker than the membrane so it shows on both faces
        left, right = [], []
        for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
            d = np.array((a1 - a0, b1 - b0)); d /= np.linalg.norm(d); nrm = np.array((-d[1], d[0])) * 0.009
            left += [tuple(np.array((a0, b0)) + nrm), tuple(np.array((a1, b1)) + nrm)]
            right += [tuple(np.array((a0, b0)) - nrm), tuple(np.array((a1, b1)) - nrm)]
        k.add(f"bolt{j}", slab(left + right[::-1], root, ex, ez, 0.03), BOLT, "wing{s}", fuse=False, mirror=True,
              glow=BOLT, surface="shell")
    def W(a, b):
        return root + ex * a + ez * b
    k.add("wingarm", outward(tube([W(0, 0.02), W(0.18, 0.05), W(0.34, 0.06)], [0.032, 0.028, 0.024])), DARK,
          "wing{s}", fuse=False, mirror=True, surface="scales")
    for j, (a, b) in enumerate(((0.58, 0.14), (0.57, -0.2), (0.47, -0.33), (0.31, -0.44))):
        k.add(f"finger{j}", outward(tube([W(0.34, 0.06), W((0.34 + a) / 2, (0.06 + b) / 2), W(a, b)],
                                         [0.018, 0.015, 0.009])), "#464C60", "wing{s}", fuse=False, mirror=True,
              surface="scales")
    k.add("wingclaw", spike(W(0.34, 0.07), ez + ex * 0.2, 0.06, 0.016), HORN, "wing{s}", fuse=False, mirror=True,
          surface="shell")

    # --- the harness: braided lightning round the chest behind the necks, a ring at the front, the book on +X
    hc = np.array((0.0, -0.02, 0.7)); R = (0.158, 0.148)
    strands = []
    for ph in (0.0, math.pi):
        pts = []
        for t in np.linspace(0, 2 * math.pi, 97):
            tw = 18 * t + ph
            x = (R[0] + 0.011 * math.cos(tw)) * math.sin(t)
            z = (R[1] + 0.011 * math.cos(tw)) * math.cos(t)
            pts.append(hc + (x, -0.011 * math.sin(tw) - 0.02 * math.cos(t), z))
        strands.append(outward(tube(pts[:-1] + [pts[0]], [0.014] * 97, seg=10, per=3)))
    k.add("braid", join(strands), BOLT, "body", fuse=False, glow=BOLT, surface="shell")
    k.add("ring", torus((0.0, -0.06, 0.55), (0, -1, 0.2), 0.03, 0.011), IRON, "body", fuse=False, surface="metal")
    bk = np.array((0.155, 0.1, 0.665))
    bn = unit(1, -0.15, 0.05)
    bu = np.array((0, 0, 1.0)); bv = np.cross(bu, bn)
    def box(c, hn, hv, hu):
        return hull([c + bn * a * hn + bv * b * hv + bu * d * hu for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)])
    k.add("book", box(bk, 0.022, 0.07, 0.085), LEATHER, "body", fuse=False, surface="leather")
    k.add("pages", box(bk + bv * 0.006 - bn * 0.002, 0.016, 0.07, 0.078), PAGE, "body", fuse=False, surface="cloth")
    for j, (a, b) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        k.add(f"corner{j}", box(bk + bv * a * 0.062 + bu * b * 0.077 + bn * 0.004, 0.025, 0.014, 0.014), IRON, "body",
              fuse=False, surface="metal")
    for j, t in enumerate(np.linspace(0.15, 0.85, 4)):
        p = np.array((0.0, -0.06, 0.55)) * (1 - t) + (bk + bn * 0.02 + bu * 0.05) * t + np.array((0, 0, -0.04 * math.sin(math.pi * t)))
        ax = unit(0, 1, 0) if j % 2 else unit(1, 0, 0.3)
        k.add(f"link{j}", torus(p, ax, 0.022, 0.009, seg=24, rings=10), IRON, "body", fuse=False, surface="metal")

    k.build(voxel=0.0095, smooth=4, band=0.007, wband=0.06)
    board(k)

    # --- the eyes: glowing yellow with a black slit, their tops cut by the dark brow sloping toward the snout
    Ey, Pu = srgb(EYE), srgb(PUPIL)
    def look(u, v):
        c = np.tile(Ey, (len(u), 1))
        c[(np.abs(u + 0.05) < 0.16) & (np.abs(v) < 0.8)] = Pu
        c[np.hypot(u - 0.35, v - 0.25) < 0.16] = (1, 1, 1)
        return c
    cut = [(math.cos(t), min(math.sin(t), 0.2 + 0.42 * math.cos(t))) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
    k.eye_states(lambda state: [h.lay(state, look, cut) for h in heads])
    k.export(out)


if __name__ == "__main__":
    furtunaur(*args())
