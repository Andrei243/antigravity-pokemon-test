# Toxicroak sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/toxicroak.py -- <the export's Toxicroak.glb> <out.glb>
#
# From the 3D picture: a poisonous frog that boxes. No neck: a broad flat head runs back into a hunched trunk, and a horn
# grows out of its brow, steep before and long behind. Under the jaw hangs a red sac wider than the waist; a red lip in a
# wave over a white grin; yellow eyes in heavy dark rims whose lines meet over the nose and run back to the shoulders;
# a dark singlet's edge round each arm and thigh and down the flanks, a white shield at the groin. It squats on thighs as
# broad as its chest over short thin shins, a spur behind each heel, three round toes with the middle one red; the arms
# hang out bent, two dark rings at the wrist, three blunt fingers and one long red claw out of the knuckles.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, polygon, srgb, inside, unit, eye_look, spline, outward, sibling, args

r, m = sibling("riolu"), sibling("monferno")
put, ball = r.put, r.ball
face_patch, on_round = m.face_patch, m.on_round
surface_of = sibling("kirinine").surface_of
steady = sibling("tripluma").steady

TEAL, DARK, WHITE, SEAM, RED, YELLOW, INK = "#3CA9CB", "#42484F", "#DFE0E4", "#7F858C", "#EC3E66", "#F8CE1C", "#15171B"
VOXEL, SMOOTH = 0.0062, 4

H, HR = np.array([0, -0.108, 0.748]), np.array([0.156, 0.142, 0.1])
JOINTS = {1: dict(S=(0.128, 0.012, 0.652), E=(0.25, 0.05, 0.583), W=(0.312, -0.042, 0.496), C=(0.33, -0.092, 0.47), hip=(0.092, 0.024, 0.41), knee=(0.234, -0.082, 0.262), ankle=(0.216, 0.042, 0.095), yaw=24),
          -1: dict(S=(0.128, 0.008, 0.652), E=(0.252, 0.026, 0.59), W=(0.306, -0.078, 0.52), C=(0.32, -0.13, 0.502), hip=(0.092, 0.016, 0.41), knee=(0.224, -0.118, 0.266), ankle=(0.204, -0.008, 0.095), yaw=16)}


def add_body(k):
    k.add("hump", ell((0, 0.034, 0.65), (0.14, 0.108, 0.115)), TEAL, "body")
    k.add("chest", ell((0, 0.008, 0.6), (0.132, 0.106, 0.1)), TEAL, "body")
    k.add("belly", ell((0, 0.004, 0.49), (0.116, 0.1, 0.105)), TEAL, "body")
    k.add("pelvis", ell((0, 0.016, 0.395), (0.112, 0.1, 0.088)), TEAL, "body")
    k.add("sac", ell((0, -0.125, 0.575), (0.138, 0.098, 0.108)), RED, "body", fuse=False, surface="shell")


