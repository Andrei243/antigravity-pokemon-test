# The kit's own check (plan 48, the kit session): every shape of sculptkit.py that is a closed piece is wound outward
# under any frame, and the winding check finds what is wrong with a piece that is not. No model is built. Run by
# Blender itself; it ends with 1 on a finding:
#   blender --background --factory-startup --python-exit-code 1 --python tools/BlenderAnim/blender/kitcheck.py
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from sculptkit import ell, tube, sheet, leaf, hull, slab, ring_band, lathe, volume, winding, outward, axes
from sculptkit import board, on_ell, spread, spline, frames, loop, torus, ribbon, cord, scroll, flame, max_cloud, max_clouds

wrong = []


def tell(name, shape, want=None):
    V, F = shape
    found = winding(V, F)
    ok = found == want and (want is not None or volume(V, F) >= 0)
    print(f"KITCHECK: {'ok' if ok else '!!'} {name}: {len(V)} points, {len(F)} faces, volume {volume(V, F):+.6f}, winding {found}")
    if not ok:
        wrong.append(name)
    return shape


def flip(shape):
    return shape[0], [f[::-1] for f in shape[1]]


tell("ell", ell((0, 0, 0), (0.1, 0.2, 0.3)))
tell("tube", tube([(0, 0, 0), (0, 0, 0.2), (0.1, 0, 0.3)], [0.03, 0.03, 0.02]))
tell("sheet", sheet(lambda u, v: np.stack([u * 0.2, v * 0.0, v * 0.2], axis=-1), 9, 9, 0.01))
# The kit's leaf is wound inside out and kept so (its docstring says why): a loose one is outward(leaf(...))
tell("leaf as it is", leaf((0, 0, 0), (0, 0, 1), 0.2, 0.08), "inside out")
for d in ((0, 0, 1), (1, 0, 0), (0, -1, 0.3), (-0.4, 0.2, -0.7)):
    tell(f"outward(leaf) along {d}", outward(leaf((0, 0, 0), d, 0.2, 0.08)))

