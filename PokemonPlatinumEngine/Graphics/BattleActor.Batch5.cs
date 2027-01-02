using System;
using System.Numerics;
using PokemonPlatinumEngine.Battle;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What the fifth batch adds to the bodies (plan 50 · IP9): a foe thrown up by the ground, tripped or held in the air, and a user that rises.</summary>
internal sealed partial class BattleActor
{
    /// <summary>A blow as its batch has it: what breaks out of the ground throws its foe up, a knot of grass trips it.</summary>
    private static Struck AsStaged(Struck blow, LandStage? stage) =>
        stage is { Heaves: > 0f } ? blow with { Up = stage.Heaves, Metres = blow.Metres * 0.5f, Jolt = 0f } : stage is { Trips: true } ? blow with { Trips = true, Metres = 0.15f } : blow;

    /// <summary>A foe a pose lifts off the ground: a blow that hurts nobody.</summary>
    private void Lifted(BodyAct act, LandStage? stage)
    {
        if (stage is not { Floats: > 0f }) return;
        int foe = I(Other(act.Side));
        (struckBefore[foe], struck[foe]) = (struck[foe], new Struck(act.Blow, 0f, 0f, 0f, 0f, 0f, Toward(act.Side), act.Seed) { Floats = stage.Floats });
    }

    /// <summary>Whether a foe is being lifted or tripped, which is all that happens to it then.</summary>
    private static bool LiftedOrTripped(Struck blow, ActorSize me, float since, ref ActorBody body)
    {
        if (blow.Floats > 0f)
        {
            float up = Smooth(0f, 0.34f, since) * (1f - Smooth(0.6f, GiveWay, since));
            body.Feet += Vector3.UnitY * (blow.Floats * up);
            body.Airborne |= up > 0.02f;
            body.Roll += 0.22f * up * MathF.Sin(since * 9f);
            return true;
        }
        if (!blow.Trips) return false;
        // Its feet are held: down on its face, a moment there, and up
        float down = Smooth(0.02f, 0.24f, since) * (1f - Smooth(0.5f, GiveWay, since));
        body.Pitch += 1.15f * down;
        body.Feet -= blow.Way * (0.25f * me.Tall * down);
        body.Crouch = MathF.Max(body.Crouch, 0.5f * down);
        // (what lies down is no foot's business)
        body.Airborne |= down > 0.3f;
        return true;
    }

    /// <summary>Where the effects have a body's feet: where they are, but for one thrown up by what stands in the ground under it, which stays there (the pledges' columns).</summary>
    public Vector3 Rooted(BattleSide side, float time, Vector3 feet) => ActOf(Other(side), time) is { Stage.Heaves: > 0f } ? feet with { Y = HomeOf(side).Y } : feet;

    /// <summary>One whose pose takes it off the ground.</summary>
    private static void Rises(BodyAct act, ActorSize me, float t, ref ActorBody body)
    {
        if (act.Stage is not { Hovers: true } || act.Way != ActWay.Self) return;
        float up = Smooth(0.05f, 0.45f, t) * (1f - Smooth(0.8f, 1.18f, t));
        body.Feet += Vector3.UnitY * (up * (0.3f * MathF.Min(2f, me.Tall) + 0.05f * MathF.Sin(t * 11f)));
        body.Airborne |= up > 0.02f;
    }
}
