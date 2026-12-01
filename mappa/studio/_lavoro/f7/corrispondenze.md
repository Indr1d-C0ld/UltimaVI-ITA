# F7, corrispondenze fra il progetto, le ricerche e le critiche

*15 ottobre 2026 · allegato della terza stesura di `mappa/studio/PROGETTO_F7.md`, rivista dopo tre critiche.*

Per ogni decisione del progetto (§7), da quale decisione proposta delle sei ricerche viene, e quali rilievi delle tre critiche l'hanno cambiata. Le ricerche sono in questa cartella: `motore.md` (sigle D-M), `stato.md` (D-S), `forme.md` (D-F), `server.md` (S), `riuso.md` (D-R), `fedelta.md` (DF). Le critiche: `critica_fedelta.md` (sigla «fed.»), `critica_fattibilita.md` («fatt.»), `critica_sicurezza.md` («sic.»). «—» vuol dire che la decisione è nuova, scritta nel progetto sui fatti delle ricerche o nata da un rilievo. L'esito di ogni rilievo, col file su cui è stato verificato, è al §8 del progetto.

**I numeri.** Le decisioni da D1 a D45 tengono il numero della prima stesura, anche dove la revisione ne ha cambiato il testo. Sono nuove la D0 (prima di tutte) e le D46, D47, D48 (nel gruppo B). La D9 sta in testa, nel gruppo A, ma tiene il suo numero. Nel codice e nei file di prova si scrivono F7-D0…F7-D48 e F7-P1…F7-P17.

## Le decisioni

