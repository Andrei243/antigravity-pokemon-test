using System;
using System.IO;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core.Diagnostics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// An open map's places at work (plan 32 · OW5): the regions' open maps loaded with their places, a trigger crossed
/// into running its script, a door going into its grid room and the room's way out landing on the door's marker, a
/// script's walk to a marker, its warp to one and its camera sent to one, and an arrival's own script. Nothing of a
/// region of today reaches any of it: no region's file says <c>open</c>, so no open map is loaded and every line here
/// is passed by in every game; a tool or a test lays an open map in through the <c>Driver</c>.
/// </summary>
public partial class GameEngine
{
    // Which triggers and doors the capsule's centre is in, tick by tick
    private readonly OpenCrossings openCrossings = new();

    // A script's walk to a marker under way, or null
    private OpenMarkerWalk? openWalk;

    // A door crossed in the same tick as a trigger whose scene began, in the field it was crossed in: gone through once
    // the scene ends with the capsule's centre still in it (the user's ruling of 2026-12-14, A3), or null
    private (OpenField Field, OpenDoor Door)? doorAfterTheScene;

    /// <summary>The marker a script's <c>camera look</c> sent the open map's camera to last (OW8's orbit camera reads it); null for the player.</summary>
    internal string? OpenLook { get; private set; }

    /// <summary>
    /// Every open region's maps, read from <c>Data/world3d/&lt;region&gt;/</c> with their places and their baked land
    /// (<see cref="OpenPlaceFiles.LoadRegion"/>), as the game loads its data. Only a region whose file says
    /// <c>"field": "open"</c> is read: none does yet.
    /// </summary>
    private void LoadOpenRegions()
    {
        foreach (var region in RegionDatabase.All)
        {
            if (region.Field != FieldKind.Open) continue;
            if (OpenRegions.FolderOf(region) == null)
            {
                Log.Warn($"{region.Name} is open, and has no world3d/{region.Folder}/world.json: it has no open maps.");
                continue;
            }
            foreach (var map in OpenRegions.Load(region)) AddOpenMap(map);
        }
    }

    // Rooms a tool or a test laid in for an open map's doors (the open test world's houses), found before the game's
    private readonly System.Collections.Generic.Dictionary<string, Map> roomsOfTools = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>A grid room an open map's door may lead into, by its name (a tool's or a test's: the game's own rooms are the data's).</summary>
    internal void AddRoom(Map room) => roomsOfTools[room.Name] = room;

    private Map RoomNamed(string name) => roomsOfTools.GetValueOrDefault(name) ?? MapDatabase.Get(name);

    // ------------------------------------------------------------------ crossings

    /// <summary>
    /// After a tick of the stick: the triggers and doors the capsule's centre crossed into. A trigger the story is
    /// waiting at starts its script (looked for in its place's file first), a door the story has opened goes through
    /// into its room; either ends the frame's walking (true). One crossed while the story isn't waiting for it is
    /// crossed all the same, and nothing happens until it is left and come into again. A door crossed in the same tick
    /// as a trigger whose scene begins waits for the scene's end (<see cref="GoThroughTheDoorAfterTheScene"/>).
    /// </summary>
    private bool CrossTheVolumes(OpenField field)
    {
        var crossings = openCrossings.Cross(field.Map, field.Player.Pos);
        foreach (var crossing in crossings)
        {
            if (crossing.Trigger is { } trigger && trigger.Waits(flow.Story.Var))
            {
                if (StartScript(trigger.Script, file: trigger.Place))
                {
                    doorAfterTheScene = crossings.FirstOrDefault(c => c.Door != null) is { Door: { } door } ? (field, door) : null;
                    return true;
                }
            }
            else if (crossing.Door is { } door && door.Open(flow.Story.Has))
            {
                GoThroughADoor(field, door);
                return true;
            }
        }
        return false;
    }

