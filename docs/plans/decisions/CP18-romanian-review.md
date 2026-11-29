# Plan 46 · CP18: the Romanian to review (the first sitting, 2026-11-29)

Every Romanian word and line CP18's first sitting wrote, for the user's review (plan 46 · decision 7: Carpathia's
Romanian is the user's to correct). Nothing here is from a game. Lines are under `PokemonPlatinumEngine/Data/text/ro/`;
correct them there (or tell the session) and keep each `en` as it is.

## Romanian inside the English

Names and words the English lines and the files use as they are, in every language.

| Word | Where | Meant | Sure? |
|---|---|---|---|
| Vatra Nucului | the village, `world.json`'s area name | the walnut's hearth (approved with the map, 2026-11-28) | Check |
| Ochișoara | Doina's lab, named in her line and an objective | the town whose roofs have eyes (approved) | Check |
| *șezătoare* | Mom's lines, the region file's introduction | the evening gathering where women spin and tales are told | Sure |
| Bunica Floarea | the elder's name, her house's name | grandmother Floarea (the chapters' working name) | Sure |
| Badea Ion | the neighbour, his house's name | *badea*, the old country word for an elder man, with Ion | Check |
| Sânziene | Bunica's tale, a spinner's line | the midsummer fairies | Sure |
| Fulger | the rival's family's Hutulmare, a Hucul pony | *fulger*, lightning | Check |
| Hutulmare-ul | the species' name with the Romanian article, in P4's lines | as Romanian writes an article after a foreign name | Check (or *Hutulmarele*) |
| huțul | the pony's breed in Romanian (*Hucul* in English) | the Carpathian Hucul horse | Check the spelling (*huțul* or *huțan*) |
| Little Mihai, Micul Mihai | a child at the șezătoare | a given name | Sure |
| Radu, Ilinca | the rival (approved names) | given names | Sure |
| Lupescu | the professor's surname (approved) | | Sure |
| Strunga Roșie | the Red Gorge, in Doina's Romanian line and an objective | approved with the map | Check |
| Râul Roșu | the Red River, in the fisherman's wife's Romanian line | approved with the map | Sure |
| Carpatia | the region's name in Romanian lines (the sailor, an objective) | Carpathia | Check (or *Carpații*?) |
| Drumul 1 | Route 1 in an objective | numbered routes (question 5) | Check |
| Zbor, Sunet | the Flying and Sound badges' names on the Trainer Card | as the types' own Romanian names | Sure |

## The objectives (`text/ro/ui.json`, `objectives`)

| English | Romanian |
|---|---|
| Go downstairs. Mom has something to tell you about tonight. | Coboară. Mama are să-ți spună ceva despre seara asta. |
| Cross the square to Bunica Floarea's house, the one with the porch, for the evening of tales. | Traversează piața până la casa Bunicii Floarea, cea cu prispă, la șezătoare. |
| Go out to the walnut tree in the square, where {rival} is waiting to battle you. | Ieși la nucul din piață, unde {rival} te așteaptă la luptă. |
| It's morning. Go downstairs. | S-a făcut dimineață. Coboară. |
| Go up the track behind your house to the hill farm, where the shepherd has something to lend you. | Urcă pe drumeagul din spatele casei până la stâna de pe deal, unde ciobanul are ceva să-ți împrumute. |
| Take Route 1 north toward the Red Gorge and Professor Lupescu's lab in Ochișoara. | Ia-o pe Drumul 1 spre nord, spre Strunga Roșie și laboratorul profesoarei Lupescu din Ochișoara. |
| Carpathia lies open: eight leaders, twelve tales and a storm on the ridge wait beyond the village. | Carpatia ți se deschide: opt lideri, douăsprezece povești și o furtună pe creastă te așteaptă dincolo de sat. |

## The introduction (Professor Lupescu's, `text/ro/data.json`)

| English | Romanian |
|---|---|
| Oh! Forgive me, I was writing. Sit down, sit down. The spinners won't start without the whole village. | Oh! Iartă-mă, scriam. Stai jos, stai jos. Torcătoarele nu încep până nu se strânge tot satul. |
| I'm Doina Lupescu. My lab is up on the plateau, in Ochișoara, and I collect tales: the old ones, the ones grandmothers tell. | Sunt Doina Lupescu. Am laboratorul sus, pe podiș, în Ochișoara, și adun povești: pe cele vechi, pe care le spun bunicile. |
| Carpathia is a country of mountains, plains, a great river and a delta full of reeds, and every hill of it has a tale about a Pokémon. | Carpatia e o țară de munți și câmpii, cu un râu mare și o deltă plină de stuf, și fiecare deal de-al ei are o poveste despre un Pokémon. |
| This is Barzlet. Storks come back to the same nest every spring, and so does this one, to my roof. | Acesta e Barzlet. Berzele se întorc în fiecare primăvară la același cuib, și el la fel, pe acoperișul meu. |
| Here people and Pokémon have lived side by side for so long that nobody can say which tales came first. | Aici oamenii și Pokémonii trăiesc unii lângă alții de atâta vreme, că nimeni nu mai știe care povești au fost primele. |
| I think a tale told long enough gets a body. I study where that happens. | Eu cred că o poveste spusă destul de mult capătă trup. Eu cercetez unde se întâmplă asta. |
| But you didn't come to hear me talk. Tell me about yourself. | Dar n-ai venit să mă asculți pe mine. Povestește-mi despre tine. |
| Are you a boy, or are you a girl? | Ești băiat sau fată? |
| And your name? I'll write it beside the tale you bring me. | Și cum te cheamă? Îți scriu numele lângă povestea pe care mi-o aduci. |
| The shepherds' child from the hill farm has been singing all afternoon. Badly, but with feeling. | Copilul ciobanilor de la stâna de pe deal a cântat toată după-amiaza. Prost, dar cu suflet. |
| They've told everyone they'll be the best singer in the country, and the best Trainer too. | Le-a spus tuturor că o să cânte mai bine decât oricine din țară, și că o să se lupte mai bine decât orice Antrenor. |
| {name}. A good name to hear a tale with. | {name}. Un nume bun cu care să asculți o poveste. |
| I suspect you two will be rivals by morning. | Bănuiesc că până dimineață o să fiți rivali. |
| {name}, your journey begins in Vatra Nucului, a village on the river's terrace in Carpathia's southern plain. | {name}, călătoria ta începe în Vatra Nucului, un sat pe terasa râului, în câmpia de sud a Carpatiei. |
| Go on down. Bunica Floarea's șezătoare is tonight, and I've brought something in a painted chest! | Hai, coboară. În seara asta e șezătoarea Bunicii Floarea, și am adus ceva într-o ladă pictată! |

## The scripts' and the rooms' lines (`text/ro/scripts/`, `text/ro/maps/`)

Written to be the same whichever the player and the rival are (a boy or a girl): where the Romanian would have to agree
with either, the line was put another way (Mom's *puiule*, the rival's "o să cânt mai bine decât oricine").

| English | Romanian |
|---|---|
| There you are! Grandfather won his first battle under this tree. Now it's my turn. Ready or not! | Aici erai! Bunicul și-a câștigat prima luptă sub nucul ăsta. Acum e rândul meu. Gata sau nu, încep! |
| You beat me, on the very first try! Well, the best singer doesn't have to be the best Trainer on the first day. | M-ai bătut, din prima! Mă rog, cine cântă cel mai bine nu trebuie să se și lupte cel mai bine din prima zi. |
| I won! Did everyone see? Grandfather, did you see? ...He's asleep. Never mind. You were good too, honestly. | Am câștigat! A văzut toată lumea? Bunicule, ai văzut? ...Doarme. Nu-i nimic. Și tu te-ai descurcat bine, zău. |
| Professor Lupescu | Profesoara Lupescu |
| That was well fought, both of you. A tale is only half the thing: the other half is the one who carries it. | Bine v-ați luptat, amândoi. Povestea e doar jumătate din lucru: cealaltă jumătate e cel care o poartă. |
| Come up to my lab in Ochișoara tomorrow, {player}. It's north, through the Red Gorge and up onto the plateau. | Vino mâine la laboratorul meu din Ochișoara, {player}. E la nord, prin Strunga Roșie și sus, pe podiș. |
| I have a book there for you, and a tale to go in it. Now off to bed. The old people will tell until dawn. | Te așteaptă acolo o carte și o poveste de pus în ea. Acum, la culcare. Bătrânii o să povestească până-n zori. |
| Come up to the farm first thing in the morning! Father has something to lend you. It has four legs and opinions. | Urcă la stână mâine dis-de-dimineață! Tata are ceva să-ți împrumute. Are patru picioare și păreri. |
| The tales went on long into the night, until the spindles stopped and the last candle was blown out. | Poveștile au ținut până târziu în noapte, până s-au oprit fusele și s-a stins ultima lumânare. |
| The next morning... | A doua zi dimineață... |
| Shepherd | Cioban |
| Here's the saddle. Sit straight, hold on with your knees, and never argue with him at a gate. That's the lesson. | Uite șaua. Stai drept, ține-te cu genunchii și nu te certa niciodată cu el la o poartă. Asta-i toată lecția. |
| In the fold, Ciobipup dart round the sheep, nipping at their heels until every one of them is in. | În țarc, Ciobipup se învârt în jurul oilor și le ciupesc de călcâie până le adună pe toate înăuntru. |
| Good evening! The whole village is at Bunica Floarea's tonight. Off you go, or you'll miss the tales. | Bună seara! Tot satul e la Bunica Floarea în seara asta. Fugi, că pierzi poveștile. |
| Fulger's waiting by the gate whenever you are. Mind you bring him back fed. | Fulger te așteaptă la poartă oricând ești gata. Să mi-l aduci înapoi sătul, ai grijă. |
| Ciobipup gives a short, sharp bark and goes back to watching the sheep. | Ciobipup scoate un lătrat scurt și ascuțit și se întoarce la păzit oile. |
| Barzlet clatters its long beak and settles back on its nest of sticks. | Barzlet clămpănește din ciocul lung și se așază la loc în cuibul de crengi. |
| Whoa, whoa! You'll never get through the narrows now. There are two hundred sheep between here and the gorge. | Ho, ho! Acum nu treci prin strâmtoare nici în ruptul capului. Sunt două sute de oi de-aici până la strungă. |
| They'll be down by the river in a day or two. Come back then, and the road's yours. | Într-o zi-două coboară la râu. Vino atunci, și drumul e al tău. |
| Mom | Mama |
| There you are! Put your good vest on. Tonight's the șezătoare at Bunica Floarea's, and the whole village is going. | Aici erai! Pune-ți vesta cea bună. În seara asta e șezătoare la Bunica Floarea și se duce tot satul. |
| You must be the traveller the professor brought up from the coast! Come in, come in, you're staying with us. | Așadar, ai venit cu profesoara de pe coastă! Intră, intră, stai la noi. |
| And just in time. Tonight's the șezătoare at Bunica Floarea's, and the whole village is going. | Și ai venit tocmai la timp. În seara asta e șezătoare la Bunica Floarea și se duce tot satul. |
| The professor from the plateau has come down to hear the old people's tales. She's brought something in a painted chest. | Profesoara de pe podiș a coborât să asculte poveștile bătrânilor. A adus ceva într-o ladă pictată. |
| Bunica's house is the one across the square with the porch. Go on, I'll be along with the cakes. | Casa Bunicii e aia de peste piață, cu prispă. Du-te, vin și eu cu cozonacii. |
| Good morning, sleepyhead. The shepherd's child was at the door at sunrise asking for you. Twice. | Bună dimineața, puiule. Copilul ciobanului a fost la ușă în zori și a întrebat de tine. De două ori. |
| Go on up to the hill farm, then. The track starts behind our house. And come back for a rest whenever you need one. | Hai, urcă la stâna de pe deal. Drumeagul pornește din spatele casei noastre. Și vino să te odihnești oricând ai nevoie. |
| Bunica Floarea's house is across the square, the one with the porch. Don't keep the professor waiting! | Casa Bunicii Floarea e peste piață, aia cu prispă. Nu o lăsa pe profesoară să aștepte! |
| The room is warm and crowded. Spindles turn, the stove ticks, and every bench is full. | Odaia e caldă și plină. Se învârt fusele, soba pocnește, și toate băncile sunt ocupate. |
| Come in, come in, and shut the door on the cold. I was just beginning the tale of the Sânziene. | Intră, intră, și închide ușa în fața frigului. Tocmai începeam povestea Sânzienelor. |
| On midsummer night the fairies of the fields walk the meadows in white. Where they pass, every wound closes. | În noaptea de Sânziene, zânele câmpului umblă în alb prin fânețe. Pe unde trec, se închide orice rană. |
| But a field they find unmown on their night, they flatten flat, so mind you cut your hay in good time. | Dar câmpul pe care-l găsesc necosit în noaptea lor îl culcă la pământ, așa că ai grijă să-ți cosești fânul la vreme. |
| And you, child. The three Fates came on your third night, as they come to every child. I heard them myself. | Și tu, copile. Cele trei Ursitoare au venit în a treia ta noapte, cum vin la fiecare copil. Le-am auzit cu urechile mele. |
| They argued over your thread for an hour. In the end they spun you a long one. A long, knotted one. Mind the knots. | S-au certat un ceas pe firul tău. Până la urmă ți-au tors unul lung. Lung și înnodat. Ai grijă la noduri. |
| {rival} stands up on the bench and sings a verse of a shepherd's song. Loudly. Almost in tune. | {rival} se urcă pe bancă și cântă o strofă dintr-un cântec ciobănesc. Tare. Aproape pe ton. |
| The whole room laughs, kindly, and someone throws a walnut. | Toată odaia râde, cu drag, și cineva aruncă o nucă. |
| Laugh all you like! One day I'll be the best singer in the whole country, and the best Trainer too. You'll see! | Râdeți cât vreți! Într-o zi o să cânt mai bine decât oricine din țară, și o să mă lupt mai bine decât orice Antrenor. O să vedeți! |
| Bunica, may I? I've brought something for the village's young ones. {player}, come and look at this. | Bunico, se poate? Am adus ceva pentru tinerii satului. {player}, vino să vezi. |
| Bunica, may I? I promised our traveller a tale, but I think a Pokémon first. {player}, come and look at this. | Bunico, se poate? I-am promis călătorului nostru o poveste, dar cred că mai întâi un Pokémon. {player}, vino să vezi. |
| It's an old dowry chest from the plateau. Look at its lid: three panels, and a Pokémon painted on each. | E o ladă de zestre veche, de pe podiș. Uită-te la capac: trei panouri, și pe fiecare e pictat un Pokémon. |
| I'm told a tale told long enough gets a body. These three are the bodies. Choose the one that calls to you. | Se zice că o poveste spusă destul de mult capătă trup. Aceștia trei sunt trupurile. Alege-l pe cel care te cheamă. |
| {player} chose {starter}! | {player} l-a ales pe {starter}! |
| Then I'll have Lynkit! A forest lynx soaks up a pelican's water like rain. | Atunci îl iau eu pe Lynkit! Un râs de pădure soarbe apa pelicanului ca pe ploaie. |
| Then I'll have Salamint! A salamander's fire goes through a forest lynx like dry leaves. | Atunci o iau eu pe Salamint! Focul salamandrei trece prin râsul de pădure ca prin frunze uscate. |
| Then I'll have Pelicub! A pelican puts out a salamander's fire with one splash. | Atunci îl iau eu pe Pelicub! Pelicanul stinge focul salamandrei dintr-o stropitură. |
| Come on, out under the walnut tree! Let's see whose tale is better. Everyone, come and watch! | Hai, afară, sub nuc! Să vedem a cui poveste e mai bună. Veniți toți să vedeți! |
| Well. That's settled, then. Go on, both of you. I'll be right behind you. | Ei bine. Atunci s-a hotărât. Hai, amândoi. Vin și eu imediat după voi. |
| A tale is shorter for the one who sits, child. Sit, and I'll tell you another when the spindles are full. | Povestea e mai scurtă pentru cine stă jos, copile. Stai, și-ți spun alta când se umplu fusele. |
| Off to the plateau, are you? Then take a tale with you: the roads up there are long, and a tale makes them shorter. | Pleci pe podiș, așadar? Atunci ia o poveste cu tine: drumurile de-acolo sunt lungi, și o poveste le scurtează. |
| Shepherd's Wife | Nevasta ciobanului |
| Fulger chose you, and that pony never chooses anybody. Mind the dogs in the yard on your way out. | Fulger te-a ales pe tine, și poneiul ăla nu alege pe nimeni. Ai grijă la câinii din curte când ieși. |
| The Hill Farm | Stâna de pe deal |
| Mind the dogs in the yard: they round up anything that stands still, sheep or children. | Ai grijă la câinii din curte: adună tot ce stă pe loc, oi sau copii. |
| A sack of wool, washed and waiting to be carded. | Un sac de lână, spălată și așteptând să fie dărăcită. |
| A shelf of songbooks, every page of them sung through. | Un raft de cântece scrise, fiecare pagină cântată până la capăt. |
| Fisherman's Hut | Coliba pescarului |
| Fisherman's Wife | Nevasta pescarului |
| He says the Red River runs red in spring from the gorge's clay. I say it's from his stories. | El zice că Râul Roșu curge roșu primăvara de la lutul strungii. Eu zic că de la poveștile lui. |
| Nets and floats, mended a hundred times. Some of the knots are older than the hut. | Plase și plute, cârpite de-o sută de ori. Unele noduri sunt mai bătrâne decât coliba. |
| Bunica Floarea's House | Casa Bunicii Floarea |
| Bunica Floarea: Sit, child. A tale is shorter for the one who sits. | Bunica Floarea: Stai jos, copile. Povestea e mai scurtă pentru cine stă jos. |
| Professor Lupescu: Every tale in this room is one I have never heard told the same way twice. | Profesoara Lupescu: Fiecare poveste din odaia asta e una pe care n-am auzit-o spusă la fel de două ori. |
| {rival}: I can sing that verse higher. Just not tonight. | {rival}: Pot s-o cânt și mai sus, strofa aia. Doar că nu în seara asta. |
| Spinner | Torcătoare |
| The spindle goes round, the tale goes round. Mind you never let either stop halfway. | Fusul se învârte, povestea se învârte. Ai grijă să nu lași niciuna să se oprească la jumătate. |
| Bunica tells the Sânziene every year, and every year the fairies are a little kinder. | Bunica spune povestea Sânzienelor în fiecare an, și în fiecare an zânele sunt un pic mai bune. |
| Little Mihai | Micul Mihai |
| I'm not sleepy. I'm only closing my eyes so the tale goes in better. | Nu mi-e somn. Închid ochii doar ca să-mi intre povestea mai bine. |
| A painted dowry chest, red and green, its lid in three panels. It is empty now. | O ladă de zestre pictată, roșu cu verde, cu capacul în trei panouri. Acum e goală. |
| A loom with a half-woven rug on it, in red and black diamonds. | Un război de țesut cu un covor pe jumătate țesut, cu romburi roșii și negre. |
| The tiled stove. Its tiles are painted with storks, every one a little different. | Soba cu cahle. Cahlele sunt pictate cu berze, fiecare un pic altfel. |
| Badea Ion's House | Casa lui Badea Ion |
| That walnut tree in the square was planted the year the river last flooded. It has seen more battles than I have. | Nucul din piață a fost sădit în anul când s-a revărsat râul ultima oară. A văzut mai multe lupte decât mine. |
| Jars of walnuts in honey, labelled by year. The oldest is older than you. | Borcane cu nuci în miere, etichetate pe ani. Cel mai vechi e mai bătrân decât tine. |
| {player}'s Home | Casa lui {player} |
| Mom: Sit by the stove a minute and let your Pokémon rest. | Mama: Stai o clipă lângă sobă și lasă-ți Pokémonii să se odihnească. |
| Mom: ...There. Everyone looks bright-eyed again. | Mama: ...Gata. Toți au iar ochii vioi. |
| A tiled stove, still warm. A pot of sour soup simmers at the back of it. | O sobă cu cahle, încă caldă. În spate fierbe încet o oală de ciorbă. |
| A painted dresser. Blue and red plates stand along its top shelf, too good to eat from. | Un blidar pictat. Pe raftul de sus stau farfurii albastre și roșii, prea frumoase ca să mănânci din ele. |
| Books of old tales, their spines worn white. One falls open at a drawing of a dragon over a sleeping village. | Cărți cu povești vechi, cu cotoarele roase până la alb. Una se deschide singură la desenul unui balaur deasupra unui sat adormit. |
| It's your wardrobe. A woven vest for the evening hangs on the door. | E dulapul tău. Pe ușă atârnă o vestă țesută, pentru seara asta. |
| An icon painted on glass, of a saint and a bright-eyed Pokémon nobody can name. | O icoană pe sticlă, cu un sfânt și un Pokémon cu ochi vioi pe care nu-l știe nimeni pe nume. |
| Sailor | Marinar |
| So you're the one who fought under the walnut tree! Good. Then you'll want this lad here: Fulger, our Hutulmare. | Deci tu te-ai luptat aseară sub nuc! Bun. Atunci îți trebuie flăcăul ăsta: Fulger, Hutulmare-ul nostru. |
| A Hucul pony is small, but he'll carry you over plains and passes, and he knows the way to the gorge better than I do. | Un ponei huțul e mic, dar te duce peste câmpii și peste pasuri, și știe drumul spre strungă mai bine ca mine. |
| {player} was lent Fulger the Hutulmare and his saddle! | {player} a primit cu împrumut pe Fulger, Hutulmare-ul, și șaua lui! |
| Fulger likes you! He bit me twice when I was your age. I'm off to help with the flock in the narrows. See you on the road! | Fulger te place! Pe mine m-a mușcat de două ori când aveam vârsta ta. Eu mă duc să ajut la turma din strâmtoare. Ne vedem pe drum! |
| Fulger flicks an ear at {player} and goes back to the hay. | Fulger mișcă din ureche spre {player} și se întoarce la fân. |
| Fulger snorts and nudges {player}'s shoulder. He seems ready for the road. | Fulger pufnește și împinge ușor cu botul umărul lui {player}. Pare gata de drum. |
| Bound for Carpathia? The ship sails from the coast tonight, east over the sea to a country of mountains and a great river. I'll see you aboard. | Mergi în Carpatia? Vaporul pleacă diseară de pe coastă, spre est, peste mare, într-o țară de munți și cu un râu mare. Te duc eu la bord. |

## Not translated yet

The open map's people (`Data/world3d/carpathia/places/*.json`: the professor and the rival under the walnut tree, the
shepherd, the fisherman, the old woman, Little Ana, the farmer, the shepherd at the narrows) speak English in every
language: no language's files hold an open place's people yet (TextTool's `extract` reads scripts, overlays and rooms).

## The second sitting (2026-11-29): Ochișoara, the observatory and P5 to P7

Lines under `text/ro/scripts/` (`ochisoara`, `Ochisoara_DoinasLab`, `plaiul_soarelui`, `PlaiulSoarelui_Observatory`, `carpathia_route_1`, the end of `phone`), `text/ro/maps/` (the four new rooms) and three objectives in `text/ro/ui.json`.

| Word | Where | Meant | Sure? |
|---|---|---|---|
| Plaiul Soarelui | the observatory's pasture, the area's name | approved with the map | Sure of the words |
| Carte a Poveștilor | the Book of Tales | | Check (the item's own Romanian name, if the data has one, should win) |
| Trusa de Meșteșug | the Crafting Kit, in Ilie's line | | Check against the item's name in `ro/data.json` |
| Masca de Urs | the Bear Mask | | Check against the item's name |
| telefonul de călătorie | the travel phone | as Kalos's and Unova's lines say it | Check |
| Drumul 3 | Route 3 | numbered routes (question 5) | Check |
| poarta de răsărit | the east gate | *răsărit* for east, as older Romanian says it | Check (or *poarta de est*) |
| Ceasornicar | the clockmaker | | Sure |

| English | Romanian |
|---|---|
| Go out to the lab's forecourt, where Mara is waiting to show you how a Pokémon is caught. | Ieși în curtea laboratorului, unde Mara te așteaptă să-ți arate cum se prinde un Pokémon. |
| Take Route 3 out of Ochișoara's east gate and up the hairpins to Professor Sorescu's observatory. | Ia-o pe Drumul 3, pe poarta de răsărit a Ochișoarei, în sus pe serpentine, până la observatorul profesorului Sorescu. |
| Step outside the observatory, where Costel is waiting with a map. | Ieși din observator, unde Costel te așteaptă cu o hartă. |
| Go and see the folk at the hill farm first. By the time you're back, the flock will be down and the road's yours. | Du-te întâi pe la cei de la stâna de pe deal. Până te întorci, turma a coborât și drumul e al tău. |
| Shepherd | Cioban |
| All down and counted! The road's yours. Up through the Red Gorge and you'll come out on the plateau at Ochișoara. | Toate jos și numărate! Drumul e al tău. Urcă prin Strunga Roșie și ieși pe platou, la Ochișoara. |
| Mom | Mama |
| Hello, love! Bunica Floarea asked after you. She says the walnut tree's never had so many visitors. | Alo, puiule! Bunica Floarea a întrebat de tine. Zice că nucul n-a avut niciodată atâția musafiri. |
| Eat something hot and come home when your feet hurt. The door's never locked. | Mănâncă ceva cald și vino acasă când te dor picioarele. Ușa nu e niciodată încuiată. |
| Professor Lupescu | Profesoara Lupescu |
| {player}! Heard any good tales? Write down who told it and where. The where matters more than you'd think. | {player}! Ai auzit povești bune? Scrie cine ți le-a spus și unde. Locul contează mai mult decât crezi. |
| A Badge already! Every leader in this country keeps a tale. Ask them for it. The worst they can say is no. | Deja o Insignă! Fiecare lider din țara asta păstrează o poveste. Cere-i-o. Cel mult îți spune nu. |
| Mara | Mara |
| Hi! I'm sorting the professor's notebooks by village. Then by grandmother. It's taking a while. | Bună! Sortez caietele profesoarei pe sate. Apoi pe bunici. Durează ceva. |
| {rival} | {rival} |
| I've been practising a new verse for the road. You'll hear it when we battle! Whether you want to or not. | Exersez un vers nou pentru drum. Îl auzi când ne luptăm! Fie că vrei, fie că nu. |
| Professor Sorescu | Profesorul Sorescu |
| Sorescu. The sun came up at six fourteen today. Not six fifteen. I thought you'd want to know. Goodbye. | Sorescu. Azi soarele a răsărit la șase și paisprezece. Nu la șase și cincisprezece. Am zis că vrei să știi. La revedere. |
| Costel | Costel |
| The professor asked me to ring and ask if you're eating properly. He'll deny it. Are you? | Profesorul mi-a zis să sun să întreb dacă mănânci cum trebuie. O să nege. Mănânci? |
| {player}! You came up the gorge on your own feet, and the morning's not half gone. Come in, mind the books. | {player}! Ai urcat strunga pe picioarele tale și dimineața nici n-a trecut de jumătate. Intră, ai grijă la cărți. |
| This is my lab. Every shelf is a village, and every notebook a tale somebody's grandmother told me. | Ăsta e laboratorul meu. Fiecare raft e un sat, și fiecare caiet o poveste spusă de bunica cuiva. |
| First, this. A Pokédex. It writes down every Pokémon you meet, as I write down every tale I hear. | Întâi, asta. Un Pokédex. Scrie fiecare Pokémon pe care-l întâlnești, cum scriu eu fiecare poveste pe care o aud. |
| {player} received the Pokédex! | {player} a primit Pokédexul! |
| And this one is older. A Book of Tales. My teacher gave it to me, and her teacher to her. Now it's yours. | Și asta e mai veche. O Carte a Poveștilor. Mi-a dat-o învățătoarea mea, și ei învățătoarea ei. Acum e a ta. |
| Here, in our country, a Pokémon remembers the tales told about it. Tell the right one in a battle, and it listens. | La noi, în țara asta, un Pokémon ține minte poveștile spuse despre el. Spune-o pe cea potrivită în luptă și te ascultă. |
| The first tale in the book should be the one Bunica Floarea told you last night. The Sânziene's. Say it with me. | Prima poveste din carte ar trebui să fie cea pe care ți-a spus-o Bunica Floarea aseară. A Sânzienelor. Spune-o cu mine. |
| On midsummer night the fairies walk the fields, and every wound they pass closes. In battle, healing comes twice over. | În noaptea de Sânziene zânele umblă pe câmpuri, și orice rană pe lângă care trec se închide. În luptă, vindecarea vine îndoit. |
| Tell a tale once in a battle, when it matters. A tale told too often is only talk. | Spune o poveste o singură dată în luptă, când contează. O poveste spusă prea des e doar vorbă. |
| One more thing. A phone, so I can ring you when a tale turns up somewhere. Mara put our numbers in it already. | Încă ceva. Un telefon, ca să te sun când apare o poveste pe undeva. Mara ți-a pus deja numerele noastre în el. |
| {player} received the travel phone! | {player} a primit telefonul de călătorie! |
| You've a phone already? Then let me put my number in it, and Mara's. We ring when a tale turns up somewhere. | Ai deja telefon? Atunci lasă-mă să-ți pun numărul meu în el, și pe al Marei. Sunăm când apare o poveste pe undeva. |
| Mara! Our new Trainer wants to know how a Pokémon is caught. Show them in the forecourt, would you? | Mara! Noul nostru Antrenor vrea să știe cum se prinde un Pokémon. Arată-i în curte, te rog? |
| Me? Now? Right. Yes. I'll fetch my Pupazel. Meet me outside the door, {player}! | Eu? Acum? Bine. Da. Îmi aduc Pupazelul. Așteaptă-mă afară la ușă, {player}! |
| Mara's waiting for you in the forecourt. Go on, she's been practising that lesson for a week. | Mara te așteaptă în curte. Du-te, exersează lecția aia de o săptămână. |
| My old friend Professor Sorescu keeps the observatory up on the pass, Route 3, past the east gate. Go and see him. | Vechiul meu prieten, profesorul Sorescu, ține observatorul de sus din trecătoare, pe Drumul 3, după poarta de răsărit. Du-te la el. |
| He'll grumble. Don't let him fool you. He has been waiting for someone to show the sun to all winter. | O să bombăne. Nu te lăsa păcălit. Așteaptă toată iarna pe cineva căruia să-i arate soarele. |
| Eight places, eight leaders, and every one with a tale. Bring me what you hear, {player}. I'll write it all down. | Opt locuri, opt lideri, și fiecare cu o poveste. Adu-mi ce auzi, {player}. Scriu tot. |
| Did I do it right, the lesson? I practised on the professor's hat stand. It never ran away, though. | Am făcut-o bine, lecția? Am exersat pe cuierul profesoarei. Doar că el n-a fugit niciodată. |
| Shut the door, you're letting the weather in. So. You're Doina's new one. She rang. She rings a great deal. | Închide ușa, lași vremea să intre. Deci. Tu ești noul Doinei. A sunat. Sună foarte des. |
| Come here. Look through this. No, not like that, there's a filter on it, I'm not a monster. There. | Vino-ncoace. Uită-te prin asta. Nu, nu așa, are filtru, nu sunt un monstru. Așa. |
| Through the dark glass the sun is a slow orange coin, and at its rim tiny flames curl and drop back. | Prin sticla întunecată soarele e o monedă portocalie și leneșă, iar pe margine flăcări mici se încolăcesc și cad înapoi. |
| That's the clock the whole country keeps, whether it knows it or not. Seasons, harvests, the hour you wake up. | Ăsta e ceasul după care merge toată țara, că știe sau nu. Anotimpuri, recolte, ora la care te trezești. |
| The sun does not stand still, and that is its only mercy. Remember I said that. I'll want the credit later. | Soarele nu stă pe loc, și asta e singura lui milă. Ține minte că am zis-o eu. O să vreau meritul mai târziu. |
| I knew a man in the capital who loved the sun too much. Wanted it to stop and look at him. ...Never mind him. | Am cunoscut un om în capitală care iubea soarele prea mult. Voia să se oprească și să se uite la el. ...Lasă-l. |
| Doina gives tales. I give something you can hold. A pattern for a mask, the bear's, the old winter dances' oldest. | Doina dă povești. Eu dau ceva ce poți ține în mână. Un tipar de mască, a ursului, cea mai veche din dansurile de iarnă. |
| {player} learned the pattern for the Bear Mask! | {player} a învățat tiparul Măștii de Urs! |
| You've no kit to make it with? Costel! Our spare kit, the one with the good needle. | N-ai trusă să o faci? Costel! Trusa noastră de rezervă, aia cu acul bun. |
| Here! It's a bit full of fluff. That's on purpose, mostly. | Poftim! E cam plină de puf. Intenționat, în mare parte. |
| {player} received the Crafting Kit! | {player} a primit Trusa de Meșteșug! |
| And some felt and fur to start it with. Masks want patience more than fur, but fur helps. | Și niște pâslă și blană să începi. Măștile vor mai multă răbdare decât blană, dar blana ajută. |
| {player} put the felt and fur into the kit. | {player} a pus pâsla și blana în trusă. |
| Now go round the back and say good morning to the old horse. He eats embers from the stove, the old show-off. | Acum du-te în spate și spune bună dimineața calului bătrân. Mănâncă jar din sobă, fălosul. |
| Won't eat anything else. I've tried hay. He looked at me as if I'd insulted his grandmother. | Altceva nu mănâncă. Am încercat cu fân. S-a uitat la mine de parcă i-aș fi jignit bunica. |
| Costel's waiting outside with his map. He's been folding and unfolding it since breakfast. | Costel te așteaptă afară cu harta lui. O împăturește și o desface de la micul-dejun. |
| Still here? The sun's moved a whole hand since you came in. Go and see the country before it moves again. | Tot aici? Soarele s-a mutat o palmă întreagă de când ai intrat. Du-te să vezi țara până nu se mută iar. |
| I'm writing down where the sun set yesterday, to the minute. The professor checks. He always checks. | Scriu unde a apus soarele ieri, la minut. Profesorul verifică. Verifică mereu. |
| Right! The professor's lesson, as she taught it to me. First you find a Pokémon. Look, a Barzlet on the wall. | Gata! Lecția profesoarei, cum m-a învățat pe mine. Întâi găsești un Pokémon. Uite, un Barzlet pe zid. |
| Then you wear it down a little, so it's tired but not hurt badly. Then you throw. Watch. | Apoi îl obosești puțin, să fie obosit, dar nu rănit rău. Apoi arunci. Fii atent. |
| Caught! It always looks easy when it works. Here, the professor said to give you these. Five, to start with. | Prins! Pare mereu ușor când iese. Uite, profesoara a zis să-ți dau astea. Cinci, pentru început. |
| Professor Sorescu's observatory is up on the pass, Route 3, out of the east gate. The professor wants you to go. | Observatorul profesorului Sorescu e sus în trecătoare, pe Drumul 3, pe poarta de răsărit. Profesoara vrea să mergi. |
| He's gruff. He's also funny, but don't laugh first. And if he shows you the sun, use the filter! | E morocănos. E și amuzant, dar nu râde tu primul. Și dacă-ți arată soarele, folosește filtrul! |
| Barzlet stands on one leg on the lab's chimney and clatters its beak at the town below. | Barzletul stă într-un picior pe hornul laboratorului și clămpăne din cioc spre orașul de dedesubt. |
| Wait, wait! The professor said to show you this. Here, hold that corner. The wind wants it more than we do. | Stai, stai! Profesorul a zis să-ți arăt asta. Uite, ține colțul ăsta. Vântul o vrea mai mult decât noi. |
| Costel unfolds a map of the whole country, pinned at the corners with stones from the pasture. | Costel desface o hartă a întregii țări, prinsă la colțuri cu pietre de pe pășune. |
| Eight places, and a leader in each of them. The coast, the delta, the high pass, the salt mine, the north... | Opt locuri, și câte un lider în fiecare. Coasta, delta, trecătoarea înaltă, salina, nordul... |
| You can take them in any order you like. My professor says the sun doesn't mind which way you go round. | Le poți lua în ce ordine vrei. Profesorul meu zice că soarelui nu-i pasă pe unde o iei. |
| And put my number in your phone. If the professor finds something in the sky, I'm the one who has to ring. | Și pune-mi numărul în telefon. Dacă profesorul găsește ceva pe cer, eu sunt cel care trebuie să sune. |
| Off you go, then. The plains, the passes, the whole country's open. Come back and tell us what you find! | Hai, du-te. Câmpiile, trecătorile, toată țara e deschisă. Întoarce-te și spune-ne ce găsești! |
| The old horse under the blanket chews on something that glows. Its mane smoulders like the coals of a stove. | Calul bătrân de sub pătură mestecă ceva ce strălucește. Coama îi mocnește ca jarul dintr-o sobă. |
| The Clockmaker's House | Casa ceasornicarului |
| Clockmaker | Ceasornicar |
| Tick, tock. Every clock in Ochișoara passes through these hands sooner or later. The tower's is the only one I'm not allowed to touch. | Tic, tac. Orice ceas din Ochișoara îmi trece prin mâini mai devreme sau mai târziu. Doar pe cel din turn n-am voie să-l ating. |
| Clocks on every wall, each a few minutes off the next. Not one of them agrees with the tower. | Ceasuri pe fiecare perete, fiecare cu câteva minute pe lângă celălalt. Niciunul nu e de acord cu turnul. |
| Professor Lupescu's Lab | Laboratorul profesoarei Lupescu |
| Researcher | Cercetător |
| The professor writes every tale down the night she hears it. Some of those notebooks are older than me. | Profesoara scrie fiecare poveste chiar în noaptea în care o aude. Unele caiete sunt mai vechi decât mine. |
| Ochișoara Pokémon Center | Centrul Pokémon din Ochișoara |
| Nurse Joy | Asistenta Joy |
| PC Terminal | Terminal PC |
| Clerk | Vânzător |
| Clerk: Welcome! On the plateau the shop counter is in the Pokémon Center too. | Vânzător: Bun venit! Pe platou, tejgheaua magazinului e tot în Centrul Pokémon. |
| Traveller | Călător |
| I walked up the Red Gorge this morning. The river's loud, but the path is kind. | Am urcat azi-dimineață prin Strunga Roșie. Râul e gălăgios, dar poteca e blândă. |
| Plaiul Soarelui Observatory | Observatorul de pe Plaiul Soarelui |
