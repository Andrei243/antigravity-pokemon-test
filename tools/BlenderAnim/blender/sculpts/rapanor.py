# Rapanor, the shell prier (Carpathia No. 10161, Water / Rock), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rapanor.py -- <the export's Rapanor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10161-Rapanor.jpg, read mirrored: it faces right) and its brief
# (CP-dex-3b-river-and-caves-more, "161. Rapanor: a predatory sea snail"): Rapanel grown old and strong. The same whelk's
# shell, worn, crusted with chalk and grown with barnacles, its lip over the head like the peak of a cap; under it a warty
# blue-grey body with a mouth as wide as a frog's, thrown open, bright orange with a dark throat and a tongue; two thick
# arms that prise a black mussel apart; and tired eyes on bent stalks, looking down at their prey.
#
# The shell and its flames are rapanel.py's (whelk), the foot, the eyes and the frame melcut.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, smoothstep, unit, spline, outward, sibling, args

r_ = sibling("rapanel"); s_ = r_.s_
u_, m, mix, flat, noise = s_.u_, s_.m, s_.mix, s_.flat, s_.noise
TOWARD, RIGHT, UP, Place, brush = s_.TOWARD, s_.RIGHT, s_.UP, s_.Place, s_.brush

WORN, WORNLT, WORNDK, SEAM, FLAME = "#D3C3A0", "#E4D8BC", "#A68E70", "#6E523C", "#6A4930"
CHALK, CHALKDK, BARN, BARNDK, BARNIN = "#EDEAE0", "#C9C2B2", "#D9CCB0", "#A08F74", "#7D6E5A"
BLUE, BLUELT, BLUEDK, BLUEDP, HEM, INK = "#75919A", "#93ACB2", "#5B747E", "#465C66", "#A3B9BF", "#17121A"
ORANGE, ORANGELT, ORANGEDK, GULLET, DARK = "#F06A28", "#FF9A56", "#C2421A", "#7E1E0A", "#2E0906"
MUSSEL, MUSSELLT, MUSSELDK, PEARL = "#474A66", "#6E7396", "#2B2C40", "#9DA3C4"
AT = Place(462, 865, 0.00112)
U = AT.U
HELD = lambda x, y, t: AT(x, y - 16, t - 52)                                          # the hands and what they hold, let down a little nearer the chest than drawn
CRUST, GRIT = noise(21, 0.5, 0.19), noise(24, 0.16, 0.07)
HOLD = lambda P: {"head": np.full(len(P), 0.45), "body": np.full(len(P), 0.55)}


# ---- the mouth: a bowl let into the front of the head ----------------------------------------------------------------------------
class Maw:
    """An open mouth facing f from its middle c, a and b its half breadth and half height, deep into the head."""

    def __init__(self, c, f, a, b, deep):
        self.c, self.f, self.a, self.b, self.deep = np.asarray(c, float), unit(*f), a, b, deep; self.x = unit(*np.cross(UP, self.f)); self.y = np.cross(self.f, self.x)

    def lip(self, th):
        """How far out the edge is, round from its right hand: broad above, drawn in below."""
        return 1 + 0.10 * np.sin(th) * np.cos(th) ** 2 - 0.05 * np.cos(2 * th)

    def wide(self, y):
        """Broader above than below."""
        return 1 + 0.14 * np.clip(y, -1, 1)

    def floor(self, r):
        return -self.deep * np.clip(1 - r ** 2.6, 0, 1) ** 0.62

    def at(self, r, th, z=0.0):
        r, th = np.broadcast_arrays(np.asarray(r, float), np.asarray(th, float)); g = r * self.lip(th); return self.c + (g * np.cos(th) * self.wide(g * np.sin(th)) * self.a)[..., None] * self.x + (g * np.sin(th) * self.b)[..., None] * self.y + (self.floor(r) + z)[..., None] * self.f

    def sink(self, P, gap):
        """Skin before the bowl pushed back behind it."""
        q = P - self.c; y, z = q @ self.y / self.b, q @ self.f; x = q @ self.x / self.a / self.wide(y); th = np.arctan2(y, x); r = np.hypot(x, y) / self.lip(th); t = self.floor(np.minimum(r, 1)) - gap; t = t - gap * 1.6 * smoothstep(0.8, 1.0, r); ok = (r < 1.04) & (z > t) & (z < self.a * 1.6); P = P.copy(); P[ok] += ((t - z)[:, None] * self.f)[ok]; return P

    def lay(self, k):
        r, th = np.linspace(0, 1, 26), np.linspace(0, 2 * math.pi, 73); R, T = np.meshgrid(r, th, indexing="ij"); P = self.at(R, T); y = (R * np.sin(T)).ravel(); x = (R * np.cos(T)).ravel(); d = np.hypot(x - 0.2, (y - 0.14) * 1.1)
        C = m.ramp(d, [(0, DARK), (0.2, DARK), (0.27, GULLET), (0.4, ORANGEDK), (0.56, ORANGE), (0.85, ORANGELT), (1.4, ORANGELT)]); fold = np.cos(T.ravel() * 8 + 0.6) * smoothstep(0.4, 0.7, d); C = mix(C, ORANGEDK, np.clip(fold - 0.55, 0, 1) * 1.6)
        r_grid(k, "maw", P, C.reshape(*R.shape, 3), self.c + self.f * self.deep * -3)
        V, F = ell((0, 0, 0), (0.5 * self.a, 0.32 * self.b, 0.66 * self.deep)); g = np.exp(-(V[:, 0] / (0.09 * self.a)) ** 2) * (V[:, 1] > 0) * 0.07 * self.b; V[:, 1] -= g; C = mix(flat(ORANGE, len(V)), ORANGELT, smoothstep(0.2, 1.0, V[:, 1] / (0.3 * self.b)) * 0.9); C = mix(C, ORANGEDK, g / (0.07 * self.b) * 0.8)
        m.tint(k, "tongue", outward((self.c + V[:, :1] * self.x + (V[:, 1:2] - 0.6 * self.b + 0.20 * V[:, 2:3]) * self.y + (V[:, 2:3] - 0.36 * self.deep) * self.f, F)), C, "head", share=HOLD, surface="skin")


