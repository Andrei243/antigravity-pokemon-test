using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The sides of the grid's bridges, piers and boardwalks (style guide, "Livelier land", "Bridges and piers"): posts with a rope
/// slung between them, or a steel railing on Unova's great bridges, wherever a deck ends over water or a drop. Only where nobody
/// can step off anyway, so nobody's way changes; and a lantern on a post here and there. Which sides have one is GPU-free.
/// </summary>
internal static class Railings
{
    /// <summary>A side of a deck's tile that is open: the tile, the way it looks, and the height of the deck.</summary>
    /// <param name="First">Whether its run begins with this tile (going east, or south).</param>
    /// <param name="Last">Whether it ends with it.</param>
    internal readonly record struct Side(int X, int Y, int DX, int DY, float Level, bool Steel, bool First, bool Last);

    /// <summary>How tall a post is, in texels: low enough that one before the player's feet doesn't reach them in the picture.</summary>
    public const int PostHeight = 10;

    /// <summary>A lantern hangs on one post in so many along a deck.</summary>
    public const int LanternEvery = 6;

    private static readonly Tone Wood = Tone.Of(new Color(150, 108, 72, 255)), Rope = Tone.Of(new Color(212, 186, 138, 255)), Steel = Tone.Of(new Color(176, 190, 204, 255));

    private static bool IsDeck(TileType t) => t is TileType.Planks or TileType.Walkway;

    /// <summary>The open sides of the decks on a stretch of a map.</summary>
    public static IEnumerable<Side> On(Map map, TileWindow within)
    {
        // (a great bridge has sides of its own)
        if (map.IsIndoors || map.IsVoid || map.IsUnderwater || !map.IsStreamed || GreatBridges.Of(map) != null) yield break;
        Prop[] props;
        lock (map.Props) props = map.Props.ToArray();
        // (a ship lies against its pier: nothing is slung between them)
        var moored = new List<Prop>();
        foreach (var p in props) if (p.Type == PropType.Boat) moored.Add(p);
        bool steel = string.Equals(RegionDatabase.RegionOfMap(map.Name)?.Id, "Unova", StringComparison.OrdinalIgnoreCase);
        for (int y = Math.Max(0, within.Y); y < Math.Min(map.Height, within.Bottom); y++)
            for (int x = Math.Max(0, within.X); x < Math.Min(map.Width, within.Right); x++)
                foreach (var (dx, dy) in Ways)
                {
                    if (!Open(map, moored, x, y, dx, dy)) continue;
                    // (along the side: eastward for one that looks north or south, southward for the others)
                    var (ax, ay) = dy != 0 ? (1, 0) : (0, 1);
                    yield return new Side(x, y, dx, dy, LevelOf(map, x, y), steel && map.DeckAt(x, y) != null, !Open(map, moored, x - ax, y - ay, dx, dy), !Open(map, moored, x + ax, y + ay, dx, dy));
                }
    }

    private static readonly (int X, int Y)[] Ways = { (0, -1), (0, 1), (-1, 0), (1, 0) };

    private static float LevelOf(Map map, int x, int y) => Relief.Deck(map, x, y) ?? Relief.At(map, x + 0.5f, y + 0.5f);

    // Whether a deck's tile ends that way over water or a drop that nobody steps down
    private static bool Open(Map map, List<Prop> moored, int x, int y, int dx, int dy)
    {
        int nx = x + dx, ny = y + dy;
        if (!map.InBounds(x, y) || !map.InBounds(nx, ny) || !IsDeck(map.GetGroundTile(x, y)) || IsDeck(map.GetGroundTile(nx, ny)) || map.DeckAt(nx, ny) != null) return false;
        // (boards lying under the sea's own surface, as beside Hoenn's Cycling Road, are no deck)
        if (map.DeckAt(x, y) == null && map.IsDeepWater(x, y)) return false;
        // (what blocks on the deck itself is a crate or a boat's side, and a way in or out stays open)
        if (map.IsSolid(x, y)) return false;
        foreach (var _ in map.WarpsAt(x, y)) return false;
        foreach (var _ in map.WarpsAt(nx, ny)) return false;
        foreach (var boat in moored)
            if (nx >= boat.X - 1 && nx <= boat.X + boat.Width && ny >= boat.Y - 1 && ny <= boat.Y + boat.Depth) return false;
        if (map.GetGroundTile(nx, ny) == TileType.Water && map.IsDeepWater(nx, ny)) return true;
        return map.DeckAt(x, y) != null && LevelOf(map, x, y) - Relief.At(map, nx + 0.5f, ny + 0.5f) >= 0.75f;
    }

