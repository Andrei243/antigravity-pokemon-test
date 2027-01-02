using System;
using System.Collections.Generic;
using System.IO;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Pokémon in the field (plan 10 · F1; style guide, "Pokémon in the field"): a species' or a form's sprites baked
/// from its 3D model at the characters' density (<see cref="CharacterSprites.TexelsPerUnit"/>), so a Machop stands
/// shorter than the player and a Steelix taller. Four facings, each with two idle frames, on a square card of 32,
/// 48 or 64 texels (<see cref="ClassOf"/>) with the Pokémon's lowest point on its bottom row but one (the outline's),
/// and, baked only once the Pokémon is seen on the move, a walk strip of eight frames (plan 10 · F2).
/// Kept in <c>cache/sprites</c> beside the menu sprites, keyed by the same signature, and replaced by hand-drawn
/// frames in <c>overrides/sprites/pokemon/&lt;NAME&gt;/&lt;facing&gt;_idle_&lt;frame&gt;.png</c> (and
/// <c>_walk_</c>). A facing not baked yet is drawn as a Poké Ball by the caller, as the menus show their stand-in.
/// </summary>
internal static class FieldSprites
{
    public const int Small = 32, Medium = 48, Large = 64;

    /// <summary>
    /// The cards a grown region's tall Pokémon stand on (plan 30 · FM6; style guide, "Scale in a grown region"): three
    /// and four tiles across, for heights the chibi regions' 1.9-tile cap never reaches.
    /// </summary>
    public const int Huge = 96, Giant = 128;

    /// <summary>The card of a Pokémon met in a place of its own where nothing measures it (<see cref="VastName"/>): six tiles across.</summary>
    public const int Vast = 192;

    /// <summary>
    /// What a species' or a form's name carries where it is drawn at a grown region's scale (<see cref="GrownName"/>):
    /// its sprites are baked, kept and cached apart from the chibi regions' under the name with this after it.
    /// </summary>
    public const string GrownMark = "|grown";

    /// <summary>The name a Pokémon is drawn under in a region whose people are grown (plan 30 · FM6).</summary>
    public static string GrownName(string name) => IsGrown(name) ? name : name + GrownMark;

    /// <summary>Whether a name is drawn at a grown region's scale.</summary>
    public static bool IsGrown(string name) => name.EndsWith(GrownMark, StringComparison.Ordinal);

    // What a name carries beside the grown mark where it is drawn as tall as the tallest card holds
    private const string HighMark = "|high", VastMark = "|vast", KeeperMark = "|keeper";

    /// <summary>The name Giratina is drawn under in the depth of its own world (style guide, "The Distortion World"): far larger than the field draws anything else.</summary>
    public static string VastName(string name) => name + VastMark + GrownMark;

    /// <summary>
    /// The name a Pokémon standing on a map is drawn under: a lord at its temple as large as the field's largest, Giratina at the
    /// bottom of the Distortion World larger than that, the guardians of the lakes there as tall as a child, everyone else at the region's own scale.
    /// </summary>
    public static string NameOn(Overworld.Map map, string species, bool grown) =>
        map.IsVoid && map.Name.EndsWith("GiratinaRoom", StringComparison.Ordinal) && species.StartsWith("Giratina", StringComparison.Ordinal) ? VastName(species)
        : Distortion.IsTurnbackLair(map) && species.StartsWith("Giratina", StringComparison.Ordinal) ? GrownName(species)
        : map.IsVoid && Distortion.Keeper(species) != null ? species + KeeperMark + GrownMark
        : Overworld.Summit.Is(map) && Overworld.Summit.IsLord(species) ? LordName(species) : grown ? GrownName(species) : species;