    /// <summary>
    /// After a trigger's scene, the door crossed in the same tick as the trigger (the user's ruling of 2026-12-14, A3):
    /// gone through if the scene has left the capsule's centre in it, in the same field, and the story has the door open
    /// (judged now, so a scene that opens its own door lets the player in); otherwise forgotten, and the door waits for
    /// the next crossing as every door does. True when the player goes through.
    /// </summary>
    private bool GoThroughTheDoorAfterTheScene(OpenField field)
    {
        if (doorAfterTheScene is not { } waiting) return false;
        doorAfterTheScene = null;
        if (!ReferenceEquals(waiting.Field, field) || !waiting.Door.Open(flow.Story.Has)
            || !waiting.Door.Shape.Contains(OpenCrossings.CentreOf(field.Player.Pos))) return false;
        GoThroughADoor(field, waiting.Door);
        return true;
    }

    /// <summary>
    /// Through an open map's door into its grid room (plan 32 · decision 6): the door's sound, the room's music as the
    /// picture closes, and in the dark the room's tile, its arrival and its name, as a grid door's warp has them.
    /// </summary>
    private void GoThroughADoor(OpenField field, OpenDoor door)
    {
        var room = RoomNamed(door.Room);
        // A Pokémon Center gone into is the place to come back to, as a grid's door makes it (found 2026-12-22: no open
        // region ever had one but home)
        NoteThePlaceToComeBackTo(room.Name);
        AudioManager.PlaySound("door_open");
        PlayAreaMusic(room, door.RoomX, door.RoomY);
        StartTransition(GameState.Overworld, () =>
        {
            flow.Open = null;
            openWalk = null;
            flow.Map = room;
            flow.Player.SetPosition(door.RoomX, door.RoomY, door.RoomFacing);
            ArriveOnMap();
            flow.SteppedOutOfWarp = true;
            AnnounceLocation();
            world.Life.Clear();
        });
    }

    /// <summary>
    /// A grid room's way out to an open map (plan 32 · OW5): the door of that map that leads into this room (the one
    /// nearest the way out, where two do) is come out of, onto its <see cref="OpenDoor.Out"/> marker facing as the
    /// marker does. A room with no door of the map leading back in has no way there, which the content check tells of;
    /// the game says so and stays.
    /// </summary>
    private void ComeOutOfARoom(OpenMap open, Warp warp)
    {
        var door = open.DoorBackFrom(flow.Map.Name, warp.SourceX, warp.SourceY);
        if (door == null || open.Marker(door.Out) is not { } marker)
        {
            Log.Error($"{flow.Map.Name}'s way out at {warp.SourceX},{warp.SourceY} leads to the open map {open.Name}, where no door leads back in{(door != null ? $" ({door.Name}'s marker {door.Out} isn't there)" : "")}.");
            return;
        }
        AudioManager.PlaySound("stairs");
        StartTransition(GameState.Overworld, () => ArriveInTheOpen(open, marker));
    }

    /// <summary>
    /// The player put in an open map on a marker (a door come out of, a script's <c>warpto</c>): the field begun on it
    /// (what the centre stands in is no crossing), and the place's own <c>OnEnter</c> started, as an arrival on the grid
    /// starts its own.
    /// </summary>
    private void ArriveInTheOpen(OpenMap open, OpenMarker marker)
    {
        EnterOpenField(open, marker.Pos, marker.Yaw);
        OpenLook = null;
        world.Life.Clear();
        string file = open.ScriptFileAt(marker.Pos);
        if (flow.Scripts.In(file, ScriptLibrary.OnEnter) is { } script) flow.Runner.Start(script);
    }

    /// <summary>
    /// Where Fly lands for a spawn location of an open region (plan 32 · OW10): the marker its region's map names for it
    /// (<see cref="RegionMap.FlyMarkerOf"/>) in the open map of the spawn's name the game knows; null for a spawn on the
    /// grid, as every spawn of today's regions is.
    /// </summary>
    internal (OpenMap Map, OpenMarker Marker)? OpenFlyLanding(SpawnLocation town) =>
        OpenMapNamed(town.Map) is { } open ? FlyLandingIn(open, RegionMap.ForMap(town.Map) ?? RegionMap.Of(open.Region), town.Id) : null;

    /// <summary>The marker Fly lands on in an open map for a spawn location, as its region's map names it; null where it names none or the map lacks it.</summary>
    internal static (OpenMap Map, OpenMarker Marker)? FlyLandingIn(OpenMap open, RegionMap? region, int spawn) =>
        region?.FlyMarkerOf(spawn) is { } name && open.Marker(name) is { } marker ? (open, marker) : null;

