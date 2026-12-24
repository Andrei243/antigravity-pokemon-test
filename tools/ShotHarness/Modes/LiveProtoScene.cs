using PokemonPlatinumEngine.UI.Kit;

/// <summary>The three looks of a wind-up's shape on the ground the user chooses among (plan 49 · LB0).</summary>
enum WindUpLook
{
    /// <summary>(a) a flat band of the move's type colour, the same from the telling to the landing.</summary>
    Band,
    /// <summary>(b) a ring of marks round the shape's edge, lit one after another; the last lights as it lands.</summary>
    Marks,
    /// <summary>(c) a glow that fills the shape from the user outward and reaches its far edge as it lands.</summary>
    Glow
}

/// <summary>
/// Plan 49 · LB0's picture of a fight on a clock (nothing of it is in the game): the battle's stage widened into a disc
/// fourteen metres across on a square of the era's city, the trainer and the two Pokémon where a tick of
/// <see cref="LiveProtoSim"/> has them, a wind-up's shape on the ground in one of three looks, the moves' own effects
/// timed to the landing, a follow camera at two heights and a first HUD. It draws through the battle's own shaders,
/// light, models and effects into the game's scene target and virtual screen, and never calls the engine's Update or
/// Draw. One unit is a metre, and everybody stands at their own height.
/// </summary>
sealed class LiveProtoScene
{
    const float Near = 0.25f, Far = 300f;
    public const float Disc = LiveProtoSim.ArenaRadius / 100f;

    readonly RenderContext context;
    readonly LiveProtoSim sim;
    readonly SceneMeshes stage;
    readonly FxList fx = new();
    readonly CharacterRig trainer;
    readonly CharacterPose[] trainerPoses;
    readonly float[] trainerYaws;
    readonly PokeModel[] models = new PokeModel[3];
    readonly float[] heights = { 1.6f, 0f, 0f };

    public WindUpLook Look = WindUpLook.Glow;
    public bool High;
    public float Hour = 12f;
    /// <summary>A camera placed by hand in place of the follow camera, for the look at the whole arena.</summary>
    public Camera3D? Overview;
    public string? Caption;
    Camera3D camera;

    public LiveProtoScene(RenderContext context, LiveProtoSim sim)
    {
        this.context = context;
        this.sim = sim;
        context.EnsureLoaded();
        var batches = new MeshBatches();
        BuildSquare(batches);
        stage = SceneMeshes.Upload(batches, context.Shaders, prepassEverything: true);
        trainer = CharacterModels.Get(CharacterStyle.InKit("PLAYER", CharacterKit.Grown), context.Shaders);
        for (int who = 1; who < 3; who++)
        {
            models[who] = PokemonModels.Get(sim.Team[who].LookName);
            heights[who] = sim.Team[who].Species.Height;
        }
        // The trainer's grown walk is worked out once, tick after tick, so any tick can be drawn by itself
        trainerPoses = new CharacterPose[sim.Ticks.Count];
        trainerYaws = new float[sim.Ticks.Count];
        var motion = GrownMotion.For(trainer, MathF.PI);
        var last = At(sim.Ticks[0], 0);
        for (int i = 0; i < sim.Ticks.Count; i++)
        {
            var b = sim.Ticks[i].Bodies[0];
            var now = At(sim.Ticks[i], 0);
            var v = (now - last) * LiveProtoSim.TicksPerSecond;
            // (a new bout puts everybody back at once: that is no walk)
            var velocity = v.Length() > 8f ? Vector2.Zero : new Vector2(v.X, v.Z);
            motion.Step(1f / LiveProtoSim.TicksPerSecond, velocity, YawOf(b));
            float time = i / (float)LiveProtoSim.TicksPerSecond;
            var pose = new CharacterPose { Time = time, Blink = time % 3.7f < 0.12f };
            motion.Fill(ref pose);
            float since = (sim.Ticks[i].Tick - b.HitAt) / (float)LiveProtoSim.TicksPerSecond;
            if (since is >= 0f and < 0.9f) pose.Expression = Expression.Surprised;
            trainerPoses[i] = pose;
            trainerYaws[i] = motion.Yaw;
            last = now;
        }
    }

    static Vector3 At(LiveTick t, int who) => new(t.Bodies[who].X / 100f, 0f, t.Bodies[who].Z / 100f);
    static Vector3 V((int X, int Z) p) => new(p.X / 100f, 0f, p.Z / 100f);
    static float YawOf(in LiveBody b) => MathF.Atan2(b.DirX, b.DirZ);
    static Color Rgb(int r, int g, int b, int a = 255) => new(r, g, b, a);
    static float Smooth(float a, float b, float x) { float t = Math.Clamp((x - a) / (b - a), 0f, 1f); return t * t * (3f - 2f * t); }

    // ------------------------------------------------------------------ the arena

