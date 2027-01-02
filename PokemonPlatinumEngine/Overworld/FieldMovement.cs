using System;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>How someone is getting about the field.</summary>
public enum TravelMode
{
    OnFoot,
    /// <summary>On a Pokémon's back, across water.</summary>
    Surfing,
    Cycling,
    /// <summary>
    /// Under the sea after a dive (plan 21 · H5): swimming along the sea floor at walking pace, never running, as
    /// Emerald's <c>PLAYER_AVATAR_FLAG_UNDERWATER</c> walks; Dive takes them back up.
    /// </summary>
    Diving,
    /// <summary>
    /// On roller skates (plan 23 · Z1, Kalos's): at a run's pace, never in tall grass or on stairs, and a tile's
    /// glide on stopping (<see cref="FieldMovement.Coast"/>). Taken with the Run button where the region skates and
    /// the skates are had, as the Bicycle's gear is changed with it.
    /// </summary>
    Skating,
    /// <summary>
    /// On the back of a Ride Pager's Pokémon on land (plan 23, wave 91: Alola's Tauros, Stoutland and Mudsdale): at a
    /// run's pace, as a walker goes otherwise (grass, stairs and ledges alike), and off at any door indoors.
    /// </summary>
    Riding
}

/// <summary>
/// Which bicycle a rider is on (plan 21 · H3): Platinum's own, whose two gears the run button changes, or one of
/// Emerald's two from Rydel's shop in Mauville City: the Mach Bike, always at full speed and fast enough to ride up a
/// muddy slope, or the Acro Bike, at a bicycle's easy pace, which hops along a rail and up a bumpy slope.
/// </summary>
public enum BikeKind
{
    Bicycle,
    Mach,
    Acro
}

/// <summary>Platinum's five speeds for a step, slowest first.</summary>
public enum Pace
{
    Slowest,
    Slow,
    Walk,
    Fast,
    Fastest,
    /// <summary>Creeping up on a Pokémon the DexNav found in the grass (plan 10 · F12): slower than a walk, so it stays.</summary>
    Sneak
}

/// <summary>What the party's Pokémon can do in the field that changes where one can go.</summary>
[Flags]
public enum FieldMoves
{
    None = 0,
    Surf = 1,
    Waterfall = 2,
    RockClimb = 4,
    /// <summary>Knows Flash, which lights a dark cave once it is used (<see cref="Darkness"/>, <see cref="FieldMoveRules"/>).</summary>
    Flash = 8,
    /// <summary>Knows Whirlpool, which carries a surfer across a whirlpool once they have said yes to it (plan 20 · J8).</summary>
    Whirlpool = 16,
    /// <summary>Knows Dive, which takes a surfer down from dark water to the sea floor under it and back up (plan 21 · H5).</summary>
    Dive = 32
}

public enum StepKind
{
    /// <summary>Nothing moves: a bump.</summary>
    Blocked,
    /// <summary>One tile on.</summary>
    Walk,
    /// <summary>Over a ledge: two tiles on, in an arc.</summary>
    Hop,
    /// <summary>From the water onto the shore: one tile on, and on foot again.</summary>
    Land,
    /// <summary>Up or down a waterfall or a rock face, to the first tile past it.</summary>
    Climb,
    /// <summary>Off a Bicycle's ramp, through the air to the tile it lands on.</summary>
    Jump,
    /// <summary>In the Distortion World, from a floor onto a wall, from a wall onto the ceiling, or back: the footing turns under whoever takes it (<see cref="Gravity"/>).</summary>
    Turn
}

/// <summary>Why a step was refused, for what the game does about it (a bump, an offer to surf).</summary>
public enum Obstacle
{
    None,
    MapEdge,
    /// <summary>A blocked tile: a wall, a tree, a rock.</summary>
    Solid,
    Person,
    /// <summary>The ground there is too far above or below.</summary>
    Cliff,
    /// <summary>A side of the tile that is closed: a railing, a counter's edge.</summary>
    Rail,
    /// <summary>A ledge from the wrong side, or with nowhere to land beyond it.</summary>
    Ledge,
    /// <summary>Deep water, and nobody is surfing.</summary>
    Water,
    /// <summary>A rock face that needs Rock Climb, or is being taken sideways.</summary>
    RockFace,
    /// <summary>A waterfall that needs Waterfall, or is being taken sideways.</summary>
    Waterfall,
    /// <summary>A muddy slope only a Bicycle in its fast gear gets up.</summary>
    MudSlope,
    /// <summary>A plank only a Bicycle crosses.</summary>
    BicyclesOnly,
    /// <summary>Ground a Bicycle can't be ridden on: snow, mud, grass taller than the rider.</summary>
    NoBicycles,
    /// <summary>A Bicycle's ramp: a wall on foot, from the side and from its far end, or with nowhere to land.</summary>
    Ramp,
    /// <summary>A whirlpool that needs Whirlpool, or that has no open water beyond it (plan 20 · J8).</summary>
    Whirlpool,
    /// <summary>A rail or a bumpy slope (the GBA's): taken only on the Acro Bike, a rail only along its length (plan 21 · H3).</summary>
    AcroBike,
    /// <summary>Ground skates don't take (plan 23 · Z1): tall grass and stairs; the step is taken on foot instead.</summary>
    Skates,
    /// <summary>A drift of snow too deep to wade (X and Y's Route 17): crossed only on a ridden Pokémon, Kalos's Mamoswine.</summary>
    Drift,
    /// <summary>Rough ground (Sun and Moon's): crossed only on Mudsdale's back (plan 23, Alola's rough ground).</summary>
    Rough
}

/// <summary>
/// Whoever is taking a step: how they travel, the height they stand at, and what they can do. <see cref="Climbing"/>
/// is a climb they chose to make, by saying yes to Waterfall or Rock Climb (plan 02 · S2): walking into a rock face
/// or up a waterfall is a bump, as in the original.
/// </summary>
public readonly record struct Walker(
    TravelMode Mode = TravelMode.OnFoot, float Height = 0f, bool Running = false, bool FastGear = false, FieldMoves Moves = FieldMoves.None,
    bool Climbing = false, BikeKind Bike = BikeKind.Bicycle, bool Sneaking = false, string? Steed = null)
{
    /// <summary>
    /// Whether a rider goes at a bicycle's top speed: Platinum's Bicycle in its fast gear, or the Mach Bike, which has
    /// no other (plan 21 · H3). The Acro Bike never does.
    /// </summary>
    public bool AtFullSpeed => Mode == TravelMode.Cycling && (Bike == BikeKind.Mach || (Bike == BikeKind.Bicycle && FastGear));
}

