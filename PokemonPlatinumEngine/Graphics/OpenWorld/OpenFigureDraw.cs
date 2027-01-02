using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The open world's figures drawn (plan 32 · OW9; style guide, "Open world", "People and Pokémon"): the people as rigs
/// of the grown kit and the Pokémon as their models at their heights in metres, the twelve nearest within
/// <see cref="OpenFigures.LiveReach"/> live (posed walking by how far they moved, with their outline's shell within
/// <see cref="OpenFigures.OutlineReach"/>: a Pokémon's three levels are its model with its shell, without it, and its
/// impostor), the rest as impostors: cards turned to the camera by the impostor program, each showing the one of eight
/// views of its look (baked once a look, one look a frame, into a shared atlas of <see cref="MostLooks"/> rows) nearest
/// the camera's side of it, turned by the figure's own way. A trainer who has caught the player's eye has the "!" over
/// their head, popping up as the grid's does. A look whose rig or model isn't made yet is asked for and drawn once it
/// is (never waited for). Every load through <see cref="Gpu"/>, under <c>openfigure</c>.
/// </summary>
internal sealed class OpenFigureDraw
{
    /// <summary>
    /// An impostor's view, in texels (square: the people framed 2 m tall, a Pokémon a little over its height; a figure
    /// past the live reach stands under fifty pixels of the 1080p scene), the views across and the looks the atlas holds.
    /// </summary>
    public const int Cell = 96, Views = 8, MostLooks = 48;

    /// <summary>How tall a person's impostor is framed, in metres.</summary>
    public const float PersonFrame = 2.0f;

    /// <summary>How many impostors a frame draws at most.</summary>
    public const int MostImpostors = 128;

