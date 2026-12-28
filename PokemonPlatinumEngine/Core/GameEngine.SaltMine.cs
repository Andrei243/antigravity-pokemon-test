using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Salina Ocnei's set pieces in the game (plan 46 · CP22, the second sitting; <see cref="SaltMine"/>; rulings,
/// "Carpathia's caves"): the boat that carries the player over the salt lake, the lift the Stillers go up by, and the
/// great wheel. A script's <c>anim boat</c> and <c>anim lift</c> play them in the open map's mine and nowhere else; they
/// are the picture's alone, timed by the frame's clock, and the player's body stands where the script left it until the
/// script puts it down on the far shore.
/// </summary>
public partial class GameEngine
{
    // The piece playing and when it began, and how many of its sounds have been heard
    private (SetPiece Piece, double Born)? minePiece;
    private int mineHeard;

    private bool InTheSaltMine => flow.Open is { } open && open.Map.AreaAt(open.Player.Pos)?.Key == SaltMine.Area;

    /// <summary>Plays a piece of the mine's and says how long its script waits: nothing anywhere else.</summary>
    private float PlayMinePiece(SetPiece piece)
    {
        if (!InTheSaltMine) return 0f;
        minePiece = (piece, FrameClock.Now);
        mineHeard = 0;
        return SetPieces.Length(piece, 0);
    }

    /// <summary>The piece playing and its age; null once it is over.</summary>
    private (SetPiece Piece, float Age)? MinePieceNow()
    {
        if (minePiece is not { } p) return null;
        float age = (float)(FrameClock.Now - p.Born), length = SetPieces.Length(p.Piece, 0);
        if (age >= 0f && age < length) return (p.Piece, age);
        // The boat stays where it came to, with whoever is aboard, until its script has the dark over it and says where it lies
        bool there = flow.Story.Has(SaltMine.BoatWestFlag) == (p.Piece == SetPiece.BoatWest);
        if (p.Piece != SetPiece.MineLift && !there && age < length + 3f) return (p.Piece, age);
        // and the cage hangs where it jammed, the two still in it, until the scene has them gone
        if (p.Piece == SetPiece.MineLift && age >= length && ScriptRunning && !flow.Story.Has(SaltMine.GoneFlag)) return (p.Piece, age);
        minePiece = null;
        return null;
    }

    /// <summary>A frame of the mine's pieces: what they are heard to do, each once.</summary>
    private void HearTheMine()
    {
        if (MinePieceNow() is not { } now) return;
        int k = 0;
        foreach (var cue in SetPieces.Cues(now.Piece, 0))
        {
            if (k++ < mineHeard || cue.At > now.Age) continue;
            mineHeard = k;
            if (cue.Sound != null) AudioManager.PlaySound(cue.Sound);
        }
    }

    /// <summary>The boat's frame and whether it is being rowed with the player aboard; null away from the mine.</summary>
    private (Matrix4x4 Root, float Stroke, bool Rowed)? SaltBoatNow()
    {
        if (!InTheSaltMine) return null;
        float t = (float)(FrameClock.Now % 3600.0);
        double x, z, yaw, stroke = 0;
        bool rowed = false;
        if (MinePieceNow() is { Piece: SetPiece.BoatWest or SetPiece.BoatEast } ride)
        {
            (x, z, yaw, stroke) = SaltMine.Crossing(MathF.Min(ride.Age, SaltMine.CrossSeconds), ride.Piece == SetPiece.BoatWest);
            rowed = true;
        }
        else (x, z, yaw) = SaltMine.Moored(flow.Story.Has(SaltMine.BoatWestFlag));
        var root = Matrix4x4.CreateRotationZ(0.014f * MathF.Sin(t * 1.1f)) * Matrix4x4.CreateRotationX(0.010f * MathF.Sin(t * 0.83f)) * Matrix4x4.CreateRotationY((float)yaw)
            * Matrix4x4.CreateTranslation((float)x, (float)SaltMine.Water + 0.012f * MathF.Sin(t * 1.4f), (float)z);
        return (root, (float)stroke, rowed);
    }

