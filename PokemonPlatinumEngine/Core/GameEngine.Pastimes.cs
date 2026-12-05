using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Fossils, the Game Corner, the Villa and Pal Park in the game (plan 06 · R16b): where the rules of
/// <see cref="SlotMachine"/>, <see cref="VillaRules"/>, <see cref="PalParkState"/> and <see cref="CatchingShow"/>
/// meet the maps and the screens. A sitting at a machine is <see cref="GameState.SlotMachine"/>; the Villa's
/// furniture is stood in its room as the player comes in; a step in Pal Park may bring one of the six out of its
/// corner, met in a <see cref="BattleKind.PalPark"/> battle.
/// </summary>
public partial class GameEngine
{
    public const string VillaMap = VillaRules.Room, PalParkMap = "PalPark", PalParkLobbyMap = "PalParkLobby";
    /// <summary>The scripts the game itself starts in Pal Park (<c>pal_park.txt</c>).</summary>
    public const string ParkCaughtAllScript = "CaughtAll";

    /// <summary>The scripts the game itself starts here: what looking at a piece of the Villa's furniture says, and the Catching Show's end.</summary>
    public static IEnumerable<(string File, string Script)> PastimeScripts =>
        VillaRules.Furniture.Where(f => f.Places.Any(p => p.Blocks)).Select(f => (VillaMap, VillaLookScript(f))).Append(("pal_park", ParkCaughtAllScript));

    /// <summary>The flags and variables the game itself sets here, which scripts only read: the Villa's furniture, the day's visitor's words, the slot machines' and the Catching Show's records.</summary>
    // The Safari Fan Club's new show is set by the runner's `safari end` in Hoenn (plan 21 · H11, part f), not by a script
    public static IEnumerable<string> PastimeFlags => VillaRules.Furniture.Select(f => f.Flag).Append(Story.Broadcasts.SafariNewFlag);
    public static readonly string[] PastimeVariables = { GameCornerPrizes.StreakVariable, VillaRules.MessageVariable, VillaRules.VisitorVariable, PalParkState.RecordVariable };

    private readonly List<Prop> villaProps = new();

    /// <summary>
    /// What the Villa's catalogue reads of the game's records. The Battle Frontier's two are its own (plan 06 · R18a):
    /// a battle won at each of the five facilities, and a silver print or better at any, so each comes true as the
    /// facilities are built.
    /// </summary>
    private VillaRecords VillaRecordsNow => new(FrontierEverywhere: flow.Frontier.WonEverywhere, FrontierPrint: Models.Frontier.FrontierBrains.AnyPrint(flow.Story), flow.HallOfFame.Total,
        flow.Story.Var(VillaRules.BattlegroundVariable), flow.Pastimes.BerriesPlanted, flow.Pastimes.EggsHatched, flow.Pastimes.Steps);

    private int PastimeAct(string what, int number, NPC? subject)
    {
        switch (what)
        {
            case "slots":
                OpenSlotMachine(number);
                return 1;
            case "reels":
                OpenReelMachine(number);
                return 1;
            case "wheel":
                OpenRouletteTable(number);
                return 1;
            // Whether the sitting just ended set a new best of roulette wins in a row (told once)
            case "streak":
            {
                int told = rouletteNewBest ? 1 : 0;
                rouletteNewBest = false;
                return told;
            }
            // A card-flip table (plan 42 · PS3)
            case "cards":
                OpenCardFlip();
                return 1;
            // An arcade cabinet (plan 42 · PS6): 0 the match-three, 1 the picture-logic puzzle
            case "cabinet":
                OpenCabinet(number);
                return 1;
            case "furnish":
                FurnishVilla();
                // The delivery that leaves the catalogue nothing more to sell (Villa_HasAllFurniture)
                if (VillaRules.Owned(flow.Story) == VillaRules.Furniture.Count) flow.TrainerScore = TrainerScore.Add(flow.TrainerScore, TrainerScore.BoughtAllVillaFurniture);
                return 1;
            case "boxroom":
                return flow.Boxes.Free;
            case "store":
                if (!flow.Pastimes.PalPark.Stocked) return 0;
                // The counter asked for six places before the show (boxroom) and the boxes can't be reached during it
                // (CanReachBoxes), so there is room; the six have left the park by now, so none is dropped either way
                foreach (var pokemon in flow.Pastimes.PalPark.TakeSix("Pal Park", GameClock.Today))
                {
                    flow.Pokedex.RegisterCaught(pokemon);
                    TakeIn(pokemon, boxOnly: true);
                }
                return 1;
            default:
                return 0;
        }
    }

    // ------------------------------------------------------------------ the Game Corner's machines

