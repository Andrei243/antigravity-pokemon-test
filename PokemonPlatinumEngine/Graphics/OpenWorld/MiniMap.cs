using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Numerics;
using System.Threading.Tasks;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI.Kit;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>What the little map's light and air are this frame.</summary>
internal readonly record struct MiniMapAir(float Hour, FieldWeather Weather, float UnderRock, double Time, bool Still, float LookYaw);

/// <summary>
/// The little relief map's picture (2027-01-02; style guide, "Open world", "The little map"): the land of an open map
/// round the player as a model that stands in the round, lit by the hour's sun with its own shadows, with the clouds
/// going over it, in a rim of the region's own pattern that turns with the compass. The land is painted a chunk at a time
/// by <see cref="MiniMapArt"/> on a worker into three square sheets that lap round (<see cref="Side"/> chunks a side), and
/// the shader walks each of the disc's rays down to it. The picture's alone: nothing of the rules, the save or a recording
/// reads it, and a game with no window never makes one.
/// </summary>
internal sealed unsafe class MiniMap
{
    /// <summary>The sheets' side in chunks, and in metres.</summary>
    public const int Side = 16, LapMetres = Side * MiniMapArt.ChunkMetres;

    private const int SheetTexels = Side * MiniMapArt.Texels;

    /// <summary>How many pages go onto the card in a frame at most, and how many the worker paints at a time.</summary>
    private const int PagesAFrame = 4, PagesAtOnce = 6;

    private readonly record struct Key(int X, int Z, int Band, Season? Season);

    private sealed class Slot
    {
        public Key? Wanted;
        public Key? Painted;
        public bool Asked;
    }

    private readonly Slot[] slots = new Slot[Side * Side];
    private readonly ConcurrentQueue<(OpenMap Map, Key Key, MiniMapPage Page)> done = new();
    private Task? worker;
    private OpenMap? map;
    private volatile MiniMapThings? things;
    private Texture2D colours, heights, marks, ribbon;
    private (int Width, int Height) ribbonSize;
    private Color rimEdge;
    private bool loaded;
    private Shader shader;

    /// <summary>Under rock: the storey the player is on, three metres to one; null in the open.</summary>
    private int? storey;

    /// <summary>The sheets' pages painted so far, and those in view still to come (what the harness prints).</summary>
    public int Painted { get; private set; }
    public int Waiting { get; private set; }

    private const int OpenSky = int.MinValue;
    private const float Storey = 3f;

    public MiniMap()
    {
        for (int i = 0; i < slots.Length; i++) slots[i] = new Slot();
    }

    private static Texture2D Sheet(PixelFormat format)
    {
        var sheet = new Texture2D { Id = Gpu.RawTexture(SheetTexels, SheetTexels, format, "minimap"), Width = SheetTexels, Height = SheetTexels, Mipmaps = 1, Format = format };
        Raylib.SetTextureFilter(sheet, TextureFilter.Bilinear);
        Raylib.SetTextureWrap(sheet, TextureWrap.Repeat);
        return sheet;
    }

    private void EnsureLoaded()
    {
        if (loaded) return;
        colours = Sheet(PixelFormat.UncompressedR8G8B8A8);
        heights = Sheet(PixelFormat.UncompressedR32);
        marks = Sheet(PixelFormat.UncompressedR8G8B8A8);
        if (shader.Id == 0) shader = Gpu.ShaderFrom(Vertex, Fragment, "minimap");
        loaded = true;
    }

    private void Use(OpenMap next)
    {
        if (ReferenceEquals(map, next)) return;
        map = next;
        things = null;
        storey = null;
        foreach (var slot in slots) (slot.Wanted, slot.Painted, slot.Asked) = (null, null, false);
        while (done.TryDequeue(out _)) { }
        if (ribbon.Id != 0) Gpu.Unload(ribbon);
        var (texels, w, h) = MiniMapArt.PaintRibbon(next.Name, next.Region);
        rimEdge = MiniMapArt.RibbonOf(next.Name, next.Region).Edge;
        fixed (Color* data = texels)
            ribbon = Gpu.TextureFromImage(new Image { Data = data, Width = w, Height = h, Mipmaps = 1, Format = PixelFormat.UncompressedR8G8B8A8 }, "minimap");
        Raylib.SetTextureFilter(ribbon, TextureFilter.Bilinear);
        Raylib.SetTextureWrap(ribbon, TextureWrap.Repeat);
        ribbonSize = (w, h);
    }