| Progetto | Ricerche | Rilievi | Che cosa cambia |
|---|---|---|---|
| **A. Che cosa vuoi, chi gioca, la forma e il motore** | | | |
| D0 Che cosa vuol dire «persistente» | — | fed. G1 | nuova; senza consigliata: è il senso della richiesta |
| D9 Chi sono i giocatori | `forme.md` D-F2 | fed. G2; fatt. L6 | spostata in testa; quattro domande (con chi, dove, quando, con quale sistema), senza consigliata; la (b) «nessuno, per ora» dice che servono solo F7.0 e F7.1a |
| D1 La forma del gioco a più giocatori | `forme.md` D-F1; `fedelta.md` DF1, DF2; `server.md` S11 | fed. G1, G2; fatt. M1 | la (a), consigliata se la D0 è (a) o (c), comincia dallo stesso tavolo; la (c) è la strada se la D0 è (b); stime rifatte |
| D2 Il motore | `motore.md` D-M1 | fed. G1 | la (a) consigliata se la D0 è (a) o (c); la (d) legata al §3.11 |
| D3 Di chi è il mondo | `stato.md` D-S1; `fedelta.md` DF1; `forme.md` D-F4 | fed. G1 | la (a) consigliata se la D0 è (a) o (c) |
| D4 Il gioco insieme dal vivo | `motore.md` D-M2; `fedelta.md` DF2; `server.md` S11; `forme.md` M5 | fed. G2, M5; fatt. M3 | lo stesso tavolo prima; i ruoli fuori dal motore; il telecomando col VNC in sola visione e il canale con l'identità; da 5 a 9 sessioni |
| D5 Dove sta la rete | `motore.md` D-M3; `server.md` S4 | sic. M1 | HTTPS obbligato su `/u6f7/` e sul WebSocket; cookie sempre `Secure` |
| D6 L'originale nella F7 | `motore.md` D-M4; `forme.md` D-F5 | sic. G3 | il messaggero prende solo versioni col registro delle impronte; l'amico nell'originale da Balthasar |
| D8 Il lanciatore senza schermo | `motore.md` D-M6 | fatt. M4, M5 | nella F7.0, senza condizione, con il lanciatore degli spazi e il banco della Sala |
| **B. Dove giocano, e la staffetta** | | | |
| D10 Dove giocano | `server.md` S2; `forme.md` D-F3 | fed. G2; sic. G1 | **la consigliata cambia**: la (a) è lo stesso tavolo per chi è vicino e Balthasar dal browser per chi è lontano; la vecchia (a), «sul PC secondo la forma», è la (b), solo con la D11 (b) |
| D11 La versione italiana per chi gioca lontano | `server.md` S3; `riuso.md` D-R10; `forme.md` D-F3 | sic. G1; fatt. M10; fed. M8 | **la consigliata cambia**: la (a) è niente kit, si gioca da Balthasar (era la b); il kit è la (b), descritto per quello che è, un allentamento, con le difese e un sì esplicito; la vecchia (d) è la (c), la vecchia (c) la (d) |
| D12 Quanti Avatar in un mondo | `forme.md` D-F4 | fed. G1 | la R1 secondo la D0 |
| D46 Dove gira il cronista di un amico | — | fatt. G1 | nuova: consigliata sul server, in un contenitore senza rete |
| D47 Lo spazio e la memoria della staffetta | — | fed. G3; fatt. G2 | nuova: uno spazio comune, eccezione dichiarata alle regole 4 e 5; le consegne scritte |
| D48 Il motore della staffetta | — | fed. L9 | nuova: l'originale di serie |
| **C. Identità, spazi e accesso** | | | |
| D13 Come entrano gli amici | `server.md` S1; `riuso.md` D-R1 | sic. M9; fatt. L7 | dalla F7.1b; inviti monouso con scadenza, registrazione aperta spenta, e-mail facoltativa, Brevo dichiarato, revoca immediata. Già nella prima stesura la consigliata era il Core (S1 a) e non il file di password (D-R1 a) |
| D14 Uno spazio per giocatore | `riuso.md` D-R2 | fatt. G2 | più uno spazio per ogni staffetta |
| D15 Il portale personale degli amici | `server.md` S10 | fatt. G1 | niente pagine personali all'inizio, ma il cronista sì, sul server e chiuso |
| D16 La carriera di oggi | `riuso.md` D-R8 | — | uguale |
| D17 Come si riconoscono i programmi | `server.md` S5 | sic. L1, L4, M3 | API dei programmi separata (solo Bearer, niente cookie, niente CORS); biglietto con l'Encrypted JSON di Guacamole |
| D18 Spoiler, impostazioni, quaderno e ritratti | `riuso.md` D-R5, D-R6, D-R7 | sic. L3; fed. G3 | lo spoiler in PHP; il quaderno della staffetta comune ai suoi giocatori |
| D19 Dove vivono account e mondo comune | `server.md` S8 | sic. L5 | MariaDB in Docker su 127.0.0.1 o di sistema; utente minimo; `/etc/u6f7/config.php` |
| **D. Che cosa passa fra le Britannie** | | | |
| D20 Che cosa passa | `fedelta.md` DF5 | — | uguale (la (c) aggiunge le «ossa» di NetHack, già nella prima stesura) |
| D21 Che cosa entra dentro il gioco | `forme.md` D-F5; `motore.md` D-M7 | fed. M4, L8 | il fuoco fatuo nell'originale solo con una build per giocatore (P17); l'eco si legge guardando o al bivacco; una (e) nuova con l'eco automatica |
| D22 Le parole dei giocatori | `forme.md` D-F6 | fed. M7; sic. M7, L2 | **la consigliata cambia**: testo libero nella Sala (era la b), vocabolario chiuso solo nel gioco, scritto da noi; la vecchia (a) è la (b) |
| D23 Chi dice battute nuove | `fedelta.md` DF11 | fed. M2, M4, L4, L5 | Iolo come bardo per nome, con la regola dello spoiler più stretta; Peyton l'oste; «In un altro mondo» |
| D24 Confronti e classifiche | `forme.md` D-F8; `fedelta.md` DF9; `riuso.md` D-R4 | fed. L2 | la colonna «Riferito a Lord British» |
| D25 Il tempo | `forme.md` D-F7; `stato.md` D-S2 | fed. M3 | le lune affiancate, senza appuntamenti; gli appuntamenti solo con un orologio comune, nella F7.7 |
| **E. Il mondo comune** | | | |
| D26 La trama e gli oggetti unici | `stato.md` D-S3 | — | uguale |
| D27 I PNG uccisi | `stato.md` D-S4; `fedelta.md` R3 | fed. M6 | il quinto gradino solo con la (b) |
| D28 I compagni | `stato.md` D-S5 | — | uguale |
| D29 Dove sta lo stato del giocatore | `stato.md` D-S6 | — | uguale |
| D30 Le scorte finite e il ripristino | `stato.md` D-S7 | — | uguale |
| D31 Uno per volta o in parallelo | `stato.md` D-S8 | fed. M6; fatt. M11, L1 | **riscritta**: (a) uno per volta col confronto a due, (b) in parallelo con la fusione a tre vie; vale solo il salvataggio composto; la vecchia (b) è la (c), la vecchia (c) la (d) |
| **F. Karma, morte, finale e spirito** | | | |
| D32 Il karma con più persone sullo stesso Avatar | `fedelta.md` DF3 | fed. L3 | il «chi» solo come riga del racconto, nessun totale |
| D33 La morte | — | — | uguale (nuova già nella prima stesura, sui fatti di `fedelta.md` §3.2 e `forme.md` §2.1, §3.2) |
| D34 Chi è l'amico che entra nella partita | `fedelta.md` DF4 | fed. M5, L6 | la squadra del Compendio; Seggallion compagno naturale |
| D35 Il finale | `fedelta.md` DF6 | fed. G3, L7 | il capitolo finale della staffetta insieme; la (b) cita la lente concava e si lega alla D36 |
| D36 Il gargoyle | `fedelta.md` DF7 | — | uguale |
| D37 Un mondo comune di cittadini | `fedelta.md` DF8 | fed. G1 | senza consigliata fino alla D0 |
| D38 Le linee rosse | `fedelta.md` DF10 | fed. G1, M2 | la R1 secondo la D0; la R8 con l'eccezione del canto di Iolo |
| **G. Riservatezza, fiducia e dati** | | | |
| D39 Che cosa vede l'altro | `server.md` S7 | sic. M6, M8, L3, L6; fatt. M6 | specchio coi ritiri; dizionario privato; nessuna pagina pubblica; l'amministratore e i suoi strumenti; Brevo; i 14 giorni delle copie |
| D40 Quanta fiducia nei programmi, e nella Sala | `server.md` S6 | sic. G3 | la fiducia nella Sala è quella in www-data; il validatore |
| **H. Strumenti e aperti** | | | |
| D42 Classificare adesso «di chi è» | `riuso.md` D-R3 | — | uguale; la regola per classificare è di `stato.md`, §2.3 |
| D43 L'interprete dei listati | `riuso.md` D-R9 | — | uguale |
| D44 Gli aperti della F6 | `riuso.md` D-R11 | — | uguale |
| D45 Provare Ultima VI Online | `forme.md` D-F9 | sic. L8 | la (b) con `--network none` o una porta solo su 127.0.0.1, compilato dal sorgente, archivio non fidato |

