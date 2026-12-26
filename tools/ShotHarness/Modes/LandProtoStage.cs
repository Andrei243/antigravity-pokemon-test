using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;

/// <summary>How plan 50 · IP0's prototype has the Pokémon sized (decision 2).</summary>
enum LandSizes
{
    /// <summary>Its true height held between 0.6 m and 5 m (the plan's recommendation).</summary>
    Field,
    /// <summary>Its true height, whatever it is.</summary>
    True,
    /// <summary>All brought near one size, as on the stage.</summary>
    One
}

/// <summary>
/// Plan 50 · IP0: the ground of one battle on the land. A battle keeps a space of its own (metres; the foe toward −Z and
/// the player's Pokémon toward +Z, which is the side the stage's camera stands on and the recipes are written for), and
/// this carries it onto the land: turned to the battle's line, set at its middle, every point near the ground lifted by
/// the land under it and every point higher up by the straight line between the two, so a beam stays straight over a
/// hump while a ring lies on it.
/// </summary>
sealed class LandGround
{
    readonly OpenGround ground;
    readonly Dictionary<(int, int), float> heights = new();
    readonly double top, bottom;

    public readonly Vector3 Own, Foe, Middle;
    public readonly float Yaw, Length;
    readonly Matrix4x4 turn;

    public LandGround(OpenGround ground, Vector2 own, Vector2 foe, float near)
    {
        this.ground = ground;
        top = near + 14;
        bottom = near - 14;
        Own = Stand(own.X, own.Y);
        Foe = Stand(foe.X, foe.Y);
        Middle = (Own + Foe) * 0.5f;
        var line = new Vector2(Own.X - Foe.X, Own.Z - Foe.Z);
        Length = line.Length();
        Yaw = MathF.Atan2(line.X, line.Y);
        turn = Matrix4x4.CreateRotationY(Yaw);
    }

    float Node(int i, int k)
    {
        if (heights.TryGetValue((i, k), out float y)) return y;
        double x = i * 0.25, z = k * 0.25;
        y = ground.Footing(x, z, top, bottom, boxes: false) is { } f ? (float)f.Y : (float)(top + bottom) / 2f;
        if (ground.WaterAt(x, z) is { } w && w > y) y = (float)w;
        return heights[(i, k)] = y;
    }

    /// <summary>The surface over a column, the water's where water covers the land (a quarter metre's grid, smoothed).</summary>
    public float Height(float x, float z)
    {
        float gx = x * 4f, gz = z * 4f;
        int i = (int)MathF.Floor(gx), k = (int)MathF.Floor(gz);
        float u = gx - i, v = gz - k;
        float a = Node(i, k) + (Node(i + 1, k) - Node(i, k)) * u, b = Node(i, k + 1) + (Node(i + 1, k + 1) - Node(i, k + 1)) * u;
        return a + (b - a) * v;
    }

    public Vector3 Stand(float x, float z) => new(x, Height(x, z), z);

    public Vector3 NormalAt(float x, float z) =>
        Vector3.Normalize(new Vector3(Height(x - 0.4f, z) - Height(x + 0.4f, z), 0.8f, Height(x, z - 0.4f) - Height(x, z + 0.4f)));

    /// <summary>How deep the water stands over the land there, metres (nought on land).</summary>
    public float Depth(float x, float z)
    {
        if (ground.WaterAt(x, z) is not { } w) return 0f;
        double bed = ground.Footing(x, z, top, bottom, boxes: false)?.Y ?? w;
        return (float)Math.Max(0, w - bed);
    }

    public Vector3 Way(Vector3 local) => Vector3.Transform(local, turn);

    /// <summary>A point of the battle's space on the land.</summary>
    public Vector3 World(Vector3 p)
    {
        var flat = Way(new Vector3(p.X, 0f, p.Z));
        float x = Middle.X + flat.X, z = Middle.Z + flat.Z;
        float line = Line(p.Z), land = Height(x, z);
        float hug = 1f - Smooth(0.2f, 1.4f, p.Y);
        return new Vector3(x, line + (land - line) * hug + p.Y, z);
    }

    /// <summary>A place of the world in the battle's space, its height over the land under it.</summary>
    public Vector3 Local(Vector3 w)
    {
        var flat = Vector3.Transform(new Vector3(w.X - Middle.X, 0f, w.Z - Middle.Z), Matrix4x4.CreateRotationY(-Yaw));
        return new Vector3(flat.X, w.Y - Height(w.X, w.Z), flat.Z);
    }

