using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>What a wild Pokémon of an open map is doing (plan 32 · OW7).</summary>
public enum OpenWildMood
{
    /// <summary>Wandering its zone, or standing between two legs of it.</summary>
    Roaming,

    /// <summary>Running from the player (a shy one).</summary>
    Fleeing,

    /// <summary>Coming over to look (a curious one).</summary>
    Coming,

    /// <summary>Standing a few metres off and watching the player (a curious one, come).</summary>
    Watching,

    /// <summary>Running at the player (an aggressive one).</summary>
    Charging,

    /// <summary>
    /// Standing its ground facing the player, run from them as often as it will (a roamer of an open map, plan 46 ·
    /// CP25b: <see cref="Overworld.OpenRoamers.Flights"/>): it moves no more until the player meets it or leaves.
    /// </summary>
    AtBay
}

/// <summary>Why a wild Pokémon of an open map left the field (plan 32 · OW7): what the zone's wait before the next is chosen by.</summary>
public enum OpenWildEnd
{
    /// <summary>It was caught, or felled: the zone waits <see cref="OpenWildField.RespawnAfterBattle"/> before another comes.</summary>
    CaughtOrFelled,

    /// <summary>The battle ended otherwise (the player ran, or it did): <see cref="OpenWildField.RespawnAfterFlight"/>.</summary>
    Otherwise
}

/// <summary>
/// A wild Pokémon standing in an open map (plan 32 · OW7): what its zone's table drew (the row, the species and the
/// level, decided as it came out), the capsule it walks with (<see cref="Body"/>, the player's own rules, no grants:
/// a person of the open map's kind), its temperament and what it is doing. The Pokémon itself is made only as it is
/// met, through the game's own chance (<c>GameEngine.MakeWild</c>), so coming out draws nothing from the dice. GPU-free.
/// </summary>
public sealed class OpenWildPokemon
{
    /// <summary>Its number in its field, in the order they came out: what it is told apart by.</summary>
    public int Id { get; }

    /// <summary>The zone it came out in, and the row of the zone's table it is.</summary>
    public OpenZone Zone { get; }
    public OpenSlot Slot { get; }

    /// <summary>The species (or form) and the level it is met at, before the region's levels map it (<c>LevelHere</c>).</summary>
    public string Species => Slot.Species;
    public int Level { get; }

    public OpenWildKind Kind { get; }
    public OpenWildMood Mood { get; internal set; }

    /// <summary>
    /// The field's tick (<see cref="OpenWildField.Tick"/>) at which it last noticed the player (a "!" over it for
    /// <see cref="OpenWildField.ExclaimTicks"/>, and a cry where it comes over or charges), or −1 while it never has.
    /// Drawing and sound only: nothing of the rules reads it.
    /// </summary>
    public long NoticedAt { get; internal set; } = -1;

    public OpenBody Body { get; private set; }
    public OpenPos Pos => Body.Pos;
    public int Yaw => Body.Yaw;

    /// <summary>Whether it swims: one of a zone of the water (<see cref="OpenZone.Water"/>), which never leaves it.</summary>
    public bool Swims => Zone.Water;

    /// <summary>The body begun afresh at a place, facing the way it did (a swimmer's tick into the shallows undone).</summary>
    internal void PutBack(OpenPos at) => Body = new OpenBody(at, Body.Yaw);

    /// <summary>Where it came out.</summary>
    public OpenPos Home { get; }

    /// <summary>What walks it now (a leg of its wandering, its flight, its coming over or its charge), or null.</summary>
    public OpenPathWalk? Walk { get; internal set; }

    // Ticks until it next thinks of a leg; ticks until it next asks its senses; ticks until a chase is laid afresh
    internal int Wait, SenseIn, Relay;

    // Its own generator, for its legs: seeded by its map, its zone and its number
    internal readonly SplitMix Draws;

    internal OpenWildPokemon(int id, OpenZone zone, OpenSlot slot, int level, OpenWildKind kind, OpenPos at, int yaw, uint seed)
    {
        Id = id;
        Zone = zone;
        Slot = slot;
        Level = level;
        Kind = kind;
        Home = at;
        Body = new OpenBody(at, yaw);
        Draws = new SplitMix(seed);
    }

    /// <summary>Whether it came out of a patch of rustling grass as the player touched it (plan 33 · GL2): never seen walking about.</summary>
    public bool FromRustle { get; internal init; }

    /// <summary>The roamer's slot it is (plan 46 · CP25b: Carpathia's two, <see cref="Overworld.OpenRoamers"/>), or -1 for any other.</summary>
    public int RoamerSlot { get; internal init; } = -1;

    /// <summary>How many times it has run from the player (a roamer's count: it stands at bay after <see cref="Overworld.OpenRoamers.Flights"/>).</summary>
    public int Fled { get; internal set; }

    public override string ToString() => $"{Species} {Level} in {Zone.Name} at {Pos} ({Mood})";
}

/// <summary>
/// A patch of a zone's grass shaking now (plan 33 · GL2; Sword and Shield's rustling grass): where it is, the tick it
/// began, and the seed its meeting is drawn from. Touched, it meets one of the zone's <see cref="OpenZone.Rustle"/>
/// table (<see cref="OpenWildField.Touching"/>); otherwise it stills after <see cref="OpenWildField.RustleFor"/>.
/// </summary>
public sealed record OpenRustle(OpenZone Zone, OpenPos At, long Began, uint Seed);

