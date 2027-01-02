using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;
using PokemonPlatinumEngine.UI.Kit;
using Raylib_cs;

namespace PokemonPlatinumEngine.Core;

/// <summary>How the open regions' little map is shown (the options' MINIMAP row): turning with the camera, held with north at its top, or not at all.</summary>
public enum MiniMapMode { Turning, NorthUp, Off }

/// <summary>
/// The little map of the open regions (2027-01-02; style guide, "Open world", "The little map"; rulings, "The little map"):
/// the land round the player as a relief model in the picture's corner (<see cref="MiniMap"/>), with what one looks for
/// pinned on it. It is the picture's alone: it reads the field and changes nothing, so nothing of it is saved, hashed or
/// in a recording but the press that makes it large. It stands while the field is the player's and steps aside for a talk,
/// a scene, a menu and a photograph. Nothing hidden is given away: what is pinned is what can be seen from where one
/// stands, and the buildings a town is known by.
/// </summary>
public partial class GameEngine
{
    private MiniMap? miniMap;

    /// <summary>How much of the map shows, how large it is between its two sizes, and how many metres of land its radius is: each eased.</summary>
    private float miniMapShown, miniMapLarge, miniMapReach;
    private bool miniMapWantsLarge;
    private OpenMap? miniMapOf;
    private Vector3? miniMapFeet;
    private float miniMapSpeed;
    private readonly OpenUnderRock miniMapRock = new();
    private readonly List<MiniMapPin> miniMapPins = new();
    private readonly List<OpenPerson> miniMapPeople = new();

    /// <summary>How far off somebody, a wild Pokémon or a ball on the ground is pinned, in metres: no further than they are seen.</summary>
    internal const float MiniMapSight = 70f;

    /// <summary>How far off the nearest Pokémon Center is still pointed at from the rim, in metres.</summary>
    private const float MiniMapCall = 700f;

    private bool MiniMapStands => flow.Open != null && flow.State == GameState.Overworld && Settings.MiniMap != MiniMapMode.Off
        && !flow.StartMenu.IsActive && !ScriptRunning && world.Camera.Bars <= 0f;

    /// <summary>The width the corner's other panels have: the picture's, less what the little map takes at its right.</summary>
    private int CornerWidth => VirtualWidth - (flow.Open != null ? (int)(ModernUi.MiniMapTakes(MiniMapRadiusNow) * miniMapShown) : 0);

    private float MiniMapRadiusNow => ModernUi.MiniMapRadius + (ModernUi.LargeMapRadius - ModernUi.MiniMapRadius) * miniMapLarge;

    /// <summary>The little map made large and small again (the Pokétch's button, which an open region has no other use for).</summary>
    private void TurnTheMiniMap()
    {
        if (Settings.MiniMap == MiniMapMode.Off) return;
        miniMapWantsLarge = !miniMapWantsLarge;
        AudioManager.PlaySound(miniMapWantsLarge ? "menu_open" : "menu_close");
    }

    /// <summary>The map drawn over the field's picture, in the 2D pass.</summary>
    private void DrawTheMiniMap()
    {
        float dt = openFrameSeconds;
        if (flow.Open is not { } open || OpenSceneShown is not { } scene)
        {
            (miniMapShown, miniMapOf) = (0f, null);
            return;
        }
        static float Toward(float from, float to, float rate, float seconds) => from + (to - from) * (1f - MathF.Exp(-rate * seconds));
        if (!ReferenceEquals(miniMapOf, open.Map))
        {
            miniMapOf = open.Map;
            miniMapReach = 0f;
            miniMapWantsLarge = false;
            miniMapLarge = 0f;
        }
        miniMapShown = MiniMapStands ? MathF.Min(1f, miniMapShown + dt * 4f) : MathF.Max(0f, miniMapShown - dt * 7f);
        miniMapLarge = Toward(miniMapLarge, miniMapWantsLarge ? 1f : 0f, 9f, dt);
        if (MathF.Abs(miniMapLarge - (miniMapWantsLarge ? 1f : 0f)) < 0.002f) miniMapLarge = miniMapWantsLarge ? 1f : 0f;
        if (miniMapShown <= 0f) return;

        bool riding = open.Player.Body.Mounted || open.Player.Body.Cycling;
        float moved = miniMapFeet is { } last && dt > 0f ? Vector3.Distance(last, scene.Feet) / dt : 0f;
        miniMapFeet = scene.Feet;
        miniMapSpeed = Toward(miniMapSpeed, MathF.Min(moved, 20f), 2.5f, dt);
        // (the rock over the player, not over the camera: the map is of where they stand)
        if (miniMapReach <= 0f) miniMapRock.Settle(open.Map.Ground, new OpenVec(scene.Feet.X, scene.Feet.Y + 1.2, scene.Feet.Z));
        else miniMapRock.Advance(open.Map.Ground, new OpenVec(scene.Feet.X, scene.Feet.Y + 1.2, scene.Feet.Z), dt);
        float under = (float)miniMapRock.Share;
        float wants = MiniMapView.ReachFor(miniMapSpeed, riding, under, false) * (1f + 1.1f * miniMapLarge);
        miniMapReach = miniMapReach <= 0f ? wants : Toward(miniMapReach, wants, 1.4f, dt);
        float look = (float)openCamera.Yaw;
        float up = Settings.MiniMap == MiniMapMode.NorthUp ? MathF.PI : look;
        var view = new MiniMapView(scene.Feet, up, miniMapReach);

        miniMap ??= new MiniMap();
        miniMap.Keep(open.Map, view, under);
        // It comes in from over the corner and settles
        float shown = miniMapShown * miniMapShown * (3f - 2f * miniMapShown);
        float radius = MiniMapRadiusNow * (0.86f + 0.14f * shown);
        var middle = ModernUi.MiniMapMiddle(VirtualWidth, MiniMapRadiusNow);
        var air = new MiniMapAir(scene.Hour, scene.Weather, under, FrameClock.Now, Accessibility.ReduceMotion, look);
        miniMap.Draw(middle, radius, view, air, shown);

        PinTheMiniMap(open, view);
        int minutes = (int)(((scene.Hour % 24f) + 24f) % 24f * 60f);
        ModernUi.MiniMapOver(middle, radius, miniMapPins, view.On(scene.Feet), view.Turn(scene.Yaw), view.Turn(MathF.PI), riding,
            PlayerIdentity.Fill(Data.LocalNames.PlaceShown(PlaceKey(), open.Map.AreaAt(open.Player.Pos)?.Name ?? open.Map.Name)), $"{minutes / 60}:{minutes % 60:00}", scene.Weather, scene.Hour is < 6f or > 19.5f, under > 0.5f, shown);
    }