    /// <summary>
    /// A square of the era's city round the disc: the battle's City stage has its scenery behind the foe alone, and a
    /// camera that turns sees all four sides, so the same kit (paving, blocks with lit windows, lamps, trees in
    /// planters, benches) stands all round here, in the era's pale stone under verdigris roofs.
    /// </summary>
    static void BuildSquare(MeshBatches batches)
    {
        var paving = batches.For(SoftTextures.Tiles("liveproto", Rgb(206, 200, 186), Rgb(194, 188, 172), Rgb(158, 152, 140)), MeshPass.Ground);
        Fan(paving, 0f, 0f, 90f, 12, uv: 3.2f);
        // The disc the fight keeps to: a floor of its own inside a kerb of verdigris with a pale stud every fifteen degrees
        var floor = batches.For(SoftTextures.Tiles("liveproto_disc", Rgb(228, 222, 208), Rgb(219, 212, 197), Rgb(182, 176, 163)), MeshPass.Ground);
        Fan(floor, 0f, 0.012f, Disc, 4, uv: 2.4f);
        var white = batches.For(SceneTextures.White);
        white.Lathe(Vector3.Zero, new[] { new Vector2(Disc + 0.34f, 0f), new Vector2(Disc + 0.30f, 0.09f), new Vector2(Disc + 0.06f, 0.09f), new Vector2(Disc + 0.02f, 0f) }, 96, Rgb(86, 140, 124));
        for (int i = 0; i < 24; i++)
        {
            float a = i * MathF.Tau / 24f;
            white.Ellipsoid(new Vector3(MathF.Sin(a) * (Disc + 0.18f), 0.1f, MathF.Cos(a) * (Disc + 0.18f)), new Vector3(0.1f, 0.05f, 0.1f), Rgb(240, 226, 176), 10, 6);
        }

        for (int side = 0; side < 4; side++)
        {
            var turn = Matrix4x4.CreateRotationY(side * MathF.PI / 2f);
            var one = new MeshBatches();
            Side(one, side);
            foreach (var (tex, pass, _, builder) in one.All) batches.For(tex, pass).Append(builder, turn);
        }
        // The city's tower a long way off to the north-west, so a turned camera knows where it looks
        Tower(white, new Vector3(-46f, 0f, -92f));
    }

    static void Fan(MeshBuilder b, float y0, float y, float radius, int rings, float uv)
    {
        const int segments = 64;
        for (int r = 0; r < rings; r++)
            for (int s = 0; s < segments; s++)
            {
                float r0 = radius * r / rings, r1 = radius * (r + 1) / rings, a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments;
                Vector3 P(float rr, float a) => new(MathF.Cos(a) * rr, y0 + y, MathF.Sin(a) * rr);
                Vector2 T(Vector3 p) => new(p.X / uv, p.Z / uv);
                var p00 = P(r0, a0); var p01 = P(r0, a1); var p10 = P(r1, a0); var p11 = P(r1, a1);
                b.Tri(p00, p11, p10, T(p00), T(p11), T(p10), Color.White, Vector3.UnitY);
                if (r > 0) b.Tri(p00, p01, p11, T(p00), T(p01), T(p11), Color.White, Vector3.UnitY);
            }
    }

