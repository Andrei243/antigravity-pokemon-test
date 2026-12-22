# Slowmantle (No. 2080 of our own, grown from Slowbro) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/slowmantle.py -- <the export's Slowmantle.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2080-Slowmantle.jpg): Slowbro gone back down on all fours under the
# Shellder that has outgrown it: a great grey shell, wider than its bearer and more than half of all there is to see, is
# hooked over its neck and back like a hermit crab's house, crossed by wandering pink ridges, wound into a spire on its
# side, and open again below the spire in a second mouth where a pearl lies. The creature itself is a heavy coral thing
# with a wide cream jaw, lids half down over dull eyes, small round ears, thick forelegs and blunt claws, its tail out
# behind on the ground.
# The skeleton is Slowbro's, that stands: the forelegs are on the arms' bones and the hind legs on the legs', and the
# shell is on the body, not on the tail that carried it once.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, loop, srgb, inside, smoothstep, unit, axes, eye_look, outward, sibling, args

kin = sibling("kirinine")

CORAL, SHADE, CREAM, CREASE = "#EE8F7B", "#CF7262", "#EDE3BF", "#B89A80"
SHELL, SHELL_DARK, RIDGE, RIDGE2, HOLLOW = "#B3B1AC", "#8C8580", "#F0A094", "#DC8476", "#2B1F1E"
CLAW, INK, WHITE, PUPIL = "#E6D0BC", "#3A1E1A", "#F8FAEC", "#5A4A48"
PEARL, MINT, ROSE = "#E9E6F4", "#C6EADF", "#F3CFE6"

H, HR = np.array([0, -0.235, 0.425]), np.array([0.152, 0.13, 0.112])                   # the head
SC, SR = np.array([0, 0.185, 0.475]), np.array([0.262, 0.338, 0.345])                 # the shell's great whorl


def whorl(theta, x, lift=0.0):
    """A place on the great whorl: theta round it in degrees (nought behind, 90 the top, 180 before), x across it."""
    t = math.radians(theta); q = math.sqrt(max(1 - (x / SR[0]) ** 2, 0.0))
    p = SC + np.array([x, SR[1] * q * math.cos(t), SR[2] * q * math.sin(t)])
    n = (p - SC) / SR ** 2
    return p + n / np.linalg.norm(n) * lift


def lip(x):
    """How high the cream of the jaw reaches x away from the middle: a lip that sags, lifts, and turns up at its ends."""
    a = np.abs(x)
    return H[2] - 0.058 + 0.0085 * np.cos(np.clip(a / 0.072, 0, 2) * math.pi) * -1 + 0.35 * np.clip(a - 0.12, 0, 0.1)


def add_body(k):
    k.add("chest", ell((0, -0.1, 0.262), (0.168, 0.16, 0.165)), CORAL, "body")
    k.add("trunk", ell((0, 0.12, 0.225), (0.185, 0.23, 0.165)), CORAL, "body")
    # the forelegs, set wide and bowed, on broad paws
    k.add("shoulder", ell((0.158, -0.085, 0.27), (0.082, 0.092, 0.1)), CORAL, "arm{s}", mirror=True)
    k.add("arm", tube([(0.165, -0.09, 0.27), (0.21, -0.125, 0.18), (0.213, -0.17, 0.095), (0.208, -0.19, 0.062)], [0.085, 0.084, 0.069, 0.056]), CORAL, "arm{s}", mirror=True)
    k.add("paw", ell((0.21, -0.215, 0.038), (0.078, 0.07, 0.038)), CORAL, "arm{s}", mirror=True)
    # the hind legs, a great knee and a flat foot
    k.add("thigh", ell((0.178, 0.09, 0.145), (0.086, 0.106, 0.112)), CORAL, "leg{s}", mirror=True)
    k.add("foot", ell((0.202, 0.03, 0.033), (0.066, 0.076, 0.034)), CORAL, "leg{s}", mirror=True)
    for tag, bone, c, r, angles in (("a", "arm{s}", (0.21, -0.215, 0.026), (0.078, 0.07), (-52, -18, 16, 50)), ("l", "leg{s}", (0.202, 0.03, 0.023), (0.066, 0.076), (-34, 4, 42))):
        for i, a in enumerate(angles):
            q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
            p = np.array(c) + d * (r[0] * abs(math.sin(q)) + r[1] * abs(math.cos(q))) * 0.86
            k.add(f"toe{tag}{i}", ell(p, (0.024, 0.024, 0.025)), CORAL, bone, mirror=True)
            k.add(f"claw{tag}{i}", outward(tube([p + d * 0.008 + (0, 0, 0.004), p + d * 0.03 + (0, 0, 0.0), p + d * 0.047 + (0, 0, -0.016)], [0.0175, 0.0145, 0.003], seg=10, per=4)), CLAW, bone, fuse=False, mirror=True,
                  surface="shell")
    # the tail, thick and flat, laid on the ground behind and a little out to the right
    k.add("tail", tube([(0, 0.25, 0.15), (0.03, 0.36, 0.11), (0.075, 0.46, 0.07), (0.11, 0.525, 0.036), (0.128, 0.565, 0.022)], [0.12, 0.092, 0.062, 0.032, 0.012]), CORAL, "tail")
    # cream down the breast and under the tail
    k.paint(lambda P: inside(np.hypot(P[:, 0] / 0.118, (P[:, 2] - 0.2) / 0.2) - 1, 0.035) * (P[:, 1] < -0.09), CREAM, on=["chest", "trunk"])
    k.paint(lambda P: inside(P[:, 2] - 0.045, 0.004) * (P[:, 1] > 0.33), CREAM, on=["tail"])


