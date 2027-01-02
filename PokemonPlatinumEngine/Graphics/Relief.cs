using System;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The cut a bridge's deck makes through the card of whoever is under it (<see cref="Relief.DeckOver"/>):
/// the deck's tiles from <c>X0</c> to <c>X1</c> and from <c>Z0</c> to <c>Z1</c> (a rectangle that is deck throughout),
/// the height a little inside its boards above which nothing of them is drawn over those tiles (<c>Top</c>), and the
/// drawn height their card's foot stands at.
/// </summary>
internal readonly record struct DeckCut(float X0, float X1, float Z0, float Z1, float Top, float Feet)
{
    /// <summary>
    /// Whether the deck hides a point of the card in a pass (style guide, "Relief", "Whoever goes under a bridge goes
    /// under it"), as the programs' <c>UnderDeck</c> decides it for each fragment: everything above the boards over the
    /// deck's own tiles; and beside them, what the pass's <paramref name="line"/> brings down onto the boards from above
    /// (<see cref="FieldShaders.DeckSight"/>, the camera's sight line; <see cref="FieldShaders.DeckSun"/>, the sun's),
    /// where the figure itself, its card's height by the line's share, stands lower than the boards. No GPU: the rule
    /// stated once more for the tests to hold.
    /// </summary>
    public bool Hides(System.Numerics.Vector3 point, System.Numerics.Vector3 line)
    {
        if (point.Y <= Top) return false;
        if (point.X >= X0 && point.X <= X1 && point.Z >= Z0 && point.Z <= Z1) return true;
        if (line.Z <= 0f) return false;
        float x = point.X - (point.Y - Top) * line.X, z = point.Z - (point.Y - Top) * line.Y;
        return x >= X0 && x <= X1 && z >= Z0 && z <= Z1 && (point.Y - Feet) * line.Z < Top - Feet;
    }
}

/// <summary>
/// The heights the field draws its ground at (style guide, "Relief"), worked out from the heights the map is
/// walked at: the lowlands at zero, water level with its banks, small steps turned into slopes, and everything
/// else left as the step it is, for a face to fill. No GPU calls: the scene builders, the renderer and the tests
/// all ask here, so what stands on the ground stands where the ground is drawn.
/// </summary>
internal static class Relief
{
    /// <summary>Neighbouring tiles that differ by less than this are joined by a slope; by this or more, by a face.</summary>
    public const float WeldLimit = 0.75f;

    /// <summary>Whether a map has any height to draw at all: without it everything is at zero, as before there were heights.</summary>
    public static bool Has(Map map) => map.HasRelief;

    // A tile's own ground at one of the grid's vertices, before it meets its neighbours.
    //
    // Water is drawn level with its banks. Sinnoh's land lies at whole tiles and its water half a tile under
    // (less where a beach's bed slopes up to the shore), so the surface is drawn at the whole tile above the
    // water's own height. Where a place breaks that habit the water still meets its bank, by the slope below.
    //
    // Rock climbs in terraces away from its edges (style guide, "Livelier land", "Mountains").
    private static float Own(Map map, int tx, int ty, int vx, int vy) => Unshaped(map, tx, ty, vx - tx, vy - ty) + Ridges.Rise(map, tx, ty);

    /// <summary>A tile's drawn height at a point of it by itself, before it meets its neighbours and with no terrace on it: what <see cref="Ridges"/> goes by to say how high one may climb.</summary>
    internal static float Unshaped(Map map, int tx, int ty, float across = 0.5f, float down = 0.5f)
    {
        float h = map.HeightAt(tx, ty, across, down);
        if (map.Puzzle is { } puzzle) h = puzzle.DrawnHeight(map, tx, ty, h);
        if (map.IsDeepWater(tx, ty)) h = MathF.Ceiling(h - 0.01f);
        return h - map.GroundLevel;
    }

    /// <summary>
    /// The drawn height of a tile at the grid vertex (<paramref name="vx"/>, <paramref name="vy"/>), one of its
    /// four corners: its own, raised to any neighbour's round that vertex that is higher by less than
    /// <see cref="WeldLimit"/> (and from there to the next, so three small steps make one slope).
    /// </summary>
    public static float Corner(Map map, int tx, int ty, int vx, int vy)
    {
        if (!map.HasRelief) return 0f;
        if (!map.InBounds(tx, ty))
        {
            // (past the edge the land goes on as high as it is there)
            if (!Beyond.GoesOn(map)) return 0f;
            (tx, ty) = Beyond.Nearest(map, tx, ty);
            (vx, vy) = (Math.Clamp(vx, 0, map.Width), Math.Clamp(vy, 0, map.Height));
        }
        float h = Own(map, tx, ty, vx, vy);
        // The top of a cave's rock is level: it meets whatever stands a little higher (the wall of another floor, the
        // upper floor itself) by a step, never by a slope (style guide, "Caves": such a lip had a slanted top)
        if (IsCaveRock(map, tx, ty) || IsClimbed(map, tx, ty)) return h;

        Span<float> others = stackalloc float[3];
        int n = 0;
        for (int oy = vy - 1; oy <= vy; oy++)
            for (int ox = vx - 1; ox <= vx; ox++)
            {
                if ((ox == tx && oy == ty) || !map.InBounds(ox, oy) || IsClimbed(map, ox, oy)) continue;
                others[n++] = Own(map, ox, oy, vx, vy);
            }

        // From the lowest neighbour up, so each step taken can lead to the next
        for (int i = 1; i < n; i++)
            for (int j = i; j > 0 && others[j] < others[j - 1]; j--)
                (others[j], others[j - 1]) = (others[j - 1], others[j]);
        for (int i = 0; i < n; i++)
            if (others[i] > h && others[i] - h < WeldLimit) h = others[i];
        return h;
    }

