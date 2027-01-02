using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Models.Frontier;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The Battle Frontier in the game (plan 06 · R18a): where the frame's rules (<see cref="FrontierRecords"/>,
/// <see cref="FrontierRules"/>, <see cref="FrontierTrainers"/>) and the Battle Tower's
/// (<see cref="BattleTowerChallenge"/>) meet the maps and the screens. The team is entered on the party screen
/// (<see cref="PartyScreen.OpenToEnter"/>), a battle is one of the Frontier's own (<see cref="BattleSetup.Frontier"/>),
/// fought with copies and leaving nothing behind, and a facility's board is <see cref="GameState.FrontierRecords"/>.
/// </summary>
public partial class GameEngine
{
    public const string TowerLobbyMap = "BattleTower";

    /// <summary>The people of the Tower's battle rooms the opponents walk in as (their map files' ids).</summary>
    public static readonly string[] TowerOpponentPeople = { "opponent", "opponent_2" };
    public const string TowerPartnerPerson = "partner";

    // The Battle Subway's own partner as the train's map stands them (BattleSubwayTrain.json's partner), kept the first
    // time a friend is dressed in their place (plan 22 · U11)
    private (string Type, string Name)? subwayStaff;

    /// <summary>The variables the Tower's scripts keep its rooms' states in, which the game only reads; and the print's own.</summary>
    public const string TowerLobbyAction = "VAR_BATTLE_TOWER_LOBBY_LOAD_ACTION";

    private bool showBattlePoints;

    /// <summary>A new game's Frontier: nothing won, and the Tower's draws started from the day's number (<c>sub_0206C008</c> in <c>game_start.c</c>).</summary>
    private void LoadFrontier(FrontierRecords? saved)
    {
        flow.Tower = null;
        flow.Factory = null;
        flow.Hall = null;
        flow.Castle = null;
        flow.Arcade = null;
        flow.Dome = null;
        flow.Venue = null;
        flow.Tournament = null;
        flow.Pike = null;
        flow.Pyramid = null;
        flow.Facility = null;
        flow.EnteredSlots = Array.Empty<int>();
        if (saved != null)
        {
            flow.Frontier = saved;
            return;
        }
        flow.Frontier = new FrontierRecords();
        flow.Frontier.NewDay(flow.Encounters.DailyNumber);
    }