/// <summary>What a step comes to: where it ends, at what height, how fast, and how the walker travels afterwards.</summary>
public readonly record struct FieldStep(StepKind Kind, int X, int Y, float Height, Pace Pace, TravelMode Mode, Obstacle Obstacle)
{
    public bool Moves => Kind != StepKind.Blocked;
}

/// <summary>
/// The rules of walking the field (plan 01 · M3): what each of Platinum's tile behaviours does to someone who
/// tries to step onto it, and the height rule that makes cliffs. No drawing and no input: tests walk maps with
/// it, and <see cref="Player"/> plays out what it decides. The rules follow the original's movement code
/// (<c>src/player_move.c</c> in the decompilation); where this game is simpler, <c>docs/tile-behaviours.md</c> says so.
/// </summary>
public static class FieldMovement
{
    /// <summary>Platinum's limit: ground this many tiles or more above or below can't be stepped onto.</summary>
    public const float StepLimit = 1.25f;

    /// <summary>How long a boulder takes to be pushed a tile with Strength: the original's slow walk, 16 frames at 30 a second.</summary>
    public const float BoulderPushSeconds = 16f / 30f;

    public static (int X, int Y) Delta(Direction dir) => dir switch
    {
        Direction.Up => (0, -1),
        Direction.Down => (0, 1),
        Direction.Left => (-1, 0),
        _ => (1, 0)
    };

    /// <summary>A tile that rises or falls the way a step goes: a stair or a ramp met along its slope.</summary>
    private static bool SlopedAlong(Map map, int x, int y, Direction dir)
    {
        var (sx, sz) = map.SlopeAt(x, y);
        return dir is Direction.Left or Direction.Right ? sx != 0f : sz != 0f;
    }

    public static Direction Opposite(Direction dir) => dir switch
    {
        Direction.Up => Direction.Down,
        Direction.Down => Direction.Up,
        Direction.Left => Direction.Right,
        _ => Direction.Left
    };

    /// <summary>The way a ledge is hopped over; null for anything that isn't a ledge.</summary>
    public static Direction? LedgeDirection(TileBehavior behaviour) => behaviour switch
    {
        TileBehavior.LedgeSouth => Direction.Down,
        TileBehavior.LedgeEast => Direction.Right,
        TileBehavior.LedgeWest => Direction.Left,
        // Platinum's own jump north, which none of Sinnoh's maps uses; the GBA's maps do (plan 18 · W6)
        TileBehavior.LedgeNorth => Direction.Up,
        _ => null
    };

    /// <summary>
    /// The way one of the Distortion World's gaps is jumped (its "jump twice" tiles, <c>TILE_BEHAVIOR_JUMP_*_TWICE</c>);
    /// null for any other tile.
    /// </summary>
    public static Direction? LongJumpDirection(TileBehavior behaviour) => behaviour switch
    {
        TileBehavior.LongLedgeNorth => Direction.Up,
        TileBehavior.LongLedgeSouth => Direction.Down,
        TileBehavior.LongLedgeWest => Direction.Left,
        TileBehavior.LongLedgeEast => Direction.Right,
        _ => null
    };

    /// <summary>
    /// How far a jump across one of the Distortion World's gaps carries: from the tile before it to the third tile
    /// on (<c>MovementAction_JumpDistortionWorldNorth</c> and the rest: two units a frame for 24 frames, three tiles).
    /// </summary>
    public const int LongJumpTiles = 3;

    /// <summary>Whether a tile's side toward a direction is closed, so nobody steps across that edge either way.</summary>
    public static bool ClosedToward(TileBehavior behaviour, Direction side) => behaviour switch
    {
        TileBehavior.BlockEast => side == Direction.Right,
        TileBehavior.BlockWest => side == Direction.Left,
        TileBehavior.BlockNorth => side == Direction.Up,
        TileBehavior.BlockSouth => side == Direction.Down,
        TileBehavior.BlockNorthAndEast => side is Direction.Up or Direction.Right,
        TileBehavior.BlockNorthAndWest => side is Direction.Up or Direction.Left,
        TileBehavior.BlockSouthAndEast => side is Direction.Down or Direction.Right,
        TileBehavior.BlockSouthAndWest => side is Direction.Down or Direction.Left,
        TileBehavior.BlockNorthAndSouth => side is Direction.Up or Direction.Down,
        TileBehavior.BlockEastAndWest => side is Direction.Left or Direction.Right,
        _ => false
    };

    /// <summary>Whether a tile is a rock face climbed with Rock Climb, whichever way it runs.</summary>
    public static bool IsRockFace(TileBehavior behaviour) => behaviour is TileBehavior.RockClimbNorthSouth or TileBehavior.RockClimbEastWest;

    /// <summary>Whether a rock face is climbed along a direction (north and south, or east and west).</summary>
    public static bool IsRockFace(TileBehavior behaviour, Direction along) => behaviour switch
    {
        TileBehavior.RockClimbNorthSouth => along is Direction.Up or Direction.Down,
        TileBehavior.RockClimbEastWest => along is Direction.Left or Direction.Right,
        _ => false
    };

    /// <summary>A plank for Bicycles, and whether it runs north to south; null for anything else.</summary>
    /// <summary>The way a Bicycle's ramp is jumped, or null for any other tile.</summary>
    public static Direction? RampDirection(TileBehavior behaviour) => behaviour switch
    {
        TileBehavior.BikeRampEast => Direction.Right,
        TileBehavior.BikeRampWest => Direction.Left,
        _ => null
    };

