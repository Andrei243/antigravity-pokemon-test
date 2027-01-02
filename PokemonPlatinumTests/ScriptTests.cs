using System;
using System.Collections.Generic;
using System.Linq;
using Xunit;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The script language (plan 02 · S1): how a file is read, and what the runner does with each line. Scripts run
/// here in a host with no screen, where every message is confirmed as it comes, so a test plays one to its end
/// and looks at what was said and what changed.
/// </summary>
public class ScriptTests
{
    /// <summary>A file of scripts called "test" and a common one, with the first script of "test" ready to run.</summary>
    private static (ScriptRunner Runner, HeadlessScriptHost Host) Ready(string source, string common = "", NPC? subject = null, IReadOnlyList<string>? own = null)
    {
        var library = ScriptLibrary.FromSources(("test", source), ("common", common));
        var host = new HeadlessScriptHost();
        var runner = new ScriptRunner(library, host);
        runner.Start(library.All.First(s => s.File == "test"), subject, own);
        return (runner, host);
    }

    private static HeadlessScriptHost Run(string source, Action<HeadlessScriptHost>? before = null, NPC? subject = null, string common = "")
    {
        var (runner, host) = Ready(source, common, subject);
        before?.Invoke(host);
        runner.RunToEnd();
        return host;
    }

    private static List<string> Said(HeadlessScriptHost host) => host.Transcript.Select(t => t.Text).ToList();

    private static NPC Trainer(string id = "tester", string name = "Tess", int prize = 120) => MapFile.BuildNpc(new MapFile.NpcRecord
    {
        Id = id,
        Name = name,
        NpcType = "Lass",
        X = 3,
        Y = 3,
        Dialog = new List<string> { "I like shorts." },
        Trainer = new MapFile.TrainerRecord
        {
            Id = id,
            Name = name,
            TrainerClass = "Lass",
            Party = new List<MapFile.PartyMember> { new() { Species = "Bidoof", Level = 3 } },
            PrizeMoney = prize,
            DialogueBefore = "Let's battle!",
            DialogueAfter = "You're strong."
        }
    }, "Test");

    // ------------------------------------------------------------------ reading a file

    [Fact]
    public void AFileIsScriptsOfLinesWithLabelsAndRemarks()
    {
        var scripts = ScriptParser.Parse("town", """
            # A remark before anything
            script Greeter      # and one after a line
              say "Hello!" "A \"quoted\" word, and a # that is no remark."
              if flag FLAG_MET goto Again
              setflag FLAG_MET
              end
            label Again
              say "You again."

            script Other
              end
            """);

        Assert.Equal(new[] { "Greeter", "Other" }, scripts.Select(s => s.Name));
        var greeter = scripts[0];
        Assert.Equal("town.Greeter", greeter.FullName);
        Assert.Equal(new[] { Op.Say, Op.If, Op.SetFlag, Op.End, Op.Say }, greeter.Code.Select(i => i.Op));
        Assert.Equal(new[] { "Hello!", "A \"quoted\" word, and a # that is no remark." }, greeter.Code[0].Lines);
        // The label is the place of the line after it, and the jump knows it
        Assert.Equal(4, greeter.Labels["Again"]);
        Assert.Equal(4, greeter.Code[1].Then!.Target);
        Assert.Equal(3, greeter.Code[0].Line);
    }

