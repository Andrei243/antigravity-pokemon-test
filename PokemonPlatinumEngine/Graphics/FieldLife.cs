using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>One piece of the field's small effects to draw: a cell of the life atlas, tinted, lying on the ground or standing up.</summary>
internal readonly record struct LifeQuad(Vector3 At, float Width, float Height, int Cell, Color Tint, int Turn = 0, bool Glows = false);

/// <summary>A block of weather drawn over the picture, in layout units (1920 by 1080).</summary>
internal readonly record struct WeatherBlock(float X, float Y, float Width, float Height, Color Color);

/// <summary>
/// A layer of mist drawn over the picture: the haze texture with each of its texels <paramref name="Scale"/>
/// layout units wide, moved by an offset in layout units, in a tint whose alpha is how thick it lies.
/// </summary>
internal readonly record struct HazeLayer(float Scale, float OffsetX, float OffsetY, Color Tint);

/// <summary>
/// The small things that move in the field (style guide, "Life"): footprints, dust, leaves thrown up by tall
/// grass, rings on water, rain landing, and the doors that open. It is told what happens (a step, a landing, a
/// door) and says what there is to draw at this moment; everything is a function of its own clock, so tests
/// run it without a window.
/// </summary>
internal sealed partial class FieldLife
{
    public const int Cell = 16, Columns = 8;

    // Cells of the atlas
    public const int Print = 0, Puff = 1, Leaf = 4, Ring = 6, Drop = 9, Fleck = 10, Star = 12, Bubble = 13;

    public const float PrintStays = 3f, PrintFades = 3f, PuffTime = 0.36f, LeafTime = 0.5f, RingTime = 0.7f, DropTime = 0.3f, FleckTime = 0.3f, StarTime = 1.5f;
    public const float DoorOpens = 0.2f, DoorLingers = 0.4f;

    /// <summary>
    /// A diver's breath on the sea floor (plan 21 · H5; style guide, "The sea floor"): one every <see cref="BreathEvery"/>
    /// seconds of the field's clock, <see cref="BubblesABreath"/> bubbles <see cref="BubbleApart"/> apart from
    /// <see cref="HeadHeight"/> over the ground, each rising <see cref="BubbleRise"/> texels a second for
    /// <see cref="BubbleTime"/>: small for <see cref="BubbleSmall"/>, bursting for its last <see cref="BubbleBursts"/>.
    /// </summary>
    public const float BreathEvery = 2.8f, BubbleApart = 0.1f, HeadHeight = 1.25f, BubbleRise = 24f, BubbleTime = 1.3f,
        BubbleSmall = 0.33f, BubbleBursts = 0.15f, BubbleSways = 0.2f;

    public const int BubblesABreath = 3;

    /// <summary>After a pause longer than this (a battle, a menu) no breath is made up.</summary>
    public const float BreathCatchUp = 0.5f;

    /// <summary>How often rain lands: this many times a second, a few drops each time (<see cref="Weathers.LandsABeat"/>).</summary>
    public const float RainBeats = 30f;

    /// <summary>The stretch of ground rain is seen landing on, in tiles, round the middle of the view.</summary>
    public const float RainWidth = 24f, RainDepth = 16f;

    private enum Kind { Print, Puff, Leaf, Ring, Drop, Fleck, Star, Bubble, Shiver }

    private readonly record struct Piece(Kind Kind, Vector3 At, double Born, Color Tint, int Turn, float Seed, float Size);

    private readonly List<Piece> pieces = new();
    private int steps;
    private long rainBeat;
    private double breathClock;

    /// <summary>
    /// Seconds since the game began walking the field: the clock everything here runs by. It is kept to double
    /// precision, so what moves by it is as smooth after a day's play as in the first minute.
    /// </summary>
    public double Now { get; private set; }

    public int Count => pieces.Count;

    public void Advance(float dt)
    {
        Now += dt;
        pieces.RemoveAll(p => Now - p.Born > LifeOf(p.Kind));
        effects.RemoveAll(e => Now >= e.Ends);
        if (door is { } d && d.ShutAt is { } shut && Now >= shut + DoorOpens) door = null;
    }

    /// <summary>Forgets everything: on going to another map.</summary>
    public void Clear()
    {
        pieces.Clear();
        effects.Clear();
        waves.Clear();
        door = null;
        ForgetPlank();
    }

    /// <summary>Forgets everything and sets the clock back to nought: a scenario's new game (plan 16 · T17), so a game begun after another draws what it draws alone.</summary>
    public void Restart()
    {
        Clear();
        Now = 0;
        steps = 0;
        rainBeat = 0;
        breathClock = 0;
    }

    private static float LifeOf(Kind kind) => kind switch
    {
        Kind.Print => PrintStays + PrintFades,
        Kind.Puff => PuffTime,
        Kind.Leaf => LeafTime,
        Kind.Ring => RingTime,
        Kind.Fleck => FleckTime,
        Kind.Star => StarTime,
        Kind.Bubble => BubbleTime,
        Kind.Shiver => ShiverTime,
        _ => DropTime
    };

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    private static readonly Color BubbleTint = Rgb(214, 236, 250);
    private static readonly Color RingTint = Rgb(210, 236, 255), DropTint = Rgb(190, 222, 250), FleckTint = Rgb(236, 242, 255);
    private static readonly Color LeafLight = Rgb(168, 226, 112), LeafMid = Rgb(110, 196, 92);

    /// <summary>The colour of the dust a kind of ground gives off.</summary>
    public static Color DustOf(TileType ground) => ground switch
    {
        TileType.Path => Rgb(214, 196, 150),
        TileType.Sand => Rgb(232, 218, 170),
        TileType.Dirt => Rgb(170, 134, 98),
        TileType.Snow => Rgb(214, 226, 244),
        _ => Rgb(200, 196, 190)
    };

    private static bool RaisesDust(TileType ground) =>
        ground is TileType.Path or TileType.Sand or TileType.Dirt or TileType.Snow or TileType.CaveFloor or TileType.Rock;

    /// <summary>
    /// A swimmer's strokes (plan 11 · C8): a ring on the water behind them, the way they face, for every stroke whose
    /// moment (<paramref name="phase"/> plus whole strokes of <see cref="Seats.StrokeSeconds"/>) falls after
    /// <paramref name="from"/> and no later than <paramref name="to"/> on the field's clock, born at that moment. So
    /// the rings are the same however the frames between fall, and two lives told the same have the same rings.
    /// </summary>
    public void Strokes(Map map, float x, float z, Direction facing, double from, double to, float phase)
    {
        if (to <= from || map.IsIndoors) return;
        var (dx, dz) = FieldMovement.Delta(facing);
        float bx = x - dx * 0.35f, bz = z - dz * 0.35f;
        for (double k = Math.Floor((from - phase) / Seats.StrokeSeconds) + 1; phase + k * Seats.StrokeSeconds <= to; k++)
            pieces.Add(new Piece(Kind.Ring, new Vector3(bx, Relief.At(map, bx, bz) + 0.02f, bz), phase + k * Seats.StrokeSeconds, RingTint, 0, 0f, 0.9f));
    }

