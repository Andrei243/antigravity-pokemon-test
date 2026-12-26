using PokemonPlatinumEngine.OpenWorld;

// How steadily people move in an open map (not part of `all`; 2026-12-26, "as if they had Parkinson's"): the player walked
// and run by the stick at Cabo Poco, first on even frames and then on a display's uneven ones, and for each what trembles:
// how far each thing stands off the smooth curve through its seven nearest frames, in millimetres or degrees, at worst and
// on the average. With STEADY_SHOTS
// a strip of twelve frames of each gait is saved beside it (steady_<gait>_NN), and the measures of those frames are the
// shots' own. STEADY_AT=<map>:<marker>, STEADY_WAY=<degrees>, STEADY_QUICK=1 the even frames alone.
partial class Harness
{
    internal void SteadyMode()
    {
        string where = Environment.GetEnvironmentVariable("STEADY_AT") ?? "Paldea:cabo_poco_lane";
        var map = engine.OpenMapNamed(where.Split(':')[0])!;
        var marker = map.Marker(where.Split(':')[1])!;
        double degrees = double.Parse(Environment.GetEnvironmentVariable("STEADY_WAY") ?? "0", System.Globalization.CultureInfo.InvariantCulture);
        foreach (bool run in new[] { false, true })
            foreach (int kind in Environment.GetEnvironmentVariable("STEADY_QUICK") != null ? new[] { 0 } : new[] { 0, 1, 2 })
            {
                PutInOpenMap(map, marker.Pos, marker.Yaw);
                game.OpenCamera.Pose(degrees * Math.PI / 180, 0.2, 5.5);
                Frames(90);
                var chance = new Random(5);
                double now = tick / 60.0;
                var kept = new List<(double T, Dictionary<string, Vector3> At)>();
                var way = OrbitCamera.SteerAt(degrees * Math.PI / 180, 0, -1);
                var held = new ActionFrame(run ? ActionFrame.Press(GameAction.Run).Down : 0, 0) { MoveX = (sbyte)Math.Round(way.X * 127), MoveY = (sbyte)Math.Round(way.Z * 127) };
                for (int f = 0; f < 200; f++)
                {
                    // Even; a display's jitter; and a card that misses a refresh now and then
                    double dt = kind switch { 0 => 1 / 60.0, 1 => (1 + 0.25 * (chance.NextDouble() * 2 - 1)) / 60, _ => chance.NextDouble() < 0.3 ? 2 / 60.0 : 1 / 60.0 };
                    now += dt;
                    FrameClock.Fixed = now;
                    InputManager.Feed(held);
                    engine.Update((float)dt);
                    engine.Draw();
                    if (Environment.GetEnvironmentVariable("STEADY_SHOTS") != null && kind == 0 && f >= 120 && f < 132)
                    {
                        var at = game.OpenRenderer!.PlayerOnPicture;
                        ShotCrop($"steady_{(run ? "run" : "walk")}_{f - 120:00}", Math.Clamp((int)(at.X * 1920) - 130, 0, 1660), Math.Clamp((int)(at.Y * 1080) - 330, 0, 700), 260, 380, 1);
                    }
                    if (engine.OpenSceneShown is not { } scene || f < 40) continue;
                    var seen = new Dictionary<string, Vector3>
                    {
                        ["the feet's way"] = scene.Feet, ["the feet's height"] = new(0, scene.Feet.Y, 0), ["the eye from the feet"] = scene.Eye - scene.Feet,
                        ["the yaw (deg)"] = new(scene.Yaw * 57.2958f / 1000f, 0, 0), ["the lean (deg)"] = new(scene.Pose.Lean * 57.2958f / 1000f, 0, 0),
                        ["the run's share"] = new(scene.Pose.RunBlend / 1000f, 0, 0)
                    };
                    if (CharacterModels.TryGet(scene.Look!, game.RenderContext.Shaders) is { } rig)
                    {
                        rig.Animate(scene.Pose);
                        foreach (var (bone, b) in new[] { ("head", HumanBones.Head), ("chest", HumanBones.Chest), ("left hand", HumanBones.HandL), ("right hand", HumanBones.HandR), ("left foot", HumanBones.FootL), ("right foot", HumanBones.FootR), ("root", HumanBones.Root) })
                            seen["bone " + bone] = Vector3.Transform(rig.Skeleton[b].Joint, rig.Skin[b]) * rig.Scale;
                    }
                    foreach (var figure in scene.Figures ?? Array.Empty<PokemonPlatinumEngine.Graphics.OpenWorld.OpenFigure>())
                        if (Vector3.Distance(figure.Feet, scene.Feet) < 30f) seen["figure " + figure.Key] = figure.Feet;
                    kept.Add((now, seen));
                }
                InputManager.Feed(null);
                tick = (int)Math.Ceiling(now * 60) + 1;
                Console.WriteLine($"steady: {(run ? "running" : "walking")}, {(kind == 0 ? "even frames" : kind == 1 ? "uneven frames" : "frames missed")}, gone {Vector3.Distance(kept[0].At["the feet's way"], kept[^1].At["the feet's way"]):0.0} m");
                foreach (string name in kept[0].At.Keys)
                {
                    double worst = 0, sum = 0; int count = 0, at = 0;
                    for (int k = 3; k + 3 < kept.Count; k++)
                    {
                        var six = Enumerable.Range(k - 3, 7).Where(i => i != k && kept[i].At.ContainsKey(name)).ToList();
                        if (six.Count < 6 || !kept[k].At.ContainsKey(name)) continue;
                        // (the value a parabola through the six round it has at its own moment)
                        double off = Vector3.Distance(Parabola(six.Select(i => (kept[i].T - kept[k].T, kept[i].At[name])).ToList()), kept[k].At[name]) * 1000;
                        if (off > worst) (worst, at) = (off, k); sum += off; count++;
                    }
                    if (count > 0 && (worst > 1.5 || !name.StartsWith("figure"))) Console.WriteLine($"    {name}: {sum / count:0.00} on the average, {worst:0.0} at worst (frame {at + 40}{(worst > 60 ? $": {kept[at - 1].At[name]:0.00} to {kept[at].At[name]:0.00} to {kept[at + 1].At[name]:0.00}, the player at {kept[at].At["the feet's way"]:0.00}" : "")})");
                }
            }
    }

    static Vector3 Parabola(List<(double T, Vector3 V)> points)
    {
        double s0 = points.Count, s1 = 0, s2 = 0, s3 = 0, s4 = 0;
        foreach (var (t, _) in points) { s1 += t; s2 += t * t; s3 += t * t * t; s4 += t * t * t * t; }
        double At(Func<Vector3, double> part)
        {
            double y0 = 0, y1 = 0, y2 = 0;
            foreach (var (t, v) in points) { double y = part(v); y0 += y; y1 += y * t; y2 += y * t * t; }
            double det = s0 * (s2 * s4 - s3 * s3) - s1 * (s1 * s4 - s3 * s2) + s2 * (s1 * s3 - s2 * s2);
            return (y0 * (s2 * s4 - s3 * s3) - s1 * (y1 * s4 - s3 * y2) + s2 * (y1 * s3 - s2 * y2)) / det;
        }
        return new((float)At(v => v.X), (float)At(v => v.Y), (float)At(v => v.Z));
    }
}