    public static bool? BikePlankRunsNorthSouth(TileBehavior behaviour) => behaviour switch
    {
        TileBehavior.BikeBridgeNorthSouth or TileBehavior.BikeBridgeNorthSouthOverSand => true,
        TileBehavior.BikeBridgeEastWest or TileBehavior.BikeBridgeEastWestOverGrass or TileBehavior.BikeBridgeEastWestOverWater
            or TileBehavior.BikeBridgeEastWestOverSand => false,
        _ => null
    };

    /// <summary>Ground a Bicycle can't be ridden onto (deep water aside): snow, marsh mud and grass taller than the rider.</summary>
    public static bool StopsBicycles(TileBehavior behaviour) => behaviour is TileBehavior.DeepSnow or TileBehavior.DeeperSnow
        or TileBehavior.DeepestSnow or TileBehavior.ShallowSnow or TileBehavior.VeryTallGrass or TileBehavior.VeryTallDarkGrass or TileBehavior.Mud or TileBehavior.DeepMud
        or TileBehavior.MarshGrass or TileBehavior.DeepMarshGrass;

    private static bool IsMudSlope(TileBehavior behaviour) => behaviour is TileBehavior.BikeSlopeTop or TileBehavior.BikeSlopeBottom;

    /// <summary>
    /// A rail of the GBA's (Emerald's <c>MB_*_RAIL</c>, plan 21 · H3), and whether it runs north to south; null for any
    /// other tile. Only the Acro Bike takes one, hopping along its length (Emerald's <c>AcroBike_TryHistoryUpdate</c> and
    /// the rail's collision in <c>GetRailCollision</c>): never on foot, never across it.
    /// </summary>
    public static bool? RailRunsNorthSouth(TileBehavior behaviour) => behaviour switch
    {
        TileBehavior.RailNorthSouth => true,
        TileBehavior.RailEastWest => false,
        _ => null
    };

