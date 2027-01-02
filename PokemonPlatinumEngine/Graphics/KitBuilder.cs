using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Builds field geometry on the pixel grid: boxes and upright cards measured in texels (1/32 of a tile across,
/// 1/32 of a screen row upward), each visible face showing a piece of art painted for it at exactly that size
/// in the map's <see cref="ArtSheet"/>. Texture coordinates are kept in texels until <see cref="Finish"/>.
/// No GPU calls, so tests can build with it.
/// </summary>
internal sealed class KitBuilder
{
    /// <summary>One texel in world units.</summary>
    public const float Texel = 1f / GroundBaker.ArtTile;

    /// <summary>
    /// South faces are lit as if they leaned back a little: they are the face of every building and piece of
    /// furniture, and a true vertical wall would sit in half shade under the high sun.
    /// </summary>
    public static readonly Vector3 FrontNormal = Vector3.Normalize(new Vector3(0f, 0.3f, 1f));

    /// <summary>Upright sprites take light like the ground they stand on.</summary>
    public static readonly Vector3 CardNormal = Vector3.Normalize(new Vector3(0f, 0.8f, 0.6f));

    public ArtSheet Sheet { get; }

    /// <summary>World height of one screen row (see <see cref="MapScene.VS"/>).</summary>
    public float VS { get; }

    /// <summary>Geometry that is lit and casts shadows.</summary>
    public MeshBuilder Solid { get; } = new();

    /// <summary>Things lying on the ground (rugs, mats): they take shadows and cast none.</summary>
    public MeshBuilder Flat { get; } = new();

    /// <summary>Where texel (0, 0, 0) is in the world: x and z in tiles.</summary>
    public Vector3 Origin { get; set; }

    /// <summary>
    /// Places a builder marked for whoever asks afterwards, in the kit's own space as its vertices are (the top of a
    /// chimney, which the open world's smoke rises from: style guide, "Life in the air"). Nothing is drawn for one.
    /// </summary>
    public List<Vector3> Marks { get; } = new();

    /// <summary>Marks a point given in texels from the origin (<see cref="Marks"/>).</summary>
    public void Mark(float x, float y, float z) => Marks.Add(At(x, y, z));

    public KitBuilder(ArtSheet sheet, float vs)
    {
        Sheet = sheet;
        VS = vs;
    }

    /// <summary>
    /// Where a wall's fine material is drawn, for a kit that builds its façades in relief (the open world's:
    /// <see cref="FineFacade"/>); null, as every other kit has it, and a façade is its picture.
    /// </summary>
    public Func<WallKind, Color?, MeshBuilder>? FineWalls { get; init; }

    /// <summary>Whether the ground at a point of the world is pale paving, which a lamp's light burns out to a blank; null where nobody asks (the open world, a room).</summary>
    public Func<float, float, bool>? OnPale { get; init; }

    /// <summary>A light on the ground at a point: over pale paving less of it, and more of its gold (style guide, "Lit after dark").</summary>
    public Color LightOn(Vector3 at, Color level) => OnPale?.Invoke(at.X, at.Z) == true ? new Color((byte)(level.R * 0.62f), (byte)(level.G * 0.4f), (byte)(level.B * 0.2f), level.A) : level;

    /// <summary>What stands on the walls in relief and is left out far off.</summary>
    public MeshBuilder Detail { get; } = new();

    /// <summary>
    /// What casts a building's shadow where its façades are in relief: every face whole, a façade one flat piece, so the
    /// shadow maps draw a tenth of the triangles.
    /// </summary>
    public MeshBuilder Caster { get; } = new();

    /// <summary>Whether its shop windows have awnings over them (a shop's do; a Pokémon Center's glass is bare).</summary>
    public bool FineAwnings { get; set; }

    /// <summary>The building's own colour, which its awnings wear.</summary>
    public Color FineAccent { get; set; } = new(178, 58, 52, 255);

    public Art Face(string key, int width, int height, Action<PixelCanvas> paint) =>
        FineWalls == null ? Sheet.Paint(key, width, height, paint) : Sheet.PaintFine(key, width, height, paint);

    /// <summary>A face that moves, painted in frames of which <paramref name="rate"/> are shown a second (<see cref="ArtSheet.PaintFrames"/>).</summary>
    public Art Frames(string key, int width, int height, int frames, float rate, Action<PixelCanvas, int> paint) =>
        Sheet.PaintFrames(key, width, height, frames, rate, paint);

    /// <summary>A face that is held on a frame of its own until it is told another (plan 09 · L12; <see cref="ArtSheet.PaintFrames(string, int, int, int, Action{PixelCanvas, int})"/>).</summary>
    public Art Held(string key, int width, int height, int frames, Action<PixelCanvas, int> paint) =>
        Sheet.PaintFrames(key, width, height, frames, paint);

    /// <summary>A point given in texels from the origin: x east, y up (in screen rows), z south.</summary>
    public Vector3 At(float x, float y, float z) => Origin + new Vector3(x * Texel, y * Texel * VS, z * Texel);

    /// <summary>A quad showing <paramref name="art"/>, its corners named as seen from its front.</summary>
    public void Quad(Vector3 bottomLeft, Vector3 bottomRight, Vector3 topRight, Vector3 topLeft, Art art, Vector3 normal, MeshBuilder? into = null)
    {
        if (Sheet.FineOf(art) is { } fine)
        {
            Cast(bottomLeft, bottomRight, topRight, topLeft, FineFacade.Solid(Sheet), normal);
            FineFacade.Quad(this, fine, bottomLeft, bottomRight, topLeft, art.Y);
            return;
        }
        if (FineWalls != null && into == null) Cast(bottomLeft, bottomRight, topRight, topLeft, art, normal);
        (into ?? Solid).Quad(bottomLeft, bottomRight, topRight, topLeft,
            new(art.X, art.Y + art.Height), new(art.X + art.Width, art.Y + art.Height), new(art.X + art.Width, art.Y), new(art.X, art.Y),
            Color.White, normal);
    }

    private void Cast(Vector3 bottomLeft, Vector3 bottomRight, Vector3 topRight, Vector3 topLeft, Art art, Vector3 normal) =>
        Caster.Quad(bottomLeft, bottomRight, topRight, topLeft,
            new(art.X, art.Y + art.Height), new(art.X + art.Width, art.Y + art.Height), new(art.X + art.Width, art.Y), new(art.X, art.Y), Color.White, normal);

    /// <summary>A triangle of <paramref name="art"/>: each corner names its place in the art in texels from the top left.</summary>
    public void Tri(Vector3 a, Vector3 b, Vector3 c, Art art, Vector2 ta, Vector2 tb, Vector2 tc, Vector3 normal, MeshBuilder? into = null)
    {
        if (Sheet.FineOf(art) is { } fine)
        {
            // (a gable: its foot's two ends and its top, the only triangle a façade is cut to)
            var opaque = FineFacade.Solid(Sheet);
            var at = new Vector2(opaque.X + opaque.Width / 2f, opaque.Y + opaque.Height / 2f);
            Caster.Tri(a, b, c, at, at, at, normal, normal, normal, Color.White, Color.White, Color.White);
            FineFacade.Gable(this, fine, a, b, c, (int)ta.Y);
            return;
        }
        var o = new Vector2(art.X, art.Y);
        (into ?? Solid).Tri(a, b, c, o + ta, o + tb, o + tc, normal, normal, normal, Color.White, Color.White, Color.White);
    }

    /// <summary>
    /// A box from (x0, y0, z0) to (x1, y1, z1) in texels. Each face given is drawn with its art as seen from
    /// outside: the top's lower edge is its south side, the west face's right edge and the east face's left edge
    /// are their south ends.
    /// </summary>
    public void Box(float x0, float x1, float z0, float z1, float y0, float y1,
        Art? top = null, Art? south = null, Art? west = null, Art? east = null, Art? north = null)
    {
        if (top is { } t) Quad(At(x0, y1, z1), At(x1, y1, z1), At(x1, y1, z0), At(x0, y1, z0), t, Vector3.UnitY);
        if (south is { } s) Quad(At(x0, y0, z1), At(x1, y0, z1), At(x1, y1, z1), At(x0, y1, z1), s, FrontNormal);
        if (west is { } w) Quad(At(x0, y0, z0), At(x0, y0, z1), At(x0, y1, z1), At(x0, y1, z0), w, -Vector3.UnitX);
        if (east is { } e) Quad(At(x1, y0, z1), At(x1, y0, z0), At(x1, y1, z0), At(x1, y1, z1), e, Vector3.UnitX);
        if (north is { } n) Quad(At(x1, y0, z0), At(x0, y0, z0), At(x0, y1, z0), At(x1, y1, z0), n, -Vector3.UnitZ);
    }

    /// <summary>
    /// A box in one material, each face a bevelled rectangle: the top with a light line where it meets the front
    /// and the left side, the upright faces light at the top and left and dark at the foot and right.
    /// </summary>
    public void Block(string material, Tone tone, float x0, float x1, float z0, float z1, float y0, float y1, bool sides = true)
    {
        int w = Size(x1 - x0), d = Size(z1 - z0), h = Size(y1 - y0);
        var top = Face($"{material}.top.{w}x{d}", w, d, c =>
        {
            c.Rect(0, 0, w, d, tone.Base);
            c.HLine(0, d - 1, w, tone.Light);
            c.VLine(0, 0, d, tone.Light);
        });
        var front = Face($"{material}.front.{w}x{h}", w, h, c => Pix.Raised(c, 0, 0, w, h, tone));
        Art? side = sides ? Face($"{material}.side.{d}x{h}", d, h, c => Pix.Raised(c, 0, 0, d, h, tone)) : null;
        Box(x0, x1, z0, z1, y0, y1, top, front, side, side);
    }

    private static int Size(float texels) => Math.Max(1, (int)MathF.Round(texels));

    /// <summary>An upright card facing the camera at depth <paramref name="z"/>: a sprite standing in the scene.</summary>
    public void Card(float x0, float x1, float z, float y0, float y1, Art art) =>
        Quad(At(x0, y0, z), At(x1, y0, z), At(x1, y1, z), At(x0, y1, z), art, CardNormal);

    /// <summary>A sprite at its own size, centred on <paramref name="centerX"/> and standing on <paramref name="y0"/>.</summary>
    public void Sprite(Art art, float centerX, float z, float y0 = 0f)
    {
        float x0 = MathF.Round(centerX - art.Width / 2f);
        Card(x0, x0 + art.Width, z, y0, y0 + art.Height, art);
    }

    /// <summary>Art lying flat just above the ground (<paramref name="lift"/> in world units).</summary>
    public void Decal(float x0, float x1, float z0, float z1, float lift, Art art)
    {
        Vector3 L(float x, float z) => Origin + new Vector3(x * Texel, lift, z * Texel);
        Quad(L(x0, z1), L(x1, z1), L(x1, z0), L(x0, z0), art, Vector3.UnitY, Flat);
    }

    /// <summary>Turns the texel coordinates into texture coordinates, once the sheet's size is final.</summary>
    public void Finish()
    {
        float su = 1f / Sheet.Span, sv = 1f / Sheet.Height;
        Solid.ScaleUVs(su, sv);
        Flat.ScaleUVs(su, sv);
    }
}
