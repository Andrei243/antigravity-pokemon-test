using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Story;

/// <summary>
/// Which script the field starts for what the player does in it (plan 02 · S1). What a nurse, a clerk, a PC, the
/// professor's briefcase, a trainer and a signboard do is written once, in <c>Data/scripts/common.txt</c>; a
/// person or a sign with a script of their own runs that instead.
/// </summary>
public static class FieldScripts
{
    public const string Nurse = "common.Nurse";
    public const string Clerk = "common.Clerk";
    public const string Pc = "common.PC";
    public const string Briefcase = "common.Briefcase";
    public const string Attendant = "common.Attendant";
    public const string Trainer = "common.Trainer";

    /// <summary>Two trainers who saw the player at once and came together (plan 02 · S6); <c>pair</c> is the second.</summary>
    public const string TrainerPair = "common.TrainerPair";
    public const string Talk = "common.Talk";
    public const string Sign = "common.Sign";
    public const string ItemBall = "common.ItemBall";
    public const string HiddenItem = "common.HiddenItem";

    /// <summary>A patch of soft soil (plan 06 · R14a): what grows in it, watered, mulched, planted or picked.</summary>
    public const string BerryPatch = "common.BerryPatch";
    public const string ApricornTree = "common.ApricornTree";

    /// <summary>Johto's Berry Pots used from the bag (plan 39 · CR5): one of the four chosen, and planted, watered or picked.</summary>
    public const string BerryPots = "common.BerryPots";

    /// <summary>A gathering spot of the field (plan 39 · CR2): what it gives today, once a calendar day.</summary>
    public const string Gather = "common.Gather";

    /// <summary>A Pokémon standing in the field (plan 10 · F1): its cry, then its lines.</summary>
    public const string Pokemon = "common.Pokemon";

    // Field moves (plan 02 · S2): what an obstacle, the water, a waterfall and a rock face run when faced
    public const string CutTree = "common.CutTree";
    public const string Rock = "common.Rock";
    public const string Boulder = "common.Boulder";
    public const string Water = "common.Water";
    public const string Waterfall = "common.Waterfall";
    public const string RockFace = "common.RockFace";
    /// <summary>A whirlpool faced from the water (HeartGold's, plan 20 · J8).</summary>
    public const string Whirlpool = "common.Whirlpool";
    /// <summary>A Headbutt tree faced on foot in Johto by a team that knows the move (HeartGold's, plan 38 · EX4).</summary>
    public const string HeadbuttTree = "common.HeadbuttTree";
    /// <summary>Dark water under a surfer where the sea floor lies below, and the sea floor under a diver (Emerald's, plan 21 · H5).</summary>
    public const string Dive = "common.Dive";
    public const string Surface = "common.Surface";
    // A secret base's spot faced, and its PC (Emerald's SecretBase_EventScript_CheckEntrance and the base's PC; plan 21 · H10)
    public const string SecretBaseSpot = "common.SecretBaseSpot";
    public const string SecretBasePc = "common.SecretBasePC";
    /// <summary>The computer in the player's bedroom at home, once the decoration PC holds anything (plan 43 · LF7).</summary>
    public const string BedroomPc = "common.BedroomPC";

    /// <summary>The PC of a friend's secret base, mixed in at the record desk (plan 40 · GE10): it only tells whose it is.</summary>
    public const string FriendsBasePc = "common.FriendsBasePC";

    /// <summary>A neighbour in their home, spoken to, and their PC (plan 43 · LF8).</summary>
    public const string Neighbour = "common.Neighbour";
    public const string NeighbourPc = "common.NeighbourPC";

    /// <summary>An Escape Rope used from the bag, and the Cycling Road's gate keepers turning back anyone not riding.</summary>
    public const string EscapeRope = "common.EscapeRope";
    public const string CyclistsOnly = "common.CyclistsOnly";

    /// <summary>Waking up after a lost battle (plan 06 · R10): the nurse of the last Pokémon Center, or Mom at home.</summary>
    public const string BlackOutCenter = "common.BlackOutCenter";
    public const string BlackOutHome = "common.BlackOutHome";

    /// <summary>The end of a Safari Game (plan 01 · M7): its last step taken, or its last ball thrown.</summary>
    public const string SafariTimeUp = "common.SafariTimeUp";

    /// <summary>A Repel's last step (plan 06 · R11).</summary>
    public const string RepelWoreOff = "common.RepelWoreOff";

    /// <summary>An Egg of the team is about to hatch (plan 06 · R15; the original's <c>CommonScript_HatchEgg</c>).</summary>
    public const string HatchEgg = "common.HatchEgg";

    /// <summary>The Pokémon walking behind the player, spoken to, gives the player what it found (plan 10 · F4).</summary>
    public const string FollowerFound = "common.FollowerFound";

    /// <summary>
    /// Wild Pokémon (plan 06 · R13): a honey tree faced from the south, Honey used from the bag, a Pokémon that came
    /// through poison in the field, and the day's swarm as the assistant's sister tells of it.
    /// </summary>
    public const string HoneyTree = "common.HoneyTree";
    public const string UseHoney = "common.UseHoney";
    public const string PoisonSurvived = "common.PoisonSurvived";
    public const string SwarmNews = "common.SwarmNews";