    /// <summary>Where the player is seen: aboard while the boat carries them, else where they stand.</summary>
    private OpenVec AboardTheSaltBoat(OpenVec feet)
    {
        if (IsHeadless || SaltBoatNow() is not { Rowed: true } boat) return feet;
        var at = Vector3.Transform(new Vector3(0, OpenThings.SaltBoatFloor, OpenThings.Passenger), boat.Root);
        return new OpenVec(at.X, at.Y, at.Z);
    }

    /// <summary>The passenger sitting in the boat's stern: the root it was given on the shore, or in a headless game.</summary>
    private Matrix4x4? PassengerOfTheSaltBoat(ref CharacterPose pose, Matrix4x4? root)
    {
        if (IsHeadless || SaltBoatNow() is not { Rowed: true } boat) return root;
        float scale = CharacterModels.TryGet(OpenPlayerLook, renderContext.Shaders) is { } rig ? rig.Scale : 1f;
        pose.Stance = Overworld.Stance.Sit;
        pose.Seat = (OpenThings.SaltBoatSeat - OpenThings.SaltBoatFloor) / scale;
        pose.Running = false;
        pose.RunBlend = 0f;
        pose.WalkBlend = 0f;
        return Matrix4x4.CreateTranslation(0, OpenThings.SaltBoatFloor, OpenThings.Passenger) * boat.Root;
    }

    private static string BoatmanLook => CharacterStyle.InKit(CharacterStyles.Default.CharacterFor("old_man"), CharacterKit.Grown);
    private static string LiftStillerLook => CharacterStyle.InKit(CharacterStyles.Default.CharacterFor("stiller"), CharacterKit.Grown);

    /// <summary>The boatman at his oars while he rows, and the two Stillers in the cage while it climbs (<see cref="GatherOpenFigures"/>).</summary>
    private void GatherMineFigures()
    {
        if (IsHeadless || MinePieceNow() is not { } now) return;
        if (now.Piece == SetPiece.MineLift)
        {
            float y = (float)SaltMine.Cage(now.Age) + 0.06f;
            foreach (var (key, x, z, yaw) in new[] { ("lift:1", -0.32f, 0.12f, 0.25f), ("lift:2", 0.34f, -0.18f, -0.35f) })
                openFigures.Add(new OpenFigure(OpenFigureKind.Person, key, LiftStillerLook, new Vector3((float)SaltMine.Lift.X + x, y, (float)SaltMine.Lift.Z + z), yaw));
            return;
        }
        if (SaltBoatNow() is not { Rowed: true } boat) return;
        // (his back to the bow, as a rower's is)
        var at = Vector3.Transform(new Vector3(0, OpenThings.SaltBoatFloor, OpenThings.Rower), boat.Root);
        var ahead = Vector3.TransformNormal(Vector3.UnitZ, boat.Root);
        openFigures.Add(new OpenFigure(OpenFigureKind.Person, "salt boatman", BoatmanLook, at, MathF.Atan2(-ahead.X, -ahead.Z))
        {
            Posed = Overworld.Stance.Sit, Seat = OpenThings.SaltBoatSeat - OpenThings.SaltBoatFloor
        });
    }

    /// <summary>The boat, the lift's cage and the wheel, for whoever is in the mine.</summary>
    private void TheMinesThings()
    {
        if (SaltBoatNow() is not { } boat) return;
        OpenThings.SaltBoat(openThings, boat.Root, boat.Stroke);
        bool gone = flow.Story.Has(SaltMine.GoneFlag);
        double cage = MinePieceNow() is { Piece: SetPiece.MineLift } climb ? SaltMine.Cage(climb.Age) : gone ? SaltMine.CageStuck : SaltMine.CageFoot;
        OpenThings.MineCage(openThings, new Vector3((float)SaltMine.Lift.X, (float)cage, (float)SaltMine.Lift.Z), (float)SaltMine.ShaftTop);
        var w = SaltMine.Wheel;
        OpenThings.MineWheel(openThings, new Vector3((float)w.X, (float)w.Y, (float)w.Z), SaltMine.WheelTurn(FrameClock.Now, gone), gone);
    }
}
