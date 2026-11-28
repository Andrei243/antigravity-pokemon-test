using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Graphics;

namespace PokemonPlatinumEngine.UI;

public enum KitCrossingPhase
{
    /// <summary>The body left stands on the stage, turning to face the eye.</summary>
    Stand,
    /// <summary>The light rises round it and it goes white.</summary>
    Gather,
    /// <summary>The two bodies' white shapes take turns, quicker and quicker, ending on the new.</summary>
    Change,
    /// <summary>The white falls off the new body.</summary>
    Reveal,
    /// <summary>The new body waves, the region's name under it.</summary>
    Settle,
    Done
}

/// <summary>What the crossing's scene looks like at this moment (a function of its phase and its clocks).</summary>
public readonly record struct KitCrossingLook(bool ShowsNew, float White, float Aura, float Glow, float Yaw, float Caption, bool Waving);

/// <summary>
/// The body between kits (plan 30, the user's note to decision 4; style guide, "Grown characters", "The body between
/// kits"): a crossing between a chibi region and a grown one shows the player's body changing from the kit left to the
/// kit arrived in, on the evolution scene's stage. Like <see cref="HeartOpeningScreen"/> it is a function of time and one
/// button (<see cref="Advance"/>, <see cref="Press"/>), so tests and the harness drive it without a keyboard, and it ends
/// by itself: nothing waits for a press.
/// </summary>
public sealed class KitCrossingScreen
{
    public const float StandTime = 1.0f, GatherTime = 1.0f, ChangeTime = 1.6f, RevealTime = 0.8f, SettleTime = 1.4f;
    public const float TotalTime = StandTime + GatherTime + ChangeTime + RevealTime + SettleTime;

    /// <summary>How long each turn of the change lasts before the next change (seven changes, old to new at the last).</summary>
    public static readonly float[] Turns = { 0.40f, 0.32f, 0.25f, 0.19f, 0.14f, 0.10f, 0.07f };

    /// <summary>How white a body goes at the height of the change, by the characters' flash.</summary>
    public const float FullWhite = 0.9f;

    /// <summary>How far the new body stands turned off the eye from the reveal on (w117: dead in front a grown figure read flat).</summary>
    public const float NewYaw = 0.3f;

    /// <summary>The figure's picture: how many tiles of the field it is tall, and the height its middle stands at.</summary>
    public const float ViewTiles = 2.2f, MiddleTiles = 1.0f;

    private float time, phaseTime;

    public KitCrossingPhase Phase { get; private set; } = KitCrossingPhase.Done;
    public bool IsActive => Phase != KitCrossingPhase.Done;

    /// <summary>The player's look in the kit left and in the kit arrived in (a look name, dressed).</summary>
    public string From { get; private set; } = "";
    public string To { get; private set; } = "";

    /// <summary>Whether the body grows (chibi to grown) or the other way.</summary>
    public bool Grows { get; private set; }

    /// <summary>The words under the new body: the region arrived in.</summary>
    public string Caption { get; private set; } = "";

    /// <summary>Seconds since the scene began.</summary>
    public float Time => time;

    public void Begin(string from, string to, bool grows, string caption)
    {
        From = from;
        To = to;
        Grows = grows;
        Caption = caption;
        time = 0f;
        Go(KitCrossingPhase.Stand);
    }

    private void Go(KitCrossingPhase phase)
    {
        Phase = phase;
        phaseTime = 0f;
    }

    /// <summary>Reads the button, then lets time pass.</summary>
    public void Update(float dt)
    {
        if (!IsActive) return;
        if (InputManager.IsActionPressed(GameAction.Confirm) || InputManager.IsActionPressed(GameAction.Cancel)) Press();
        Advance(dt);
    }

    public void Advance(float dt)
    {
        if (!IsActive) return;
        time += dt;
        phaseTime += dt;
        // A long frame may pass more than one phase
        for (int guard = 0; guard < 6 && IsActive; guard++)
        {
            float length = LengthOf(Phase);
            if (phaseTime < length) break;
            float over = phaseTime - length;
            var next = Phase + 1;
            Go(next);
            phaseTime = over;
            if (next == KitCrossingPhase.Gather) AudioManager.PlaySound("heal");
            else if (next == KitCrossingPhase.Reveal) AudioManager.PlaySound("levelup");
        }
    }