def r_grid(k, name, P, C, behind):
    n, v = P.shape[:2]; ix = np.arange(n * v).reshape(n, v); F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); V = P.reshape(-1, 3); c = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); o = V[F].mean(1) - behind
    F = F[:, ::-1] if (c * o).sum() < 0 else F; m.tint(k, name, (V, F.tolist()), C.reshape(-1, 3), "head", share=HOLD, surface="skin")


# ---- what it holds, and what has grown on it ---------------------------------------------------------------------------------------
def valve(k, name, hinge, d, face, long, wide, deep, bone="body"):
    """Half a mussel: from its beak at hinge along d, its back turned to face, wide across at two thirds of its length; its
    growth in bands, its inside pearl."""
    d = unit(*d); n = unit(*(np.asarray(face, float) - d * (d @ np.asarray(face, float)))); w = np.cross(n, d); u = np.linspace(0, 1, 34); v = np.linspace(-1, 1, 25); H = wide * np.clip(np.sin(math.pi * u ** 0.8) ** 0.62, 0, 1) * (0.55 + 0.45 * u) * 1.12; H[0] = H[-1] = 0.002 * wide; bow = 0.12 * wide * np.sin(math.pi * u)
    Q, W = np.meshgrid(u, v, indexing="ij"); base = hinge + (Q * long)[..., None] * d + (W * H[:, None] + bow[:, None])[..., None] * w; dome = deep * np.sqrt(np.clip(1 - W ** 2, 0, 1)) * (np.sin(math.pi * np.clip(Q, 0, 1) ** 0.7) ** 0.7)[:, :]; ring = np.hypot(1 - Q, W * 0.55 * (0.4 + Q)) * 1.0
    A = base + (dome * (1 + 0.05 * np.cos(ring * 34)))[..., None] * n; B = base + (dome * 0.8 - 0.05 * deep)[..., None] * n; ix = np.arange(A.shape[0] * A.shape[1]).reshape(A.shape[:2]); f = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); o = ix.size
    F = f.tolist() + (f[:, ::-1] + o).tolist(); e = np.concatenate([ix[0], ix[1:, -1], ix[-1, -2::-1], ix[-2:0:-1, 0]]); F += [[int(a), int(b), int(b + o), int(a + o)] for a, b in zip(e, np.roll(e, -1))]; c = np.cos(ring * 34).ravel()
    C = mix(flat(MUSSEL, o), MUSSELDK, smoothstep(0.2, -0.8, c) * 0.85); C = mix(C, MUSSELLT, smoothstep(0.55, 1.0, c) * 0.55 + smoothstep(0.35, 0.0, np.abs(W + 0.25)).ravel() * 0.35); I = mix(flat(PEARL, o), MUSSEL, smoothstep(0.7, 1.0, np.abs(W)).ravel() * 0.8 + smoothstep(0.35, 0.1, Q).ravel() * 0.6)
    V = np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]); m.tint(k, name, (V, F if volume_ok(V, F) else [q[::-1] for q in F]), np.vstack([C, I]), bone, surface="shell")


