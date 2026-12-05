using System;
using System.Linq;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// A trainer catching the player's eye, as in Platinum: a "!" pops up over the trainer, who then walks up to the
/// player; the player turns to face them and the challenge follows. The player can't move while it plays.
/// </summary>
public sealed class TrainerApproach
{
    public const float ExclaimTime = 0.7f;
    public const float StepsPerSecond = 4.5f; // the player's walking pace
    public const float TurnTime = 0.2f;

    public NPC Trainer { get; }

    /// <summary>The trainer stands in front of the player, face to face.</summary>
    public bool IsDone { get; private set; }

    private readonly int dx, dy;
    private int stepsLeft;
    private bool stepping;
    private float stepProgress;
    private float turnTimer = TurnTime;

    // Whether the player turns to face this trainer once they stand face to face: the first of two who came together
    private readonly bool turnPlayer;

    public TrainerApproach(NPC trainer, Player player, bool turnPlayer = true)
    {
        Trainer = trainer;
        this.turnPlayer = turnPlayer;
        // One who watches every way turns to whoever they saw before they come up (the original hands the approach
        // the direction the look succeeded in)
        if (trainer.WatchesAllWays && Toward(trainer, player.GridX, player.GridY) is { } seenAt) trainer.Facing = seenAt;
        (dx, dy) = Step(trainer.Facing);
        stepsLeft = Math.Abs(player.GridX - trainer.GridX) + Math.Abs(player.GridY - trainer.GridY) - 1;

        trainer.LeavePost();
        trainer.HasSpottedPlayer = true;
        trainer.ExclamationTimer = ExclaimTime;
    }

    /// <summary>The first trainer still waiting for a battle who is looking at the tile, or null; one other than <paramref name="except"/>, when given.</summary>
    public static NPC? FindSpotter(Map map, int x, int y, NPC? except = null, float? height = null) =>
        map.NPCs.Near(x, y, SightReach).FirstOrDefault(n => n != except && n.IsTrainer && !n.HasBattled && n.TrainerData != null && CanSee(map, n, x, y, height)
            && (except?.TrainerData == null || n.TrainerData!.Id != except.TrainerData.Id));

    /// <summary>
    /// How far off a trainer who sees a tile can stand, at the very most: only the people this near are asked whether
    /// they do (plan 01 · M12). Platinum's longest sight is six tiles; a test holds every trainer's under this.
    /// </summary>
    public const int SightReach = 16;

    /// <summary>
    /// Trainers look straight ahead for as many tiles as their sight range, and not past anything they
    /// couldn't walk through (walls, trees, ledges, other people). Given the height the player stands at, a trainer
    /// on another of a Gym's floors doesn't see them (the Canalave Gym's, one over another), nor past what the puzzle
    /// closes on their own.
    /// </summary>
    /// <remarks>
    /// The original asks the trainer's own collision of every tile on the way (<c>trainer_encounter.c</c>,
    /// <c>IsPathInterrupted</c>), so what stops a look is what would stop that trainer: land for a swimmer, as water
    /// for someone on foot. A trainer in the water therefore sees along it, to a player on the water: asked whether
    /// each tile could be walked, a swimmer saw the tile beside them and nothing beyond (thirty-three of Sinnoh's
    /// have a sight of up to six). And one who watches every way (<see cref="NPC.WatchesAllWays"/>) is asked north,
    /// south, west and east, in the original's order.
    /// </remarks>
    public static bool CanSee(Map map, NPC npc, int x, int y, float? height = null)
    {
        int range = npc.TrainerData?.SightRange ?? 0;
        float level = npc.Level ?? map.HeightAt(npc.GridX, npc.GridY);
        if (height is { } h && map.Puzzle?.Apart(level, h) == true) return false;
        if (!npc.WatchesAllWays) return SeesAlong(map, npc, npc.Facing, range, level, x, y);
        foreach (var way in EveryWay)
            if (SeesAlong(map, npc, way, range, level, x, y)) return true;
        return false;
    }

    // The original's order of directions: north, south, west, east
    private static readonly Direction[] EveryWay = { Direction.Up, Direction.Down, Direction.Left, Direction.Right };