    /// <summary>
    /// Where a town of an open map is come back to: Fly's marker for it, or where the map gives it none (Kitakami's community
    /// center) the marker one comes out of its room by; null where neither is there.
    /// </summary>
    internal OpenMarker? OpenLandingBefore(OpenMap open, SpawnLocation town) =>
        OpenFlyLanding(town)?.Marker
        ?? (open.Doors.FirstOrDefault(d => string.Equals(d.Room, town.Room, StringComparison.OrdinalIgnoreCase)) is { } door ? open.Marker(door.Out) : null);

    /// <summary>
    /// What a field move chosen in the party menu finds in an open map (found 2026-12-22: the grid's tile was asked, which is
    /// the last room's, so Fly was refused everywhere in Galar, Paldea and Carpathia): the open sky, which Fly and Teleport
    /// ask for and rock overhead takes away; a town, where Teleport isn't used; and none of the grid's trees, boulders and
    /// waters, whose moves have nothing to do here.
    /// </summary>
    internal FieldSpot OpenSpot(OpenField field)
    {
        string? area = field.Map.AreaAt(field.Player.Pos)?.Key;
        string region = FieldRegion.Id;
        return new FieldSpot
        {
            FlyAllowed = !OpenUnderRock.Overhead(field.Map.Ground, OpenVec.Of(OpenCrossings.CentreOf(field.Player.Pos))),
            Town = area != null && SpawnLocations.In(region).Any(s => s.Area == area),
            Region = region,
            Partner = partner != null
        };
    }

    // ------------------------------------------------------------------ under a script

    /// <summary>
    /// The open field's frame while a script has it: the frame's ticks, the player steered by the script's walk to a
    /// marker if one is under way (at rest otherwise: standing, or falling and sliding as the ground has it). Nothing is
    /// crossed under a script; what the walk ends in counts as stood in already, as a grid's scripted walk starts no
    /// trigger.
    /// </summary>
    private void StepTheOpenFieldUnderAScript(float dt)
    {
        var field = flow.Open!;
        var walk = openWalk;
        field.Run(dt, f => walk?.InputFor(f.Player) ?? OpenInput.None, f =>
        {
            walk?.After(f.Player);
            return false;
        });
        openCrossings.Settle(field.Map, field.Player.Pos);
        if (walk is { Done: true } && ReferenceEquals(openWalk, walk)) openWalk = null;
    }

    /// <summary>A hurry's end of the open walk under way: taken to its end unseen, onto its marker (plan 12 · Q20's rule, plan 32 · OW5).</summary>
    private void FinishTheOpenWalk()
    {
        // Everyone's walks to markers too (plan 32 · OW6)
        FinishTheOpenPeoplesWalks();
        if (openWalk is not { } walk) return;
        if (flow.Open is { } field)
        {
            field.Finish(walk);
            openCrossings.Settle(field.Map, field.Player.Pos);
        }
        openWalk = null;
    }

    /// <summary>The marker of that name in the open map the player is in, or a script gone wrong.</summary>
    private OpenMarker MarkerHere(string name, string command)
    {
        var open = flow.Open ?? throw new ScriptException($"{command} {name}: the player is in no open map here, and a grid map has no markers");
        return open.Map.Marker(name) ?? throw new ScriptException($"{command}: there is no marker '{name}' in the open map {open.Map.Name}");
    }

    internal sealed partial class Driver
    {
        /// <summary>A grid room an open map's door may lead into (plan 32 · OW5: the open test world's houses).</summary>
        public void AddRoom(Map room) => game.AddRoom(room);

        /// <summary>Which of the open map's triggers and doors the capsule's centre is in (<c>t:name</c>, <c>d:name</c>).</summary>
        public System.Collections.Generic.IReadOnlyCollection<string> OpenInside => game.openCrossings.Inside;

        /// <summary>The marker a script's <c>camera look</c> sent the open map's camera to last, or null.</summary>
        public string? OpenLook => game.OpenLook;

