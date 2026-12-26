using FxKit = PokemonPlatinumEngine.Graphics.Fx;

/// <summary>The seven ways of moving of plan 50's table, and the five signature moves the prototype stages by hand.</summary>
enum LandWay { Run, Leap, Burrow, Shoot, Throw, Call, Self, Quake, Outrage, Bouquet, ThreeFists, Darts, Coins, Stage }

/// <summary>
/// One move played on the land (plan 50 · IP0): where both bodies are, how they are posed and what the ground does at a
/// moment, a pure function of the time since it began. Its blow lands at <see cref="Lead"/> seconds, which is the
/// recipe's own 0.35 s of its cue's age: whatever comes before is the way there, which the battle's own clock has no
/// room for, so the battle waits that long before its line's effect begins.
/// </summary>
sealed class LandAct
{
    public readonly string Move;
    public readonly LandWay Way;
    public readonly BattleSide User;
    public readonly int Seed;
    readonly LandScene scene;
    readonly LandBody me, foe;
    readonly LandGround land;
    readonly Vector3 dir, side;
    readonly float far, contact, run, gather;

    /// <summary>When the blow lands, and when everybody is back in their place, seconds from the act's beginning.</summary>
    public readonly float Lead, End;

    /// <summary>The recipe's age at a moment of the act (negative while the body is still on its way).</summary>
    public float CueAge(float t) => t - Lead + BattleAnimator.ImpactTime;

    /// <summary>The moves the prototype has a way for; any other goes by its category and whether it touches.</summary>
    public static readonly Dictionary<string, LandWay> Ways = new()
    {
        ["Tackle"] = LandWay.Run, ["Body Slam"] = LandWay.Leap, ["Dig"] = LandWay.Burrow, ["Flamethrower"] = LandWay.Shoot, ["Rock Slide"] = LandWay.Throw,
        ["Surf"] = LandWay.Call, ["Swords Dance"] = LandWay.Self, ["Earthquake"] = LandWay.Quake, ["Outrage"] = LandWay.Outrage, ["Flower Trick"] = LandWay.Bouquet,
        ["Surging Strikes"] = LandWay.ThreeFists, ["Dragon Darts"] = LandWay.Darts, ["Make It Rain"] = LandWay.Coins, ["Magical Leaf"] = LandWay.Shoot
    };

    public LandAct(LandScene scene, string move, BattleSide user, int seed, LandWay? way = null)
    {
        this.scene = scene;
        Move = move;
        User = user;
        Seed = seed;
        Way = way ?? (Ways.TryGetValue(move, out var w) ? w : MoveDatabase.Get(move)!.Category switch { MoveCategory.Physical => LandWay.Run, MoveCategory.Special => LandWay.Shoot, _ => LandWay.Self });
        me = scene.Of(user);
        foe = scene.Of(user == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player);
        land = scene.Land;
        var line = foe.Home - me.Home;
        line.Y = 0f;
        far = line.Length();
        dir = line / far;
        side = new Vector3(-dir.Z, 0f, dir.X);
        contact = MathF.Max(1f, far - foe.HalfWidth * 0.75f - me.Reach * 0.75f);
        // A small one scurries, a large one covers the ground in a few strides
        run = Math.Clamp(contact / (4f + 4.2f * MathF.Sqrt(me.Metres)), 0.6f, 1.15f);
        gather = 0.24f;
        (Lead, End) = Way switch
        {
            LandWay.Run => (gather + run, gather + run + 1.25f),
            LandWay.Leap => (0.32f + 0.85f, 0.32f + 0.85f + 1.35f),
            LandWay.Burrow => (0.5f + 0.75f, 0.5f + 0.75f + 1.5f),
            LandWay.Shoot => (0.6f, 1.75f),
            LandWay.Throw => (1.0f, 2.3f),
            LandWay.Call => (1.35f, 2.9f),
            LandWay.Quake => (0.62f, 1.95f),
            LandWay.Self => (0.5f, 1.6f),
            LandWay.Outrage => (gather + run, gather + run + 1.9f),
            LandWay.Bouquet => (0.85f, 2.0f),
            LandWay.ThreeFists => (gather + run + 0.55f, gather + run + 0.55f + 1.35f),
            LandWay.Darts => (1.0f, 2.1f),
            LandWay.Coins => (0.75f, 2.2f),
            _ => (BattleAnimator.ImpactTime, BattleAnimator.EffectTime)
        };
    }

    static float Smooth(float a, float b, float x) => LandGround.Smooth(a, b, x);
    static float Bump(float x, float a, float peak, float b) => x <= a || x >= b ? 0f : x < peak ? Smooth(a, peak, x) : 1f - Smooth(peak, b, x);
    float Rand(int i, int salt) => FxKit.Rand(Seed, i, salt);

    /// <summary>The land so many metres along the way to the foe and so many aside.</summary>
    Vector3 At(float along, float aside = 0f)
    {
        var p = me.Home + dir * along + side * aside;
        return land.Stand(p.X, p.Z);
    }

    bool Wet(Vector3 p) => land.Depth(p.X, p.Z) > 0.05f;

    /// <summary>A foot coming down hard: dust on land, spray on water.</summary>
    void Thud(Vector3 at, float age, int salt, float size)
    {
        if (Wet(at))
        {
            scene.Puff(at, age, Seed + salt, size, 16, new Color(206, 236, 255, 255), FxShape.Drop, 1.6f);
            if (age is > 0f and < 1.2f) scene.Marks.Add(new LandMark(FxShape.Ring, at, size * (0.4f + 1.5f * age), 0f, new Color(236, 250, 255, (int)(190 * (1f - age / 1.2f)))));
        }
        else
        {
            scene.Puff(at, age, Seed + salt, size);
            scene.Blades(at, age, Seed + salt, size * 1.1f);
        }
    }

    /// <summary>A gait by how far the feet have come.</summary>
    void Gait(LandBody b, float walked)
    {
        b.Moving = 1f;
        b.Walk = walked / MathF.Max(0.6f, b.Metres * 1.5f);
    }

