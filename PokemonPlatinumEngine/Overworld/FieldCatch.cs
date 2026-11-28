using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>How a ball thrown from the field ended (plan 23 · Z18).</summary>
public enum FieldThrowEnd
{
    /// <summary>The Pokémon stood further than the ball carries: it lands short, is picked up again and costs nothing.</summary>
    FellShort,
    Caught,
    BrokeFree
}

/// <summary>What a Pokémon that broke out of a ball thrown from the field does next (plan 23 · Z18; ours).</summary>
public enum FieldEscape
{
    None,
    /// <summary>It stays where it is, now facing the thrower: another ball may be thrown, but never at its back.</summary>
    Stays,
    /// <summary>It runs off and is gone from the field.</summary>
    Flees,
    /// <summary>It turns on the thrower: a battle, met through the field's own wild battle.</summary>
    Fights
}

/// <summary>The three ways a ball flies in the field (plan 23 · Z18): Hisui's Feather family far and flat, its Heavy family short and high, the rest between.</summary>
public enum FieldBallFlight { Plain, Long, Short }

/// <summary>A ball thrown from the field and what came of it: the shakes (4 caught) and whether it was a critical capture.</summary>
public sealed record FieldThrowResult(FieldThrowEnd End, int Shakes, bool Critical, FieldEscape Escape);

/// <summary>
/// Catching from the field (plan 23 · Z18; <c>docs/mechanics/rulings.md</c>, "Catching from the field"): a ball thrown
/// at a wild Pokémon that stands in sight, with no battle. GPU-free, and geometry-free too: a throw is a ball, a
/// distance in tiles, whether the Pokémon had its back to the thrower and the generator it draws on, so the same rules
/// serve a grid map's tiles and, should Hisui ever move to plan 32's open world, metres turned into tiles.
/// <para>
/// The catch itself is the battle's (<see cref="CatchCalculator.Throw"/> at turn 0, under the battle conditions of the
/// place and the game's rules), so a throw's odds are a battle's first-turn ball's to the roll. A throw at a Pokémon's
/// back counts its species' rate twice over (<see cref="CatchCalculator.UnawareTimes"/>). Each ball carries as far as
/// its family lets it (<see cref="ReachOf"/>, ours: Legends: Arceus publishes no distances). One that breaks free stays,
/// runs or turns to fight (<see cref="Escape"/>); an alpha always fights.
/// </para>
/// </summary>
public static class FieldCatch
{
    /// <summary>How far, in tiles, a ball of no family of its own carries.</summary>
    public const int PlainReach = 5;

    /// <summary>The furthest any ball carries: the Jet Ball's. Nothing further off is aimed at.</summary>
    public const int Furthest = 10;

    /// <summary>How far, in tiles, a Pokémon of the team is sent at a wild one to battle it (plan 23 · Z18, second part; ours): a plain ball's reach.</summary>
    public const int SendReach = PlainReach;

    /// <summary>Of a hundred, a Pokémon that broke free turns to fight below this, runs below <see cref="FleesUnder"/>, and stays otherwise.</summary>
    public const int FightsUnder = 35, FleesUnder = 70;

    /// <summary>
    /// How far a ball carries, in tiles (ours): the Feather, Wing and Jet Balls 7, 8 and 10; the Heavy, Leaden and Gigaton
    /// Balls 3, short and high (Hisui's Heavy Ball and Johto's are one item: its catch is Johto's weight rule everywhere,
    /// its short throw Hisui's); every other ball <see cref="PlainReach"/>.
    /// </summary>
    public static int ReachOf(string ball) => ball switch
    {
        "Feather Ball" => 7,
        "Wing Ball" => 8,
        "Jet Ball" => Furthest,
        "Heavy Ball" or "Leaden Ball" or "Gigaton Ball" => 3,
        _ => PlainReach
    };

    /// <summary>Whether a ball may be thrown from the field: any but those only a place of their own throws (the Safari, Park and Sport Balls).</summary>
    public static bool Throwable(string ball) => ball is not ("Safari Ball" or "Park Ball" or "Sport Ball");

    /// <summary>How a ball flies: the Feather family far and flat, the Heavy family lobbed high, the rest between.</summary>
    public static FieldBallFlight FlightOf(string ball) => ball switch
    {
        "Feather Ball" or "Wing Ball" or "Jet Ball" => FieldBallFlight.Long,
        "Heavy Ball" or "Leaden Ball" or "Gigaton Ball" => FieldBallFlight.Short,
        _ => FieldBallFlight.Plain
    };

