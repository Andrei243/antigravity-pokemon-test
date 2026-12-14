using System.Collections.Generic;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// A Champion's landing in Carpathia in the whole game with no window (plan 46 · CP19, its second sitting; the chapters'
/// "A Champion crossing from Paldea"): a game begun in Paldea, its Hall of Fame entered, sails on to Carpathia, lands in
/// Pescărușa's Pokémon Center, is sent out onto the quay where Doina waits with her crate of books, and is ridden up to
/// Vatra Nucului, where Mom's evening of the tales plays with the lines that know a Champion. It seeds the dice, so it
/// runs with the recordings, alone.
/// </summary>
[Collection("Recordings")]
public class CarpathiaQuayGameTests
{
    private const float Frame = 1f / 60f;

    [Fact]
    public void AChampionFromPaldeaLandsOnThePortsQuayAndDoinaRidesThemToTheVillage() =>
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Pawmot")!, 70));
            game.Story.CompleteRegion(RegionDatabase.Paldea);
            game.TravelTo(RegionDatabase.Carpathia);
            var places = new List<string>();
            bool sawDoina = false;
            for (int f = 0; f < 60 * 120; f++)
            {
                // A press now and then reads the lines on, as a player would
                InputManager.Feed(f % 12 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
                engine.Update(Frame);
                string here = engine.InOpenField ? "Carpathia" : game.Map.Name;
                if (places.Count == 0 || places[^1] != here) places.Add(here);
                sawDoina |= game.Story.Has("FLAG_CARPATHIA_DOINA_AT_QUAY") && engine.InOpenField;
                if (game.Story.Var("VAR_CARPATHIA_STORY") >= 1 && game.ScriptNow == null && game.State == GameState.Overworld) break;
            }
            InputManager.Feed(null);
            string went = string.Join(" > ", places);
            Assert.Equal(RegionDatabase.Carpathia, engine.Here.Id);
            Assert.True(game.Story.Has("FLAG_CARPATHIA_QUAY_LANDED"), went);
            Assert.True(sawDoina, went);
            Assert.False(game.Story.Has("FLAG_CARPATHIA_DOINA_AT_QUAY"));
            Assert.Contains("Pescarusa_PokemonCenter", places);
            Assert.Contains("Carpathia", places);
            Assert.Equal("VatraNucului_PlayersHouse_1F", game.Map.Name);
            Assert.Equal(1, game.Story.Var("VAR_CARPATHIA_STORY"));
        }, region: RegionDatabase.Paldea);
}