/// <summary>
/// The wild Pokémon of an open map (plan 32 · OW7; plan 32, "Encounters"): every one is seen, standing in its zone,
/// as the originals have them, and none is met in the grass by a roll. After the player's every tick
/// (<see cref="OpenField.StepTheRest"/>) each zone near the player brings one out now and then, out of the player's
/// view, up to what its density and cap allow; each walks the navigation mesh by its temperament (it wanders its zone,
/// and once it has seen or smelt the player it runs, comes over to look or charges); one too far from the player is
/// gone; and one the player walks into, or that runs into the player, is met (<see cref="Touching"/>, which the engine
/// asks). Whatever it decides is drawn from generators of its own, seeded by the map's, the zone's names and the
/// field's own count of ticks (never <c>Dice</c>), so two runs of the same ticks place the same Pokémon in the same
/// places and no other draw of the game moves for them. GPU-free; ticks only.
/// </summary>
public sealed partial class OpenWildField
{
    /// <summary>Ticks between a zone's tries at bringing one out (a quarter of a second).</summary>
    public const int SpawnEvery = OpenClock.TicksPerSecond / 4;

    /// <summary>Places drawn at each try before the zone gives up till the next.</summary>
    public const int TriesPerSpawn = 4;

    /// <summary>
    /// How near the player a place may be for one to come out there, in millimetres: no nearer than
    /// <see cref="SpawnNear"/>, no farther than <see cref="SpawnFar"/>, and never within <see cref="AheadHalfAngle"/> of
    /// the way the player faces (where the camera, behind them, looks): out of view. The rules never read the camera.
    /// </summary>
    public const int SpawnNear = 12_000, SpawnFar = 56_000, AheadHalfAngle = OpenYaw.Turn * 75 / 360;

    /// <summary>One farther than this from the player, in millimetres, is gone.</summary>
    public const int DespawnReach = 72_000;

    /// <summary>The waits before a zone brings one out again, in ticks: after one caught or felled (thirty seconds), and after one run from (ten).</summary>
    public const int RespawnAfterBattle = 30 * OpenClock.TicksPerSecond, RespawnAfterFlight = 10 * OpenClock.TicksPerSecond;

    /// <summary>
    /// Ticks after a battle (two seconds) in which nothing senses the player and nothing meets them, so the player back
    /// from a battle is not walked straight into the next.
    /// </summary>
    public const int Grace = 2 * OpenClock.TicksPerSecond;

    /// <summary>How near on the ground, in millimetres, a wild Pokémon and the player meet: their capsules' radii and a tenth of a metre.</summary>
    public const int TouchReach = (int)(OpenBody.Radius * 2 * OpenPos.PerMetre) + 100;

    /// <summary>How far apart in height, in millimetres, the two may stand and still meet (not one on a ledge over the other).</summary>
    public const int TouchHeight = 1200;

    /// <summary>Ticks between asks of a wild Pokémon's senses (a tenth of a second), and between a chase's paths laid afresh (a quarter).</summary>
    public const int SenseEvery = OpenClock.TicksPerSecond / 10, RelayEvery = OpenClock.TicksPerSecond / 4;

    /// <summary>How far a leg of wandering goes at most, in millimetres, and how far a flight runs.</summary>
    public const int LegReach = 8_000, FleeReach = 12_000;

    /// <summary>A pursuer gives up once the player is this many times its sight away (or its scent, where it has no sight).</summary>
    public const int GiveUpFactor = 2;

    /// <summary>How long the "!" stands over one that has noticed the player, in ticks (a second: the grid's trainer's "!" is shown about as long).</summary>
    public const int ExclaimTicks = OpenClock.TicksPerSecond;

    private readonly List<OpenWildPokemon> all = new();
    private readonly List<OpenRustle> rustles = new();

    /// <summary>
    /// How often a zone with rustling grass may start a patch shaking, how long one shakes, how near and how far from the
    /// player it may be (in view or not: a rustle is there to be seen), and how near the player's feet must come to touch
    /// it (plan 33 · GL2).
    /// </summary>
    public const int RustleEvery = 3 * OpenClock.TicksPerSecond, RustleFor = 8 * OpenClock.TicksPerSecond, RustleNear = 6_000, RustleFar = 28_000, RustleReach = 1_400;

    /// <summary>The patches shaking now, in the order they began (the picture parts the grass over each).</summary>
    public IReadOnlyList<OpenRustle> Rustles => rustles;

    /// <summary>
    /// The weather a zone's table is read under (the engine's: its area's weather of the day, <see cref="OpenWeather"/>);
    /// clear for every zone unless told. A row that names no weather is met under any (plan 33 · GL2).
    /// </summary>
    public Func<OpenZone, FieldWeather>? WeatherOf { get; set; }
    private readonly List<OpenWildPokemon> noticed = new();
    private readonly Dictionary<string, int> waits = new(StringComparer.Ordinal);
    private int made, grace;

    /// <summary>Those standing in the map now, in the order they came out.</summary>
    public IReadOnlyList<OpenWildPokemon> All => all;

    /// <summary>The field's own count of ticks (every tick the field's rules run, never reset while the field lasts): what the zones' draws are seeded by.</summary>
    public long Tick { get; private set; }

    /// <summary>The time of day the zones' tables are read at (the engine's, from the game's clock; day unless told).</summary>
    public TimeOfDay Now { get; set; } = TimeOfDay.Day;

    /// <summary>The temperaments (the game's file unless told: a test's own).</summary>
    public OpenWildKinds? Kinds { get; set; }