    /// <summary>One line for every command the language has: a new one without a line here has no reader, or no test.</summary>
    internal const string EveryCommand = """
        script All
          say "a"
          text "b"
          sayown
          trainerline before
          speaker "Someone"
          speaker none
          speaker self
          ask "Well?"
          choose "Which?" "This" "That" "Neither"
          if flag FLAG_A goto Here
          goto Here
        label Here
          call Other
          return
          end
          setflag FLAG_A
          clearflag FLAG_A
          addcontact joey
          puzzle kabuto
          phrase INTERVIEW
          setvar VAR_A 3
          addvar VAR_A -1
          give "Potion" 2
          find "Potion"
          find own
          setflag own
          additem "Potion"
          take "Potion"
          givepokemon "Starly" 4
          givepokemon "Dratini" 15 knowing "Extreme Speed"
          givebadge coal
          givemoney 100
          takemoney 50
          heal
          greetings clear
          battle self canlose
          battle self and twin with "cheryl_eterna_forest" canlose
          battle self with helper
          battle self first
          battle self as "rival_route_201_piplup" first canlose
          battle self as "scientist_shaun_rematch_3" inverse canlose
          master self canlose
          royal self "royal_brisa" twin "royal_corin" helper "royal_dalla" canlose
          wildbattle "Starly" 2
          wildbattle "Giratina" 47 nofleeing
          wildbattle "Gyarados" 30 shiny
          wildbattle "Latios" 50 holding "Soul Dew"
          wildbattle "Absol" 30 rogue
          wildbattle "Zacian" 70 hidelevel untouchable passive endafter 3
          wildbattle "Zacian" 260 hidelevel mayrun canlose
          battle self hidelevel untouchable passive endafter 2 canlose
          catchinglesson "Bidoof" 2
          catchinglesson "Ralts" 5 by "Wally" "Zigzagoon" 7
          face self player
          face player up
          walk player up 2 left fast
          walk self onspot down 2 back up
          move self down
          waitmoves
          emote self exclaim 0.5
          act self wave
          act player laugh 2
          mood self happy
          pose self sit
          show self
          hide self
          place self 3 4 down
          warp "PlayerHouse" 4 5 up
          fade out 0.2
          fade in
          wait 0.5
          waitvoice
          camera pan 3 4 0.5
          camera release
          camera shake
          camera zoom 1.5
          camera zoom 0.5 2 nowait
          camera follow self 0.5
          camera follow player
          camera path 3 4 5 4 2 nowait
          letterbox on
          letterbox off 0.2
          slowmo 0.25
          slowmo 1 2
          lighting 21
          lighting clock
          starraid begin "giacomo"
          effect burst 3 4
          effect shadow 3 4 2 left wait
          effect beam 3 4 hold
          effect stop 3 4
          usemove "Cut"
          surf
          climb
          dive
          fly
          teleport
          escape
          sweetscent
          smashencounter
          headbutt
          poketch on
          poketchapp PartyStatus
          safari start
          safari end
          safari start 600
          safari end
          safari start endless
          safari objects
          safari objects 4
          safari reserve
          safari reserve 2
          safari end
          bicycle on
          bicycle off
          ride "Tauros"
          ride off
          turnback
          defeat "lass_caroline"
          flowerclock
          pressbutton blue
          gearbutton reverse
          partner cheryl "cheryl_eterna_forest"
          partner off
          choosepokemon
          choosepokemon "Bidoof"
          trade kazza
          halloffame
          pc halloffame
          music "sinnoh/jubilife"
          music area
          music stop
          fanfare item
          sound "select"
          cry "Giratina-Origin"
          cry own
          starter
          shop
          wardrobe "jubilife"
          wardrobe salon
          wardrobe dye "jubilife"
          wardrobe give "meadow_bow"
          wardrobe find "lake_tee"
          pc
          travel
          honeytree status
          honeytree slather
          honeytree battle
          swarms on
          trophygarden
          roamer start "Mesprit"
          survivepoison VAR_A
          lottery draw
          lottery boxed
          chooseitem berries
          berry status
          apricorn tree
          apricorn order red
          craft has
          craft give kit
          craft give "Soft Fluff" 3
          craft take "Soft Fluff" 2
          craft count "Soft Fluff"
          craft open
          craft tm
          craft tradable
          craft trade
          craft pantry
          craft learn "mask_bear"
          craft knows "mask_bear"
          craft crosses
          craft meal "beanHotpot"
          craft meal "campStew" superb
          raid den "rolling_1"
          raid watts
          raid fight
          raid catch "Poké Ball"
          raid wish
          raid boss "Eternatus-Eternamax" 60 stars 5 cannotfail with "galar_raid_hop_a" "galar_raid_zacian" "galar_raid_zamazenta"
          raid boss "Terapagos" 80 stars 5 cannotfail tera Stellar with "paldea_raid_kieran" "paldea_raid_carmine" "paldea_raid_briar"
          treat can
          treat can mixed
          treat bake spicy
          treat bake most
          pasture enter
          pasture box 1
          pasture take
          pasture job
          pasture pick
          pasture picked
          stroll back
          stroll caught
          stroll found
          stroll pick
          stroll put
          chooseitem meal
          heart has
          heart give
          heart spring
          heart open
          heart locked
          heart count
          heart missed
          heart opened
          heart courier
          tour ride "reed_river"
          tour open "reed_river"
          tour points
          tour report
          tour reward
          delve go "brinecave"
          delve open "rootwood"
          delve able
          delve board
          delve rank
          delve reward
          loop go "fallen_trunk"
          calus go
          choir go
          adventure legend
          adventure begin peonia
          adventure take 1
          adventure next
          adventure enter 1
          adventure fight
          adventure swap
          adventure rest
          adventure ore
          adventure haul
          adventure keep
          adventure end
          cafe menu "cabin"
          cafe order "cabin"
          cafe sip "cabin"
          cafe gift "cabin"
          cafe card "cabin"
          cafe orders "cabin"
          folk here "cabin"
          folk sing
          folk tell
          folk swap
          folk chat
          folk teach
          neighbour greet
          neighbour beaten
          neighbour again
          neighbour taken
          neighbour battle
          neighbour take
          film
          notes "doina"
          noble "Kleavor"
          train open
          train drill
          train reset all
          train reset spatk
          train prize
          train peak check
          train peak
          train tera check
          train tera
          power level
          power learn
          power grant exp 2 10
          photo take
          photo count
          photo book
          photo booked
          photo spot "sinnoh_twinleaf_pond"
          globallink check
          globallink
          poffin check
          poffin cook
          poffin room
          poffin give 60 30 30 30 30 40
          daycare state
          daycare check
          daycare leave
          daycare take 1
          daycare grown 0
          daycare egg
          daycare keep
          daycare compatibility
          giveegg "Togepi"
          hatch
          supercontest rank great
          supercontest category cute
          supercontest mode official
          supercontest check
          supercontest enter
          supercontest ribbon
          supercontest prize
          giveaccessory "Glitter Powder"
          platformlift
          platformlift check
          supercontest photo
          supercontest fashioncase
          seal give "Heart Seal A" 2
          seal first
          seal unown
          seal count
          seal capsules
          seal shop
          ribbon give RIBBON_ALERT
          ribbon has today
          ribbon give offer
          ribbon count
          ribbon offer
          ribbon effort
          ribbon feeling
          underground give trap "Digger Drill"
          underground give sphere prism 3
          underground give good "Plain Table"
          underground room
          underground flags
          underground down
          underground up
          underground mine
          underground hiker
          underground pc
          underground bag
          underground cantake
          underground takeflag
          underground home
          seen "Dialga"
          fossil count
          fossil choose
          fossil revive
          fossil ready
          fossil give
          fossil give 5
          gamecorner coins
          gamecorner room 50
          gamecorner add 50
          gamecorner take 3
          gamecorner slots 11
          gamecorner reels 11
          gamecorner prize
          gamecorner buy
          gamecorner hiddenpower
          gamecorner cointrick
          gamecorner cards
          gamecorner prize goldenrod
          gamecorner pokemon
          gamecorner pay
          gamecorner cabinet match
          gamecorner cabinet picture
          gamecorner cabinet pinball
          gamecorner prize lumiose
          villa catalogue
          villa choose "Table"
          villa is "Piano"
          villa buy
          villa furnish
          villa owned
          palpark check
          palpark start
          palpark go
          palpark active
          palpark caught
          palpark points total
          palpark record
          palpark prize
          palpark store
          palpark end
          random 6
          random seen
          frontier points
          frontier give 3
          frontier prize items
          frontier prize machines
          frontier prize training
          frontier prize tera
          frontier buy
          frontier records tower
          frontier print tower
          frontier judge
          frontier judged total
          frontier judged best
          frontier prints
          frontier printed tower
          frontier save
          tower enough 3
          tower begin single
          tower choose
          tower check
          tower enter
          tower door
          tower next
          tower opponent
          tower battle
          tower won
          tower sevens
          tower streak
          tower palmer
          tower beat silver
          tower brain
          tower finish won
          tower points
          tower beaten
          tower ribbon palmer
          tower ribbon streak
          tower trophy
          tower waiting
          tower mode
          tower active
          tower pause
          tower paused
          tower resume
          tower forfeit
          tower end
          tower begin multi
          tower partners
          tower tells 0
          tower partner 0
          tower partnered
          team befriend 3
          team level VAR_X
          team combee
          team fliers
          team condition cool
          team massage
          team massage room
          factory begin single 50
          factory enter
          factory active
          factory way
          factory level
          factory battles
          factory next
          factory hint
          factory rent
          factory opponent
          factory battle
          factory won
          factory head
          factory announce
          factory odds
          factory draw
          factory trade
          factory stand
          factory brain
          factory beat silver
          factory streak
          factory pause
          factory paused
          factory resume
          factory finish won
          factory points
          factory beaten
          factory forfeit
          factory end
          halloffame show
          save
          credits
          broadcast
          broadcast interview
          townmap
          objective roark
          request poketch 1
          tip nurse
          tutor moves "route_212"
          tutor afford
          tutor pay
          tutor special dracometeor
          tutor special ultimate
          tutor once "Mega Punch"
          tutor dragons
          tutor learn
          tutor forget
          tutor delete
          tutor remember
          team first
          team nature serious
          team size "Remoraid"
          team size keep
          team size "Heracross" VAR_HERACROSS_SIZE_RECORD
          team size keep VAR_HERACROSS_SIZE_RECORD
          team record "Heracross" VAR_HERACROSS_SIZE_RECORD
          team holds "Adamant Orb"
          team deoxys "Deoxys-Speed"
          team ends "Wailord" "Relicanth"
          team rotom heat
          team trim heart VAR_X
          setvar VAR_X RESULT
          nationaldex
          hall enough single
          hall choose single
          hall streak single
          hall drop double
          hall begin single
          hall enter
          hall active
          hall way
          hall battles
          hall next
          hall nth
          hall round
          hall board
          hall argenta
          hall opponent
          hall battle
          hall won
          hall rank
          hall brain
          hall beat silver
          hall pause
          hall paused
          hall resume
          hall finish won
          hall points
          hall beaten
          hall keeper
          hall told total
          hall fan
          hall fanstage
          hall visitors
          hall species
          hall forfeit
          hall end
          castle enough
          castle choose
          castle check
          castle begin single
          castle enter
          castle active
          castle way
          castle battles
          castle next
          castle nth
          castle round
          castle heard
          castle cp
          castle self
          castle foe
          castle passable
          castle pass
          castle draw
          castle darach
          castle announce
          castle fainted
          castle opponent
          castle battle
          castle won
          castle done
          castle brain
          castle beat silver
          castle pause
          castle paused
          castle resume
          castle finish won
          castle points
          castle beaten
          castle forfeit
          castle end
          arcade enough
          arcade choose
          arcade check
          arcade begin single
          arcade enter
          arcade active
          arcade way
          arcade battles
          arcade next
          arcade nth
          arcade round
          arcade draw
          arcade opponent
          arcade board
          arcade event
          arcade side
          arcade immune
          arcade free
          arcade skip
          arcade battle
          arcade won
          arcade done
          arcade dahlia
          arcade announce
          arcade brain
          arcade beat silver
          arcade pause
          arcade paused
          arcade resume
          arcade finish won
          arcade points
          arcade beaten
          arcade forfeit
          arcade end
          subway enough
          subway begin double
          subway opened single
          subway super
          subway choose
          subway check
          subway active
          subway mode
          subway next
          subway boss
          subway opponent
          subway battle
          subway won
          subway streak
          subway best
          subway finish lost
          subway points
          subway pause
          subway paused
          subway resume
          subway records
          subway friends
          subway partner staff
          subway partner cheren
          subway partner again
          subway beaten
          subway print
          subway prize
          subway buy
          blacktower enough
          blacktower begin
          blacktower choose
          blacktower check
          blacktower active
          blacktower next
          blacktower area
          blacktower top
          blacktower opponent
          blacktower battle
          blacktower won
          blacktower finish
          blacktower best
          blacktower cleared
          galartower enough
          galartower begin
          galartower choose
          galartower check
          galartower active
          galartower rank
          galartower wins
          galartower leon
          galartower opponent
          galartower battle
          galartower won
          galartower lost
          galartower finish
          galartower beaten
          friend beaten
          friend before
          friend after
          friend battle
          subway end
          joinavenue visit
          joinavenue rank
          joinavenue visitors
          joinavenue next
          joinavenue shop market
          joinavenue shop antiques
          joinavenue open dojo
          joinavenue dojo attack
          joinavenue salon
          joinavenue nursery
          joinavenue raffle
          joinavenue visitor 2
          joinavenue invite 1
          joinavenue till
          joinavenue tally dojo
          joinavenue level raffle
          trainerhill begin expert
          trainerhill active
          trainerhill mode
          trainerhill floor
          trainerhill laid
          trainerhill opponent
          trainerhill fight
          trainerhill lost
          trainerhill climb
          trainerhill down
          trainerhill prize
          trainerhill record
          trainerhill end
          grotto mouth
          grotto which
          grotto visit
          grotto battle
          grotto take
          amity arrive
          amity may
          amity next
          amity walk
          amity walker
          amity grown
          amity find
          amity take
          amity gift
          amity give
          amity leave
          anim heal
          anim pc on
          anim pc off
          anim elevator up
          anim elevator down 3
          anim halloffame
          anim boat west
          anim boat east
          anim lift
          shake self
          shake rival 3
          flicker self
          flicker player 4
          photograph
          scene "All of it"
          endscene
          namerival
          travel go
          travel to "BattleFrontier" 47 51 up
          if var CROSSED_IN == 1 end
          rotatetiles yellow
          rotatetiles red
          bugcontest open
          bugcontest on
          bugcontest start
          bugcontest balls
          bugcontest caught
          bugcontest keep
          bugcontest release
          bugcontest judge
          bugcontest results
          bugcontest prize
          bugcontest end
          athlon able
          athlon open
          athlon points
          athlon earned statue
          tide
          openbase check
          openbase kind
          openbase
          openbase enter
          openbase visit
          openbase pc
          openbase packup
          openbase move
          openbase movein
          openbase bedroom
          openbase give "Red Brick"
          openbase buy "Small Desk"
          openbase room "Pikachu Doll"
          appeals rank master
          appeals category beauty
          appeals check
          appeals enter
          appeals ribbon
          appeals prize
          appeals painter
          appeals hang
          appeals records won
          appeals winner 3
          pokeblock blend 2
          pokeblock count
          pokeblock full
          pokeblock feeder
          pokeblock place
          bracket enough
          bracket choose
          bracket check
          bracket begin
          bracket active
          bracket round
          bracket show
          bracket opponent
          bracket pick
          bracket battle
          bracket won
          bracket lost
          bracket finish won
          bracket points
          bracket streak
          bracket best
          bracket end
          venue enough
          venue choose
          venue check
          venue begin palace
          venue begin arena
          venue active
          venue next
          venue opponent
          venue fight
          venue won
          venue finish won
          venue finish lost
          venue points
          venue streak palace
          venue best arena
          venue end
          venue tent verdanturf
          venue tent fallarbor
          venue tent slateport
          venue rent
          venue trade
          venue length
          facility house way triple
          facility house hard hard
          facility house hardopen
          facility house size
          facility house enough
          facility house choose
          facility house check
          facility house begin
          facility house paused
          facility house resume
          facility house streak
          facility house best
          facility house latest
          facility house board
          facility house active
          facility house next
          facility house host
          facility house opponent
          facility tree partner
          facility tree way multi
          facility house battle
          facility house won
          facility house points
          facility house opened
          facility house trophy
          facility house pause
          facility house finish won
          facility house finish lost
          facility house end
          favorlady which
          favorlady give
          favorlady new
          cyclingroad finish
          cyclingroad record
          gamecorner wheel 3
          jobs
          chooseitem gift
          pike enough
          pike choose
          pike check
          pike begin
          pike active
          pike hint
          pike hintdoor
          pike door 1
          pike room
          pike opponents
          pike fight
          pike queen
          pike status
          pike giver
          pike healed
          pike lost
          pike passed
          pike finish won
          pike points
          pike streak
          pike best
          pike end
          pyramid enough
          pyramid choose
          pyramid check
          pyramid begin
          pyramid active
          pyramid enter
          pyramid arrive
          pyramid floor
          pyramid opponent
          pyramid fight
          pyramid wild
          pyramid light
          pyramid find
          pyramid climb
          pyramid king
          pyramid lost
          pyramid finish lost
          pyramid points
          pyramid streak
          pyramid best
          pyramid end
          tournament events
          tournament enough
          tournament choose
          tournament check
          tournament begin
          tournament titles
          tournament active
          tournament round
          tournament show
          tournament opponent
          tournament battle
          tournament won
          tournament lost
          tournament finish won
          tournament points
          tournament end
          tournament rental
          charm due
          charm give
          tale learn "zmeu"
          tale has "zmeu"
          records mix
          records count
          records bases
          gift due
          gift waiting
          gift open
          gift give
          stageshow trunk
          stageshow has
          stageshow dress
          stageshow perform
          stageshow fan fan_4
          ride runs "hauoli"
          ride best "hauoli"
          ride surf "hauoli"
          ride raceruns "blossom"
          ride racebest "blossom"
          ride race "blossom"
          ride rope "joyful"
          ride berries "mossdeep"
          ride ropebest
          ride ropeturns
          ride roperuns
          ride berrybest
          ride berryruns
          studio shoot "emptySeat"
          studio open "gildedHour"
          studio stars "emptySeat"
          studio rank
          studio premiere "emptySeat"
          lottery weekly
          gift words GIFT_WORDS
          gift backdrop "Lantern"
          givepokemon "Pichu" 10 in "Cherish Ball" ribbon RIBBON_GIFT_DAY from "the Gift Desk"
          giveegg "Gible" in "Cherish Ball" ribbon RIBBON_CHAMPION_HEARTH from "the Laurel Gallery"
          trade board open
          trade board 2
          trade blind
          plaza open
          plaza rank
          plaza next
          plaza coins
          plaza pitches
          plaza pitch 2
          plaza give 10
          plaza spend 5
          plaza guests
          plaza stall
          plaza shop
          plaza greet
          plaza battle
          missions read
          missions open
          missions begin 4
          missions waiting
          missions claim
          walkto player cavern_east fast
          placeat player tunnel_west
          faceto player cavern_middle
          warpto "OpenLab" hill_foot
          camera look cavern_middle nowait
          halloffame look Kanto
          circuit begin
          circuit final Sinnoh
          circuit won
          deduce sinnoh 1
        script Other
          end
        """;

