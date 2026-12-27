using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using Raylib_cs;

namespace PokemonPlatinumTests;

/// <summary>
/// The League's rooms in Voioasa's palace (plan 46 · CP26; style guide, "The palace's rooms"): each room's own floor,
/// walls and door, every piece and hanging on tiles of its own, and the League's songs where the game asks for them.
/// </summary>
[Collection("Shared clocks and dice")]
public class PalaceRoomTests
{
    private static readonly (string Room, HallStyle Hall)[] Rooms =
    {
        ("Voioasa_PalaceHall", HallStyle.PalaceHall), ("Voioasa_PalaceNightRoom", HallStyle.PalaceNight), ("Voioasa_PalaceCalusRoom", HallStyle.PalaceDance),
        ("Voioasa_PalaceMeadowRoom", HallStyle.PalaceMeadow), ("Voioasa_PalaceMudRoom", HallStyle.PalaceMud),
        ("Voioasa_PalaceThroneRoom", HallStyle.PalaceThrone), ("Voioasa_PalaceHallOfFame", HallStyle.PalaceFame)
    };

    private static Map Room(string name) => GameDataFiles.Load<MapFile>(Path.Combine(MapDatabase.Folder, name + ".json")).ToMap();

    private static string Picture(PixelCanvas c) =>
        string.Join(",", Enumerable.Range(0, c.Height).SelectMany(y => Enumerable.Range(0, c.Width).Select(x => c.Get(x, y))).Select(p => $"{p.R}.{p.G}.{p.B}.{p.A}"));

    [Fact]
    public void EachRoomHasAFloorWallsAndADoorOfItsOwn()
    {
        var walls = new List<string>();
        var floors = new List<string>();
        foreach (var (name, hall) in Rooms)
        {
            var map = Room(name);
            Assert.Equal((hall, InteriorStyle.Gym, "carpathia/palat"), (map.Hall!.Value, map.Interior, map.BgmTrack));
            var wall = new PixelCanvas(64, PropModels.WallHeight);
            GroundBaker.PaintWall(wall, InteriorStyle.Gym, 0, map.ArenaType, hall);
            // The same strip every sixteen texels, so walls of any length line up
            for (int y = 0; y < wall.Height; y++)
                for (int x = 0; x < 16; x++) Assert.Equal(wall.Get(16 + x, y), wall.Get(32 + x, y));
            walls.Add(Picture(wall));
            var floor = new PixelCanvas(64, 64);
            for (int y = 0; y < 64; y++) for (int x = 0; x < 64; x++) floor.SetRaw(x, y, PalaceArt.FloorTexel(hall, x, y));
            // Nothing near white, or the daylight blooms it blank
            for (int y = 0; y < 64; y++) for (int x = 0; x < 64; x++) Assert.True(floor.Get(x, y).G <= 232, $"{hall}'s floor");
            floors.Add(Picture(floor));

            var shut = new PixelCanvas(PalaceArt.DoorWidth, PalaceArt.DoorHeight);
            var open = new PixelCanvas(PalaceArt.DoorWidth, PalaceArt.DoorHeight);
            PalaceArt.PaintDoor(shut, hall, 0);
            PalaceArt.PaintDoor(open, hall, 1);
            // Only what is in the opening changes: a held face's rim must stay as it is
            for (int x = 0; x < shut.Width; x++) foreach (int y in new[] { 0, shut.Height - 1 }) Assert.Equal(shut.Get(x, y), open.Get(x, y));
            for (int y = 0; y < shut.Height; y++)
            {
                foreach (int x in new[] { 0, shut.Width - 1 }) Assert.Equal(shut.Get(x, y), open.Get(x, y));
                for (int x = 0; x < shut.Width; x++) Assert.Equal(shut.IsOpaque(x, y), open.IsOpaque(x, y));
            }
            Assert.NotEqual(shut.Get(PalaceArt.DoorWidth / 2 + 4, 40), open.Get(PalaceArt.DoorWidth / 2 + 4, 40));
        }
        Assert.Equal(Rooms.Length, walls.Distinct().Count());
        // (the three of octagons differ in their stones)
        Assert.Equal(Rooms.Length, floors.Distinct().Count());
    }