    /// <summary>
    /// A sandwich's powers on the spawner (plan 34 · PD7; the engine's, from the powers in force each frame; none unless
    /// told): <see cref="Favoured"/> the Type Power's type and its strength, by which a row of that type weighs (one and the
    /// strength) times as much in its zone's draw; <see cref="MoreStanding"/> how many more each zone wants standing at once
    /// under the Encounter Power. With neither, every draw is as it was.
    /// </summary>
    public (PokemonType Type, int Strength)? Favoured { get; set; }
    public int MoreStanding { get; set; }

    /// <summary>
    /// Whether the rows of species of ours are met (plan 03 · D15, plan 34 · PD9; the engine's, from
    /// <see cref="Overworld.OursSlots.Open"/> each frame; shut unless told): shut, a row of ours is left out of its zone's
    /// draw altogether, so every draw is as it was without it.
    /// </summary>
    public bool OursOpen { get; set; }

    /// <summary>
    /// Whether a story's flag is set (plan 46 · CP27; the engine's, from the story): a zone that waits for a flag
    /// (<see cref="OpenZone.OpenedBy"/>) brings nothing out until it is. Null, every zone is open, as a tool's field is.
    /// </summary>
    public Func<string, bool>? FlagSet { get; set; }

    /// <summary>Whether a zone is open now: it waits for no flag, or its flag is set.</summary>
    public bool IsOpen(OpenZone zone) => zone.OpenedBy == null || FlagSet == null || FlagSet(zone.OpenedBy);

    /// <summary>
    /// The season the zones' tables are read in (plan 46 · CP16; the engine's, where the region has seasons), null where
    /// it has none, which reads them as in spring.
    /// </summary>
    public Season? Season { get; set; }

    /// <summary>Whether a row is in its zone's draw now: met at the hour, the weather and the season, and a row of ours only while they are open.</summary>
    public bool InTheDraw(OpenSlot slot, FieldWeather weather) => (OursOpen || !slot.Ours) && MetAt(slot, Now, weather) && InSeason(slot, Season);

    /// <summary>Whether a row is met in a season: one naming no season always; one naming some only in them, no season (a region without) being spring.</summary>
    public static bool InSeason(OpenSlot slot, Season? season) => slot.Seasons == null || slot.Seasons.Contains(season ?? Core.Season.Spring);

    /// <summary>The favoured type and strength the powers in force give the spawner: the Type Power's, or none.</summary>
    public static (PokemonType Type, int Strength)? FavouredBy(Models.PowerState powers) =>
        powers.TypeOf(Models.PowerKind.TypeEncounter) is { } type ? (type, powers.Strength(Models.PowerKind.TypeEncounter)) : null;

    /// <summary>How many more each zone wants standing under the powers in force: the Encounter Power's strength by ten (one, two, three).</summary>
    public static int MoreStandingBy(Models.PowerState powers) => powers.Strength(Models.PowerKind.Encounter) / 10;

    /// <summary>A row's weight in its zone's draw, a favoured type's raised (<see cref="Favoured"/>).</summary>
    public int WeightOf(OpenSlot slot) =>
        Favoured is { Strength: > 0 } f && IsOfType(slot.Species, f.Type) ? slot.Weight * (1 + f.Strength) : slot.Weight;

    /// <summary>Whether a row's species (or form) is of a type.</summary>
    public static bool IsOfType(string speciesOrForm, PokemonType type)
    {
        if (PokemonDatabase.Get(speciesOrForm) is { } plain) return plain.PrimaryType == type || plain.SecondaryType == type;
        if (PokemonDatabase.SpeciesOfForm(speciesOrForm) is not { } species) return false;
        return species.Form(speciesOrForm)?.Types is { Count: > 0 } types ? types.Contains(type) : species.PrimaryType == type || species.SecondaryType == type;
    }

    /// <summary>Ticks of grace left (<see cref="Grace"/>).</summary>
    public int GraceLeft => grace;

    /// <summary>How many a zone wants standing at once: its area in square metres by its density to a thousand, at least one and at most its cap.</summary>
    public static int TargetOf(OpenZone zone)
    {
        long twice = 0;
        var p = zone.Polygon;
        for (int i = 0, j = p.Count - 1; i < p.Count; j = i++) twice += (long)p[j].X * p[i].Z - (long)p[i].X * p[j].Z;
        // Square millimetres to square metres, by the density to a thousand of them, rounded half up
        long squareMetres = Math.Abs(twice) / 2 / 1_000_000;
        long want = (squareMetres * zone.Density + 500) / 1000;
        return (int)Math.Clamp(want, 1, zone.Cap);
    }

    /// <summary>Whether a row of a table is met at a time of day: one with no time always; morning only in the morning; day by day and at twilight; night at night and late at night.</summary>
    public static bool MetAt(OpenSlot slot, TimeOfDay now) => slot.Time switch
    {
        OpenSlotTime.Morning => now == TimeOfDay.Morning,
        OpenSlotTime.Day => now is TimeOfDay.Day or TimeOfDay.Twilight,
        OpenSlotTime.Night => now is TimeOfDay.Night or TimeOfDay.LateNight,
        _ => true
    };

    /// <summary>Whether a row is met at a time of day under a weather (plan 33 · GL2): its time's rule, and one of its weathers where it names any.</summary>
    public static bool MetAt(OpenSlot slot, TimeOfDay now, FieldWeather weather) =>
        MetAt(slot, now) && (slot.Weather == null || slot.Weather.Contains(weather));

    /// <summary>A zone's own seed: the FNV-1a of the map's name and the zone's (a string's own hash changes from run to run).</summary>
    public static uint Seed(string map, string zone) => SplitMix.Fnv(map + "/" + zone);

