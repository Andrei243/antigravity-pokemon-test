# Plan 46 · CP20: the Romanian to review (the first sitting, 2026-12-06)

Every Romanian word and line CP20's first sitting wrote, for the user's review (plan 46 · decision 7: Carpathia's
Romanian is the user's to correct), beside [CP18's](CP18-romanian-review.md) and [CP19's](CP19-romanian-review.md).
Nothing here is from a game. Lines are under `PokemonPlatinumEngine/Data/text/ro/`; correct them there (or tell the
session) and keep each `en` as it is.

## Romanian inside the English

| Word | Where | Meant | Sure? |
|---|---|---|---|
| Chipeana | the plateau's town, `world.json`'s area name, the lines | from *chip*, face: the town under the stone faces | Check |
| Platoul Chipurilor | the high plateau above the town | the plateau of the faces | Check |
| zburător | Ruxandra's way off the heights, in the English too ("the zburător's way") | the flying one of the tales | Sure |
| Zmeu | Octavian's tale | the dragon-man of the tales | Sure |
| Octavian Chipescu | the Psychic leader | given name; *Chipescu* from *chip* | Check |
| Ruxandra | the traveller of I-1 | given name | Sure |
| Sorin, Ileana | the gym's two trainers | given names | Sure |

## The objectives (`text/ro/ui.json`, `objectives`)

| English | Romanian |
|---|---|
| Win a badge from one of Carpathia's leaders: Pescărușa's on the coast, Plaureni's in the delta, or Chipeana's, east on Route 9. | Câștigă o insignă de la unul dintre liderii Carpatiei: cel din Pescărușa, de pe coastă, cel din Plaureni, din deltă, sau cel din Chipeana, spre est pe Drumul 9. |
| Something is happening in Ochișoara's market, under the clock tower. Go and see. | Se întâmplă ceva în piața Ochișoarei, sub turnul cu ceas. Du-te să vezi. |
| Win a second badge. Ruxandra said she would wait for you at the stone faces above Chipeana. | Câștigă a doua insignă. Ruxandra a spus că te așteaptă la chipurile de piatră de deasupra Chipeanei. |
| Climb to the stone faces above Chipeana, east on Route 9, where Ruxandra is waiting. | Urcă la chipurile de piatră de deasupra Chipeanei, spre est pe Drumul 9, unde te așteaptă Ruxandra. |
| Win a third badge from Carpathia's leaders. | Câștigă a treia insignă de la liderii Carpatiei. |

(The English column gives the sense; the files' own English is the reference.)

## The scripts' and the rooms' lines (`text/ro/scripts/`, `text/ro/maps/`)

| English | Romanian |
|---|---|
| A crowd has gathered in the square. Two men with a gold sunburst on their coats are carrying the market's clocks to a cart. | S-a strâns lume în piață. Doi bărbați cu un soare de aur pe haine cară ceasurile din piață într-o căruță. |
| Every clock in the market, at twice the price! Cuckoo clocks, mantel clocks, pocket watches. We'll take them all. | Toate ceasurile din piață, la preț dublu! Ceasuri cu cuc, ceasuri de cămin, ceasuri de buzunar. Le luăm pe toate. |
| Have a brochure, young one. Team Zenith brings you a Day Without End. Where we're going, nobody will need the time. | Ia o broșură, tinere. Echipa Zenit îți aduce o Zi fără Sfârșit. Acolo unde mergem noi, nimeni n-o să mai aibă nevoie de oră. |
| {player}! That's my grandfather's clock on their cart! He's had it fixed four times and it still runs slow! | {player}! Ăla de pe căruța lor e ceasul bunicului meu! L-a dus la reparat de patru ori și tot rămâne în urmă! |
| You there, put it back! I'll battle you for it. {player}, the other one's yours! | Hei, tu, pune-l la loc! Mă lupt cu tine pentru el. {player}, celălalt e al tău! |
| {rival} squares off with the first Stiller by the well. | {rival} îl înfruntă pe primul Stiller lângă fântână. |
| A child who still counts the hours. How quaint. Come, let's see how long your Pokémon keep running. | Un copil care încă numără orele. Ce pitoresc. Haide, să vedem cât mai merg Pokémonii tăi. |
| Stopped, like a watch with no hands. No matter. A day without end doesn't need to win every battle. | Oprit, ca un ceas fără limbi. Nu contează. O zi fără sfârșit n-are nevoie să câștige fiecare luptă. |
| Woman | Femeie |
| Who sold you the hands? | Cine v-a vândut limbile? (*limbile* is a clock's hands: Check that the double sense reads) |
| ...Nobody sold us anything. Come, the cart's full. We're done here. | ...Nimeni nu ne-a vândut nimic. Hai, căruța e plină. Am terminat aici. |
| The Stillers hurried off down the street, leaving the cart and the clocks standing in the square. | Stillerii au plecat în grabă pe stradă și au lăsat căruța și ceasurile în mijlocul pieței. |
| They ran! And they left Grandfather's clock. Hey, thank you, whoever you are. You scared them off with one question. | Au fugit! Și au lăsat ceasul bunicului. Hei, mulțumesc, oricine ai fi. I-ai speriat cu o singură întrebare. |
| Ruxandra. Just Ruxandra. Those sunbursts will be back, and the clocks are only the beginning of what they'll buy. | Ruxandra. Doar Ruxandra. Sorii ăia de aur o să se întoarcă, iar ceasurile sunt abia începutul a ce vor cumpăra. |
| The night has three brothers. The last of them always comes. My family's name is his. | Noaptea are trei frați. Ultimul dintre ei vine întotdeauna. Numele familiei mele e numele lui. |
| If you want the rest of it, find me at the stone faces above Chipeana, east through the mountains on Route 9. | Dacă vrei restul, caută-mă la chipurile de piatră de deasupra Chipeanei, spre est prin munți, pe Drumul 9. |
| Ruxandra walked away east, a wooden horn on her back. She never once looked round. | Ruxandra a plecat spre răsărit, cu un bucium de lemn în spate. Nu s-a uitat înapoi nici măcar o dată. |
| Three brothers? The night? I've heard every tale in the village and never that one. I'm going to find out. See you! | Trei frați? Noaptea? Am auzit toate poveștile din sat și pe asta niciodată. Mă duc să aflu. Ne vedem! |
| You came. Good. Look down: the whole village is under the edge, and nobody up here has ever taken the stairs. | Ai venit. Bine. Uită-te în jos: tot satul e sub buză, și nimeni de aici n-a luat vreodată scările. |
| The old fliers had a way off the heights. The zburător's way, my grandmother called it. You trust the wind, and step. | Zburătorii de demult aveau un fel de a coborî de pe înălțimi. Calea zburătorului, îi zicea bunica. Te încrezi în vânt și faci un pas. |
| You don't fall, if you don't want to. You open your arms and you glide. I'll show you once. Watch the wind, not me. | Nu cazi, dacă nu vrei. Îți deschizi brațele și plutești. Îți arăt o dată. Uită-te la vânt, nu la mine. |
| Ruxandra stepped off the cliff's edge, and her coat caught the wind like a wing. She sailed down over Chipeana's roofs. | Ruxandra a pășit peste marginea stâncii, iar haina i s-a umplut de vânt ca o aripă. A coborât în zbor peste acoperișurile Chipeanei. |
| {player} learned the zburător's way! Walk off a height, and press {key:confirm} as you fall to glide. | {player} a învățat calea zburătorului! Pășește de pe o înălțime și apasă {key:confirm} în cădere ca să plutești. |
| From far below, a horn sounds once over the village, and then nothing more. She is on her way to the coast. | De departe, de jos, un bucium sună o dată peste sat, apoi nimic. E pe drum spre coastă. |
| The faces are patient. So am I. Win another badge, and come and stand where I'm standing. I'll show you something. | Chipurile au răbdare. Și eu am. Mai câștigă o insignă și vino să stai unde stau eu. O să-ți arăt ceva. |
| Come and stand here, in front of the great face. Then I'll show you. | Vino și stai aici, în fața chipului celui mare. Apoi îți arăt. |
| This one is the oldest face on the plateau. The shepherds say it saw the Zmeu steal the sun, and has looked up ever since. | Acesta e cel mai vechi chip de pe platou. Ciobanii zic că l-a văzut pe Zmeu furând soarele și de atunci se tot uită în sus. |
| The Zmeu was a dragon of a man, scaled and proud. He climbed to the sky's edge, put the sun in his sack, and carried it home. | Zmeul era un om-balaur, solzos și mândru. S-a urcat până la marginea cerului, a pus soarele în sac și l-a dus acasă. |
| But a sun in a sack doesn't set. Noon stood over his castle for a year, and the grass burned, and nobody slept. | Dar un soare în sac nu apune. Amiaza a stat un an deasupra castelului său, iarba a ars și nimeni n-a dormit. |
| In a battle, tell his tale and the sun won't go down: fire burns hotter, and nothing that waits for the night can come. | Într-o luptă, spune-i povestea și soarele nu va apune: focul arde mai tare și nimic din ce așteaptă noaptea nu poate veni. |
| Ilie Sorescu says it's only a tale about a drought. Ilie doesn't come up here at noon. Come back and argue with me sometime. | Ilie Sorescu zice că e doar o poveste despre o secetă. Ilie nu urcă aici la amiază. Mai vino pe la mine să ne certăm. |
| Gym Guide | Ghidul Arenei |
| Octavian's Psychic types see your move before you make it. Bugs and ghosts and dark things don't care what he sees. | Pokémonii de tip Psihic ai lui Octavian îți văd mutarea înainte s-o faci. Gângăniilor, fantomelor și celor întunecați nu le pasă ce vede el. |
| The Psychic Badge! He's gone up the ramp to the great face on the plateau. He tells his tale nowhere else. | Insigna Psihic! A urcat pe rampă la chipul cel mare de pe platou. Povestea lui n-o spune nicăieri altundeva. |
| Good morning. I teach Chipeana's children to read, and I argue with Ilie Sorescu about the sky. He's wrong, mostly. | Bună dimineața. Îi învăț pe copiii Chipeanei să citească și mă cert cu Ilie Sorescu despre cer. El greșește, de cele mai multe ori. |
| The faces have been looking down at this village for longer than there have been clocks. Let's see what they see in you! | Chipurile se uită de sus la satul ăsta de mai demult decât există ceasuri. Să vedem ce văd ele în tine! |
| Well read. You saw the end of the lesson before I did. That's the Psychic Badge, fairly won. | Bine citit. Ai văzut sfârșitul lecției înaintea mea. Iată Insigna Psihic, câștigată cinstit. |
| {player} received the Psychic Badge from Octavian! | {player} a primit Insigna Psihic de la Octavian! |
| Every leader keeps a tale. Mine is told under the great face on the plateau. Take the ramp from the square. I'll be there. | Fiecare lider păstrează o poveste. A mea se spune sub chipul cel mare de pe platou. Urcă pe rampă din piață. Te aștept acolo. |
| The faces weather a finger's width a lifetime. I measure them every spring. This year, for the first time, they didn't. | Chipurile se macină cu un deget într-o viață de om. Le măsor în fiecare primăvară. Anul ăsta, pentru prima oară, nu s-au măcinat deloc. |
| Chipeana Gym | Arena din Chipeana |
| Gym Trainer Sorin: I already know how this ends. I'm just not allowed to tell you. Battle! | Antrenorul de Arenă Sorin: Știu deja cum se termină. Doar că n-am voie să-ți spun. La luptă! |
| Gym Trainer Sorin: I knew how it ended. I just hoped I was wrong. | Antrenorul de Arenă Sorin: Știam cum se termină. Doar speram să mă înșel. |
| Gym Trainer Ileana: Octavian taught me to read the faces. Yours says you're nervous! | Antrenoarea de Arenă Ileana: Octavian m-a învățat să citesc chipurile. Al tău zice că ești emoționat! (the player may be a girl: *emoționat(ă)*?) |
| Gym Trainer Ileana: I read that wrong. Go on, he's at the far end, by the window. | Antrenoarea de Arenă Ileana: Am citit greșit. Hai, mergi, e în capăt, lângă fereastră. |
| Chipeana Pokémon Center | Centrul Pokémon din Chipeana |
| Clerk: Welcome! Up here on the plateau the shop counter is in the Pokémon Center too. | Vânzător: Bun venit! Aici, sus pe platou, tejgheaua magazinului e tot în Centrul Pokémon. |
| Shepherd | Cioban |
| I brought the flock down from the plateau for the winter. The faces up there watched us go. They always do. | Am coborât turma de pe platou pentru iarnă. Chipurile de acolo s-au uitat după noi. Mereu se uită. |

## Not translated

The open places' own lines (Route 9's hiker, psychic and shepherd; Chipeana's stonecarver, girl, shepherdess and old
woman; the plateau's shepherd; the trainers' lines before and after their battles) speak English only: as CP18 and CP19 found, no language's files hold an open place's people yet.