    /// <summary>Keeps the land in the disc's view painted: the nearest first, a few pages a frame.</summary>
    public void Keep(OpenMap next, in MiniMapView view, float underRock)
    {
        EnsureLoaded();
        Use(next);
        var season = next.Land?.Season;
        // The storey changes only once the feet are well on the next one
        if (underRock < 0.5f) storey = null;
        else if (storey is not { } on || MathF.Abs(view.Feet.Y - on * Storey) > Storey * 0.8f) storey = (int)MathF.Round(view.Feet.Y / Storey);
        int band = storey ?? OpenSky;

        for (int n = 0; n < PagesAFrame && done.TryDequeue(out var page); n++)
        {
            if (!ReferenceEquals(page.Map, map)) { n--; continue; }
            var slot = slots[SlotOf(page.Key.X, page.Key.Z)];
            if (slot.Wanted != page.Key) { n--; continue; }
            Lay(page.Key.X, page.Key.Z, page.Page);
            slot.Painted = page.Key;
            slot.Asked = false;
            Painted++;
        }

        var middle = view.Middle;
        float reach = MathF.Min(view.Reach / MiniMapView.Sine + 30f, (Side / 2 - 1) * MiniMapArt.ChunkMetres);
        int cx = (int)MathF.Floor(middle.X / MiniMapArt.ChunkMetres), cz = (int)MathF.Floor(middle.Y / MiniMapArt.ChunkMetres);
        int across = (int)MathF.Ceiling(reach / MiniMapArt.ChunkMetres);
        var wanted = new List<(float Far, Key Key)>();
        for (int dz = -across; dz <= across; dz++)
            for (int dx = -across; dx <= across; dx++)
            {
                var at = new Vector2((cx + dx + 0.5f) * MiniMapArt.ChunkMetres, (cz + dz + 0.5f) * MiniMapArt.ChunkMetres);
                float far = Vector2.Distance(at, middle);
                if (far > reach + MiniMapArt.ChunkMetres * 0.71f) continue;
                var key = new Key(cx + dx, cz + dz, band, season);
                var slot = slots[SlotOf(key.X, key.Z)];
                if (slot.Wanted != key)
                {
                    // Another place's page is cleared at once; the same place on another storey stays until the new one is painted
                    if (slot.Painted is not { } old || old.X != key.X || old.Z != key.Z) Lay(key.X, key.Z, Blank(view.Feet.Y));
                    (slot.Wanted, slot.Asked) = (key, false);
                }
                if (slot.Painted != key && !slot.Asked) wanted.Add((far, key));
            }
        Waiting = wanted.Count;
        if (wanted.Count == 0 || worker is { IsCompleted: false }) return;
        wanted.Sort((a, b) => a.Far.CompareTo(b.Far));
        var todo = new List<Key>();
        for (int i = 0; i < wanted.Count && i < PagesAtOnce; i++)
        {
            todo.Add(wanted[i].Key);
            slots[SlotOf(wanted[i].Key.X, wanted[i].Key.Z)].Asked = true;
        }
        var of = next;
        float level = view.Feet.Y;
        worker = Task.Run(() =>
        {
            var on = things;
            if (on == null && ReferenceEquals(of, map)) things = on = MiniMapThings.Of(of);
            foreach (var key in todo) done.Enqueue((of, key, Paint(of, key, on, level)));
        });
    }

    private static MiniMapPage Paint(OpenMap of, Key key, MiniMapThings? on, float level)
    {
        float? ceiling = key.Band == OpenSky ? null : key.Band * Storey + 3.6f;
        try
        {
            return MiniMapArt.Paint(ReadChunk(of.Land, key), key.X, key.Z, on, ceiling, level);
        }
        catch (Exception e) when (e is IOException or InvalidDataException)
        {
            Core.Diagnostics.Log.Warn($"the little map can't read chunk {key.X},{key.Z} of {of.Name}: {e.Message}");
            return MiniMapArt.Paint(null, key.X, key.Z, null, null, level);
        }
    }