    // sub_0203E414: the coins go to the machine, whose mood is the day's deal for its number
    private void OpenSlotMachine(int machine)
    {
        flow.SlotMachineScreen.Open(machine, flow.Pastimes.Coins.Coins, SlotMachine.MoodOf(machine, flow.Encounters.DailyNumber), fieldRandom);
        flow.Journal.Tell(new JournalEvent(JournalEventKind.GameCorner));
        flow.State = GameState.SlotMachine;
    }

    // sub_0203E35C: the coins come back, and the longest run of bonus rounds is kept if it is the longest yet
    private void UpdateSlotMachine(float dt)
    {
        flow.SlotMachineScreen.Update(dt);
        if (flow.SlotMachineScreen.IsActive) return;
        CloseSlotMachine();
    }

    private void CloseSlotMachine()
    {
        if (flow.SlotMachineScreen.Machine is { } machine)
        {
            flow.Pastimes.Coins.Set(machine.Coins);
            if (machine.MostRounds > flow.Story.Var(GameCornerPrizes.StreakVariable)) flow.Story.SetVar(GameCornerPrizes.StreakVariable, machine.MostRounds);
        }
        flow.State = GameState.Overworld;
    }

    // ------------------------------------------------------------------ Mauville's machines (plan 21 · H12, part n)

    // GetSlotMachineId and PlaySlotMachine: the coins go to the machine, whose luck is the day's for its number
    private void OpenReelMachine(int machine)
    {
        flow.ReelMachineScreen.Open(machine, flow.Pastimes.Coins.Coins, ReelMachine.LuckOf(machine, flow.Encounters.DailyNumber), fieldRandom);
        flow.Journal.Tell(new JournalEvent(JournalEventKind.GameCorner));
        flow.State = GameState.ReelMachine;
    }

    private void UpdateReelMachine(float dt)
    {
        flow.ReelMachineScreen.Update(dt);
        if (flow.ReelMachineScreen.IsActive) return;
        // SlotTask_EndGame: the coins come back
        if (flow.ReelMachineScreen.Machine is { } machine) flow.Pastimes.Coins.Set(machine.Coins);
        flow.State = GameState.Overworld;
    }

    // ------------------------------------------------------------------ Mauville's roulette (plan 21 · H12, part o)

    // The sitting just ended set a new best of wins in a row, which the table's script tells once (gamecorner streak)
    private bool rouletteNewBest;

    // PlayRoulette: the coins go to the table, which reads the hour and whether Shroomish or Taillow is in the team
    private void OpenRouletteTable(int minBet)
    {
        bool Has(string species) => flow.Party.Members.Any(p => !p.IsEgg && p.Species.Name == species);
        flow.RouletteScreen.Open(minBet, flow.Pastimes.Coins.Coins, (int)GameClock.Hour, Has(RouletteWheel.ShroomishSpecies), Has(RouletteWheel.TaillowSpecies), fieldRandom);
        flow.Journal.Tell(new JournalEvent(JournalEventKind.GameCorner));
        flow.State = GameState.RouletteTable;
    }

    private void UpdateRouletteTable(float dt)
    {
        flow.RouletteScreen.Update(dt);
        if (flow.RouletteScreen.IsActive) return;
        // ExitRoulette: the coins come back, and the most wins in a row is kept (Task_TryIncrementWins)
        if (flow.RouletteScreen.Wheel is { } wheel)
        {
            flow.Pastimes.Coins.Set(wheel.Coins);
            int before = flow.Story.Var(RouletteWheel.BestRunVariable), best = RouletteWheel.BestRun(before, wheel);
            rouletteNewBest = best != before;
            if (rouletteNewBest) flow.Story.SetVar(RouletteWheel.BestRunVariable, best);
        }
        flow.State = GameState.Overworld;
    }

    // ------------------------------------------------------------------ the Villa

    internal static PropType VillaProp(VillaFurniture piece) => piece.Name switch
    {
        "Table" => PropType.Table,
        "Big Sofa" or "Small Sofa" => PropType.Sofa,
        "Bed" => PropType.Bed,
        "Night Table" => PropType.NightTable,
        "TV" => PropType.Television,
        "Audio System" => PropType.AudioSystem,
        "Bookshelf" => PropType.Bookshelf,
        "Rack" => PropType.Rack,
        "Houseplant" => PropType.Plant,
        "PC Desk" => PropType.PcDesk,
        "Music Box" => PropType.MusicBox,
        "Pokémon Bust" => PropType.Bust,
        "Silver Pokémon Bust" => PropType.SilverBust,
        "Piano" => PropType.Piano,
        "Guest Set" => PropType.GuestSet,
        "Wall Clock" => PropType.Clock,
        "Masterpiece" => PropType.Painting,
        "Tea Set" => PropType.TeaSet,
        _ => PropType.Rug
    };

    /// <summary>The script that says what a piece of the Villa's furniture is when it is looked at (<c>ResortAreaVilla.txt</c>).</summary>
    public static string VillaLookScript(VillaFurniture piece) =>
        "Look" + string.Concat(piece.Flag["FLAG_VILLA_FURNITURE_".Length..].Split('_').Select(word => word[..1] + word[1..].ToLowerInvariant()));