def volume_ok(V, F):
    from sculptkit import volume
    return volume(V, F) > 0


def barnacle(k, tree, at, name, x, y, r, back=False, tall=0.95):
    d = TOWARD if back else -TOWARD; o = at(x, y, 0) - d * 900 * at.U; h = tree.ray_cast(u_.Vector(o), u_.Vector(d))
    if h[0] is None:
        return
    p, n = np.array(h[0]), unit(*(np.array(h[1]) - d * 0.4)); R = r * at.U; prof = [(0, -0.3), (1.0, -0.3), (1.0, 0.0), (0.82, 0.38), (0.62, 0.8), (0.55, tall), (0.4, tall), (0.3, tall - 0.3), (0, tall - 0.4)]; V, F = lathe(p, n, [(a * R, b * R) for a, b in prof], seg=16)
    q = (V - p) @ n / R; s = np.linalg.norm(V - p - np.outer((V - p) @ n, n), axis=1) / R; th = np.arange(len(V)) % 16; C = mix(flat(BARN, len(V)), BARNDK, (th % 4 == 0) * 0.55 * (s > 0.5)); C = mix(C, BARNIN, smoothstep(0.48, 0.36, s) * (q > 0)); m.tint(k, name, (V, F), C, "shell", surface="shell")


def add_shell(k):
    crust = lambda s, a: 0.12 * smoothstep(0.0, 0.5, CRUST(np.asarray(s) * 4.2, np.asarray(a) * 0.52)) * smoothstep(1.9, 1.2, np.abs((np.asarray(a) + math.pi) % (2 * math.pi) - math.pi)) + 0.05 * GRIT(np.asarray(s) * 3.0, np.asarray(a) * 0.4) * smoothstep(1.4, 0.8, np.asarray(s))
    def tone(s, a, C):
        q = CRUST(s * 4.2, a * 0.52); g = GRIT(s * 3.0, a * 0.4); C = mix(C, WORNDK, smoothstep(0.1, 0.9, g) * 0.5); c = smoothstep(0.0, 0.07, q + 0.3 * g + 0.10 * np.cos(2 * a)) * smoothstep(2.0, 1.4, np.abs((a + math.pi) % (2 * math.pi) - math.pi)); C = mix(C, CHALK, c * 0.95); return mix(C, CHALKDK, c * smoothstep(0.1, 0.8, -g) * 0.6)
    W = r_.whelk(k, AT, (596, 512, -60), 372, 176, bone="shell", colours=(WORN, WORNLT, WORNDK, SEAM), flame=FLAME, extra=crust, tone=tone, throat="#4A372A", ring=46)
    return W


def tired_eye(u, v):
    """Pale, the lid half down, the pupil low."""
    C = np.tile(srgb("#EFE7C8"), (len(u), 1)); C[(u / 0.4) ** 2 + ((v + 0.2) / 0.42) ** 2 < 1] = srgb(INK); C[((u + 0.13) / 0.13) ** 2 + ((v + 0.05) / 0.14) ** 2 < 1] = (1, 1, 1); e = 0.24 + 0.16 * u; C[v > e] = srgb(BLUEDK); C[np.abs(v - e) < 0.1] = srgb(INK); return C