    [Fact]
    public void EveryPieceStandsOnBlockedTilesAndEveryHangingOnTheWallsRow()
    {
        var pieces = PalaceArt.Pieces.ToDictionary(p => p.Name);
        var hangings = PalaceArt.Hangings.ToDictionary(p => p.Name);
        var used = new HashSet<string>();
        foreach (var (name, _) in Rooms)
        {
            var map = Room(name);
            int back = map.RoomCorner().Back;
            var props = map.Props.Where(PalaceArt.Builds).ToList();
            Assert.True(props.Count >= 9, $"{name} is bare");
            foreach (var p in props)
            {
                used.Add(p.Model);
                var kit = new KitBuilder(new ArtSheet(), 1.624f);
                PropModels.Build(kit, p, map);
                Assert.True(kit.Solid.VertexCount > 0, $"{name}: {p.Model} builds nothing");
                if (p.Type == PropType.PalaceHanging)
                {
                    Assert.True(p.Y == back - 1, $"{name}: {p.Model} hangs off the wall");
                    // (as wide as its art or wider: the arms hang in the middle of three tiles in the last room)
                    Assert.True(p.Width >= hangings[p.Model].Width, $"{name}: {p.Model}");
                    Assert.DoesNotContain(map.Warps, w => w.SourceY == back - 1 && w.SourceX >= p.X && w.SourceX < p.X + p.Width && p.Model != "vault");
                    continue;
                }
                Assert.Equal((pieces[p.Model].Width, pieces[p.Model].Depth), (p.Width, p.Depth));
                for (int y = p.Y; y < p.Y + p.Depth; y++) for (int x = p.X; x < p.X + p.Width; x++) Assert.True(map.IsSolid(x, y), $"{name}: {p.Model} at {x},{y} stands on open floor");
            }
        }
        // Nothing is drawn for nobody
        Assert.Equal(pieces.Keys.Concat(hangings.Keys).Order(), used.Order());
    }

    [Fact]
    public void ARoomsWayOnIsWalkedToAndShutUntilItsMasterIsBeaten()
    {
        foreach (var (name, _) in Rooms.Skip(1).Take(5))
        {
            var map = Room(name);
            var way = map.Warps.Single();
            Assert.Equal(map.RoomCorner().Back - 1, way.SourceY);
            map.ApplyDoors(_ => false);
            Assert.True(way.Shut && map.IsSolid(way.SourceX, way.SourceY));
            map.ApplyDoors(f => f == way.From);
            Assert.True(!way.Shut && !map.IsSolid(way.SourceX, way.SourceY));

            // From the tile come in by, round the master, to the way on
            var from = name == "Voioasa_PalaceThroneRoom" ? (7, 12) : (6, 10);
            var seen = new HashSet<(int, int)> { from };
            var next = new Queue<(int X, int Y)>(seen);
            while (next.TryDequeue(out var at))
                foreach (var (dx, dy) in new[] { (0, 1), (0, -1), (1, 0), (-1, 0) })
                {
                    var to = (at.X + dx, at.Y + dy);
                    if (map.InBounds(to.Item1, to.Item2) && !map.IsSolid(to.Item1, to.Item2) && map.GetNpcAt(to.Item1, to.Item2) == null && seen.Add(to)) next.Enqueue(to);
                }
            Assert.Contains((way.SourceX, way.SourceY), seen);
        }
    }

    [Fact]
    public void TheLeagueAndTheRivalHaveSongsOfCarpathiasOwn()
    {
        string? Of(MusicRole role) => MusicDirector.Resolve(role, RegionDatabase.Carpathia, MusicLibrary.Exists);
        Assert.Equal("carpathia/battle_elite_four", Of(MusicDirector.BattleRole(new[] { "Elite Four" })));
        Assert.Equal("carpathia/battle_champion", Of(MusicDirector.BattleRole(new[] { "Champion" })));
        Assert.Equal("carpathia/battle_rival", Of(MusicDirector.BattleRole(new[] { "Rival" })));
        foreach (string id in new[] { "battle_elite_four", "battle_champion", "battle_rival", "palat" })
        {
            var song = MusicLibrary.Get("carpathia/" + id)!;
            Assert.Equal(SynthSound.Modern, song.PlaysIn);
            Assert.True(song.Loops && song.LoopDuration() >= 25, id);
        }
        // What is won over them, and what plays as they turn to the challenger: the region's own too, found by their roles
        Assert.Equal("carpathia/victory_elite_four", Of(MusicDirector.VictoryRole(MusicRole.BattleEliteFour)));
        Assert.Equal("carpathia/victory_champion", Of(MusicDirector.VictoryRole(MusicRole.BattleChampion)));
        Assert.Equal("carpathia/eye_elite_four", MusicDirector.EyeSong("Elite Four", RegionDatabase.Carpathia, MusicLibrary.Exists));
        Assert.Equal("carpathia/eye_champion", MusicDirector.EyeSong("Champion", RegionDatabase.Carpathia, MusicLibrary.Exists));
        foreach (string id in new[] { "victory_elite_four", "victory_champion", "eye_elite_four", "eye_champion" })
        {
            var song = MusicLibrary.Get("carpathia/" + id)!;
            Assert.Equal(SynthSound.Modern, song.PlaysIn);
            Assert.True(song.Loops && song.LoopDuration() >= 15, id);
        }
        // A trainer's victory and eyes are still the shared ones: these are the League's alone
        Assert.Equal("common/victory_trainer", Of(MusicRole.VictoryTrainer));
        Assert.Equal("common/eye_ace", Of(MusicRole.EyeAce));
        // The rooms have candles for their hours: one arrangement
        Assert.False(MusicLibrary.Get("carpathia/palat")!.HasNight);
        // The Elite Four's is a geampara: seven sixteenths to the bar, a whole number of bars round
        foreach (string id in new[] { "battle_elite_four", "victory_elite_four" })
        {
            var seven = MusicLibrary.Get("carpathia/" + id)!;
            Assert.Equal(0, (seven.EndTick - seven.LoopTick) % (Song.TicksPerWhole * 7 / 16));
        }
    }

