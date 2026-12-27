using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.UI.Kit;

partial class Harness
{
    // ---------------------------------------------------------------- plan 50 · IP0, the prototype gate of battles on the open regions' land

    /// <summary>One place the prototype fights at: found on the map by what it asks of the ground, never typed.</summary>
    sealed record LandSite(string Name, Vector2 Own, Vector2 Foe, float Y, float Hour);

    OpenMap landMap;
    OpenRenderer landRenderer;
    OpenScene landScene0;
    GrownMotion landWalk;
    // The trainer this frame, in the world
    Vector3 trainerFeet;
    float trainerYaw;
    Emote trainerEmote;
    float trainerEmoteTime = -1f;
    bool trainerIn = true;
    readonly List<OpenFigure> landFigures = new();
    float landFlash;

    /// <summary>
    /// Plan 50 · IP0 (not part of <c>all</c>; nothing of it is in the game, whose open renderer has no guest): battles
    /// drawn on Paldea's own land, on a meadow, a hillside, by water and at night. <c>landproto</c> shoots the sizes
    /// (<c>ip01</c>), the trainer (<c>ip02</c>), who else is about (<c>ip04</c>), the cameras
    /// (<c>ip05</c>), today's stage beside it (<c>ip06</c>) and the twelve moves (<c>ip10</c> to <c>ip22</c>, four moments
    /// to a sheet); <c>landproto film</c> also makes the half-minute film (<c>ip_film.mp4</c>, decision 4's way in), <c>landproto film only</c>
    /// that alone. No timings.
    /// </summary>
    public void LandProtoMode()
    {
        engine.NewGameRegion = "Paldea";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Sprigatito")!, 24));
        FieldRigs.Patient = true;
        Frames(5);
        landMap = engine.OpenMapNamed("Paldea");
        if (landMap == null) { Console.WriteLine("!! no open map called Paldea"); return; }
        var meadow = FindLand("meadow", 9f, 12f, (0f, 0.05f), wet: false);
        var hillside = FindLand("hillside", 9.5f, 12f, (0.16f, 0.34f), wet: false);
        var shore = FindLand("shore", 9f, 12f, (0f, 0.09f), wet: true);
        var night = FindLand("night", 9f, 21.5f, (0.02f, 0.12f), wet: false);

        if (!args.Contains("only"))
        {
            LandSizesBoards(meadow);
            LandTrainerAndCompany(meadow, night);
            LandCameras(meadow, hillside);
            LandToday(meadow);
            foreach (var (n, move, site, mine, foe) in new[]
            {
                (10, "Tackle", meadow, "Lycanroc", "Lechonk"),
                (11, "Body Slam", hillside, "Oinkologne", "Mudbray"),
                (12, "Dig", hillside, "Sandile", "Growlithe"),
                (13, "Flamethrower", night, "Skeledirge", "Gogoat"),
                (14, "Rock Slide", hillside, "Garganacl", "Tauros"),
                (15, "Surf", shore, "Floatzel", "Psyduck"),
                (16, "Swords Dance", meadow, "Ceruledge", "Lechonk"),
                (17, "Outrage", hillside, "Garchomp", "Tauros"),
                (18, "Flower Trick", meadow, "Meowscarada", "Mudbray"),
                (19, "Surging Strikes", shore, "Urshifu-Rapid-Strike", "Slowbro"),
                (20, "Dragon Darts", night, "Dragapult", "Houndoom"),
                (21, "Make It Rain", night, "Gholdengo", "Mabosstiff"),
                (22, "Earthquake", hillside, "Garchomp", "Growlithe")
            })
                LandMove($"ip{n}_{move.ToLowerInvariant().Replace(' ', '_')}", move, site, mine, foe);
            // The plan's question to this gate: the same move as the stage plays it, only carried onto the land
            LandMove("ip23_tackle_as_the_stage_plays_it", "Tackle", meadow, "Lycanroc", "Lechonk", LandWay.Stage);
        }
        if (args.Contains("film")) LandFilm(meadow);
    }

    // ------------------------------------------------------------------ the ground

