# Calutmar (Carpathia No. 10131, Water) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calutmar.py -- <the export's Calutmar.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10131-Calutmar.jpg) and its brief (CP-dex-3, "131"): a sandy little
# seahorse, the little steed of the sea: a round head with a long pipe of a snout, bold teal eyes under a frown; a body in an
# S, out to a full belly of pale plates and back to a tail of rings that winds into a spiral; a great webbed crest of orange
# on teal rays from its brow down its nape, one a side for ears, one on its back, and a clear little fin at its side.
#
# It stands on the frame of stiucuta.py (Swim: the picture as the front camera sees it). calutregal.py takes column, plated
# and webbed from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

s = sibling("stiucuta")
Swim, rope, disc, UPZ = s.Swim, s.rope, s.disc, s.UPZ
Cord, veil, ramp, mix, tint, tress, build, surface_of, lay_eyes = s.Cord, s.veil, s.ramp, s.mix, s.tint, s.tress, s.build, s.surface_of, s.lay_eyes

SAND = dict(skin="#E8BE68", low="#C99A51", groove="#9C7136", belly="#F7E5AC", bellylow="#E6C681", web="#F08C48", webdark="#D0703A", weblit="#F6A865", rib="#2F7F86", riblit="#5AA9A6", clear="#EBD7A6", clearvein="#C09A5C", ink="#3A2614", mouth="#6B4522", lid="#D9AC57")
W = Swim(520, 917, 1330, -30, off=(0.0, 0.0, 0.075))
# down the body: the picture's place of its front and of its back, from the neck to the heart of the spiral
PAIRS = [(500, 376, 574, 376), (476, 412, 588, 408), (461, 446, 584, 442), (438, 472, 572, 478), (411, 510, 569, 524), (393, 560, 577, 572), (395, 610, 592, 614), (410, 654, 600, 632), (446, 692, 616, 674), (500, 726, 627, 712), (536, 757, 634, 754), (549, 794, 632, 804), (541, 832, 612, 860),
         (514, 856, 566, 903), (498, 861, 498, 916), (470, 845, 436, 884), (463, 812, 414, 818), (470, 793, 440, 758), (491, 787, 494, 745), (506, 800, 537, 782), (506, 816, 534, 828), (499, 817, 506, 842), (494, 814, 481, 827), (494, 808, 483, 803)]


def column(W, pairs, stops, n=361, slim=0.93):
    """A body from the picture's own two edges, front and back (slim: what its breadth adds to its outline, taken off)."""
    P = np.array([[W.at(a, b), W.at(c, d)] for a, b, c, d in pairs]); r = slim * np.linalg.norm(P[:, 1] - P[:, 0], axis=1) / 2
    return Cord(P.mean(1), list(r), {i: unit(*(q[1] - q[0])) for i, q in enumerate(P)}, stops, n=n)


def phase(k, rings):
    """Which ring a place along the body is in, and how far down it (0 to 1)."""
    i = int(np.clip(np.searchsorted(rings, k, side="right") - 1, 0, len(rings) - 2)); return i, float(np.clip((k - rings[i]) / (rings[i + 1] - rings[i]), 0, 1))


def plated(k, name, cord, rings, look, wide, bone, flare=0.055, edge=104, ridge=0.05, rib=0.06, surface="shell"):
    """The body's rings, each a plate that stands out at its lower edge over the next; look(k, angles, how far down its ring): the
    colours; wide(k): its breadth to its depth; edge: where the belly's plates end (degrees), with a ridge down the seam."""
    def swell(q, A):
        a = np.radians(A); w = wide(q); g = 1 / np.sqrt(np.cos(a) ** 2 + (np.sin(a) / w) ** 2); _, f = phase(q, rings)
        step = -0.45 + 1.45 * float(smoothstep(0.0, 0.8, f)) if f < 0.93 else 1.0 - 1.45 * (f - 0.93) / 0.07
        e = edge(q) if callable(edge) else edge
        return g * (1 + flare * step + ridge * np.exp(-((np.abs(A) - e) / 7.0) ** 2) * (e < 170) - rib * 0.7 * np.exp(-((np.abs(A) - e - 9) / 4.0) ** 2) * (e < 170))
    def tones(q, A): return look(q, A, phase(q, rings)[1])
    e = edge(3) if callable(edge) else edge; tones.edges = [e - 9, e - 4, e]
    rope(k, name, cord, tones, bone, swell=swell, surface=surface, seam=1.2)