    /// <summary>
    /// Someone has just stepped onto a tile, walking <paramref name="facing"/>: a print in sand or snow, dust
    /// behind a run, leaves out of tall grass, a ring on the water behind a swimmer, a splash in a puddle.
    /// </summary>
    public void Footstep(Map map, int x, int y, Direction facing, bool running, TravelMode mode)
    {
        if (!map.InBounds(x, y) || map.IsIndoors) return;
        steps++;
        if (map.IsVoid) Wave(x + 0.5f, y + 0.5f, running ? 2.9f : 2.2f);
        var (dx, dz) = FieldMovement.Delta(facing);
        float cx = x + 0.5f, cz = y + 0.5f, ground = Relief.At(map, cx, cz);
        var type = map.GetGroundTile(x, y);
        var behaviour = map.BehaviourAt(x, y);

        // A diver leaves nothing on the sea floor (plan 21 · H5); their bubbles are the sea's own
        if (mode == TravelMode.Diving) return;
        if (mode == TravelMode.Surfing)
        {
            // On the water left behind, where the last stroke was
            float bx = cx - dx, bz = cz - dz;
            pieces.Add(new Piece(Kind.Ring, new Vector3(bx, Relief.At(map, bx, bz) + 0.02f, bz), Now, RingTint, 0, 0f, 1f));
            return;
        }

        // Platinum's three kinds of standing water: a puddle splashes, water ankle deep ripples, a still puddle
        // only mirrors (both puddles mirror whoever stands in them: WorldRenderer.DrawReflections)
        if (behaviour == TileBehavior.Puddle)
        {
            Splash(map, x, y, 0.8f, 2);
            return;
        }
        if (behaviour == TileBehavior.ShallowWater)
        {
            pieces.Add(new Piece(Kind.Ring, new Vector3(cx, ground + 0.02f, cz), Now, RingTint, 0, 0f, 0.8f));
            return;
        }
        if (behaviour == TileBehavior.StillPuddle) return;

        if (map.IsTallGrass(x, y))
        {
            // Four bits in two greens, two to each side: the inner pair fly high, the outer pair low and wide
            float[] sides = { -0.55f, -0.2f, 0.2f, 0.55f };
            for (int i = 0; i < sides.Length; i++)
                pieces.Add(new Piece(Kind.Leaf, new Vector3(cx, ground, cz + 0.2f), Now, i % 2 == 0 ? LeafLight : LeafMid, 0,
                    sides[i] + 0.04f * (steps % 3 - 1), MathF.Abs(sides[i]) < 0.3f ? 1f : 0.6f));
            return;
        }

        // Left foot and right foot in turn, each a little to its own side of the line walked
        float side = steps % 2 == 0 ? 0.11f : -0.11f;
        // (a rider's shoes are on the pedals: no print of them)
        if (TileBehaviors.KeepsFootprints(behaviour) && mode != TravelMode.Cycling)
        {
            var tint = behaviour == TileBehavior.Sand ? Rgb(196, 170, 118) : Rgb(140, 160, 206);
            int turn = facing switch { Direction.Up => 0, Direction.Right => 1, Direction.Down => 2, _ => 3 };
            pieces.Add(new Piece(Kind.Print, new Vector3(cx - dz * side, ground + 0.012f, cz + dx * side), Now, tint, turn, 0f, 1f));
        }

        if (running && RaisesDust(type))
            pieces.Add(new Piece(Kind.Puff, new Vector3(cx - dx * 0.45f - dz * side, ground, cz - dz * 0.45f + dx * side + 0.15f), Now, DustOf(type), 0, 0f, 1f));
    }

    // Light sent through the seams of the Distortion World's stone: where it began, when, and how far it goes, in tiles
    private readonly List<(float X, float Z, double Born, float Reach)> waves = new();

    /// <summary>The waves of light in the stone now (style guide, "The Distortion World", "The stone answers").</summary>
    public IReadOnlyList<(float X, float Z, double Born, float Reach)> Waves => waves;

    /// <summary>How fast a wave runs, in tiles a second.</summary>
    public const float WavePace = 5f;

    /// <summary>Sends light through the stone from a place, as far as it reaches.</summary>
    public void Wave(float x, float z, float reach)
    {
        waves.RemoveAll(w => Now - w.Born > w.Reach / WavePace);
        if (waves.Count < 8) waves.Add((x, z, Now, reach));
    }

    /// <summary>Someone has landed from a hop over a ledge: dust to both sides of their feet (none off water).</summary>
    public void Landing(Map map, int x, int y)
    {
        if (!map.InBounds(x, y) || map.IsIndoors || GroundBaker.IsWaterAt(map, x, y)) return;
        float cx = x + 0.5f, cz = y + 0.5f, ground = Relief.At(map, cx, cz);
        if (map.IsVoid) Wave(cx, cz, 5f);
        var tint = DustOf(map.GetGroundTile(x, y));
        foreach (float side in new[] { -0.3f, 0.3f })
            pieces.Add(new Piece(Kind.Puff, new Vector3(cx + side, ground, cz + 0.25f), Now, tint, 0, side, 1.25f));
    }

    // The rock's browns, for the dust and the chips it breaks into
    private static readonly Color RockDust = Rgb(168, 128, 92), RockLight = Rgb(204, 168, 126), RockDark = Rgb(122, 90, 70);

    // A snowball's whites and blues, for the puffs and the lumps it bursts into (plan 01 · M9, part 2b)
    private static readonly Color SnowPuff = Rgb(244, 248, 255), SnowLight = Rgb(240, 246, 255), SnowShade = Rgb(176, 196, 230);

    /// <summary>
    /// An obstacle gives way on a tile (plan 02 · S2; style guide, "Obstacles giving way"): a tree that is cut
    /// down bursts into leaf bits thrown higher and wider than the grass's, with a puff of dust; a rock that is
    /// smashed into puffs of its own brown and chips flung out low; a snowball of the Snowpoint Gym that someone
    /// slides into bursts into puffs of snow and lumps of it thrown up and out to both sides.
    /// </summary>
    public void GiveWay(Map map, int x, int y, PropType obstacle)
    {
        if (!map.InBounds(x, y)) return;
        float cx = x + 0.5f, cz = y + 0.5f, ground = Relief.At(map, cx, cz);
        float[] sides = { -0.8f, -0.5f, -0.2f, 0.2f, 0.5f, 0.8f };
        if (obstacle == PropType.Snowball)
        {
            foreach (float side in new[] { -0.35f, 0f, 0.35f })
                pieces.Add(new Piece(Kind.Puff, new Vector3(cx + side, ground + 0.1f, cz + 0.25f), Now, SnowPuff, 0, side, 2.2f));
            for (int i = 0; i < sides.Length; i++)
                pieces.Add(new Piece(Kind.Leaf, new Vector3(cx, ground + 0.3f, cz + 0.2f), Now, i % 2 == 0 ? SnowLight : SnowShade, 0,
                    sides[i], MathF.Abs(sides[i]) < 0.3f ? 1.5f : 1.1f));
            return;
        }
        if (obstacle == PropType.CutTree)
        {
            for (int i = 0; i < sides.Length; i++)
                pieces.Add(new Piece(Kind.Leaf, new Vector3(cx, ground + 0.2f, cz + 0.2f), Now, i % 2 == 0 ? LeafLight : LeafMid, 0, sides[i],
                    MathF.Abs(sides[i]) < 0.3f ? 1.6f : MathF.Abs(sides[i]) < 0.6f ? 1.3f : 1f));
            pieces.Add(new Piece(Kind.Puff, new Vector3(cx, ground, cz + 0.25f), Now, DustOf(map.GetGroundTile(x, y)), 0, 0f, 1.25f));
            return;
        }
        foreach (float side in new[] { -0.3f, 0f, 0.3f })
            pieces.Add(new Piece(Kind.Puff, new Vector3(cx + side, ground, cz + 0.25f), Now, RockDust, 0, side, 1.5f));
        for (int i = 0; i < sides.Length; i++)
            pieces.Add(new Piece(Kind.Leaf, new Vector3(cx, ground + 0.1f, cz + 0.2f), Now, i % 3 == 0 ? RockLight : i % 3 == 1 ? RockDust : RockDark, 0,
                sides[i], 0.55f));
    }

    /// <summary>
    /// Water is thrown up on a tile: a ring, and drops to both sides. A puddle stepped in gives a small ring and
    /// two drops; water someone rides out onto gives a wide ring and four drops that fly higher.
    /// </summary>
    public void Splash(Map map, int x, int y, float size = 1.7f, int drops = 4)
    {
        if (!map.InBounds(x, y) || map.IsIndoors) return;
        float cx = x + 0.5f, cz = y + 0.5f, ground = Relief.At(map, cx, cz);
        pieces.Add(new Piece(Kind.Ring, new Vector3(cx, ground + 0.02f, cz), Now, RingTint, 0, 0f, size));
        float[] sides = drops > 2 ? new[] { -0.62f, -0.36f, 0.36f, 0.62f } : new[] { -0.18f, 0.2f };
        foreach (float side in sides)
            pieces.Add(new Piece(Kind.Drop, new Vector3(cx + side, ground, cz + 0.1f), Now, DropTint, 0, side * 0.5f, size));
    }

    private static readonly Color Sparkle = Rgb(255, 246, 196);

    /// <summary>
    /// A patch of tall grass the Poké Radar has set shaking (plan 06 · R13): two bits of grass tossed up out of it, four
    /// thrown higher for a hard shake, and from the patch that sparkles two glints with them.
    /// </summary>
    public void Rustle(Map map, int x, int y, bool hard, bool sparkle)
    {
        if (!map.InBounds(x, y) || map.IsIndoors) return;
        float cx = x + 0.5f, cz = y + 0.5f, ground = Relief.At(map, cx, cz);
        float[] sides = hard ? new[] { -0.5f, -0.2f, 0.2f, 0.5f } : new[] { -0.25f, 0.25f };
        for (int i = 0; i < sides.Length; i++)
            pieces.Add(new Piece(Kind.Leaf, new Vector3(cx, ground, cz + 0.2f), Now, i % 2 == 0 ? LeafLight : LeafMid, 0, sides[i], hard ? 1.2f : 0.7f));
        if (!sparkle) return;
        foreach (float side in new[] { -0.3f, 0.3f })
            pieces.Add(new Piece(Kind.Drop, new Vector3(cx + side, ground + 0.3f, cz + 0.15f), Now, Sparkle, 0, -side * 0.5f, 1.6f));
    }

