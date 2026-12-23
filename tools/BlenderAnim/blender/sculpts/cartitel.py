# Cartitel (Carpathia No. 10045) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/cartitel.py -- <the export's Cartitel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10045-Cartitel.jpg) and its brief (CP-dex-1b-plateau-more.md, 45): a
# young mole up on its hind feet, one velvet pear from the crown to the hips with no neck in it; a long pink snout poked up
# and forward, sniffing, its fur ending round it in points; eyes shut in the fur; broad pink hands hung before the belly
# with four real claws to each; pink feet with three toes, a little pink tail, and a crumbling peak of fresh earth for a hat.
#
# The two moles' frame is here; cartiton.py takes it through sibling("cartitel"): shovel (a broad hand and its fingers),
# talon (a claw with a ridge), earth (a heap of clods run into one, lit above and dark between), crumbs, foot3, fringe (points
# of fur run into the skin along a line).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, polygon, outward, sibling, args

nv, mi = sibling("nevastel"), sibling("minisaur")
ly, lu, ie, mu, Pic = nv.ly, nv.lu, nv.ie, nv.mu, nv.Pic
Fur, Frame, loft, lick, mix, tint, build, tuft = nv.Fur, nv.Frame, nv.loft, nv.lick, nv.mix, nv.tint, nv.build, nv.tuft

COAT, SHADE, SHEEN, BELLY, BELLYD = "#2C2F36", "#1B1A20", "#444954", "#535761", "#3E414A"
PINK, PINKD, PINKL, CLAW, CLAWD, LINE = "#E9A39D", "#BC7A78", "#F6C3BB", "#F3BDB4", "#C98885", "#6B3A3E"
EARTH = dict(moss="#7A5641", mossl="#A07A58", mossd="#4C3425")
INK, LID = "#0D0C10", "#80838F"


# ==== the frame of the two moles ================================================================================================
def talon(base, d, down, L, w, t, side=None):
    """A digger's claw: broad at its root, bent down to a blunt point, a ridge along its back; (points, faces) and how far along
    and how high on its back each point is."""
    base, d, down = np.array(base, float), unit(*d), unit(*down); down = unit(*(down - d * (down @ d))); s = np.cross(d, down) if side is None else np.array(side, float); n = 11; V, U = [], []
    P = spline([base - d * L * 0.16, base + d * L * 0.22, base + d * L * 0.62 + down * L * 0.09, base + d * L * 0.98 + down * L * 0.32], n=n); T = np.gradient(P, axis=0)
    prof = [(-1, 0.0), (-0.62, 0.66), (0, 1.0), (0.62, 0.66), (1, 0.0), (0.66, -0.55), (0, -0.7), (-0.66, -0.55)]; q = len(prof)
    for i in range(n):
        u = i / (n - 1); g = math.sqrt(max(1 - u ** 2.6, 0)) * (0.9 + 0.1 * math.sin(math.pi * u)); g = max(g, 0.05); tt = unit(*T[i]); up = unit(*np.cross(s, tt)); up = up if up @ down < 0 else -up
        for a, b in prof:
            V.append(P[i] + s * a * w * g + up * b * t * g); U.append((u, b))
    F = [[i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j] for i in range(n - 1) for j in range(q)]; V += [P[0], P[-1] + unit(*T[-1]) * L * 0.015]; U += [(0, 0), (1, 0)]; m = n * q
    F += [[m, (j + 1) % q, j] for j in range(q)] + [[m + 1, (n - 1) * q + j, (n - 1) * q + (j + 1) % q] for j in range(q)]
    return outward((np.array(V), F)), np.array(U)


