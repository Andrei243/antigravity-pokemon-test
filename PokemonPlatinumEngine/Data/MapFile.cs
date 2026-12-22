using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using TownArchitecture = PokemonPlatinumEngine.Overworld.Architecture;

namespace PokemonPlatinumEngine.Data;

/// <summary>
/// One map as stored in <c>Data/maps/&lt;Name&gt;.json</c>. The tile layers are rows of characters, one per tile
/// (see <see cref="TileCodes"/>); everything placed on the map is a list of plain records.
/// </summary>
public sealed class MapFile
{
    [DataRequired] public string Name { get; set; } = string.Empty;
    public string DisplayName { get; set; } = string.Empty;
    public string BgmTrack { get; set; } = "";
    public InteriorStyle Interior { get; set; } = InteriorStyle.None;
    public TreeStyle Trees { get; set; } = TreeStyle.Round;

    /// <summary>How the town's houses are built; left out for the default, <see cref="TownArchitecture.Timber"/>.</summary>
    public TownArchitecture? Architecture { get; set; }

    /// <summary>The stage its battles are fought on; left out to let the map decide (see <see cref="Map.ArenaAt"/>).</summary>
    public BattleArena? BattleArena { get; set; }

    /// <summary>For a gym or a room of the League: the type its stage is themed on.</summary>
    public PokemonType? ArenaType { get; set; }

    /// <summary>The look of a hall that has no type of its own (<see cref="HallStyle"/>: the League's passages, the Champion's room, the Hall of Fame); left out otherwise.</summary>
    public HallStyle? Hall { get; set; }

    /// <summary>Places some Pokémon evolve at (see <see cref="Map.EvolutionSites"/>); left out when there are none.</summary>
    public List<string>? EvolutionSites { get; set; }

    /// <summary>A Gym's puzzle by its name (<see cref="GymPuzzle.Create"/>, plan 01 · M9); left out for a room without one.</summary>
    public string? Puzzle { get; set; }

    /// <summary>The weather that hangs in a room (the Lost Tower's top floor's fog, plan 02 · S7); left out for none.</summary>
    public FieldWeather? Weather { get; set; }

    /// <summary>How often its wild Pokémon are met, the original's rate; left out for the default.</summary>
    public int? EncounterRate { get; set; }

    /// <summary>
    /// A room the Bicycle is ridden through (plan 01 · M11, part d: the Cycling Road's two gates, the only rooms whose
    /// header allows it in the original); left out for a room like any other, where the rider gets off at the door.
    /// </summary>
    public bool? Bike { get; set; }

    /// <summary>True for a room that refuses the start menu's BOXES (plan 12 · Q13): a place where reaching the PC would be wrong (a Battle Frontier challenge's rooms); left out for every other.</summary>
    public bool? NoBoxLink { get; set; }

    /// <summary>
    /// What kind of place the map is (plan 38 · EX6): <c>Cave</c> makes it a cave as a cave of the world is (its rock,
    /// <c>X</c>, stood up two tiles, the caves' camera and light); left out for a room or open country as before.
    /// </summary>
    public MapSetting? Setting { get; set; }

    /// <summary>True where the map's wild Pokémon stand in sight whatever the options' WILD POKéMON row says (plan 38 · EX6: the hideaways); left out otherwise.</summary>
    public bool? WildVisible { get; set; }

    [DataRequired] public int Width { get; set; }
    [DataRequired] public int Height { get; set; }

    /// <summary>Ground tiles, one string per row, one <see cref="TileCodes"/> character per tile.</summary>
    [DataRequired] public List<string> Ground { get; set; } = new();

    /// <summary>Blocked tiles: '#' is solid, '.' is open. Furniture props are already marked here.</summary>
    public List<string> Solid { get; set; } = new();

    /// <summary>Optional overhead tiles; '-' means none.</summary>
    public List<string>? Overhead { get; set; }

    /// <summary>
    /// The ground's heights, as plates of the world files (a room rebuilt to the original's plan with relief: the
    /// Oreburgh Gym's tiers, plan 01 · M9), in tiles of the map; left out on a flat map. See <see cref="LayHeights"/>.
    /// </summary>
    public List<HeightPlate>? Heights { get; set; }

    /// <summary>Tiles whose behaviour isn't the one their look gives (a side closed, a Gym's own floor); left out when there are none.</summary>
    public List<BehaviourRecord>? Behaviours { get; set; }

    public List<PropRecord> Props { get; set; } = new();

