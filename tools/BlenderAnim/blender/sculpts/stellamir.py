# Stellamir (No. 2121 of our own, grown from Starmie) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stellamir.py -- <the export's Stellamir.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2121-Stellamir.jpg): Starmie become a nebula. Its back star has
# grown into eight long spines the blue of the deep sea, flecked with stars, four of them webbed like fins; a smaller
# star of violet points turns between them and the front; before them stands a cut frame of purple over blue, and on
# it a little star of rose gold holds the core, which is no longer a cut stone but a ball of glass with a galaxy
# turning in it. Behind it is a hub in six gold clamps. No eyes: the galaxy takes the eyes' five states, as its
# forebear's gem does.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, torus, srgb, eye_look, outward, sibling, args

st = sibling("staryu")
steady = sibling("tripluma").steady

SEA, SEA2, SEAB, EDGE = "#2D6799", "#223F7E", "#1F3870", "#3F9DB4"
WEB, SPINE = "#55CFCB", "#245A84"
DUSK, DUSK2, DUSKB = "#4B3C9A", "#33296F", "#2E2566"
PURPLE, PURPLE2, PURPLE3, WELL = "#A074DA", "#7F57BE", "#5E3F9E", "#2B2A78"
BLUE, BLUE2, BLUEB = "#6079DC", "#3C46A8", "#2E3587"
ROSE, GOLD, GOLDB, RIM = "#F0CDB6", "#D6A276", "#B98458", "#B496CF"
HUB, HUB2, CLAMP, STAR = "#6A5CB8", "#463A8C", "#E0B565", "#DDEBFF"

C = np.array([0.0, 0.0, 0.537])                                                      # the core, on the body bone
F = st.frame(8)
at = lambda a, b, d=0.0: st.at(C, F, a, b, d)
pol = lambda r, deg, d=0.0: at(r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)), d)


def arm(k, name, bone, deg, R, w, tf, tb, d, tones, r0=0.0, power=1.5, n=8):
    """A spine of a star from r0 out to R: its sides drawn in to a point in a curve, a ridge down its front and its
    back, each of its four faces a colour of its own (two before, one for both behind)."""
    q = math.radians(deg); e, s = np.array([math.cos(q), math.sin(q)]), np.array([-math.sin(q), math.cos(q)])
    rows = []
    for t in np.linspace(0, 1, n):
        r = r0 + (R - r0) * t; g = (1 - t) ** power; h = (1 - t) ** 1.05
        P = lambda a, b: at(*(e * r + s * a), d + b)
        rows.append((P(w * g + 0.006, 0), P(0, tf * h + 0.007), P(-w * g - 0.006, 0), P(0, -tb * h - 0.007)))
    tip = at(*(e * (R + 0.008)), d); hub = at(*(e * r0), d)
    for j, c in enumerate((tones[0], tones[1], tones[2], tones[2])):
        V, Fc = [], []
        def tri3(*p):
            Fc.append(list(range(len(V), len(V) + len(p)))); V.extend(p)
        a, b = j, (j + 1) % 4
        V += [r[a] for r in rows] + [r[b] for r in rows]
        Fc += [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]
        core = [at(*(e * (r0 + (R - r0) * t)), d) for t in np.linspace(0, 1, n)]       # closed within along the spine's own line
        m = len(V); V += [r[b] for r in rows] + core; Fc += [[m + i, m + i + 1, m + n + i + 1, m + n + i] for i in range(n - 1)]
        m = len(V); V += core + [r[a] for r in rows]; Fc += [[m + i, m + i + 1, m + n + i + 1, m + n + i] for i in range(n - 1)]
        tri3(rows[-1][a], tip, rows[-1][b]); tri3(rows[-1][b], tip, core[-1]); tri3(core[-1], tip, rows[-1][a])
        tri3(rows[0][b], hub, rows[0][a])
        k.add(f"{name}f{j}", outward((np.array(V), Fc)), c, bone, fuse=False, surface="shell")
    return rows


LONG = (0, 90, 180, 270)
LEAN = (45, 121, 227, 315)