    private int FrontierAct(string what, int number, NPC? subject)
    {
        switch (what)
        {
            case "enter":
                // The team, for that many to be chosen in their order (BT_FUNC_UNK_30, the party menu's battle tower mode)
                flow.ScriptAnswer = 0;
                flow.EnteredSlots = Array.Empty<int>();
                flow.PartyScreen.ShowCondition = flow.Story.Has(ContestHallVisitedFlag);
                flow.PartyScreen.OpenToEnter(number, FrontierRules.MayEnter);
                flow.State = GameState.PartyMenu;
                return 0;
            case "records":
                flow.FrontierRecordsScreen.Open(FrontierBoard.For((FrontierFacility)number, flow.Frontier, flow.Story));
                flow.State = GameState.FrontierRecords;
                return 1;
            case "subwayrecords":
                // The Battle Subway's board (plan 22 · U11): its trains' streaks, from the story's own variables
                flow.FrontierRecordsScreen.Open(FrontierBoard.ForSubway(flow.Frontier, flow.Story));
                flow.State = GameState.FrontierRecords;
                return 1;
            case "facilityboard":
                // A later battle place's board (plan 37 · FC2), by the place's number
                if (number < 0 || number >= Models.Facilities.FacilityPlaces.Names.Length) return 0;
                flow.FrontierRecordsScreen.Open(FrontierBoard.ForFacility(Models.Facilities.FacilityPlaces.Names[number], flow.Frontier, flow.Story));
                flow.State = GameState.FrontierRecords;
                return 1;
            case "subwaypartner":
                // Whoever stands as the partner in a car of the Subway takes the look and the name of the friend asked
                // along, or the staff's own look for the Subway's partner (plan 22 · U11)
                if (flow.Map.FindPerson(TowerPartnerPerson) is { } friend)
                {
                    // The staff's own look and name, as the car's map stands them, are kept the first time it is dressed
                    subwayStaff ??= (friend.NpcType, friend.Name);
                    if (number >= 1 && number <= BattleSubway.Friends.Length)
                    {
                        friend.NpcType = BattleSubway.Friends[number - 1].Look;
                        friend.Name = BattleSubway.Friends[number - 1].Name;
                    }
                    else
                        (friend.NpcType, friend.Name) = subwayStaff.Value;
                    KeepCharactersNear(trim: false);
                }
                return 1;
            case "facilitypartner":
                // The Battle Tree's Multi room: whoever stands as the partner takes the look and the name of the one drawn (plan 23)
                if (flow.Runner.FacilityPartner is { } drawn && flow.Map.FindPerson(TowerPartnerPerson) is { } standing)
                {
                    standing.NpcType = drawn.ShownLook;
                    standing.Name = $"{drawn.ShownClass} {drawn.ShownName}";
                    KeepCharactersNear(trim: false);
                }
                return 1;
            case "seen":
                return flow.Pokedex.IsSeen(number) ? 1 : 0;
            case "score":
                flow.TrainerScore = TrainerScore.Add(flow.TrainerScore, number);
                return 1;
            case "opponents":
                StandOpponents();
                return 1;
            case "partner":
                // Whoever stands as the partner in a room of the Tower takes the look and the name of the one chosen
                if (number >= 0 && number < BattleTowerChallenge.PartnerNames.Length && flow.Map.FindPerson(TowerPartnerPerson) is { } beside)
                {
                    beside.NpcType = BattleTowerChallenge.PartnerLooks[number];
                    beside.Name = BattleTowerChallenge.PartnerNames[number];
                    KeepCharactersNear(trim: false);
                }
                return 1;
            case "points":
                showBattlePoints = number != 0;
                return flow.Frontier.BattlePoints;
            case "save":
                if (!SaveCurrentGame(quiet: true)) return 0;
                AudioManager.PlaySound("save");
                return 1;
            case "journal":
                // The facility whose challenge goes up, by its number; the Tower's commands hand over none
                flow.Journal.Tell(new JournalEvent((FrontierFacility)number switch
                {
                    FrontierFacility.Factory => JournalEventKind.BattleFactory,
                    FrontierFacility.Hall => JournalEventKind.BattleHall,
                    FrontierFacility.Castle => JournalEventKind.BattleCastle,
                    FrontierFacility.Arcade => JournalEventKind.BattleArcade,
                    _ => JournalEventKind.BattleTower
                }));
                if (number == (int)FrontierFacility.Factory) AskForRentalPictures();
                if (number == (int)FrontierFacility.Castle) AskForCastlePictures();
                return 1;
            case "enterhall":
                // The team, for the Battle Hall's one Pokémon of level 30 or more to be chosen, or its two (PARTY_MENU_MODE_BATTLE_HALL)
                flow.ScriptAnswer = 0;
                flow.EnteredSlots = Array.Empty<int>();
                flow.PartyScreen.ShowCondition = flow.Story.Has(ContestHallVisitedFlag);
                flow.PartyScreen.OpenToEnter(number, BattleHallChallenge.MayEnter);
                flow.State = GameState.PartyMenu;
                return 0;
            case "board":
                OpenHallBoard();
                return 0;
            case "castleself":
                OpenCastleCounter(own: true);
                return 0;
            case "castlefoe":
                OpenCastleCounter(own: false);
                return 0;
            case "castlepoints":
                showCastlePoints = number != 0;
                return flow.Castle?.Points(flow.Frontier) ?? 0;
            case "rent":
                OpenFactoryRentals(number);
                return 0;
            case "trade":
                OpenFactoryTrade();
                return 0;
            case "arcadeboard":
                OpenArcadeBoard();
                return 0;
            case "tournamentfoe":
                // The World Tournament's opponent of the round walks on in their own look (plan 14 · B11)
                StandTournamentOpponent();
                return 1;
            default:
                return 0;
        }
    }

    /// <summary>
    /// Whoever the Tower has made ready walks into the battle room as their class does (<c>BT_FUNC_GET_OPPONENT_OBJECT_ID</c>):
    /// the room's opponent takes their look and their name.
    /// </summary>
    private void StandOpponents()
    {
        var foes = flow.Runner.TowerFoes;
        for (int i = 0; i < foes.Count && i < TowerOpponentPeople.Length; i++)
        {
            if (flow.Map.FindPerson(TowerOpponentPeople[i]) is not { } person) continue;
            person.NpcType = foes[i].ShownLook;
            person.Name = $"{foes[i].ShownClass} {foes[i].ShownName}";
        }
        KeepCharactersNear(trim: false);
    }

