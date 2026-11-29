# Plan 46 · CP19: the Romanian to review (the first sitting, 2026-11-29)

Every Romanian word and line CP19's first sitting wrote, for the user's review (plan 46 · decision 7: Carpathia's
Romanian is the user's to correct), beside [CP18's](CP18-romanian-review.md). Nothing here is from a game. Lines are
under `PokemonPlatinumEngine/Data/text/ro/`; correct them there (or tell the session) and keep each `en` as it is.

## Romanian inside the English

| Word | Where | Meant | Sure? |
|---|---|---|---|
| Pescărușa | the port, `world.json`'s area name, the lines | the gulls' town (*pescăruș*, gull; approved with the map) | Check |
| Plaureni | the delta's reed village | from *plaur*, the delta's floating reed islands (approved with the map) | Check |
| Poiana Ielelor | the trampled reed meadow | the Ielele's glade (approved with the map) | Sure |
| Brațul Ielelor | the fairies' arm of the river, in the Romanian lines only | the fairies' arm | Check |
| lotcă | the boat Boatman Nae lends, in the English too | the delta's flat-bottomed fishing boat | Sure |
| spiriduș | the house sprite, in Nicoleta's tale | as the tale names it | Sure |
| Nicoleta Vălureanu, Pavel Stufaru, Sabina Oglindaru | the two leaders and the executive (the chapters' names) | | Sure |
| Toma, Ion, Nae, Bunica Veta, Marin, Irina, Tudor, Lia | the coast's people | given names | Sure |

## The trainer classes (`text/ro/ui.json`, `classes`)

| English | Romanian | Sure? |
|---|---|---|
| Zenith Executive | Executiv Zenit | Check (*Ofițer Zenit*? the class is a man's and a woman's) |
| Stiller | Stiller | Check (kept as a name; *Încremenitor*?) |
| Team Zenith (in Sabina's line) | Echipa Zenit | Check |
| the Water Badge, the Flying Badge | Insigna Apă, Insigna Zbor | Check (as the badges' names on the Trainer Card) |

## The scripts' and the rooms' lines (`text/ro/scripts/`, `text/ro/maps/`)

| English | Romanian |
|---|---|
| Fisherman Toma | Pescarul Toma |
| The Red River comes down out of the gorge in a hurry and slows for nobody. Go and see the professor first. | Râul Roșu coboară din strungă în grabă și nu încetinește pentru nimeni. Du-te întâi la profesoară. |
| The great river runs all the way down to the sea, past the delta's reeds, to the port at Pescărușa. | Râul Mare curge până la mare, pe lângă stufărișul deltei, până la portul din Pescărușa. |
| My boat's going down with the morning's catch. Want to come along? | Barca mea coboară cu peștele de dimineață. Vii cu mine? |
| Sit in the middle and don't lean out. The river's wide, but it remembers everyone who fell in. | Stai la mijloc și nu te apleca peste margine. Râul e lat, dar ține minte pe toți cei care au căzut în el. |
| Suit yourself. The boat goes down every day, and so does the river. | Cum vrei. Barca coboară în fiecare zi, și râul la fel. |
| Fisherman Ion | Pescarul Ion |
| Toma's cousin, at your service. He brings them down, I take them back up. The river likes it that way. | Vărul lui Toma, la dispoziția ta. El îi aduce în jos, eu îi duc înapoi în sus. Așa îi place râului. |
| Back up the great river to Vatra Nucului? | Înapoi în sus pe Râul Mare, la Vatra Nucului? |
| Upstream's slower. Bring a song if you have one. | În susul apei merge mai încet. Adu un cântec, dacă ai unul. |
| Whenever you're ready. The boat's here every tide. | Când ești gata. Barca e aici la fiecare maree. |
| Gym Guide | Ghidul Arenei |
| Nicoleta's Water types ride the tide in and out. Something with leaves or lightning won't mind getting wet. | Pokémonii de tip Apă ai Nicoletei vin și pleacă odată cu mareea. Ceva cu frunze sau cu fulgere nu se teme să se ude. |
| The Water Badge! She'll be in the old casino on the promenade. She likes to tell the sprite's tale where it lives. | Insigna Apă! O găsești în vechiul cazinou de pe faleză. Îi place să spună povestea spiridușului acolo unde trăiește. |
| Nicoleta | Nicoleta |
| High water was at ten past four this morning. I knew you'd come in on the next one. I'm Nicoleta, the leader here. | Fluxul a fost azi la patru și zece dimineața. Știam că vii cu următorul. Sunt Nicoleta, liderul de aici. |
| Professor Sorescu taught me that the sea keeps time better than any clock. Let's see if you can keep up with it! | Profesorul Sorescu m-a învățat că marea ține timpul mai bine decât orice ceas. Să vedem dacă poți ține pasul cu ea! |
| Out with the tide, and you're still standing. That's the Water Badge, fairly won. | A venit refluxul, și tu tot în picioare ești. Iată Insigna Apă, câștigată cinstit. |
| {player} received the Water Badge from Nicoleta! | {player} a primit Insigna Apă de la Nicoleta! |
| Every leader keeps a tale. Mine lives in the old casino on the promenade, in the card room. Come, I'll tell it there. | Fiecare lider păstrează o poveste. A mea trăiește în vechiul cazinou de pe faleză, în sala de cărți. Vino, ți-o spun acolo. |
| The tide tables say there's a storm in three weeks. Professor Sorescu says the sun says otherwise. We'll see. | Tabelele mareelor zic că vine o furtună peste trei săptămâni. Profesorul Sorescu zice că soarele spune altceva. Vom vedea. |
| The card room is as bright as noon. Gold light pours down from the dome, though the sun set an hour ago. | Sala de cărți e luminoasă ca la amiază. Din cupolă curge o lumină aurie, deși soarele a apus de o oră. |
| {rival} | {rival} |
| {player}! You saw it too? The sun's been down an hour and the whole town's still gold. Look up! | {player}! Ai văzut și tu? Soarele a apus de o oră și tot orașul e încă auriu. Uită-te în sus! |
| Sabina | Sabina |
| Isn't it lovely? A hundred mirrors on the dome, and every one of them gives the sunset back. Nobody here has to sleep. | Nu-i așa că e minunat? O sută de oglinzi pe cupolă, și fiecare dă apusul înapoi. Aici nimeni nu mai trebuie să doarmă. |
| I am Sabina Oglindaru, of Team Zenith. We are giving the country a day without end. Tonight, Pescărușa is the first. | Sunt Sabina Oglindaru, din Echipa Zenit. Dăruim țării o zi fără sfârșit. În noaptea asta, Pescărușa e primul. |
| A day without end? Then when does anyone sing under the stars? {player}, I'm not letting her keep the night! | O zi fără sfârșit? Și atunci când mai cântă cineva sub stele? {player}, nu-i las noaptea! |
| Two of you? Then two of us. Stiller, the circuit can wait a minute. | Doi? Atunci și noi doi. Stiller, circuitul poate să aștepte un minut. |
| Well. The rehearsal went better for you than for me. It was only a rehearsal, you understand. | Ei bine. Repetiția a mers mai bine pentru voi decât pentru mine. A fost doar o repetiție, să știți. |
| When the real dawn comes, it won't end, and there will be no circuit to break. Stiller, the lights. | Când vor veni zorile adevărate, nu se vor mai sfârși, și nu va mai fi niciun circuit de rupt. Stiller, luminile. |
| The mirrors go dark all at once. Night falls on the port in a single breath, and the sea is suddenly loud. | Oglinzile se sting toate deodată. Noaptea cade peste port într-o singură suflare, și marea se aude deodată tare. |
| Sabina was gone, and the Stiller with her. Out on the water, a boat's engine fades away to the south. | Sabina dispăruse, și Stillerul odată cu ea. Pe apă, motorul unei bărci se stinge spre sud. |
| There it is. The night! I knew it was hiding somewhere. You were great, {player}. I'll beat you myself next time. | Uite-o. Noaptea! Știam eu că se ascunde pe undeva. Ai fost grozav, {player}. Data viitoare te bat chiar eu. |
| In a dark window of the card room, a small shape peers out at the stars, and is gone. | Într-o fereastră întunecată a sălii de cărți, o mică siluetă privește la stele și dispare. |
| Keeper | Paznica |
| Fifty years since the last card was dealt in here. I still set out a biscuit for the sprite every night. It's always gone. | De cincizeci de ani nu s-a mai împărțit nicio carte aici. Tot îi las spiridușului un biscuit în fiecare seară. Dimineața nu mai e. |
| Mirrors on my dome! The cheek. The sprite was out on the sill all night after they went, looking at the stars. | Oglinzi pe cupola mea! Ce obrăznicie. După ce au plecat, spiridușul a stat toată noaptea pe pervaz, uitându-se la stele. |
| Every old house on the coast has a spiriduș, a sprite no bigger than a loaf, that lives behind the stove or under a table. | Fiecare casă veche de pe coastă are un spiriduș, un duh nu mai mare decât o pâine, care trăiește după sobă sau sub masă. |
| Treat it kindly and it doubles whatever you give your house. A spoonful of flour feeds two. A coin buys twice. | Poartă-te frumos cu el și îți dublează tot ce aduci în casă. O lingură de făină hrănește doi. Un ban cumpără de două ori. |
| This one has lived under the card tables since before my grandmother. It was born from the gamblers' luck, they say. | Acesta trăiește sub mesele de cărți de dinainte de bunica mea. S-a născut din norocul jucătorilor, așa se spune. |
| In a battle, tell its tale and the things you use work twice over. But leave it a biscuit, or it doubles your troubles too. | Într-o luptă, spune-i povestea și obiectele pe care le folosești lucrează de două ori. Dar lasă-i un biscuit, că altfel îți dublează și necazurile. |
| Tell it when it matters. And come back to the coast when the tide tables say something odd. They usually do. | Spune-o când contează. Și întoarce-te pe coastă când tabelele mareelor spun ceva ciudat. De obicei spun. |
| Boatman Nae | Barcagiul Nae |
| Nobody walks to Plaureni. The island's between two arms of the river, and the meadow's past the second. | Nimeni nu ajunge pe jos la Plaureni. Insula e între două brațe ale râului, iar poiana e dincolo de al doilea. |
| Want a boat? It's an old lotcă, flat-bottomed, but it floats. Bring it back when you leave the country. | Vrei o barcă? E o lotcă veche, cu fundul lat, dar plutește. Adu-o înapoi când pleci din țară. |
| {player} borrowed Boatman Nae's lotcă! Deep water in the delta can be crossed now. | {player} a împrumutat lotca barcagiului Nae! Acum poți trece apele adânci ale deltei. |
| Pole it along the reeds and mind the pelicans. They own the river, we only borrow it. | Împinge-o cu prăjina pe lângă stuf și ai grijă la pelicani. Râul e al lor, noi doar îl împrumutăm. |
| How's the lotcă? Keep it as long as you like. I've got three, and two of them leak. | Cum merge lotca? Ține-o cât vrei. Am trei, și două dintre ele iau apă. |
| Then it's a long swim. I don't recommend it. The pike are bigger than you'd think. | Atunci ai de înotat mult. Nu te sfătuiesc. Știucile sunt mai mari decât crezi. |
| Bunica Veta | Bunica Veta |
| The professor came all the way down from the plateau to write down my tale of the Ielele. My grandson still sends her feathers. | Profesoara a coborât tocmai de pe platou ca să-mi scrie povestea Ielelor. Nepotul meu încă îi trimite pene. |
| Don't go to the trampled meadow at night unless you're with someone who knows it. The fairies dance there, and they take what they like. | Nu te duce noaptea în poiana călcată decât cu cineva care o cunoaște. Acolo joacă zânele, și iau ce le place. |
| Pavel's birds ride the delta's winds all day. Rock and ice knock them out of the sky, and so does lightning. | Păsările lui Pavel plutesc toată ziua pe vânturile deltei. Piatra și gheața le doboară din cer, și fulgerul la fel. |
| The Flying Badge! Pavel's gone across the fairies' arm to the trampled meadow. He tells his tale there, after dark. | Insigna Zbor! Pavel a trecut Brațul Ielelor, în poiana călcată. Acolo își spune povestea, după ce se întunecă. |
| Pavel | Pavel |
| You came over the water. Good. Anyone who'll pole a lotcă through the reeds has the patience for my birds. | Ai venit peste apă. Bine. Cine împinge o lotcă prin stuf are răbdare și pentru păsările mele. |
| I'm Pavel, the leader here. A reed bends in every wind and never breaks. Let's see if you do! | Sunt Pavel, liderul de aici. Trestia se îndoaie în orice vânt și nu se frânge niciodată. Să vedem dacă tu te frângi! |
| Bent, not broken. That's the Flying Badge. My grandmother would say you've earned a tale with it. | Îndoit, dar nu frânt. Iată Insigna Zbor. Bunica mea ar zice că ți-ai câștigat și o poveste odată cu ea. |
| {player} received the Flying Badge from Pavel! | {player} a primit Insigna Zbor de la Pavel! |
| Mine belongs to the trampled meadow across the fairies' arm. Meet me there after dark, and I'll tell it where it happened. | A mea ține de poiana călcată de dincolo de Brațul Ielelor. Vino acolo după ce se întunecă și ți-o spun unde s-a întâmplat. |
| I send the professor a pelican feather every spring. She says she keeps them in the tale of the birds' wedding. | Îi trimit profesoarei o pană de pelican în fiecare primăvară. Zice că le păstrează în povestea nunții păsărilor. |
| Not yet. The Ielele only dance after dark. Come back when the moon's up over the sea. | Nu încă. Ielele joacă doar după ce se întunecă. Întoarce-te când răsare luna peste mare. |
| Here. See how the reeds lie flat in a ring, though no wind flattened them? This is where the Ielele dance. | Aici. Vezi cum stă stuful culcat în cerc, deși niciun vânt nu l-a culcat? Aici joacă Ielele. |
| Three of them, my grandmother said, pale as river mist, and they sing so sweetly that whoever listens forgets their own song. | Trei, zicea bunica, palide ca ceața de pe râu, și cântă atât de dulce încât cine le ascultă își uită propriul cântec. |
| Dance with them and you'll dance till dawn. Sing over them and they'll take your voice for their own. | Joacă cu ele și vei juca până în zori. Cântă peste ele și îți iau glasul pentru ele. |
| In a battle, tell their tale and every song strikes twice, as the dance goes round and round. Just don't sing along. | Într-o luptă, spune-le povestea și fiecare cântec lovește de două ori, cum se învârte hora. Doar nu cânta și tu cu ele. |
| That's my tale. Mind the boat on the way back. The reeds move about at night. Or the fairies move them. | Asta e povestea mea. Ai grijă de barcă la întoarcere. Noaptea stuful se mută din loc. Sau îl mută zânele. |
| The Old Casino | Vechiul Cazinou |
| Stiller | Stiller |
| Stiller: Night is cancelled. Please make your way to the exit. | Stiller: Noaptea s-a anulat. Vă rugăm să vă îndreptați spre ieșire. |
| Stiller: The dawn will come back. It always does now. | Stiller: Zorile se vor întoarce. Acum se întorc mereu. |
| Pescărușa Gym | Arena din Pescărușa |
| Marin | Marin |
| Gym Trainer Marin: The tide's coming in, and so am I! Nicoleta's at the far end, if you can swim that far. | Antrenorul de Arenă Marin: Vine fluxul, și vin și eu! Nicoleta e în capăt, dacă poți înota până acolo. |
| Gym Trainer Marin: Washed up. Go on, the leader's waiting by the tide charts. | Antrenorul de Arenă Marin: M-a aruncat valul la mal. Du-te, liderul te așteaptă lângă hărțile mareelor. |
| Irina | Irina |
| Gym Trainer Irina: I trained in the harbour all winter. The water was cold. You will be too! | Antrenoarea de Arenă Irina: M-am antrenat în port toată iarna. Apa a fost rece. Și ție o să-ți fie! |
| Gym Trainer Irina: Brr. I think I need a towel. | Antrenoarea de Arenă Irina: Brr. Cred că am nevoie de un prosop. |
| Pescărușa Pokémon Center | Centrul Pokémon din Pescărușa |
| Nurse Joy | Asistenta Joy |
| PC Terminal | Terminal PC |
| Clerk | Vânzător |
| Clerk: Welcome! Down here on the coast the shop counter is in the Pokémon Center too. | Vânzător: Bun venit! Aici, pe coastă, tejgheaua magazinului e tot în Centrul Pokémon. |
| Sailor | Marinar |
| The boat from up the great river puts in at the quay every tide. Fisherman Ion never misses one. | Barca de pe Râul Mare acostează la chei la fiecare maree. Pescarul Ion nu ratează niciuna. |
| Plaureni Gym | Arena din Plaureni |
| Tudor | Tudor |
| Gym Trainer Tudor: Pavel says a reed bends and doesn't break. My birds don't bend either! | Antrenorul de Arenă Tudor: Pavel zice că trestia se îndoaie și nu se frânge. Păsările mele nici nu se îndoaie! |
| Gym Trainer Tudor: Bent. And broken, a little. | Antrenorul de Arenă Tudor: Îndoit. Și puțin frânt. |
| Lia | Lia |
| Gym Trainer Lia: I can ring every bell on the reed towers before the gulls wake up. Can you beat that? | Antrenoarea de Arenă Lia: Pot suna toate clopotele de pe turnurile de stuf înainte să se trezească pescărușii. Poți mai bine? |
| Gym Trainer Lia: You can. I'll ring a bell for you. | Antrenoarea de Arenă Lia: Poți. O să sun un clopot pentru tine. |

## Not translated yet

The open map's people's lines (on Pescarusa, Route 14 and Plaureni), as CP18's: no language's files hold an open place's people yet.