def add_back_star(k):
    for i, a in enumerate(LONG):
        rows = arm(k, f"long{i}", "body", a, 0.427, 0.13, 0.06, 0.06, 0.0, (SEA, SEA2, SEAB), power=1.12)
        q = math.radians(a); e, s = np.array([math.cos(q), math.sin(q)]), np.array([-math.sin(q), math.cos(q)])
        P = lambda x, y, d=0.0: at(*(e * x + s * y), d)
        for g in (1, -1):
            # the web, torn between its two rays, and the rays
            O = [(0.402, 0.008), (0.372, 0.03), (0.362, 0.052), (0.366, 0.082), (0.325, 0.074), (0.3, 0.09), (0.288, 0.118), (0.258, 0.106), (0.232, 0.114), (0.208, 0.138), (0.14, 0.09), (0.15, 0.02)]
            k.add(f"web{i}{g}", slab([(x, y * g) for x, y in O], at(0, 0, -0.004), F[0] * e[0] + F[1] * e[1], F[0] * s[0] + F[1] * s[1], 0.013), WEB, "body", fuse=False, surface="skin")
            for j, (u, v) in enumerate((((0.25, 0.022), (0.375, 0.088)), ((0.185, 0.05), (0.298, 0.126)), ((0.13, 0.075), (0.212, 0.148)))):
                m = ((u[0] + v[0]) / 2 + 0.006, (u[1] + v[1]) / 2 - 0.006)
                k.add(f"ray{i}{g}{j}", outward(tube([P(x, y * g, -0.002) for x, y in (u, m, v)], [0.0145, 0.0115, 0.0065], seg=8, per=4)), SPINE, "body", fuse=False, surface="shell")
            k.add(f"edge{i}{g}", outward(tube([r[0 if g > 0 else 2] for r in rows[2:]], [0.0052] * 5 + [0.0035], seg=6, per=2)), EDGE, "body", fuse=False, surface="shell")
    for i, a in enumerate(LEAN):
        rows = arm(k, f"lean{i}", "body", a, 0.42, 0.125, 0.052, 0.052, 0.0, (SEA, SEA2, SEAB), power=1.12)
        for g in (0, 2):
            k.add(f"ledge{i}{g}", outward(tube([r[g] for r in rows[2:]], [0.0052] * 5 + [0.0035], seg=6, per=2)), EDGE, "body", fuse=False, surface="shell")
    k.add("heart", lathe(C, F[2], [(0, -0.062), (0.1, -0.056), (0.165, -0.022), (0.168, 0.018), (0.1, 0.056), (0, 0.062)], seg=32), SEA2, "body", fuse=False, surface="shell")
    # stars in it, a few and bold, before and behind
    rs = np.random.RandomState(2121)
    for i in range(34):
        a = (LONG + LEAN)[i % 8]; r = rs.uniform(0.21, 0.36); g = (1 - r / 0.425); y = rs.uniform(-0.55, 0.55) * 0.12 * g ** 1.12
        q = math.radians(a); e, s = np.array([math.cos(q), math.sin(q)]), np.array([-math.sin(q), math.cos(q)])
        w = 0.127 * g ** 1.12 + 0.006; h = (0.057 * g ** 1.05 + 0.007) * (1 - abs(y) / w)
        z = rs.uniform(0.0055, 0.0088); f = 1 if i < 20 else -1
        p = at(*(e * r + s * y), f * h)
        k.add(f"star{i}", hull([p + F[0] * z, p - F[0] * z, p + F[1] * z, p - F[1] * z, p + F[2] * 0.004 * f, p - F[2] * 0.004 * f]), STAR if i % 3 else "#C9A6F2", "body", fuse=False)


def add_turning_star(k):
    """The third star, smaller, between the great one's spines and behind their webs: its bone turns it."""
    for i, a in enumerate((67, 22, -23, -66, 249, 205, 156)):
        arm(k, f"dusk{i}", "star3", a, 0.376, 0.094, 0.034, 0.034, -0.014, (DUSK, DUSK2, DUSKB), r0=0.03, power=1.2, n=6)


def corners(R, r, turn):
    return [(q * math.cos(math.radians(turn + 36 * i)), q * math.sin(math.radians(turn + 36 * i))) for i, q in ((i, R if i % 2 == 0 else r) for i in range(10))]


def points(k, name, R, r, turn, d0, d1, top, tones, bone="body"):
    """A star of solid points: each cut into two halves along its ridge, the light one and the dark one."""
    O = corners(R, r, turn)
    for i in range(0, 10, 2):
        for g in (1, -1):
            a, b = O[i], O[(i + g) % 10]
            k.add(f"{name}{i}{g}", hull([at(*a, d0), at(*a, d1), at(*b, d0), at(*b, d1), at(0, 0, d0), at(0, 0, top)], merge=1), tones[(g > 0) ^ (a[1] < -0.01)], bone, fuse=False, surface="shell")