    /// <summary>
    /// What happens when someone standing on (<paramref name="x"/>, <paramref name="y"/>) tries to move one tile
    /// in a direction.
    /// </summary>
    public static FieldStep Step(Map map, int x, int y, Direction dir, Walker walker)
    {
        var (dx, dy) = Delta(dir);
        int nx = x + dx, ny = y + dy;
        FieldStep No(Obstacle why) => new(StepKind.Blocked, x, y, walker.Height, Pace.Walk, walker.Mode, why);

        // Where gravity turns (the Distortion World's walls and ceilings) the step is onto another footing, whatever lies
        // beside the tile on the map: on foot alone
        if (map.Gravity?.From(x, y, dir) is { } turn)
        {
            if (walker.Mode != TravelMode.OnFoot) return No(Obstacle.Solid);
            float onto = map.HeightAt(turn.X, turn.Y);
            return map.NpcIn(turn.X, turn.Y, onto) is { } inTheWay && inTheWay != map.Follower ? No(Obstacle.Person)
                : new FieldStep(StepKind.Turn, turn.X, turn.Y, onto, Pace.Walk, walker.Mode, Obstacle.None);
        }

        if (!map.InBounds(nx, ny)) return No(Obstacle.MapEdge);
        var here = map.BehaviourAt(x, y);
        var there = map.BehaviourAt(nx, ny);

        if (ClosedToward(here, dir) || ClosedToward(there, Opposite(dir))) return No(Obstacle.Rail);

        // A ledge is hopped the way it faces, by anyone not on the water, and is a wall from every other side
        if (LedgeDirection(there) is { } facing)
        {
            int lx = nx + dx, ly = ny + dy;
            if (facing != dir || walker.Mode is TravelMode.Surfing or TravelMode.Diving || !map.IsWalkable(lx, ly)) return No(Obstacle.Ledge);
            return new FieldStep(StepKind.Hop, lx, ly, map.SurfaceAt(lx, ly, walker.Height).Height, Pace.Walk, walker.Mode, Obstacle.None);
        }

        // The tip of the Eterna Gym's hour hand is hopped over along the hand, either way, like a ledge
        // (DynamicMapFeatures_WillPlayerJumpEternaGymClock, plan 01 · M9); and so are Kalos's Gyms' ramps and poles,
        // by a skater as by a walker (plan 23, Kalos's Gyms: Korrina's rink is skated)
        if (map.Puzzle?.HopsOver(nx, ny, dir) == true)
        {
            int lx = nx + dx, ly = ny + dy;
            if (walker.Mode is not (TravelMode.OnFoot or TravelMode.Skating) || !map.IsWalkable(lx, ly)) return No(Obstacle.Ledge);
            return new FieldStep(StepKind.Hop, lx, ly, map.SurfaceAt(lx, ly, walker.Height).Height, Pace.Walk, walker.Mode, Obstacle.None);
        }

        // A gap in the Distortion World is jumped the way its tile says, over it and the tile beyond, to the third
        // tile on (PlayerAvatar_WillJumpTwiceDistortion); from any other side it is the drop it is
        if (LongJumpDirection(there) is { } across)
        {
            int lx = x + dx * LongJumpTiles, ly = y + dy * LongJumpTiles;
            if (across != dir || walker.Mode != TravelMode.OnFoot || !map.IsWalkable(lx, ly)) return No(Obstacle.Ledge);
            return new FieldStep(StepKind.Jump, lx, ly, map.SurfaceAt(lx, ly, walker.Height).Height, Pace.Walk, walker.Mode, Obstacle.None);
        }

        // A waterfall is taken north or south only: up it once the player has said yes to Waterfall, down it with a
        // Pokémon that knows the move (ov5_021E04A8: the way down needs the move and no badge, the way up the question)
        // (HeartGold's lip at a waterfall's head is crossed with it: plan 20 · J10's Tohjo Falls)
        if (there is TileBehavior.Waterfall or TileBehavior.WaterfallLip)
        {
            if (walker.Mode != TravelMode.Surfing) return No(Obstacle.Water);
            if (dir is Direction.Left or Direction.Right) return No(Obstacle.Waterfall);
            if (!walker.Moves.HasFlag(FieldMoves.Waterfall)) return No(Obstacle.Waterfall);
            if (dir == Direction.Up && !walker.Climbing) return No(Obstacle.Waterfall);
            var (tx, ty) = PastRun(map, nx, ny, dx, dy, b => b is TileBehavior.Waterfall or TileBehavior.WaterfallLip);
            if (!map.InBounds(tx, ty) || map.IsSolid(tx, ty) || !map.IsDeepWater(tx, ty)) return No(Obstacle.Waterfall);
            // ...nor onto someone in the water at its end, as a whirlpool's run and a rock face's aren't
            // (docs/bug-hunt-2026-12-05.md, 2.11)
            if (map.NpcIn(tx, ty, map.HeightAt(tx, ty)) is { } standing && standing != map.Follower) return No(Obstacle.Waterfall);
            return new FieldStep(StepKind.Climb, tx, ty, map.HeightAt(tx, ty), Pace.Fast, TravelMode.Surfing, Obstacle.None);
        }

        // A whirlpool (HeartGold's, plan 20 · J8) stops a surfer from every side until the player has said yes to
        // Whirlpool, which carries them across its run of whirlpool tiles to the open water past it, as Waterfall carries
        // them up a fall; someone on foot can't set out onto one at all
        if (there == TileBehavior.Whirlpool)
        {
            if (walker.Mode != TravelMode.Surfing) return No(Obstacle.Water);
            if (!walker.Moves.HasFlag(FieldMoves.Whirlpool) || !walker.Climbing) return No(Obstacle.Whirlpool);
            var (tx, ty) = PastRun(map, nx, ny, dx, dy, b => b == TileBehavior.Whirlpool);
            if (!map.InBounds(tx, ty) || map.IsSolid(tx, ty) || !map.IsDeepWater(tx, ty) || map.NpcIn(tx, ty, map.HeightAt(tx, ty)) != null)
                return No(Obstacle.Whirlpool);
            return new FieldStep(StepKind.Climb, tx, ty, map.HeightAt(tx, ty), Pace.Fast, TravelMode.Surfing, Obstacle.None);
        }

        // A rock face is climbed along its grain with Rock Climb, once the player has said yes to it, to the ground past it
        if (there is TileBehavior.RockClimbNorthSouth or TileBehavior.RockClimbEastWest)
        {
            if (!IsRockFace(there, dir) || walker.Mode != TravelMode.OnFoot || !walker.Moves.HasFlag(FieldMoves.RockClimb) || !walker.Climbing)
                return No(Obstacle.RockFace);
            var (tx, ty) = PastRun(map, nx, ny, dx, dy, b => b == there);
            // (nor onto a tile someone stands on: the climb ends where they are in the way, as a ramp's jump does)
            if (!map.IsWalkable(tx, ty) || map.NpcIn(tx, ty, map.HeightAt(tx, ty)) != null) return No(Obstacle.RockFace);
            return new FieldStep(StepKind.Climb, tx, ty, map.HeightAt(tx, ty), Pace.Walk, TravelMode.OnFoot, Obstacle.None);
        }

        // A ramp is jumped the way it faces on a Bicycle, from the tile before it: onto it and three tiles on in top
        // gear, one in low (PlayerAvatar_TileMove_BikeRampEast and West: JUMP_FARTHER, JUMP_NEAR_SLOW)
        if (RampDirection(there) is { } launch)
        {
            if (walker.Mode != TravelMode.Cycling || dir != launch) return No(Obstacle.Ramp);
            int reach = walker.AtFullSpeed ? 3 : 1;
            int lx = nx + dx * reach, ly = ny + dy * reach;
            if (!map.IsWalkable(lx, ly) || map.NpcIn(lx, ly, map.SurfaceAt(lx, ly, walker.Height).Height) != null) return No(Obstacle.Ramp);
            return new FieldStep(StepKind.Jump, lx, ly, map.SurfaceAt(lx, ly, walker.Height).Height, PaceOn(here, walker), walker.Mode, Obstacle.None);
        }

        // (Black 2's water's edge is blocked to a walker, who meets it as the water it is, and ridden over by a surfer: plan 22 · U7)
        if (map.IsSolid(nx, ny))
        {
            if (there != TileBehavior.SurfEdge) return No(Obstacle.Solid);
            if (walker.Mode != TravelMode.Surfing) return No(Obstacle.Water);
        }
        // A gate of the Fortree Gym's that can't be pushed round stands in the way like a rail (plan 21 · H6,
        // CheckForRotatingGatePuzzleCollision, asked after the tile's own collision)
        if (map.Puzzle?.Bars(map, nx, ny, dir) == true) return No(Obstacle.Rail);

        var (height, onDeck) = map.SurfaceAt(nx, ny, walker.Height);
        // A floor a Gym's puzzle lays over the tile (the Pastoria Gym's water) carries whoever it is above the room's
        // own plate for and nearer to, the plate winning a tie (TerrainCollisionManager's height from a dynamic plate)
        bool afloat = false;
        if (map.Puzzle?.FloorAt(nx, ny, walker.Height) is { } floor && floor > height && MathF.Abs(floor - walker.Height) < MathF.Abs(height - walker.Height))
        {
            (height, onDeck, afloat) = (floor, false, true);
        }
        if (map.NpcIn(nx, ny, height) is { } someone && someone != map.Follower) return No(Obstacle.Person);
        // On a GBA game's map water is one level to a surfer (plan 19 · K6, part b): its elevation is "any level", and
        // drawn at its banks' levels it runs down the Seafoam Islands' rapids in steps nobody surfing ever meets
        bool oneLevel = map.WaterIsOneLevel && walker.Mode == TravelMode.Surfing && !onDeck
            && TileBehaviors.IsSurfable(here) && TileBehaviors.IsSurfable(there) && here != TileBehavior.Waterfall && there != TileBehavior.Waterfall;
        // And its stairs join any two levels (plan 21 · H4): the original lets a walker onto a tile of elevation 0 from any
        // elevation and off it onto any, and some of Emerald's stairs climb two levels in a single tile (Route 114's ways
        // down to Meteor Falls), steeper than a step; along its slope such a stair is never a cliff
        bool stairs = map.WaterIsOneLevel && walker.Mode != TravelMode.Surfing && !onDeck
            && (SlopedAlong(map, x, y, dir) || SlopedAlong(map, nx, ny, dir));
        if (!oneLevel && !stairs && MathF.Abs(height - walker.Height) >= StepLimit) return No(Obstacle.Cliff);
        if (map.Puzzle?.Refuses(map, nx, ny, walker.Height, afloat) == true) return No(Obstacle.Solid);
        bool water = TileBehaviors.IsSurfable(there) && !onDeck;

        if (walker.Mode == TravelMode.Surfing)
        {
            // Water carries on; anything else open is the shore
            return water
                ? new FieldStep(StepKind.Walk, nx, ny, height, Pace.Fast, TravelMode.Surfing, Obstacle.None)
                : new FieldStep(StepKind.Land, nx, ny, height, Pace.Walk, TravelMode.OnFoot, Obstacle.None);
        }
        // (a floor of its own under the sea, laid as a pool of dark water, is swum: plan 21 · H12, part a, where the floor
        // under Route 134 leads to the Sealed Chamber's passage, as Emerald's underwater avatar goes over water tiles)
        if (water && !(walker.Mode == TravelMode.Diving && map.IsUnderwater && there == TileBehavior.DiveWater)) return No(Obstacle.Water);

        // A muddy slope is ridden up only at full speed: Platinum's Bicycle in its fast gear, or Emerald's Mach Bike
        // (MB_MUDDY_SLOPE, which plan 18 · W6 reads as the foot of Platinum's slope)
        if (dir == Direction.Up && (IsMudSlope(there) || IsMudSlope(here)) && !walker.AtFullSpeed) return No(Obstacle.MudSlope);

        // A bumpy slope is hopped up only on the Acro Bike, and a rail ridden only on it and along its length (plan 21 · H3)
        bool acro = walker.Mode == TravelMode.Cycling && walker.Bike == BikeKind.Acro;
        if (dir == Direction.Up && (there == TileBehavior.BumpySlope || here == TileBehavior.BumpySlope) && !acro) return No(Obstacle.AcroBike);
        if (RailRunsNorthSouth(there) is { } railNorthSouth)
        {
            if (!acro) return No(Obstacle.AcroBike);
            if (railNorthSouth != (dir is Direction.Up or Direction.Down)) return No(Obstacle.Rail);
        }
        // ... and is left only along its length too
        if (RailRunsNorthSouth(here) is { } onRail && onRail != (dir is Direction.Up or Direction.Down)) return No(Obstacle.Rail);

        // A Bicycle's plank is the deck's: whoever walks on the ground under it (a road through the gorge beneath Route
        // 210's bridge) is not on it (plan 01 · M7)
        var plank = map.DeckAt(nx, ny) != null && !onDeck ? null : BikePlankRunsNorthSouth(there);
        if (walker.Mode == TravelMode.Cycling)
        {
            if (StopsBicycles(there)) return No(Obstacle.NoBicycles);
            // A plank is ridden along, never across
            if (plank is { } northSouth && northSouth != (dir is Direction.Up or Direction.Down)) return No(Obstacle.Rail);
        }
        else if (plank != null) return No(Obstacle.BicyclesOnly);

        // A drift of snow too deep for anyone on foot, on skates or on a Bicycle is crossed only on a ridden Pokémon's back
        // (X and Y's Route 17, the Mamoswine Road: plan 23, Kalos's Mamoswine ride)
        if (there == TileBehavior.SnowDrift && walker.Mode != TravelMode.Riding) return No(Obstacle.Drift);
        // Rough ground is crossed only on Mudsdale's back (Sun and Moon's Mudsdale Gallop: plan 23, Alola's rough ground)
        if (there == TileBehavior.RoughGround && !(walker.Mode == TravelMode.Riding && RidePager.CrossesRoughGround(walker.Steed))) return No(Obstacle.Rough);

        // Skates take no tall grass and no stairs (plan 23 · Z1): X and Y's skater steps off them there
        if (walker.Mode == TravelMode.Skating && RefusesSkates(map, x, y, nx, ny, dir)) return No(Obstacle.Skates);

        return new FieldStep(StepKind.Walk, nx, ny, height, PaceOn(here, walker), walker.Mode, Obstacle.None);
    }

