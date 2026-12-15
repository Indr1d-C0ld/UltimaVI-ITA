# Revisione del catalogo di quest e traguardi

Revisione del 24/09/2026. Fonti fuse: `quest_A1.json`, `quest_A2.json`, `quest_B1.json`,
`quest_B2.json`, `meccaniche.json` (compresi `dubbi`, `incontri`, `tracce`) e i
`TRAGUARDI_GENERALI` di `mappa/cronista.py` (id `g_*`, non duplicati).
Risultato: `mappa/web/dati/catalogo.json` (JSON valido, controllato con `python3 -m json.tool`).

## In breve

| | totale | di cui |
|---|---|---|
| Quest | 30 | 18 principali, 12 secondarie |
| Passi | 157 | 2 manuali |
| Traguardi | 116 | 45 segreti, 3 manuali |

Traguardi per categoria: incontri 31, curiosità 29, viaggio 11, virtù 11, magia 9,
missioni 8, segreti 7, combattimento 6, crescita 4 (più i 31 `g_*` del cronista).

Controlli fatti su tutto il catalogo, non a campione:

- **Schema**: id unici in minuscolo con trattini bassi (quest; passi dentro ogni quest; traguardi),
  nessun id che cominci per `g_`, `ordine` unico, solo tipi di condizione ammessi, solo nomi di
  statistica esistenti, categorie ammesse, `manuale: true` presente se e solo se c'è un `altro`.