    /// <summary>Back from where the blow left it to its own place: a spring away, then two hops, facing the foe all the way.</summary>
    void SpringBack(float from, float aside, float t, float seconds = 0.95f)
    {
        float k = Math.Clamp(t / seconds, 0f, 1f);
        // Three hops, the first the longest
        (float A, float B, float S0, float S1)[] hops = { (0f, 0.45f, 0f, 0.5f), (0.45f, 0.75f, 0.5f, 0.8f), (0.75f, 1f, 0.8f, 1f) };
        foreach (var (a, b, s0, s1) in hops)
        {
            if (k < a || k > b) continue;
            float u = (k - a) / (b - a), s = s0 + (s1 - s0) * u;
            me.Feet = At(from * (1f - s), aside * (1f - s));
            float hop = 4f * u * (1f - u);
            me.Feet.Y += hop * (0.25f + 0.3f * me.Metres) * (s1 - s0) * 2f;
            me.Airborne = hop > 0.05f;
            me.Pitch = -0.18f * hop;
        }
        for (int i = 0; i < 3; i++) scene.Puff(At(from * (1f - hops[i].S1), aside * (1f - hops[i].S1)), t - hops[i].B * seconds, Seed + 40 + i, 0.35f * MathF.Sqrt(me.Metres), 6);
    }

    /// <summary>The foe struck: thrown back along the blow, sliding, and catching itself.</summary>
    void Struck(float since, float metres, float up = 0f, float across = 0f, float turn = 0f)
    {
        if (since < 0f) return;
        float k = since / 0.95f;
        if (k >= 1f) return;
        float push = k < 0.16f ? Smooth(0f, 0.16f, k) : 1f - Smooth(0.42f, 1f, k);
        var p = foe.Home + dir * metres * push + side * across * push;
        foe.Feet = land.Stand(p.X, p.Z);
        if (up > 0f)
        {
            float u = Math.Clamp(since / 0.55f, 0f, 1f);
            foe.Feet.Y += up * 4f * u * (1f - u);
            foe.Airborne = u is > 0f and < 1f;
            foe.Pitch = -0.7f * MathF.Sin(u * MathF.PI);
        }
        else foe.Pitch = -0.22f * push;
        foe.Yaw += turn * push;
        foe.Hurt = Math.Clamp(since / BattleAnimator.HitTime, 0f, 1f);
        Thud(foe.Home + dir * metres, since - 0.08f, 11, 0.45f * MathF.Sqrt(foe.Metres));
        // The furrow its feet leave
        if (metres > 0.35f && !Wet(foe.Home))
            for (int i = 0; i < 5; i++)
            {
                float s = i / 4f;
                if (push < s * 0.9f && k < 0.42f) continue;
                scene.Marks.Add(new LandMark(FxShape.Smoke, foe.Home + dir * metres * s, 0.2f + 0.12f * foe.Metres, i * 1.3f, new Color(92, 70, 44, 120)));
            }
    }

    public void Apply(float t)
    {
        if (t < 0f || t > End + 0.4f) return;
        float since = t - Lead;
        switch (Way)
        {
            case LandWay.Run: Run(t, since); break;
            case LandWay.Leap: Leap(t, since); break;
            case LandWay.Burrow: Burrow(t, since); break;
            case LandWay.Shoot: Shoot(t, since); break;
            case LandWay.Throw: Stones(t, since); break;
            case LandWay.Call: Surf(t, since); break;
            case LandWay.Quake: Quake(t, since); break;
            case LandWay.Self: Self(t); break;
            case LandWay.Outrage: Outrage(t, since); break;
            case LandWay.Bouquet: Bouquet(t, since); break;
            case LandWay.ThreeFists: ThreeFists(t, since); break;
            case LandWay.Darts: Darts(t, since); break;
            case LandWay.Coins: Coins(t, since); break;
            case LandWay.Stage: OnTheStage(t, since); break;
        }
    }

    /// <summary>As the stage has it today: a hop on the spot toward the foe, nobody touching anybody.</summary>
    void OnTheStage(float t, float since)
    {
        float p = Math.Clamp(t / BattleAnimator.AttackTime, 0f, 1f);
        me.Attack = p < 1f ? p : 0f;
        me.Kind = MoveDatabase.Get(Move)!.Category;
        me.Feet = At(Bump(p, 0.28f, 0.5f, 0.85f) * me.Metres * 0.35f);
        if (since is > 0f and < 0.55f) foe.Hurt = since / 0.55f;
    }

    // ------------------------------------------------------------------ run and strike

    /// <summary>The way there on foot: gathered, then at a run that quickens; whether it is still on the way.</summary>
    bool RunUp(float t, float to, float seconds)
    {
        if (t < gather)
        {
            me.Charge = Smooth(0f, gather, t);
            me.Feet = At(-0.2f * Smooth(0f, gather, t) * me.Metres);
            me.Pitch = -0.08f * me.Charge;
            return true;
        }
        float u = (t - gather) / seconds;
        if (u >= 1f) return false;
        float s = to * (0.55f * u * u + 0.45f * MathF.Pow(u, 1.15f));
        me.Feet = At(s);
        Gait(me, s);
        me.Pitch = 0.16f * Smooth(0f, 0.2f, u);
        // Dust off its heels, and grass flattened where it ran
        for (int i = 0; i < 7; i++)
        {
            float at = (i + 0.5f) / 7f, when = gather + seconds * MathF.Sqrt(at);
            scene.Puff(At(to * at), t - when, Seed + i, 0.28f * MathF.Sqrt(me.Metres) + 0.1f, 5, Wet(At(to * at)) ? new Color(206, 236, 255, 255) : null, Wet(At(to * at)) ? FxShape.Drop : FxShape.Smoke);
        }
        return true;
    }