    /// <summary>
    /// A step one of the eight ways (plan 30 · FM2, stage 1): a cardinal heading is <see cref="Step"/> itself; a
    /// diagonal is open only where it is plain walking all round the corner it cuts, the user's ruling of 2026-11-02
    /// (decision 8). Each of its two cardinal neighbours must be a plain <see cref="StepKind.Walk"/> from here, the
    /// diagonal tile a plain walk on from each of them, both ways landing at the same height, and none of the four
    /// tiles one whose rule is more than walking (<see cref="RefusesDiagonal"/>: a ledge, ice, a moving floor, a stair,
    /// a ramp, a plank, a rail, a warp panel, a hole), nor a slope, nor a warp on the diagonal tile (a door is walked
    /// into from its front), nor anywhere a Gym's puzzle lays its pieces. So a diagonal reaches nothing two cardinal
    /// steps don't, and cuts no corner past a wall, a tree, a person, water or a cliff. Each leg is asked of
    /// <see cref="Step"/>, so every rule of <c>player_move.c</c> a cardinal step obeys holds for both halves of the
    /// diagonal: there is no second rule of collision. Refused, the step is <see cref="StepKind.Blocked"/> at
    /// (<paramref name="x"/>, <paramref name="y"/>); the player then tries the cardinal parts (<see cref="Player"/>).
    /// </summary>
    public static FieldStep StepDiagonal(Map map, int x, int y, Heading heading, Walker walker)
    {
        if (heading.Cardinal() is { } cardinal) return Step(map, x, y, cardinal, walker);
        var (vertical, horizontal) = heading.Parts();
        var (dx, dy) = heading.Delta();
        int tx = x + dx, ty = y + dy;
        FieldStep No(Obstacle why) => new(StepKind.Blocked, x, y, walker.Height, Pace.Walk, walker.Mode, why);

        if (!map.InBounds(tx, ty)) return No(Obstacle.MapEdge);
        // A Gym's puzzle turns, floods and lifts its tiles a cardinal step at a time: none of its rooms is crossed slantwise
        if (map.Puzzle != null) return No(Obstacle.Solid);
        // The four tiles of the corner: here, the two neighbours and the diagonal tile itself
        (int X, int Y)[] corner = { (x, y), (x, y + dy), (x + dx, y), (tx, ty) };
        foreach (var (cx, cy) in corner)
        {
            if (!map.InBounds(cx, cy)) return No(Obstacle.MapEdge);
            if (RefusesDiagonal(map.BehaviourAt(cx, cy))) return No(Obstacle.Solid);
            if (map.SlopeAt(cx, cy) != (0f, 0f)) return No(Obstacle.Cliff);
        }
        if (map.GetWarpAt(tx, ty) != null) return No(Obstacle.Solid);

        // Round the corner both ways, each leg a plain walk
        var first = Step(map, x, y, vertical, walker);
        var across = Step(map, x, y, horizontal, walker);
        if (first.Kind != StepKind.Walk) return No(first.Obstacle == Obstacle.None ? Obstacle.Solid : first.Obstacle);
        if (across.Kind != StepKind.Walk) return No(across.Obstacle == Obstacle.None ? Obstacle.Solid : across.Obstacle);
        var thenAcross = Step(map, first.X, first.Y, horizontal, walker with { Height = first.Height, Mode = first.Mode });
        var thenUp = Step(map, across.X, across.Y, vertical, walker with { Height = across.Height, Mode = across.Mode });
        if (thenAcross.Kind != StepKind.Walk) return No(thenAcross.Obstacle == Obstacle.None ? Obstacle.Solid : thenAcross.Obstacle);
        if (thenUp.Kind != StepKind.Walk) return No(thenUp.Obstacle == Obstacle.None ? Obstacle.Solid : thenUp.Obstacle);
        if ((thenAcross.X, thenAcross.Y) != (tx, ty) || (thenUp.X, thenUp.Y) != (tx, ty)) return No(Obstacle.Solid);
        // The two ways round must agree on the ground they come to: a deck over a road is no diagonal from one side only
        if (MathF.Abs(thenAcross.Height - thenUp.Height) > 0.01f || thenAcross.Mode != thenUp.Mode) return No(Obstacle.Cliff);
        // Water's edge, a skater's refusal and every change of travel are cardinal steps alone
        if (first.Mode != walker.Mode || across.Mode != walker.Mode || thenAcross.Mode != walker.Mode) return No(Obstacle.Solid);

        return new FieldStep(StepKind.Walk, tx, ty, thenAcross.Height, first.Pace, walker.Mode, Obstacle.None);
    }