def rapanor(src, out):
    k = Kit(src, coat="skin"); face = unit(*(TOWARD * 0.88 - RIGHT * 0.47)); side = np.cross(UP, face); maw = Maw(AT(316, 602, 318), face + UP * 0.04, 128 * U, 114 * U, 130 * U)
    k.add("foot", s_.foot(AT, [(330, 290), (400, 190), (490, 90), (600, -10), (720, -100), (862, -195)], [150, 176, 172, 160, 134, 84, 12], [120, 210, 230, 190, 130, 62, 14], hem=30, wave=0.085, waves=6, lift=24, flare=1.3), BLUE, "body")
    rows = [((404, 780, 160), 128, 128, 160), ((384, 700, 186), 140, 134, 150), ((356, 610, 214), 142, 126, 130), ((338, 520, 222), 134, 118, 112), ((336, 470, 214), 112, 98, 92)]
    k.add("neck", s_.grounded(m.loft([(AT(*p), w * U, f * U, b * U) for p, w, f, b in rows], -face, side=side, seg=34), 8 * U), BLUE, "head")
    k.add("jaw", outward((ell((0, 0, 0), (152 * U, 128 * U, 142 * U))[0] @ np.stack([side, face, np.cross(side, face)], 0) + AT(334, 604, 224), ell((0, 0, 0), (1, 1, 1))[1])), BLUE, "head"); k.add("nape", ell(AT(470, 560, 90), (120 * U, 130 * U, 120 * U)), BLUE, "body")
    k.add("crown", outward((ell((0, 0, 0), (146 * U, 122 * U, 70 * U))[0] @ np.stack([side, face, np.cross(side, face)], 0) + AT(312, 474, 268), ell((0, 0, 0), (1, 1, 1))[1])), BLUE, "head")
    th = np.linspace(0, 2 * math.pi, 28, endpoint=False); L = maw.at(1.0, th) + maw.f * 4 * U; from_ = np.where(np.sin(th) > 0, 24, 23) - 5 * np.abs(np.cos(th)) ** 3                   # the lips, a fat ring of skin round the mouth
    P = maw.c + (L - maw.c) * (1 + 20 * U / np.linalg.norm(L - maw.c, axis=1))[:, None] - maw.f * 10 * U; from sculptkit import loop; k.add("lips", loop(P, from_ * U, seg=14, per=3), BLUE, "head")
    for i in (1, 2, 3):                                                                                       # and the cheeks behind them, back to the head
        k.add(f"cheek{i}", loop(maw.c + (P - maw.c) * (1 + 0.05 * i) - maw.f * 30 * i * U, (from_ + 6) * U, seg=12, per=2), BLUE, "head")
    # the arms: the near one from under the shell's lip, the far one behind the mussel
    A1 = [(494, 636, 190), (520, 726, 246), (474, 796, 300), (394, 792, 352)]; A2 = [(214, 650, 210), (152, 702, 250), (128, 764, 296), (160, 794, 342)]
    k.add("armN", tube(AT.line(A1), np.array([62, 66, 62, 45]) * U, seg=20), BLUE, "body"); k.add("armF", tube(AT.line(A2), np.array([48, 50, 47, 38]) * U, seg=20), BLUE, "body")
    k.add("palmN", ell(HELD(356, 796, 432), (46 * U, 42 * U, 40 * U)), BLUE, "body"); k.add("palmF", ell(HELD(184, 812, 420), (40 * U, 36 * U, 36 * U)), BLUE, "body")
    FN = [[(352, 776, 452), (318, 748, 484), (292, 752, 500)], [(346, 794, 462), (306, 780, 498), (280, 790, 508)], [(348, 814, 462), (314, 812, 496), (292, 826, 502)], [(372, 772, 446), (356, 738, 470), (334, 724, 484)]]
    FF = [[(186, 794, 440), (212, 776, 472), (236, 782, 484)], [(188, 814, 446), (218, 806, 476), (242, 814, 486)], [(186, 832, 440), (214, 836, 468), (234, 844, 474)]]
    for i, f in enumerate(FN):
        k.add(f"fingerN{i}", tube([HELD(*p) for p in f], np.array([20, 18.5, 17]) * U, seg=12), BLUE, "body")
    for i, f in enumerate(FF):
        k.add(f"fingerF{i}", tube([HELD(*p) for p in f], np.array([18, 17, 15]) * U, seg=12), BLUE, "body")
    s_.stalk(k, AT, "stalkN", [(292, 448, 284), (284, 398, 292), (264, 368, 304), (240, 366, 318)], [36, 24, 21, 20], BLUE, "earR"); s_.stalk(k, AT, "stalkF", [(214, 458, 282), (184, 424, 292), (154, 420, 304), (134, 436, 316)], [32, 22, 19, 18], BLUE, "earL")
    balls = [(AT(222, 374, 326), 37 * U, TOWARD * 0.9 - RIGHT * 0.4 - UP * 0.12, "earR", 1), (AT(124, 454, 322), 35 * U, TOWARD * 0.95 - RIGHT * 0.1 - UP * 0.12, "earL", -1)]
    for i, (c, r, d, b, s) in enumerate(balls):
        k.add(f"ball{i}", ell(c, (r, r, r)), BLUE, b)
    tree = s_.skin_tree(k, 0.009)
    for n, L in (("N", [(300, 482), (304, 508), (300, 530)]), ("F", [(212, 494), (204, 522), (206, 544)])):
        p = u_.cast(tree, AT(*L[0], 700), -TOWARD); t = AT.back(p)[2] - 6; k.add("feeler" + n, tube([AT(x, y, t + (0, 16, 16)[i]) for i, (x, y) in enumerate(L)], np.array([14, 10, 12]) * U), BLUE, "head")
    for i, (x, y, r) in enumerate(((372, 452, 13), (400, 500, 10), (430, 560, 12), (520, 690, 13), (500, 770, 15), (470, 730, 11), (452, 850, 12), (560, 800, 12), (610, 780, 9), (416, 836, 10), (536, 740, 9), (660, 800, 11), (330, 440, 9))):
        p = u_.cast(tree, AT(x, y, 600), -TOWARD)
        if p is not None:
            k.add(f"wart{i}", ell(p - TOWARD * r * U * 0.25, (r * U, r * U, r * U), sub=2), BLUELT, "body")
    s_.folds(k, tree, AT, ([(462, 668), (450, 700), (456, 736)], [(432, 700), (424, 736), (440, 770)]), 11, BLUE, "body")
    W = add_shell(k); shell = m.tree_of((k.parts[-1]["V"], k.parts[-1]["F"])) if False else m.tree_of(next((p["V"], p["F"]) for p in k.parts if p["name"] == "shell"))
    for i, (x, y, r, b) in enumerate(((420, 300, 27, 0), (462, 322, 21, 0), (434, 346, 17, 0), (590, 566, 23, 0), (622, 600, 18, 0), (694, 676, 23, 0), (658, 690, 17, 0), (700, 300, 25, 1), (740, 330, 19, 1), (790, 520, 24, 1), (770, 562, 18, 1), (560, 660, 20, 1))):
        barnacle(k, shell, AT, f"barnacle{i}", x, y, r, bool(b))
    valve(k, "valveA", HELD(396, 850, 452), HELD(190, 650, 500) - HELD(396, 850, 452), TOWARD * 0.85 + UP * 0.4 + RIGHT * 0.2, 292 * U, 74 * U, 42 * U); valve(k, "valveB", HELD(366, 864, 446), HELD(100, 708, 466) - HELD(366, 864, 446), TOWARD * 0.9 - UP * 0.3 - RIGHT * 0.2, 290 * U, 60 * U, 34 * U)
    maw.lay(k); plain = k._fuse; k._fuse = lambda v, s: (lambda P, F: (maw.sink(P, 5 * U), F))(*plain(v, s))

    def calm(P, Wt, bi):
        Wt = Wt.copy(); h = Wt[:, bi["head"]] * 0.55; Wt[:, bi["head"]] -= h; Wt[:, bi["body"]] += h
        for b in ("earL", "earR"):
            e = Wt[:, bi[b]] * 0.45; Wt[:, bi[b]] -= e; Wt[:, bi["head"]] += e * 0.45; Wt[:, bi["body"]] += e * 0.55
        return Wt
    k.weigh = calm

    def skin(P, C):
        px, py, t = AT.back(P); C = mix(C, BLUELT, smoothstep(520, 420, py) * 0.6 * smoothstep(420, 360, px)); d = np.linalg.norm(P - W.c, axis=1) / U; C = mix(C, BLUEDP, smoothstep(400, 300, d) * 0.7 * smoothstep(360, 470, px))
        for L, R in ((A1, (62, 66, 62, 45)), (A2, (48, 50, 47, 38))):                                             # the shade an arm throws on what is behind it
            Q = spline(AT.line(L), per=8); g = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, 4), R) * U; e = (np.linalg.norm(P[:, None] - Q[None, 6:], axis=2) / g[None, 6:]).min(1); C = mix(C, BLUEDP, smoothstep(1.04, 1.1, e) * smoothstep(1.45, 1.15, e) * 0.75); C = mix(C, BLUELT, smoothstep(1.03, 0.98, e) * 0.35)
        C = mix(C, BLUEDK, smoothstep(800, 865, py) * 0.35); hem = smoothstep(27, 22, AT.floor - py) * smoothstep(430, 470, px) * smoothstep(220, 180, t); C = mix(C, HEM, hem * 0.8); q = P - maw.c; y = q @ maw.y / maw.b; x = q @ maw.x / maw.a / maw.wide(y); r = np.hypot(x, y) / maw.lip(np.arctan2(y, x)); return mix(C, ORANGEDK, smoothstep(1.0, 0.95, r) * (np.abs(q @ maw.f - maw.floor(np.minimum(r, 1))) < 26 * U))
    m.build(k, skin, voxel=0.0080, smooth=3, band=0.008, wband=0.035); k._fuse = plain
    ear = lambda b: (lambda P: {b: np.full(len(P), 0.55), "head": np.full(len(P), 0.2), "body": np.full(len(P), 0.25)})
    s_.globes(k, balls, tired_eye, BLUEDK, INK, share=ear)
    k.export(out)


if __name__ == "__main__":
    rapanor(*args())