    /// <summary>
    /// Buildings whose kind can't be told from where their door leads: each names one tile of the building.
    /// Left out when there are none.
    /// </summary>
    public List<BuildingRecord>? Buildings { get; set; }

    public List<Warp> Warps { get; set; } = new();
    public List<SignRecord> Signboards { get; set; } = new();
    public List<NpcRecord> Npcs { get; set; } = new();

    /// <summary>Tiles that start a script when stepped on; left out when there are none.</summary>
    public List<TriggerRecord>? Triggers { get; set; }

    /// <summary>Items nobody can see, found by looking at their tile; left out when there are none.</summary>
    public List<HiddenItemRecord>? HiddenItems { get; set; }

    /// <summary>
    /// Tiles that run a script of their own when looked at (plan 08 · P8; <see cref="Map.TileScripts"/>, as an overlay's
    /// <c>read</c> gives them): a television with a programme of the room's own, a shelf with a book in it. Left out
    /// when there are none. Furniture with none says what <see cref="Story.FieldScripts.ForFurniture"/> finds.
    /// </summary>
    public List<TileScriptRecord>? TileScripts { get; set; }
    public List<WildEncounterEntry> WildEncounters { get; set; } = new();

    /// <summary>A tile and the script looking at it runs.</summary>
    [System.Text.Json.Serialization.JsonConverter(typeof(OneLine<TileScriptRecord>))]
    public sealed class TileScriptRecord
    {
        public int X { get; set; }
        public int Y { get; set; }
        public string Script { get; set; } = string.Empty;
    }

    public sealed class PropRecord
    {
        public PropType Type { get; set; }
        public int X { get; set; }
        public int Y { get; set; }
        public int Width { get; set; } = 1;
        public int Depth { get; set; } = 1;

        /// <summary>Which look of its type a prop takes, where the type has several (the palace's pieces, plan 46 · CP26); left out otherwise.</summary>
        public string? Model { get; set; }
    }

    public sealed class BuildingRecord
    {
        public int X { get; set; }
        public int Y { get; set; }
        public BuildingKind Kind { get; set; }
    }

    /// <summary>A rectangle of tiles given a behaviour of the original's (<see cref="TileBehavior"/>, by name).</summary>
    [System.Text.Json.Serialization.JsonConverter(typeof(OneLine<BehaviourRecord>))]
    public sealed class BehaviourRecord
    {
        public int X { get; set; }
        public int Y { get; set; }
        public int Width { get; set; } = 1;
        public int Depth { get; set; } = 1;
        public TileBehavior Behaviour { get; set; }
    }

    public sealed class SignRecord
    {
        public int X { get; set; }
        public int Y { get; set; }
        public string Text { get; set; } = string.Empty;

        /// <summary>A script the sign runs instead of only being read (its text is what <c>sayown</c> says); left out for a plain sign.</summary>
        public string? Script { get; set; }
    }

    /// <summary>An item hidden in the ground: the tile, the item, how many (one when left out) and the story flag of its finding.</summary>
    public sealed class HiddenItemRecord
    {
        public int X { get; set; }
        public int Y { get; set; }
        public string Item { get; set; } = string.Empty;
        public int? Count { get; set; }
        public string Flag { get; set; } = string.Empty;
    }

    /// <summary>A rectangle of tiles that starts a script when the player steps into it.</summary>
    public sealed class TriggerRecord
    {
        public int X { get; set; }
        public int Y { get; set; }
        public int Width { get; set; } = 1;
        public int Depth { get; set; } = 1;
        public string Script { get; set; } = string.Empty;

        /// <summary>The story variable it goes by, and the value it fires at; left out, it fires every time.</summary>
        public string? Variable { get; set; }
        public int? Value { get; set; }
    }

    public sealed class NpcRecord
    {
        /// <summary>Only for NPCs other data refers to; the rest get a fresh id when the map loads.</summary>
        public string? Id { get; set; }
        public string Name { get; set; } = string.Empty;
        public string NpcType { get; set; } = "Trainer";
        public int X { get; set; }
        public int Y { get; set; }
        public Direction Facing { get; set; } = Direction.Down;
        public List<string>? Dialog { get; set; }
        public bool? IsStarterBriefcase { get; set; }
        public bool? IsHealingNurse { get; set; }
        public bool? IsPokeMartClerk { get; set; }
        public bool? IsPCTerminal { get; set; }
        public bool? IsTransportAttendant { get; set; }
        /// <summary>A clerk's counter: a specialty id of <c>marts.json</c>; left out, the common counter.</summary>
        public string? Mart { get; set; }

