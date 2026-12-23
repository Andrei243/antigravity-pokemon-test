using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Overworld;

public class NPC
{
    public string Id { get; set; } = Guid.NewGuid().ToString();
    public string Name { get; set; } = "Townsperson";
    public string NpcType { get; set; } = "Trainer"; // "Rowan", "Rival", "Nurse", "Clerk", "Youngster", "Lass", "StarterBriefcase"
    private int gridX, gridY;

    // The lists of people that keep them by where they stand (PeopleList): told whenever their tile changes. One for
    // nearly everyone; an array only for someone who is on more than one map's list at once
    private PeopleList? watcher;
    private PeopleList[]? watchers;

    /// <summary>The tile they stand on. Whoever keeps people by their place (a map's <see cref="PeopleList"/>) hears of every change.</summary>
    public int GridX
    {
        get => gridX;
        set
        {
            if (gridX == value) return;
            int from = gridX;
            gridX = value;
            watcher?.Moved(this, from, gridY);
            if (watchers != null) foreach (var list in watchers) list.Moved(this, from, gridY);
        }
    }

    internal void Watch(PeopleList list)
    {
        if (watcher == null) watcher = list;
        else if (watcher != list && (watchers == null || Array.IndexOf(watchers, list) < 0))
        {
            var more = new PeopleList[(watchers?.Length ?? 0) + 1];
            watchers?.CopyTo(more, 0);
            more[^1] = list;
            watchers = more;
        }
    }

    internal void Unwatch(PeopleList list)
    {
        if (watcher == list)
        {
            watcher = watchers is { Length: > 0 } ? watchers[0] : null;
            if (watchers != null) watchers = watchers.Length > 1 ? watchers[1..] : null;
        }
        else if (watchers != null && Array.IndexOf(watchers, list) is var at and >= 0)
        {
            var fewer = new PeopleList[watchers.Length - 1];
            Array.Copy(watchers, 0, fewer, 0, at);
            Array.Copy(watchers, at + 1, fewer, at, fewer.Length - at);
            watchers = fewer.Length > 0 ? fewer : null;
        }
    }

    /// <summary>
    /// The height they stand at where it isn't the ground's: on a bridge's deck, over ground others walk (plan 01 ·
    /// M6). Null on the ground. Only someone at about that height runs into them or speaks to them.
    /// </summary>
    public float? Level { get; set; }

    /// <summary>How far over the floor a thing laid on furniture is drawn (plan 19 · K3: Oak's three Poké Balls on his table); nought on the floor.</summary>
    public float RaisedBy { get; set; }

    /// <summary>
    /// How many rows of their sprite are under the surface of what they stand in: a swimmer in the Resort Area's pool
    /// stands on its floor, in water to the chest (plan 01 · M10). Nought for anyone on dry ground.
    /// </summary>
    public int Wading { get; set; }

    /// <summary>
    /// How high they are off the ground in a hop, 0..1 of its height: a follower hopping a ledge after the player
    /// (plan 10 · F3). Nought on the ground.
    /// </summary>
    public float Hop { get; set; }

    public int GridY
    {
        get => gridY;
        set
        {
            if (gridY == value) return;
            int from = gridY;
            gridY = value;
            watcher?.Moved(this, gridX, from);
            if (watchers != null) foreach (var list in watchers) list.Moved(this, gridX, from);
        }
    }
    public Direction Facing { get; set; } = Direction.Down;
    public List<string> DialogLines { get; set; } = new();

    // Trainer specific
    public bool IsTrainer { get; set; } = false;
    public Trainer? TrainerData { get; set; }
    public bool HasSpottedPlayer { get; set; } = false;
    public float ExclamationTimer { get; set; } = 0f;

    /// <summary>
    /// A trainer who watches every way at once and not only the way they face (the original's
    /// <c>TRAINER_TYPE_VIEW_ALL_DIRECTIONS</c>: the ninja boys hidden in the grass), from the area file's
    /// <c>trainer</c>: <see cref="TrainerApproach.CanSee"/> looks north, south, west and east for them, and they turn
    /// to whoever they saw as they come up.
    /// </summary>
    public bool WatchesAllWays { get; set; }

    /// <summary>How they move about when nobody sends them anywhere (plan 02 · S6); null for someone who stands still.</summary>
    public PersonMovement? Movement { get; set; }