    /// <summary>
    /// A tile no diagonal step goes onto, off or past (plan 30 · FM2, decision 8): one whose rule is more than plain
    /// walking. Ledges and the Distortion World's gaps, ice and every moving floor and current, the Cycling Road's
    /// pull, stairs and escalators, a Bicycle's ramp, plank or muddy slope, a GBA rail or bumpy slope, waterfalls,
    /// whirlpools and rock faces, warp panels, holes and doors.
    /// </summary>
    public static bool RefusesDiagonal(TileBehavior behaviour) =>
        LedgeDirection(behaviour) != null || LongJumpDirection(behaviour) != null || RampDirection(behaviour) != null
        || BikePlankRunsNorthSouth(behaviour) != null || RailRunsNorthSouth(behaviour) != null || IsMudSlope(behaviour)
        || Carries(behaviour, Direction.Down) != null || Pulls(behaviour, TravelMode.Cycling) != null
        || behaviour is TileBehavior.BumpySlope or TileBehavior.Waterfall or TileBehavior.WaterfallLip or TileBehavior.Whirlpool
            or TileBehavior.RockClimbNorthSouth or TileBehavior.RockClimbEastWest or TileBehavior.StairsEast or TileBehavior.StairsWest
            or TileBehavior.Escalator or TileBehavior.EscalatorFacingBack or TileBehavior.WarpPanel or TileBehavior.Hole
            or TileBehavior.Door or TileBehavior.Spinner;

    /// <summary>
    /// Whether a step from one tile to the next is no ground for skates (plan 23 · Z1): either tile tall grass, deep
    /// snow or mud, or a stair: a slope met along its fall, or a tile of the side stairs.
    /// </summary>
    public static bool RefusesSkates(Map map, int x, int y, int nx, int ny, Direction dir)
    {
        var there = map.BehaviourAt(nx, ny);
        if (map.IsTallGrass(nx, ny) || StopsBicycles(there)) return true;
        if (there is TileBehavior.StairsEast or TileBehavior.StairsWest || map.BehaviourAt(x, y) is TileBehavior.StairsEast or TileBehavior.StairsWest) return true;
        return SlopedAlong(map, x, y, dir) || SlopedAlong(map, nx, ny, dir);
    }

    /// <summary>
    /// The glide of skates let go of (plan 23 · Z1): one tile on the way the skater was going, as ice's
    /// <see cref="Carries"/> takes a slider, if a skater could take that step; null where the way is shut, which only
    /// stops them. Never onto a warp, so a glide never takes a door by itself.
    /// </summary>
    public static FieldStep? Coast(Map map, int x, int y, Direction dir, Walker walker)
    {
        if (walker.Mode != TravelMode.Skating) return null;
        var step = Step(map, x, y, dir, walker);
        if (step.Kind != StepKind.Walk || map.GetWarpAt(step.X, step.Y) != null) return null;
        return step;
    }

    // The first tile past a run of tiles of one kind, going one way
    private static (int X, int Y) PastRun(Map map, int x, int y, int dx, int dy, Func<TileBehavior, bool> inRun)
    {
        while (map.InBounds(x, y) && inRun(map.BehaviourAt(x, y)))
        {
            x += dx;
            y += dy;
        }
        return (x, y);
    }