def shovel(k, tag, c, f, back, r, colour, bone, thumb=1, fan=(-0.62, 0.0, 0.62), long=1.0, claws=(CLAW, CLAWD), claw=(1.35, 0.4, 0.24), line=LINE, share=None, curl=0.5):
    """
    A mole's hand hung at c: f the way it runs from the wrist, back its back's own way, r half its breadth. Three fingers side by
    side and one before them on the thumb's side (toward thumb x (f x back)), each with a claw: claw is its length, half breadth
    and half thickness in r.
    """
    c, f = np.array(c, float), unit(*f); back = np.array(back, float); back = unit(*(back - f * (back @ f))); w = np.cross(f, back) * thumb; dn = -back
    k.add(f"palm{tag}", ell(c - f * r * 0.12, (r, r, r), deform=lambda V: V @ np.stack([w * 1.02, back * 0.62, f * 0.98])), colour, bone)
    S = [(x, f * (0.62 - 0.12 * abs(x)) + w * x * 0.95 + back * 0.05, f + w * x * 0.42 + dn * 0.1, 1.0 - 0.08 * abs(x)) for x in fan] + [(9, w * 0.98 - f * 0.18 + dn * 0.14, f * 0.8 + w * 0.6 + dn * 0.35, 0.84)]
    for i, (x, o, d, g) in enumerate(S):
        d = unit(*d); q = c + o * r; k.add(f"digit{tag}{i}", tube([q - d * r * 0.6, q - d * r * 0.1, q + d * r * 0.22], [r * 0.34, r * 0.36, r * 0.33], seg=14), colour, bone)
        sh, U = talon(q + d * r * 0.3, d, dn * curl + f * 0.2, r * claw[0] * g * long, r * claw[1] * g, r * claw[2] * g)
        C = mix(np.tile(srgb(claws[0]), (len(U), 1)), claws[1], smoothstep(0.35, -0.2, U[:, 1]) * 0.85); C = mix(C, line, smoothstep(0.17, 0.12, U[:, 0]))
        tint(k, f"claw{tag}{i}", sh, C, bone, surface="shell", share=share)
    for i in range(len(fan) - 1):
        x = (fan[i] + fan[i + 1]) / 2; P = [c + w * r * x * 0.92 + f * r * a + back * r * b for a, b in ((0.2, 0.62), (0.52, 0.5), (0.86, 0.28))]
        k.add(f"crease{tag}{i}", tube(P, [r * 0.02, r * 0.045, r * 0.05], seg=6, per=4), line, bone, fuse=False)
        if share: k.parts[-1]["share"] = share


def foot3(k, tag, heel, toe, w, h, bone, colour=PINK, line=LINE, nails=(CLAW, CLAWD)):
    """A mole's foot flat on the ground from heel to toe (x, y), w wide over the toes and h high at the instep: a low broad
    instep and three thick toes, each ending in a blunt nail."""
    a, b = np.array([*heel, 0.0]), np.array([*toe, 0.0]); L = np.linalg.norm(b - a); f = (b - a) / L; s = np.array([-f[1], f[0], 0]); up = np.array([0, 0, 1.0]); at = lambda u, x, z: a + f * L * u + s * w * x + up * z * h
    k.add(f"instep{tag}", loft([(at(0.12, 0, 0.44), w * 0.3, h * 0.42, h * 0.56), (at(0.36, 0, 0.46), w * 0.36, h * 0.45, h * 0.56), (at(0.6, 0, 0.42), w * 0.44, h * 0.42, h * 0.45)], (0, 0, 1), side=tuple(s)), colour, bone)
    for i, x in enumerate((-0.33, 0.0, 0.33)):
        d = unit(*(f + s * x * 0.55)); g = 1 - 0.5 * abs(x); q = at(0.6, x, 0.4); e = q + d * L * 0.27 * g
        k.add(f"toe{tag}{i}", tube([q - d * L * 0.12, q + up * h * 0.07, e - up * h * 0.02], [w * 0.155, w * 0.17, w * 0.15], seg=16), colour, bone)
        shape, U = talon(e + d * w * 0.02 - up * h * 0.02, d, -up, w * 0.3, w * 0.125, w * 0.13); V = shape[0]; V[:, 2] = np.maximum(V[:, 2], 0.001)
        tint(k, f"nail{tag}{i}", shape, mix(np.tile(srgb(nails[0]), (len(U), 1)), line, smoothstep(0.24, 0.16, U[:, 0])), bone, surface="shell")
    for i, x in enumerate((-0.165, 0.165)):
        P = [at(u, x * (1 + 0.25 * (u - 0.5)), z) for u, z in ((0.55, 0.88), (0.7, 0.72), (0.8, 0.5), (0.84, 0.25))]; k.add(f"toeline{tag}{i}", tube(P, [w * 0.01, w * 0.026, w * 0.03, w * 0.02], seg=6, per=4), line, bone, fuse=False)


