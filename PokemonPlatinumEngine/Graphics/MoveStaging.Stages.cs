using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What a body strikes with where it goes to its foe (plan 50 · IP5; style guide, "Bodies that really move", "The blow by limb").</summary>
internal enum LandBlow
{
    /// <summary>The whole body, shoulder first: what a move with nothing of its own strikes with.</summary>
    Ram,
    /// <summary>The head, brought down from over it.</summary>
    Butt,
    /// <summary>The jaws, thrown open on the way and shut on the foe.</summary>
    Bite,
    /// <summary>One fist, or a forefoot; the next blow is the other's.</summary>
    Punch,
    /// <summary>One foot.</summary>
    Kick,
    /// <summary>One set of claws (or a blade, an arm's edge) raked down across it.</summary>
    Claw,
    /// <summary>The tail, the body swung once about.</summary>
    Tail,
    /// <summary>Both wings brought down.</summary>
    Wing,
    /// <summary>The horn or the beak, lowered and driven up.</summary>
    Horn,
    /// <summary>Both arms (both forefeet) brought down from over the head.</summary>
    Slam,
    /// <summary>Both arms (or the coils) closed round it, which stays there while it holds.</summary>
    Hold
}

/// <summary>What a <see cref="ActWay.Lash"/> reaches with.</summary>
internal enum LashLook { Vine, Tentacle, Tongue, Thread, Sting, /* one long strand of its type's own matter (IP7) */ Whip }

/// <summary>What a body does where it stands for a move that sends it nowhere (IP5): over the clip the stage has for a status move, never in its place.</summary>
internal enum LandPose
{
    /// <summary>Nothing more than the stage's clip (or its dance, where the move is one).</summary>
    Stand,
    /// <summary>Set low, then its whole front thrown forward behind its voice.</summary>
    Cry,
    /// <summary>Drawn back and let go toward the foe: powder, seeds, a light, a thread.</summary>
    Cast,
    /// <summary>A step nearer, low, and still.</summary>
    Stare,
    /// <summary>Three hops on the spot.</summary>
    Hop,
    /// <summary>Quick steps from side to side.</summary>
    Dash,
    /// <summary>Turned about, its tail to the foe, and back.</summary>
    Wag,
    /// <summary>Turned about, scraping the ground at the foe with its feet.</summary>
    Scrape,
    /// <summary>Reared up to the sky, held there, and down again.</summary>
    Summon,
    /// <summary>Drawn in on itself.</summary>
    Curl,
    /// <summary>Run down flat into itself, and up again (IP6).</summary>
    Melt,
    /// <summary>Rocked from side to side with what it sings or gives off (IP6).</summary>
    Croon,
    /// <summary>Once about itself with a hop (IP6).</summary>
    Twirl,
    /// <summary>Shaking low as it gathers, then thrown open (IP6).</summary>
    Flare,
    /// <summary>A step out before whatever stands behind it, braced and held (IP7).</summary>
    Guard,
    /// <summary>Swayed from side to side, looking round itself (IP7).</summary>
    Sway,
    /// <summary>Lifted off the ground and held there on nothing (IP8).</summary>
    Rise,
    /// <summary>Down with its whole weight where it stands, and not stirring (IP8).</summary>
    Plant
}

/// <summary>
/// How one move is staged on the land, as its batch has settled it (plan 50 · IP5 to IP10). Whatever is left out is what
/// the move's data says.
/// </summary>
internal sealed partial record LandStage
{
    public ActWay? Way { get; init; }
    public CalledUp? Call { get; init; }
    public Thrown? Thrown { get; init; }
    public LandBlow? Blow { get; init; }

    /// <summary>How many things a throw sends from its user's own hand: nought for the many its kind has, which stones let fall out of the air.</summary>
    public int Things { get; init; }

    /// <summary>How large each of them is, beside its kind's.</summary>
    public float Size { get; init; } = 1f;
    public LashLook Lash { get; init; }

    /// <summary>How many blows its user is seen to strike, where the rules have only one (Close Combat); a move that strikes several times by the rules has as many as landed.</summary>
    public int Blows { get; init; } = 1;

    /// <summary>
    /// Its recipe is drawn for the stage's one camera: a picture (jaws, claws, a figure) or strokes laid out across the
    /// screen. On the land it is turned about the foe to face whoever looks. Every blow by limb is turned so already.
    /// </summary>
    public bool Faces { get; init; }

    /// <summary>The recipe is left out for the plain landing of its type: what it draws, the body does here.</summary>
    public bool Bare { get; init; }

