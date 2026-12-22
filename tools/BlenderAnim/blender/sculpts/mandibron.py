# Mandibron (No. 2127 of our own, grown from Pinsir) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mandibron.py -- <the export's Mandibron.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2127-Mandibron.jpg): Pinsir come down on six legs into the beetle it
# always was. Its two horns are over half as long as its body, near black, bowed like the blades of a pair of shears
# and edged within in torn red teeth; a smooth carapace has closed over its back, two wing cases behind a shield; its
# taupe has burnt to brown-black, and out of that dark two eyes glow orange under heavy brows.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, loop, srgb, inside, unit, spline, outward, sibling, args

steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

CASE, SHIELD, RIM, SEAM = "#3A2E29", "#443730", "#66544A", "#1D1614"
HEAD, HORN, HORNRIM, LEG, LEG2 = "#463931", "#2F2725", "#54463E", "#43372F", "#352B26"
BELLY, BELLY2, JAW, CLAW = "#5E463C", "#3B2C27", "#663D34", "#241D1B"
RED, RED2, INK = "#B5282F", "#7C1A22", "#170F0D"


# ---- the carapace ---------------------------------------------------------------------------------------------------------
CC, CR = np.array([0, 0.115, 0.255]), np.array([0.208, 0.232, 0.2])