    /// <summary>
    /// The name a legendary Pokémon is drawn under in its own temple (style guide, "Spear Pillar", "The Hall of Origin"): at a grown
    /// region's scale, and Arceus, whose three metres would leave it no taller than its halo's hub, as tall as Dialga and Palkia, and the three
    /// that wait alone at the end of a climb or a dive, Rayquaza, Ho-Oh and Lugia, on the largest card of all.
    /// </summary>
    public static string LordName(string name) => name.StartsWith("Arceus", StringComparison.Ordinal) ? name + HighMark + GrownMark
        : name.StartsWith("Rayquaza", StringComparison.Ordinal) || name.StartsWith("Ho-Oh", StringComparison.Ordinal) || name.StartsWith("Lugia", StringComparison.Ordinal) ? VastName(name) : GrownName(name);

    /// <summary>The model a name is baked from: the name without its marks.</summary>
    public static string ModelOf(string name)
    {
        if (!IsGrown(name)) return name;
        name = name[..^GrownMark.Length];
        return name.EndsWith(HighMark, StringComparison.Ordinal) ? name[..^HighMark.Length] : name.EndsWith(VastMark, StringComparison.Ordinal) ? name[..^VastMark.Length]
            : name.EndsWith(KeeperMark, StringComparison.Ordinal) ? name[..^KeeperMark.Length] : name;
    }

    /// <summary>
    /// How tall a Pokémon stands in a region whose people are grown, in tiles (plan 30 · FM6): 0.85 of its height in
    /// metres, beside a grown adult of about 1.6 tiles, from 0.35 to 3.5 tiles.
    /// </summary>
    public static float GrownHeight(float metres) => Math.Clamp(0.85f * metres, 0.35f, 3.5f);

    /// <summary>How tall a name stands in the field: <see cref="GrownHeight"/> where it carries the grown mark, else <see cref="FieldHeight"/>.</summary>
    public static float HeightOf(string name) => name.EndsWith(HighMark + GrownMark, StringComparison.Ordinal) ? 3.7f : name.EndsWith(VastMark + GrownMark, StringComparison.Ordinal) ? 5.7f : name.EndsWith(KeeperMark + GrownMark, StringComparison.Ordinal) ? 1.3f : IsGrown(name) ? GrownHeight(MetresOf(name)) : FieldHeight(MetresOf(name));

    /// <summary>Raise when the field's baking changes, so cached field sprites are baked again.</summary>
    public const int BakeVersion = 1;

    public const int IdleFrames = CharacterSprites.IdleFrames;

    /// <summary>Frames of a facing's walk strip (plan 10 · F2): one stride over two tiles, as the people's.</summary>
    public const int WalkFrames = CharacterSprites.WalkFrames;

    /// <summary>Rows of the card under the Pokémon's lowest point: the outline's and the half texel the feet stand in.</summary>
    public const float FootRows = 1.5f;

    // Seen a little from above, as the people are
    private const float ViewPitchDeg = 24f;

    /// <summary>
    /// How tall a Pokémon stands in the field, in tiles, by its species' height in metres: the player is about 1.7
    /// tiles, so a Machop (0.8 m) comes to about half of that, and nothing is smaller than a fifth of a tile wide
    /// nor taller than the tallest card holds.
    /// </summary>
    public static float FieldHeight(float metres) => Math.Clamp(0.3f + 0.75f * metres, 0.4f, 1.9f);

    /// <summary>The card a Pokémon of that height in the field stands on: small under 0.7 tiles, big over 1.6.</summary>
    public static int ClassOf(float fieldHeight) => fieldHeight < 0.7f ? Small : fieldHeight <= 1.6f ? Medium
        // (a grown region's tall ones, plan 30 · FM6: no chibi height reaches past 1.9)
        : fieldHeight <= 1.9f ? Large : fieldHeight <= 2.85f ? Huge : Giant;

    /// <summary>
    /// The card a Pokémon stands on at a grown region's scale (plan 30 · FM6): the smallest whose height, less its foot
    /// and outline, holds it (a chibi height between 1.42 and 1.6 tiles is shrunk onto 48 to keep the cards as they were).
    /// </summary>
    public static int GrownClassOf(float fieldHeight)
    {
        foreach (int size in new[] { Medium, Large, Huge, Giant, Vast })
            if (fieldHeight < 0.7f && size == Medium) return Small;
            else if ((size - FootRows - 1f) / CharacterSprites.TexelsPerUnit >= fieldHeight) return size;
        return Vast;
    }