    /// <summary>What is pinned on the map this frame, the least first.</summary>
    private void PinTheMiniMap(OpenField open, in MiniMapView view)
    {
        miniMapPins.Clear();
        var map = open.Map;
        var feet = view.Feet;
        var seen = view;
        float beat = Accessibility.ReduceMotion ? 0f : (float)(FrameClock.Now / 1.6 % 1.0) + 0.001f;
        const float Most = 0.86f;
        void Put(MiniMapPinKind kind, Vector3 at, float pulse = 0f, bool point = false)
        {
            var on = seen.On(at);
            var (held, outside) = MiniMapView.Within(on, Most);
            if (outside && !point) return;
            miniMapPins.Add(new MiniMapPin(kind, held, outside, pulse));
        }
        static Vector3 M(OpenPos p) => new(p.X / 1000f, p.Y / 1000f, p.Z / 1000f);
        float shows = view.Reach * 1.6f;

        foreach (var door in map.Doors)
        {
            var at = M(door.Shape.Base);
            if (MathF.Abs(at.X - feet.X) > shows || MathF.Abs(at.Z - feet.Z) > shows || MathF.Abs(at.Y - feet.Y) > 40f || !door.Open(flow.Story.Has)) continue;
            Put(MiniMapPinKind.Door, at);
        }
        foreach (var p in map.PeopleNear(open.Player.Pos, (int)(MiniMapSight * 1000f), miniMapPeople))
        {
            if (!p.Present) continue;
            var at = M(p.Pos);
            if (MathF.Abs(at.Y - feet.Y) > 18f) continue;
            if (p.Look == NPC.ItemBallType) Put(MiniMapPinKind.Item, at, beat);
            else if (WaitsToBattle(map, p)) Put(MiniMapPinKind.Trainer, at, beat);
            else Put(MiniMapPinKind.Person, at);
        }
        foreach (var wild in open.Wild.All)
        {
            var at = M(wild.Pos);
            if (Vector3.DistanceSquared(at, feet) > MiniMapSight * MiniMapSight) continue;
            bool after = wild.Mood == OpenWildMood.Charging;
            Put(after ? MiniMapPinKind.Noticed : MiniMapPinKind.Wild, at, after ? beat : 0f);
        }
        if (open.Follower is { } along) Put(MiniMapPinKind.Partner, M(along.Pos));

        // The places one looks for: those in view, and the nearest Pokémon Center pointed at from the rim
        Vector3? center = null;
        float nearest = MiniMapCall;
        foreach (var b in map.Buildings)
        {
            MiniMapPinKind? kind = b.Kind switch
            {
                BuildingKind.PokemonCenter => MiniMapPinKind.Center,
                BuildingKind.PokeMart => MiniMapPinKind.Mart,
                BuildingKind.Gym => MiniMapPinKind.Gym,
                BuildingKind.League => MiniMapPinKind.League,
                BuildingKind.Lab => MiniMapPinKind.Lab,
                _ => null
            };
            if (kind is not { } k) continue;
            var at = (M(b.Box.Min) + M(b.Box.Max)) / 2f;
            if (k == MiniMapPinKind.Center)
            {
                float far = Vector2.Distance(new Vector2(at.X, at.Z), new Vector2(feet.X, feet.Z));
                if (far < nearest) (nearest, center) = (far, at);
                continue;
            }
            Put(k, at);
        }
        if (center is { } c) Put(MiniMapPinKind.Center, c, point: true);
        miniMapPins.Sort((a, b) => a.Kind.CompareTo(b.Kind));
    }

    internal sealed partial class Driver
    {
        /// <summary>The little map's pages in view still to be painted.</summary>
        public int MiniMapWaiting => game.miniMap?.Waiting ?? 0;

        /// <summary>What the little map shows, in a line for a tool.</summary>
        public string MiniMapSays
        {
            get
            {
                if (game.miniMap is not { } m) return "no map";
                string kinds = string.Join(", ", game.miniMapPins.GroupBy(p => p.Kind).Select(g => $"{g.Count()} {g.Key}"));
                return $"{m.Painted} pages painted, {m.Waiting} to come, {game.miniMapReach:0} m to the rim, {game.miniMapPins.Count} pins ({kinds}), under rock {game.miniMapRock.Share:0.0}";
            }
        }
    }
}