    [Fact]
    public void EveryCommandHasItsLine()
    {
        var all = ScriptParser.Parse("test", EveryCommand)[0];
        var read = all.Everything().Select(i => i.Op).ToHashSet();
        Assert.DoesNotContain(Enum.GetValues<Op>(), op => !read.Contains(op));
    }

    [Fact]
    public void EveryQuestionAnIfCanAskIsRead()
    {
        var script = ScriptParser.Parse("test", """
            script Asks
              if flag FLAG_A end
              if not flag FLAG_A end
              if var VAR_A == 2 end
              if var VAR_A >= VAR_B end
              if var PLAYER_X < 10 end
              if badge forest end
              if badges >= 2 end
              if item "Potion" end
              if item "Potion" >= 3 end
              if party < 6 end
              if knows "Cut" end
              if granted "Cut" end
              if has "Starly" end
              if owns "Starly" end
              if has "Geodude" met "Safari Zone" end
              if has var VAR_A end
              if yes end
              if no end
              if won end
              if lost end
              if result != 1 end
              if defeated self end
              if defeated "roark" end
              if rematch self end
              if taken "item_potion" end
              if starter "Piplup" end
              if money >= 500 end
              if facing left end
              if boy end
              if girl end
              if poketch end
              if poketchapp MemoPad end
              if pokerus end
              if safari end
              if partner end
              if time morning end
              if weekday friday end
              if nationaldex end
              if objective end
              if not objective end
              if movebadge "Cut" end
              if region "Kanto" end
              if subject "pushable_boulder_2" end
              if friendship >= 200 end
              if rule nocenter end
              if not rule monotype end
              if titled end
              if mirage end
              if modern end
              if pasture end
              if phrase SAYING "feelings:cool" "pokemon:Latias" end
              if diploma Johto end
              if caught "Mewtwo" end
            """)[0];

        var asked = script.Code.Select(i => i.Condition!.Query).ToHashSet();
        Assert.DoesNotContain(Enum.GetValues<Query>(), q => !asked.Contains(q));
        Assert.True(script.Code[1].Condition!.Negated);
        Assert.Equal((Compare.GreaterOrEqual, "VAR_B"), (script.Code[3].Condition!.Compare, script.Code[3].Condition!.Other));
        Assert.Equal((Compare.GreaterOrEqual, 1), (script.Code[7].Condition!.Compare, script.Code[7].Condition!.Number));
        Assert.Equal((Compare.GreaterOrEqual, 3), (script.Code[8].Condition!.Compare, script.Code[8].Condition!.Number));
    }

    [Theory]
    [InlineData("say \"x\"", "outside any script")]
    [InlineData("script A\n dance", "no command 'dance'")]
    [InlineData("script A\n say \"unclosed", "closing quote")]
    [InlineData("script A\n say hello", "not in quotes")]
    [InlineData("script A\n goto Nowhere", "no label 'Nowhere'")]
    [InlineData("script A\n end\nscript A", "two scripts called 'A'")]
    [InlineData("script A\nlabel L\nlabel L", "two labels called 'L'")]
    [InlineData("script A\n setvar VAR_A many", "not a number")]
    [InlineData("script A\n setflag met_rival", "not a flag's name")]
    [InlineData("script A\n setvar RESULT 1", "kept by the game")]
    [InlineData("script A\n if flag FLAG_A", "nothing to do")]
    [InlineData("script A\n if flag FLAG_A if flag FLAG_B end", "can't guard another")]
    [InlineData("script A\n if weather rain end", "nothing an 'if' can ask")]
    [InlineData("script A\n walk player", "needs steps")]
    [InlineData("script A\n walk up 2", "a direction where a person belongs")]
    [InlineData("script A\n end now", "more than the line needs")]
    [InlineData("script A\n emote self none", "no bubble")]
    [InlineData("script A\n givepokemon \"Starly\" 101", "1 to 100")]
    [InlineData("script A\n givepokemon \"Castform\" 25 carrying \"Mystic Water\"", "'carrying' is not 'holding'")]
    [InlineData("script A\n givebadge thistle", "not a badge")]
    [InlineData("script A\n choose \"Which?\" \"Only one\"", "at least two answers")]
    [InlineData("script A\n fade sideways", "'out' or 'in'")]
    [InlineData("script A\n wait soon", "not a time")]
    [InlineData("script A\n hide player", "never hidden")]
    [InlineData("script A\n battle player", "can't be battled")]
    [InlineData("script A\n give \"Potion\" 0", "one at a time at least")]
    [InlineData("script A\n act self", "a gesture")]
    [InlineData("script A\n act self dance", "is not a gesture")]
    [InlineData("script A\n act self wave 0", "1 to 9 times")]
    [InlineData("script A\n mood self giddy", "is not a mood")]
    [InlineData("script A\n walk self onspot", "needs a direction after it")]
    [InlineData("script A\n walk self back fast", "needs a direction after it")]
    public void WhatIsWrittenWrongIsToldWithItsLine(string source, string telling)
    {
        var wrong = Assert.Throws<ScriptException>(() => ScriptParser.Parse("town", source));
        Assert.Contains(telling, wrong.Message);
        Assert.StartsWith($"town.txt({source.Split('\n').Length})", wrong.Message);
    }