    static void Side(MeshBatches batches, int side)
    {
        // Backdrop: shaded and shadowed but casting nothing, as a battle's tall scenery is
        var walls = batches.For(SceneTextures.White, MeshPass.Ground);
        var glass = batches.For(SceneTextures.White, MeshPass.Light);
        var white = batches.For(SceneTextures.White);
        Color[] fronts = { Rgb(236, 228, 208), Rgb(224, 212, 188), Rgb(232, 218, 204), Rgb(214, 210, 200) };
        Color[] roofs = { Rgb(86, 140, 124), Rgb(96, 150, 134), Rgb(78, 128, 116) };
        float R(int i, int salt) => GroundBaker.Rand01(i + side * 31, salt, 149);
        const float front = -19f;
        float x = -27f + R(0, 1) * 3f;
        for (int i = 0; x < 24f; i++)
        {
            float w = 6.5f + R(i, 2) * 4f, h = 8.4f + (int)(R(i, 3) * 3f) * 1.6f, z = front - R(i, 4) * 2f, deep = 8f;
            // A street between two of them
            if (i == 2) x += 3.4f;
            var stone = fronts[(i + side) % fronts.Length];
            var roof = roofs[(i + side * 2) % roofs.Length];
            walls.Box(new Vector3(x, 0, z - deep), new Vector3(x + w, h, z), stone, BoxFaces.All);
            walls.Box(new Vector3(x, 0, z), new Vector3(x + w, 0.9f, z + 0.12f), MeshBuilder.Scale(stone, 0.74f), BoxFaces.All);
            walls.Box(new Vector3(x - 0.15f, h, z - deep - 0.15f), new Vector3(x + w + 0.15f, h + 0.3f, z + 0.25f), MeshBuilder.Scale(stone, 0.84f), BoxFaces.All);
            // A steep hip
            float y0 = h + 0.3f, y1 = y0 + 2.6f, inset = 1.5f;
            Vector3 a = new(x, y0, z), b = new(x + w, y0, z), c = new(x + w, y0, z - deep), d = new(x, y0, z - deep);
            Vector3 a1 = new(x + inset, y1, z - inset), b1 = new(x + w - inset, y1, z - inset), c1 = new(x + w - inset, y1, z - deep + inset), d1 = new(x + inset, y1, z - deep + inset);
            void Slope(Vector3 p, Vector3 q, Vector3 q1, Vector3 p1, Color tone) => walls.Quad(p, q, q1, p1, default, default, default, default, tone, Vector3.Normalize(Vector3.Cross(q - p, p1 - p)));
            Slope(a, b, b1, a1, roof);
            Slope(b, c, c1, b1, MeshBuilder.Scale(roof, 0.9f));
            Slope(d, a, a1, d1, MeshBuilder.Scale(roof, 0.9f));
            Slope(a1, b1, c1, d1, MeshBuilder.Scale(roof, 1.08f));
            for (float wy = 1.5f; wy + 1.7f < h; wy += 2.8f)
                for (float wx = x + 0.8f; wx + 1f < x + w - 0.5f; wx += 1.9f)
                {
                    walls.Box(new Vector3(wx - 0.12f, wy - 0.12f, z), new Vector3(wx + 1.02f, wy + 1.62f, z + 0.08f), MeshBuilder.Scale(stone, 0.66f), BoxFaces.All);
                    walls.Box(new Vector3(wx, wy, z), new Vector3(wx + 0.9f, wy + 1.5f, z + 0.1f), Rgb(126, 150, 170), BoxFaces.All);
                    if (R((int)(wx * 7 + wy * 13), 5) < 0.6f)
                        glass.Quad(new Vector3(wx, wy, z + 0.11f), new Vector3(wx + 0.9f, wy, z + 0.11f), new Vector3(wx + 0.9f, wy + 1.5f, z + 0.11f), new Vector3(wx, wy + 1.5f, z + 0.11f),
                            new(0, 1), new(1, 1), new(1, 0), new(0, 0), Rgb(255, 226, 160), Vector3.UnitZ);
                }
            x += w + 0.25f;
        }
        // Between the houses and the disc: two trees in planters, two lamps, a bench
        foreach (float tx in new[] { -7.6f, 7.2f })
        {
            white.Cylinder(new Vector3(tx, 0, -12.4f), 0.95f, 0.85f, 0.6f, 18, Rgb(176, 168, 152));
            TreeModels.Round(batches, tx, -12.4f, 40 + side * 5 + (int)tx, 7, 0.72f, soft: true, y0: 0.35f);
        }
        foreach (float lx in new[] { -11.8f, 2.4f })
        {
            white.Cylinder(new Vector3(lx, 0, -10.2f), 0.09f, 0.07f, 3.4f, 8, Rgb(58, 74, 78));
            white.Box(new Vector3(lx - 0.18f, 3.4f, -10.38f), new Vector3(lx + 0.18f, 3.85f, -10.02f), Rgb(240, 232, 206), BoxFaces.All);
            BattleArenas.Halo(batches, SceneTextures.SoftGlow, new Vector3(lx, 3.6f, -10f), 1.3f, new Color(255, 236, 190, 150));
        }
        white.Box(new Vector3(-3.4f, 0.42f, -11.2f), new Vector3(-1.4f, 0.52f, -10.75f), Rgb(150, 104, 70), BoxFaces.All);
        white.Box(new Vector3(-3.4f, 0.52f, -11.24f), new Vector3(-1.4f, 1.0f, -11.16f), Rgb(150, 104, 70), BoxFaces.All);
        foreach (float leg in new[] { -3.2f, -1.6f }) white.Box(new Vector3(leg - 0.05f, 0, -11.15f), new Vector3(leg + 0.05f, 0.42f, -10.8f), Rgb(58, 74, 78), BoxFaces.All);
    }

    static void Tower(MeshBuilder b, Vector3 foot)
    {
        float y = 0f, half = 7f;
        foreach (var (h, narrower) in new[] { (12f, 0.62f), (16f, 0.6f), (18f, 0.5f), (12f, 0.3f) })
        {
            b.Lathe(foot + new Vector3(0, y, 0), new[] { new Vector2(half, 0), new Vector2(half * narrower * 1.1f, h), new Vector2(half * narrower * 1.35f, h + 0.1f), new Vector2(half * narrower * 1.35f, h + 0.9f), new Vector2(0, h + 0.9f) }, 4, i => i % 2 == 0 ? Rgb(196, 206, 210) : Rgb(168, 180, 188));
            y += h + 0.9f;
            half *= narrower;
        }
    }

    // ------------------------------------------------------------------ the frame