def earth(k, name, rocks, core, tone, bone, voxel, seed=1, share=None, up=(0.2, -0.3, 1.0), smooth=2, grain=1.0):
    """
    A heap of crumbling earth: clods of all sizes, none of them round (rocks: place, size), run into one with what lies under
    them (core), lit on their upper faces, dark where they meet and where they look down. Gives its skin back.
    """
    rs = np.random.RandomState(seed); S = list(core)
    for i, (c, r) in enumerate(rocks):
        A = np.linalg.qr(rs.normal(size=(3, 3)))[0]; S.append(mi.rockbit(c, (r * rs.uniform(0.85, 1.2), r * rs.uniform(0.8, 1.1), r * rs.uniform(0.7, 1.0)), A, seed * 50 + i, square=2.6, rough=0.12, n=14))
    V, F = mu.melt(k, S, voxel, smooth); T = np.array([f[:3] for f in F]); q = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, T[:, i], q)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-15; E = np.vstack([[(f[i], f[(i + 1) % len(f)]) for i in range(len(f))] for f in F]); a, b = np.concatenate([E[:, 0], E[:, 1]]), np.concatenate([E[:, 1], E[:, 0]])
    deg = np.maximum(np.bincount(a, minlength=len(V)), 1)[:, None]; Q = V.copy()
    for _ in range(int(14 * grain)): Q = np.stack([np.bincount(a, Q[b, j], minlength=len(V)) for j in range(3)], 1) / deg
    proud = ((V - Q) * N).sum(1) / voxel; h = N @ unit(*up)
    C = np.tile(srgb(tone["moss"]), (len(V), 1)); C = mix(C, tone["mossl"], smoothstep(0.35, 0.85, h + 0.22 * np.clip(proud, -1, 1)) * 0.9); C = mix(C, tone["mossd"], np.maximum(smoothstep(-0.05, -0.75, h), smoothstep(0.0, -0.28, proud)))
    tint(k, name, (V, F), C, bone, share=share, surface="leather"); return V, F


def peak(c, R, H, n, seed, way=None, size=(0.17, 0.36), top=0.27):
    """Clods strewn over a peak of radius R and height H that stands at c, the largest low: (place, size)."""
    M = np.eye(3) if way is None else way; rs = np.random.RandomState(seed); L = [(M @ np.array([0, 0, H]) + c, R * top)]
    for i in range(n):
        h = ((i + 0.5) / n) ** 1.35 * 0.92; a = i * 2.39996 + rs.uniform(-0.2, 0.2); q = R * (1 - h) ** 0.85; L.append((M @ np.array([math.cos(a) * q, math.sin(a) * q, H * h]) + c, R * (size[1] - (size[1] - size[0]) * rs.rand()) * (1 - 0.35 * h)))
    return L


def crumbs(k, tree, name, places, bone, tone=EARTH, out=0.35):
    """Clods that lie on the coat: (place near it, size)."""
    for i, (p, r) in enumerate(places):
        q, n, _, _ = tree.find_nearest(Vector(p)); q, n = np.array(q), np.array(n); A = mi.stand(n, 40 * i)
        V, F = ell((0, 0, 0), (r * 1.15, r * 0.9, r * 0.75), sub=2); V = V * (1 + 0.12 * np.sin(V[:, :1] / r * 5 + i)); V = V @ A + q + n * r * out
        tint(k, f"{name}{i}", outward((V, F)), mix(np.tile(srgb(tone["moss"]), (len(V), 1)), tone["mossl"], smoothstep(0, r * 0.6, (V - q)[:, 2])), bone, surface="leather")


