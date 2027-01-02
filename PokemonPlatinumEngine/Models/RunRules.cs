using System;
using System.Collections.Generic;
using System.Text.Json.Serialization;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models;

/// <summary>How hard the game is on the trainers (plan 13 · V2 and V3 give each its numbers; V1 only records the choice).</summary>
[JsonConverter(typeof(JsonStringEnumConverter))]
public enum Difficulty { Easy, Normal, Challenge }

/// <summary>
/// The ways to play (plan 13 · V1): choices made once, at NEW GAME, that change how a run is played and never move
/// afterwards. Normal, with nothing on, is Platinum's game exactly: <see cref="IsNormal"/>. The record is plain data,
/// kept whole in <c>SaveData.Run</c> (null in a save from before it, which reads as Normal) and handed to whatever
/// enforces a rule (plan 13 · V2 to V9); V1 enforces none of them, it only asks and remembers.
/// </summary>
public sealed record RunRules
{
    public Difficulty Difficulty { get; init; } = Difficulty.Normal;

    /// <summary>EXP stops at the next leader's level by badge (V3).</summary>
    public bool LevelCap { get; init; }

    /// <summary>Trainers are levelled round the lead's level (V3).</summary>
    public bool ScaleTrainers { get; init; }

    /// <summary>A Pokémon that faints is dead, one wild Pokémon is caught in each area (V4).</summary>
    public bool Nuzlocke { get; init; }

    /// <summary>With a Nuzlocke: a species already caught, or evolved from one, may be passed over without using the area's chance.</summary>
    public bool DupesClause { get; init; }

    /// <summary>With a Nuzlocke: a shiny may be caught whatever the area's chance.</summary>
    public bool ShinyClause { get; init; }

    /// <summary>With a Nuzlocke: a gift counts as the area's catch.</summary>
    public bool GiftsCount { get; init; }

    /// <summary>A type every Pokémon of the run must have (V4); null for none.</summary>
    [JsonConverter(typeof(JsonStringEnumConverter))]
    public PokemonType? Monotype { get; init; }

    /// <summary>How many Pokémon the party holds: 6, or fewer (1 for a solo run).</summary>
    public int PartyLimit { get; init; } = Party.MaxSize;

    public bool NoBattleItems { get; init; }
    public bool NoCenter { get; init; }
    public bool NoCatching { get; init; }
    public bool NoRunning { get; init; }

    /// <summary>Battle Style is Set and cannot be changed (needs plan 08 · P1).</summary>
    public bool SetStyle { get; init; }

    /// <summary>
    /// No later mechanics (plan 06 · R30): nobody, the player or a trainer, may Mega Evolve, use a Z-Move or Ultra Burst,
    /// Dynamax (Mega Dynamax too) or Terastallize. Refused for both sides at each mechanic's one place of enforcement
    /// through <see cref="RunTerms.NoLaterMechanics"/>. False in every save from before it, so no version was raised.
    /// </summary>
    public bool NoLaterMechanics { get; init; }

    /// <summary>
    /// No powers (plan 36 · TR7): the Power Watch uses none and takes no free one (<see cref="PowerState.WhyNot"/>), refused at
    /// the watch's panel alone. False in every save from before it, so no version was raised.
    /// </summary>
    public bool NoPowers { get; init; }

    /// <summary>
    /// The shiny odds as 1 in this many: 0 for the rules' own (what Normal keeps, so nothing moves), else 4096, 1024 or 512
    /// (V5 reads it).
    /// </summary>
    public int ShinyDenominator { get; init; }