    /// <summary>
    /// <c>Villa_DynamicMapFeaturesInit</c>: what the player owns stands in the room, each piece in its own place, and
    /// blocks the tiles the original's table gives it.
    /// </summary>
    private void FurnishVilla()
    {
        var room = MapDatabase.Get(VillaMap);
        if (room.Name != VillaMap) return;
        foreach (var prop in villaProps) room.Props.Remove(prop);
        villaProps.Clear();
        foreach (var piece in VillaRules.Furniture)
        {
            bool owned = VillaRules.Owns(flow.Story, piece);
            foreach (var place in piece.Places)
            {
                if (place.Blocks)
                    for (int y = place.Y; y < place.Y + place.Depth; y++)
                        for (int x = place.X; x < place.X + place.Width; x++)
                        {
                            room.SetSolid(x, y, owned);
                            if (owned) room.TileScripts[(x, y)] = VillaLookScript(piece);
                            else room.TileScripts.Remove((x, y));
                        }
                // The chandelier hangs out of the camera's sight and isn't drawn
                if (!owned || piece.Name == "Chandelier") continue;
                // A bookshelf is a tile wide: the piece is as many as its place holds
                if (piece.Name == "Bookshelf")
                    for (int x = place.X; x < place.X + place.Width; x++) AddVillaProp(room, new Prop { Type = PropType.Bookshelf, X = x, Y = place.Y });
                else AddVillaProp(room, new Prop { Type = VillaProp(piece), X = place.X, Y = place.Y, Width = place.Width, Depth = place.Depth });
            }
        }
        world?.Forget(room, 0, 0, room.Width, room.Height);
    }

    private void AddVillaProp(Map room, Prop prop)
    {
        room.Props.Add(prop);
        villaProps.Add(prop);
    }

    // ------------------------------------------------------------------ Pal Park

    private bool InPalPark => flow.Map.Name == PalParkMap;

    /// <summary>The Catching Show's clock runs while the field is the player's.</summary>
    private void TickPalPark(float dt)
    {
        if (InPalPark && !ScriptRunning) flow.Pastimes.PalPark.Tick(dt);
    }

    /// <summary>
    /// A step in the park (<c>CatchingShow_CheckWildEncounter</c>): in the grass or on the water of one of the park's
    /// corners, one of the six that keep to it may come out.
    /// </summary>
    private bool PalParkStep()
    {
        var park = flow.Pastimes.PalPark;
        if (!InPalPark || park.Show is not { } show || !park.Running) return false;
        int x = flow.Player.GridX, y = flow.Player.GridY;
        int area = CatchingShow.AreaAt(x, y, flow.Map.IsTallGrass(x, y), flow.Player.Mode == TravelMode.Surfing);
        int met = show.Step(area);
        if (met < 0) return false;
        flow.FieldEncounter = false;
        MeetWildPokemon(show.Pokemon[met], BattleKind.PalPark);
        return true;
    }

    /// <summary>
    /// A battle in the park is over (from <c>EndBattle</c>, as it ends): a catch is the show's next. The sixth ends the
    /// show once the field is back, which is handed back; null where the show goes on.
    /// </summary>
    private Action? AfterParkBattle(BattleEngine fought)
    {
        if (fought.Kind != BattleKind.PalPark || flow.Pastimes.PalPark.Show is not { } show) return null;
        if (fought.Caught == null) return null;
        show.CaughtCurrent();
        if (show.Caught < CatchingShow.Size) return null;
        return () =>
        {
            flow.Pastimes.PalPark.Stop();
            StartScript(ParkCaughtAllScript);
        };
    }

    private void DrawParkCount()
    {
        var park = flow.Pastimes.PalPark;
        if (InPalPark && park.Show is { } show) ModernUi.ParkCount(VirtualWidth, show.ParkBalls, (int)park.Seconds);
        // The Coin Case's count stands on the screen while someone of the Game Corner or its exchange is spoken to
        if (ScriptRunning && flow.Map.Name is "VeilstoneGameCorner" or "VeilstonePrizeExchange" && flow.Bag.GetQuantity(ItemDatabase.Get("Coin Case")!) > 0)
            ModernUi.CoinCount(flow.Pastimes.Coins.Coins, flow.Money);
    }

    private sealed partial class FieldHost
    {
        public Pastimes Pastimes => game.flow.Pastimes;
        public VillaRecords VillaRecords => game.VillaRecordsNow;
        // The cafés and the travelling folk (plan 43 · LF9)
        public CafeCards? CafeCards => game.flow.CafeCards;
        public TaleFacts TaleFacts => game.TaleFactsNow();
        public int PastimeAct(string what, int number, NPC? subject) => game.PastimeAct(what, number, subject);
    }
}