    /// <summary>What shows in the bubble over this person's head, for how much longer, and for how long it has.</summary>
    public EmoteBubble Bubble { get; private set; }
    public float BubbleTimer { get; private set; }
    public float BubbleAge { get; private set; }

    public void ShowBubble(EmoteBubble bubble, float seconds = 0.9f)
    {
        Bubble = bubble;
        BubbleTimer = seconds;
        BubbleAge = 0f;
    }

    /// <summary>Runs the bubble's clock.</summary>
    public void TickBubble(float dt)
    {
        if (BubbleTimer <= 0f) return;
        BubbleTimer -= dt;
        BubbleAge += dt;
    }
    /// <summary>The gesture a script has them play (plan 11 · C11), null when none is under way.</summary>
    public Gesture? Gesture { get; private set; }

    /// <summary>Seconds since the gesture began, over every round of it.</summary>
    public float GestureAge => gestureAge;

    /// <summary>How many times in a row the gesture plays.</summary>
    public int GestureTimes { get; private set; }

    /// <summary>The face a script has them hold (plan 11 · C11) until it changes or the place is come to again.</summary>
    public Mood Mood { get; set; }

    private float gestureAge;

    /// <summary>Plays a gesture <paramref name="times"/> times in a row, from its start.</summary>
    public void Act(Gesture gesture, int times = 1)
    {
        Gesture = gesture;
        GestureTimes = Math.Max(1, times);
        gestureAge = 0f;
    }

    /// <summary>Runs the gesture's clock, as <see cref="TickBubble"/> runs the bubble's.</summary>
    public void TickGesture(float dt) => Gesture = Acting.Tick(Gesture, ref gestureAge, GestureTimes, dt);

    /// <summary>Ends any gesture and lets the face go: the place has been come to again.</summary>
    public void StopActing()
    {
        Gesture = null;
        gestureAge = 0f;
        Mood = Mood.Neutral;
    }

    /// <summary>
    /// The stance their file gives them (plan 11 · C7; an overlay's or a room's <c>stance</c>), null where the
    /// furniture under them decides (<see cref="Map.StanceOf"/>).
    /// </summary>
    public Stance? Stance { get; set; }

    /// <summary>The stance a script's <c>pose</c> set them in (plan 11 · C7), until the place is come to again; it wins over every other.</summary>
    public Stance? Posed { get; set; }

    // The seat under them as last looked up, and where (Map.SeatUnder): looked for again only once they have moved
    internal (int X, int Y, Prop? Seat)? SeatLookup;

    public bool HasBattled { get; set; } = false;

    /// <summary>
    /// A trainer the Vs. Seeker found wanting a rematch (plan 06 · R12): spins where they stand until spoken to, a
    /// hundred steps go by or the player goes somewhere else. Never saved, as in the original.
    /// </summary>
    public bool ReadyForRematch { get; set; }

    // Walking (a trainer stepping up to the player): the grid position is where the current step ends
    public float StepOffsetX { get; set; }
    public float StepOffsetY { get; set; }
    public float WalkCycle { get; set; }
    public float WalkBlend { get; set; }

    /// <summary>Where the character is drawn, in tiles (differs from the grid position mid-step).</summary>
    public float DrawX => GridX + StepOffsetX;
    public float DrawY => GridY + StepOffsetY;

    private (int X, int Y, Direction Facing)? post;

    // Special Interactions
    public bool IsStarterBriefcase { get; set; } = false;
    public bool IsHealingNurse { get; set; } = false;

    /// <summary>Whether they have a nurse's look: of those who heal, the ones spoken to from before them (Mom and the like are sat beside).</summary>
    public bool IsNurse => string.Equals(NpcType, "Nurse", System.StringComparison.OrdinalIgnoreCase);
    public bool IsPokeMartClerk { get; set; } = false;
    public bool IsPCTerminal { get; set; } = false;

    /// <summary>Takes the player to the next region (a ferry sailor, say) once this region's story is finished.</summary>
    public bool IsTransportAttendant { get; set; } = false;

    /// <summary>
    /// For a Poké Mart's clerk: the counter they keep, by the original's specialty id (<c>jubilife</c>,
    /// <c>eterna_house</c>; <see cref="Data.MartDatabase"/>); null keeps the common counter, whose stock grows with
    /// the badges (plan 06 · R11).
    /// </summary>
    public string? Mart { get; set; }