    /// <summary>
    /// The randomiser (plan 13 · V6): the seed and what it touches, null for a run that randomises nothing (every run but a
    /// chosen one). Asked for through <see cref="Randomizer.For"/>.
    /// </summary>
    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)]
    public RandomizerOptions? Random { get; init; }

    /// <summary>
    /// Remix (plan 13 · V15): the trainers who matter fight teams of our own and the areas' wild Pokémon come from
    /// tables of our own (<see cref="Models.Remix"/>, <c>Data/remix/sinnoh/</c>), the rules, the AI's flags, the slots'
    /// weights, the areas' rates and the story staying Platinum's. Off by default, and left out of a save's run when
    /// off, so no version was raised.
    /// </summary>
    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingDefault)]
    public bool Remix { get; init; }

    public static RunRules Normal { get; } = new();

    /// <summary>The usual Nuzlocke: the two common clauses, nothing else.</summary>
    public static RunRules NuzlockePreset { get; } = new() { Nuzlocke = true, DupesClause = true, ShinyClause = true };

    /// <summary>A Nuzlocke with everything that makes a run hard: the Challenge trainers, the level cap, no items in battle, Set.</summary>
    public static RunRules Hardcore { get; } = NuzlockePreset with
    {
        Difficulty = Difficulty.Challenge, LevelCap = true, NoBattleItems = true, SetStyle = true
    };

    /// <summary>The presets the panel's first row offers, in its order; a run that matches none is Custom.</summary>
    public static IReadOnlyList<(string Key, RunRules Rules)> Presets { get; } = new[]
    {
        ("normal", Normal), ("nuzlocke", NuzlockePreset), ("hardcore", Hardcore)
    };

    /// <summary>Nothing is on: this is Platinum's game as it always was.</summary>
    public bool IsNormal => this == Normal;

    /// <summary>The key of the preset this run is, or "custom".</summary>
    public string PresetKey
    {
        get
        {
            foreach (var (key, rules) in Presets)
                if (this == rules) return key;
            return "custom";
        }
    }

    /// <summary>
    /// The shiny odds as 1 in this many (plan 13 · V5): the run's own when it chose them, else the rules' (8,192 by
    /// Platinum's, 4,096 by the modern ones), so a run with nothing chosen rolls exactly as the game always did.
    /// </summary>
    public int ShinyOdds(int rulesOdds) => ShinyDenominator > 0 ? ShinyDenominator : rulesOdds;

    /// <summary>The rules a script can ask after with <c>if rule …</c> (plan 13 · V5), by the word it uses.</summary>
    public static readonly string[] RuleNames =
    {
        "nuzlocke", "monotype", "solo", "noitems", "nocenter", "nocatching", "norunning", "set", "shinyodds", "challenge", "easy", "levelcap",
        "nolatermechanics", "nopowers", "remix", "pair"
    };

    /// <summary>Whether the run has a rule on, by its script word (<see cref="RuleNames"/>); false for a word it doesn't know.</summary>
    public bool Has(string rule) => rule.ToLowerInvariant() switch
    {
        "nuzlocke" => Nuzlocke,
        "monotype" => Monotype != null,
        "solo" => PartyLimit < Party.MaxSize,
        // (too few to have three along: the temple of two colours in the Crown Tundra)
        "pair" => PartyLimit <= 2,
        "noitems" => NoBattleItems,
        "nocenter" => NoCenter,
        "nocatching" => NoCatching,
        "norunning" => NoRunning,
        "set" => SetStyle,
        "shinyodds" => ShinyDenominator > 0,
        "challenge" => Difficulty == Difficulty.Challenge,
        "easy" => Difficulty == Difficulty.Easy,
        "levelcap" => LevelCap,
        "nolatermechanics" => NoLaterMechanics,
        "nopowers" => NoPowers,
        "remix" => Remix,
        _ => false
    };

    /// <summary>
    /// Whether the run leaves no way to catch a species a scene has just been fought for (<c>if rule nocatching "Furtunaur"</c>;
    /// found 2026-12-22: the ridge's second fight started over for ever): no catching at all, a Monotype whose type isn't on it,
    /// or a Nuzlocke under the gifts clause, where the meeting just had was the place's one chance. Asked of the
    /// <paramref name="form"/> that was met, where it was one: the ball goes by the types it stands there with.
    /// </summary>
    public bool NeverCatches(PokemonSpecies species, PokemonForm? form = null) =>
        NoCatching || Monotype is { } type && !(form?.Types is { } types ? types.Contains(type) : species.PrimaryType == type || species.SecondaryType == type) || Nuzlocke && GiftsCount;

    /// <summary>The same of a Pokémon just met, by the types it has there, whatever it was named as.</summary>
    public bool NeverCatches(Pokemon met) => NoCatching || Monotype is { } type && !met.HasType(type) || Nuzlocke && GiftsCount;

    /// <summary>
    /// Whether a Pokémon may be carried in the team under the run's Monotype (plan 13 · V5): one of the type, or of the
    /// line of the player's starter, which is exempt (it is given before any type could be chosen for). Anything under
    /// no Monotype.
    /// </summary>
    public bool MayCarry(Pokemon pokemon, string? starter)
    {
        if (Monotype is not { } type || pokemon.HasType(type)) return true;
        // (a randomised run's starter is the species its slot goes to: plan 13 · V6)
        if (starter != null && Randomizer.For(this) is { } random) starter = random.Species(starter);
        return starter != null && PokemonDatabase.Get(starter) is { } start && Models.Nuzlocke.LineOf(pokemon.Species) == Models.Nuzlocke.LineOf(start);
    }

    /// <summary>What a battle is told of the run's restrictions (the core's <c>Restrictions</c>): null when none touches a battle, which changes nothing.</summary>
    public RunTerms? BattleTerms() =>
        NoCatching || NoRunning || Monotype != null || NoBattleItems || NoLaterMechanics
            ? new RunTerms(NoCatching, NoRunning, Monotype, NoBattleItems, NoLaterMechanics) : null;

    /// <summary>The ShinyDenominator choices, in the order the panel steps through them.</summary>
    public static readonly int[] ShinyChoices = { 0, 4096, 1024, 512 };

    /// <summary>Which party limit a Pokémon count is held to: 1 to 6.</summary>
    public static int ClampLimit(int n) => Math.Clamp(n, 1, Party.MaxSize);

    /// <summary>
    /// The run in force: set by the engine as a game begins or loads (as <c>Ruleset.Use</c> is), read by the one rule that
    /// has no caller to hand it to (V5's shiny roll). Tests never set it.
    /// </summary>
    public static RunRules Current { get; set; } = Normal;
}

/// <summary>
/// What a battle is told of the run's restrictions (plan 13 · V5; <see cref="Battle.Sim.CoreSetup.Restrictions"/>): no ball
/// at all, no running, a type every Pokémon caught must have, and no item from the bag but a ball. A battle refuses these
/// for the player's side only; null (a run with none of them) changes nothing. A recorded battle doesn't keep them: they
/// only refuse the player's choices. The one exception is <paramref name="NoLaterMechanics"/> (plan 06 · R30), refused for
/// both sides, so it changes what the trainer AI chooses: a recorded battle keeps it (<c>BattleRecord.NoLaterMechanics</c>).
/// </summary>
public sealed record RunTerms(bool NoCatching = false, bool NoRunning = false, PokemonType? Monotype = null, bool NoItems = false,
    bool NoLaterMechanics = false);