    // (read from the file each time: the land's own table of chunks is the game's thread's)
    private static BakedChunk? ReadChunk(BakedRegion? land, Key key)
    {
        if (land == null || !land.Has(key.X, key.Z)) return null;
        using var stream = File.OpenRead(Path.Combine(land.Folder, BakedChunk.FileName(key.X, key.Z, 0)));
        var chunk = BakedChunk.Read(stream);
        return key.Season is { } s && land.HasSeason(s, key.X, key.Z) ? BakedSeasonCovers.Apply(land.Folder, chunk, s) : chunk;
    }

    private static int SlotOf(int x, int z) => Lap(z) * Side + Lap(x);
    private static int Lap(int c) => ((c % Side) + Side) % Side;

    private MiniMapPage? blank;
    private float blankLevel = float.NaN;

    private MiniMapPage Blank(float level)
    {
        if (blank != null && MathF.Abs(level - blankLevel) < 2f) return blank;
        blankLevel = level;
        return blank = MiniMapArt.Paint(null, 0, 0, null, null, level);
    }

    private void Lay(int x, int z, MiniMapPage page)
    {
        const int T = MiniMapArt.Texels;
        var at = new Rectangle(Lap(x) * T, Lap(z) * T, T, T);
        fixed (Color* c = page.Colours) Raylib.UpdateTextureRec(colours, at, c);
        fixed (float* h = page.Heights) Raylib.UpdateTextureRec(heights, at, h);
        fixed (Color* m = page.Marks) Raylib.UpdateTextureRec(marks, at, m);
    }

    /// <summary>How thick the rim is, in shares of the disc's radius.</summary>
    public const float Rim = 0.15f;

    /// <summary>The disc drawn round <paramref name="at"/>, in layout units, in the 2D pass.</summary>
    public void Draw(Vector2 at, float radius, in MiniMapView view, in MiniMapAir air, float shown)
    {
        if (!loaded || map == null || shown <= 0f) return;
        Rlgl.DrawRenderBatchActive();
        Raylib.BeginShaderMode(shader);
        void F(string name, float v) => Raylib.SetShaderValue(shader, FieldShaders.Location(shader, name), v, ShaderUniformDataType.Float);
        void V2(string name, Vector2 v) => Raylib.SetShaderValue(shader, FieldShaders.Location(shader, name), v, ShaderUniformDataType.Vec2);
        void V3(string name, Vector3 v) => Raylib.SetShaderValue(shader, FieldShaders.Location(shader, name), v, ShaderUniformDataType.Vec3);
        static float Mod(float v) => v - MathF.Floor(v / LapMetres) * LapMetres;

        var light = MiniMapLight.Of(air);
        var middle = view.Middle;
        F("radius", radius);
        F("rim", Rim);
        F("pixel", 1f / UiShapes.PixelScale);
        F("shown", shown);
        V2("middle", new Vector2(Mod(middle.X), Mod(middle.Y)));
        V2("forward", view.Forward);
        F("reach", view.Reach);
        F("feet", view.Feet.Y);
        F("high", view.High);
        F("low", view.Low);
        F("time", air.Still ? 0f : (float)(air.Time % 3600.0));
        F("motion", air.Still ? 0f : 1f);
        V3("sun", light.Sun);
        V3("sunColour", light.SunColour);
        V3("skyColour", light.SkyColour);
        V3("haze", light.Haze);
        F("night", light.Night);
        F("clouds", light.Clouds);
        F("rain", light.Rain);
        F("snow", light.Snow);
        F("cave", air.UnderRock);
        V2("player", view.On(view.Feet));
        float look = view.Turn(air.LookYaw);
        V2("look", new Vector2(MathF.Sin(look), -MathF.Cos(look)));
        // North is a yaw of half a turn: how far round the rim it stands from the top
        F("north", view.Turn(MathF.PI));
        V2("stitches", new Vector2(ribbonSize.Width, ribbonSize.Height));
        // As many repeats as keep a stitch square
        F("repeats", MathF.Max(1f, MathF.Round(MathF.Tau * (1f + Rim / 2f) / (Rim * 0.72f / ribbonSize.Height) / ribbonSize.Width)));
        V3("edge", new Vector3(rimEdge.R, rimEdge.G, rimEdge.B) / 255f);
        Raylib.SetShaderValueTexture(shader, FieldShaders.Location(shader, "colourMap"), colours);
        Raylib.SetShaderValueTexture(shader, FieldShaders.Location(shader, "heightMap"), heights);
        Raylib.SetShaderValueTexture(shader, FieldShaders.Location(shader, "markMap"), marks);
        Raylib.SetShaderValueTexture(shader, FieldShaders.Location(shader, "ribbon"), ribbon);

        float h = radius * (1f + Rim) + radius * 0.16f;
        Rlgl.Begin(DrawMode.Quads);
        Rlgl.Color4ub(255, 255, 255, 255);
        Rlgl.TexCoord2f(-h, -h); Rlgl.Vertex2f(at.X - h, at.Y - h);
        Rlgl.TexCoord2f(-h, h); Rlgl.Vertex2f(at.X - h, at.Y + h);
        Rlgl.TexCoord2f(h, h); Rlgl.Vertex2f(at.X + h, at.Y + h);
        Rlgl.TexCoord2f(h, -h); Rlgl.Vertex2f(at.X + h, at.Y - h);
        Rlgl.End();
        Rlgl.DrawRenderBatchActive();
        Raylib.EndShaderMode();
    }

