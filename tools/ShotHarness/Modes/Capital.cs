using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    // ---------------------------------------------------------------- plan 46 · CP24, the capital's second sitting

    /// <summary>
    /// Carpathia's capital, CP24's second sitting (not part of <c>all</c>; <c>capital</c>): the arch's beam and Miezilă's
    /// crescent lit at their markers of the open map from the II-4 watcher's marker, by day and at dusk (<c>cc00</c>,
    /// <c>cc01</c>), and Lavinia's choir screen at its brief, mid-song and its end (<c>cc10</c> to <c>cc12</c>), sung by
    /// its autopilot. It prints the effects lit and the song's tally.
    /// </summary>
    public void CapitalMode()
    {
        engine.NewGameRegion = RegionDatabase.Carpathia;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.Dialogue.Close();
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 40));
        FieldRigs.Patient = true;
        Frames(10);
        var carpathia = engine.OpenMapNamed("Carpathia");
        if (carpathia == null) { Console.WriteLine("!! no open map called Carpathia"); return; }

        // The effects are held, so no moment of their round is waited for
        var life = game.World.Life;
        void Light()
        {
            foreach (var (kind, marker) in new[] { (SceneEffect.Beam, "voioasa_arch"), (SceneEffect.Sparkles, "miezila_crescent") })
            {
                var m = carpathia.Marker(marker)!;
                var pos = OpenVec.Of(m.Pos);
                life.EffectAt(kind, marker, new Vector3((float)pos.X, (float)pos.Y, (float)pos.Z), SceneEffects.Length(kind), hold: true);
            }
        }
        if (carpathia.Marker("second_sun_watch") is { } watch)
        {
            PutInOpenMap(carpathia, watch.Pos, watch.Yaw);
            game.LocationSign.Hide();
            Frames(40);
            Light();
            Frames(30);
            Shot("cc00_arch_beam_and_crescent");
            Console.WriteLine($"  cc00: effects lit {life.EffectCount}, from {watch.Pos}");
            // The same at dusk, the light II-4 holds
            game.World.HeldHour = 19;
            Frames(30);
            Shot("cc01_arch_beam_at_dusk");
            game.World.HeldHour = null;
        }

        // Lavinia's choir, its screen sung by the autopilot
        game.OpenChoir(7);
        game.ChoirScreen.Autopilot = true;
        Frames(20);
        Shot("cc10_choir_brief");
        game.ChoirScreen.Confirm();
        var song = game.ChoirScreen.Song!;
        int guard = 0;
        while (song.Frame < ChoirSong.FrameOf(14) && guard++ < 6000) Frames(1);
        Shot("cc11_choir_mid_song");
        while (game.ChoirScreen.Phase != ChoirPhase.Over && guard++ < 12000) Frames(1);
        Frames(20);
        Shot("cc12_choir_bravo");
        Console.WriteLine($"  choir: {song.Hits} of {song.Song.Count(v => v != null)} on time, passed {song.Passed}");
    }
}