    /// <summary>A species' or a form's height in metres, from its data; half a metre for a name the data doesn't know.</summary>
    public static float MetresOf(string name)
    {
        // A shiny look stands as tall as its model (plan 09 · L1)
        name = PokemonPlatinumEngine.Models.PokemonLook.Base(ModelOf(name));
        if (PokemonDatabase.Get(name) is { } species) return species.Height;
        if (PokemonDatabase.SpeciesOfForm(name) is { } of) return of.Form(name)?.Height ?? of.Height;
        return 0.5f;
    }

    /// <summary>
    /// Makes whatever asks for a field sprite wait for the model instead of showing the stand-in: the harness sets
    /// it, so that two runs draw the same pictures.
    /// </summary>
    public static bool Patient { get; set; }

    public static string OverrideFolder { get; set; } = Path.Combine(AppContext.BaseDirectory, "overrides", "sprites", "pokemon");

    /// <summary>
    /// The folder a species' hand-drawn frames are read from (plan 16 · T14): the first pack's in use that has a folder
    /// for it, the latest pack first, else the game's own (<see cref="OverrideFolder"/>), whether or not it is there.
    /// </summary>
    internal static string DrawnFolder(string name)
    {
        string species = name.ToUpperInvariant();
        return Overrides.FindFolder(Overrides.FoldersFor(OverrideFolder, "sprites", "pokemon"), species) ?? Path.Combine(OverrideFolder, species);
    }

    /// <summary>One facing's frames, and how many rows of its first frame the Pokémon fills above the card's foot.</summary>
    internal sealed record Strip(CharacterSprites.Card[] Frames, int Size, int Rows);

    private static readonly Dictionary<(string Name, int Facing), Strip> Baked = new();
    private static readonly Dictionary<(string Name, int Facing), Strip> Walks = new();
    private static readonly Dictionary<int, RenderTexture2D> Targets = new();

    /// <summary>
    /// How many names' field sprites are held before the longest unasked for go (<c>docs/bug-hunt-2026-12-05.md</c>,
    /// 4.6): every species and form seen in the field had kept its four facings' cards, and their walk strips, on the
    /// graphics card for the session. Far more than a place shows at once: an outbreak's crowd of ten, a zone's kinds.
    /// </summary>
    public const int Kept = 64;

    /// <summary>For how many frames after it was last drawn or asked for a name's sprites are never let go.</summary>
    public const int FreshFrames = 300;

    private static readonly SpriteLedger Ledger = new(Kept, FreshFrames);

    /// <summary>How many names' sprites are held now.</summary>
    public static int Held => Ledger.Count;

    /// <summary>What lets a card go: its texture and its two materials' maps (a test hands a counter of its own).</summary>
    internal static Action<CharacterSprites.Card> Free { get; set; } = FreeCard;

    private static unsafe void FreeCard(CharacterSprites.Card card)
    {
        Gpu.Unload(card.Texture);
        // Never UnloadMaterial: it would free the shared shaders the materials point at
        Raylib.MemFree(card.Color.Maps);
        Raylib.MemFree(card.Depth.Maps);
    }

    /// <summary>
    /// A frame has passed: the sprites longest unasked for go, so that <see cref="Kept"/> names are held, never one
    /// drawn or asked for in the last <see cref="FreshFrames"/>. Call once a frame, before anything is drawn.
    /// </summary>
    public static void Service()
    {
        Ledger.Tick();
        foreach (var name in Ledger.Overflow()) Forget(name);
    }

    /// <summary>Lets go of a name's sprites, every facing's idle frames and walk strip; they are made again when next asked for.</summary>
    public static void Forget(string name)
    {
        for (int facing = 0; facing < 4; facing++)
        {
            if (Baked.Remove((name, facing), out var strip)) foreach (var card in strip.Frames) Free(card);
            if (Walks.Remove((name, facing), out var walk)) foreach (var card in walk.Frames) Free(card);
        }
        Ledger.Forget(name);
    }