    /// <summary>
    /// A place that will do, searched on a grid round the region's markers: the slope along the line within bounds, little
    /// of it across, no house, wall or tree near, and water behind the foe or none at all. (IP1 makes the real finder.)
    /// </summary>
    LandSite FindLand(string name, float length, float hour, (float Least, float Most) slope, bool wet, OpenCover? cover = null)
    {
        var ground = landMap.Ground;
        LandSite best = null;
        float bestScore = float.MaxValue;
        string told = "";
        int asked = 0, good = 0;
        var seenAt = new HashSet<(int, int)>();
        var trees = landMap.Trees.Select(t => new Vector2(t.X, t.Z) / OpenPos.PerMetre).ToList();
        var boxes = landMap.Solids.Select(b => (Min: new Vector2(b.Min.X, b.Min.Z) / OpenPos.PerMetre, Max: new Vector2(b.Max.X, b.Max.Z) / OpenPos.PerMetre)).ToList();
        // (a field of crops is a monument with no solid of its own: a battle in it is a battle nobody sees)
        boxes.AddRange(landMap.Monuments.Select(m => (new Vector2(m.Box.Min.X, m.Box.Min.Z) / OpenPos.PerMetre, new Vector2(m.Box.Max.X, m.Box.Max.Z) / OpenPos.PerMetre)));
        boxes.AddRange(landMap.Buildings.Select(b => (new Vector2(b.Box.Min.X, b.Box.Min.Z) / OpenPos.PerMetre, new Vector2(b.Box.Max.X, b.Box.Max.Z) / OpenPos.PerMetre)));
        foreach (var marker in landMap.Markers)
        {
            float mx = marker.Pos.X / (float)OpenPos.PerMetre, my = marker.Pos.Y / (float)OpenPos.PerMetre, mz = marker.Pos.Z / (float)OpenPos.PerMetre;
            if (landMap.AreaAt(marker.Pos)?.Key is not { } area || area.Contains("sky") || area.Contains("glaseado") && cover == null) continue;
            for (int gx = -9; gx <= 9; gx++)
                for (int gz = -9; gz <= 9; gz++)
                {
                    float x = mx + gx * 9f, z = mz + gz * 9f;
                    var c = new Vector2(x, z);
                    if (!seenAt.Add(((int)MathF.Round(x / 6f), (int)MathF.Round(z / 6f)))) continue;
                    float room = 30f;
                    foreach (var t in trees) room = MathF.Min(room, Vector2.Distance(t, c));
                    foreach (var b in boxes) room = MathF.Min(room, Vector2.Distance(Vector2.Clamp(c, b.Min, b.Max), c));
                    if (room < (wet ? 9f : name == "meadow" ? 24f : 13f)) continue;
                    if (name == "meadow" && landMap.Buildings.Any(b => Vector2.Distance(Vector2.Clamp(c, new Vector2(b.Box.Min.X, b.Box.Min.Z) / OpenPos.PerMetre, new Vector2(b.Box.Max.X, b.Box.Max.Z) / OpenPos.PerMetre), c) < 70f)) continue;
                    float? H(float px, float pz) => ground.Footing(px, pz, my + 40, my - 40, boxes: false) is { } f ? (float)f.Y : null;
                    if (H(x, z) is not { } y0 || ground.CoverUnder(x, z, y0 + 0.5, y0 - 0.5) is not { } under0 || (cover is { } asked0 ? under0 != asked0 : !(under0 is OpenCover.Grass or OpenCover.GrassLight or OpenCover.GrassDeep || wet && under0 == OpenCover.Sand))) continue;
                    // Open all round, or a wall behind the camera pulls its shots in; and in the sun by day
                    float open = name == "meadow" ? 45f : wet ? 20f : 14f, sky = 0f;
                    for (int k = 0; k < 12 && open > 0f; k++)
                    {
                        float a = k * MathF.PI / 6f;
                        float seen = (float)(ground.Raycast(new OpenVec(x, y0 + 2.2, z), new OpenVec(Math.Sin(a), 0.06, Math.Cos(a)), 90) ?? 90);
                        if (seen < open) open = 0f;
                        sky += seen / 90f / 12f;
                    }
                    if (open <= 0f) continue;
                    var sun = OpenLook.Open(hour).Light.SunDirection;
                    if (hour < 19f && new[] { -6f, 0f, 6f }.Any(o => ground.Raycast(new OpenVec(x + o, y0 + 1, z + o), new OpenVec(sun.X, sun.Y, sun.Z), 400) != null)) continue;
                    for (int k = 0; k < 8; k++)
                    {
                        asked++;
                        float a = k * MathF.PI / 4f;
                        var dir = new Vector2(MathF.Sin(a), MathF.Cos(a));
                        var side = new Vector2(dir.Y, -dir.X);
                        var own = c - dir * length / 2f;
                        var foe = c + dir * length / 2f;
                        bool bad = false;
                        float rough = 0f;
                        var line = new List<float>();
                        for (int i = -6; i <= 14 && !bad; i++)
                        {
                            var p = own + dir * i * length / 10f;
                            if (H(p.X, p.Y) is not { } h) { bad = true; break; }
                            bool under = ground.WaterAt(p.X, p.Y) is { } w && w > h;
                            if (under && (!wet || i < 12)) bad = true;
                            line.Add(h);
                            if (H(p.X + side.X * 3f, p.Y + side.Y * 3f) is { } l && H(p.X - side.X * 3f, p.Y - side.Y * 3f) is { } r) rough += MathF.Abs(l - r) / 6f;
                            else bad = true;
                        }
                        if (bad) continue;
                        // (from below up to the foe: the hill is before the camera)
                        float rise = (line[16] - line[6]) / length;
                        if (MathF.Abs(rise) < slope.Least || MathF.Abs(rise) > slope.Most || slope.Least > 0.1f && rise < 0f) continue;
                        if (wet)
                        {
                            // The sea or a lake within a few steps behind the foe
                            int water = 0;
                            for (int i = 1; i <= 8; i++)
                            {
                                var p = foe + dir * (2f + i * 3f);
                                if (ground.WaterAt(p.X, p.Y) is { } w && (H(p.X, p.Y) ?? -999f) < w - 0.2) water++;
                            }
                            if (water < 5) continue;
                        }
                        float bumps = 0f;
                        for (int i = 1; i < line.Count - 1; i++) bumps += MathF.Abs(line[i - 1] + line[i + 1] - 2f * line[i]);
                        good++;
                        float score = rough + bumps * 2f + (name == "night" ? MathF.Abs(x + 100f) * 0.0005f : 0f) - MathF.Min(room, 24f) * 0.02f - sky * 1.5f;
                        if (score >= bestScore) continue;
                        bestScore = score;
                        best = new LandSite(name, own, foe, y0, hour);
                        told = $"  site {name}: near {marker.Name} ({area}), own ({own.X:0.0}, {line[6]:0.0}, {own.Y:0.0}), foe ({foe.X:0.0}, {line[16]:0.0}, {foe.Y:0.0}), rising {rise * 100:0} in 100, {MathF.Abs(rough) / 21 * 100:0} across, {room:0} m to the nearest tree or wall";
                    }
                }
        }
        Console.WriteLine(best == null ? $"!! no place for {name} ({asked} lines asked)" : $"{told}; {good} of {asked} lines asked would do");
        return best;
    }

