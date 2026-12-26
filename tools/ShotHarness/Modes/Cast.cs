partial class Harness
{
    // ---------------------------------------------------------------- the character table's looks (plan 11 · C2 to C6)

    /// <summary>
    /// The named cast who battle, each stood on the platform as a Leader, a Commander, the Elite Four, the Champion, a
    /// Frontier Brain or a partner met again at the Battleground is: as themselves (plan 11 · C5, C6).
    /// </summary>
    static readonly string[] CastInBattle =
    {
        "roark", "gardenia", "fantina", "maylene", "crasher_wake", "mars", "jupiter",
        "saturn", "byron", "candice", "volkner", "aaron", "bertha", "flint", "lucian", "cynthia",
        "riley", "marley", "buck", "palmer", "thorton", "argenta", "darach", "dahlia"
    };

    // cast [look ...]: every look of the character table as a turntable (front, three-quarter, side and back), twenty
    // to a board (56_cast_NN), or only the looks named; then a trainer battle against each of the named cast who
    // battle, or each look named, stood as that look (57_cast_battle_<look>). Not part of "all"
    public void CastMode()
    {
        var named = args.Skip(2).Select(n => n.ToLowerInvariant()).ToArray();
        var looks = named.Length > 0 ? named : CharacterStyles.Default.Names.OrderBy(n => n, StringComparer.Ordinal).ToArray();
        var context = game.RenderContext;
        var pose = new CharacterPose { Time = 0.4f, Expression = Expression.Neutral };
        const int ViewW = 170, ViewH = 250, Label = 34, Columns = 4, Rows = 5;
        float[] yaws = { 0f, 0.65f, MathF.PI / 2f, MathF.PI };
        int cellW = ViewW * yaws.Length, cellH = ViewH + Label;
        for (int page = 0; page * Columns * Rows < looks.Length; page++)
        {
            string name = $"56_cast_{page + 1:D2}";
            if (!Wanted(name)) continue;
            var board = Raylib.GenImageColor(cellW * Columns, cellH * Rows, new Color(206, 218, 232, 255));
            for (int i = 0; i < Columns * Rows && page * Columns * Rows + i < looks.Length; i++)
            {
                string look = looks[page * Columns * Rows + i];
                int x = i % Columns * cellW, y = i / Columns * cellH;
                var views = CharacterStudio.Turntable(context, look, yaws, ViewW, ViewH, pose, 1.7f, 0.7f);
                Raylib.ImageDraw(ref board, views, new Rectangle(0, 0, views.Width, views.Height), new Rectangle(x, y + Label, cellW, ViewH), Color.White);
                Raylib.UnloadImage(views);
                Raylib.ImageDrawRectangle(ref board, x, y, cellW, Label, new Color(52, 64, 96, 255));
                Raylib.ImageDrawText(ref board, look, x + 12, y + 7, 20, Color.White);
            }
            Save(board, name);
            // A board's twenty rigs are let go before the next's, or the whole table is held at once
            CharacterModels.Trim(new[] { PlayerIdentity.Character });
        }

        // Given looks, each also turning large, eight ways round, where its clothes can be judged (56_cast_large_<look>)
        foreach (string look in named)
        {
            string name = $"56_cast_large_{look}";
            if (!Wanted(name)) continue;
            float[] round = Enumerable.Range(0, 8).Select(k => k * MathF.PI / 4f).ToArray();
            // A grown body stands half as tall again
            bool grown = CharacterStyle.For(look).Kit == PokemonPlatinumEngine.Data.CharacterKit.Grown;
            var views = CharacterStudio.Turntable(context, look, round, 420, 640, pose, grown ? 1.95f : 1.25f, grown ? 0.94f : 0.62f);
            Save(views, name);
            // Its head alone, from the front, the three-quarter and the side, where a face, a brow and a hairline are judged
            if (grown)
            {
                const int Head = 520;
                var heads = Raylib.GenImageColor(Head * 4, Head, new Color(206, 218, 232, 255));
                var target = Raylib.LoadRenderTexture(Head * 2, Head * 2);
                var rig = CharacterModels.Get(look, context.Shaders);
                float[] turns = { 0f, 0.6f, MathF.PI / 2f, 2.4f };
                for (int i = 0; i < turns.Length; i++)
                {
                    CharacterStudio.RenderBust(context, rig, target, pose, turns[i]);
                    var one = Raylib.LoadImageFromTexture(target.Texture);
                    Raylib.ImageFlipVertical(ref one);
                    Raylib.ImageDraw(ref heads, one, new Rectangle(0, 0, one.Width, one.Height), new Rectangle(i * Head, 0, Head, Head), Color.White);
                    Raylib.UnloadImage(one);
                }
                Raylib.UnloadRenderTexture(target);
                Save(heads, $"56_cast_head_{look}");
            }
        }

        foreach (string look in named.Length > 0 ? named : CastInBattle)
        {
            string name = $"57_cast_battle_{look}";
            if (!Wanted(name)) continue;
            var trainer = new Trainer { Name = look, TrainerClass = "Leader", Look = look };
            trainer.Party.Add(new Pokemon(PokemonDatabase.Get("Geodude")!, 12));
            var b = StartBattle("", 0, trainer);
            Skip(130 / 60.0);
            Shot(name);
            game.State = GameState.Overworld;
        }
    }
}