    void Run(float t, float since)
    {
        if (!RunUp(t, contact, run))
        {
            if (since < 0.16f) me.Feet = At(contact + 0.12f * Bump(since, 0f, 0.05f, 0.16f));
            else SpringBack(contact, 0f, since - 0.16f);
        }
        float swing = t - (Lead - 0.3f);
        me.Attack = swing is > 0f and < BattleAnimator.AttackTime ? swing / BattleAnimator.AttackTime : 0f;
        Struck(since, 0.35f + 0.55f * MathF.Sqrt(me.Metres / foe.Metres));
    }

    // ------------------------------------------------------------------ leap and dive

    void Leap(float t, float since)
    {
        const float crouch = 0.32f, air = 0.85f;
        float to = far - foe.HalfWidth * 0.2f;
        if (t < crouch)
        {
            me.Charge = Smooth(0f, crouch, t);
            me.Squash = 0.22f * me.Charge;
        }
        else if (since < 0f)
        {
            float u = (t - crouch) / air;
            me.Feet = At(to * u);
            float start = me.Home.Y, end = At(to).Y + foe.Metres * 0.55f, apex = 1.6f + far * 0.22f + me.Metres * 0.3f;
            me.Feet.Y = start + (end - start) * u + apex * 4f * u * (1f - u);
            me.Airborne = true;
            me.Pitch = -0.55f + 1.25f * Smooth(0.25f, 0.95f, u);
            me.Cheer = 0.25f;
            scene.Puff(me.Home, t - crouch, Seed, 0.6f * MathF.Sqrt(me.Metres));
            scene.Blades(me.Home, t - crouch, Seed, 0.6f * MathF.Sqrt(me.Metres));
            // Its shadow tells where it comes down
            var under = At(to * u);
            scene.Marks.Add(new LandMark(FxShape.Glow, under, me.Metres * 0.9f, 0f, new Color(10, 14, 20, 120)));
        }
        else if (since < 0.22f)
        {
            me.Feet = At(to);
            me.Feet.Y += foe.Metres * 0.5f * (1f - 0.3f * Bump(since, 0f, 0.08f, 0.22f));
            me.Pitch = 0.7f;
            me.Airborne = true;
        }
        else
        {
            float k = (since - 0.22f) / 0.5f;
            if (k < 1f)
            {
                float back = to + (far * 0.45f - to) * k;
                me.Feet = At(back);
                me.Feet.Y += foe.Metres * 0.5f * (1f - k) + 4f * k * (1f - k) * (0.7f + 0.4f * me.Metres);
                me.Pitch = 0.7f * (1f - k);
                me.Airborne = true;
            }
            else SpringBack(far * 0.45f, 0f, since - 0.72f, 0.6f);
        }
        if (since is > 0f and < 0.9f)
        {
            // Flattened, and up again
            foe.Squash = 0.55f * (since < 0.07f ? since / 0.07f : 1f - Smooth(0.22f, 0.6f, since));
            foe.Hurt = Math.Clamp(since / BattleAnimator.HitTime, 0f, 1f);
        }
        Thud(foe.Home, since, 3, 1.3f * MathF.Sqrt(me.Metres));
        if (since > 0f && !Wet(foe.Home)) scene.Marks.Add(new LandMark(FxShape.Smoke, foe.Home, 0.9f * me.Metres + 0.4f, 0.4f, new Color(70, 62, 34, 130)));
        Shake(since, 0.5f);
    }

    /// <summary>The ground's own shake after a heavy landing.</summary>
    void Shake(float since, float amount, float seconds = 0.35f)
    {
        if (since >= 0f && since < seconds) scene.WorldFx.Shake = MathF.Max(scene.WorldFx.Shake, amount * (1f - since / seconds));
    }

    // ------------------------------------------------------------------ burrow

    void Burrow(float t, float since)
    {
        const float dig = 0.5f, under = 0.75f;
        float deep = me.Metres * 1.15f;
        if (t < dig)
        {
            float k = Smooth(0.08f, dig, t);
            me.Feet = At(0.15f * k);
            me.Feet.Y -= deep * k;
            me.Pitch = 0.55f * MathF.Sin(Math.Clamp(t / dig, 0f, 1f) * MathF.PI * 0.75f);
            me.Moving = 1f;
            me.Walk = t * 4f;
            me.Airborne = true;
        }
        else if (since < 0f) me.Hidden = true;
        else if (since < 0.6f)
        {
            // Out under the foe
            float u = since / 0.6f;
            me.Feet = At(far - 0.35f * me.Reach - 1.1f * u);
            me.Feet.Y += -deep * (1f - Smooth(0f, 0.16f, u)) + 4f * u * (1f - u) * (0.5f + 0.6f * me.Metres);
            me.Pitch = -0.6f * (1f - u);
            me.Airborne = true;
            me.Attack = 0.4f + 0.4f * u;
        }
        else SpringBack(far - 0.35f * me.Reach - 1.1f, 0f, since - 0.6f, 0.8f);
        // The two mouths, the clods thrown out of them and the ridge of earth that runs between
        var earth = new Color(122, 88, 54, 255);
        scene.Puff(me.Home, t - 0.1f, Seed, 0.7f * MathF.Sqrt(me.Metres), 12, earth);
        scene.Puff(me.Home, t - 0.3f, Seed + 1, 0.8f * MathF.Sqrt(me.Metres), 12, earth);
        float open = Smooth(0.1f, 0.4f, t), rim = 0.55f * me.HalfWidth + 0.25f;
        scene.Marks.Add(new LandMark(FxShape.Dot, me.Home, rim * 1.5f * open, 0f, new Color(52, 34, 20, (int)(235 * open))));
        for (int i = 0; i < 9; i++)
        {
            float a = i * MathF.Tau / 9f;
            Clod(me.Home + new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * rim * 1.25f, i, open);
        }
        float head = Math.Clamp((t - dig) / under, 0f, 1f) * (far - 0.4f);
        int lumps = (int)(far / 0.32f);
        for (int i = 0; i < lumps; i++)
        {
            float s = (i + 0.5f) / lumps * (far - 0.4f);
            if (s > head) break;
            float fresh = Smooth(0f, 0.5f, head - s);
            Clod(At(s + 0.1f, (Rand(i, 3) - 0.5f) * 0.3f), i + 20, 0.6f + 0.4f * fresh, 1.15f);
            if (i % 3 == 0) scene.Puff(At(s), t - dig - under * s / (far - 0.4f), Seed + i, 0.35f, 4, earth);
        }
        if (since >= 0f)
        {
            scene.Puff(foe.Home, since, Seed + 5, 1.1f * MathF.Sqrt(me.Metres) + 0.3f, 18, earth, rise: 2f);
            for (int i = 0; i < 10; i++)
            {
                float a = i * MathF.Tau / 10f + 0.3f, u = Math.Clamp(since / 0.7f, 0f, 1f);
                var p = foe.Home + new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * (0.4f + (0.8f + 0.9f * Rand(i, 8)) * u);
                Clod(p, i + 60, 1f, lift: 4f * u * (1f - u) * (1f + Rand(i, 9)));
            }
            scene.Marks.Add(new LandMark(FxShape.Dot, foe.Home, rim * 1.6f, 1f, new Color(52, 34, 20, 235)));
        }
        Struck(since, 0.5f, up: 1.0f + 0.3f * me.Metres, turn: 0.6f);
        Shake(since, 0.4f);
    }