        /// <summary>The script talking to them runs, where it isn't the common one for what they are (docs/scripts.md).</summary>
        public string? Script { get; set; }

        /// <summary>A story flag that takes them off the map while it is set.</summary>
        public string? HiddenBy { get; set; }

        /// <summary>A story flag they wait for: they are on the map only while it is set.</summary>
        public string? ShownBy { get; set; }

        /// <summary>
        /// For an item lying in its ball (<c>npcType</c> "ItemBall"): the item and how many (one when left out).
        /// <see cref="HiddenBy"/> is then the flag set as it is picked up, which is what keeps it gone.
        /// </summary>
        public string? Item { get; set; }
        public int? Count { get; set; }

        /// <summary>
        /// For a Pokémon standing in the field (<c>npcType</c> "Pokemon", plan 10 · F1): its species, or a form by its
        /// name (<c>Machop</c>, <c>Rotom-Wash</c>).
        /// </summary>
        public string? Species { get; set; }

        /// <summary>
        /// For a patch of soft soil (<c>npcType</c> "BerrySoil", plan 39 · CR8: the workshop's garden): the save's berry
        /// patch it is (<see cref="BerryPatches"/>), as an area file's object names one.
        /// </summary>
        public int? Patch { get; set; }
        public TrainerRecord? Trainer { get; set; }

        /// <summary>
        /// How they move about when left to themselves (plan 01 · M9), as the original's events name it
        /// (<c>wander_around</c>, <c>look_around</c>; <see cref="PersonMovement.Parse"/>), with the range of tiles round
        /// where they stand that they keep to. Left out for someone who stands still.
        /// </summary>
        public string? Movement { get; set; }
        public int? RangeX { get; set; }
        public int? RangeZ { get; set; }

        /// <summary>The height they stand at on a deck over the ground (<see cref="NPC.Level"/>); left out on the ground.</summary>
        public float? Level { get; set; }

        /// <summary>How they are set where the furniture under them doesn't decide it (<see cref="NPC.Stance"/>, plan 11 · C7): <c>Sit</c>, <c>SitGround</c>, <c>Lie</c> or <c>Stand</c>; left out, the furniture decides.</summary>
        public Overworld.Stance? Stance { get; set; }
    }

    public sealed class TrainerRecord
    {
        public string Id { get; set; } = string.Empty;
        public string Name { get; set; } = string.Empty;
        public string TrainerClass { get; set; } = "Trainer";
        public List<PartyMember> Party { get; set; } = new();
        public int PrizeMoney { get; set; } = 300;
        public string DialogueBefore { get; set; } = string.Empty;
        public string DialogueAfter { get; set; } = string.Empty;
        public int SightRange { get; set; } = 3;

        /// <summary>Two Pokémon at a time, when the player has two that can fight (twins, couples).</summary>
        public bool? DoubleBattle { get; set; }

        /// <summary>A format of the later games (plan 14 · B6: <c>"triple"</c>); null for Platinum's single or double.</summary>
        public string? Format { get; set; }
    }

    public sealed class PartyMember
    {
        public string Species { get; set; } = string.Empty;
        public int Level { get; set; }

        /// <summary>The moves it knows, where the trainer chose them; left out, it knows what its level taught it.</summary>
        public List<string>? Moves { get; set; }
    }