    // ------------------------------------------------------------------ what is said

    [Fact]
    public void LinesOneAfterAnotherAreOneTalk()
    {
        var host = Run("""
            script S
              say "One."
              say "Two." "Three."
              setflag FLAG_BETWEEN
              say "Four."
            """);

        Assert.Equal(new[] { "One.", "Two.", "Three.", "Four." }, Said(host));
        // The box opened twice: the flag was set between the two talks
        Assert.Equal(2, host.Talks);
    }

    [Fact]
    public void WhoSpeaksIsWhoeverTheScriptBelongsToUntilItSaysOtherwise()
    {
        var host = Run("""
            script S
              say "Mine."
              speaker "Rowan"
              say "His."
              text "Nobody's."
              speaker none
              say "Nobody's either."
              speaker self
              say "Mine again."
            """, subject: Trainer(name: "Tess"));

        Assert.Equal(new string?[] { "Tess", "Rowan", null, null, "Tess" }, host.Transcript.Select(t => t.Speaker));
    }

    [Fact]
    public void APersonsOwnLinesAndATrainersAreSaidByName()
    {
        var host = Run("""
            script S
              sayown
              trainerline before
              trainerline after
            """, subject: Trainer());

        Assert.Equal(new[] { "I like shorts.", "Let's battle!", "You're strong." }, Said(host));
    }

    [Fact]
    public void TextIsFilledInAsItIsSaid()
    {
        var host = Run("""
            script S
              setvar VAR_COUNT 7
              additem "Great Ball" 2
              say "{player}, meet {assistant}." "{var:VAR_COUNT} of them, and {var:MONEY} in your purse."
              say "{lead} looks well. That {item} is yours, says {self}."
            """, h =>
        {
            h.PlayerName = "Ana";
            h.PlayerLook = PlayerLook.Girl;
            h.Money = 250;
            h.Party.Add(new Pokemon(PokemonDatabase.Get("Piplup")!, 5) { Nickname = "Pip" });
        }, Trainer(name: "Tess"));

        Assert.Equal(new[]
        {
            "Ana, meet Lucas.", "7 of them, and 250 in your purse.", "Pip looks well. That Great Ball is yours, says Tess."
        }, Said(host));
    }

    // ------------------------------------------------------------------ where a script goes

    [Fact]
    public void AFlagDecidesWhichWayAScriptGoes()
    {
        const string source = """
            script S
              if flag FLAG_MET goto Again
              say "Pleased to meet you."
              setflag FLAG_MET
              end
            label Again
              say "Hello again."
            """;

        var first = Run(source);
        Assert.Equal(new[] { "Pleased to meet you." }, Said(first));
        Assert.True(first.Story.Has("FLAG_MET"));

        var second = Run(source, h => h.Story.Set("FLAG_MET"));
        Assert.Equal(new[] { "Hello again." }, Said(second));
    }

    [Fact]
    public void AQuestionIsAnsweredYesOrNo()
    {
        const string source = """
            script S
              ask "Ready?"
              if yes say "Good."
              if no say "Later, then."
              if not yes setflag FLAG_SAID_NO
            """;

        var yes = Run(source, h => h.Answers.Enqueue(0));
        Assert.Equal(new[] { "Ready?", "Good." }, Said(yes));
        Assert.Equal(("Ready?", "Yes"), yes.Asked.Single());

        var no = Run(source, h => h.Answers.Enqueue(1));
        Assert.Equal(new[] { "Ready?", "Later, then." }, Said(no));
        Assert.True(no.Story.Has("FLAG_SAID_NO"));
    }

    [Fact]
    public void AMenuGivesThePlaceOfTheAnswerPicked()
    {
        const string source = """
            script S
              choose "Which one?" "Red" "Green" "Never mind"
              if result == 0 say "Red it is."
              if result == 1 say "Green it is."
              if result == 2 say "As you like."
              setvar VAR_PICKED 10
              addvar VAR_PICKED 1
            """;

        var green = Run(source, h => h.Answers.Enqueue(1));
        Assert.Equal("Green it is.", Said(green).Last());
        Assert.Equal(11, green.Story.Var("VAR_PICKED"));
        Assert.Equal("As you like.", Said(Run(source, h => h.Answers.Enqueue(2))).Last());
    }

    [Fact]
    public void BackingOutOfAMenuPicksItsLastAnswerAndOutOfAQuestionNo()
    {
        var library = ScriptLibrary.FromSources(("test", "script S\n ask \"Sure?\"\n choose \"Which?\" \"A\" \"B\" \"Leave\""));
        var cancels = new List<int>();
        var host = new Asking(cancels);
        var runner = new ScriptRunner(library, host);
        runner.Start(library.All.Single());
        runner.RunToEnd();

        Assert.Equal(new[] { 1, 2 }, cancels);
    }

    [Fact]
    public void AScriptCallsAnotherAndComesBack()
    {
        var host = Run("""
            script S
              say "Before."
              call Local
              call Shared
              say "After."
              call Stops
              say "Never."
            script Local
              say "Mine."
              return
              say "Skipped."
            script Stops
              say "The end."
              end
            """, common: """
            script Local
              say "The common one, which the place's own hides."
            script Shared
              say "Shared."
            """);

        Assert.Equal(new[] { "Before.", "Mine.", "Shared.", "After.", "The end." }, Said(host));
    }

    [Fact]
    public void VariablesAreComparedWithNumbersAndWithOneAnother()
    {
        var host = Run("""
            script S
              setvar VAR_A 3
              setvar VAR_B 5
              if var VAR_A < VAR_B say "A is less."
              if var VAR_A >= 3 say "A is three or more."
              if var VAR_NEVER_SET == 0 say "Unset is nought."
              if var PLAYER_X == 12 say "Twelve across."
              if var PARTY_COUNT == 0 say "Nobody yet."
              if var BADGE_COUNT > 0 say "Not said."
            """, h => h.PlayerTile = (12, 4));

        Assert.Equal(new[] { "A is less.", "A is three or more.", "Unset is nought.", "Twelve across.", "Nobody yet." }, Said(host));
    }

    [Fact]
    public void AScriptThatGoesRoundInCirclesIsStopped()
    {
        var (spinning, _) = Ready("script S\nlabel Again\n goto Again");
        var caught = Assert.Throws<ScriptException>(() => spinning.RunToEnd());
        Assert.Contains("round in circles", caught.Message);

        // One that pauses each time round never ends either, and is told so
        var (pausing, _) = Ready("script S\nlabel Again\n wait 1\n goto Again");
        Assert.Contains("never ends", Assert.Throws<ScriptException>(() => pausing.RunToEnd()).Message);
    }

    // ------------------------------------------------------------------ what a script waits for

    [Fact]
    public void AScriptWaitsForThePlayerAndGoesOnWhenTheyAreDone()
    {
        var (runner, host) = Ready("""
            script S
              setflag FLAG_ONE
              say "Read me."
              setflag FLAG_TWO
              walk player up
              setflag FLAG_THREE
              wait 2
              setflag FLAG_FOUR
            """);

        // Text on the screen: nothing past it happens until it is gone
        host.Pauses = true;
        runner.Update(0.016f);
        Assert.True(host.Busy);
        Assert.True(host.Story.Has("FLAG_ONE"));
        Assert.False(host.Story.Has("FLAG_TWO"));
        runner.Update(5f);
        Assert.False(host.Story.Has("FLAG_TWO"));

        // A walk: the line after it waits until nobody is walking
        host.Busy = false;
        runner.Update(0.016f);
        Assert.True(host.Walking);
        Assert.True(host.Story.Has("FLAG_TWO"));
        Assert.False(host.Story.Has("FLAG_THREE"));

        // A pause is counted in the time that passes
        host.Walking = false;
        runner.Update(0.016f);
        Assert.True(host.Story.Has("FLAG_THREE"));
        runner.Update(1.5f);
        Assert.False(host.Story.Has("FLAG_FOUR"));
        Assert.True(runner.IsRunning);
        runner.Update(0.6f);
        Assert.True(host.Story.Has("FLAG_FOUR"));
        Assert.False(runner.IsRunning);
    }

    [Fact]
    public void AWalkSetGoingIsOnlyWaitedForWhenAsked()
    {
        var (runner, host) = Ready("""
            script S
              move player up 3
              setflag FLAG_MEANWHILE
              waitmoves
              setflag FLAG_AFTER
            """);
        host.Pauses = true;
        runner.Update(0.016f);

        Assert.True(host.Walking);
        Assert.True(host.Story.Has("FLAG_MEANWHILE"));
        Assert.False(host.Story.Has("FLAG_AFTER"));
        host.Walking = false;
        runner.Update(0.016f);
        Assert.True(host.Story.Has("FLAG_AFTER"));
    }

    // ------------------------------------------------------------------ giving and taking