    /// <summary>Holds a facing's frames (or its walk strip) under a name, as asked for just now.</summary>
    internal static void Hold(string name, int facing, Strip strip, bool walk)
    {
        var held = walk ? Walks : Baked;
        // A strip made again over one held frees the old one's cards
        if (held.TryGetValue((name, facing), out var old) && !ReferenceEquals(old, strip)) foreach (var card in old.Frames) Free(card);
        held[(name, facing)] = strip;
        Ledger.Keep(name);
    }

    /// <summary>A strip asked for: it is held a while longer.</summary>
    private static Strip? Asked(Dictionary<(string Name, int Facing), Strip> held, string name, int facing)
    {
        if (!held.TryGetValue((name, facing), out var strip)) return null;
        Ledger.Touch(name);
        return strip;
    }

    private static readonly SceneLighting StudioLight = new(Vector3.Normalize(new Vector3(-0.5f, 0.75f, 0.6f)),
        new Vector3(0.62f, 0.58f, 0.52f), new Vector3(0.6f, 0.62f, 0.7f), new Vector3(0.42f, 0.4f, 0.38f));

    /// <summary>A facing's frames if they are ready; null while they aren't (ask with <see cref="Prepare"/>).</summary>
    public static Strip? Get(string name, int facing) => Asked(Baked, name, facing);

    /// <summary>A facing's walk strip if it is ready (plan 10 · F2); null while it isn't (ask with <see cref="PrepareWalk"/>).</summary>
    public static Strip? GetWalk(string name, int facing) => Asked(Walks, name, facing);

    /// <summary>The walk frame a walker's stride shows: eight to a stride (two tiles), as the people's.</summary>
    public static int WalkFrameAt(float walkCycle) =>
        Math.Clamp((int)MathF.Floor((walkCycle - MathF.Floor(walkCycle)) * WalkFrames), 0, WalkFrames - 1);

    /// <summary>
    /// Makes a facing ready if it can be now: from an override or the cache, or baked once its model is built
    /// (asked for in the background meanwhile). Bakes only while <paramref name="bakes"/> is above nothing, and
    /// counts it down, so a frame bakes a facing or two at most. Call outside any texture mode.
    /// </summary>
    public static void Prepare(RenderContext context, string name, int facing, ref int bakes) => Prepare(context, name, facing, ref bakes, walk: false);

    /// <summary>
    /// Makes a facing's walk strip ready if it can be now (plan 10 · F2): asked for only once the Pokémon is seen on
    /// the move, and baked from an override, the cache or its model as the idle frames are, against the same bakes.
    /// </summary>
    public static void PrepareWalk(RenderContext context, string name, int facing, ref int bakes) => Prepare(context, name, facing, ref bakes, walk: true);

    private static void Prepare(RenderContext context, string name, int facing, ref int bakes, bool walk)
    {
        if (Asked(walk ? Walks : Baked, name, facing) != null) return;
        if (TryOverride(context, name, facing, walk) || TryLoad(context, name, facing, walk)) return;
        if (bakes <= 0 && !Patient) return;
        PokeModel model;
        if (Patient) model = PokemonModels.Get(ModelOf(name));
        else if (!PokemonModels.TryGet(ModelOf(name), out model))
        {
            PokemonModels.Request(ModelOf(name));
            return;
        }
        bakes--;
        var sheet = Bake(context, model, name, facing, walk);
        Keep(context, name, facing, sheet, walk);
        if (!PokemonSprites.CacheEnabled) return;
        string file = FileOf(name, facing, walk);
        string stem = Path.GetFileName(file)[..^(SignatureOf(name).Length + 4)];
        var png = PngWriter.Encode(sheet);
        CacheFolders.Write(file, stream => stream.Write(png), () => Directory.GetFiles(PokemonSprites.CacheFolder, stem + "*.png"), CacheFolders.Prunes);
    }