    /// <summary>Builds a fresh, playable map: new NPC state and newly rolled trainer Pokémon each time.</summary>
    public Map ToMap()
    {
        var map = new Map(Width, Height)
        {
            Name = Name,
            DisplayName = DisplayName,
            BgmTrack = BgmTrack,
            Interior = Interior,
            Trees = Trees,
            Architecture = Architecture ?? TownArchitecture.Timber,
            Arena = BattleArena,
            ArenaType = ArenaType,
            Hall = Hall,
            EvolutionSites = EvolutionSites?.ToList() ?? new(),
            Puzzle = GymPuzzle.Create(Puzzle),
            Weather = Weather ?? FieldWeather.Clear
        };
        if (EncounterRate is { } rate) map.EncounterRate = rate;
        map.BikeAllowed = Bike == true;
        map.NoBoxLink = NoBoxLink == true;
        map.WildVisible = WildVisible == true;
        if (Setting is { } setting)
        {
            map.Setting = setting;
            if (setting == MapSetting.Cave) map.Camera = FieldCamera.Cave;
        }

        CheckRows(Ground, "ground");
        CheckRows(Solid, "solid");
        if (Overhead != null) CheckRows(Overhead, "overhead");

        for (int y = 0; y < Height; y++)
        {
            for (int x = 0; x < Width; x++)
            {
                char solid = Solid[y][x];
                if (solid != '#' && solid != '.')
                    throw new InvalidDataException($"Map {Name}: solid row {y} has '{solid}' at column {x}; use '#' or '.'.");
                map.SetGroundTile(x, y, TileCodes.Parse(Ground[y][x], Name), isSolid: solid == '#');

                if (Overhead != null && Overhead[y][x] != TileCodes.None)
                    map.SetOverheadTile(x, y, TileCodes.Parse(Overhead[y][x], Name));
            }
        }

        if (Heights is { Count: > 0 })
        {
            map.Plates.AddRange(Heights);
            LayHeights(map, Heights);
        }
        foreach (var b in Behaviours ?? new())
        {
            map.BehaviourPatches.Add(b);
            for (int y = b.Y; y < b.Y + b.Depth; y++)
                for (int x = b.X; x < b.X + b.Width; x++)
                {
                    if (!map.InBounds(x, y)) throw new InvalidDataException($"Map {Name}: the behaviour {b.Behaviour} at {x},{y} is outside the map.");
                    map.SetBehaviour(x, y, b.Behaviour);
                }
        }

        // The solid grid already includes furniture, so props are listed without marking tiles again
        foreach (var p in Props)
            map.Props.Add(new Prop { Type = p.Type, X = p.X, Y = p.Y, Width = p.Width, Depth = p.Depth, Model = p.Model ?? "" });

        foreach (var b in Buildings ?? new())
        {
            if (!map.InBounds(b.X, b.Y))
                throw new InvalidDataException($"Map {Name}: the {b.Kind} building at {b.X},{b.Y} is outside the map.");
            map.BuildingKinds[(b.X, b.Y)] = b.Kind;
        }

        foreach (var w in Warps)
            // (a room's way may be there for part of the story only, "until" and "from": the Ribbon Syndicate's lift, whose
            // door leads out onto the floor it stands at; plan 01 · M11, part c)
            map.Warps.Add(new Warp { SourceX = w.SourceX, SourceY = w.SourceY, TargetMap = w.TargetMap, TargetX = w.TargetX, TargetY = w.TargetY, TargetFacing = w.TargetFacing, Until = w.Until, From = w.From, CyclistsOnly = w.CyclistsOnly });

        foreach (var s in Signboards)
        {
            map.Signboards[(s.X, s.Y)] = s.Text;
            map.SignKeys[(s.X, s.Y)] = $"{s.X},{s.Y}";
            if (!string.IsNullOrEmpty(s.Script)) map.SignScripts[(s.X, s.Y)] = s.Script;
        }

        foreach (var t in Triggers ?? new())
            map.Triggers.Add(new StepTrigger { X = t.X, Y = t.Y, Width = t.Width, Depth = t.Depth, Script = t.Script, Variable = t.Variable, Value = t.Value ?? 0 });

        foreach (var h in HiddenItems ?? new())
        {
            if (ItemDatabase.Get(h.Item) == null) throw new InvalidDataException($"Map {Name}: the hidden item at {h.X},{h.Y} is '{h.Item}', which is no item.");
            if (h.Flag.Length == 0) throw new InvalidDataException($"Map {Name}: the hidden {h.Item} at {h.X},{h.Y} has no flag, so it would be found again and again.");
            map.HiddenItems[(h.X, h.Y)] = new HiddenItem(h.Item, h.Count ?? 1, h.Flag);
        }

        foreach (var t in TileScripts ?? new())
        {
            if (t.X < 0 || t.Y < 0 || t.X >= map.Width || t.Y >= map.Height)
                throw new InvalidDataException($"Map {Name}: the tile script at {t.X},{t.Y} is off the map.");
            if (t.Script.Length == 0) throw new InvalidDataException($"Map {Name}: the tile script at {t.X},{t.Y} names no script.");
            map.TileScripts[(t.X, t.Y)] = t.Script;
        }

        foreach (var n in Npcs)
            map.Add(BuildNpc(n, Name));

        foreach (var e in WildEncounters)
            map.WildEncounters.Add(new WildEncounterEntry { SpeciesName = e.SpeciesName, MinLevel = e.MinLevel, MaxLevel = e.MaxLevel, Weight = e.Weight, Count = e.Count });

        // A cave's rock stands up as a cave of the world's does (plan 38 · EX6)
        if (Setting == MapSetting.Cave) WorldMapBuilder.RaiseCaveRock(map);

        return map;
    }