    /// <summary>The button: before the reveal, straight to it; during the reveal or the settle, the end.</summary>
    public void Press()
    {
        if (!IsActive) return;
        if (Phase < KitCrossingPhase.Reveal)
        {
            Go(KitCrossingPhase.Reveal);
            AudioManager.PlaySound("levelup");
        }
        else Go(KitCrossingPhase.Done);
    }

    public static float LengthOf(KitCrossingPhase phase) => phase switch
    {
        KitCrossingPhase.Stand => StandTime,
        KitCrossingPhase.Gather => GatherTime,
        KitCrossingPhase.Change => ChangeTime,
        KitCrossingPhase.Reveal => RevealTime,
        KitCrossingPhase.Settle => SettleTime,
        _ => 0f
    };

    /// <summary>Whether the new body's shape shows at this time into the change: the turns alternate from the old.</summary>
    public static bool NewAt(float changeTime)
    {
        float t = 0f;
        bool shown = false;
        foreach (float turn in Turns)
        {
            t += turn;
            if (changeTime < t) return shown;
            shown = !shown;
        }
        return shown;
    }

    public KitCrossingLook Look()
    {
        float t = phaseTime;
        return Phase switch
        {
            KitCrossingPhase.Stand => new(false, 0f, 0f, 0.12f, 0.6f * (1f - Smooth(t / StandTime)), 0f, false),
            KitCrossingPhase.Gather => new(false, FullWhite * Smooth(t / GatherTime), Smooth(t / GatherTime), 0.12f + 0.3f * Smooth(t / GatherTime), 0f, 0f, false),
            KitCrossingPhase.Change => new(Core.Accessibility.ReduceFlashes ? t >= ChangeTime / 2f : NewAt(t), FullWhite, 0.85f + 0.15f * MathF.Sin(t * MathF.PI * 2f), 0.42f, 0f, 0f, false),
            KitCrossingPhase.Reveal => new(true, FullWhite * (1f - Smooth(t / RevealTime)), 1f - Smooth(t / RevealTime),
                0.42f + 0.35f * MathF.Sin(Math.Clamp(t / RevealTime, 0f, 1f) * MathF.PI), NewYaw, 0f, false),
            KitCrossingPhase.Settle => new(true, 0f, 0f, 0.38f, NewYaw, Smooth(t / 0.5f), true),
            _ => new(true, 0f, 0f, 0.38f, NewYaw, 1f, false)
        };
    }

    /// <summary>Seconds into the settle, for the wave.</summary>
    public float SettleSeconds => Phase == KitCrossingPhase.Settle ? phaseTime : 0f;

    private static float Smooth(float u)
    {
        u = Math.Clamp(u, 0f, 1f);
        return u * u * (3f - 2f * u);
    }

    // ------------------------------------------------------------------ drawing

    private const int PictureWidth = 960, PictureHeight = 1200;
    private RenderTexture2D picture;
    private bool pictureLoaded;

    /// <summary>Renders the body of this moment offscreen. Call outside any other texture mode.</summary>
    internal void Render(RenderContext context)
    {
        // Drawn on after its end too, as the picture closes over it (the closing fade shows the last moment, not black)
        if (To.Length == 0) return;
        context.EnsureLoaded();
        if (!pictureLoaded)
        {
            picture = Gpu.Target(PictureWidth, PictureHeight, "ui");
            Raylib.SetTextureFilter(picture.Texture, TextureFilter.Bilinear);
            pictureLoaded = true;
        }
        var look = Look();
        var pose = new CharacterPose { Time = time, Blink = (time + 0.6f) % 3.3f < 0.12f };
        if (look.Waving && SettleSeconds < CharacterAnimation.Duration(Emote.Wave)) (pose.Emote, pose.EmoteTime) = (Emote.Wave, SettleSeconds);
        // Both kits framed in the field's own units, so the grown body stands taller than the chibi one on the same floor
        // (the ortho picture is wider than tall by the target's shape; its height is what is fixed)
        CharacterStudio.Render(context, look.ShowsNew ? To : From, picture, pose, look.Yaw, ViewTiles, MiddleTiles,
            look.White > 0.005f ? (Color.White, look.White) : null, worldUnits: true);
    }

    public void Draw(int sw, int sh)
    {
        if (To.Length == 0) return;
        ModernUi.DrawKitCrossing(sw, sh, this, Look(), pictureLoaded ? picture.Texture : null);
    }
}