    /// <summary>
    /// Something answers the Underground's radar at a tile (plan 06 · R16a): glints over it one after another, in the
    /// colour of what it is, for a second and a half: a star blinking over it, rings spreading under it.
    /// </summary>
    public void Glint(Map map, int x, int y, Color tint)
    {
        if (!map.InBounds(x, y)) return;
        float cx = x + 0.5f, cz = y + 0.5f, ground = Relief.At(map, cx, cz);
        // A star blinking over the tile, three rings spreading under it one after another, and sparks hopping off it
        pieces.Add(new Piece(Kind.Star, new Vector3(cx, ground + 0.45f, cz + 0.1f), Now, tint, 0, 0f, 1f));
        for (int i = 0; i < 3; i++) pieces.Add(new Piece(Kind.Ring, new Vector3(cx, ground + 0.02f, cz), Now + i * 0.35, tint, 0, 0f, 2.2f));
        for (int i = 0; i < 5; i++)
        {
            float side = i % 2 == 0 ? -0.22f : 0.22f;
            pieces.Add(new Piece(Kind.Drop, new Vector3(cx + side, ground + 0.3f, cz + 0.15f), Now + i * 0.28, tint, 0, -side * 0.5f, 1.8f));
        }
    }

    private static readonly Color GlintTint = Rgb(255, 250, 222), ShimmerTint = Rgb(255, 214, 120);

    /// <summary>
    /// A hidden item glints (plan 38 · EX3; style guide, "Life", "A hidden item's glint"): a small star blinks just over the
    /// ground of its tile and two sparks hop off it. Brief, and from no farther than three tiles.
    /// </summary>
    public void ItemGlint(Map map, int x, int y)
    {
        if (!map.InBounds(x, y)) return;
        float cx = x + 0.5f, cz = y + 0.5f, ground = Relief.At(map, cx, cz);
        pieces.Add(new Piece(Kind.Star, new Vector3(cx, ground + 0.18f, cz + 0.1f), Now, GlintTint, 0, 0f, 0.55f));
        foreach (float side in new[] { -0.15f, 0.15f })
            pieces.Add(new Piece(Kind.Drop, new Vector3(cx + side, ground + 0.15f, cz + 0.12f), Now + 0.1, GlintTint, 0, -side * 0.5f, 1.1f));
    }

    /// <summary>
    /// A bright Pokémon in sight shimmers (plan 38 · EX3; style guide, "Wild Pokémon in sight"): warm sparks rise round its card,
    /// one after another, and a ring spreads under it.
    /// </summary>
    public void Shimmer(Map map, int x, int y)
    {
        if (!map.InBounds(x, y)) return;
        float cx = x + 0.5f, cz = y + 0.5f, ground = Relief.At(map, cx, cz);
        pieces.Add(new Piece(Kind.Ring, new Vector3(cx, ground + 0.02f, cz), Now, ShimmerTint, 0, 0f, 1.6f));
        for (int i = 0; i < 4; i++)
        {
            float side = i % 2 == 0 ? -0.35f : 0.35f;
            pieces.Add(new Piece(Kind.Drop, new Vector3(cx + side, ground + 0.5f + 0.15f * i, cz + 0.2f), Now + i * 0.22, ShimmerTint, 0, -side * 0.4f, 1.4f));
        }
    }

    /// <summary>
    /// A honey tree shakes with what the honey drew to it (plan 06 · R13): leaves shaken loose from its crown, more
    /// the harder it shakes.
    /// </summary>
    public void ShakeTree(Map map, int x, int y, float crown, int shakes)
    {
        if (!map.InBounds(x, y) || shakes <= 0) return;
        float cx = x + 0.5f, cz = y + 0.5f, ground = Relief.At(map, cx, cz);
        float[] sides = shakes >= 3 ? new[] { -0.8f, -0.5f, -0.2f, 0.2f, 0.5f, 0.8f } : shakes == 2 ? new[] { -0.6f, -0.2f, 0.2f, 0.6f } : new[] { -0.4f, 0.4f };
        for (int i = 0; i < sides.Length; i++)
            pieces.Add(new Piece(Kind.Leaf, new Vector3(cx, ground + crown, cz + 0.2f), Now, i % 2 == 0 ? LeafLight : LeafMid, 0, sides[i], 0.6f));
    }

    /// <summary>
    /// Rain (or hail) is landing round a spot (in tiles): thirty times a second <paramref name="dropsABeat"/>
    /// drops come down on the ground in view of it, a fleck where one lands on open ground, and on water one
    /// in three leaves a ring. Where each lands follows from its number alone, so the rain is the same rain
    /// however the frames fall.
    /// </summary>
    public void Rainfall(Map map, float x, float z, int dropsABeat)
    {
        if (map.IsIndoors || dropsABeat <= 0) return;
        long beat = (long)(Now * RainBeats);
        // After a pause (a battle, a menu) only the last few beats are made up
        if (beat - rainBeat > 4) rainBeat = beat - 4;
        const float texel = 1f / 32f;
        while (rainBeat < beat)
        {
            rainBeat++;
            for (int i = 0; i < dropsABeat; i++)
            {
                int number = (int)rainBeat;
                float rx = MathF.Floor((x + (GroundBaker.Rand01(number, i, 921) - 0.5f) * RainWidth) * 32f) * texel;
                float rz = MathF.Floor((z + (GroundBaker.Rand01(number, i, 922) - 0.5f) * RainDepth) * 32f) * texel;
                int tx = (int)MathF.Floor(rx), tz = (int)MathF.Floor(rz);
                if (!map.InBounds(tx, tz)) continue;
                double born = rainBeat / (double)RainBeats;
                if (GroundBaker.IsWaterAt(map, tx, tz))
                {
                    // One drop in three leaves a ring: water under rain is busy, but still water
                    if (i % 3 == 0) pieces.Add(new Piece(Kind.Ring, new Vector3(rx, Relief.At(map, rx, rz) + 0.02f, rz), born, RingTint, 0, 0f, 0.55f));
                }
                else if (!map.IsSolid(tx, tz))
                    pieces.Add(new Piece(Kind.Fleck, new Vector3(rx, Relief.At(map, rx, rz) + 0.014f, rz), born, FleckTint, 0, 0f, 1f));
            }
        }
    }

    /// <summary>
    /// A diver on the sea floor at a spot (in tiles), told every frame the field runs (plan 21 · H5): every breath due
    /// since the last time is let out, three bubbles from over their head. A breath falls at a whole multiple of
    /// <see cref="BreathEvery"/> on the field's clock and each bubble's place to the side follows from the breath's
    /// number and its own, so the bubbles are the same however the frames fall; after a pause none is made up.
    /// Returns how many breaths were let out, each a sound to hear.
    /// </summary>
    public int Bubbles(Map map, float x, float z)
    {
        double from = breathClock;
        breathClock = Now;
        if (map.IsIndoors || Now - from > BreathCatchUp || Now <= from) return 0;
        const float texel = 1f / 32f;
        long first = (long)Math.Floor(from / BreathEvery) + 1, last = (long)Math.Floor(Now / BreathEvery);
        float ground = Relief.At(map, x, z);
        int breaths = 0;
        for (long n = first; n <= last; n++, breaths++)
            for (int k = 0; k < BubblesABreath; k++)
            {
                // A few texels to one side, and which way it sways first
                int number = (int)(n % int.MaxValue);
                float side = MathF.Round((GroundBaker.Rand01(number, k, 951) - 0.5f) * 8f) * texel;
                int sway = GroundBaker.Rand01(number, k, 952) < 0.5f ? -1 : 1;
                pieces.Add(new Piece(Kind.Bubble, new Vector3(x, ground + HeadHeight, z + 0.2f), n * (double)BreathEvery + k * BubbleApart,
                    BubbleTint, sway, side, 1f));
            }
        return breaths;
    }

    /// <summary>Where a bubble is and which cell of the atlas it shows, <paramref name="age"/> seconds after it was let out.</summary>
    public static (float Up, float Aside, int Cell) BubbleAt(float age, int sway)
    {
        const float texel = 1f / 32f;
        float up = MathF.Floor(age * BubbleRise) * texel;
        float aside = (int)(age / BubbleSways) % 2 == 1 ? sway * texel : 0f;
        int cell = age >= BubbleTime - BubbleBursts ? Bubble + 2 : age < BubbleSmall ? Bubble : Bubble + 1;
        return (up, aside, cell);
    }