    /// <summary>
    /// Lays a hand-made map's heights from its plates, as the world's chunks are laid (<c>PlaceHeight</c>): a tile
    /// stands on the plate under its middle; where two lie three quarters of a tile or more apart the lower is the
    /// ground and the upper a deck over it (the Oreburgh Gym's walkway over the way under it). A tile no plate covers
    /// (the original's faces between tiers, the walls) takes the highest ground met looking along the four ways, so a
    /// tier's edge is a face at the foot of the tier and the walls stand at the floor's height.
    /// </summary>
    public static void LayHeights(Map map, IReadOnlyList<HeightPlate> plates)
    {
        var laid = new bool[map.Width * map.Height];
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                float mx = x + 0.5f, mz = y + 0.5f;
                HeightPlate? ground = null, upper = null;
                foreach (var plate in plates)
                {
                    if (!plate.Contains(mx, mz)) continue;
                    float h = plate.HeightAt(mx, mz);
                    if (ground == null || h < ground.HeightAt(mx, mz)) ground = plate;
                    if (upper == null || h > upper.HeightAt(mx, mz)) upper = plate;
                }
                if (ground == null) continue;
                bool deck = upper!.HeightAt(mx, mz) - ground.HeightAt(mx, mz) >= 0.75f;
                var stand = deck ? ground : upper;
                map.SetHeight(x, y, stand.HeightAt(mx, mz), stand.SlopeX, stand.SlopeZ);
                if (deck) map.SetDeck(x, y, upper.HeightAt(mx, mz));
                laid[y * map.Width + x] = true;
            }