def fringe(k, name, places, colour, bone, n=None, f=0.62):
    """Points of fur on the outline: (place, way, length, half width)."""
    for i, (p, d, L, w) in enumerate(places):
        tuft(k, f"{name}{i}", p, d, L, w, colour, bone, n=n if n is not None else (0, 0.3, 1), f=f, flick=0.2)


# ==== Cartitel ===================================================================================================================
# Skeleton: body (0, 0, 0.17), tail (0, 0.1, 0.1), arms (+-0.1, -0.04, 0.21), head (0, -0.02, 0.27), legs (+-0.055, 0, 0.07).
VOXEL, SMOOTH, ARM = 0.0042, 3, 0.5
PX = Pic(0.00056, 545, 886, yaw=0)


def add_body(k):
    low = lambda S: (np.stack([S[0][:, 0], S[0][:, 1], np.maximum(S[0][:, 2], 0.043)], 1), S[1])
    k.add("trunk", low(loft([((0, 0.008, 0.04), 0.086, 0.078, 0.082), ((0, 0.006, 0.062), 0.118, 0.108, 0.112), ((0, 0.004, 0.095), 0.135, 0.124, 0.128), ((0, 0.0, 0.135), 0.139, 0.128, 0.13), ((0, -0.004, 0.18), 0.13, 0.116, 0.12),
                         ((0, -0.01, 0.222), 0.114, 0.1, 0.104), ((0, -0.016, 0.262), 0.1, 0.09, 0.092), ((0, -0.02, 0.3), 0.086, 0.08, 0.08)], (0, 1, 0), sq=2.1, seg=34)), COAT, "body")
    k.add("nape", loft([((0, -0.016, 0.255), 0.1, 0.09, 0.092), ((0, -0.022, 0.3), 0.096, 0.088, 0.088), ((0, -0.026, 0.33), 0.088, 0.082, 0.082)], (0, 1, 0), seg=30), COAT, "head")
    for s, side, S in ((1, "R", [(652, 455, 0.1), (668, 520, 0.132), (646, 566, 0.14), (618, 592, 0.136)]), (-1, "L", [(405, 445, -0.088), (308, 508, -0.128), (276, 556, -0.143), (258, 588, -0.15)])):
        Q = [PX.mid_(*p) for p in S]; k.add(f"arm{side}", tube(Q, [0.038, 0.041, 0.037, 0.031], seg=22), COAT, f"arm{side}")
        f = unit(*(Q[-1] - Q[-2])); f = unit(f[0] * 0.4 - 0.12 * s, -0.42, -1); c = PX.mid_(*((590, 662, 0.137) if s > 0 else (238, 642, -0.158)))
        shovel(k, side, c, f, (0.5 * s, -0.75, 0.3), 0.046, PINK, f"arm{side}", thumb=s, share=held(side), claw=(1.3, 0.38, 0.27))
        a = Q[-1]; ax = unit(*(c - Q[-2])); u, v = np.cross(ax, (0, 0, 1.0)), None; u = unit(*u); v = np.cross(ax, u)
        fringe(k, f"cuff{side}", [(a + (u * math.cos(t) + v * math.sin(t)) * 0.0275 - ax * 0.002, ax + (u * math.cos(t) + v * math.sin(t)) * 0.28, 0.026, 0.0135) for t in np.linspace(0, 2 * math.pi, 9, endpoint=False)], COAT, f"arm{side}", n=(0, 0, 1))
    for s, side, heel, toe in ((1, "R", (0.066, 0.016), (0.083, -0.083)), (-1, "L", (-0.066, 0.0), (-0.088, -0.102))):
        y = heel[1] - 0.018; k.add(f"leg{side}", loft([((0.056 * s, y + 0.006, 0.105), 0.056, 0.066, 0.076), ((0.063 * s, y, 0.078), 0.06, 0.072, 0.078), ((0.067 * s, y - 0.002, 0.055), 0.058, 0.066, 0.068), ((0.072 * s, y - 0.002, 0.04), 0.044, 0.048, 0.046)], (0, 1, 0), seg=26), COAT, f"leg{side}")
        foot3(k, side, heel, toe, 0.07, 0.036, f"leg{side}")
    k.add("tail", tube([(0.045, 0.098, 0.08), (0.066, 0.128, 0.081), (0.087, 0.146, 0.094), (0.1, 0.156, 0.115)], [0.021, 0.0185, 0.0145, 0.0075], seg=16), PINK, "tail")
    # points of fur where the picture breaks the outline: down the back, at the hips, the elbows, the breast
    B = []
    for z, a, L in ((0.285, 124, 0.034), (0.252, 118, 0.036), (0.216, 126, 0.038), (0.176, 119, 0.04), (0.132, 124, 0.04), (0.09, 118, 0.036), (0.27, -64, 0.03), (0.105, -60, 0.034)):
        r = math.radians(a); w = np.interp(z, [0.08, 0.13, 0.18, 0.222, 0.262, 0.29], [0.126, 0.134, 0.124, 0.107, 0.095, 0.09]); d = np.array([math.sin(r), -math.cos(r) if abs(a) < 90 else -math.cos(r), 0]); B.append((d * (w - 0.003) * (1, 0.93, 1) + (0, 0, z), d * 0.3 + (0, 0, -1), L, 0.024))
    for i, (p, way, L, w) in enumerate(B):
        tuft(k, f"back{i}", p, way, L, w, COAT, "body", n=(p[0], p[1], 0.02), f=0.55, flick=0.16)


