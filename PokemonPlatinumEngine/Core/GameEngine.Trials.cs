using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core.Diagnostics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Carpathia's trials in the open field (plan 46 · CP21; rulings, "Carpathia's trials in the open"): Vasile's round-up
/// (<see cref="FlockDrive"/>). A Leader's script puts the player on the trial's marker and sets its variable to under
/// way; the field begins it on its next frame, steps it after the player's every tick, and starts its won or lost script
/// at its end. While one is under way the field is the trial's: no wild Pokémon is met, no trainer looks, no trigger or
/// door is crossed, nobody is spoken to, the mount stays away and the game isn't saved; the Menu button gives it up.
/// </summary>
public partial class GameEngine
{
    private FlockDrive? flock;

    // What the picture shows of it: the drive itself, and once it is over the lambs where they stand while its end is told
    private FlockDrive? flockSeen;

    /// <summary>Whether a trial has the open field now.</summary>
    private bool TrialUnderWay => flock != null;

    /// <summary>A trial its Leader's script has set under way, begun: the field's wild Pokémon gone from it, its looks asked for.</summary>
    private void BeginATrial(OpenField field)
    {
        if (TrialUnderWay || flow.Story.Var(FlockDrive.Var) != FlockDrive.Under) return;
        flockSeen = flock = new FlockDrive(field.Map.Ground);
        field.Wild.Clear();
        Log.Info($"Vasile's round-up begins: {FlockDrive.Count} lambs, {FlockDrive.Seconds} s.");
        if (IsHeadless) return;
        PokemonModels.Request(FlockDrive.Species);
        PokemonModels.Request(CartPony);
        CharacterModels.Preload(new[] { DroverLook });
    }

    /// <summary>A trial's frame before its ticks: the Menu button gives it up.</summary>
    private void KeepTheTrial()
    {
        if (!InputManager.IsActionPressed(GameAction.Menu)) return;
        flock?.GiveUp();
    }

    /// <summary>
    /// The open field's frame under a trial: the player walked by the stick as ever, the trial stepped after every tick,
    /// and nothing else of the field asked.
    /// </summary>
    private void RunTheTrial(OpenField field, float dt)
    {
        field.PeopleMayWander = !PeopleStayPut;
        field.WildMayAct = false;
        LetTheOpenPeopleGo(field);
        var stick = InputManager.GetStick();
        bool run = InputManager.IsActionDown(GameAction.Run) != Settings.Autorun;
        var input = new OpenInput(stick.X, stick.Y, run);
        field.Run(dt, _ => input, TrialTick);
        // (what is crossed under a trial is no crossing once it is over)
        openCrossings.Settle(field.Map, field.Player.Pos);
        ComeToTheOpenArea(field);
    }

    /// <summary>A tick of the trial after the player's; true at its end, which starts its script and ends the frame's walking.</summary>
    private bool TrialTick(OpenField field)
    {
        if (flock is not { } drive) return false;
        var at = field.Player.Pos;
        // (running is what the feet do, not what the button says: a stick at rest runs at nobody)
        double pace = Math.Sqrt(at.GroundDistanceSquared(field.Player.Before)) / OpenPos.PerMetre * OpenClock.TicksPerSecond;
        drive.Tick(at, pace > (OpenBody.WalkSpeed + OpenBody.RunSpeed) / 2);
        if (drive.CameHome) { if (PokemonDatabase.Get(FlockDrive.Species) is { } lamb) AudioManager.PlayCry(lamb); }
        if (drive.Startled) AudioManager.PlaySound("exclaim");
        if (!drive.Over) return false;
        flock = null;
        Log.Info($"Vasile's round-up ends {(drive.Won ? "won" : "lost")}: {drive.Home} home, {drive.SecondsLeft} s left.");
        StartScript(drive.Won ? FlockDrive.WonScript : FlockDrive.LostScript, file: FlockDrive.File);
        return true;
    }

    /// <summary>
    /// No trial under way: a field begun or a save taken up. One that was is nothing begun, since none is ever saved: its
    /// Leader gives it again.
    /// </summary>
    private void ForgetTheTrial()
    {
        flock = flockSeen = null;
        if (flow.Story.Var(FlockDrive.Var) == FlockDrive.Under) flow.Story.SetVar(FlockDrive.Var, 0);
    }

    // ------------------------------------------------------------------ the picture

    private const string CartPony = "Hutulmare";
    private static string DroverLook => CharacterStyle.InKit(CharacterStyles.Default.CharacterFor("shepherd"), CharacterKit.Grown);

    private readonly List<OpenThingDraw> openThings = new();

    /// <summary>The trial's figures (<see cref="GatherOpenFigures"/>): the lambs, and each cart's pony and the drover who walks beside it.</summary>
    private void GatherTrialFigures()
    {
        if (!TrialUnderWay && !ScriptRunning) flockSeen = null;
        if (flockSeen is not { } drive) return;
        foreach (var lamb in drive.Lambs)
            openFigures.Add(new OpenFigure(OpenFigureKind.Pokemon, "flock:" + lamb.Id, FlockDrive.Species, Feet(lamb.Pos), (float)OpenYaw.Radians(lamb.Yaw),
                lamb.Bolting > FlockDrive.BoltTicks * 2 / 3, HeightOf(FlockDrive.Species)));
        for (int i = 0; i < drive.Carts.Count; i++)
        {
            var cart = drive.Carts[i];
            float yaw = (float)OpenYaw.Radians(cart.Yaw);
            var pony = Feet(cart.Pony);
            openFigures.Add(new OpenFigure(OpenFigureKind.Pokemon, "cart:" + i, CartPony, pony, yaw, Height: HeightOf(CartPony)));
            // (at the pony's head, on its left, on the ground as the pony has it)
            var beside = pony + new Vector3(MathF.Cos(yaw), 0, -MathF.Sin(yaw)) * 0.95f;
            openFigures.Add(new OpenFigure(OpenFigureKind.Person, "drover:" + i, DroverLook, beside, yaw));
        }
    }

    /// <summary>The trial's things (<see cref="OpenScene.Things"/>): the carts; null while there are none.</summary>
    private IReadOnlyList<OpenThingDraw>? OpenThingsNow()
    {
        openThings.Clear();
        if (IsHeadless) return null;
        if (flockSeen is { } drive)
            foreach (var cart in drive.Carts) OpenThings.Cart(openThings, Feet(cart.Wagon), Feet(cart.Pony), (float)cart.Rolled);
        return openThings.Count == 0 ? null : openThings;
    }

    /// <summary>The trial's corner: how far it has come, and its clock.</summary>
    private void DrawTheTrial()
    {
        if (flow.Open == null) return;
        if (flock is { } drive) ModernUi.TrialCount(VirtualWidth, Text.Of("field.trial.fold"), drive.Home, FlockDrive.Count, drive.SecondsLeft);
    }

    internal sealed partial class Driver
    {
        /// <summary>Vasile's round-up under way (plan 46 · CP21), or null.</summary>
        public FlockDrive? Flock => game.flock;
    }
}