    // ---- Items on the ground (plan 02)

    /// <summary>The <see cref="NpcType"/> of an item lying on the ground in its ball: it is drawn as the ball, and picked up by speaking to it.</summary>
    public const string ItemBallType = "ItemBall";

    /// <summary>For an item ball: the item in it, by name, and how many.</summary>
    public string? Item { get; set; }
    public int ItemCount { get; set; } = 1;

    public bool IsItemBall => NpcType == ItemBallType;

    // ---- Pokémon standing in the field (plan 10 · F1)

    /// <summary>
    /// The <see cref="NpcType"/> of a Pokémon that is an object of the map, as the original's are (the mine's Machop, the
    /// Windworks' Drifloon): drawn as its species' field sprite (<see cref="Graphics.FieldSprites"/>), in the way like a
    /// person, and spoken to through its own script or the common <c>Pokemon</c> (its cry, then its lines).
    /// </summary>
    public const string PokemonType = "Pokemon";

    /// <summary>For a Pokémon of the map: its species, or a form by the name <see cref="Models.Pokemon.ModelName"/> gives it.</summary>
    public string? Species { get; set; }

    /// <summary>
    /// For a Pokémon of the map: the size its field sprite is drawn at against its species' (plan 10 · F10): 1 for nearly
    /// everyone, <see cref="Alphas.Scale"/> for an alpha (<see cref="Follower.Dress"/> takes it from the Pokémon).
    /// </summary>
    public float Scale { get; set; } = 1f;

    /// <summary>
    /// For a Pokémon of the team out of its ball: its heart is locked (plan 44 · SD2), so its field sprite is drawn in the
    /// lock's grey (style guide, "A locked heart"). <see cref="Follower.Dress"/> sets it and the game keeps it as the lock opens.
    /// </summary>
    public bool Locked { get; set; }

    public bool IsPokemon => NpcType == PokemonType;

    // ---- Obstacles a field move clears (plan 02 · S2)

    /// <summary>
    /// The <see cref="NpcType"/>s of the three obstacles, which are objects of the map as the original's are: a small
    /// tree for Cut, a cracked rock for Rock Smash, a boulder for Strength. Each is drawn as its card, stands in the
    /// way like a person, and runs its common script when the player faces it and presses the button.
    /// </summary>
    public const string CutTreeType = "CutTree", CrackedRockType = "CrackedRock", BoulderType = "StrengthBoulder";

    /// <summary>Which obstacle this is; null for anyone else.</summary>
    public PropType? Obstacle => NpcType switch
    {
        CutTreeType => PropType.CutTree,
        CrackedRockType => PropType.CrackedRock,
        BoulderType => PropType.StrengthBoulder,
        _ => null
    };

    public bool IsObstacle => Obstacle != null;

    // ---- Things of a Gym's puzzle (plan 01 · M9)

    /// <summary>The <see cref="NpcType"/>s of the things of the Gyms' puzzles: in the way like a person, drawn as a card.</summary>
    public const string PunchingBagType = "PunchingBag", TireStackType = "TireStack", BollardType = "Bollard", SnowballType = "Snowball";

    /// <summary>
    /// A door of a room of the League (plan 01 · M9, part 2d; the original's <c>OBJ_EVENT_GFX_ELITE_FOUR_ROOM_DOOR</c>):
    /// a thing of the map that stands in a doorway while its flag lets it, shutting the way in behind the challenger
    /// and the way on until the room's master is beaten. Drawn with the room's pieces (<c>GymPieces</c>), in its wall.
    /// </summary>
    public const string LeagueDoorType = "LeagueDoor";

    /// <summary>
    /// A leaf of one of Team Galactic's locked doors (plan 02 · S11, part b; the original's
    /// <c>OBJ_EVENT_GFX_GALACTIC_HQ_DOOR</c>): a thing of the map that stands across a gap in a wall while its flag
    /// lets it, in the way like a person and read like one (its script asks for the key). Drawn as a card, a shutter as
    /// high as a room's inner walls are cut (style guide, "Rooms").
    /// </summary>
    public const string GalacticDoorType = "GalacticDoor";