        // Each tile left takes the highest ground met looking straight along each of the four ways past tiles no
        // plate covers (a ledge's face is as high as the tier it falls from); what that leaves, the ground beside it
        var given = new List<(int X, int Y, float H)>();
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                if (laid[y * map.Width + x]) continue;
                float? highest = null;
                foreach (var (dx, dy) in new[] { (0, -1), (0, 1), (-1, 0), (1, 0) })
                {
                    int nx = x + dx, ny = y + dy;
                    while (map.InBounds(nx, ny) && !laid[ny * map.Width + nx]) (nx, ny) = (nx + dx, ny + dy);
                    if (!map.InBounds(nx, ny)) continue;
                    // Stairs are met at their near edge
                    float h = map.HeightAt(nx, ny, 0.5f - dx * 0.5f, 0.5f - dy * 0.5f);
                    if (highest == null || h > highest) highest = h;
                }
                if (highest is { } h0) given.Add((x, y, h0));
            }
        foreach (var (x, y, h) in given)
        {
            map.SetHeight(x, y, h);
            laid[y * map.Width + x] = true;
        }
        for (bool more = true; more;)
        {
            more = false;
            for (int y = 0; y < map.Height; y++)
                for (int x = 0; x < map.Width; x++)
                {
                    if (laid[y * map.Width + x]) continue;
                    foreach (var (dx, dy) in new[] { (0, -1), (0, 1), (-1, 0), (1, 0) })
                        if (map.InBounds(x + dx, y + dy) && laid[(y + dy) * map.Width + x + dx])
                        {
                            map.SetHeight(x, y, map.HeightAt(x + dx, y + dy));
                            laid[y * map.Width + x] = more = true;
                            break;
                        }
                }
        }
    }

    /// <summary>A fresh person from their record: a trainer's Pokémon are rolled anew each time.</summary>
    internal static NPC BuildNpc(NpcRecord n, string mapName)
    {
        var npc = new NPC
        {
            Name = n.Name,
            NpcType = n.NpcType,
            GridX = n.X,
            GridY = n.Y,
            Facing = n.Facing,
            DialogLines = n.Dialog != null ? new List<string>(n.Dialog) : new(),
            IsStarterBriefcase = n.IsStarterBriefcase ?? false,
            IsHealingNurse = n.IsHealingNurse ?? false,
            IsPokeMartClerk = n.IsPokeMartClerk ?? false,
            IsPCTerminal = n.IsPCTerminal ?? false,
            IsTransportAttendant = n.IsTransportAttendant ?? false,
            Mart = n.Mart,
            Key = n.Id,
            LinesPlace = mapName,
            LinesKey = n.Id ?? $"{n.X},{n.Y}",
            Script = n.Script,
            HiddenBy = n.HiddenBy,
            ShownBy = n.ShownBy,
            Item = n.Item,
            ItemCount = n.Count ?? 1,
            Species = n.Species,
            BerryPatch = n.Patch,
            Level = n.Level,
            Stance = n.Stance
        };
        if (n.Id != null) npc.Id = n.Id;
        if (n.Movement != null) npc.Movement = PersonMovement.Parse(n.Movement, n.RangeX ?? 0, n.RangeZ ?? 0, n.X, n.Y, n.Facing);
        if (npc.IsItemBall || npc.Item != null)
        {
            if (!npc.IsItemBall) throw new InvalidDataException($"Map {mapName}: {n.Name} holds an item and is no item ball (npcType \"{NPC.ItemBallType}\").");
            // A ball with a script of its own holds no item (plan 47 · WD7a: a garment, which the script gives)
            if (npc.Item != null || string.IsNullOrEmpty(npc.Script))
                if (npc.Item == null || ItemDatabase.Get(npc.Item) == null) throw new InvalidDataException($"Map {mapName}: the item ball at {n.X},{n.Y} holds '{npc.Item}', which is no item.");
            if (string.IsNullOrEmpty(npc.HiddenBy)) throw new InvalidDataException($"Map {mapName}: the {npc.Item} at {n.X},{n.Y} has no hiddenBy flag, so it would come back.");
        }

        if (npc.IsPokemon || npc.Species != null)
        {
            if (!npc.IsPokemon) throw new InvalidDataException($"Map {mapName}: {n.Name} names a species and is no Pokémon (npcType \"{NPC.PokemonType}\").");
            if (npc.Species == null || (PokemonDatabase.Get(npc.Species) == null && PokemonDatabase.SpeciesOfForm(npc.Species) == null))
                throw new InvalidDataException($"Map {mapName}: the Pokémon at {n.X},{n.Y} is '{npc.Species}', which is no species or form.");
        }

        if (npc.IsBerrySoil || n.Patch != null)
        {
            if (!npc.IsBerrySoil) throw new InvalidDataException($"Map {mapName}: {n.Name} names a berry patch and is no soil (npcType \"{NPC.BerrySoilType}\").");
            if (n.Patch is not { } patch || patch < 0 || patch >= BerryPatches.Count)
                throw new InvalidDataException($"Map {mapName}: the soil at {n.X},{n.Y} is patch '{n.Patch}', which the save has no place for.");
        }

        if (n.Trainer is { } t)
        {
            var party = new Party();
            foreach (var member in t.Party)
            {
                var species = PokemonDatabase.Get(member.Species)
                    ?? throw new InvalidDataException($"Map {mapName}: trainer {t.Id} has unknown species '{member.Species}'.");
                var pokemon = new Pokemon(species, member.Level);
                if (member.Moves is { Count: > 0 } chosen)
                {
                    pokemon.Moves.Clear();
                    foreach (string name in chosen)
                        pokemon.Moves.Add(new Move(MoveDatabase.Get(name)
                            ?? throw new InvalidDataException($"Map {mapName}: trainer {t.Id}'s {member.Species} has the unknown move '{name}'.")));
                }
                party.Add(pokemon);
            }

            npc.IsTrainer = true;
            npc.TrainerData = new Trainer
            {
                Id = t.Id,
                Name = t.Name,
                TrainerClass = t.TrainerClass,
                Party = party,
                PrizeMoney = t.PrizeMoney,
                DialogueBefore = t.DialogueBefore,
                DialogueAfter = t.DialogueAfter,
                SightRange = t.SightRange,
                DoubleBattle = t.DoubleBattle ?? false,
                Format = t.Format
            };
            // A trainer of Platinum's data (the gym's, the school's) takes its team, mind and items from it, as the
            // world's people do: a room needs to write only the id and the lines
            if (TrainerDatabase.Get(t.Id) is { } record)
            {
                npc.TrainerData.FromPlatinum = t.Party.Count == 0;
                TrainerDatabase.Fill(npc.TrainerData, record);
            }
        }

        return npc;
    }

    private void CheckRows(List<string> rows, string layer)
    {
        if (rows.Count != Height)
            throw new InvalidDataException($"Map {Name}: {layer} has {rows.Count} rows, expected {Height}.");
        for (int y = 0; y < rows.Count; y++)
        {
            if (rows[y].Length != Width)
                throw new InvalidDataException($"Map {Name}: {layer} row {y} has {rows[y].Length} tiles, expected {Width}.");
        }
    }

    /// <summary>Captures a map as it stands, for writing back to a file.</summary>
    public static MapFile FromMap(Map map)
    {
        var file = new MapFile
        {
            Name = map.Name,
            DisplayName = map.DisplayName,
            BgmTrack = map.BgmTrack,
            Interior = map.Interior,
            Trees = map.Trees,
            Architecture = map.Architecture == TownArchitecture.Timber ? null : map.Architecture,
            BattleArena = map.Arena,
            ArenaType = map.ArenaType,
            Hall = map.Hall,
            EvolutionSites = map.EvolutionSites.Count > 0 ? map.EvolutionSites.ToList() : null,
            Puzzle = map.Puzzle?.Name,
            Weather = map.Weather == FieldWeather.Clear ? null : map.Weather,
            EncounterRate = map.EncounterRate == new Map(1, 1).EncounterRate ? null : map.EncounterRate,
            Bike = map.BikeAllowed ? true : null,
            NoBoxLink = map.NoBoxLink ? true : null,
            Setting = map.Setting == MapSetting.Outdoors ? null : map.Setting,
            WildVisible = map.WildVisible ? true : null,
            Width = map.Width,
            Height = map.Height
        };

        bool anyOverhead = false;
        var overhead = new List<string>();
        for (int y = 0; y < map.Height; y++)
        {
            var ground = new StringBuilder(map.Width);
            var solid = new StringBuilder(map.Width);
            var over = new StringBuilder(map.Width);
            for (int x = 0; x < map.Width; x++)
            {
                ground.Append(TileCodes.CodeOf(map.GetGroundTile(x, y)));
                solid.Append(map.IsSolid(x, y) ? '#' : '.');
                var top = map.GetOverheadTile(x, y);
                anyOverhead |= top.HasValue;
                over.Append(top.HasValue ? TileCodes.CodeOf(top.Value) : TileCodes.None);
            }
            file.Ground.Add(ground.ToString());
            file.Solid.Add(solid.ToString());
            overhead.Add(over.ToString());
        }
        if (anyOverhead) file.Overhead = overhead;

        if (map.Plates.Count > 0) file.Heights = map.Plates.ToList();
        if (map.BehaviourPatches.Count > 0) file.Behaviours = map.BehaviourPatches.ToList();

        file.Props = map.Props.Select(p => new PropRecord { Type = p.Type, X = p.X, Y = p.Y, Width = p.Width, Depth = p.Depth, Model = p.Model.Length > 0 ? p.Model : null }).ToList();
        if (map.BuildingKinds.Count > 0)
            file.Buildings = map.BuildingKinds.Select(kv => new BuildingRecord { X = kv.Key.X, Y = kv.Key.Y, Kind = kv.Value }).ToList();
        file.Warps = map.Warps.ToList();
        file.Signboards = map.Signboards.Select(kv => new SignRecord { X = kv.Key.X, Y = kv.Key.Y, Text = kv.Value, Script = map.SignScripts.GetValueOrDefault(kv.Key) }).ToList();
        // Everyone the map has, whether or not the story has them on it just now
        file.Npcs = map.Everyone.OrderBy(n => n.Order < 0 ? int.MaxValue : n.Order).Select(ToRecord).ToList();
        if (map.Triggers.Count > 0)
            file.Triggers = map.Triggers.Select(t => new TriggerRecord
            {
                X = t.X, Y = t.Y, Width = t.Width, Depth = t.Depth, Script = t.Script,
                Variable = t.Variable, Value = t.Variable != null ? t.Value : null
            }).ToList();
        if (map.HiddenItems.Count > 0)
            file.HiddenItems = map.HiddenItems.Select(kv => new HiddenItemRecord
            {
                X = kv.Key.X, Y = kv.Key.Y, Item = kv.Value.Item, Count = kv.Value.Count > 1 ? kv.Value.Count : null, Flag = kv.Value.Flag
            }).ToList();
        if (map.TileScripts.Count > 0)
            file.TileScripts = map.TileScripts.OrderBy(kv => kv.Key.Y).ThenBy(kv => kv.Key.X)
                .Select(kv => new TileScriptRecord { X = kv.Key.X, Y = kv.Key.Y, Script = kv.Value }).ToList();
        file.WildEncounters = map.WildEncounters.ToList();
        return file;
    }

    private static NpcRecord ToRecord(NPC npc) => new()
    {
        Id = Guid.TryParse(npc.Id, out _) ? null : npc.Id,
        Name = npc.Name,
        NpcType = npc.NpcType,
        X = npc.GridX,
        Y = npc.GridY,
        Facing = npc.Facing,
        Dialog = npc.DialogLines.Count > 0 ? npc.DialogLines.ToList() : null,
        IsStarterBriefcase = npc.IsStarterBriefcase ? true : null,
        IsHealingNurse = npc.IsHealingNurse ? true : null,
        IsPokeMartClerk = npc.IsPokeMartClerk ? true : null,
        IsPCTerminal = npc.IsPCTerminal ? true : null,
        IsTransportAttendant = npc.IsTransportAttendant ? true : null,
        Mart = npc.Mart,
        Script = npc.Script,
        HiddenBy = npc.HiddenBy,
        ShownBy = npc.ShownBy,
        Item = npc.Item,
        Count = npc.Item != null && npc.ItemCount > 1 ? npc.ItemCount : null,
        Species = npc.Species,
        Patch = npc.BerryPatch,
        Movement = npc.Movement?.Source is { Length: > 0 } moves ? moves : null,
        RangeX = npc.Movement is { RangeX: > 0 } mx ? mx.RangeX : null,
        RangeZ = npc.Movement is { RangeZ: > 0 } mz ? mz.RangeZ : null,
        Level = npc.Level,
        Stance = npc.Stance,
        Trainer = npc.IsTrainer && npc.TrainerData is { } t ? new TrainerRecord
        {
            Id = t.Id,
            Name = t.Name,
            TrainerClass = t.TrainerClass,
            Party = t.FromPlatinum ? new() : t.Party.Members.Select(p => new PartyMember { Species = p.Species.Name, Level = p.Level, Moves = ChosenMoves(p) }).ToList(),
            PrizeMoney = t.FromPlatinum ? new TrainerRecord().PrizeMoney : t.PrizeMoney,
            DialogueBefore = t.DialogueBefore,
            DialogueAfter = t.DialogueAfter,
            SightRange = t.SightRange,
            DoubleBattle = t.DoubleBattle ? true : null,
            Format = t.Format
        } : null
    };

    /// <summary>A trainer's Pokémon's moves, where they are not simply what its level taught it.</summary>
    private static List<string>? ChosenMoves(Pokemon pokemon)
    {
        var known = pokemon.Moves.Select(m => m.Name).ToList();
        var taught = new Pokemon(pokemon.Species, pokemon.Level).Moves.Select(m => m.Name);
        return known.SequenceEqual(taught) ? null : known;
    }
}

