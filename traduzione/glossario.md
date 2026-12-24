# Glossario e convenzioni della traduzione italiana

Fissato nel pilota F1 (Lord British, Geoffrey). Ogni scelta vale per tutto il gioco.

## Registro

- *thou / thee / thy* → **voi** (il "voi" cortese e arcaico: *"Lieto di vedervi"*,
  *"Che la fortuna vi arrida"*). Anche il "you" moderno che Origin usa qua e là
  diventa "voi", per coerenza.
- Lessico appena arcaico, mai caricaturale: *invero, orsù, codesto, giacché*.
- L'Avatar può essere uomo o donna: niente aggettivi o participi riferiti
  all'Avatar che ne fissino il genere (*"potete prendere"*, non *"siete libero"*).
- `$G` resta *milord/milady* (lo genera il motore).
- La stessa voce vale nel sito e nel diario di gioco: a chi gioca si dà sempre del
  **voi**, come fanno il gioco, i suoi personaggi e il manuale. Il tu resta solo dentro
  le citazioni (il narratore delle scene di Origin, i personaggi che si danno del tu fra
  loro, le canzoni) e nei testi che scrive il giocatore; il bardo canta in «noi». Lo
  controlla `mappa/strumenti/voce.py controlla` (dentro `controlla_traguardi.py`).

## Lettere accentate

à è é ì ò ù sono tutte disponibili. **Non c'è la È maiuscola**: si riformula
(*"Egli è il Capitano"*, *"Grande fortuna è stata..."*) oppure, se proprio serve,
si scrive **E'**, come si faceva sui computer dell'epoca.

## Nomi

| Originale | Traduzione | Note |
|---|---|---|
| Avatar, Britannia, Lord British | invariati | |
| gargoyle(s) | **gargoyle** (invariabile) | *i gargoyle* |
| Shrine of X | Santuario della X | |
| the eight virtues | le otto virtù | Onestà, Compassione, Valore, Giustizia, Sacrificio, Onore, Spiritualità, Umiltà |
| moongate / gate | portale lunare / portale | |
| black stone / orb | pietra nera / sfera | |
| Compendium | Compendio | il manuale in circolazione è inglese |
| Captain of the Guard | Capitano della Guardia | |
| chancellor | cancelliere | |
| party | compagnia | |
| dungeon | sotterranei, segrete | |
| gatehouse, portcullis, drawbridge | corpo di guardia, saracinesca, ponte levatoio | |
| sewers | fogne | |
| Hubert the Lion | Uberto il Leone | la filastrocca è resa in rima |
| The Wizard of Oz | Il Mago di Oz | |
| nomi di persona e di città | invariati | Geoffrey, Tholden, Sherry, Gertan, Cove, Yew... |
| nightshade | belladonna | reagenti: perla nera, muschio sanguigno, aglio, ginseng, radice di mandragora, belladonna, seta di ragno, cenere sulfurea |

## Parole chiave

- Il gioco confronta **le prime 4 lettere** di ciò che scrive il giocatore.
- Ogni lista contiene **prima le parole italiane, poi quelle originali inglesi**
  (*"nome,name"*, *"lavo,mest,job"*): chi conosce il gioco o segue il manuale
  inglese non resta bloccato.
- La parola evidenziata con `@` nel testo deve cominciare con una delle chiavi
  (*"@santuari"* → `sant`, *"@ripeta"* → `ripe`).
- Congedo: `addi,arri,ciao,bye`. Sì/no: tasti `sny`, chiave `s,y`.
- Le domande anticopia accettano la risposta italiana e quella del manuale
  inglese (*resistenza/endurance*, *becco/beak*...).

## Da evitare

- `$T` (momento del giorno): in ScummVM resta in inglese (*"Buon morning"*) e in
  italiano cambia genere (mattina/pomeriggio). Il saluto di Lord British non la usa.
- `%`, `^`, `&` nei dialoghi: il motore originale li interpreta come comandi (il
  builder li rifiuta).

## Termini ricorrenti (da tutto il corpus)

