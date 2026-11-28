using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Battle.Sim.Ai;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;
using Xunit;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// The film desk (plan 43 · LF10): a recording's highlights are its moments' turns; a film is refused where its
/// recording would be; a film watched shows its cuts' lines and runs to where its recording ends with nothing of the
/// game changed; the desk takes up to six cuts. The game's own part shares the dice, the clocks and the input with the
/// whole process, so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class FilmTests
{
    private const float Frame = 1f / 60f;
    private static readonly DateTime Day = new(2026, 11, 28);

    // A trainer's battle on the battle's own screen and menus, and its recording
    private static BattleRecordFile Recorded(uint seed = 20261128)
    {
        var mine = new Party();
        mine.Add(Mon("Monferno", 20, "Ember", "Mach Punch", "Taunt"));
        mine.Add(Mon("Staravia", 18, "Wing Attack", "Quick Attack"));
        var trainer = new Trainer { Id = "film_test", Name = "Tristan", TrainerClass = "Youngster", PrizeMoney = 64, Ai = AiFlags.Basic };
        trainer.Party.Add(Mon("Shinx", 17, "Tackle", "Leer", "Spark"));
        trainer.Party.Add(Mon("Budew", 18, "Absorb", "Stun Spore", "Mega Drain"));
        var battle = new BattleEngine(new BattleSetup
        {
            PlayerParty = mine, Inventory = new Inventory(), Pokedex = new Pokedex(), Trainers = { trainer },
            Random = new BattleRandom(seed), Rules = Ruleset.Platinum, PlayerName = "Lucas"
        });
        Settle(battle);
        for (int turn = 0; turn < 60 && !battle.IsBattleOver; turn++)
        {
            int bench = Enumerable.Range(0, mine.Count).FirstOrDefault(i => !mine.Members[i].IsFainted && battle.PlayerSlots.All(b => b.Pokemon != mine.Members[i]), -1);
            if (battle.IsChoosingReplacement) battle.SelectSwitch(bench);
            else if (turn == 1 && bench >= 0) battle.SelectSwitch(bench);
            else battle.SelectMove(0);
            Settle(battle);
        }
        Assert.True(battle.IsBattleOver);
        return battle.RecordFile(Day)!;
    }

    private static Film Cut(BattleRecordFile file, params int[] turns) => new()
    {
        Title = "Tristan Falls", Song = "sinnoh/jubilife", Made = Day, Battle = file,
        Cuts = turns.Select((t, i) => new FilmCut { Turn = t, Caption = i == 0 ? new List<string> { "feelings:happy", "small:together" } : null }).ToList()
    };

    // Every event of a log, with what each line shows and what lands after it
    private static IEnumerable<BattleEvent> Flat(IEnumerable<BattleEvent> events) =>
        events.SelectMany(e => e is Said said ? said.Shows.Concat(said.OnImpact).Prepend(e) : new[] { e });

    // The texts of every line of a log, in the order the rules said them
    private static IEnumerable<string> Lines(IEnumerable<BattleEvent> events) => events.OfType<Said>().Select(s => s.Text);

    [Fact]
    public void ARecordingsHighlightsAreTheTurnsOfItsMoments()
    {
        var file = Recorded();
        var offered = Highlights.Of(file);
        var turns = Highlights.Turns(file).ToList();

        Assert.NotEmpty(offered);
        Assert.Equal(offered.Select(h => h.Turn).OrderBy(t => t).Distinct(), offered.Select(h => h.Turn));
        Assert.All(offered, h => Assert.True(h.Turn >= 0 && h.Turn <= file.Turns, $"turn {h.Turn} of {file.Turns}"));
        // Every faint of the battle is in a turn offered as a knockout, and no turn without one is
        var fell = turns.Where(t => t.Turn >= 0 && Flat(t.Events).Any(e => e is Fainted)).Select(t => t.Turn).Distinct().ToList();
        Assert.NotEmpty(fell);
        Assert.Equal(fell, offered.Where(h => h.Moments.HasFlag(FilmMoments.KnockOut)).Select(h => h.Turn));
        // The finish is the last turn offered, and only it
        Assert.Equal(offered[^1].Turn, offered.Single(h => h.Moments.HasFlag(FilmMoments.Finish)).Turn);
        // The same recording gives the same turns again
        Assert.Equal(offered, Highlights.Of(file));
    }

    [Fact]
    public void ACriticalHitIsToldFromItsLine()
    {
        Assert.Equal(FilmMoments.CriticalHit, Highlights.MomentsOf(new Said(Text.Of("battle.aCriticalHit"))));
        Assert.Equal(FilmMoments.CriticalHit, Highlights.MomentsOf(new Said(Text.Of("battle.aCriticalHitOn", ("target", "Shinx")))));
        Assert.Equal(FilmMoments.None, Highlights.MomentsOf(new Said("A hit.")));
    }

    [Fact]
    public void AFilmReadsBackAsItWasWrittenAndIsNeverWrittenOverAnother()
    {
        var file = Recorded();
        var film = Cut(file, Highlights.Of(file)[0].Turn);
        string folder = Path.Combine(Path.GetTempPath(), "films-" + Guid.NewGuid().ToString("N"));
        try
        {
            string first = film.WriteTo(folder), second = film.WriteTo(folder);
            Assert.Equal("20261128-TristanFalls.json", Path.GetFileName(first));
            Assert.Equal("20261128-TristanFalls-2.json", Path.GetFileName(second));
            var reading = Film.ReadFile(first);
            Assert.Equal(ReplayRefusal.None, reading.Refused);
            Assert.Equal(film.Serialize(), reading.Film!.Serialize());
            Assert.Equal(new[] { "feelings:happy", "small:together" }, reading.Film.Cuts[0].Caption);

            var listed = ReplayListScreen.ReadFilms(folder);
            Assert.Equal(2, listed.Count);
            Assert.All(listed, e => Assert.True(e.Playable));
        }
        finally
        {
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    [Fact]
    public void AFilmIsRefusedAsItsRecordingWouldBeAndForCutsThatDoNotHold()
    {
        var file = Recorded();
        string text = Cut(file, 0, 1).Serialize();
        Assert.Equal(ReplayRefusal.None, Film.Read(text).Refused);
        Assert.Equal(ReplayRefusal.OtherDataVersion, Film.Read(text, "other-data").Refused);
        Assert.Equal(BattleRecordFile.Read(file.Serialize(), "other-data").Refused, Film.Read(text, "other-data").Refused);
        Assert.Equal(ReplayRefusal.Damaged, Film.Read(text[..(text.Length / 2)]).Refused);
        Assert.Equal(ReplayRefusal.Damaged, Film.Read(Cut(file).Serialize()).Refused);
        Assert.Equal(ReplayRefusal.Damaged, Film.Read(Cut(file, 1, 0).Serialize()).Refused);
        Assert.Equal(ReplayRefusal.Damaged, Film.Read(Cut(file, 0, 1, 2, 3, 4, 5, 6).Serialize()).Refused);
        var later = Cut(file, 0);
        later.FileVersion = Film.CurrentFileVersion + 1;
        Assert.Equal(ReplayRefusal.OtherFileVersion, Film.Read(later.Serialize()).Refused);
    }

    // Watches a film to its end: the lines shown while no card was up, the frames, and what was heard behind the cards
    private static (List<string> Shown, List<string> HeardBehindCards, int Frames, List<FilmPhase> Phases) Play(BattleEngine watched, bool fast = false)
    {
        var shown = new List<string>();
        var unheard = new List<string>();
        var phases = new List<FilmPhase> { watched.Reel!.Phase };
        var heard = AudioManager.Listen();
        string? last = null;
        int frames = 0;
        try
        {
            for (; frames < 60 * 60 * 20 && !watched.WatchOver; frames++)
            {
                bool card = watched.Reel!.CardUp;
                int before = heard.Count;
                watched.Watch(Frame, fast, leave: false);
                if (card && watched.Reel.CardUp) unheard.AddRange(heard.Skip(before));
                if (watched.Reel.Phase != phases[^1]) phases.Add(watched.Reel.Phase);
                if (!watched.Reel.CardUp && watched.IsWaitingForConfirm && watched.CurrentMessage != last) shown.Add(last = watched.CurrentMessage);
            }
        }
        finally
        {
            AudioManager.StopListening();
        }
        return (shown, unheard, frames, phases);
    }

    [Fact]
    public void AFilmShowsItsCutsAndEndsWhereItsRecordingEnds()
    {
        var file = Recorded();
        var offered = Highlights.Of(file);
        var turns = Highlights.Turns(file).ToList();
        int first = offered[0].Turn, last = offered[^1].Turn;
        Assert.True(last > first, "the recording needs two turns with a moment");
        var watched = BattleEngine.ForFilm(Cut(file, first, last));
        var (shown, behind, frames, phases) = Play(watched);

        Assert.True(watched.WatchOver && !watched.WatchBroke);
        Assert.True(watched.Reel!.Done);
        Assert.Equal(new[] { first, last }, watched.Reel.Shown);
        Assert.Equal(file.Result, watched.Result);
        Assert.Equal(file.Answers.Count, watched.AnswersFed);
        Assert.Equal(Golden.BattleText.Written(file.Replay()), Golden.BattleText.Written(watched.Core));
        Assert.Empty(behind);

        // What was read with no card up is the cuts' own lines, each of them (a trainer's own words aside)
        var mine = turns.Where(t => t.Turn == first || t.Turn == last).SelectMany(t => Lines(t.Events)).ToList();
        Assert.NotEmpty(shown);
        Assert.All(shown, line => Assert.Contains(line, mine));
        Assert.All(mine, line => Assert.Contains(line, shown));
        Assert.Equal(FilmPhase.Title, phases[0]);
        Assert.Equal(FilmPhase.Done, phases[^1]);
        if (last > first + 1) Assert.Contains(FilmPhase.Between, phases);

        // Far shorter than the recording watched whole
        var whole = BattleEngine.ForReplay(file);
        int all = 0;
        while (!whole.WatchOver && all < 60 * 60 * 20)
        {
            whole.Watch(Frame, fast: false, leave: false);
            all++;
        }
        Assert.True(frames < all, $"{frames} frames as a film, {all} whole");
    }

    [Fact]
    public void CutsOfTurnsOneAfterAnotherHaveNoCardBetweenAndMenuLeaves()
    {
        var file = Recorded();
        var turns = Highlights.Turns(file).Select(t => t.Turn).Where(t => t >= 0).Distinct().ToList();
        var watched = BattleEngine.ForFilm(Cut(file, turns[0], turns[1]));
        var (_, _, _, phases) = Play(watched, fast: true);
        Assert.Equal(new[] { turns[0], turns[1] }, watched.Reel!.Shown);
        // The title card, the two cuts with nothing between, a card over the rest of the battle if there is any, the end
        Assert.Equal(FilmPhase.Cut, phases[1]);
        // One stretch of cut: no card came up between the two
        Assert.Single(phases, p => p == FilmPhase.Cut);
        Assert.Equal(file.Result, watched.Result);

        var left = BattleEngine.ForFilm(Cut(file, turns[0]));
        left.Watch(Frame, fast: false, leave: false);
        left.Watch(Frame, fast: false, leave: true);
        Assert.True(left.WatchOver && left.WatchLeft);
    }

    [Fact]
    public void TheDeskTakesSixCutsAtMostAndBuildsTheFilm()
    {
        var file = Recorded();
        var entry = new ReplayEntry("a.json", "a", file, ReplayRefusal.None);
        var desk = new FilmDeskScreen();
        desk.Open(new[] { entry, new ReplayEntry("b.json", "b", null, ReplayRefusal.Damaged) },
            new[] { "sinnoh/jubilife", "common/fanfare_item", "sinnoh/oreburgh" }, Day);
        Assert.Single(desk.Recordings);
        Assert.Equal(new[] { "sinnoh/jubilife", "sinnoh/oreburgh" }, desk.Songs);

        desk.Confirm();
        Assert.Equal(FilmDeskPhase.Cut, desk.Phase);
        int offered = desk.Offered.Count;
        Assert.Equal(offered + 4, desk.RowCount);

        // Neither shown nor kept with no cut
        while (desk.KindOf(desk.Cursor) != FilmRow.Keep) desk.Move(0, 1);
        desk.Confirm();
        Assert.Equal(FilmDeskRequest.None, desk.TakeRequest());
        Assert.Null(desk.Build());

        // Every turn offered pressed: six are taken and no more
        for (int row = 0; row < desk.RowCount; row++)
        {
            if (desk.KindOf(row) != FilmRow.Turn) continue;
            desk.PointAt(row);
            desk.Confirm();
        }
        Assert.Equal(Math.Min(offered, Film.MaxCuts), desk.CutCount);

        // The song, left from the battle's own music to the last heard, and right again to the first
        desk.PointAt(1);
        Assert.Null(desk.Song);
        desk.Change(-1);
        Assert.Equal("sinnoh/oreburgh", desk.Song);
        desk.Change(1);
        desk.Change(1);
        Assert.Equal("sinnoh/jubilife", desk.Song);

        // The title on the keyboard
        desk.PointAt(0);
        desk.Confirm();
        Assert.Equal(FilmDeskPhase.Title, desk.Phase);
        desk.Confirm();
        desk.ToDone();
        desk.Confirm();
        Assert.Equal(FilmDeskPhase.Cut, desk.Phase);
        Assert.NotEmpty(desk.Title);

        // A caption asked for on a cut, and kept by its keys
        desk.PointAt(2);
        desk.Change(1);
        Assert.Equal(FilmDeskRequest.Caption, desk.TakeRequest());
        desk.SetCaption(new[] { "feelings:happy", "small:together" });
        var film = desk.Build()!;
        Assert.True(film.CutsHold);
        Assert.Equal(desk.Title, film.Title);
        Assert.Equal("sinnoh/jubilife", film.Song);
        Assert.Equal(new[] { "feelings:happy", "small:together" }, film.Cuts[0].Caption);
        Assert.Equal(ReplayRefusal.None, Film.Read(film.Serialize()).Refused);

        // Back and in again, nothing of what was cut is lost
        int cuts = desk.CutCount;
        desk.Cancel();
        Assert.Equal(FilmDeskPhase.Choose, desk.Phase);
        desk.Confirm();
        Assert.Equal(cuts, desk.CutCount);
        desk.Cancel();
        desk.Cancel();
        Assert.False(desk.IsActive);
        Assert.Equal(0, desk.Kept);
    }

    [Fact]
    public void TheListHasAFilmsTabOnlyOnceThereIsAFilm()
    {
        var file = Recorded();
        var list = new ReplayListScreen();
        list.Open(new[] { new ReplayEntry("a.json", "a", file, ReplayRefusal.None) });
        Assert.False(list.HasFilms);
        list.ChangeTab();
        Assert.False(list.OnFilms);

        list.Open(new[] { new ReplayEntry("a.json", "a", file, ReplayRefusal.None) },
            new[] { new FilmEntry("f.json", "f", Cut(file, 0), ReplayRefusal.None) });
        list.ChangeTab();
        Assert.True(list.OnFilms);
        list.Confirm();
        Assert.Equal("f.json", list.TakeFilmChoice()!.Path);
        Assert.Null(list.TakeChoice());
        list.Resume();
        Assert.True(list.OnFilms);
    }

    [Fact]
    public void TheLobbysEditorOpensTheDeskAndSaysWhatWasKept()
    {
        foreach (var (kept, word) in new[] { (1, "for the shelf"), (0, "Nothing on the shelf") })
        {
            var host = new HeadlessScriptHost { FilmsKept = kept };
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find("FilmDesk", "JubilifeTV1F")!, new NPC { Name = "Editor Sprocket" });
            for (int guard = 0; guard < 100 && runner.IsRunning; guard++) runner.Update(Frame);
            Assert.False(runner.IsRunning);
            Assert.Contains("open FilmDesk", host.Log);
            Assert.Contains(host.Transcript, line => line.Text.Contains(word));
            Assert.Empty(host.Problems);
        }
    }
}