    float Line(float z) => Foe.Y + (Own.Y - Foe.Y) * Math.Clamp(z / Length + 0.5f, 0f, 1f);

    public static float Smooth(float a, float b, float x)
    {
        float t = Math.Clamp((x - a) / (b - a), 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    /// <summary>A shot let down onto the land: its eye never nearer the ground than half a metre, nor behind a hill or a house seen from its target.</summary>
    public (Vector3 Eye, Vector3 Target) LetDown(Vector3 eye, Vector3 target)
    {
        eye.Y = MathF.Max(eye.Y, Height(eye.X, eye.Z) + 0.5f);
        var way = eye - target;
        float far = way.Length();
        way /= far;
        if (ground.Raycast(new OpenVec(target.X, target.Y, target.Z), new OpenVec(way.X, way.Y, way.Z), far) is { } hit && hit > 0.2)
        {
            eye = target + way * MathF.Max(0.8f, (float)hit - 0.3f);
            eye.Y = MathF.Max(eye.Y, Height(eye.X, eye.Z) + 0.35f);
        }
        return (eye, target);
    }
}

/// <summary>One Pokémon of the prototype as a frame has it: where its feet are, how it is turned and posed.</summary>
sealed class LandBody
{
    public readonly string Look;
    public readonly PokeModel Model;
    public readonly float Metres;
    public Vector3 Home;
    public float HomeYaw;

    // This frame's
    public Vector3 Feet;
    public float Yaw, Pitch, Spin, Squash, Grow = 1f, Flash, Walk, Moving, Attack, Hurt, Faint, Entry, Charge, Cheer, Dodge;
    public MoveCategory Kind;
    public bool Hidden, Airborne;

    public LandBody(string look, LandSizes sizes)
    {
        Look = look;
        Model = PokemonModels.Get(look);
        float metres = (PokemonDatabase.Get(look.Split('+')[0]) ?? PokemonDatabase.SpeciesOfForm(look))!.Height;
        Metres = sizes switch
        {
            LandSizes.Field => Math.Clamp(metres, 0.6f, 5f),
            LandSizes.True => MathF.Max(0.05f, metres),
            _ => 1.7f + 0.25f * MathF.Log2(Math.Clamp(metres, 0.3f, 8f))
        };
    }

    public float Scale => Metres / MathF.Max(0.05f, Model.Height);

    /// <summary>How far its body reaches along the ground from its middle, metres.</summary>
    public float Reach => MathF.Min(Model.Reach * Scale, Metres * 1.6f);
    public float HalfWidth => PokemonSprites.Framing(Model, SpriteView.Front, PokemonSprites.Size).HalfWidth * Scale;

    public void Rest()
    {
        Feet = Home;
        Yaw = HomeYaw;
        Pitch = Spin = Squash = Flash = Walk = Moving = Attack = Hurt = Faint = Entry = Charge = Cheer = Dodge = 0f;
        Grow = 1f;
        Hidden = Airborne = false;
        Kind = MoveCategory.Physical;
    }

    public Matrix4x4 Root(LandGround land)
    {
        // Four feet lie along the slope they stand on, two feet a little, what flies not at all
        float lean = Airborne || Model.Hovers ? 0f : Model.Plan switch { BodyPlan.Quadruped or BodyPlan.Serpent => 0.85f, BodyPlan.Fish => 0.6f, _ => 0.2f };
        float slope = 0f;
        if (lean > 0f)
        {
            var ahead = new Vector3(MathF.Sin(Yaw), 0f, MathF.Cos(Yaw)) * MathF.Max(0.3f, Reach * 0.7f);
            slope = MathF.Atan2(land.Height(Feet.X + ahead.X, Feet.Z + ahead.Z) - land.Height(Feet.X - ahead.X, Feet.Z - ahead.Z), ahead.Length() * 2f);
        }
        float s = Scale * MathF.Max(0.001f, Grow), tall = 1f - Squash, wide = 1f + Squash * 0.5f;
        var middle = Vector3.UnitY * Metres * 0.45f * Grow;
        return Matrix4x4.CreateScale(s * wide, s * tall, s * wide)
            * Matrix4x4.CreateTranslation(-middle) * Matrix4x4.CreateRotationX(Pitch) * Matrix4x4.CreateTranslation(middle)
            * Matrix4x4.CreateRotationX(-slope * lean) * Matrix4x4.CreateRotationY(Yaw + Spin) * Matrix4x4.CreateTranslation(Feet);
    }

    public PokePose Pose(float time) => new()
    {
        Time = time, Blink = time % 3.3f < 0.12f ? 1f : 0f, Attack = Attack, Kind = Kind, Hurt = Hurt, Faint = Faint, Entry = Entry,
        Walk = Walk % 1f, Moving = Moving, Charge = Charge, Cheer = Cheer, Dodge = Dodge
    };
}

/// <summary>A mark the prototype leaves on the land: a quad of the effects' atlas laid over the ground and bent to it.</summary>
readonly record struct LandMark(FxShape Shape, Vector3 At, float Size, float Turn, Color Colour, bool Added = false);

/// <summary>Something solid lying about: a stone, a coin, a clod.</summary>
readonly record struct LandThing(int Kind, Vector3 At, float Size, float Turn, float Tumble);

/// <summary>
/// Plan 50 · IP0's picture: the open renderer's guest. The land, its light, its shadows and its water are the game's
/// own; the two Pokémon, the ball, what a move leaves on the ground and the moves' own recipes (carried by
/// <see cref="LandGround"/>) are drawn into its passes. Nothing here is in the game.
/// </summary>
sealed class LandScene : IOpenGuest
{
    public readonly LandGround Land;
    public readonly List<LandBody> Bodies = new();
    public readonly LandBody Mine, Foe;
    public float Time;

    /// <summary>The recipes' list, filled in the battle's own space and then carried over; and what is drawn straight in the world.</summary>
    public readonly FxList Fx = new(), WorldFx = new();
    readonly FxList carried = new();
    public readonly List<LandMark> Marks = new(), Kept = new();
    public readonly List<LandThing> Things = new(), KeptThings = new();
    public (Vector3 At, float Size, float Open, float Tumble)? Ball;
    public LandWave Wave;
    public StageLight Dark = StageLight.None;
    public int Quads;

    static Mesh[] solids;
    static Material solid, solidDepth;

    public LandScene(LandGround land, LandBody mine, LandBody foe)
    {
        Land = land;
        Mine = mine;
        Foe = foe;
        Bodies.Add(mine);
        Bodies.Add(foe);
        mine.Home = land.Own;
        foe.Home = land.Foe;
        mine.HomeYaw = MathF.Atan2(foe.Home.X - mine.Home.X, foe.Home.Z - mine.Home.Z);
        foe.HomeYaw = MathF.Atan2(mine.Home.X - foe.Home.X, mine.Home.Z - foe.Home.Z);
        mine.Rest();
        foe.Rest();
    }

    public LandBody Of(BattleSide side) => side == BattleSide.Player ? Mine : Foe;

    /// <summary>A frame begun: everybody at rest, nothing in the air.</summary>
    public void Begin(float time)
    {
        Time = time;
        Mine.Rest();
        Foe.Rest();
        if (Bodies.Count > 2) Bodies.RemoveRange(2, Bodies.Count - 2);
        Fx.Clear();
        WorldFx.Clear();
        Marks.Clear();
        Things.Clear();
        Ball = null;
        Wave = null;
        Dark = StageLight.None;
    }

    /// <summary>Where the two stand and how big they are, as the recipes ask it.</summary>
    public FxPlaces Places()
    {
        var places = new FxPlaces();
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var b = Of(side);
            for (int slot = 0; slot < BattleAnimator.MostSlots; slot++) places.Set(side, slot, Land.Local(b.Feet), b.Metres, b.HalfWidth);
        }
        return places;
    }

    // ------------------------------------------------------------------ the guest

    public LightRig Light(LightRig rig)
    {
        if (!Dark.Any) return rig;
        var light = rig.Light;
        float keep = 1f - Dark.Amount;
        Vector3 Wash(Vector3 c) => Vector3.Lerp(c, new Vector3((c.X + c.Y + c.Z) / 3f), Dark.Grey) * keep;
        return rig with
        {
            Light = new SceneLighting(light.SunDirection, Wash(light.SunColor), Wash(light.SkyAmbient) + Dark.Color * Dark.Amount * 0.55f, Wash(light.GroundAmbient) + Dark.Color * Dark.Amount * 0.4f),
            FogColor = Dark.Apply(rig.FogColor),
            Sky = Dark.Apply(rig.Sky)
        };
    }

    public void Draw(RenderContext context, CharacterPass pass)
    {
        foreach (var b in Bodies)
        {
            if (b.Hidden || b.Grow <= 0.01f) continue;
            if (pass == CharacterPass.Color && b.Flash > 0f) context.Shaders.SetFlash(Color.White, Accessibility.Flash(Math.Clamp(b.Flash, 0f, 1f) * 0.85f));
            PokemonRenderer.Draw(context, b.Model, b.Pose(Time + (b == Mine ? 0.37f : 0f)), b.Root(Land), pass);
            if (pass == CharacterPass.Color) context.Shaders.SetFlash(default, 0f);
        }
        if (Ball is { } ball)
            BattleBall.Draw(context, BattleBall.Get(BattleBall.DefaultBall), BattleBall.Place(ball.At, ball.Size, Mine.HomeYaw + MathF.PI, ball.Tumble), ball.Open, pass);
        if (pass == CharacterPass.Outline || Things.Count + KeptThings.Count == 0) return;
        EnsureSolids(context);
        foreach (var t in KeptThings.Concat(Things))
        {
            var root = Matrix4x4.CreateScale(t.Size) * Matrix4x4.CreateRotationX(t.Tumble) * Matrix4x4.CreateRotationY(t.Turn) * Matrix4x4.CreateTranslation(t.At);
            Raylib.DrawMesh(solids[t.Kind], pass == CharacterPass.Depth ? solidDepth : solid, Matrix4x4.Transpose(root));
        }
    }

    static void EnsureSolids(RenderContext context)
    {
        if (solids != null) return;
        // Three stones, a coin and a clod, each a metre across
        Mesh Stone(int seed, Color c)
        {
            var b = new MeshBuilder();
            const int n = 7, m = 4;
            Vector3 P(int i, int j)
            {
                float a = (i % n) * MathF.Tau / n, e = (j / (float)m - 0.5f) * MathF.PI;
                float r = 0.5f * (0.78f + 0.3f * GroundBaker.Rand01(i % n + seed * 13, j is 0 or m ? 99 : j, 77));
                return new Vector3(MathF.Cos(a) * MathF.Cos(e) * r, MathF.Sin(e) * r * 0.8f, MathF.Sin(a) * MathF.Cos(e) * r);
            }
            for (int j = 0; j < m; j++)
                for (int i = 0; i < n; i++)
                {
                    Vector3 p = P(i, j), q = P(i + 1, j), s = P(i + 1, j + 1), t = P(i, j + 1);
                    var shade = MeshBuilder.Scale(c, 0.86f + 0.24f * GroundBaker.Rand01(i, j + seed * 7, 31));
                    b.Tri(p, q, s, default, default, default, shade, p + q + s);
                    b.Tri(p, s, t, default, default, default, shade, p + s + t);
                }
            return b.Upload("harness");
        }
        var coin = new MeshBuilder();
        coin.Cylinder(new Vector3(0, -0.06f, 0), 0.5f, 0.5f, 0.12f, 14, new Color(236, 178, 44, 255), capColor: new Color(255, 216, 92, 255));
        solids = new[] { Stone(1, new Color(146, 134, 118, 255)), Stone(2, new Color(126, 116, 104, 255)), Stone(3, new Color(160, 146, 124, 255)), coin.Upload("harness"), Stone(4, new Color(112, 78, 48, 255)) };
        solid = RenderContext.MaterialFor(context.Shaders.World, SceneTextures.White);
        solidDepth = RenderContext.MaterialFor(context.Shaders.Depth, SceneTextures.White);
    }

    public void Effects(RenderContext context, Camera3D camera)
    {
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Rlgl.DisableBackfaceCulling();
        foreach (var mark in Kept.Concat(Marks)) Drape(mark);
        // The recipes' flat quads that lie at the ground are bent to it too; everything else is carried as it is
        carried.Clear();
        foreach (var q in Fx.Quads)
        {
            var at = Land.World(q.Center);
            if (q.Normal.Y > 0.85f && q.Center.Y < 0.5f)
            {
                Drape(new LandMark(q.Shape, at, q.Size, q.Rotation + Land.Yaw, q.Color, q.Blend == FxBlend.Add), q.Center.Y);
                continue;
            }
            var moved = q;
            moved.Center = at;
            if (q.Along != Vector3.Zero) moved.Along = Land.Way(q.Along);
            if (q.Normal != Vector3.Zero) moved.Normal = Land.Way(q.Normal);
            carried.Quads.Add(moved);
        }
        Rlgl.SetTexture(0);
        Rlgl.DrawRenderBatchActive();
        Rlgl.SetBlendMode(BlendMode.Alpha);
        Rlgl.EnableDepthMask();
        Rlgl.EnableBackfaceCulling();
        Wave?.Draw(Land, camera);
        foreach (var r in Fx.Ribbons)
            carried.Ribbons.Add(new FxRibbon { Points = r.Points.Select(Land.World).ToArray(), Width = r.Width, Color = r.Color, Blend = r.Blend, Shape = r.Shape, Depth = r.Depth });
        carried.Quads.AddRange(WorldFx.Quads);
        carried.Ribbons.AddRange(WorldFx.Ribbons);
        Quads = Fx.Count + WorldFx.Count + Marks.Count;
        FxRenderer.Draw(carried, camera);
    }

    /// <summary>A quad of the atlas laid over the land, cut small enough to follow it.</summary>
    void Drape(LandMark mark, float over = 0f)
    {
        if (mark.Colour.A == 0 || mark.Size <= 0f) return;
        int n = Math.Clamp((int)MathF.Ceiling(mark.Size * 2f / 0.35f), 1, 14);
        var (min, max) = FxTextures.UV(mark.Shape);
        float c = MathF.Cos(mark.Turn), s = MathF.Sin(mark.Turn);
        Vector3 At(int i, int k)
        {
            float u = (i / (float)n * 2f - 1f) * mark.Size, v = (k / (float)n * 2f - 1f) * mark.Size;
            float x = mark.At.X + u * c + v * s, z = mark.At.Z - u * s + v * c;
            return new Vector3(x, Land.Height(x, z) + 0.045f + over, z);
        }
        Rlgl.SetBlendMode(mark.Added ? BlendMode.Additive : BlendMode.Alpha);
        for (int k = 0; k < n; k++)
            for (int i = 0; i < n; i++)
            {
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.SetTexture(FxTextures.Atlas.Id);
                Rlgl.Begin(DrawMode.Quads);
                Rlgl.Color4ub(mark.Colour.R, mark.Colour.G, mark.Colour.B, mark.Colour.A);
                void Corner(int a, int b)
                {
                    var p = At(a, b);
                    Rlgl.TexCoord2f(min.X + (max.X - min.X) * a / n, min.Y + (max.Y - min.Y) * b / n);
                    Rlgl.Vertex3f(p.X, p.Y, p.Z);
                }
                Corner(i, k + 1);
                Corner(i + 1, k + 1);
                Corner(i + 1, k);
                Corner(i, k);
                Rlgl.End();
            }
    }

    // ------------------------------------------------------------------ what the land does back

    /// <summary>Dust, sand or spray thrown up from a spot at a moment, a pure function of how long ago.</summary>
    public void Puff(Vector3 at, float age, int seed, float size, int count = 9, Color? colour = null, FxShape shape = FxShape.Smoke, float rise = 0.9f, Vector3 away = default)
    {
        const float life = 0.8f;
        if (age < 0f || age > life) return;
        var c = colour ?? new Color(196, 176, 138, 255);
        for (int i = 0; i < count; i++)
        {
            float a = Graphics(seed, i, 1) * MathF.Tau, k = age / (life * (0.6f + 0.4f * Graphics(seed, i, 2)));
            if (k >= 1f) continue;
            float outward = PokemonPlatinumEngine.Graphics.Fx.EaseOut(k) * size * (0.7f + 0.8f * Graphics(seed, i, 3));
            var p = at + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * outward + away * outward;
            bool drops = shape == FxShape.Drop;
            p.Y = Land.Height(p.X, p.Z) + size * 0.12f + (at.Y - Land.Height(at.X, at.Z)) * (1f - k)
                + (drops ? size * rise * 2.2f * (0.5f + Graphics(seed, i, 4)) * 4f * k * (1f - k) * 0.6f : size * rise * k * (0.3f + 0.6f * Graphics(seed, i, 4)));
            WorldFx.Sprite(drops ? FxShape.Dot : shape, p, size * (drops ? 0.055f : 0.24f + 0.34f * k) * (0.7f + 0.6f * Graphics(seed, i, 5)), PokemonPlatinumEngine.Graphics.Fx.Fade(c, (drops ? 0.95f : 0.62f) * (1f - k)), FxBlend.Alpha, drops ? 0f : a, depth: true);
        }
    }

    static float Graphics(int seed, int i, int salt) => PokemonPlatinumEngine.Graphics.Fx.Rand(seed, i, salt);

    /// <summary>Blades of grass or drops torn up and falling again.</summary>
    public void Blades(Vector3 at, float age, int seed, float size, int count = 10, Color? colour = null)
    {
        const float life = 0.9f;
        if (age < 0f || age > life) return;
        for (int i = 0; i < count; i++)
        {
            float a = Graphics(seed, i, 6) * MathF.Tau, far = size * (0.4f + 1.1f * Graphics(seed, i, 7));
            var p = at + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * far * age / life;
            float up = size * (1.6f + 1.4f * Graphics(seed, i, 8)) * age - 3.4f * size * age * age;
            p.Y = MathF.Max(Land.Height(p.X, p.Z) + 0.03f, at.Y + up);
            WorldFx.Sprite(FxShape.Leaf, p, 0.07f + 0.04f * Graphics(seed, i, 9), PokemonPlatinumEngine.Graphics.Fx.Fade(colour ?? new Color(104, 156, 62, 255), MathF.Min(1f, (life - age) * 4f)), FxBlend.Alpha, a + age * 9f, depth: true);
        }
    }
}

/// <summary>A wall of water that comes over the land itself: a sheet as wide as the meadow, each foot of it on the ground it passes.</summary>
sealed class LandWave
{
    /// <summary>Where its front is along the battle's line (the battle's own +Z behind the player's Pokémon), how high it stands and how much of it is left.</summary>
    public float Front, High, Share;
    public const float HalfWide = 11f;