    /// <summary>Behind the trainer and a little to the right, turned to frame the foe the target lock holds: low over the shoulder, or high over the head.</summary>
    Camera3D Follow(LiveTick t)
    {
        // The way to the foe is eased over the ticks before, so a dodge doesn't throw the camera
        var way = Vector3.Zero;
        var stand = Vector3.Zero;
        float sum = 0f;
        for (int back = 0; back < 14; back++)
        {
            int i = t.Tick - 1 - back;
            if (i < 0 || sim.Ticks[i].Bout != t.Bout) break;
            float w = MathF.Exp(-back / 5f);
            way += (At(sim.Ticks[i], 2) - At(sim.Ticks[i], 0)) * w;
            stand += At(sim.Ticks[i], 0) * w;
            sum += w;
        }
        way /= sum;
        stand /= sum;
        float apart = MathF.Max(2f, way.Length());
        var ahead = Vector3.Normalize(way);
        var right = new Vector3(-ahead.Z, 0, ahead.X);
        var middle = stand + ahead * apart * 0.5f;
        var eye = High ? stand - ahead * 3.9f + right * 0.5f + Vector3.UnitY * 4.7f : stand - ahead * 3.3f + right * 1.3f + Vector3.UnitY * 1.95f;
        var look = High ? middle + Vector3.UnitY * 0.2f : middle + right * 0.55f + Vector3.UnitY * 0.65f;
        return new Camera3D(eye, look, Vector3.UnitY, High ? 46f : 44f, CameraProjection.Perspective);
    }

    /// <summary>Renders a tick into the scene target and readies the post passes. Outside any texture mode.</summary>
    public void Render(LiveTick t)
    {
        context.EnsureLoaded();
        var shaders = context.Shaders;
        var rig = ArtLook.ArenaRig(new ArenaSpec(BattleArena.City), Hour);
        var light = rig.Light;
        float time = t.Tick / (float)LiveProtoSim.TicksPerSecond;
        camera = Overview ?? Follow(t);
        camera.FovY = Canvas2D.Layout.FovYFor(camera.FovY);
        Effects(t);

        shaders.SetTime(time);
        shaders.SetWind(0f);
        shaders.SetWalkers(Array.Empty<Vector3>());
        var lightCamera = context.Shadows.LightCamera(Vector3.Zero, light.SunDirection, 34f);
        Raylib.BeginTextureMode(context.Shadows.Target);
        Raylib.ClearBackground(Color.White);
        Rlgl.SetClipPlanes(1.0, 200.0);
        Raylib.BeginMode3D(lightCamera);
        var lightView = Rlgl.GetMatrixModelview();
        var lightProjection = Rlgl.GetMatrixProjection();
        Rlgl.DisableBackfaceCulling();
        stage.DrawDepth();
        Figures(t, CharacterPass.Depth);
        Rlgl.EnableBackfaceCulling();
        Raylib.EndMode3D();
        Raylib.EndTextureMode();

        shaders.SetLighting(Raymath.MatrixMultiply(lightView, lightProjection), light, camera.Position, context.Shadows.Texel);
        shaders.SetCharacterStyle(shadowStrength: 1f, rimStrength: rig.Rim);
        shaders.SetWorldRamp(ArtLook.BattleRamp);
        shaders.SetFog(rig.FogColor, rig.FogAmount, rig.FogNear, rig.FogFar);
        shaders.SetCloudShade(rig.CloudShade);
        shaders.SetGlow(0f, 0f, Vector3.Zero);
        shaders.SetUpright(0f, 0f);
        shaders.SetStageWash(StageLight.None);

        context.BeginScene();
        SkyPainter.Draw(time, context.PartWidth, context.PartHeight, rig.Sky, clouds: true);
        Rlgl.SetClipPlanes(Near, Far);
        Raylib.BeginMode3D(camera);
        Rlgl.DisableBackfaceCulling();
        context.BindShadowMap();
        stage.Draw();
        stage.DrawLights(rig.LampGlow, 0f, Vector3.One);
        // The shapes lie on the ground under everybody
        foreach (var act in t.Acts) if (act != null) WindUp(t, act);
        Figures(t, CharacterPass.Color);
        Rlgl.EnableBackfaceCulling();
        Figures(t, CharacterPass.Outline);
        FxRenderer.Draw(fx, camera);
        Raylib.EndMode3D();
        Raylib.EndTextureMode();
        context.UnbindShadowMap();
        Rlgl.SetClipPlanes(0.01, 1000.0);
        context.PreparePost(rig.Post, new DepthRange(Near, Far, camera.FovY, (float)context.Width / context.Height));
    }

    /// <summary>
    /// The moves' own effects (plan 25), from the user to the shape's middle: each is started so that its impact, a third
    /// of a second into it, is the landing. Nothing here knows ahead what a move will come to: a hit's burst or a puff on
    /// bare ground is chosen at the landing tick, as the game would have to.
    /// </summary>
    void Effects(LiveTick t)
    {
        fx.Clear();
        int index = 0;
        foreach (var act in sim.Acts)
        {
            index++;
            float age = BattleAnimator.ImpactTime + (t.Tick - act.Land) / (float)LiveProtoSim.TicksPerSecond;
            if (t.Tick < act.Start || age < 0f || age >= BattleAnimator.EffectTime) continue;
            var (user, target) = act.Who == 1 ? (BattleSide.Player, BattleSide.Enemy) : (BattleSide.Enemy, BattleSide.Player);
            bool landed = t.Tick >= act.Land;
            int foe = 3 - act.Who;
            var places = new FxPlaces();
            for (int slot = 0; slot < 2; slot++)
            {
                places.Set(user, slot, V(act.From), heights[act.Who]);
                places.Set(target, slot, landed && act.HitFoe || act.Row.Shape == LiveShape.Round ? At(t, foe) : V(act.Spot), heights[foe]);
            }
            var cue = new EffectCue
            {
                Kind = CueKind.Move, Move = act.Row.Name, Type = act.Row.Move.Type, Category = act.Row.Move.Category, FromSide = user, ToSide = target,
                Blocked = landed && !act.HitFoe, Critical = landed && act.Critical, SuperEffective = landed && act.SuperEffective, Seed = index * 7919, Age = age
            };
            MoveFx.Play(cue, places, fx);
        }
    }