    void Clod(Vector3 at, int i, float share, float big = 1f, float lift = 0f)
    {
        if (share <= 0f) return;
        float size = (0.2f + 0.16f * Rand(i, 21)) * big * share;
        at = land.Stand(at.X, at.Z);
        at.Y += lift + size * 0.05f;
        scene.Things.Add(new LandThing(4, at, size, Rand(i, 22) * 6f, Rand(i, 23) * 6f));
    }

    // ------------------------------------------------------------------ shoot

    void Shoot(float t, float since)
    {
        me.Kind = MoveCategory.Special;
        me.Charge = Smooth(0f, 0.3f, t) * (1f - Smooth(0.36f, 0.5f, t));
        float shot = t - 0.18f;
        me.Attack = shot is > 0f and < 0.95f ? shot / 0.95f : 0f;
        // Braced, and driven back by its own fire as long as it lasts; then up to its place again
        float pushed = Smooth(Lead - 0.2f, Lead + 0.35f, t) * (1f - Smooth(Lead + 0.6f, Lead + 1.05f, t));
        float back = 0.42f * MathF.Sqrt(me.Metres);
        me.Feet = At(-back * pushed);
        me.Pitch = -0.1f * pushed - 0.06f * me.Charge;
        if (t > Lead + 0.6f && pushed > 0.02f) Gait(me, back * (1f - pushed));
        for (int i = 0; i < 4; i++) scene.Puff(At(-back * i / 4f), t - Lead + 0.15f - i * 0.12f, Seed + i, 0.3f * MathF.Sqrt(me.Metres), 5);
        Struck(since, 0.5f);
        if (Move == "Flamethrower")
        {
            // The recipe's own flames are fourteen, enough for the stage's short way: over this one they part into single
            // sparks, so a body of fire is laid between them
            var mouth = me.Feet + dir * me.Reach * 0.85f + Vector3.UnitY * me.Metres * 0.55f;
            var to = foe.Feet + Vector3.UnitY * foe.Metres * 0.5f;
            float head = Math.Clamp((t - Lead + 0.32f) / 0.32f, 0f, 1f), tail = Math.Clamp((t - Lead - 0.35f) / 0.3f, 0f, 1f);
            const int tongues = 34;
            for (int i = 0; i < tongues; i++)
            {
                float u = (t * 2.6f + i / (float)tongues) % 1f;
                if (u > head || u < tail) continue;
                var p = Vector3.Lerp(mouth, to, u) + side * (Rand(i, 31) - 0.5f) * 0.7f * u + Vector3.UnitY * ((Rand(i, 32) - 0.4f) * 0.55f * u);
                float size = (0.16f + 0.5f * u) * MathF.Sqrt(me.Metres);
                scene.WorldFx.Sprite(FxShape.Glow, p, size * 1.25f, new Color(236, 74, 16, 190), FxBlend.Alpha, depth: true);
                scene.WorldFx.Streak(FxShape.Flame, p, to - mouth, size * 0.8f, 1.5f, u < 0.35f ? new Color(255, 232, 150, 230) : new Color(255, 158, 52, 215), depth: true);
            }
        }
        if (since < 0f || Move != "Flamethrower") return;
        // What the fire leaves on the grass: a scorched strip before the foe and embers in it
        for (int i = 0; i < 9; i++)
        {
            float s = far * (0.42f + 0.62f * i / 8f), come = Smooth(i * 0.02f, 0.25f + i * 0.03f, since);
            scene.Marks.Add(new LandMark(FxShape.Smoke, At(s, (Rand(i, 4) - 0.5f) * 0.5f), 0.45f + 0.5f * Rand(i, 5), i, new Color(22, 16, 12, (int)(185 * come))));
            scene.Marks.Add(new LandMark(FxShape.Glow, At(s, (Rand(i, 6) - 0.5f) * 0.7f), 0.3f, i, new Color(255, 120, 30, (int)(170 * come * (1f - Smooth(0.4f, 1.3f, since)))), Added: true));
        }
        for (int i = 0; i < 6; i++)
            scene.WorldFx.Sprite(FxShape.Flame, At(far * (0.55f + 0.09f * i), (Rand(i, 7) - 0.5f) * 1.1f) + Vector3.UnitY * 0.16f, 0.2f + 0.05f * MathF.Sin(t * 17f + i * 2f),
                new Color(255, 150, 50, (int)(230 * Smooth(0f, 0.15f, since) * (1f - Smooth(0.7f, 1.3f, since)))), FxBlend.Add, 0f, depth: true);
    }

