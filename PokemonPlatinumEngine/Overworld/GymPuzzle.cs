using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// What makes a Gym more than a room (plan 01 · M9): the original's "dynamic map features" (<c>src/overlay008/
/// gym_features.c</c>), one for each Gym that has a puzzle. A puzzle is a rule of the field with no drawing or input:
/// it says which of its tiles are closed now (<see cref="Apply"/>, written into the map's own solid grid, so every
/// other rule of walking sees it), what a step onto one of its tiles does where that is more than a walk
/// (<see cref="HopsOver"/>), and how it is laid out again when the player comes in by a door (<see cref="Arrive"/>).
/// What the story must remember of it is kept in the story's variables, under the original's names; the rest lasts
/// only while the player stays, as the original's persisted features do.
/// </summary>
public abstract class GymPuzzle
{
    /// <summary>The name a map file gives the puzzle (<c>"puzzle"</c>).</summary>
    public abstract string Name { get; }

    /// <summary>
    /// Brings the map into line with the story: the tiles the puzzle closes, as it stands now. Cheap when nothing
    /// has changed, so the game calls it every frame (as it keeps the field moves in force).
    /// </summary>
    public abstract void Apply(Map map, StoryState story);

    /// <summary>
    /// The player has come into the room through a door or a warp (not back from a battle): the original's
    /// <c>InitPersistedMapFeaturesFor...</c>, which the room's own script runs as the player arrives.
    /// </summary>
    public virtual void Arrive(Map map, StoryState story, Random rng) { }

    /// <summary>
    /// The same, for a puzzle laid out by where the player comes in (the Sunyshore Gym's rooms, by which door): the
    /// player stands on (<paramref name="x"/>, <paramref name="y"/>). The rest are laid out the same from anywhere.
    /// </summary>
    public virtual void ArriveAt(Map map, StoryState story, Random rng, int x, int y) => Arrive(map, story, rng);

    /// <summary>
    /// How the puzzle stands now, in whole numbers, for a game saved in its room (the original keeps its persisted map
    /// features in the save): what <see cref="Recall"/> puts back. Null for one the story or the player's own height
    /// tells whole. Asked only while nothing of it moves.
    /// </summary>
    public virtual IReadOnlyList<int>? Kept(Map map) => null;

    /// <summary>
    /// Puts back what <see cref="Kept"/> told, on the room laid out afresh (<see cref="ArriveAt"/>): a save taken up where
    /// it was made. Numbers it can't have told change nothing.
    /// </summary>
    public virtual void Recall(Map map, IReadOnlyList<int> kept) { }

    /// <summary>Whether a step onto a tile, going a way, is a hop over it to the tile beyond (Eterna's hour hand).</summary>
    public virtual bool HopsOver(int x, int y, Direction dir) => false;

    /// <summary>
    /// The height of a floor the puzzle lays over a tile, apart from the room's own plates (the Pastoria Gym's water,
    /// the original's dynamic height plates; the Canalave Gym's floors, the one nearest <paramref name="near"/>); null
    /// where it lays none.
    /// </summary>
    public virtual float? FloorAt(int x, int y, float near) => null;

    /// <summary>
    /// Whether the puzzle closes a tile to someone stepping onto it from a height (<c>DynamicMapFeatures_CheckCollision</c>),
    /// <paramref name="afloat"/> when the step would put them on the puzzle's floor (<see cref="FloorAt"/>).
    /// </summary>
    public virtual bool Refuses(Map map, int x, int y, float from, bool afloat) => false;

    /// <summary>
    /// Where the room's ground is drawn under a tile, given the height it is walked at (the Pastoria Gym's walls in
    /// its pool, drawn at the pool's floor so nobody takes them for a walkway). Only the picture asks
    /// (<c>Relief</c>): the walking rules never do.
    /// </summary>
    public virtual float DrawnHeight(Map map, int x, int y, float height) => height;

    /// <summary>Whether a trainer standing at a height can't see past a tile (the Canalave Gym's floors).</summary>
    public virtual bool BlocksSight(int x, int y, float level) => false;