    /// <summary>
    /// Each of the five turns to the challenger to the League's own eye theme, the first time and a Champion's next: the song
    /// comes before their first word and before the battle.
    /// </summary>
    [Theory]
    [InlineData("Voioasa_PalaceNightRoom", "Costache", "carpathia/eye_elite_four", 1)]
    [InlineData("Voioasa_PalaceCalusRoom", "Ion", "carpathia/eye_elite_four", 1)]
    [InlineData("Voioasa_PalaceMeadowRoom", "Rodica", "carpathia/eye_elite_four", 1)]
    [InlineData("Voioasa_PalaceMudRoom", "Dumitru", "carpathia/eye_elite_four", 1)]
    [InlineData("Voioasa_PalaceThroneRoom", "Ruxandra", "carpathia/eye_champion", 2)]
    public void TheFiveTurnToTheChallengerToTheLeaguesEyeTheme(string room, string script, string song, int scenes)
    {
        var code = ScriptLibrary.Default.All.Single(s => s.File == room && s.Name == script).Code;
        var at = Enumerable.Range(0, code.Count).Where(i => code[i].Op == Op.Scene).ToList();
        Assert.Equal(scenes, at.Count);
        foreach (int i in at) Assert.Equal((Op.Music, song), (code[i + 1].Op, code[i + 1].Name));
    }

    /// <summary>A game saved in one of these rooms before they were laid out again, on a tile a piece now stands on, wakes on open floor of that room.</summary>
    [Fact]
    public void ASaveOnATileAPieceNowTakesWakesOnOpenFloor()
    {
        foreach (var (name, _) in Rooms)
        {
            var map = Room(name);
            var taken = map.Props.First(p => p.Type == PropType.PalacePiece);
            var spot = new SaveData { CurrentMapName = name, PlayerGridX = taken.X, PlayerGridY = taken.Y, WorldVersion = SaveData.CurrentWorld }.PlaceOn(MapDatabase.TryGet);
            Assert.Equal(name, spot.Map);
            Assert.False(map.IsSolid(spot.X, spot.Y), $"{name}: {spot.X},{spot.Y}");
        }
    }

    /// <summary>
    /// The field's music asked for again in an open map (as after a battle, or a trial's screen here) is the open area's, not
    /// the song of the grid map the player was on last.
    /// </summary>
    [Fact]
    public void TheOpenAreasSongComesBackAfterAScreenAndNotTheLastRooms() =>
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            string room = game.Map.BgmTrack!;
            game.PlaceOpen(engine.OpenMapNamed("Carpathia")!, "square_south");
            game.CalusScreen.Open(new CalusDance(5));
            game.State = GameState.Calus;
            void Step(ActionFrame keys) { InputManager.Feed(keys); engine.Update(1f / 60f); }
            Step(ActionFrame.None);
            Step(ActionFrame.Press(GameAction.Confirm));
            Step(ActionFrame.None);
            Step(ActionFrame.Press(GameAction.Cancel));
            Step(ActionFrame.None);
            AudioManager.SetHeard(null);
            Step(ActionFrame.Press(GameAction.Cancel));
            Assert.Equal(GameState.Overworld, game.State);
            Assert.Contains("carpathia/vatra_nucului", AudioManager.Heard);
            Assert.DoesNotContain(room, AudioManager.Heard);
            Assert.Equal(RegionDatabase.Carpathia, AudioManager.Region);
        });

    /// <summary>
    /// A battle begun in Carpathia plays Carpathia's song wherever the player stands: a room of the palace, or the open map,
    /// whichever region the last grid map the player stood on belongs to (a Champion come over the sea).
    /// </summary>
    [Theory]
    [InlineData("carpathia_nopteanu", "Voioasa_PalaceNightRoom", "carpathia/battle_elite_four")]
    [InlineData("carpathia_ruxandra", "Voioasa_PalaceThroneRoom", "carpathia/battle_champion")]
    [InlineData("carpathia_rival_road_a", null, "carpathia/battle_rival")]
    public void ABattleInCarpathiaPlaysItsOwnSong(string id, string? room, string song) =>
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            if (room != null) game.Place(MapDatabase.Get(room), 6, 9, Direction.Up);
            else
            {
                game.PlaceOpen(engine.OpenMapNamed("Carpathia")!, "square_south");
                InputManager.Feed(ActionFrame.None);
                // Whatever the field does to its song in a frame of its own, the open map's region holds
                engine.Update(1f / 60f);
                Assert.Contains("carpathia/vatra_nucului", AudioManager.Heard);
            }
            Assert.Equal(RegionDatabase.Carpathia, AudioManager.Region);
            // (a role's song is asked of the sound card's own region and noted only where there is a card)
            var role = MusicDirector.BattleRole(new[] { TrainerDatabase.Get(id, "carpathia")!.Class });
            Assert.Equal(song, MusicDirector.Resolve(role, AudioManager.Region, MusicLibrary.Exists));
        }, region: room != null ? "Carpathia" : "Sinnoh");
}