    /// <summary>Alpha in the two or three flat steps things fade by.</summary>
    private static byte Fade(float left)
    {
        // left: 1 when fading starts, 0 when gone
        return left > 0.66f ? (byte)255 : left > 0.33f ? (byte)170 : (byte)90;
    }

    /// <summary>
    /// What there is to draw now: <paramref name="flat"/> lies on the ground (prints, rings, flecks),
    /// <paramref name="upright"/> stands up facing the eye (dust, leaves, drops). Sizes are in tiles; an upright
    /// thing's height is in screen rows of a tile, to be stretched like every upright thing in the field.
    /// </summary>
    public void Quads(List<LifeQuad> flat, List<LifeQuad> upright)
    {
        const float texel = 1f / 32f;
        foreach (var p in pieces)
        {
            float age = (float)(Now - p.Born);
            if (age < 0f) continue;
            switch (p.Kind)
            {
                case Kind.Print:
                {
                    // It stays, then goes in two steps
                    byte alpha = age < PrintStays ? (byte)220 : age < PrintStays + PrintFades / 2f ? (byte)150 : (byte)80;
                    flat.Add(new LifeQuad(p.At, 0.5f, 0.5f, Print, p.Tint with { A = alpha }, p.Turn));
                    break;
                }
                case Kind.Ring:
                {
                    int frame = Math.Min(2, (int)(age / RingTime * 3f));
                    float size = (8 + frame * 3) * 2 * texel * p.Size;
                    flat.Add(new LifeQuad(p.At, size, size * 0.7f, Ring + frame, p.Tint with { A = Fade(1f - age / RingTime) }));
                    break;
                }
                case Kind.Fleck:
                {
                    int frame = age < FleckTime / 2f ? 0 : 1;
                    flat.Add(new LifeQuad(p.At, 0.5f, 0.5f, Fleck + frame, p.Tint with { A = frame == 0 ? (byte)230 : (byte)150 }));
                    break;
                }
                case Kind.Puff:
                {
                    int frame = Math.Min(2, (int)(age / PuffTime * 3f));
                    float rise = MathF.Floor(age / PuffTime * 3f) * texel;
                    upright.Add(new LifeQuad(p.At + new Vector3(0, rise, 0), 0.5f * p.Size, 0.5f * p.Size, Puff + frame, p.Tint with { A = frame == 2 ? (byte)150 : (byte)230 }));
                    break;
                }
                case Kind.Leaf:
                {
                    // Up eighteen texels and back, flying out to its side, in whole texels; it turns over at the top
                    float a = age / LeafTime;
                    float up = MathF.Round(4f * a * (1f - a) * 18f * p.Size) * texel + 0.25f;
                    float along = MathF.Round(p.Seed * a * 40f) * texel + p.Seed * 0.3f;
                    // Those to one side start flat and those to the other turned, and each turns over as it tops its arc
                    int frame = ((a < 0.5f ? 0 : 1) + (p.Seed > 0f ? 1 : 0)) % 2;
                    upright.Add(new LifeQuad(p.At + new Vector3(along, up, 0), 0.5f, 0.5f, Leaf + frame, p.Tint with { A = a > 0.8f ? (byte)170 : (byte)255 }));
                    break;
                }
                case Kind.Bubble:
                {
                    // Up in whole texels, a texel aside and back, small, grown, then bursting
                    var (up, aside, cell) = BubbleAt(age, p.Turn);
                    upright.Add(new LifeQuad(p.At + new Vector3(p.Seed + aside, up, 0), 0.5f, 0.5f, cell, p.Tint with { A = cell == Bubble + 2 ? (byte)170 : (byte)230 }));
                    break;
                }
                case Kind.Shiver:
                {
                    // The DexNav's rustle (plan 10 · F12): whole, then a texel further out and fainter
                    if (ShiverAt(p, age) is { } shiver) upright.Add(shiver);
                    break;
                }
                case Kind.Star:
                {
                    // It blinks, lit two beats of three, and rises a texel at a time
                    if ((int)(age / 0.125f) % 3 == 2) break;
                    float up = MathF.Floor(age * 8f) * texel;
                    upright.Add(new LifeQuad(p.At + new Vector3(0, up, 0), 0.5f, 0.5f, Star, p.Tint with { A = age > StarTime * 0.75f ? (byte)170 : (byte)255 }));
                    break;
                }
                default:
                {
                    float a = age / DropTime;
                    float up = (MathF.Round(4f * a * (1f - a) * 8f * p.Size) + 3f) * texel;
                    upright.Add(new LifeQuad(p.At + new Vector3(p.Seed * a, up, 0), 0.5f, 0.5f, Drop, p.Tint));
                    break;
                }
            }
        }
    }

    // ------------------------------------------------------------------ scene effects

    /// <summary>An effect a script lit on a tile (<see cref="SceneFx"/>): its round's length, and when it ends (never, while held).</summary>
    /// (An effect lit at a marker of an open map, plan 46 · CP24, has the marker's name and its foot in metres; its tile is none.)
    private readonly record struct Lit(SceneEffect Kind, int X, int Y, Vector3 Foot, double Born, float Seconds, double Ends, Direction Way, int Seed, string? Marker = null);

    private readonly List<Lit> effects = new();

    /// <summary>Whether an effect of a kind is lit on a tile now (plan 38 · EX5: a rift lit again once a place change has cleared it).</summary>
    public bool HasEffect(SceneEffect kind, int x, int y) => effects.Exists(e => e.Kind == kind && e.X == x && e.Y == y && e.Ends > Now);

    public int EffectCount => effects.Count;

    /// <summary>
    /// A story's scene lights an effect on a tile (plan 09 · L11): it plays for <paramref name="seconds"/>, or
    /// round after round until it is stopped when <paramref name="hold"/>, and is seeded by its tile. One of the
    /// same kind already on the tile gives way to it.
    /// </summary>
    public void Effect(Map map, SceneEffect kind, int x, int y, float seconds, Direction way, bool hold)
    {
        effects.RemoveAll(e => e.Marker == null && e.X == x && e.Y == y && e.Kind == kind);
        var foot = new Vector3(x + 0.5f, Relief.At(map, x + 0.5f, y + 0.5f), y + 0.5f);
        if (map.IsVoid && kind is SceneEffect.Ripple or SceneEffect.Burst) Wave(x + 0.5f, y + 0.5f, 12f);
        effects.Add(new Lit(kind, x, y, foot, Now, seconds, hold ? double.PositiveInfinity : Now + seconds, way, SceneFx.SeedOf(x, y)));
    }

    /// <summary>Every effect held on a tile goes as it would at its end (<see cref="SceneFx.StopAt"/>).</summary>
    public void StopEffect(int x, int y)
    {
        for (int i = 0; i < effects.Count; i++)
        {
            var e = effects[i];
            if (e.Marker != null || e.X != x || e.Y != y || !double.IsPositiveInfinity(e.Ends)) continue;
            effects[i] = e with { Ends = e.Born + SceneFx.StopAt(e.Kind, (float)(Now - e.Born), e.Seconds) };
        }
    }

    /// <summary>
    /// A story's scene lights an effect at a marker of an open map (plan 46 · CP24, its second sitting): as
    /// <see cref="Effect"/>, its foot the marker's place in metres and its seed the marker's name. The flash, the ripple,
    /// a skip and a place's change treat it as a tile's; only the open renderer draws it (<see cref="OpenQuads"/>).
    /// </summary>
    public void EffectAt(SceneEffect kind, string marker, Vector3 footMetres, float seconds, bool hold)
    {
        effects.RemoveAll(e => e.Marker == marker && e.Kind == kind);
        effects.Add(new Lit(kind, int.MinValue, int.MinValue, footMetres, Now, seconds, hold ? double.PositiveInfinity : Now + seconds,
            Direction.Right, SceneFx.SeedOf(MarkerSeed(marker), 0), marker));
    }

    /// <summary>Every effect held at a marker goes as it would at its end.</summary>
    public void StopEffectAt(string marker)
    {
        for (int i = 0; i < effects.Count; i++)
        {
            var e = effects[i];
            if (e.Marker != marker || !double.IsPositiveInfinity(e.Ends)) continue;
            effects[i] = e with { Ends = e.Born + SceneFx.StopAt(e.Kind, (float)(Now - e.Born), e.Seconds) };
        }
    }

    /// <summary>Whether an effect of a kind is lit at a marker now.</summary>
    public bool HasEffectAt(SceneEffect kind, string marker) => effects.Exists(e => e.Kind == kind && e.Marker == marker && e.Ends > Now);

    // A marker's name as a number for the seed, the same every run (never a string's own hash)
    private static int MarkerSeed(string marker)
    {
        uint h = 2166136261;
        foreach (char c in marker) h = (h ^ c) * 16777619;
        return (int)(h & 0x7FFF);
    }

