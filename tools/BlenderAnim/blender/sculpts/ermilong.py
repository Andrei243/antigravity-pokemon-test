# Ermilong (No. 2162 of our own, grown from Furret) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ermilong.py -- <the export's Ermilong.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2162-Ermilong.jpg): Furret let down on four short legs and drawn out
# into an ermine in its winter coat: a tall white neck rising from a deep chest, a small sharp face with a slate mask
# round each black eye, round ears, a back that arches up between the shoulders and the rump, a fringe of longer ice blue
# fur from the crown down the nape and over the arch, and the great tail raised behind, its last third black and curled
# over at the point. The rear half and the tail swing to its right (+X), where both of the game's cameras see them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, on_ell, polygon, frames, eye_look, outward, sibling, args

lock = sibling("lancerow").lock
steady = sibling("tripluma").steady
surface_of = sibling("kirinine").surface_of

WHITE, SHADE, PAW = "#F1F8FA", "#AFC0CE", "#DDE8EE"
MANE = ("#CBE2E9", "#B2CEDA", "#DCEDF1")
BLACK, BLACK2 = "#1E2225", "#30363B"
MASK, EYE, LINE, NOSE, EAR = "#526278", "#15171B", "#E3EDF3", "#6E5450", "#C4ABB2"

H, HR = np.array([0, -0.3, 0.655]), np.array([0.09, 0.095, 0.078])

# the spine, from the back of the skull down the neck, over the arch and along the tail to its curled point
SPINE = [(0, -0.262, 0.64), (0, -0.248, 0.56), (0, -0.232, 0.46), (0, -0.215, 0.35), (0, -0.175, 0.245), (0.0, -0.085, 0.222),
         (0.005, 0.0, 0.3), (0.012, 0.085, 0.336), (0.022, 0.17, 0.292), (0.035, 0.25, 0.215)]
SPR = [0.064, 0.0655, 0.076, 0.092, 0.102, 0.086, 0.077, 0.077, 0.081, 0.09]
TAIL = [(0.045, 0.28, 0.2), (0.095, 0.355, 0.182), (0.18, 0.418, 0.215), (0.24, 0.44, 0.31), (0.248, 0.438, 0.41), (0.236, 0.435, 0.5),
        (0.246, 0.445, 0.585), (0.292, 0.465, 0.642), (0.345, 0.487, 0.638), (0.375, 0.5, 0.605)]
TR = [0.08, 0.077, 0.078, 0.077, 0.071, 0.073, 0.067, 0.047, 0.024, 0.005]
DARK_FROM = 0.565                                         # the share of the tail's length where the black begins


