using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Core.Diagnostics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The open world's field beside the grid's (plan 32 · OW1): the game keeps one field at a time, the grid's
/// (<c>flow.Map</c>, <c>flow.Player</c>) or an open map's (<c>flow.Open</c>), and the field's update goes to whichever
/// is in force. Nothing of a region of today reaches the open field: no region's file says <c>open</c> and no open map
/// is loaded by the game, so <c>flow.Open</c> is null in every game and every line here is passed by. A tool or a test
/// lays an open map in (<see cref="AddOpenMap"/>) and puts the player there through the <c>Driver</c>.
/// <para>
/// What the open field does is count its ticks, walk the capsule (OW3) by the stick, and cross its triggers and doors
/// and run its scripts (OW5, <c>GameEngine.OpenPlaces.cs</c>); the picture (OW8) comes later, so the field opens no menu
/// and draws what the grid's field drew.
/// </para>
/// </summary>
public partial class GameEngine
{
    private readonly Dictionary<string, OpenMap> openMaps = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>The region's word on what its outdoors are walked on, where the player stands (plan 32 · OW1).</summary>
    public FieldKind FieldHere => Here.Field;

    /// <summary>Whether the player is in an open map.</summary>
    public bool InOpenField => flow.Open != null;

    /// <summary>The open map of that name the game knows, or null (every name, today).</summary>
    internal OpenMap? OpenMapNamed(string name) => openMaps.GetValueOrDefault(name);

    /// <summary>
    /// An open map the game is to know by name (plan 32 · OW1: a tool's or a test's; OW2 on, the regions' baked maps).
    /// A name a grid map has is refused, since a save and a warp name a map by its name alone.
    /// </summary>
    internal void AddOpenMap(OpenMap map)
    {
        if (MapDatabase.TryGet(map.Name) != null) throw new ArgumentException($"{map.Name} is a grid map's name; an open map's must be its own");
        openMaps[map.Name] = map;
        // The Town Map of an open region is painted from its bake (plan 32 · OW10)
        Graphics.RegionMapPictures.OpenMapOf = OpenMapNamed;
    }

    /// <summary>Puts the player in an open map at a place, facing a way, with the field's clock begun afresh; the grid's place is kept beside it.</summary>
    internal void EnterOpenField(OpenMap map, OpenPos pos, int yaw)
    {
        if (OpenMapNamed(map.Name) != map) AddOpenMap(map);
        flow.Open = new OpenField(map, pos, yaw);
        // In the middle of a transition (a room's way out, a script's warpto) the state is the transition's, which
        // opens on the field by itself: taken for the field's here, the transition was over as the flow knew it, the
        // picture cut from black to the field in one frame and nothing of the way in was played (every door of
        // Galar, Paldea and Carpathia)
        if (flow.State != GameState.Transition) flow.State = GameState.Overworld;
        // What the player is put down in is no crossing (plan 32 · OW5)
        openCrossings.Settle(map, pos);
        openWalk = null;
        doorAfterTheScene = null;
        flow.Fishing = null;
        // A raid and a Let's Go don't outlast being put down elsewhere (plan 34 · PD5), nor a Leader's trial (plan 46 · CP21)
        ForgetTheLetsGo();
        ForgetTheTrial();
        // Everyone back where they were put, and whoever travels along behind the player (OW6)
        BeginTheOpenPeople(flow.Open);
        // The orbit camera begun behind them (plan 32 · OW8)
        BeginTheOpenCamera(yaw);
        // The area come to (plan 34 · PD3's second session), and the ground covered toward a step counted afresh
        openAreaKey = null;
        openStepped = 0;
        ComeToTheOpenArea(flow.Open);
    }