    private readonly List<SceneQuad> openScratch = new();

    /// <summary>
    /// The pieces of the effects lit at markers now, in metres (plan 46 · CP24): <see cref="SceneFx.Quads(SceneEffect, float, float, float, int, Direction, Vector3, List{SceneQuad})"/>
    /// worked out about nought, every length scaled by <paramref name="metresPerTile"/> and set on the marker.
    /// </summary>
    public void OpenQuads(List<SceneQuad> into, float metresPerTile)
    {
        foreach (var e in effects)
        {
            if (e.Marker == null) continue;
            openScratch.Clear();
            SceneFx.Quads(e.Kind, (float)(Now - e.Born), e.Seconds, Until(e), e.Seed, e.Way, Vector3.Zero, openScratch);
            foreach (var q in openScratch)
                into.Add(q with
                {
                    At = e.Foot + q.At * metresPerTile,
                    Width = q.Width * metresPerTile,
                    Height = q.Height * metresPerTile,
                    Lift = q.Lift * metresPerTile
                });
        }
    }

    /// <summary>Forgets every effect: coming to another place.</summary>
    public void ClearEffects() => effects.Clear();

    /// <summary>
    /// Every effect that passes by itself is gone now, one that was stopped with it; an effect that is held stays
    /// lit (plan 12 · Q20: a scene skipped leaves what a played one leaves, and a played one leaves only what it holds).
    /// </summary>
    public void EndPassingEffects() => effects.RemoveAll(e => !double.IsPositiveInfinity(e.Ends));

    /// <summary>The effects' pieces now, in the world (<see cref="SceneFx.Quads(SceneEffect, float, float, float, int, Direction, Vector3, List{SceneQuad})"/>).</summary>
    /// <param name="rifts">Whether the rifts are among them: the summits of Mt. Coronet draw their own (<see cref="RiftsLit"/>).</param>
    /// <param name="shadows">Whether the shadows are: in the Distortion World Giratina itself goes over (<see cref="Passing"/>).</param>
    public void SceneQuads(List<SceneQuad> into, bool rifts = true, bool shadows = true)
    {
        foreach (var e in effects)
            if (e.Marker == null && (rifts || e.Kind != SceneEffect.Rift) && (shadows || e.Kind != SceneEffect.Shadow)) SceneFx.Quads(e.Kind, (float)(Now - e.Born), e.Seconds, Until(e), e.Seed, e.Way, e.Foot, into);
    }

    /// <summary>The shadow that crosses now: how far through its crossing it is (0..1) and the way it goes, or null for none.</summary>
    public (float Through, Direction Way)? Passing
    {
        get
        {
            foreach (var e in effects)
                if (e.Marker == null && e.Kind == SceneEffect.Shadow && Now < e.Ends) return ((float)((Now - e.Born) % e.Seconds / e.Seconds), e.Way);
            return null;
        }
    }

    /// <summary>The rifts lit on tiles now and how far each has opened (0..1): half a second to open, and as long to close.</summary>
    public void RiftsLit(List<(int X, int Y, float Open)> into)
    {
        foreach (var e in effects)
            if (e.Marker == null && e.Kind == SceneEffect.Rift)
                into.Add((e.X, e.Y, Math.Clamp(MathF.Min((float)(Now - e.Born), Until(e) - (float)(Now - e.Born)) / 0.5f, 0f, 1f)));
    }

    /// <summary>When an effect ends, counted from its birth: infinity while it is held.</summary>
    private static float Until(Lit e) => double.IsPositiveInfinity(e.Ends) ? float.PositiveInfinity : (float)(e.Ends - e.Born);

    /// <summary>How white the bursts lit now make the whole picture: the strongest of them.</summary>
    public float Flash
    {
        get
        {
            float most = 0f;
            foreach (var e in effects) most = MathF.Max(most, SceneFx.Flash(e.Kind, (float)(Now - e.Born), Until(e)));
            // At most a quarter under the options' REDUCE FLASHES (plan 12 · Q9)
            return Core.Accessibility.Flash(most);
        }
    }

    /// <summary>How the picture wavers now: the ripple that reaches furthest, or none.</summary>
    public SceneRipple Ripple
    {
        get
        {
            SceneRipple most = default;
            // The picture holds still under the options' REDUCE MOTION (plan 12 · Q9)
            if (Core.Accessibility.ReduceMotion) return most;
            foreach (var e in effects)
                if (SceneFx.Ripple(e.Kind, (float)(Now - e.Born), Until(e)) is { Plays: true } r && r.Reach > most.Reach) most = r;
            return most;
        }
    }

    // ------------------------------------------------------------------ doors

    private readonly record struct Door(Map Map, int X, int Y, double OpenedAt, double? ShutAt, bool ShutHeard = false);

    private Door? door;

    /// <summary>A door starts to open (if it isn't open already): someone is stepping up to it. True if it has just begun to.</summary>
    public bool OpenDoor(Map map, int x, int y)
    {
        if (door is { } d && d.Map == map && d.X == x && d.Y == y && d.ShutAt == null) return false;
        door = new Door(map, x, y, Now, null);
        return true;
    }

    /// <summary>The door that has just begun to shut behind someone who came out of it, once: the moment to hear it.</summary>
    public (Map Map, int X, int Y)? TakeShutting()
    {
        if (door is not { ShutAt: { } shut } d || d.ShutHeard || Now < shut) return null;
        door = d with { ShutHeard = true };
        return (d.Map, d.X, d.Y);
    }

    /// <summary>Someone has just come out of a door: it stands open behind them, and shuts in a moment.</summary>
    public void LeaveDoor(Map map, int x, int y) => door = new Door(map, x, y, Now - DoorOpens, Now + DoorLingers);

    /// <summary>
    /// How far a door stands open, in the frames its art has: 0 shut, 1 ajar, 2 open. Only one door moves at a
    /// time: the one someone is going through.
    /// </summary>
    public int DoorFrame(Map map, int x, int y)
    {
        if (door is not { } d || d.Map != map || d.X != x || d.Y != y) return 0;
        if (d.ShutAt is { } shut && Now >= shut) return Now - shut < DoorOpens / 2f ? 1 : 0;
        return Now - d.OpenedAt < DoorOpens / 2f ? 1 : 2;
    }

    /// <summary>The door that is open or moving now, if there is one.</summary>
    public (Map Map, int X, int Y)? MovingDoor => door is { } d ? (d.Map, d.X, d.Y) : null;
}

/// <summary>The weather drawn over the picture: a function of the kind and the time alone.</summary>
internal static class WeatherFx
{
    private static float Hash(int i, int salt) => GroundBaker.Rand01(i, salt, 911);

    /// <summary>A size or a place in whole blocks of three layout units: the size of one texel of the field at 1080p.</summary>
    private static float Snap(float v) => MathF.Floor(v / 3f) * 3f;

    /// <summary>How many pieces a kind of weather keeps in the air.</summary>
    public static int CountOf(FieldWeather weather) => weather switch
    {
        FieldWeather.Rain => 220,
        FieldWeather.HeavyRain or FieldWeather.Thunderstorm => 380,
        FieldWeather.Snow => 140,
        FieldWeather.HeavySnow => 320,
        FieldWeather.Blizzard => 460,
        FieldWeather.Hail => 180,
        FieldWeather.Sandstorm => 240,
        FieldWeather.Ash => 110,
        _ => 0
    };

    /// <summary>
    /// How white lightning makes the picture at a moment (0 to 1). A storm strikes once in each eight seconds,
    /// one to six seconds in, so three to thirteen seconds apart: two flashes within a quarter of a second,
    /// the second the fainter, and a short glow after it.
    /// </summary>
    public static float Lightning(FieldWeather weather, double time)
    {
        if (weather != FieldWeather.Thunderstorm || time < 0.0) return 0f;
        const double window = 8.0;
        long n = (long)(time / window);
        float since = (float)(time - n * window) - StrikeAt(n);
        if (since < 0f) return 0f;
        if (since < 0.07f) return 0.8f;
        if (since < 0.13f) return 0f;
        if (since < 0.22f) return 0.5f;
        return since < 0.4f ? 0.25f * (1f - (since - 0.22f) / 0.18f) : 0f;
    }

    /// <summary>When the storm's strike of the <paramref name="n"/>th eight seconds comes, from the start of them.</summary>
    private static float StrikeAt(long n) => 1f + GroundBaker.Rand01((int)n, 7, 915) * 5f;