    /// <summary>
    /// A heap of broken stone the story left where something stood (plan 02 · S12; the original's
    /// <c>OBJ_EVENT_GFX_CAVE_PAINTING_SHARDS</c>, either side of the hole in Mt. Coronet's cave painting): a thing of
    /// the map, in the way like a person and read like one, which no field move clears. Drawn as a card.
    /// </summary>
    public const string RubbleType = "Rubble";

    /// <summary>
    /// The cave painting of Mt. Coronet (plan 02 · S12; the original's <c>OBJ_EVENT_GFX_CAVE_PAINTING</c>): a thing of
    /// the map that stands in the niche before a way on while its flag lets it, in the way like a person and read
    /// like one. Drawn as a card tall enough to cover the dark of the way behind it.
    /// </summary>
    public const string CavePaintingType = "CavePainting";

    /// <summary>
    /// The carved wall of a Ruins of Alph chamber (plan 20 · J5's last leftover; HeartGold's object on the way through
    /// the back wall): a thing of the map like the cave painting, in the way and read, gone by its own flag once the
    /// wall's secret is brought.
    /// </summary>
    public const string UnownWallType = "UnownWall";

    /// <summary>
    /// The Magma Stone of Stark Mountain (plan 02 · S15, part b; the original stands it as a boulder nobody pushes,
    /// <c>LOCALID_MAGMA_STONE</c>): a thing of the map on its place at the head of the mountain's last room while its
    /// flag lets it, in the way like a person, which no field move clears. Drawn as a card.
    /// </summary>
    public const string MagmaStoneType = "MagmaStone";

    /// <summary>
    /// A cracked rock that is no rock (plan 02 · S15, part b; the original's <c>LOCALID_ROCK_SMASH_LOOKER</c>, the
    /// disguise Looker keeps watch in at Stark Mountain): a thing of the map drawn as the cracked rock's own card, in
    /// the way like a person, which Rock Smash does not break.
    /// </summary>
    public const string FalseRockType = "FalseRock";

    /// <summary>
    /// A boulder that has fallen through a hole of the Ice Path (plan 20 · J11, part c; HeartGold's
    /// <c>d39r0103_rock</c>s, whose script is a line of their own and never Strength's): a thing of the map drawn as the
    /// boulder's own card, in the way like a person, which Strength does not push. It stands on the ice below as a
    /// stop for whoever slides.
    /// </summary>
    public const string FallenBoulderType = "FallenBoulder";

    /// <summary>
    /// A lock of the Vermilion City Gym (plan 19 · K4, part b; FireRed draws its beams into the tiles and changes them
    /// with <c>setmetatile</c>): a thing of the map on a tile of the gap it shuts, which the world builder opens under
    /// it, in the way like a person and read like one until its flag takes it away. Drawn as a card.
    /// </summary>
    public const string ElectricGateType = "ElectricGate";

    /// <summary>
    /// Things FireRed lays out to be taken with a look of their own (plan 19 · K4, part b): Mt. Moon's two fossils, the
    /// museum's Old Amber, the Pokédexes on Professor Oak's desk and the Town Map on the rival's sister's table. In the
    /// way like an item's ball and read like one (their scripts give them); drawn as cards of their own.
    /// </summary>
    public const string DomeFossilType = "DomeFossil", HelixFossilType = "HelixFossil", OldAmberType = "OldAmber",
        PokedexType = "Pokedex", TownMapType = "TownMap";

    /// <summary>
    /// Something in the way that nobody sees (plan 21 · H6: Emerald's Kecleon, whose movement is <c>invisible</c>): a
    /// thing of the map on its tile, in the way like a person and spoken to like one, drawn as nothing at all and
    /// casting no shadow. The scene that shows what it is lights its tile (<c>effect sparkles</c>), cries and battles
    /// it, and then hides it by its flag (<c>common.HoennKecleonFound</c>).
    /// </summary>
    public const string UnseenType = "Unseen";

    /// <summary>Whether this is something in the way that nobody sees (<see cref="UnseenType"/>).</summary>
    public bool IsUnseen => NpcType == UnseenType;

    /// <summary>
    /// A block of ice of the Mahogany Gym (plan 20 · J11; HeartGold's <c>ice</c> objects): a thing of the map, in the
    /// way like a person, which the player pushes by walking or sliding into it: it slides on over the ice until
    /// something stops it (<see cref="FieldMovement.IceBlockRun"/>). Its tile is kept, and it is put back there when
    /// the player next comes in (<see cref="Map.ResetObstacles"/>). Drawn as a card.
    /// </summary>
    public const string IceBlockType = "IceBlock";