def case_at(x, y, z=None):
    """The wing cases over a unit disc (x, y): a high egg, narrowing behind, a shallow valley where the two meet."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = np.sqrt(np.clip(1 - x * x - y * y, 0, 1)) if z is None else z
    w = 1 - 0.2 * np.clip(y, 0, 1) ** 2 - 0.05 * np.clip(-y, 0, 1)
    v = np.exp(-(x / 0.13) ** 2)
    zz = h * (1 - 0.045 * v) + (-0.28 * (y + 0.35)) * (1 - h * h) * 0.9
    return np.stack([CC[0] + CR[0] * x * w, CC[1] + CR[1] * (y - 0.12 * v * np.clip(y - 0.72, 0, 1) / 0.28), CC[2] + CR[2] * zz], -1)


def add_carapace(k):
    def cases(V):
        x, y, z = V.T
        P = case_at(x, y, np.clip(z, 0, 1))
        P[:, 2] += CR[2] * np.minimum(z, 0) * 0.12
        return (P - CC) / CR
    k.add("cases", outward(ell(CC, CR, deform=cases, sub=5)), CASE, "body", fuse=False, surface="shell")
    a = np.linspace(-0.62 * math.pi, 1.62 * math.pi, 57)
    P = case_at(np.cos(a[4:-4]), np.sin(a[4:-4]), 0.0)
    P = np.array([p for p in P if p[1] > CC[1] - 0.185])
    k.add("caserim", outward(tube(P, [0.0095] * len(P), seg=8, per=1)), RIM, "body", fuse=False, surface="shell")
    y = np.sin(np.linspace(-0.8, 1.5, 21))
    S = case_at(0 * y, y); G = np.gradient(S, axis=0); G = np.stack([0 * y, -G[:, 2], G[:, 1]], 1); G /= np.linalg.norm(G, axis=1, keepdims=True)
    k.add("seam", outward(tube(S + G * 0.0035, [0.0062] * 21, seg=8, per=2)), SEAM, "body", fuse=False, surface="shell")
    # the shield behind the head: a saddle whose lower corners are drawn down and back
    def shield(u, v, lift=0.0):
        t = 2 * u - 1
        a = np.radians(108 * t)
        front, back = -0.152 - 0.012 * np.cos(a), -0.012 + 0.012 * np.cos(a) - 0.03 * np.abs(t) ** 4
        y = front + (back - front) * v
        rx, rz = 0.148 + 0.052 * v ** 0.7 + lift, 0.127 + 0.05 * v ** 0.7 + lift
        s = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.92
        return np.stack([rx * s, y, 0.272 + rz * np.cos(a) + 0.004 * v], -1)
    k.add("shield", outward(sheet(shield, 41, 13, 0.02)), SHIELD, "body", fuse=False, surface="shell")
    e = lambda n: np.linspace(0, 1, n, endpoint=False)
    U = np.concatenate([e(26), np.ones(6), 1 - e(26), np.zeros(6)]); W = np.concatenate([np.ones(26), 1 - e(6), np.zeros(26), e(6)])
    k.add("shieldrim", loop(shield(U, W, 0.002), 0.0105, seg=8, per=1), RIM, "body", fuse=False, surface="shell")


def add_body(k):
    k.add("belly", ell((0, 0.095, 0.225), (0.172, 0.222, 0.112)), BELLY, "body")
    k.add("chest", ell((0, -0.075, 0.24), (0.14, 0.105, 0.112)), BELLY, "body")
    k.add("back", ell((0, -0.065, 0.3), (0.158, 0.115, 0.135)), LEG2, "body")
    # the abdomen's plates
    for y in (-0.03, 0.035, 0.1, 0.165, 0.23):
        k.paint(lambda P, y=y: inside(np.abs(P[:, 1] - y - 0.35 * (P[:, 2] - 0.2) * -1) - 0.0055, 0.004) * (P[:, 2] < 0.27), BELLY2, on=["belly", "chest"])
    k.paint(lambda P: 0.6 * inside(P[:, 2] - 0.145, 0.03), BELLY2, on=["belly", "chest"])


# ---- the horns ------------------------------------------------------------------------------------------------------------
ROOT, UPW = np.array([0, -0.168, 0.33]), unit(0, -0.6, 0.8)                             # the plane they are bowed in
BACK = np.cross((1.0, 0, 0), UPW)
AT = lambda x, b, d=0.0: ROOT + np.array([1.0, 0, 0]) * x + UPW * b + BACK * d
PATH = [(0.074, -0.045), (0.108, 0.035), (0.166, 0.115), (0.207, 0.2), (0.208, 0.285), (0.166, 0.36), (0.1, 0.408), (0.048, 0.425)]
THICK = [0.056, 0.05, 0.0465, 0.043, 0.037, 0.028, 0.016, 0.003]


def add_horns(k):
    L = spline([(*p, 0) for p in PATH], n=61)[:, :2]; R = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 8), THICK)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([-T[:, 1], T[:, 0]], 1)                                               # inward, between the two
    def flat(P2, rad, f, seg=16):
        V, F = tube([(*p, 0) for p in P2], rad, seg=seg, per=1)
        V = V * (1, 1, f)
        return outward((np.array([AT(*v) for v in V]), F))
    k.add("socket", tube([AT(0.068, -0.075), AT(0.082, -0.02), AT(0.098, 0.022)], [0.066, 0.064, 0.051]), HEAD, "head", mirror=True)
    k.add("horn", flat(L[::2], R[::2], 0.74), HORN, "head", fuse=False, mirror=True, surface="shell")
    # a paler ridge down its outer back, so its bow reads against the dark
    k.add("hornridge", flat((L - N * R[:, None] * 0.72)[2:56:3], (R * 0.36)[2:56:3], 0.9, seg=8), HORNRIM, "head", fuse=False, mirror=True, surface="shell")
    # the red edge: a strip within, and teeth torn along it, uneven, all raked to the point
    a, b = 11, 52
    q = np.linspace(0, 1, (b - a) // 2 + 1); taper = np.clip(np.minimum(q / 0.22, (1 - q) / 0.12), 0.15, 1)
    k.add("edge", flat((L + N * R[:, None] * 0.8)[a:b + 1:2], (R * 0.46)[a:b + 1:2] * taper + 0.003, 0.72, seg=10), RED2, "head", fuse=False, mirror=True, surface="shell")
    for i, (j, h) in enumerate(((15, 0.024), (18, 0.029), (21, 0.026), (24, 0.034), (27, 0.028), (30, 0.035), (33, 0.03), (36, 0.037), (39, 0.03), (42, 0.036), (45, 0.032), (48.5, 0.042))):
        p, r = L[int(j)], R[int(j)]; t, n = T[int(j)], N[int(j)]
        c = p + n * r * 0.86; w = 0.0165 if h < 0.033 else 0.0195
        tip = c + n * h + t * h * 0.55
        P = [AT(*(c - t * w), z) for z in (r * 0.36, -r * 0.36)] + [AT(*(c + t * w * 0.9), z) for z in (r * 0.36, -r * 0.36)] + [AT(*(c + n * h * 0.4 + t * w * 0.2), z) for z in (r * 0.3, -r * 0.3)] + [AT(*tip)]
        k.add(f"tooth{i}", hull(P, merge=1), RED, "head", fuse=False, mirror=True, surface="shell")


H, HR = np.array([0, -0.178, 0.272]), np.array([0.118, 0.088, 0.088])


def add_head(k):
    k.add("head", ell(H, HR), HEAD, "head")
    k.add("poll", ell((0, -0.13, 0.32), (0.11, 0.085, 0.075)), HEAD, "head")
    k.add("boss", ell((0.078, -0.162, 0.32), (0.056, 0.058, 0.062)), HEAD, "head", mirror=True)
    k.add("cheek", ell(H + (0.078, -0.02, -0.014), (0.052, 0.062, 0.055)), HEAD, "head", mirror=True)
    # the forehead's folds, in pairs, down to the mouth
    k.add("fold", ell(H + (0.024, -0.072, 0.036), (0.03, 0.026, 0.029), rot=(0, -12, 0)), HEAD, "head", mirror=True)
    k.add("fold2", ell(H + (0.02, -0.092, -0.01), (0.024, 0.022, 0.028), rot=(0, 10, 0)), HEAD, "head", mirror=True)
    k.add("fold3", ell(H + (0.052, -0.074, -0.002), (0.024, 0.022, 0.022)), HEAD, "head", mirror=True)
    k.add("mouth", ell(H + (0, -0.072, -0.05), (0.05, 0.03, 0.024)), LEG2, "head")
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.004, 0.003) * (P[:, 1] < H[1] - 0.06) * (P[:, 2] > H[2] - 0.045) * (P[:, 2] < H[2] + 0.06), INK, on=["fold", "fold2", "head"])
    # heavy brows from the horns' roots down to the folds
    B = [H + p for p in ((0.04, -0.092, 0.012), (0.068, -0.094, 0.026), (0.098, -0.076, 0.044), (0.124, -0.036, 0.05))]
    k.add("brow", outward(tube(B, [0.0125, 0.0185, 0.0195, 0.01], seg=12, per=5)), HORNRIM, "head", fuse=False, mirror=True, surface="shell")
    # the jaws: hooks of brown horn, two great and two small
    for nm, P, R in (("jaw", ((0.044, -0.088, -0.042), (0.06, -0.107, -0.07), (0.052, -0.119, -0.104), (0.02, -0.123, -0.122)), [0.018, 0.0205, 0.0155, 0.002]),
                     ("fang", ((0.018, -0.092, -0.056), (0.024, -0.104, -0.076), (0.011, -0.108, -0.094)), [0.0125, 0.0115, 0.002])):
        k.add(nm, outward(tube([H + p for p in P], R, seg=10, per=5)), JAW, "head", fuse=False, mirror=True, surface="shell")
    # feelers: elbowed, a comb at the end
    F = [H + p for p in ((0.078, -0.078, -0.036), (0.112, -0.1, -0.044), (0.142, -0.092, -0.056), (0.152, -0.094, -0.086))]
    k.add("feeler", outward(tube(F, [0.009, 0.008, 0.0085, 0.0085], seg=8, per=4)), LEG, "head", fuse=False, mirror=True, surface="shell")
    k.add("comb", outward(ell(F[3] + (0.002, -0.002, -0.012), (0.0125, 0.011, 0.024), rot=(0, 10, 0), sub=2)), HORNRIM, "head", fuse=False, mirror=True, surface="shell")


# ---- the legs -------------------------------------------------------------------------------------------------------------
def add_leg(k, tag, bone, hip, knee, ankle, toe, big=1.0):
    hip, knee, ankle, toe = (np.array(p, float) for p in (hip, knee, ankle, toe))
    st = dict(fuse=False, mirror=True, surface="shell")
    k.add(f"{tag}hip", outward(ell(hip, np.array([0.044, 0.044, 0.044]) * big, sub=3)), LEG2, bone, **st)
    m = (hip + knee) / 2 + (0, 0, 0.012)
    k.add(f"{tag}thigh", outward(tube([hip, m, knee], np.array([0.032, 0.0365, 0.028]) * big, seg=12, per=5)), LEG, bone, **st)
    k.add(f"{tag}knee", outward(ell(knee, np.array([0.032, 0.032, 0.032]) * big, sub=3)), LEG2, bone, **st)
    d = ankle - knee; o = unit(*(np.array([toe[0] - ankle[0], toe[1] - ankle[1], 0])))
    k.add(f"{tag}shin", outward(tube([knee, knee + d * 0.45 + o * 0.008, ankle], np.array([0.0265, 0.0305, 0.0345]) * big, seg=12, per=5)), LEG, bone, **st)
    # spurs down the shin's outside and round its foot
    b = unit(*np.cross(d, o)); b = b if b[0] > 0 else -b
    for i, (t, s, L) in enumerate(((0.5, 1, 0.03), (0.76, 1, 0.036), (0.97, 1, 0.038), (0.97, -1, 0.032))):
        p = knee + d * t + b * s * 0.021 * big
        e = unit(*(b * s + unit(*d) * 0.9)); x = unit(*np.cross(e, o))
        k.add(f"{tag}spur{i}", hull([p + x * 0.013 * g + o * 0.011 * h - e * 0.006 for g, h in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [p + e * L * big], merge=1), LEG2, bone, **st)
    f = toe - ankle
    for i, (t, r) in enumerate(((0.28, 0.0245), (0.62, 0.0225), (0.95, 0.021))):
        k.add(f"{tag}joint{i}", outward(ell(ankle + f * t + (0, 0, 0.004 - 0.006 * i), np.array([r, r, r * 0.92]) * big, sub=2)), LEG if i % 2 else LEG2, bone, **st)
    for s in (1, -1):
        c = unit(*(unit(f[0], f[1], 0) + s * 0.55 * np.array([-o[1], o[0], 0])))
        k.add(f"{tag}claw{s}", outward(tube([toe, toe + c * 0.028 + (0, 0, 0.005), toe + c * 0.056 - (0, 0, 0.014)], np.array([0.0125, 0.0115, 0.002]) * big, seg=8, per=4)), CLAW, bone, **st)


ALMOND = [(-1.0, -0.55), (-0.5, 0.05), (0.05, 0.45), (0.6, 0.85), (0.98, 0.95), (0.95, 0.1), (0.55, -0.55), (0.0, -0.85), (-0.55, -0.85)]


def eye(u, v):
    """A coal: yellow at its heart, orange, red toward its rim."""
    r = np.hypot((u + 0.05) / 0.95, (v + 0.02) / 0.85)[:, None]
    a, b = np.clip((r - 0.2) / 0.25, 0, 1), np.clip((r - 0.62) / 0.25, 0, 1)
    return (srgb("#FFD36A") * (1 - a) + srgb("#FF8A33") * a) * (1 - b) + srgb("#F2481E") * b


def mandibron(src, out):
    k = Kit(src, coat="shell")
    add_body(k)
    add_carapace(k)
    add_horns(k)
    add_head(k)
    add_leg(k, "a", "leg{s}", (0.098, -0.11, 0.195), (0.172, -0.172, 0.182), (0.196, -0.196, 0.068), (0.212, -0.238, 0.027), 1.1)
    add_leg(k, "b", "mid{s}", (0.13, 0.03, 0.19), (0.225, 0.022, 0.192), (0.258, 0.026, 0.07), (0.3, 0.012, 0.0245))
    add_leg(k, "c", "hind{s}", (0.125, 0.165, 0.195), (0.192, 0.205, 0.192), (0.198, 0.222, 0.07), (0.211, 0.248, 0.0245))
    k.build(voxel=0.0062, smooth=4, band=0.006, wband=0.03)
    n = unit(0.5, -0.86, 0.02)
    p = H + np.array([0.079, -0.085, -0.002])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0022), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0325, 0.0225), ALMOND, eye, HEAD, INK if state in ("Open", "Fierce") else "#FF8A33", rimwide=1.22, shut=1.0, line=0.2, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    mandibron(*args())