def held(side):
    return lambda V, side=side: {f"arm{side}": np.full(len(V), ARM), "body": np.full(len(V), 1 - ARM)}


def hold(P, W, bi):
    """Half of each arm's swing goes to the body: the hands stay before the belly and never cross the face."""
    W = W.copy(); b = bi["body"]
    for s in "RL":
        a = bi[f"arm{s}"]; W[:, b] += W[:, a] * (1 - ARM); W[:, a] *= ARM
    arm = W[:, bi["armR"]] + W[:, bi["armL"]]  # nothing hangs on an arm and a leg or tail at once
    for n in ("legR", "legL", "tail"):
        if n in bi: give = W[:, bi[n]] * np.clip(arm * 40, 0, 1); W[:, b] += give; W[:, bi[n]] -= give
    return W


def head_frame(k):
    return Frame(k, (-0.004, -0.032, 0.318), 0.086, yaw=-27, pitch=14)


SNOUT = [((0, -0.66, -0.04), 0.5), ((0, -0.98, -0.01), 0.43), ((0, -1.34, 0.045), 0.32), ((0, -1.66, 0.09), 0.245), ((0, -1.86, 0.115), 0.235)]


def add_head(k, F):
    F.add("skull", ell((0, 0.04, 0.02), (1.02, 1.04, 0.86)), COAT)
    F.add("cheek", ell((0.36, -0.42, -0.2), (0.56, 0.56, 0.52)), COAT, both=True)
    F.add("throat", ell((0, -0.4, -0.5), (0.62, 0.56, 0.5)), COAT)
    F.add("snout", tube([p for p, _ in SNOUT], [r for _, r in SNOUT], seg=24), PINK)
    F.add("snoutend", ell((0, -1.95, 0.13), (0.27, 0.15, 0.245)), PINK)
    # its fur ends round the snout in points, and in more on the jaw and behind
    for i, a in enumerate(np.linspace(0, 360, 11, endpoint=False)):
        r = math.radians(a); e = np.array([math.sin(r), 0, math.cos(r)]); p = np.array([0, -0.72, -0.03]) + e * 0.45
        tuft(k, f"ruff{i}", F.at(p), F.way(e * 0.1 + (0, -1, 0)), (0.3 + 0.08 * (i % 2)) * F.g, 0.17 * F.g, COAT, "head", F.way(e), f=0.5, flick=0.1)
    for i, (p, d) in enumerate((((0.8, 0.0, -0.3), (0.35, 0.55, -0.9)), ((0.86, 0.3, 0.0), (0.3, 0.8, -0.6)), ((-0.82, 0.1, -0.2), (-0.35, 0.55, -0.9)))):
        tuft(k, f"jaw{i}", F.at(p), F.way(d), 0.34 * F.g, 0.24 * F.g, COAT, "head", F.way((p[0], -0.1, 0.1)), f=0.45, flick=0.1)