def singlet(k):
    """The dark lines of the body: a ring round each shoulder and each thigh's root, a line down each flank between
    them, and the white shield between the thighs."""
    for s, J in JOINTS.items():
        S, E, hip, kn = (np.array(J[n]) * (s, 1, 1) for n in ("S", "E", "hip", "knee"))
        a = unit(*(E - S)); c = S - (0, 0, 0.004); b = unit(*(a + (s * 0.5, 0, 0.1)))
        def arm(P, a=a, b=b, c=c, s=s):                                                # behind, as far from the arm's own line all round; before, straight down
            q = P - c; t = q @ a
            behind = inside(np.abs(np.linalg.norm(q - np.outer(t, a), axis=1) - 0.0835) - 0.0115, 0.0035) * (t > -0.12) * (t < 0.06)
            before = inside(np.abs(q @ b) - 0.012, 0.0035) * (np.linalg.norm(q, axis=1) < 0.11)
            return np.where(P[:, 1] > 0.012, behind, before) * (P[:, 0] * s > 0.02)
        d = unit(*(unit(*(kn - hip)) + (s * 0.35, 0, 0.3))); h = hip + d * 0.012
        def leg(P, d=d, h=h, s=s):
            q = P - h; t = q @ d
            w = np.interp(P[:, 2], [0.42, 0.46, 0.5], [0.0095, 0.0055, 0.003])          # thin where it runs along the hip, or it is a blot
            return inside(np.abs(t) - w, 0.0035) * (np.linalg.norm(q, axis=1) < 0.15) * (P[:, 0] * s > 0.015)
        def flank(P, s=s):
            x = P[:, 0] * s; ang = np.arctan2(x, -(P[:, 1] - 0.0))
            return inside(np.abs(ang - 1.3) * 0.11 - 0.0105, 0.0035) * (P[:, 2] > 0.46) * (P[:, 2] < 0.585) * (x > 0.05)
        part = "R" if s > 0 else "L"
        body = ["hump", "chest", "belly", "pelvis", "head", "nape"]
        k.paint(flank, DARK, on=body)
        k.paint(arm, DARK, on=body + ["upper" + part])
        k.paint(leg, DARK, on=body + ["thigh" + part, "root" + part])
    half = lambda z: np.interp(z, [0.3, 0.33, 0.37, 0.41, 0.425], [0.02, 0.036, 0.051, 0.062, 0.064])
    shield = lambda P, w: inside(np.abs(P[:, 0]) - half(P[:, 2]) - w, 0.0035) * inside(P[:, 2] - 0.42 - w - 2.2 * P[:, 0] ** 2, 0.0035) * (P[:, 1] < 0.03)
    on = ["belly", "pelvis", "rootR", "rootL", "thighR", "thighL"]
    k.paint(lambda P: shield(P, 0.009), DARK, on=on)
    k.paint(lambda P: shield(P, 0.0), WHITE, on=on)
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.368 - 2.2 * P[:, 0] ** 2) - 0.0025, 0.0035) * shield(P, 0.0), SEAM, on=on)


def add_legs(k):
    for s, J in JOINTS.items():
        hip, kn, an = (np.array(J[n]) for n in ("hip", "knee", "ankle"))
        ax = unit(*(kn - hip))
        put(k, s, "root", ball(hip + ax * 0.045 - (0, 0, 0.012), (0.088, 0.088, 0.088), (0, 1, 0), ax), TEAL, "leg{s}")
        put(k, s, "thigh", ball(hip * 0.36 + kn * 0.64 + (0.002, 0.0, 0.002), (0.088, 0.088, 0.118), (0, 1, 0), ax), TEAL, "leg{s}")
        put(k, s, "shin", tube([kn + (0, 0.03, -0.005), (kn + an) / 2 + (0, 0.016, 0), an, an - (0, 0.012, 0.035)], [0.05, 0.043, 0.036, 0.038]), TEAL, "leg{s}")
        # the spur that stands up behind the heel
        put(k, s, "spur", blade([an + (0, 0.012, -0.03), an + (0.004, 0.05, 0.005), an + (0.007, 0.07, 0.055), an + (0.01, 0.082, 0.112)], [0.034, 0.03, 0.018, 0.003], (1, 0, 0), 0.8), TEAL, "leg{s}")
        # the foot: a dark band over the instep, three balls for toes
        q = math.radians(J["yaw"]); f = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); c = np.array([an[0], an[1], 0.0])
        put(k, s, "foot", ball(c + f * 0.022 + (0, 0, 0.036), (0.045, 0.056, 0.036), e, (0, 0, 1)), TEAL, "leg{s}")
        put(k, s, "band", outward(ball(c + f * 0.044 + (0, 0, 0.0445), (0.061, 0.023, 0.046), e, unit(*(f * 0.25 + (0, 0, 1))))), DARK, "leg{s}", fuse=False)
        for i, t in enumerate((-0.053, 0.0, 0.053)):
            put(k, s, f"toe{i}", outward(ball(c + e * t + f * (0.085 - 3.0 * t * t) + (0, 0, 0.0375), (0.0355, 0.044, 0.0375), e, (0, 0, 1), sub=3)), RED if i == 1 else TEAL, "leg{s}", fuse=False)