    /// <summary>Whether a post at a side's beginning has a lantern on it.</summary>
    internal static bool HasLantern(in Side s) => !s.Steel && ((s.DY != 0 ? s.X : s.Y) % LanternEvery + LanternEvery) % LanternEvery == (s.DX + s.DY > 0 ? 0 : LanternEvery / 2);

    /// <summary>Builds them into a scene's kit.</summary>
    public static void Add(KitBuilder kit, Map map, MeshBuilder lamplight, TileWindow within)
    {
        foreach (var s in On(map, within))
        {
            kit.Origin = new Vector3(s.X, s.Level, s.Y);
            string name = s.Steel ? "bridge.steel" : "bridge.wood";
            var tone = s.Steel ? Steel : Wood;
            int thick = s.Steel ? 2 : 3;
            // Across the side, just inside the deck's edge
            float at = s.DX + s.DY > 0 ? 32 - thick - 1 : 1;
            void Bar(string part, Tone t, float from, float to, float across, float deep, float y0, float y1)
            {
                if (s.DY != 0) kit.Block(name + part, t, from, to, across, across + deep, y0, y1);
                else kit.Block(name + part, t, across, across + deep, from, to, y0, y1);
            }
            Bar(".post", tone, s.First ? 1 : 0, (s.First ? 1 : 0) + thick, at, thick, 0, PostHeight);
            if (s.Last) Bar(".post", tone, 31 - thick, 31, at, thick, 0, PostHeight);
            if (s.Steel)
            {
                Bar(".rail", tone, 0, 32, at, 2, PostHeight - 2, PostHeight);
                Bar(".bar", tone, 0, 32, at, 1, 4, 5);
                Bar(".post", tone, 16, 16 + thick, at, thick, 0, PostHeight);
            }
            else
                // The rope hangs a little between two posts
                for (int k = 0; k < 4; k++) Bar(".rope", Rope, k * 8, k * 8 + 8, at + 1, 1, k is 1 or 2 ? 5 : 7, k is 1 or 2 ? 7 : 9);
            if (!HasLantern(s)) continue;
            // (its light stands over the deck, a hand's breadth in from the post)
            var (lx, lz) = s.DY != 0 ? (2f, at + 2f) : (at + 1.5f, 3f);
            kit.Sprite(kit.Face("bridge.lantern", 9, 25, PaintLantern), lx, lz);
            OutdoorProps.LanternLight(kit, lamplight, lx, lz, 19);
        }
    }

    /// <summary>A lantern on a post: 9 by 25, its glass lit after dark.</summary>
    internal static void PaintLantern(PixelCanvas c)
    {
        c.Rect(3, 12, 3, 13, Wood.Base);
        c.VLine(3, 12, 13, Wood.Light);
        c.VLine(5, 12, 13, Wood.Dark);
        c.Rect(3, 0, 3, 2, Steel.Dark);
        c.Rect(1, 2, 7, 2, Steel.Deep);
        c.Rect(1, 10, 7, 2, Steel.Deep);
        c.Rect(2, 4, 5, 6, new Color(255, 226, 150, 255));
        Pix.Lit(c, 2, 4, 5, 6, ArtSheet.PublicLight);
        c.VLine(1, 4, 6, Steel.Dark);
        c.VLine(7, 4, 6, Steel.Dark);
    }
}