    private static bool SeesAlong(Map map, NPC npc, Direction way, int range, float level, int x, int y)
    {
        var (sx, sy) = Step(way);
        bool swims = Swims(map, npc);
        for (int d = 1; d <= range; d++)
        {
            int tx = npc.GridX + sx * d, ty = npc.GridY + sy * d;
            if (map.Puzzle?.BlocksSight(tx, ty, level) == true) return false;
            if (swims)
            {
                // Along the water and no further: every tile to the player's, and the player's own, is open water
                if (!OpenWater(map, tx, ty)) return false;
                if (tx == x && ty == y) return true;
                if (map.NPCs.At(tx, ty) != null) return false;
                continue;
            }
            if (tx == x && ty == y) return true;
            if (!map.IsWalkable(tx, ty)) return false;
        }
        return false;
    }

    /// <summary>Whether a trainer waits in the water: on a tile that is surfed, with no deck to stand on over it.</summary>
    public static bool Swims(Map map, NPC npc) => npc.Level == null && OpenWater(map, npc.GridX, npc.GridY);

    private static bool OpenWater(Map map, int x, int y) =>
        map.InBounds(x, y) && !map.IsSolid(x, y) && TileBehaviors.IsSurfable(map.BehaviourAt(x, y)) && map.DeckAt(x, y) == null;

    /// <summary>The way from someone to a tile on their own row or column; null for a tile on neither, or their own.</summary>
    private static Direction? Toward(NPC from, int x, int y) =>
        x == from.GridX && y < from.GridY ? Direction.Up
        : x == from.GridX && y > from.GridY ? Direction.Down
        : y == from.GridY && x < from.GridX ? Direction.Left
        : y == from.GridY && x > from.GridX ? Direction.Right
        : null;

    public void Update(float dt, Player player)
    {
        if (IsDone) return;
        player.StandStill(dt);

        // The "!" comes first; the trainer stays put until it is gone
        if (Trainer.HasSpottedPlayer)
        {
            Trainer.ExclamationTimer -= dt;
            if (Trainer.ExclamationTimer > 0f) return;
            Trainer.ExclamationTimer = 0f;
            Trainer.HasSpottedPlayer = false;
            BeginStep(player);
            return;
        }

        Trainer.WalkBlend += ((stepping ? 1f : 0f) - Trainer.WalkBlend) * Math.Min(1f, dt * 12f);

        if (stepping)
        {
            stepProgress += StepsPerSecond * dt;
            Trainer.WalkCycle += StepsPerSecond * dt * 0.5f;
            if (stepProgress >= 1f)
            {
                BeginStep(player);
            }
            else
            {
                Trainer.StepOffsetX = -dx * (1f - stepProgress);
                Trainer.StepOffsetY = -dy * (1f - stepProgress);
            }
            return;
        }

        // Face to face for a moment before the trainer speaks
        turnTimer -= dt;
        if (turnTimer <= 0f)
        {
            Trainer.WalkBlend = 0f;
            IsDone = true;
        }
    }

    /// <summary>Starts the next step toward the player, or stops next to them and has the player turn around.</summary>
    private void BeginStep(Player player)
    {
        Trainer.StepOffsetX = Trainer.StepOffsetY = 0f;
        stepProgress = 0f;
        stepping = stepsLeft > 0;

        if (stepping)
        {
            // The grid position is where the step ends; the offset slides the character there
            stepsLeft--;
            Trainer.GridX += dx;
            Trainer.GridY += dy;
            Trainer.StepOffsetX = -dx;
            Trainer.StepOffsetY = -dy;
        }
        else if (turnPlayer)
        {
            player.Facing = Opposite(Trainer.Facing);
        }
    }

    private static (int X, int Y) Step(Direction facing) => facing switch
    {
        Direction.Up => (0, -1),
        Direction.Down => (0, 1),
        Direction.Left => (-1, 0),
        _ => (1, 0)
    };

    private static Direction Opposite(Direction facing) => facing switch
    {
        Direction.Up => Direction.Down,
        Direction.Down => Direction.Up,
        Direction.Left => Direction.Right,
        _ => Direction.Left
    };
}
