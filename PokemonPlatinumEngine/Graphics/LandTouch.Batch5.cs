using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What the land does about the fifth batch's moves (plan 50 · IP9): what is hurled over it, what lands in it and what breaks out of it.</summary>
internal sealed partial class LandTouch
{
    private readonly record struct Flung(Hurled What, Vector3 From, Vector3 Hit, float Lands, float Takes, float Size, float Turn, int Seed, PokemonType Type);

    private readonly List<Flung> flung = new();

    /// <summary>How long what stands in the ground stands there before it goes down into it, seconds.</summary>
    public const float StandsFor = 6f;

    private void ActedMore(BodyAct act, Vector3 home, Vector3 foeHome, Vector3 toward, Vector3 across, ActorSize me, ActorSize foe)
    {
        if (act.Stage is not { } stage) return;
        int seed = act.Seed;
        var spot = act.Lands ? foeHome : foeHome + across * (1.2f + foe.HalfWidth);
        if (stage.Hurls is { } what)
        {
            int count = what.Count > 0 ? what.Count : act.Blows;
            for (int i = 0; i < count; i++)
            {
                float a = i * 2.399f + Rand(seed, 0, 161) * MathF.Tau, far = i == 0 || what.Count == 0 ? 0f : what.Round * (0.45f + 0.55f * Rand(seed, i, 162));
                var hit = spot + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * far;
                float lands = act.Blow + (what.Count == 0 ? i * act.Between : i == 0 ? 0f : (what.Falls ? 0.45f : 0.16f) * (Rand(seed, i, 163) - 0.45f));
                float size = what.Size * (i == 0 ? 1f : 0.75f + 0.4f * Rand(seed, i, 164)), takes = what.Falls ? 0.5f : what.Bowls ? 0.42f : 0.38f;
                var from = what.Falls ? hit - toward * 3f + Vector3.UnitY * (6.5f + 1.5f * Rand(seed, i, 165)) : home + toward * (me.Reach * 0.6f + (what.Bowls ? 0.3f : 0f)) + Vector3.UnitY * (what.Bowls ? 0f : me.Tall * 0.7f);
                var on = OnLand(hit);
                // (one thrown strikes the body, not the ground under it)
                if (!what.Falls && !what.Bowls && act.Lands) on.Y += foe.Tall * 0.4f;
                Room(flung, 40);
                flung.Add(new Flung(what, frame.World(from), on, lands, takes, size, Rand(seed, i, 166) * MathF.Tau, seed + i * 7, act.Type));
                if (what.Falls) Thud(hit, lands, 0.35f * size + 0.2f, seed + 170 + i, 5, 1f);
                if (what.Bowls) for (int k = 1; k < 6; k++) Thud(home + (hit - home) * (k / 6f), lands - takes * (1f - k / 6f), 0.3f * size + 0.1f, seed + 180 + k, 4, 0.7f);
            }
        }
        if (stage.Heaves > 0f && act.Lands)
        {
            // Out of the ground under it, and the ground with it
            bool wet = act.Type == PokemonType.Water;
            for (int i = 0; i < 3; i++) Thud(foeHome, act.Blow + 0.07f * i, 0.55f + 0.2f * stage.Heaves, seed + 190 + i, 12, 2f, default, wet ? LandGround.Water : null);
            Lay(LandMarkKind.Crack, foeHome, 0.8f + 0.5f * foe.Tall, 0.5f, act.Blow);
            if (!wet && GroundAt(OnLand(foeHome)) != LandGround.Water) Clods(foeHome, 0.6f + foe.HalfWidth, 9, act.Blow, seed + 195, 0.4f);
            Shaken(foeHome, act.Blow, 2f, seed);
        }
        if (stage.Crater > 0f) Cratered(act, spot, stage.Crater);
        if (stage.Ploughs && act.Way == ActWay.Strike) Ploughed(act, home, toward, across, Vector3.Distance(home, foeHome));
    }