    /// <summary>
    /// The field's frame in an open map (plan 32 · OW3, OW5): while a script has the field, the script's frame (its
    /// walk to a marker and the field's ticks under it, <see cref="StepTheOpenFieldUnderAScript"/>); otherwise the
    /// frame's ticks, each stepping the player's capsule by the stick (the frame's quantised tilt, or the direction
    /// actions as a full tilt: <c>InputManager.GetStick</c>, its y down the screen being south) and the run button
    /// (turned round by the options' Autorun, as the grid's is), and after each the triggers and doors the capsule's
    /// centre crossed into (<see cref="CrossTheVolumes"/>), a trainer who sees the player (OW6) and a wild Pokémon the
    /// player touches (OW7, <see cref="MeetOpenWild"/>), the first of which ends the frame's walking. No menu or life of
    /// the field runs yet.
    /// </summary>
    private void UpdateOpenField(float dt)
    {
        var field = flow.Open!;
        // A press no tick has had yet waits for the next frame's, and for no later one: whatever else takes the frame lets it go
        bool waited = jumpWaits;
        jumpWaits = false;
        // The day turns here as it does on the grid (found 2026-12-22: a den felled yesterday stayed dark until a door)
        KeepTheClock();
        RunTheOpenPeoplesClocks(dt);
        // The arrival a continued game begins with (EnterGame) is the grid's to see to, and here it is over at once: left
        // standing, the game took itself for one that may not be saved until a door (found 2026-12-22: no autosave, no
        // SAVE AND QUIT, and a locked heart that never opened)
        flow.Arrived = false;
        // Who of the map is there (plan 32 · OW6), as the story has them
        KeepTheOpenPeopleThere(field);
        // The zones' tables are read at the game's time of day (plan 32 · OW7)
        field.Wild.Now = TimeHere;
        // and under each zone's weather of the day (plan 33 · GL2)
        field.Wild.WeatherOf ??= zone => OpenWeather.OfZone(field.Map, zone, GameClock.Today);
        // and with a sandwich's Type and Encounter Powers on the spawner's draws (plan 34 · PD7)
        field.Wild.Favoured = OpenWildField.FavouredBy(flow.Powers);
        field.Wild.MoreStanding = OpenWildField.MoreStandingBy(flow.Powers);
        // and with the rows of our own species once the region's slots of ours are open (plan 03 · D15, plan 34 · PD9)
        field.Wild.OursOpen = Overworld.OursSlots.Open(Here, flow.Story);
        // and with a zone that waits for the story's flag shut until it is set (plan 46 · CP27)
        field.Wild.FlagSet ??= flag => flow.Story.Has(flag);
        // and in the season where the region has seasons (plan 46 · CP16): its rows by season, and its land's covers
        // (the ground a battle is fought on) read as the season has them; null everywhere else
        var seasonHere = SeasonOnOpen(field.Map);
        field.Wild.Season = seasonHere;
        if (field.Map.Land is { } seasonalLand) seasonalLand.Season = seasonHere;
        // What waits for the field to come back, in the grid's order (UpdateOverworld; found 2026-12-22, all of it was left
        // out here): a Nuzlocke's catch named, a locked heart opened, a traded Pokémon welcomed, a skipped scene's dark
        // closed and opened (without it the scene waited for good), and the battle just fought offered to the Vs. Recorder
        if (NameTheCatch() || openApproach == null && KeepTheHearts() || !flow.Runner.IsRunning && HandOverATrade() || UpdateSkip(dt) || AskToRecord()) return;
        if (ScriptRunning)
        {
            // A script that begins takes the player off the mount (plan 30 · FM12), and off the bike
            GetOffTheMount();
            GetOffTheBike();
            field.PeopleMayWander = false;
            field.WildMayAct = false;
            UpdateScript(dt);
            return;
        }
        // A door crossed with a trigger whose scene has just ended (A3)
        if (GoThroughTheDoorAfterTheScene(field)) return;
        // A trainer who saw the player walks up, and nothing else happens meanwhile (OW6)
        if (openApproach != null)
        {
            field.WildMayAct = false;
            WalkTheTrainersUp(field, dt);
            return;
        }
        // A rod is out: the keys are the rod's until it is put away (rulings, "Fishing in the open maps")
        if (flow.Fishing != null)
        {
            UpdateOpenFishing(field, dt);
            return;
        }
        // A trial its Leader's script has set under way (plan 46 · CP21) has the field from here on, and the Menu button with it
        BeginATrial(field);
        if (TrialUnderWay)
        {
            KeepTheTrial();
            RunTheTrial(field, dt, waited);
            return;
        }
        // The start menu: open, it has the frame; the menu button opens it (an open map had no way to it)
        if (flow.StartMenu.IsActive)
        {
            field.WildMayAct = false;
            HandleStartMenuChoice(flow.StartMenu.Update());
            return;
        }
        if (InputManager.IsActionPressed(GameAction.Menu))
        {
            OpenTheStartMenu();
            return;
        }
        field.PeopleMayWander = !PeopleStayPut;
        field.WildMayAct = true;
        LetTheOpenPeopleGo(field);
        // A on someone speaks to them; ridden, A with nobody to speak to is the mount's button (plan 30 · FM12)
        bool pressed = InputManager.IsActionPressed(GameAction.Confirm);
        if (pressed && TalkInTheOpen(field)) return;
        // (the same key gets on the Rotom Bike where the movement in force lists it, rulings, "The Rotom Bike")
        if (InputManager.IsActionPressed(GameAction.Mount))
        {
            if (MovementHere.Offers(RegionMode.RotomBike)) ToggleBike();
            else ToggleMount();
        }
        // The little map made large, and small again (style guide, "The little map"): the Pokétch's button, which has no Pokétch to show here
        if (InputManager.IsActionPressed(GameAction.Poketch)) TurnTheMiniMap();
        // Let's Go: the lead sent at the wild Pokémon nearest, or a raid's crew (plan 34 · PD5); a real battle met instead ends the frame
        if (InputManager.IsActionPressed(GameAction.LetsGo) && LetsGo(field)) return;
        KeepTheMountsPowers(field);
        KeepTheBike(field);
        // What the story grants the walker (plan 33 · GL5: Galar's bike fitted for the water), derived every frame
        // (each works in its own region, which is the open map's, as the bot asks it: found 2027-01-02, every region's sea was
        // Galar's bike's, and Carpathia's glide opened over Paldea)
        field.Grants = OpenGrants.Of(flow.Story, OpenRegions.RegionOf(field.Map.Name));
        // (the pony's one power is its dash: the boat and the glide are the walker's own, off its back)
        if (OpenMounted && MountHere() == MountRules.Hutulmare) field.Grants &= ~(MovementGrants.Swim | MovementGrants.Glide);
        var stick = InputManager.GetStick();
        bool run = InputManager.IsActionDown(GameAction.Run) != Settings.Autorun;
        // In the world's ways: where the stick steers by the camera, the game's window turned it as it was read (plan 32's decision 17)
        var input = new OpenInput(stick.X, stick.Y, run);
        // The press is the frame's first tick's alone
        // (on foot only where the walker glides, plan 46 · CP20: the button in the air)
        bool jump = (pressed || waited) && (OpenMounted || (field.Grants & OpenWorld.MovementGrants.Glide) != 0);
        var walkedFrom = field.Player.Pos;
        field.Run(dt, _ =>
        {
            var tick = jump ? input with { Jump = true } : input;
            jump = false;
            return tick;
        }, f =>
        {
            var from = walkedFrom;
            walkedFrom = f.Player.Pos;
            return RaidTick(f) || CrossTheVolumes(f) || LookForOpenTrainers(f) || starRaid == null && MeetOpenWild(f) || CarpathiaCallsOutdoors() || NoonOnThePlateau()
                || starRaid == null && WalkedInTheOpen(from, walkedFrom);
        });
        jumpWaits = jump;
        // The bike takes a walker over the water at its edge, and off again on the far shore
        BackOnTheMountAfloat(field);
        TakeTheBikeOverTheWater(field);
        // The area the player stands in now (plan 34 · PD3's second session): its song and its first arrival
        ComeToTheOpenArea(field);
        // A Let's Go's show played out is let go (plan 34 · PD5)
        if (letsGoShow is { } show && show.Over(field.Wild.Tick)) letsGoShow = null;
        // Carpathia's roamers stand at their places of the day while their hours last (plan 46 · CP25b)
        KeepTheOpenRoamers(field);
        // A wild Pokémon that noticed the player in those ticks cries out (plan 32, after OW10)
        HearTheNoticed(field);
    }