    /// <summary>
    /// Whom a throw is aimed at (plan 23 · Z18, second part; ours): of the places given, those before the thrower within
    /// <see cref="Furthest"/> tiles as the crow flies and within the cone before them (a tile sideways for every two ahead,
    /// one sideways at one ahead), with every tile on the line between open (<paramref name="clear"/>, asked of each tile
    /// the line crosses but the thrower's and the target's own). The nearest straight ahead wins, else the nearest off the
    /// line, the lesser sideways step and then the west and north first breaking ties, so the same field always gives the same aim.
    /// </summary>
    /// <returns>The place's index in <paramref name="places"/> and its distance in whole tiles, rounded; null for none.</returns>
    public static (int Index, int Distance)? Aim(Direction facing, int px, int py, IReadOnlyList<(int X, int Y)> places, Func<int, int, int, int, bool> clear)
    {
        var (dx, dy) = FieldMovement.Delta(facing);
        (int Index, int Distance)? best = null;
        (int Off, int Distance, int Side, int X, int Y) bestKey = default;
        for (int i = 0; i < places.Count; i++)
        {
            var (x, y) = places[i];
            int ox = x - px, oy = y - py;
            int ahead = ox * dx + oy * dy, side = Math.Abs(ox * dy - oy * dx);
            if (ahead < 1 || side * 2 > ahead + 1) continue;
            int distance = (int)MathF.Round(MathF.Sqrt(ahead * ahead + side * side));
            if (distance > Furthest || !LineIsClear(px, py, x, y, clear)) continue;
            var key = (side == 0 ? 0 : 1, distance, side, x, y);
            if (best == null || key.CompareTo(bestKey) < 0) { best = (i, distance); bestKey = key; }
        }
        return best;
    }

    /// <summary>Whether every tile the straight line from one tile's middle to another's crosses is open, but the two ends.</summary>
    public static bool LineIsClear(int fx, int fy, int tx, int ty, Func<int, int, int, int, bool> clear)
    {
        int steps = Math.Max(Math.Abs(tx - fx), Math.Abs(ty - fy)) * 4;
        for (int s = 1; s < steps; s++)
        {
            float u = s / (float)steps;
            int x = (int)MathF.Floor(fx + 0.5f + (tx - fx) * u), y = (int)MathF.Floor(fy + 0.5f + (ty - fy) * u);
            if ((x, y) == (fx, fy) || (x, y) == (tx, ty)) continue;
            if (!clear(x, y, tx, ty)) return false;
        }
        return true;
    }

    /// <summary>Whether a throw takes a Pokémon unaware: it faces the way the thrower faces, its back to them (<see cref="FieldPokemon.FromBehind"/>).</summary>
    public static bool Unaware(Direction thrower, Direction wild) => FieldPokemon.FromBehind(thrower, wild);

    /// <summary>
    /// A ball thrown <paramref name="distance"/> tiles at <paramref name="wild"/>: short of it when it stands beyond the
    /// ball's reach (nothing drawn), else the battle's catch at turn 0 and, if it broke free, what it does next.
    /// </summary>
    /// <param name="canFight">Whether the thrower has a Pokémon able to fight: with none, one that would fight runs instead.</param>
    /// <param name="rules">The game's rules (<see cref="Ruleset.Current"/> in the game): the later balls' bonuses and critical captures are theirs.</param>
    /// <param name="lead">The first of the team, which a Level Ball and a Love Ball go by, as the Pokémon on the field does in a battle.</param>
    public static FieldThrowResult Throw(Pokemon wild, ItemData ball, int distance, bool unaware, bool alpha, bool canFight, Random rng,
        BattleConditions conditions, Ruleset rules, Pokemon? lead)
    {
        if (distance > ReachOf(ball.Name)) return new FieldThrowResult(FieldThrowEnd.FellShort, 0, false, FieldEscape.Stays);
        var caught = CatchCalculator.Throw(wild, ball, rng, turn: 0, conditions, rules: rules, mine: lead, unaware: unaware);
        if (caught.IsCaught) return new FieldThrowResult(FieldThrowEnd.Caught, caught.Shakes, caught.Critical, FieldEscape.None);
        return new FieldThrowResult(FieldThrowEnd.BrokeFree, caught.Shakes, caught.Critical, Escape(alpha, canFight, rng));
    }