    /// <summary>
    /// The thunder heard after <see cref="Lightning"/>'s flashes between two moments: the sound's name for each
    /// whose moment falls after <paramref name="from"/> and at or before <paramref name="to"/>. As the original's
    /// storm does (<c>ov5_021D5EB8.c</c>), two strikes of three crack near (<c>thunder</c>, a fifth of a second
    /// after the flash) and one rumbles from further off (<c>thunder_rumble</c>, a second after it).
    /// </summary>
    public static IEnumerable<string> Thunder(FieldWeather weather, double from, double to)
    {
        if (weather != FieldWeather.Thunderstorm || to <= from || to < 0.0) yield break;
        const double window = 8.0;
        for (long n = Math.Max(0, (long)(from / window) - 1); n <= (long)(to / window); n++)
        {
            bool far = GroundBaker.Rand01((int)n, 7, 916) < 1f / 3f;
            double at = n * window + StrikeAt(n) + (far ? 1.0 : 0.2);
            if (at > from && at <= to) yield return far ? "thunder_rumble" : "thunder";
        }
    }

    /// <summary>
    /// What falls through the air at a moment, in blocks over a picture of the given size. The time is taken
    /// to double precision and each piece's place wrapped round its own span before it is rounded, so the
    /// weather moves as smoothly late in a long session as at its start.
    /// </summary>
    public static void Build(FieldWeather weather, double time, float width, float height, List<WeatherBlock> into)
    {
        // Where something that started at `start` and moves `speed` a second is now, on a line `span` long that wraps
        float Along(float start, float speed, float span) => (float)((start + time * speed) % span);

        int count = CountOf(weather);
        switch (weather)
        {
            case FieldWeather.Rain or FieldWeather.HeavyRain or FieldWeather.Thunderstorm:
            {
                // A streak is three blocks (four in heavy rain), each a block further east than the one above:
                // it falls along its own slant
                bool heavy = weather != FieldWeather.Rain;
                for (int i = 0; i < count; i++)
                {
                    float speed = (heavy ? 1800f : 1500f) + Hash(i, 1) * 500f, span = height + 100f;
                    float y = Along(Hash(i, 2) * span, speed, span) - 50f;
                    float x = Hash(i, 3) * (width + 400f) - 400f + y / 3f;
                    var streak = new Color(176, 200, 236, Hash(i, 4) > 0.75f ? 210 : 150);
                    float sx = Snap(x), sy = Snap(y);
                    into.Add(new WeatherBlock(sx, sy, 3f, 9f, streak));
                    into.Add(new WeatherBlock(sx + 3f, sy + 9f, 3f, 9f, streak));
                    into.Add(new WeatherBlock(sx + 6f, sy + 18f, 3f, heavy ? 9f : 6f, streak));
                    if (heavy) into.Add(new WeatherBlock(sx + 9f, sy + 27f, 3f, 6f, streak));
                }
                break;
            }
            case FieldWeather.Hail:
            {
                // Pellets falling fast and steep, each a block with a paler block above it
                for (int i = 0; i < count; i++)
                {
                    float speed = 1100f + Hash(i, 1) * 400f, span = height + 60f;
                    float y = Along(Hash(i, 2) * span, speed, span) - 30f;
                    float x = Hash(i, 3) * (width + 200f) - 200f + y / 6f;
                    float sx = Snap(x), sy = Snap(y);
                    into.Add(new WeatherBlock(sx, sy, 6f, 6f, new Color(224, 238, 255, 235)));
                    into.Add(new WeatherBlock(sx, sy - 6f, 3f, 6f, new Color(224, 238, 255, 120)));
                }
                break;
            }
            case FieldWeather.Snow or FieldWeather.Ash:
            {
                bool ash = weather == FieldWeather.Ash;
                for (int i = 0; i < count; i++)
                {
                    float fall = (ash ? 60f : 130f) + Hash(i, 1) * (ash ? 70f : 90f);
                    float span = height + 40f;
                    float y = Along(Hash(i, 2) * span, fall, span) - 20f;
                    // Each sways to its own beat, four blocks to either side
                    float x = Hash(i, 3) * width + MathF.Round((float)Math.Sin(time * (0.7f + Hash(i, 5)) + i) * 4f) * 3f;
                    bool big = Hash(i, 6) > 0.6f;
                    var color = ash
                        ? (big ? new Color(190, 186, 186, 210) : new Color(150, 146, 150, 225))
                        : new Color(255, 255, 255, big ? 240 : 200);
                    float size = big ? 6f : 3f;
                    into.Add(new WeatherBlock(Snap(x), Snap(y), size, size, color));
                }
                break;
            }
            case FieldWeather.HeavySnow or FieldWeather.Blizzard:
            {
                bool blizzard = weather == FieldWeather.Blizzard;
                for (int i = 0; i < count; i++)
                {
                    float fall = (blizzard ? 300f : 380f) + Hash(i, 1) * 260f, drift = (blizzard ? 1300f : 560f) + Hash(i, 4) * (blizzard ? 500f : 200f);
                    float span = height + 40f, wide = width + 400f;
                    float y = Along(Hash(i, 2) * span, fall, span) - 20f;
                    float x = Along(Hash(i, 3) * wide, drift, wide) - 200f;
                    float pick = Hash(i, 6), size = pick > 0.78f ? 9f : pick > 0.35f ? 6f : 3f;
                    float sx = Snap(x), sy = Snap(y);
                    into.Add(new WeatherBlock(sx, sy, size, size, new Color(255, 255, 255, size > 3f ? 240 : 200)));
                    // The tail it leaves, up the wind: longer and flatter the harder it blows
                    if (size > 3f) into.Add(new WeatherBlock(sx - (blizzard ? 9f : 3f), sy - 3f, blizzard ? 9f : 3f, 3f, new Color(255, 255, 255, 150)));
                }
                break;
            }
            case FieldWeather.Sandstorm:
            {
                for (int i = 0; i < count; i++)
                {
                    float fall = 100f + Hash(i, 1) * 100f, drift = 1700f + Hash(i, 4) * 600f;
                    float span = height + 40f, wide = width + 400f;
                    float y = Along(Hash(i, 2) * span, fall, span) - 20f;
                    float x = Along(Hash(i, 3) * wide, drift, wide) - 200f;
                    bool big = Hash(i, 6) > 0.5f;
                    into.Add(new WeatherBlock(Snap(x), Snap(y), big ? 24f : 12f, 3f, big ? new Color(226, 198, 140, 200) : new Color(240, 220, 170, 160)));
                }
                break;
            }
        }
    }

    /// <summary>The caustics' two layers: texels of so many layout units, drifting so many units a second east and down.</summary>
    public static readonly (float Scale, float East, float Down, Color Tint)[] CausticLayers =
    {
        (6f, 9f, 4f, new Color(196, 236, 228, 34)),
        (9f, -12f, 6f, new Color(196, 236, 228, 26))
    };

    /// <summary>
    /// The light of the waves over the sea floor (plan 21 · H5): two layers of the caustic net (<see cref="LifeArt.Caustics"/>),
    /// each moved by the time and pinned to the floor by <paramref name="pinX"/> and <paramref name="pinY"/> (where the
    /// floor's origin would be on the picture, in layout units: the camera's target times a tile's size there,
    /// negated), wrapped by the net's repeat and held to the 3-unit grid, so every edge falls on a texel of the field.
    /// </summary>
    public static void Caustics(double time, float pinX, float pinY, List<HazeLayer> into)
    {
        foreach (var (scale, east, down, tint) in CausticLayers)
        {
            double repeat = LifeArt.CausticSize * (double)scale;
            float Held(double v) { float snapped = Snap((float)Around(v, repeat)); return snapped >= repeat ? 0f : snapped; }
            into.Add(new HazeLayer(scale, Held(pinX + time * east), Held(pinY + time * down), tint));
        }
    }

    /// <summary><paramref name="v"/> wrapped into [0, <paramref name="span"/>).</summary>
    private static double Around(double v, double span) => ((v % span) + span) % span;

    /// <summary>
    /// The layers of mist a kind of weather lays over the picture at a moment, the nearest last. A layer's
    /// offset wraps where its cloud repeats, so it stays small however long the mist has drifted.
    /// </summary>
    public static void Haze(FieldWeather weather, double time, List<HazeLayer> into)
    {
        // A layer whose texels are `scale` units wide, begun `lead` units along, drifting east and down at these speeds
        void Layer(float scale, float lead, float east, float down, Color tint)
        {
            double repeat = LifeArt.HazeSize * (double)scale;
            into.Add(new HazeLayer(scale, (float)((lead + time * east) % repeat), (float)(time * down % repeat), tint));
        }

        switch (weather)
        {
            case FieldWeather.Fog:
                Layer(26f, 400f, 7f, 3f, new Color(232, 236, 244, 100));
                Layer(15f, 0f, 16f, 0f, new Color(232, 236, 244, 130));
                break;
            case FieldWeather.Sandstorm:
                Layer(22f, 300f, 170f, 0f, new Color(226, 198, 140, 90));
                Layer(12f, 0f, 300f, 20f, new Color(226, 198, 140, 120));
                break;
            case FieldWeather.HeavySnow:
                Layer(18f, 0f, 220f, 90f, new Color(255, 255, 255, 70));
                break;
            case FieldWeather.Blizzard:
                Layer(24f, 200f, 380f, 60f, new Color(255, 255, 255, 110));
                Layer(14f, 0f, 620f, 110f, new Color(255, 255, 255, 130));
                break;
        }
    }
}