    // ------------------------------------------------------------------ throw

    void Stones(float t, float since)
    {
        // It rears, and comes down on the slope: the stones answer
        me.Kind = MoveCategory.Physical;
        me.Charge = Smooth(0f, 0.3f, t) * (1f - Smooth(0.38f, 0.46f, t));
        float hop = Math.Clamp((t - 0.25f) / 0.3f, 0f, 1f);
        me.Feet.Y += 4f * hop * (1f - hop) * 0.35f * me.Metres;
        me.Airborne = hop is > 0f and < 1f;
        me.Attack = t is > 0.2f and < 0.85f ? (t - 0.2f) / 0.65f : 0f;
        Thud(me.Home, t - 0.55f, 1, 0.8f * MathF.Sqrt(me.Metres));
        Shake(t - 0.55f, 0.3f);
        const int count = 9;
        for (int i = 0; i < count; i++)
        {
            float lands = Lead - 0.12f + 0.62f * i / count, fall = 0.55f, size = (0.45f + 0.5f * Rand(i, 1)) * MathF.Min(1.5f, 0.6f + 0.4f * foe.Metres);
            float a = Rand(i, 2) * MathF.Tau, wide = i < 2 ? 0.2f : 0.5f + 1.5f * Rand(i, 3);
            var hit = foe.Home + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * wide;
            // Down the slope: it rolls on the way the land falls, and lies there
            var fallLine = land.NormalAt(hit.X, hit.Z);
            var down = new Vector3(fallLine.X, 0f, fallLine.Z);
            float k = (t - lands + fall) / fall;
            if (k < 0f) continue;
            Vector3 p;
            float tumble = Rand(i, 4) * 6f;
            if (k < 1f)
            {
                p = hit - dir * 3.2f * (1f - k) - down * 2f * (1f - k);
                p.Y = land.Height(hit.X, hit.Z) + size * 0.35f + (6.5f + 2f * Rand(i, 5)) * (1f - k * k);
                tumble += k * 7f;
            }
            else
            {
                float on = t - lands, roll = 1f - MathF.Exp(-on * 2.6f);
                p = hit + (dir * 0.5f + down * 3.2f + new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * 0.6f) * roll;
                float bounce = on < 0.36f ? 4f * (on / 0.36f) * (1f - on / 0.36f) * 0.55f : 0f;
                p.Y = land.Height(p.X, p.Z) + size * 0.28f + bounce;
                tumble += 7f + roll * 5f;
            }
            scene.Things.Add(new LandThing(i % 3, p, size, a, tumble));
            Thud(hit, t - lands, 30 + i, 0.55f * size + 0.25f);
        }
        Struck(since, 0.4f, across: 0.3f);
        Shake(since, 0.45f, 0.6f);
    }

    // ------------------------------------------------------------------ call

    void Surf(float t, float since)
    {
        me.Kind = MoveCategory.Special;
        me.Attack = t is > 0.1f and < 1.05f ? (t - 0.1f) / 0.95f : 0f;
        // The battle's own space has the player's side at +Z; a foe's wave comes the other way
        float half = land.Length / 2f, speed = (9f + half * 2f) / Lead;
        float front = half + 9f - speed * t;
        if (User == BattleSide.Player && t < Lead + 0.9f)
        {
            float high = (1.6f + 0.35f * me.Metres) * Smooth(0f, 0.35f, t);
            scene.Wave = new LandWave { Front = front, High = high * (1f - 0.75f * Smooth(0.25f, 0.9f, since)), Share = Smooth(0f, 0.25f, t) * (1f - Smooth(0.45f, 0.9f, since)) };
            // It rides its own wave as it passes under it, and is set down behind it
            float over = Bump(front, half - 3.6f, half - 0.4f, half + 1.6f);
            me.Feet.Y += over * high * 0.85f;
            me.Airborne = over > 0.05f;
            me.Pitch = 0.2f * over;
            // Spray along the crest and the foot
            for (int i = 0; i < 26; i++)
            {
                float x = (i / 25f * 2f - 1f) * LandWave.HalfWide * 0.86f, u = x / LandWave.HalfWide;
                var foot = land.World(new Vector3(x, 0f, front + 1.4f * u * u + 0.2f));
                float beat = (t * 3.1f + Rand(i, 2)) % 1f;
                float fade = scene.Wave.Share * (1f - beat);
                scene.WorldFx.Sprite(FxShape.Dot, foot + Vector3.UnitY * (scene.Wave.High * (0.95f + 0.45f * beat) * (1f - 0.6f * u * u)) + Vector3.UnitX * Rand(i, 3) * 0.4f, 0.05f + 0.05f * Rand(i, 4), FxKit.Fade(new Color(236, 248, 255, 255), fade), FxBlend.Alpha, depth: true);
                scene.WorldFx.Sprite(FxShape.Smoke, foot + Vector3.UnitY * 0.15f, 0.4f + 0.3f * beat, FxKit.Fade(new Color(226, 244, 255, 255), 0.6f * fade), FxBlend.Alpha, i, depth: true);
            }
        }
        if (since >= 0f)
        {
            Struck(since, 1.6f, up: 0.9f, turn: 1.1f);
            // The land it leaves is wet, and runs off
            float wet = Smooth(0.1f, 0.6f, since) * (1f - Smooth(1.6f, 6f, since));
            for (int i = 0; i < 10; i++)
                scene.Marks.Add(new LandMark(FxShape.Smoke, At(far * (Rand(i, 11) * 1.3f - 0.1f), (Rand(i, 12) - 0.5f) * 9f), 1.1f + 1.1f * Rand(i, 13), i, new Color(38, 62, 78, (int)(120 * wet))));
            for (int i = 0; i < 7; i++)
            {
                float k = (since * 0.9f + Rand(i, 14)) % 1f;
                scene.Marks.Add(new LandMark(FxShape.Ring, At(far * Rand(i, 15) * 1.1f, (Rand(i, 16) - 0.5f) * 7f), 0.2f + 0.7f * k, 0f, new Color(214, 238, 255, (int)(150 * wet * (1f - k)))));
            }
        }
        Shake(since, 0.4f, 0.6f);
    }

