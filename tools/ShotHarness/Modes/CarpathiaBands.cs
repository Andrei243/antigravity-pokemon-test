using System;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    /// <summary>
    /// The bands of Carpathia's eight Gym Leaders (plan 46; not part of <c>all</c>; <c>carpathiabands</c>): each Leader's
    /// battle begun from the palace's hall and shot once the band is lit (<c>cpb_&lt;name&gt;</c>), printing the colours and
    /// whose look the portrait is of.
    /// </summary>
    public void CarpathiaBandsMode()
    {
        engine.NewGameRegion = RegionDatabase.Carpathia;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.Dialogue.Close();
        game.LocationSign.Hide();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 80));
        FieldRigs.Patient = true;
        Frames(10);

        foreach (var who in new[] { "valureanu", "stufaru", "chipescu", "stancu", "ghetaru", "lemnaru", "cantarescu", "umbrescu" })
        {
            var record = TrainerDatabase.Get($"carpathia_{who}_b7", "carpathia");
            if (record == null) { Console.WriteLine($"  !! no trainer of {who}"); continue; }
            var trainer = new Trainer { Id = record.Id };
            TrainerDatabase.Fill(trainer, record);
            var met = new NPC { Name = trainer.Name, NpcType = who, TrainerData = trainer };
            At("Voioasa_PalaceHall", 7, 11, Direction.Up);
            game.LocationSign.Hide();
            Frames(20);
            // (the grown bust made first: a band never waits for its rig)
            CharacterModels.Get(CharacterStyle.InKit(CharacterStyles.Default.InBattle(trainer), CharacterKit.Grown), game.RenderContext.Shaders);
            game.StartTrainerBattle(met);
            for (int i = 0; i < 400 && !BandLit(); i++) Frames(1);
            Frames(12);
            if (game.BandRendered == 0) Console.WriteLine($"  !! {record.Id}: the portrait was not rendered by the shot");
            var band = game.Band?.Band;
            Console.WriteLine($"  band of {record.Id}: {game.TransitionKind}, {band?.Class} {band?.Name}, portrait of {game.BandTheirLook}");
            Shot($"cpb_{trainer.Name.ToLowerInvariant()}");
            Frames((int)(SceneTransition.OutSeconds(game.TransitionKind) * 60) + 40);
            game.State = GameState.Overworld;
            Frames(2);
        }
    }
}
