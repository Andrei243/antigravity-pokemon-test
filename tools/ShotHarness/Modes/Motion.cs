/// <summary>
/// The people's motions as strips (style guide, "Characters", "Manners" and "Animation"; not part of <c>all</c>): for each
/// look named, how it stands from in front and the side, its guard before a battle, eight moments of the walk and of the
/// run from the side and from in front, and the throw (<c>58_motion_&lt;look&gt;</c>).
/// </summary>
partial class Harness
{
    public void MotionMode()
    {
        var looks = args.Skip(2).Select(n => n.ToLowerInvariant()).ToArray();
        var context = game.RenderContext;
        const int W = 210, H = 330;
        if (looks.Length == 0) looks = new[] { "player", "dawn", "roark", "cynthia" };
        float side = MathF.PI / 2f, turned = 0.6f;
        var rows = new List<List<(CharacterPose Pose, float Yaw)>>
        {
            new() { (new() { Time = 0.4f }, 0f), (new() { Time = 0.4f }, turned), (new() { Time = 0.4f }, side), (new() { Time = 0.4f }, MathF.PI),
                    (new() { Time = 0.4f, Ready = true }, 0f), (new() { Time = 0.4f, Ready = true }, turned), (new() { Time = 0.4f, Ready = true }, side), (new() { Time = 0.4f, Ready = true }, MathF.PI) }
        };
        foreach (bool run in new[] { false, true })
            foreach (float yaw in new[] { side, turned })
                rows.Add(Enumerable.Range(0, 8).Select(f => (new CharacterPose { Walk = (f + 0.5f) / 8f, WalkBlend = 1f, Running = run, Time = 0.4f }, yaw)).ToList());
        rows.Add(Enumerable.Range(0, 8).Select(f => (new CharacterPose { Ready = true, Time = 0.4f, Emote = Emote.Throw, EmoteTime = 0.06f + f * 0.08f }, turned)).ToList());
        // Standing about (a grown look's alone): the six acts, a word with a hand, and a look to the side
        rows.Add(Enumerable.Range(0, 8).Select(f => (f < 6 ? new CharacterPose { Time = 2.4f, Idle = (IdleAct)(f + 1), IdleShare = 1f }
            : f == 6 ? new CharacterPose { Time = 0.5f, Talking = true } : new CharacterPose { Time = 0.4f, Gaze = new Vector2(0.9f, 0.1f) }, turned)).ToList());
        foreach (string look in looks)
        {
            string name = $"58_motion_{look}";
            if (!Wanted(name)) continue;
            bool grown = CharacterStyle.For(look).Kit == PokemonPlatinumEngine.Data.CharacterKit.Grown;
            if (Environment.GetEnvironmentVariable("MOTION_CLOSE") == "1")
            {
                // The arms close up, where a joint that folds badly is seen: a walk, a run and what the hands do, from two sides
                const int C = 460;
                var near = new List<List<(CharacterPose Pose, float Yaw)>>();
                foreach (bool run in new[] { false, true })
                    foreach (float yaw in new[] { side, -0.6f })
                        near.Add(Enumerable.Range(0, 6).Select(f => (new CharacterPose { Walk = f / 6f, WalkBlend = 1f, Running = run, Time = 0.4f }, yaw)).ToList());
                near.Add(Enumerable.Range(0, 6).Select(f => (new CharacterPose { Time = 2.4f, Idle = (IdleAct)(f + 1), IdleShare = 1f }, f % 2 == 0 ? turned : -turned)).ToList());
                // Every gesture at its middle, every stance, and the skates
                foreach (var some in Enum.GetValues<Emote>().Where(e => e != Emote.None).Chunk(6))
                    near.Add(some.Select(e => (new CharacterPose { Time = 0.4f, Emote = e, EmoteTime = CharacterAnimation.Duration(e) is var d && d < 60f ? d * 0.45f : 0.6f }, turned)).ToList());
                foreach (var some in Enum.GetValues<PokemonPlatinumEngine.Overworld.Stance>().Where(e => e != PokemonPlatinumEngine.Overworld.Stance.Stand).Chunk(6))
                    near.Add(some.Select(e => (new CharacterPose { Time = 0.4f, Stance = e }, turned)).ToList());
                near.Add(Enumerable.Range(0, 6).Select(f => (new CharacterPose { Walk = f / 3f, WalkBlend = 1f, Skating = true, Gliding = true, Time = 0.4f }, turned)).ToList());
                foreach (var some in Enum.GetValues<Riding>().Where(e => e != Riding.None).Chunk(6))
                    near.Add(some.Select(e => (new CharacterPose { Time = 0.4f, Riding = e }, turned)).ToList());
                var close = Raylib.GenImageColor(C * 6, C * near.Count, new Color(206, 218, 232, 255));
                for (int y = 0; y < near.Count; y++)
                    for (int x = 0; x < near[y].Count; x++)
                    {
                        var view = CharacterStudio.Turntable(context, look, new[] { near[y][x].Yaw }, C, C, near[y][x].Pose, grown ? 0.95f : 0.6f, grown ? 1.12f : 0.62f);
                        Raylib.ImageDraw(ref close, view, new Rectangle(0, 0, C, C), new Rectangle(x * C, y * C, C, C), Color.White);
                        Raylib.UnloadImage(view);
                    }
                Save(close, $"58_motion_{look}_close");
            }
            var board = Raylib.GenImageColor(W * 8, H * rows.Count, new Color(206, 218, 232, 255));
            for (int y = 0; y < rows.Count; y++)
                for (int x = 0; x < rows[y].Count; x++)
                {
                    var view = CharacterStudio.Turntable(context, look, new[] { rows[y][x].Yaw }, W, H, rows[y][x].Pose, grown ? 2.05f : 1.4f, grown ? 0.96f : 0.62f);
                    Raylib.ImageDraw(ref board, view, new Rectangle(0, 0, W, H), new Rectangle(x * W, y * H, W, H), Color.White);
                    Raylib.UnloadImage(view);
                }
            Save(board, name);
        }
    }
}