    /// <summary>A block of ice the player pushes (<see cref="IceBlockType"/>).</summary>
    public bool IsIceBlock => NpcType == IceBlockType;

    /// <summary>
    /// The waterfall Chuck trains under in the Cianwood Gym (plan 20, part r; style guide, "Chuck's waterfall"): a thing
    /// of the map on its pool, hidden by the flag the winch sets (<c>FLAG_MAP_LOCAL_CIANWOOD_GYM_FALLS_STOPPED</c>), so
    /// it runs again the next time the player comes in. Drawn by <see cref="Graphics.GymPieces"/>, its frames falling.
    /// </summary>
    public const string GymWaterfallType = "GymWaterfall";

    /// <summary>Whether this is a Gym's waterfall (<see cref="GymWaterfallType"/>).</summary>
    public bool IsGymWaterfall => NpcType == GymWaterfallType;

    /// <summary>
    /// A pile of cardboard crates the Department Store's Machoke shift about its basement (plan 20, part r; HeartGold's
    /// <c>babyboy1_5</c> object and the three <c>stop</c> objects that fill out its square): a thing of the map on each
    /// tile of the square, in the way like a person. The basement's arrival lays the squares out by the day of the week.
    /// Drawn as a card.
    /// </summary>
    public const string CrateType = "Crate";

    /// <summary>
    /// A statue of a Gym's puzzle (plan 21 · H8; Emerald's <c>OBJ_EVENT_GFX_TRICK_HOUSE_STATUE</c> in the Mossdeep Gym):
    /// a thing of the map, in the way like a person, which a floor switch moves round its loop of arrows as it moves
    /// the trainers (<see cref="MossdeepTiles"/>). Drawn as a card.
    /// </summary>
    public const string GymStatueType = "GymStatue";

    /// <summary>
    /// Rotom's five appliances on Silph Co.'s research floor (plan 20 · J15, part n; HeartGold's <c>rotomf</c>,
    /// <c>rotomw</c>, <c>rotomi</c>, <c>rotoms</c> and <c>rotomg</c> objects): things of the map, in the way like a person
    /// and spoken to like one (their scripts send a Rotom of the team in: <c>team rotom</c>). Drawn as cards.
    /// </summary>
    public const string MicrowaveType = "Microwave", WashingMachineType = "WashingMachine", RefrigeratorType = "Refrigerator",
        ElectricFanType = "ElectricFan", LawnmowerType = "Lawnmower";

    /// <summary>
    /// The mouth of a Hidden Grotto (plan 22 · U11): a thing of the map in a notch of a tree wall, in the way like a person and
    /// spoken to like one (<c>common.GrottoMouth</c> asks whether to go in). Drawn as a card.
    /// </summary>
    public const string GrottoHollowType = "GrottoHollow";

    /// <summary>
    /// Birth Island's triangle (plan 21 · H12, part p; Emerald's <c>OBJ_EVENT_GFX_DEOXYS_TRIANGLE</c>): a thing of the map,
    /// in the way like a person and spoken to like one (its script moves it about the island). Drawn as a card of our own.
    /// </summary>
    public const string DeoxysTriangleType = "DeoxysTriangle";

    /// <summary>
    /// A Zygarde Cell or Core (plan 23, the rest of the islands; Sun and Moon's): a thing of the map, in the way like a person
    /// and spoken to like one (<c>common.ZygardeCell</c> gathers it into the Zygarde Cube). Drawn as a card of our own.
    /// </summary>
    public const string ZygardeCellType = "ZygardeCell";

    /// <summary>
    /// A giant olive of Katy's olive roll in Cortondo's gym (plan 34 · PD3's second session): a thing of the map in a gap of
    /// the course, in the way like a person and spoken to like one (its script rolls it on into the goal). Drawn as a card.
    /// </summary>
    public const string GiantOliveType = "GiantOlive";

    /// <summary>
    /// The Sevii Islands' fast ferry at its harbour, and Celio's network machine in One Island's Pokémon Center (plan 19's
    /// last notes; FireRed's <c>OBJ_EVENT_GFX_SEAGALLOP</c>, and the machine FireRed draws into its tiles): things of the
    /// map, in the way like a person, saying nothing (the ferry's sailor and the machine's sign events speak). Drawn as
    /// cards of our own (<c>SeviiArt</c>).
    /// </summary>
    public const string SeagallopType = "Seagallop", NetworkMachineType = "NetworkMachine";