    /// <summary>
    /// A press of the jump (or of the wing, in the bell glide) no tick has taken: the field runs at 120 ticks a second, and
    /// on a faster display a frame may have none (found 2027-01-02: one press in two was lost at 240 frames a second).
    /// </summary>
    private bool jumpWaits;

    /// <summary>
    /// How much ground covered in an open map is one of the grid's steps, in millimetres: a metre, our own measure
    /// (docs/mechanics/rulings.md, "Steps in an open map"). What a tick can cover on foot, by bike or on the mount is far
    /// under <see cref="MostInATick"/>; more than that is being put down somewhere, which is no walking.
    /// </summary>
    internal const int OpenStepLength = 1_000;
    private const int MostInATick = 1_000;

    // The ground covered since the last whole step, in millimetres
    private double openStepped;

    /// <summary>
    /// A tick's ground covered in an open map: each whole step of it counts what a step on the grid counts that asks
    /// nothing of a tile (found 2026-12-22: an Egg never hatched in Galar, Paldea or Carpathia but by steps taken indoors).
    /// True when a step began something (an Egg hatching, a Repel worn off), which ends the frame's walking.
    /// </summary>
    private bool WalkedInTheOpen(OpenPos from, OpenPos to)
    {
        double covered = Math.Sqrt(from.GroundDistanceSquared(to));
        if (covered <= 0 || covered > MostInATick) return false;
        openStepped += covered;
        while (openStepped >= OpenStepLength)
        {
            openStepped -= OpenStepLength;
            if (AStepInTheOpen()) return true;
        }
        return false;
    }