    /// <summary>The game's own open map loaded round a site (its chunks, its trees, its light) and the battle's scene made on it.</summary>
    LandScene Settle(LandSite site, string mine, string foe, LandSizes sizes = LandSizes.Field, float? length = null)
    {
        var a = new LandBody(mine, sizes);
        var b = new LandBody(foe, sizes);
        var middle = (site.Own + site.Foe) * 0.5f;
        var line = Vector2.Normalize(site.Own - site.Foe);
        float half = (length ?? Math.Clamp(4.7f + 1.15f * (a.Metres + b.Metres), 6f, 13f)) / 2f;
        var land = new LandGround(landMap.Ground, middle + line * half, middle - line * half, site.Y);
        var scene = new LandScene(land, a, b);
        if (landAt != site)
        {
            landAt = site;
            var stand = OpenPos.FromMetres(land.Own.X, land.Own.Y, land.Own.Z);
            PutInLab(landMap, stand, scene.Mine.HomeYaw * 180 / MathF.PI, scene.Mine.HomeYaw * 180 / MathF.PI);
            landRenderer = game.OpenRenderer;
            landScene0 = engine.OpenSceneShown;
        }
        landRenderer.Guest = scene;
        landWalk = GrownMotion.For(CharacterModels.Get(game.OpenPlayerLook, game.RenderContext.Shaders), scene.Mine.HomeYaw);
        landFigures.Clear();
        trainerIn = true;
        trainerEmote = Emote.None;
        landTime += 40f;
        StandTheTrainer(scene);
        return scene;
    }

    LandSite landAt;
    float landTime = 100f;

    /// <summary>Where the trainer stands in a battle: behind their Pokémon and to its left, clear of the menu's shot.</summary>
    static Vector3 TrainerSpot(LandScene s)
    {
        var p = s.Land.Middle + s.Land.Way(new Vector3(-0.95f - 0.55f * s.Mine.Metres, 0f, s.Land.Length / 2f + 0.15f + 0.3f * s.Mine.Reach));
        return s.Land.Stand(p.X, p.Z);
    }

    void StandTheTrainer(LandScene s)
    {
        trainerFeet = TrainerSpot(s);
        trainerYaw = MathF.Atan2(s.Foe.Home.X - trainerFeet.X, s.Foe.Home.Z - trainerFeet.Z);
        for (int i = 0; i < 30; i++) landWalk.Step(1f / 30f, Vector2.Zero, trainerYaw);
    }

    // ------------------------------------------------------------------ the cameras

    enum LandShot { Menu, MenuLeft, MenuRight, Track, Attacker, Target, Critical, Behind, Wide, Facing }