    void Quake(float t, float since)
    {
        float hop = Math.Clamp((t - 0.18f) / (Lead - 0.18f), 0f, 1f);
        me.Charge = Smooth(0f, 0.18f, t) * (1f - hop);
        me.Feet.Y += 4f * hop * (1f - hop) * (0.5f + 0.35f * me.Metres);
        me.Airborne = hop is > 0f and < 1f;
        me.Attack = t is > 0.3f and < 0.95f ? (t - 0.3f) / 0.65f : 0f;
        if (since < 0f) return;
        Shake(since, 1f, 1.1f);
        // Three rings of the ground's own dust run out over the hill; whoever stands on it is thrown as each passes
        for (int ring = 0; ring < 3; ring++)
        {
            float r = (since - ring * 0.2f) * 9f;
            if (r <= 0f || r > 15f) continue;
            float fade = 1f - r / 15f;
            for (int i = 0; i < 30; i++)
            {
                float a = i * MathF.Tau / 30f + ring;
                var p = me.Home + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * r;
                p = land.Stand(p.X, p.Z);
                scene.WorldFx.Sprite(FxShape.Smoke, p + Vector3.UnitY * 0.25f, 0.42f + 0.2f * Rand(i, ring), new Color(186, 156, 112, (int)(170 * fade)), FxBlend.Alpha, a, depth: true);
                if (i % 2 == 0) scene.Things.Add(new LandThing(4, p + Vector3.UnitY * (0.35f * fade), 0.16f + 0.1f * Rand(i, 7), a, since * 9f + i));
            }
        }
        float jolt = MathF.Max(0f, since - 0.25f);
        if (jolt < 0.8f)
        {
            foe.Feet.Y += MathF.Abs(MathF.Sin(jolt * 14f)) * 0.55f * (1f - jolt / 0.8f);
            foe.Airborne = true;
            foe.Pitch = 0.3f * MathF.Sin(jolt * 17f) * (1f - jolt / 0.8f);
        }
        Struck(since - 0.1f, 0.2f);
        for (int i = 0; i < 5; i++)
            scene.Marks.Add(new LandMark(FxShape.Crack, At(1f + far * i / 4.4f, (Rand(i, 2) - 0.5f) * 1.4f), 1.1f + 0.6f * Rand(i, 3), Rand(i, 4) * 6f, new Color(48, 32, 20, (int)(235 * Smooth(i * 0.05f, 0.1f + i * 0.05f, since)))));
        Thud(me.Home, since, 1, 1.4f * MathF.Sqrt(me.Metres));
    }

    // ------------------------------------------------------------------ oneself

    void Self(float t)
    {
        me.Kind = MoveCategory.Status;
        me.Attack = t is > 0.1f and < 0.9f ? (t - 0.1f) / 0.8f : 0f;
        float k = Smooth(0.15f, 1.2f, t);
        me.Spin = MathF.Tau * 2f * k;
        me.Feet.Y += 0.16f * me.Metres * MathF.Abs(MathF.Sin(k * MathF.PI * 4f));
        me.Airborne = true;
        // The grass laid down in a ring by the turning
        for (int i = 0; i < 12; i++)
        {
            float a = i * MathF.Tau / 12f, r = 0.75f * me.Metres;
            if (k * 2f < i / 12f) break;
            scene.Marks.Add(new LandMark(FxShape.Smoke, me.Home + new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * r, 0.34f, a, new Color(214, 232, 120, 90)));
        }
        for (int i = 0; i < 4; i++) scene.Blades(me.Home, t - 0.25f - i * 0.22f, Seed + i, 0.8f * MathF.Sqrt(me.Metres), 7);
    }

    // ------------------------------------------------------------------ the five by hand

    /// <summary>A rampage: three blows from three sides, the foe driven back at each.</summary>
    void Outrage(float t, float since)
    {
        float r = 0.35f * foe.HalfWidth + 0.75f * me.Reach;
        if (!RunUp(t, contact, run))
        {
            if (since < 0.8f)
            {
                // From one side to the other round its front, a blow at 0, 0.3 and 0.62
                float swing = MathF.Sin(since / 0.62f * MathF.PI * 1.5f);
                me.Feet = At(contact + 0.3f * MathF.Abs(swing), swing * r);
                var look = foe.Feet - me.Feet;
                me.Yaw = MathF.Atan2(look.X, look.Z) + 0.35f * MathF.Sin(since * 21f);
                Gait(me, since * 5f);
                foreach (float at in new[] { -0.24f, 0.06f, 0.38f })
                    if (since - at is > 0f and < 0.32f) me.Attack = 0.25f + (since - at) / 0.32f * 0.5f;
            }
            else SpringBack(contact, 0f, since - 0.8f, 0.9f);
        }
        if (since < 0f) return;
        float last = since > 0.62f ? 0.62f : since > 0.3f ? 0.3f : 0f;
        Struck(since - last, last > 0.5f ? 1.3f : 0.45f, across: last == 0.3f ? 0.5f : last > 0.5f ? 0f : -0.5f);
        foreach (float at in new[] { 0f, 0.3f, 0.62f }) { Thud(At(contact + 0.4f, at == 0.3f ? r * 0.6f : -r * 0.6f), since - at, (int)(at * 10), 0.9f * MathF.Sqrt(me.Metres)); Shake(since - at, 0.45f, 0.25f); }
        FxKit.Contact(scene.WorldFx, since, Seed + 9, foe.Feet + Vector3.UnitY * foe.Metres * 0.5f, foe.Metres, 0.62f, 0.8f, new Color(255, 90, 50, 255), new Color(255, 240, 190, 255));
        for (int i = 0; i < 6; i++) scene.Marks.Add(new LandMark(FxShape.Smoke, At(contact + 0.3f + Rand(i, 1) * 1.2f, (Rand(i, 2) - 0.5f) * r * 2f), 0.5f + 0.4f * Rand(i, 3), i, new Color(64, 46, 28, (int)(130 * Smooth(0f, 0.3f, since)))));
    }