    // ------------------------------------------------------------------ who stands in it

    void Figures(LiveTick t, CharacterPass pass)
    {
        int i = t.Tick - 1;
        var feet = At(t, 0);
        float since = (t.Tick - t.Bodies[0].HitAt) / (float)LiveProtoSim.TicksPerSecond;
        if (since is >= 0f and < 0.35f) feet += new Vector3(MathF.Sin(since * 60f) * 0.05f * (1f - since / 0.35f), 0, 0);
        CharacterRenderer.Draw(context, trainer, trainerPoses[i], Matrix4x4.CreateRotationY(trainerYaws[i]) * Matrix4x4.CreateTranslation(feet), pass);
        for (int who = 1; who < 3; who++) Pokemon(t, who, pass);
    }

    void Pokemon(LiveTick t, int who, CharacterPass pass)
    {
        const float second = LiveProtoSim.TicksPerSecond;
        var b = t.Bodies[who];
        var model = models[who];
        float h = heights[who], scale = h / MathF.Max(0.05f, model.Height), time = t.Tick / second + who * 0.4f;
        var pose = new PokePose { Time = time, Blink = time % 3.3f < 0.12f ? 1f : 0f, Walk = b.Walked / (h * 100f) % 1f, Moving = b.Moving ? 1f : 0f };
        var feet = At(t, who);
        if (t.Acts[who] is { } act)
        {
            // Gathered through the wind-up, let go at the landing; a strike carries the body into it and back
            float swing = (t.Tick - act.Land) / second + BattleAnimator.AttackTime * 0.5f;
            if (swing is > 0f and < BattleAnimator.AttackTime)
            {
                pose.Attack = swing / BattleAnimator.AttackTime;
                pose.Kind = act.Row.Move.Category;
                if (act.Row.Shape == LiveShape.Strike)
                    feet += (V(act.Spot) - V(act.From)) * (Smooth(0.15f, 0.5f, pose.Attack) * (1f - Smooth(0.5f, 0.95f, pose.Attack)));
            }
            else if (t.Tick < act.Land) pose.Charge = Smooth(0f, 0.4f, (t.Tick - act.Start) / second);
        }
        float hurt = (t.Tick - b.HitAt) / second / BattleAnimator.HitTime;
        if (hurt is >= 0f and < 1f)
        {
            pose.Hurt = MathF.Max(0.01f, hurt);
            feet += new Vector3(MathF.Sin(hurt * 48f) * (1f - hurt) * h * 0.06f, 0, 0);
        }
        float dodge = (t.Tick - b.DodgeStart) / (float)LiveProtoSim.DodgeTicks;
        // The step aside is the sim's own ground covered: the body only leaps over it
        if (dodge is >= 0f and < 1f) feet.Y += MathF.Sin(dodge * MathF.PI) * h * 0.45f;
        if (t.Fainted == who) pose.Faint = Math.Clamp((t.Tick - t.FaintedAt) / second, 0f, 1f);
        if (b.HP < b.MaxHP / 5 && t.Fainted != who) pose.Tired = 1f;
        var root = Matrix4x4.CreateScale(scale) * Matrix4x4.CreateRotationY(YawOf(b)) * Matrix4x4.CreateTranslation(feet);
        if (pass == CharacterPass.Color && b.Poisoned) context.Shaders.SetFlash(Rgb(160, 70, 200), 0.18f + 0.14f * MathF.Sin(time * 5f));
        PokemonRenderer.Draw(context, model, pose, root, pass);
        if (pass == CharacterPass.Color) context.Shaders.SetFlash(default, 0f);
    }

    // ------------------------------------------------------------------ a wind-up's shape on the ground

    /// <summary>A point of a shape: how far from its beginning to its end (0..1), and round or across it (0..1).</summary>
    static Vector3 Point(LiveAct a, float out_, float across, float y)
    {
        var from = V(a.From);
        if (a.Row.Shape is LiveShape.Strike or LiveShape.Line)
        {
            var dir = new Vector3(a.Dir.X / 1000f, 0, a.Dir.Z / 1000f);
            var side = new Vector3(dir.Z, 0, -dir.X);
            float start = a.UserRadius / 100f, length = a.Row.Reach / 100f;
            return from + dir * (start + length * out_) + side * ((across - 0.5f) * 2f * a.Row.Half / 100f) + Vector3.UnitY * y;
        }
        var middle = a.Row.Shape == LiveShape.Circle ? V(a.Spot) : from;
        float turn = across * MathF.Tau, r = a.Row.Half / 100f * out_;
        return middle + new Vector3(MathF.Sin(turn) * r, y, MathF.Cos(turn) * r);
    }