    /// <summary>
    /// How fast a step is taken from a tile: deep snow slows a walker by its depth and nobody runs in it or in
    /// mud; a surfer goes at a run; a Bicycle is faster still.
    /// </summary>
    public static Pace PaceOn(TileBehavior underfoot, Walker walker) => walker.Mode switch
    {
        // Sharpedo's Jet goes at a bicycle's top speed over the water (plan 23, Alola's water ride)
        TravelMode.Surfing => RidePager.Rams(walker.Steed) ? Pace.Fastest : Pace.Fast,
        // Under the sea nobody runs (Emerald's PlayerNotOnBikeMoving walks a diver at the normal pace)
        TravelMode.Diving => Pace.Walk,
        TravelMode.Cycling => walker.AtFullSpeed ? Pace.Fastest : Pace.Fast,
        // Skates go at a run's pace wherever they go at all (plan 23 · Z1)
        TravelMode.Skating => Pace.Fast,
        // A ride gallops at a run's pace, deep snow and mud included (plan 23, wave 91)
        TravelMode.Riding => underfoot == TileBehavior.SnowDrift ? Pace.Walk : Pace.Fast,
        _ => underfoot switch
        {
            TileBehavior.DeepestSnow => Pace.Slowest,
            TileBehavior.DeeperSnow or TileBehavior.DeepMud or TileBehavior.DeepMarshGrass => Pace.Slow,
            TileBehavior.DeepSnow or TileBehavior.Mud or TileBehavior.MarshGrass => Pace.Walk,
            _ => walker.Sneaking ? Pace.Sneak : walker.Running ? Pace.Fast : Pace.Walk
        }
    };

    /// <summary>Tiles a second at each pace: a walk is the game's 4.5, a run 8.</summary>
    public static float TilesPerSecond(Pace pace) => pace switch
    {
        Pace.Slowest => 1.125f,
        Pace.Slow => 2.25f,
        Pace.Walk => 4.5f,
        Pace.Fast => 8f,
        Pace.Sneak => 3f,
        _ => 12f
    };

    /// <summary>
    /// Where the tile someone has just arrived on takes them next, whatever they press: ice keeps them sliding
    /// the way they came until something stops them, and a moving floor carries them its own way. Null lets
    /// them stand.
    /// </summary>
    public static Direction? Carries(TileBehavior underfoot, Direction arrivedMoving) => underfoot switch
    {
        TileBehavior.Ice => arrivedMoving,
        TileBehavior.SlideEast => Direction.Right,
        TileBehavior.SlideWest => Direction.Left,
        TileBehavior.SlideNorth => Direction.Up,
        TileBehavior.SlideSouth => Direction.Down,
        // A GBA current (plan 19 · K6, part b: the Seafoam Islands' lowest floors; FireRed's MB_*_CURRENT, which force
        // the surfer's step): only a surfer stands on it, and it takes them on its own way until calm water
        TileBehavior.CurrentEast => Direction.Right,
        TileBehavior.CurrentWest => Direction.Left,
        TileBehavior.CurrentNorth => Direction.Up,
        TileBehavior.CurrentSouth => Direction.Down,
        _ => null
    };

    /// <summary>
    /// The Cycling Road's slope (plan 19 · K6; FireRed's <c>MB_CYCLING_ROAD_PULL_DOWN</c>, read by plan 18 · W6 as
    /// <see cref="TileBehavior.CyclingRoadPull"/>): a rider who steers nowhere is pulled one step south at a time, as
    /// FireRed's bicycle rolls down it; one who steers goes where they steer, uphill too. Someone on foot stands.
    /// Null where nothing pulls.
    /// </summary>
    public static Direction? Pulls(TileBehavior underfoot, TravelMode mode) =>
        underfoot == TileBehavior.CyclingRoadPull && mode == TravelMode.Cycling ? Direction.Down : null;

    /// <summary>
    /// A GBA spin (plan 19 · K5, part b; FireRed's <c>TryUpdatePlayerSpinDirection</c>): the Rocket Hideout's arrows
    /// are slides (<see cref="TileBehavior.SlideEast"/> and its kin) on a map that has stop tiles
    /// (<see cref="TileBehavior.Spinner"/>, <see cref="Map.HasSpinStops"/>), and there a spin goes on over plain floor
    /// in the last arrow's way until a stop tile or something in the way ends it. Platinum's own slides (the Fuego
    /// Ironworks') are on maps with no stop tiles, and end on plain floor as they always did. What the spin is after a
    /// step that came to <paramref name="underfoot"/>, the slide there being <paramref name="carried"/>.
    /// </summary>
    public static Direction? Spins(Map map, TileBehavior underfoot, Direction? carried, Direction? spinning)
    {
        if (underfoot == TileBehavior.Spinner) return null;
        if (carried != null) return underfoot is >= TileBehavior.SlideEast and <= TileBehavior.SlideSouth && map.HasSpinStops ? carried : null;
        return spinning;
    }

    /// <summary>
    /// Whether someone on foot who faces a direction stands at the edge of deep water they could surf out onto
    /// (still water or a river within a step's height; not a waterfall, and not from a bridge's deck).
    /// </summary>
    public static bool CanStartSurf(Map map, int x, int y, Direction dir, Walker walker)
    {
        if (walker.Mode != TravelMode.OnFoot) return false;
        var (dx, dy) = Delta(dir);
        int nx = x + dx, ny = y + dy;
        if (!map.InBounds(nx, ny) || map.GetNpcAt(nx, ny) != null) return false;
        var there = map.BehaviourAt(nx, ny);
        // (Black 2's water's edge is blocked to a walker and is where Surf begins, plan 22 · U7)
        if (map.IsSolid(nx, ny) && there != TileBehavior.SurfEdge) return false;
        if (!TileBehaviors.IsSurfable(there) || there is TileBehavior.Waterfall or TileBehavior.Whirlpool) return false;
        if (ClosedToward(map.BehaviourAt(x, y), dir) || ClosedToward(there, Opposite(dir))) return false;
        var (height, onDeck) = map.SurfaceAt(nx, ny, walker.Height);
        return !onDeck && MathF.Abs(height - walker.Height) < StepLimit;
    }

