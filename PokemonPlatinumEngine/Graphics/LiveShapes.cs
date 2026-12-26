using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle.Live;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A move's shape on the ground of a battle in real time (plan 49 · LB4; style guide, "A battle in real time", "The
/// filling glow"): an outline in its type's dark tone, and a glow that fills it from its user outward and reaches its far
/// edge as the move lands. While its user only gets ready the outline alone is there, dashed and turning. Drawn with the
/// default shader inside the scene's pass, under everybody.
/// </summary>
internal static class LiveShapes
{
    /// <summary>How high over the disc the outline, the glow and its bright front lie, so that none fights another for a pixel.</summary>
    private const float Ground = 0.03f, Layer = 0.004f;

    /// <summary>An outline's width and a dash's length, in metres.</summary>
    private const float Line = 0.06f, Dash = 0.34f;

    public static void Draw(LiveShapeShown shown, float time)
    {
        if (shown.Left <= 0f) return;
        var act = shown.Act;
        var col = MoveFx.ColorsOf(act.Move.Type);
        Color A(Color c, float alpha) => c with { A = (byte)(255f * Math.Clamp(alpha * shown.Left, 0f, 1f)) };
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Rlgl.SetTexture(0);
        // A line under the dark one, so that the shape reads on ground of its own colour: pale round the player's own, red round one to get out of
        bool theirs = act.Who.Side == Battle.BattleSide.Enemy;
        Outline(act, Line * (theirs ? 2.6f : 2.1f), A(theirs ? Danger : col.Light, theirs ? 0.8f : 0.55f), Ground, null);
        if (shown.GettingReady) Outline(act, Line * 1.4f, A(col.Dark, 0.9f), Ground + Layer, time);
        else
        {
            Outline(act, Line, A(col.Dark, 0.85f), Ground + Layer, null);
            float done = MathF.Max(0.02f, shown.Filled);
            Fill(act, 0f, done, A(col.Main, 0.3f), A(col.Main, 0.78f), Ground + Layer * 2f);
            // The front of it, bright, where it has come to
            Fill(act, MathF.Max(0f, done - 0.05f), done, A(col.Light, 0.35f), A(col.Light, 0.98f), Ground + Layer * 3f);
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    private static readonly Color Danger = new(226, 48, 52, 255);

    private static bool Straight(LiveAct act) => act.Shape.Shape is LiveShape.Strike or LiveShape.Line;

    private static void Corner(Vector3 p, Color c)
    {
        Rlgl.Color4ub(c.R, c.G, c.B, c.A);
        Rlgl.Vertex3f(p.X, p.Y, p.Z);
    }

    private static void Four(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color ab, Color cd)
    {
        Rlgl.CheckRenderBatchLimit(4);
        Rlgl.Begin(DrawMode.Quads);
        Corner(a, ab); Corner(b, ab); Corner(c, cd); Corner(d, cd);
        Rlgl.End();
    }

    /// <summary>The part of a shape between two shares of its way out, its colour easing from one to the other.</summary>
    private static void Fill(LiveAct act, float from, float to, Color near, Color far, float y)
    {
        int across = Straight(act) ? 1 : 72;
        const int along = 6;
        Color At(int i)
        {
            float t = i / (float)along;
            return PixelCanvas.Mix(near with { A = 255 }, far with { A = 255 }, t) with { A = (byte)(near.A + (far.A - near.A) * t) };
        }
        var up = Vector3.UnitY * y;
        for (int i = 0; i < along; i++)
        {
            float u0 = from + (to - from) * i / along, u1 = from + (to - from) * (i + 1) / along;
            for (int k = 0; k < across; k++)
            {
                float v0 = k / (float)across, v1 = (k + 1) / (float)across;
                Four(LiveView.PointOf(act, u0, v0) + up, LiveView.PointOf(act, u0, v1) + up, LiveView.PointOf(act, u1, v1) + up, LiveView.PointOf(act, u1, v0) + up, At(i), At(i + 1));
            }
        }
    }

    private static void Outline(LiveAct act, float width, Color c, float y, float? dashesAt)
    {
        var points = new List<Vector3>();
        if (Straight(act))
        {
            Vector3[] corners = { LiveView.PointOf(act, 0, 0), LiveView.PointOf(act, 1, 0), LiveView.PointOf(act, 1, 1), LiveView.PointOf(act, 0, 1) };
            for (int i = 0; i < 4; i++)
            {
                var (p, q) = (corners[i], corners[(i + 1) % 4]);
                int n = dashesAt == null ? 1 : Math.Max(1, (int)MathF.Round(Vector3.Distance(p, q) / Dash));
                for (int k = 0; k < n; k++) points.Add(Vector3.Lerp(p, q, k / (float)n));
            }
        }
        else
        {
            int n = Math.Max(24, (int)MathF.Round(MathF.Tau * act.Shape.Half / 100f / (dashesAt == null ? 0.12f : Dash)));
            for (int i = 0; i < n; i++) points.Add(LiveView.PointOf(act, 1, i / (float)n));
        }
        float run = dashesAt is { } time ? time * 1.6f % 1f : 0f;
        for (int i = 0; i < points.Count; i++)
        {
            var (p, q) = (points[i] + Vector3.UnitY * y, points[(i + 1) % points.Count] + Vector3.UnitY * y);
            // (a band's corners close; a circle's many pieces only meet, or each overlap would show through)
            if (dashesAt == null) Stroke(p, q, width, c, Straight(act) ? width / 2f : 0.002f);
            else Stroke(Vector3.Lerp(p, q, run * 0.45f), Vector3.Lerp(p, q, run * 0.45f + 0.55f), width, c, 0f);
        }
    }

    /// <summary>A line lying on the ground, run on past its ends so that corners close.</summary>
    private static void Stroke(Vector3 p, Vector3 q, float width, Color c, float past)
    {
        var way = q - p;
        if (way.LengthSquared() < 1e-8f) return;
        way = Vector3.Normalize(way);
        var side = new Vector3(way.Z, 0, -way.X) * width / 2f;
        p -= way * past;
        q += way * past;
        Four(p - side, p + side, q + side, q - side, c, c);
    }
}