    [Fact]
    public void AnItemGivenGoesInTheBagWithItsFanfareAndItsWords()
    {
        var host = Run("""
            script S
              give "Potion"
              give "Poké Ball" 5
            """, h => h.PlayerName = "Ana");

        Assert.Equal(1, host.Bag.GetQuantity(ItemDatabase.Get("Potion")!));
        Assert.Equal(5, host.Bag.GetQuantity(ItemDatabase.Get("Poké Ball")!));
        Assert.Equal(2, host.Log.Count(l => l == $"fanfare {MusicRole.FanfareItem}"));
        Assert.Equal(new[]
        {
            "Ana received the Potion!", "Ana put it away in the Medicine pocket.",
            "Ana received 5 × Poké Ball!", "Ana put them away in the Poké Balls pocket."
        }, Said(host));
    }

    [Fact]
    public void AnItemFoundIsToldInOtherWordsAndATmSaysWhatItHolds()
    {
        var host = Run("""
            script S
              find "Rare Candy"
              find "Poké Ball" 3
              find "TM70"
            """, h => h.PlayerName = "Ana");

        Assert.Equal(new[]
        {
            "Ana found the Rare Candy!", "Ana put it away in the Medicine pocket.",
            "Ana found 3 × Poké Ball!", "Ana put them away in the Poké Balls pocket.",
            "Ana found the TM70!", "TM70 holds the move Flash.", "Ana put it away in the TMs & HMs pocket."
        }, Said(host));
        // A TM is received to its own fanfare
        Assert.Equal(2, host.Log.Count(l => l == $"fanfare {MusicRole.FanfareItem}"));
        Assert.Equal(1, host.Log.Count(l => l == $"fanfare {MusicRole.FanfareTM}"));
        Assert.Equal(3, host.Bag.GetQuantity(ItemDatabase.Get("Poké Ball")!));
    }

    [Fact]
    public void AScriptsOwnItemAndFlagAreWhatItWasStartedWith()
    {
        // A ball's: what the ball holds, and the flag that hides it
        var ball = new NPC { NpcType = NPC.ItemBallType, Name = "Great Ball", Item = "Great Ball", ItemCount = 2, HiddenBy = "FLAG_OBTAINED_TEST_GREAT_BALL" };
        var library = ScriptLibrary.FromSources(("test", "script S\n setflag own\n find own\nscript Undo\n clearflag own\n additem own"));
        var host = new HeadlessScriptHost();
        var runner = new ScriptRunner(library, host);
        runner.Start(library.Find("test.S")!, ball);
        runner.RunToEnd();

        Assert.True(host.Story.Has("FLAG_OBTAINED_TEST_GREAT_BALL"));
        Assert.Equal(2, host.Bag.GetQuantity(ItemDatabase.Get("Great Ball")!));
        Assert.Equal($"{host.PlayerName} found 2 × Great Ball!", host.Transcript[0].Text);

        // Given outright: a hidden item has nobody, only an item and a flag
        runner.Start(library.Find("test.Undo")!, item: ("Stardust", 1), flag: "FLAG_OBTAINED_TEST_GREAT_BALL");
        runner.RunToEnd();
        Assert.False(host.Story.Has("FLAG_OBTAINED_TEST_GREAT_BALL"));
        Assert.Equal(1, host.Bag.GetQuantity(ItemDatabase.Get("Stardust")!));

        // A script nothing of the kind started has neither, and says so
        runner.Start(library.Find("test.S")!, Trainer());
        Assert.Contains("no flag of its own", Assert.Throws<ScriptException>(() => runner.RunToEnd()).Message);
        var finding = ScriptLibrary.FromSources(("test", "script S\n find own"));
        var alone = new ScriptRunner(finding, new HeadlessScriptHost());
        alone.Start(finding.All.Single());
        Assert.Equal("test.txt(2): this script has no item of its own: no item ball and no hidden item started it.", Assert.Throws<ScriptException>(() => alone.RunToEnd()).Message);
    }

    [Fact]
    public void APokemonOfTheMapCriesAsItself()
    {
        // The mine's Machop: its cry, then its lines (plan 10 · F1)
        var machop = new NPC { NpcType = NPC.PokemonType, Name = "Machop", Species = "Machop", DialogLines = { "Maaa... CHOP!" } };
        var host = new HeadlessScriptHost();
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        Assert.Equal(FieldScripts.Pokemon, FieldScripts.For(machop));
        runner.Start(ScriptLibrary.Default.Find(FieldScripts.Pokemon)!, machop);
        runner.RunToEnd();
        Assert.Contains("cry Machop", host.Log);
        Assert.Equal("Maaa... CHOP!", Assert.Single(host.Transcript).Text);

        // A form cries as its form; a script that belongs to nobody has no cry of its own
        var origin = new NPC { NpcType = NPC.PokemonType, Name = "Giratina", Species = "Giratina-Origin" };
        runner.Start(ScriptLibrary.Default.Find(FieldScripts.Pokemon)!, origin);
        runner.RunToEnd();
        Assert.Contains("cry Giratina-Origin", host.Log);
        var crying = ScriptLibrary.FromSources(("test", "script S\n cry own"));
        var alone = new ScriptRunner(crying, new HeadlessScriptHost());
        alone.Start(crying.All.Single(), Trainer());
        Assert.Contains("no cry of its own", Assert.Throws<ScriptException>(() => alone.RunToEnd()).Message);
    }

    [Fact]
    public void ItemsAreTakenAllOrNotAtAll()
    {
        var host = Run("""
            script S
              additem "Coupon 1" 2
              if item "Coupon 1" >= 2 say "Two coupons."
              take "Coupon 1" 3
              if result == 0 say "Not three, so none are taken."
              take "Coupon 1" 2
              if result == 1 say "Two taken."
              if not item "Coupon 1" say "None left."
            """);

        Assert.Equal(new[] { "Two coupons.", "Not three, so none are taken.", "Two taken.", "None left." }, Said(host));
        Assert.Equal(0, host.Bag.GetQuantity(ItemDatabase.Get("Coupon 1")!));
        // Putting an item in the bag without a word plays nothing
        Assert.DoesNotContain(host.Log, l => l.StartsWith("fanfare"));
    }

    [Fact]
    public void APokemonGivenJoinsTheTeamOrGoesToThePcWhenItIsFull()
    {
        var host = Run("""
            script S
              givepokemon "Starly" 4
              if result == 1 say "On the team."
              givepokemon "Bidoof" 3
              if result == 2 say "Sent to the PC."
              if has "Starly" say "A Starly is with you."
              if party == 6 say "Six."
            """, h =>
        {
            for (int i = 0; i < 5; i++) h.Party.Add(new Pokemon(PokemonDatabase.Get("Shinx")!, 3));
        });

        Assert.Equal(new[] { "On the team.", "Sent to the PC.", "A Starly is with you.", "Six." }, Said(host));
        Assert.Equal(("Starly", 4), (host.Party.Members[5].Species.Name, host.Party.Members[5].Level));
        Assert.Equal("Bidoof", host.Box.Single().Species.Name);
    }

    [Fact]
    public void APokemonGivenHoldingAnItemComesWithIt()
    {
        // Plan 21 · H6: the Weather Institute's Castform comes holding Mystic Water, as Emerald's does
        var host = Run("""
            script S
              givepokemon "Castform" 25 holding "Mystic Water"
              givepokemon "Starly" 4
            """);

        Assert.Equal("Mystic Water", host.Party.Members[0].HeldItem?.Name);
        Assert.Null(host.Party.Members[1].HeldItem);
    }

    [Fact]
    public void APokemonGivenKnowingAMoveHasItInItsFirstPlace()
    {
        // Plan 20 · J11, part c: the Dragon Shrine's elder gives a Dratini that knows Extreme Speed, in place of the
        // first of the moves its level gives it; the others stay
        var host = Run("""
            script S
              givepokemon "Dratini" 15 knowing "Extreme Speed"
              givepokemon "Dratini" 15
            """);

        var taught = host.Party.Members[0];
        var plain = host.Party.Members[1];
        Assert.Equal("Extreme Speed", taught.Moves[0].Name);
        Assert.DoesNotContain(plain.Moves, m => m.Name == "Extreme Speed");
        Assert.Equal(plain.Moves.Skip(1).Select(m => m.Name), taught.Moves.Skip(1).Select(m => m.Name));
    }

    [Fact]
    public void APokemonMetSomewhereIsAskedForByWhereItWasMet()
    {
        // Plan 20 · J8, part b: Warden Baoba's tests ask for a Geodude caught in the Safari Zone, not any Geodude
        var host = Run("""
            script S
              if has "Geodude" met "Safari Zone" say "From the zone."
              if has "Geodude" say "A Geodude."
              if not has "Sandshrew" met "Safari Zone" say "No Sandshrew from the zone."
            """, h =>
        {
            h.Party.Add(new Pokemon(PokemonDatabase.Get("Geodude")!, 3) { MetLocation = "Route 46" });
            h.Party.Add(new Pokemon(PokemonDatabase.Get("Sandshrew")!, 3) { MetLocation = "Route 46" });
        });
        Assert.Equal(new[] { "A Geodude.", "No Sandshrew from the zone." }, Said(host));

        host = Run("""
            script S
              if has "Geodude" met "Safari Zone" say "From the zone."
            """, h => h.Party.Add(new Pokemon(PokemonDatabase.Get("Geodude")!, 3) { MetLocation = "Safari Zone" }));
        Assert.Equal(new[] { "From the zone." }, Said(host));
    }