    /// <summary>
    /// A tick of the field's wild Pokémon, after the player's and the people's: the far ones gone, each zone near the
    /// player perhaps bringing one out, and each stepped by what walks it and, where <paramref name="mayAct"/>, by its
    /// temperament. Nothing comes out and nobody starts a move while a script or a trainer's walk up has the field.
    /// </summary>
    public void Step(OpenField field, bool mayAct)
    {
        Tick++;
        var map = field.Map;
        if (all.Count == 0 && map.Zones.Count == 0) return;
        var player = field.Player;
        var at = player.Pos;
        if (grace > 0) grace--;

        for (int i = all.Count - 1; i >= 0; i--)
            if (all[i].Pos.GroundDistanceSquared(at) > (long)DespawnReach * DespawnReach)
            {
                noticed.Remove(all[i]);
                all.RemoveAt(i);
            }

        if (mayAct)
            foreach (var zone in map.Zones)
                if (IsOpen(zone)) Spawn(map, zone, player);
        // The rustling grass (plan 33 · GL2): a patch stilled once its time is up or the player is far, and a zone that has
        // none shaking may start one
        for (int i = rustles.Count - 1; i >= 0; i--)
            if (Tick - rustles[i].Began >= RustleFor || rustles[i].At.GroundDistanceSquared(at) > (long)DespawnReach * DespawnReach)
                rustles.RemoveAt(i);
        if (mayAct)
            foreach (var zone in map.Zones)
                if (zone.Rustle.Count > 0 && IsOpen(zone)) Rustling(map, zone, player);

        // Whether the player runs this tick: farther than a walk's stride between their last two ticks
        long stride = (long)(OpenBody.WalkSpeed * 1.2 * OpenPos.PerMetre / OpenClock.TicksPerSecond);
        bool running = player.Before.GroundDistanceSquared(at) > stride * stride;
        // A swimmer pays heed only to a body afloat
        bool afloat = player.Body.Stance == OpenStance.Swimming;
        foreach (var w in all)
        {
            if (w.Swims) Swim(map, w);
            else if (w.Walk is { } walk)
            {
                w.Body.Step(map.Ground, walk.InputFor(w.Body));
                if (walk.After(w.Body) && ReferenceEquals(w.Walk, walk)) w.Walk = null;
            }
            else w.Body.Step(map.Ground, OpenInput.None);
            if (mayAct) Think(map, w, at, running, afloat);
        }
    }

    /// <summary>
    /// The wild Pokémon the player touches now (the first in the order they came out), or null: within
    /// <see cref="TouchReach"/> on the ground and <see cref="TouchHeight"/> in height, out of the grace after a battle.
    /// One that swims is met only by a player in the water (<paramref name="inWater"/>: swimming, or wading over the feet),
    /// so its battle is the water's.
    /// </summary>
    public OpenWildPokemon? Touching(OpenPos player, bool inWater = false)
    {
        if (grace > 0) return null;
        // A patch of rustling grass under the player's feet meets one of its zone's other table (plan 33 · GL2)
        for (int i = 0; i < rustles.Count; i++)
        {
            var r = rustles[i];
            if (r.At.GroundDistanceSquared(player) > (long)RustleReach * RustleReach || Math.Abs(r.At.Y - player.Y) > TouchHeight) continue;
            rustles.RemoveAt(i);
            if (FromTheRustle(r) is { } found) return found;
            break;
        }
        foreach (var w in all)
            if ((inWater || !w.Swims) && w.Pos.GroundDistanceSquared(player) <= (long)TouchReach * TouchReach && Math.Abs(w.Pos.Y - player.Y) <= TouchHeight)
                return w;
        return null;
    }

    /// <summary>
    /// Whether the player meets one from behind: facing within an eighth of a turn of the way it faces (the grid's
    /// back strike, <c>FieldPokemon.FromBehind</c>, at metre scale), which is a back strike under the later rules.
    /// </summary>
    public static bool FromBehind(int playerYaw, int wildYaw) => Math.Abs(OpenYaw.Between(playerYaw, wildYaw)) <= OpenYaw.Turn / 8;

    /// <summary>
    /// One met leaves the field (the engine's, as the battle begins), and its zone waits before it brings another out:
    /// <see cref="RespawnAfterBattle"/> or <see cref="RespawnAfterFlight"/> as the battle ended (<see cref="Ended"/>),
    /// and until then as for one caught.
    /// </summary>
    public void Met(OpenWildPokemon wild)
    {
        all.Remove(wild);
        noticed.Remove(wild);
        waits[wild.Zone.Name] = Math.Max(waits.GetValueOrDefault(wild.Zone.Name), RespawnAfterBattle);
    }

    /// <summary>How the battle with one met ended: its zone's wait set by it, and the grace begun.</summary>
    public void Ended(OpenZone zone, OpenWildEnd end)
    {
        waits[zone.Name] = end == OpenWildEnd.CaughtOrFelled ? RespawnAfterBattle : RespawnAfterFlight;
        grace = Grace;
    }

    /// <summary>Whether the "!" stands over one now: it noticed the player within the last <see cref="ExclaimTicks"/>.</summary>
    public bool Exclaiming(OpenWildPokemon wild) => wild.NoticedAt >= 0 && Tick - wild.NoticedAt < ExclaimTicks;