    /// <summary>A shot worked out in the battle's own space and let down onto the land.</summary>
    static (Vector3 Eye, Vector3 Target, float Lens) ShotOf(LandScene s, LandShot kind, LandBody at = null, float turned = 0f)
    {
        var land = s.Land;
        var mine = s.Mine;
        var foe = s.Foe;
        float half = land.Length / 2f;
        Vector3 W(Vector3 eyeOver, Vector3 from) => from + land.Way(eyeOver);
        Vector3 eye, target;
        float lens = 40f;
        switch (kind)
        {
            case LandShot.Menu or LandShot.MenuLeft or LandShot.MenuRight:
            {
                // Over the trainer's shoulder, the whole line before it; the stick swings it about the line's near third
                float yaw = turned + (kind == LandShot.MenuLeft ? -0.95f : kind == LandShot.MenuRight ? 1.05f : 0f);
                var pivot = Vector3.Lerp(mine.Home, foe.Home, 0.42f) + Vector3.UnitY * (0.35f * mine.Metres + 0.2f);
                var arm = new Vector3(0.95f + 0.3f * mine.Metres, 1.15f + 0.6f * mine.Metres, half + 2.9f + 1.45f * mine.Metres);
                eye = W(Vector3.Transform(arm, Matrix4x4.CreateRotationY(yaw)), pivot);
                // (looked at a little under the line, so the two stand over the boxes)
                target = pivot + Vector3.UnitY * (0.2f * foe.Metres - 0.35f);
                lens = 40f;
                break;
            }
            case LandShot.Track:
            {
                // From the side, both in the picture and as near as that allows
                var a = mine.Feet;
                var b = foe.Feet;
                float apart = Vector3.Distance(new Vector3(a.X, 0, a.Z), new Vector3(b.X, 0, b.Z)) + (mine.Reach + foe.Reach) * 0.9f;
                var mid = (a + b) * 0.5f;
                // (as tall a picture as whoever is in the air needs)
                float low = MathF.Min(land.Height(a.X, a.Z), land.Height(b.X, b.Z)), high = MathF.Max(low + 0.8f, MathF.Max(a.Y + mine.Metres, b.Y + foe.Metres));
                mid.Y = (low + high) * 0.5f;
                float away = 1.7f + MathF.Max(apart * 0.86f, (high - low) * 1.75f) + 0.35f * MathF.Max(mine.Metres, foe.Metres);
                eye = W(new Vector3(away, 0.5f + 0.16f * away, away * 0.34f), mid);
                // (from the line's other side where a wall stands on this one)
                var other = W(new Vector3(-away, 0.5f + 0.16f * away, away * 0.34f), mid);
                if (Vector3.Distance(land.LetDown(eye, mid).Eye, mid) < Vector3.Distance(land.LetDown(other, mid).Eye, mid) * 0.9f) eye = other;
                target = mid;
                lens = 38f;
                break;
            }
            case LandShot.Attacker:
            {
                var b = at ?? mine;
                var towards = b == mine ? -1f : 1f;
                var mid = b.Feet + Vector3.UnitY * b.Metres * 0.5f;
                mid.Y = MathF.Max(mid.Y, land.Height(mid.X, mid.Z) + 0.3f * b.Metres);
                eye = W(new Vector3(2.1f + 1.5f * b.Metres, 0.5f + 0.3f * b.Metres, towards * (1.7f + 1.3f * b.Metres)), mid);
                target = mid;
                break;
            }
            case LandShot.Target or LandShot.Critical:
            {
                var b = at ?? foe;
                float near = kind == LandShot.Critical ? 0.72f : 1f, towards = b == mine ? -1f : 1f;
                var mid = b.Feet + Vector3.UnitY * b.Metres * 0.5f;
                mid.Y = MathF.Max(mid.Y, land.Height(mid.X, mid.Z) + 0.3f * b.Metres);
                eye = W(new Vector3((1.9f + 1.5f * b.Metres) * near * (kind == LandShot.Critical ? -1f : 1f), kind == LandShot.Critical ? 0.05f : 0.5f + 0.35f * b.Metres, towards * (2.6f + 1.9f * b.Metres) * near), mid);
                target = mid;
                lens = kind == LandShot.Critical ? 46f : 40f;
                break;
            }
            case LandShot.Behind:
            {
                // The field's own camera, left where the walk had it: behind the player, 5.5 m and 16 degrees, a lens of 50
                var stand = TrainerSpot(s);
                var ahead = foe.Home - stand;
                ahead.Y = 0f;
                ahead = Vector3.Normalize(ahead);
                target = stand + Vector3.UnitY * (float)OrbitCamera.Above;
                float pitch = (float)(OrbitCamera.PitchDegrees * Math.PI / 180);
                eye = target - ahead * (float)OrbitCamera.Back * MathF.Cos(pitch) + Vector3.UnitY * (float)OrbitCamera.Back * MathF.Sin(pitch);
                lens = (float)OrbitCamera.LensDegrees;
                break;
            }
            case LandShot.Facing:
                // From past the foe, looking back at what comes over both
                target = Vector3.Lerp(mine.Home, foe.Home, 0.35f) + Vector3.UnitY * 1.1f;
                eye = target + land.Way(new Vector3(4.6f, 1.3f, -half - 5.5f));
                lens = 46f;
                break;
            default:
                target = (mine.Home + foe.Home) * 0.5f + Vector3.UnitY;
                eye = W(new Vector3(half * 1.5f + 4f, 6.5f, half + 5f), target);
                lens = 46f;
                break;
        }
        var (down, on) = land.LetDown(eye, target);
        return (down, on, lens);
    }

    // ------------------------------------------------------------------ a frame