def add_arms(k):
    for s, J in JOINTS.items():
        S, E, W, C = (np.array(J[n]) for n in "SEWC")
        put(k, s, "upper", tube([S - (0.02, 0, 0), S + (E - S) * 0.35, S + (E - S) * 0.75, E], [0.066, 0.063, 0.05, 0.042]), TEAL, "arm{s}")
        put(k, s, "fore", tube([E, (E + W) / 2 + (0.004, 0.002, 0), W, W + (C - W) * 0.5], [0.04, 0.041, 0.043, 0.04]), TEAL, "arm{s}")
        for t0, t1 in ((0.2, 0.42), (0.62, 0.86)):
            k.paint(m.ring(s, E, W, t0, t1, 0.07), DARK, on=["fore"])
        d = unit(*(C - W)); o = unit(0.55, -0.1, 0.8); x = unit(*np.cross(d, o)); z = np.cross(x, d)
        put(k, s, "palm", ball(C, (0.047, 0.05, 0.036), x, z), TEAL, "arm{s}")
        # three blunt fingers hanging from the knuckles
        for i, (t, L) in enumerate(((-0.95, 0.07), (0.0, 0.08), (0.95, 0.072))):
            b = C + x * t * 0.034 + d * 0.03; g = unit(*(d + x * t * 0.42 - z * 0.25))
            put(k, s, f"finger{i}", tube([b, b + g * L * 0.5, b + unit(*(g - z * 0.55)) * L], [0.0215, 0.021, 0.0225], seg=12), TEAL, "arm{s}")
        # the claw: out of the back of the hand over the fingers, long, bent down at its end
        b = C + z * 0.026 - d * 0.012; g = unit(*(d * 0.92 + z * 0.3 + x * -0.12))
        put(k, s, "claw", outward(blade([b, b + g * 0.05 + z * 0.008, b + g * 0.12 + z * 0.002, b + g * 0.17 - z * 0.032], [0.029, 0.0275, 0.0185, 0.002], x, 0.82)), RED, "arm{s}", fuse=False, surface="shell")


def add_head(k):
    k.add("head", ell(H, HR), TEAL, "head")
    k.add("jaw", ell((0, -0.116, 0.698), (0.141, 0.131, 0.058)), TEAL, "head")
    k.add("nape", ell((0, -0.015, 0.742), (0.132, 0.12, 0.104)), TEAL, "head")
    # the horn: from the brow straight up, its back running down into the nape
    k.add("horn", blade([(0, -0.092, 0.795), (0, -0.102, 0.86), (0, -0.108, 0.92), (0, -0.108, 0.972), (0, -0.107, 0.99)], [0.088, 0.057, 0.033, 0.0115, 0.003], (1, 0, 0), 0.86), TEAL, "head")
    k.add("hornback", tube([(0, -0.1, 0.93), (0, -0.076, 0.885), (0, -0.03, 0.83), (0, 0.03, 0.765), (0, 0.07, 0.7)], [0.021, 0.038, 0.066, 0.09, 0.09]), TEAL, "head")


def trace(tree, H, places, lift, n):
    """Places on a head (radians round from the front, height) set on its fused surface, evenly along their line."""
    P = []
    for a, z, _ in spline([(a, z, 0) for a, z in places], n=n):
        o = np.array([H[0] + math.sin(a), H[1] - math.cos(a), z]); h = tree.ray_cast(Vector(o), Vector((H[0], H[1], z)) - Vector(o))
        P.append(np.array(h[0]) + np.array(h[1]) * lift)
    return P