    /// <summary>The land about a foe torn open by what comes down on it: a bowl with cracks running out of it, its clods and a ring of its dust; burnt where it is fire's, lightning's or a star's.</summary>
    private void Cratered(BodyAct act, Vector3 spot, float wide)
    {
        int seed = act.Seed;
        bool burns = act.Type is PokemonType.Fire or PokemonType.Electric or PokemonType.Dragon;
        for (int i = 0; i < 6; i++)
        {
            float a = i * MathF.Tau / 6f + Rand(seed, i, 171);
            var way = new Vector3(MathF.Cos(a), 0f, MathF.Sin(a));
            if (burns) Lay(LandMarkKind.Burnt, spot + way * wide * (0.3f + 0.35f * Rand(seed, i, 172)), 0.42f * wide, a, act.Blow + 0.02f * i);
            if (i % 2 == 0) Lay(LandMarkKind.Crack, spot + way * wide * 0.7f, 0.5f * wide, a, act.Blow + 0.03f);
            if (i % 2 == 1) Thud(spot + way * wide * 0.5f, act.Blow + 0.02f * i, 0.4f * wide, seed + 200 + i, 8, 1.4f);
        }
        if (GroundAt(OnLand(spot)) != LandGround.Water) Clods(spot, wide * 0.7f, 9, act.Blow, seed + 210, 0.3f);
        if (rings.Count > 8) rings.RemoveAt(0);
        rings.Add(new Ring(OnLand(spot), GroundAt(OnLand(spot)), act.Blow, wide * 2.4f, seed));
        Shaken(spot, act.Blow, 1.5f * wide, seed);
    }

    /// <summary>Three furrows turned up between the two, from the one that tills to its foe.</summary>
    private void Tilled(BodyAct act, Vector3 home, Vector3 toward)
    {
        if (act.Stage is not { Tills: true }) return;
        var aside = new Vector3(-toward.Z, 0f, toward.X);
        bool wet = GroundAt(OnLand(home)) == LandGround.Water;
        for (int row = 0; row < 3; row++)
            for (int i = 0; i < 9; i++)
            {
                var at = home + toward * (1f + (frame.Length - 1.6f) * i / 8f) + aside * (row - 1) * 1.1f;
                float when = act.Start + 0.15f + 0.07f * i + 0.05f * row;
                Lay(LandMarkKind.Furrow, at, 0.34f, i + row, when);
                if (!wet && i % 2 == row % 2) Throw(3, at - Vector3.UnitY * 0.3f, at + aside * 0.25f, default, when + 0.1f, 0.2f, 0.13f + 0.07f * Rand(act.Seed, i, 175 + row), act.Seed + 220 + row * 10 + i);
                if (i % 3 == 0) Thud(at, when, 0.3f, act.Seed + 260 + row * 10 + i, 5, 0.9f);
            }
    }

    private void EmitMore(float time, FxList fx, List<LandSolid> things)
    {
        flung.RemoveAll(f => time > f.Lands + (f.What.Stands ? StandsFor + 1.2f : 0.3f));
        foreach (var f in flung)
        {
            float k = (time - f.Lands + f.Takes) / f.Takes;
            if (k < 0f) continue;
            if (k >= 1f)
            {
                if (!f.What.Stands || GroundAt(f.Hit) == LandGround.Water) continue;
                float sinks = Smooth(StandsFor, StandsFor + 1.1f, time - f.Lands);
                things.Add(new LandSolid(f.What.Shape, f.Hit + Vector3.UnitY * f.Size * (0.34f - 1.05f * sinks), f.Size, f.Turn, 0.34f * (Rand(f.Seed, 1, 167) - 0.5f)));
                continue;
            }
            var at = On(f, k);
            var way = f.Hit - f.From;
            float heading = MathF.Atan2(way.X, way.Z);
            // What rolls turns as its way is long, what stands comes down point first, whatever else tumbles
            var (turn, tumble) = f.What.Bowls ? (heading, new Vector2(way.X, way.Z).Length() * k / (0.5f * f.Size)) : f.What.Stands ? (heading, -0.35f) : (f.Turn, k * 6f);
            things.Add(new LandSolid(f.What.Shape, at, f.Size, turn, tumble));
            if (f.What.Trail is not { } left) continue;
            var col = MoveFx.ColorsOf(f.Type);
            for (int i = 1; i <= 7; i++)
            {
                float before = k - i * 0.03f;
                if (before < 0f) break;
                float size = f.Size * (left is FxShape.Flame or FxShape.Smoke ? 1.15f : 0.4f) * (1f - i * 0.09f);
                fx.Sprite(left, On(f, before), size, Fx.Fade(i < 3 ? col.Light : col.Main, 0.85f * (1f - i / 8f)), FxBlend.Alpha, f.Turn + i, depth: true);
            }
        }
    }

    /// <summary>Where something hurled is at a share of its way: quicker and quicker out of the sky, along the ground, or over it in an arc.</summary>
    private Vector3 On(in Flung f, float k)
    {
        var at = Vector3.Lerp(f.From, f.Hit, k);
        if (f.What.Bowls) at.Y = frame.Height(at.X, at.Z) + 0.5f * f.Size;
        else if (f.What.Falls) at.Y = f.From.Y + (f.Hit.Y + 0.34f * f.Size - f.From.Y) * k * k;
        else at.Y += 4f * k * (1f - k) * 0.9f;
        return at;
    }
}