class Along:
    """Places measured along a curve: how far along (0 to 1), and the offset from it."""

    def __init__(self, pts):
        self.C = spline(pts, n=240)

    def __call__(self, P):
        j = np.concatenate([((q[:, None] - self.C[None]) ** 2).sum(2).argmin(1) for q in np.array_split(P, max(len(P) // 4000, 1))])
        return j / 239.0, P - self.C[j]


def add_body(k):
    k.add("neck", tube(SPINE[:4], SPR[:4], seg=24), WHITE, "body")
    k.add("trunk", tube(SPINE[3:], SPR[3:], seg=24), WHITE, "body")
    k.add("chest", ell((0, -0.195, 0.265), (0.1, 0.1, 0.13)), WHITE, "body")
    k.add("tail", tube(TAIL, TR, seg=24), WHITE, "tail")
    # the nape's upper end goes with the head
    k.add("nape", tube([SPINE[1], SPINE[0], H + (0, 0.02, 0)], [0.066, 0.066, 0.066]), WHITE, "head")
    # short thick legs, bent, set a little wider than the chest
    k.add("shoulder", ell((0.066, -0.165, 0.205), (0.052, 0.07, 0.088)), WHITE, "leg{s}", mirror=True)
    k.add("fore", tube([(0.08, -0.155, 0.17), (0.09, -0.155, 0.1), (0.092, -0.182, 0.042)], [0.047, 0.0375, 0.0335]), WHITE, "leg{s}", mirror=True)
    k.add("paw", ell((0.094, -0.205, 0.027), (0.04, 0.05, 0.028)), PAW, "leg{s}", mirror=True)
    for j, x in enumerate((-0.024, 0.0, 0.024)):
        k.add(f"pawtoe{j}", ell((0.094 + x, -0.245 + abs(x) * 0.45, 0.0205), (0.0145, 0.022, 0.0205)), PAW, "leg{s}", mirror=True)
    for s, bone in ((1, "hindR"), (-1, "hindL")):
        o = np.array([0.028, 0, 0]); m = np.array([s, 1, 1.0])
        k.add(f"haunch{bone}", ell(o + m * (0.064, 0.255, 0.185), (0.056, 0.082, 0.092), rot=(12, 0, 0)), WHITE, bone)
        k.add(f"shin{bone}", tube([o + m * p for p in ((0.08, 0.262, 0.145), (0.088, 0.3, 0.092), (0.09, 0.272, 0.04))], [0.048, 0.0365, 0.033]), WHITE, bone)
        k.add(f"hpaw{bone}", ell(o + m * (0.092, 0.245, 0.027), (0.04, 0.052, 0.028)), PAW, bone)
        for j, x in enumerate((-0.024, 0.0, 0.024)):
            k.add(f"hpawtoe{j}{bone}", ell(o + m * (0.092 + x, 0.203 + abs(x) * 0.45, 0.0205), (0.0145, 0.022, 0.0205)), PAW, bone)
    # the shade under it all, soft along the belly, and down the insides of the legs
    sp, tl = Along(SPINE), Along(TAIL)
    def under(P):
        t, q = sp(P)
        r = np.interp(t, np.linspace(0, 1, len(SPR)), SPR)
        return 0.95 * smoothstep(0.42, 0.72, -q[:, 2] / r) * smoothstep(0.36, 0.5, t)
    k.paint(under, SHADE, on=["trunk", "chest"])
    k.paint(lambda P: (lambda t, q: 0.9 * smoothstep(0.35, 0.85, -(q[:, 2] * (1 - smoothstep(0.25, 0.4, t)) - q[:, 1] * 0.0 + q[:, 0] * -0.75 * smoothstep(0.2, 0.4, t)) / 0.077))(*tl(P)) * (P[:, 2] < 0.5), SHADE, on=["tail"])
    k.paint(lambda P: 0.55 * smoothstep(0.12, 0.05, P[:, 2]), SHADE, on=["fore", "shin", "paw", "hpaw"])
    # the black of the tail, its edge torn into points
    def black(P):
        t, q = tl(P)
        a = np.arctan2(q[:, 1], q[:, 0])
        return inside(DARK_FROM + 0.028 * tri(a * 4 / (2 * math.pi)) - t, 0.006)
    k.paint(black, BLACK, on=["tail"])


def add_fur(k):
    """The fringe: long soft locks lying back along the spine in overlapping rows, only their points lifting."""
    C = spline(SPINE, n=101); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    R = np.interp(np.linspace(0, 1, 101), np.linspace(0, 1, len(SPR)), SPR)
    n, last = 0, np.array([0, 1.0, 0])
    for r, i in enumerate(list(range(1, 48, 5)) + list(range(50, 96, 4))):
        side = np.array([1.0, 0, 0]); side = unit(*(side - T[i] * (side @ T[i])))
        up = np.cross(side, T[i]); up = last = up if up @ last > 0 else -up
        bone = "head" if i < 9 else "body"
        g = 1.0 - 0.32 * smoothstep(70, 92, i)
        lift = 0.17 - 0.09 * smoothstep(38, 46, i) * smoothstep(76, 62, i)                  # where the back bends in, the fur lies flat
        e = 1.3 - 0.3 * smoothstep(36, 46, i)
        for j, a in enumerate((0.0, 0.62 * e, -0.62 * e) if r % 2 == 0 else (0.31 * e, -0.31 * e)):
            o = up * math.cos(a) + side * math.sin(a)
            L, w = (0.13 if abs(a) < 0.5 else 0.112) * g * (1.0 - 0.24 * smoothstep(40, 48, i) * smoothstep(76, 64, i)), (0.068 if abs(a) < 0.4 else 0.062) * g
            L = L * (1 + 0.1 * math.sin(n * 2.1)); base = C[i] + o * (R[i] - 0.012)
            # each lock aims at the place on the back its own length farther on, so that none runs out into the air where the back bends
            q = min(i + int(round(L * 0.92 / np.linalg.norm(C[1] - C[0]))), 100)
            s2 = unit(*(side - T[q] * (side @ T[q]))); u2 = np.cross(s2, T[q]); u2 = u2 if u2 @ up > -0.2 else -u2
            tip = C[q] + (u2 * math.cos(a) + s2 * math.sin(a)) * (R[q] + (0.021 if i < 46 or i > 66 else 0.012))
            k.add(f"fringe{n}", lock(base, tip - base, np.linalg.norm(tip - base), w, 0.034, up=o, flick=0.05), MANE[(r + j) % 3], bone, fuse=False)
            n += 1
    # down the back of the skull, joining the crown to the nape
    for i, (x, y, z, L) in enumerate(((0.0, 0.7, 0.75, 0.11), (0.5, 0.75, 0.55, 0.1), (-0.5, 0.75, 0.55, 0.1), (0.25, 1, 0.3, 0.11), (-0.25, 1, 0.3, 0.11), (0.0, 1, 0.05, 0.11), (0.6, 0.9, 0.1, 0.1), (-0.6, 0.9, 0.1, 0.1))):
        p, nr = on_ell(H, HR, (x, y, z)); d = np.array([0, 0, -1.0]) + nr * nr[2]
        k.add(f"poll{i}", lock(p - nr * 0.012 - d * 0.03, unit(*d) + nr * 0.1, L, 0.058, 0.032, up=nr, flick=0.16), MANE[(i + 1) % 3], "head", fuse=False)
    # the forelock over the crown, between the ears
    for i, (x, y, L, f) in enumerate(((0.0, -0.05, 0.085, 0.3), (0.026, -0.028, 0.085, 0.24), (-0.026, -0.028, 0.085, 0.24), (0.0, 0.0, 0.1, 0.2), (0.036, 0.018, 0.1, 0.14), (-0.036, 0.018, 0.1, 0.14))):
        p, nr = on_ell(H, HR, (x * 9, y * 7, 1))
        k.add(f"forelock{i}", lock(p - nr * 0.01, (x * 4, 1, -0.18 + 0.35 * f), L, 0.046, 0.026, up=nr, flick=f), MANE[i % 3], "head", fuse=False)


def add_tail_fur(k):
    C = spline(TAIL, n=101); T, A, B = frames(C)
    R = np.interp(np.linspace(0, 1, 101), np.linspace(0, 1, len(TR)), TR)
    n = 0
    # points of black hanging down over the white, and points of either colour breaking the brush's edge
    for i, count, back, L, w, colour, ph in ((62, 7, True, 0.085, 0.052, BLACK, 0.2), (68, 6, True, 0.09, 0.052, BLACK2, 0.7),
                                              (72, 5, False, 0.105, 0.05, BLACK, 0.0), (79, 5, False, 0.1, 0.042, BLACK2, 0.5), (86, 4, False, 0.085, 0.032, BLACK, 0.2)):
        for j in range(count):
            a = 2 * math.pi * j / count + ph
            o = A[i] * math.cos(a) + B[i] * math.sin(a)
            d = T[i] * (-1 if back else 1) + o * (0.05 if back else 0.07)
            k.add(f"brush{n}", lock(C[i] + o * (R[i] - 0.012), d, L * (1 + 0.14 * math.sin(n * 2.7)), w, 0.028, up=o, flick=0.03 if back else 0.07), colour, "tail", fuse=False)
            n += 1
    # the white of the brush ragged along its outer edge, where both cameras see it against the sky
    for i, d, L in ((15, (0.5, 0.4, -0.9), 0.15), (26, (0.85, 0.5, -0.25), 0.15), (36, (0.85, 0.5, 0), 0.145), (45, (0.85, 0.5, 0), 0.125)):
        o = unit(*d); o = unit(*(o - T[i] * (o @ T[i])))
        q = min(i + int(round(L * 0.92 / np.linalg.norm(C[1] - C[0]))), 100); p = unit(*d); p = unit(*(p - T[q] * (p @ T[q])))
        base, tip = C[i] + o * (R[i] - 0.02), C[q] + p * (R[q] + 0.024)
        k.add(f"brush{n}", lock(base, tip - base, np.linalg.norm(tip - base), 0.088, 0.044, up=o, flick=0.03), WHITE, "tail", fuse=False)
        n += 1
    # a few points of fur at the breast, the elbows and the hocks
    for i, (p, d, L, bone, up) in enumerate((((0.03, -0.285, 0.31), (0.05, 0.05, -1), 0.09, "body", (0.1, -1, 0)), ((-0.03, -0.285, 0.3), (-0.05, 0.05, -1), 0.09, "body", (-0.1, -1, 0)), ((0.0, -0.283, 0.25), (0, 0.18, -1), 0.09, "body", (0, -1, 0)),
                                             ((0.082, -0.125, 0.15), (0.05, 0.9, -0.6), 0.07, "legR", (0.3, 0.8, 0.6)), ((-0.082, -0.125, 0.15), (-0.05, 0.9, -0.6), 0.07, "legL", (-0.3, 0.8, 0.6)),
                                             ((0.112, 0.295, 0.125), (0.05, 0.9, -0.5), 0.065, "hindR", (0.2, 0.9, 0.5)), ((-0.056, 0.295, 0.125), (-0.05, 0.9, -0.5), 0.065, "hindL", (-0.2, 0.9, 0.5)))):
        k.add(f"tuft{i}", lock(p, d, L, 0.046, 0.026, up=up, flick=0.1), WHITE if i < 3 else PAW, bone, fuse=False)


def add_head(k):
    def skull(V):
        V = V.copy(); t = np.clip(-V[:, 1], 0, 1)
        V[:, 0] *= 1 - 0.16 * t * t
        return V
    k.add("head", ell(H, HR, deform=skull), WHITE, "head")
    k.add("snout", tube([H + p for p in ((0, -0.05, -0.012), (0, -0.095, -0.022), (0, -0.132, -0.028))], [0.062, 0.046, 0.031]), WHITE, "head")
    k.add("cheek", ell(H + (0.043, -0.03, -0.03), (0.047, 0.055, 0.042)), WHITE, "head", mirror=True)
    k.add("ear", ell(H + (0.077, 0.028, 0.058), (0.04, 0.018, 0.044), rot=(8, 26, 24)), WHITE, "head", mirror=True)
    k.add("lining", outward(ell(H + (0.0835, 0.0165, 0.0595), (0.0265, 0.0095, 0.0305), rot=(8, 26, 24), sub=3)), EAR, "head", fuse=False, mirror=True, surface="skin")
    k.add("nose", ell(H + (0, -0.162, -0.0195), (0.018, 0.0135, 0.0135)), NOSE, "head", fuse=False, surface="skin")
    k.paint(lambda P: 0.7 * smoothstep(-0.055, -0.075, P[:, 2] - H[2] + 0.12 * (P[:, 1] - H[1])) * (P[:, 1] < H[1] + 0.03) * (P[:, 2] > 0.5), SHADE, on=["head", "snout", "cheek", "nape"])
    # the smile: a short line back from the nose on each side, turned up at its end
    tree = surface_of(k, 0.0068, 5)
    for s, nm in ((1, "R"), (-1, "L")):
        L = []
        for x, y, z in ((0.004, -0.17, -0.046), (0.02, -0.155, -0.0495), (0.036, -0.13, -0.0535), (0.047, -0.1, -0.0545), (0.056, -0.075, -0.0475), (0.061, -0.06, -0.0375)):
            o, d = H + (0, y + 0.055, z), unit(x * s, -0.055, 0)
            h = tree.ray_cast(Vector(o + d * 0.3), Vector(-d))
            L.append(np.array(h[0]) + np.array(h[1]) * 0.0006)
        k.add(f"smile{nm}", outward(tube(L, [0.0025, 0.0036, 0.0038, 0.0038, 0.0034, 0.0016], seg=8, per=4)), "#5A5560", "head", fuse=False, surface="skin")


# the mask: a drop laid on its side, pointed behind and drawn out toward the nose
DROP = [(1.0, 0.28), (0.72, 0.72), (0.3, 0.98), (-0.15, 0.92), (-0.5, 0.45), (-0.78, -0.2), (-1.05, -0.8), (-0.6, -0.72), (-0.15, -0.88), (0.35, -0.82), (0.75, -0.42)]


def ermilong(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_fur(k)
    add_tail_fur(k)
    add_head(k)
    n = unit(0.74, -0.66, 0.12)
    p = H + (0.062, -0.062, 0.012)
    for s in (1, -1):
        o = [(s * u, v) for u, v, _ in spline([(*q, 0) for q in DROP], per=5, closed=True)][::s]
        k.decal(p * (s, 1, 1) + (0, -0.004, 0), n * (s, 1, 1), (0.056, 0.0425), MASK, eps=0.0035, outline=polygon(o), rings=10, segs=96)
    k.build(voxel=0.0068, smooth=5, band=0.008, wband=0.045)

    CE, CW, CM = srgb(EYE), np.array([1.0, 1, 1]), srgb(MASK)
    def look(u, v):
        c = np.tile(CE, (len(u), 1))
        c[np.hypot(u, v) > 0.88] = srgb("#2B313B")
        c[np.hypot((u + 0.3) / 0.3, (v - 0.36) / 0.3) < 1] = CW
        c[np.hypot((u - 0.32) / 0.15, (v + 0.4) / 0.15) < 1] = srgb("#8FA2B8")
        return c

    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    def eyes(state):
        f = eye_look(state, look, CM, srgb(LINE), line=0.17)
        for s, (q, m) in zip((1, -1), E):
            k.decal(q, m, (0.0275, 0.0285), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.0065, rings=24, segs=64)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    ermilong(*args())