    /// <summary>
    /// A battle of the Battle Frontier (<c>FieldBattleDTO_NewBattleTower</c>): the team is the battle's own, the foes
    /// are the trainers made for it, the ground is the Frontier's own, and nothing is won, lost or learnt by it.
    /// </summary>
    internal void StartFrontierBattle(Party team, IReadOnlyList<Trainer> foes, Trainer? beside, bool doubles, FrontierConditions? conditions = null)
    {
        EndRadarChain();
        flow.ScriptOutcome = BattleOutcome.None;
        var trainers = foes.ToList();
        // A wild Pokémon of the Battle Pike's or the Battle Pyramid's, met in place of a trainer (plan 14 · B10)
        var wild = trainers.Count == 0 && conditions?.Wild is { } met ? new List<Pokemon> { met } : new List<Pokemon>();
        CharacterModels.Preload(trainers.Append(beside).OfType<Trainer>()
            .Select(t => CharacterStyles.Default.InBattle(t.TrainerClass, PlayerIdentity.CharacterFor(t.Look ?? "Trainer"))));
        eyeThemePlaying = false;
        if (wild.Count > 0) AudioManager.PlayWildBattleMusic(wild[0].Species);
        else AudioManager.PlayMusic(conditions?.Tournament == true ? MusicRole.BattleTournament : MusicDirector.BattleRole(trainers.Select(t => t.TrainerClass)), immediate: true);
        var shown = PrepareModels(trainers.SelectMany(t => t.Party.Members).Concat(wild).Concat(beside?.Party.Members ?? Enumerable.Empty<Pokemon>()).Concat(team.Members)
            .Concat(conditions?.Raid?.Allies.SelectMany(a => a.Party.Members) ?? Enumerable.Empty<Pokemon>()));
        // BATTLE_TYPE_FRONTIER: the Frontier's own way in, a Brain's even in a double, and the double's for anyone else's (plan 09 · L13)
        var meeting = new BattleMeeting
        {
            Trainers = BattleMeeting.Of(trainers),
            WildSpecies = wild.Count > 0 ? wild[0].Species.Name : null,
            Double = doubles,
            Frontier = wild.Count == 0,
            Terrain = Battle.Sim.BattleTerrain.Special,
            TheirLevel = wild.Count > 0 ? wild[0].Level : trainers[0].Party.Members[0].Level,
            OwnLevel = team.Members.FirstOrDefault()?.Level ?? 0
        };
        StartTransition(GameState.Battle, () =>
        {
            AwaitModels(shown);
            flow.Battle = new BattleEngine(new BattleSetup
            {
                PlayerParty = team,
                Inventory = flow.Bag,
                Pokedex = flow.Pokedex,
                Place = PlaceName(),
                Raid = conditions?.Raid,
                Format = conditions?.Raid != null ? BattleFormat.Raid : conditions?.Format ?? (doubles ? BattleFormat.Double : BattleFormat.Single),
                Trainers = trainers,
                WildPokemon = wild,
                Partner = beside,
                // A run without the later mechanics is without them here too, for both sides (plan 06 · R30; found 2026-12-22).
                // No bag and no ball leave its other terms nothing to refuse but running: before a trainer RUN is the question that
                // gives the match up, and from a wild Pokémon (a raid of the Max Lair, the Pike, the Pyramid) a run that may not
                // run doesn't (found 2027-01-02)
                Restrictions = flow.Run.NoLaterMechanics || flow.Run.NoRunning && trainers.Count == 0
                    ? new RunTerms(NoRunning: flow.Run.NoRunning && trainers.Count == 0, NoLaterMechanics: flow.Run.NoLaterMechanics) : null,
                // FRIEND AS PARTNER (plan 13 · V20) plays a Frontier partner where it is on (plan 37 · FC3: the partners' tree's Multi room)
                FriendPartner = Settings.Coop && beside != null,
                Frontier = true,
                // BACKGROUND_BATTLE_TOWER and TERRAIN_BATTLE_TOWER: one of the grounds of their own
                Conditions = new Battle.Sim.BattleConditions
                {
                    Terrain = Battle.Sim.BattleTerrain.Special,
                    Night = GameClock.IsNight,
                    HasCaught = species => flow.Pokedex.IsCaught(species.DexNumber),
                    Badges = flow.Story.BadgeCount(Here.Id),
                    Player = PlayerMark,
                    // The weather or the Trick Room a facility's own rules open the battle under (the Battle Arcade's board, plan 06 · R18d)
                    Weather = conditions?.Weather ?? Battle.Sim.BattleWeather.None,
                    TrickRoom = conditions?.TrickRoom ?? false
                },
                MoveHints = MoveHintsOn,
                TrainerLines = TrainerLinesOn,
                // The Frontier never offers a switch (BATTLE_TYPE_FORCED_SET_MODE; plan 08 · P1), but plays as the scene says
                Scene = Settings.BattleScene,
                // The annex's Battle Palace and Battle Arena (plan 14 · B9)
                Palace = conditions?.Palace ?? false,
                TurnLimit = conditions?.TurnLimit ?? 0,
                // The World Tournament's own victory (plan 14 · B11)
                VictoryMusic = conditions?.Tournament == true ? MusicRole.VictoryTournament : null
            });
            battleRenderer.SetArena(flow.Map, flow.Player.GridX, flow.Player.GridY);
            flow.BattleTrainers.Clear();
        }, SceneTransition.ForBattle(meeting));
    }