    /// <summary>
    /// Those that have noticed the player since this was last asked, in the order they did, put into
    /// <paramref name="into"/> (cleared first): what the engine cries for. Asking forgets them.
    /// </summary>
    public void TakeNoticed(List<OpenWildPokemon> into)
    {
        into.Clear();
        into.AddRange(noticed);
        noticed.Clear();
    }

    /// <summary>
    /// Whether one that noticed the player cries out: a curious one or an aggressive one (a shy one runs off quietly, a
    /// calm one never notices). By its temperament, not its mood, which a curious one near already has turned to watching.
    /// </summary>
    public static bool CriesOut(OpenWildPokemon wild) => wild.Kind.Temperament is OpenTemperament.Curious or OpenTemperament.Aggressive;

    /// <summary>The grace begun without a battle (the player put down, a scene's end): nothing senses or meets them for a while.</summary>
    public void Calm() => grace = Grace;

    /// <summary>
    /// Whoever was coming over or charging goes back to its zone, and nobody takes notice of the player for a moment: a rod is
    /// out (rulings, "Fishing in the open maps": nothing wild comes over meanwhile).
    /// </summary>
    public void StandDown()
    {
        foreach (var w in all)
        {
            if (w.Mood is not (OpenWildMood.Coming or OpenWildMood.Watching or OpenWildMood.Charging)) continue;
            w.Mood = OpenWildMood.Roaming;
            w.Walk = null;
        }
        Calm();
    }

    /// <summary>Every one gone and every zone's wait forgotten (another map come to, the field begun afresh).</summary>
    public void Clear()
    {
        all.Clear();
        rustles.Clear();
        noticed.Clear();
        waits.Clear();
        grace = 0;
    }

    /// <summary>
    /// One put down by hand (a test's, a tool's): the zone's row and level as given, at a place, facing a way. It is a
    /// wild Pokémon of the field like any that came out.
    /// </summary>
    public OpenWildPokemon Put(OpenMap map, OpenZone zone, OpenSlot slot, int level, OpenPos at, int yaw) => Put(map, zone, slot, level, at, yaw, null, -1);

    /// <summary>
    /// One put down by the engine with senses of its own and, for a roamer of an open map (plan 46 · CP25b), its slot:
    /// a zone not of the map's own, so nothing else comes out of it, and drawn and met like any.
    /// </summary>
    public OpenWildPokemon Put(OpenMap map, OpenZone zone, OpenSlot slot, int level, OpenPos at, int yaw, OpenWildKind? kind, int roamerSlot)
    {
        var w = new OpenWildPokemon(made, zone, slot, level, kind ?? (Kinds ?? OpenWildKinds.Game).For(slot.Species), at, yaw,
            SplitMix.Mix(Seed(map.Name, zone.Name), (uint)made, 0x5EED)) { RoamerSlot = roamerSlot };
        made++;
        // It stands a while before its first leg
        w.Wait = 2 * OpenClock.TicksPerSecond;
        all.Add(w);
        return w;
    }

    /// <summary>One taken off the field without being met (a roamer whose hour is over, plan 46 · CP25b).</summary>
    public void Remove(OpenWildPokemon wild)
    {
        all.Remove(wild);
        noticed.Remove(wild);
    }

    /// <summary>The zone's wait in ticks before it may bring another out (nought when it may).</summary>
    public int WaitOf(OpenZone zone) => waits.GetValueOrDefault(zone.Name);

    // ------------------------------------------------------------------ coming out

    private void Spawn(OpenMap map, OpenZone zone, OpenPlayer player)
    {
        int wait = waits.GetValueOrDefault(zone.Name);
        if (wait > 0)
        {
            waits[zone.Name] = wait - 1;
            return;
        }
        if (Tick % SpawnEvery != 0) return;
        int standing = 0;
        foreach (var w in all) if (w.Zone == zone) standing++;
        // (more under a sandwich's Encounter Power, plan 34 · PD7)
        if (standing >= TargetOf(zone) + Math.Max(0, MoreStanding)) return;
        // The rows met at this time of day, and their weights
        int total = 0;
        var weather = WeatherOf?.Invoke(zone) ?? FieldWeather.Clear;
        foreach (var slot in zone.Slots) if (InTheDraw(slot, weather)) total += WeightOf(slot);
        if (total == 0) return;

        int minX = int.MaxValue, minZ = int.MaxValue, maxX = int.MinValue, maxZ = int.MinValue;
        foreach (var (x, z) in zone.Polygon) { minX = Math.Min(minX, x); maxX = Math.Max(maxX, x); minZ = Math.Min(minZ, z); maxZ = Math.Max(maxZ, z); }
        var at = player.Pos;
        // Not worth a try where every corner of the zone's box is past the farthest a Pokémon comes out
        long nearestX = Math.Max(0, Math.Max(minX - (long)at.X, (long)at.X - maxX)), nearestZ = Math.Max(0, Math.Max(minZ - (long)at.Z, (long)at.Z - maxZ));
        if (nearestX * nearestX + nearestZ * nearestZ > (long)SpawnFar * SpawnFar) return;

        uint seed = Seed(map.Name, zone.Name);
        for (int attempt = 0; attempt < TriesPerSpawn; attempt++)
        {
            var draws = new SplitMix(SplitMix.Mix(seed, (uint)Tick, (uint)attempt));
            int x = minX + (int)(draws.Next() % (uint)Math.Max(1, maxX - minX));
            int z = minZ + (int)(draws.Next() % (uint)Math.Max(1, maxZ - minZ));
            if (!OpenPolygons.Holds(zone.Polygon, x, z)) continue;
            long dx = x - (long)at.X, dz = z - (long)at.Z, d2 = dx * dx + dz * dz;
            if (d2 < (long)SpawnNear * SpawnNear || d2 > (long)SpawnFar * SpawnFar) continue;
            if (Math.Abs(OpenYaw.Between(player.Yaw, OpenTriangles.YawOf(dx, dz))) <= AheadHalfAngle) continue;
            // Swum water for a zone of the water; for any other, dry ground
            if ((zone.Water ? Afloat(map, zone, x, z) : OnDryGround(map, zone, x, z)) is not { } pos) continue;
            // The row, by weight among those met now, and the level within its range
            int pick = draws.Int(total);
            OpenSlot? row = null;
            foreach (var slot in zone.Slots)
            {
                if (!InTheDraw(slot, weather)) continue;
                if ((pick -= WeightOf(slot)) < 0) { row = slot; break; }
            }
            if (row == null) return;
            int level = row.MinLevel + draws.Int(row.MaxLevel - row.MinLevel + 1);
            int yaw = (int)(draws.Next() & (OpenYaw.Turn - 1));
            var w = new OpenWildPokemon(made, zone, row, level, (Kinds ?? OpenWildKinds.Game).For(row.Species), pos, yaw, SplitMix.Mix(seed, (uint)made, 0x5EED));
            made++;
            // Its first leg after a short wait of its own
            w.Wait = OpenClock.TicksPerSecond / 2 + w.Draws.Int(OpenClock.TicksPerSecond * 2);
            w.SenseIn = w.Draws.Int(SenseEvery);
            all.Add(w);
            return;
        }
    }