## Dalla parte delle ricerche

Ogni decisione proposta delle ricerche, e dove è finita.

| Ricerca | Decisioni proposte → progetto |
|---|---|
| `motore.md` | D-M1 → D2 · D-M2 → D4 (e D1) · D-M3 → D5 · D-M4 → D6 · D-M6 → D8 · D-M7 → D21 |
| `stato.md` | D-S1 → D3 · D-S2 → D25 · D-S3 → D26 · D-S4 → D27 · D-S5 → D28 · D-S6 → D29 · D-S7 → D30 · D-S8 → D31 |
| `forme.md` | D-F1 → D1 · D-F2 → D9 · D-F3 → D10, D11 · D-F4 → D12 (e D3) · D-F5 → D21, D6 · D-F6 → D22 · D-F7 → D25 · D-F8 → D24 · D-F9 → D45 |
| `server.md` | S1 → D13 · S2 → D10 · S3 → D11 · S4 → D5 · S5 → D17 · S6 → D40 · S7 → D39 · S8 → D19 · S9 → D41 · S10 → D15 · S11 → D4 (e D1) |
| `riuso.md` | D-R1 → D13 · D-R2 → D14 · D-R3 → D42 · D-R4 → D24 · D-R5, D-R6, D-R7 → D18 · D-R8 → D16 · D-R9 → D43 · D-R10 → D11 · D-R11 → D44 |
| `fedelta.md` | DF1 → D3 (e D1) · DF2 → D4 (e D1) · DF3 → D32 · DF4 → D34 · DF5 → D20 · DF6 → D35 · DF7 → D36 · DF8 → D37 · DF9 → D24 · DF10 → D38 · DF11 → D23 |