    /// <summary>A frame of the prototype through the open renderer's own passes, composited into the game's virtual screen with the battle's boxes if there is one.</summary>
    void LandFrame(LandScene s, (Vector3 Eye, Vector3 Target, float Lens) camera, float hour, BattleEngine battle = null, string caption = null)
    {
        var pose = new CharacterPose { Time = s.Time, Blink = s.Time % 3.7f < 0.12f };
        landWalk.Fill(ref pose);
        if (trainerEmoteTime >= 0f && trainerEmote != Emote.None)
        {
            pose.Emote = trainerEmote;
            pose.EmoteTime = MathF.Min(trainerEmoteTime, CharacterAnimation.Duration(trainerEmote) - 0.001f);
        }
        float shake = Accessibility.ReduceMotion ? 0f : Math.Clamp(s.Fx.Shake + s.WorldFx.Shake, 0f, 1.2f);
        if (shake > 0f)
        {
            var off = new Vector3(MathF.Sin(s.Time * 71f), MathF.Sin(s.Time * 83f + 1f), MathF.Sin(s.Time * 59f + 2f)) * 0.09f * shake;
            camera.Eye += off;
            camera.Target += off * 0.7f;
        }
        var walkers = s.Bodies.Where(b => !b.Hidden).Select(b => b.Feet).Append(trainerFeet).Take(8).ToList();
        var scene = landScene0 with
        {
            Feet = trainerFeet, Yaw = landWalk.Yaw, Pose = pose, Look = trainerIn ? game.OpenPlayerLook : null,
            Eye = camera.Eye, Target = camera.Target, Lens = camera.Lens, Hour = hour, Time = s.Time,
            Weather = FieldWeather.Clear, Figures = landFigures.ToList(), Walkers = walkers, Swimming = false, Mount = null, RiderRoot = null, Bike = null, CaveShare = 0f, PlayerBubble = null
        };
        FrameClock.Fixed = ++tick / 60.0;
        // The undergrowth is the picture's alone, and a bush hides a Lechonk: none is drawn where the two fight
        foreach (var chunk in landRenderer.Stream.Ready)
            if (chunk.Clutter is List<OpenClutterPiece> { Count: > 0 } strewn)
                strewn.RemoveAll(p =>
                {
                    var local = s.Land.Local(p.At);
                    return new Vector2(local.X, MathF.Max(0f, MathF.Abs(local.Z) - s.Land.Length / 2f)).Length() < 4.5f;
                });
        landRenderer.Render(scene);
        Raylib.BeginTextureMode(game.VirtualScreen);
        Raylib.ClearBackground(Color.Black);
        Rlgl.ColorMask(true, true, true, false);
        Raylib.BeginMode2D(new Camera2D { Zoom = GameEngine.RenderScale });
        landRenderer.DrawToScreen(GameEngine.VirtualWidth, GameEngine.VirtualHeight);
        float flash = MathF.Max(landFlash, MathF.Max(s.Fx.Flash, s.WorldFx.Flash));
        if (flash > 0.004f)
            Raylib.DrawRectangle(0, 0, GameEngine.VirtualWidth, GameEngine.VirtualHeight, (landFlash >= flash ? Color.White : s.Fx.Flash >= flash ? s.Fx.FlashColor : s.WorldFx.FlashColor) with { A = (byte)(255 * flash) });
        battle?.Draw(GameEngine.VirtualWidth, GameEngine.VirtualHeight);
        if (caption != null)
        {
            float w = UiFonts.Measure(caption, 30, UiWeight.Black) + 56;
            UiShapes.Fill(new Rectangle((GameEngine.VirtualWidth - w) / 2f, 24, w, 54), 27, new Color(24, 30, 48, 215));
            UiFonts.DrawCentered(caption, (GameEngine.VirtualWidth - w) / 2f + 28, 51, 30, Color.White, UiWeight.Black);
        }
        Raylib.EndMode2D();
        Rlgl.ColorMask(true, true, true, true);
        Raylib.EndTextureMode();
        Raylib.BeginDrawing();
        Raylib.EndDrawing();
    }

    Image LandImage()
    {
        var img = Raylib.LoadImageFromTexture(game.VirtualScreen.Texture);
        Raylib.ImageFlipVertical(ref img);
        if (!native4K) Raylib.ImageResize(ref img, GameEngine.VirtualWidth, GameEngine.VirtualHeight);
        return img;
    }

    void LandShoot(string name, LandScene s, (Vector3, Vector3, float) camera, float hour, BattleEngine battle = null, string caption = null)
    {
        if (!Wanted(name)) return;
        // (a few frames first: the grass parting, the far shadow map and the figures' looks settle)
        for (int i = 0; i < 6; i++) LandFrame(s, camera, hour, battle, caption);
        Save(LandImage(), name);
        Console.WriteLine($"  {name}: the two {s.Land.Length:0.0} m apart, {s.Mine.Look} {s.Mine.Metres:0.00} m at {s.Mine.Feet.Y:0.0}, {s.Foe.Look} {s.Foe.Metres:0.00} m at {s.Foe.Feet.Y:0.0}, {s.Quads} quads");
    }

    /// <summary>Several pictures on one sheet, each with its words over it.</summary>
    void LandSheet(string name, List<(Image Img, string Label)> cells, int columns = 2)
    {
        int w = GameEngine.VirtualWidth / 2, h = GameEngine.VirtualHeight / 2, rows = (cells.Count + columns - 1) / columns, bar = 44;
        var board = Raylib.GenImageColor(columns * w + (columns + 1) * 8, rows * (h + bar) + 8, new Color(24, 26, 34, 255));
        for (int i = 0; i < cells.Count; i++)
        {
            var img = cells[i].Img;
            Raylib.ImageResize(ref img, w, h);
            int x = 8 + i % columns * (w + 8), y = i / columns * (h + bar);
            Raylib.ImageDrawText(ref board, cells[i].Label, x + 6, y + 12, 20, Color.White);
            Raylib.ImageDraw(ref board, img, new Rectangle(0, 0, w, h), new Rectangle(x, y + bar, w, h), Color.White);
            Raylib.UnloadImage(img);
        }
        Save(board, name);
    }

