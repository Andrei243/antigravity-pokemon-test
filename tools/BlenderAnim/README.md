# BlenderAnim

Keys the game's battle clips on a rigged `.glb` with Blender, run with no window, and renders contact sheets of a
file's clips to look at. The rig is usually Tripo's (`tools/TripoSculpt rig`), but any armature in a glTF file will do.

```bash
dotnet run --project tools/BlenderAnim -- inspect <file.glb>                 # its bones, the bones found for each role, its clips, what the game plays for each role
dotnet run --project tools/BlenderAnim -- animate <in.glb> [--out <file.glb>] [--only idle,hit,...] [--map role=bone[,bone]]
dotnet run --project tools/BlenderAnim -- render <file.glb> [--out <dir>] [--frames 6] [--size 400] [--only <clip>,...]
```

Every command takes `--blender <exe>`; otherwise the `BLENDER` variable, the PATH and `Program Files\Blender Foundation`
are searched (`winget install BlenderFoundation.Blender.LTS.4.5`). Written against Blender 4.5 LTS.

## animate

Writes `<in>.battle.glb` beside its input (never over it) with ten clips, one for each role `docs/model-files.md`
lists, named so the game's matcher gives each its role: `idle_breath`, `attack01_lunge`, `attack02_cast`,
`status_buff`, `damage`, `faint`, `appear`, `dodge`, `tired` and `victory`. `--only` keys some of them. A clip the file
already has that would play in place of one written (Tripo's lone `idle_walk` is the idle) is dropped, and the tool
says so; the file's other clips stay. It ends by reading the file as the game does (`ImportedModels.MatchClips`) and
printing which clip plays for each role, and ends with 1 if a role written isn't its new clip.

The poses are a table in `blender/animate.py`: a few poses a clip, each a role's turn ("pitch" tips the front down,
"roll" turns about the body's length, "yaw" about the vertical) and the root's "move" forward, up and to the side, in
shares of the model's height, eased by Blender's curves. The times follow the battle's: a move takes 0.65 s and lands at
0.35 s, a dodge is furthest aside at 0.35 s; the game stretches a clip over its own time anyway.

**Bones by role** (`blender/rig.py`): the root, the spine (the "spine" bones that carry the head), the neck and the head
are found by name; legs and the tail by where their chains go, since a rigger's names can't be trusted for them (Tripo
called Ratchisel's tail a limb and put "Tail_0" in a front paw). A chain off the trunk that drops to the floor more
steeply than it runs is a leg, in front of the body's middle or behind it; the one that runs furthest back from the rear
half is the tail; wings are "wing" by name. `inspect` shows what was found and `--map role=bone[,bone]` corrects it.

The front is the game's: glTF's +Z (Blender's -Y). The poses suit a quadruped best; a biped's legs get the same swings.

## render

A sheet a clip (`<dir>/<clip>.png`), each the clip at `--frames` evenly spaced moments side by side, seen from the
model's front right as the battle sees a foe, rendered with Workbench. Open them with the Read tool.

## Looking at a sculpt and changing it

Two scripts are run by Blender itself, with no build of the engine, for a model the harness exported
(`ShotHarness -- <out dir> export <species>`):

```bash
blender --background --factory-startup --python tools/BlenderAnim/blender/turntable.py -- <in.glb> <out.png> [size] [engine]
blender --background --factory-startup --python tools/BlenderAnim/blender/roundtrip.py -- <in.glb> <out.glb> [edit.py]
```

`turntable.py` renders the file's front, front three-quarter, side and back on one sheet in its own colours (EEVEE,
since an exported sculpt's body is vertex colours and its eyes a texture), and after them the two views the game's
own boards take (`dex` and `dex --back`), and prints what the file holds. A face seen from its inner side is drawn
in ink, so a piece wound inside out, which the game draws dull and without its outline, is black on the sheet.
`roundtrip.py` reads a file and writes it as the game reads it, running an edit script in between (`bpy`, `np`,
`meshes` and `arm` in its globals); with no edit it is the check that nothing is lost on the way. It imports at 60
frames a second, at which every clip of the game's is a whole number of frames. `.claude/skills/blender/SKILL.md` has
the whole loop and what a round trip keeps and loses.

## Sculpting a species from nothing

`blender/sculptkit.py` builds a new mesh on the skeleton and clips of the game's own export of a species: parts
(ellipsoids, tubes) fused by a voxel remesh, coloured and weighted by part, painted by rules, with patches laid over
the surface for eyes and marks. A species is a script in `blender/sculpts/` (Turtwig, Chimchar, Piplup):

```bash
blender --background --factory-startup --python tools/BlenderAnim/blender/sculpts/piplup.py -- <the export's Piplup.glb> <out.glb>
```

The result is a draft for `<out dir>/overrides/models`, to be looked at with `turntable.py` and in the game.

Beside ellipsoids and tubes the kit has the shapes that keep their edges, each a loose piece wound outward under
any frame: `hull` (a flat-faced solid from its corners), `slab` (a flat plate from an outline), `ring_band` (a
stripe round a limb), `lathe` (a solid of turning); `outward` turns a hand-made closed shape outward, and
`sibling("unown")` reads another sculpt's script as a module for a form built by the same functions. `Kit.add`
checks every loose piece's winding and the kit says `KIT: !! N loose pieces wound wrongly` for those that are
inside out, which `sculpt` prints with the kit's other lines. `blender/kitcheck.py` is the kit's own check
(`blender --background --factory-startup --python-exit-code 1 --python tools/BlenderAnim/blender/kitcheck.py`).

`dotnet run --project tools/BlenderAnim -- sculpt <Species>... | all [--out <dir>]` does the whole of it for species
that have a script (plan 48 · BL1): it exports the game's own sculpt with every model file switched off, builds the
script twice, and installs the file into `built/models` at the repository's root only if both builds are the same
bytes. Git ignores that folder; the game alone reads it, after every other model folder, and `dotnet publish` copies it
beside the published game. It prints the eye states, surfaces and clips the game's reader finds in each file. A
species' script is its name in lower case, letters and digits only, with a gender sign as f or m (`mrmime.py`,
`farfetchd.py`, `nidoranf.py` and `nidoranm.py`, `unownexclamation.py`): `Sculpt.KeyOf`.

A female look (plan 48; the species of `PokemonModels.Females`) is asked by her look's name, `sculpt Pikachu+f`:
her script is `pikachuf.py`, her export the game's own sculpt of the female, and her file `Pikachu+f.glb`, which
the game reads for a female before her species' file (`PokemonModels.FileFor`). Her script runs her male's through
the kit's `variant()` and changes only what differs, so his script and his file stay as they are; `sculpt all`
builds the females after everything else.

`sculpts/hero.py` is a person, whom the game reads from no file yet: the boy hero as a wardrobe of pieces (a body in
parts, a hair cut, two hats, two tops, two bottoms, shoes, a bag, a scarf) on the chibi kit's joints, each piece's
colours kept as zones so that any colourway is the same mesh. Its header has the format; `sculpts/hero_outfits.py`
dresses the file in several outfits on one board.

## Seeing it in battle

The harness's `clips` mode shoots a species' clips in battle, the player's lead and the foe both the species:

```bash
mkdir -p <out dir>/overrides/models && cp <file>.battle.glb <out dir>/overrides/models/<Species>.glb
dotnet run --project tools/ShotHarness -- <out dir> clips <Species>
dotnet run --project tools/ShotHarness -- <out dir> contact 99_clips
```

The harness makes its out dir the working directory, so a model file for it goes in `<out dir>/overrides/models`, not
the repository's. `tools/TripoSculpt install` puts an approved file where the game itself reads it.