box = [(x, y, z) for x in (-0.05, 0.05) for y in (-0.03, 0.03) for z in (0, 0.08)]
gem = [(0, 0, 0.1), (0, 0, -0.1)] + [(0.05 * math.cos(t), 0.05 * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
tell("hull of a box", hull(box))
tell("hull of a gem", hull(gem))
tell("hull of a box, turned over", flip(hull(box)), "inside out")
V, F = hull(box)
if len(F) != 6 or len(V) != 24:
    print("KITCHECK: !! a box's hull is", len(F), "faces of", len(V), "points, not 6 of 24 (each face its own points)")
    wrong.append("hull's faces")

star = [(0.1 * (1 if i % 2 == 0 else 0.45) * math.cos(i * math.pi / 5 + math.pi / 2),
         0.1 * (1 if i % 2 == 0 else 0.45) * math.sin(i * math.pi / 5 + math.pi / 2)) for i in range(10)]
for frame, ex, ez in (("a right-handed frame", (1, 0, 0), (0, 0, 1)), ("a left-handed frame", (-1, 0, 0), (0, 0, 1)),
                      ("a slanted frame", (1, 1, 0), (0, 0.3, 1))):
    a = tell(f"slab of a star in {frame}", slab(star, (0, 0, 0.3), ex, ez, 0.012))
    b = tell(f"slab of a star walked the other way in {frame}", slab(star[::-1], (0, 0, 0.3), ex, ez, 0.012))
    if abs(volume(*a) - volume(*b)) > 1e-9:
        print("KITCHECK: !! a slab's volume hangs on the way its outline is walked")
        wrong.append("slab's volume")
tell("slab, turned over", flip(slab(star, (0, 0, 0.3), (1, 0, 0), (0, 0, 1), 0.012)), "inside out")

for axis in ((0, 0, 1), (1, 0, 0), (0, 1, 0), (0, -1, 0), (0.3, -0.4, 0.8)):
    tell(f"ring_band round {axis}", ring_band((0, 0, 0.2), axis, 0.05, 0.03))
tell("ring_band that tapers", ring_band((0, 0, 0.2), (0, 0, 1), lambda v: 0.05 - 0.02 * v, 0.03))

barrel = [(0, 0), (0.05, 0), (0.05, 0.12), (0.035, 0.12), (0.035, 0.04), (0, 0.04)]
for d in ((0, 0, 1), (0, -1, 0), (1, 0, 0), (-0.5, -0.5, 0.2)):
    tell(f"lathe along {d}", lathe((0, 0, 0), d, barrel))
    tell(f"lathe along {d}, its profile the other way", lathe((0, 0, 0), d, barrel[::-1]))

A, B = hull(box), flip(hull([(x + 0.3, y, z) for x, y, z in box]))
tell("two shells, one turned over", (np.vstack([A[0], B[0]]), A[1] + [[i + len(A[0]) for i in f] for f in B[1]]), "a part inside out")
C = hull(box)
tell("a box with one face turned over", (C[0], [C[1][0][::-1]] + C[1][1:]), "faces against each other")
tell("one open face (can't be told)", (np.array([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1.0)]), [[0, 1, 2, 3]]))

for d in ((0, 0, 1), (0.2, 0.5, 0.7), (-1, 0, 0), (0, -1, 0)):
    a, b = axes(d)
    if np.dot(np.cross(a, b), np.array(d, float)) <= 0 or abs(np.dot(a, b)) > 1e-9:
        print("KITCHECK: !! axes", d, "is no right-handed frame")
        wrong.append(f"axes {d}")

# --- the second kit session's shapes --------------------------------------------------------------------------------
def near(name, got, want, tol=1e-6):
    ok = abs(got - want) <= tol
    print(f"KITCHECK: {'ok' if ok else '!!'} {name}: {got:.6f} (should be {want:.6f})")
    if not ok:
        wrong.append(name)


bent = [(0, 0, 0), (0.1, 0, 0.1), (0.1, 0.1, 0.25), (-0.05, 0.1, 0.3), (-0.1, -0.05, 0.2)]
for d in ((0, 0, 1), (1, 0, 0), (0, -1, 0), (0.3, -0.4, 0.8)):
    tell(f"torus round {d}", torus((0, 0, 0.2), d, 0.1, 0.02))
tell("loop through bent points", loop(bent, 0.015))
tell("loop that tapers", loop(bent, [0.02, 0.01, 0.02, 0.01, 0.02]))
V, F = torus((0, 0, 0), (0, 0, 1), 0.1, 0.02)
near("a torus's volume (a little under the round one: its tube has twelve sides)", volume(V, F), 2 * math.pi ** 2 * 0.1 * 0.02 ** 2, 5e-5)
# A closed loop's frames must meet at the seam: no ring of the tube is more than a little turned from the next
P = spline(bent, per=8, closed=True)
T, A, B = frames(P, closed=True)
turn = max(math.degrees(math.acos(np.clip(np.dot(A[i], A[(i + 1) % len(A)]), -1, 1))) for i in range(len(A)))
print(f"KITCHECK: {'ok' if turn < 30 else '!!'} a closed curve's frames turn {turn:.1f} degrees at most from one to the next")
if turn >= 30:
    wrong.append("frames at the seam")
for i in (0, len(A) // 3, len(A) - 1):
    if abs(np.dot(np.cross(A[i], B[i]), T[i]) - 1) > 1e-6:
        print("KITCHECK: !! frames are no right-handed frame at", i)
        wrong.append(f"frames {i}")

for face in (None, (0.52, -0.85, 0.17), (0, 0, 1), (-1, 0, 0)):
    tell(f"ribbon facing {face}", ribbon(bent, [0.05, 0.04, 0.03, 0.02, 0.0], face=face))
tell("ribbon with a twist", ribbon(bent[:3], 0.04, twist=[0, 90, 180]))
tell("ribbon, straight up (its face along its own line at first)", ribbon([(0, 0, 0), (0, 0, 0.2), (0.1, 0, 0.3)], 0.03, face=(0, 0, 1)))
for k, s in enumerate(cord(bent, 0.02, strands=2, turns=5)):
    tell(f"cord, strand {k} of 2", s)
for k, s in enumerate(cord(bent[:3], [0.02, 0.015, 0.01], strands=3, turns=4)):
    tell(f"cord that tapers, strand {k} of 3", s)
for hand in (1, -1):
    tell(f"scroll, hand {hand}", scroll((0, 0, 0.3), (0, -1, 0), (0, 0, 1), 0.0, 0.08, 2.0, (0.012, 0.008), hand=hand))
for d, lean in (((0, 0, 1), 0.3), ((0.4, 0, 0.9), -0.3), ((0, -1, 0), 0.0), ((0.52, -0.85, 0.17), 0.2)):
    tell(f"flame along {d}, lean {lean}", flame((0, 0, 0.1), d, 0.2, 0.08, lean=lean))

for size, tail in ((0.06, 0.45), (0.04, 0.8), (0.07, 0.3)):
    tell(f"max_cloud, size {size} tail {tail}", max_cloud([(0, 0, 0.5), (0.2, 0.1, 0.55), (0.35, -0.05, 0.6), (0.5, 0.1, 0.5)], size, tail=tail))
for k, s in enumerate(max_clouds((0, 0, 0.8), 0.25, 0.05)):
    tell(f"max_clouds, wisp {k} of 3", s)
for k, s in enumerate(max_clouds((0.1, 0.2, 0.4), 0.2, 0.05, n=2, axis=(0.3, -0.5, 0.8), turn=40, sweep=110)):
    tell(f"max_clouds about a leaning axis, wisp {k} of 2", s)
mc = max_cloud([(0, 0, 0.5), (0.3, 0, 0.5)], 0.06)
near("max_cloud's largest puff is its size", float(np.abs(mc[0][:, 2] - 0.5).max()), 0.06, 0.002)
near("max_cloud ends a tail's radius past its path", float(mc[0][:, 0].max()), 0.3 + 0.06 * 0.5, 0.002)
ring = max_clouds((0, 0, 0.8), 0.25, 0.05)
near("max_clouds stay R and a puff out", float(max(np.linalg.norm(s[0][:, :2], axis=1).max() for s in ring)), 0.25 * 1.07 + 0.05, 0.02)

p, n = on_ell((0.1, 0.2, 0.3), (0.2, 0.1, 0.3), (1, 0, 0))
near("on_ell along x, the point", float(p[0]), 0.3)
near("on_ell along x, the normal", float(n[0]), 1.0)
p2, _ = on_ell((0.1, 0.2, 0.3), (0.2, 0.1, 0.3), (1, 0, 0), lift=0.01)
near("on_ell lifted", float(p2[0]), 0.31)
p, n = on_ell((0, 0, 0), (0.2, 0.1, 0.3), (1, 1, 1))
near("on_ell's point is on the ellipsoid", float(((p / np.array((0.2, 0.1, 0.3))) ** 2).sum()), 1.0)
D = spread(200)
near("spread's directions are unit", float(np.abs(np.linalg.norm(D, axis=1) - 1).max()), 0.0)
near("spread is even (its mean is the middle)", float(np.linalg.norm(D.mean(axis=0))), 0.0, 0.01)
E = spline([(0, 0, 0), (1, 0, 0), (1, 1, 0)], n=50)
gaps = np.linalg.norm(np.diff(E, axis=0), axis=1)
near("spline by length is even", float(gaps.max() / gaps.min()), 1.0, 0.05)
near("spline keeps its ends", float(np.abs(E[-1] - np.array((1, 1, 0))).max()), 0.0)

# The board, worked by hand as the game frames a model (ImportedModels.FromAsset, PokemonStudio.Strip, `dex`):
# a box 1 wide, 0.2 long and 1 tall on the ground. Its half cell is 0.65; across, its corners reach
# 0.5 cos 0.55 + 0.1 sin 0.55; up, half its height at 10 degrees and its depth's share.
box3 = np.array([(x, y, z) for x in (-0.5, 0.5) for y in (-0.1, 0.1) for z in (0, 1.0)])
b = board(box3)
near("board across a box", b["across"], max(0.5 * math.cos(t) + 0.1 * math.sin(t) for t in (0.55, math.pi - 2.6)) / 0.65, 1e-6)
near("board up a box", b["up"], (0.5 * math.cos(math.radians(10)) + (0.5 * math.sin(0.55) + 0.1 * math.cos(0.55)) * math.sin(math.radians(10))) / 0.65, 1e-6)
moved = board(box3 * 0.37 + np.array((0.4, -0.3, 0.25)))
near("board is the same wherever the model stands and whatever its size", moved["across"], b["across"], 1e-6)
# Only one diagonal counts: a bar along it reaches the cell's edge, the same bar along the other does not
a = 0.55
along_it = np.array([(math.cos(a) * t, math.sin(a) * t, z) for t in (-0.5, 0.5) for z in (0, 0.5)])
across_it = along_it * np.array((1, -1, 1))
near("board, a bar along the cameras' diagonal", board(along_it)["across"], 0.5 / (0.65 * 0.85 * max(math.cos(a), math.sin(a))), 1e-6)
if not board(across_it)["across"] < 0.75 * board(along_it)["across"]:
    print("KITCHECK: !! the board counts the other diagonal as much")
    wrong.append("board's diagonal")

print("KITCHECK:", "all as it should be" if not wrong else f"{len(wrong)} wrong: {', '.join(wrong)}")
if wrong:
    sys.exit(1)