    /// <summary>
    /// What a Pokémon that broke free does (ours): an alpha always turns to fight; any other fights below
    /// <see cref="FightsUnder"/> of a hundred, runs below <see cref="FleesUnder"/> and stays otherwise. With nobody to
    /// fight it, it runs. One draw, on the field's own generator.
    /// </summary>
    public static FieldEscape Escape(bool alpha, bool canFight, Random rng)
    {
        if (alpha) return canFight ? FieldEscape.Fights : FieldEscape.Flees;
        int roll = rng.Next(100);
        if (roll < FightsUnder) return canFight ? FieldEscape.Fights : FieldEscape.Flees;
        return roll < FleesUnder ? FieldEscape.Flees : FieldEscape.Stays;
    }
}

/// <summary>The moments of a throw from the field, in order (<see cref="FieldThrowShow"/>).</summary>
public enum FieldThrowPhase { Flight, Opening, Shaking, Holding, Bursting, Bouncing, Done }

/// <summary>
/// A throw from the field as it is seen (plan 23 · Z18; style guide, "Life", "A ball thrown from the field"): the ball's
/// arc from the thrower's hand to the Pokémon, its flash as it opens and takes the Pokémon in, its wobbles on the ground
/// and its click, or the burst as the Pokémon breaks out; a ball that falls short lands and bounces. Everything is a
/// function of the time since the throw, in tiles of the map (x, z) and tiles of height (y), so tests hold it without a
/// window; the field draws it and the engine waits for <see cref="Done"/>.
/// </summary>
public sealed class FieldThrowShow
{
    /// <summary>Seconds the ball takes to fly a tile, beside the time any throw takes (<see cref="FlightBase"/>).</summary>
    public const float FlightPerTile = 0.06f, FlightBase = 0.22f;

    /// <summary>The flash and the Pokémon drawn into the ball; a wobble; the stillness before the click; the burst; a short ball's bounce.</summary>
    public const float OpenTime = 0.3f, WobbleTime = 0.45f, HoldTime = 0.5f, BurstTime = 0.35f, BounceTime = 0.5f;

    /// <summary>The height the ball leaves the thrower's hand at, in tiles.</summary>
    public const float HandHeight = 0.9f;

    /// <summary>How high a ball that lands in tall grass rests over the ground, on the blades, in tiles.</summary>
    public const float GrassLift = 0.45f;

    /// <summary>How far a wobble leans the ball from side to side, in tiles: two texels.</summary>
    public const float Lean = 2f / 32f;

    public FieldThrowResult Result { get; }
    public Vector3 From { get; }
    public Vector3 To { get; }
    public FieldBallFlight Flight { get; }
    public string Ball { get; }

    /// <summary>Seconds since the throw.</summary>
    public float Time { get; private set; }

    public FieldThrowShow(FieldThrowResult result, string ball, Vector3 from, Vector3 to)
    {
        Result = result;
        Ball = ball;
        From = from;
        To = to;
        Flight = FieldCatch.FlightOf(ball);
    }

    /// <summary>The flat distance flown, in tiles.</summary>
    public float Distance => new Vector2(To.X - From.X, To.Z - From.Z).Length();

    public float FlightTime => FlightBase + FlightPerTile * Distance;

    /// <summary>How many times the ball wobbles on the ground: the shakes, at most three (a held ball's fourth is its click).</summary>
    public int Wobbles => Result.End == FieldThrowEnd.FellShort ? 0 : Math.Min(3, Result.Shakes);

    /// <summary>The whole throw, in seconds.</summary>
    public float Duration => Result.End switch
    {
        FieldThrowEnd.FellShort => FlightTime + BounceTime,
        FieldThrowEnd.Caught => FlightTime + OpenTime + Wobbles * WobbleTime + HoldTime,
        _ => FlightTime + OpenTime + Wobbles * WobbleTime + BurstTime
    };

    public bool Done => Time >= Duration;

    public void Advance(float dt) => Time += dt;

    /// <summary>The moment the throw is at.</summary>
    public FieldThrowPhase Phase => PhaseAt(Time);