    /// <summary>
    /// The Ribbon Syndicate's doorkeeper and cashier (plan 06 · R17b): their room stands in the Resort Area, which
    /// plan 01 · M10 opens; its people run these two.
    /// </summary>
    public const string RibbonSyndicateEntry = "common.RibbonSyndicateEntry", RibbonSyndicateCashier = "common.RibbonSyndicateCashier";
    public const string SafariOutOfBalls = "common.SafariOutOfBalls";

    /// <summary>
    /// The script a field move chosen from the party menu runs (<c>common.UseCut</c>…); null for Milk Drink and
    /// Soft-Boiled, which the party menu carries out itself, and Chatter, which has nothing to do here.
    /// </summary>
    public static string? FromMenu(FieldMove move) => move switch
    {
        FieldMove.MilkDrink or FieldMove.Softboiled or FieldMove.Chatter => null,
        _ => "common.Use" + move
    };

    /// <summary>
    /// The script talking to someone runs: their own, or the common one for what they are. Null for someone with
    /// nothing to say or do.
    /// </summary>
    public static string? For(NPC npc)
    {
        if (!string.IsNullOrEmpty(npc.Script)) return npc.Script;
        if (npc.IsItemBall) return ItemBall;
        if (npc.IsBerrySoil) return BerryPatch;
        if (npc.IsApricornTree) return ApricornTree;
        if (npc.IsGatherSpot) return Gather;
        if (npc.IsPokemon) return Pokemon;
        if (npc.Obstacle is { } obstacle)
            return obstacle switch { PropType.CutTree => CutTree, PropType.CrackedRock => Rock, _ => Boulder };
        if (npc.IsStarterBriefcase) return Briefcase;
        if (npc.IsHealingNurse) return Nurse;
        if (npc.IsPokeMartClerk) return Clerk;
        if (npc.IsPCTerminal) return Pc;
        if (npc.IsTransportAttendant) return Attendant;
        if (npc.IsTrainer && npc.TrainerData != null) return Trainer;
        return npc.DialogLines.Count > 0 ? Talk : null;
    }

    // Furniture (plan 08 · P8): what a television, a bookshelf, a bin and a map on a wall say when looked at
    public const string Television = "common.Television";
    public const string Bookshelf = "common.Bookshelf";
    public const string TrashCan = "common.TrashCan";
    public const string TownMap = "common.TownMap";

    /// <summary>
    /// The script a piece of furniture at a tile runs when looked at (plan 08 · P8): a room's prop that covers the tile
    /// first (a hand-made room marks its furniture so), then the tile's own behaviour (a room of the imported games
    /// marks it so: the original's <c>TileBehavior_IsTV</c>, <c>IsBookshelf</c>, <c>IsTrashCan</c>, <c>IsTownMap</c>).
    /// Null where nothing there says anything. A sign or a tile script of the map's own goes before it
    /// (<see cref="Map.SignScripts"/>, <see cref="Map.TileScripts"/>). A tile marked by its behaviour is read as the
    /// GBA games read theirs (<c>GetInteractedMetatileScript</c>): a television, a shelf and a map from the south, facing
    /// north, a bin from any side; a prop of ours from any side, since our rooms stand it where it is looked at.
    /// </summary>
    public static string? ForFurniture(Map map, int x, int y, Direction facing)
    {
        if (!map.InBounds(x, y)) return null;
        foreach (var prop in map.Props)
            if (prop.Covers(x, y) && OfProp(prop.Type) is { } script) return script;
        return map.BehaviourAt(x, y) switch
        {
            TileBehavior.TrashCan => TrashCan,
            _ when facing != Direction.Up => null,
            TileBehavior.Television => Television,
            TileBehavior.SmallBookshelf or TileBehavior.Bookshelf or TileBehavior.TallBookshelf => Bookshelf,
            TileBehavior.TownMap => TownMap,
            _ => null
        };
    }

    private static string? OfProp(PropType type) => type switch
    {
        PropType.Television => Television,
        PropType.Bookshelf => Bookshelf,
        PropType.TrashCan => TrashCan,
        _ => null
    };

    /// <summary>What is hidden at a tile and hasn't been found yet, or null.</summary>
    public static HiddenItem? HiddenAt(Map map, int x, int y, StoryState story) =>
        map.HiddenItems.TryGetValue((x, y), out var hidden) && !story.Has(hidden.Flag) ? hidden : null;

    /// <summary>
    /// The script of the pit a boulder has come to rest on (plan 02 · S12; <see cref="Map.BoulderPits"/>), or null where
    /// it stands on ordinary ground: what the field starts once the boulder's slide has ended, the boulder its subject.
    /// </summary>
    public static string? PitUnder(Map map, NPC boulder) =>
        boulder.Obstacle == PropType.StrengthBoulder && map.BoulderPits.TryGetValue((boulder.GridX, boulder.GridY), out string? script) ? script : null;

    /// <summary>The first trigger under a tile whose state of the story has come: the one a step there starts.</summary>
    public static StepTrigger? TriggerAt(Map map, int x, int y, StoryState story)
    {
        foreach (var trigger in map.TriggersAt(x, y))
            if (trigger.Variable == null || story.Var(trigger.Variable) == trigger.Value) return trigger;
        return null;
    }
}