    [Fact]
    public void BadgesAndMoneyAreGivenAndAskedAbout()
    {
        var host = Run("""
            script S
              if not badge coal say "No Coal Badge yet."
              givebadge coal
              givebadge forest
              if badge coal say "The Coal Badge!"
              if badges >= 2 say "Two badges."
              givemoney 500
              takemoney 2000
              if result == 0 say "Can't pay that."
              takemoney 300
              if result == 1 say "Paid."
              if money == 1200 say "1200 left."
            """, h => h.Money = 1000);

        Assert.Equal(new[] { "No Coal Badge yet.", "The Coal Badge!", "Two badges.", "Can't pay that.", "Paid.", "1200 left." }, Said(host));
        Assert.Equal(0b11, host.Story.BadgeMask("Sinnoh"));
    }

    [Fact]
    public void ABadgeOfAnotherRegionIsGivenAndAskedAboutByItsRegion()
    {
        // Plan 20 · J15, part b: HeartGold's Kanto Gyms are Johto's maps and give Kanto's Badges
        var host = Run("""
            script S
              if not badge thunder of kanto say "No Thunder Badge yet."
              givebadge thunder of kanto
              if badge thunder of kanto say "The Thunder Badge!"
              if badges of kanto == 1 say "One of Kanto's."
              if badges == 0 say "None of this region's."
            """);

        Assert.Equal(new[] { "No Thunder Badge yet.", "The Thunder Badge!", "One of Kanto's.", "None of this region's." }, Said(host));
        Assert.True(host.Story.HasBadge(RegionDatabase.Kanto, "Thunder"));
        Assert.Equal(0, host.Story.BadgeMask("Sinnoh"));
        Assert.Throws<ScriptException>(() => ScriptParser.Parse("town", "script A\n givebadge coal of kanto"));
    }

    [Fact]
    public void TheTeamIsHealed()
    {
        var host = Run("script S\n heal", h =>
        {
            var hurt = new Pokemon(PokemonDatabase.Get("Turtwig")!, 5);
            hurt.CurrentHP = 1;
            h.Party.Add(hurt);
        });

        Assert.Equal(host.Party.Members[0].MaxHP, host.Party.Members[0].CurrentHP);
    }

    // ------------------------------------------------------------------ battles

    private const string BattleScript = """
        script S
          if defeated self goto Beaten
          trainerline before
          battle self
          setflag FLAG_AFTER_THE_BATTLE
          say "Well fought."
          end
        label Beaten
          trainerline after
        """;

    [Fact]
    public void ABattleWonGoesOnAndTheTrainerIsBeatenFromThenOn()
    {
        var trainer = Trainer(prize: 120);
        var host = Run(BattleScript, h => h.Money = 1000, trainer);

        Assert.Equal(new[] { "Let's battle!", "Well fought." }, Said(host));
        Assert.True(trainer.HasBattled);
        Assert.True(host.Story.HasDefeated("tester"));
        Assert.Equal(1120, host.Money);

        // Spoken to again, they have only their last word
        var (again, second) = Ready(BattleScript, subject: trainer);
        again.RunToEnd();
        Assert.Equal(new[] { "You're strong." }, Said(second));
    }

    [Fact]
    public void ABattleLostEndsTheScriptThere()
    {
        var trainer = Trainer();
        var (runner, host) = Ready(BattleScript, subject: trainer);
        host.Fight = _ => BattleOutcome.Lost;
        runner.RunToEnd();

        Assert.Equal(new[] { "Let's battle!" }, Said(host));
        Assert.False(host.Story.Has("FLAG_AFTER_THE_BATTLE"));
        Assert.True(runner.EndedInDefeat);
        Assert.False(trainer.HasBattled);
    }