    /// <summary>
    /// What the pasture's jobs done out of sight show (plan 35 · BN6): the nursery's basket of Eggs by the shed and the cart
    /// before the cave's mouth, things of the map stood there while someone is away on that job, in the way like a person and
    /// spoken to like one (<c>common.PastureNursery</c>, <c>PastureCart</c>). Drawn as cards (<c>PastureArt</c>).
    /// </summary>
    public const string NurseryBasketType = "NurseryBasket", CaveCartType = "CaveCart";

    /// <summary>
    /// The festivals' things (plan 40 · GE9; style guide, "Life", "Festivals"): things of the map an overlay stands in a
    /// festival's town, shown by <c>FLAG_FESTIVAL_&lt;ID&gt;</c>, in the way like a person and saying nothing. Drawn as cards of
    /// our own (<c>FestivalArt</c>). <see cref="FestivalType"/> is what every one of their names begins with.
    /// </summary>
    public const string FestivalType = "Festival";
    public const string FestivalLanternsType = "FestivalLanterns", FestivalMoonLanternType = "FestivalMoonLantern",
        FestivalPineType = "FestivalPine", FestivalArchType = "FestivalArch", FestivalStallType = "FestivalStall",
        FestivalBellsType = "FestivalBells", FestivalBuntingType = "FestivalBunting", HolidayTreeType = "FestivalHolidayTree",
        EggBasketType = "FestivalEggBasket", NewYearBannerType = "FestivalNewYearBanner", ValentineHeartType = "FestivalValentineHeart",
        FestivalMusicStandType = "FestivalMusicStand", FestivalLeiArchType = "FestivalLeiArch", FestivalHayBalesType = "FestivalHayBales",
        FestivalSheavesType = "FestivalSheaves";

    /// <summary>Which thing of a Gym's puzzle this is; null for anyone and anything else.</summary>
    public PropType? GymThing => NpcType switch
    {
        GrottoHollowType => PropType.GrottoHollow,
        PunchingBagType => PropType.PunchingBag,
        TireStackType => PropType.TireStack,
        BollardType => PropType.Bollard,
        SnowballType => PropType.Snowball,
        LeagueDoorType => PropType.LeagueDoor,
        GalacticDoorType => PropType.GalacticDoor,
        RubbleType => PropType.Rubble,
        CavePaintingType => PropType.CavePainting,
        UnownWallType => PropType.UnownWall,
        MagmaStoneType => PropType.MagmaStone,
        FalseRockType => PropType.CrackedRock,
        FallenBoulderType => PropType.StrengthBoulder,
        ElectricGateType => PropType.ElectricGate,
        DomeFossilType => PropType.DomeFossil,
        HelixFossilType => PropType.HelixFossil,
        OldAmberType => PropType.OldAmber,
        PokedexType => PropType.DeskPokedex,
        TownMapType => PropType.RolledTownMap,
        IceBlockType => PropType.IceBlock,
        GymStatueType => PropType.GymStatue,
        GymWaterfallType => PropType.GymWaterfall,
        CrateType => PropType.CratePile,
        MicrowaveType => PropType.Microwave,
        WashingMachineType => PropType.WashingMachine,
        RefrigeratorType => PropType.Refrigerator,
        ElectricFanType => PropType.ElectricFan,
        LawnmowerType => PropType.Lawnmower,
        DeoxysTriangleType => PropType.DeoxysTriangle,
        ZygardeCellType => PropType.ZygardeCell,
        GiantOliveType => PropType.GiantOlive,
        SeagallopType => PropType.Seagallop,
        NetworkMachineType => PropType.NetworkMachine,
        NurseryBasketType => PropType.NurseryBasket,
        CaveCartType => PropType.CaveCart,
        FestivalLanternsType => PropType.FestivalLanterns,
        FestivalMoonLanternType => PropType.FestivalMoonLantern,
        FestivalPineType => PropType.FestivalPine,
        FestivalArchType => PropType.FestivalArch,
        FestivalStallType => PropType.FestivalStall,
        FestivalBellsType => PropType.FestivalBells,
        FestivalBuntingType => PropType.FestivalBunting,
        HolidayTreeType => PropType.HolidayTree,
        EggBasketType => PropType.EggBasket,
        NewYearBannerType => PropType.NewYearBanner,
        ValentineHeartType => PropType.ValentineHeart,
        FestivalMusicStandType => PropType.FestivalMusicStand,
        FestivalLeiArchType => PropType.FestivalLeiArch,
        FestivalHayBalesType => PropType.FestivalHayBales,
        FestivalSheavesType => PropType.FestivalSheaves,
        GatherRockType => GatherBearing ? PropType.GatherRock : PropType.GatherRockBare,
        GatherWoodType => GatherBearing ? PropType.GatherWood : PropType.GatherWoodBare,
        GatherPlantType => GatherBearing ? PropType.GatherPlant : PropType.GatherPlantBare,
        GatherShoreType => GatherBearing ? PropType.GatherShore : PropType.GatherShoreBare,
        GatherSnowType => GatherBearing ? PropType.GatherSnow : PropType.GatherSnowBare,
        _ => null
    };