    // ------------------------------------------------------------------ decision 2: how big

    void LandSizesBoards(LandSite site)
    {
        foreach (var (pair, mine, foe) in new[] { ("small", "Joltik", "Lechonk"), ("large", "Pikachu", "Wailord") })
        {
            if (!Wanted($"ip01_sizes_{pair}")) continue;
            var cells = new List<(Image, string)>();
            foreach (var (sizes, words) in new[] { (LandSizes.Field, "(a) THE FIELD'S SIZE: true, held between 0.6 m and 5 m"), (LandSizes.True, "(b) THE TRUE SIZE, whatever it is"), (LandSizes.One, "(c) ALL NEAR ONE SIZE, as on the stage") })
            {
                var s = Settle(site, mine, foe, sizes, sizes == LandSizes.True && pair == "large" ? 17f : null);
                s.Begin(landTime);
                var camera = ShotOf(s, LandShot.Menu);
                for (int i = 0; i < 6; i++) LandFrame(s, camera, site.Hour);
                cells.Add((LandImage(), $"{words}: {mine} {s.Mine.Metres:0.0#} m, {foe} {s.Foe.Metres:0.0#} m"));
            }
            LandSheet($"ip01_sizes_{pair}", cells);
        }
    }

    // ------------------------------------------------------------------ decisions 3, 4 and 5

    BattleEngine LandBattle(string mine, string foe, string[] moves, string[] foes, int level, int foeLevel, uint seed)
    {
        var a = new Pokemon(PokemonDatabase.Get(mine)!, level);
        var b = new Pokemon(PokemonDatabase.Get(foe)!, foeLevel);
        a.Moves.Clear();
        b.Moves.Clear();
        foreach (var m in moves) a.Moves.Add(new Move(MoveDatabase.Get(m)!));
        foreach (var m in foes) b.Moves.Add(new Move(MoveDatabase.Get(m)!));
        var team = new Party();
        team.Add(a);
        var chance = new BattleRandom(seed);
        return new BattleEngine(new BattleSetup { PlayerParty = team, Inventory = inventory, Pokedex = pokedex, WildPokemon = new List<Pokemon> { b }, Random = chance });
    }

    /// <summary>A battle of today's engine read on to its menu, so that a picture has today's boxes over the land.</summary>
    static BattleEngine AtMenu(BattleEngine b)
    {
        for (int i = 0; i < 1200 && b.HUD.MenuState != BattleMenuState.Main; i++)
        {
            b.Update(1f / 60f);
            if (i % 40 == 39 && b.IsWaitingForConfirm) b.ConfirmMessage();
        }
        for (int i = 0; i < 90; i++) b.Update(1f / 60f);
        return b;
    }

    void LandTrainerAndCompany(LandSite site, LandSite night)
    {
        if (Wanted("ip02"))
        {
            var s = Settle(site, "Sprigatito", "Lechonk");
            var b = AtMenu(LandBattle("Sprigatito", "Lechonk", new[] { "Tackle", "Magical Leaf", "Seed Bomb", "Swords Dance" }, new[] { "Tackle" }, 24, 20, 7));
            s.Begin(landTime);
            LandShoot("ip02a_trainer_in_the_picture", s, ShotOf(s, LandShot.Menu), site.Hour, b);
            trainerIn = false;
            LandShoot("ip02b_nobody_but_the_pokemon", s, ShotOf(s, LandShot.Menu), site.Hour, b);
            trainerIn = true;
        }
        if (Wanted("ip02c_menu_at_night"))
        {
            var s = Settle(night, "Fuecoco", "Houndour");
            s.Begin(landTime);
            LandShoot("ip02c_menu_at_night", s, ShotOf(s, LandShot.Menu), night.Hour, AtMenu(LandBattle("Fuecoco", "Houndour", new[] { "Flamethrower", "Tackle" }, new[] { "Tackle" }, 24, 22, 7)));
        }
        if (Wanted("ip04"))
        {
            var s = Settle(site, "Sprigatito", "Lechonk");
            s.Begin(landTime);
            // Two students who stopped to look, and the wild ones that drew back
            void Person(string key, string look, float x, float z)
            {
                var p = s.Land.Middle + s.Land.Way(new Vector3(x, 0, z));
                p = s.Land.Stand(p.X, p.Z);
                landFigures.Add(new OpenFigure(OpenFigureKind.Person, key, CharacterStyle.InKit(look, CharacterKit.Grown), p, MathF.Atan2(s.Land.Middle.X - p.X, s.Land.Middle.Z - p.Z)));
            }
            void Wild(string key, string species, float x, float z)
            {
                var p = s.Land.Middle + s.Land.Way(new Vector3(x, 0, z));
                p = s.Land.Stand(p.X, p.Z);
                landFigures.Add(new OpenFigure(OpenFigureKind.Pokemon, key, species, p, MathF.Atan2(p.X - s.Land.Middle.X, p.Z - s.Land.Middle.Z) + 0.5f, Height: PokemonDatabase.Get(species)!.Height));
            }
            Person("onlooker_1", "YOUNGSTER", -6.4f, -4.2f);
            Person("onlooker_2", "LASS", -7.6f, -3.0f);
            Wild("wild_1", "Lechonk", 5.5f, -10.5f);
            Wild("wild_2", "Lechonk", 7.4f, -12f);
            Wild("wild_3", "Fletchling", 2.2f, -13f);
            for (int i = 0; i < 400 && landFigures.Any(f => f.Kind == OpenFigureKind.Person && CharacterModels.TryGet(f.Look, game.RenderContext.Shaders) == null); i++) Thread.Sleep(50);
            foreach (var f in landFigures.Where(f => f.Kind == OpenFigureKind.Pokemon)) PokemonModels.Get(f.Look);
            foreach (var f in landFigures.Where(f => f.Kind == OpenFigureKind.Person)) CharacterModels.Get(f.Look, game.RenderContext.Shaders);
            var act = new LandAct(s, "Tackle", BattleSide.Player, 5);
            PlayAct(s, act, act.Lead - 0.3f);
            LandShoot("ip04_the_world_goes_on", s, ShotOf(s, LandShot.Menu), site.Hour);
            landFigures.Clear();
        }
    }