    // A face climbed with Rock Climb keeps its own even slope, and what lies beside it doesn't rise to meet it half way up
    private static bool IsClimbed(Map map, int tx, int ty) => FieldMovement.IsRockFace(map.BehaviourAt(tx, ty));

    private static bool IsCaveRock(Map map, int tx, int ty) => map.GetGroundTile(tx, ty) == TileType.CaveWall && map.IsSolid(tx, ty);

    /// <summary>The drawn heights of a tile's four corners.</summary>
    public static (float NW, float NE, float SW, float SE) Corners(Map map, int tx, int ty) =>
        (Corner(map, tx, ty, tx, ty), Corner(map, tx, ty, tx + 1, ty), Corner(map, tx, ty, tx, ty + 1), Corner(map, tx, ty, tx + 1, ty + 1));

    /// <summary>The drawn height of the ground at a point (x and z in tiles): where a tree, a sign or a pair of feet stands.</summary>
    public static float At(Map map, float x, float z)
    {
        if (!map.HasRelief) return 0f;
        int tx = (int)MathF.Floor(x), ty = (int)MathF.Floor(z);
        if (!map.InBounds(tx, ty) && !Beyond.GoesOn(map)) return 0f;
        var (nw, ne, sw, se) = Corners(map, tx, ty);
        float fx = x - tx, fz = z - ty;
        float north = nw + (ne - nw) * fx, south = sw + (se - sw) * fx;
        return north + (south - north) * fz;
    }

    /// <summary>The drawn height of a bridge's deck over a tile, or null where there is none.</summary>
    public static float? Deck(Map map, int tx, int ty) => map.DeckAt(tx, ty) is { } deck ? deck - map.GroundLevel : null;

    /// <summary>How far over someone's feet a deck must stand, as both are drawn, for them to be under it and not on it: half a tile.</summary>
    public const float UnderDeck = 0.5f;

    /// <summary>How many rows north of their own a card's top can come down over, seen along the camera's sight line: two.</summary>
    public const int RowsNorth = 2;

    /// <summary>
    /// The deck over someone at a point (style guide, "Relief", "Whoever goes under a bridge goes under it"), or null
    /// where none is (beside one and clear of it, on one, or nowhere near one). What they stand on is drawn at
    /// <paramref name="feet"/>. A deck is over them where it stands <see cref="UnderDeck"/> or more over that; and,
    /// for someone in the water (<paramref name="afloat"/>: a surfer, a swimmer, the Pokémon ridden), where it lies on
    /// the water they are in: water is drawn level with its banks, so a surfer under a boardwalk level with them is
    /// drawn as high as its planks, and only being in the water tells them from someone standing on it. It is looked
    /// for on their own row over any tile their card reaches, and on the two rows north of it over ground or water
    /// drawn at their own level (the way under it is theirs, so their head goes under its near edge before their feet do).
    /// </summary>
    /// <param name="halfWidth">Half the width of the card drawn at the point, in tiles.</param>
    public static DeckCut? DeckOver(Map map, float x, float z, float feet, bool afloat = false, float halfWidth = 0.75f)
    {
        if (!map.HasRelief || !map.HasDecks) return null;
        int row = (int)MathF.Floor(z), under = (int)MathF.Floor(x);
        int from = (int)MathF.Floor(x - halfWidth), to = (int)MathF.Floor(x + halfWidth);
        for (int ty = row; ty >= row - RowsNorth; ty--)
        {
            // The tile in their own column first, then the others the card reaches
            if (Cut(map, under, ty, row, feet, afloat) is { } ahead) return ahead;
            for (int tx = from; tx <= to; tx++)
                if (tx != under && Cut(map, tx, ty, row, feet, afloat) is { } beside) return beside;
        }
        return null;
    }