    /// <summary>
    /// Whether every facing of a species can be had without its model (plan 03 · D13): held already, drawn by hand,
    /// or baked on an earlier run. The start asks, so that it builds no model whose sprites are in the cache.
    /// </summary>
    public static bool Ready(string name)
    {
        for (int facing = 0; facing < 4; facing++)
        {
            if (Baked.ContainsKey((name, facing))) continue;
            // (a grown region's sprites are never drawn by hand: the hand-drawn frames are the chibi regions' size)
            if (IsGrown(name) && (!PokemonSprites.CacheEnabled || !File.Exists(FileOf(name, facing)))) return false;
            if (IsGrown(name)) continue;
            string folder = DrawnFolder(name);
            bool drawn = true;
            for (int f = 0; f < IdleFrames && drawn; f++) drawn = File.Exists(Path.Combine(folder, OverrideName(facing, f)));
            if (drawn) continue;
            if (!PokemonSprites.CacheEnabled || !File.Exists(FileOf(name, facing))) return false;
        }
        return true;
    }

    private static string SignatureOf(string name) => $"{PokemonModels.Signature(ModelOf(name))}{PokemonSprites.BakeVersion}{BakeVersion}";

    private static string FileOf(string name, int facing, bool walk = false)
    {
        var safe = new System.Text.StringBuilder();
        foreach (char c in name) safe.Append(char.IsLetterOrDigit(c) && c < 128 ? char.ToLowerInvariant(c) : '_');
        return Path.Combine(PokemonSprites.CacheFolder, $"{safe}-{(walk ? "fieldwalk" : "field")}-{facing}-{SignatureOf(name)}.png");
    }

    /// <summary>The name a hand-drawn frame is looked for under, in the species' folder: <c>down_idle_0.png</c>, <c>down_walk_0.png</c>.</summary>
    public static string OverrideName(int facing, int frame, bool walk = false) =>
        $"{(facing switch { 0 => "down", 1 => "right", 2 => "up", _ => "left" })}_{(walk ? "walk" : "idle")}_{frame}.png";

    private static bool TryOverride(RenderContext context, string name, int facing, bool walk)
    {
        if (!Overrides.Enabled || IsGrown(name)) return false;
        string folder = DrawnFolder(name);
        if (!Directory.Exists(folder)) return false;
        PixelCanvas? sheet = null;
        int frames = walk ? WalkFrames : IdleFrames;
        for (int f = 0; f < frames; f++)
        {
            string path = Path.Combine(folder, OverrideName(facing, f, walk));
            if (!File.Exists(path)) return false;
            var image = Raylib.LoadImage(path);
            try
            {
                if (image.Width != image.Height || image.Width is not (Small or Medium or Large)) return false;
                sheet ??= new PixelCanvas(image.Width * frames, image.Height);
                if (sheet.Height != image.Height) return false;
                sheet.Blit(PixelCanvas.FromImage(image), f * image.Width, 0);
            }
            finally
            {
                Raylib.UnloadImage(image);
            }
        }
        if (sheet == null) return false;
        Keep(context, name, facing, sheet, walk);
        return true;
    }

    private static bool TryLoad(RenderContext context, string name, int facing, bool walk)
    {
        if (!PokemonSprites.CacheEnabled) return false;
        string file = FileOf(name, facing, walk);
        if (!File.Exists(file)) return false;
        var image = Raylib.LoadImage(file);
        try
        {
            if (image.Width != image.Height * (walk ? WalkFrames : IdleFrames) || image.Height is not (Small or Medium or Large or Huge or Giant)) return false;
            Keep(context, name, facing, PixelCanvas.FromImage(image), walk);
            return true;
        }
        finally
        {
            Raylib.UnloadImage(image);
        }
    }

    /// <summary>Cuts a sheet of a facing's frames into cards and keeps them.</summary>
    private static void Keep(RenderContext context, string name, int facing, PixelCanvas sheet, bool walk)
    {
        int size = sheet.Height, count = walk ? WalkFrames : IdleFrames;
        var frames = new CharacterSprites.Card[count];
        for (int f = 0; f < count; f++) frames[f] = CharacterSprites.MakeCard(context, sheet.Crop(f * size, 0, size, size));
        Hold(name, facing, new Strip(frames, size, RowsFilled(sheet.Crop(0, 0, size, size))), walk);
    }