    /// <summary>Walkable ground of a zone at x, z between its heights, on the navigation mesh where the map has one, never in water; null where there is none.</summary>
    private static OpenPos? OnDryGround(OpenMap map, OpenZone zone, int x, int z)
    {
        if (map.Ground.Footing(x / 1000.0, z / 1000.0, zone.MaxY / 1000.0, zone.MinY / 1000.0, walkableOnly: true) is not { } ground) return null;
        var pos = new OpenPos(x, OpenPos.Millimetres(ground.Y), z);
        if (!zone.Contains(pos)) return null;
        if (map.Land?.Nav is { } mesh && (mesh.PolygonAt(pos) is not { } polygon || mesh.Polygons[polygon].Swim)) return null;
        if (map.Ground.WaterAt(pos.MetresX, pos.MetresZ) is { } water && water > ground.Y + 0.1) return null;
        return pos;
    }

    // ------------------------------------------------------------------ rustling grass

    /// <summary>
    /// A zone's grass perhaps starting to rustle (plan 33 · GL2): every <see cref="RustleEvery"/>, where none of its own
    /// shakes and a row of its rustling table is met now, a patch on walkable ground of the zone between
    /// <see cref="RustleNear"/> and <see cref="RustleFar"/> of the player, drawn from the zone's seed and the tick.
    /// </summary>
    private void Rustling(OpenMap map, OpenZone zone, OpenPlayer player)
    {
        if (Tick % RustleEvery != 0) return;
        foreach (var r in rustles) if (r.Zone == zone) return;
        var weather = WeatherOf?.Invoke(zone) ?? FieldWeather.Clear;
        bool any = false;
        foreach (var slot in zone.Rustle) if (InTheDraw(slot, weather)) { any = true; break; }
        if (!any) return;
        int minX = int.MaxValue, minZ = int.MaxValue, maxX = int.MinValue, maxZ = int.MinValue;
        foreach (var (x, z) in zone.Polygon) { minX = Math.Min(minX, x); maxX = Math.Max(maxX, x); minZ = Math.Min(minZ, z); maxZ = Math.Max(maxZ, z); }
        var at = player.Pos;
        long nearestX = Math.Max(0, Math.Max(minX - (long)at.X, (long)at.X - maxX)), nearestZ = Math.Max(0, Math.Max(minZ - (long)at.Z, (long)at.Z - maxZ));
        if (nearestX * nearestX + nearestZ * nearestZ > (long)RustleFar * RustleFar) return;
        uint seed = Seed(map.Name, zone.Name);
        for (int attempt = 0; attempt < TriesPerSpawn; attempt++)
        {
            var draws = new SplitMix(SplitMix.Mix(seed, (uint)Tick, 0x5157u + (uint)attempt));
            int x = minX + (int)(draws.Next() % (uint)Math.Max(1, maxX - minX));
            int z = minZ + (int)(draws.Next() % (uint)Math.Max(1, maxZ - minZ));
            if (!OpenPolygons.Holds(zone.Polygon, x, z)) continue;
            long dx = x - (long)at.X, dz = z - (long)at.Z, d2 = dx * dx + dz * dz;
            if (d2 < (long)RustleNear * RustleNear || d2 > (long)RustleFar * RustleFar) continue;
            if (OnDryGround(map, zone, x, z) is not { } pos) continue;
            rustles.Add(new OpenRustle(zone, pos, Tick, SplitMix.Mix(seed, (uint)Tick, 0x2B5u)));
            return;
        }
    }