def add_face(k, F, tree):
    for s in (1, -1):
        F.add(f"nostril{s}", outward(ell((0.115 * s, -2.075, 0.16), (0.055, 0.035, 0.085), rot=(0, 14 * s, 0), sub=2)), LINE, fuse=False)
    # the lips' line under the snout, and two gleams
    for s in (1, -1):
        P = [ie.cast(tree, F, x * s, z, d=(0.5 * s, -0.1, -1), y=y) for x, y, z in ((0.03, -1.72, -0.1), (0.09, -1.45, -0.16), (0.17, -1.18, -0.24), (0.27, -0.98, -0.3))]
        if all(p is not None for p in P): k.add(f"lip{s}", tube(P, [0.012 * F.g, 0.024 * F.g, 0.026 * F.g, 0.012 * F.g], seg=6, per=4), LINE, "head", fuse=False)


def skin(F):
    S = spline([p for p, _ in SNOUT], n=30)
    def colour(P, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; q = F.back(P); pink = np.linalg.norm(C - srgb(PINK), axis=1) < 0.25; a = np.degrees(np.arctan2(np.abs(x), -(y - 0.0)))
        black = 1 - smoothstep(0.02, 0.12, C.max(1) - srgb(COAT).max())
        # the belly: greyer, its upper edge a ragged V under the throat, its sides ragged too
        jag = 5.5 * tri(z * 27 + (x > 0) * 0.3); edge = np.interp(z, [0.03, 0.05, 0.1, 0.17, 0.21, 0.24], [20, 50, 64, 58, 46, 30]) + jag; top = 0.222 + 0.35 * np.abs(x) + 0.008 * tri(x * 34)
        trunk = np.hypot(x, y) < np.interp(z, [0.04, 0.095, 0.135, 0.18, 0.222, 0.262], [0.118, 0.138, 0.141, 0.131, 0.114, 0.1]) + 0.002; trunk = trunk & ((x > -0.085) | (np.linalg.norm(P - PX.mid_(238, 642, -0.158), axis=1) > 0.085))
        C = mix(C, BELLY, trunk * black * smoothstep(3, -3, a - edge) * smoothstep(0.003, -0.003, z - top) * (y < 0)); C = mix(C, BELLYD, black * (np.linalg.norm(C - srgb(BELLY), axis=1) < 0.02) * smoothstep(0.085, 0.055, z) * 0.8)
        # velvet: dark beneath the jaw, down the back and between the legs, a soft sheen on crown and shoulder
        C = mix(C, SHADE, black * (np.linalg.norm(C - srgb(BELLY), axis=1) > 0.03) * np.maximum(smoothstep(0.02, 0.09, y) * 0.75, smoothstep(0.08, 0.05, z)) )
        C = mix(C, SHADE, black * smoothstep(-0.45, -0.8, q[:, 2]) * smoothstep(1.35, 1.1, np.linalg.norm(q, axis=1)) * (y < -0.02) * 0.9)
        # the snout: rosier along its top, deeper beneath
        t = q[:, 2] - np.interp(-q[:, 1], -S[:, 1], S[:, 2]); on = (q[:, 1] < -0.6) * pink * (z > 0.27)
        C = mix(C, PINKD, on * smoothstep(-0.1, -0.34, t) * 0.85); C = mix(C, PINKL, on * smoothstep(0.1, 0.24, t) * smoothstep(0.24, 0.12, np.abs(q[:, 0])) * 0.55)
        hands = pink * (z > 0.05) * (q[:, 1] > -0.6) + pink * (z > 0.05) * (np.linalg.norm(q, axis=1) > 2.1)
        return mix(C, PINKD, np.clip(hands, 0, 1) * smoothstep(0.0, -0.02, z - np.where(x > 0, 0.128, 0.128)) * 0.35)
    return colour


def shut(kind):
    """An eye closed in the fur, u to the back of the head: a grey lid and the dark line of its lashes."""
    G, I, K = srgb(LID), srgb(INK), srgb(COAT)
    def look(u, v):
        e = np.sqrt(np.maximum(1 - (u / 0.98) ** 2, 0)); c = np.tile(K, (len(u), 1))
        y = {"sniff": 0.02 + 0.5 * (1 - u * u) - 0.14 * u, "shut": 0.2 - 0.5 * (1 - u * u), "fierce": 0.16 + 0.5 * u, "smile": -0.16 + 0.76 * (1 - u * u)}.get(kind)
        d = v - y if y is not None else np.where(v > 0, 1, -1) * (np.abs(v) - 0.5 * (u + 0.86) / 1.7) + 0.04
        c[(d < 0.02) & (d > -0.46 * e - 0.02)] = G; c[np.abs(d - 0.1 * e) < 0.17 * e + 0.02] = I
        return c
    return look


def cartitel(src, out):
    k = Kit(src, coat="fur")
    add_body(k); F = head_frame(k); add_head(k, F)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    add_face(k, F, tree)
    c = np.array([0.006, 0.006, 0.386]); a = math.radians(-9); M = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    earth(k, "earth", peak(c, 0.058, 0.045, 46, 5, way=M, size=(0.2, 0.36), top=0.24), [ell(c + (0, 0, -0.002), (0.058, 0.056, 0.024), sub=3), ell(c + (0, 0, 0.016), (0.044, 0.043, 0.026), sub=3), ell(c + (0, 0.004, 0.034), (0.024, 0.024, 0.02), sub=3)], EARTH, "head", 0.0031, seed=3)
    crumbs(k, tree, "crumb", [(F.at((0.72, -0.5, 0.62)), 0.0075), (F.at((0.32, -0.8, 0.62)), 0.005), (F.at((0.98, 0.12, 0.3)), 0.006), (F.at((-0.5, -0.72, 0.62)), 0.006)], "head")
    k.weigh = hold
    for p in k.parts:
        if p["name"].startswith("crease") and p["name"][6] in "RL" and p["bone"].startswith("arm"): p["share"] = held(p["name"][6])
    build(k, skin(F), voxel=VOXEL, smooth=SMOOTH, band=0.0035, wband=0.02)
    K = {"Open": "sniff", "Smile": "smile", "Shut": "shut", "Squeeze": "squeeze", "Fierce": "fierce"}; o = polygon([(math.cos(t) * 1.0, math.sin(t) * 0.9) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]); S = []
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); n, u = F.way(np.array((0.62, -0.76, 0.2)) * m), F.way(np.array((0.0, 0, 1)) * m); S.append((s, ly.steady(k, F.at(np.array((0.6, -0.72, 0.2)) * m), n, u, 0.0026), n, u))
    def lay(state):
        for s, p, n, u in S:
            f = shut(K[state]); k.decal(p, n, (0.225 * F.g, 0.15 * F.g), lambda a, b, s=s: f(a * s, b), up=u, eps=0.0026, rings=20, segs=60, outline=o)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    cartitel(*args())