Nessuna decisione proposta delle ricerche è rimasta fuori.

## Le regole nate dalla revisione

| Regola del §2.3 | Rilievi |
|---|---|
| 1 (la R1 secondo la D0) | fed. G1 |
| 3 (il codice resta privato; le prove in `f7/prove/`) | sic. M7 |
| 4 (le notizie come numeri, il dizionario privato, l'eccezione della staffetta) | fatt. M7; sic. M6; fed. G3 |
| 5 (nessuna pagina pubblica; l'eccezione della staffetta) | sic. M6; fed. G3 |
| 6 (lo spoiler e la posizione prima di partire) | sic. L3 |
| 7 (ingresso, validatore, lanciatore chiuso) | fatt. M9; sic. M5 |
| 8 (solo HTTPS) e 8 bis (i limiti) | sic. M1, M9 |
| 13 (il banco della Sala) | fatt. M5 |
| 14 (la Sala è www-data) | sic. G3 |
| 15 (nessun dato nella cartella servita) | sic. G2 |
| 16 (i contenitori chiusi) | sic. M2 |
| 17 (niente resta acceso senza motivo) | fatt. L5; sic. L7 |
| 18 (l'impronta della build) | fatt. M8 |

## Le prove

Le ricerche usavano le stesse sigle per prove diverse; il progetto le rinumera (§4.2). Nei file di prova si scrivono con la fase davanti (F7-P1…).

| Progetto | Ricerca o rilievo |
|---|---|
| P1 La copia GOG | `server.md` P-S1 |
| P2 Lo schermo nel browser | `server.md` P-S2; sic. M2, M3 |
| P3 La catena di un amico sul suo PC | `server.md` P-S3; fatt. G1, L6 (rifatta come catena intera) |
| P4 Quanti giochi regge Balthasar | `server.md` P-S4 |
| P5 Comporre un `SAVEGAME` | `stato.md` P-S1; fatt. M11 (il tetto degli oggetti, il caricamento all'indietro) |
| P6 Fondere due sessioni | `stato.md` P-S2; fatt. M11 |
| P7 Gli array 0x600 e 0x1af1 | `stato.md` P-S3 |
| P8 Un libro in `BOOK.DAT` | `stato.md` P-S4; `motore.md` D-M7 (b); `PROGETTO_F6.md` D45 |
| P10 Gli attori liberi | `motore.md`, §2.1 |
| P11 Un dialogo detto a due | `riuso.md` D-R9 |
| P12 La serata di prova | `forme.md`, §6; fed. G2, G3; fatt. M4 |
| P13 Il telecomando con il «chi» | — (nuova nella prima stesura); fatt. M3; sic. M4 |
| P14 Ultima VI Online | `forme.md` D-F9 (b); sic. L8 |
| P15 Le porte chiuse della Sala | sic. G2, M1 (nuova) |
| P16 Un salvataggio guasto | fatt. §7, punto 6; sic. M5 (nuova) |
| P17 Il fuoco fatuo nell'originale | fed. M4 (nuova) |

FINE