    private static DeckCut? Cut(Map map, int tx, int ty, int row, float feet, bool afloat)
    {
        if (Deck(map, tx, ty) is not { } top) return null;
        if (top - feet < UnderDeck && !(afloat && map.IsDeepWater(tx, ty))) return null;
        // A deck north of their row is over them only where the ground or the water runs on under it at their own level
        if (ty != row && MathF.Abs(At(map, tx + 0.5f, ty + 0.5f) - feet) >= UnderDeck) return null;
        // The deck's tiles: its run along the row, and the rows north and south over which that whole run goes on. A
        // rectangle that is deck throughout, so nothing is ever cut where no deck is (a deck that is no rectangle
        // cuts by the part of it they are under)
        bool Same(int ax, int az) => Deck(map, ax, az) is { } other && MathF.Abs(other - top) < 0.01f;
        int x0 = tx, x1 = tx, z0 = ty, z1 = ty;
        while (Same(x0 - 1, ty)) x0--;
        while (Same(x1 + 1, ty)) x1++;
        bool Whole(int az)
        {
            for (int ax = x0; ax <= x1; ax++)
                if (!Same(ax, az)) return false;
            return true;
        }
        while (Whole(z0 - 1)) z0--;
        while (Whole(z1 + 1)) z1++;
        return new DeckCut(x0, x1 + 1, z0, z1 + 1, top - Boards, feet);
    }

    /// <summary>How far under a deck's top whoever walks beneath it is cut off: inside the boards, so no sliver shows over them.</summary>
    public const float Boards = 0.1f;

    /// <summary>
    /// The drawn height under someone who stands at a point at a height the map knows them to be at: the deck
    /// of a bridge if that is what they are on, the ground otherwise.
    /// </summary>
    public static float Under(Map map, float x, float z, float standingHeight)
    {
        if (!map.HasRelief) return 0f;
        int tx = (int)MathF.Floor(x), ty = (int)MathF.Floor(z);
        if (map.DeckAt(tx, ty) is { } deck && map.SurfaceAt(tx, ty, standingHeight).OnDeck) return deck - map.GroundLevel;
        // On a floor a Gym's puzzle lays (the Pastoria Gym's water), where it is what they stand at
        if (map.Puzzle?.FloorAt(tx, ty, standingHeight) is { } floor && floor > map.HeightAt(tx, ty) + 0.25f && MathF.Abs(floor - standingHeight) < 0.25f)
            return floor - map.GroundLevel;
        // In the Distortion World whoever the story hangs over nothing (Giratina, a guardian beyond its pit) is at the
        // height the story gives them, not down at the nothing's; over an island's rim they stand on the rim
        if (map.IsVoid && map.IsSolid(tx, ty)) return MathF.Max(At(map, x, z), standingHeight - map.GroundLevel);
        return At(map, x, z);
    }

    /// <summary>
    /// How far a boulder sinks into a pit it is pushed over (style guide, "The Distortion World"): into the pit's
    /// mouth, its top still above the floor.
    /// </summary>
    public const float PitSink = 0.6f;

    /// <summary>
    /// The drawn height of a boulder on a pit's tile (plan 02 · S12; <see cref="Map.BoulderPits"/>), which is a tile
    /// of nothing: level with the floor it was pushed from while it is on its way to the lip, sinking from there, and
    /// <see cref="PitSink"/> under the floor once it is in. <paramref name="left"/> is how much of its slide is
    /// still to come, from 1 as the push begins to 0 at rest.
    /// </summary>
    public static float InPit(Map map, int tx, int ty, float left)
    {
        // The floor beside the pit: the open ground a boulder comes from (a pit's other sides are rim and nothing)
        float floor = float.NegativeInfinity;
        void Beside(int nx, int ny)
        {
            if (map.InBounds(nx, ny) && !map.IsSolid(nx, ny)) floor = MathF.Max(floor, At(map, nx + 0.5f, ny + 0.5f));
        }
        Beside(tx, ty + 1);
        Beside(tx + 1, ty);
        Beside(tx - 1, ty);
        Beside(tx, ty - 1);
        if (float.IsNegativeInfinity(floor)) return At(map, tx + 0.5f, ty + 0.5f);
        // Nothing gives way under it until most of it is over the lip
        float into = Math.Clamp((0.6f - left) / 0.6f, 0f, 1f);
        return floor - PitSink * into * into;
    }

    /// <summary>
    /// About how low and how high the drawn ground of a rectangle of tiles goes, from each tile's middle: for
    /// how far a view has to look past its own edges. Cheap enough to ask every frame.
    /// </summary>
    public static (float Min, float Max) Range(Map map, int x0, int y0, int x1, int y1)
    {
        if (!map.HasRelief) return (0f, 0f);
        float min = 0f, max = 0f;
        for (int y = Math.Max(0, y0); y <= Math.Min(map.Height - 1, y1); y++)
            for (int x = Math.Max(0, x0); x <= Math.Min(map.Width - 1, x1); x++)
            {
                float h = Own(map, x, y, x, y) + (Own(map, x, y, x + 1, y + 1) - Own(map, x, y, x, y)) / 2f;
                if (map.DeckAt(x, y) is { } deck) h = Math.Max(h, deck - map.GroundLevel);
                min = Math.Min(min, h);
                max = Math.Max(max, h);
            }
        return (min, max);
    }
}