    /// <summary>The Pokémon a touched patch meets: a row of its zone's rustling table met now, by weight, at a level within it; null where none is.</summary>
    private OpenWildPokemon? FromTheRustle(OpenRustle r)
    {
        var weather = WeatherOf?.Invoke(r.Zone) ?? FieldWeather.Clear;
        int total = 0;
        foreach (var slot in r.Zone.Rustle) if (InTheDraw(slot, weather)) total += WeightOf(slot);
        if (total == 0) return null;
        var draws = new SplitMix(r.Seed);
        int pick = draws.Int(total);
        OpenSlot? row = null;
        foreach (var slot in r.Zone.Rustle)
        {
            if (!InTheDraw(slot, weather)) continue;
            if ((pick -= WeightOf(slot)) < 0) { row = slot; break; }
        }
        if (row == null) return null;
        int level = row.MinLevel + draws.Int(row.MaxLevel - row.MinLevel + 1);
        int yaw = (int)(draws.Next() & (OpenYaw.Turn - 1));
        var w = new OpenWildPokemon(made, r.Zone, row, level, (Kinds ?? OpenWildKinds.Game).For(row.Species), r.At, yaw, SplitMix.Mix(r.Seed, (uint)made, 0x5EED))
        {
            FromRustle = true
        };
        made++;
        all.Add(w);
        return w;
    }

    // ------------------------------------------------------------------ what each does

    private void Think(OpenMap map, OpenWildPokemon w, OpenPos player, bool running, bool afloat)
    {
        var kind = w.Kind;
        // The player out of the water: a swimmer lets go of its chase
        if (w.Swims && !afloat && w.Mood is OpenWildMood.Coming or OpenWildMood.Watching or OpenWildMood.Charging)
        {
            w.Mood = OpenWildMood.Roaming;
            w.Walk = null;
        }
        // The senses, every tenth of a second, out of the grace
        if (grace == 0 && kind.Notices && --w.SenseIn <= 0)
        {
            w.SenseIn = SenseEvery;
            long d2 = w.Pos.GroundDistanceSquared(player);
            bool sensed = (afloat || !w.Swims) && Senses(map, w, player, running, d2);
            int give = Math.Max(kind.Sight, kind.Scent) * GiveUpFactor;
            switch (w.Mood)
            {
                case OpenWildMood.Roaming when sensed:
                    Notice(map, w, player);
                    // A swimmer with no way to them over the water (another water, a spit between) hasn't noticed them
                    if (w.Swims && w.Mood == OpenWildMood.Roaming)
                    {
                        w.SenseIn = NoWayWait;
                        break;
                    }
                    // The "!" and the cry are the picture's and the sound's (plan 32, after OW10): no draw, no rule
                    w.NoticedAt = Tick;
                    noticed.Add(w);
                    return;
                case OpenWildMood.Fleeing when w.Walk == null:
                    // Run on while it still senses the player; rest otherwise (a roamer that has run its count stands at bay, Flee)
                    if (sensed) Flee(map, w, player);
                    else w.Mood = OpenWildMood.Roaming;
                    return;
                case OpenWildMood.Coming or OpenWildMood.Watching or OpenWildMood.Charging when d2 > (long)give * give:
                    w.Mood = OpenWildMood.Roaming;
                    w.Walk = null;
                    return;
            }
        }
        switch (w.Mood)
        {
            case OpenWildMood.Charging:
                if (--w.Relay <= 0 || w.Walk == null) Chase(map, w, player, run: true, stopShort: OpenPathWalk.Within);
                return;
            case OpenWildMood.Coming or OpenWildMood.Watching:
            {
                long d2 = w.Pos.GroundDistanceSquared(player);
                long keep = kind.Keep + 500;
                if (d2 <= keep * keep)
                {
                    // Come: it stands and watches, facing the player
                    w.Mood = OpenWildMood.Watching;
                    w.Walk = null;
                    if (w.Pos.X != player.X || w.Pos.Z != player.Z) w.Body.Face(OpenTriangles.YawOf(player.X - w.Pos.X, player.Z - w.Pos.Z));
                }
                else if (--w.Relay <= 0 || w.Walk == null)
                {
                    w.Mood = OpenWildMood.Coming;
                    Chase(map, w, player, run: false, stopShort: kind.Keep);
                }
                return;
            }
            case OpenWildMood.Fleeing:
                return;
            case OpenWildMood.AtBay:
                // It turns to face the player wherever they go, and waits
                if (w.Pos.X != player.X || w.Pos.Z != player.Z) w.Body.Face(OpenTriangles.YawOf(player.X - w.Pos.X, player.Z - w.Pos.Z));
                return;
        }
        // Roaming: a wait, then a leg within its zone
        if (w.Walk != null) return;
        if (w.Wait > 0)
        {
            w.Wait--;
            return;
        }
        w.Wait = OpenClock.TicksPerSecond + w.Draws.Int(OpenClock.TicksPerSecond * 3);
        Wander(map, w);
    }

    /// <summary>Whether a wild Pokémon senses the player: smelt within its scent (twice as far for one who runs), or seen within its cone with nothing of the ground between.</summary>
    private static bool Senses(OpenMap map, OpenWildPokemon w, OpenPos player, bool running, long d2)
    {
        var kind = w.Kind;
        if (Math.Abs(w.Pos.Y - player.Y) > 3000) return false;
        long scent = (long)kind.Scent * (running ? 2 : 1);
        if (scent > 0 && d2 <= scent * scent) return true;
        if (kind.Sight <= 0) return false;
        var cone = new OpenSight(kind.Sight, kind.HalfAngle);
        return cone.InCone(w.Pos, w.Yaw, player) && OpenSight.Clear(map.Ground, w.Pos, player);
    }

    private static void Notice(OpenMap map, OpenWildPokemon w, OpenPos player)
    {
        switch (w.Kind.Temperament)
        {
            case OpenTemperament.Shy:
                Flee(map, w, player);
                break;
            case OpenTemperament.Curious:
                w.Mood = OpenWildMood.Coming;
                Chase(map, w, player, run: false, stopShort: w.Kind.Keep);
                break;
            case OpenTemperament.Aggressive:
                w.Mood = OpenWildMood.Charging;
                Chase(map, w, player, run: true, stopShort: OpenPathWalk.Within);
                break;
        }
    }