| Originale | Traduzione |
|---|---|
| False Prophet | Falso Profeta |
| Codex (of Ultimate Wisdom) | Codex (della Saggezza Suprema) |
| Vortex Lens / Vortex Cube / Vortex | Lente del Vortice / Cubo del Vortice / Vortice |
| Britannian Lens / Gargoyle Lens | Lente di Britannia / Lente gargoyle |
| Book of Prophecies / Ritual / Circles | Libro delle Profezie / del Rituale / dei Cerchi |
| Amulet of Submission | Amuleto della Sottomissione |
| Orb of the Moons | Sfera delle Lune |
| Rune of X / Mantra of X / Shrine of X | Runa della X / Mantra della X / Santuario della X |
| silver tablet | tavola d'argento |
| Hall of Knowledge | Sala della Conoscenza |
| Temple / Altar of Singularity | Tempio / Altare della Singolarità |
| Order of the Silver Serpent | Ordine del Serpente d'Argento |
| Silver Serpent | Serpente d'Argento |
| Council of Wizards | Consiglio dei Maghi |
| Underworld | mondo sotterraneo |
| the Guardian (se compare) | il Guardiano |
| principi umani: Truth, Love, Courage | Verità, Amore, Coraggio |
| principi gargoyle: Control, Passion, Diligence | Controllo, Passione, Diligenza |
| virtù gargoyle: Direction, Feeling, Persistence, Balance, Achievement, Precision, Order | Direzione, Sentimento, Perseveranza, Equilibrio, Realizzazione, Precisione, Ordine |
| Singularity | Singolarità |
| Gargish (lingua) / Britannian | gargoyle / britannico |
| Emperor, Inquisitor, Mayor, Scholar, Captain, Chancellor | Imperatore, Inquisitore, Sindaco, Studioso, Capitano, Cancelliere |
| Lord, Lady, Sir, Her Ladyship | invariati (Her Ladyship: Sua Signoria) |
| taverne e locande | tradotte alla lettera: Blue Boar Tavern → Taverna del Cinghiale Blu, Blue Bottle Tavern → Taverna della Bottiglia Blu, Slaughtered Lamb → Agnello Sgozzato, Cat's Lair → Tana del Gatto, Wayfarer's Inn → Locanda del Viandante |
| navi | tradotte alla lettera (Golden Hind → Cerva d'Oro, Fallen Virgin → Vergine Caduta) |
| libri citati | Lost Art of Ballooning → L'arte perduta della mongolfiera, Almanac of Good Advice → Almanacco dei buoni consigli, Lost Book of Mantras → Il libro perduto dei mantra |
| Deep Forest, Dagger Isle, Loch Lake, Spiritwood | Foresta Profonda, Isola del Pugnale, Loch Lake, Bosco degli Spiriti |
| King's Way (strada) | Via del Re |
| Mondain, Minax, Exodus, Dr. Cat, Iolo, Dupre, Shamino | invariati |
| gold, gold coins | oro, monete d'oro |
| reagenti | perla nera, muschio sanguigno, aglio, ginseng, radice di mandragora, belladonna, seta di ragno, cenere sulfurea |
| moongate | portale lunare; red gate → portale rosso |
| balloon | mongolfiera |

## Incantesimi

| Originale | Nome italiano |
|---|---|
| Create Food | Crea cibo |
| Detect Magic | Rivela magia |
| Detect Trap | Rivela trappole |
| Dispel Magic | Dissolvi magia |
| Douse | Spegni |
| Harm | Danno |
| Heal | Cura |
| Help | Aiuto |
| Ignite | Accendi |
| Light | Luce |
| Infravision | Infravisione |
| Magic Arrow | Freccia magica |
| Poison | Veleno |
| Reappear | Ricomparsa |
| Sleep | Sonno |
| Telekinesis | Telecinesi |
| Unlock Magic | Sblocco magico |
| Trap | Trappola |
| Untrap | Disinnesco |
| Vanish | Sparizione |
| Curse | Maledizione |
| Dispel Field | Dissolvi campo |
| Fireball | Palla di fuoco |
| Great Light | Grande luce |
| Lock | Blocco magico |
| Mass Awaken | Risveglio di massa |
| Mass Sleep | Sonno di massa |
| Peer | Sguardo lontano |
| Protection | Protezione |
| Repel Undead | Scaccia non morti |
| Animate | Animazione |
| Conjure | Evocazione |
| Disable | Menomazione |
| Fire Field | Campo di fuoco |
| Great Heal | Grande cura |
| Locate | Localizzazione |
| Mass Dispel | Dissolvi di massa |
| Poison Field | Campo velenoso |
| Sleep Field | Campo del sonno |
| Wind Change | Muta vento |
| Energy Field | Campo di energia |
| Explosion | Esplosione |
| Insect Swarm | Sciame di insetti |
| Invisibility | Invisibilità |
| Lightning | Fulmine |
| Paralyze | Paralisi |
| Pickpocket | Borseggio |
| Reveal | Rivelazione |
| Seance | Seduta spiritica |
| X-ray | Vista a raggi X |
| Charm | Ammaliamento |
| Clone | Clonazione |
| Confuse | Confusione |
| Flame Wind | Vento di fiamme |
| Hail Storm | Grandinata |
| Mass Protect | Protezione di massa |
| Negate Magic | Nega magia |
| Poison Wind | Vento velenoso |
| Replicate | Replica |
| Web | Ragnatela |
| Chain Bolt | Catena di fulmini |
| Enchant | Incantamento |
| Energy Wind | Vento di energia |
| Fear | Paura |
| Gate Travel | Viaggio nel portale |
| Kill | Morte |
| Mass Curse | Maledizione di massa |
| Mass Invis | Invisibilità di massa |
| Wing Strike | Colpo d'ala |
| Wizard Eye | Occhio del mago |
| Armageddon | Armageddon |
| Death Wind | Vento di morte |
| Eclipse | Eclissi |
| Mass Charm | Ammaliamento di massa |
| Mass Kill | Morte di massa |
| Resurrect | Resurrezione |
| Slime | Melma |
| Summon | Evocazione demoniaca |
| Time Stop | Ferma tempo |
| Tremor | Terremoto |

## Parlata dei gargoyle

L'inglese dei gargoyle ("To be... / To have...") si rende con l'infinito in
testa alla frase, pronomi attaccati al verbo e il voi: *"Salutarvi, umano.
Riconoscere in voi il Falso Profeta!"*. Chi parla un gargoyle stentato (Beh Lem
prima di imparare, Valkadesh prima dell'incontro) usa un pidgin più rozzo:
*"Io poco umano parlare"*.

## Fissati dopo l'audit del 15/12/2026

| Originale | Traduzione | Note |
|---|---|---|
| Iver's Rounding / Ivers Rounding | Punta di Ivers | chiavi `punt,iver,roun` |
| Magincian pastry | torta maginciana | la ricetta di Sandy, anche per Shubin |
| heal / cure / resurrect (guaritori) | **guarire** le ferite / togliere il **veleno** / **resuscitare** | chiavi: heal `guar,feri,cura,sana,heal`, cure `vele,anti,disi,avve,cure`: «cura» è delle ferite, mai del veleno |
| And the dead live again! | E i morti tornano in vita! | la stessa frase per tutti i guaritori |
| May thy persistence and precision lead to success | Che la vostra perseveranza e la vostra precisione vi conducano al successo! | commiato fisso dei gargoyle (Sin'Vraal, Valkadesh, Capitano John; Beh Lem nella compagnia dice «Che perseveranza e precisione...») |
| Sin'Vraal | Sin'Vraal | senza spazio dopo l'apostrofo |
| mantra of X | Mantra della X | maiuscolo, come Runa e Santuario |
| spellbook | libro di magia | anche nei messaggi del motore; mai «libro degli incantesimi» |
| party | compagnia | anche nei messaggi del motore: «modalità compagnia», «la compagnia è già al completo» |
| egg (generatore di creature) | generatore | nel motore e nel sito; «uovo» è solo quello da mangiare o di drago |
| wizard eye, sleep field (oggetti) | un occhio del mago, un campo del sonno | come gli incantesimi |
| fighter | guerriero | come in oggetti.po |
| ranger | ramingo | la classe di Ultima IV e Shamino, anche nel manuale e nel sito; plurale «raminghi» |
| Program, Endgame, Game, Map, Conversation, Portrait, Player (disk) | Programma, Finale, Gioco, Mappa, Conversazioni, Ritratti, Giocatore | i nomi dei dischetti in `U.EXE` («Please insert the … disk»): la ScummVM non li mostra |
| my friend detto all'Avatar | niente «amico mio» fuori dai rami di genere | riformulare («credetemi», «parola mia»): `tools/qa.py` lo segnala |
| Well, ... | Be', ... | mai «Beh» (resta il nome Beh Lem) |

- Nell'inciso «"Battuta", dice X.» la virgola sta fuori dalle virgolette.
- «E'» solo quando la frase non si gira: «Un posto fantastico», «Si tratta di...», «Lui è...».
- Il karma nei messaggi del motore è al **voi** («Il vostro spirito si fa più leggero»), come tutto il gioco.