    /// <summary>Lets the sheets go (the map's picture is painted again when next asked for).</summary>
    public void Unload()
    {
        if (!loaded) return;
        Gpu.UnloadRawTexture(colours.Id);
        Gpu.UnloadRawTexture(heights.Id);
        Gpu.UnloadRawTexture(marks.Id);
        if (ribbon.Id != 0) Gpu.Unload(ribbon);
        ribbon = default;
        loaded = false;
        map = null;
    }

    private const string Vertex = @"#version 330
in vec3 vertexPosition;
in vec2 vertexTexCoord;
uniform mat4 mvp;
out vec2 local;
void main() { local = vertexTexCoord; gl_Position = mvp * vec4(vertexPosition, 1.0); }";

    private const string Fragment = @"#version 330
in vec2 local;
uniform sampler2D colourMap;
uniform sampler2D heightMap;
uniform sampler2D markMap;
uniform sampler2D ribbon;
uniform float radius, rim, pixel, shown;
uniform vec2 middle, forward;
uniform float reach, feet, high, low, time, motion;
uniform vec3 sun, sunColour, skyColour, haze;
uniform float night, clouds, rain, snow, cave;
uniform vec2 player, look;
uniform float north;
uniform vec2 stitches;
uniform float repeats;
uniform vec3 edge;
out vec4 finalColor;

const float LAP = 512.0;
const float SINE = 0.829, COSINE = 0.559;

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p)
{
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

float raw(vec2 at) { return textureLod(heightMap, at / LAP, 0.0).r; }
float squash(float over) { return over >= 0.0 ? high * (1.0 - exp(-over / high)) : -low * (1.0 - exp(over / low)); }
float height(vec2 at) { return squash(raw(at) - feet); }

vec3 land(vec2 p)
{
    vec2 right = vec2(-forward.y, forward.x);
    vec2 ground = middle + right * (p.x * reach) + forward * (-p.y * reach / SINE);
    vec2 back = forward * (COSINE / SINE);

    // Down the ray until it meets the land
    const int STEPS = 44;
    float top = high, stride = (high + low) / float(STEPS);
    float above = top, under = -low;
    for (int k = 1; k <= STEPS; k++)
    {
        float h = top - stride * float(k);
        if (height(ground - back * h) >= h) { under = h; above = h + stride; break; }
    }
    for (int k = 0; k < 5; k++)
    {
        float h = (above + under) * 0.5;
        if (height(ground - back * h) >= h) under = h; else above = h;
    }
    vec2 at = ground - back * under;
    float here = under;

    vec4 mark = textureLod(markMap, at / LAP, 0.0);
    vec3 colour = textureLod(colourMap, at / LAP, 0.0).rgb;
    float y = raw(at);
    float E = max(0.9, reach * 0.012);
    vec3 n = normalize(vec3(raw(at - vec2(E, 0)) - raw(at + vec2(E, 0)), 2.0 * E, raw(at - vec2(0, E)) - raw(at + vec2(0, E))));
    float water = smoothstep(0.05, 0.10, mark.r);
    float built = smoothstep(0.85, 0.95, mark.b);

    // A wall: pale plaster under its roof where it faces whoever looks, with its windows lit after dark
    float front = smoothstep(0.10, 0.45, dot(normalize(n.xz + vec2(1e-5)), -forward));
    float wall = built * mark.g * (1.0 - smoothstep(0.42, 0.62, n.y)) * front;
    // (a crown of leaves and the far side of a roof are no cliffs: they take the sky's light)
    n = normalize(n + vec3(0.0, 0.7 * step(0.1, mark.b) * (1.0 - wall), 0.0));
    colour = mix(colour, vec3(0.95, 0.90, 0.80), wall * 0.85);
    // Bare rock where the land itself is steep
    float cliff = (1.0 - step(0.1, mark.b)) * (1.0 - water) * (1.0 - smoothstep(0.50, 0.72, n.y));
    colour = mix(colour, vec3(0.62, 0.57, 0.53), cliff * 0.7);

    // Lines of one height, as on a walker's map
    float slope = sqrt(max(0.0, 1.0 - n.y * n.y)) / max(n.y, 0.05);
    float line = abs(fract(y / 10.0 + 0.5) - 0.5) * 10.0 / max(slope, 0.05);
    float wide = reach / radius * 0.9;
    colour *= 1.0 - 0.16 * (1.0 - smoothstep(wide * 0.5, wide * 1.3, line)) * smoothstep(0.05, 0.12, slope) * (1.0 - step(0.1, mark.b)) * (1.0 - water) * (1.0 - cave);

    // The sun's own shadow over the model, and the dark of its hollows
    float lit = 1.0;
    vec2 toward = normalize(sun.xz + vec2(1e-4, 0.0));
    float climb = sun.y / max(length(sun.xz), 0.05);
    for (int k = 1; k <= 12; k++)
    {
        float d = reach * 0.016 * float(k) * (1.0 + 0.09 * float(k));
        float over = height(at + toward * d) - (here + 0.25 + d * climb);
        lit = min(lit, 1.0 - clamp(over * 1.6, 0.0, 1.0));
    }
    float w = reach * 0.035;
    float round_ = (height(at + vec2(w, 0)) + height(at - vec2(w, 0)) + height(at + vec2(0, w)) + height(at - vec2(0, w))) * 0.25 - here;
    float hollow = clamp(1.0 - round_ * 0.11, 0.55, 1.12);

    // Water is level, moves and glitters
    if (water > 0.0)
    {
        float t = time * 0.8;
        float ripple = noise(at * 0.55 + vec2(t, t * 0.6)) + noise(at * 0.8 - vec2(t * 0.7, -t));
        vec3 wet = colour * (0.94 + 0.10 * ripple);
        wet += vec3(0.55, 0.62, 0.62) * smoothstep(1.52, 1.72, ripple) * (1.0 - night * 0.6);
        float shore = (1.0 - smoothstep(0.11, 0.20, mark.r)) * (0.55 + 0.45 * sin(time * 1.4 + noise(at * 0.3) * 9.0));
        wet = mix(wet, vec3(0.97), shore * 0.55);
        colour = mix(colour, wet, water);
        n = normalize(mix(n, vec3(0, 1, 0), water));
    }

    float cloud = clouds * smoothstep(0.50, 0.74, noise((at + vec2(time * 3.2, time * 1.3)) / 46.0) * 0.65 + noise((at + vec2(time * 3.2, time * 1.3)) / 19.0) * 0.35);
    float bright = max(dot(n, sun), 0.0) * lit * (1.0 - 0.45 * cloud);
    vec3 shade = skyColour * mix(0.62 + 0.38 * n.y, 0.92, max(wall, cliff * 0.6)) * max(hollow, 0.72 * max(wall, cliff)) + sunColour * min(bright, 1.0 - 0.45 * cliff);
    colour *= shade;

    // Lamplight in the windows, and round the houses a little of it on the ground
    float lamp = night * (wall * 1.0 + built * mark.g * 0.10);
    colour += vec3(1.0, 0.72, 0.34) * lamp;
    if (night > 0.01)
    {
        float near = 0.0;
        for (int k = 0; k < 6; k++) { float a = float(k) * 1.0472; near += textureLod(markMap, (at + vec2(cos(a), sin(a)) * 3.2) / LAP, 0.0).g; }
        colour += vec3(1.0, 0.66, 0.30) * night * 0.16 * near / 6.0 * (1.0 - built);
    }

    // Nothing baked there: the mist beyond the map
    colour = mix(haze * 0.94, colour, mark.a);
    return colour;
}

void main()
{
    vec2 p = local / radius;
    float r = length(p), px = pixel / radius;
    float outer = 1.0 + rim;
    vec4 result = vec4(0.0);

    // Its shadow on the picture behind
    float drop = length(p - vec2(0.0, 0.035));
    result = vec4(0.03, 0.05, 0.12, 0.42 * (1.0 - smoothstep(outer - 0.02, outer + 0.13, drop)));

    if (r < 1.0 + px)
    {
        vec3 colour = land(p);
        // Further up is further off: the air over there
        colour = mix(colour, haze, 0.50 * smoothstep(0.30, 1.05, -p.y) * (1.0 - cave));
        // What the camera looks at, and a ring that goes out from the player now and then
        vec2 q = p - player;
        float far = length(q);
        float facing = dot(q / max(far, 1e-3), look);
        colour += vec3(0.30, 0.28, 0.20) * smoothstep(0.84, 0.90, facing) * (1.0 - smoothstep(0.08, 0.95, far)) * (0.75 - 0.25 * night);
        float beat = fract(time / 4.5);
        colour += vec3(0.35) * motion * (1.0 - beat) * (1.0 - beat) * (1.0 - smoothstep(0.0, 0.022, abs(far - beat * 1.3)));
        // What falls
        if (rain > 0.0)
        {
            vec2 c = vec2(p.x * 34.0 + p.y * 7.0, p.y * 7.0 - time * 7.0);
            float drop_ = step(0.80, hash(floor(c))) * (1.0 - smoothstep(0.10, 0.22, abs(fract(c.x) - 0.5)));
            colour = mix(colour, vec3(0.78, 0.86, 0.96), rain * 0.34 * drop_);
        }
        if (snow > 0.0)
        {
            for (int k = 0; k < 2; k++)
            {
                float s = 11.0 + 6.0 * float(k);
                vec2 c = p * s + vec2(sin(time * 0.6 + p.y * 3.0) * 0.5, -time * (1.1 + 0.5 * float(k)));
                vec2 cell = floor(c), f = fract(c) - 0.5 - (vec2(hash(cell + 3.1), hash(cell + 7.7)) - 0.5) * 0.6;
                colour = mix(colour, vec3(1.0), snow * 0.85 * step(0.55, hash(cell)) * (1.0 - smoothstep(0.07, 0.14, length(f))));
            }
        }
        // Under the rim's own shade, and glass over all of it
        colour *= 1.0 - 0.42 * smoothstep(0.86, 1.0, r);
        float glass = smoothstep(0.99, 0.90, r) * smoothstep(0.66, 0.90, r) * smoothstep(0.55, 0.95, dot(normalize(p + 1e-5), normalize(vec2(-0.55, -0.83))));
        colour = mix(colour, vec3(1.0), 0.22 * glass);
        float in_ = 1.0 - smoothstep(1.0 - px, 1.0 + px, r);
        result = mix(result, vec4(colour, 1.0), in_);
    }

    if (r > 1.0 - px && r < outer + px)
    {
        float v = (r - 1.0) / rim;
        float turn = atan(p.x, -p.y) - north;
        float light = 0.80 + 0.34 * dot(normalize(p), normalize(vec2(-0.5, -0.86)));
        // The ribbon between two bands of metal
        vec2 st = vec2(turn / 6.2831853 * repeats * stitches.x, clamp((v - 0.14) / 0.72, 0.0, 1.0) * stitches.y);
        vec2 per = vec2(repeats * stitches.x / (6.2831853 * r * radius), stitches.y / (0.72 * rim * radius)) * pixel;
        vec2 seam = floor(st + 0.5);
        st = seam + clamp((st - seam) / per, -0.5, 0.5);
        vec3 cloth = textureLod(ribbon, st / stitches, 0.0).rgb * (0.80 + 0.30 * sin(clamp((v - 0.14) / 0.72, 0.0, 1.0) * 3.14159)) * (0.90 + 0.10 * light);
        vec3 metal = edge * light * 1.12 + vec3(0.30) * pow(max(light - 0.84, 0.0) * 3.4, 2.0);
        float fabric = smoothstep(0.12, 0.15, v) * (1.0 - smoothstep(0.85, 0.88, v));
        vec3 colour = mix(metal, cloth, fabric);
        colour *= 1.0 - 0.45 * (1.0 - smoothstep(0.0, 0.05, abs(v - 0.14))) - 0.45 * (1.0 - smoothstep(0.0, 0.05, abs(v - 0.86)));
        colour *= mix(1.0, 0.62, night * 0.7);
        float on = smoothstep(1.0 - px, 1.0 + px, r) * (1.0 - smoothstep(outer - px, outer + px, r));
        result = mix(result, vec4(colour, 1.0), on);
    }
    finalColor = vec4(result.rgb, result.a * shown);
}";
}