def add_face(k):
    tree = surface_of(k, VOXEL, SMOOTH)
    line = lambda name, places, R, colour, lift=0.0, n=31: k.add(name, outward(tube(trace(tree, H, places, lift, n), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R), seg=8, per=2)), colour, "head", fuse=False)
    # the grin: white teeth between the lip and the jaw, then the lip in its wave
    lip = [(-1.12, 0.737), (-0.86, 0.713), (-0.62, 0.701), (-0.3, 0.714), (0, 0.698), (0.3, 0.714), (0.62, 0.701), (0.86, 0.713), (1.12, 0.737)]
    lo = [(0.7, 0.702), (0.5, 0.682), (0.25, 0.672), (0.0, 0.669), (-0.25, 0.672), (-0.5, 0.682), (-0.7, 0.702)]
    face_patch(k, H, HR * (0.98, 1.0, 1.0), (0.0, 0.69), [(-0.62, 0.704), (-0.3, 0.716), (0, 0.7), (0.3, 0.716), (0.62, 0.704)] + lo, WHITE, 0.004, n=(0, -1, -0.05), rings=16, segs=140)
    for i, a in enumerate((-0.42, -0.14, 0.14, 0.42)):
        line(f"tooth{i}", [(a, 0.71), (a * 1.04, 0.69), (a * 1.06, 0.673 + 0.03 * a * a)], [0.0032, 0.0032], SEAM, lift=0.0028, n=6)
    line("lip", lip, [0.003, 0.0078, 0.0085, 0.0085, 0.0085, 0.0085, 0.0085, 0.0078, 0.003], RED, lift=0.001, n=49)
    # the dark line from eye to eye that dips over the nose, and those that run back to the shoulders
    line("bridge", [(-0.33, 0.752), (-0.2, 0.739), (0.0, 0.722), (0.2, 0.739), (0.33, 0.752)], [0.0095, 0.0095, 0.0115, 0.0095, 0.0095], DARK, lift=-0.001)
    for s in (1, -1):
        line(f"temple{s}", [(1.03 * s, 0.774), (1.25 * s, 0.768), (1.45 * s, 0.754), (1.64 * s, 0.738)], [0.0095, 0.0095, 0.009, 0.005], DARK, lift=-0.001)


# the eye: a straight heavy lid from the nose up to the outer corner, round below
SCOWL = [(-1.0, 0.02), (-0.35, 0.36), (0.3, 0.7), (0.8, 0.98)] + [tuple(p[:2]) for p in spline([(0.8, 0.98, 0), (1.0, 0.42, 0), (0.96, -0.2, 0), (0.66, -0.7, 0), (0.12, -0.94, 0), (-0.46, -0.8, 0), (-0.86, -0.42, 0), (-1.0, 0.02, 0)], per=4)[1:-1]]


def eye(u, v):
    c = np.tile(srgb(YELLOW), (len(u), 1))
    w = inside(np.hypot((u + 0.02) / 0.17, (v - 0.12) / 0.42) - 1, 0.13)[:, None]
    return c * (1 - w) + srgb(INK) * w


def toxicroak(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    add_legs(k)
    add_arms(k)
    add_head(k)
    singlet(k)
    add_face(k)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.022)
    E = []
    for s in (1, -1):
        p = on_round(H, HR, 0.66, 0.772, side=s); n = unit(0.62 * s, -0.8, 0.22)
        E.append((steady(k, p, n, reach=0.0024), n))
    def lay(state):
        f = eye_look(state, eye, srgb(TEAL), srgb(INK), line=0.17)
        for s, (p, n) in zip((1, -1), E):
            o = polygon([(s * u, v) for u, v in SCOWL][::s])
            k.decal(p, n, (0.0565, 0.048), DARK, eps=0.005, rings=10, segs=96, outline=o)
            k.decal(p, n, (0.0425, 0.0355), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.0075, rings=26, segs=96, outline=o)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    toxicroak(*args())