    // ------------------------------------------------------------------ decision 6: the cameras

    void LandCameras(LandSite meadow, LandSite hillside)
    {
        foreach (var (name, site) in new[] { ("meadow", meadow), ("hillside", hillside) })
        {
            if (!Wanted($"ip05_cameras_{name}")) continue;
            var cells = new List<(Image, string)>();
            var s = Settle(site, "Lycanroc", "Mudbray");
            var act = new LandAct(s, "Tackle", BattleSide.Player, 5);
            void Cell(LandShot kind, float? at, string words)
            {
                s.Begin(landTime);
                if (at is { } t) PlayAct(s, act, t);
                var camera = ShotOf(s, kind);
                for (int i = 0; i < 6; i++) LandFrame(s, camera, site.Hour);
                cells.Add((LandImage(), words));
            }
            Cell(LandShot.Menu, null, "(a) THE DIRECTOR at the menu: over the shoulder");
            Cell(LandShot.Behind, null, "(b) BEHIND THE PLAYER, all the time");
            Cell(LandShot.Track, act.Lead - 0.42f, "(a) the attacker, on its way");
            Cell(LandShot.Behind, act.Lead - 0.42f, "(b) the same moment");
            Cell(LandShot.Critical, act.Lead + 0.05f, "(a) a critical hit: low and close");
            Cell(LandShot.Behind, act.Lead + 0.05f, "(b) the same moment");
            Cell(LandShot.MenuLeft, null, "(a) the menu turned by the stick, to the left");
            Cell(LandShot.MenuRight, null, "(a) the menu turned by the stick, to the right");
            LandSheet($"ip05_cameras_{name}", cells);
        }
    }

    // ------------------------------------------------------------------ the stage of today, for the comparison

    void LandToday(LandSite site)
    {
        if (!Wanted("ip06_today_beside_it")) return;
        var b = AtMenu(LandBattle("Sprigatito", "Lechonk", new[] { "Tackle", "Magical Leaf", "Seed Bomb", "Swords Dance" }, new[] { "Tackle" }, 24, 20, 7));
        game.BattleRenderer.SetArena(BattleArena.Grass);
        var cells = new List<(Image, string)>();
        for (int i = 0; i < 90; i++)
        {
            b.Update(1f / 60f);
            game.BattleRenderer.Render(b);
        }
        Raylib.BeginTextureMode(game.VirtualScreen);
        Raylib.ClearBackground(Color.Black);
        Rlgl.ColorMask(true, true, true, false);
        Raylib.BeginMode2D(new Camera2D { Zoom = GameEngine.RenderScale });
        game.BattleRenderer.DrawField(b, GameEngine.VirtualWidth, GameEngine.VirtualHeight);
        b.Draw(GameEngine.VirtualWidth, GameEngine.VirtualHeight);
        Raylib.EndMode2D();
        Rlgl.ColorMask(true, true, true, true);
        Raylib.EndTextureMode();
        cells.Add((LandImage(), "TODAY: another screen, the stage"));
        var s = Settle(site, "Sprigatito", "Lechonk");
        s.Begin(landTime);
        for (int i = 0; i < 6; i++) LandFrame(s, ShotOf(s, LandShot.Menu), site.Hour, b);
        cells.Add((LandImage(), "ON THE LAND: where the Lechonk was met"));
        LandSheet("ip06_today_beside_it", cells);
    }

    // ------------------------------------------------------------------ the moves

    /// <summary>An act at a moment, with its recipe at the age that moment gives it.</summary>
    static void PlayAct(LandScene s, LandAct act, float t, bool critical = false)
    {
        act.Apply(t);
        float age = act.CueAge(t);
        if (age < 0f || age >= BattleAnimator.EffectTime) return;
        var data = MoveDatabase.Get(act.Move)!;
        var other = act.User == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
        var cue = new EffectCue
        {
            Kind = CueKind.Move, Move = act.Move, Type = data.Type, Category = data.Category, FromSide = act.User,
            ToSide = act.Way == LandWay.Self ? act.User : other, Critical = critical, Seed = act.Seed * 7919, Age = age
        };
        Recipe(s, act, cue);
    }