def add_head(k):
    k.add("neck", ell((0, -0.13, 0.36), (0.145, 0.13, 0.13)), CORAL, "head")
    k.add("skull", ell(H, HR), CORAL, "head")
    # a wide snout above, and the great cream jaw under it that carries the whole face
    k.add("snout", ell(H + (0, -0.075, -0.03), (0.138, 0.098, 0.058)), CORAL, "head")
    k.add("jaw", ell(H + (0, -0.045, -0.092), (0.16, 0.128, 0.077)), CREAM, "head")
    k.add("socket", ell(H + (0.082, -0.082, 0.042), (0.05, 0.045, 0.048)), CORAL, "head", mirror=True)
    k.add("ear", ell(H + (0.132, 0.03, 0.088), (0.037, 0.026, 0.038), rot=(0, 28, -12)), CORAL, "head", mirror=True)
    # where the cream begins: a lip that sags in the middle and turns up at its corners, back over the cheeks
    head = ["skull", "snout", "jaw", "neck"]
    k.paint(lambda P: inside(lip(P[:, 0]) - P[:, 2], 0.0025) * (P[:, 1] < -0.1), CORAL, on=head)
    k.paint(lambda P: inside(P[:, 2] - lip(P[:, 0]), 0.0025) * inside(P[:, 1] + 0.205, 0.006) * (P[:, 2] > 0.24), CREAM, on=head)
    # nostrils, and the dark cup of each ear
    for s in (1, -1):
        k.decal(H + (0.028 * s, -0.163, 0.0), unit(0.15 * s, -1, 0.55), (0.0065, 0.011), INK, up=(0.35 * s, 0, 1), eps=0.0035, rings=5, segs=24)
        k.decal(H + (0.136 * s, 0.006, 0.086), unit(0.38 * s, -1, 0.05), (0.02, 0.022), "#8A3E38", eps=0.0035, rings=6, segs=30)