    /// <summary>How many rows above the foot the art reaches (its topmost opaque row), for whoever sits on it.</summary>
    internal static int RowsFilled(PixelCanvas card)
    {
        for (int y = 0; y < card.Height; y++)
            for (int x = 0; x < card.Width; x++)
                if (card.Get(x, y).A > 0) return Math.Max(1, (int)MathF.Round(card.Height - FootRows - y));
        return 1;
    }

    /// <summary>The idle frame a moment shows: two breaths, as the people's.</summary>
    public static int FrameAt(float time) => MathF.Sin(time * PokemonAnimation.Beat) > 0f ? 1 : 0;

    /// <summary>
    /// How a model is placed on a card of a facing: its scale, so it stands <see cref="FieldHeight"/> tall but fits
    /// the card in every facing, and how far above its rest point its lowest point is seen (no GPU calls).
    /// </summary>
    internal static (int Size, float Scale) Fit(PokeModel model, string name)
    {
        float maxY = float.MinValue, minY = float.MaxValue;
        foreach (var p in model.Mesh.Positions)
        {
            maxY = MathF.Max(maxY, p.Y);
            minY = MathF.Min(minY, p.Y);
        }
        if (maxY <= minY) return (Small, 1f);
        float height = HeightOf(name);
        int size = IsGrown(name) ? GrownClassOf(height) : ClassOf(height);
        float scale = height / (maxY - MathF.Min(0f, minY));

        // Shrunk until it fits the card from every side: half the card less the outline across, and the card less
        // its foot and outline from the lowest point up
        float pitch = ViewPitchDeg * MathF.PI / 180f;
        float halfWidth = (size / 2f - 1f) / CharacterSprites.TexelsPerUnit, tall = (size - FootRows - 1f) / CharacterSprites.TexelsPerUnit;
        for (int facing = 0; facing < 4; facing++)
        {
            var turn = Matrix4x4.CreateRotationY(facing * MathF.PI / 2f);
            float across = 0f, low = float.MaxValue, high = float.MinValue;
            foreach (var p in model.Mesh.Positions)
            {
                var q = Vector3.Transform(p, turn) * scale;
                float v = q.Y * MathF.Cos(pitch) - q.Z * MathF.Sin(pitch);
                across = MathF.Max(across, MathF.Abs(q.X));
                low = MathF.Min(low, v);
                high = MathF.Max(high, v);
            }
            float shrink = MathF.Min(across > halfWidth ? halfWidth / across : 1f, high - MathF.Min(low, 0f) > tall ? tall / (high - MathF.Min(low, 0f)) : 1f);
            scale *= shrink;
        }
        return (size, scale);
    }

    /// <summary>
    /// Frame <paramref name="frame"/> of a walk strip (plan 10 · F2): the stride at that eighth of it, the idle held
    /// a quarter of the way through its breath (the first idle frame's), so the strip changes only by the walk.
    /// </summary>
    internal static PokePose WalkPose(PokeModel model, int frame) => new()
    {
        Time = 0.25f * MathF.Tau / PokemonAnimation.Beat / MathF.Max(0.1f, model.Tempo),
        Walk = frame / (float)WalkFrames,
        Moving = 1f
    };