    static void Corner(Vector3 p, Color c) { Rlgl.Color4ub(c.R, c.G, c.B, c.A); Rlgl.Vertex3f(p.X, p.Y, p.Z); }

    static void Four(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color ab, Color cd)
    {
        Rlgl.CheckRenderBatchLimit(4);
        Rlgl.Begin(DrawMode.Quads);
        Corner(a, ab); Corner(b, ab); Corner(c, cd); Corner(d, cd);
        Rlgl.End();
    }

    /// <summary>The part of a shape between two shares of its way out, its colour easing from one to the other.</summary>
    static void Fill(LiveAct a, float from, float to, Color near, Color far, float y)
    {
        bool straight = a.Row.Shape is LiveShape.Strike or LiveShape.Line;
        int across = straight ? 1 : 72, along = 6;
        for (int i = 0; i < along; i++)
        {
            float u0 = from + (to - from) * i / along, u1 = from + (to - from) * (i + 1) / along;
            Color c0 = PixelCanvas.Mix(near, far, i / (float)along), c1 = PixelCanvas.Mix(near, far, (i + 1) / (float)along);
            c0.A = (byte)(near.A + (far.A - near.A) * i / along);
            c1.A = (byte)(near.A + (far.A - near.A) * (i + 1) / along);
            for (int k = 0; k < across; k++)
            {
                float v0 = k / (float)across, v1 = (k + 1) / (float)across;
                Four(Point(a, u0, v0, y), Point(a, u0, v1, y), Point(a, u1, v1, y), Point(a, u1, v0, y), c0, c1);
            }
        }
    }

    /// <summary>The points round a shape's edge, a step apart in metres, and closed.</summary>
    static List<Vector3> Edge(LiveAct a, float step, float y)
    {
        var points = new List<Vector3>();
        void Along(Vector3 p, Vector3 q)
        {
            int n = Math.Max(1, (int)MathF.Round(Vector3.Distance(p, q) / step));
            for (int i = 0; i < n; i++) points.Add(Vector3.Lerp(p, q, i / (float)n));
        }
        if (a.Row.Shape is LiveShape.Strike or LiveShape.Line)
        {
            Along(Point(a, 0, 0, y), Point(a, 1, 0, y));
            Along(Point(a, 1, 0, y), Point(a, 1, 1, y));
            Along(Point(a, 1, 1, y), Point(a, 0, 1, y));
            Along(Point(a, 0, 1, y), Point(a, 0, 0, y));
        }
        else
        {
            int n = Math.Max(12, (int)MathF.Round(MathF.Tau * a.Row.Half / 100f / step));
            for (int i = 0; i < n; i++) points.Add(Point(a, 1, i / (float)n, y));
        }
        return points;
    }

    static void Stroke(Vector3 p, Vector3 q, float width, Color c)
    {
        var way = q - p;
        if (way.LengthSquared() < 1e-8f) return;
        way = Vector3.Normalize(way);
        var side = new Vector3(way.Z, 0, -way.X) * width / 2f;
        // Run on by half the width, so the corners close
        p -= way * width / 2f;
        q += way * width / 2f;
        Four(p - side, p + side, q + side, q - side, c, c);
    }

    static void Outline(LiveAct a, float width, Color c, float y)
    {
        var edge = Edge(a, 0.12f, y);
        for (int i = 0; i < edge.Count; i++) Stroke(edge[i], edge[(i + 1) % edge.Count], width, c);
    }