    /// <summary>
    /// Whether a surfer on (<paramref name="x"/>, <paramref name="y"/>) can dive (plan 21 · H5; Emerald's
    /// <c>TrySetDiveWarp</c> and <c>MetatileBehavior_IsDiveable</c>): they know Dive, they are on dark water
    /// (<see cref="TileBehavior.DiveWater"/>) and the area there has a sea floor under it (<see cref="Map.DiveAt"/>),
    /// where they come down on the same tile. The Mind Badge is the field move's to ask (<see cref="FieldMoveRules"/>).
    /// </summary>
    public static bool CanDive(Map map, int x, int y, Walker walker) =>
        walker.Mode == TravelMode.Surfing && walker.Moves.HasFlag(FieldMoves.Dive) && map.InBounds(x, y)
        && map.BehaviourAt(x, y) == TileBehavior.DiveWater && map.DiveAt(x, y) != null;

    /// <summary>
    /// Whether a diver on (<paramref name="x"/>, <paramref name="y"/>) of the sea floor can come up (plan 21 · H5;
    /// Emerald's <c>MetatileBehavior_IsUnableToEmerge</c>): anywhere the area has the sea above it
    /// (<see cref="Map.EmergeAt"/>), but on the floor and the seaweed under rock or a ledge of the sea above
    /// (<see cref="TileBehavior.NoSurfacing"/>, <see cref="TileBehavior.SeaweedNoSurfacing"/>).
    /// </summary>
    public static bool CanSurface(Map map, int x, int y) =>
        map.IsUnderwater && map.InBounds(x, y) && map.EmergeAt(x, y) != null
        && map.BehaviourAt(x, y) is not (TileBehavior.NoSurfacing or TileBehavior.SeaweedNoSurfacing);

    /// <summary>
    /// Whether a diver coming up onto (<paramref name="x"/>, <paramref name="y"/>) of the sea above finds open water
    /// to surf on there: the tile the original's map leaves for them, which the import holds to be so.
    /// </summary>
    public static bool SurfacesOnto(Map above, int x, int y) =>
        above.InBounds(x, y) && !above.IsSolid(x, y) && TileBehaviors.IsSurfable(above.BehaviourAt(x, y));

    /// <summary>
    /// Whether a boulder can be pushed a tile on with Strength: the tile beyond is open ground it could be walked
    /// onto at its own height, with nobody there (the original asks the boulder's own step for a collision,
    /// <c>sub_02063EBC</c>): no water, no ledge, no cliff, nothing solid.
    /// </summary>
    public static bool CanPush(Map map, NPC boulder, Direction dir)
    {
        var (dx, dy) = Delta(dir);
        // A pit takes a boulder whatever the tile is, rock or the edge of nothing (the original asks
        // DistWorld_WillBoulderBeAtFallLocation where the boulder's own step is refused), unless someone stands on it
        if (map.BoulderPits.ContainsKey((boulder.GridX + dx, boulder.GridY + dy)))
            return map.NPCs.At(boulder.GridX + dx, boulder.GridY + dy, boulder, static (n, pushed) => n != pushed) == null;
        var step = Step(map, boulder.GridX, boulder.GridY, dir, new Walker(TravelMode.OnFoot, map.HeightAt(boulder.GridX, boulder.GridY)));
        // The step's rule lets the player walk into whoever travels with them, who makes way; a boulder they can't
        // make way for (docs/bug-hunt-2026-12-05.md, 2.11)
        return step.Kind == StepKind.Walk && step.X == boulder.GridX + dx && step.Y == boulder.GridY + dy
            && map.GetWarpAt(step.X, step.Y) == null
            && (map.Follower is not { } follower || (follower.GridX, follower.GridY) != (step.X, step.Y));
    }

    /// <summary>
    /// Where a block of ice pushed a way comes to rest (plan 20 · J11; <see cref="NPC.IceBlockType"/>), and how many
    /// tiles it slides: a tile at a time as a boulder is pushed (<see cref="CanPush"/>: open ground at its own level,
    /// nobody there, no way out), and on while the tile it has come onto is ice, as a slider goes. Nought tiles where
    /// the first tile is refused: the block stays and stops whoever ran into it.
    /// </summary>
    public static (int X, int Y, int Tiles) IceBlockRun(Map map, NPC block, Direction dir)
    {
        var (dx, dy) = Delta(dir);
        int x = block.GridX, y = block.GridY, tiles = 0;
        // Never further than the map is across, whatever the ice
        while (tiles < map.Width + map.Height)
        {
            int nx = x + dx, ny = y + dy;
            var step = Step(map, x, y, dir, new Walker(TravelMode.OnFoot, map.HeightAt(x, y)));
            if (step.Kind != StepKind.Walk || step.X != nx || step.Y != ny || map.GetWarpAt(nx, ny) != null
                || map.NPCs.At(nx, ny, block, static (n, pushed) => n != pushed) != null)
                break;
            (x, y) = (nx, ny);
            tiles++;
            if (map.BehaviourAt(x, y) != TileBehavior.Ice) break;
        }
        return (x, y, tiles);
    }

    /// <summary>The seconds a pushed block of ice takes over each tile of its slide: the ice's own pace, a slider's at nought.</summary>
    public static float IceBlockSecondsATile => 1f / IceSlide.TilesPerSecond(0);

    /// <summary>What a party can do in the field: the moves its Pokémon know that open the way.</summary>
    public static FieldMoves MovesOf(Models.Party party)
    {
        var moves = FieldMoves.None;
        // A Pokémon that has fainted can still carry its trainer, as in the original; an Egg carries nobody, whatever
        // move its father handed down to it (ScrCmd_FindPartySlotWithMove passes an Egg by)
        foreach (var pokemon in party.Members)
        {
            if (pokemon.IsEgg) continue;
            foreach (var move in pokemon.Moves)
            {
                moves |= move.Name switch
                {
                    "Surf" => FieldMoves.Surf,
                    "Waterfall" => FieldMoves.Waterfall,
                    "Rock Climb" => FieldMoves.RockClimb,
                    "Flash" => FieldMoves.Flash,
                    "Whirlpool" => FieldMoves.Whirlpool,
                    "Dive" => FieldMoves.Dive,
                    _ => FieldMoves.None
                };
            }
        }
        return moves;
    }
}