/// <summary>The one-character codes for tiles in map files.</summary>
public static class TileCodes
{
    public const char None = '-';

    private static readonly (TileType Type, char Code)[] Table =
    {
        (TileType.Grass, '.'),
        (TileType.FlowerGrass, '*'),
        (TileType.TallGrass, 'w'),
        (TileType.Path, ':'),
        (TileType.Water, '~'),
        (TileType.LedgeDown, 'v'),
        (TileType.Tree, 'T'),
        (TileType.TreeTrunk, 't'),
        (TileType.RoofRed, 'r'),
        (TileType.RoofBlue, 'b'),
        (TileType.RoofGreen, 'g'),
        (TileType.Wall, '#'),
        (TileType.Door, 'D'),
        (TileType.Floor, '_'),
        (TileType.Signpost, 'S'),
        (TileType.PC, 'P'),
        (TileType.Sand, ','),
        (TileType.Dirt, ';'),
        (TileType.Snow, '^'),
        (TileType.CaveFloor, 'c'),
        (TileType.LedgeLeft, '<'),
        (TileType.LedgeRight, '>'),
        (TileType.Rock, 'R'),
        (TileType.Ice, 'i'),
        (TileType.Planks, '='),
        (TileType.Stairs, 's'),
        (TileType.Marsh, 'm'),
        (TileType.Paving, '+'),
        (TileType.Walkway, 'H'),
        (TileType.CaveWall, 'X'),
        (TileType.CaveMouth, 'M'),
        (TileType.ForestMouth, 'E'),
        (TileType.Puddle, 'p'),
        (TileType.Void, 'V'),
        (TileType.DistortionGround, 'd'),
        (TileType.DistortionSlab, 'Q'),
        (TileType.Kelp, 'k')
    };

    public static char CodeOf(TileType type)
    {
        foreach (var (t, c) in Table)
            if (t == type) return c;
        throw new ArgumentOutOfRangeException(nameof(type), type, "Tile type has no map file code.");
    }

    public static TileType Parse(char code, string mapName)
    {
        foreach (var (t, c) in Table)
            if (c == code) return t;
        throw new InvalidDataException($"Map {mapName}: unknown tile code '{code}'.");
    }

    public static IEnumerable<TileType> AllTypes => Table.Select(e => e.Type);
}
