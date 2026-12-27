using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// The night's bonus card of the Z-A Royale (plan 23 · Z23): what a win must be to earn the card's points on top of the
/// challenger's own. One card a night, the same for every battle of it.
/// </summary>
public enum RoyaleCard
{
    /// <summary>Every Pokémon the player sent out shared a type.</summary>
    OneType,
    /// <summary>None of the player's Pokémon lost any HP.</summary>
    NoHitTaken,
    /// <summary>The battle was over within three turns, or one in real time within twenty seconds of its clock (plan 49, decision 12).</summary>
    WithinThreeTurns
}

/// <summary>What the save keeps of the Royale beside its three variables: the night it is and who was beaten in it.</summary>
public sealed record RoyaleSave(DateTime Night, List<string> Beaten);

/// <summary>
/// The Z-A Royale of the Lumiose era (plan 23 · Z23; <c>docs/mechanics/rulings.md</c>, "The Z-A Royale"): by night the
/// city's Royale zones fill with challengers, a win gives points by the challenger's tier and a bonus when the night's
/// card is met, the rank's threshold gives a ticket, and a ticket lets the player take the promotion match to the next
/// rank, Z to A. The rank, the points and the ticket are story variables (<see cref="RankVar"/>, <see cref="PointsVar"/>,
/// <see cref="TicketVar"/>), so they are saved with the story; the night and its beaten are this object's
/// (<see cref="SaveData.Royale"/>). Nothing here draws from <see cref="Core.Dice"/>: a night's draw is a
/// <see cref="BattleRandom"/> seeded by arithmetic on the night's date and the rank, so the same night meets the same
/// challengers in every run. GPU-free.
/// </summary>
public sealed class Royale
{
    public const string RankVar = "VAR_ROYALE_RANK", PointsVar = "VAR_ROYALE_POINTS", TicketVar = "VAR_ROYALE_TICKET";

    /// <summary>The variables the game keeps itself as challengers are beaten, which the judge's script reads.</summary>
    public static IReadOnlyList<string> KeptByTheGame { get; } = new[] { PointsVar, TicketVar };

    /// <summary>Set while it is night in the era: the zones' challengers are shown by it.</summary>
    public const string NightFlag = "FLAG_ROYALE_NIGHT";

    /// <summary>The era's map, whose zones hold the challengers.</summary>
    public const string MapName = "LumioseZA";

    /// <summary>The ranks, Z (0) to A (25).</summary>
    public const int Ranks = 26;

    /// <summary>
    /// The ranks a promotion match is written for (every one from Z to A since plan 23 · Z24: Z23 wrote Z to W): a ticket is
    /// never given at a rank whose match isn't written, so none is given at A, the top.
    /// </summary>
    public const int PromotionsWritten = Ranks - 1;

    /// <summary>The points the night's card adds to a win that meets it.</summary>
    public const int CardBonus = 20;

    /// <summary>What the third card's three turns are in a battle in real time, in seconds of its clock (plan 49, decision 12).</summary>
    public const int QuickSeconds = 20;

    /// <summary>The hours of the night are 20:00 to 03:59 (<see cref="Core.GameClock.IsNight"/>); a night is the date it began on.</summary>
    public const int NightEndsAt = 4;

    private static readonly Regex ChallengerId = new(@"^royale_\d+$", RegexOptions.Compiled);

    /// <summary>A challenger of the zones, beaten for the night only, never for good: <c>royale_</c> and a number.</summary>
    public static bool IsChallenger(string? id) => id != null && ChallengerId.IsMatch(id);

    /// <summary>A rank's letter: Z for 0 to A for 25.</summary>
    public static char Letter(int rank) => (char)('Z' - Math.Clamp(rank, 0, Ranks - 1));

    /// <summary>The points that earn a rank's ticket: 100 at Z, twenty more a rank, 600 at A.</summary>
    public static int Threshold(int rank) => 100 + 20 * Math.Clamp(rank, 0, Ranks - 1);

    /// <summary>What a win over a challenger of a tier is worth: 20, 30 or 40.</summary>
    public static int PointsFor(int tier) => 10 + 10 * Math.Clamp(tier, 1, 3);

    /// <summary>The night a moment belongs to: the date it began on, so 02:00 is still the night before.</summary>
    public static DateTime NightOf(DateTime moment) => moment.AddHours(-NightEndsAt).Date;

    /// <summary>The night's card, by its date alone: the three in turn, day after day.</summary>
    public static RoyaleCard CardOf(DateTime night) => (RoyaleCard)(DayNumber(night) % 3);

    private static int DayNumber(DateTime night) => (int)(night.Date - new DateTime(2000, 1, 1)).TotalDays;

    /// <summary>
    /// Whether a battle the player won met the card, read from its log as the screen showed it and
    /// <see cref="BattleCore.Turn"/> (the log has no event for a turn, and none is added for this), which counts the turns
    /// <em>finished</em>: a battle won in its third turn ends with it at 2. In a battle in <paramref name="realTime"/> it
    /// counts the clock's ticks, and the third card asks for <see cref="QuickSeconds"/>.
    /// </summary>
    public static bool Score(IEnumerable<BattleEvent> log, int turns, RoyaleCard card, bool realTime = false)
    {
        // What a line shows and lands is carried on it (Said.Shows, OnImpact), so the lines are opened up
        var events = log.SelectMany(e => e is Said said ? said.Shows.Prepend(e).Concat(said.OnImpact) : new[] { e }).ToList();
        switch (card)
        {
            case RoyaleCard.OneType:
            {
                var mine = events.OfType<Entered>().Where(e => e.Place.Side == BattleSide.Player).Select(e => e.Pokemon).ToList();
                if (mine.Count == 0) return false;
                var shared = TypesOf(mine[0]);
                foreach (var p in mine.Skip(1)) shared.IntersectWith(TypesOf(p));
                return shared.Count > 0;
            }
            case RoyaleCard.NoHitTaken:
            {
                // A move's hit is Struck; an HP change that is no heal is one too (recoil, a burn and poison), and so is a faint
                return !events.Any(e => e is Struck struck && struck.Place.Side == BattleSide.Player
                    || e is HpChanged { Healed: false } changed && changed.Place.Side == BattleSide.Player
                    || e is Fainted fainted && fainted.Place.Side == BattleSide.Player);
            }
            default:
                // Over by its third turn: two finished before the turn that won it (the bug hunt's thirteenth pass; read
                // as the turns taken, a win in the fourth met the card)
                return realTime ? turns <= QuickSeconds * Battle.Live.LiveTimes.TicksPerSecond : turns + 1 <= 3;
        }
    }

