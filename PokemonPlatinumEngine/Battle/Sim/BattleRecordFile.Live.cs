using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text;
using System.Text.Json.Serialization;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Battle.Sim;

// A battle in real time on the Vs. Recorder (plan 49 · LB6): the same file with a section of its own in place of the
// answers, what the player's hands did in each tick, and its own version of the rules of the clock
public sealed partial class BattleRecordFile
{
    /// <summary>The shape of a file with a battle in real time in it. A battle of turns is written as <see cref="CurrentFileVersion"/>, as it always was, so an older game goes on reading those.</summary>
    public const int LiveFileVersion = 2;

    /// <summary>What a battle in real time adds; null, and left out of the file, for a battle of turns.</summary>
    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)]
    public RecordedLive? Live { get; set; }

    /// <summary>The opening with what a battle in real time came to: its seed, its ticks, its end and the day (<see cref="Closing(BattleCore, DateTime)"/> is a battle of turns').</summary>
    public BattleRecordFile Closing(LiveBattle clock, DateTime day)
    {
        var file = (BattleRecordFile)MemberwiseClone();
        var record = clock.Record;
        file.FileVersion = LiveFileVersion;
        file.Seed = record.Seed;
        file.Live = RecordedLive.Of(record.Ticks);
        file.Result = clock.Core.Result;
        file.Turns = clock.Tick / LiveTimes.ATurn;
        file.Day = day.Date;
        return file;
    }

    /// <summary>The battle on the clock as the file begins it, with the game's own mind for the other side and nothing played yet.</summary>
    public LiveBattle ToClock() => new(ToSetup(), mind: new LiveMind());

    private BattleCore ReplayTheClock()
    {
        var clock = ToClock();
        clock.Play(new LiveRecord(Seed, Live!.Inputs));
        return clock.Core;
    }

    /// <summary>Why the section of a battle in real time, or the want of one, keeps a file from being played.</summary>
    private static ReplayRefusal LiveRefusal(BattleRecordFile file)
    {
        if (file.Live is not { } live) return file.FileVersion == CurrentFileVersion ? ReplayRefusal.None : ReplayRefusal.OtherFileVersion;
        if (file.FileVersion != LiveFileVersion || !live.Reads) return ReplayRefusal.Damaged;
        return live.Rules == RecordedLive.RulesNow ? ReplayRefusal.None : ReplayRefusal.OtherDataVersion;
    }
}

/// <summary>
/// The ticks of a battle in real time as its file keeps them (plan 49 · LB6): what a hand holds from tick to tick (the
/// stick and the buttons) as one string of runs, since there are thirty a second, and what a menu gave, which is seldom,
/// a row each. With the file's seed they are the whole battle (<see cref="LiveRecord"/>).
/// </summary>
public sealed class RecordedLive
{
    /// <summary>The most ticks a file may ask to be played, an hour of the clock: more is no battle of the game's.</summary>
    public const int MostTicks = 60 * 60 * LiveTimes.TicksPerSecond;

    private const char Dodges = 'd', LetsGo = 't', Arms = 'g';

    /// <summary>The rules of the clock it was fought under (<see cref="RulesNow"/>).</summary>
    public string Rules { get; set; } = "";

    /// <summary>
    /// The runs, a space between two: <c>n*x,z:buttons</c>, the stick in hundredths of its tilt held for <c>n</c> ticks (left
    /// out for one), and the buttons of the run, left out for none: a move's slot from 1, <c>d</c> the side-step, <c>t</c> the
    /// foe let go or held again, <c>g</c> the gauge.
    /// </summary>
    public string Ticks { get; set; } = "";