    /// <summary>What it does on the spot, for a move cast from there.</summary>
    public LandPose Pose { get; init; }

    /// <summary>Its user is wrapped in its type's own matter all the way to its foe: flames, water, a wind.</summary>
    public bool Wreathed { get; init; }

    /// <summary>A whirlwind as tall as a house goes over the land to the foe and stands about it (Hurricane).</summary>
    public bool Funnel { get; init; }

    /// <summary>Goes to its foe rolled up, turning over and over (IP7).</summary>
    public bool Rolls { get; init; }

    /// <summary>Goes to its foe spinning about itself like a top, or turns twice where it stands before it shoots (IP7).</summary>
    public bool Whirls { get; init; }

    /// <summary>A shape of its recipe that its user's own body stands for here beside those of its limb (<see cref="LandBlows.StandsFor"/>): the stage's paper jaws of a bite (IP7).</summary>
    public FxShape? Own { get; init; }

    /// <summary>What breaks out of its user, passes between the two or lies over them both is seen from the side, the whole line of it (IP7).</summary>
    public bool Wide { get; init; }

    /// <summary>What a move cast on nobody has about its own user on the stage lies about the foe here, or about both, as its recipe goes from the one to the other (IP7).</summary>
    public bool AtFoe { get; init; }

    /// <summary>How high its foe is thrown by it, metres (IP7).</summary>
    public float Lifts { get; init; }

    /// <summary>How long before the blow it has hold of its foe, seconds: lifted off its feet then, and thrown down as the blow (IP7).</summary>
    public float Toss { get; init; }

    /// <summary>How long it keeps at its foe with what it strikes with, seconds: jaws that don't let go, a horn that turns (IP7).</summary>
    public float Keeps { get; init; }

    /// <summary>The batch that settled it: <c>IP5</c> to <c>IP10</c>.</summary>
    public string Batch { get; init; } = "";
}

internal static partial class MoveStaging
{
    private static readonly Dictionary<string, LandStage> Stages = AllStages();

    /// <summary>What a move's batch has settled of it, or null for one no batch has come to.</summary>
    public static LandStage? StageOf(string move) => Stages.GetValueOrDefault(move);

    /// <summary>The batch a move was looked at in, or null.</summary>
    public static string? BatchOf(string move) => StageOf(move)?.Batch;

    /// <summary>The moves of a batch, in the order it has them.</summary>
    public static IEnumerable<string> MovesOf(string batch)
    {
        foreach (var (move, stage) in Stages)
            if (stage.Batch == batch) yield return move;
    }

    private static Dictionary<string, LandStage> AllStages()
    {
        var all = new Dictionary<string, LandStage>(StringComparer.Ordinal);
        // A batch is a file of its own with its own one of these in it; one nobody has written is no call at all, so
        // sessions side by side touch nothing they share
        Batch1(all);
        Batch2(all);
        Batch3(all);
        Batch4(all);
        Batch5(all);
        Batch6(all);
        return all;
    }

    static partial void Batch1(Dictionary<string, LandStage> into);
    static partial void Batch2(Dictionary<string, LandStage> into);
    static partial void Batch3(Dictionary<string, LandStage> into);
    static partial void Batch4(Dictionary<string, LandStage> into);
    static partial void Batch5(Dictionary<string, LandStage> into);
    static partial void Batch6(Dictionary<string, LandStage> into);

    /// <summary>Puts a row's moves (<c>"Bite, Crunch"</c>) into a batch's table, each staged as the row says.</summary>
    private static void Put(Dictionary<string, LandStage> into, string batch, LandStage stage, string moves)
    {
        foreach (string move in moves.Split(", ", StringSplitOptions.RemoveEmptyEntries)) into.Add(move, stage with { Batch = batch });
    }

    /// <summary>What a body strikes with: its batch's word, or its data's (a punch, a bite), or the whole of itself.</summary>
    public static LandBlow BlowOf(MoveData move) =>
        StageOf(move.Name)?.Blow
        ?? (move.Flags.HasFlag(MoveFlags.Bite) ? LandBlow.Bite : move.Flags.HasFlag(MoveFlags.Punch) ? LandBlow.Punch : LandBlow.Ram);

    /// <summary>The time from one blow of several to the next, seconds: quicker the more there are.</summary>
    public static float Between(int blows) => blows <= 1 ? 0f : blows == 2 ? 0.26f : blows <= 5 ? 0.2f : 0.12f;
}
