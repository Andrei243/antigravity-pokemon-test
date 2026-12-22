# Valvoara, the spirit of the mines (Carpathia No. 10136), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/valvoara.py -- <the export's Valvoara.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10136-Valvoara.jpg) and its brief (CP-dex-3, "136. Valvoara: the
# spirit of the mines"): the valva bailor, who guards the mines. A tall pale ghost, slim as a candle: a narrow waist, a
# gown that is her own body, falling from the collarbone and drawn away to one side in wisps that end in gold ore dust, and
# veins of gold running through it. A pointed crown of beaten gold, white flame for hair above it, and from it a long veil
# of gold and copper leaf, open before her, that flies out behind. One hand held out carries a miner's lamp on a chain whose
# slack runs back to the other. Eyes like two nuggets.
#
# The frame of this lot's eight spirits is here; izvorana, doinatoare, muscarita, sanziana, nufarina, coltarina and
# panusa take it through sibling("valvoara"): visage (a small human face as one form, by its rows), gaze (an eye), body (a
# trunk by its outline on the picture), stream (something that flows: hair, a train, a ribbon, in folds), petal (a leaf, a
# petal, a husk along a line), arm, drawn (a line laid on a skin as the camera sees it), and ursivia's Place and Drape.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, torus, srgb, smoothstep, unit, spline, outward, sibling, args

u_ = sibling("ursivia")
m, ramp, Place, Drape = u_.m, u_.ramp, u_.Place, u_.Drape
mix = lambda C, colour, q: u_.mix(C, colour, np.broadcast_to(np.asarray(q, float), len(C)))
TOWARD, RIGHT, UP = u_.TOWARD, u_.RIGHT, u_.UP


# ==== the spirits' frame ===========================================================================================================
def flat(colour, n):
    return np.tile(srgb(colour) if isinstance(colour, str) else colour, (n, 1))


# A face from crown to chin, in shares of a head whose half breadth is 0.46: (height, half breadth, how far ahead, how far behind)
OVAL = ((0.5, 0.17, 0.14, 0.22), (0.45, 0.29, 0.27, 0.37), (0.33, 0.405, 0.395, 0.49), (0.14, 0.45, 0.45, 0.52), (-0.06, 0.44, 0.455, 0.45), (-0.24, 0.385, 0.445, 0.3), (-0.4, 0.285, 0.425, 0.12), (-0.5, 0.185, 0.4, -0.02), (-0.56, 0.1, 0.365, -0.12))


def visage(k, H, colour, rows=OVAL, nose=1.0, bone="head", name="face", surface="skin", lips=None):
    """The head: one smooth form through rows, a small nose drawn out of it, a soft pair of lips where lips is a height."""
    R = [((0, (b - f) / 2, z), w, (f + b) / 2, (f + b) / 2) for z, w, f, b in rows]
    k.add(name, H.put(m.loft(R, (0, 1, 0), per=5, seg=30, sq=2.12)), colour, bone, surface=surface)
    if nose:
        f = lambda z: np.interp(z, [r[0] for r in rows[::-1]], [r[2] for r in rows[::-1]])
        k.add(name + "nose", H.put(tube([(0, -f(0.04) + 0.02, 0.04), (0, -f(-0.08) + 0.004 - 0.02 * nose, -0.08), (0, -f(-0.17) - 0.035 * nose, -0.175)], [0.03, 0.036, 0.042], seg=10, per=4)), colour, bone, surface=surface)
    if lips is not None:
        k.add(name + "lips", H.put(ell((0, -np.interp(lips, [r[0] for r in rows[::-1]], [r[2] for r in rows[::-1]]) + 0.035, lips), (0.075, 0.045, 0.045), sub=3)), colour, bone, surface=surface)


def cap(k, H, tone, bone="head", line=((0, 0.33), (0.2, 0.3), (0.36, 0.1), (0.44, -0.2), (0.5, -0.45)), size=(0.5, 0.57, 0.535), surface="fur", name="cap", sink=0.24):
    """Hair close on the skull: a shell that dives under the skin before the face, below line (how far out from the middle, how high).
    tone(P) gives its colours."""
    V, F = ell((0, 0, 0), (1, 1, 1), sub=4); W = V * size + (0, 0.035, 0.09); x, z = zip(*line)
    q = smoothstep(-0.03, 0.05, np.interp(np.abs(W[:, 0]), x, z) - W[:, 2]) * smoothstep(0.06, -0.06, W[:, 1]); q = np.maximum(q, smoothstep(-0.3, -0.42, W[:, 2])); V, F = outward(H.put((W * (1 - sink * q)[:, None], F)))
    m.tint(k, name, (V, F), tone(V), bone, surface=surface)