/// <summary>The little map's light: the hour's sun (or its moon), the sky's own share, the air far off and what falls. GPU-free.</summary>
internal readonly record struct MiniMapLight(Vector3 Sun, Vector3 SunColour, Vector3 SkyColour, Vector3 Haze, float Night, float Clouds, float Rain, float Snow)
{
    public static MiniMapLight Of(in MiniMapAir air)
    {
        float hour = air.Hour;
        // East in the morning, south at noon, west in the evening; by night a moon that goes the same way
        float day = Math.Clamp((hour - 5.5f) / 14f, 0f, 1f);
        bool up = hour is > 5.5f and < 19.5f;
        float along = up ? day : ((hour + 24f - 19.5f) % 24f) / 10f;
        float bearing = MathF.PI * along;
        float tall = 0.50f + 0.62f * MathF.Sin(MathF.PI * along);
        var sun = Vector3.Normalize(new Vector3(MathF.Cos(bearing), tall, 0.25f + 0.55f * MathF.Sin(bearing)));
        float night = 1f - Smooth(5f, 7f, hour) * (1f - Smooth(18.6f, 20.6f, hour));
        float gold = MathF.Max(1f - MathF.Abs(hour - 6.6f) / 1.5f, 1f - MathF.Abs(hour - 18.6f) / 1.7f);
        gold = Math.Clamp(gold, 0f, 1f);
        var sunColour = Vector3.Lerp(new Vector3(0.72f, 0.68f, 0.58f), new Vector3(0.95f, 0.58f, 0.34f), gold);
        var sky = Vector3.Lerp(new Vector3(0.56f, 0.60f, 0.64f), new Vector3(0.56f, 0.50f, 0.58f), gold);
        var haze = Vector3.Lerp(new Vector3(0.80f, 0.90f, 0.98f), new Vector3(0.98f, 0.76f, 0.60f), gold);
        sunColour = Vector3.Lerp(sunColour, new Vector3(0.20f, 0.26f, 0.42f), night);
        sky = Vector3.Lerp(sky, new Vector3(0.24f, 0.30f, 0.50f), night);
        haze = Vector3.Lerp(haze, new Vector3(0.12f, 0.16f, 0.32f), night);

        float rain = air.Weather switch
        {
            FieldWeather.Rain => 0.8f,
            FieldWeather.HeavyRain or FieldWeather.Thunderstorm => 1f,
            _ => 0f
        };
        float snow = air.Weather is FieldWeather.Snow ? 0.7f : air.Weather is FieldWeather.HeavySnow or FieldWeather.Blizzard ? 1f : 0f;
        float grey = MathF.Max(rain * 0.7f, snow * 0.5f);
        float mean = (sunColour.X + sunColour.Y + sunColour.Z) / 3f;
        sunColour = Vector3.Lerp(sunColour, new Vector3(mean * 0.45f), grey);
        haze = Vector3.Lerp(haze, new Vector3(0.66f, 0.70f, 0.76f) * (1f - 0.7f * night), grey);
        float open = 1f - Math.Clamp(air.UnderRock, 0f, 1f);
        // Under rock a lamp from over the player's shoulder, the same by day and night
        sun = Vector3.Normalize(Vector3.Lerp(new Vector3(-0.35f, 1.0f, -0.35f), sun, open));
        sunColour = Vector3.Lerp(new Vector3(0.74f, 0.64f, 0.48f), sunColour, open);
        sky = Vector3.Lerp(new Vector3(0.40f, 0.38f, 0.44f), sky, open);
        return new MiniMapLight(sun, sunColour, sky, haze, night * open, (air.Weather == FieldWeather.Clear ? 0.8f : 0.5f) * open, rain * open, snow * open);
    }

    private static float Smooth(float from, float to, float x)
    {
        float t = Math.Clamp((x - from) / (to - from), 0f, 1f);
        return t * t * (3f - 2f * t);
    }
}