    // ---- Gathering spots (plan 39 · CR2)

    /// <summary>
    /// The gathering spots of the field (plan 39 · CR2): things of the map an overlay stands in a region's routes, shown
    /// by the crafting kit's flag (<c>FLAG_GOT_CRAFTING_KIT</c>), in the way like a person and spoken to through
    /// <c>common.Gather</c>; each gives its kind's finds once a calendar day (<c>Models/Gathering.cs</c>). Drawn as cards
    /// of our own (<c>GatherArt</c>), bearing or bare.
    /// </summary>
    public const string GatherRockType = "GatherRock", GatherWoodType = "GatherWood", GatherPlantType = "GatherPlant",
        GatherShoreType = "GatherShore", GatherSnowType = "GatherSnow";

    /// <summary>Which kind of gathering spot this is; null for anyone and anything else.</summary>
    public Models.GatherKind? GatherKind => NpcType switch
    {
        GatherRockType => Models.GatherKind.Rock,
        GatherWoodType => Models.GatherKind.Wood,
        GatherPlantType => Models.GatherKind.Plant,
        GatherShoreType => Models.GatherKind.Shore,
        GatherSnowType => Models.GatherKind.Snow,
        _ => null
    };

    public bool IsGatherSpot => GatherKind != null;

    /// <summary>For a gathering spot: whether something is on it to take today, as the game last told it (the renderer reads this and nothing else).</summary>
    public bool GatherBearing { get; set; } = true;

    /// <summary>A snowball of the Snowpoint Gym (plan 01 · M9, part 2b), which someone sliding fast enough breaks (<see cref="IceSlide"/>).</summary>
    public bool IsSnowball => NpcType == SnowballType;

    /// <summary>A door of the League's rooms (<see cref="LeagueDoorType"/>).</summary>
    public bool IsLeagueDoor => NpcType == LeagueDoorType;

    /// <summary>The <see cref="NpcType"/> of an obstacle.</summary>
    public static string TypeOf(PropType obstacle) => obstacle switch
    {
        PropType.CutTree => CutTreeType,
        PropType.CrackedRock => CrackedRockType,
        PropType.StrengthBoulder => BoulderType,
        _ => throw new ArgumentException($"{obstacle} is no obstacle a field move clears.")
    };

    // ---- Berry patches (plan 06 · R14a)

    /// <summary>
    /// The <see cref="NpcType"/> of a patch of soft soil, an object of the map as the original's is: in the way like a
    /// person, drawn as the soil and whatever grows in it, and spoken to through <c>common.BerryPatch</c>.
    /// </summary>
    public const string BerrySoilType = "BerrySoil";

    /// <summary>For a patch of soft soil: which of the save's berry patches it is (<see cref="BerryPatches"/>).</summary>
    public int? BerryPatch { get; set; }

    public bool IsBerrySoil => NpcType == BerrySoilType;

    /// <summary>
    /// What a patch of soft soil shows, which the game keeps up to date from the patches (the stage, the berry and
    /// whether mulch is laid); the renderer reads it and nothing else.
    /// </summary>
    public (BerryStage Stage, string? Berry, bool Mulched) BerryLook { get; set; }

    // ---- Apricorn trees (plan 20 · J6)