    /// <summary>A bouquet thrown with a bow, that goes off in the foe's face; its petals lie in the grass.</summary>
    void Bouquet(float t, float since)
    {
        me.Kind = MoveCategory.Physical;
        me.Spin = MathF.Tau * Smooth(0.05f, 0.45f, t);
        me.Feet.Y += 0.3f * me.Metres * Bump(t, 0.05f, 0.25f, 0.45f);
        me.Airborne = t is > 0.05f and < 0.45f;
        me.Attack = t is > 0.3f and < 0.95f ? (t - 0.3f) / 0.65f : 0f;
        me.Pitch = 0.45f * Bump(since, 0.1f, 0.35f, 1f);
        // The bouquet itself, on its way over the real distance
        float k = (t - 0.5f) / (Lead - 0.5f);
        if (k is > 0f and < 1f)
        {
            var from = me.Home + Vector3.UnitY * me.Metres * 0.75f;
            var to = foe.Home + Vector3.UnitY * foe.Metres * 0.6f;
            var p = Vector3.Lerp(from, to, k) + Vector3.UnitY * (0.8f + far * 0.12f) * 4f * k * (1f - k);
            Color[] tones = { new(255, 110, 160, 255), new(255, 214, 80, 255), new(150, 190, 255, 255), new(255, 255, 255, 255), new(206, 140, 255, 255) };
            scene.WorldFx.Sprite(FxShape.Leaf, p - Vector3.UnitY * 0.16f, 0.3f, new Color(70, 140, 60, 255), FxBlend.Alpha, k * 7f, depth: true);
            for (int i = 0; i < 5; i++)
            {
                float a = i * MathF.Tau / 5f + k * 9f;
                scene.WorldFx.Sprite(FxShape.Star, p + new Vector3(MathF.Cos(a) * 0.17f, MathF.Sin(a) * 0.17f, 0f), 0.17f, tones[i], FxBlend.Alpha, a, depth: true);
            }
            scene.WorldFx.Sprite(FxShape.Glow, p, 0.5f, new Color(255, 210, 230, 110));
        }
        Struck(since, 0.7f, up: 0.35f);
        if (since < 0f) return;
        for (int i = 0; i < 34; i++)
        {
            float a = Rand(i, 1) * MathF.Tau, r = 0.4f + 2.6f * MathF.Sqrt(Rand(i, 2)), fall = Math.Clamp((since - 0.05f - 0.2f * Rand(i, 7)) / (0.8f + 0.7f * Rand(i, 3)), 0f, 1f);
            if (fall <= 0f) continue;
            var p = foe.Home + new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * r * FxKit.EaseOut(Math.Clamp(fall * 1.6f + 0.15f, 0f, 1f));
            var c = i % 3 == 0 ? new Color(255, 214, 90, 255) : i % 3 == 1 ? new Color(255, 130, 175, 255) : new Color(250, 240, 246, 255);
            if (fall < 1f) scene.WorldFx.Sprite(FxShape.Petal, land.Stand(p.X, p.Z) + Vector3.UnitY * (0.05f + (1f - fall * fall) * (1f + 0.8f * Rand(i, 4))), 0.11f, c, FxBlend.Alpha, a + since * 5f, depth: true);
            else scene.Marks.Add(new LandMark(FxShape.Petal, p, 0.12f, a, c));
        }
    }

    /// <summary>Three fists, each from another side, water thrown at each.</summary>
    void ThreeFists(float t, float since)
    {
        float first = gather + run;
        float r = 0.55f * me.Reach + 0.35f * foe.HalfWidth;
        if (!RunUp(t, contact, run))
        {
            float u = t - first;
            if (since < 0.2f)
            {
                float where = u < 0.26f ? -1f + 0.25f * u : u < 0.52f ? 1f : 0f;
                float ease = u < 0.26f ? Smooth(0f, 0.08f, u) : Smooth(0f, 0.1f, (u - 0.26f) % 0.27f);
                float was = u < 0.26f ? 0f : u < 0.52f ? -1f : 1f;
                float aside = (was + (where - was) * ease) * r;
                me.Feet = At(contact - 0.1f + 0.25f * MathF.Abs(aside), aside);
                var look = foe.Feet - me.Feet;
                me.Yaw = MathF.Atan2(look.X, look.Z);
                Gait(me, u * 4f);
                float beat = (u % 0.275f) / 0.275f;
                me.Attack = since > 0f ? 0.6f : 0.3f + 0.35f * beat;
            }
            else SpringBack(contact, 0f, since - 0.2f);
        }
        float[] blows = { Lead - 0.55f, Lead - 0.28f, Lead };
        for (int i = 0; i < 3; i++)
        {
            float ago = t - blows[i];
            var at = foe.Home + side * (i == 0 ? -0.4f : i == 1 ? 0.4f : 0f) * foe.HalfWidth + Vector3.UnitY * foe.Metres * (0.4f + 0.12f * i) - dir * foe.HalfWidth * 0.6f;
            if (i < 2) FxKit.Contact(scene.WorldFx, ago, Seed + i, at, foe.Metres * 0.7f, 0f, 0.6f, new Color(90, 170, 255, 255), new Color(230, 248, 255, 255));
            scene.Puff(at, ago, Seed + 50 + i, 0.9f + 0.4f * i, 18, new Color(150, 214, 255, 255), FxShape.Drop, 1.5f, dir * 0.8f);
            if (ago is > 0f and < 0.27f && i < 2) { foe.Hurt = ago / 0.27f * 0.6f; foe.Feet = land.Stand(foe.Home.X + dir.X * 0.2f + side.X * (i == 0 ? 0.25f : -0.25f), foe.Home.Z + dir.Z * 0.2f + side.Z * (i == 0 ? 0.25f : -0.25f)); foe.Yaw += (i == 0 ? 0.35f : -0.35f) * (1f - ago / 0.27f); }
            Shake(ago, 0.25f + 0.2f * i, 0.2f);
        }
        Struck(since, 1.8f, up: 0.5f);
    }