        /// <summary>
        /// The orbit camera sent to look at a marker of the open map the player is in, as a script's <c>camera look</c>
        /// sends it (plan 32 · OW10: a scenario's <c>look</c>), over so many seconds; it stays until <see cref="OpenLookHome"/>
        /// or a script's end brings it home. False where the player is in no open map or the map has no such marker.
        /// </summary>
        public bool OpenLookAt(string marker, float seconds)
        {
            if (game.flow.Open is not { } field || field.Map.Marker(marker) is not { } at) return false;
            game.OpenLook = marker;
            game.openCamera.LookAt(OpenVec.Of(at.Pos), OpenVec.Of(field.Player.Pos), seconds);
            return true;
        }

        /// <summary>The orbit camera brought home from a look at once.</summary>
        public void OpenLookHome()
        {
            game.OpenLook = null;
            game.openCamera.Home(0);
        }

        /// <summary>Whether a script's walk to a marker is under way.</summary>
        public bool OpenWalking => game.openWalk != null;

        /// <summary>
        /// The game's scripts made these (a test's open places, whose files no data folder has), with a runner afresh,
        /// as the console's reload makes one.
        /// </summary>
        public void UseScripts(ScriptLibrary library)
        {
            game.flow.Scripts = library;
            game.flow.Runner = new ScriptRunner(library, new FieldHost(game));
        }
    }

    private sealed partial class FieldHost
    {
        public void WalkTo(string who, string marker, bool fast)
        {
            // Someone of the map walks there over the navigation mesh (plan 32 · OW6)
            if (who != "player")
            {
                game.WalkSomeoneTo(who, marker, fast);
                return;
            }
            var target = game.MarkerHere(marker, "walkto");
            game.openWalk = new OpenMarkerWalk(who, target, fast);
            // In a hurry it is walked to its end where the scene waits for it (Arrive), as the grid's walks are
        }

        public void PlaceAt(string who, string marker)
        {
            if (who != "player")
            {
                game.PlaceSomeoneAt(who, marker);
                return;
            }
            var at = game.MarkerHere(marker, "placeat");
            var field = game.flow.Open!;
            field.Player.Place(at.Pos, at.Yaw);
            game.openCrossings.Settle(field.Map, at.Pos);
        }

        // The player or someone of the map turned toward the player, someone or a marker (plan 32 · OW6)
        public void FaceTo(string who, string target) => game.FaceSomeoneTo(who, target);

        public void WarpTo(string map, string marker)
        {
            var open = game.OpenMapNamed(map) ?? throw new ScriptException($"warpto \"{map}\" {marker}: there is no open map called {map} (a grid map is gone to by 'warp')");
            var at = open.Marker(marker) ?? throw new ScriptException($"warpto \"{map}\" {marker}: {map} has no marker {marker}");
            game.openWalk = null;
            // In a hurry the player arrives at once, behind the skip's dark, as at the middle of the warp's own fade
            if (Skipping) game.ArriveInTheOpen(open, at);
            else game.StartTransition(GameState.Overworld, () => game.ArriveInTheOpen(open, at));
        }

        // A scene's effect lit at a marker (plan 46 · CP24): the field's life keeps it with the tiles' own, so the flash,
        // the ripple, a skip and a place's change treat it alike; the open renderer draws it, heard in the middle
        public void EffectAt(SceneEffect kind, string marker, float seconds, bool hold)
        {
            var at = game.MarkerHere(marker, nameof(Op.Effect));
            // In a hurry an effect that passes is dropped; one that is held is lit, since the scene leaves it lit
            if (Skipping && !hold) return;
            var pos = OpenVec.Of(at.Pos);
            game.world.Life.EffectAt(kind, marker, new System.Numerics.Vector3((float)pos.X, (float)pos.Y, (float)pos.Z), seconds, hold);
            AudioManager.PlaySound(SceneEffects.SoundOf(kind), 0f);
        }

        public void StopEffectAt(string marker) => game.world.Life.StopEffectAt(marker);

        public float LookAt(string marker, float seconds)
        {
            var at = game.MarkerHere(marker, nameof(Op.LookAt));
            game.OpenLook = marker;
            // The orbit camera sent there (plan 32 · OW8), at once in a hurry; it comes home once the script has ended
            if (game.flow.Open is { } field) game.openCamera.LookAt(OpenVec.Of(at.Pos), OpenVec.Of(field.Player.Pos), Skipping ? 0 : seconds);
            // (A hurry waits for nothing: the camera is where it was sent at once)
            return Skipping ? 0f : seconds;
        }
    }
}