    /// <summary>
    /// The <see cref="NpcType"/> of an Apricorn tree, an object of the map as the original's is: in the way like a
    /// person, drawn as a tree with its fruit on or off, and spoken to through <c>common.ApricornTree</c>.
    /// </summary>
    public const string ApricornTreeType = "ApricornTree";

    public bool IsApricornTree => NpcType == ApricornTreeType;

    /// <summary>For an Apricorn tree: the colour it bears (<c>Data/apricorns.json</c>).</summary>
    public Models.Apricorn? ApricornColour { get; set; }

    /// <summary>For an Apricorn tree: whether it has its Apricorn on, as the game last told it (the renderer reads this and nothing else).</summary>
    public bool ApricornInFruit { get; set; } = true;

    /// <summary>
    /// A thing rather than a person: an item's ball, an obstacle, a patch of soil or an Apricorn tree. It is drawn as
    /// a card, never as a character, and never turns to face anyone.
    /// </summary>
    public bool IsThing => IsItemBall || IsObstacle || GymThing != null || IsBerrySoil || IsUnseen || IsApricornTree;

    // ---- The story (plan 02 · S1)

    /// <summary>What scripts call them: their id in the area's file or in the map's. Null for someone no script names.</summary>
    public string? Key { get; set; }

    /// <summary>
    /// Where a translation of their name and their lines is found (plan 17 · N4): the area's key or the hand-made
    /// map's name, and their id there (or <c>x,y</c> of the tile they begin on, where the file gives them none).
    /// Null for someone no file lists.
    /// </summary>
    public string? LinesPlace { get; set; }
    public string? LinesKey { get; set; }

    /// <summary>
    /// The script that talking to them runs; null to go by what they are (a nurse, a trainer, someone with lines
    /// to say: <see cref="Story.FieldScripts.For"/>).
    /// </summary>
    public string? Script { get; set; }

    /// <summary>Where a script's bare name is looked for first: their area's key. Null on a hand-made map, whose name it is.</summary>
    public string? ScriptFile { get; set; }

    /// <summary>A flag that takes them off the map while it is set, as the original's objects have.</summary>
    public string? HiddenBy { get; set; }

    /// <summary>A flag they wait for: they are on the map only while it is set.</summary>
    public string? ShownBy { get; set; }

    /// <summary>
    /// A flag they are seen by (plan 21 · H12, part k: Faraway Island's Mew, hiding in the grass until found): while it is
    /// unset they stand on the map, in the way and spoken to, and are not drawn (<see cref="OutOfSight"/>, kept by
    /// <see cref="Map.ApplyPresence"/>). Null for everyone else.
    /// </summary>
    public string? SeenBy { get; set; }

    /// <summary>Whether they are hidden from sight now (<see cref="SeenBy"/>): never drawn while it holds.</summary>
    public bool OutOfSight { get; set; }

    /// <summary>Set when a script showed or hid them itself: it holds, whatever the flags say, until the map is come to again.</summary>
    public bool? Forced { get; set; }

    /// <summary>The order they were put on the map in, kept so that coming back puts them where they were in the list.</summary>
    internal int Order { get; set; } = -1;

    /// <summary>Whether they are on the map, given which flags are set.</summary>
    public bool IsPresent(Func<string, bool> flagSet) =>
        Forced ?? ((HiddenBy == null || !flagSet(HiddenBy)) && (ShownBy == null || flagSet(ShownBy)));

    /// <summary>Remembers where the trainer was standing, before they walk up to the player.</summary>
    public void LeavePost() => post ??= (GridX, GridY, Facing);

    /// <summary>
    /// A beaten trainer stays where the battle happened and doesn't challenge again. One who won goes back to
    /// their post with a healed team, so the player can return for a rematch.
    /// </summary>
    public void FinishBattle(bool playerWon)
    {
        if (playerWon)
        {
            HasBattled = true;
            return;
        }

        TrainerData?.Party.HealAll();
        if (post.HasValue)
        {
            (GridX, GridY, Facing) = post.Value;
        }
    }

    public void FaceTowards(int playerX, int playerY)
    {
        if (playerX < GridX) Facing = Direction.Left;
        else if (playerX > GridX) Facing = Direction.Right;
        else if (playerY < GridY) Facing = Direction.Up;
        else if (playerY > GridY) Facing = Direction.Down;
    }
}