    /// <summary>Two Dreepy really fly: off the horns, out to either side, and into the foe one after another.</summary>
    void Darts(float t, float since)
    {
        me.Kind = MoveCategory.Physical;
        me.Charge = Smooth(0f, 0.3f, t) * (1f - Smooth(0.36f, 0.46f, t));
        me.Attack = t is > 0.15f and < 0.8f ? (t - 0.15f) / 0.65f : 0f;
        float kick = Bump(t, 0.4f, 0.5f, 0.95f);
        me.Feet = At(-0.35f * kick * MathF.Sqrt(me.Metres));
        me.Pitch = -0.12f * kick;
        for (int i = 0; i < 2; i++)
        {
            float gone = 0.42f + 0.1f * i, hits = Lead - 0.12f + 0.12f * i, k = (t - gone) / (hits - gone), sign = i == 0 ? -1f : 1f;
            var dart = new LandBody("Dreepy", LandSizes.Field);
            dart.Rest();
            var from = me.Home + Vector3.UnitY * me.Metres * 0.72f + side * sign * 0.42f + dir * me.Reach * 0.4f;
            var to = foe.Home + Vector3.UnitY * foe.Metres * (0.45f + 0.15f * i);
            Vector3 P(float u) => Vector3.Lerp(from, to, u) + side * sign * 2.1f * 4f * u * (1f - u) * (1f - 0.3f * u) + Vector3.UnitY * 0.9f * 4f * u * (1f - u);
            dart.Airborne = true;
            if (k < 0f)
            {
                // Waiting on the horns
                dart.Feet = from;
                dart.Yaw = me.HomeYaw;
                if (t < 0.1f) dart.Grow = t / 0.1f;
            }
            else if (k <= 1f)
            {
                float u = k * k * (1.6f - 0.6f * k);
                dart.Feet = P(u);
                var way = P(MathF.Min(1f, u + 0.03f)) - P(MathF.Max(0f, u - 0.03f));
                dart.Yaw = MathF.Atan2(way.X, way.Z);
                dart.Pitch = -MathF.Atan2(way.Y, new Vector2(way.X, way.Z).Length()) + 0.5f;
                dart.Spin = 0f;
                for (int j = 1; j < 9; j++)
                {
                    float w = u - j * 0.028f;
                    if (w > 0f) scene.WorldFx.Sprite(FxShape.Glow, P(w) + Vector3.UnitY * dart.Metres * 0.4f, 0.34f - 0.03f * j, new Color(146, 96, 255, 170 - j * 18));
                }
            }
            else
            {
                // Off the foe, over its head and home
                float b = Math.Clamp((t - hits) / 0.95f, 0f, 1f);
                if (b >= 1f) continue;
                var start = to;
                dart.Feet = Vector3.Lerp(start, from, b) + side * sign * 1.6f * 4f * b * (1f - b) + Vector3.UnitY * 1.7f * 4f * b * (1f - b);
                dart.Yaw = me.HomeYaw + MathF.PI * Smooth(0f, 0.3f, b);
                dart.Grow = 1f - Smooth(0.9f, 1f, b);
                FxKit.Contact(scene.WorldFx, t - hits, Seed + i, to, foe.Metres, 0f, 0.55f, new Color(140, 100, 255, 255), new Color(232, 220, 255, 255));
            }
            scene.Bodies.Add(dart);
        }
        Struck(since, 0.8f, across: 0.3f);
    }

    /// <summary>Coins by the hundred, that fall on the foe, ring on one another and lie in the grass.</summary>
    void Coins(float t, float since)
    {
        me.Kind = MoveCategory.Special;
        me.Cheer = t is > 0.05f and < 0.95f ? t : 0f;
        me.Feet.Y += 0.15f * me.Metres * Bump(t, 0.05f, 0.3f, 0.6f);
        const int count = 90;
        for (int i = 0; i < count; i++)
        {
            float lands = Lead - 0.1f + 0.75f * i / count, fall = 0.5f;
            float a = Rand(i, 1) * MathF.Tau, r = 3.1f * MathF.Sqrt(Rand(i, 2)) * (0.25f + 0.75f * i / count);
            var hit = foe.Home + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * r;
            float k = (t - lands + fall) / fall;
            if (k < 0f) continue;
            hit = land.Stand(hit.X, hit.Z);
            float size = 0.17f + 0.07f * Rand(i, 3);
            if (k < 1f)
            {
                hit.Y += (5.5f + 1.5f * Rand(i, 4)) * (1f - k * k);
                scene.Things.Add(new LandThing(3, hit, size, a, t * 15f + i));
                continue;
            }
            float on = t - lands, hop = on < 0.3f ? 4f * (on / 0.3f) * (1f - on / 0.3f) * 0.35f : 0f;
            hit.Y += 0.035f + hop;
            scene.Things.Add(new LandThing(3, hit, size, a, hop > 0f ? on * 20f : (Rand(i, 5) - 0.5f) * 0.9f));
            if (i % 5 == 0) FxKit.Glint(scene.WorldFx, on, hit + Vector3.UnitY * 0.05f, 0.6f, 0.1f + Rand(i, 6) * 0.8f, new Color(255, 240, 170, 255));
        }
        // They light the grass they lie in
        scene.Marks.Add(new LandMark(FxShape.Glow, foe.Home, 3.4f, 0f, new Color(255, 190, 60, (int)(70 * Smooth(-0.2f, 0.5f, since))), Added: true));
        Struck(since, 0.5f);
        Struck(since - 0.4f, 0.4f);
    }
}