    /// <summary>
    /// A battle with no Pokémon of the player's able to fight is never started: a line says why and the script ends
    /// there, the trainer still unbeaten and whatever came after the battle still to come. A game whose first Pokémon
    /// went missing battled anyway, and every battle ended the game.
    /// </summary>
    [Fact]
    public void NoBattleIsStartedWithoutAPokemonToFightIt()
    {
        var trainer = Trainer();
        var (runner, host) = Ready(BattleScript, subject: trainer);
        host.NeedsPokemon = true;
        runner.RunToEnd();

        Assert.Equal(new[] { "Let's battle!", $"{host.PlayerName} has no Pokémon that can battle!" }, Said(host));
        Assert.DoesNotContain(host.Log, l => l.StartsWith("battle"));
        Assert.False(host.Story.Has("FLAG_AFTER_THE_BATTLE"));
        Assert.False(host.Story.HasDefeated("tester"));
        Assert.False(runner.EndedInDefeat);

        // A wild Pokémon put in the player's way waits too, and is met once the player has a Pokémon
        const string wild = "script S\n wildbattle \"Starly\" 2\n setflag FLAG_MET";
        var alone = Run(wild, h => h.NeedsPokemon = true);
        Assert.DoesNotContain(alone.Log, l => l.StartsWith("wildbattle"));
        Assert.False(alone.Story.Has("FLAG_MET"));
        var withOne = Run(wild, h =>
        {
            h.NeedsPokemon = true;
            h.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 5));
        });
        Assert.Contains(withOne.Log, l => l.StartsWith("wildbattle Starly 2"));
        Assert.True(withOne.Story.Has("FLAG_MET"));
    }

    [Fact]
    public void ABattleThatMayBeLostGoesOnEitherWay()
    {
        const string source = """
            script S
              battle self canlose
              if won say "You won."
              if lost say "You lost, and the story goes on."
              if result == 0 setflag FLAG_LOST
            """;

        var (runner, host) = Ready(source, subject: Trainer());
        host.Fight = _ => BattleOutcome.Lost;
        runner.RunToEnd();

        Assert.Equal(new[] { "You lost, and the story goes on." }, Said(host));
        Assert.True(host.Story.Has("FLAG_LOST"));
        Assert.False(runner.EndedInDefeat);
        Assert.Equal(new[] { "You won." }, Said(Run(source, subject: Trainer())));
    }

    [Theory]
    [InlineData(BattleOutcome.Won, 1)]
    [InlineData(BattleOutcome.Fled, 2)]
    [InlineData(BattleOutcome.Caught, 3)]
    public void AWildPokemonPutInThePlayersWayTellsHowItEnded(BattleOutcome outcome, int result)
    {
        var host = Run("script S\n wildbattle \"Starly\" 2\n setvar VAR_ENDED 0\n if result == 1 setvar VAR_ENDED 1\n if result == 2 setvar VAR_ENDED 2\n if result == 3 setvar VAR_ENDED 3",
            h => h.Fight = _ => outcome);

        Assert.Equal(result, host.Story.Var("VAR_ENDED"));
        Assert.Contains($"wildbattle Starly 2 {outcome}", host.Log);
        // One that was caught is the player's
        Assert.Equal(outcome == BattleOutcome.Caught ? 1 : 0, host.Party.Count);
    }

    [Fact]
    public void TwoTrainersBattledAtOnceAreBothBeatenAndAPartnerByIdIsPlatinums()
    {
        var first = Trainer("grunt_a", "Ann", prize: 100);
        var second = Trainer("grunt_b", "Bob", prize: 200);
        var (runner, host) = Ready("""
            script S
              battle grunt_a and grunt_b with "cheryl_eterna_forest"
            """);
        host.Map = Room(first, second);
        host.Money = 0;
        runner.RunToEnd();

        Assert.Contains("battle grunt_a and grunt_b with cheryl_eterna_forest Won", host.Log);
        Assert.True(host.Story.HasDefeated("grunt_a"));
        Assert.True(host.Story.HasDefeated("grunt_b"));
        Assert.Equal(300, host.Money);
        Assert.Empty(host.Problems);
    }

    [Fact]
    public void TheCatchingLessonIsTheAssistantsAndTellsOfACatch()
    {
        var host = Run("script S\n catchinglesson \"Bidoof\" 2\n if result == 3 setflag FLAG_SHOWN");

        Assert.True(host.Story.Has("FLAG_SHOWN"));
        Assert.Contains("catchinglesson Bidoof 2 Caught", host.Log);
        // What the assistant caught isn't the player's
        Assert.Equal(0, host.Party.Count);
    }

    [Fact]
    public void ACatchingLessonMayBeShownBySomeoneElseWithTheirOwnPokemon()
    {
        // Plan 21 · H2: Wally catches his Ralts with his father's Zigzagoon
        var host = Run("script S\n catchinglesson \"Ralts\" 5 by \"Wally\" \"Zigzagoon\" 7");
        Assert.Contains("catcher Wally Zigzagoon 7", host.Log);
        Assert.Contains("catchinglesson Ralts 5 Caught", host.Log);
        Assert.Equal(0, host.Party.Count);
    }

    [Fact]
    public void AWildBattleThatCantBeFledSaysSo()
    {
        var host = Run("script S\n wildbattle \"Giratina\" 47 nofleeing", h => h.Fight = _ => BattleOutcome.Won);
        Assert.Contains("wildbattle Giratina 47 nofleeing Won", host.Log);
    }

    [Fact]
    public void AShinyWildPokemonIsShinyWhenCaught()
    {
        // Plan 20 · J11: the Lake of Rage's red Gyarados, met as the original's script asks, a shiny one
        var host = Run("script S\n wildbattle \"Gyarados\" 30 nofleeing shiny", h => h.Fight = _ => BattleOutcome.Caught);
        Assert.Contains("wildbattle Gyarados 30 nofleeing Caught", host.Log);
        var caught = Assert.Single(host.Party.Members, p => p.Species.Name == "Gyarados");
        Assert.True(caught.IsShiny);
        Assert.Equal(30, caught.Level);
    }

    // ------------------------------------------------------------------ people and the field

    private static Map Room(params NPC[] people)
    {
        var map = new Map(12, 12) { Name = "Room" };
        foreach (var npc in people) map.NPCs.Add(npc);
        return map;
    }

    private static NPC Person(string key, int x, int y, string? name = null) =>
        new() { Key = key, Name = name ?? key, GridX = x, GridY = y };

    [Fact]
    public void PeopleWalkAndTurnWhereAScriptSendsThem()
    {
        var rival = Person("rival", 5, 5, "Barry");
        var (runner, host) = Ready("""
            script S
              walk rival up 2 right 3
              face rival player
              walk player down 2
              face player Barry
              place rival 1 1 left
            """);
        host.Map = Room(rival);
        host.PlayerTile = (8, 6);
        runner.RunToEnd();

        // Up two and right three from 5,5 is 8,3; the player went from 8,6 to 8,8 and turned back to look up at him
        Assert.Equal((8, 8), host.PlayerTile);
        Assert.Equal(Direction.Up, host.PlayerFacing);
        Assert.Equal((1, 1, Direction.Left), (rival.GridX, rival.GridY, rival.Facing));
        Assert.Empty(host.Problems);
    }

    [Fact]
    public void ASceneMakesPeopleActHoldAFaceWalkOnTheSpotAndStepBack()
    {
        // Every word of plan 11 · C11 in one scene, played with no screen
        var rival = Person("rival", 5, 5, "Barry");
        var (runner, host) = Ready("""
            script S
              act rival wave
              act rival nod 2
              act rival cheer
              act rival surprised
              act rival bow
              act rival shrug
              act rival point
              act rival laugh 3
              act player jump
              mood rival angry
              mood player happy
              walk rival onspot left 2
              walk rival back down
              walk player onspot up back right
              walk player left
            """);
        host.Map = Room(rival);
        host.PlayerTile = (8, 6);
        runner.RunToEnd();

        Assert.Equal(new[]
        {
            "act Barry Wave", "act Barry Nod 2", "act Barry Cheer", "act Barry Surprised", "act Barry Bow", "act Barry Shrug",
            "act Barry Point", "act Barry Laugh 3", "act player Jump", "mood Barry Angry", "mood player Happy",
            "walk Barry onspot left onspot left", "walk Barry back down", "walk player onspot up back right"
        }, host.Log);
        Assert.Equal(Mood.Angry, rival.Mood);
        Assert.Equal(Mood.Happy, host.PlayerMood);
        // On the spot he turned and stayed; a step back down kept him looking left
        Assert.Equal((5, 6, Direction.Left), (rival.GridX, rival.GridY, rival.Facing));
        // The player turned up on the spot, stepped back to the right still looking up, and then walked left as ever
        Assert.Equal((8, 6), host.PlayerTile);
        Assert.Equal(Direction.Left, host.PlayerFacing);
        Assert.Empty(host.Problems);

        // What each line read
        var code = ScriptParser.Parse("test", "script S\n act rival laugh 3\n mood player sad\n walk self back up 2 onspot down")[0].Code;
        Assert.Equal((Op.Act, "rival", Gesture.Laugh, 3), (code[0].Op, code[0].Name, code[0].Gesture, code[0].Number));
        Assert.Equal((Op.Mood, "player", Mood.Sad), (code[1].Op, code[1].Name, code[1].Mood));
        Assert.Equal(new[]
        {
            new ScriptStep(Direction.Up, ScriptStepKind.Back), new ScriptStep(Direction.Up, ScriptStepKind.Back),
            new ScriptStep(Direction.Down, ScriptStepKind.OnSpot)
        }, code[2].Path);
        Assert.Equal(1, ScriptParser.Parse("test", "script S\n act self wave")[0].Code[0].Number);
    }

    [Fact]
    public void SomeoneTurnsToLookAtSomeoneElse()
    {
        Assert.Equal(Direction.Left, ScriptRunner.Toward((5, 5), (2, 5)));
        Assert.Equal(Direction.Right, ScriptRunner.Toward((5, 5), (9, 6)));
        Assert.Equal(Direction.Up, ScriptRunner.Toward((5, 5), (5, 1)));
        Assert.Equal(Direction.Down, ScriptRunner.Toward((5, 5), (6, 9)));
        Assert.Null(ScriptRunner.Toward((5, 5), (5, 5)));
    }

    [Fact]
    public void AWalkIntoAWallIsAProblemTheHostNotes()
    {
        var (runner, host) = Ready("script S\n walk player right 2\n walk player up 9");
        host.Map = Room();
        host.Map.SetSolid(5, 4, true);
        host.PlayerTile = (4, 4);
        runner.RunToEnd();

        Assert.Equal(new[] { "the player walks into something solid at 5,4", "the player walks off the map at 6,-1" },
            host.Problems.Take(2));
    }

    [Fact]
    public void SomeoneAScriptHidesIsOffTheMapAndCanStillBeNamed()
    {
        var guard = Person("guard", 4, 4);
        var library = ScriptLibrary.FromSources(("test", "script Hide\n hide guard\nscript Show\n show guard"));
        var host = new HeadlessScriptHost { Map = Room(guard) };
        var runner = new ScriptRunner(library, host);

        runner.Start(library.Find("test.Hide")!);
        runner.RunToEnd();
        Assert.Empty(host.Map!.NPCs);
        Assert.Same(guard, host.Map.Absent.Single());

        // Off the map, a script still finds them by name: that is how they are brought back
        runner.Start(library.Find("test.Show")!);
        runner.RunToEnd();
        Assert.Same(guard, host.Map.NPCs.Single());
        Assert.Empty(host.Map.Absent);
    }

    [Fact]
    public void ANameNobodyHasIsToldWithTheLine()
    {
        var (runner, host) = Ready("script S\n say \"Hm.\"\n face nobody up");
        host.Map = Room();
        var wrong = Assert.Throws<ScriptException>(() => runner.RunToEnd());
        Assert.Equal("test.txt(3): nobody on this map is called 'nobody'.", wrong.Message);

        // And "self" where nobody started the script
        var (alone, _) = Ready("script S\n face self up");
        Assert.Contains("'self' is nobody here", Assert.Throws<ScriptException>(() => alone.RunToEnd()).Message);
    }

    [Fact]
    public void TheRestIsHandedToTheHostAsWritten()
    {
        var host = Run("""
            script S
              emote player exclaim
              camera pan 10 12
              camera shake
              camera release
              fade out
              warp "PlayerHouse" 4 5 up
              fade in
              music "sinnoh/jubilife"
              music area
              music stop
              fanfare heal
              sound "select"
              shop
              pc
            """);

        Assert.Equal(new[]
        {
            "emote player Exclaim", "camera Pan 10 12", "camera Shake", "camera Release", "fade out", "warp PlayerHouse 4 5",
            "fade in", "music sinnoh/jubilife", "music area", "music stop", "fanfare FanfareHeal", "sound select", "open Shop", "open Pc"
        }, host.Log);
        Assert.Equal(((4, 5), Direction.Up), (host.PlayerTile, host.PlayerFacing));
    }

    [Fact]
    public void AScriptThatMayShowNothingIsStoppedWhenItTries()
    {
        var library = ScriptLibrary.FromSources(("test", "script S\n setflag FLAG_FINE\n say \"Not fine.\""));
        var host = new HeadlessScriptHost { ShowsNothing = true };
        var runner = new ScriptRunner(library, host);
        runner.Start(library.All.Single());

        Assert.Contains("say something", Assert.Throws<ScriptException>(() => runner.RunToEnd()).Message);
        Assert.True(host.Story.Has("FLAG_FINE"));
    }

    /// <summary>A host that only notes which answer backing out of each question would give.</summary>
    private sealed class Asking : IScriptHost
    {
        private readonly List<int> cancels;
        private readonly HeadlessScriptHost inner = new();

        public Asking(List<int> cancels) => this.cancels = cancels;

        public void Ask(string? speaker, string question, IReadOnlyList<string> answers, int cancel) => cancels.Add(cancel);

        public StoryState Story => inner.Story;
        public Party Party => inner.Party;
        public Inventory Bag => inner.Bag;
        public Poketch Poketch => inner.Poketch;
        public SafariGame Safari => inner.Safari;
        public BugContest BugContest => inner.BugContest;
        public AthlonRecords Athlon => inner.Athlon;
        public void PutInBox(Pokemon pokemon) => inner.PutInBox(pokemon);
        public int SeenInSinnoh => inner.SeenInSinnoh;
        public SpecialEncounters Encounters => inner.Encounters;
        public BerryPatches Berries => inner.Berries;
        public ApricornBox Apricorns => inner.Apricorns;
        public string? ChosenItem => inner.ChosenItem;
        public PoffinCase Poffins => inner.Poffins;
        public DayCare DayCare => inner.DayCare;
        public bool Hatch() => inner.Hatch();
        public void Seen(PokemonSpecies species) => inner.Seen(species);
        public void ContactAdded(PokemonPlatinumEngine.Models.PhoneContact contact) => inner.ContactAdded(contact);
        public PokemonPlatinumEngine.Models.SuperContests.FashionCase FashionCase => inner.FashionCase;
        public PokemonPlatinumEngine.Models.SuperContests.ContestOutcome? ContestOutcome => inner.ContestOutcome;
        public void HoldContest(int slot, ContestStat category, PokemonPlatinumEngine.Models.SuperContests.ContestRank rank, PokemonPlatinumEngine.Models.SuperContests.ContestMode mode) => inner.HoldContest(slot, category, rank, mode);
        public SealCase SealCase => inner.SealCase;
        public PokemonPlatinumEngine.Models.SuperContests.ContestRecords ContestRecords => inner.ContestRecords;
        public PokemonPlatinumEngine.Models.Underground.UndergroundState Underground => inner.Underground;
        public int UndergroundAct(string what, NPC? subject) => inner.UndergroundAct(what, subject);
        public List<PokemonPlatinumEngine.Models.StoredDecoration> Decorations => inner.Decorations;
        public int SecretBaseAct(string what) => inner.SecretBaseAct(what);
        public PokemonPlatinumEngine.Models.Contest.HoennContestRecords HoennContests => inner.HoennContests;
        public PokeblockCase PokeblockCase => inner.PokeblockCase;
        public void HoldAppeals(int slot, ContestStat category, PokemonPlatinumEngine.Models.Contest.AppealRank rank) => inner.HoldAppeals(slot, category, rank);
        public PokemonPlatinumEngine.Models.Contest.AppealOutcome? AppealOutcome => inner.AppealOutcome;
        public void BlendPokeblocks(int others) => inner.BlendPokeblocks(others);
        public bool PokeblockKept => inner.PokeblockKept;
        public PokemonPlatinumEngine.Models.Pastimes Pastimes => inner.Pastimes;
        public PokemonPlatinumEngine.Models.VillaRecords VillaRecords => inner.VillaRecords;
        public int PastimeAct(string what, int number, NPC? subject) => inner.PastimeAct(what, number, subject);
        public PokemonPlatinumEngine.Models.Frontier.FrontierRecords Frontier => inner.Frontier;
        public PokemonPlatinumEngine.Models.Frontier.BattleTowerChallenge? Tower { get => inner.Tower; set => inner.Tower = value; }
        public PokemonPlatinumEngine.Models.Frontier.BattleFactoryChallenge? Factory { get => inner.Factory; set => inner.Factory = value; }
        public PokemonPlatinumEngine.Models.Frontier.BattleHallChallenge? Hall { get => inner.Hall; set => inner.Hall = value; }
        public PokemonPlatinumEngine.Models.Frontier.BattleCastleChallenge? Castle { get => inner.Castle; set => inner.Castle = value; }
        public PokemonPlatinumEngine.Models.Frontier.BattleArcadeChallenge? Arcade { get => inner.Arcade; set => inner.Arcade = value; }
        public PokemonPlatinumEngine.Models.Frontier.BattleDomeChallenge? Dome { get => inner.Dome; set => inner.Dome = value; }
        public PokemonPlatinumEngine.Models.Frontier.BattleVenueChallenge? Venue { get => inner.Venue; set => inner.Venue = value; }
        public PokemonPlatinumEngine.Models.Facilities.StreakChallenge? Facility { get => inner.Facility; set => inner.Facility = value; }
        public PokemonPlatinumEngine.Models.Frontier.BattlePikeChallenge? Pike { get => inner.Pike; set => inner.Pike = value; }
        public PokemonPlatinumEngine.Models.Frontier.BattlePyramidChallenge? Pyramid { get => inner.Pyramid; set => inner.Pyramid = value; }
        public PokemonPlatinumEngine.Models.Tournament? Tournament { get => inner.Tournament; set => inner.Tournament = value; }
        public void WalkWith(NPC? body, Pokemon? pokemon) => inner.WalkWith(body, pokemon);
        public int FrontierAct(string what, int number, NPC? subject) => inner.FrontierAct(what, number, subject);
        public IReadOnlyList<int> Entered => inner.Entered;
        public void FrontierBattle(Party team, IReadOnlyList<Trainer> foes, Trainer? partner, bool doubles, PokemonPlatinumEngine.Models.Frontier.FrontierConditions? conditions = null) => inner.FrontierBattle(team, foes, partner, doubles, conditions);
        public string DiggerName => inner.DiggerName;
        public int Random(int sides) => inner.Random(sides);
        public int BattleTurns => inner.BattleTurns;
        public int? HoneyTreeFaced => inner.HoneyTreeFaced;
        public uint TrainerNumber => inner.TrainerNumber;
        public TimeOfDay TimeOfDay => inner.TimeOfDay;
        public DayOfWeek Weekday => inner.Weekday;
        public int Hour => inner.Hour;
        public bool CameInFromOutdoors => inner.CameInFromOutdoors;
        public IEnumerable<Pokemon> Boxed => inner.Boxed;
        public Random Chance => inner.Chance;
        public int Money { get => inner.Money; set => inner.Money = value; }
        public string PlayerName => inner.PlayerName;
        public PlayerLook PlayerLook => inner.PlayerLook;
        public NPC? FindNpc(string name, string? place) => null;
        public (int X, int Y) TileOf(NPC? who) => (0, 0);
        public Direction FacingOf(NPC? who) => Direction.Down;
        public void Face(NPC? who, Direction direction) { }
        public void Place(NPC? who, int x, int y, Direction? facing) { }
        public void SetVisible(NPC who, bool visible) { }
        public void Walk(NPC? who, IReadOnlyList<ScriptStep> steps, bool fast) { }
        public bool Walking => false;
        public void Emote(NPC? who, EmoteBubble bubble, float seconds) { }
        public void Act(NPC? who, Gesture gesture, int times) { }
        public void Mood(NPC? who, Mood mood) { }
        public void Pose(NPC? who, Stance stance) { }
        public float Camera(CameraMove move, int x, int y, float seconds, float factor = 1f, NPC? who = null, IReadOnlyList<(int X, int Y)>? path = null) => 0f;
        public void Letterbox(bool on, float seconds) { }
        public void SlowMotion(float share, float seconds) { }
        public void Effect(SceneEffect kind, int x, int y, float seconds, Direction? way, bool hold) { }
        public void StopEffect(int x, int y) { }
        public float Anim(SetPiece piece, int count) => 0f;
        public float Shake(NPC? who, int times) => 0f;
        public float Flicker(NPC? who, int times) => 0f;
        public bool Busy => false;
        public void Say(string? speaker, IReadOnlyList<string> lines) { }
        public int Answer => 0;
        public void Battle(NPC trainer, NPC? second, Trainer? partner, bool mayLose, bool first, BattleTerms? terms = null) { }
        public void WildBattle(Pokemon wild, BattleKind kind, bool cannotFlee, LessonCatcher? catcher = null, BattleTerms? terms = null, bool mayLose = false) { }
        public BattleOutcome Outcome => BattleOutcome.Won;
        public void Open(ScriptScreen screen, NPC? subject, string? counter = null) { }
        public bool GivePokemon(Pokemon pokemon) => true;
        public void Warp(string map, int x, int y, Direction? facing) { }
        public void Fade(bool toBlack, float seconds) { }
        public void UseMove(FieldMove move, Pokemon user, NPC? subject) { }
        public bool Surf() => true;
        public bool Climb() => true;
        public bool Dive() => true;
        public bool Fly() => true;
        public bool Teleport() => true;
        public bool Escape() => true;
        public void Turnback() { }
        public void Defeat(string trainerId) { }
        public void TurnClock(int from, int to) { }
        public void PressButton(PastoriaWater.Button button) { }
        public void PressGearButton(SunyshoreGears.Button kind) { }
        public void RotateTiles(MossdeepTiles.Colour colour) { }
        public bool TriggerLift() => false;
        public bool LiftNotUsed() => true;
        public void TravelWith(NPC? who, string? trainerId) { }
        public string? Partner => null;
        public bool Trade(string trade, int slot) => false;
        public void EnterHallOfFame() { }
        public void Note(JournalEvent line) { }
        public bool SweetScent() => false;
        public bool SmashEncounter() => false;
        public void Music(string? song) { }
        public void Fanfare(MusicRole role) { }
        public void GiveGarment(string id) { }
        public void Sound(string name) { }
        public void Cry(string species) { }
        public bool NationalDex => inner.NationalDex;
        public bool Save() => inner.Save();
        public void GiveNationalDex() => inner.GiveNationalDex();
        public int LeagueVictories => inner.LeagueVictories;
        public bool Cycling => inner.Cycling;
        // (A host that asks nothing of scenes: nothing is skipped here, plan 12 · Q20)
        public bool Skipping => false;
        public void Elapse(float seconds) { }
        public void Arrive() { }
        public void BeginSkipping() { }
        public void EndSkipping() { }
        public void SceneBegins(string key) { }
        public void SceneEnds(string key, bool seen) { }
    }
}
