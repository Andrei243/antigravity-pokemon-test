using System;
using System.Collections.Concurrent;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A room of an open region is stood in, not looked down into (style guide, "Rooms in the round"): its walls are a storey
/// high under a ceiling, and the camera follows the player from low behind, inside the walls. Every other region's rooms
/// are the doll's houses they always were. The room's plan, its furniture and its rules are the grid's either way. GPU-free.
/// </summary>
internal static partial class RoomInTheRound
{
    /// <summary>The camera's fall, its lens and how far behind the player it stands, in tiles.</summary>
    public const float PitchDeg = 19f, FovYDeg = 44f, Distance = 6.2f;

    /// <summary>The keep's roof is looked over, not down at (plan 46 · CP25): the camera's fall there, which leaves the sky its share of the picture.</summary>
    public const float RoofPitchDeg = 9f;

    /// <summary>The camera's fall in a room.</summary>
    public static float PitchOf(Map map) => OpenWorld.OpenMonumentArt.IsKeepRoof(map) ? RoofPitchDeg : PitchDeg;

    /// <summary>How high over the floor it looks: a grown body's chest.</summary>
    public const float LookAt = 1.3f;

    /// <summary>How far past the front wall's line it may stand, as the player comes in at the door.</summary>
    public const float PastTheFront = 2.4f;

    /// <summary>The walls' height in texels: three and three quarter tiles.</summary>
    public const int WallHeight = 120;

    private static readonly ConcurrentDictionary<string, bool> known = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>Whether a map is a room of a region walked in the open.</summary>
    public static bool Is(Map map) => map.IsIndoors && known.GetOrAdd(map.Name, name => RegionDatabase.RegionOfMap(name)?.Field == FieldKind.Open);

    /// <summary>The camera for a player at (<paramref name="px"/>, <paramref name="pz"/>) of a room, over the ground at <paramref name="ground"/>.</summary>
    public static (Vector3 Position, Vector3 Target) Camera(RoomFrame room, float px, float pz, float ground, float pitchDeg = PitchDeg)
    {
        float pitch = pitchDeg * MathF.PI / 180f;
        float west = room.Center.X - room.Width / 2f, east = room.Center.X + room.Width / 2f;
        // (the frame's middle lies a fifth of a tile south of the floor's, and its depth counts the walls' three rows)
        float front = room.Center.Z - 0.2f + (room.Depth - 3) / 2f;
        // It keeps off the side walls, and looks a little toward the room's middle from beside one
        float x = Math.Clamp(px, MathF.Min(room.Center.X, west + 2.2f), MathF.Max(room.Center.X, east - 2.2f));
        var target = new Vector3(px + (x - px) * 0.55f, ground + LookAt, pz - 0.6f);
        float back = MathF.Min(Distance * MathF.Cos(pitch), front + PastTheFront - target.Z);
        return (new Vector3(x, target.Y + Distance * MathF.Sin(pitch), target.Z + MathF.Max(2.6f, back)), target);
    }

    /// <summary>A wall as high as the room is: the room's own wall with its paper going on up to the crown.</summary>
    public static void PaintWall(PixelCanvas c, Action<PixelCanvas> paint)
    {
        const int crown = 6, rail = 48, repeat = 28;
        var low = new PixelCanvas(c.Width, PropModels.WallHeight);
        paint(low);
        int more = c.Height - low.Height;
        for (int y = 0; y < c.Height; y++)
        {
            int from = y <= crown ? y : y >= rail + more ? y - more : rail - 1 - (rail + more - 1 - y) % repeat;
            for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, low.Get(x, from));
        }
    }

    /// <summary>Four tiles square of the ceiling: plaster between two beams of the room's wood.</summary>
    public static void PaintCeiling(PixelCanvas c)
    {
        var plaster = new Color(238, 228, 210, 255);
        var beam = new Color(142, 98, 66, 255);
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                int across = x % 64;
                c.SetRaw(x, y, across < 7 ? across == 0 ? PixelCanvas.Shadow(beam, 0.2f) : across == 6 ? PixelCanvas.Shadow(beam, 0.35f) : (y / 3 + across) % 9 == 0 ? PixelCanvas.Shadow(beam, 0.1f) : beam
                    : across < 10 ? PixelCanvas.Shadow(plaster, 0.16f) : plaster);
            }
    }

    /// <summary>The ceiling and the lamps that hang from it, over the floor from (<paramref name="left"/>, <paramref name="back"/>) to (<paramref name="right"/>, <paramref name="front"/>) in texels.</summary>
    public static void AddCeiling(KitBuilder kit, int left, int right, int back, int front, bool lamps)
    {
        const int patch = 128;
        for (int z = back; z < front; z += patch)
            for (int x = left; x < right; x += patch)
            {
                int w = Math.Min(patch, right - x), d = Math.Min(patch, front - z);
                var art = kit.Face($"ceiling.{w}x{d}", w, d, PaintCeiling);
                kit.Quad(kit.At(x, WallHeight, z), kit.At(x + w, WallHeight, z), kit.At(x + w, WallHeight, z + d), kit.At(x, WallHeight, z + d), art, Vector3.Normalize(new Vector3(0f, 0.6f, 0.8f)), kit.Flat);
            }
        if (!lamps) return;
        int across = Math.Max(1, (right - left + 96) / 224), along = Math.Max(1, (front - back + 64) / 192);
        for (int i = 0; i < across; i++)
            for (int j = 0; j < along; j++)
            {
                int cx = left + (right - left) * (2 * i + 1) / (2 * across), cz = back + (front - back) * (2 * j + 1) / (2 * along);
                var cord = kit.Face("lamp.cord", 2, 4, c => c.Rect(0, 0, 2, 4, new Color(70, 58, 56, 255)));
                kit.Quad(kit.At(cx - 1, WallHeight - 4, cz), kit.At(cx + 1, WallHeight - 4, cz), kit.At(cx + 1, WallHeight, cz), kit.At(cx - 1, WallHeight, cz), cord, KitBuilder.FrontNormal, kit.Flat);
                var shade = kit.Face("lamp.shade", 20, 9, c =>
                {
                    for (int y = 0; y < 9; y++)
                        for (int x = 0; x < 20; x++)
                        {
                            int inset = (8 - y) / 2;
                            if (x < inset || x >= 20 - inset) c.SetRaw(x, y, new Color(0, 0, 0, 0));
                            else if (y >= 7) c.SetRaw(x, y, new Color((byte)255, (byte)232, (byte)170, ArtSheet.PublicLight));
                            else c.SetRaw(x, y, x == inset ? new Color(226, 150, 92, 255) : x == 19 - inset ? new Color(150, 78, 52, 255) : new Color(200, 112, 70, 255));
                        }
                });
                kit.Quad(kit.At(cx - 10, WallHeight - 13, cz), kit.At(cx + 10, WallHeight - 13, cz), kit.At(cx + 10, WallHeight - 4, cz), kit.At(cx - 10, WallHeight - 4, cz), shade, KitBuilder.FrontNormal, kit.Flat);
            }
    }
}