    public void Draw(LandGround land, Camera3D camera)
    {
        if (High <= 0.05f || Share <= 0f) return;
        const int across = 44, along = 12;
        // From the crest's curl down its back: how far behind the front, how high
        (float Back, float Up)[] line =
        {
            (0.55f, 0f), (0.35f, 0.22f), (0.22f, 0.48f), (0.12f, 0.72f), (-0.1f, 0.92f), (0.02f, 1.02f), (0.35f, 1.0f), (0.9f, 0.86f), (1.7f, 0.62f), (2.8f, 0.36f), (4.2f, 0.15f), (6.2f, 0.03f), (7f, 0f)
        };
        Vector3 P(int i, int j)
        {
            float u = i / (float)across * 2f - 1f, x = u * HalfWide;
            float lag = 1.4f * u * u + 0.25f * MathF.Sin(x * 0.9f + Front * 0.6f);
            float high = High * (1f - 0.75f * u * u * u * u) * (1f + 0.08f * MathF.Sin(x * 1.7f + Front * 1.3f));
            return land.World(new Vector3(x, 0.02f, Front + lag + line[j].Back * High)) + Vector3.UnitY * line[j].Up * high;
        }
        Color Tone(int i, int j, Vector3 p)
        {
            float foam = j is >= 4 and <= 6 ? 0.85f : j == 3 || j == 7 ? 0.35f : j >= 11 ? 0.5f : 0f;
            foam = Math.Clamp(foam + 0.22f * MathF.Sin(i * 2.3f + j * 1.7f + Front * 3f), 0f, 1f);
            var deep = new Vector3(28, 104, 176) + new Vector3(60, 90, 60) * line[j].Up;
            var c = Vector3.Lerp(deep, new Vector3(240, 250, 255), foam);
            float edge = MathF.Min(1f, MathF.Min(i, across - i) / 5f);
            return new Color((int)Math.Min(255, c.X), (int)Math.Min(255, c.Y), (int)Math.Min(255, c.Z), (int)(235 * Share * edge * (j >= 10 ? 0.6f : 1f)));
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableBackfaceCulling();
        Rlgl.SetBlendMode(BlendMode.Alpha);
        Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
        for (int j = along - 1; j >= 0; j--)
            for (int i = 0; i < across; i++)
            {
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
                Rlgl.Begin(DrawMode.Quads);
                void Corner(int a, int b)
                {
                    var p = P(a, b);
                    var c = Tone(a, b, p);
                    Rlgl.Color4ub(c.R, c.G, c.B, c.A);
                    Rlgl.Vertex3f(p.X, p.Y, p.Z);
                }
                Corner(i, j);
                Corner(i + 1, j);
                Corner(i + 1, j + 1);
                Corner(i, j + 1);
                Rlgl.End();
            }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableBackfaceCulling();
    }
}