    /// <summary>One such step, in <see cref="OnStep"/>'s order.</summary>
    private bool AStepInTheOpen()
    {
        CountTheStep(flow.Open is { Player.Body: { Cycling: true } } ? Overworld.TravelMode.Cycling : Overworld.TravelMode.OnFoot);
        TheTeamWalks();
        if (TheStepsBite()) return true;
        if (HoldsPowerWatch) flow.Powers.Walk();
        StrollCounter.Step(flow.Stroll);
        if (DayCareStep()) return true;
        return flow.EncounterAids.Step() && StartScript(Story.FieldScripts.RepelWoreOff);
    }

    // The open area the player was last told to be in (its key), so a crossing into another is told once
    private string? openAreaKey;

    /// <summary>
    /// The area of an open map the player stands in (plan 34 · PD3's second session), told once as they cross into it, as
    /// a grid area is (<see cref="NoteArrival"/>): a town of the region's spawns is come to (its first arrival's flag, which
    /// Fly's place waits for, and a line of the Journal the first time), the region's map hears of a first arrival it
    /// waits for, and the area's song plays. A place come to by a door or a save is told the same way.
    /// </summary>
    private void ComeToTheOpenArea(OpenField field)
    {
        if (field.Map.AreaAt(field.Player.Pos) is not { } area || area.Key == openAreaKey) return;
        openAreaKey = area.Key;
        if (SpawnLocations.ArrivedIn(Here.Id, area.Key) is { } town)
        {
            if (!flow.Story.Has(town.ArrivalFlag)) flow.Journal.Tell(new JournalEvent(JournalEventKind.ArrivedInLocation, area.Name));
            flow.Story.Set(town.ArrivalFlag);
        }
        if (RegionMap.ForMap(field.Map.Name) is { } region)
            foreach (string flag in region.ArrivalFlags(area.Key)) flow.Story.Set(flag);
        PlayOpenAreaMusic(area.Music);
    }

    /// <summary>
    /// An open area's song, with the open map's own region for whatever a role plays from here on (a battle's theme is its
    /// region's, plan 46 · CP26), whichever grid map the player was on last. An area with no song keeps what is playing.
    /// </summary>
    private void PlayOpenAreaMusic(string? song)
    {
        AudioManager.LowHp = false;
        AudioManager.Giant = false;
        AudioManager.Tale = null;
        AudioManager.Region = FieldRegion.Id;
        if (song is { Length: > 0 } && MusicLibrary.Exists(song)) AudioManager.PlayMusic(song);
    }

    /// <summary>
    /// A loaded save's open place (plan 32 · OW1): the player is put there if the game knows its map, and otherwise
    /// wakes on the save's grid place, which the game has already put them on.
    /// </summary>
    private void TakeUpOpenPlace(SaveData save)
    {
        flow.Open = null;
        openAreaKey = null;
        openStepped = 0;
        // A raid and a Let's Go are never saved (plan 34 · PD5), nor is a trial
        ForgetTheLetsGo();
        ForgetTheTrial();
        // Where it stood on today's land (a save made in Wyndon before Route 10 moved the city north: SaveData.GalarRoute10)
        if (save.OpenPlaceToday() is not { } saved) return;
        var place = saved.ToPlace();
        if (OpenMapNamed(place.Map) is { } map)
        {
            flow.Open = new OpenField(map, place.Pos, place.Yaw);
            // Saved riding, and where the mount may be ridden: wakes riding (plan 30 · FM12); anywhere else on foot
            if (saved.Mounted == true && MayWakeMounted()) flow.Open.Player.Body.Mount();
            // and saved on the bike, where it may be ridden: wakes on it (rulings, "The Rotom Bike")
            else if (saved.Cycling == true && MayWakeCycling()) flow.Open.Player.Body.GetOnTheBike();
            bikeForTheWater = bikeOnTheWater = false;
            openCrossings.Settle(map, place.Pos);
            openWalk = null;
            doorAfterTheScene = null;
            BeginTheOpenPeople(flow.Open);
            BeginTheOpenCamera(place.Yaw);
        }
        else Log.Warn($"The save stood in the open map {place.Map}, which isn't there: it wakes on its grid place, {flow.Map.Name} {flow.Player.GridX},{flow.Player.GridY}.");
    }
}