    /// <summary>A walk at the player over the mesh, laid afresh every <see cref="RelayEvery"/> ticks as the player moves.</summary>
    private static void Chase(OpenMap map, OpenWildPokemon w, OpenPos player, bool run, int stopShort)
    {
        w.Relay = RelayEvery;
        if (w.Swims)
        {
            // No way over the water: it lets go, rather than ask again every tick
            w.Walk = WayAfloat(map, w.Pos, player, run, stopShort);
            if (w.Walk == null) w.Mood = OpenWildMood.Roaming;
            return;
        }
        w.Walk = OpenPathWalk.Over(map, w.Pos, player, OpenWalkKind.Wander, run, stopShort: stopShort, allowed: OpenNavFlags.Walk | OpenNavFlags.Drop,
            straight: map.Land?.Nav == null);
    }

    /// <summary>
    /// A run away from the player: to the place <see cref="FleeReach"/> on, straight away from them, or the first of
    /// the ways a quarter turn either side of it the mesh has a path to.
    /// </summary>
    private static void Flee(OpenMap map, OpenWildPokemon w, OpenPos player)
    {
        // A roamer that has run as often as it will stands at bay instead (plan 46 · CP25b: each run is a leg away)
        if (w.RoamerSlot >= 0)
        {
            if (w.Fled >= Overworld.OpenRoamers.Flights)
            {
                w.Mood = OpenWildMood.AtBay;
                w.Walk = null;
                return;
            }
            w.Fled++;
        }
        w.Mood = OpenWildMood.Fleeing;
        w.Walk = null;
        double dx = w.Pos.X - player.X, dz = w.Pos.Z - player.Z;
        double length = Math.Sqrt(dx * dx + dz * dz);
        if (length < 1) (dx, dz, length) = (0, 1, 1);
        // Straight away, then an eighth and a quarter turn either side (turned by √½ and by swapping: the square root only)
        double ux = dx / length, uz = dz / length, h = Math.Sqrt(0.5);
        var ways = new (double X, double Z)[]
        {
            (ux, uz), (h * (ux + uz), h * (uz - ux)), (h * (ux - uz), h * (uz + ux)), (uz, -ux), (-uz, ux)
        };
        foreach (var (wx, wz) in ways)
        {
            int x = w.Pos.X + (int)Math.Round(wx * FleeReach, MidpointRounding.AwayFromZero), z = w.Pos.Z + (int)Math.Round(wz * FleeReach, MidpointRounding.AwayFromZero);
            if (w.Swims)
            {
                // Over the water, and half as far where a pond's shore is nearer than a flight's end
                int nearX = (x + w.Pos.X) / 2, nearZ = (z + w.Pos.Z) / 2;
                var way = Afloat(map, null, x, z) is { } far ? WayAfloat(map, w.Pos, far, run: true) : null;
                way ??= Afloat(map, null, nearX, nearZ) is { } near ? WayAfloat(map, w.Pos, near, run: true) : null;
                if (way == null) continue;
                w.Walk = way;
                return;
            }
            if (map.Ground.Footing(x / 1000.0, z / 1000.0, w.Pos.MetresY + 4, w.Pos.MetresY - 4, walkableOnly: true) is not { } ground) continue;
            var to = new OpenPos(x, OpenPos.Millimetres(ground.Y), z);
            if (OpenPathWalk.Over(map, w.Pos, to, OpenWalkKind.Wander, run: true, allowed: OpenNavFlags.Walk | OpenNavFlags.Drop, straight: map.Land?.Nav == null) is { } walk)
            {
                w.Walk = walk;
                return;
            }
        }
    }

    /// <summary>A leg of wandering: a place drawn within its zone and <see cref="LegReach"/> of its feet, over polygons whose hub is in the zone, walking only.</summary>
    private static void Wander(OpenMap map, OpenWildPokemon w)
    {
        var zone = w.Zone;
        var at = w.Pos;
        for (int tries = 0; tries < 4; tries++)
        {
            int x = at.X - LegReach + w.Draws.Int(LegReach * 2 + 1), z = at.Z - LegReach + w.Draws.Int(LegReach * 2 + 1);
            if (!OpenPolygons.Holds(zone.Polygon, x, z) || at.GroundDistanceSquared(new OpenPos(x, at.Y, z)) < (long)OpenWandering.ShortestLeg * OpenWandering.ShortestLeg) continue;
            if (w.Swims)
            {
                if (Afloat(map, zone, x, z) is not { } there || WayAfloat(map, at, there, run: false) is not { } swim) continue;
                w.Walk = swim;
                return;
            }
            if (map.Ground.Footing(x / 1000.0, z / 1000.0, at.MetresY + 3, at.MetresY - 3, walkableOnly: true) is not { } ground) continue;
            var to = new OpenPos(x, OpenPos.Millimetres(ground.Y), z);
            if (!zone.Contains(to)) continue;
            var mesh = map.Land?.Nav;
            var walk = OpenPathWalk.Over(map, at, to, OpenWalkKind.Wander, allowed: OpenNavFlags.Walk,
                barred: mesh == null ? null : polygon => !zone.Contains(mesh.Polygons[polygon].Hub), straight: mesh == null);
            if (walk == null) continue;
            w.Walk = walk;
            return;
        }
    }
}