    private readonly Dictionary<string, (int Row, float Frame, double Used)> rows = new(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, (Vector3 Last, float Walk, float Speed, double Exclaimed)> motion = new();
    // Each person's grown motion (plan 30 · FM6): its gait, yaw, lean and turns from how fast its feet moved over the ground
    private readonly Dictionary<string, GrownMotion> grownMotion = new();

    // How each Pokémon on four jointed legs goes (style guide, "Open world", "Four legs"): its gait, its legs' length and its size in metres, the way it has come to face
    private sealed class Going
    {
        public readonly GaitMotion Motion = new();
        public float Leg, Scale, Yaw;
    }

    private readonly Dictionary<string, Going> gaits = new();

    /// <summary>How near the eye a Pokémon goes by its gait: further off it is an impostor, or as good as one.</summary>
    private const float GaitReach = 60f;

    // The frame's figures as they are drawn: each at its eased place
    private readonly List<OpenFigure> own = new();
    private Texture2D atlas;
    private RenderTexture2D bakeTarget;
    private Mesh cards;
    private Material cardMaterial;
    private bool loaded;
    private double lastTime = double.NaN;
    private readonly List<int> live = new(), far = new();
    private IReadOnlyList<OpenFigure> figures = Array.Empty<OpenFigure>();

    // What the last frame drew, for the harness
    public int Live { get; private set; }
    public int Impostors { get; private set; }
    public int Waiting { get; private set; }
    public int Exclaiming { get; private set; }
    public int LooksBaked => rows.Count;

    /// <summary>The impostors' atlas as it stands, for the harness to look at (read back from the card).</summary>
    public Texture2D AtlasTexture => atlas;

    private void Ensure(OpenShaders shaders)
    {
        if (loaded) return;
        var blank = Raylib.GenImageColor(Cell * Views, Cell * MostLooks, new Color(0, 0, 0, 0));
        atlas = Gpu.TextureFromImage(blank, "openfigure");
        Raylib.UnloadImage(blank);
        Raylib.SetTextureFilter(atlas, TextureFilter.Bilinear);
        Raylib.SetTextureWrap(atlas, TextureWrap.Clamp);
        bakeTarget = Gpu.Target(Cell, Cell, "openfigure");
        var v = new OpenVertices(MostImpostors * 6);
        for (int i = 0; i < MostImpostors * 6; i++) v.Add(Vector3.Zero, Vector3.Zero, Vector2.Zero, Color.White);
        cards = v.Pack();
        Gpu.Upload(ref cards, "openfigure");
        cardMaterial = RenderContext.MaterialFor(shaders.Impostor, atlas);
        loaded = true;
    }

    /// <summary>
    /// The frame's figures: which are live and which impostors (<see cref="OpenFigures.Choose"/>), their walks moved on
    /// by how far each came since the last frame, the looks not made yet asked for, and one impostor's look baked where
    /// one is wanted (outside any texture mode: the bake has a target of its own).
    /// </summary>
    public void Prepare(RenderContext context, OpenShaders shaders, IReadOnlyList<OpenFigure> given, Vector3 eye, double time)
    {
        Ensure(shaders);
        var list = own;
        list.Clear();
        list.AddRange(given);
        figures = list;
        float dt = double.IsNaN(lastTime) ? 0f : (float)Math.Clamp(time - lastTime, 0, 0.25);
        lastTime = time;
        OpenFigures.Choose(list, eye, live, far);
        Exclaiming = 0;
        var seen = new HashSet<string>();
        for (int n = 0; n < list.Count; n++)
        {
            var f = list[n];
            seen.Add(f.Key);
            if (!motion.TryGetValue(f.Key, out var m)) m = (f.Feet, 0f, 0f, f.Exclaiming ? time : double.NaN);
            else list[n] = f = f with { Feet = OpenFigures.Eased(m.Last, f.Feet, dt) };
            float moved = new Vector2(f.Feet.X - m.Last.X, f.Feet.Z - m.Last.Z).Length();
            if (moved > 2f) moved = 0f;
            float speed = dt > 0 ? moved / dt : m.Speed;
            float stride = f.Kind == OpenFigureKind.Person ? 1.6f : MathF.Max(0.6f, f.Height * 1.4f);
            double exclaimed = f.Exclaiming ? (double.IsNaN(m.Exclaimed) ? time : m.Exclaimed) : double.NaN;
            motion[f.Key] = (f.Feet, (m.Walk + moved / stride) % 1f, m.Speed + (speed - m.Speed) * Math.Min(1f, dt * 10f), exclaimed);
            // A person's rig of the grown kit walks by its own motion, handed the velocity over the ground in metres a
            // second (an open figure's model unit is the rig's own, drawn unscaled)
            if (f.Kind == OpenFigureKind.Person && CharacterModels.TryGet(f.Look, context.Shaders) is { Style.Kit: Data.CharacterKit.Grown } rig)
            {
                if (!grownMotion.TryGetValue(f.Key, out var gm)) grownMotion[f.Key] = gm = GrownMotion.For(rig, f.Yaw);
                gm.Step(dt, Graphics.FieldRigChoice.VelocityOf(m.Last, f.Feet, dt, 1f), f.Yaw);
                if (Ground is { } ground && Vector3.DistanceSquared(f.Feet, eye) < OpenFigures.OutlineReach * OpenFigures.OutlineReach) gm.StandOn(dt, OpenFooting.SlopeUnder(ground, f.Feet, gm.Yaw));
                var (look, says) = Attends(list, n, gm.Yaw, time);
                gm.Attend(dt, look, says);
            }
            else if (f.Kind != OpenFigureKind.Person && Vector3.DistanceSquared(f.Feet, eye) < GaitReach * GaitReach && PokemonModels.TryGet(f.Look, out var model) && model.Imported?.Legs is { } legs)
            {
                float scale = PokemonScale(model, f);
                if (!gaits.TryGetValue(f.Key, out var go)) gaits[f.Key] = go = new Going { Yaw = f.Yaw };
                (go.Leg, go.Scale) = (legs.Reach * scale, scale);
                float turn = Math.Clamp(GrownMotion.Wrap(f.Yaw - go.Yaw) * (1f - MathF.Exp(-9f * dt)), -5f * dt, 5f * dt);
                go.Yaw = GrownMotion.Wrap(go.Yaw + turn);
                var rise = go.Motion.Moving + speed > 0.01f || go.Motion.Slope == Vector2.Zero ? SlopeFor(f, go.Yaw, legs.Reach * scale) : go.Motion.Slope;
                go.Motion.Step(dt, speed, dt > 0f ? turn / dt : 0f, go.Leg, rise);
            }
            if (f.Exclaiming) Exclaiming++;
        }
        foreach (var key in new List<string>(gaits.Keys)) if (!seen.Contains(key)) gaits.Remove(key);
        foreach (var key in new List<string>(motion.Keys)) if (!seen.Contains(key)) motion.Remove(key);
        foreach (var key in new List<string>(grownMotion.Keys)) if (!seen.Contains(key)) grownMotion.Remove(key);

        // The looks asked for ahead, and one impostor's look baked a frame
        Waiting = 0;
        Pending = 0;
        bool bakedOne = false;
        foreach (int i in live) if (!Ready(context, list[i])) Waiting++;
        foreach (int i in far)
        {
            var f = list[i];
            string known = f.Impostor;
            if (rows.TryGetValue(known, out var kept)) { rows[known] = kept with { Used = time }; continue; }
            if (!Ready(context, f)) { Waiting++; continue; }
            if (bakedOne) { Pending++; continue; }
            Bake(context, f, time);
            bakedOne = true;
        }
    }

    /// <summary>How many far figures' looks were ready and still wait for their impostor's bake (one a frame).</summary>
    public int Pending { get; private set; }

    /// <summary>Whether a figure's rig or model is on the card (asking for it if not, never waiting).</summary>
    private static bool Ready(RenderContext context, OpenFigure f)
    {
        if (f.Kind == OpenFigureKind.Person) return CharacterModels.TryGet(f.Look, context.Shaders) != null;
        if (PokemonModels.TryGet(f.Look, out _)) return true;
        PokemonModels.Request(f.Look);
        return false;
    }

    /// <summary>The land the figures stand on, whose slope the near ones' feet go by; null for a tool's scene without one.</summary>
    public PokemonPlatinumEngine.OpenWorld.OpenGround? Ground { get; set; }

    /// <summary>Where the player stands, whom people near look at; null for a tool's scene without one.</summary>
    public Vector3? Player { get; set; }

    /// <summary>How near the player is looked at, and how near two who face one another talk, in metres.</summary>
    internal const float NoticeReach = 5.5f, ChatReach = 2.6f;

    // Whom each talks with, and when: two who stand together facing one another take turns, four seconds each
    private (Vector2 Look, bool Says) Attends(List<OpenFigure> list, int n, float yaw, double time)
    {
        var f = list[n];
        float seed = SeedOf(f.Key);
        // (two on a bench turn to one another for a while and take turns speaking; one alone looks about)
        if (f.Passing && f.Posed == Overworld.Stance.Sit)
        {
            for (int i = 0; i < list.Count; i++)
            {
                var o = list[i];
                if (i == n || !o.Passing || o.Posed != Overworld.Stance.Sit || Vector3.DistanceSquared(o.Feet, f.Feet) > 1.3f * 1.3f) continue;
                bool first = string.CompareOrdinal(f.Key, o.Key) < 0;
                double turn = time / 4.7 + SeedOf(first ? f.Key : o.Key) * 5.0, part = turn - Math.Floor(turn);
                if (((long)Math.Floor(turn) & 3) == 3) break;
                float to = MathF.IEEERemainder(MathF.Atan2(o.Feet.X - f.Feet.X, o.Feet.Z - f.Feet.Z) - yaw, MathF.Tau);
                return (new Vector2(Math.Clamp(to, -0.95f, 0.95f), 0.04f), ((long)Math.Floor(turn) & 1) == (first ? 0 : 1) && part < 0.8);
            }
            if (Player is { } by && Vector3.DistanceSquared(by, f.Feet) < NoticeReach * NoticeReach && IdleActs.Toward(f.Feet, yaw, by) is { } up) return (up, false);
            return (IdleActs.Glance(seed, time), false);
        }
        // (someone dancing, sitting or lying turns their head to nobody)
        if (f.Dancing || f.Posed is not (null or Overworld.Stance.Stand)) return (Vector2.Zero, f.Saying);
        if (f.Saying || f.Gesture != null) return (Player is { } at ? IdleActs.Toward(f.Feet, yaw, at) ?? Vector2.Zero : Vector2.Zero, f.Saying);
        for (int i = 0; i < list.Count; i++)
        {
            var o = list[i];
            if (i == n || o.Kind != OpenFigureKind.Person || Vector3.DistanceSquared(o.Feet, f.Feet) > ChatReach * ChatReach) continue;
            if (IdleActs.Toward(f.Feet, f.Yaw, o.Feet) is not { } mine || IdleActs.Toward(o.Feet, o.Yaw, f.Feet) is not { } theirs) continue;
            if (MathF.Abs(mine.X) > 0.8f || MathF.Abs(theirs.X) > 0.8f) continue;
            bool first = string.CompareOrdinal(f.Key, o.Key) < 0;
            double turn = time / 4.3 + SeedOf(first ? f.Key : o.Key) * 5.0;
            bool speaks = ((long)Math.Floor(turn) & 1) == (first ? 0 : 1) && turn - Math.Floor(turn) < 0.85;
            return (mine, speaks);
        }
        if (Player is { } player && Vector3.DistanceSquared(player, f.Feet) < NoticeReach * NoticeReach && IdleActs.Toward(f.Feet, yaw, player) is { } look) return (look, false);
        return (IdleActs.Glance(seed, time), false);
    }

    private static float SeedOf(string key) => (Core.SplitMix.Fnv(key) & 0xFFFF) / 65536f;

    /// <summary>The figure's pose and where it is drawn, by how it has been moving.</summary>
    private (CharacterPose Person, PokePose Pokemon) PoseOf(OpenFigure f, double time)
    {
        (Vector3 Last, float Walk, float Speed, double Exclaimed) m = motion.TryGetValue(f.Key, out var mm) ? mm : (f.Feet, 0f, 0f, double.NaN);
        bool moving = m.Speed > 0.25f;
        // Each figure breathes on its own time, by its key
        float offset = (Core.SplitMix.Fnv(f.Key) & 1023) / 1023f * 4f;
        var person = new CharacterPose { Time = (float)(time % 3600.0) + offset, Walk = m.Walk, WalkBlend = moving ? 1f : 0f, Running = m.Speed > 3f };
        if (f.Kind == OpenFigureKind.Person)
        {
            float seed = SeedOf(f.Key);
            person.Blink = IdleActs.Blinks(seed, time);
            WorldRenderer.Acted(ref person, f.Gesture, f.GestureAge, f.Mood);
            person.MouthOpen = f.MouthOpen;
            if (!f.Saying && f.Gesture == null && !f.Exclaiming && !f.Dancing && f.Posed is null or Overworld.Stance.Stand) (person.Idle, person.IdleShare) = IdleActs.At(seed, time);
        }
        // (a grown rig's gait from its own motion: plan 30 · FM6)
        // (whoever is set sitting or lying and moves all the same is carried, as the salt cutter in his boat is: no step of theirs)
        bool carried = moving && f.Posed is not (null or Overworld.Stance.Stand);
        if (carried) person.WalkBlend = 0f;
        else if (f.Kind == OpenFigureKind.Person && grownMotion.TryGetValue(f.Key, out var gm)) gm.Fill(ref person);
        if (carried) person.Running = false;
        if (f.Kind == OpenFigureKind.Person && (!moving || carried)) Act(f, ref person, time);
        var pokemon = new PokePose { Time = (float)(time % 3600.0) + offset, Walk = m.Walk, Moving = moving ? 1f : 0f };
        // (one with jointed legs by its own gait: style guide, "Open world", "Four legs")
        if (gaits.TryGetValue(f.Key, out var gait)) pokemon.Gait = gait.Motion.Pose(gait.Leg, gait.Scale, pokemon.Time, SeedOf(f.Key));
        return (person, pokemon);
    }

    /// <summary>What a person standing does: the dance on the spot, or the gesture and the face a script gave them (as the grid's, <see cref="WorldRenderer.Acted"/>).</summary>
    private static void Act(OpenFigure f, ref CharacterPose person, double time)
    {
        if (f.Posed is { } posed && posed != Overworld.Stance.Stand)
        {
            person.Stance = posed;
            person.Seat = f.Seat;
            return;
        }
        if (f.Dancing && f.Gesture == null)
        {
            person.Emote = Emote.Cheer;
            person.EmoteTime = (float)(time % CharacterAnimation.Duration(Emote.Cheer));
            person.Expression = Expression.Neutral;
            return;
        }
    }

    /// <summary>
    /// The dance on the spot (plan 34 · PD12; style guide, "Open world"): two beats to a side, a hop to each beat, the body
    /// swung from one side to the other. Everyone who dances is on the same beat, which is the point of it.
    /// </summary>
    public const float DanceBeat = 0.48f, DanceStep = 0.16f, DanceHop = 0.09f, DanceSwing = 0.55f;

    /// <summary>How far a dancer is off their place and turned at a moment: aside by their own way, up, and round.</summary>
    internal static (float Aside, float Up, float Turn) DanceAt(double time)
    {
        float beats = (float)(time / DanceBeat % 4.0);
        float side = MathF.Sin(beats * MathF.PI / 2f);
        return (side * DanceStep, MathF.Abs(MathF.Sin(beats * MathF.PI)) * DanceHop, side * DanceSwing);
    }

    /// <summary>The ground's rise under a body on four feet, as far before and behind it as its legs are long.</summary>
    private Vector2 SlopeFor(OpenFigure f, float yaw, float reach) =>
        Ground is { } ground ? OpenFooting.SlopeUnder(ground, f.Feet, yaw, Math.Clamp(reach, 0.15f, 0.8f), Math.Clamp(reach * 0.5f, 0.1f, 0.4f)) : Vector2.Zero;

    private static Matrix4x4 RootOf(OpenFigure f) => Matrix4x4.CreateRotationY(f.Yaw) * Matrix4x4.CreateTranslation(f.Feet);

    /// <summary>The scale a Pokémon's model is drawn at for its height in metres.</summary>
    private static float PokemonScale(PokeModel model, OpenFigure f) => OpenFigures.PokemonHeight(f.Height) / MathF.Max(0.05f, model.Height);

    /// <summary>How many live figures the last scene's colour pass passed over as wholly outside the view.</summary>
    public int OffView { get; private set; }

    /// <summary>
    /// A box sure to hold a live figure however it is posed, with its outline's shell: a person within a metre and a half
    /// of its feet across and three metres up; a Pokémon within three times its drawn height and a metre more across and
    /// twice it and a metre more up, or, where its model reaches further (a long body along the ground), half again the
    /// model's own reach and height as drawn and a metre more.
    /// </summary>
    internal static (Vector3 Min, Vector3 Max) LiveBounds(OpenFigure f, float modelHeight = 0f, float modelReach = 0f)
    {
        if (f.Kind == OpenFigureKind.Person) return (f.Feet - new Vector3(1.5f, 0.5f, 1.5f), f.Feet + new Vector3(1.5f, 3f, 1.5f));
        float drawn = OpenFigures.PokemonHeight(f.Height);
        float h = MathF.Max(1f, drawn);
        float scale = drawn / MathF.Max(0.05f, modelHeight);
        float across = MathF.Max(h * 3f + 1f, modelReach * scale * 1.5f + 1f);
        float up = MathF.Max(h * 2f + 1f, modelHeight * scale * 1.5f + 1f);
        return (f.Feet - new Vector3(across, 1f, across), f.Feet + new Vector3(across, up, across));
    }

    private static bool Sees(OpenView view, OpenFigure f, PokeModel? model = null)
    {
        var (min, max) = model is null ? LiveBounds(f) : LiveBounds(f, model.Height, model.Reach);
        return view.Sees(min, max);
    }

    /// <summary>
    /// The live figures in a pass: the depth (a shadow map, the nearest within a reach of a sphere), the colour or the
    /// outline; given the scene's view, those wholly outside it are passed over (they would put nothing on the picture;
    /// never for a shadow map or the mirror, where a figure out of view still casts or is reflected into it).
    /// </summary>
    public int DrawLive(RenderContext context, CharacterPass pass, double time, Vector3? centre = null, float radius = 0f, OpenView? view = null)
    {
        int drawn = 0, off = 0;
        foreach (int i in live)
        {
            var f = figures[i];
            if (centre is { } c && Vector3.Distance(f.Feet, c) > radius + 3f) continue;
            if (pass == CharacterPass.Outline && !WithinOutline(f)) continue;
            if (f.Kind == OpenFigureKind.Person)
            {
                if (CharacterModels.TryGet(f.Look, context.Shaders) is not { } rig) continue;
                if (view is { } v && !Sees(v, f)) { off++; continue; }
                var (person, _) = PoseOf(f, time);
                // (turned the way its grown motion has it, which eases and step-turns: plan 30 · FM6)
                // (whoever sits or lies faces the way they were set, carried along or not)
                float turned = (f.Posed is null or Overworld.Stance.Stand) && grownMotion.TryGetValue(f.Key, out var gm) ? gm.Yaw : f.Yaw;
                var root = Matrix4x4.CreateRotationY(turned) * Matrix4x4.CreateTranslation(f.Feet);
                if (f.Dancing && f.Posed is null or Overworld.Stance.Stand && person.WalkBlend < 0.05f)
                {
                    var (aside, up, turn) = DanceAt(time);
                    root = Matrix4x4.CreateRotationY(turned + turn) * Matrix4x4.CreateTranslation(f.Feet + new Vector3(MathF.Cos(turned) * aside, up, -MathF.Sin(turned) * aside));
                }
                else if (f.Gesture == Overworld.Gesture.Jump)
                    root *= Matrix4x4.CreateTranslation(0f, CharacterAnimation.JumpLift(f.GestureAge % Acting.JumpSeconds) / 32f * OpenBuildingKit.MetresPerTile, 0f);
                // A shadow, and whoever stands well off, in fewer triangles
                float off2 = Vector3.DistanceSquared(f.Feet, eye);
                CharacterRenderer.Draw(context, rig, person, root, pass, coarse: off2 > (pass == CharacterPass.Depth ? OpenFigures.CoarseShadow * OpenFigures.CoarseShadow : OpenFigures.CoarseReach * OpenFigures.CoarseReach));
            }
            else
            {
                if (!PokemonModels.TryGet(f.Look, out var model)) continue;
                if (view is { } v && !Sees(v, f, model)) { off++; continue; }
                var (_, pokemon) = PoseOf(f, time);
                var root = Matrix4x4.CreateScale(PokemonScale(model, f)) * RootOf(gaits.TryGetValue(f.Key, out var going) ? f with { Yaw = going.Yaw } : f);
                PokemonRenderer.Draw(context, model, pokemon, root, pass);
            }
            drawn++;
        }
        if (pass == CharacterPass.Color)
        {
            // (Live counts the figures drawn live, in view or not: what the harness prints of a shot is as it was)
            Live = drawn + off;
            if (view != null) OffView = off;
        }
        return drawn;
    }

    // The eye of the frame, for the outline's reach
    private Vector3 eye;

    /// <summary>Tells where the eye is this frame (the outlines' reach is measured from it).</summary>
    public void SetEye(Vector3 at) => eye = at;

    private bool WithinOutline(OpenFigure f) => Vector3.Distance(f.Feet, eye) <= OpenFigures.OutlineReach;

    /// <summary>The far figures as impostors (the impostor program's uniforms of the frame set; its reach nought).</summary>
    public void DrawImpostors(OpenShaders shaders, Vector3 eyeAt)
    {
        Impostors = 0;
        if (!loaded) return;
        int n = 0;
        var positions = new Vector3[MostImpostors * 6];
        var corners = new Vector2[MostImpostors * 6];
        var sizes = new Vector3[MostImpostors * 6];
        var colours = new Color[MostImpostors * 6];
        Vector2[] corner = { new(0, 0), new(1, 0), new(1, 1), new(0, 0), new(1, 1), new(0, 1) };
        foreach (int i in far)
        {
            if (n == MostImpostors) break;
            var f = figures[i];
            if (!rows.TryGetValue(f.Impostor, out var row)) continue;
            // The figure's way as the colour's alpha, a whole turn in 255ths (a tree's 255 is as good as nought)
            float turns = f.Yaw / MathF.Tau;
            byte way = (byte)((int)MathF.Round((turns - MathF.Floor(turns)) * 255f) % 255);
            for (int k = 0; k < 6; k++)
            {
                positions[n * 6 + k] = f.Feet;
                corners[n * 6 + k] = corner[k];
                sizes[n * 6 + k] = new Vector3(row.Frame, row.Frame, row.Row);
                colours[n * 6 + k] = new Color((byte)255, (byte)255, (byte)255, way);
            }
            n++;
        }
        if (n == 0) return;
        Raylib.UpdateMeshBuffer<Vector3>(cards, 0, positions, 0);
        Raylib.UpdateMeshBuffer<Vector2>(cards, 1, corners, 0);
        Raylib.UpdateMeshBuffer<Vector3>(cards, 2, sizes, 0);
        Raylib.UpdateMeshBuffer<Color>(cards, 3, colours, 0);
        shaders.SetImpostors(eyeAt, 0f, Views, MostLooks);
        var drawn = cards;
        drawn.VertexCount = n * 6;
        drawn.TriangleCount = n * 2;
        Raylib.DrawMesh(drawn, cardMaterial, Matrix4x4.Identity);
        FrameProfiler.Count(n * 2);
        Impostors = n;
    }

    /// <summary>
    /// The "!" over each trainer who has caught the player's eye (the grid's bubble: half size, four fifths, whole in
    /// three frames of a twelfth of a second), a card facing the camera 0.45 m over the head, dimmed as paper is after dark.
    /// </summary>
    /// <param name="player">The player's feet and how long the "!" has stood over them (a bite on the rod), or null for none.</param>
    public void DrawBubbles(Camera3D camera, float lit, double time, (Vector3 Feet, float Age)? player = null)
    {
        var paper = new Color((byte)Math.Clamp(255 * lit, 0, 255), (byte)Math.Clamp(255 * lit, 0, 255), (byte)Math.Clamp(255 * lit, 0, 255), (byte)255);
        var forward = Vector3.Normalize(camera.Target - camera.Position);
        var right = Vector3.Normalize(Vector3.Cross(forward, Vector3.UnitY));
        bool any = false;
        if (player is { } bitten) Bubble(bitten.Feet, 1.62f, bitten.Age, EmoteBubble.Exclaim);
        foreach (var f in figures)
            if (f.Exclaiming && motion.TryGetValue(f.Key, out var m) && !double.IsNaN(m.Exclaimed))
                Bubble(f.Feet, HeadOf(f), (float)(time - m.Exclaimed), EmoteBubble.Exclaim);
            else if (f.Bubble != EmoteBubble.None)
                Bubble(f.Feet, HeadOf(f), f.BubbleAge, f.Bubble); // (a script's: plan 34 · PD12)

        static float HeadOf(OpenFigure f) => f.Kind == OpenFigureKind.Person ? 1.62f : OpenFigures.PokemonHeight(f.Height);

        void Bubble(Vector3 feet, float head, float age, EmoteBubble kind)
        {
            var art = SceneTextures.Bubble(kind);
            float size = age < 0.04f ? 0.5f : age < 0.08f ? 0.8f : 1f;
            float w = LifeArt.BubbleWidth / 32f * OpenBuildingKit.MetresPerTile * size, h = LifeArt.BubbleHeight / 32f * OpenBuildingKit.MetresPerTile * size;
            var bottom = feet + new Vector3(0, head + 0.15f, 0);
            if (!any)
            {
                Rlgl.DrawRenderBatchActive();
                Rlgl.DisableDepthMask();
                any = true;
            }
            Rlgl.SetTexture(art.Id);
            Rlgl.Begin(DrawMode.Quads);
            Rlgl.Color4ub(paper.R, paper.G, paper.B, paper.A);
            var l = bottom - right * (w / 2f);
            var r = bottom + right * (w / 2f);
            Rlgl.TexCoord2f(0, 1); Rlgl.Vertex3f(l.X, l.Y, l.Z);
            Rlgl.TexCoord2f(1, 1); Rlgl.Vertex3f(r.X, r.Y, r.Z);
            Rlgl.TexCoord2f(1, 0); Rlgl.Vertex3f(r.X, r.Y + h, r.Z);
            Rlgl.TexCoord2f(0, 0); Rlgl.Vertex3f(l.X, l.Y + h, l.Z);
            Rlgl.End();
        }
        if (!any) return;
        Rlgl.DrawRenderBatchActive();
        Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
        Rlgl.EnableDepthMask();
    }

    /// <summary>
    /// A look's eight views baked into its row of the atlas (the least lately used row when the atlas is full): the figure
    /// standing facing south, the camera round it an eighth of a turn at a time, lit from above and a little toward the
    /// camera, as the trees' impostors are baked.
    /// </summary>
    private void Bake(RenderContext context, OpenFigure f, double time)
    {
        var fs = context.Shaders;
        int row = rows.Count;
        if (row >= MostLooks)
        {
            string oldest = "";
            double when = double.MaxValue;
            foreach (var (look, r) in rows) if (r.Used < when) { when = r.Used; oldest = look; }
            // Every row shown this very frame: the look waits (drawn as nothing) rather than another's be taken from under it
            if (when >= time) return;
            row = rows[oldest].Row;
            rows.Remove(oldest);
        }
        CharacterRig? rig = f.Kind == OpenFigureKind.Person ? CharacterModels.TryGet(f.Look, fs) : null;
        PokeModel? model = null;
        if (f.Kind == OpenFigureKind.Pokemon) PokemonModels.TryGet(f.Look, out model);
        if (rig == null && model == null) return;
        float frame = f.Kind == OpenFigureKind.Person ? PersonFrame : OpenFigures.PokemonHeight(f.Height) * 1.25f;
        var still = new OpenFigure(f.Kind, f.Key, f.Look, Vector3.Zero, 0f, false, f.Height);
        var canvas = new PixelCanvas(Cell * Views, Cell);
        for (int k = 0; k < Views; k++)
        {
            float a = k * MathF.PI / 4f;
            var look = new Vector3(0, frame / 2f, 0);
            var camera = new Camera3D(look + new Vector3(MathF.Sin(a), 0.14f, MathF.Cos(a)) * 40f, look, Vector3.UnitY, frame, CameraProjection.Orthographic);
            var light = new SceneLighting(Vector3.Normalize(new Vector3(MathF.Sin(a) * 0.35f, 1f, MathF.Cos(a) * 0.35f)),
                new Vector3(0.45f, 0.45f, 0.42f), new Vector3(0.72f, 0.74f, 0.76f), new Vector3(0.6f, 0.6f, 0.58f));
            Raylib.BeginTextureMode(context.Shadows.Target);
            Raylib.ClearBackground(Color.White);
            Raylib.EndTextureMode();
            Raylib.BeginTextureMode(bakeTarget);
            Raylib.ClearBackground(new Color(0, 0, 0, 0));
            Rlgl.SetClipPlanes(1.0, 100.0);
            Raylib.BeginMode3D(camera);
            fs.SetStudio();
            fs.SetLighting(Matrix4x4.Identity, light, camera.Position, 1f);
            fs.SetCharacterStyle(shadowStrength: 0f, rimStrength: 0.2f);
            fs.SetFog(Vector3.One, 0f, 1000f, 2000f);
            fs.SetFlash(default, 0f);
            context.BindShadowMap();
            if (rig != null)
            {
                var set = new CharacterPose { Time = 0.4f, Stance = f.Posed ?? Overworld.Stance.Stand, Seat = f.Seat };
                CharacterRenderer.Draw(context, rig, set, RootOf(still), CharacterPass.Color);
                CharacterRenderer.Draw(context, rig, set, RootOf(still), CharacterPass.Outline);
            }
            else if (model != null)
            {
                var root = Matrix4x4.CreateScale(PokemonScale(model, still)) * RootOf(still);
                PokemonRenderer.Draw(context, model, new PokePose { Time = 0.4f }, root, CharacterPass.Color);
                PokemonRenderer.Draw(context, model, new PokePose { Time = 0.4f }, root, CharacterPass.Outline);
            }
            Raylib.EndMode3D();
            Raylib.EndTextureMode();
            context.UnbindShadowMap();
            Rlgl.SetClipPlanes(0.01, 1000.0);
            var image = Raylib.LoadImageFromTexture(bakeTarget.Texture);
            Raylib.ImageFlipVertical(ref image);
            var view = PixelCanvas.FromImage(image);
            Raylib.UnloadImage(image);
            canvas.Blit(view, k * Cell, 0);
        }
        var rowImage = canvas.ToImage();
        unsafe
        {
            Raylib.UpdateTextureRec(atlas, new Rectangle(0, row * Cell, Cell * Views, Cell), rowImage.Data);
        }
        Raylib.UnloadImage(rowImage);
        rows[f.Impostor] = (row, frame, time);
    }

    public unsafe void Unload()
    {
        if (!loaded) return;
        Gpu.Unload(atlas);
        Gpu.Unload(bakeTarget);
        Gpu.Unload(cards);
        Raylib.MemFree(cardMaterial.Maps);
        rows.Clear();
        motion.Clear();
        loaded = false;
        lastTime = double.NaN;
    }
}