    /// <summary>Whether two heights are on different floors of the puzzle's, so a trainer on one doesn't see whoever is on the other.</summary>
    public virtual bool Apart(float one, float other) => false;

    /// <summary>Whether someone or something at a height is out of sight from the player's (the Canalave Gym's floors above).</summary>
    public virtual bool Hides(float height, float viewer) => false;

    /// <summary>
    /// Whether something of the puzzle's bars a step onto a tile going a way, where nothing of the room does (the
    /// Fortree Gym's gates, an arm that can't be pushed round). Asked by <see cref="FieldMovement.Step"/>, so it may not
    /// change anything.
    /// </summary>
    public virtual bool Bars(Map map, int x, int y, Direction dir) => false;

    /// <summary>The player has stepped onto a tile going a way: what the step pushed moves (the Fortree Gym's gates turn).</summary>
    public virtual void Crossed(Map map, int x, int y, Direction dir) { }

    /// <summary>The puzzle a map file names; null for none.</summary>
    public static GymPuzzle? Create(string? name) => name switch
    {
        null or "" => null,
        EternaClock.PuzzleName => new EternaClock(),
        VeilstoneBags.PuzzleName => new VeilstoneBags(),
        HearthomeDoors.Room1Name => new HearthomeDoors(1),
        HearthomeDoors.Room2Name => new HearthomeDoors(2),
        PastoriaWater.PuzzleName => new PastoriaWater(),
        CanalaveLifts.PuzzleName => new CanalaveLifts(),
        SunyshoreGears.Room1Name => new SunyshoreGears(0),
        SunyshoreGears.Room2Name => new SunyshoreGears(1),
        SunyshoreGears.Room3Name => new SunyshoreGears(2),
        // Emerald's Fortree Gym (plan 21 · H6), named by its room's entry in Hoenn's world.json
        FortreeGates.PuzzleName => new FortreeGates(),
        // Emerald's Mossdeep Gym (plan 21 · H8): the floor of turning arrows, moved by the room's switches
        MossdeepTiles.PuzzleName => new MossdeepTiles(),
        // The Trick House's sixth and seventh puzzles (plan 21 · H12, part j): the same rules with Emerald's other tables
        FortreeGates.TrickHouseName => FortreeGates.Named(FortreeGates.TrickHouseName),
        MossdeepTiles.TrickHouseName => new MossdeepTiles(MossdeepTiles.TrickHouseName),
        // Emerald's Sootopolis Gym (plan 21 · H8, part c): the floor of thin ice and its glazed stairs
        SootopolisIce.PuzzleName => new SootopolisIce(),
        // FireRed's Icefall Cave (plan 19's last notes): the same thin ice on its 1F, named by its entry in Kanto's world.json
        SootopolisIce.IcefallName => SootopolisIce.Icefall(),
        // HeartGold's Blackthorn Gym (plan 20 · J11, part c), named by its room's entry in Johto's world.json
        BlackthornPlatforms.PuzzleName => new BlackthornPlatforms(),
        // Wulfric's Gym in Snowbelle City (plan 23, Kalos's Gyms): turntables of ice whose hubs turn them
        SnowbelleTurntables.PuzzleName => new SnowbelleTurntables(),
        // Kalos's other hand-drawn Gyms (plan 23, Kalos's Gyms): Viola's web, Grant's wall, Korrina's rink, Ramos's tree
        SantaluneWeb.PuzzleName => new SantaluneWeb(),
        CyllageWall.PuzzleName => new CyllageWall(),
        ShalourRails.PuzzleName => new ShalourRails(),
        CoumarinePoles.PuzzleName => new CoumarinePoles(),
        // The League's platform lifts (plan 01 · M9, part 2d), one name to a shaft
        _ when LeagueLift.IsName(name) => new LeagueLift(name),
        _ => throw new ArgumentException($"There is no Gym puzzle called '{name}'.")
    };
}