def add_front(k):
    # blue points, one down, and over them the frame of purple, one up, about a dark well
    points(k, "blue", 0.28, 0.15, -90, 0.03, 0.05, 0.1, (BLUE2, BLUE))
    k.add("wellfloor", slab(corners(0.262, 0.148, 90), at(0, 0, 0.066), F[0], F[1], 0.028), WELL, "body", fuse=False, surface="shell")
    O, M, I = corners(0.292, 0.17, 90), corners(0.262, 0.153, 90), corners(0.212, 0.127, 90)
    for i in range(10):
        j = (i + 1) % 10
        a, b = np.array(O[i]), np.array(O[j]); n = np.array([b[1] - a[1], a[0] - b[0]]); n = n / np.linalg.norm(n)
        lit = n @ (-0.35, 0.94)
        k.add(f"frame{i}", hull([at(*O[i], 0.04), at(*O[j], 0.04), at(*O[i], 0.066), at(*O[j], 0.066), at(*M[i], 0.096), at(*M[j], 0.096), at(*I[i], 0.09), at(*I[j], 0.09), at(*I[i], 0.04), at(*I[j], 0.04)], merge=2),
              PURPLE if lit > 0.3 else PURPLE2 if lit > -0.45 else PURPLE3, "body", fuse=False, surface="shell")
    points(k, "gold", 0.204, 0.092, 90, 0.07, 0.092, 0.134, (GOLD, ROSE))
    k.add("rim", torus(at(0, 0, 0.117), F[2], 0.0965, 0.0135, seg=48, rseg=12), RIM, "body", fuse=False, surface="metal")
    k.add("rimfoot", lathe(at(0, 0, 0), F[2], [(0, 0.075), (0.098, 0.075), (0.104, 0.096), (0.1, 0.113), (0, 0.113)], seg=40), GOLDB, "body", fuse=False, surface="metal")
    t = math.degrees(math.atan2(F[1][1], F[1][2]))
    k.add("core", ell(at(0, 0, 0.109), GEMR, rot=(-t, 0, 0), sub=5), DEEP, "body", surface="shell")


GEMR = (0.094, 0.066, 0.094)
DEEP = "#6A56C4"


def add_hub(k):
    back = -F[2]
    k.add("hub", lathe(C, back, [(0, 0.04), (0.128, 0.04), (0.128, 0.074), (0.116, 0.084), (0.088, 0.084), (0.088, 0.078), (0, 0.078)], seg=40), HUB2, "body", fuse=False, surface="metal")
    k.add("cap", lathe(C, back, [(0, 0.05), (0.08, 0.05), (0.08, 0.094), (0.07, 0.105), (0.056, 0.105), (0.052, 0.098), (0.05, 0.112), (0, 0.112)], seg=36), HUB, "body", fuse=False, surface="metal")
    for i in range(6):
        a = 90 + 60 * i; w = 11
        P = []
        for r, d in ((0.074, -0.108), (0.074, -0.09), (0.138, -0.108), (0.15, -0.096), (0.15, -0.045), (0.136, -0.045)):
            s = 0.0155
            q = math.radians(a); e, x = np.array([math.cos(q), math.sin(q)]), np.array([-math.sin(q), math.cos(q)])
            P += [at(*(e * r + x * s), d), at(*(e * r - x * s), d)]
        k.add(f"clamp{i}", hull(P, merge=5), CLAMP, "body", fuse=False, surface="metal")


# ---- the galaxy: the eyes' states ----------------------------------------------------------------------------------------
def galaxy(u, v, heat=0.0):
    """Two bright arms winding in to a white heart, rose on violet, over the dark of the glass; a glint high on its left."""
    r = np.hypot(u, v); th = np.arctan2(v, u)
    ease = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))[:, None]
    c = srgb("#4A3FA8") * (1 - ease(0.5, 1.0, r)) + srgb("#8E86DC") * ease(0.5, 1.0, r)
    wave = np.cos(2 * (th + 4.4 * np.sqrt(np.clip(r, 0, 1)) + 0.4))
    w = ease(-0.25, 0.55, wave) * (1 - ease(0.7, 0.92, r))
    rose = srgb("#F062CF") * (1 - heat) + srgb("#FF6A6A") * heat
    c = c * (1 - w) + rose * w
    w = ease(0.55, 1.0, wave) * (1 - ease(0.42, 0.75, r)); c = c * (1 - w) + srgb("#FFB4EE") * w
    w = 1 - ease(0.12, 0.34, r); c = c * (1 - w) + srgb("#FFF0FD") * w
    for x, y, a, b in ((-0.42, 0.56, 0.2, 0.125), (-0.66, 0.26, 0.065, 0.075), (0.5, -0.02, 0.05, 0.05), (0.1, -0.62, 0.05, 0.05), (0.46, 0.5, 0.045, 0.045)):
        w = 1 - ease(0.8, 1.15, np.hypot((u - x) / a, (v - y) / b)); c = c * (1 - w) + w
    return c


def look(state):
    if state == "Open":
        return galaxy
    if state == "Fierce":
        return lambda u, v: galaxy(u, v, 1.0)
    return eye_look(state, galaxy, srgb("#4B3F96"), srgb("#F3A6EA"), line=0.085)


def stellamir(src, out):
    k = Kit(src, coat="shell")
    add_back_star(k)
    add_turning_star(k)
    add_front(k)
    add_hub(k)
    k.build(voxel=0.004, smooth=3)
    p = steady(k, at(0, 0, 0.109 + GEMR[1]), F[2], up=F[1], reach=0.0022)
    k.eye_states(lambda state: k.decal(p, F[2], (0.0865, 0.0865), look(state), up=F[1], eps=0.0025, rings=44, segs=132))
    k.export(out)


if __name__ == "__main__":
    stellamir(*args())