def add_shell(k):
    def flat(V):                                             # flat beneath, where the body goes in
        V = V.copy(); V[:, 2] = np.where(V[:, 2] < -0.5, -0.5 + (V[:, 2] + 0.5) * 0.25, V[:, 2])
        return V
    k.add("shell", ell(SC, SR, deform=flat), SHELL, "body", surface="shell")
    k.add("hood", ell((0, 0.02, 0.475), (0.236, 0.2, 0.152), rot=(28, 0, 0)), SHELL, "body", surface="shell")
    # its lip: a thick roll over the neck, down each side and back along the flank
    side = [(0.0, -0.17, 0.555), (0.1, -0.16, 0.54), (0.19, -0.115, 0.478), (0.238, -0.03, 0.39), (0.254, 0.07, 0.315), (0.25, 0.2, 0.282), (0.218, 0.34, 0.285), (0.12, 0.455, 0.29), (0.0, 0.485, 0.29)]
    ring = [np.array(p) for p in side] + [np.array(p) * (-1, 1, 1) for p in side[-2:0:-1]]
    k.add("lip", loop(ring, [0.031, 0.031, 0.03, 0.029, 0.027, 0.024, 0.023, 0.022, 0.022, 0.022, 0.023, 0.024, 0.027, 0.029, 0.03, 0.031], seg=12, per=6), SHELL, "body", surface="shell")

    # the second mouth, low on the right side under the spire, with the pearl in it
    c, n = np.array([0.244, 0.255, 0.205]), unit(0.86, -0.42, 0.06)
    a = unit(*np.cross((0, 0, 1.0), n)); b = np.cross(n, a)
    V, F = lathe((0, 0, 0), (0, 0, 1), [(0, -0.24), (0.1, -0.24), (0.122, -0.12), (0.134, -0.05), (0.137, -0.008), (0, -0.008)], seg=36)
    k.add("funnel", (V * (1, 0.74, 1) @ np.stack([a, b, n]) + c, F), SHELL, "body", surface="shell")
    at = lambda u, v, d=0.0: c + a * u + b * v + n * d
    rim = [at(0.132 * math.cos(t) * (1 + 0.1 * math.cos(t)), 0.094 * math.sin(t) - 0.012 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    k.add("mouthlip", loop(rim, 0.0225, seg=12, per=4), SHELL, "body", fuse=False, surface="shell")
    m, F = ell((0, 0, 0), (0.134, 0.09, 0.012), sub=3)
    k.add("hollow", outward((m @ np.stack([a, b, n]) + at(0.004, 0, 0.006), F)), HOLLOW, "body", fuse=False, surface="skin")
    p = at(0.0, -0.014, 0.04)
    k.add("pearl", ell(p, (0.058, 0.058, 0.058), sub=3), PEARL, "body", fuse=False, surface="shell")
    for i, (u, v, r, col) in enumerate(((-0.45, 0.5, 0.02, "#FFFFFF"), (0.42, -0.42, 0.026, MINT), (0.55, 0.12, 0.019, ROSE), (-0.3, -0.52, 0.018, ROSE))):
        d = unit(*(a * u + b * v + n * 0.75))
        x, y = axes(d); V, F = ell((0, 0, 0), (r, r * 0.8, 0.004), sub=2)
        k.add(f"gleam{i}", outward((V @ np.stack([x, y, d]) + p + d * 0.0565, F)), col, "body", fuse=False, surface="shell")

    # the spire: a tube wound out from its point on the right side, each turn lower than the last; a flatter coil on the left
    for s, R, rise, cy, cz in ((1, 0.142, 0.085, 0.2, 0.475), (-1, 0.13, 0.04, 0.2, 0.475)):
        turns = 2.5
        k.add(f"coil{'R' if s > 0 else 'L'}", ell((s * 0.2, cy, cz), (0.055 if s > 0 else 0.045, R + 0.03, R + 0.03), sub=3), SHELL_DARK, "body", fuse=False, surface="shell")
        q = np.linspace(0, 1, 60)
        th = math.radians(90) + 2 * math.pi * turns * q
        r = R * (0.03 + 0.97 * q ** 1.25)
        P = np.stack([s * (0.225 + rise * (1 - q ** 0.9) - 0.05 * smoothstep(0.86, 1.0, q)), cy + r * np.cos(th), cz + r * np.sin(th)], 1)
        k.add(f"spire{'R' if s > 0 else 'L'}", outward(tube(P, 0.0145 + 0.031 * q ** 1.05, seg=12, per=2)), SHELL, "body", fuse=False, surface="shell")
        g = q[8:]; rr = 0.0145 + 0.031 * g ** 1.05                      # the groove between its turns
        k.add(f"groove{'R' if s > 0 else 'L'}", tube(np.stack([P[8:, 0] + s * rr * 0.42, cy + (r[8:] + rr * 0.93) * np.cos(th[8:]), cz + (r[8:] + rr * 0.93) * np.sin(th[8:])], 1), [0.0065] * len(g), seg=6, per=1), "#6E6662",
              "body", fuse=False, surface="shell")
        # its own ridges: pink stitches across the coil
        for i, f in enumerate((0.4, 0.53, 0.63, 0.71, 0.79, 0.87, 0.95)):
            j = int(f * 59)
            t = P[min(j + 1, 59)] - P[j - 1]; t /= np.linalg.norm(t)
            o = np.array([0, math.cos(th[j]), math.sin(th[j])]); w = np.array([s, 0, 0]) - t * t[0] * s; w /= np.linalg.norm(w)
            rr = 0.0145 + 0.031 * f ** 1.05
            L = [P[j] + rr * (math.sin(g) * o + math.cos(g) * w) + t * 0.006 * math.sin(g * 2) for g in np.radians((-62, -30, 0, 32, 68) if i % 2 else (-50, -20, 10, 40))]
            k.add(f"stitch{s}{i}", tube(L, [0.004] + [0.0115] * (len(L) - 2) + [0.004], seg=8, per=3), RIDGE if i % 3 else RIDGE2, "body", fuse=False, surface="shell")

    # the pink ridges that wander over the great whorl, and grey wrinkles between them
    RIBS = [(152, -0.22, 0.235, 0.024, 10), (129, -0.16, 0.2, 0.016, 9), (103, -0.225, 0.215, 0.026, 8), (78, -0.13, 0.17, 0.016, -9), (56, -0.215, 0.215, 0.024, -10), (32, -0.16, 0.2, 0.0165, -9), (8, -0.215, 0.215, 0.024, -9),
            (-18, -0.17, 0.12, 0.0175, 6)]
    for i, (t, x0, x1, r, bow) in enumerate(RIBS):
        X = np.linspace(x0, x1, 8)
        L = [whorl(t + bow * math.cos(x * 7.5 + 0.9 * math.sin(i * 2.1)) + 2.5 * math.sin(x * 31 + i), x, -r * 0.35) for x in X]
        k.add(f"ridge{i}", tube(L, r * np.array([0.25, 0.8, 1.05, 0.95, 1.1, 0.95, 0.75, 0.2]), seg=8, per=4), RIDGE if i % 2 == 0 else RIDGE2, "body", fuse=False, surface="shell")
    rs = np.random.RandomState(2080)
    for i, t in enumerate((146, 122, 101, 78, 54, 30, 7, 146, 122, 101, 78, 54, 30, 7)):
        x0 = rs.uniform(0.02, 0.07) if i < 7 else -rs.uniform(0.04, 0.08)
        x1 = x0 + (0.11 if i < 7 else -0.1) * rs.uniform(0.8, 1.15)
        bow = 7 * math.cos(i)
        L = [whorl(t + bow * math.cos(x * 7.5), x, -0.001) for x in np.linspace(x0, x1, 5)]
        k.add(f"wrinkle{i}", tube(L, [0.001, 0.0055, 0.0068, 0.0055, 0.001], seg=6, per=3), SHELL_DARK, "body", fuse=False, surface="shell")
    k.paint(lambda P: 0.5 * (1 - smoothstep(0.24, 0.42, P[:, 2])), SHELL_DARK, on=["shell", "lip", "funnel"])


def slowmantle(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    add_head(k)
    add_shell(k)
    # the folds across the belly
    for z, w in ((0.215, 0.09), (0.128, 0.08)):
        k.decal((0, -0.25 if z > 0.2 else -0.22, z), unit(0, -1, -0.1), (w, 0.005), CREASE, eps=0.0035, rings=4, segs=44)
    # the line of the mouth, laid along the lip
    tree = kin.surface_of(k, 0.0092, 4)
    L = []
    for t in np.radians(np.linspace(-72, 72, 23)):
        d = np.array([math.sin(t), -math.cos(t), 0]); x = 0.15 * math.sin(t)
        L.append(np.array(tree.ray_cast(Vector((H[0], H[1] + 0.04, float(lip(x)))) + Vector(d) * 0.4, Vector(-d))[0]))
    k.add("mouth", tube(L, [0.002] + [0.0056] * 21 + [0.002], seg=8, per=3), INK, "head", fuse=False)
    k.build(voxel=0.0092, smooth=4, band=0.006, wband=0.05)

    # --- the eyes: round and dull, the lids half down over them ---------------------------------------------------------------------
    CI, CW, CP, CC, CS = srgb(INK), srgb(WHITE), srgb(PUPIL), srgb(CORAL), srgb(SHADE)
    de = unit(0.5, -0.85, 0.16)
    E = H + (0.0835, -0.118, 0.046)
    def eye(u, v):
        c = np.tile(CW, (len(u), 1))
        c[np.hypot((u + 0.1) / 0.36, (v - 0.12) / 0.42) < 1] = CP
        c[np.hypot(u, v) > 0.87] = CI
        c[v > 0.3] = CC
        c[(np.abs(v - 0.27) < 0.09) & (np.abs(u) < 0.95)] = CI
        c[(v > 0.3) & (np.hypot(u, v) > 0.87)] = CS                 # the lid's own edge
        return c
    def eyes(state):
        k.decal(E, de, (0.037, 0.037), eye_look(state, eye, CC, CI, line=0.16), eps=0.0045, rings=24, segs=60, mirror=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    slowmantle(*args())