    /// <summary>What a menu gave: a Pokémon called, a thing from the bag, a try at running.</summary>
    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)]
    public List<RecordedHands>? Hands { get; set; }

    /// <summary>The stage it was fought on, for whoever shows it; null where nobody said, and then the ground's.</summary>
    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)]
    public BattleArena? Stage { get; set; }

    private IReadOnlyList<LiveInput>? inputs;

    /// <summary>What the player did in each tick.</summary>
    [JsonIgnore]
    public IReadOnlyList<LiveInput> Inputs => inputs ??= Parse() ?? throw new InvalidOperationException("The ticks of the recording can't be read");

    /// <summary>Whether the ticks can be read at all.</summary>
    internal bool Reads => (inputs ??= Parse()) != null;

    /// <summary>How long it took, in seconds of the clock.</summary>
    [JsonIgnore]
    public int Seconds => Inputs.Count / LiveTimes.TicksPerSecond;

    public static RecordedLive Of(IReadOnlyList<LiveInput> ticks)
    {
        var runs = new StringBuilder();
        var hands = new List<RecordedHands>();
        for (int at = 0; at < ticks.Count;)
        {
            var held = Held(ticks[at]);
            int until = at;
            for (; until < ticks.Count && Held(ticks[until]) == held; until++)
                if (ticks[until] != held) hands.Add(RecordedHands.Of(until, ticks[until]));
            if (runs.Length > 0) runs.Append(' ');
            if (until - at > 1) runs.Append(CultureInfo.InvariantCulture, $"{until - at}*");
            runs.Append(CultureInfo.InvariantCulture, $"{held.StickX},{held.StickZ}");
            if (held.Move > 0 || held.Dodge || held.Target || held.Gauge)
            {
                runs.Append(':');
                if (held.Move > 0) runs.Append(held.Move.ToString(CultureInfo.InvariantCulture));
                if (held.Dodge) runs.Append(Dodges);
                if (held.Target) runs.Append(LetsGo);
                if (held.Gauge) runs.Append(Arms);
            }
            at = until;
        }
        return new() { Rules = RulesNow, Ticks = runs.ToString(), Hands = hands.Count > 0 ? hands : null };
    }

    /// <summary>A tick with what a menu gave taken out of it.</summary>
    private static LiveInput Held(LiveInput input) => input with { Switch = 0, Item = null, ItemOn = 0, Run = false, Calm = false };

    private LiveInput[]? Parse()
    {
        if (Ticks == null) return null;
        var read = new List<LiveInput>();
        foreach (string run in Ticks.Split(' ', StringSplitOptions.RemoveEmptyEntries))
        {
            int many = 1, star = run.IndexOf('*');
            if (star >= 0 && !Whole(run.AsSpan(0, star), out many) || many < 1 || many > MostTicks - read.Count) return null;
            var rest = run.AsSpan(star + 1);
            int colon = rest.IndexOf(':');
            var stick = colon < 0 ? rest : rest[..colon];
            int comma = stick.IndexOf(',');
            if (comma < 0 || !Whole(stick[..comma], out int x) || !Whole(stick[(comma + 1)..], out int z) || Math.Abs(x) > 100 || Math.Abs(z) > 100) return null;
            var tick = new LiveInput { StickX = (sbyte)x, StickZ = (sbyte)z };
            if (colon >= 0)
                foreach (char button in rest[(colon + 1)..])
                    switch (button)
                    {
                        case >= '1' and <= '4': tick = tick with { Move = button - '0' }; break;
                        case Dodges: tick = tick with { Dodge = true }; break;
                        case LetsGo: tick = tick with { Target = true }; break;
                        case Arms: tick = tick with { Gauge = true }; break;
                        default: return null;
                    }
            read.AddRange(Enumerable.Repeat(tick, many));
        }
        foreach (var hands in Hands ?? new())
        {
            if (hands == null || hands.Tick < 0 || hands.Tick >= read.Count) return null;
            read[hands.Tick] = hands.On(read[hands.Tick]);
        }
        return read.ToArray();
    }

    private static bool Whole(ReadOnlySpan<char> text, out int number) => int.TryParse(text, NumberStyles.AllowLeadingSign, CultureInfo.InvariantCulture, out number);

    private static string? rulesNow;

    /// <summary>
    /// The version of the clock's own rules: a hash of the moves' live table and of every number of <see cref="LiveTimes"/>
    /// and <see cref="LiveNumbers"/>, so that a battle recorded before one of them was tuned is refused and not played as
    /// another battle. It stands apart from <see cref="GameDataFiles.Version"/>, which every battle of turns is held to.
    /// </summary>
    public static string RulesNow => rulesNow ??= GameDataFiles.VersionOf(new[] { Encoding.UTF8.GetBytes(DataArchive.ReadText(GameDataFiles.PathOf(LiveMoves.FileName))), Encoding.UTF8.GetBytes(Numbers()) });

    internal static string Numbers()
    {
        var told = new StringBuilder();
        foreach (var rule in Enum.GetValues<Timed>().OrderBy(r => r.ToString(), StringComparer.Ordinal))
            told.Append(CultureInfo.InvariantCulture, $"{rule}={LiveTimes.Default.Of(rule)};");
        foreach (var type in new[] { typeof(LiveTimes), typeof(LiveNumbers) })
            foreach (var field in type.GetFields(BindingFlags.Public | BindingFlags.Static).OrderBy(f => f.Name, StringComparer.Ordinal))
                told.Append(CultureInfo.InvariantCulture, $"{field.Name}={Plain(field.GetValue(null))};");
        return told.ToString();

        // (a tuple writes its numbers in the computer's own language)
        static string Plain(object? value) => value is ITuple several
            ? string.Join(',', Enumerable.Range(0, several.Length).Select(i => Plain(several[i]))) : Convert.ToString(value, CultureInfo.InvariantCulture) ?? "";
    }
}

/// <summary>What a menu gave the player's hands in one tick of a battle in real time (<see cref="LiveInput"/>, as plain data).</summary>
public sealed class RecordedHands
{
    /// <summary>The tick, from nought.</summary>
    public int Tick { get; set; }

    /// <summary>The team's member called for, from 1; 0 for none.</summary>
    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingDefault)]
    public int Switch { get; set; }

    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)]
    public string? Item { get; set; }

    /// <summary>The member the thing was used on, from 1; 0 for the Pokémon out.</summary>
    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingDefault)]
    public int ItemOn { get; set; }

    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingDefault)]
    public bool Run { get; set; }

    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingDefault)]
    public bool Calm { get; set; }

    internal static RecordedHands Of(int tick, LiveInput input) => new() { Tick = tick, Switch = input.Switch, Item = input.Item, ItemOn = input.ItemOn, Run = input.Run, Calm = input.Calm };

    internal LiveInput On(LiveInput held) => held with { Switch = Switch, Item = Item, ItemOn = ItemOn, Run = Run, Calm = Calm };
}