    private static HashSet<PokemonType> TypesOf(Pokemon p)
    {
        var types = new HashSet<PokemonType> { p.PrimaryType };
        if (p.SecondaryType is { } second) types.Add(second);
        return types;
    }

    /// <summary>
    /// The night's challengers: for each slot of the zones (in <see cref="RoyaleTable.Slots"/>' order), one of those the
    /// table stands there at the rank, drawn on a <see cref="BattleRandom"/> seeded by the night's date and the rank.
    /// The same night and rank meet the same challengers, a slot with none for the rank stands empty (null).
    /// </summary>
    public static List<RoyaleChallenger?> Draw(DateTime night, int rank, RoyaleTable table)
    {
        var rng = new BattleRandom(SeedOf(night, rank));
        var drawn = new List<RoyaleChallenger?>();
        foreach (string slot in table.Slots)
        {
            var pool = table.Challengers.Where(c => c.Slot == slot && c.FromRank <= rank && rank <= c.ToRank).ToList();
            drawn.Add(pool.Count == 0 ? null : pool[rng.Next16() % pool.Count]);
        }
        return drawn;
    }

    /// <summary>The draw's seed: the night's day number and the rank, by arithmetic (never a hash, which changes run to run).</summary>
    public static uint SeedOf(DateTime night, int rank) => unchecked((uint)DayNumber(night) * 2654435761u + (uint)rank * 40503u + 0x5A52u);

    /// <summary>The night this state is about; null before the first.</summary>
    public DateTime? Night { get; private set; }

    private readonly HashSet<string> beaten = new(StringComparer.Ordinal);

    /// <summary>The challengers beaten in <see cref="Night"/>.</summary>
    public IReadOnlyCollection<string> Beaten => beaten;

    /// <summary>Moves on to a night; a new one forgets who was beaten in the last. True when the night changed.</summary>
    public bool Begin(DateTime night)
    {
        if (Night == night) return false;
        Night = night;
        beaten.Clear();
        return true;
    }

    public bool BeatenTonight(string id) => beaten.Contains(id);

    /// <summary>
    /// A challenger beaten: the points for its tier, the card's bonus where the win met it, and the ticket once the
    /// rank's threshold is reached (only at a rank whose promotion match is written). What it gave, by part.
    /// </summary>
    public RoyaleWin Win(StoryState story, string id, int tier, bool cardMet)
    {
        beaten.Add(id);
        int rank = story.Var(RankVar);
        int gained = PointsFor(tier), bonus = cardMet ? CardBonus : 0;
        int points = story.Var(PointsVar) + gained + bonus;
        story.SetVar(PointsVar, points);
        bool ticket = false;
        if (story.Var(TicketVar) == 0 && rank < PromotionsWritten && points >= Threshold(rank))
        {
            story.SetVar(TicketVar, 1);
            ticket = true;
        }
        return new RoyaleWin(gained, bonus, points, ticket);
    }

    /// <summary>What the save keeps; null while no night has begun.</summary>
    public RoyaleSave? ToSave() => Night is { } night ? new RoyaleSave(night, beaten.OrderBy(b => b, StringComparer.Ordinal).ToList()) : null;

    public void Load(RoyaleSave? save)
    {
        Night = save?.Night;
        beaten.Clear();
        if (save != null) foreach (string id in save.Beaten) beaten.Add(id);
    }
}

/// <summary>What one win gave: the tier's points, the card's bonus, the points now, and whether the ticket came with it.</summary>
public readonly record struct RoyaleWin(int Points, int Bonus, int Total, bool Ticket);

/// <summary>
/// One challenger of the zones (<c>Data/world/lumiose/royale.json</c>): the slot it stands at, the ranks it is drawn
/// for, its tier, and its team as <see cref="TrainerRecord"/> writes one.
/// </summary>
public sealed class RoyaleChallenger
{
    [DataRequired] public string Slot { get; set; } = "";
    public int FromRank { get; set; }
    public int ToRank { get; set; } = Royale.Ranks - 1;
    public int Tier { get; set; } = 1;
    [DataRequired] public TrainerRecord Trainer { get; set; } = new();
}

/// <summary>The Royale's table: the slots in the order they are drawn, and the challengers.</summary>
public sealed class RoyaleTable
{
    public const string File = "world/lumiose/royale.json";

    [DataRequired] public List<string> Slots { get; set; } = new();
    [DataRequired] public List<RoyaleChallenger> Challengers { get; set; } = new();

    private static RoyaleTable? loaded;
    private static readonly object reading = new();

    /// <summary>The game's table, read strictly the first time it is asked for.</summary>
    public static RoyaleTable Default
    {
        get
        {
            lock (reading) return loaded ??= GameDataFiles.Load<RoyaleTable>(File, strict: true);
        }
    }

    public RoyaleChallenger? ById(string id) => Challengers.FirstOrDefault(c => c.Trainer.Id == id);
}