    public FieldThrowPhase PhaseAt(float t)
    {
        if (t >= Duration) return FieldThrowPhase.Done;
        if (t < FlightTime) return FieldThrowPhase.Flight;
        t -= FlightTime;
        if (Result.End == FieldThrowEnd.FellShort) return FieldThrowPhase.Bouncing;
        if (t < OpenTime) return FieldThrowPhase.Opening;
        t -= OpenTime;
        if (t < Wobbles * WobbleTime) return FieldThrowPhase.Shaking;
        return Result.End == FieldThrowEnd.Caught ? FieldThrowPhase.Holding : FieldThrowPhase.Bursting;
    }

    /// <summary>How high the arc rises over the straight line between hand and ground, in tiles, by how the ball flies.</summary>
    public float ArcHeight => Flight switch
    {
        FieldBallFlight.Long => 0.3f + 0.03f * Distance,
        FieldBallFlight.Short => 1.4f,
        _ => 0.7f + 0.08f * Distance
    };

    /// <summary>
    /// Where the ball is at a moment: on its arc (a parabola over the line from the hand to the ground at the target),
    /// then on the ground at the target, leaning from side to side as it wobbles; a short ball bounces once where it fell.
    /// </summary>
    public Vector3 BallAt(float t)
    {
        float flight = FlightTime;
        if (t < flight)
        {
            float u = Math.Clamp(t / flight, 0f, 1f);
            var line = Vector3.Lerp(From + new Vector3(0, HandHeight, 0), To, u);
            return line + new Vector3(0, 4f * ArcHeight * u * (1 - u), 0);
        }
        t -= flight;
        if (Result.End == FieldThrowEnd.FellShort)
        {
            float u = Math.Clamp(t / BounceTime, 0f, 1f);
            return To + new Vector3(0, 0.25f * 4f * u * (1 - u), 0);
        }
        if (t < OpenTime) return To;
        t -= OpenTime;
        if (t < Wobbles * WobbleTime)
        {
            float w = t % WobbleTime / WobbleTime;
            int which = (int)(t / WobbleTime);
            float lean = MathF.Sin(w * MathF.PI) * Lean * (which % 2 == 0 ? 1 : -1);
            return To + new Vector3(lean, 0, 0);
        }
        return To;
    }

    /// <summary>Whether the Pokémon is inside the ball now: from the flash to the click, or to the burst.</summary>
    public bool Inside(float t) =>
        Result.End != FieldThrowEnd.FellShort && t >= FlightTime + OpenTime * 0.5f && (Result.End == FieldThrowEnd.Caught || t < Duration - BurstTime * 0.5f);

    /// <summary>The flash's strength, 0 to 1: as the ball opens on the Pokémon, and as it bursts.</summary>
    public float Flash(float t)
    {
        if (Result.End == FieldThrowEnd.FellShort) return 0f;
        float open = t - FlightTime;
        if (open >= 0f && open < OpenTime) return 1f - open / OpenTime;
        if (Result.End == FieldThrowEnd.BrokeFree)
        {
            float burst = t - (Duration - BurstTime);
            if (burst >= 0f && burst < BurstTime) return 1f - burst / BurstTime;
        }
        return 0f;
    }

    /// <summary>Whether the ball is still seen: it goes with the burst, and once a held ball has clicked it stays until the end.</summary>
    public bool BallShown(float t) => t < Duration && !(Result.End == FieldThrowEnd.BrokeFree && t >= Duration - BurstTime * 0.5f);

    /// <summary>The stars that rise over a held ball after its click: their strength, 0 to 1.</summary>
    public float Stars(float t)
    {
        if (Result.End != FieldThrowEnd.Caught) return 0f;
        float held = t - (Duration - HoldTime);
        return held < 0f ? 0f : 1f - held / HoldTime;
    }

    /// <summary>The moments sounds are played at, in seconds from the throw, and their names (the battle's own ball sounds).</summary>
    public (float At, string Sound)[] Cues()
    {
        var cues = new System.Collections.Generic.List<(float, string)> { (0f, "ball_throw") };
        if (Result.End == FieldThrowEnd.FellShort) return cues.ToArray();
        if (Result.Critical) cues.Add((FlightTime, "ball_critical"));
        for (int w = 0; w < Wobbles; w++) cues.Add((FlightTime + OpenTime + w * WobbleTime, "ball_shake"));
        cues.Add((Result.End == FieldThrowEnd.Caught ? Duration - HoldTime : Duration - BurstTime, Result.End == FieldThrowEnd.Caught ? "ball_click" : "ball_break"));
        return cues.ToArray();
    }
}