def gaze(iris, white="#F8F6F4", lash="#2A2430", pupil="#2A1A18", size=(0.62, 0.86), at=(0.0, -0.02), outline=None, low=None, glint=0.24, slit=None, lid=0.26):
    """An eye's colours: iris a ramp from its foot to its top, a dark lash over it, one bold glint, no fine rings."""
    from sculptkit import polygon
    edge = polygon(outline) if outline else (lambda t: 1.0)
    def look(u, v):
        C = flat(white, len(u)); e = np.hypot((u - at[0]) / size[0], (v - at[1]) / size[1]); q = e < 1
        C[q] = ramp(np.clip((v[q] - at[1] + size[1]) / (2 * size[1]), 0, 1), iris)
        if pupil:
            p = slit or (0.42, 0.42); C[np.hypot((u - at[0]) / (size[0] * p[0]), (v - at[1]) / (size[1] * p[1])) < 1] = srgb(pupil)
        if glint:
            C[np.hypot((u - at[0] + 0.24) / glint, (v - at[1] - 0.34) / (glint * 1.15)) < 1] = (1, 1, 1)
        r = np.hypot(u, v) / np.array([edge(t) for t in np.arctan2(v, u)]); C[(r > 1 - lid) & (v > -0.1 - 0.2 * np.abs(u))] = srgb(lash)
        if low:
            C[(r > 0.86) & (v <= -0.1 - 0.2 * np.abs(u))] = srgb(low)
        return C
    return look


def soft(pts, n=36):
    """An eye's outline with its corners rounded: a closed curve through pts."""
    P = np.array(pts, float); Q = np.vstack([P[-2:], P, P[:3]]); t = np.arange(len(Q)) - 2.0; q = np.linspace(0, len(P), n, endpoint=False); S = spline([(a, b, 0) for a, b in Q], per=12); s = np.linspace(-2, len(P) + 2, len(S))
    return [(float(np.interp(x, s, S[:, 0])), float(np.interp(x, s, S[:, 1]))) for x in q]


ALMOND = soft([(-1.0, -0.22), (-0.6, 0.5), (-0.05, 0.86), (0.5, 0.84), (1.12, 0.5), (0.92, -0.05), (0.45, -0.68), (-0.1, -0.86), (-0.68, -0.7)])


def body(k, at, name, rows, colour, bone="body", sq=2.0, surface="skin", per=6, seg=30, fuse=True):
    """A trunk by its outline on the picture: rows of (px of its middle, py, depth, half its breadth, how deep to the front, to the back)."""
    R = [(at(x, y, t), w * at.U, f * at.U, b * at.U) for x, y, t, w, f, b in rows]
    k.add(name, m.loft([(p, w, b, f) for p, w, f, b in R], TOWARD, per=per, seg=seg, sq=sq, side=RIGHT), colour, bone, fuse=fuse, surface=surface)


def stream(k, at, name, pts, wide, deep, tone, bone="body", share=None, flutes=9, amp=0.2, twist=1.6, n=34, seg=36, surface="cloth", full=0.3, face=TOWARD, glow=None, seed=0.0, points=None):
    """Something that flows, along places of the picture: broad across it by wide, deep into it by deep (pixels, along its length),
    its sides laid in folds that deepen over the first of it. tone(t along it, how deep in a fold, the angle round it) gives its
    colours. ielele.py's sweep in any picture's measures, with a share of the bones. Returns its line."""
    P = spline(at.line(pts) if points is None else points, n=n); s = np.linspace(0, 1, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    X = np.cross(T, np.asarray(face, float)); X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-6)
    for i in range(1, n):
        if X[i] @ X[i - 1] < 0:
            X[i] = -X[i]
    D = np.cross(X, T); w, d = (np.interp(s, np.linspace(0, 1, len(r)), r) * at.U for r in (wide, deep)); th = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    ph = flutes * th[None] / 2 + twist * s[:, None] * 2 + 0.5 * np.sin(2 * th[None] + 3 * s[:, None] + seed) + seed; groove = (1 - np.abs(np.sin(ph))) ** 1.7
    a = amp * smoothstep(0.0, full, s)[:, None] * (0.75 + 0.25 * np.sin(3 * th[None] + 1 + seed)); r = 1 - a * groove
    V = P[:, None] + X[:, None] * (np.cos(th)[None] * r * w[:, None])[..., None] + D[:, None] * (np.sin(th)[None] * r * d[:, None])[..., None]
    V = np.vstack([V.reshape(-1, 3), P[0] - T[0] * w[0] * 0.4, P[-1] + T[-1] * w[-1]])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    t = np.concatenate([np.repeat(s, seg), [0, 1]]); gr = np.concatenate([(groove * np.minimum(1, a / max(amp, 1e-6) + 0.15)).ravel(), [0, 0]]); ang = np.concatenate([np.tile(th, n), [0, 0]])
    m.tint(k, name, outward((V, F)), tone(t, gr, ang), bone, share=share, surface=surface, **({"glow": glow} if glow else {})); return P