def webbed(k, W, name, rays, tones, rib, bone, pair=None, r=0.0075, cut=0.2, thick=0.011, tip=None, share=None, nq=9, at=None):
    """A crest or a fin: the web between its rays, and each ray a stout spine that runs out past the web to a point. rays: the
    picture's (x, y, side) places; rib: a spine's colours (root, tip)."""
    at = at or W; L = [[at.at(*p) for p in q] for q in rays]
    for nm, bn, S in ((name, bone, L),) + (((name + "far", pair, [[at.flip(p) for p in q] for q in L]),) if pair else ()):
        inner = [spline(q, n=9)[:8] if tip is None else spline(q, n=17)[:tip] for q in S]
        V, C, _ = veil(inner, tones, cut=cut, valley=None, thick=thick, nq=nq, fold=0.12); tint(k, nm, V, C, bn, share=share, surface="skin")
        for i, q in enumerate(S):
            g = r[i] if isinstance(r, (list, tuple)) else r
            P = spline(q, n=9); V, t, _ = tress(list(P), [g * 0.95, g * 1.05, g, g * 0.95, g * 0.85, g * 0.72, g * 0.55, g * 0.35, g * 0.12], None, 1.0, seg=8, per=2)
            tint(k, f"{nm}rib{i}", V, ramp(t, [(0, rib[0]), (0.55, rib[0]), (1, rib[1])]), bn, share=share, surface="skin")


def teal(u, v):
    """White, a teal iris, its pupil, two glints."""
    c = np.tile(srgb("#F6F8F6"), (len(u), 1)); q = np.hypot((u - 0.10) / 0.60, (v + 0.10) / 0.66); c[q < 1] = srgb("#1F5F6B"); c[q < 0.80] = srgb("#3E97A0")
    c[np.hypot((u - 0.10) / 0.31, (v + 0.06) / 0.36) < 1] = srgb("#152428"); c[np.hypot((u + 0.14) / 0.2, (v - 0.2) / 0.22) < 1] = srgb("#FFFFFF")
    return c


# a round eye cut by a brow that slopes down toward the snout
BOLD = s.soft([(-1.0, -0.15), (-0.88, 0.16), (-0.45, 0.4), (0.05, 0.62), (0.5, 0.72), (0.86, 0.52), (1.0, -0.05), (0.88, -0.52), (0.5, -0.88), (0.0, -1.0), (-0.5, -0.88), (-0.86, -0.55)], 72)
RINGS = [-0.5, 1.2, 2.3, 3.6, 5.0, 6.35, 7.55, 8.65, 9.6, 10.4, 11.15, 11.9, 12.65, 13.4, 14.15, 14.9, 15.65, 16.4, 17.15, 17.9, 18.7, 19.5, 20.4, 21.5, 23.2]