    void WindUp(LiveTick t, LiveAct act)
    {
        float done = Math.Clamp((t.Tick - act.Start) / (float)(act.Land - act.Start), 0f, 1f);
        // Gone a fifth of a second after the landing
        float left = t.Tick <= act.Land ? 1f : 1f - (t.Tick - act.Land) / 6f;
        if (left <= 0f) return;
        var col = MoveFx.ColorsOf(act.Row.Move.Type);
        Color A(Color c, float alpha) => c with { A = (byte)(255f * Math.Clamp(alpha * left, 0f, 1f)) };
        const float y = 0.03f;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Rlgl.SetTexture(0);
        switch (Look)
        {
            case WindUpLook.Band:
                Fill(act, 0f, 1f, A(col.Main, 0.55f), A(col.Main, 0.55f), y);
                Outline(act, 0.07f, A(col.Dark, 0.95f), y + 0.004f);
                break;
            case WindUpLook.Marks:
            {
                // A faint floor, and a mark every forty centimetres: dark until its turn, then bright on a dark rim
                Fill(act, 0f, 1f, A(col.Main, 0.14f), A(col.Main, 0.14f), y);
                var edge = Edge(act, 0.4f, y + 0.004f);
                for (int i = 0; i < edge.Count; i++)
                {
                    var p = edge[i];
                    var q = Vector3.Lerp(p, edge[(i + 1) % edge.Count], 0.58f);
                    bool lit = (i + 1f) / edge.Count <= done;
                    Stroke(p, q, 0.16f, A(col.Dark, lit ? 0.95f : 0.5f));
                    if (lit) Stroke(Vector3.Lerp(p, q, 0.08f) + Vector3.UnitY * 0.004f, Vector3.Lerp(p, q, 0.92f) + Vector3.UnitY * 0.004f, 0.095f, A(col.Light, 1f));
                }
                break;
            }
            default:
                Outline(act, 0.06f, A(col.Dark, 0.75f), y);
                Fill(act, 0f, MathF.Max(0.02f, done), A(col.Main, 0.3f), A(col.Main, 0.78f), y + 0.004f);
                // The front of it, bright, where it has come to
                float back = MathF.Max(0f, done - 0.05f);
                Fill(act, back, MathF.Max(0.02f, done), A(col.Light, 0.35f), A(col.Light, 0.98f), y + 0.008f);
                break;
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
    }

    // ------------------------------------------------------------------ the picture and its HUD

    /// <summary>The composite and the HUD into the game's virtual screen, with the alpha kept whole as the engine keeps it.</summary>
    public void Composite(RenderTexture2D virtualScreen, LiveTick t)
    {
        Raylib.BeginTextureMode(virtualScreen);
        Raylib.ClearBackground(Color.Black);
        Rlgl.ColorMask(true, true, true, false);
        Raylib.BeginMode2D(new Camera2D { Zoom = GameEngine.RenderScale });
        context.Composite(new Rectangle(0, 0, GameEngine.VirtualWidth, GameEngine.VirtualHeight));
        if (fx.Flash > 0.004f)
            Raylib.DrawRectangle(0, 0, GameEngine.VirtualWidth, GameEngine.VirtualHeight, fx.FlashColor with { A = (byte)(255 * fx.Flash) });
        if (Overview == null) Hud(t);
        if (Caption is { } caption)
        {
            float w = UiFonts.Measure(caption, 30, UiWeight.Black) + 56;
            UiShapes.Fill(new Rectangle((GameEngine.VirtualWidth - w) / 2f, 24, w, 54), 27, new Color(24, 30, 48, 215));
            UiFonts.DrawCentered(caption, (GameEngine.VirtualWidth - w) / 2f + 28, 51, 30, Color.White, UiWeight.Black);
        }
        Raylib.EndMode2D();
        Rlgl.ColorMask(true, true, true, true);
        Raylib.EndTextureMode();
    }

    static void Centred(string text, Vector2 c, float size, Color color) =>
        UiFonts.DrawCentered(text, c.X - UiFonts.Measure(text, size, UiWeight.Black) / 2f, c.Y, size, color, UiWeight.Black);

    void Hud(LiveTick t)
    {
        const int sw = GameEngine.VirtualWidth, sh = GameEngine.VirtualHeight;
        // The trainer hit: the picture's edge reddens and clears in most of a second
        float since = (t.Tick - t.Bodies[0].HitAt) / (float)LiveProtoSim.TicksPerSecond;
        if (since is >= 0f and < 0.8f)
        {
            float strength = 1f - Smooth(0.15f, 0.8f, since);
            var red = new Color(214, 30, 40, (int)(175 * strength));
            var none = red with { A = 0 };
            const int d = 150;
            Raylib.DrawRectangleGradientV(0, 0, sw, d, red, none);
            Raylib.DrawRectangleGradientV(0, sh - d, sw, d, none, red);
            Raylib.DrawRectangleGradientH(0, 0, d, sh, red, none);
            Raylib.DrawRectangleGradientH(sw - d, 0, d, sh, none, red);
        }

        // The foe's HP over its head
        var foe = t.Bodies[2];
        var head = Raylib.GetWorldToScreenEx(At(t, 2) + Vector3.UnitY * (heights[2] + 0.28f), camera, sw, sh);
        var tag = new Rectangle(Math.Clamp(head.X - 125, 20, sw - 270), Math.Clamp(head.Y - 66, 20, sh - 90), 250, 62);
        UiShapes.Shape(tag, 16, new Color(24, 30, 48, 205), new Color(24, 30, 48, 205), new Color(255, 255, 255, 70), 2);
        UiFonts.DrawCentered("Pikachu", tag.X + 16, tag.Y + 19, 23, Color.White, UiWeight.Black);
        string lv = $"Lv {LiveProtoSim.Level}";
        UiFonts.DrawCentered(lv, tag.X + tag.Width - 16 - UiFonts.Measure(lv, 20, UiWeight.Black), tag.Y + 19, 20, new Color(200, 210, 230, 255), UiWeight.Black);
        ModernUi.HpBar(tag.X + 14, tag.Y + 37, tag.Width - 28, 14, foe.HP / (float)foe.MaxHP);

        // The player's own, in the corner, with the trainer's three hits beside it
        var own = t.Bodies[1];
        var box = new Rectangle(48, sh - 176, 470, 128);
        ModernUi.Panel(box, 22);
        UiFonts.DrawCentered("Chikorita", box.X + 30, box.Y + 34, 32, ModernUi.Ink, UiWeight.Black);
        ModernUi.Level(box.X + box.Width - 30, box.Y + 34, LiveProtoSim.Level, 28);
        ModernUi.HpBar(box.X + 30, box.Y + 60, box.Width - 60, 20, own.HP / (float)own.MaxHP);
        string numbers = $"{own.HP} / {own.MaxHP}";
        UiFonts.DrawCentered(numbers, box.X + box.Width - 30 - UiFonts.Measure(numbers, 24, UiWeight.Black), box.Y + 103, 24, ModernUi.Ink, UiWeight.Black);
        bool stunned = t.Tick < t.StunUntil;
        UiFonts.DrawCentered(stunned ? "STUNNED" : "TRAINER HIT", box.X + 30, box.Y + 103, 20, stunned ? ModernUi.Red : ModernUi.Muted, UiWeight.Black);
        int taken = t.TrainerHits.Count(h => t.Tick - h <= LiveProtoSim.StunWindow);
        for (int i = 0; i < 3; i++)
        {
            var c = new Vector2(box.X + 184 + i * 28, box.Y + 103);
            if (i < taken || stunned) UiShapes.Circle(c, 9, ModernUi.Red);
            else UiShapes.Ring(c, 9, 3, ModernUi.Rule);
        }

        // The log's last lines, three at most, each fading (the beats that did nothing are left out)
        var lines = sim.Log.Where(l => l.Tick <= t.Tick && t.Tick - l.Tick < 105 && !(l.Line.StartsWith("beat") && !l.Line.Contains(':')) && !l.Line.StartsWith("--")).TakeLast(3).ToList();
        for (int i = 0; i < lines.Count; i++)
        {
            float fade = 1f - Smooth(75f, 105f, t.Tick - lines[i].Tick);
            string text = char.ToUpperInvariant(lines[i].Line[0]) + lines[i].Line[1..];
            float y = box.Y - 30 - (lines.Count - 1 - i) * 42;
            UiShapes.Fill(new Rectangle(48, y - 18, UiFonts.Measure(text, 22, UiWeight.Bold) + 32, 36), 12, new Color(24, 30, 48, (int)(175 * fade)));
            UiFonts.DrawCentered(text, 64, y, 22, new Color(255, 255, 255, (int)(255 * fade)), UiWeight.Bold);
        }

        // The four moves round a button, each with its cooldown as a ring that closes as it comes back
        var hub = new Vector2(sw - 268, sh - 262);
        Vector2[] offs = { new(0, 142), new(142, 0), new(-142, 0), new(0, -142) };
        for (int i = 0; i < 4; i++) MoveButton(t, i, hub + offs[i]);
        float dodge = Math.Clamp(1f - (t.DodgeReady - t.Tick) / (float)LiveProtoSim.DodgeCooldown, 0f, 1f);
        Dial(hub, 44, 8, dodge, new Color(120, 200, 240, 255));
        UiShapes.Circle(hub, 34, dodge >= 1f ? new Color(58, 92, 128, 240) : new Color(44, 50, 66, 235));
        Centred("DODGE", hub, 16, dodge >= 1f ? Color.White : new Color(170, 178, 196, 255));
    }

    /// <summary>A ring filled clockwise from the top by a share, over its dark track.</summary>
    static void Dial(Vector2 c, float r, float width, float share, Color color)
    {
        UiShapes.Ring(c, r, width, new Color(20, 26, 42, 215));
        float turn = Math.Clamp(share, 0f, 1f) * MathF.Tau, middle = r - width / 2f;
        Vector2 At(float angle) => c + new Vector2(MathF.Sin(angle), -MathF.Cos(angle)) * middle;
        const float step = MathF.Tau / 64f;
        for (float from = 0f; from < turn - 1e-4f; from += step) UiShapes.Line(At(from), At(MathF.Min(turn, from + step)), width - 2f, color);
    }

    void MoveButton(LiveTick t, int i, Vector2 c)
    {
        var row = sim.Rows[1][i];
        var colour = Palette.GetTypeColor(row.Move.Type.ToString());
        int left = t.Ready[i] - t.Tick;
        var act = t.Acts[1];
        bool told = act != null && act.Row.Name == row.Name && t.Tick <= act.Land;
        float share = told ? 0f : left <= 0 ? 1f : 1f - left / (float)row.Cooldown;
        bool ready = left <= 0;
        UiShapes.Shadow(new Rectangle(c.X - 66, c.Y - 66, 132, 132), 66, 14, new Vector2(0, 5), ModernUi.ShadowColor);
        Dial(c, 72, 12, share, ready ? Color.White : colour);
        UiShapes.Circle(c, 58, ready || told ? colour : PixelCanvas.Mix(colour, new Color(40, 46, 62, 255), 0.66f));
        // The move being told wears a gold ring in the place of its own
        if (told) UiShapes.Ring(c, 72, 12, new Color(255, 208, 72, 255));
        var words = row.Name.Split(' ');
        var ink = ready || told ? Color.White : new Color(188, 196, 214, 255);
        if (!ready && !told)
        {
            Centred($"{MathF.Ceiling(left / 3f) / 10f:0.0}", c + new Vector2(0, -10), 34, Color.White);
            Centred(row.Name, c + new Vector2(0, 24), words.Length > 1 ? 14 : 18, ink);
        }
        else for (int w = 0; w < words.Length; w++) Centred(words[w], c + new Vector2(0, (w - (words.Length - 1) / 2f) * 26), 23, ink);
    }

    public void Unload() => stage.Unload();
}