def petal(k, at, name, pts, face, width, tone, bone="body", share=None, prof=((0, 0.3), (0.35, 0.95), (0.6, 1.0), (0.85, 0.6), (1, 0.05)), cup=0.25, edge=None, na=13, nb=7, thick=4.0, lining="#808080", step=(3, 3), surface="leaf", points=None, wave=0.0, under=0.0):
    """A petal, a leaf or a husk: along places of the picture, its flat side toward face, width half its breadth in pixels by
    prof along it, its edges raised toward face by cup, cut by edge(a, side) in shares. tone(a along, b across -1..1) its colours."""
    P0 = spline(at.line(pts) if points is None else points, n=na); T = np.gradient(P0, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = np.asarray(face, float); f = np.tile(f, (na, 1)) if f.ndim == 1 else f
    W = np.cross(T, f); W /= np.maximum(np.linalg.norm(W, axis=1, keepdims=True), 1e-6); Z = np.cross(W, T); a, b = np.linspace(0, 1, na), np.linspace(-1, 1, nb); A, B = np.meshgrid(a, b, indexing="ij")
    w = u_.fn(list(prof))(a)[:, None] * width * at.U * np.ones_like(B)
    if edge is not None:
        w = w * edge(A, B)
    P = P0[:, None] + W[:, None] * (w * B)[..., None] + Z[:, None] * (cup * w * B * B + wave * w * np.sin(A * 9) * np.abs(B))[..., None]
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    if (N * Z[:, None]).sum() < 0:
        P, N, A, B = P[:, ::-1], -N[:, ::-1], A[:, ::-1], B[:, ::-1]
    N = N * (1 - 0.92 * smoothstep(0.86, 1.0, A if A[-1, 0] > A[0, 0] else 1 - A))[..., None]                 # it thins to nothing at its point
    C = tone(A.ravel(), B.ravel()).reshape(P.shape); c = u_.Cloth(P, N, C, at.U); c.sink = 1.6; L = srgb(lining)
    def back(V, K):                                                                                    # its other side takes a share, under, of the same markings
        i = np.where(np.abs(K - L).sum(1) < 1e-6)[0]; j = ((V[i][:, None] - P.reshape(-1, 3)[None]) ** 2).sum(2).argmin(1); K = K.copy(); K[i] = K[i] * (1 - under) + C.reshape(-1, 3)[j] * under; return K
    return c.lay(k, name, bone, share, thick=thick, lining=lining, step=(1, step[1]), surface=surface, mark=back if under else None)


def arm(k, at, name, pts, radii, colour, bone, share=None, fw=None, side=None, size=52, curls=((28, 30, 20),) * 4, thumb=(0.4, 0.4), splay=0.14, fat=1.0, voxel=0.0039, surface="skin", nail=0.0):
    """An arm as a skin of its own, from inside the shoulder to the wrist, and its hand: fw the way it points (by default as the
    forearm does), side toward its thumb, size in pixels."""
    L = at.line(pts); W = np.array(L[-1]); fw = W - np.array(L[-2]) if fw is None else np.asarray(fw, float)
    H, nails = u_.hand(W, fw, side if side is not None else UP, size * at.U, curls, thumb=thumb, splay=max(splay, 0.22), fat=fat * 0.95, nail=nail)          # slender fingers, apart from one another
    return u_.skin_piece(k, name, [tube(L, np.array(radii) * at.U, seg=14, per=5)] + H, colour if callable(colour) else (lambda P: flat(colour, len(P))), bone, voxel, share=share, surface=surface)


def drawn(k, tree, at, name, pts, r, colour, bone="body", share=None, lift=0.0008, back=False, glow=None, surface="metal", seg=6, per=6, far=420):
    """A line laid on the skin where the camera sees it: places (px, py) of the picture, cast on it; back: as the back camera
    sees it. r: its half breadth in pixels, a number or points along it."""
    Q = spline([(x, y, 0) for x, y in pts], per=per)[:, :2]; P = []
    for x, y in Q:
        o = at(x, y, -far if back else far); d = TOWARD if back else -TOWARD; p = u_.cast(tree, o, d)
        if p is not None and (not P or np.linalg.norm(p - P[-1]) < 60 * at.U):
            P.append(p - d * lift)
    if len(P) < 3:
        print("UR: a line missed", name); return None
    u_.cord_of(k, name, np.array(P), (r if np.isscalar(r) else np.array(r)) * at.U, colour, bone, share=share, glow=glow, surface=surface, seg=seg, ends=0.3); return P


def shut_eyes(k, H, place, normal, half, ink, lit, brow=None, browink=None, line=0.0165, lashes=((0.1, -0.48), (0.62, -0.32), (1.12, 0.08)), deep=1.0):
    """Eyes that are closed: a line that curves down under the lid, with lashes; in anger two slits of light. brow: the brow's
    points in the calm states."""
    P, F, _ = k.surfaces[k.name]; tree = m.tree_of((P, F)); r = line * H.s; h = np.array(half) * H.s; d = deep
    LINES = {"Open": [(-1.05, 0.12), (-0.5, -0.36 * d), (0.1, -0.5 * d), (0.7, -0.28 * d), (1.2, 0.16)], "Shut": [(-1.0, -0.1), (-0.5, -0.42 * d), (0.1, -0.5 * d), (0.7, -0.34 * d), (1.1, -0.06)], "Smile": [(-1.0, -0.4), (-0.5, 0.15), (0.1, 0.3), (0.6, 0.12), (1.1, -0.36)]}
    def lay(state):
        if state == "Fierce":
            for s in (1, -1):
                n = H.way(normal[0] * s, *normal[1:]); c = m.steady(k, H.at(place[0] * s, *place[1:]), n, (0, 0, 1), reach=0.0024)
                o = u_.polygon([(q * s, v) for q, v in ([(-1.0, -0.35), (-0.3, 0.1), (0.5, 0.42), (1.2, 0.62), (0.8, -0.1), (0.1, -0.55), (-0.6, -0.6)][::s])])
                k.decal(c, n, h * (1.12, 1.3), ink, eps=0.003, rings=8, segs=60, outline=o); k.decal(c, n, h * 0.86, lit, eps=0.0046, rings=10, segs=60, outline=o)
            u_.mark(k, "lash", H, tree, place, normal, h, [(-1.2, -0.2), (-0.3, 0.32), (0.6, 0.68), (1.4, 0.9)], r, ink, lift=0.005)
        elif state == "Squeeze":
            u_.mark(k, "lash", H, tree, place, normal, h, [(1.1, 0.6), (0.2, 0.15), (-0.9, -0.15)], r, ink); u_.mark(k, "lash_", H, tree, place, normal, h, [(-0.9, -0.15), (0.2, -0.34), (1.1, -0.7)], r, ink)
        else:
            u_.mark(k, "lash", H, tree, place, normal, h, LINES[state], r, ink)
            if state != "Smile":
                for i, (a, b) in enumerate(lashes):
                    u_.mark(k, f"hair{i}", H, tree, place, normal, h, [(a, b), (a + 0.14, b - 0.26), (a + 0.32, b - 0.42)], r * 0.7, ink)
        if brow:
            u_.mark(k, "brow", H, tree, place, normal, h, brow if state != "Fierce" else [(-1.1, 1.0), (0.1, 1.5), (1.1, 1.8)], r * 1.05, browink)
    k.eye_states(lay)


def smile(k, H, tree, name, pts, r, colour, **kw):
    u_.stroke(k, name, H, tree, pts, r * H.s, colour, **kw)


def chain(k, at, name, pts, link, r, colour, bone, share=None, points=None, surface="metal"):
    """A chain: links one through another along places of the picture."""
    P = spline(at.line(pts) if points is None else points, n=121); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = link * at.U; n = max(2, int(round(s[-1] / (L * 0.72)))); S = []
    for i in range(n):
        q = (i + 0.5) / n * s[-1]; c = np.array([np.interp(q, s, P[:, j]) for j in range(3)]); d = unit(*(np.array([np.interp(min(q + L * 0.4, s[-1]), s, P[:, j]) for j in range(3)]) - np.array([np.interp(max(q - L * 0.4, 0), s, P[:, j]) for j in range(3)])))
        a = np.cross(d, TOWARD); a = unit(*a) if np.linalg.norm(a) > 1e-3 else RIGHT; w = a if i % 2 else unit(*np.cross(d, a)); w = unit(*(w + np.cross(d, w) * 0.35))
        th = np.linspace(0, 2 * math.pi, 14, endpoint=False); C = [c + d * math.cos(t) * L * 0.5 + w * math.sin(t) * L * 0.27 for t in th]
        from sculptkit import loop
        S.append(outward(loop(C, r * at.U, seg=6, per=1)))
    V, F = m.join(S); m.tint(k, name, (V, F), flat(colour, len(V)), bone, share=share, surface=surface)


def part(*w):
    """A share of the bones that is the same all over a piece: part("armL", 0.6) is six tenths the arm's, the rest the body's."""
    b, q = w; return lambda P: {b: np.full(len(P), q), "body": np.full(len(P), 1 - q)}


def reach(at, bone, y0, y1, x0=None, x1=None, other="body", most=1.0):
    """A share that goes from other to bone between two heights (or, given x0 and x1, two places across) of the picture."""
    def f(P):
        px, py, _ = at.back(P); w = most * (smoothstep(y0, y1, py) if x0 is None else smoothstep(x0, x1, px)); return {bone: w, other: 1 - w}
    return f


# ==== Valvoara =====================================================================================================================
PALE, PALELT, PALEDK, SHADE = "#CBDDE5", "#E9F2F5", "#9FB6C6", "#8794AC"
GOLD, GOLDLT, GOLDDK, COPPER, BROWN = "#D9A23A", "#FBDF86", "#9C6628", "#B8733A", "#6E4526"
IRON, RUST, INK = "#5E5450", "#8A5638", "#3A3040"
AT = Place(488, 300, 0.00118, 0.895)


def add_gown(k, at):
    """Her body and the gown that is one with it, drawn away to the picture's right; its wisps, fused, and their points whole."""
    body(k, at, "trunk", ((490, 318, -2, 22, 20, 22), (489, 338, -2, 52, 24, 26), (486, 372, 0, 49, 34, 31), (482, 410, 0, 42, 31, 29), (478, 446, 0, 36, 27, 26), (478, 484, 0, 44, 33, 33), (482, 530, 0, 60, 45, 46), (490, 590, -4, 74, 56, 60), (506, 650, -10, 84, 62, 72), (536, 710, -18, 88, 62, 78)), PALE)
    W = [([(508, 690, -14), (570, 745, -22), (650, 800, -34), (704, 860, -40), (724, 920, -40), (778, 950, -36), (850, 946, -30), (912, 962, -26)], (74, 78, 62, 45, 35, 27, 15, 2)),          # the train
         ([(440, 540, 24), (416, 630, 48), (412, 700, 56), (428, 748, 56), (446, 796, 52)], (30, 26, 19, 12, 2)), ([(462, 620, 44), (478, 720, 68), (520, 790, 76), (574, 822, 72), (604, 866, 66)], (40, 36, 27, 16, 2)),
         ([(530, 560, -10), (580, 612, -16), (630, 628, -18), (680, 616, -18)], (30, 21, 11, 1.5)), ([(546, 600, -24), (610, 652, -36), (690, 660, -44), (740, 676, -48), (790, 713, -48)], (36, 28, 19, 11, 1.5)),
         ([(560, 660, 6), (640, 700, 4), (716, 722, 0), (756, 760, -2), (782, 820, -4), (826, 822, -6)], (40, 32, 23, 15, 10, 1.5)), ([(590, 740, 26), (630, 800, 30), (642, 860, 28), (650, 906, 26), (672, 939, 24)], (34, 25, 16, 10, 1.5)),
         ([(500, 640, -50), (520, 730, -66), (560, 800, -72), (590, 866, -70)], (40, 32, 18, 1.5)), ([(470, 590, -36), (452, 690, -50), (470, 760, -54), (500, 800, -52)], (34, 27, 15, 1.5))]
    U = at.U
    for i, (L, r) in enumerate(W):
        V, s, b = m.tress(at.line(L), np.array(r) * U, TOWARD, 0.74, seg=16, per=6); k.add(f"wisp{i}", (V[0], V[1]), PALE, "body", surface="skin")
        half = len(L) * 0.35 / len(L); V, s, b = m.tress(spline(at.line(L), n=30)[int(30 * half):], np.interp(np.linspace(half, 1, 7), np.linspace(0, 1, len(r)), r) * U * 0.97, TOWARD, 0.74, seg=12, per=2)
        m.tint(k, f"wisptip{i}", V, gown_tone(at, V[0]), "body", surface="skin")


def gown_tone(at, P):
    px, py, t = at.back(P); C = flat(PALE, len(P)); C = mix(C, PALELT, smoothstep(0.35, 1.0, np.sin((px - py * 0.42) * 0.075)) * smoothstep(470, 620, py) * 0.8); C = mix(C, PALEDK, smoothstep(0.45, 1.0, np.sin((px - py * 0.42) * 0.075 + 2.7)) * smoothstep(520, 660, py) * 0.7)
    far = smoothstep(640, 900, px * 0.7 + py * 0.5 - 60)                                                                                # where the train goes to ore dust
    g = np.sin(px * 0.31 + 2 * np.sin(py * 0.13)) * np.sin(py * 0.36 + 1.6 * np.sin(px * 0.17)); C = mix(C, PALEDK, far * 0.5); C = mix(C, GOLD, smoothstep(0.75 - 0.75 * far, 0.95 - 0.7 * far, g) * smoothstep(0.02, 0.4, far)); return mix(C, GOLDLT, smoothstep(0.72, 0.95, g) * far)


VEINS = [([(502, 292), (500, 318), (486, 332), (476, 344)], 3.6), ([(500, 318), (512, 326)], 2.6), ([(514, 336), (496, 352), (478, 360), (472, 376)], 3.6), ([(508, 366), (496, 392), (480, 408), (476, 428)], 3.8), ([(452, 392), (446, 416), (446, 436)], 2.8),
         ([(436, 480), (436, 516), (446, 552), (468, 590), (487, 606)], 5.2), ([(500, 482), (506, 520), (498, 560), (487, 606), (492, 648), (516, 690), (548, 742)], 5.6), ([(506, 512), (530, 556), (552, 598), (556, 640), (580, 690), (630, 752)], 4.8), ([(530, 556), (566, 590), (604, 622)], 3.8), ([(446, 552), (462, 610), (482, 664), (520, 716)], 3.8)]
BACKS = [([(500, 420), (490, 480), (506, 540), (488, 600), (500, 660), (540, 720)], 5.4), ([(506, 540), (540, 590), (560, 650), (610, 710)], 4.6)]


def neckline(k, tree, at, name, pts, r, colour, back=False):
    """The hem of a bodice laid round her under the collarbones."""
    drawn(k, tree, at, name, pts, r, colour, back=back)


def add_veil(k, at):
    D = Drape(at, [(176, 414, 560, 0, 62, 66), (240, 408, 572, -4, 64, 72), (320, 396, 596, -14, 62, 80), (400, 380, 634, -26, 58, 92), (480, 372, 690, -38, 56, 104), (548, 384, 744, -46, 54, 112), (600, 410, 800, -52, 52, 118), (625, 424, 830, -54, 50, 120)])
    a, b = [(176, 17), (300, 13), (400, 12), (480, 14), (560, 16), (625, 24)], [(176, 297), (260, 290), (340, 279), (440, 278), (625, 279)]
    n = 13; f0, f1 = u_.fan(17, 297, n, 4), u_.fan(20, 279, n, 9, wob=0.45); L = [[(176, p), (360, p * 0.5 + q * 0.5 + 3), (620, q)] for p, q in zip(f0, f1)]
    hem = [(12, 556), (40, 574), (64, 580), (84, 602), (97, 614), (120, 596), (150, 590), (180, 572), (215, 566), (250, 548), (280, 546)]
    def tone(T, Y, s):
        g = np.sin(T * 0.19 + 2.1 * np.sin(Y * 0.055)) * np.sin(Y * 0.085 + 2.4 * np.sin(T * 0.07 + 1)) + 0.45 * np.sin(T * 0.47 + Y * 0.21) * np.sin(Y * 0.26 - T * 0.12)
        z = np.sin(T * 0.62 + 1.7 * np.sin(Y * 0.03)) * np.sin(Y * 0.043 + T * 0.05); C = flat(GOLD, len(T)); C = mix(C, GOLDLT, np.maximum(smoothstep(0.3, 0.9, g) * 0.55, smoothstep(0.35, 0.8, z) * 0.9) * (1 - s)); C = mix(C, COPPER, smoothstep(-0.2, -0.75, g + 0.4 * z) * 0.75); return mix(C, BROWN, s * 0.95)
    share = lambda P: (lambda w: {"head": 1 - w, "veil": w * 0.75, "body": w * 0.25})(smoothstep(200, 420, at.back(P)[1]))
    C = D.cloth((a, b), 180, lambda T: u_.around(hem)(T) + 5 * np.sin(np.radians(T * 9)), relief=u_.pleats(L, [(176, 3), (330, 9), (500, 15), (620, 20)], ref=17), tone=tone, nu=150, nv=52).lay(k, "veil", bone="veil", share=share, thick=4.5, lining="#8A5B34", step=(1, 8), surface="metal")
    for i, u in enumerate((0.0, 1.0)):
        C.seam(k, f"veiledge{i}", [(u, v) for v in np.linspace(0.02, 1, 14)], 3.4, GOLDLT, "veil", share=share, n=60, lift=0)


def add_crown(k, H, at):
    """Beaten gold: a band that rises to a great point over her brow, two lesser ones at the temples and low ones behind."""
    D = Drape(at, [(120, 420, 556, 2, 62, 62), (170, 414, 562, 2, 67, 69), (215, 414, 562, 2, 65, 67)])
    pk = lambda T, c, w: np.clip(1 - np.abs((T - c + 180) % 360 - 180) / w, 0, 1); lean = lambda T: 7 * np.cos(np.radians(T + 31)) - 9
    top = lambda T: 178 + lean(T) - 47 * pk(T, -31, 24) ** 1.3 - 30 * pk(T, 26, 17) ** 1.4 - 30 * pk(T, -88, 17) ** 1.4 - 20 * pk(T, 90, 20) ** 1.4 - 20 * pk(T, -150, 20) ** 1.4 - 16 * pk(T, 150, 22) ** 1.4
    low = lambda T: 194 + lean(T) + 13 * pk(T, -31, 22) ** 1.6 + 4 * pk(T, 26, 20) + 4 * pk(T, -88, 20)
    rel = lambda T, Y: (3.5 * pk(T, -31, 14) + 2.5 * np.sin(np.radians(T * 7)) ** 2, smoothstep(0.75, 1, np.abs(np.sin(np.radians(T * 3.5 + 20)))) * 0.6)
    tone = lambda T, Y, s: mix(mix(flat(GOLD, len(T)), GOLDLT, smoothstep(0.1, 0.8, np.sin(T * 0.23 + 2 * np.sin(Y * 0.2)))), GOLDDK, s)
    C = D.cloth((-180, 180), top, low, relief=rel, tone=tone, nu=108, nv=9, closed=True, lift=2).lay(k, "crown", "head", thick=6, lining=GOLDDK, step=(3, 2), surface="metal")
    for i, v in enumerate((0.0, 1.0)):
        C.seam(k, f"crownrim{i}", [(q, v) for q in np.linspace(0, 1, 109)], 3.2, GOLDDK if i else GOLDLT, "head", n=216, lift=0.5, seg=5)


def add_flame(k, H, at):
    """White flame for hair, out of the crown."""
    U = at.U
    F = [([(484, 176, 0), (486, 128, 4), (526, 100, 6), (548, 74, 6), (530, 52, 6), (560, 32, 6)], (58, 54, 33, 20, 12, 1)), ([(446, 172, 16), (434, 138, 20), (458, 110, 20), (480, 90, 18), (474, 66, 16)], (30, 32, 21, 11, 1)), ([(530, 180, -8), (556, 152, -10), (560, 122, -10), (584, 96, -10)], (34, 30, 17, 1)),
         ([(470, 164, -26), (476, 120, -32), (506, 96, -34), (510, 62, -32)], (40, 34, 19, 1)), ([(500, 172, 14), (500, 130, 24), (524, 108, 26), (520, 78, 24)], (36, 33, 18, 1)), ([(460, 176, 18), (456, 142, 26), (478, 120, 26), (470, 94, 24)], (28, 25, 14, 1)), ([(536, 184, 24), (576, 172, 24), (590, 138, 18)], (22, 17, 1)), ([(500, 176, -44), (520, 134, -50), (548, 116, -46), (556, 88, -42)], (38, 30, 16, 1))]
    for i, (L, r) in enumerate(F):
        V, s, b = m.tress(at.line(L), np.array(r) * U, TOWARD, 0.8, seg=14, per=6); C = ramp(s, [(0, PALEDK), (0.3, PALE), (1, "#F2F8FA")]); m.tint(k, f"flame{i}", V, mix(C, PALEDK, smoothstep(0.55, 1, np.sin(b * 3 + s * 7)) * 0.4), "head", surface="skin")


def add_lamp(k, at, hold):
    U = at.U; o = np.array(at(298, 640, 84)); S = 1.12
    p = lambda x, y, t=0.0: o + (RIGHT * x - UP * y + TOWARD * t) * U * S
    def turn(name, prof, colour, **kw):
        V, F = lathe(o, UP, [(r * U * S, -y * U * S) for r, y in prof][::-1], seg=22); V, F = outward((V, F)); m.tint(k, name, (V, F), flat(colour, len(V)) if isinstance(colour, str) else colour(V), "armL", share=hold, **kw)
    rust = lambda V: mix(flat(IRON, len(V)), RUST, smoothstep(0.1, 0.8, np.sin(V[:, 0] * 190 + 2 * np.sin(V[:, 2] * 210)) * np.sin(V[:, 2] * 260 + V[:, 1] * 150)) * 0.8)
    turn("lampbase", [(0, 96), (39, 96), (41, 90), (39, 76), (33, 66), (22, 58), (18, 48), (0, 48)], rust, surface="metal"); turn("lampcap", [(0, -28), (22, -28), (24, -36), (19, -44), (19, -66), (22, -70), (14, -82), (7, -88), (0, -88)], rust, surface="metal")
    turn("lampglass", [(0, 50), (17, 50), (24, 36), (26, 18), (22, -4), (17, -28), (0, -28)], "#FFB04A", glow="#FFB04A")
    for i, (w, h, c, t) in enumerate(((13, 60, "#F4622A", 24), (8, 40, "#FFE37A", 28))):
        V, s, b = m.tress([p(0, 42, t), p(-7, 20, t + 3), p(5, 0, t + 1), p(-2, -h * 0.45, t - 3)], np.array([w * 0.7, w, w * 0.6, 0.5]) * U * S, TOWARD, 0.35, seg=8, per=4); m.tint(k, f"lampflame{i}", V, flat(c, len(V[0])), "armL", share=hold, glow=c)
    for g in (1, -1):                                                                                                      # the two pipes of its frame, the wires over the glass
        u_.cord_of(k, f"pipe{g}", spline([p(g * 17, -52), p(g * 36, -54), p(g * 43, -40), p(g * 47, 30), p(g * 48, 62), p(g * 34, 80)], n=22), 5.6 * U, IRON, "armL", share=hold, surface="metal", seg=7)
        u_.cord_of(k, f"wire{g}", spline([p(g * 24, -10, 16), p(0, 16, 32), p(-g * 24, 44, 16)], n=11), 2.4 * U, IRON, "armL", share=hold, surface="metal", seg=5)
    k.add("lampring", outward(torus(p(0, -96), TOWARD, 11 * U * S, 3.4 * U, seg=18, rseg=6)), IRON, "armL", fuse=False, surface="metal"); k.parts[-1]["share"] = hold; k.parts[-1]["tint"] = flat(IRON, len(k.parts[-1]["V"]))


def add_arms(k, at):
    tone = lambda P: mix(flat(PALE, len(P)), PALELT, smoothstep(0.0, 1.0, np.sin(at.back(P)[0] * 0.05)) * 0.4)
    # the hand held out with the lamp's chain between finger and thumb, and the one that takes up its slack
    L = [(462, 346, 2), (440, 384, 10), (424, 418, 26), (380, 414, 58), (330, 398, 82)]
    arm(k, at, "armskinL", L, (19, 17, 14.5, 12.5, 10), tone, "armL", fw=-RIGHT * 0.9 - UP * 0.5 + TOWARD * 0.2, side=TOWARD * 0.85 + UP * 0.35, size=76, curls=((30, 40, 22), (14, 20, 14), (4, 12, 10), (-10, 8, 8)), thumb=(0.1, 0.8))
    R = [(522, 346, 6), (540, 384, 10), (556, 430, 22), (520, 444, 52), (490, 446, 70)]
    arm(k, at, "armskinR", R, (19, 17, 14.5, 12.5, 10), tone, "armR", fw=-RIGHT * 0.55 - UP * 0.9 + TOWARD * 0.12, side=-RIGHT * 0.8 + UP * 0.45 + TOWARD * 0.4, size=74, curls=((28, 38, 22), (14, 22, 14), (4, 14, 10), (-6, 10, 8)), thumb=(0.1, 0.8))
    for n, L, b in (("L", ((424, 418, 26), (404, 440, 24), (384, 446, 22)), "armL"), ("R", ((552, 430, 20), (574, 442, 16), (588, 456, 12)), "armR")):                                    # the wisp that trails from each elbow
        V, s, q = m.tress(at.line(L), np.array([13, 8, 1]) * at.U, None, 1.0, seg=9, per=4); m.tint(k, f"elbow{n}", V, flat(PALE, len(V[0])), b, surface="skin")
    for i, (n, P0) in enumerate((("armL", ((436, 386), (416, 410), (384, 410), (356, 402))), ("armR", ((545, 396), (550, 424), (530, 438), (506, 442))))):
        tree = m.tree_of((k.parts[[p["name"] for p in k.parts].index("armskin" + n[-1])]["V"], k.parts[[p["name"] for p in k.parts].index("armskin" + n[-1])]["F"])); drawn(k, tree, at, f"armvein{i}", P0, 3.2, GOLD, n)
    hold = part("armL", 0.62); top = (296, 420, 96)
    add_lamp(k, at, hold); chain(k, at, "chain", [top, (299, 480, 92), (298, 528, 86)], 21, 3.4, "#6B4A3A", "armL", share=hold)
    slack = lambda P: (lambda q: {"armL": 0.62 * (1 - q), "armR": 0.62 * q, "body": np.full(len(P), 0.38)})(smoothstep(320, 460, at.back(P)[0]))
    chain(k, at, "slack", [top, (318, 456, 100), (348, 506, 104), (396, 534, 104), (436, 520, 98), (462, 482, 90)], 21, 3.4, "#6B4A3A", "armL", share=slack)


EYE, EYEN, EYEH = (0.215, -0.43, -0.03), (0.42, -1, 0.02), (0.158, 0.128)


def valvoara(src, out):
    k = Kit(src, coat="skin"); at = AT
    H = m.Head(at(483, 214, 4), 4, 3, 121 * at.U); visage(k, H, PALE)
    k.add("neck", tube(at.line([(489, 262, -4), (490, 300, -5), (490, 336, -3)]), np.array([23, 19, 25]) * at.U, seg=16, per=5), PALE, "head", surface="skin")
    add_gown(k, at)
    tree = m.tree_of(k._fuse(0.0062, 3))
    for i, (L, r) in enumerate(VEINS):
        drawn(k, tree, at, f"vein{i}", L, [r, r, r * 0.8, r * 0.4], GOLD, "head" if i < 2 else "body")
    for i, (L, r) in enumerate(BACKS):
        drawn(k, tree, at, f"backvein{i}", L, [r, r, r * 0.8, r * 0.4], GOLD, back=True)
    neckline(k, tree, at, "neckline", [(438, 352), (456, 362), (474, 372), (494, 366), (516, 354), (538, 346)], 4.2, GOLD); neckline(k, tree, at, "neckback", [(438, 350), (490, 372), (540, 350)], 4.2, GOLD, back=True)
    smile(k, H, tree, "mouth", [(-0.085, -0.335), (0, -0.35), (0.085, -0.335)], 0.017, INK)
    rs = np.random.RandomState(4)                                                                                                    # nuggets caught in the train
    for i, (x, y, r) in enumerate(((676, 760, 11), (640, 796, 7), (712, 822, 9), (742, 868, 7), (700, 876, 10), (736, 928, 9), (790, 944, 7), (846, 940, 6))):
        p = u_.cast(tree, at(x, y, 420), -TOWARD)
        if p is not None:
            k.add(f"nugget{i}", outward(ell(p, np.array([r, r * 0.8, r * 0.7]) * at.U, rot=(0, rs.uniform(-60, 60), 0), sub=1)), GOLDLT if i % 2 else GOLD, "body", fuse=False, surface="metal")
    add_veil(k, at); add_crown(k, H, at); add_flame(k, H, at); add_arms(k, at)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; f = (np.linalg.norm(q * (1, 1, 0.9), axis=1) < 0.72) * 1.0; C = gown_tone(at, P); px, py, _ = at.back(P); C = mix(C, mix(flat("#7F9DBC", len(P)), "#B9CDDE", smoothstep(-0.2, 1.0, np.sin(px * 0.3 + py * 0.03 + 1.2))), smoothstep(-3, 3, py - 352 - 18 * np.exp(-((px - 476) / 26) ** 2)) * smoothstep(640, 470, py) * 0.95); C = mix(C, PALELT, f * smoothstep(-0.2, -0.45, q[:, 1]) * 0.55); C = mix(C, PALEDK, f * smoothstep(-0.44, -0.58, q[:, 2]) * 0.7)
        for s in (1, -1):
            C = mix(C, SHADE, f * smoothstep(1.0, 0.45, np.linalg.norm((q - (0.225 * s, -0.42, 0.0)) / (0.24, 0.4, 0.2), axis=1)) * 0.75)
        return C
    u_.build(k, skin, voxel=0.0062, smooth=3, band=0.008, wband=0.028)
    look = gaze([(0, "#FFF3B0"), (0.45, "#F6C23E"), (1, "#C98A1E")], white="#E2A82E", lash=INK, pupil="#FFF6CC", size=(0.82, 0.9), glint=0.0, low="#6E4526", slit=(0.4, 0.42), outline=ALMOND)
    H.eyes(k, EYE, EYEN, np.array(EYEH) * H.s, look, srgb("#A9B8C8"), srgb(INK), line=0.19, lift=0.0036, rings=22, segs=64, outline=ALMOND)
    k.export(out)


if __name__ == "__main__":
    valvoara(*args())