- **Fonti**: ogni foglia `flag`, `oggetto` e `compagnia` è stata confrontata in automatico con la
  riga citata del listato (`SETF npc bit`, `NEW`/`GIVE` dell'oggetto, `JOIN` del PNG). Tutti i
  bit sono confermati alla riga indicata. Le condizioni su oggetti senza un dialogo che li crei
  (rune, pezzi di mappa, Cubo, lente rotta, progetti...) citano la posizione nei dati della mappa
  (`mappa/web/dati/oggetti_N.json`); quelle create da tabelle `DATA` (atti navali, armatura magica,
  strumenti di Ephemerides) sono state controllate a mano sulle tabelle.
- **Prova con il cronista**: tutte le condizioni sono state valutate con `Cronista.vero` su uno
  stato di partita nuova (karma 81, compagnia 1-4, inventario iniziale, pietre ai santuari):
  nessun passo e nessun traguardo risulta vero all'inizio; su uno stato «tutto fatto» ogni
  condizione non legata a un luogo diventa vera.
- **Testi**: seconda persona singolare, come il resto del diario del cronista («Conosci...»,
  «Arrivi a...»): i passi sono al passato prossimo («Hai recuperato...»), le descrizioni dei
  traguardi all'imperativo come i `g_*` («Visita tre città»). Nessun participio o aggettivo che
  fissi il genere dell'Avatar (per esempio «hai raggiunto il fondo della buca», non «sei sceso»).
  Termini dal glossario: Lente del Vortice / Lente gargoyle / Lente di Britannia, Cubo del Vortice,
  Sfera delle Lune, Amuleto della Sottomissione, Altare della Singolarità, Sala della Conoscenza,
  Ordine del Serpente d'Argento, *Il libro perduto dei mantra*, *L'arte perduta della mongolfiera*,
  Cerva d'Oro, Taverna del Cinghiale Blu, Agnello Sgozzato, Tana del Gatto. Titoli di quest senza
  spoiler.

## Struttura delle quest

**La quest principale** (`missione_avatar`, ordine 1) è una catena di otto tappe, ognuna con una
condizione propria che riassume il completamento di una o più quest di dettaglio senza ripeterne i
passi: udienza da Lord British (flag 5/7), le otto rune (`oggetti` 242-249, min 8), le otto pietre
lunari raccolte (`pietra_raccolta` 0-7 tutte), lingua gargoyle + Amuleto (`gargoyle` + 76), Cubo e
due lenti insieme (62 + 394 + 396), sacra missione (`quest` 1), camera del Codex (luogo),
finale (`stat finale`).

Le altre principali, in ordine narrativo: `prime_piste` (2), `libro_profezie` (3), le otto rune
in ordine di virtù (4-11: Onestà, Compassione, Valore, Giustizia, Sacrificio, Onore, Spiritualità,
Umiltà), `santuari` (12), `pietre_lunari` (13), `terra_gargoyle` (14), `lenti` (15),
`cubo_ciclopi` (16: il Custode racconta del Cubo rubato solo nella Terra dei Gargoyle),
`mongolfiera` (17: serve per il Tempio della Singolarità, raggiungibile solo in volo secondo
B066:79-85, B067:35-44, B075:107-110), `sacra_missione` (18). Secondarie: ordine 101-112.

Nota per il sito: `diario.js` oggi ordina le missioni solo per tipo; per l'ordine narrativo va
usato il campo `ordine`.

## Fusioni

| Quest finale | Da | Cosa è cambiato |
|---|---|---|
| `missione_avatar` | mecc. `ritorno_in_britannia`, B2 `destino_codex` | tappe riassuntive; tolti i passi che duplicavano il dettaglio (lingua, Cubo, lenti separati); `lenti_poste` scartato (le posizioni delle lenti a terra non sono nello stato) |
| `prime_piste` | A1 `ritorno_britannia`, mecc. `sfera_delle_lune` | la prova del Compendio è diventata la prima tappa della principale; il possesso della Sfera (vero dall'inizio) è scartato; i portali rossi sono un traguardo; aggiunto il passo `feriti` (Gertan 124/0 o Sasha 126/0) |
| `libro_profezie` | A1 `libro_profezie` | tolto il passo di Nystul (già in `prime_piste`); il ritrovamento della tavola (389) è nella quest della mappa; aggiunto Sin'Vraal (141/0), a cui Mariah rimanda (A033:89) |
| rune (8 quest) | A1, A2, mecc. `otto_rune` | tenute le quest delle singole rune con i passi da dialogo; la quest meccanica `otto_rune` è sparita (la tappa `otto_rune` la sostituisce); aggiunti passi d'avvio dove c'era un solo passo (Nomaan 44/0, piedistallo di Trinsic, arrivo a New Magincia) |
| `santuari` | B2 `otto_santuari`, mecc. `santuari` e `cammino_virtu` | un passo per meditazione (bit 0 dei PNG 192-199); la liberazione del campo di forza non è osservabile |
| `pietre_lunari` | mecc. `pietre_lunari`, B2 passo `pietra_lunare` | otto passi `pietra_raccolta`; `pietre_nel_cubo` scartato (serve il frame, che il cronista non vede) |
| `terra_gargoyle` | B2 `falso_profeta`, parte di mecc. | titolo cambiato («Il Falso Profeta» anticipava la rivelazione) |
| `lenti` | B2 `lente_vortice`, A1 `lente_concava`, mecc. | una sola catena Naxatilor → Sala → frammenti → Fabbricante → Ephemerides → spada di vetro → Lente di Britannia |
| `cubo_ciclopi` | B1 | il passo del pesce ora richiede anche di aver conosciuto Papà (143/0), per non scattare con un pesce qualsiasi |
| `mongolfiera` | A2, B1, mecc. | un'unica catena: progetti, filo (Arbeth), panno (Charlotte), involucro (Marissa), navicella (Michelle), calderone e corda (con i progetti), montaggio (420 o veicolo 423), volo (423) |
| `sacra_missione` | B2, mecc. | invariata, con `quest` 1 al posto dell'«altro» |
| `mappa_strappata` | A1 `mappa_heftimus`, A2 `passato_whitsaber`, B1 `tesoro_hawkins`, B2 `mappa_pirata`, mecc. `mappa_strappata` | 17 passi: racconto di Homer, confessione di Whitsaber, i nove pezzi con la loro provenienza, promessa, scavo, tomba, tesoro, mantello riconsegnato |
| `becchini` | B1 `fosse_di_mole`, B2 `becchini` | catena alternata Glen/Mole; il primo messaggio vale da chiunque si cominci; la pala è un traguardo (accende tutti i bit in un colpo) |
| `torta` | A2 `torta_sandy`, B2 `uovo_drago` | uovo, consegna a Sandy, consegna a Shubin (manuale) |
| `fuochi_fatui` | A1 `ottavo_cerchio`, B2 `commercio_xorinia` | Xiao controlla proprio il bit 3 del fuoco fatuo (A036:243) |
| `sherry`, `caccia_chuckles`, `mago_di_oz`, `fantasma_quenton`, `gilda_ladri`, `mantra_elad`, `libro_snilwit`, `scudo_serpente` | A1, A2, B1, B2 | testi rivisti; `caccia_chuckles` chiude con il bit 0 di Smith (132) al posto della posizione della capanna; `fantasma_quenton` ribattezzata «Uno spettro senza voce» |

`braccio_andrea` (A2) non è più una quest: aveva un solo passo; restano i due traguardi.

## Condizioni «altro» convertite

| Dove | Prima | Ora |
|---|---|---|
| lingua gargoyle (B2, mecc.) | «byte 0x1c5f» | `{"tipo":"gargoyle"}` |
| sacra missione (B2, mecc.) | «quest_flag = 1» | `{"tipo":"quest","valore":1}` |
| permesso di Anya (A1) | «bit 13/5 spento» | `tutte[flag 13/7, non flag 13/5]` (Anya spegne il bit solo se Ariana ha il 7, A015:80-84) |
| traguardo «Con il permesso della mamma» | idem | `tutte[flag 13/6, non flag 13/5]` |
| traguardo «Cinque monete di menzogna» (B1) | «bit 112/6 spento» | `tutte[flag 112/7, non flag 112/6]` |
| chiave resa a Pridgarm (A2) | «bit 61/2 che si spegne» | `tutte[flag 60/0, non flag 61/2, non oggetto 64/11]` |
| otto pietre lunari (B2, mecc.) | «8 oggetti 73» | `pietra_raccolta` 0-7 |
| pietre lunari singole, «santuario liberato» | «voce della tabella a zero» | `pietra_raccolta` i |
| portale personale | «voce diversa da zero e dall'iniziale» | `una[pietra_posata 0-7]` |
| mongolfiera, nave, scialuppa, zattera | «obj_n dell'attore 0» | `veicolo` (nave, mongolfiera, zattera sono già `g_*`) |
| terra dei gargoyle, 4° livello | luogo con raggio 128 | `g_gargoyle`, `g_profondo` (scartati come doppioni) |
| portale rosso / blu | «salto di posizione» | `stat portali_rossi` / `portali_lunari` |
| accampamento | «contatore 0x1bf2» | `stat riposi` |
| eclissi, ferma tempo | «timer 15 / 14» | `timer` i 15 / 14 |
| «Hic!» | «alcol > 3» | `alcol` min 4 |
| primo nemico, 6400 punti | «esperienza dell'Avatar» | `stat esperienza_guadagnata` (somma dei guadagni di tutti i membri: descrizione adattata) |
| livello 6 | «livello attore 1» | `stat livello_max` 6 |
| finale, profezia lampo | «evento di fine partita» | `stat finale`; la profezia lampo è `tutte[finale, non giorni ≥ 336]` |
| «Passaggio negato» | «quest_flag = 0» | `tutte[luogo 923,873,0 r1, non quest 1]` |
| la prigione | luogo + ora | solo `luogo` 231,186,0 r0 (l'ora non è un tipo); descrizione adattata: «Finisci in una cella della prigione di Yew» |
| traduzione di Mariah (A1) | libro + due metà | `tutte[60, 389, 390, luogo Biblioteca 891,436 r12]`, testo che dice solo ciò che la condizione prova |

## Scartati e perché

**Passi.**
- `consiglio_nystul` (A1, libro) e `lente_gargoyle` (A1): doppioni di passi tenuti altrove.
- `seconda_lente` (B2): il bit 2 di Naxatilor spento *dopo* essere stato acceso non è esprimibile;
  `tutte[396, non 168/2]` scatterebbe anche senza aver mai parlato con lui.
- `indizio_sandy` (A2): stessa condizione (75/2) della consegna dell'uovo.
- `tesoro` di B1 e `tavola_trovata` di A1 (389): tenuto una volta sola, nella quest della mappa.
- `lenti_poste`, `pietre_nel_cubo` (mecc.): posizioni a terra e frame non sono nello stato.
- `portale_verso_gargoyle` (mecc.): il cronista non distingue la destinazione del portale.
- `pala` (B2, quest `becchini`): è una scorciatoia che accende tutto, ora è il traguardo «Una pala come si deve».
- `smith` (A1): la posizione della capanna è stata sostituita dal bit 0 di Smith (132), acceso al primo saluto (B033:12).

**Traguardi doppioni dei `g_*`**: terra dei gargoyle, profondità, nave, zattera, mongolfiera,
lingua gargoyle (B2 e mecc.), compagnia al completo, livello 4 e 8 (anche «ottavo livello» di B2),
karma 80 (anche «esempio per tutti» di B2), karma basso, Kal Lor (= `g_morte`), otto rune, libro di magia.

**Traguardi fusi fra gruppi**: Ottavo Cerchio (A1 + mecc.), campione del fuoco fatuo / Armageddon
(B2 + mecc.), Resurrezione appresa (B1 + mecc.), Seduta spiritica (A2 + mecc.), atti navali
(A1 + A2 + B1 + mecc., ora «Armatore» per le navi e «Una barca a remi» per le scialuppe, con le
qualità verificate nelle tabelle di Fentrissa 1-2/128-129, Peer 3-4/130-131, Trebor 5-6/132-133,
Arty 7-8/134-135), statue dei tre principi (B2 + mecc.), prima meditazione (B2 + mecc.),
pellegrinaggio (B2 + mecc.), nove pezzi (B1 + mecc.), spada di vetro (A2 + mecc.), «vero nome»
(A2 Antonio/Conor + B1 Gertan/Ahrmaand + Culham di A1: ora un solo «Un nome onesto»),
domande sul Compendio (A1 Mariah + A2 Selganor + Lord British: «Chi ha letto il Compendio»).

**Traguardi che erano solo la copia di un passo** (restano nel diario come passi): pietra nera,
rapporto a Geoffrey, prova e lettura di Mariah, rune singole, chiave della cripta, lente
concava, formaggio a Sherry, prima e ultima pergamena, gilda degli artigiani, flauto, torta a Sandy,
smascheramento di Whitsaber, cesto, spettro, coltello di Michael, Ordine e scudo del Serpente,
scudo per mappa, mappa immangiabile, lente restaurata, demone gentile, camera del Codex, tesoro.
Tenuti invece come traguardi, pur coincidendo con un passo, quelli che segnano un momento
notevole: vero Avatar, resa, sacra missione, finale, compagni, gilda dei ladri, affari con Xorinia,
Il libro perduto dei mantra, pace di Quenton, parola di pirata.

**Traguardi non veri o non verificabili**:
- «Il carceriere distratto» (chiavi 64/7): nella scrivania del carcere (235,183,0) ci sono quattro
  chiavi di qualità non esportata, probabilmente le stesse (e l'arresto ci sposta la chiave 9):
  il possesso non prova il dono di Pridgarm.
- «E i morti tornano a vivere» (A1, mecc.): la statistica `resurrezioni` del cronista conta il
  ritorno in vita dell'**Avatar** (pf da 0 a più di 0), non dei compagni: il traguardo sarebbe falso.
- «Sentiero della Virtù» (karma 60): il karma iniziale è 81 (`ul6/SAVEGAME/OBJLIST` 0x1bf9), si
  sbloccherebbe al primo secondo.
- «Un compagno è caduto», «Naufragio», «In sella» (cavallo), «Maestri d'armi» (un compagno diverso
  dall'Avatar a livello 8, quasi doppione di `g_livello_8`): servono dati che il
  cronista non ha (stato dei membri morti, passaggio 412 → 415, obj_n 431 dei membri).
- Battute senza flag di A1 (spam/humbug escluso, vedi sotto): storia di Dupre, Signor Naso, miao,
  salute, barzelletta di Chuckles, fusa di Kytyn, cavallo parlante di Wilbur, sogno di Nema, terra
  piatta, divinazione di Penumbra, brindisi di Manrel, rissa di Culham, nome falso, informazioni di
  Heftimus, pepite in corone, carità di Tiberius, speranza per Matt: nessuna traccia nello stato.
- «Una notte in cella» con l'ora: l'ora non è un tipo; resta «Dietro le sbarre» con il solo luogo.

## Condizioni ancora manuali

| Voce | Perché |
|---|---|
| `mago_di_oz/consegna` | la consegna non accende flag: il libro 151/75 sparisce e arrivano gemme (A005:270-271), indistinguibile dal perdere il libro e trovare gemme |
| `torta/shubin` | nessun flag: l'uovo sparisce e il karma sale di 5 (B054:94-95), ripetibile |
| `pellegrino` | i bit 0 degli altari 192-199 non sono mai accesi tutti insieme (all'ottavo l'altare spegne gli altri, B093:89-98); coincide con il 100% della quest `santuari` |
| `menu_dei_bari` | il menu segreto di Iolo (A004:108-139) non lascia traccia |
| `cremazione` | l'Urna delle Ceneri (170) esiste anche sulla mappa (137,185,0 e 211,139,2) |

Proposta per il cronista: un tipo `{"tipo":"passi","quest":"santuari","min":8}` (passi già
registrati di una quest) renderebbe automatici `pellegrino` e permetterebbe di recuperare la
«seconda lente» di Naxatilor.

## Condizioni approssimate e casi limite

- **Luoghi e raggi**: Cove e New Magincia r 28 (come le città del cronista), Jhelom r 28 (con Sherry
  in compagnia), piedistallo di Trinsic r 3, cripta di Beyvin r 3, Biblioteca del Lycaeum r 12,
  Sala della Conoscenza r 12, scavo e tomba di Hawkins r 2, camera del Codex r 6, barriera r 1,
  cella di Yew r 0, Santuario della Spiritualità r 3, Tana del Gatto r 6. Le coordinate vengono
  da `luoghi.json`, `personaggi.json` e dalla posizione di cartelli e oggetti.
- **`chiave_resa`** scatta anche se si è arrivati a Boskin senza la chiave (grimaldelli o magia).
- **`runa_compassione`**: chi mente ad Ariana non avrà mai il passo `permesso` (la quest resta al 67%):
  è voluto, e c'è il traguardo segreto della bugia.
- **`libro_profezie/prima_lettura`**: se al primo colloquio si hanno già libro e due metà della tavola,
  Mariah traduce subito e il bit 7 non si accende mai (A033:37-47): il passo resta vuoto.
- **Arrivi**: `nomaan`, `piedistallo`, `magincia`, `lenora`, `marney` fanno «cominciare» la quest al primo
  incontro con il PNG o con il luogo, anche prima di sapere della runa.
- **Incantesimi** (Ottavo Cerchio, Resurrezione, Viaggio nel portale, Armageddon): il cronista deve
  vedere gli oggetti 58 dentro il libro di magia (57). L'Ottavo Cerchio di Xiao esclude 112
  (solo dal fuoco fatuo) e 117 (Rudyom), il traguardo generico li comprende tutti (112-121).
- **Bit che si spengono** (il cronista li ferma perché è monotono, ma deve vederli accesi):
  meditazioni 192-199 (azzerate a fine giro), Naxatilor 168/2, Zoltan 133/7 e Arturos 138/7 (fino al
  dialogo successivo), Finn 163/7 (idem), Andreas 139/7 e Wanda 140/7 (fino al congedo), Kador 135/7
  (fino al pagamento, nello stesso dialogo), Pridgarm 61/2, Selganor 64/7. Un diario cominciato a
  partita avanzata non recupera ciò che si è spento prima.
- **`profezia_lampo`** («Entro l'anno» dal 15/12/2026: il titolo «Profezia lampo» si confondeva con «In un lampo») conta i giorni dall'inizio del diario, non dall'inizio del gioco (4/7/161):
  con un diario aperto a partita avanzata è più indulgente.
- **Menu dei bari di Iolo**: può accendere qualunque bit, dare oggetti, cambiare karma e quest_flag
  (A004:173-205, 405-436): passi e traguardi ottenuti così risultano come veri.

## Audit del 15/12/2026: correzioni dell'onda 1 (missioni e traguardi)

Dal rapporto `audit-2026-12-15/contenuti.md` (rilievi 1-15) e da `testi.md`; resoconto completo in
`audit-2026-12-15/onda1/missioni.md`.

- **Passi morti → `escluso_se`.** Venti passi hanno ora una condizione che li chiude come «strada diversa» o
  «occasione perduta» (con `escluso_testo` per la riga del diario): `becchini` (la pala chiude in un colpo i messaggi;
  la pala non serve se la lite si chiude coi messaggi), `mantra_elad/mantra_vero` (mantra sbagliato),
  `runa_compassione/permesso` (bugia ad Ariana), le scorciatoie di `runa_onesta`, `runa_giustizia` e `cubo_ciclopi`
  (runa o cubo già in mano). Il campo lo valuta il cronista (specifica nel resoconto); finché non lo fa, i passi restano
  aperti come prima.
- **Correzioni con i tipi di sempre.** `becchini/ricompensa` = bit 6 di Glen (arriva anche in fondo ai messaggi);
  `libro_profezie/prima_lettura` = bit 7 o 6 di Mariah, `traduzione` = bit 6, nuovo, «profezia letta», acceso con il
  7 in L004 (`mod/converse/A033_Mariah.u6s`): Nystul smette di sollecitare; `runa_onesta/cripta` vale anche con la runa
  in mano; le sette pergamene di Chuckles valgono anche lette a terra (`conteggio letture`, testo = qualità − 1).
- **Santuari**: otto passi nuovi `liberazione_0`…`7` (il campo dissolto: evento `uso campo_runa`, o la meditazione,
  che senza campo dissolto non si fa): 192 passi.
- **Traguardi**: `otto_parole` con `distinte` (le rune diverse); `socio_della_gilda` vuole anche un acquisto da Budo
  (gruppo 5): col solo bit 7 era il doppione di `collega_di_gilda`; `profezia_lampo` → «Entro l'anno»; `g_codex`
  («Tieni fra le mani il Codex», impossibile: peso 0) diventa «Leggi il Codex» nel modulo del cronista.
- **Indizi**: il livello 1 delle catacombe e di Naxatilor non dà più risposta, luogo e parola chiave.

## Note per il cronista e il sito (file non toccati)

1. **`g_karma_alto` si sblocca al primo secondo**: il karma di una partita nuova è 81
   (OBJLIST 0x1bf9 del pacchetto; nessuno script di creazione lo cambia) e la soglia è 80.
2. **`stat resurrezioni`** conta il ritorno in vita dell'Avatar (lo stesso momento di `morti`), non
   la resurrezione dei compagni: per un traguardo «riporta in vita un compagno» serve una statistica
   dedicata (membro che torna nell'elenco con il bit 0x10 spento).
3. **`portali_rossi`** si incrementa anche alla rinascita dopo la morte e con l'incantesimo Aiuto:
   il punto di rinascita (307,352,0) è la destinazione 8 della Sfera, che l'Avatar ha sempre con sé.
   `portali_lunari` conta anche Viaggio nel portale.
4. **`pietra_raccolta`**: se lo stato portasse la tabella delle pietre ancora vuota (tutti zeri),
   scatterebbero otto passi e una tappa della principale. Suggerimento: considerare «tutte a zero»
   valido solo se nell'inventario c'è almeno una pietra lunare (73).
5. L'evento finale dice «Il Codex torna nel **Vuoto**»: nel glossario *Vortex* è **Vortice**.
6. `g_codex` si chiama «Il Codex della Saggezza **Infinita**»: nel glossario è «della Saggezza **Suprema**».
7. `assets/traguardi.js` elenca solo `catalogo.traguardi`: i 31 `g_*` vengono registrati ma non
   compaiono nella pagina dei traguardi.
8. `assets/diario.js` ordina le missioni solo per tipo: usare `ordine`.

## Dubbi aperti

- **Pezzo di Heftimus**: il 406 (149,5,3) è il più probabile per «il sotterraneo Wrong» (l'ingresso di
  Wrong porta verso 124,19,1; il 403 e il 400 sono nella zona sotto Deceit), ma la zona è vicina
  anche a Covetous. Il testo del passo non nomina il sotterraneo.
- **Scavo di Hawkins**: `luoghi.json` mette la Grotta dei Pirati a 707,834,0, cioè sul punto di scavo; da
  verificare che la scala 179,211,1 non sia raggiungibile per altre vie. La tavola d'argento è a
  155,213,4, più in basso della tomba (179,201,1).
- **Santuari**: non è verificato se si possa meditare o prendere la pietra lunare con il campo di forza
  ancora attivo; in quel caso passi e tappa scatterebbero prima della liberazione.
- **Mongolfiera**: che il Tempio della Singolarità si raggiunga solo in volo lo dicono i dialoghi; la Sfera
  ha una destinazione a 128,86,5, una trentina di caselle a sud del tempio (127,55,5).
- **Fuoco fatuo**: i flag sono scritti in chiaro sul PNG 201 mentre si parla con un attore temporaneo;
  da verificare che lo slot 201 non venga azzerato. *Nota del 9/10/2026 (F6.3): verificato, non viene azzerato. Lo slot 201 non è mai un attore temporaneo: nel gioco originale gli attori temporanei partono dal 224 (in un incontro vero i quattro fuochi fatui di un uovo prendono gli slot 224-227), in ScummVM dal 203 (`scummvm-it/engines/ultima/nuvie/actors/actor_manager.cpp:104-108`). Nell'originale il bit 0 del byte 201 resta dopo il colloquio, quando i fuochi fatui se ne vanno, dopo un salvataggio e un caricamento e a una nuova schiusa; in ScummVM resta dopo un salvataggio e un caricamento (`mappa/studio/_lavoro/f6/prove/f63/dialoghi/prova_r26.txt`; `mappa/studio/_lavoro/f6/prove/f62/col-scummvm/f63/LEGGIMI.txt`, partita «wisp»).*
- **Seduta spiritica**: il bit 7 di Quenton lo accende anche lo script dell'incantesimo in ScummVM
  (`seance.lua:6-8`); la mod F3 è collaudata dal dialogo.
- **Forziere di Marney** (81,493,0): runa, libro e cesto allo stesso livello, mentre la poesia parla di un
  cesto: forse la runa era dentro il cesto nell'originale (conta solo il possesso).
- **Il cuoco gargoyle** accende il bit 0 al congedo anche se si rifiuta la carne: il traguardo dice solo
  «congedati».
- **Tutte le tracce del motore** vengono da Nuvie (ScummVM), che legge e scrive lo stesso
  formato dell'originale.

## Possibili bug originali

Tutte le segnalazioni dei ricercatori (fonte fra parentesi quadre), con una prima valutazione.
Le righe senza nota «verificato» sono riportate come le hanno scritte i ricercatori.

**Probabili bug**

| # | Dove | Descrizione | Valutazione |
|---|---|---|---|
| 1 | A053 Peer :222, A072 Trebor :225, A068 Michelle :287 | nella colletta di gruppo il totale viene reimpostato a 400 monete (codice copiato dai guaritori): si pagano 400 monete invece di 200/250/30/20/300 [A2] | verificato (`ASSIGN d4:400` dopo il controllo del prezzo) |
| 2 | A081 Tobatha :218, 230, 271 | la voce *cure* controlla `WOUNDED` invece di `POISONED` [A2] | verificato alle tre righe |
| 3 | B077 Farmer Nash :24-27 | chiede il nome ma stampa `$0` senza assegnarlo (Krill lo fa, B078:24-25): esce una stringa vecchia [B2] | verificato |
| 4 | B002 Mortude :7-17 | il dialogo legge il bit 0 ma non lo accende mai, nemmeno col nome: il nome non compare mai [B1] | verificato; innocuo per il gioco |
| 5 | A095 Charlotte L004 :139-146 | l'acquisto della lana guarda solo il primo membro della compagnia, senza ciclo [A2] | da confermare |
| 6 | B044 Papà :128 | consegna la chiave 64/13 con `GIVE` senza controllare di averla (il controllo `HASOBJ` c'è solo per *lock/key*, :66) [B1] | fragile |
| 7 | B049 Stephanie :311-312 | due `JUNK 9` in mezzo al testo della cura gratuita, seguiti da `[you were...` [B1] | da verificare la resa del testo |
| 8 | B086 Ybarra :159 | la tabella dei cibi (L007) contiene `\xd2\xff` e finisce con `JUNK 0` [B2] | forse lettura errata del disassemblatore |
| 9 | A065 Tara :188 | refuso inglese «Sasha approaches» [A2] | già corretto nella traduzione |
| 10 | B004 Arbeth :342/:348 | offre 6 monete per la lana e ne dà 10 [B1] | già nel registro (testo allineato a 10) |

**Economia e scorciatoie (forse volute)**

| # | Dove | Descrizione |
|---|---|---|
| 11 | B102 Fuoco fatuo :53-60, 82-121 | lo scambio non toglie *Il libro perduto dei mantra*; la pergamena di Armageddon si riottiene a ogni richiesta; il «no» finale riempie di pepite d'oro tutta la compagnia [B2] |
| 12 | B054 Shubin :94-95 | la consegna dell'uovo di drago è ripetibile: +5 karma per uovo, dieci uova a Destard [B2] |
| 13 | A095 Charlotte / A098 Aurendir | Charlotte compra la lana a 10, Aurendir la vende a 5 [A2] |
| 14 | A092 Antonio :62-64 | *cono*/*star* nel menu principale salta la domanda sul più umile e dà subito la runa [A2] |
| 15 | B039 Arturos :256-263 | toglie le monete prima di controllare il peso: se non puoi portare la mappa si tiene soldi e mappa [B1]; il testo lo dichiara («e tengo anche i soldi»), quindi probabilmente voluto |
| 16 | A061 Pridgarm :118 / :29 | -5 karma al prestito della chiave, +7 alla restituzione [A2]; sembra voluto |

**Stranezze di progetto, innocue**

| # | Dove | Descrizione |
|---|---|---|
| 17 | B069 Naxatilor :31-46 | il bit 0 si accende solo se al saluto il karma è almeno 80, altrimenti ripete il saluto da primo incontro a ogni visita [B2] |
| 18 | B064 Finn | non accende mai il bit 0: il nome non compare mai [B2] |
| 19 | B008 Hendle :18-19 | il bit 0 si accende solo incontrandolo fuori dalla bottega; chiedergli il nome non basta [B1] |
| 20 | B101 Singolarità; B090-B092 statue | l'altare non controlla i bit delle tre statue; le statue accendono il bit 0 anche salutando senza il mantra [B2, mecc.] |
| 21 | B076 Cuoco gargoyle :140, 152 | il bit 0 si accende al congedo anche rifiutando la carne [B2] |
| 22 | B079 Mole :125-135 | la pala regalata accende in un colpo i bit 2-6 di Glen: il discorso della ricompensa di Glen (gli averi del mago morto, B047:10-15) non si sente più [B1, B2] |
| 23 | A015 Anya :54-61, 152-164 | chiede di trovare una magia che ridia l'udito a Matt, ma nessun dialogo ha un seguito: filo incompiuto, come l'omicidio di Quenton prima della mod [A1] |
| 24 | A033 Mariah :37-47 | se si arriva al primo colloquio con libro e due metà della tavola, la «prima lettura» (bit 7) non avviene mai [revisione] |
| 25 | A054 Ben | il testo dell'intrusione in casa dice che si prepara a difendersi, ma il `WORKTYPE` non cambia [A2] |
| 26 | A076 Whitsaber | dice che chi prende la runa la restituirà per onore, ma nessun dialogo lo controlla [A2] |
| 27 | Forziere di Marney (81,493,0) | runa, libro e cesto allo stesso livello, mentre la poesia parla di un cesto [A2] |
| 28 | B103 Guardia :15 | il bit 0 va su `d3:235`, cioè sull'attore temporaneo della guardia [B2] |
| 29 | B030 Sutek :10-11 | il bit 1 (ultima domanda concessa) si spegne a caso alle visite successive [B1] |
| 30 | B060/B053/B057 | Gherick fa un solo scudo e Morchella lo prende in cambio del pezzo di mappa: poi la frase d'onore di Koranada (B060:44-47) non è più ottenibile [B2] |

**Probabili falsi allarmi** (la regola è già nel registro: una risposta senza `JUMP` salta le
chiavi successive fino a `ENDANSWER`, dopo il quale c'è il salto; una domanda `ASKC` che gestisce
solo il «no» prosegue di proposito con il «sì»)

| # | Dove | Descrizione |
|---|---|---|
| 31 | B082 Sinjen :13-16 | la risposta a *warr* non ha `JUMP` [B2] |
| 32 | A061 Pridgarm L004 :141-161 | l'`ASKC "yn"` gestisce solo «n»; con «s» consegna le chiavi delle celle [A2] |
| 33 | A064 Selganor :135-147 | domanda sul flauto: il «sì» cade oltre `ENDANSWER` [A2] |
| 34 | A064 Selganor | le note di «Pietre» sono chiavi da 4 caratteri, basta «6789» [A2]; già trattato nel registro (domande anticopia) |

**Motore (ScummVM/Nuvie), non dialoghi**

| # | Dove | Descrizione |
|---|---|---|
| 35 | `scripts/u6/magic/circle_01/help.lua`, `actor.lua:3709-3714` | l'incantesimo Aiuto non toglie esperienza, mentre il manuale dice che di solito costa molti punti [mecc.]; da confrontare con il gioco originale |
| 36 | oggetti di quest | il Cubo del Vortice che sparisce se posato: già nel registro (aperto, non riprodotto) |