    /// <summary>
    /// A move's own recipe, unchanged, run in the battle's own space from where the two bodies are; and its light over the
    /// land. (Surf's own small wave gives way to the one that comes over the meadow; its burst is kept.)
    /// </summary>
    static void Recipe(LandScene s, LandAct act, EffectCue cue)
    {
        s.Dark = StageLight.Compose(s.Dark, StageLights.Table.TryGetValue(cue.Move, out var light) ? light.Scaled(PokemonPlatinumEngine.Graphics.Fx.Envelope(cue.Age, 0f, StageLights.InTime, BattleAnimator.EffectTime - StageLights.OutTime, BattleAnimator.EffectTime)) : StageLight.None);
        if (act?.Way == LandWay.Call && cue.Age < BattleAnimator.ImpactTime) return;
        MoveFx.Play(cue, s.Places(), s.Fx);
    }

    void LandMove(string name, string move, LandSite site, string mine, string foe, LandWay? way = null)
    {
        if (!Wanted(name)) return;
        var s = Settle(site, mine, foe);
        var act = new LandAct(s, move, BattleSide.Player, 5, way);
        var data = MoveDatabase.Get(move)!;
        // Four moments: on its way, just before, as it lands, and what is left
        (float At, LandShot Shot, string Words)[] moments = act.Way switch
        {
            LandWay.Stage => new[] { (0.1f, LandShot.Track, "0.10 s"), (0.3f, LandShot.Track, "the lunge"), (0.4f, LandShot.Track, "the blow lands"), (0.8f, LandShot.Track, "after") },
            LandWay.Self => new[] { (0.2f, LandShot.Attacker, "it begins"), (0.55f, LandShot.Attacker, "the effect's own moment"), (0.9f, LandShot.Menu, "from the menu's shot"), (1.35f, LandShot.Attacker, "after") },
            LandWay.Burrow => new[] { (0.34f, LandShot.Attacker, "into the land"), (act.Lead - 0.3f, LandShot.Track, "the ridge runs"), (act.Lead + 0.14f, LandShot.Target, "out under the foe"), (act.Lead + 1.2f, LandShot.Track, "what is left") },
            LandWay.Call => new[] { (0.55f, LandShot.Facing, "it comes from behind the user"), (act.Lead - 0.52f, LandShot.Facing, "the user rides it"), (act.Lead + 0.02f, LandShot.Wide, "it lands"), (act.Lead + 1.1f, LandShot.Track, "what is left") },
            LandWay.Quake => new[] { (0.4f, LandShot.Track, "it leaps"), (act.Lead + 0.1f, LandShot.Track, "it lands"), (act.Lead + 0.5f, LandShot.Wide, "the rings run over the hill"), (act.Lead + 1.1f, LandShot.Track, "what is left") },
            LandWay.Darts => new[] { (0.3f, LandShot.Attacker, "on the horns"), (act.Lead - 0.28f, LandShot.Menu, "in flight"), (act.Lead + 0.06f, LandShot.Target, "one after the other"), (act.Lead + 0.5f, LandShot.Track, "home again") },
            LandWay.ThreeFists => new[] { (act.Lead - 0.9f, LandShot.Track, "the run"), (act.Lead - 0.47f, LandShot.Target, "the first"), (act.Lead - 0.2f, LandShot.Target, "the second"), (act.Lead + 0.08f, LandShot.Critical, "the third") },
            LandWay.Outrage => new[] { (act.Lead - 0.3f, LandShot.Track, "the run"), (act.Lead + 0.06f, LandShot.Target, "the first blow"), (act.Lead + 0.4f, LandShot.Track, "from the other side"), (act.Lead + 0.72f, LandShot.Critical, "the last") },
            _ => new[] { (act.Lead * 0.55f, act.Way is LandWay.Shoot or LandWay.Bouquet or LandWay.Coins ? LandShot.Attacker : LandShot.Track, "on its way"), (act.Lead - 0.12f, LandShot.Track, "just before"), (act.Lead + 0.08f, LandShot.Target, "the blow lands"), (act.Lead + 0.75f, LandShot.Track, "what is left") }
        };
        var cells = new List<(Image, string)>();
        int most = 0;
        foreach (var (at, shot, words) in moments)
        {
            s.Begin(landTime + at);
            PlayAct(s, act, at);
            if (at < 1.2f) (trainerEmote, trainerEmoteTime) = (Emote.Point, at + 0.25f);
            else trainerEmote = Emote.None;
            var camera = ShotOf(s, shot);
            for (int i = 0; i < 5; i++) LandFrame(s, camera, site.Hour);
            most = Math.Max(most, s.Quads);
            cells.Add((LandImage(), $"{move}  {at:0.00} s  {words}"));
        }
        trainerEmote = Emote.None;
        LandSheet(name, cells);
        Console.WriteLine($"  {name}: {act.Way} ({(data.MakesContact ? "contact" : "no contact")}) on the {site.Name}, {s.Land.Length:0.0} m, the blow at {act.Lead:0.00} s and over at {act.End:0.00} s (the stage's: 0.35 s and 1.30 s), {most} quads at most");
    }
}
