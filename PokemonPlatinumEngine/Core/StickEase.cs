using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// What the stick is eased for (<see cref="StickEase"/>): whether the body walks on its own feet or is carried by a mount or
/// a bike, its paces at a full tilt without and with the run button, metres a second, and the way it faces (radians, nought
/// south, as the rules have it).
/// </summary>
internal readonly record struct StickBody(bool Carried, double Pace, double RunPace, double Yaw);

/// <summary>
/// A body's weight, felt in the stick (rulings, "A body's weight in the open regions"; 2027-01-02): the open rules take a
/// body from standing to its full pace in one tick, stop it in one and face it any way at once, and whoever moved so looked
/// like a figure pushed about, however well they stepped. So the game's own window hands the rules a stick that gathers and
/// lets go: a walker comes to their pace and stops over a step, a mount gathers over a few strides and turns in an arc. As
/// the camera's turn is (<see cref="CameraSteering"/>), it is done before the frame is kept, so the rules, the hash, a
/// recording and a replay know nothing of it, and a tool's or a test's frames are what they were. GPU-free.
/// </summary>
internal sealed class StickEase
{
    /// <summary>How fast a walker comes to a pace and lets it go, metres a second squared: a run in a third of a second.</summary>
    public const float Gathers = 15f, LetsGo = 20f;

    /// <summary>The same for a mount: its canter in two thirds of a second, and a gallop pulled up in a little less.</summary>
    public const float MountGathers = 8.5f, MountLetsGo = 14f;

    /// <summary>How fast a mount turns, radians a second: all but standing, and at a full gallop.</summary>
    public const float TurnsStanding = 7.5f, TurnsGalloping = 2.7f;

    /// <summary>Turned away from by more than this, a mount is held in until it has come round.</summary>
    public const float HeldInFrom = 1.1f;

    /// <summary>Under this tilt (of 127) a stick being let go is let go whole: any less and its way would be read in coarse steps.</summary>
    public const int Least = 10;

    private Vector2 velocity;

    /// <summary>The velocity the stick stands for now, metres a second (x east, y south).</summary>
    public Vector2 Velocity => velocity;

    /// <summary>Nothing under way: a script, a door or a menu has had the body since.</summary>
    public void Reset() => velocity = Vector2.Zero;

    /// <summary>The frame as the rules are to have it: its stick eased from the last one's toward what is pressed.</summary>
    public ActionFrame Next(ActionFrame frame, float dt, in StickBody body)
    {
        dt = Math.Clamp(dt, 0f, 0.1f);
        var stick = InputManager.StickOf(frame);
        var asked = new Vector2(stick.X, stick.Y);
        float tilt = MathF.Min(1f, asked.Length());
        bool run = frame.IsDown(GameAction.Run);
        float wanted = tilt > 0.02f ? tilt * (float)(run ? body.RunPace : body.Pace) : 0f;
        var way = wanted > 0f ? Vector2.Normalize(asked) : Vector2.Zero;
        velocity = body.Carried ? Ridden(way, wanted, dt, body) : Walked(way * wanted, dt);

        float speed = velocity.Length();
        // (the run button is held for the rules for as long as the body goes faster than it walks)
        bool runs = run && body.RunPace > body.Pace || speed > body.Pace * 1.001;
        float share = speed / (float)(runs ? body.RunPace : body.Pace) * StickReader.FullTilt;
        if (wanted <= 0f && share < Least) velocity = Vector2.Zero;
        if (velocity == Vector2.Zero) return frame with { MoveX = 0, MoveY = 0 };
        // (a start is pushed at least as far as the rules take for a stick that is held)
        var held = velocity / speed * Math.Clamp(share, Least, StickReader.FullTilt);
        uint bit = 1u << (int)GameAction.Run;
        return frame with { Down = runs ? frame.Down | bit : frame.Down & ~bit, MoveX = (sbyte)MathF.Round(held.X), MoveY = (sbyte)MathF.Round(held.Y) };
    }

    private Vector2 Walked(Vector2 wanted, float dt)
    {
        var off = wanted - velocity;
        float most = (wanted.LengthSquared() >= velocity.LengthSquared() && Vector2.Dot(wanted, velocity) >= 0f ? Gathers : LetsGo) * dt;
        return off.Length() <= most ? wanted : velocity + Vector2.Normalize(off) * most;
    }

    private Vector2 Ridden(Vector2 way, float wanted, float dt, in StickBody body)
    {
        float speed = velocity.Length();
        float heading = speed > 0.05f ? MathF.Atan2(velocity.X, velocity.Y) : (float)body.Yaw;
        if (wanted > 0f)
        {
            float off = MathF.IEEERemainder(MathF.Atan2(way.X, way.Y) - heading, MathF.Tau);
            float turns = TurnsStanding + (TurnsGalloping - TurnsStanding) * Math.Clamp(speed / 11f, 0f, 1f);
            heading += Math.Clamp(off, -turns * dt, turns * dt);
            float away = MathF.Abs(off);
            if (away > HeldInFrom) wanted = MathF.Min(wanted, 1.2f + 2.4f * MathF.Max(0f, 1f - (away - HeldInFrom) / 1.2f));
        }
        float most = (wanted > speed ? MountGathers : MountLetsGo) * dt;
        speed += Math.Clamp(wanted - speed, -most, most);
        return new Vector2(MathF.Sin(heading), MathF.Cos(heading)) * speed;
    }
}