/// <summary>The pixel art of the field's small effects and of the emote bubbles. No GPU calls.</summary>
internal static partial class LifeArt
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>A rim one texel wide, in one colour, round what is painted in a cell so far.</summary>
    private static void Rim(PixelCanvas c, int x0, int y0, int size, Color col)
    {
        var marks = new List<(int X, int Y)>();
        for (int y = y0; y < y0 + size; y++)
            for (int x = x0; x < x0 + size; x++)
            {
                if (c.IsOpaque(x, y)) continue;
                bool Painted(int px, int py) => px >= x0 && px < x0 + size && py >= y0 && py < y0 + size && c.IsOpaque(px, py);
                if (Painted(x + 1, y) || Painted(x - 1, y) || Painted(x, y + 1) || Painted(x, y - 1)) marks.Add((x, y));
            }
        foreach (var (x, y) in marks) c.SetRaw(x, y, col);
    }

    /// <summary>
    /// The atlas of effect cells, 16 texels each, eight to a row, in white and greys so each is tinted when
    /// drawn: a shoe print, three frames of a puff, a leaf flat and turned over, three frames of a ring, a drop,
    /// the two frames of a raindrop landing, and a star.
    /// </summary>
    public static PixelCanvas Atlas()
    {
        const int cell = FieldLife.Cell;
        var c = new PixelCanvas(cell * FieldLife.Columns, cell * FieldLife.AtlasRows);
        var white = Color.White;
        var grey = Rgb(206, 206, 214);
        var dark = Rgb(96, 100, 96);
        (int X, int Y) Origin(int index) => (cell * (index % FieldLife.Columns), cell * (index / FieldLife.Columns));

        // A shoe print, toe to the top: the sole, rounded at both ends, and a texel apart the heel
        c.Rect(5, 3, 6, 5, white);
        c.Rect(6, 2, 4, 1, white);
        c.Rect(6, 8, 4, 1, white);
        c.Rect(6, 10, 4, 2, white);
        c.Rect(7, 12, 2, 1, white);

        // Puffs: discs of 6, 10 and 12 texels with a grey lower right
        int[] sizes = { 6, 10, 12 };
        for (int f = 0; f < 3; f++)
        {
            int ox = cell * (FieldLife.Puff + f), size = sizes[f], x0 = ox + (cell - size) / 2, y0 = cell - size - 1;
            Pix.Disc(c, x0, y0, size, grey);
            Pix.Disc(c, x0, y0, size - 2, white);
            if (f == 2)
            {
                // The last frame is breaking up: holes in the cloud
                c.SetRaw(x0 + 5, y0 + 5, default);
                c.SetRaw(x0 + 6, y0 + 5, default);
                c.SetRaw(x0 + 3, y0 + 8, default);
                c.SetRaw(x0 + 4, y0 + 8, default);
            }
        }

        // A leaf lying flat, six texels by four, lit above and shaded below, with a dark rim
        var (lx, ly) = Origin(FieldLife.Leaf);
        c.Rect(lx + 6, ly + 6, 4, 1, white);
        c.Rect(lx + 5, ly + 7, 6, 1, white);
        c.Rect(lx + 5, ly + 8, 6, 1, grey);
        c.Rect(lx + 6, ly + 9, 4, 1, grey);
        Rim(c, lx, ly, cell, dark);

        // The same leaf turned over: a blade from lower left to upper right
        var (tx, ty) = Origin(FieldLife.Leaf + 1);
        c.Rect(tx + 9, ty + 5, 2, 1, white);
        c.Rect(tx + 8, ty + 6, 3, 1, white);
        c.Rect(tx + 7, ty + 7, 3, 1, white);
        c.Rect(tx + 6, ty + 8, 3, 1, grey);
        c.Rect(tx + 5, ty + 9, 3, 1, grey);
        c.Rect(tx + 5, ty + 10, 2, 1, grey);
        Rim(c, tx, ty, cell, dark);

        // A drop
        var (dx, dy) = Origin(FieldLife.Drop);
        c.Rect(dx + 7, dy + 6, 2, 1, white);
        c.Rect(dx + 6, dy + 7, 4, 2, white);

        // Rings seen from above: ellipses of 8, 11 and 14 texels, a texel thick, the widest broken in four
        for (int f = 0; f < 3; f++)
        {
            var (ox, oy) = Origin(FieldLife.Ring + f);
            float rx = 4f + f * 1.5f, ry = rx * 0.6f;
            for (int y = 0; y < cell; y++)
                for (int x = 0; x < cell; x++)
                {
                    float u = (x + 0.5f - 8f) / rx, v = (y + 0.5f - 8f) / ry;
                    float d = u * u + v * v;
                    float inner = (rx - 1.2f) / rx;
                    if (d > 1f || d < inner * inner) continue;
                    if (f == 2 && (Math.Abs(x - 8) < 2 || Math.Abs(y - 8) < 1)) continue;
                    c.SetRaw(ox + x, oy + y, white);
                }
        }

        // A raindrop landing: a spot, then four specks flying apart
        var (fx, fy) = Origin(FieldLife.Fleck);
        c.Rect(fx + 7, fy + 6, 2, 3, white);
        c.Rect(fx + 6, fy + 7, 4, 2, white);
        var (gx, gy) = Origin(FieldLife.Fleck + 1);
        c.Rect(gx + 3, gy + 8, 2, 1, white);
        c.Rect(gx + 11, gy + 8, 2, 1, white);
        c.Rect(gx + 5, gy + 6, 1, 1, white);
        c.Rect(gx + 10, gy + 6, 1, 1, white);
        c.Rect(gx + 7, gy + 5, 2, 1, white);
        c.Rect(gx + 7, gy + 10, 2, 1, grey);

        // A glint: a four-pointed star, for what answers the Underground's radar
        var (sx, sy) = Origin(FieldLife.Star);
        c.Rect(sx + 7, sy + 2, 2, 12, white);
        c.Rect(sx + 2, sy + 7, 12, 2, white);
        c.Rect(sx + 6, sy + 5, 4, 6, white);
        c.Rect(sx + 5, sy + 6, 6, 4, white);

        // A diver's bubbles (plan 21 · H5): small, a ring four texels across round a glint
        var (bx, by) = Origin(FieldLife.Bubble);
        c.Rect(bx + 7, by + 6, 2, 1, white);
        c.Rect(bx + 6, by + 7, 1, 2, white);
        c.Rect(bx + 9, by + 7, 1, 2, white);
        c.Rect(bx + 7, by + 9, 2, 1, white);
        c.SetRaw(bx + 7, by + 7, white);
        // Grown: a ring six texels across with a body inside, so it reads over pale sand, and a glint at its upper left
        var (gbx, gby) = Origin(FieldLife.Bubble + 1);
        c.Rect(gbx + 6, gby + 5, 4, 1, white);
        c.Rect(gbx + 5, gby + 6, 1, 4, white);
        c.Rect(gbx + 10, gby + 6, 1, 4, white);
        c.Rect(gbx + 6, gby + 10, 4, 1, white);
        for (int y = 6; y < 10; y++)
            for (int x = 6; x < 10; x++) c.SetRaw(gbx + x, gby + y, new Color(255, 255, 255, 90));
        c.SetRaw(gbx + 6, gby + 7, white);
        c.SetRaw(gbx + 7, gby + 6, white);
        // Bursting: four specks flying apart
        var (kx, ky) = Origin(FieldLife.Bubble + 2);
        c.SetRaw(kx + 4, ky + 5, white);
        c.SetRaw(kx + 11, ky + 5, white);
        c.SetRaw(kx + 5, ky + 11, white);
        c.SetRaw(kx + 10, ky + 11, white);
        // The marks of plan 21 · part r: a plank pressed down, a heap of salt and the little left of one
        PaintMarks(c);
        // The DexNav's shiver marks (plan 10 · F12), in two cells of the marks' rows no block takes
        PaintShivers(c);
        // A ball thrown from the field and its flash (plan 23 · Z18), in two blocks of the marks' rows no mark takes
        PaintThrown(c);
        return c;
    }

    public const int CausticSize = 64, CausticCells = 4;

    /// <summary>
    /// The light the waves throw down on the sea floor (plan 21 · H5; style guide, "The sea floor"): a net of bright
    /// lines, the edges between the cells of a Worley pattern that repeats at its edges, white, its alpha 255 in the
    /// lines' core and 110 at their fringe, nothing between. Drawn point-filtered over the picture in layers
    /// (<see cref="WeatherFx.Caustics"/>).
    /// </summary>
    public static PixelCanvas Caustics()
    {
        const int span = CausticSize / CausticCells;
        var c = new PixelCanvas(CausticSize, CausticSize);
        // Each cell's point, somewhere inside it
        var points = new Vector2[CausticCells, CausticCells];
        for (int j = 0; j < CausticCells; j++)
            for (int i = 0; i < CausticCells; i++)
                points[i, j] = new Vector2((i + 0.15f + 0.7f * GroundBaker.Rand01(i, j, 960)) * span, (j + 0.15f + 0.7f * GroundBaker.Rand01(i, j, 961)) * span);
        for (int y = 0; y < CausticSize; y++)
            for (int x = 0; x < CausticSize; x++)
            {
                var at = new Vector2(x + 0.5f, y + 0.5f);
                int ci = x / span, cj = y / span;
                float f1 = float.MaxValue, f2 = float.MaxValue;
                for (int dj = -2; dj <= 2; dj++)
                    for (int di = -2; di <= 2; di++)
                    {
                        int i = ci + di, j = cj + dj;
                        int wi = ((i % CausticCells) + CausticCells) % CausticCells, wj = ((j % CausticCells) + CausticCells) % CausticCells;
                        // The point of a cell past the edge is its own cell's, moved by the repeat
                        var p = points[wi, wj] + new Vector2((i - wi) * span, (j - wj) * span);
                        float d = Vector2.Distance(at, p);
                        if (d < f1) { f2 = f1; f1 = d; }
                        else if (d < f2) f2 = d;
                    }
                float edge = f2 - f1;
                if (edge < 0.8f) c.SetRaw(x, y, new Color(255, 255, 255, 255));
                else if (edge < 1.6f) c.SetRaw(x, y, new Color(255, 255, 255, 110));
            }
        return c;
    }

    public const int HazeSize = 128;

    /// <summary>
    /// Mist: a cloud that repeats at its edges, white, its alpha the thickness of the cloud. Drawn large and
    /// smooth over the picture, in layers (<see cref="WeatherFx.Haze"/>).
    /// </summary>
    public static PixelCanvas Haze()
    {
        var c = new PixelCanvas(HazeSize, HazeSize);
        for (int y = 0; y < HazeSize; y++)
            for (int x = 0; x < HazeSize; x++)
            {
                float n = 0.5f * Lattice(x, y, 32) + 0.3f * Lattice(x, y, 16) + 0.2f * Lattice(x, y, 8);
                // Thin cloud is no cloud: wisps with clear air between them
                float a = Math.Clamp((n - 0.3f) / 0.42f, 0f, 1f);
                a = a * a * (3f - 2f * a);
                c.SetRaw(x, y, new Color(255, 255, 255, (int)(a * 255f)));
            }
        return c;
    }

    /// <summary>Smooth noise from a lattice <paramref name="cell"/> texels apart that wraps at the haze's edge.</summary>
    private static float Lattice(int x, int y, int cell)
    {
        int period = HazeSize / cell;
        float fx = x / (float)cell, fy = y / (float)cell;
        int x0 = (int)fx, y0 = (int)fy;
        float tx = fx - x0, ty = fy - y0;
        tx = tx * tx * (3f - 2f * tx);
        ty = ty * ty * (3f - 2f * ty);
        float At(int i, int j) => GroundBaker.Rand01(i % period, j % period, 930 + cell);
        float top = At(x0, y0) + (At(x0 + 1, y0) - At(x0, y0)) * tx;
        float bottom = At(x0, y0 + 1) + (At(x0 + 1, y0 + 1) - At(x0, y0 + 1)) * tx;
        return top + (bottom - top) * ty;
    }

    public const int BubbleWidth = 20, BubbleHeight = 22;

    /// <summary>
    /// A bubble over someone's head, 20 by 22: white with a tail, and its sign in the middle. The three frames
    /// it pops up in are the same bubble at 10, 16 and 20 texels wide.
    /// </summary>
    public static PixelCanvas Bubble(EmoteBubble kind)
    {
        var c = new PixelCanvas(BubbleWidth, BubbleHeight);
        var white = Rgb(252, 252, 250);
        var shade = Rgb(206, 210, 224);
        c.Rect(2, 1, 16, 15, white);
        c.Rect(1, 2, 18, 13, white);
        c.Rect(2, 15, 16, 1, shade);
        // The tail
        c.Rect(8, 16, 4, 2, white);
        c.Rect(9, 18, 2, 2, white);

        var red = Rgb(226, 56, 56);
        var blue = Rgb(58, 108, 214);
        var ink = Rgb(74, 70, 96);
        switch (kind)
        {
            case EmoteBubble.Exclaim:
                c.Rect(9, 3, 2, 7, red);
                c.Rect(9, 12, 2, 2, red);
                break;
            case EmoteBubble.Question:
                c.Rect(7, 3, 6, 2, blue);
                c.Rect(11, 5, 2, 3, blue);
                c.Rect(9, 7, 2, 3, blue);
                c.Rect(6, 5, 2, 2, blue);
                c.Rect(9, 12, 2, 2, blue);
                break;
            case EmoteBubble.Dots:
                foreach (int x in new[] { 4, 9, 14 }) c.Rect(x, 8, 2, 2, ink);
                break;
            case EmoteBubble.Note:
                c.Rect(11, 3, 2, 8, ink);
                c.Rect(13, 3, 2, 3, ink);
                c.Rect(7, 9, 5, 4, ink);
                break;
            case EmoteBubble.Heart:
                c.Rect(5, 4, 4, 4, red);
                c.Rect(11, 4, 4, 4, red);
                c.Rect(6, 7, 8, 3, red);
                c.Rect(8, 10, 4, 2, red);
                c.Rect(9, 12, 2, 1, red);
                c.Rect(6, 5, 1, 1, Rgb(250, 160, 160));
                break;
            case EmoteBubble.Sleep:
                // Two Zs, the second smaller
                c.Rect(4, 5, 6, 1, blue); c.Rect(7, 6, 2, 2, blue); c.Rect(5, 8, 2, 2, blue); c.Rect(4, 10, 6, 1, blue);
                c.Rect(12, 3, 4, 1, blue); c.Rect(14, 4, 1, 1, blue); c.Rect(13, 5, 1, 1, blue); c.Rect(12, 6, 4, 1, blue);
                break;
            case EmoteBubble.Sweat:
                c.Rect(9, 3, 2, 3, blue);
                c.Rect(8, 6, 4, 4, blue);
                c.Rect(7, 8, 6, 3, blue);
                c.Rect(8, 11, 4, 1, blue);
                c.Rect(9, 8, 1, 2, Rgb(170, 206, 250));
                break;
        }
        Pix.Outline(c);
        return c;
    }

    private static readonly Color Dark = Rgb(40, 34, 48);

    /// <summary>
    /// A door standing ajar (<paramref name="frame"/> 1) or open (2), the size of the shut door it covers on the
    /// wall: the dark of the room, with a wooden leaf swung in against its frame, or glass panes slid aside.
    /// </summary>
    public static PixelCanvas OpenDoor(bool glass, int width, int height, int frame)
    {
        var c = new PixelCanvas(width, height);
        if (glass)
        {
            // The steel frame stays; the two panes have slid a third, then two thirds, of the way apart
            var steel = Tone.Of(200, 206, 218, 232, 236, 242, 140, 148, 168);
            Pix.Raised(c, 0, 0, width, height, steel);
            int inner = width - 4, gap = inner * frame / 3;
            c.Rect(2 + (inner - gap) / 2, 7, Math.Max(2, gap), height - 10, Dark);
            return c;
        }

        // A wooden door: the opening, and the leaf seen edge-on against the hinge side
        var frameTone = Rgb(248, 246, 238);
        var wood = Tone.Of(150, 98, 62, 178, 124, 82, 108, 70, 50);
        c.Rect(0, 0, width, height, frameTone);
        c.Rect(2, 2, width - 4, height - 2, Dark);
        int leaf = frame == 1 ? (width - 4) / 2 : 4;
        Pix.Raised(c, 2, 2, leaf, height - 2, wood);
        // The light from outside falls a little way in
        c.Rect(2 + leaf, height - 4, width - 4 - leaf, 4, Rgb(74, 62, 76));
        return c;
    }
}