def young(src, out):
    c = SAND; k = Kit(src, coat="scales"); H = W.turned(560, 330, 0.0, -24)
    cord = column(W, PAIRS, [(1.0, "head"), (2.6, "body"), (7.5, "body"), (10.4, "tail")])
    # the head: a pipe with a trumpet's end run into a round skull
    k.add("skull", H.form([(588, 292, 584, 372, 40), (562, 246, 560, 398, 66), (520, 231, 525, 410, 80), (478, 243, 490, 410, 78), (446, 272, 462, 406, 62), (420, 318, 436, 402, 42), (392, 350, 404, 403, 29), (364, 366, 374, 412, 25), (342, 373, 350, 424, 28), (322, 370, 326, 438, 35)][::-1], sq=2.0, seg=26), c["skin"], "head")
    for sd in (1, -1):
        g = lambda P: P if sd > 0 else [H.flip(p) for p in P]
        k.add(f"brow{sd}", tube(g([H.at(x, y, d) for x, y, d in ((448, 306, 0.034), (468, 289, 0.043), (498, 283, 0.05), (524, 294, 0.053))]), [0.007, 0.0115, 0.0115, 0.006], seg=10), c["skin"], "head")
        k.add(f"cheek{sd}", ell(g([H.at(500, 368, 0.034)])[0], (0.026, 0.034, 0.022)), c["skin"], "head")
        k.add(f"socket{sd}", ell(g([H.at(486, 328, 0.036)])[0], (0.022, 0.03, 0.03)), c["skin"], "head")
    tip = H.at(322, 404); under = H.back(H.at(480, 398))[2]
    k.paint(lambda P: 0.55 * smoothstep(under + 0.02, under - 0.01, P[:, 2] - H.o[2]), c["low"])
    k.decal(tip + H.F * 0.02, H.way((0.04, 1, 0.02)), (0.0125, 0.0155), c["mouth"], eps=0.003, rings=8, segs=28)
    # the body: a pale belly in broad plates, sandy rings behind and all down the tail
    def look(q, A, f):
        low = smoothstep(0.55, 1.0, f); back = ramp(np.full(len(A), low), [(0, c["skin"]), (1, c["low"])]); front = ramp(np.full(len(A), low), [(0, c["belly"]), (1, c["bellylow"])])
        m = smoothstep(edge(q) - 0.5, edge(q) + 0.5, A); C = back * (1 - m[:, None]) + front * m[:, None]
        g = smoothstep(0.13, 0.04, f) + smoothstep(0.93, 0.985, f); return mix(mix(C, c["groove"], np.full(len(A), min(g, 1) * 0.95)), c["groove"], 0.95 * np.exp(-((A - edge(q) + 5) / 3.0) ** 2) * (edge(q) < 165))
    edge = lambda q: float(np.interp(q, [0, 8.5, 10.5, 12.5, 13.5], [106, 106, 118, 150, 185]))
    wide = lambda q: float(np.interp(q, [0, 2, 5, 9, 12, 23], [0.88, 0.82, 0.74, 0.82, 0.95, 0.95]))
    plated(k, "hide", cord, RINGS, look, wide, "body", edge=edge)
    # crest, ears, back fin, side fins
    tones = (c["webdark"], c["web"], c["weblit"], c["webdark"]); rib = (c["rib"], c["riblit"])
    crest = [[(440, 262), (420, 218), (410, 158)], [(476, 240), (464, 170), (488, 94)], [(520, 234), (536, 158), (586, 99)], [(560, 250), (598, 194), (657, 160)], [(584, 288), (632, 274), (690, 269)], [(590, 332), (636, 348), (681, 378)], [(586, 372), (612, 398), (634, 438)], [(582, 398), (588, 428), (586, 452)]]
    webbed(k, W, "crest", [[(x, y, 0) for x, y in r] for r in crest], tones, rib, "head", r=[0.0085, 0.0105, 0.011, 0.0105, 0.0095, 0.009, 0.0075, 0.002], cut=(0.42, 0.24, 0.26, 0.26, 0.3, 0.3, 0.25), thick=0.013, at=H)
    ear = [[(560, 318, 0.05), (590, 296, 0.07), (627, 290, 0.085)], [(562, 330, 0.052), (596, 328, 0.076), (630, 333, 0.092)], [(560, 345, 0.05), (590, 358, 0.072), (614, 376, 0.086)], [(556, 356, 0.048), (570, 378, 0.062), (584, 400, 0.072)]]
    webbed(k, W, "ear", ear, tones, rib, "head", pair="head", r=[0.006, 0.007, 0.0065, 0.006], cut=0.2, thick=0.009, at=H)
    fin = [[(566, 528, 0), (596, 494, 0), (632, 474, 0)], [(574, 550, 0), (612, 528, 0), (650, 513, 0)], [(580, 578, 0), (618, 570, 0), (657, 573, 0)], [(586, 602, 0), (616, 606, 0), (642, 622, 0)], [(590, 622, 0), (612, 634, 0), (631, 654, 0)]]
    webbed(k, W, "backfin", fin, tones, rib, "fin", r=[0.0075, 0.0085, 0.0085, 0.008, 0.007], cut=0.2, thick=0.011)
    side = [[(534, 546, 0.058), (562, 530, 0.07), (598, 526, 0.076)], [(532, 550, 0.058), (572, 544, 0.074), (612, 546, 0.082)], [(532, 554, 0.058), (572, 566, 0.074), (612, 580, 0.082)], [(534, 560, 0.058), (560, 584, 0.07), (592, 606, 0.076)]]
    W.fin(k, "side", side, (c["skin"], c["clear"], c["clear"], c["clearvein"]), "body", pair="body", cut=0.03, valley=None, thick=0.011, nq=9, fold=0.1)
    build(k, voxel=0.0056, smooth=4, band=0.01, wband=0.02)
    E = H.eyes(k, 487, 326, 0.055, (0.9, 0.42, 0.06), reach=0.0022)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0285, 0.032), BOLD, teal, c["lid"], c["ink"], rimwide=1.15, shut=0.98, line=0.15, rings=24, segs=96))
    k.export(out)


if __name__ == "__main__":
    young(*args())