    internal const string BattleSalon = "BattleTowerBattleSalon";

    /// <summary>
    /// Whether the player walks about with a team already entered: in the Battle Tower's salon, where a partner is looked for
    /// between the counter's check and the lift. What goes in is the places of the team, so the menus there leave the team as
    /// it stands and nothing is saved, as the original's do (<c>StartMenu_GetBattleTowerSalonHiddenOptions</c>: no Pokédex,
    /// Bag or SAVE; <c>GetContextMenuEntriesForPartyMon</c>: a Pokémon's summary alone). Found 2026-12-22: a Mewtwo moved
    /// into an entered place was let into battle, and a team put in another order went in with the wrong Pokémon.
    /// </summary>
    internal bool TeamIsEntered => flow.Tower != null && flow.Open == null && flow.Map.Name == BattleSalon;

    /// <summary>
    /// A Frontier battle is over: the script that started it hears how it went, and the field comes back. No money,
    /// no EXP, no evolution, no waking up in a Pokémon Center: the battle's copies are let go and the team is as it was.
    /// </summary>
    private void EndFrontierBattle()
    {
        // (a wild Pokémon of the Pike's or the Pyramid's run from is fled, plan 14 · B10)
        flow.ScriptOutcome = flow.Battle?.Result switch
        {
            BattleResult.PlayerVictory => BattleOutcome.Won,
            BattleResult.PlayerRan => BattleOutcome.Fled,
            _ => BattleOutcome.Lost
        };
        // A facility's battle won counts for the Week's Work (plan 41 · EG6); the friends' hall's is no facility's
        if (flow.ScriptOutcome == BattleOutcome.Won && flow.Battle is { IsTrainerBattle: true } && flow.Map.Name != Models.FriendsHall.Room)
            TellTheBoard(MissionEventKind.FacilityWin);
        // The turns it took, which the Battle Arcade scores a battle by (dto->totalTurnsElapsed)
        flow.ScriptTurns = flow.Battle?.TurnsTaken ?? 0;
        flow.BattleMayBeLost = false;
        // The Vs. Recorder asks about it once the field is back, before the facility's script goes on (plan 08 · P11)
        KeepTheRecord(flow.Battle);
        StartTransition(GameState.Overworld, () =>
        {
            PokemonModels.Trim(flow.Party.Members.Select(p => p.LookName));
            PlayFieldMusic();
        });
    }

    /// <summary>The party screen closed after the team was opened for a challenge: the script hears who was entered.</summary>
    private void TakeEntered()
    {
        flow.EnteredSlots = flow.PartyScreen.EnteredAll ? flow.PartyScreen.Entered.ToList() : Array.Empty<int>();
        flow.ScriptAnswer = flow.PartyScreen.EnteredAll ? 1 : 0;
    }

    private void UpdateFrontierRecords(float dt)
    {
        flow.FrontierRecordsScreen.Update(dt);
        if (!flow.FrontierRecordsScreen.IsActive) flow.State = GameState.Overworld;
    }

    /// <summary>The Battle Points stand over the field while a script speaks of them, and go as it ends.</summary>
    private void DrawBattlePoints()
    {
        if (!ScriptRunning) showBattlePoints = false;
        if (showBattlePoints) ModernUi.PointsCount(flow.Frontier.BattlePoints);
    }

    /// <summary>The longest streak of any way the Tower is taken: the Trainer Card's star asks for a hundred (<c>TrainerCase_CalculateTrainerCardLevel</c>).</summary>
    private int TowerBestStreak => new[] { TowerMode.Single, TowerMode.Double, TowerMode.Multi, TowerMode.LinkMulti, TowerMode.Wifi }
        .Max(mode => flow.Frontier.Get(BattleTowerChallenge.RecordStat(mode)));

    private sealed partial class FieldHost
    {
        public FrontierRecords Frontier => game.flow.Frontier;
        public BattleTowerChallenge? Tower { get => game.flow.Tower; set => game.flow.Tower = value; }
        public int FrontierAct(string what, int number, NPC? subject) => game.FrontierAct(what, number, subject);
        public IReadOnlyList<int> Entered => game.flow.EnteredSlots;
        public void FrontierBattle(Party team, IReadOnlyList<Trainer> foes, Trainer? partner, bool doubles, FrontierConditions? conditions = null) =>
            game.StartFrontierBattle(team, foes, partner, doubles, conditions);
    }
}