    /// <summary>Renders a facing's idle frames (or its walk strip) side by side, outlined. Call outside any texture mode.</summary>
    internal static PixelCanvas Bake(RenderContext context, PokeModel model, string name, int facing, bool walk = false)
    {
        context.EnsureLoaded();
        var (size, scale) = Fit(model, name);
        if (!Targets.TryGetValue(size, out var target)) Targets[size] = target = Gpu.Target(size, size, "sprites");

        float yaw = facing * MathF.PI / 2f;
        var root = Matrix4x4.CreateScale(scale) * Matrix4x4.CreateRotationY(yaw);
        float pitch = ViewPitchDeg * MathF.PI / 180f;

        // The lowest point seen sits on the foot row: the rest point (the ground) unless something reaches lower
        float low = 0f;
        foreach (var p in model.Mesh.Positions)
        {
            var q = Vector3.Transform(p, root);
            low = MathF.Min(low, q.Y * MathF.Cos(pitch) - q.Z * MathF.Sin(pitch));
        }
        float units = size / (float)CharacterSprites.TexelsPerUnit;
        float centre = units / 2f - FootRows / CharacterSprites.TexelsPerUnit + low;
        var up = new Vector3(0, MathF.Cos(pitch), -MathF.Sin(pitch));
        var look = up * centre;
        var camera = new Camera3D(look + new Vector3(0, MathF.Sin(pitch), MathF.Cos(pitch)) * 20f, look, Vector3.UnitY, units, CameraProjection.Orthographic);

        int count = walk ? WalkFrames : IdleFrames;
        var sheet = new PixelCanvas(size * count, size);
        var shaders = context.Shaders;
        for (int f = 0; f < count; f++)
        {
            // Breathed out, then in: a quarter and three quarters of the idle's beat; a walk's frames an eighth of a stride apart
            var pose = walk ? WalkPose(model, f) : new PokePose { Time = (f == 0 ? 0.25f : 0.75f) * MathF.Tau / PokemonAnimation.Beat / MathF.Max(0.1f, model.Tempo) };
            Raylib.BeginTextureMode(target);
            Raylib.ClearBackground(new Color(0, 0, 0, 0));
            Rlgl.SetClipPlanes(1.0, 60.0);
            Raylib.BeginMode3D(camera);
            shaders.SetLighting(Matrix4x4.Identity, StudioLight, camera.Position, 1f);
            shaders.SetCharacterStyle(shadowStrength: 0f, rimStrength: 0.2f);
            shaders.SetStudio();
            Rlgl.DisableBackfaceCulling();
            PokemonRenderer.Draw(context, model, pose, root, CharacterPass.Color);
            Rlgl.EnableBackfaceCulling();
            Raylib.EndMode3D();
            Raylib.EndTextureMode();
            Rlgl.SetClipPlanes(0.01, 1000.0);

            var image = Raylib.LoadImageFromTexture(target.Texture);
            Raylib.ImageFlipVertical(ref image);
            var canvas = PixelCanvas.FromImage(image);
            Raylib.UnloadImage(image);
            canvas.OutlinePass(innerSeams: false);
            sheet.Blit(canvas, f * size, 0);
        }
        return sheet;
    }

    /// <summary>
    /// Every facing's frames of a species side by side, enlarged without filtering (the harness's boards). Bakes
    /// what isn't baked; call outside any texture mode.
    /// </summary>
    internal static Image Sheet(RenderContext context, string name, int scale)
    {
        var model = PokemonModels.Get(ModelOf(name));
        PixelCanvas? all = null;
        for (int facing = 0; facing < 4; facing++)
        {
            var sheet = Bake(context, model, name, facing);
            all ??= new PixelCanvas(sheet.Width * 4, sheet.Height);
            all.Blit(sheet, facing * sheet.Width, 0);
        }
        return all!.ToImage(scale);
    }

    /// <summary>
    /// Every facing's walk strip of a species, a facing to a row, enlarged without filtering (the harness's
    /// <c>97_field_walk_</c> boards, plan 10 · F2). Call outside any texture mode.
    /// </summary>
    internal static Image WalkSheet(RenderContext context, string name, int scale)
    {
        var model = PokemonModels.Get(ModelOf(name));
        PixelCanvas? all = null;
        for (int facing = 0; facing < 4; facing++)
        {
            var sheet = Bake(context, model, name, facing, walk: true);
            all ??= new PixelCanvas(sheet.Width, sheet.Height * 4);
            all.Blit(sheet, 0, facing * sheet.Height);
        }
        return all!.ToImage(scale);
    }
}
