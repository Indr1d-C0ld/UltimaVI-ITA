<?php
/**
 * API del sito: appunti (note sulla mappa, pagine del quaderno, annotazioni al diario),
 * disegni sulla mappa, posizione del giocatore in tempo reale, diario e traguardi, partite
 * (elenco con impronta, richieste "nuova", "unisci", "dividi" che applica il cronista),
 * statistiche della pagina «Annali del viandante» e della Mappa (statistiche, sessioni, serie,
 * calore, record, tracce: sola lettura delle tabelle di F5.2 della cronaca; dalla F5.6 anche conteggi,
 * battaglie, bestiario, karma_eventi, confronto ed esporta, dal cubo, dalle battaglie e dagli eventi
 * grezzi del registro, anche archiviati: contratto F5.6A e mappa/studio/METRICHE.md), impostazioni del
 * sito (il livello di spoiler, l'unica scrittura oltre agli appunti) e, dalla F5.3, l'Archivio:
 * schermate (sola lettura della tabella 'schermate' che scrive il cronista con archivio.py, e dei
 * file in privato/schermate/), annotazioni (appunti di tipo 'schermata'), condivisioni pubbliche
 * con un gettone revocabile (tabella condivisioni; la pagina pubblica e' condivisa.php) e la
 * galleria dei salvataggi (privato/salvataggi/indice.json, di salvataggi.py). Personaggi e
 * ritratti sostitutivi si inoltrano a inc/api_personaggi.php e inc/api_ritratti.php. Dalla F5.6B
 * (contratto F5.6B, punto 4) il registro delle conversazioni (conversazioni, conversazione, parole:
 * sola lettura delle tabelle conversazioni e parole_png del cronista), i resoconti delle sessioni
 * (resoconto) e, nello stato dal vivo, la scheda della compagnia e cio' che serve agli avvisi. Dalla F6.2 le reazioni
 * sentite di una partita (reazioni; nelle statistiche, la memoria 'reazioni'): il mondo si accorge di te.
 *
 * L'accesso e' gia' protetto dalla Basic Auth del .htaccess. Le richieste che
 * modificano dati devono portare l'intestazione X-Richiesta: u6mappa, che un
 * altro sito non puo' aggiungere senza un preflight CORS (difesa CSRF).
 */
declare(strict_types=1);

const DIR_PRIVATA = __DIR__ . '/privato';
const DB_APPUNTI = DIR_PRIVATA . '/appunti/appunti.sqlite';   // l'unica cartella in cui scrive Apache
const DB_CRONACA = DIR_PRIVATA . '/cronaca.sqlite';   // scritto dal cronista, qui solo letto
const STATO_VIVO = DIR_PRIVATA . '/vivo.json';
const COLORI = ['oro', 'rosso', 'verde', 'blu', 'viola', 'bianco'];
// 'schermata': l'annotazione di una schermata dell'Archivio (rif 'schermata:ID', una per schermata, come quella di un
// evento del diario)
const TIPI_APPUNTO = ['mappa', 'quaderno', 'diario', 'schermata'];
const TIPI_DISEGNO = ['mano', 'linea', 'freccia', 'rettangolo', 'cerchio', 'testo'];
// come il cronista (valuta_catalogo) chiude la riga di un traguardo gia' vero al primo stato di una partita
const GIA_COMPIUTO = '(già compiuto prima del diario).';
// le metriche delle tabelle di F5.2 (PROGETTO_F5.md 2.7, contratto F5.2 C): liste chiuse
const METRICHE_SERIE = ['karma', 'oro', 'livello', 'esperienza', 'alcol', 'compagnia'];
const METRICHE_CALORE = ['presenza', 'cadute', 'mare', 'cielo'];
// il livello di spoiler globale (D19): 0 Nessuno, 1 Prudente (di serie), 2 Tutto
const SPOILER_DI_SERIE = 1;
// come CITTA e DUNGEON del cronista (valori 'en' di luoghi.json): per ricontare luoghi, citta' e sotterranei
// della carriera dall'unione dei luoghi di tutte le partite
const CITTA = ['Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia',
    "Buc's Den", 'Cove', 'Paws', "Serpent's Hold"];
const SOTTERRANEI = ['Deceit', 'Despise', 'Destard', 'Wrong', 'Covetous', 'Shame', 'Hythloth'];
// i contatori della memoria ('stat') che nella carriera si sommano: quelli che il cronista somma unendo due partite
// (STAT_SOMMA) e quelli nuovi di F5.2 che contano cose accadute. I giorni in Britannia no: una partita nata da un'altra
// («nuova», «dividi») li ha gia' al primo stato, e si contano i giorni vissuti (giorni_vissuti()). Gli altri (massimi,
// distinte, derivate) prendono il massimo fra le partite; luoghi, citta', sotterranei, livelli e abitanti conosciuti
// si ricontano sull'unione, e cosi' le distinte che vengono da un elenco della memoria (STAT_DISTINTE)
const STAT_SOMMA_CARRIERA = ['passi', 'esperienza_guadagnata', 'secondi_di_gioco', 'sessioni', 'morti', 'resurrezioni',
    'riposi', 'portali_rossi', 'portali_lunari', 'compagni_caduti', 'caricamenti', 'miglia_mare', 'miglia_cielo',
    'minuti_sotto', 'minuti_notte', 'bordo_mondo', 'karma_perso', 'naufragi', 'quasi_morto', 'notti_reali',
    'secondi_totali', 'giro_mondo', 'uccisioni_stimate',
    // F5.5: i contatori cumulativi del motore (cronista.py, STAT_SOMMA)
    'passi_piedi', 'passi_cavallo', 'passi_nave', 'passi_scialuppa', 'passi_zattera', 'passi_mongolfiera', 'hic',
    'secondi_combattimento'];
// le partite giocate senza registro, nella carriera (senza_registro()): i contatori che valgono per il piu' alto, e
// quelli che solo un cronista recente conosce (una partita che non li ha non li ha misurati)
const MASSIMI_SENZA_REGISTRO = ['karma_calo_max'];
const SENZA_CONTATORE = ['hic'];
// le statistiche distinte che il cronista conta su un elenco della memoria (derivate_nuove()): statistica => [chiave
// della memoria, massimo]. Nella carriera si ricontano sull'unione degli elenchi: le stesse cose viste in due partite
// (i santuari accesi che una partita nata da «nuova» eredita, gli stessi compagni) valgono una volta. Una memoria di
// prima della F5.2, senza l'elenco, lascia il massimo delle partite
const STAT_DISTINTE = ['meditazioni' => ['meditati', 8], 'compagni_diversi' => ['compagni', null],
    'portali_rossi_distinti' => ['rossi', null], 'portali_blu_distinti' => ['lunari', null],
    'discese_con_shamino' => ['discese_shamino', null]];
// il gioco comincia il 4 luglio 161: i giorni in Britannia si contano da quel giorno (cronista.py GIORNO_INIZIO), in
// giorni dall'anno 0 con mesi di 28 giorni e anni di 12 mesi (telemetria.minuti_di_gioco)
const GIORNO_INIZIO = (161 * 12 + 6) * 28 + 3;
// le origini (impronta) delle partite nate da un'altra partita della cronaca: «da adesso e' una partita nuova» e
// «dividi da qui». Il loro primo stato ha i giorni che la partita di partenza ha gia' vissuto (e contato)
const ORIGINI_DERIVATE = ['richiesta', 'divisione'];
// le chiavi della memoria che la pagina Statistiche legge (contratto F5.2 C, piu' quelle che il cronista ha gia'), e
// quelle che servono alla carriera: gli elenchi delle distinte e i giorni del primo stato
// l'Archivio (F5.3): le schermate le scrive il cronista in privato/schermate/ (file e miniatura della tabella
// 'schermate' sono relativi a questa cartella), l'indice dei salvataggi salvataggi.py
const DIR_SCHERMATE = DIR_PRIVATA . '/schermate';
const INDICE_SALVATAGGI = DIR_PRIVATA . '/salvataggi/indice.json';
const DATI_PERSONAGGI = __DIR__ . '/dati/personaggi.json';
const DATI_LUOGHI = __DIR__ . '/dati/luoghi.json';
const SCHERMATE_PER_PAGINA = 60;
const LUNGO_DIDASCALIA = 200;
// le righe del diario «di quel minuto» di una schermata: da un minuto prima a un minuto dopo lo scatto
const INTORNO_SCHERMATA = 60;
const RIGHE_SCHERMATA = 20;
const MEMORIE_STATISTICHE = ['stat', 'avanzamento', 'uccisioni_stimate', 'profondita', 'incantesimi', 'luoghi',
    'conosciuti', 'oggetti', 'prec', 'meditati', 'compagni', 'rossi', 'lunari', 'discese_shamino', 'giorni_iniziali',
    // F6.2: le reazioni sentite (il mondo si accorge di te: gli id di dati/reazioni.json, memoria 'reazioni' del cronista)
    'reazioni'];

// l'Host ammesso (DNS rebinding) e le intestazioni di sicurezza, con qualunque server (inc/sicurezza.php)
require_once __DIR__ . '/inc/sicurezza.php';
u6_controlla_host();
u6_intestazioni(U6_CSP_API);
u6_controlla_rete();                  // dalla rete di casa si legge solo azione=leggio (mappa/rete.py): niente scritture
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

/** La risposta JSON, ed esce. Un testo non UTF-8 (un parametro, una riga della cronaca) diventa U+FFFD, non un corpo vuoto. */
function rispondi(int $codice, array $dati): never
{
    $json = json_encode($dati, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE);
    if ($json === false) {
        error_log('api.php: json_encode: ' . json_last_error_msg());
        $codice = 500;
        $json = '{"errore":"risposta non codificabile in JSON","riprova":false}';
    }
    http_response_code($codice);
    echo $json;
    exit;
}

// i moduli senza i quali nessuna azione funziona: meglio dirlo subito che morire a meta' (servi.sh li carica)
foreach (['pdo_sqlite' => 'php-sqlite3', 'mbstring' => 'php-mbstring'] as $modulo => $pacchetto) {
    if (!extension_loaded($modulo)) {
        rispondi(500, ['errore' => "manca il modulo PHP $modulo (pacchetto $pacchetto; mappa/servi.sh lo carica da sé)",
            'riprova' => false]);
    }
}

// i parametri sono tutti testi: un vettore (x[]=...) non e' mai valido, e cosi' nessuna conversione lo incontra
foreach ($_GET as $k => $v) {
    if (!is_string($v)) {
        rispondi(400, ['errore' => 'parametro ' . preg_replace('/[^A-Za-z0-9_]/', '', (string)$k) . ' non valido']);
    }
}

/**
 * Il codice di SQLite di un'eccezione (primario: 5 BUSY, 6 LOCKED, 26 NOTADB...), o null se non si riconosce. Le
 * eccezioni del costruttore di PDO non hanno errorInfo: il codice e' nel messaggio («SQLSTATE[HY000] [14] ...»).
 */
function codice_sqlite(Throwable $e): ?int
{
    $c = $e instanceof PDOException ? ($e->errorInfo[1] ?? null) : null;
    if (!is_int($c) && preg_match('/(?:General error: |SQLSTATE\[\w+\] \[)(\d+)/', $e->getMessage(), $m)) {
        $c = (int)$m[1];
    }
    return is_int($c) ? $c & 0xff : null;
}

/**
 * Il guasto passa da se'? Un database occupato o bloccato, un giornale da ripristinare (lo fa il cronista quando
 * riparte), un errore di I/O, una tabella non ancora creata: si'. Un file che non e' un database (26), rovinato (11)
 * o che non si apre (14, i permessi): no, e riprovare ogni 5 secondi non serve a niente.
 */
function guasto_passeggero(Throwable $e): bool
{
    return !in_array(codice_sqlite($e), [11, 14, 26], true);
}

/** Che cosa non va, per chi legge l'errore. */
function motivo_guasto(Throwable $e): string
{
    return match (codice_sqlite($e)) {
        26 => 'il file non è un database SQLite',
        11 => 'il database è rovinato',
        14 => 'il file non si apre (permessi della cartella o del file?)',
        default => 'errore di SQLite ' . (codice_sqlite($e) ?? '?'),
    };
}

/** La cronaca non si legge: 503 con 'riprova' solo se il guasto passa da se' (guasto_passeggero()). */
function guasto_cronaca(Throwable $e): never
{
    error_log('api.php: cronaca: ' . $e->getMessage());
    if (guasto_passeggero($e)) {
        rispondi(503, ['errore' => 'cronaca momentaneamente illeggibile', 'riprova' => true]);
    }
    rispondi(503, ['errore' => 'cronaca illeggibile: ' . motivo_guasto($e) . ' (privato/cronaca.sqlite)', 'riprova' => false]);
}

/**
 * Gli appunti non si aprono o non si scrivono: 503, come per la cronaca, con 'riprova' (un file bloccato oltre
 * l'attesa torna da se'). Se manca la cartella privato/appunti (la crea pubblica.sh) o il guasto non passa da se'
 * (guasto_passeggero()) riprovare non serve, e lo si dice.
 */
function appunti_guasti(string $errore = 'appunti momentaneamente illeggibili: riprovate fra poco', ?Throwable $e = null): never
{
    if (!is_dir(dirname(DB_APPUNTI))) {
        rispondi(503, ['errore' => 'manca la cartella degli appunti (privato/appunti, la crea pubblica.sh)', 'riprova' => false]);
    }
    if ($e !== null) {
        error_log('api.php: appunti: ' . $e->getMessage());
        if (!guasto_passeggero($e)) {
            rispondi(503, ['errore' => 'appunti illeggibili: ' . motivo_guasto($e) . ' (privato/appunti/appunti.sqlite)',
                'riprova' => false]);
        }
    }
    rispondi(503, ['errore' => $errore, 'riprova' => true]);
}

/**
 * Una lettura degli appunti: $leggi riceve la connessione e da' il risultato. Se appunti.sqlite non c'e' ancora (lo crea
 * il primo appunto, spunta o richiesta scritti; la cartella, pubblica.sh) non c'e' niente da leggere: $vuota, senza
 * creare niente. Se c'e' ma non si apre o non si legge: appunti_guasti(), non un errore fatale senza JSON.
 */
function leggi_appunti(callable $leggi, mixed $vuota): mixed
{
    if (!is_file(DB_APPUNTI)) {
        return $vuota;
    }
    try {
        return $leggi(db());
    } catch (PDOException $e) {
        appunti_guasti(e: $e);
    }
}

// cio' che nessun ramo intercetta (una scrittura degli appunti che non riesce): una risposta JSON invece di un errore
// fatale, e il motivo nel registro del server
set_exception_handler(function (Throwable $e): void {
    error_log('api.php: ' . $e::class . ': ' . $e->getMessage() . ' (' . $e->getFile() . ':' . $e->getLine() . ')');
    if ($e instanceof PDOException) {
        appunti_guasti('appunti momentaneamente non scrivibili: riprovate fra poco', $e);
    }
    rispondi(500, ['errore' => 'errore interno']);
});

// la versione dello schema degli appunti (PRAGMA user_version): db() crea e aggiorna le tabelle solo se il file e' piu'
// vecchio, non a ogni richiesta. Chi cambia lo schema qui sotto la alza di uno
const SCHEMA_APPUNTI = 1;

/** Gli appunti (creati se mancano, con lo schema aggiornato una volta sola): una connessione per richiesta. */
function db(): PDO
{
    static $pdo = null;
    if ($pdo !== null) {
        return $pdo;
    }
    $nuova = new PDO('sqlite:' . DB_APPUNTI, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
    $nuova->exec('PRAGMA busy_timeout = 3000');
    if ((int)$nuova->query('PRAGMA user_version')->fetchColumn() < SCHEMA_APPUNTI) {
        schema_appunti($nuova);
        $nuova->exec('PRAGMA user_version = ' . SCHEMA_APPUNTI);
    }
    return $pdo = $nuova;
}

/** Le tabelle degli appunti: tutte IF NOT EXISTS, e le colonne aggiunte dopo, cosi' vale per ogni file vecchio. */
function schema_appunti(PDO $pdo): void
{
    $pdo->exec('CREATE TABLE IF NOT EXISTS appunti (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo TEXT NOT NULL,
        livello INTEGER, x INTEGER, y INTEGER,
        titolo TEXT NOT NULL, testo TEXT NOT NULL DEFAULT \'\', colore TEXT NOT NULL DEFAULT \'oro\',
        tag TEXT NOT NULL DEFAULT \'[]\', rif TEXT,
        creata TEXT NOT NULL, modificata TEXT NOT NULL)');
    $pdo->exec('CREATE TABLE IF NOT EXISTS disegni (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        livello INTEGER NOT NULL, tipo TEXT NOT NULL,
        colore TEXT NOT NULL, spessore INTEGER NOT NULL, punti TEXT NOT NULL,
        testo TEXT NOT NULL DEFAULT \'\', titolo TEXT NOT NULL DEFAULT \'\', tag TEXT NOT NULL DEFAULT \'[]\',
        creata TEXT NOT NULL, modificata TEXT NOT NULL)');
    // passi e traguardi che il cronista non puo' riconoscere: li spunta il giocatore
    $pdo->exec('CREATE TABLE IF NOT EXISTS spunte (
        tipo TEXT NOT NULL, partita INTEGER NOT NULL, chiave TEXT NOT NULL, reale TEXT NOT NULL,
        PRIMARY KEY (tipo, partita, chiave))');
    // richieste sulle partite ("nuova", "unisci", "dividi"): il sito non scrive la cronaca, le applica
    // il cronista in ordine di id e ne registra l'esito nella sua tabella richieste_eseguite. Il cronista legge questo
    // file senza fidarsi (cronista.py, leggi_appunti()): rifiuta viste, trigger e tabelle virtuali o con colonne
    // calcolate, e vuole le colonne che usa (COLONNE_APPUNTI). Qui non vanno create viste ne' trigger
    $pdo->exec('CREATE TABLE IF NOT EXISTS richieste_partite (
        id INTEGER PRIMARY KEY AUTOINCREMENT, azione TEXT NOT NULL, partita INTEGER NOT NULL,
        altra INTEGER, evento INTEGER, creata TEXT NOT NULL)');
    // impostazioni del sito che valgono su ogni dispositivo (oggi il livello di spoiler, D19)
    $pdo->exec('CREATE TABLE IF NOT EXISTS impostazioni (chiave TEXT PRIMARY KEY, valore TEXT NOT NULL)');
    // F5.3 (D18a): le schermate condivise con un collegamento pubblico. Il gettone (32 byte casuali in base64url) e'
    // l'unica chiave della pagina pubblica condivisa.php; revocata non nulla = collegamento spento (resta per la storia)
    // confermata: chi l'ha creata ha dato la conferma esplicita (serve_conferma()); una schermata che la chiede, condivisa
    // senza (prima che il cronista la segnasse), condivisa.php non la mostra: il collegamento e' sospeso
    $pdo->exec('CREATE TABLE IF NOT EXISTS condivisioni (id INTEGER PRIMARY KEY AUTOINCREMENT, schermata INTEGER NOT NULL,
        gettone TEXT NOT NULL UNIQUE, didascalia TEXT NOT NULL DEFAULT \'\', con_didascalia INTEGER NOT NULL DEFAULT 0,
        creata TEXT NOT NULL, revocata TEXT, confermata INTEGER NOT NULL DEFAULT 0)');
    if (!in_array('confermata', array_column($pdo->query('PRAGMA table_info(condivisioni)')->fetchAll(PDO::FETCH_ASSOC), 'name'), true)) {
        $pdo->exec('ALTER TABLE condivisioni ADD COLUMN confermata INTEGER NOT NULL DEFAULT 0');
    }
    // F5.3 (D17a): i ritratti sostitutivi caricati dal sito (chiave 'png-NNN' o 'avatar-K', file in
    // privato/appunti/ritratti/<chiave>.png); li gestisce inc/api_ritratti.php, li applica ritratti.py
    $pdo->exec('CREATE TABLE IF NOT EXISTS ritratti (chiave TEXT PRIMARY KEY, caricato TEXT NOT NULL,
        attivo INTEGER NOT NULL DEFAULT 1)');
}

/** La cronaca in sola lettura (una connessione per richiesta), o null se non c'e' o e' vuota (il cronista la sta creando). */
function cronaca(): ?PDO
{
    static $pdo = null;
    if ($pdo !== null) {
        return $pdo;
    }
    clearstatcache(true, DB_CRONACA);
    if (!is_readable(DB_CRONACA) || filesize(DB_CRONACA) === 0) {
        return null;
    }
    $pdo = new PDO('sqlite:' . DB_CRONACA, null, null,
        [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY]);
    $pdo->exec('PRAGMA busy_timeout = 3000');
    return $pdo;
}

/** Nomi delle colonne di una tabella della cronaca, vuoto se la tabella non c'e' (cronista vecchio). */
function colonne(PDO $cr, string $tabella): array
{
    static $note = [];
    $k = spl_object_id($cr) . ':' . $tabella;
    return $note[$k] ??= array_column($cr->query("PRAGMA table_info($tabella)")->fetchAll(PDO::FETCH_ASSOC), 'name');
}

/** La cronaca conosce le partite unite (colonna unita_in)? Una cronaca vecchia no, e allora sono tutte vive. */
function con_unite(PDO $cr): bool
{
    return in_array('unita_in', colonne($cr, 'partite'), true);
}

/**
 * Onda 3: la condizione SQL che lascia fuori le righe del diario annullate da un caricamento (eventi.annullata del
 * cronista); vuota se la cronaca non ha ancora la colonna.
 */
function senza_annullate(PDO $cr): string
{
    return in_array('annullata', colonne($cr, 'eventi'), true) ? ' AND annullata = 0' : '';
}

/** Partita unita -> partita in cui e' stata unita (solo quelle unite). */
function unioni(PDO $cr): array
{
    static $note = [];
    return $note[spl_object_id($cr)] ??= con_unite($cr)
        ? $cr->query('SELECT id, unita_in FROM partite WHERE unita_in IS NOT NULL')->fetchAll(PDO::FETCH_KEY_PAIR) : [];
}

/**
 * [viva, tutte]: la partita viva in cui e' confluita $id (risalendo la catena unita_in; $id stessa se
 * e' viva, se non esiste o se la cronaca non conosce le unioni) e l'elenco di viva con tutte quelle
 * unite in lei, anche a catena. Con un ciclo (che il cronista non crea) si resta su $id: risalendo si
 * darebbero partite diverse a seconda del punto di partenza, e il diario rimbalzerebbe fra l'una e l'altra.
 */
function gruppo(?PDO $cr, int $id): array
{
    $verso = $cr ? unioni($cr) : [];
    $viva = $id;
    $viste = [$id => true];
    while (isset($verso[$viva])) {
        $viva = (int)$verso[$viva];
        if (isset($viste[$viva])) {
            $viva = $id;
            break;
        }
        $viste[$viva] = true;
    }
    $dentro = [];
    foreach ($verso as $da => $a) {
        $dentro[(int)$a][] = (int)$da;
    }
    $tutte = [$viva];
    $prese = [$viva => true];
    for ($i = 0; $i < count($tutte); $i++) {
        foreach ($dentro[$tutte[$i]] ?? [] as $u) {
            if (!isset($prese[$u])) {
                $prese[$u] = true;
                $tutte[] = $u;
            }
        }
    }
    return [$viva, $tutte];
}

/** Come gruppo(), leggendo la cronaca qui; se e' illeggibile risponde 503 (le pagine riprovano). */
function gruppo_letto(int $id): array
{
    try {
        return gruppo(cronaca(), $id);
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
}

/** Gli esiti registrati dal cronista per le richieste $ids: id => riga di richieste_eseguite. */
function eseguite(?PDO $cr, array $ids): array
{
    if (!$cr || !$ids || !colonne($cr, 'richieste_eseguite')) {
        return [];
    }
    $st = $cr->prepare('SELECT id, eseguita, esito, dettaglio, partita_nuova FROM richieste_eseguite WHERE id IN ('
        . implode(',', array_fill(0, count($ids), '?')) . ')');
    $st->execute(array_map('intval', array_values($ids)));
    $esiti = [];
    foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $e) {
        $esiti[(int)$e['id']] = $e;
    }
    return $esiti;
}

/** I segnaposti "?,?,?" di una lista IN (...) (mai vuota: chi chiama controlla prima). */
function segnaposti(array $valori): string
{
    return implode(',', array_fill(0, count($valori), '?'));
}

/**
 * Le colonne $voluti di una tabella della cronaca, pronte per una SELECT: quelle che la cronaca non ha (un cronista
 * piu' vecchio o piu' nuovo) diventano NULL. null se la tabella non c'e' o se le manca una delle colonne $necessarie,
 * quelle su cui si filtra: allora la pagina riceve una lista vuota, come per una cronaca di prima di F5.2.
 */
function campi(PDO $cr, string $tabella, array $voluti, array $necessarie = ['partita']): ?string
{
    $ci = colonne($cr, $tabella);
    if (!$ci || array_diff($necessarie, $ci)) {
        return null;
    }
    return implode(', ', array_map(fn(string $c): string => in_array($c, $ci, true) ? $c : "NULL AS $c", $voluti));
}

/**
 * La partita della richiesta: 'partita' (0 = la carriera, cioe' tutte le partite) o, se manca, quella giocata per
 * ultima, come fa la cronaca (0 se non ce n'e' nessuna).
 */
function partita_chiesta(?PDO $cr): int
{
    if (isset($_GET['partita'])) {
        return intero($_GET['partita'], 0, PHP_INT_MAX);
    }
    if (!$cr || !colonne($cr, 'partite')) {
        return 0;
    }
    return (int)($cr->query('SELECT id FROM partite' . (con_unite($cr) ? ' WHERE unita_in IS NULL' : '')
        . ' ORDER BY ultimo DESC, id DESC LIMIT 1')->fetchColumn() ?: 0);
}

/**
 * [viva, ids]: la partita (la viva in cui e' confluita, 0 per la carriera) e le partite di cui leggere le righe delle
 * tabelle nuove. Per una partita il suo gruppo, lei e quelle unite in lei (il cronista puo' averne lasciato le righe
 * sotto il loro numero); per la carriera tutte, vive e unite. Senza cronaca, nessuna.
 */
function ambito(?PDO $cr, int $partita): array
{
    if (!$cr || !colonne($cr, 'partite')) {
        return [$partita, []];
    }
    if ($partita === 0) {
        return [0, array_map('intval', $cr->query('SELECT id FROM partite ORDER BY id')->fetchAll(PDO::FETCH_COLUMN))];
    }
    return gruppo($cr, $partita);
}

/** La memoria del cronista: partita => chiave => valore (JSON decodificato), per le partite $ids e le chiavi $chiavi. */
function memorie(PDO $cr, array $ids, array $chiavi): array
{
    if (!$ids || !$chiavi || !colonne($cr, 'memoria')) {
        return [];
    }
    $st = $cr->prepare('SELECT partita, chiave, valore FROM memoria WHERE partita IN (' . segnaposti($ids)
        . ') AND chiave IN (' . segnaposti($chiavi) . ')');
    $st->execute([...$ids, ...$chiavi]);
    $m = [];
    foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
        $m[(int)$r['partita']][$r['chiave']] = json_decode((string)$r['valore'], true);
    }
    return $m;
}

/** Un numero della memoria o della cronaca: intero se e' intero, altrimenti decimale (null se non e' un numero). */
function numero(mixed $v): int|float|null
{
    if (is_bool($v) || !is_numeric($v)) {
        return null;
    }
    $f = (float)$v;
    return floor($f) === $f && abs($f) < PHP_INT_MAX ? (int)$f : $f;
}

/** {chiave: numero} dalla memoria (stat, uccisioni stimate, profondita'): cio' che non e' un numero si scarta. */
function mappa_numeri(mixed $v): array
{
    $r = [];
    foreach (is_array($v) ? $v : [] as $k => $n) {
        if (($n = numero($n)) !== null) {
            $r[(string)$k] = $n;
        }
    }
    return $r;
}

/** {id_traguardo: [n, soglia]} dalla memoria 'avanzamento' del cronista. */
function avanzamenti(mixed $v): array
{
    $r = [];
    foreach (is_array($v) ? $v : [] as $id => $ns) {
        if (is_array($ns) && count($ns) === 2 && ($n = numero($ns[0] ?? null)) !== null && ($s = numero($ns[1] ?? null)) !== null) {
            $r[(string)$id] = [$n, $s];
        }
    }
    return $r;
}

/** Una lista di interi (o di testi) dalla memoria, senza doppioni. */
function lista_interi(mixed $v): array
{
    return is_array($v) ? array_values(array_unique(array_filter($v, fn($x) => is_int($x)))) : [];
}

function lista_testi(mixed $v): array
{
    return is_array($v) ? array_values(array_unique(array_filter($v, 'is_string'))) : [];
}

/** Gli abitanti con un nome (dati/personaggi.json, come il cronista): i soli che contano fra i conosciuti. */
function abitanti(): array
{
    static $a = null;
    if ($a === null) {
        $a = [];
        $p = json_decode((string)@file_get_contents(__DIR__ . '/dati/personaggi.json'), true);
        foreach (is_array($p) ? $p : [] as $x) {
            if (is_array($x) && !empty($x['nome']) && isset($x['id'])) {
                $a[(int)$x['id']] = true;
            }
        }
    }
    return $a;
}

/** I giorni in Britannia a una data di gioco 'M-GG-AAAA HH:MM', come giorni_di() del cronista; null se illeggibile o anteriore all'inizio. */
function giorni_di(mixed $gioco): ?int
{
    if (!is_string($gioco) || !preg_match('/^(\d{1,4})-(\d{1,4})-(\d{1,6}) (\d{1,4}):(\d{1,4})$/', $gioco, $m)) {
        return null;
    }
    $minuti = ((((int)$m[3] * 12 + (int)$m[1] - 1) * 28 + (int)$m[2] - 1) * 24 + (int)$m[4]) * 60 + (int)$m[5];
    $giorno = intdiv(max(0, $minuti), 24 * 60);
    return $giorno >= GIORNO_INIZIO ? $giorno - GIORNO_INIZIO : null;
}

/**
 * I giorni in Britannia gia' passati al primo stato della partita: 'giorni_iniziali' della memoria (lo scrive il
 * cronista, come chiave a se' o fra le statistiche) o, per una memoria che non l'ha, la data di gioco dell'impronta (il
 * primo stato). Se ci sono tutti e due vale il minore: unendo due partite l'impronta prende la data di quella
 * cominciata prima. null se non si sa.
 */
function giorni_iniziali(array $memoria, ?array $impronta): ?int
{
    $noti = array_filter([numero($memoria['giorni_iniziali'] ?? $memoria['stat']['giorni_iniziali'] ?? null),
        giorni_di($impronta['gioco'] ?? null)], fn($g) => $g !== null && $g >= 0);
    return $noti ? (int)min($noti) : null;
}

/**
 * I giorni in Britannia che una partita porta alla carriera. 'giorni' conta dall'inizio del gioco, come il finale
 * (ending.lua); una partita nata da un'altra della cronaca (ORIGINI_DERIVATE) ha gia' al primo stato i giorni che la
 * partita di partenza ha vissuto e contato, e porta solo quelli vissuti dopo (tutti, se il primo stato non si sa: il
 * cronista scrive sempre la data di gioco nell'impronta di queste partite). Una partita cominciata altrove (vista la
 * prima volta con un salvataggio avanzato, o separata perche' e' un'altra storia) li tiene tutti: non li conta nessun
 * altra partita, e la carriera di una sola partita dice quanto dice lei.
 */
function giorni_vissuti(int|float $giorni, array $memoria, ?array $impronta): int|float
{
    if (!in_array($impronta['origine'] ?? null, ORIGINI_DERIVATE, true)) {
        return $giorni;
    }
    return max(0, $giorni - (giorni_iniziali($memoria, $impronta) ?? 0));
}

/** Gli elementi di un elenco della memoria (interi o testi), senza doppioni. */
function lista_valori(mixed $v): array
{
    return is_array($v) ? array_values(array_unique(array_filter($v, fn($x) => is_int($x) || is_string($x)), SORT_REGULAR)) : [];
}

/**
 * Le statistiche della carriera dalle memorie di tutte le partite ($memorie: partita => memoria, $impronte: partita =>
 * impronta): le somme si sommano (STAT_SOMMA_CARRIERA), i giorni in Britannia sono i giorni vissuti (giorni_vissuti()),
 * il resto prende il massimo; luoghi, citta', sotterranei e abitanti conosciuti si ricontano sull'unione, e cosi' i
 * livelli visti, le distinte che vengono da un elenco (STAT_DISTINTE) e le specie abbattute ($uccisioni, gia' sommate).
 */
function stat_carriera(array $memorie, array $impronte, array $luoghi, array $conosciuti, array $uccisioni): array
{
    $st = [];
    $elenchi = [];
    foreach ($memorie as $pid => $m) {
        $s = mappa_numeri($m['stat'] ?? null);
        foreach ($s as $k => $v) {
            if ($k === 'giorni') {
                $st[$k] = ($st[$k] ?? 0) + giorni_vissuti($v, $m, $impronte[$pid] ?? null);
            } else {
                $st[$k] = in_array($k, STAT_SOMMA_CARRIERA, true) ? ($st[$k] ?? 0) + $v : max($st[$k] ?? $v, $v);
            }
        }
        foreach (STAT_DISTINTE as [$chiave]) {
            if (is_array($m[$chiave] ?? null)) {
                $elenchi[$chiave] = [...($elenchi[$chiave] ?? []), ...lista_valori($m[$chiave])];
            }
        }
    }
    foreach (STAT_DISTINTE as $k => [$chiave, $massimo]) {
        if (isset($elenchi[$chiave])) {
            $n = count(array_unique($elenchi[$chiave], SORT_REGULAR));
            $st[$k] = $massimo === null ? $n : min($massimo, $n);
        }
    }
    if ($uccisioni) {
        $st['specie_abbattute'] = count(array_filter($uccisioni, fn($n) => $n > 0));
    }
    $st['luoghi_visitati'] = count($luoghi);
    $st['citta_visitate'] = count(array_intersect($luoghi, CITTA));
    $st['dungeon_visitati'] = count(array_intersect($luoghi, SOTTERRANEI));
    $st['png_conosciuti'] = count(array_filter($conosciuti, fn($n) => isset(abitanti()[$n])));
    $st['livelli_visti'] = count(array_filter(range(0, 5), fn($z) => !empty($st['livelli_' . $z])));
    return $st;
}

/** Le ultime $quanti righe di una serie (metrica, e chiave se data), in ordine di tempo: solo i valori. */
function tendenza(PDO $cr, array $ids, string $metrica, int $quanti = 40): array
{
    if (!$ids || !campi($cr, 'serie', ['valore'], ['partita', 'metrica', 'valore', 'reale'])) {
        return [];
    }
    $st = $cr->prepare('SELECT valore FROM (SELECT valore, reale, rowid AS r FROM serie WHERE partita IN (' . segnaposti($ids)
        . ') AND metrica = ? ORDER BY reale DESC, r DESC LIMIT ' . $quanti . ') ORDER BY reale, r');
    $st->execute([...$ids, $metrica]);
    return array_map('intval', $st->fetchAll(PDO::FETCH_COLUMN));
}

// i record in cui vince il valore piu' basso (tempi): tutti gli altri vince il piu' alto (contratto F5.2 C)
// (F5.6, METRICHE.md §7: il cerchio piu' alto e i PF piu' bassi senza morire)
const RECORD_MINIMI = ['discesa_rapida', 'corsa_rune', 'risalita', 'cerchio_alto', 'sul_filo'];

/** Una riga della tabella record per la pagina: numeri come numeri, dettaglio come oggetto. */
function voce_record(array $r): array
{
    $d = json_decode((string)($r['dettaglio'] ?? '{}'), true);
    return ['record' => (string)$r['record'], 'valore' => numero($r['valore']) ?? 0,
        'dettaglio' => is_array($d) && !array_is_list($d) ? $d : (object)[],
        'reale' => $r['reale'], 'gioco' => $r['gioco'],
        'x' => numero($r['x']), 'y' => numero($r['y']), 'z' => numero($r['z']),
        'partita' => (int)$r['partita'], 'sessione' => (int)$r['sessione']];
}

/** Il migliore per ogni record fra righe di piu' partite (un gruppo con partite unite), nell'ordine del primo. */
function migliori(array $righe): array
{
    $m = [];
    foreach ($righe as $r) {
        $k = $r['record'];
        $minimo = in_array($k, RECORD_MINIMI, true);
        if (!isset($m[$k]) || ($minimo ? $r['valore'] < $m[$k]['valore'] : $r['valore'] > $m[$k]['valore'])) {
            $m[$k] = $r;
        }
    }
    return array_values($m);
}

/** L'ultima sessione delle partite $ids: dalla tabella sessioni o, se manca, dai record di sessione (0 se nessuna). */
function ultima_sessione(PDO $cr, array $ids): int
{
    if (!$ids) {
        return 0;
    }
    if (campi($cr, 'sessioni', ['id'], ['id', 'partita'])) {
        $st = $cr->prepare('SELECT MAX(id) FROM sessioni WHERE partita IN (' . segnaposti($ids) . ')');
    } elseif (campi($cr, 'record', ['sessione'], ['ambito', 'partita', 'sessione'])) {
        $st = $cr->prepare("SELECT MAX(sessione) FROM record WHERE ambito = 'sessione' AND partita IN (" . segnaposti($ids) . ')');
    } else {
        return 0;
    }
    $st->execute($ids);
    return (int)($st->fetchColumn() ?: 0);
}

// ------------------------------------------------------------------ F5.6: il cubo, le battaglie, il confronto
// Le tabelle della F5.6 (contratto F5.6A) le scrive solo il cronista: 'conteggi' (il «cubo»: una metrica con due chiavi,
// per partita e per sessione, nelle due letture), 'battaglie' (ricostruite dagli eventi) e, dalla F5.5, 'telemetria'
// (gli eventi grezzi) e 'rami'. Qui si leggono; una cronaca che non le ha da' liste vuote e 'tabella' false.
// Le metriche e le loro chiavi sono in mappa/studio/METRICHE.md.
const LETTURE = ['storia', 'vissuto'];
const MAX_METRICHE = 80;          // metriche in una richiesta di conteggi
const MAX_CONFRONTO = 4;          // partite messe a confronto (3.6)
const MAX_CARRIERA = 200;         // partite nella tabella della carriera
const MAX_BATTAGLIE = 5000;
const MAX_EVENTI_KARMA = 600;     // segni del karma nel grafico

/** La lettura chiesta (D2a): 'storia' (di serie) o 'vissuto'. */
function lettura_chiesta(string $di_serie = 'storia'): string
{
    $l = $_GET['lettura'] ?? $di_serie;
    if (!in_array($l, LETTURE, true)) {
        rispondi(400, ['errore' => 'lettura non valida: storia o vissuto']);
    }
    return $l;
}

/** Le metriche chieste: 'metrica' (una) o 'metriche' (separate da virgole), nomi [a-z][a-z0-9_]*. */
function metriche_chieste(): array
{
    $grezze = isset($_GET['metriche']) ? explode(',', (string)$_GET['metriche'], MAX_METRICHE + 2) : [(string)($_GET['metrica'] ?? '')];
    $m = [];
    foreach ($grezze as $x) {
        $x = trim($x);
        if (!preg_match('/^[a-z][a-z0-9_]{0,31}$/', $x)) {
            rispondi(400, ['errore' => 'metrica non valida']);
        }
        $m[$x] = true;
    }
    if (count($m) > MAX_METRICHE) {
        rispondi(400, ['errore' => 'troppe metriche (al più ' . MAX_METRICHE . ')']);
    }
    return array_keys($m);
}

/** La sessione del periodo ('sessione', facoltativa): un id di sessione, o null. */
function sessione_chiesta(): ?int
{
    return isset($_GET['sessione']) && $_GET['sessione'] !== '' ? intero($_GET['sessione'], 1, PHP_INT_MAX) : null;
}

/** La tabella 'conteggi' c'e', con le colonne su cui si filtra? */
function con_cubo(PDO $cr): bool
{
    return (bool)campi($cr, 'conteggi', ['n'], ['partita', 'ambito', 'sessione', 'lettura', 'metrica', 'k1', 'k2', 'n']);
}

/**
 * Le righe del cubo per le partite $ids, sommate fra le partite (un gruppo di partite unite, o la carriera): metrica =>
 * [{k1, k2, n, somma, massimo, stima}], dalla piu' numerosa. Ambito 'partita' (i totali), o 'sessione' con $sessione
 * (una sessione); con $per_sessione le righe di ogni sessione, ognuna con la sua 'sessione' (il bilancio per sessione).
 */
function cubo(PDO $cr, array $ids, string $lettura, array $metriche, ?int $sessione = null, bool $per_sessione = false): array
{
    if (!$ids || !$metriche || !con_cubo($cr)) {
        return [];
    }
    $ci = colonne($cr, 'conteggi');
    $somma = in_array('somma', $ci, true) ? 'SUM(somma)' : '0';
    $massimo = in_array('massimo', $ci, true) ? 'MAX(massimo)' : 'NULL';
    $stima = in_array('stima', $ci, true) ? 'MAX(stima)' : '0';
    $ambito = $sessione !== null || $per_sessione ? 'sessione' : 'partita';
    $par = [...$ids, $lettura, ...$metriche, $ambito];
    $filtro = '';
    if ($sessione !== null) {
        $filtro = ' AND sessione = ?';
        $par[] = $sessione;
    }
    $gruppo = 'metrica, k1, k2' . ($per_sessione ? ', sessione' : '');
    $st = $cr->prepare("SELECT metrica, k1, k2, SUM(n), $somma, $massimo, $stima" . ($per_sessione ? ', sessione' : '')
        . ' FROM conteggi WHERE partita IN (' . segnaposti($ids) . ') AND lettura = ? AND metrica IN (' . segnaposti($metriche)
        . ") AND ambito = ?$filtro GROUP BY $gruppo ORDER BY metrica, SUM(n) DESC, k1, k2 LIMIT 100000");
    $st->execute($par);
    $r = [];
    foreach ($st->fetchAll(PDO::FETCH_NUM) as $x) {
        $riga = ['k1' => (string)$x[1], 'k2' => (string)$x[2], 'n' => (int)$x[3], 'somma' => numero($x[4]) ?? 0,
            'massimo' => numero($x[5]), 'stima' => (int)$x[6] ? 1 : 0];
        if ($per_sessione) {
            $riga['sessione'] = (int)$x[7];
        }
        $r[$x[0]][] = $riga;
    }
    return $r;
}

/** Una chiave 'chi' del cubo e' della compagnia (METRICHE.md §2): sole cifre, '0' la nave compresa. */
function della_compagnia(string $chi): bool
{
    return $chi !== '' && ctype_digit($chi);
}

/** Le metriche che la cronaca ha nel cubo per le partite $ids (in una lettura), con i loro totali: metrica => n. */
function metriche_presenti(PDO $cr, array $ids, string $lettura): array
{
    if (!$ids || !con_cubo($cr)) {
        return [];
    }
    $st = $cr->prepare("SELECT metrica, SUM(n) FROM conteggi WHERE partita IN (" . segnaposti($ids)
        . ") AND lettura = ? AND ambito = 'partita' GROUP BY metrica ORDER BY metrica");
    $st->execute([...$ids, $lettura]);
    return array_map('intval', $st->fetchAll(PDO::FETCH_KEY_PAIR));
}

/** Un oggetto JSON della cronaca ({"371": 3}) come mappa di numeri; vuota se non si legge. */
function mappa_json(mixed $v): array
{
    $d = is_string($v) ? json_decode($v, true) : null;
    return is_array($d) && !array_is_list($d) ? mappa_numeri($d) : [];
}

/** Le battaglie delle partite $ids: 'storia' senza quelle abbandonate (rami lasciati da un caricamento). */
function battaglie_di(PDO $cr, array $ids, string $lettura, ?int $sessione, int $limite): array
{
    $c = $ids ? campi($cr, 'battaglie', ['id', 'partita', 'sessione', 'ramo', 'abbandonata', 'reale_inizio', 'reale_fine', 'gm_inizio',
        'gm_fine', 'x', 'y', 'z', 'luogo', 'nemici', 'uccisi', 'danni_fatti', 'danni_subiti', 'cadute', 'esito', 'stima'],
        ['id', 'partita']) : null;
    if (!$c) {
        return [];
    }
    $ci = colonne($cr, 'battaglie');
    $par = $ids;
    $filtro = '';
    if ($lettura === 'storia' && in_array('abbandonata', $ci, true)) {
        $filtro .= ' AND abbandonata = 0';
    }
    if ($sessione !== null && in_array('sessione', $ci, true)) {
        $filtro .= ' AND sessione = ?';
        $par[] = $sessione;
    }
    $ordine = in_array('reale_inizio', $ci, true) ? 'reale_inizio DESC, id DESC' : 'id DESC';
    $st = $cr->prepare("SELECT $c FROM battaglie WHERE partita IN (" . segnaposti($ids) . ")$filtro ORDER BY $ordine LIMIT $limite");
    $st->execute($par);
    $r = [];
    foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $b) {
        foreach (['id', 'partita', 'abbandonata', 'danni_fatti', 'danni_subiti', 'cadute', 'stima'] as $k) {
            $b[$k] = (int)($b[$k] ?? 0);
        }
        foreach (['sessione', 'ramo', 'gm_inizio', 'gm_fine', 'x', 'y', 'z'] as $k) {
            $b[$k] = numero($b[$k]);
        }
        $b['nemici'] = (object)mappa_json($b['nemici']);
        $b['uccisi'] = (object)mappa_json($b['uccisi']);
        $b['gioco_inizio'] = gioco_da_minuti($b['gm_inizio']);
        $b['gioco_fine'] = gioco_da_minuti($b['gm_fine']);
        $r[] = $b;
    }
    return $r;
}

/** 'M-GG-AAAA HH:MM' da minuti di gioco (mesi di 28 giorni, come telemetria.gioco_da_minuti()); null senza. */
function gioco_da_minuti(mixed $m): ?string
{
    if (!is_int($m) && !(is_float($m) && floor($m) === $m)) {
        return null;
    }
    $m = (int)$m;
    if ($m < 0) {
        return null;
    }
    $minuto = $m % 60;
    $ore = intdiv($m, 60);
    $ora = $ore % 24;
    $giorni = intdiv($ore, 24);
    $giorno = $giorni % 28 + 1;
    $mesi = intdiv($giorni, 28);
    return sprintf('%d-%02d-%04d %02d:%02d', $mesi % 12 + 1, $giorno, intdiv($mesi, 12), $ora, $minuto);
}

/** La tabella 'telemetria' (gli eventi grezzi della F5.5) c'e'? */
function con_telemetria(PDO $cr): bool
{
    return (bool)campi($cr, 'telemetria', ['id'], ['partita', 'tipo', 'dati', 'reale']);
}

/**
 * Gli eventi grezzi del registro delle partite $ids, dei tipi $tipi, uno per volta a $fai(array $e): dalla tabella
 * 'telemetria' e, per le partite finite il cui grezzo il cronista ha archiviato (D4a, registro.py: archivi_telemetria e
 * privato/archivio/partita-N.jsonl.gz), dai loro file. $e: partita, sessione, s, n, ramo, reale, gm, x, y, z, tipo,
 * dati (array), stima, abbandonato. Per un evento archiviato la partita e' quella della riga di archivi_telemetria e il
 * segno di abbandono quello che dicono oggi le righe di 'rami' (come fa il cronista), o quello del file se il ramo non
 * c'e'. Con la storia, senza gli abbandonati. L'ordine non e' garantito (la tabella per istante, poi gli archivi):
 * chi lo vuole raccoglie e ordina. Restituisce quanti eventi ha passato; si ferma a $limite.
 */
function scorri_grezzi(PDO $cr, array $ids, array $tipi, string $lettura, callable $fai, int $limite = 200000): int
{
    if (!$ids || !$tipi) {
        return 0;
    }
    $n = 0;
    $storia = $lettura === 'storia';
    if (con_telemetria($cr)) {
        $ci = colonne($cr, 'telemetria');
        $c = fn(string $k, string $d = 'NULL'): string => in_array($k, $ci, true) ? $k : "$d AS $k";
        $filtro = $storia && in_array('abbandonato', $ci, true) ? ' AND abbandonato = 0' : '';
        $st = $cr->prepare('SELECT partita, ' . $c('sessione') . ', ' . $c('s', "''") . ', ' . $c('n') . ', ' . $c('ramo') . ', reale, '
            . $c('gm') . ', ' . $c('x') . ', ' . $c('y') . ', ' . $c('z') . ', tipo, dati, ' . $c('stima', '0') . ', ' . $c('abbandonato', '0')
            . ' FROM telemetria WHERE partita IN (' . segnaposti($ids) . ') AND tipo IN (' . segnaposti($tipi) . ")$filtro ORDER BY reale, id");
        $st->execute([...$ids, ...$tipi]);
        while (($r = $st->fetch(PDO::FETCH_ASSOC)) !== false) {
            $d = json_decode((string)$r['dati'], true);
            $r['dati'] = is_array($d) ? $d : [];
            $fai($r);
            if (++$n >= $limite) {
                return $n;
            }
        }
    }
    if (!campi($cr, 'archivi_telemetria', ['file'], ['partita', 'file'])) {
        return $n;
    }
    $st = $cr->prepare('SELECT partita, file FROM archivi_telemetria WHERE partita IN (' . segnaposti($ids) . ') ORDER BY id');
    $st->execute($ids);
    $archivi = $st->fetchAll(PDO::FETCH_NUM);
    if (!$archivi) {
        return $n;
    }
    // le righe di rami delle partite, per il segno di abbandono di oggi (registro.abbandonato()): (s, r) -> le righe
    // [n_primo, abbandonato, taglio_n, taglio_gm], dalla piu' recente (un ramo puo' avere piu' righe: la sua e' l'ultima
    // cominciata non dopo l'evento)
    $rami = [];
    if (campi($cr, 'rami', ['s'], ['partita', 's', 'r', 'abbandonato'])) {
        $cr_rami = colonne($cr, 'rami');
        $col = fn(string $k): string => in_array($k, $cr_rami, true) ? $k : 'NULL';
        $q = $cr->prepare('SELECT s, r, ' . $col('n_primo') . ', abbandonato, ' . $col('taglio_n') . ', ' . $col('taglio_gm')
            . ' FROM rami WHERE partita IN (' . segnaposti($ids) . ') ORDER BY ' . $col('n_primo') . ' DESC');
        $q->execute($ids);
        foreach ($q->fetchAll(PDO::FETCH_NUM) as [$s, $r, $primo, $ab, $taglio_n, $taglio_gm]) {
            $rami[$s . '#' . $r][] = [numero($primo), (int)$ab, numero($taglio_n), numero($taglio_gm)];
        }
    }
    $aghi = array_map(fn(string $t): string => '"tipo":"' . $t . '"', $tipi);
    foreach ($archivi as [$pid, $file]) {
        $percorso = DIR_PRIVATA . '/archivio/' . $file;
        if (!preg_match('/^partita-\d{1,12}\.jsonl\.gz$/', (string)$file) || !is_file($percorso) || !is_readable($percorso)) {
            continue;
        }
        $g = @gzopen($percorso, 'rb');
        if (!$g) {
            continue;
        }
        while (($riga = gzgets($g, 1 << 20)) !== false) {
            $buona = false;
            foreach ($aghi as $a) {
                if (str_contains($riga, $a)) {
                    $buona = true;
                    break;
                }
            }
            if (!$buona) {
                continue;
            }
            $e = json_decode($riga, true);
            if (!is_array($e) || !in_array($e['tipo'] ?? null, $tipi, true)) {
                continue;
            }
            $e['partita'] = (int)$pid;
            $e['dati'] = is_array($e['dati'] ?? null) ? $e['dati'] : [];
            $ramo = null;
            foreach ($rami[($e['s'] ?? '') . '#' . ($e['ramo'] ?? '')] ?? [] as $x) {
                if ($x[0] === null || $x[0] <= ($e['n'] ?? 0)) {
                    $ramo = $x;
                    break;
                }
            }
            if ($ramo !== null) {
                [, $ab, $taglio_n, $taglio_gm] = $ramo;
                $e['abbandonato'] = $ab === 1 ? 1 : ($ab === 2 ? (int)(($taglio_n !== null && ($e['n'] ?? 0) >= $taglio_n)
                    || ($taglio_gm !== null && isset($e['gm']) && $e['gm'] > $taglio_gm)) : 0);
            }
            if ($storia && (int)($e['abbandonato'] ?? 0)) {
                continue;
            }
            $fai($e);
            if (++$n >= $limite) {
                break;
            }
        }
        gzclose($g);
        if ($n >= $limite) {
            break;
        }
    }
    return $n;
}

/** Le uccisioni stimate dall'esperienza (tabella stime_uccisioni del cronista, METRICHE.md §5), una per volta a $fai. */
function scorri_stime(PDO $cr, array $ids, string $lettura, callable $fai): void
{
    if (!$ids || !campi($cr, 'stime_uccisioni', ['id'], ['partita', 'reale', 'specie'])) {
        return;
    }
    $ci = colonne($cr, 'stime_uccisioni');
    $filtro = $lettura === 'storia' && in_array('abbandonato', $ci, true) ? ' AND abbandonato = 0' : '';
    $st = $cr->prepare('SELECT * FROM stime_uccisioni WHERE partita IN (' . segnaposti($ids) . ")$filtro ORDER BY reale, id");
    $st->execute($ids);
    while (($r = $st->fetch(PDO::FETCH_ASSOC)) !== false) {
        $fai($r);
    }
}

/** Gli aiuti di una partita (D6a, impronta del cronista): {si, dal} con dal il primo istante visto (o null). */
function aiuti_di(PDO $cr, int $partita): array
{
    $vuoti = ['si' => false, 'dal' => null];
    if (!$partita || !in_array('impronta', colonne($cr, 'partite'), true)) {
        return $vuoti;
    }
    $st = $cr->prepare('SELECT impronta FROM partite WHERE id = ?');
    $st->execute([$partita]);
    $imp = json_decode((string)($st->fetchColumn() ?: ''), true);
    if (!is_array($imp) || empty($imp['aiuti'])) {
        return $vuoti;
    }
    $istanti = array_filter(is_array($imp['aiuti_reale'] ?? null) ? $imp['aiuti_reale'] : [], 'is_string');
    sort($istanti);
    return ['si' => true, 'dal' => $istanti[0] ?? null];
}

/**
 * Il registro degli eventi (F5.6) di una partita ($ids: lei e le partite unite in lei), cioe' da quando valgono i
 * conteggi del cubo. La regola e' per partita, con il momento da cui vale:
 * - 'assente': nessuna riga nel cubo, fra gli eventi grezzi (anche archiviati) o fra le uccisioni stimate: la partita
 *   e' stata giocata tutta prima del cronista della F5.6 (o con il registro spento: la memoria 'registro' da sola non
 *   basta, non ha misurato nulla). Valgono i contatori del cronista e le stime della F5.2 (memoria 'stat',
 *   'uccisioni_stimate'), come prima;
 * - 'parziale': il registro l'ha seguita da un certo momento ('dal'), o con tratti senza (il registro
 *   spento: la memoria 'registro', come aggregati.registro_parziale());
 * - 'completo': l'ha seguita da sempre.
 * 'dal' e' il primo istante noto del registro: l'inizio della prima sessione che ha righe nel cubo, eventi grezzi o
 * uccisioni stimate, o il primo evento delle sessioni del motore che la memoria ricorda. 'sessioni': id della sessione
 * => 1 se il registro c'era (le sessioni non finite prima di 'dal'), 0 se no: i suoi conteggi non sono misurati (una
 * sessione col registro e senza eventi ha davvero zero). 'motore': le sessioni del motore della memoria.
 */
function registro_di(PDO $cr, array $ids): array
{
    $r = ['stato' => 'assente', 'parziale' => null, 'dal' => null, 'motore' => 0, 'sessioni' => []];
    if (!$ids) {
        return $r;
    }
    $in = segnaposti($ids);
    $sessioni = [];
    if (campi($cr, 'sessioni', ['id'], ['id', 'partita', 'inizio'])) {
        $st = $cr->prepare('SELECT id, inizio, ' . (in_array('fine', colonne($cr, 'sessioni'), true) ? 'fine' : 'NULL')
            . " FROM sessioni WHERE partita IN ($in) ORDER BY inizio, id");
        $st->execute($ids);
        $sessioni = $st->fetchAll(PDO::FETCH_NUM);
    }
    // le sessioni (della cronaca) con tracce del registro, e se la partita ne ha
    $con = [];
    $tracce = false;
    $cerca = function (string $sql) use ($cr, $ids, &$con, &$tracce): void {
        $st = $cr->prepare($sql);
        $st->execute($ids);
        foreach ($st->fetchAll(PDO::FETCH_COLUMN) as $s) {
            $tracce = true;
            if ($s !== null && (int)$s > 0) {
                $con[(int)$s] = true;
            }
        }
    };
    // il cubo ha le righe di ogni sessione che ha avuto eventi (anche solo nel vissuto: la metrica 'eventi'), e l'indice
    // (partita, ambito, sessione...) le da' senza scorrere la tabella; gli eventi grezzi e gli archivi dicono solo se ce
    // ne sono (un evento non ancora sommato e' gia' registro)
    if (con_cubo($cr)) {
        $cerca("SELECT NULL FROM conteggi WHERE partita IN ($in) LIMIT 1");
        $cerca("SELECT DISTINCT sessione FROM conteggi WHERE partita IN ($in) AND ambito = 'sessione'");
    }
    if (con_telemetria($cr)) {
        $cerca("SELECT NULL FROM telemetria WHERE partita IN ($in) LIMIT 1");
    }
    if (campi($cr, 'stime_uccisioni', ['sessione'], ['partita', 'sessione'])) {
        $cerca("SELECT DISTINCT sessione FROM stime_uccisioni WHERE partita IN ($in)");
    }
    if (campi($cr, 'archivi_telemetria', ['file'], ['partita', 'file'])) {
        $cerca("SELECT NULL FROM archivi_telemetria WHERE partita IN ($in) LIMIT 1");
    }
    if (!$tracce) {
        foreach ($sessioni as [$sid]) {
            $r['sessioni'][(int)$sid] = 0;
        }
        return $r;
    }
    $reg = null;
    foreach (memorie($cr, $ids, ['registro']) as $m) {
        if (is_array($m['registro'] ?? null)) {
            $reg = $m['registro'];
            break;
        }
    }
    // il primo istante del registro
    $istanti = [];
    foreach ($sessioni as [$sid, $inizio]) {
        if (isset($con[(int)$sid]) && is_string($inizio)) {
            $istanti[] = $inizio;
        }
    }
    $motore = $reg !== null ? array_values(array_filter(is_array($reg['sessioni'] ?? null) ? $reg['sessioni'] : [], 'is_string')) : [];
    $r['motore'] = count($motore);
    $parziale = $reg !== null && !empty($reg['senza']);
    if ($motore && colonne($cr, 'registri')) {
        $noti = [];
        foreach (array_chunk($motore, 400) as $pezzo) {
            $st = $cr->prepare('SELECT s, primo FROM registri WHERE s IN (' . segnaposti($pezzo) . ')');
            $st->execute($pezzo);
            foreach ($st->fetchAll(PDO::FETCH_NUM) as [$s, $primo]) {
                $noti[$s] = true;
                if (is_string($primo) && $primo !== '') {
                    $istanti[] = $primo;
                }
            }
        }
        $parziale = $parziale || (bool)array_diff($motore, array_keys($noti));
    }
    $dal = $istanti ? min($istanti) : null;
    foreach ($sessioni as [$sid, $inizio, $fine]) {
        // una sessione aperta (fine NULL) arriva fino a adesso; senza un istante del registro, la regola della memoria
        $si = $dal !== null ? (string)($fine ?? '9999') >= $dal : !$parziale;
        $r['sessioni'][(int)$sid] = $si ? 1 : 0;
        if (!$si) {
            $parziale = true;
        }
    }
    if ($dal === null && !$parziale && $sessioni) {
        $dal = (string)$sessioni[0][1];
    }
    $r['stato'] = $parziale ? 'parziale' : 'completo';
    $r['parziale'] = $parziale;
    $r['dal'] = $dal;
    return $r;
}

/**
 * I contatori della F5.2 delle partite $pids giocate senza registro (registro_di() 'assente'), per la carriera: le
 * somme della memoria 'stat' (STAT_SOMMA_CARRIERA) e le uccisioni stimate dall'esperienza, che la pagina aggiunge ai
 * conteggi del cubo delle altre partite (le partite senza registro nel cubo non hanno righe). In piu' 'massimi', i
 * contatori che nella carriera valgono per il piu' alto (il calo del karma piu' forte), e 'mancanti', per i contatori
 * che solo un cronista recente conosce (SENZA_CONTATORE), le partite che non li hanno: per loro non sono misurati.
 */
function senza_registro(PDO $cr, array $pids): array
{
    $stat = [];
    $massimi = [];
    $mancanti = [];
    $uccisioni = [];
    $mem = memorie($cr, $pids, ['stat', 'uccisioni_stimate']);
    foreach ($pids as $pid) {
        $s = mappa_numeri($mem[$pid]['stat'] ?? null);
        foreach (SENZA_CONTATORE as $k) {
            if (!array_key_exists($k, $s)) {
                $mancanti[$k][] = (int)$pid;
            }
        }
    }
    foreach ($mem as $m) {
        foreach (mappa_numeri($m['stat'] ?? null) as $k => $v) {
            if (in_array($k, STAT_SOMMA_CARRIERA, true)) {
                $stat[$k] = ($stat[$k] ?? 0) + $v;
            } elseif (in_array($k, MASSIMI_SENZA_REGISTRO, true)) {
                $massimi[$k] = max($massimi[$k] ?? $v, $v);
            }
        }
        foreach (mappa_numeri($m['uccisioni_stimate'] ?? null) as $k => $n) {
            $uccisioni[$k] = ($uccisioni[$k] ?? 0) + $n;
        }
    }
    return ['partite' => array_values($pids), 'stat' => (object)$stat, 'massimi' => (object)$massimi,
        'mancanti' => (object)$mancanti, 'uccisioni_stimate' => (object)$uccisioni];
}

/**
 * I secondi di gioco attivo di una partita fino all'istante $t (ISO), dalle sue sessioni [[inizio, fine, secondi]]:
 * le sessioni finite prima contano per intero, quella a cavallo in proporzione al tempo che ha coperto fino a $t.
 */
function secondi_fino(array $sessioni, string $t): ?int
{
    $fine_t = strtotime($t);
    if ($fine_t === false || !$sessioni) {
        return null;
    }
    $s = 0.0;
    foreach ($sessioni as [$inizio, $fine, $secondi]) {
        $a = strtotime((string)$inizio);
        if ($a === false || $a > $fine_t) {
            continue;
        }
        $b = $fine ? strtotime((string)$fine) : false;
        if ($b === false || $b <= $a) {
            $b = $a + max(1, (int)$secondi);
        }
        $s += $b <= $fine_t ? (int)$secondi : (int)$secondi * ($fine_t - $a) / ($b - $a);
    }
    return (int)round($s);
}

/** Le righe di una serie per le partite $ids (metrica e chiave): [[reale, gioco, valore]], al piu' $quanti, in ordine. */
function serie_di(PDO $cr, array $ids, string $metrica, ?string $chiave, int $quanti = 5000): array
{
    if (!$ids || !campi($cr, 'serie', ['valore'], ['partita', 'metrica', 'valore', 'reale'])) {
        return [];
    }
    $par = [...$ids, $metrica];
    $filtro = '';
    if ($chiave !== null && in_array('chiave', colonne($cr, 'serie'), true)) {
        $filtro = ' AND chiave = ?';
        $par[] = $chiave;
    }
    $gioco = in_array('gioco', colonne($cr, 'serie'), true) ? 'gioco' : 'NULL';
    $st = $cr->prepare("SELECT reale, g, valore FROM (SELECT reale, $gioco AS g, valore, rowid AS r FROM serie WHERE partita IN ("
        . segnaposti($ids) . ") AND metrica = ?$filtro ORDER BY reale DESC, r DESC LIMIT $quanti) ORDER BY reale, r");
    $st->execute($par);
    return array_map(fn(array $x): array => [$x[0], $x[1], (int)$x[2]], $st->fetchAll(PDO::FETCH_NUM));
}

// ------------------------------------------------------------------ F5.6: i nomi delle chiavi del cubo (esportazione)
// Il tipo di k1 e k2 di ogni metrica (METRICHE.md §3), per scrivere accanto alla chiave il suo nome italiano nel CSV:
// obj (nomi_oggetti.json), attore (personaggi.json; 1 l'Avatar), chi (l'autore, §2), origine e mezzo (§2), inc (il libro
// degli incantesimi), colore (le pozioni), luogo (luoghi.json), testo (libri.json), sigla (una parola fissa del
// registro), numero (resta com'e')
const CHIAVI_METRICHE = [
    'uccisioni' => ['obj', 'chi'], 'pacifici' => ['obj', 'chi'], 'png_uccisi' => ['attore', 'chi'], 'morti_altre' => ['obj', 'chi'], 'navi_perdute' => ['origine', ''],
    'morti' => ['sigla', 'chi'], 'cadute' => ['attore', 'chi'], 'resurrezioni' => ['sigla', 'attore'], 'colpi' => ['sigla', 'chi'],
    'colpi_arma' => ['obj', 'sigla'], 'colpi_255' => ['obj', 'chi'], 'colpi_oggetti' => ['obj', 'chi'], 'danni_fatti' => ['mezzo', 'chi'],
    'danni_subiti' => ['origine', 'attore'], 'modo_combattimento' => ['sigla', ''], 'incantesimi' => ['inc', 'chi'],
    'esiti_incantesimi' => ['sigla', 'inc'], 'lanci_negati' => ['sigla', 'inc'], 'reagenti' => ['obj', 'chi'],
    'reagenti_prestati' => ['obj', 'chi'], 'pm' => ['inc', 'chi'], 'oro_speso' => ['attore', 'attore'], 'oro_ricevuto' => ['attore', 'attore'],
    'acquisti' => ['attore', 'obj'], 'vendite' => ['attore', 'obj'], 'oggetti_ricevuti' => ['attore', 'obj'], 'oggetti_dati' => ['attore', 'obj'],
    'dialoghi' => ['attore', ''], 'domande' => ['attore', ''], 'parole' => ['attore', 'numero'], 'letture' => ['obj', 'testo'],
    'locande' => ['attore', ''], 'pasti' => ['obj', 'attore'], 'bevute' => ['obj', 'attore'], 'pozioni' => ['colore', 'attore'],
    'veleni' => ['sigla', 'attore'], 'cure' => ['sigla', 'attore'], 'riposi' => ['sigla', 'sigla'], 'furti' => ['sigla', 'obj'],
    'arresti' => ['sigla', 'attore'], 'guardie' => ['sigla', ''], 'porte' => ['sigla', 'obj'], 'chiavi' => ['sigla', 'obj'],
    'forzieri' => ['sigla', 'obj'], 'trappole' => ['sigla', 'obj'], 'leve' => ['sigla', 'obj'], 'veicoli' => ['obj', 'sigla'],
    'cavalli' => ['sigla', 'attore'], 'portali' => ['sigla', 'numero'], 'sfere' => ['numero', ''], 'comparse' => ['obj', 'luogo'],
    'usi' => ['sigla', 'numero'], 'karma' => ['sigla', 'attore'], 'salvataggi' => ['sigla', 'numero'], 'caricamenti' => ['sigla', 'numero'],
    'trucchi' => ['sigla', 'sigla'], 'eventi' => ['sigla', ''],
];
const COLORI_POZIONI = ['blu', 'rossa', 'gialla', 'verde', 'arancione', 'viola', 'bianca', 'nera'];
// le sigle del registro che non si leggono da sole (le altre: la sigla con gli spazi)
const SIGLE = ['colpito' => 'a segno', 'sfiorato' => 'sfiorato', 'mancato' => 'mancato', 'ok' => 'riuscito', 'negato' => 'negato',
    'nessun_effetto' => 'nessun effetto', 'fuori_portata' => 'fuori portata', 'nessun_libro' => 'senza libro',
    'libro_vuoto' => 'libro vuoto', 'non_nel_libro' => 'non nel libro', 'pm' => 'punti magia', 'citta' => 'città',
    'chiusa_a_chiave' => 'chiusa a chiave', 'chiuso_a_chiave' => 'chiuso a chiave', 'lord_british' => 'Lord British',
    'morte_avatar' => 'con l\'Avatar', 'guaritore' => 'guaritore', 'menu_iolo' => 'menu di Iolo', 'iolo_oggetti' => 'Iolo: oggetti',
    'iolo_flag' => 'Iolo: storia', 'iolo_attributi' => 'Iolo: attributi', 'iolo_karma' => 'Iolo: karma', 'modo_trucchi' => 'modo trucchi',
    'lancio_illimitato' => 'lancio illimitato', 'dio' => 'invulnerabilità', 'manuale' => 'a mano', 'auto' => 'automatico',
    'nuova' => 'partita nuova', 'primo' => 'prima lettura', 'ritorno' => 'tempo indietro', 'colto' => 'colto', 'riuscito' => 'riuscito',
    'resa' => 'resa', 'resistenza' => 'resistenza', 'blu' => 'lunare', 'rosso' => 'rosso'];

/** Il nome italiano di una chiave del cubo, secondo il suo tipo (CHIAVI_METRICHE); '' se non c'e' o non serve. */
function nome_chiave(string $tipo, string $k, ?string $avatar): string
{
    static $oggetti = null, $incantesimi = null, $luoghi = null, $libri = null;
    if ($k === '' || $tipo === '' || $tipo === 'numero') {
        return '';
    }
    if ($oggetti === null) {
        $oggetti = array_map(fn($v) => is_array($v) ? (string)($v[0] ?? '') : (string)$v, dati_json(__DIR__ . '/dati/nomi_oggetti.json'));
        $incantesimi = [];
        $per_cerchio = [];
        foreach (dati_json(__DIR__ . '/dati/incantesimi.json')['incantesimi'] ?? [] as $x) {
            if (isset($x['cerchio'], $x['nome_en'])) {
                $per_cerchio[(int)$x['cerchio']][] = $x;
            }
        }
        // il numero dell'incantesimo: (cerchio - 1) * 16 + il posto nel libro, che nel gioco e' l'ordine alfabetico inglese
        foreach ($per_cerchio as $c => $lista) {
            usort($lista, fn($a, $b) => strcmp($a['nome_en'], $b['nome_en']));
            foreach ($lista as $i => $x) {
                $incantesimi[($c - 1) * 16 + $i] = (string)($x['nome'] ?? $x['nome_en']);
            }
        }
        $luoghi = nomi_luoghi();
        $libri = dati_json(__DIR__ . '/dati/libri.json');
    }
    $obj = fn(string $n): string => $oggetti[$n] ?? "oggetto $n";
    switch ($tipo) {
        case 'obj':
            return ctype_digit($k) ? $obj($k) : $k;
        case 'attore':
            return ctype_digit($k) ? ((int)$k === 0 ? 'la nave' : nome_attore((int)$k, $avatar)) : $k;
        case 'inc':
            return ctype_digit($k) ? ($incantesimi[(int)$k] ?? "incantesimo $k") : $k;
        case 'colore':
            return ctype_digit($k) ? 'pozione ' . (COLORI_POZIONI[(int)$k] ?? $k) : $k;
        case 'luogo':
            return $luoghi[$k] ?? $k;
        case 'testo':
            return ctype_digit($k) && is_string($libri[$k] ?? null) ? $libri[$k] : '';
        case 'chi':
            if (ctype_digit($k)) {
                return (int)$k === 0 ? 'la nave' : nome_attore((int)$k, $avatar);
            }
            if (preg_match('/^specie:(\d+)$/', $k, $m)) {
                return $obj($m[1]);
            }
            return preg_match('/^attore:(\d+)$/', $k, $m) ? nome_attore((int)$m[1], $avatar) : $k;
        case 'mezzo':
        case 'origine':
            if (preg_match('/^arma:(\d+)$/', $k, $m)) {
                return $obj($m[1]);
            }
            if (preg_match('/^inc:(\d+)$/', $k, $m)) {
                return nome_chiave('inc', $m[1], $avatar);
            }
            if (preg_match('/^causa:(.*)$/', $k, $m)) {
                return $m[1] === '' ? 'senza causa' : (SIGLE[$m[1]] ?? str_replace('_', ' ', $m[1]));
            }
            return nome_chiave('chi', $k, $avatar);
        default:
            return SIGLE[$k] ?? str_replace('_', ' ', $k);
    }
}

/**
 * Un valore per il CSV all'italiana: i decimali con la virgola. Un testo che un foglio di calcolo leggerebbe come
 * formula (comincia con = + - @, tabulazione o a capo: il nome dell'Avatar lo sceglie chi gioca) prende davanti un
 * apostrofo, che il foglio mostra come testo; i numeri scritti come testo («-3») restano numeri.
 */
function cella_csv(mixed $v): string
{
    if (is_float($v)) {
        return str_replace('.', ',', rtrim(rtrim(sprintf('%.3f', $v), '0'), '.'));
    }
    $t = (string)($v ?? '');
    return $t !== '' && strpbrk($t[0], "=+-@\t\r\n") !== false && !is_numeric($t) ? "'" . $t : $t;
}

function corpo(): array
{
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
        rispondi(405, ['errore' => 'serve POST']);
    }
    $in = json_decode(file_get_contents('php://input') ?: '', true);
    if (!is_array($in)) {
        rispondi(400, ['errore' => 'JSON non valido']);
    }
    return $in;
}

/**
 * Un intero fra $min e $max: un int, un float senza decimali (dal JSON) o un testo di sole cifre (col segno meno);
 * niente «1e3», «1.5», « 1» o booleani.
 */
function intero(mixed $v, int $min, int $max): int
{
    $n = match (true) {
        is_int($v) => $v,
        is_float($v) && is_finite($v) && floor($v) === $v && abs($v) < 9.0e15 => (int)$v,
        is_string($v) && preg_match('/^-?[0-9]{1,18}$/D', $v) === 1 => (int)$v,
        default => null,
    };
    if ($n === null || $n < $min || $n > $max) {
        rispondi(400, ['errore' => 'valore non valido']);
    }
    return $n;
}

/** Un id (partita, evento): intero positivo, anche scritto come stringa di cifre; niente decimali o booleani. */
function id_valido(mixed $v, string $campo): int
{
    if (is_int($v) && $v > 0) {
        return $v;
    }
    if (is_string($v) && preg_match('/^[1-9][0-9]{0,17}$/', $v)) {
        return (int)$v;
    }
    rispondi(400, ['errore' => $v === null ? "manca $campo" : "$campo non valido"]);
}

/** Un campo che l'azione non usa deve mancare (o essere null): una richiesta ambigua si rifiuta. */
function nessuno(array $in, string $campo): null
{
    if (($in[$campo] ?? null) !== null) {
        rispondi(400, ['errore' => "$campo non serve per questa azione"]);
    }
    return null;
}

function testo(mixed $v, int $max, string $campo): string
{
    if (($v !== null && !is_scalar($v)) || (is_string($v) && !mb_check_encoding($v, 'UTF-8'))) {
        rispondi(400, ['errore' => "$campo non valido"]);
    }
    $s = trim((string)($v ?? ''));
    if (mb_strlen($s) > $max) {
        rispondi(400, ['errore' => "$campo troppo lungo (massimo $max caratteri)"]);
    }
    return $s;
}

/**
 * Tag: minuscoli, spazi compattati, senza doppioni, al massimo 16; da lista o da stringa "a, b".
 * Si guardano solo le prime 64 voci: il costo resta fisso qualunque sia la lista ricevuta.
 */
function tag(mixed $v): string
{
    $lista = is_array($v) ? $v : explode(',', is_scalar($v) ? (string)$v : '', 65);
    $puliti = $visti = [];
    foreach (array_slice($lista, 0, 64) as $t) {
        if (!is_scalar($t)) {
            continue;
        }
        $t = mb_strtolower(trim(preg_replace('/\s+/u', ' ', (string)$t) ?? ''));
        $t = trim($t, " #\t");
        if ($t !== '' && mb_strlen($t) <= 30 && !isset($visti[$t])) {
            $visti[$t] = true;
            $puliti[] = $t;
            if (count($puliti) === 16) {
                break;
            }
        }
    }
    return json_encode($puliti, JSON_UNESCAPED_UNICODE);
}

function con_tag(array $righe): array
{
    foreach ($righe as &$r) {
        $r['tag'] = json_decode($r['tag'] ?? '[]', true) ?: [];
        if (isset($r['punti'])) {
            $r['punti'] = json_decode($r['punti'], true) ?: [];
        }
    }
    return $righe;
}

// ------------------------------------------------------------------ Archivio (F5.3): funzioni
// le lettere latine accentate (minuscole) e la loro lettera di base: la scomposizione NFD senza i segni, come
// registro.per_cercare() del cronista (generata da unicodedata per U+00C0-024F e U+1E00-1EFF), per i PHP senza intl
const SENZA_ACCENTI = [
    'à' => 'a', 'á' => 'a', 'â' => 'a', 'ã' => 'a', 'ä' => 'a', 'å' => 'a', 'ç' => 'c', 'è' => 'e', 'é' => 'e',
    'ê' => 'e', 'ë' => 'e', 'ì' => 'i', 'í' => 'i', 'î' => 'i', 'ï' => 'i', 'ñ' => 'n', 'ò' => 'o', 'ó' => 'o',
    'ô' => 'o', 'õ' => 'o', 'ö' => 'o', 'ù' => 'u', 'ú' => 'u', 'û' => 'u', 'ü' => 'u', 'ý' => 'y', 'ÿ' => 'y',
    'ā' => 'a', 'ă' => 'a', 'ą' => 'a', 'ć' => 'c', 'ĉ' => 'c', 'ċ' => 'c', 'č' => 'c', 'ď' => 'd', 'ē' => 'e',
    'ĕ' => 'e', 'ė' => 'e', 'ę' => 'e', 'ě' => 'e', 'ĝ' => 'g', 'ğ' => 'g', 'ġ' => 'g', 'ģ' => 'g', 'ĥ' => 'h',
    'ĩ' => 'i', 'ī' => 'i', 'ĭ' => 'i', 'į' => 'i', 'ĵ' => 'j', 'ķ' => 'k', 'ĺ' => 'l', 'ļ' => 'l', 'ľ' => 'l',
    'ń' => 'n', 'ņ' => 'n', 'ň' => 'n', 'ō' => 'o', 'ŏ' => 'o', 'ő' => 'o', 'ŕ' => 'r', 'ŗ' => 'r', 'ř' => 'r',
    'ś' => 's', 'ŝ' => 's', 'ş' => 's', 'š' => 's', 'ţ' => 't', 'ť' => 't', 'ũ' => 'u', 'ū' => 'u', 'ŭ' => 'u',
    'ů' => 'u', 'ű' => 'u', 'ų' => 'u', 'ŵ' => 'w', 'ŷ' => 'y', 'ź' => 'z', 'ż' => 'z', 'ž' => 'z', 'ơ' => 'o',
    'ư' => 'u', 'ǎ' => 'a', 'ǐ' => 'i', 'ǒ' => 'o', 'ǔ' => 'u', 'ǖ' => 'u', 'ǘ' => 'u', 'ǚ' => 'u', 'ǜ' => 'u',
    'ǟ' => 'a', 'ǡ' => 'a', 'ǣ' => 'æ', 'ǧ' => 'g', 'ǩ' => 'k', 'ǫ' => 'o', 'ǭ' => 'o', 'ǯ' => 'ʒ', 'ǰ' => 'j',
    'ǵ' => 'g', 'ǹ' => 'n', 'ǻ' => 'a', 'ǽ' => 'æ', 'ǿ' => 'ø', 'ȁ' => 'a', 'ȃ' => 'a', 'ȅ' => 'e', 'ȇ' => 'e',
    'ȉ' => 'i', 'ȋ' => 'i', 'ȍ' => 'o', 'ȏ' => 'o', 'ȑ' => 'r', 'ȓ' => 'r', 'ȕ' => 'u', 'ȗ' => 'u', 'ș' => 's',
    'ț' => 't', 'ȟ' => 'h', 'ȧ' => 'a', 'ȩ' => 'e', 'ȫ' => 'o', 'ȭ' => 'o', 'ȯ' => 'o', 'ȱ' => 'o', 'ȳ' => 'y',
    'ḁ' => 'a', 'ḃ' => 'b', 'ḅ' => 'b', 'ḇ' => 'b', 'ḉ' => 'c', 'ḋ' => 'd', 'ḍ' => 'd', 'ḏ' => 'd', 'ḑ' => 'd',
    'ḓ' => 'd', 'ḕ' => 'e', 'ḗ' => 'e', 'ḙ' => 'e', 'ḛ' => 'e', 'ḝ' => 'e', 'ḟ' => 'f', 'ḡ' => 'g', 'ḣ' => 'h',
    'ḥ' => 'h', 'ḧ' => 'h', 'ḩ' => 'h', 'ḫ' => 'h', 'ḭ' => 'i', 'ḯ' => 'i', 'ḱ' => 'k', 'ḳ' => 'k', 'ḵ' => 'k',
    'ḷ' => 'l', 'ḹ' => 'l', 'ḻ' => 'l', 'ḽ' => 'l', 'ḿ' => 'm', 'ṁ' => 'm', 'ṃ' => 'm', 'ṅ' => 'n', 'ṇ' => 'n',
    'ṉ' => 'n', 'ṋ' => 'n', 'ṍ' => 'o', 'ṏ' => 'o', 'ṑ' => 'o', 'ṓ' => 'o', 'ṕ' => 'p', 'ṗ' => 'p', 'ṙ' => 'r',
    'ṛ' => 'r', 'ṝ' => 'r', 'ṟ' => 'r', 'ṡ' => 's', 'ṣ' => 's', 'ṥ' => 's', 'ṧ' => 's', 'ṩ' => 's', 'ṫ' => 't',
    'ṭ' => 't', 'ṯ' => 't', 'ṱ' => 't', 'ṳ' => 'u', 'ṵ' => 'u', 'ṷ' => 'u', 'ṹ' => 'u', 'ṻ' => 'u', 'ṽ' => 'v',
    'ṿ' => 'v', 'ẁ' => 'w', 'ẃ' => 'w', 'ẅ' => 'w', 'ẇ' => 'w', 'ẉ' => 'w', 'ẋ' => 'x', 'ẍ' => 'x', 'ẏ' => 'y',
    'ẑ' => 'z', 'ẓ' => 'z', 'ẕ' => 'z', 'ẖ' => 'h', 'ẗ' => 't', 'ẘ' => 'w', 'ẙ' => 'y', 'ẛ' => 'ſ', 'ạ' => 'a',
    'ả' => 'a', 'ấ' => 'a', 'ầ' => 'a', 'ẩ' => 'a', 'ẫ' => 'a', 'ậ' => 'a', 'ắ' => 'a', 'ằ' => 'a', 'ẳ' => 'a',
    'ẵ' => 'a', 'ặ' => 'a', 'ẹ' => 'e', 'ẻ' => 'e', 'ẽ' => 'e', 'ế' => 'e', 'ề' => 'e', 'ể' => 'e', 'ễ' => 'e',
    'ệ' => 'e', 'ỉ' => 'i', 'ị' => 'i', 'ọ' => 'o', 'ỏ' => 'o', 'ố' => 'o', 'ồ' => 'o', 'ổ' => 'o', 'ỗ' => 'o',
    'ộ' => 'o', 'ớ' => 'o', 'ờ' => 'o', 'ở' => 'o', 'ỡ' => 'o', 'ợ' => 'o', 'ụ' => 'u', 'ủ' => 'u', 'ứ' => 'u',
    'ừ' => 'u', 'ử' => 'u', 'ữ' => 'u', 'ự' => 'u', 'ỳ' => 'y', 'ỵ' => 'y', 'ỷ' => 'y', 'ỹ' => 'y',
];

/**
 * Testo per la ricerca: minuscolo, senza accenti (come U6.normalizza del sito e la colonna 'cerca' del cronista,
 * registro.per_cercare()). Con l'estensione intl la scomposizione NFD; senza (il PHP di servi.sh di solito non l'ha) la
 * tabella SENZA_ACCENTI e i segni combinanti tolti: «città» e «citta» si trovano a vicenda in tutti e due i casi.
 */
function piano(string $s): string
{
    $s = mb_strtolower($s);
    if (class_exists('Normalizer')) {
        return preg_replace('/\p{Mn}+/u', '', Normalizer::normalize($s, Normalizer::FORM_D) ?: $s) ?? $s;
    }
    return preg_replace('/\p{Mn}+/u', '', strtr($s, SENZA_ACCENTI)) ?? $s;
}

/** Un file JSON dei dati del sito (luoghi, personaggi): l'array decodificato, vuoto se manca o e' guasto. */
function dati_json(string $file): array
{
    static $letti = [];
    return $letti[$file] ??= (is_readable($file) ? (json_decode((string)file_get_contents($file), true) ?: []) : []);
}

/** 'en' => nome italiano dei luoghi (luoghi.json), per la ricerca e per le schede. */
function nomi_luoghi(): array
{
    $n = [];
    foreach (dati_json(DATI_LUOGHI) as $l) {
        if (isset($l['en'])) {
            $n[(string)$l['en']] = (string)($l['nome'] ?? $l['en']);
        }
    }
    return $n;
}

/** Il nome di un attore della compagnia: l'Avatar (1) e' quello della partita, gli altri da personaggi.json. */
function nome_attore(int $n, ?string $avatar): string
{
    static $nomi = null;
    if ($nomi === null) {
        $nomi = [];
        foreach (dati_json(DATI_PERSONAGGI) as $p) {
            if (isset($p['id'])) {
                $nomi[(int)$p['id']] = (string)($p['nome'] ?? '');
            }
        }
    }
    if ($n === 1) {
        return $avatar ?: 'Avatar';
    }
    return ($nomi[$n] ?? '') !== '' ? $nomi[$n] : "personaggio n. $n";
}

/** Minuti di gioco di una data 'M-GG-AAAA[ HH:MM]' (mesi di 28 giorni, come telemetria.minuti_di_gioco), o null. */
function minuti_gioco(?string $g): ?int
{
    if (!$g || !preg_match('/^(\d{1,2})-(\d{1,2})-(\d{1,4})(?: (\d{1,2}):(\d{2}))?$/', $g, $m)) {
        return null;
    }
    return ((((int)$m[3] * 12 + (int)$m[1] - 1) * 28 + (int)$m[2] - 1) * 24 + (int)($m[4] ?? 0)) * 60 + (int)($m[5] ?? 0);
}

/** Un istante per i filtri: 'AAAA-MM-GG' (inizio o fine di quel giorno, ora del server) o ISO completo; null se vuoto. */
function istante_filtro(?string $v, bool $fine): ?string
{
    if ($v === null || $v === '') {
        return null;
    }
    if (preg_match('/^\d{4}-\d{2}-\d{2}$/', $v)) {
        $t = strtotime($v . ($fine ? ' 23:59:59' : ' 00:00:00'));
    } elseif (preg_match('/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:?\d{2})$/', $v)) {
        $t = strtotime($v);
    } else {
        rispondi(400, ['errore' => 'data non valida (AAAA-MM-GG)']);
    }
    if ($t === false) {
        rispondi(400, ['errore' => 'data non valida (AAAA-MM-GG)']);
    }
    return gmdate('Y-m-d\TH:i:s\Z', $t);
}

/** L'indirizzo del sito visto da chi l'ha chiesto ('https://host/u6mappa'), per i collegamenti pubblici. */
function url_sito(): string
{
    $https = !empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off';
    $host = (string)($_SERVER['HTTP_HOST'] ?? '');
    // solo un nome ammesso (inc/sicurezza.php); dove il controllo non vale (Apache senza U6_HOST) basta che sia un nome
    // ben fatto, perche' li' e' Apache a scegliere il sito dal nome
    $buono = u6_host_controllato() ? u6_host_ammesso($host)
        : preg_match('/^([A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*|\[[0-9A-Fa-f:.]+\])(:\d{1,5})?$/D', $host) === 1;
    if (!$buono) {
        $host = (string)($_SERVER['SERVER_NAME'] ?? 'localhost');
    }
    return ($https ? 'https' : 'http') . '://' . $host . radice();
}

/** Il percorso del sito dalla radice del server ('/u6mappa'; '' con php -S). */
function radice(): string
{
    return rtrim(str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'] ?? '/')), '/.');
}

/** Il collegamento pubblico di un gettone e quello della sua immagine (per il BBCode del forum). */
function collegamenti(string $gettone): array
{
    $pagina = url_sito() . '/condivisa.php?g=' . $gettone;
    return ['url' => $pagina, 'url_immagine' => $pagina . '&img=1'];
}

/** La riga di una schermata come la vede la pagina (l'Avatar e la partita viva gia' risolti da chi chiama). */
function voce_schermata(array $r, array $luoghi): array
{
    $compagnia = json_decode((string)($r['compagnia'] ?? '[]'), true);
    return ['id' => (int)$r['id'], 'partita' => $r['partita'] === null ? null : (int)$r['partita'],
        'sessione' => $r['sessione'] === null ? null : (int)$r['sessione'], 'reale' => $r['reale'], 'gioco' => $r['gioco'],
        'x' => $r['x'] === null ? null : (int)$r['x'], 'y' => $r['y'] === null ? null : (int)$r['y'],
        'z' => $r['z'] === null ? null : (int)$r['z'], 'luogo' => $r['luogo'],
        'luogo_nome' => $r['luogo'] !== null ? ($luoghi[$r['luogo']] ?? $r['luogo']) : null,
        'larghezza' => (int)$r['larghezza'], 'altezza' => (int)$r['altezza'], 'normalizzata' => (bool)$r['normalizzata'],
        'compagnia' => is_array($compagnia) ? array_values(array_filter($compagnia, 'is_int')) : [],
        'ritratto_personale' => (bool)$r['ritratto_personale'], 'serve_conferma' => serve_conferma($r)];
}

/**
 * Condividere una schermata chiede la conferma esplicita ("confermo_ritratto") se contiene un ritratto personale o se
 * non si e' potuta controllare: ritratto_personale (archivio.py: trovato pixel per pixel fra quelli che erano nel gioco
 * allo scatto, o messo per prudenza) oppure una schermata non normalizzata (tenuta com'era, con un filtro: nessun
 * confronto pixel per pixel e' possibile).
 */
function serve_conferma(array $r): bool
{
    return (int)$r['ritratto_personale'] !== 0 || (int)$r['normalizzata'] !== 1;
}

/**
 * Le schermate della cronaca (tutte, dalla piu' recente) con la partita viva in cui e' confluita la loro e
 * l'Avatar. null se la cronaca non ha ancora l'archivio. Solleva PDOException se la cronaca e' illeggibile.
 */
function tutte_le_schermate(?PDO $cr): ?array
{
    if (!$cr || !colonne($cr, 'schermate')) {
        return null;
    }
    $verso = unioni($cr);
    $avatar = $cr->query('SELECT id, avatar FROM partite')->fetchAll(PDO::FETCH_KEY_PAIR);
    $vive = [];
    $luoghi = nomi_luoghi();
    $righe = [];
    foreach ($cr->query('SELECT id, partita, sessione, file, miniatura, larghezza, altezza, normalizzata, reale, gioco,
        x, y, z, luogo, compagnia, ritratto_personale FROM schermate ORDER BY reale DESC, id DESC')->fetchAll(PDO::FETCH_ASSOC) as $r) {
        $v = voce_schermata($r, $luoghi);
        if ($v['partita'] !== null) {
            $v['partita'] = $vive[$v['partita']] ??= ($verso ? gruppo($cr, $v['partita'])[0] : $v['partita']);
        }
        $v['avatar'] = $v['partita'] !== null ? ($avatar[$v['partita']] ?? null) : null;
        $righe[] = $v;
    }
    return $righe;
}

/** Una riga di 'schermate' (file e miniatura compresi), o null. */
function riga_schermata(PDO $cr, int $id): ?array
{
    if (!colonne($cr, 'schermate')) {
        return null;
    }
    $st = $cr->prepare('SELECT * FROM schermate WHERE id = ?');
    $st->execute([$id]);
    return $st->fetch(PDO::FETCH_ASSOC) ?: null;
}

/**
 * Il percorso vero di un file dell'archivio (relativo a privato/schermate/): dentro la cartella, file regolare, PNG.
 * null altrimenti (un nome strano nella cronaca, un collegamento che esce dalla cartella, un file sparito).
 */
function file_schermata(?string $relativo): ?string
{
    $base = realpath(DIR_SCHERMATE);
    if ($relativo === null || $base === false || !preg_match('~^[A-Za-z0-9_./-]{1,200}$~', $relativo) || str_contains($relativo, '..')) {
        return null;
    }
    $vero = realpath(DIR_SCHERMATE . '/' . $relativo);
    if ($vero === false || !str_starts_with($vero, $base . '/') || !is_file($vero) || !is_readable($vero)) {
        return null;
    }
    $f = fopen($vero, 'rb');
    $firma = $f ? fread($f, 8) : '';
    if ($f) {
        fclose($f);
    }
    return $firma === "\x89PNG\r\n\x1a\n" ? $vero : null;
}

/** Manda un PNG dell'archivio ed esce. */
function manda_png(string $percorso, string $cache, ?string $scarica = null): never
{
    header('Content-Type: image/png');
    header('Content-Length: ' . filesize($percorso));
    header('Cache-Control: ' . $cache);
    header('X-Content-Type-Options: nosniff');
    if ($scarica !== null) {
        header('Content-Disposition: attachment; filename="' . $scarica . '"');
    }
    readfile($percorso);
    exit;
}

/** Le condivisioni ancora attive: schermata => riga (la piu' recente). */
function condivisioni_attive(PDO $pdo): array
{
    $attive = [];
    foreach ($pdo->query('SELECT id, schermata, gettone, didascalia, con_didascalia, creata, confermata FROM condivisioni
        WHERE revocata IS NULL ORDER BY id')->fetchAll(PDO::FETCH_ASSOC) as $c) {
        $attive[(int)$c['schermata']] = $c;
    }
    return $attive;
}

/** Una condivisione per la pagina: i campi, con i due collegamenti. */
function voce_condivisione(array $c): array
{
    return ['id' => (int)$c['id'], 'gettone' => $c['gettone'], 'didascalia' => $c['didascalia'],
        'con_didascalia' => (bool)$c['con_didascalia'], 'creata' => $c['creata']] + collegamenti($c['gettone']);
}

/**
 * Una condivisione attiva e' sospesa se la sua schermata chiede la conferma (serve_conferma()) e chi l'ha creata non
 * l'ha data: e' nata prima che il cronista segnasse la schermata (per esempio le schermate di prima dello storico dei
 * ritratti) o prima della colonna 'confermata'. condivisa.php risponde 404 finche' non la si conferma (condividi con
 * "confermo_ritratto": lo stesso gettone torna a funzionare).
 */
function sospesa(array $r, ?array $c): bool
{
    return $c !== null && serve_conferma($r) && !(int)($c['confermata'] ?? 0);
}

/**
 * Le provviste della compagnia per la Mappa (F5.4, proposta 12), dallo stato di vivo.json: i cibi dell'inventario
 * ({obj: quantita'}; i cibi sono gli oggetti OBJTYPE_FOOD del motore, N:usecode/u6_object_types.h:123-140), le razioni
 * (al bivacco ognuno mangia un cibo, TimedRest::eat in N:core/timed_event.cpp: i cibi meno l'aglio 67, che e' un
 * reagente, e l'uovo di drago 417; e meno vino 115, idromele 116 e birra 117 quando il bivacco fa come il gioco originale, che non
 * mangia aglio e uovo e non beve, prova P9: con la dispensa sicura accesa, cioe' con
 * comodita.dispensa_sicura di vivo.json a 1 o senza il campo, che vale quella di serie, accesa; con la dispensa spenta
 * ScummVM fa come Nuvie e beve, e le bevande sono razioni), fra quante ore il riposo tornera' a curare (il contatore
 * 'riposo': cura solo a 0 e poi riparte da 12, TimedRest::~TimedRest; scende di uno all'ora,
 * N:core/game_clock.cpp:203-204) e l'alcol. La regola e' quella di U6.Provviste (assets/provviste.js).
 * Quantita' come telemetria.quantita_di(): 1 per un oggetto che non si impila; per uno impilabile la quantita'.
 * Senza inventario cibi e razioni sono null. 'ordine' elenca i soli cibi come [obj,
 * quantita', attore] nell'ordine dell'inventario (quello in cui li cerca il motore al bivacco): serve a
 * U6.Provviste.bivacchi() per dire chi mangera' l'aglio o l'uovo e chi berra' con la dispensa sicura spenta, senza
 * mandare al sito l'inventario intero.
 */
function provviste(array $stato): array
{
    static $cibi = [95, 96, 115, 116, 117, 128, 129, 130, 131, 132, 133, 135, 184, 209, 210, 265, 67, 417];
    static $mai = [67, 417];
    static $bevande = [115, 116, 117];
    // la dispensa sicura spenta: 0, false o "0", come dispensaDi() di provviste.js; senza il campo, o con
    // un valore che non si capisce, vale quella di serie, accesa
    $comodita = is_array($stato['comodita'] ?? null) ? $stato['comodita'] : [];
    $ds = $comodita['dispensa_sicura'] ?? null;
    $spenta = $ds === false || $ds === '0' || ((is_int($ds) || is_float($ds)) && $ds == 0);
    $non_razioni = !$spenta ? array_merge($mai, $bevande) : $mai;
    $intero = fn($v) => is_int($v) || (is_float($v) && floor($v) === $v) ? (int)$v : null;
    $risposta = ['cibi' => null, 'razioni' => null, 'riposo_fra_ore' => null, 'alcol' => null,
        'ordine' => null];
    if (isset($stato['inventario']) && is_array($stato['inventario'])) {
        $impilabili = array_flip(array_map('intval', dati_json(__DIR__ . '/dati/impilabili.json')['impilabili'] ?? []));
        $conta = [];
        $ordine = [];
        foreach ($stato['inventario'] as $o) {
            if (!is_array($o) || !isset($o[0]) || !in_array($obj = $intero($o[0]), $cibi, true)) {
                continue;
            }
            $q = $intero($o[1] ?? 0);
            $n = $intero($o[2] ?? 0);
            $quanti = 1;
            if (isset($impilabili[$obj]) && $q !== null && $n !== null) {
                $quanti = max($n, 1);
            }
            $conta[$obj] = ($conta[$obj] ?? 0) + $quanti;
            // l'attore che lo porta (null in un vivo.json vecchio, senza: il pannello allora non prevede chi mangia)
            $attore = $intero($o[3] ?? null);
            $ordine[] = [$obj, $quanti, $attore !== null && $attore >= 0 ? $attore : null];
        }
        ksort($conta);
        $risposta['cibi'] = (object)array_combine(array_map('strval', array_keys($conta)), array_values($conta));
        $risposta['razioni'] = array_sum(array_diff_key($conta, array_flip($non_razioni)));
        $risposta['ordine'] = $ordine;
    }
    $riposo = $intero($stato['riposo'] ?? null);
    if ($riposo !== null && $riposo >= 0) {
        $risposta['riposo_fra_ore'] = $riposo;
    }
    $alcol = $intero($stato['alcol'] ?? null);
    if ($alcol !== null && $alcol >= 0) {
        $risposta['alcol'] = $alcol;
    }
    return $risposta;
}

/** Il testo di una didascalia: una riga, senza caratteri di controllo, al piu' LUNGO_DIDASCALIA caratteri. */
function didascalia(mixed $v): string
{
    $s = testo($v, LUNGO_DIDASCALIA * 2, 'didascalia');
    $s = trim(preg_replace('/[\p{Cc}\p{Cf}\p{Zl}\p{Zp}]+/u', ' ', $s) ?? '');
    if (mb_strlen($s) > LUNGO_DIDASCALIA) {
        rispondi(400, ['errore' => 'didascalia troppo lunga (massimo ' . LUNGO_DIDASCALIA . ' caratteri)']);
    }
    return $s;
}

// ------------------------------------------------------------------ F5.6B: la scheda della compagnia (proposta 19)
// I pesi degli oggetti in decimi di pietra: TILEFLAG dal byte 0x1000, un byte per oggetto (ObjManager::load_weight_table,
// N:core/obj_manager.cpp:130-142), uguali nell'originale (ul6/) e nella build italiana. Qui i primi 424: dal 424 al 1023
// sono tutti zero (le tessere del mondo, che non si portano)
const PESI_OGGETTI = '00040c181b0a0f1a08202325242214282309182430447b4602050e050300000000060f080c0b0412180a140e3f2f22520d06190000000a01'
    . '010501000e0a28010101010101010101010c010100021905060501050000020101010505050c00050203142022100d18120d78200b050101'
    . '1502011010100101010102a00a010e100302030302020002000c96080106140f002400a0a501010a010200ffffff0eff5018000000007878'
    . '0001010000190000ffff103030507804041eff500200a004ff05ff00000000000000080106000000000206020500000000ffff000bff001e'
    . '00040400000000000d0000ff000000000004010101010101010100004a0012b40101010000000000050500000000010000001403000a0000'
    . '000000fa08000000000000000000000064000000000000000000000000000000000000000000000000000000000000000000000000000000'
    . '000000a0ffff0b010cb4ff00786efa730001016405001e1e00a00000500000b4a0dcc8dcb400ff1ec8c8c8c8c8c8c8c8c8c8c8c8503c14c8'
    . 'c8001c1c1c000000010101010101010101c8c8820000fa9600500400fe243cff';
// impilati, pesano un altro decimo: l'oro e gli otto reagenti (ObjManager::has_reduced_weight, N:core/obj_manager.cpp:859-873)
const PESO_RIDOTTO = [65, 66, 67, 68, 69, 70, 71, 72, 88];
// il posto di un oggetto pronto, dalla tabella readiable_objects (N:actors/u6_actor_types.h:132-232; ACTOR_HEAD ...
// ACTOR_FOOT in N:actors/actor.h:39-47): 'braccia' le armi, gli scudi e gli attrezzi di una mano (ACTOR_ARM), 'due_mani'
// quelli che ne vogliono due (ACTOR_ARM_2: archi, balestre, armi a due mani), 'dita' gli anelli (ACTOR_HAND)
const POSTI_OGGETTI = [
    'testa' => [1, 2, 3, 4, 5, 6, 7, 8],
    'collo' => [24, 74, 75, 76],
    'corpo' => [17, 18, 19, 20, 21, 22, 23, 25, 26, 81, 124, 126, 137],
    'braccia' => [9, 10, 11, 12, 13, 14, 15, 16, 33, 34, 35, 36, 37, 38, 39, 40, 43, 48, 49, 57, 78, 79, 80, 83, 90, 91, 100,
        101, 102, 103, 104, 105, 109, 113, 114, 158, 203, 204],
    'due_mani' => [41, 42, 44, 45, 46, 47, 50, 54],
    'dita' => [82, 256, 257, 258],
    'piedi' => [27, 28],
];
// i reagenti (N:core/u6_objects.h:97-104): perla nera, muschio sanguigno, aglio, ginseng, mandragora, belladonna, seta di
// ragno, cenere sulfurea
const REAGENTI = [65, 66, 67, 68, 69, 70, 71, 72];
// il libro degli incantesimi e gli incantesimi che contiene (OBJ_U6_SPELLBOOK, OBJ_U6_SPELL, N:core/u6_objects.h): il
// solo contenitore di Ultima VI che si tiene in mano, e il suo contenuto pesa sul pronto (vedi scheda_compagnia())
const LIBRO_INCANTESIMI = 57;
const INCANTESIMO = 58;
// la maschera 'stato' di un membro (TELEMETRIA.md §5; actor_state() di N:misc/live_state.cpp)
const STATI_MEMBRO = [1 => 'avvelenato', 2 => 'addormentato', 4 => 'paralizzato', 8 => 'protetto', 16 => 'invisibile',
    32 => 'ammaliato', 64 => 'maledetto'];
// gli attributi di un membro che la scheda ripete (null quando lo stato non li porta)
const CAMPI_MEMBRO = ['liv', 'pf', 'pfmax', 'esp', 'pm', 'pmmax', 'for', 'des', 'int', 'obj'];

/** Un intero di vivo.json (anche scritto 3.0), o null. */
function intero_vivo(mixed $v): ?int
{
    return is_int($v) || (is_float($v) && floor($v) === $v && abs($v) < PHP_INT_MAX) ? (int)$v : null;
}

/** Il peso in pietre come lo scrive il gioco (ViewManager::get_display_weight, N:views/view_manager.cpp:502-509). */
function peso_mostrato(float $pietre): int
{
    return $pietre > 1 ? (int)round($pietre) : ($pietre > 0 ? 1 : 0);
}

/**
 * La scheda della compagnia per api.php?azione=vivo (proposta 19; contratto F5.6B, punto 4): per ogni membro di
 * stato.compagnia gli attributi (CAMPI_MEMBRO, null dove lo stato non li porta), lo stato come maschera e come nomi, e
 * dall'inventario a cinquine [obj, qualita', quantita', attore, indossato] (TELEMETRIA.md §5) il peso portato e quello
 * indossato, coi massimi (forza x 2 e forza, Actor::inventory_get_max_weight, N:actors/actor.h:655-657, e la riga
 * «E:» / «I:» di InventoryView::display_inventory_weights, N:views/inventory_view.cpp:246-272), gli oggetti indossati
 * per posto e i reagenti che porta (per il calcolatore della pagina Incantesimi). L'inventario intero non esce.
 * Il peso e' quello di ObjManager::get_obj_weight (N:core/obj_manager.cpp:1274-1300): il byte di PESI_OGGETTI, per la
 * quantita' se l'oggetto e' impilabile (dati/impilabili.json; un oggetto pronto non si impila mai,
 * obj_manager.cpp:565-566), un decimo ancora per oro e reagenti, tutto in decimi di pietra; il contenuto dei
 * contenitori conta (l'inventario elenca anche quello, con l'attore che porta il contenitore), anche nell'indossato:
 * Actor::get_inventory_equip_weight (N:actors/actor.cpp:917-935) somma get_obj_weight() di ogni oggetto pronto, che di
 * serie comprende il contenuto (include_container_items, N:core/obj_manager.h:197). L'unico contenitore che si tiene
 * in mano e' il libro degli incantesimi, con dentro gli incantesimi (58, un decimo l'uno: con 126 incantesimi il libro
 * pesa 13,1 pietre invece di mezza). Le cinquine non dicono chi contiene chi, ma l'ordine si': ScummVM scrive ogni
 * contenitore seguito dal suo contenuto (add_objects, N:misc/live_state.cpp:118-130). Quindi gli
 * incantesimi subito dopo un libro pronto, dello stesso attore e senza altri oggetti in mezzo, sono i suoi; un
 * incantesimo sciolto nello zaino che capiti proprio li' dopo conterebbe un decimo di troppo. Senza inventario o con le
 * terne di prima della F5.5 (senza l'attore) peso, indossati e reagenti sono null: la pagina scrive «n.d.».
 */
function scheda_compagnia(array $stato): array
{
    static $posto = null;
    if ($posto === null) {
        $posto = [];
        foreach (POSTI_OGGETTI as $p => $oggetti) {
            foreach ($oggetti as $o) {
                $posto[$o] = $p;
            }
        }
    }
    $pesi = hex2bin(PESI_OGGETTI) ?: '';
    $impilabili = array_flip(array_map('intval', dati_json(__DIR__ . '/dati/impilabili.json')['impilabili'] ?? []));
    $inventario = isset($stato['inventario']) && is_array($stato['inventario']) ? $stato['inventario'] : null;
    $per = [];
    $con_attori = false;
    $nel_libro = null;      // l'attore del libro pronto di cui si stanno leggendo gli incantesimi, o null
    foreach ($inventario ?? [] as $o) {
        if (!is_array($o) || ($obj = intero_vivo($o[0] ?? null)) === null || $obj < 0 || $obj > 1023) {
            $nel_libro = null;
            continue;
        }
        $attore = intero_vivo($o[3] ?? null);
        if ($attore === null || $attore < 0) {
            $nel_libro = null;
            continue;
        }
        $con_attori = true;
        $pronto = intero_vivo($o[4] ?? 0) === 1;
        // dentro il libro pronto: gli incantesimi che lo seguono (vedi sopra)
        $dentro_pronto = !$pronto && $obj === INCANTESIMO && $nel_libro === $attore;
        $nel_libro = $dentro_pronto || ($pronto && $obj === LIBRO_INCANTESIMI) ? $attore : null;
        $q = intero_vivo($o[1] ?? 0) ?? 0;
        $n = intero_vivo($o[2] ?? 0) ?? 0;
        $impila = isset($impilabili[$obj]) && !$pronto;
        $quanti = $impila ? max($n, 1) : 1;
        $peso = $obj < strlen($pesi) ? ord($pesi[$obj]) : 0;
        if ($impila) {
            $peso *= $quanti;
            if (in_array($obj, PESO_RIDOTTO, true)) {
                $peso /= 10;
            }
        }
        $m = &$per[$attore];
        $m ??= ['decimi' => 0, 'decimi_indossati' => 0, 'indossati' => [], 'reagenti' => [], 'oggetti' => 0];
        $m['decimi'] += $peso;
        $m['oggetti']++;
        if ($pronto || $dentro_pronto) {
            $m['decimi_indossati'] += $peso;
        }
        if ($pronto) {
            $m['indossati'][] = ['posto' => $posto[$obj] ?? 'altro', 'obj' => $obj];
        }
        if (in_array($obj, REAGENTI, true)) {
            $m['reagenti'][(string)$obj] = ($m['reagenti'][(string)$obj] ?? 0) + $quanti;
        }
        unset($m);
    }
    $ordine = array_flip(array_keys(POSTI_OGGETTI));
    $membri = [];
    foreach (is_array($stato['compagnia'] ?? null) ? $stato['compagnia'] : [] as $c) {
        if (!is_array($c) || ($n = intero_vivo($c['n'] ?? null)) === null) {
            continue;
        }
        $v = ['n' => $n, 'nome' => is_string($c['nome'] ?? null) ? $c['nome'] : null];
        foreach (CAMPI_MEMBRO as $k) {
            $v[$k] = intero_vivo($c[$k] ?? null);
        }
        $maschera = intero_vivo($c['stato'] ?? null);
        $v['stato'] = $maschera;
        $v['stati'] = $maschera === null ? null : array_values(array_filter(STATI_MEMBRO, fn($b) => ($maschera & $b) !== 0, ARRAY_FILTER_USE_KEY));
        $m = $inventario !== null && $con_attori ? ($per[$n] ?? ['decimi' => 0, 'decimi_indossati' => 0, 'indossati' => [],
            'reagenti' => [], 'oggetti' => 0]) : null;
        if ($m === null) {
            $v['peso'] = $v['indossati'] = $v['reagenti'] = $v['oggetti'] = null;
        } else {
            $portato = $m['decimi'] / 10;
            $indossato = $m['decimi_indossati'] / 10;
            $v['peso'] = ['portato' => peso_mostrato($portato), 'indossato' => peso_mostrato($indossato),
                'portato_esatto' => round($portato, 2), 'indossato_esatto' => round($indossato, 2),
                'massimo' => $v['for'] === null ? null : $v['for'] * 2, 'massimo_indossato' => $v['for']];
            usort($m['indossati'], fn($a, $b) => ($ordine[$a['posto']] ?? 99) <=> ($ordine[$b['posto']] ?? 99) ?: $a['obj'] <=> $b['obj']);
            $v['indossati'] = $m['indossati'];
            ksort($m['reagenti']);
            $v['reagenti'] = (object)$m['reagenti'];
            $v['oggetti'] = $m['oggetti'];
        }
        $membri[] = $v;
    }
    return ['membri' => $membri, 'inventario' => $inventario !== null && $con_attori];
}

/**
 * Per gli avvisi (proposta 25, assets/avvisi.js), dalla cronaca: la sessione aperta (fine NULL nella tabella sessioni
 * di telemetria.py: id, partita viva, inizio) e l'ultimo punto salvato della sua partita, cioe' l'ultimo evento
 * 'salvataggio' o 'caricamento' del registro (dopo un caricamento cio' che si e' fatto da allora non e' salvato). null
 * se la cronaca non si legge in un quarto di secondo: lo stato dal vivo non aspetta un cronista che scrive.
 * Onda 3 (sito.md proposte 1 e 2): anche senza sessione aperta, della partita giocata per ultima,
 * - traguardi: quanti ne ha sbloccati (la riga di stato della testata);
 * - novita: le ultime cinque righe 'traguardo' e 'quest' della cronaca (id, tipo, testo, rif, escluso: 1 per un passo
 *   chiuso da un'altra strada), con cui avvisi.js dice «Traguardo sbloccato» e «Passo compiuto» quando ne arriva una
 *   nuova mentre il sito e' aperto. Sono cose gia' accadute: non anticipano niente a nessun livello di spoiler.
 */
function cronaca_per_avvisi(): ?array
{
    if (!is_readable(DB_CRONACA)) {
        return null;
    }
    try {
        $cr = new PDO('sqlite:' . DB_CRONACA, null, null,
            [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY]);
        $cr->exec('PRAGMA busy_timeout = 250');
        $esito = ['sessione' => null, 'partita' => null, 'sessione_inizio' => null, 'ultimo_salvataggio' => null,
            'traguardi' => null, 'novita' => []];
        $s = campi($cr, 'sessioni', ['id'], ['partita', 'inizio', 'fine'])
            ? $cr->query('SELECT id, partita, inizio FROM sessioni WHERE fine IS NULL ORDER BY inizio DESC, id DESC LIMIT 1')
                ->fetch(PDO::FETCH_ASSOC) : false;
        $partita = $s ? (int)$s['partita'] : 0;
        if (!$partita && colonne($cr, 'partite')) {
            $partita = (int)$cr->query('SELECT id FROM partite' . (con_unite($cr) ? ' WHERE unita_in IS NULL' : '')
                . ' ORDER BY ultimo DESC, id DESC LIMIT 1')->fetchColumn();
        }
        if (!$partita) {
            return $esito;
        }
        [$viva, $ids] = gruppo($cr, $partita);
        $in = segnaposti($ids);
        if ($s) {
            $salvato = null;
            if (con_telemetria($cr)) {
                $st = $cr->prepare('SELECT MAX(reale) FROM telemetria WHERE partita IN (' . $in
                    . ") AND tipo IN ('salvataggio', 'caricamento')");
                $st->execute($ids);
                $salvato = $st->fetchColumn() ?: null;
            }
            $esito = array_merge($esito, ['sessione' => (int)$s['id'], 'partita' => $viva, 'sessione_inizio' => $s['inizio'],
                'ultimo_salvataggio' => $salvato]);
        }
        if (in_array('traguardo', colonne($cr, 'traguardi'), true)) {
            $st = $cr->prepare('SELECT COUNT(*) FROM traguardi WHERE partita IN (' . $in . ')');
            $st->execute($ids);
            $esito['traguardi'] = (int)$st->fetchColumn();
        }
        if (colonne($cr, 'eventi')) {
            $st = $cr->prepare('SELECT id, tipo, testo, rif FROM eventi WHERE partita IN (' . $in
                . ") AND tipo IN ('traguardo', 'quest') ORDER BY id DESC LIMIT 5");
            $st->execute($ids);
            $passi = in_array('escluso', colonne($cr, 'passi'), true)
                ? $cr->prepare('SELECT MAX(escluso) FROM passi WHERE partita IN (' . $in . ') AND quest = ? AND passo = ?') : null;
            foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $e) {
                $e['id'] = (int)$e['id'];
                $e['escluso'] = 0;
                if ($passi && $e['tipo'] === 'quest' && str_contains((string)$e['rif'], '/')) {
                    [$q, $p] = explode('/', (string)$e['rif'], 2);
                    $passi->execute(array_merge($ids, [$q, $p]));
                    $e['escluso'] = (int)$passi->fetchColumn();
                }
                $esito['novita'][] = $e;
            }
        }
        return $esito;
    } catch (PDOException $e) {
        return null;
    }
}

// ------------------------------------------------------------------ F5.6B: il registro delle conversazioni (proposta 21)
// Le tabelle le scrive il cronista dai file CONV del motore (contratto F5.6B, punti 1 e 2): conversazioni (una riga per
// dialogo, il testo come lo ha visto il giocatore in 'righe') e parole_png (per partita e PNG, le parole chieste e
// quelle viste evidenziate). Qui sola lettura; una cronaca che non le ha ancora da' liste vuote ('tabella' false)
const CONV_PER_PAGINA = 40;
const CONV_TROVATE = 3;           // righe che combaciano con la ricerca, mostrate sotto ogni conversazione
const CONV_LUNGO_Q = 100;
const CONV_SCANSIONE = 20000;     // conversazioni lette al piu' per una ricerca nel testo
const CHI_RIGHE = ['png', 'avatar', 'narratore'];
const MAX_RESOCONTI = 100;        // sessioni in una richiesta di resoconti

/** I nomi dei PNG di dati/album.json (anche altari, guardie, figure): numero => nome. */
function nomi_png(): array
{
    static $nomi = null;
    if ($nomi === null) {
        $nomi = [];
        foreach (dati_json(__DIR__ . '/dati/album.json') as $v) {
            if (is_array($v) && isset($v['id'], $v['nome'])) {
                $nomi[(int)$v['id']] = (string)$v['nome'];
            }
        }
    }
    return $nomi;
}

/**
 * Il nome di un PNG per le conversazioni: dati/album.json (che ha anche 201 «Fuoco fatuo» e 202 «Guardia»), poi
 * personaggi.json. $n e' l'interlocutore (sql_interlocutore()): per le guardie e i fuochi fatui lo script, 202 o 201.
 * Un attore temporaneo (oltre 200) arriva qui solo da una cronaca che non ha la colonna 'script': in Ultima VI parlano
 * solo le guardie e i fuochi fatui (Converse::get_script_num, N:core/converse.cpp:153-171), ma quale dei due non si sa.
 */
function nome_png(int $n): string
{
    return nomi_png()[$n] ?? ($n > 200 ? "guardia o fuoco fatuo (attore n. $n)" : nome_attore($n, null));
}

/**
 * Chi parla in una conversazione, per raggruppare, filtrare e dare il nome: l'interlocutore del cronista (registro.py,
 * SQL_INTERLOCUTORE), cioe' lo script che parla, COALESCE(script, npc). E' npc, tranne per gli attori temporanei (oltre
 * 200), che parlano con lo script della loro specie: 202 le guardie, 201 i fuochi fatui (il file CONV lo dice in 'script'
 * solo quando e' diverso da npc, TELEMETRIA.md §8.2). Cosi' tutte le guardie sono la Guardia, e lo stesso attore
 * temporaneo, oggi una guardia e domani un fuoco fatuo, non mescola le parole dei due (§8.3: parole_png ha gia' in npc
 * l'interlocutore). Una cronaca senza la colonna (un cronista di prima) ha solo npc.
 */
function sql_interlocutore(PDO $cr): string
{
    return in_array('script', colonne($cr, 'conversazioni'), true) ? 'COALESCE(script, npc)' : 'npc';
}

/** L'interlocutore di una riga di 'conversazioni' letta con campi_conversazioni() (vedi sql_interlocutore()). */
function interlocutore(array $r): int
{
    return isset($r['script']) && is_numeric($r['script']) ? (int)$r['script'] : (int)$r['npc'];
}

/** Una lista di parole pulite: testi non vuoti, una riga, senza doppioni (nell'ordine). */
function parole_pulite(mixed $v): array
{
    $r = [];
    foreach (is_array($v) ? $v : [] as $p) {
        if (is_string($p) && ($p = trim(preg_replace('/[\p{Cc}\p{Cf}]+/u', ' ', $p) ?? '')) !== '' && !in_array($p, $r, true)) {
            $r[] = $p;
        }
    }
    return $r;
}

/**
 * Le righe di una conversazione dalla colonna 'righe' (JSON: l'elenco delle righe del file CONV, o il file intero con
 * 'righe', 'chieste' e 'evidenziate_non_chieste'), pulite: ['righe' => [{chi, testo, parola?, risposta?, evidenziate?}], 'chieste',
 * 'evidenziate_non_chieste']. Senza le due liste del file si ricavano dalle righe.
 */
function righe_conversazione(mixed $grezzo): array
{
    $d = is_string($grezzo) ? json_decode($grezzo, true) : null;
    $file = is_array($d) && !array_is_list($d);
    $lista = $file ? (is_array($d['righe'] ?? null) ? $d['righe'] : []) : (is_array($d) ? $d : []);
    $righe = [];
    $chieste = $viste = [];
    foreach ($lista as $r) {
        if (!is_array($r)) {
            continue;
        }
        $v = ['chi' => in_array($r['chi'] ?? null, CHI_RIGHE, true) ? $r['chi'] : 'narratore',
            'testo' => is_string($r['testo'] ?? null) ? $r['testo'] : ''];
        if (is_string($r['parola'] ?? null) && trim($r['parola']) !== '') {
            $v['parola'] = trim($r['parola']);
            if (!in_array($v['parola'], $chieste, true)) {
                $chieste[] = $v['parola'];
            }
        }
        // nelle domande: 1 se ha risposto una parola chiave del copione, 0 il jolly (TELEMETRIA.md §8.2)
        if (($ri = intero_vivo($r['risposta'] ?? null)) !== null) {
            $v['risposta'] = $ri ? 1 : 0;
        }
        $ev = parole_pulite($r['evidenziate'] ?? null);
        if ($ev) {
            $v['evidenziate'] = $ev;
            foreach ($ev as $p) {
                if (!in_array($p, $viste, true)) {
                    $viste[] = $p;
                }
            }
        }
        $righe[] = $v;
    }
    $piane = array_map(fn($p) => piano($p), $chieste);
    return ['righe' => $righe,
        'chieste' => $file && is_array($d['chieste'] ?? null) ? parole_pulite($d['chieste']) : $chieste,
        'evidenziate_non_chieste' => $file && is_array($d['evidenziate_non_chieste'] ?? null) ? parole_pulite($d['evidenziate_non_chieste'])
            : array_values(array_filter($viste, fn($p) => !in_array(piano($p), $piane, true)))];
}

/**
 * Le colonne di 'conversazioni' che le azioni leggono, righe comprese (quelle che una cronaca non ha diventano NULL), o
 * null senza tabella. Oltre a quelle del contratto, le colonne in piu' del cronista (registro.py, SCHEMA_CONV): chieste e
 * non_chieste (JSON), interrotta, troncata, script (lo script che parla, vedi sql_interlocutore()).
 */
function campi_conversazioni(PDO $cr): ?string
{
    return campi($cr, 'conversazioni', ['id', 'partita', 'sessione', 's', 'n', 'npc', 'script', 'reale_inizio', 'reale_fine',
        'gm_inizio', 'gm_fine', 'x', 'y', 'z', 'ramo', 'abbandonata', 'domande', 'righe', 'chieste', 'non_chieste', 'interrotta',
        'troncata'], ['partita', 'npc', 'righe']);
}

/** [chieste, evidenziate_non_chieste] di una conversazione: le colonne del cronista se ci sono, se no dalle righe ($c). */
function liste_conversazione(array $r, array $c): array
{
    $ch = is_string($r['chieste'] ?? null) ? json_decode($r['chieste'], true) : null;
    $nc = is_string($r['non_chieste'] ?? null) ? json_decode($r['non_chieste'], true) : null;
    return [is_array($ch) ? parole_pulite($ch) : $c['chieste'], is_array($nc) ? parole_pulite($nc) : $c['evidenziate_non_chieste']];
}

/**
 * Una riga di 'conversazioni' come la vede la pagina, senza le righe del testo (la partita viva la mette chi chiama).
 * 'npc' e' l'interlocutore (202 per ogni guardia, come in parole_png e in per_png), 'attore' l'attore del gioco.
 */
function voce_conversazione(array $r, array $luoghi): array
{
    $int = fn($v) => $v === null ? null : (int)$v;
    $x = $int($r['x']);
    $y = $int($r['y']);
    $z = $int($r['z']);
    $npc = interlocutore($r);
    return ['id' => (int)$r['id'], 'partita' => $int($r['partita']), 'sessione' => $int($r['sessione']), 'npc' => $npc,
        'attore' => (int)$r['npc'], 'nome' => nome_png($npc), 'reale_inizio' => $r['reale_inizio'], 'reale_fine' => $r['reale_fine'],
        'gioco_inizio' => gioco_da_minuti(numero($r['gm_inizio'])), 'gioco_fine' => gioco_da_minuti(numero($r['gm_fine'])),
        'x' => $x, 'y' => $y, 'z' => $z, 'luogo' => $x !== null && $y !== null && $z !== null ? luogo_vicino($x, $y, $z, $luoghi) : null,
        'abbandonata' => (bool)(int)($r['abbandonata'] ?? 0), 'interrotta' => (bool)(int)($r['interrotta'] ?? 0),
        'troncata' => (bool)(int)($r['troncata'] ?? 0), 'domande' => $int($r['domande'])];
}

/**
 * Il luogo di un punto per le conversazioni: il recinto del castello di Lord British prima di tutto (come l'album), poi
 * il luogo piu' vicino entro la sua zona (80 caselle per le citta', 20 per gli altri, come Cronista.zona()); null fuori.
 */
function luogo_vicino(int $x, int $y, int $z, array $luoghi): ?string
{
    if ($z === 0 && $x >= 281 && $x <= 333 && $y >= 336 && $y <= 391) {
        return 'Castello di Lord British';
    }
    $migliore = null;
    $d = INF;
    foreach ($luoghi as $l) {
        if ((int)$l['z'] !== $z) {
            continue;
        }
        $e = hypot((float)$l['x'] - $x, (float)$l['y'] - $y) / (in_array($l['en'], CITTA, true) ? 80 : 20);
        if ($e <= 1 && $e < $d) {
            $migliore = (string)$l['nome'];
            $d = $e;
        }
    }
    return $migliore;
}

/** I luoghi di dati/luoghi.json con le coordinate, per luogo_vicino(). */
function luoghi_con_posto(): array
{
    return array_values(array_filter(dati_json(DATI_LUOGHI), fn($l) => is_array($l) && isset($l['nome'], $l['en'], $l['x'], $l['y'], $l['z'])));
}

/** Il testo di una conversazione per la ricerca: le righe e le parole chieste, minuscolo e senza accenti (piano()). */
function testo_cercabile(array $righe): array
{
    return array_map(fn($r) => piano($r['testo'] . (isset($r['parola']) ? "\n" . $r['parola'] : '')), $righe);
}

$azione = $_GET['azione'] ?? '';
if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_SERVER['HTTP_X_RICHIESTA'] ?? '') !== 'u6mappa') {
    rispondi(403, ['errore' => 'richiesta non ammessa']);
}
$adesso = gmdate('Y-m-d\TH:i:s\Z');

switch ($azione) {
// ------------------------------------------------------------------ appunti
case 'appunti':
    $sql = 'SELECT id, tipo, livello, x, y, titolo, testo, colore, tag, rif, creata, modificata FROM appunti';
    $par = [];
    if (in_array($_GET['tipo'] ?? '', TIPI_APPUNTO, true)) {
        $sql .= ' WHERE tipo = ?';
        $par[] = $_GET['tipo'];
    }
    rispondi(200, ['appunti' => leggi_appunti(function (PDO $pdo) use ($sql, $par): array {
        $st = $pdo->prepare($sql . ' ORDER BY modificata DESC');
        $st->execute($par);
        return con_tag($st->fetchAll(PDO::FETCH_ASSOC));
    }, [])]);

case 'appunto_salva':
    $in = corpo();
    $tipo = in_array($in['tipo'] ?? '', TIPI_APPUNTO, true) ? $in['tipo'] : 'quaderno';
    $livello = $x = $y = null;
    if ($tipo === 'mappa') {
        $livello = intero($in['livello'] ?? null, 0, 5);
        $x = intero($in['x'] ?? null, 0, 1023);
        $y = intero($in['y'] ?? null, 0, 1023);
    }
    $titolo = testo($in['titolo'] ?? '', 120, 'titolo');
    $corpo = testo($in['testo'] ?? '', $tipo === 'mappa' ? 4000 : 50000, 'testo');
    if ($titolo === '') {
        if ($tipo === 'mappa') {
            rispondi(400, ['errore' => 'il titolo è obbligatorio']);
        }
        $titolo = 'Senza titolo';
    }
    $colore = in_array($in['colore'] ?? '', COLORI, true) ? $in['colore'] : 'oro';
    $rif = testo($in['rif'] ?? '', 80, 'riferimento') ?: null;
    if ($tipo === 'schermata' && ($rif === null || !preg_match('/^schermata:[1-9][0-9]{0,17}$/', $rif))) {
        rispondi(400, ['errore' => 'l\'annotazione di una schermata vuole il riferimento schermata:ID']);
    }
    $pdo = db();
    if (!empty($in['id'])) {
        $id = intero($in['id'], 1, PHP_INT_MAX);
        $st = $pdo->prepare('UPDATE appunti SET tipo=?, livello=?, x=?, y=?, titolo=?, testo=?, colore=?, tag=?, rif=?, modificata=? WHERE id=?');
        $st->execute([$tipo, $livello, $x, $y, $titolo, $corpo, $colore, tag($in['tag'] ?? []), $rif, $adesso, $id]);
        if ($st->rowCount() === 0) {
            // eliminato nel frattempo (un'altra scheda, un altro dispositivo): niente e' stato salvato, e lo si dice;
            // la pagina puo' offrire di salvarlo come nuovo (senza id)
            rispondi(404, ['errore' => "l'appunto n. $id non c'è più (eliminato altrove?): salvatelo come nuovo", 'sparito' => true]);
        }
    } else {
        // un evento del diario (e una schermata dell'Archivio) ha una sola annotazione: un doppio clic, un'altra
        // scheda o una pagina tornata dalla cache ritrovano quella gia' scritta (BEGIN IMMEDIATE: la ricerca e
        // l'inserimento di due richieste simultanee non si accavallano)
        $unica = ($tipo === 'diario' && $rif !== null && str_starts_with($rif, 'evento:')) || $tipo === 'schermata';
        if ($unica) {
            $pdo->exec('BEGIN IMMEDIATE');
            $st = $pdo->prepare('SELECT id, modificata FROM appunti WHERE tipo = ? AND rif = ? ORDER BY id LIMIT 1');
            $st->execute([$tipo, $rif]);
            $gia = $st->fetch(PDO::FETCH_ASSOC);
            if ($gia) {
                $pdo->exec('COMMIT');
                rispondi(200, ['id' => (int)$gia['id'], 'modificata' => $gia['modificata'], 'esisteva' => true]);
            }
        }
        $st = $pdo->prepare('INSERT INTO appunti (tipo, livello, x, y, titolo, testo, colore, tag, rif, creata, modificata) VALUES (?,?,?,?,?,?,?,?,?,?,?)');
        $st->execute([$tipo, $livello, $x, $y, $titolo, $corpo, $colore, tag($in['tag'] ?? []), $rif, $adesso, $adesso]);
        $id = (int)$pdo->lastInsertId();
        if ($unica) {
            $pdo->exec('COMMIT');
        }
    }
    rispondi(200, ['id' => $id, 'modificata' => $adesso]);

case 'appunto_elimina':
    $in = corpo();
    $st = db()->prepare('DELETE FROM appunti WHERE id=?');
    $st->execute([intero($in['id'] ?? null, 1, PHP_INT_MAX)]);
    rispondi(200, ['eliminati' => $st->rowCount()]);

// ------------------------------------------------------------------ disegni
case 'disegni':
    $livello = intero($_GET['livello'] ?? 0, 0, 5);
    rispondi(200, ['disegni' => leggi_appunti(function (PDO $pdo) use ($livello): array {
        $st = $pdo->prepare('SELECT id, livello, tipo, colore, spessore, punti, testo, titolo, tag, modificata FROM disegni WHERE livello = ? ORDER BY id');
        $st->execute([$livello]);
        return con_tag($st->fetchAll(PDO::FETCH_ASSOC));
    }, [])]);

case 'disegni_tutti':   // per il catalogo: solo quelli con titolo o tag
    rispondi(200, ['disegni' => leggi_appunti(fn(PDO $pdo): array => con_tag($pdo->query("SELECT id, livello, tipo, colore, punti, testo, titolo, tag, modificata
        FROM disegni WHERE titolo <> '' OR tag <> '[]' ORDER BY modificata DESC")->fetchAll(PDO::FETCH_ASSOC)), [])]);

case 'disegno_salva':
    $in = corpo();
    $tipo = in_array($in['tipo'] ?? '', TIPI_DISEGNO, true) ? $in['tipo'] : rispondi(400, ['errore' => 'tipo di disegno sconosciuto']);
    $punti = $in['punti'] ?? null;
    if (!is_array($punti) || count($punti) < 1 || count($punti) > 5000) {
        rispondi(400, ['errore' => 'punti non validi']);
    }
    $puliti = [];
    foreach ($punti as $p) {
        if (!is_array($p) || count($p) !== 2 || !is_numeric($p[0]) || !is_numeric($p[1])) {
            rispondi(400, ['errore' => 'punti non validi']);
        }
        $puliti[] = [round(max(-64, min(1100, (float)$p[0])), 2), round(max(-64, min(1100, (float)$p[1])), 2)];
    }
    $campi = [intero($in['livello'] ?? null, 0, 5), $tipo,
        in_array($in['colore'] ?? '', COLORI, true) ? $in['colore'] : 'rosso',
        intero($in['spessore'] ?? 2, 1, 8), json_encode($puliti),
        testo($in['testo'] ?? '', 200, 'testo'), testo($in['titolo'] ?? '', 120, 'titolo'), tag($in['tag'] ?? [])];
    $pdo = db();
    if (!empty($in['id'])) {
        $id = intero($in['id'], 1, PHP_INT_MAX);
        $st = $pdo->prepare('UPDATE disegni SET livello=?, tipo=?, colore=?, spessore=?, punti=?, testo=?, titolo=?, tag=?, modificata=? WHERE id=?');
        $st->execute([...$campi, $adesso, $id]);
        if ($st->rowCount() === 0) {
            rispondi(404, ['errore' => "il disegno n. $id non c'è più (eliminato altrove?)", 'sparito' => true]);
        }
    } else {
        $st = $pdo->prepare('INSERT INTO disegni (livello, tipo, colore, spessore, punti, testo, titolo, tag, creata, modificata) VALUES (?,?,?,?,?,?,?,?,?,?)');
        $st->execute([...$campi, $adesso, $adesso]);
        $id = (int)$pdo->lastInsertId();
    }
    rispondi(200, ['id' => $id]);

case 'disegno_elimina':
    $in = corpo();
    $st = db()->prepare('DELETE FROM disegni WHERE id=?');
    $st->execute([intero($in['id'] ?? null, 1, PHP_INT_MAX)]);
    rispondi(200, ['eliminati' => $st->rowCount()]);

// ------------------------------------------------------------------ spunte manuali
// le spunte stanno qui e non nella cronaca: quando il cronista unisce una partita in un'altra le sue
// spunte restano dove sono, e valgono per la partita viva in cui e' confluita (anche a catena)
case 'spunte':
    $ids = gruppo_letto(intero($_GET['partita'] ?? 0, 0, PHP_INT_MAX))[1];
    // la stessa spunta in due partite unite: una sola, con la data piu' vecchia
    rispondi(200, ['spunte' => leggi_appunti(function (PDO $pdo) use ($ids): array {
        $st = $pdo->prepare('SELECT tipo, chiave, MIN(reale) AS reale FROM spunte WHERE partita IN ('
            . implode(',', array_fill(0, count($ids), '?')) . ') GROUP BY tipo, chiave ORDER BY tipo, chiave');
        $st->execute($ids);
        return $st->fetchAll(PDO::FETCH_ASSOC);
    }, [])]);

case 'spunta':
    $in = corpo();
    $tipo = in_array($in['tipo'] ?? '', ['passo', 'traguardo'], true) ? $in['tipo'] : rispondi(400, ['errore' => 'tipo non valido']);
    $partita = intero($in['partita'] ?? null, 1, PHP_INT_MAX);   // senza una partita la spunta resterebbe orfana
    $chiave = testo($in['chiave'] ?? '', 120, 'chiave');
    if (!preg_match('~^[a-z0-9_]+(/[a-z0-9_]+)?$~', $chiave)) {
        rispondi(400, ['errore' => 'chiave non valida']);
    }
    // si scrive sulla partita viva; si toglie da lei e da tutte quelle unite in lei, altrimenti una
    // spunta nata in una partita poi unita resterebbe accesa per sempre
    [$viva, $ids] = gruppo_letto($partita);
    if (!empty($in['valore'])) {
        // solo su una partita che c'e': una spunta su un numero inventato resterebbe orfana per sempre
        try {
            $cr = cronaca();
            $st = $cr && colonne($cr, 'partite') ? $cr->prepare('SELECT 1 FROM partite WHERE id = ?') : null;
            $st?->execute([$viva]);
            $esiste = $st && $st->fetchColumn() !== false;
        } catch (PDOException $e) {
            guasto_cronaca($e);
        }
        if (!$esiste) {
            rispondi(400, ['errore' => "la partita n. $partita non esiste"]);
        }
        $st = db()->prepare('INSERT OR REPLACE INTO spunte (tipo, partita, chiave, reale) VALUES (?,?,?,?)');
        $st->execute([$tipo, $viva, $chiave, $adesso]);
    } else {
        $st = db()->prepare('DELETE FROM spunte WHERE tipo=? AND chiave=? AND partita IN ('
            . implode(',', array_fill(0, count($ids), '?')) . ')');
        $st->execute([$tipo, $chiave, ...$ids]);
    }
    rispondi(200, ['ok' => true]);

// ------------------------------------------------------------------ partite e richieste
// partite: quelle vive con impronta e numero di eventi e traguardi (la piu' recente per prima, come in
// cronaca), quelle unite, e le ultime 30 richieste con l'esito che il cronista ha registrato (null = in attesa)
// e, per "dividi", testo e data dell'evento (null se non si trova): il diario non mostra i numeri degli eventi
case 'partite':
    $richieste = leggi_appunti(fn(PDO $pdo): array => $pdo->query('SELECT id, azione, partita, altra, evento, creata
        FROM richieste_partite ORDER BY id DESC LIMIT 30')->fetchAll(PDO::FETCH_ASSOC), []);
    $risposta = ['partite' => [], 'unite' => [], 'richieste' => []];
    $esiti = $da_dividere = [];
    try {
        $cr = cronaca();
        if ($cr && colonne($cr, 'partite')) {       // senza la tabella (il cronista la sta creando): niente partite
            $unite = con_unite($cr);
            $conta = fn(string $tabella): array =>
                $cr->query("SELECT partita, COUNT(*) FROM $tabella GROUP BY partita")->fetchAll(PDO::FETCH_KEY_PAIR);
            $eventi = $conta('eventi');
            $traguardi = $conta('traguardi');
            $sql = 'SELECT id, avatar, inizio, ultimo, '
                . (in_array('impronta', colonne($cr, 'partite'), true) ? 'impronta' : 'NULL AS impronta')
                . ' FROM partite' . ($unite ? ' WHERE unita_in IS NULL' : '') . ' ORDER BY ultimo DESC, id DESC';
            foreach ($cr->query($sql)->fetchAll(PDO::FETCH_ASSOC) as $p) {
                $imp = is_string($p['impronta']) ? json_decode($p['impronta'], true) : null;
                $p['impronta'] = is_array($imp) && $imp && !array_is_list($imp) ? $imp : null;   // un oggetto, o niente
                $p['eventi'] = (int)($eventi[$p['id']] ?? 0);
                $p['traguardi'] = (int)($traguardi[$p['id']] ?? 0);
                $risposta['partite'][] = $p;
            }
            if ($unite) {
                $risposta['unite'] = $cr->query('SELECT id, avatar, unita_in FROM partite WHERE unita_in IS NOT NULL ORDER BY id')
                    ->fetchAll(PDO::FETCH_ASSOC);
            }
            $esiti = eseguite($cr, array_column($richieste, 'id'));
            $ids = array_values(array_unique(array_filter(array_map('intval', array_column($richieste, 'evento')))));
            if ($ids) {
                $st = $cr->prepare('SELECT id, testo, reale FROM eventi WHERE id IN (' . implode(',', array_fill(0, count($ids), '?')) . ')');
                $st->execute($ids);
                foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $e) {
                    $da_dividere[(int)$e['id']] = $e;
                }
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    foreach ($richieste as $r) {
        $e = $esiti[(int)$r['id']] ?? null;
        $ev = $r['evento'] !== null ? ($da_dividere[(int)$r['evento']] ?? null) : null;
        $risposta['richieste'][] = $r + ['esito' => $e['esito'] ?? null, 'dettaglio' => (string)($e['dettaglio'] ?? ''),
            'eseguita' => $e['eseguita'] ?? null, 'partita_nuova' => isset($e['partita_nuova']) ? (int)$e['partita_nuova'] : null,
            'evento_testo' => $ev['testo'] ?? null, 'evento_reale' => $ev['reale'] ?? null];
    }
    rispondi(200, $risposta);

// una richiesta per il cronista: {azione: nuova|unisci|dividi, partita, altra (unisci), evento (dividi)}.
// Qui si controlla quel che si puo' in sola lettura; il cronista ricontrolla tutto quando la applica.
case 'partita_richiesta':
    $in = corpo();
    $cosa = $in['azione'] ?? null;
    if (!in_array($cosa, ['nuova', 'unisci', 'dividi'], true)) {
        rispondi(400, ['errore' => 'azione non valida']);
    }
    $partita = id_valido($in['partita'] ?? null, 'partita');
    $altra = $cosa === 'unisci' ? id_valido($in['altra'] ?? null, 'altra') : nessuno($in, 'altra');
    $evento = $cosa === 'dividi' ? id_valido($in['evento'] ?? null, 'evento') : nessuno($in, 'evento');
    try {
        $cr = cronaca();
        $partite = [];   // id => unita_in (null se viva), dalla piu' recente
        if ($cr && colonne($cr, 'partite')) {
            $partite = $cr->query('SELECT id, ' . (con_unite($cr) ? 'unita_in' : 'NULL') . ' FROM partite ORDER BY ultimo DESC, id DESC')
                ->fetchAll(PDO::FETCH_KEY_PAIR);
        }
        foreach (array_filter([$partita, $altra]) as $p) {
            if (!array_key_exists($p, $partite)) {
                rispondi(400, ['errore' => "la partita n. $p non esiste"]);
            }
            if ($partite[$p] !== null) {
                rispondi(400, ['errore' => "la partita n. $p è già stata unita alla n. " . gruppo($cr, $p)[0]]);
            }
        }
        $vive = array_keys(array_filter($partite, fn($u) => $u === null));
        if ($cosa === 'nuova' && $partita !== $vive[0]) {
            rispondi(400, ['errore' => "«da adesso è una partita nuova» vale solo per la partita più recente (la n. {$vive[0]})"]);
        }
        if ($cosa === 'unisci' && $altra === $partita) {
            rispondi(400, ['errore' => 'una partita non si può unire a sé stessa']);
        }
        if ($cosa === 'dividi') {
            $st = $cr->prepare('SELECT partita FROM eventi WHERE id = ?');
            $st->execute([$evento]);
            $di = $st->fetchColumn();
            if ($di === false) {
                rispondi(400, ['errore' => "l'evento n. $evento non esiste"]);
            }
            if ((int)$di !== $partita) {
                rispondi(400, ['errore' => "l'evento n. $evento non è della partita n. $partita"]);
            }
            $st = $cr->prepare('SELECT MIN(id) FROM eventi WHERE partita = ?');
            $st->execute([$partita]);
            if ((int)$st->fetchColumn() === $evento) {
                rispondi(400, ['errore' => 'dal primo evento non si divide: la partita resterebbe vuota']);
            }
        }
        // una richiesta uguale ancora da applicare basta (doppio clic, due schede); BEGIN IMMEDIATE:
        // due richieste simultanee non passano entrambe il controllo
        $pdo = db();
        $pdo->exec('BEGIN IMMEDIATE');
        $st = $pdo->prepare('SELECT id FROM richieste_partite WHERE azione = ? AND partita = ? AND altra IS ? AND evento IS ? ORDER BY id');
        $st->execute([$cosa, $partita, $altra, $evento]);
        $uguali = array_map('intval', $st->fetchAll(PDO::FETCH_COLUMN));
        $fatte = eseguite($cr, $uguali);
        foreach ($uguali as $u) {
            if (!isset($fatte[$u])) {
                $pdo->exec('ROLLBACK');
                rispondi(409, ['errore' => "una richiesta uguale (n. $u) aspetta già di essere applicata", 'id' => $u]);
            }
        }
        // l'id viene dopo ogni richiesta registrata qui e ogni esito del cronista: se appunti.sqlite viene
        // ricreato o torna a una copia vecchia, AUTOINCREMENT ripartirebbe da id gia' eseguiti, e il cronista
        // salterebbe la richiesta nuova mentre il pannello le attribuirebbe l'esito di un'altra
        $id = 1 + max((int)$pdo->query('SELECT MAX(id) FROM richieste_partite')->fetchColumn(),
            $cr && colonne($cr, 'richieste_eseguite') ? (int)$cr->query('SELECT MAX(id) FROM richieste_eseguite')->fetchColumn() : 0);
        $st = $pdo->prepare('INSERT INTO richieste_partite (id, azione, partita, altra, evento, creata) VALUES (?,?,?,?,?,?)');
        $st->execute([$id, $cosa, $partita, $altra, $evento, $adesso]);
        $pdo->exec('COMMIT');
    } catch (PDOException $e) {
        appunti_guasti('cronaca o appunti momentaneamente illeggibili: riprovate fra poco', $e);
    }
    rispondi(200, ['id' => $id]);

// ------------------------------------------------------------------ dal vivo
// vivo: lo stato che scrive il gioco (la ScummVM di scummvm-it) senza l'inventario: {attivo (scritto da
// meno di 20 s), eta, stato, provviste (provviste()), scheda (scheda_compagnia(): per ogni membro attributi, stato, peso
// portato e massimo, indossati per posto, reagenti), cronaca (cronaca_per_avvisi(): sessione aperta, inizio e ultimo
// punto salvato, o null)}; {attivo: false} senza stato
// se_dopo=VERSIONE (la 'versione' della risposta precedente): se vivo.json non e' cambiato da allora la risposta e'
// solo {invariato: true, attivo, eta, versione}, senza leggere il file ne' la cronaca (la Mappa chiede ogni 1,5 s).
// 'versione' e' null finche' il file e' stato scritto in questo stesso secondo (un'altra scrittura nello stesso secondo
// non cambierebbe la data): allora il giro dopo riceve tutto
case 'vivo':
    // scritto dal gioco (la ScummVM di scummvm-it); l'eta' dice se e' in corso
    clearstatcache(true, STATO_VIVO);
    $info = is_readable(STATO_VIVO) ? @stat(STATO_VIVO) : false;
    if ($info === false) {
        rispondi(200, ['attivo' => false]);
    }
    $eta = time() - (int)$info['mtime'];
    $versione = $eta >= 1 ? $info['mtime'] . '-' . $info['size'] . '-' . $info['ino'] : null;
    if ($versione !== null && ($_GET['se_dopo'] ?? '') === $versione) {
        rispondi(200, ['invariato' => true, 'attivo' => $eta < 20, 'eta' => $eta, 'versione' => $versione]);
    }
    $grezzo = (string)@file_get_contents(STATO_VIVO);
    $stato = json_decode($grezzo, true);
    if (!is_array($stato) && $grezzo !== '' && !mb_check_encoding($grezzo, 'UTF-8')) {
        // un nome scritto in Latin-1 (Ren\xe9) e non in UTF-8: lo si converte invece di spegnere lo stato dal vivo
        $stato = json_decode(mb_convert_encoding($grezzo, 'UTF-8', 'ISO-8859-1'), true);
    }
    if (!is_array($stato)) {                      // scrittura a meta': riprova al giro dopo
        rispondi(200, ['attivo' => false, 'riprova' => true]);
    }
    // F5.4: le provviste (proposta 12) si contano qui, perche' l'inventario non esce; i flag dei PNG restano (la
    // Sfera delle Lune spiegata guarda il bit 0x20 di Lord British, proposta 6: sono 512 caratteri)
    $provviste = provviste($stato);
    // la regola del cronista (cronista.py, prima di scegliere la partita): una tabella delle pietre lunari tutta a zero
    // senza pietre lunari (73) nell'inventario e' una lettura non ancora valida (durante un caricamento);
    // con le pietre nello zaino, invece, vuol dire che le portate tutte con voi. Va decisa qui, perche' l'inventario
    // non esce
    if (isset($stato['pietre']) && is_array($stato['pietre']) && $stato['pietre']
        && array_reduce($stato['pietre'], fn($tutte, $q) => $tutte && is_array($q) && !array_filter($q), true)) {
        $con_pietre = false;
        foreach (is_array($stato['inventario'] ?? null) ? $stato['inventario'] : [] as $o) {
            $con_pietre = $con_pietre || (is_array($o) && (int)($o[0] ?? -1) === 73);
        }
        if (!$con_pietre) {
            $stato['pietre'] = null;
        }
    }
    // F5.6B: la scheda della compagnia (proposta 19: peso, indossati per posto, reagenti di ognuno) e, per gli avvisi
    // (proposta 25), la sessione aperta e l'ultimo punto salvato dalla cronaca; anche questi senza l'inventario intero
    $scheda = scheda_compagnia($stato);
    unset($stato['inventario']);                  // al sito basta la parte visibile
    rispondi(200, ['attivo' => $eta < 20, 'eta' => $eta, 'versione' => $versione, 'stato' => $stato, 'provviste' => $provviste,
        'scheda' => $scheda, 'cronaca' => cronaca_per_avvisi()]);

// il rotolo della Mappa (F5.4): le ultime righe della cronaca della partita giocata per ultima (o di 'partita'), in
// ordine, senza traguardi, passi e memoria. 'ultimi' (1-200, di serie 30) dice quante; con 'dopo' solo quelle nuove
// (al piu' 'ultimi', le piu' recenti). 'altri' dice se prima di quelle mandate ce ne sono altre. Senza cronaca, liste
// vuote; una partita unita si legge in quella viva in cui e' confluita, che torna come 'partita' (e 'dopo' non vale)
case 'cronaca_righe':
    $ultimi = intero($_GET['ultimi'] ?? 30, 1, 200);
    $dopo = isset($_GET['dopo']) ? intero($_GET['dopo'], 0, PHP_INT_MAX) : 0;
    try {
        $pdo = cronaca();
        if (!$pdo || !colonne($pdo, 'partite') || !colonne($pdo, 'eventi')) {
            rispondi(200, ['partita' => 0, 'eventi' => [], 'altri' => false]);
        }
        $chiesta = isset($_GET['partita']) ? intero($_GET['partita'], 1, PHP_INT_MAX) : 0;
        if ($chiesta) {
            $partita = gruppo($pdo, $chiesta)[0];
            if ($partita !== $chiesta) {
                $dopo = 0;
            }
        } else {
            $partita = (int)$pdo->query('SELECT id FROM partite' . (con_unite($pdo) ? ' WHERE unita_in IS NULL' : '')
                . ' ORDER BY ultimo DESC, id DESC LIMIT 1')->fetchColumn();
        }
        $st = $pdo->prepare('SELECT id, reale, gioco, tipo, testo, x, y, z, rif FROM eventi WHERE partita = ? AND id > ?'
            . senza_annullate($pdo) . ' ORDER BY id DESC LIMIT ' . ($ultimi + 1));
        $st->execute([$partita, $dopo]);
        $eventi = $st->fetchAll(PDO::FETCH_ASSOC);
        $altri = count($eventi) > $ultimi;
        rispondi(200, ['partita' => $partita, 'eventi' => array_reverse($altri ? array_slice($eventi, 0, $ultimi) : $eventi),
            'altri' => $altri]);
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }

// ------------------------------------------------------------------ cronaca (sola lettura)
// cronaca: partite, eventi della partita, traguardi, passi, statistiche, oggetti chiave. Senza 'partita' vale la
// partita giocata per ultima. 'dopo' salta gli eventi gia' ricevuti; 'limite' ne manda al massimo
// tanti (i primi dopo 'dopo') e 'altri' dice se ne restano. cronaca_sintesi: lo stesso senza eventi.
// 'evento' (senza 'partita'): la partita e' quella della riga del diario con quell'id (diario.php#evento=ID, i segni
// del karma degli Annali); se la riga non c'e' piu', la partita giocata per ultima.
case 'cronaca':
case 'cronaca_sintesi':
    $conEventi = $azione === 'cronaca';
    $dopo = isset($_GET['dopo']) ? intero($_GET['dopo'], 0, PHP_INT_MAX) : 0;
    // al piu' 5000 righe per volta anche senza 'limite' (le pagine chiedono a pezzi; 'altri' dice se ne restano)
    $limite = isset($_GET['limite']) ? intero($_GET['limite'], 1, 5000) : 5000;
    $vuota = ['partite' => [], 'partita' => 0, 'traguardi' => [], 'passi' => [], 'stat' => [], 'oggetti' => [],
        'avanzamento' => (object)[], 'traguardi_carriera' => [], 'tempo_non_visto' => false, 'aiuti' => ['si' => false, 'dal' => null]];
    if ($conEventi) {
        $vuota += ['eventi' => [], 'altri' => false];
    }
    try {
        $pdo = cronaca();
        if (!$pdo || !colonne($pdo, 'partite') || !colonne($pdo, 'eventi')) {
            rispondi(200, $vuota);
        }
        // la partita attiva e' quella con l'ultimo segnale piu' recente, non per forza l'ultima creata;
        // le partite unite in un'altra non si elencano (una cronaca vecchia non ne ha)
        $partite = $pdo->query('SELECT id, avatar, inizio, ultimo FROM partite' . (con_unite($pdo) ? ' WHERE unita_in IS NULL' : '')
            . ' ORDER BY ultimo DESC, id DESC')->fetchAll(PDO::FETCH_ASSOC);
        $chiesta = isset($_GET['partita']) ? intero($_GET['partita'], 1, PHP_INT_MAX) : 0;
        if (!$chiesta && isset($_GET['evento'])) {
            $st = $pdo->prepare('SELECT partita FROM eventi WHERE id = ?');
            $st->execute([intero($_GET['evento'], 1, PHP_INT_MAX)]);
            $chiesta = max(0, (int)($st->fetchColumn() ?: 0));
        }
        // una partita unita si legge in quella viva in cui e' confluita, che torna come 'partita';
        // gli eventi gia' ricevuti erano di un'altra partita, quindi 'dopo' non vale piu'
        $partita = $chiesta ? gruppo($pdo, $chiesta)[0] : (int)($partite[0]['id'] ?? 0);
        if ($chiesta && $partita !== $chiesta) {
            $dopo = 0;
        }
        $risposta = ['partite' => $partite, 'partita' => $partita];
        if ($conEventi) {
            $st = $pdo->prepare('SELECT id, reale, gioco, tipo, testo, x, y, z, rif FROM eventi WHERE partita = ? AND id > ? ORDER BY id'
                . ($limite ? ' LIMIT ' . ($limite + 1) : ''));
            $st->execute([$partita, $dopo]);
            $eventi = $st->fetchAll(PDO::FETCH_ASSOC);
            $altri = $limite !== null && count($eventi) > $limite;
            $risposta += ['eventi' => $altri ? array_slice($eventi, 0, $limite) : $eventi, 'altri' => $altri];
            // onda 3: le righe annullate della partita (eventi.annullata: raccontano un tratto di gioco cancellato da un
            // caricamento), tutte, anche quelle gia' mandate: il cronista ricalcola il segno quando l'albero dei rami
            // cambia. Una cronaca di prima non ha la colonna, e il campo manca
            if (in_array('annullata', colonne($pdo, 'eventi'), true)) {
                $st = $pdo->prepare('SELECT id FROM eventi WHERE partita = ? AND annullata = 1 ORDER BY id');
                $st->execute([$partita]);
                $risposta['annullate'] = array_map('intval', $st->fetchAll(PDO::FETCH_COLUMN));
            }
        }
        // 'ereditato': la sua riga del diario dice «già compiuto prima del diario». Il cronista l'ha trovato
        // gia' vero al primo stato di una partita che non aveva visto cominciare (un salvataggio avanzato,
        // «da adesso è una partita nuova», «dividi da qui»): non e' uno sblocco appena avvenuto
        $st = $pdo->prepare("SELECT DISTINCT rif FROM eventi WHERE partita = ? AND tipo = 'traguardo' AND rif IS NOT NULL AND testo LIKE ?");
        $st->execute([$partita, '%' . GIA_COMPIUTO]);
        $ereditati = array_flip($st->fetchAll(PDO::FETCH_COLUMN));
        // F5.6: 'aiuti' 1 se il traguardo e' scattato con la partita gia' «con aiuti» (D6a, colonna del cronista; una
        // cronaca di prima non l'ha: null, e la pagina confronta l'istante con quello del primo aiuto)
        $con_aiuti = in_array('aiuti', colonne($pdo, 'traguardi'), true) ? 'aiuti' : 'NULL AS aiuti';
        $st = $pdo->prepare("SELECT traguardo, reale, gioco, $con_aiuti FROM traguardi WHERE partita = ?");
        $st->execute([$partita]);
        $risposta['traguardi'] = array_map(fn(array $t): array => ['aiuti' => $t['aiuti'] === null ? null : (int)$t['aiuti']] + $t
            + ['ereditato' => isset($ereditati[$t['traguardo']])], $st->fetchAll(PDO::FETCH_ASSOC));
        // onda 2: 'escluso' 1 per un passo chiuso da un'altra strada (escluso_se del catalogo; 0 in una cronaca di prima)
        $escluso = in_array('escluso', colonne($pdo, 'passi'), true) ? 'escluso' : '0 AS escluso';
        $st = $pdo->prepare("SELECT quest, passo, reale, gioco, $escluso FROM passi WHERE partita = ?");
        $st->execute([$partita]);
        $risposta['passi'] = array_map(fn(array $p): array => ['escluso' => (int)$p['escluso']] + $p, $st->fetchAll(PDO::FETCH_ASSOC));
        $st = $pdo->prepare("SELECT valore FROM memoria WHERE partita = ? AND chiave = 'stat'");
        $st->execute([$partita]);
        $risposta['stat'] = json_decode((string)($st->fetchColumn() ?: '{}'), true) ?: [];
        // gli oggetti chiave (OGGETTI_CHIAVE del cronista: rune, Codex, libro di magia, pezzi di mappa...) posseduti
        // almeno una volta nella partita: la sala dei traguardi ci accende le rune delle virtu' (D15)
        $st = $pdo->prepare("SELECT valore FROM memoria WHERE partita = ? AND chiave = 'oggetti'");
        $st->execute([$partita]);
        $oggetti = json_decode((string)($st->fetchColumn() ?: '[]'), true);
        $risposta['oggetti'] = is_array($oggetti) ? array_values(array_map('intval', array_filter($oggetti, 'is_int'))) : [];
        // F5.2: l'avanzamento dei traguardi a soglia non ancora sbloccati ({id: [n, soglia]}), dalla memoria della
        // partita e, per quelli di carriera, dalla memoria della partita 0; e i traguardi di carriera (partita = 0),
        // che valgono per tutte le partite, con il segno 'ereditato' come gli altri
        $mem = memorie($pdo, array_values(array_unique([0, $partita])), ['avanzamento', 'tempo_non_visto']);
        $risposta['avanzamento'] = (object)(avanzamenti($mem[$partita]['avanzamento'] ?? null) + avanzamenti($mem[0]['avanzamento'] ?? null));
        // tratti di gioco che il diario non ha visto (partita presa a meta', nata da «nuova» o «dividi», salvataggio
        // caricato molto piu' avanti): i traguardi «senza mai» e «in meno di» non si possono piu' dare (cronista.py)
        $tnv = $mem[$partita]['tempo_non_visto'] ?? null;
        $risposta['tempo_non_visto'] = is_array($tnv) && count($tnv) > 0;
        // F5.6: gli aiuti della partita (D6a, l'impronta che scrive il cronista): i traguardi sbloccati da allora
        // portano il segno «con aiuti»
        $risposta['aiuti'] = aiuti_di($pdo, $partita);
        $st = $pdo->query("SELECT DISTINCT rif FROM eventi WHERE tipo = 'traguardo' AND rif IS NOT NULL AND testo LIKE "
            . $pdo->quote('%' . GIA_COMPIUTO) . ' AND rif IN (SELECT traguardo FROM traguardi WHERE partita = 0)');
        $ereditati = array_flip($st->fetchAll(PDO::FETCH_COLUMN));
        $risposta['traguardi_carriera'] = array_map(fn(array $t): array => ['aiuti' => $t['aiuti'] === null ? null : (int)$t['aiuti']] + $t
            + ['ereditato' => isset($ereditati[$t['traguardo']])],
            $pdo->query("SELECT traguardo, reale, gioco, $con_aiuti FROM traguardi WHERE partita = 0")->fetchAll(PDO::FETCH_ASSOC));
    } catch (PDOException $e) {
        // tipicamente un journal lasciato da un cronista interrotto a meta' di un commit: una connessione
        // in sola lettura non puo' ripristinarlo, lo fa il cronista quando riparte. Le pagine riprovano.
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// ------------------------------------------------------------------ statistiche (sola lettura, F5.2)
// Le tabelle nuove della cronaca (sessioni, serie, calore, record, tracce) le scrive solo il cronista: qui si leggono,
// e una cronaca che non le ha ancora da' liste vuote. 'partita' = 0 e' la carriera (tutte le partite); senza
// 'partita' vale quella giocata per ultima. Una partita unita si legge nel gruppo della viva in cui e' confluita.

// il riassunto della pagina Statistiche: la memoria del cronista (contatori, avanzamento, uccisioni stimate,
// profondita', incantesimi, luoghi, conosciuti, oggetti chiave), traguardi e passi, impronta e karma, le sessioni in
// breve (numero, secondi, la piu' lunga; 'in_tabella', quante di quelle sono nella tabella delle sessioni, che non ha
// quelle di prima della F5.2) e le tendenze per le linee minime del colpo d'occhio; 'tabelle' dice quali tabelle nuove
// ci sono. 'giorni_iniziali': per una partita, i giorni in Britannia del suo primo stato (giorni_iniziali(); null se
// non si sanno, e nella carriera, dove 'stat.giorni' e' la somma dei giorni che ogni partita porta, giorni_vissuti()).
// F5.6: 'registro' dice da quando i conteggi del cubo valgono (registro_di(): stato assente, parziale o completo, dal,
// le sessioni senza registro), e ogni partita dell'elenco porta il suo; nella carriera 'senza_registro' ha i contatori
// della F5.2 delle partite giocate prima del registro
case 'statistiche':
    $risposta = ['partita' => 0, 'avatar' => null, 'impronta' => null, 'karma' => null, 'partite' => [],
        'stat' => (object)[], 'avanzamento' => (object)[], 'uccisioni_stimate' => (object)[], 'profondita' => (object)[],
        'incantesimi' => [], 'luoghi' => [], 'conosciuti' => [], 'oggetti' => [], 'traguardi' => [], 'traguardi_carriera' => [],
        'passi' => [], 'reazioni' => [], 'giorni_iniziali' => null, 'sessioni' => ['numero' => 0, 'secondi' => 0, 'piu_lunga' => null, 'in_tabella' => 0],
        'tendenze' => ['karma' => [], 'oro' => [], 'sessioni' => []],
        'tabelle' => ['sessioni' => false, 'serie' => false, 'calore' => false, 'record' => false, 'tracce' => false,
            'conteggi' => false, 'battaglie' => false, 'telemetria' => false, 'archivio' => false, 'rami' => false],
        'aiuti' => ['si' => false, 'dal' => null],
        'registro' => ['stato' => 'assente', 'parziale' => null, 'dal' => null, 'sessioni' => 0, 'senza' => []],
        'rami' => ['caricamenti' => 0, 'abbandonati' => 0, 'secondi_abbandonati' => 0],
        'metriche' => ['storia' => (object)[], 'vissuto' => (object)[]]];
    try {
        $cr = cronaca();
        $risposta['partita'] = $chiesta = partita_chiesta($cr);
        if (!$cr || !colonne($cr, 'partite')) {
            rispondi(200, $risposta);
        }
        [$viva, $ids] = ambito($cr, $chiesta);
        $risposta['partita'] = $viva;
        foreach (['sessioni', 'serie', 'calore', 'record', 'tracce', 'conteggi', 'battaglie', 'telemetria', 'rami'] as $t) {
            $risposta['tabelle'][$t] = (bool)colonne($cr, $t);
        }
        $risposta['tabelle']['archivio'] = (bool)colonne($cr, 'archivi_telemetria');
        $unite = con_unite($cr);
        $sql = 'SELECT id, avatar, inizio, ultimo, ' . (in_array('impronta', colonne($cr, 'partite'), true) ? 'impronta' : 'NULL AS impronta')
            . ' FROM partite' . ($unite ? ' WHERE unita_in IS NULL' : '') . ' ORDER BY ultimo DESC, id DESC';
        $vive = [];
        foreach ($cr->query($sql)->fetchAll(PDO::FETCH_ASSOC) as $p) {
            $imp = is_string($p['impronta']) ? json_decode($p['impronta'], true) : null;
            $p['id'] = (int)$p['id'];
            $p['impronta'] = is_array($imp) && $imp && !array_is_list($imp) ? $imp : null;
            $vive[] = $p;
        }
        $risposta['partite'] = $vive;
        if ($viva !== 0) {
            foreach ($vive as $p) {
                if ($p['id'] === $viva) {
                    $risposta['avatar'] = $p['avatar'];
                    $risposta['impronta'] = $p['impronta'];
                }
            }
        }
        // la memoria: della viva per una partita (il cronista, unendo, fonde le memorie in lei), di tutte per la carriera
        $mem = memorie($cr, $viva === 0 ? $ids : [$viva], MEMORIE_STATISTICHE);
        $avz = memorie($cr, [0], ['avanzamento'])[0]['avanzamento'] ?? null;   // i traguardi di carriera
        if ($viva === 0) {
            $luoghi = $conosciuti = $oggetti = $incantesimi = $reazioni = [];
            $uccisioni = $profondita = $avanzamento = [];
            foreach ($mem as $m) {
                $luoghi = [...$luoghi, ...lista_testi($m['luoghi'] ?? null)];
                $reazioni = [...$reazioni, ...lista_testi($m['reazioni'] ?? null)];
                $conosciuti = [...$conosciuti, ...lista_interi($m['conosciuti'] ?? null)];
                $oggetti = [...$oggetti, ...lista_interi($m['oggetti'] ?? null)];
                $incantesimi = [...$incantesimi, ...lista_interi($m['incantesimi'] ?? null)];
                foreach (mappa_numeri($m['uccisioni_stimate'] ?? null) as $k => $n) {
                    $uccisioni[$k] = ($uccisioni[$k] ?? 0) + $n;
                }
                foreach (mappa_numeri($m['profondita'] ?? null) as $k => $n) {
                    $profondita[$k] = max($profondita[$k] ?? $n, $n);
                }
                // di una soglia di partita la carriera mostra la partita piu' avanti
                foreach (avanzamenti($m['avanzamento'] ?? null) as $k => $ns) {
                    if (!isset($avanzamento[$k]) || $ns[0] > $avanzamento[$k][0]) {
                        $avanzamento[$k] = $ns;
                    }
                }
            }
            $luoghi = array_values(array_unique($luoghi));
            $conosciuti = array_values(array_unique($conosciuti));
            // le partite unite non hanno memoria (il cronista l'ha fusa nella viva): bastano le impronte delle vive
            $risposta['stat'] = (object)stat_carriera($mem, array_column($vive, 'impronta', 'id'), $luoghi, $conosciuti, $uccisioni);
            $risposta['luoghi'] = $luoghi;
            $risposta['conosciuti'] = $conosciuti;
            $risposta['oggetti'] = array_values(array_unique($oggetti));
            $risposta['incantesimi'] = array_values(array_unique($incantesimi));
            // le reazioni sentite in almeno una partita (la carriera: l'unione)
            $risposta['reazioni'] = array_values(array_unique($reazioni));
            $risposta['uccisioni_stimate'] = (object)$uccisioni;
            $risposta['profondita'] = (object)$profondita;
            $risposta['avanzamento'] = (object)(avanzamenti($avz) + $avanzamento);
        } else {
            $m = $mem[$viva] ?? [];
            $risposta['stat'] = (object)mappa_numeri($m['stat'] ?? null);
            $risposta['giorni_iniziali'] = giorni_iniziali($m, $risposta['impronta']);
            $risposta['luoghi'] = lista_testi($m['luoghi'] ?? null);
            $risposta['conosciuti'] = lista_interi($m['conosciuti'] ?? null);
            $risposta['oggetti'] = lista_interi($m['oggetti'] ?? null);
            $risposta['incantesimi'] = lista_interi($m['incantesimi'] ?? null);
            $risposta['reazioni'] = lista_testi($m['reazioni'] ?? null);
            $risposta['uccisioni_stimate'] = (object)mappa_numeri($m['uccisioni_stimate'] ?? null);
            $risposta['profondita'] = (object)mappa_numeri($m['profondita'] ?? null);
            $risposta['avanzamento'] = (object)(avanzamenti($m['avanzamento'] ?? null) + avanzamenti($avz));
            // il karma di adesso: l'ultimo della serie, o quello dell'ultimo stato che il cronista ricorda
            $karma = tendenza($cr, $ids, 'karma', 1);
            $prec = $m['prec'] ?? null;
            $risposta['karma'] = $karma ? $karma[0] : (is_array($prec) && is_int($prec['karma'] ?? null) ? $prec['karma'] : null);
            $risposta['tendenze']['karma'] = tendenza($cr, $ids, 'karma');
            $risposta['tendenze']['oro'] = tendenza($cr, $ids, 'oro');
        }
        if ($ids) {
            $in = segnaposti($ids);
            $st = $cr->prepare("SELECT DISTINCT traguardo FROM traguardi WHERE partita IN ($in) ORDER BY traguardo");
            $st->execute($ids);
            $risposta['traguardi'] = $st->fetchAll(PDO::FETCH_COLUMN);
            $st = $cr->prepare("SELECT DISTINCT quest || '/' || passo FROM passi WHERE partita IN ($in)");
            $st->execute($ids);
            $risposta['passi'] = $st->fetchAll(PDO::FETCH_COLUMN);
            if (campi($cr, 'sessioni', ['secondi'], ['id', 'partita', 'secondi'])) {
                $st = $cr->prepare("SELECT partita, COUNT(*), COALESCE(SUM(secondi), 0), MAX(secondi) FROM sessioni WHERE partita IN ($in) GROUP BY partita");
                $st->execute($ids);
                $n = $s = 0;
                $max = null;
                $conRighe = [];   // le partite vive che hanno righe (quelle rimaste sotto una partita unita sono della viva)
                foreach ($st->fetchAll(PDO::FETCH_NUM) as [$p, $np, $sp, $mp]) {
                    $n += (int)$np;
                    $s += (int)$sp;
                    $max = $mp === null ? $max : max($max ?? 0, (int)$mp);
                    $conRighe[gruppo($cr, (int)$p)[0]] = true;
                }
                $risposta['sessioni'] = ['numero' => $n, 'secondi' => $s, 'piu_lunga' => $max, 'in_tabella' => $n];
                // una partita senza righe e con sessioni contate dal cronista: sono tutte di prima della tabella (un
                // cronista di prima della F5.2). Valgono i contatori della sua memoria, come per una cronaca senza la
                // tabella; 'in_tabella' dice quante sessioni ha la tabella, quindi il calendario
                foreach ($mem as $pid => $m) {
                    $c = mappa_numeri($m['stat'] ?? null);
                    if (!isset($conRighe[$pid]) && ($c['sessioni'] ?? 0) > 0) {
                        $risposta['sessioni']['numero'] += (int)$c['sessioni'];
                        $risposta['sessioni']['secondi'] += (int)($c['secondi_di_gioco'] ?? 0);
                        if (($c['sessione_max'] ?? 0) > 0) {
                            $risposta['sessioni']['piu_lunga'] = max($risposta['sessioni']['piu_lunga'] ?? 0, (int)$c['sessione_max']);
                        }
                    }
                }
                $st = $cr->prepare("SELECT secondi FROM (SELECT id, secondi FROM sessioni WHERE partita IN ($in) ORDER BY id DESC LIMIT 40) ORDER BY id");
                $st->execute($ids);
                $risposta['tendenze']['sessioni'] = array_map('intval', $st->fetchAll(PDO::FETCH_COLUMN));
            }
        }
        if (!$risposta['tabelle']['sessioni']) {
            // una cronaca di prima di F5.2: i contatori del cronista (senza la sessione piu' lunga)
            $s = (array)$risposta['stat'];
            $risposta['sessioni'] = ['numero' => (int)($s['sessioni'] ?? 0), 'secondi' => (int)($s['secondi_di_gioco'] ?? 0),
                'piu_lunga' => isset($s['sessione_max']) ? (int)$s['sessione_max'] : null, 'in_tabella' => 0];
        }
        $risposta['traguardi_carriera'] = $cr->query('SELECT traguardo FROM traguardi WHERE partita = 0 ORDER BY traguardo')
            ->fetchAll(PDO::FETCH_COLUMN);
        // F5.6: le metriche del cubo che la cronaca ha, con i loro totali nelle due letture, gli aiuti della partita, se il registro l'ha seguita tutta e i rami abbandonati
        foreach (LETTURE as $l) {
            $risposta['metriche'][$l] = (object)metriche_presenti($cr, $ids, $l);
        }
        // il registro degli eventi (registro_di()): per ogni partita viva il suo stato e da quando c'e'; per una partita
        // anche le sessioni senza registro; per la carriera lo stato d'insieme e i contatori della F5.2 delle partite
        // giocate senza registro (senza_registro()), che la pagina aggiunge ai conteggi del cubo
        $registri = [];
        foreach ($risposta['partite'] as $i => $p) {
            $g = $viva !== 0 && $p['id'] === $viva ? $ids : gruppo($cr, $p['id'])[1];
            $registri[$p['id']] = registro_di($cr, $g ?: [$p['id']]);
            $risposta['partite'][$i]['registro'] = ['stato' => $registri[$p['id']]['stato'], 'dal' => $registri[$p['id']]['dal']];
        }
        if ($viva !== 0) {
            $risposta['aiuti'] = aiuti_di($cr, $viva);
            $reg = $registri[$viva] ?? registro_di($cr, $ids);
            $risposta['registro'] = ['stato' => $reg['stato'], 'parziale' => $reg['parziale'], 'dal' => $reg['dal'],
                'sessioni' => $reg['motore'], 'senza' => array_keys(array_filter($reg['sessioni'], fn($v) => !$v))];
        } else {
            $stati = array_unique(array_column($registri, 'stato'));
            $assenti = array_keys(array_filter($registri, fn($x) => $x['stato'] === 'assente'));
            $date = array_filter(array_column($registri, 'dal'));
            $risposta['registro'] = ['stato' => !$stati ? 'assente' : (count($stati) === 1 ? $stati[0] : 'parziale'),
                'parziale' => count($stati) > 1 || in_array('parziale', $stati, true), 'dal' => $date ? min($date) : null,
                'sessioni' => array_sum(array_column($registri, 'motore')), 'senza' => []];
            $risposta['senza_registro'] = senza_registro($cr, $assenti);
        }
        if ($ids && campi($cr, 'rami', ['id'], ['partita', 'abbandonato'])) {
            $ci = colonne($cr, 'rami');
            $dur = in_array('reale_inizio', $ci, true) && in_array('reale_fine', $ci, true)
                ? 'SUM(CASE WHEN abbandonato = 1 THEN MAX(0, (julianday(reale_fine) - julianday(reale_inizio)) * 86400) ELSE 0 END)' : '0';
            $car = in_array('origine', $ci, true) ? "SUM(CASE WHEN origine IN ('caricamento', 'ritorno') THEN 1 ELSE 0 END)" : 'COUNT(*)';
            $st = $cr->prepare("SELECT $car, SUM(CASE WHEN abbandonato > 0 THEN 1 ELSE 0 END), $dur FROM rami WHERE partita IN (" . segnaposti($ids) . ')');
            $st->execute($ids);
            [$c, $a, $d] = $st->fetch(PDO::FETCH_NUM);
            $risposta['rami'] = ['caricamenti' => (int)$c, 'abbandonati' => (int)$a, 'secondi_abbandonati' => (int)round((float)$d)];
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// ------------------------------------------------------------------ reazioni (sola lettura, F6.2)
// Le reazioni sentite da una partita (il mondo si accorge di te, PROGETTO_F6.md §3.3): gli id della memoria 'reazioni'
// del cronista, che tiene anche quelle portate da un caricamento senza riga di diario, e per quelle con la riga
// ('reazione', rif l'id) quando e dove l'Avatar le ha sentite (la prima riga: id, reale, gioco, x, y, z). Senza
// 'partita' vale quella giocata per ultima; una partita unita si legge nella viva in cui e' confluita. La pagina
// Personaggi la chiede accanto ad azione=personaggi, per «Ti ha parlato di…»; testi e nomi stanno in dati/reazioni.json.
case 'reazioni':
    $risposta = ['partita' => 0, 'reazioni' => []];
    try {
        $cr = cronaca();
        $chiesta = partita_chiesta($cr);
        if (!$cr || !$chiesta || !colonne($cr, 'eventi')) {
            rispondi(200, $risposta);
        }
        $partita = gruppo($cr, $chiesta)[0];
        $risposta['partita'] = $partita;
        $ids = lista_testi((memorie($cr, [$partita], ['reazioni'])[$partita] ?? [])['reazioni'] ?? null);
        // la prima riga di ogni reazione (SQLite: le colonne nude di un MIN() sono quelle della sua riga)
        $st = $cr->prepare("SELECT rif, MIN(id) AS id, reale, gioco, x, y, z FROM eventi WHERE partita = ? AND tipo = 'reazione'"
            . ' AND rif IS NOT NULL' . senza_annullate($cr) . ' GROUP BY rif ORDER BY MIN(id)');
        $st->execute([$partita]);
        $righe = [];
        foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
            $righe[(string)$r['rif']] = $r;
        }
        foreach (array_values(array_unique([...array_keys($righe), ...$ids])) as $k) {
            $r = $righe[$k] ?? null;
            $risposta['reazioni'][] = ['id' => (string)$k, 'evento' => $r ? (int)$r['id'] : null,
                'reale' => $r['reale'] ?? null, 'gioco' => $r['gioco'] ?? null,
                'x' => isset($r['x']) ? (int)$r['x'] : null, 'y' => isset($r['y']) ? (int)$r['y'] : null,
                'z' => isset($r['z']) ? (int)$r['z'] : null];
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// le sessioni (per il calendario, l'orologio e le barre del Tempo), dalla piu' vecchia. F5.6: per una partita ogni
// sessione dice se il registro degli eventi c'era ('registro' 1, o 0: i suoi conteggi non sono misurati; registro_di())
case 'sessioni':
    $risposta = ['sessioni' => []];
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $c = $cr ? campi($cr, 'sessioni', ['id', 'partita', 'inizio', 'fine', 'secondi', 'gioco_inizio', 'gioco_fine', 'minuti_gioco'],
            ['id', 'partita', 'inizio']) : null;
        if ($c && $ids) {
            $reg = $viva !== 0 ? registro_di($cr, $ids)['sessioni'] : [];
            $st = $cr->prepare("SELECT $c FROM sessioni WHERE partita IN (" . segnaposti($ids) . ') ORDER BY inizio, id LIMIT 20000');
            $st->execute($ids);
            foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $s) {
                foreach (['id', 'partita', 'secondi', 'minuti_gioco'] as $k) {
                    $s[$k] = (int)$s[$k];
                }
                if ($viva !== 0) {
                    $s['registro'] = $reg[$s['id']] ?? 0;
                }
                $risposta['sessioni'][] = $s;
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// una serie nel tempo (solo i cambiamenti): metrica della lista chiusa, chiave (il numero dell'attore per livello ed
// esperienza) facoltativa; al piu' le ultime 50000 righe, in ordine di tempo
case 'serie':
    $metrica = $_GET['metrica'] ?? '';
    if (!in_array($metrica, METRICHE_SERIE, true)) {
        rispondi(400, ['errore' => 'metrica non valida']);
    }
    $chiave = isset($_GET['chiave']) ? (string)intero($_GET['chiave'], 0, 65535) : null;
    $risposta = ['serie' => []];
    try {
        $cr = cronaca();
        [, $ids] = ambito($cr, partita_chiesta($cr));
        $c = $cr ? campi($cr, 'serie', ['partita', 'sessione', 'reale', 'gioco', 'chiave', 'valore'], ['partita', 'reale', 'metrica', 'valore']) : null;
        if ($c && $ids) {
            $par = [...$ids, $metrica];
            $filtro = '';
            if ($chiave !== null) {
                $filtro = ' AND chiave = ?';
                $par[] = $chiave;
            }
            $st = $cr->prepare("SELECT * FROM (SELECT $c, rowid AS r FROM serie WHERE partita IN (" . segnaposti($ids)
                . ") AND metrica = ?$filtro ORDER BY reale DESC, r DESC LIMIT 50000) ORDER BY reale, r");
            $st->execute($par);
            foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
                $risposta['serie'][] = ['partita' => (int)$r['partita'], 'sessione' => $r['sessione'] === null ? null : (int)$r['sessione'],
                    'reale' => $r['reale'], 'gioco' => $r['gioco'], 'chiave' => (string)($r['chiave'] ?? ''), 'valore' => (int)$r['valore']];
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// la mappa di calore di un livello: celle di 8x8 caselle [cx, cy, valore] (sommate sulle partite del gruppo o della
// carriera) e il valore massimo, per la scala dei colori
case 'calore':
    $z = intero($_GET['z'] ?? 0, 0, 5);
    $metrica = $_GET['metrica'] ?? 'presenza';
    if (!in_array($metrica, METRICHE_CALORE, true)) {
        rispondi(400, ['errore' => 'metrica non valida']);
    }
    $risposta = ['celle' => [], 'massimo' => 0];
    try {
        $cr = cronaca();
        [, $ids] = ambito($cr, partita_chiesta($cr));
        if ($cr && $ids && campi($cr, 'calore', ['cx'], ['partita', 'z', 'cx', 'cy', 'metrica', 'valore'])) {
            $st = $cr->prepare('SELECT cx, cy, SUM(valore) FROM calore WHERE partita IN (' . segnaposti($ids)
                . ') AND z = ? AND metrica = ? GROUP BY cx, cy HAVING SUM(valore) > 0');
            $st->execute([...$ids, $z, $metrica]);
            foreach ($st->fetchAll(PDO::FETCH_NUM) as [$cx, $cy, $v]) {
                $risposta['celle'][] = [(int)$cx, (int)$cy, (int)$v];
                $risposta['massimo'] = max($risposta['massimo'], (int)$v);
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// l'albo dei record: di sempre, della partita (il migliore del gruppo) e dell'ultima sessione della partita (o, per la
// carriera, dell'ultima sessione giocata). 'ultima_sessione' e' il numero di quella sessione (0 se non ce n'e'); con
// 'sessione' (il periodo scelto negli Annali, F5.6) quella sessione invece dell'ultima
case 'record':
    $voluta = sessione_chiesta();
    $risposta = ['sempre' => [], 'partita' => [], 'sessione' => [], 'ultima_sessione' => 0];
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $c = $cr ? campi($cr, 'record', ['ambito', 'partita', 'sessione', 'record', 'valore', 'dettaglio', 'reale', 'gioco', 'x', 'y', 'z'],
            ['ambito', 'partita', 'record', 'valore']) : null;
        if ($c) {
            $risposta['sempre'] = array_map('voce_record', $cr->query("SELECT $c FROM record WHERE ambito = 'sempre' ORDER BY record")
                ->fetchAll(PDO::FETCH_ASSOC));
            if ($ids) {
                $in = segnaposti($ids);
                if ($viva !== 0) {
                    $st = $cr->prepare("SELECT $c FROM record WHERE ambito = 'partita' AND partita IN ($in) ORDER BY record");
                    $st->execute($ids);
                    $risposta['partita'] = migliori(array_map('voce_record', $st->fetchAll(PDO::FETCH_ASSOC)));
                }
                $ultima = $voluta ?? ultima_sessione($cr, $ids);
                $risposta['ultima_sessione'] = $ultima;
                if ($ultima && in_array('sessione', colonne($cr, 'record'), true)) {
                    $st = $cr->prepare("SELECT $c FROM record WHERE ambito = 'sessione' AND sessione = ? AND partita IN ($in) ORDER BY record");
                    $st->execute([$ultima, ...$ids]);
                    $risposta['sessione'] = migliori(array_map('voce_record', $st->fetchAll(PDO::FETCH_ASSOC)));
                }
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// la via percorsa in una sessione: i punti [x, y, z, veicolo, salto, reale, gioco] (salto = 1 sul primo punto dopo un
// caricamento o un teletrasporto: li' la linea s'interrompe), la sessione scelta (di serie l'ultima) e le ultime 20
// sessioni della partita con il loro inizio, per sceglierne un'altra
case 'tracce':
    $sessione = isset($_GET['sessione']) ? intero($_GET['sessione'], 1, PHP_INT_MAX) : 0;
    $risposta = ['sessione' => $sessione ?: null, 'sessioni' => [], 'punti' => []];
    try {
        $cr = cronaca();
        [, $ids] = ambito($cr, partita_chiesta($cr));
        $c = $cr ? campi($cr, 'tracce', ['x', 'y', 'z', 'veicolo', 'salto', 'reale', 'gioco'], ['partita', 'sessione', 'x', 'y', 'z', 'reale']) : null;
        if ($cr && $ids) {
            $in = segnaposti($ids);
            if (campi($cr, 'sessioni', ['id'], ['id', 'partita', 'inizio'])) {
                $st = $cr->prepare("SELECT id, inizio FROM sessioni WHERE partita IN ($in) ORDER BY id DESC LIMIT 20");
                $st->execute($ids);
                $risposta['sessioni'] = array_map(fn(array $s): array => ['id' => (int)$s['id'], 'inizio' => $s['inizio']],
                    $st->fetchAll(PDO::FETCH_ASSOC));
            } elseif ($c) {
                // senza la tabella delle sessioni: quelle che hanno una traccia, con il primo punto come inizio
                $st = $cr->prepare("SELECT sessione, MIN(reale) FROM tracce WHERE partita IN ($in) AND sessione IS NOT NULL
                    GROUP BY sessione ORDER BY sessione DESC LIMIT 20");
                $st->execute($ids);
                $risposta['sessioni'] = array_map(fn(array $s): array => ['id' => (int)$s[0], 'inizio' => $s[1]],
                    $st->fetchAll(PDO::FETCH_NUM));
            }
            if (!$sessione && $risposta['sessioni']) {
                $sessione = $risposta['sessioni'][0]['id'];
            }
            $risposta['sessione'] = $sessione ?: null;
            if ($c && $sessione) {
                $st = $cr->prepare("SELECT $c FROM tracce WHERE partita IN ($in) AND sessione = ? ORDER BY reale, rowid LIMIT 20000");
                $st->execute([...$ids, $sessione]);
                foreach ($st->fetchAll(PDO::FETCH_NUM) as $p) {
                    $risposta['punti'][] = [(int)$p[0], (int)$p[1], (int)$p[2], (int)$p[3], (int)$p[4], $p[5], $p[6]];
                }
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// ------------------------------------------------------------------ statistiche del motore (sola lettura, F5.6)
// Il cubo: conteggi&partita=N&lettura=storia|vissuto&metrica=M (o metriche=M1,M2,...)[&ambito=sessione&sessione=S]
// [&ambito=sessioni]. Le righe {k1, k2, n, somma, massimo, stima} sommate sulle partite del gruppo (o, con partita 0,
// della carriera), per metrica, dalla piu' numerosa; 'ambito=sessione' quelle di una sessione, 'ambito=sessioni' quelle
// di ogni sessione, ognuna con la sua 'sessione' (il bilancio per sessione). 'righe' e' la lista della prima metrica
// (comoda per chi ne chiede una), 'metriche' tutte. 'presenti': le metriche che la cronaca ha (con i totali), per la
// pagina che deve sapere che cosa e' gia' arrivato. 'tabella' false: la cronaca non ha ancora il cubo (cronista di prima
// della F5.6), e la pagina lo dice.
case 'conteggi':
    $lettura = lettura_chiesta();
    $metriche = metriche_chieste();
    $quale = $_GET['ambito'] ?? 'partita';
    if (!in_array($quale, ['partita', 'sessione', 'sessioni'], true)) {
        rispondi(400, ['errore' => 'ambito non valido: partita, sessione o sessioni']);
    }
    $sessione = $quale === 'sessione' ? (sessione_chiesta() ?? rispondi(400, ['errore' => 'manca la sessione'])) : null;
    $risposta = ['partita' => 0, 'lettura' => $lettura, 'ambito' => $quale, 'sessione' => $sessione, 'tabella' => false,
        'metriche' => (object)[], 'righe' => [], 'presenti' => (object)[]];
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $risposta['partita'] = $viva;
        if ($cr && con_cubo($cr)) {
            $risposta['tabella'] = true;
            $m = cubo($cr, $ids, $lettura, $metriche, $sessione, $quale === 'sessioni');
            $risposta['metriche'] = (object)$m;
            $risposta['righe'] = $m[$metriche[0]] ?? [];
            if (!empty($_GET['presenti'])) {
                $risposta['presenti'] = (object)metriche_presenti($cr, $ids, $lettura);
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// le battaglie (ricostruite dal cronista dagli eventi del registro, contratto F5.6A): battaglie&partita=N[&lettura]
// [&sessione=S][&limite=L], dalla piu' recente. Con la storia (di serie) senza quelle dei rami abbandonati
case 'battaglie':
    $lettura = lettura_chiesta();
    $sessione = sessione_chiesta();
    $limite = intero($_GET['limite'] ?? 1000, 1, MAX_BATTAGLIE);
    $risposta = ['partita' => 0, 'lettura' => $lettura, 'tabella' => false, 'battaglie' => [], 'altre' => false];
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $risposta['partita'] = $viva;
        if ($cr && colonne($cr, 'battaglie')) {
            $risposta['tabella'] = true;
            $b = battaglie_di($cr, $ids, $lettura, $sessione, $limite + 1);
            $risposta['altre'] = count($b) > $limite;
            $risposta['battaglie'] = array_slice($b, 0, $limite);
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// il bestiario personale dagli eventi grezzi (3.4, riquadro 11): per specie la prima e l'ultima volta che la si e'
// incontrata (una comparsa da un uovo, un colpo dato o preso, un'uccisione), con l'istante,
// la data di gioco e il punto. I numeri per specie (comparse, uccise, danni) stanno nel cubo. Con la storia senza gli
// eventi abbandonati. Legge anche il grezzo archiviato delle partite finite (scorri_grezzi())
case 'bestiario':
    $lettura = lettura_chiesta();
    $risposta = ['partita' => 0, 'lettura' => $lettura, 'tabella' => false, 'specie' => (object)[]];
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $risposta['partita'] = $viva;
        if ($cr && $ids && (con_telemetria($cr) || colonne($cr, 'archivi_telemetria') || colonne($cr, 'stime_uccisioni'))) {
            $risposta['tabella'] = true;
            $specie = [];
            $vedi = function (mixed $sp, array $e) use (&$specie): void {
                $sp = numero($sp);
                if (!is_int($sp) || $sp <= 0 || !is_string($e['reale'] ?? null)) {
                    return;
                }
                $punto = ['reale' => $e['reale'], 'gioco' => gioco_da_minuti(numero($e['gm'] ?? null)), 'x' => numero($e['x'] ?? null),
                    'y' => numero($e['y'] ?? null), 'z' => numero($e['z'] ?? null), 'partita' => (int)($e['partita'] ?? 0)];
                $v = &$specie[$sp];
                if (!isset($v['prima']) || $punto['reale'] < $v['prima']['reale']) {
                    $v['prima'] = $punto;
                }
                if (!isset($v['ultima']) || $punto['reale'] >= $v['ultima']['reale']) {
                    $v['ultima'] = $punto;
                }
            };
            // con che cosa la compagnia ha abbattuto ogni specie: specie -> mezzo (METRICHE.md §2: arma:N, inc:N, causa:X) -> n
            $armi = [];
            scorri_grezzi($cr, $ids, ['comparsa', 'uccisione', 'attacco'], $lettura, function (array $e) use ($vedi, &$armi): void {
                $d = $e['dati'];
                if ($e['tipo'] === 'uccisione' && (int)($d['compagno'] ?? 0) !== 1 && (int)($d['compagnia'] ?? 0) === 1
                    && is_int($sp = numero($d['as'] ?? null))) {
                    $mezzo = isset($d['arma']) ? 'arma:' . (int)$d['arma'] : (isset($d['inc']) ? 'inc:' . (int)$d['inc'] : 'causa:' . (string)($d['causa'] ?? ''));
                    $armi[$sp][$mezzo] = ($armi[$sp][$mezzo] ?? 0) + 1;
                }
                $sp = match ($e['tipo']) {
                    'comparsa' => $d['obj'] ?? null,
                    // la vittima fuori dalla compagnia
                    'uccisione' => (int)($d['compagno'] ?? 0) === 1 ? null : ($d['as'] ?? null),
                    // il nemico: l'autore se non e' della compagnia, se no il bersaglio attore che non ne e'
                    'attacco' => (int)($d['compagnia'] ?? 0) === 0 ? ($d['das'] ?? null)
                        : ((int)($d['compagno'] ?? 1) === 0 && empty($d['oggetto']) ? ($d['as'] ?? null) : null),
                    default => null,
                };
                $vedi($sp, $e);
            });
            scorri_stime($cr, $ids, $lettura, fn(array $r) => $vedi($r['specie'] ?? null, $r));
            foreach ($armi as $sp => $m) {
                arsort($m);
                $specie[$sp]['armi'] = $m;
            }
            ksort($specie);
            $risposta['specie'] = (object)$specie;
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// i segni del karma (3.4, riquadro 10): le variazioni con la causa (eventi 'karma' del registro), per una partita, con la
// riga del diario di quel momento ('diario': l'id della prima riga della partita da quell'istante, o dell'ultima prima).
// 'perdite': il karma perso (la somma delle variazioni col segno meno) e il calo piu' forte (la piu' grande) di tutti gli
// eventi, anche oltre i segni mostrati, nelle due letture ('storia' senza gli abbandonati), in tutto e per sessione del
// cronista. Le righe del cubo non bastano: sommano le variazioni col segno per causa e PNG (un PNG che da' e toglie
// karma le compensa) e il loro massimo e' la variazione piu' alta, non il calo. Anche per la carriera (partita=0),
// senza i segni
case 'karma_eventi':
    $lettura = lettura_chiesta();
    $vuote = fn(): array => ['perso' => 0, 'calo' => 0, 'sessioni' => (object)[]];
    $risposta = ['partita' => 0, 'lettura' => $lettura, 'tabella' => false, 'eventi' => [], 'altri' => false,
        'perdite' => ['storia' => $vuote(), 'vissuto' => $vuote()]];
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $risposta['partita'] = $viva;
        if ($cr && $ids && (con_telemetria($cr) || colonne($cr, 'archivi_telemetria'))) {
            $risposta['tabella'] = true;
            $righe = [];
            $perdite = ['storia' => ['perso' => 0, 'calo' => 0, 'sessioni' => []], 'vissuto' => ['perso' => 0, 'calo' => 0, 'sessioni' => []]];
            // una lettura sola, tutto il vissuto: un evento sta nella storia se non e' abbandonato (scorri_grezzi())
            scorri_grezzi($cr, $ids, ['karma'], 'vissuto', function (array $e) use (&$righe, &$perdite, $lettura, $viva): void {
                $storia = !(int)($e['abbandonato'] ?? 0);
                $d = numero($e['dati']['d'] ?? null);
                if ($d !== null && $d < 0) {
                    $s = numero($e['sessione'] ?? null);
                    foreach ($storia ? ['storia', 'vissuto'] : ['vissuto'] as $l) {
                        $perdite[$l]['perso'] -= $d;
                        $perdite[$l]['calo'] = max($perdite[$l]['calo'], -$d);
                        if ($s !== null) {
                            $x = $perdite[$l]['sessioni'][(int)$s] ?? ['perso' => 0, 'calo' => 0];
                            $perdite[$l]['sessioni'][(int)$s] = ['perso' => $x['perso'] - $d, 'calo' => max($x['calo'], -$d)];
                        }
                    }
                }
                if ($viva !== 0 && ($storia || $lettura === 'vissuto')) {
                    $righe[] = $e;
                }
            }, $viva !== 0 ? 20000 : 200000);
            foreach ($perdite as $l => $p) {
                $risposta['perdite'][$l] = ['perso' => $p['perso'], 'calo' => $p['calo'], 'sessioni' => (object)$p['sessioni']];
            }
            usort($righe, fn(array $a, array $b): int => strcmp((string)$a['reale'], (string)$b['reale']) ?: (($a['n'] ?? 0) <=> ($b['n'] ?? 0)));
            $risposta['altri'] = count($righe) > MAX_EVENTI_KARMA;
            // la riga del diario di ogni segno: la prima della partita da quell'istante (reale >= istante, in ordine di
            // reale e id), o se non ce n'e' l'ultima prima. Le righe della partita si leggono una volta sola, in ordine, e
            // ogni segno si cerca per bisezione: con due query per segno (600 segni) e senza un indice su (partita, reale)
            // ci volevano da 10 a 17 secondi su una partita lunga
            $segni = array_slice($righe, -MAX_EVENTI_KARMA);
            $reali = $ids_diario = [];
            if ($segni) {
                $st = $cr->prepare('SELECT reale, id FROM eventi WHERE partita = ? AND reale IS NOT NULL ORDER BY reale, id');
                $st->execute([$viva]);
                while (($x = $st->fetch(PDO::FETCH_NUM)) !== false) {
                    $reali[] = (string)$x[0];
                    $ids_diario[] = (int)$x[1];
                }
            }
            $quante = count($reali);
            // gli ultimi MAX_EVENTI_KARMA: il grafico arriva fino a oggi
            foreach ($segni as $e) {
                $d = $e['dati'];
                $basso = 0;
                $alto = $quante;                      // il primo indice con reale >= istante (strcmp, come BINARY di SQLite)
                $istante = (string)$e['reale'];
                while ($basso < $alto) {
                    $mezzo = intdiv($basso + $alto, 2);
                    if (strcmp($reali[$mezzo], $istante) < 0) {
                        $basso = $mezzo + 1;
                    } else {
                        $alto = $mezzo;
                    }
                }
                // nessuna da quell'istante: tutte sono prima, e l'ultima e' la piu' vicina
                $id = $basso < $quante ? $ids_diario[$basso] : ($quante ? $ids_diario[$quante - 1] : false);
                $risposta['eventi'][] = ['reale' => $e['reale'], 'gioco' => gioco_da_minuti(numero($e['gm'] ?? null)),
                    'x' => numero($e['x'] ?? null), 'y' => numero($e['y'] ?? null), 'z' => numero($e['z'] ?? null),
                    'd' => numero($d['d'] ?? null), 'k' => numero($d['k'] ?? null),
                    'causa' => is_string($d['causa'] ?? null) ? $d['causa'] : null, 'png' => numero($d['png'] ?? null),
                    'abbandonato' => (int)($e['abbandonato'] ?? 0) ? 1 : 0, 'diario' => $id === false ? null : (int)$id];
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// il confronto fra partite e la carriera (3.6): confronto&partite=1,2,3 (al piu' quattro) o partite=tutte (la carriera:
// tutte le partite vive, senza le serie). Per ogni partita le misure di sintesi, le serie (karma, oro, esperienza e
// livello dell'Avatar, uccisioni cumulative della compagnia: [[reale, gioco, valore]]) e i tempi ai traguardi e ai
// passi delle missioni ({id: [reale, gioco, secondi di gioco attivo da inizio partita, ereditato]}). Uccisioni,
// incantesimi e cadute nella lettura chiesta (di serie la storia), dal cubo per le partite col registro e dai contatori
// della F5.2 per quelle giocate prima ('registro' di ogni partita: registro_di()); i giorni in Britannia sono quelli
// vissuti (giorni_vissuti()), che nella carriera si sommano
case 'confronto':
    $lettura = lettura_chiesta();
    $grezze = (string)($_GET['partite'] ?? '');
    $tutte = $grezze === 'tutte';
    $risposta = ['lettura' => $lettura, 'partite' => [], 'cubo' => false];
    try {
        $cr = cronaca();
        if (!$cr || !colonne($cr, 'partite')) {
            rispondi(200, $risposta);
        }
        if ($tutte) {
            $chieste = array_map('intval', $cr->query('SELECT id FROM partite' . (con_unite($cr) ? ' WHERE unita_in IS NULL' : '')
                . ' ORDER BY inizio, id LIMIT ' . MAX_CARRIERA)->fetchAll(PDO::FETCH_COLUMN));
        } else {
            $chieste = [];
            foreach (explode(',', $grezze, MAX_CONFRONTO + 2) as $x) {
                $id = intero(trim($x), 1, PHP_INT_MAX);
                $viva = gruppo($cr, $id)[0];
                if (!in_array($viva, $chieste, true)) {
                    $chieste[] = $viva;
                }
            }
            if (!$chieste || count($chieste) > MAX_CONFRONTO) {
                rispondi(400, ['errore' => 'da una a ' . MAX_CONFRONTO . ' partite']);
            }
        }
        $risposta['cubo'] = con_cubo($cr);
        $imp = in_array('impronta', colonne($cr, 'partite'), true) ? 'impronta' : 'NULL';
        $info = $cr->prepare("SELECT id, avatar, inizio, ultimo, $imp FROM partite WHERE id = ?");
        foreach ($chieste as $pid) {
            $info->execute([$pid]);
            $p = $info->fetch(PDO::FETCH_NUM);
            if (!$p) {
                continue;
            }
            [, $ids] = gruppo($cr, $pid);
            $impronta = json_decode((string)($p[4] ?? ''), true);
            $impronta = is_array($impronta) && !array_is_list($impronta) ? $impronta : null;
            $mem = memorie($cr, [$pid], ['stat', 'giorni_iniziali', 'uccisioni_stimate'])[$pid] ?? [];
            $stat = mappa_numeri($mem['stat'] ?? null);
            // F5.6: da quando c'e' il registro (registro_di()). Senza registro valgono i contatori e le stime della F5.2
            // (le uccisioni stimate dall'esperienza, le cadute della memoria) e cio' che solo il registro conta resta
            // null («—»); con il registro, uccisioni, incantesimi e cadute vengono dal cubo nella lettura chiesta, come
            // nei riquadri della pagina
            $reg = registro_di($cr, $ids);
            $col_registro = $reg['stato'] !== 'assente';
            $sessioni = [];
            if (campi($cr, 'sessioni', ['secondi'], ['partita', 'inizio', 'secondi'])) {
                $st = $cr->prepare('SELECT inizio, fine, secondi FROM sessioni WHERE partita IN (' . segnaposti($ids) . ') ORDER BY inizio, id');
                $st->execute($ids);
                $sessioni = $st->fetchAll(PDO::FETCH_NUM);
            }
            $secondi = array_sum(array_map(fn($s) => (int)$s[2], $sessioni)) ?: (int)($stat['secondi_di_gioco'] ?? 0);
            $cubo = $col_registro ? cubo($cr, $ids, $lettura, ['uccisioni', 'pacifici', 'incantesimi', 'oro_speso', 'oro_ricevuto', 'dialoghi', 'letture',
                'morti', 'cadute']) : [];
            // uccisioni e incantesimi della sola compagnia (METRICHE.md §2: k2 di sole cifre, la nave compresa); una
            // metrica senza righe e' zero, se la partita ha il registro
            $somma_n = fn(string $m, bool $compagnia = false): ?int => !$col_registro ? null
                : array_sum(array_map(fn(array $r): int => !$compagnia || della_compagnia($r['k2']) ? $r['n'] : 0, $cubo[$m] ?? []));
            $stima_di = fn(string $m): int => isset($cubo[$m]) && in_array(1, array_column($cubo[$m], 'stima'), true) ? 1 : 0;
            $stimate = mappa_numeri($mem['uccisioni_stimate'] ?? null);
            // i tempi ai traguardi e ai passi: [reale, gioco, secondi di gioco attivo, ereditato]. Ereditato (1): la riga
            // del diario dice «già compiuto prima del diario» (come cronaca_sintesi): era gia' vero al primo stato di
            // una partita presa a meta', e il suo tempo non e' un tempo
            $ereditati = ['traguardo' => [], 'quest' => []];
            $st = $cr->prepare("SELECT DISTINCT tipo, rif FROM eventi WHERE partita IN (" . segnaposti($ids) . ") AND tipo IN ('traguardo', 'quest')"
                . ' AND rif IS NOT NULL AND testo LIKE ?');
            $st->execute([...$ids, '%' . rtrim(GIA_COMPIUTO, '.') . '%']);
            foreach ($st->fetchAll(PDO::FETCH_NUM) as [$tipo, $rif]) {
                $ereditati[$tipo][(string)$rif] = true;
            }
            $st = $cr->prepare('SELECT traguardo, reale, gioco FROM traguardi WHERE partita IN (' . segnaposti($ids) . ') ORDER BY reale');
            $st->execute($ids);
            $traguardi = [];
            foreach ($st->fetchAll(PDO::FETCH_NUM) as [$t, $reale, $gioco]) {
                $traguardi[$t] ??= [$reale, $gioco, secondi_fino($sessioni, (string)$reale), isset($ereditati['traguardo'][$t]) ? 1 : 0];
            }
            $st = $cr->prepare("SELECT quest || '/' || passo, reale, gioco FROM passi WHERE partita IN (" . segnaposti($ids) . ') ORDER BY reale');
            $st->execute($ids);
            $passi = [];
            foreach ($st->fetchAll(PDO::FETCH_NUM) as [$t, $reale, $gioco]) {
                $passi[$t] ??= [$reale, $gioco, secondi_fino($sessioni, (string)$reale), isset($ereditati['quest'][$t]) ? 1 : 0];
            }
            $karma = serie_di($cr, $ids, 'karma', null, $tutte ? 1 : 5000);
            $oro = serie_di($cr, $ids, 'oro', null, $tutte ? 1 : 5000);
            $esp = serie_di($cr, $ids, 'esperienza', '1', $tutte ? 1 : 5000);
            $liv = serie_di($cr, $ids, 'livello', '1', $tutte ? 1 : 5000);
            $oro_max = $oro ? max(array_column($oro, 2)) : null;
            if ($tutte) {
                $st = $cr->prepare("SELECT MAX(valore) FROM serie WHERE partita IN (" . segnaposti($ids) . ") AND metrica = 'oro'");
                $st->execute($ids);
                $oro_max = numero($st->fetchColumn());
            }
            $voce = ['id' => (int)$p[0], 'avatar' => $p[1], 'inizio' => $p[2], 'ultimo' => $p[3],
                'impronta' => $impronta, 'aiuti' => aiuti_di($cr, (int)$p[0])['si'],
                'registro' => ['stato' => $reg['stato'], 'dal' => $reg['dal']],
                'misure' => [
                    'secondi' => $secondi, 'sessioni' => count($sessioni) ?: (int)($stat['sessioni'] ?? 0),
                    // i giorni vissuti, come nella carriera (giorni_vissuti()): una partita nata da un'altra porta solo
                    // quelli dopo la nascita, e la colonna della carriera e' la loro somma
                    'giorni' => isset($stat['giorni']) ? giorni_vissuti($stat['giorni'], $mem, $impronta) : null,
                    'karma' => $karma ? $karma[count($karma) - 1][2] : null,
                    'karma_max' => $stat['karma_max'] ?? null, 'oro' => $oro ? $oro[count($oro) - 1][2] : null, 'oro_max' => $oro_max,
                    'esperienza' => $esp ? $esp[count($esp) - 1][2] : null, 'livello' => $liv ? $liv[count($liv) - 1][2] : null,
                    // onda 3: senza chi non era un nemico (pacifici)
                    'uccisioni' => $col_registro ? max(0, $somma_n('uccisioni', true) - (int)$somma_n('pacifici', true)) : (isset($mem['uccisioni_stimate']) ? (int)array_sum($stimate) : null),
                    'uccisioni_stima' => $col_registro ? $stima_di('uccisioni') : 1,
                    'uccisioni_stimate' => (int)array_sum($stimate),
                    'incantesimi' => $somma_n('incantesimi', true), 'dialoghi' => $somma_n('dialoghi'),
                    'letture' => $somma_n('letture'),
                    'oro_speso' => !$col_registro ? null : array_sum(array_column($cubo['oro_speso'] ?? [], 'somma')),
                    'morti' => $col_registro ? $somma_n('morti') : ($stat['morti'] ?? null),
                    'compagni_caduti' => $col_registro ? $somma_n('cadute') : ($stat['compagni_caduti'] ?? null),
                    'luoghi' => $stat['luoghi_visitati'] ?? null, 'png' => $stat['png_conosciuti'] ?? null,
                    'passi' => $stat['passi'] ?? null, 'traguardi' => count($traguardi), 'passi_missioni' => count($passi),
                    'finale' => $stat['finale'] ?? null],
                'traguardi' => (object)$traguardi, 'passi' => (object)$passi];
            if (!$tutte) {
                // le sessioni [[inizio, fine, secondi]]: la pagina mette le serie sulle ore di gioco attivo
                $voce['sessioni'] = array_map(fn(array $x): array => [$x[0], $x[1], (int)$x[2]], $sessioni);
                $voce['serie'] = ['karma' => $karma, 'oro' => $oro, 'esperienza' => $esp, 'livello' => $liv, 'uccisioni' => []];
                // le uccisioni cumulative della compagnia nel tempo, dagli eventi grezzi (anche archiviati) e
                // dalle uccisioni stimate dall'esperienza (stime_uccisioni)
                $istanti = [];
                scorri_grezzi($cr, $ids, ['uccisione'], $lettura, function (array $e) use (&$istanti): void {
                    $d = $e['dati'];
                    if ((int)($d['compagnia'] ?? 0) === 1 && (int)($d['compagno'] ?? 0) !== 1) {
                        $istanti[] = [(string)$e['reale'], numero($e['gm'] ?? null)];
                    }
                }, 50000);
                scorri_stime($cr, $ids, $lettura, function (array $r) use (&$istanti): void {
                    $istanti[] = [(string)$r['reale'], numero($r['gm'] ?? null)];
                });
                sort($istanti);
                $n = 0;
                foreach ($istanti as [$reale, $g]) {
                    $voce['serie']['uccisioni'][] = [$reale, gioco_da_minuti($g), ++$n];
                }
            }
            $risposta['partite'][] = $voce;
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);

// l'esportazione (PROGETTO_F5.md 6, proposta 13): esporta&partita=N&formato=csv|json, come file da scaricare. JSON:
// la partita (o con partita 0 la carriera: tutte le partite vive) con impronta, statistiche della memoria, sessioni,
// conteggi del cubo nelle due letture, battaglie, record, traguardi e passi. CSV: statistiche e conteggi, una riga per
// voce, con le intestazioni italiane e accanto alle chiavi i loro nomi italiani; separatore ';', decimali con la
// virgola e BOM UTF-8, come lo apre un foglio di calcolo italiano
case 'esporta':
    $formato = $_GET['formato'] ?? 'json';
    if (!in_array($formato, ['csv', 'json'], true)) {
        rispondi(400, ['errore' => 'formato non valido: csv o json']);
    }
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $vive = [];
        if ($cr && colonne($cr, 'partite')) {
            $imp = in_array('impronta', colonne($cr, 'partite'), true) ? 'impronta' : 'NULL AS impronta';
            $sql = "SELECT id, avatar, inizio, ultimo, $imp FROM partite" . (con_unite($cr) ? ' WHERE unita_in IS NULL' : '') . ' ORDER BY id';
            foreach ($cr->query($sql)->fetchAll(PDO::FETCH_ASSOC) as $p) {
                $p['id'] = (int)$p['id'];
                $i = json_decode((string)($p['impronta'] ?? ''), true);
                $p['impronta'] = is_array($i) && !array_is_list($i) ? $i : null;
                if ($viva === 0 || $p['id'] === $viva) {
                    // F5.6: da quando i conteggi del registro valgono (registro_di()); senza, valgono le statistiche
                    $reg = registro_di($cr, gruppo($cr, $p['id'])[1]);
                    $p['registro'] = ['stato' => $reg['stato'], 'dal' => $reg['dal']];
                    $vive[$p['id']] = $p;
                }
            }
        }
        $avatar = $viva !== 0 ? ($vive[$viva]['avatar'] ?? null) : null;
        $mem = $cr && $vive ? memorie($cr, array_keys($vive), ['stat']) : [];
        $stat = [];
        foreach ($vive as $pid => $p) {
            $stat[$pid] = mappa_numeri($mem[$pid]['stat'] ?? null);
        }
        $cubo = [];
        if ($cr && $ids) {
            foreach (LETTURE as $l) {
                $presenti = array_keys(metriche_presenti($cr, $ids, $l));
                $cubo[$l] = $presenti ? cubo($cr, $ids, $l, $presenti) : [];
            }
        }
        $nome_file = 'annali-' . ($viva === 0 ? 'carriera' : (preg_replace('/[^A-Za-z0-9_-]+/', '_', (string)$avatar) ?: 'avatar') . '-' . $viva)
            . '-' . gmdate('Ymd') . '.' . $formato;
        if ($formato === 'json') {
            $dati = ['generato' => $adesso, 'partita' => $viva, 'carriera' => $viva === 0, 'partite' => array_values($vive),
                'statistiche' => (object)array_map(fn($s) => (object)$s, $stat), 'conteggi' => $cubo, 'sessioni' => [],
                'battaglie' => [], 'record' => [], 'traguardi' => [], 'passi' => []];
            if ($cr && $ids) {
                if (campi($cr, 'sessioni', ['id'], ['id', 'partita', 'inizio'])) {
                    $st = $cr->prepare('SELECT * FROM sessioni WHERE partita IN (' . segnaposti($ids) . ') ORDER BY inizio, id');
                    $st->execute($ids);
                    $dati['sessioni'] = $st->fetchAll(PDO::FETCH_ASSOC);
                }
                $dati['battaglie'] = battaglie_di($cr, $ids, 'vissuto', null, MAX_BATTAGLIE);
                if (campi($cr, 'record', ['record'], ['ambito', 'partita', 'record', 'valore'])) {
                    $st = $cr->prepare("SELECT * FROM record WHERE ambito != 'sempre' AND partita IN (" . segnaposti($ids) . ') ORDER BY ambito, sessione, record');
                    $st->execute($ids);
                    $dati['record'] = array_map('voce_record', $st->fetchAll(PDO::FETCH_ASSOC));
                    $dati['record_di_sempre'] = array_map('voce_record', $cr->query("SELECT * FROM record WHERE ambito = 'sempre' ORDER BY record")
                        ->fetchAll(PDO::FETCH_ASSOC));
                }
                $st = $cr->prepare('SELECT * FROM traguardi WHERE partita IN (' . segnaposti([0, ...$ids]) . ') ORDER BY reale');
                $st->execute([0, ...$ids]);
                $dati['traguardi'] = $st->fetchAll(PDO::FETCH_ASSOC);
                $st = $cr->prepare('SELECT * FROM passi WHERE partita IN (' . segnaposti($ids) . ') ORDER BY reale');
                $st->execute($ids);
                $dati['passi'] = $st->fetchAll(PDO::FETCH_ASSOC);
            }
            header('Content-Disposition: attachment; filename="' . $nome_file . '"');
            $json = json_encode($dati, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES
                | JSON_INVALID_UTF8_SUBSTITUTE);
            if ($json === false) {
                header_remove('Content-Disposition');
                rispondi(500, ['errore' => 'esportazione non codificabile in JSON', 'riprova' => false]);
            }
            echo $json;
            exit;
        }
        header('Content-Type: text/csv; charset=utf-8');
        header('Content-Disposition: attachment; filename="' . $nome_file . '"');
        $out = fopen('php://output', 'w');
        fwrite($out, "\xEF\xBB\xBF");
        fputcsv($out, ['Sezione', 'Partita', 'Avatar', 'Voce', 'Chiave 1', 'Nome della chiave 1', 'Chiave 2', 'Nome della chiave 2',
            'Lettura', 'Numero', 'Somma', 'Massimo', 'Stima'], ';', '"', '');
        foreach ($vive as $pid => $p) {
            fputcsv($out, ['Registro degli eventi', $pid, cella_csv($p['avatar'] ?? ''), ['assente' => 'prima del registro: valgono le statistiche',
                'parziale' => 'dal ' . ($p['registro']['dal'] ?? '?'), 'completo' => 'tutta la partita'][$p['registro']['stato']] ?? '',
                '', '', '', '', '', '', '', '', ''], ';', '"', '');
        }
        foreach ($stat as $pid => $voci) {
            ksort($voci);
            foreach ($voci as $k => $v) {
                fputcsv($out, ['Statistiche', $pid, cella_csv($vive[$pid]['avatar'] ?? ''), cella_csv($k), '', '', '', '', '', cella_csv($v), '', '', ''], ';', '"', '');
            }
        }
        foreach ($cubo as $l => $metriche) {
            foreach ($metriche as $m => $righe) {
                [$t1, $t2] = CHIAVI_METRICHE[$m] ?? ['sigla', 'sigla'];
                foreach ($righe as $r) {
                    fputcsv($out, ['Conteggi', $viva === 0 ? 'tutte' : $viva, $viva === 0 ? '' : cella_csv($avatar), $m,
                        cella_csv($r['k1']), cella_csv(nome_chiave($t1, (string)$r['k1'], $avatar)), cella_csv($r['k2']),
                        cella_csv(nome_chiave($t2, (string)$r['k2'], $avatar)), $l,
                        cella_csv($r['n']), cella_csv($r['somma']), cella_csv($r['massimo']), $r['stima'] ? 'stima' : ''], ';', '"', '');
                }
            }
        }
        fclose($out);
        exit;
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }

// ------------------------------------------------------------------ impostazioni del sito
// GET: {spoiler: 0|1|2} (di serie 1, Prudente). POST {spoiler: n} (con X-Richiesta, come ogni scrittura): lo salva in
// appunti.sqlite, cosi' vale su ogni dispositivo (D19). Una chiave sconosciuta si rifiuta
case 'impostazioni':
    if ($_SERVER['REQUEST_METHOD'] === 'POST') {
        $in = corpo();
        if (array_diff(array_keys($in), ['spoiler'])) {
            rispondi(400, ['errore' => 'impostazione sconosciuta']);
        }
        $v = $in['spoiler'] ?? null;
        if (!in_array($v, [0, 1, 2, '0', '1', '2'], true)) {
            rispondi(400, ['errore' => 'livello di spoiler non valido: 0, 1 o 2']);
        }
        try {
            $st = db()->prepare("INSERT OR REPLACE INTO impostazioni (chiave, valore) VALUES ('spoiler', ?)");
            $st->execute([(string)(int)$v]);
        } catch (PDOException $e) {
            appunti_guasti('appunti momentaneamente non scrivibili: riprovate fra poco', $e);
        }
        rispondi(200, ['ok' => true]);
    }
    // senza appunti.sqlite nessuno ha ancora scelto: il livello di serie
    $v = leggi_appunti(fn(PDO $pdo): mixed => $pdo->query("SELECT valore FROM impostazioni WHERE chiave = 'spoiler'")->fetchColumn(), null);
    rispondi(200, ['spoiler' => in_array($v, ['0', '1', '2'], true) ? (int)$v : SPOILER_DI_SERIE]);

// ------------------------------------------------------------------ Archivio (F5.3)
// schermate: l'elenco per la galleria, dalla piu' recente, SCHERMATE_PER_PAGINA per pagina ('pagina' da 1), con i filtri
// partita (la viva e quelle unite in lei), q (parole nell'annotazione, nei tag, nel luogo, nella data di gioco,
// nell'Avatar), tag, luogo ('en'), z, da e a (giorni reali 'AAAA-MM-GG' o istanti ISO), gioco_da e gioco_a (giorni di
// gioco 'M-GG-AAAA'), compagno (numero d'attore). Ogni voce porta l'annotazione (se c'e') e se e' condivisa.
// 'scelte' dice che cosa c'e' in tutto l'archivio (partite, luoghi, livelli, compagni, tag), per i filtri.
case 'schermate':
    $pagina = intero($_GET['pagina'] ?? 1, 1, 100000);
    $f = ['partita' => isset($_GET['partita']) && $_GET['partita'] !== '' ? intero($_GET['partita'], 0, PHP_INT_MAX) : 0,
        'q' => array_values(array_filter(preg_split('/\s+/u', piano(testo($_GET['q'] ?? '', 200, 'testo da cercare'))) ?: [])),
        'tag' => mb_strtolower(trim(testo($_GET['tag'] ?? '', 30, 'tag'), " #\t")),
        'luogo' => testo($_GET['luogo'] ?? '', 60, 'luogo'),
        'z' => isset($_GET['z']) && $_GET['z'] !== '' ? intero($_GET['z'], 0, 5) : null,
        'da' => istante_filtro(is_string($_GET['da'] ?? null) ? $_GET['da'] : null, false),
        'a' => istante_filtro(is_string($_GET['a'] ?? null) ? $_GET['a'] : null, true),
        'compagno' => isset($_GET['compagno']) && $_GET['compagno'] !== '' ? intero($_GET['compagno'], 1, 255) : null,
        'gioco_da' => minuti_gioco(testo($_GET['gioco_da'] ?? '', 20, 'giorno di gioco')),
        'gioco_a' => minuti_gioco(testo($_GET['gioco_a'] ?? '', 20, 'giorno di gioco'))];
    // con=ID: la pagina della galleria che contiene quella schermata (se passa i filtri) al posto di 'pagina'
    $con = isset($_GET['con']) && $_GET['con'] !== '' ? intero($_GET['con'], 1, PHP_INT_MAX) : null;
    if ($f['gioco_a'] !== null) {
        $f['gioco_a'] += 24 * 60 - 1;          // fino alla fine di quel giorno
    }
    $risposta = ['schermate' => [], 'totale' => 0, 'pagina' => $pagina, 'pagine' => 0, 'per_pagina' => SCHERMATE_PER_PAGINA,
        'archivio' => false, 'scelte' => ['partite' => [], 'luoghi' => [], 'livelli' => [], 'compagni' => [], 'tag' => []]];
    try {
        $cr = cronaca();
        $tutte = tutte_le_schermate($cr);
        $viva = $f['partita'] && $cr ? gruppo($cr, $f['partita'])[0] : 0;
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    if ($tutte === null) {
        rispondi(200, $risposta);
    }
    $risposta['archivio'] = true;
    [$note, $condivise] = leggi_appunti(function (PDO $pdo): array {
        $note = [];
        foreach ($pdo->query("SELECT id, titolo, testo, colore, tag, rif, modificata FROM appunti WHERE tipo = 'schermata'
            ORDER BY id")->fetchAll(PDO::FETCH_ASSOC) as $a) {
            $a['tag'] = json_decode($a['tag'] ?? '[]', true) ?: [];
            $note[(int)substr((string)$a['rif'], 10)] ??= $a;
        }
        return [$note, condivisioni_attive($pdo)];
    }, [[], []]);
    $luoghi = nomi_luoghi();
    $sc = &$risposta['scelte'];
    $trovate = [];
    foreach ($tutte as $v) {
        $nota = $note[$v['id']] ?? null;
        $v['annotazione'] = $nota ? ['id' => (int)$nota['id'], 'titolo' => $nota['titolo'], 'testo' => $nota['testo'],
            'tag' => $nota['tag'], 'colore' => $nota['colore'], 'modificata' => $nota['modificata']] : null;
        $v['condivisa'] = isset($condivise[$v['id']]) && !($v['serve_conferma'] && !(int)$condivise[$v['id']]['confermata']);
        // che cosa c'e' nell'archivio, per le tendine dei filtri
        $pk = (string)($v['partita'] ?? 0);
        $sc['partite'][$pk] ??= ['id' => $v['partita'], 'avatar' => $v['avatar'], 'quante' => 0];
        $sc['partite'][$pk]['quante']++;
        if ($v['luogo'] !== null) {
            $sc['luoghi'][$v['luogo']] ??= ['en' => $v['luogo'], 'nome' => $v['luogo_nome'], 'quante' => 0];
            $sc['luoghi'][$v['luogo']]['quante']++;
        }
        if ($v['z'] !== null) {
            $sc['livelli'][$v['z']] = ($sc['livelli'][$v['z']] ?? 0) + 1;
        }
        foreach ($v['compagnia'] as $n) {
            if ($n !== 1) {
                $sc['compagni'][$n] ??= ['n' => $n, 'nome' => nome_attore($n, null), 'quante' => 0];
                $sc['compagni'][$n]['quante']++;
            }
        }
        foreach ($v['annotazione']['tag'] ?? [] as $t) {
            $sc['tag'][$t] = ($sc['tag'][$t] ?? 0) + 1;
        }
        // i filtri
        if ($viva && $v['partita'] !== $viva) {
            continue;
        }
        if ($f['tag'] !== '' && !in_array($f['tag'], $v['annotazione']['tag'] ?? [], true)) {
            continue;
        }
        if (($f['luogo'] !== '' && $v['luogo'] !== $f['luogo']) || ($f['z'] !== null && $v['z'] !== $f['z'])
            || ($f['compagno'] !== null && !in_array($f['compagno'], $v['compagnia'], true))
            || ($f['da'] !== null && $v['reale'] < $f['da']) || ($f['a'] !== null && $v['reale'] > $f['a'])) {
            continue;
        }
        if ($f['gioco_da'] !== null || $f['gioco_a'] !== null) {
            $mg = minuti_gioco($v['gioco']);
            if ($mg === null || ($f['gioco_da'] !== null && $mg < $f['gioco_da']) || ($f['gioco_a'] !== null && $mg > $f['gioco_a'])) {
                continue;
            }
        }
        if ($f['q']) {
            $fondo = piano(implode(' ', [$v['annotazione']['titolo'] ?? '', $v['annotazione']['testo'] ?? '',
                implode(' ', array_map(fn($t) => "#$t", $v['annotazione']['tag'] ?? [])), $v['luogo'] ?? '', $v['luogo_nome'] ?? '',
                $v['avatar'] ?? '', $v['gioco'] ?? '']));
            foreach ($f['q'] as $parola) {
                if (!str_contains($fondo, $parola)) {
                    continue 2;
                }
            }
        }
        $trovate[] = $v;
    }
    unset($sc);
    $risposta['scelte']['partite'] = array_values($risposta['scelte']['partite']);
    $risposta['scelte']['luoghi'] = array_values($risposta['scelte']['luoghi']);
    usort($risposta['scelte']['luoghi'], fn($a, $b) => strcoll((string)$a['nome'], (string)$b['nome']));
    $risposta['scelte']['compagni'] = array_values($risposta['scelte']['compagni']);
    usort($risposta['scelte']['compagni'], fn($a, $b) => $a['n'] <=> $b['n']);
    ksort($risposta['scelte']['livelli']);
    ksort($risposta['scelte']['tag']);
    foreach (['livelli', 'tag'] as $k) {
        $risposta['scelte'][$k] = (object)$risposta['scelte'][$k];
    }
    $risposta['totale'] = count($trovate);
    $risposta['pagine'] = (int)ceil(count($trovate) / SCHERMATE_PER_PAGINA);
    if ($con !== null) {
        $i = array_search($con, array_column($trovate, 'id'), true);
        $risposta['contiene'] = $i !== false;
        if ($i !== false) {
            $risposta['pagina'] = $pagina = intdiv($i, SCHERMATE_PER_PAGINA) + 1;
        }
    }
    $risposta['schermate'] = array_slice($trovate, ($pagina - 1) * SCHERMATE_PER_PAGINA, SCHERMATE_PER_PAGINA);
    rispondi(200, $risposta);

// schermata: una schermata con la scheda intera: la compagnia con i nomi, le righe del diario della sua partita da un
// minuto prima a un minuto dopo lo scatto (non la sua riga), l'annotazione e la condivisione attiva (o null)
case 'schermata':
    $id = intero($_GET['id'] ?? null, 1, PHP_INT_MAX);
    try {
        $cr = cronaca();
        $r = $cr ? riga_schermata($cr, $id) : null;
        if (!$r) {
            rispondi(404, ['errore' => 'schermata sconosciuta']);
        }
        $v = voce_schermata($r, nomi_luoghi());
        $ids = [];
        if ($v['partita'] !== null) {
            [$v['partita'], $ids] = gruppo($cr, $v['partita']);
        }
        $st = $cr->prepare('SELECT avatar FROM partite WHERE id = ?');
        $st->execute([$v['partita'] ?? 0]);
        $v['avatar'] = $st->fetchColumn() ?: null;
        $v['compagnia'] = array_map(fn(int $n): array => ['n' => $n, 'nome' => nome_attore($n, $v['avatar'])], $v['compagnia']);
        $v['diario'] = [];
        $t = strtotime((string)$v['reale']);
        if ($ids && $t !== false) {
            // le RIGHE_SCHERMATA piu' vicine allo scatto, poi in ordine di tempo (al primo stato di una partita il
            // cronista scrive tutti insieme i traguardi gia' compiuti: sarebbero decine nello stesso secondo)
            $st = $cr->prepare('SELECT id, reale, gioco, tipo, testo, x, y, z, rif FROM eventi WHERE partita IN (' . segnaposti($ids)
                . ') AND reale BETWEEN ? AND ? AND (rif IS NULL OR rif <> ?) ORDER BY abs(julianday(reale) - julianday(?)), id DESC LIMIT '
                . RIGHE_SCHERMATA);
            $st->execute([...$ids, gmdate('Y-m-d\TH:i:s\Z', $t - INTORNO_SCHERMATA), gmdate('Y-m-d\TH:i:s\Z', $t + INTORNO_SCHERMATA),
                'schermata:' . $id, $v['reale']]);
            $v['diario'] = $st->fetchAll(PDO::FETCH_ASSOC);
            usort($v['diario'], fn(array $a, array $b): int => [$a['reale'], (int)$a['id']] <=> [$b['reale'], (int)$b['id']]);
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    [$v['annotazione'], $c] = leggi_appunti(function (PDO $pdo) use ($id): array {
        $st = $pdo->prepare("SELECT id, tipo, titolo, testo, colore, tag, rif, creata, modificata FROM appunti
            WHERE tipo = 'schermata' AND rif = ? ORDER BY id LIMIT 1");
        $st->execute(['schermata:' . $id]);
        $a = $st->fetch(PDO::FETCH_ASSOC) ?: null;
        $st = $pdo->prepare('SELECT id, schermata, gettone, didascalia, con_didascalia, creata, confermata FROM condivisioni
            WHERE schermata = ? AND revocata IS NULL ORDER BY id DESC LIMIT 1');
        $st->execute([$id]);
        return [$a ? con_tag([$a])[0] : null, $st->fetch(PDO::FETCH_ASSOC) ?: null];
    }, [null, null]);
    // 'sospesa': condivisa.php non la mostra finche' non la si conferma
    $v['condivisione'] = $c ? voce_condivisione($c) + ['sospesa' => sospesa($r, $c)] : null;
    rispondi(200, ['schermata' => $v]);

// immagine: il PNG di una schermata (tipo=intera, di serie) o della sua miniatura, letto da privato/schermate/ con il
// controllo del percorso vero; scarica=1 lo manda come file da salvare
case 'immagine':
    $id = intero($_GET['id'] ?? null, 1, PHP_INT_MAX);
    $tipo = $_GET['tipo'] ?? 'intera';
    if (!in_array($tipo, ['intera', 'miniatura'], true)) {
        rispondi(400, ['errore' => 'tipo non valido: intera o miniatura']);
    }
    try {
        $cr = cronaca();
        $r = $cr ? riga_schermata($cr, $id) : null;
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    $vero = $r ? file_schermata($tipo === 'intera' ? $r['file'] : $r['miniatura']) : null;
    if ($vero === null) {
        rispondi(404, ['errore' => 'immagine non trovata']);
    }
    // il file di una schermata non cambia mai (il cronista ne scrive sempre uno nuovo)
    manda_png($vero, 'private, max-age=86400', !empty($_GET['scarica'])
        ? 'britannia-' . preg_replace('/[^0-9-]/', '', basename((string)$r['file'], '.png')) . '.png' : null);

// condividi: {schermata, didascalia, con_didascalia, confermo_ritratto} -> {gettone, url, url_immagine, ...}. Una
// schermata ha un solo collegamento attivo: condividerla di nuovo cambia la didascalia e tiene il gettone. Se la
// schermata contiene (o puo' contenere) un ritratto personale, o non si e' potuta controllare, serve
// "confermo_ritratto": true (409 senza; serve_conferma())
case 'condividi':
    $in = corpo();
    $id = id_valido($in['schermata'] ?? null, 'schermata');
    $testo_d = didascalia($in['didascalia'] ?? '');
    $con = !empty($in['con_didascalia']) && $testo_d !== '' ? 1 : 0;
    try {
        $cr = cronaca();
        $r = $cr ? riga_schermata($cr, $id) : null;
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    if (!$r || file_schermata($r['file']) === null) {
        rispondi(404, ['errore' => 'schermata sconosciuta']);
    }
    if (serve_conferma($r) && ($in['confermo_ritratto'] ?? null) !== true) {
        rispondi(409, ['errore' => (int)$r['ritratto_personale']
            ? 'la schermata contiene (o può contenere) un ritratto personale: serve la conferma esplicita'
            : "la schermata non si è potuta controllare (è la finestra com'era, con un filtro): serve la conferma esplicita",
            'serve_conferma' => true]);
    }
    $confermata = ($in['confermo_ritratto'] ?? null) === true ? 1 : 0;
    try {
        $pdo = db();
        $pdo->exec('BEGIN IMMEDIATE');
        $st = $pdo->prepare('SELECT id, schermata, gettone, didascalia, con_didascalia, creata, confermata FROM condivisioni
            WHERE schermata = ? AND revocata IS NULL ORDER BY id DESC LIMIT 1');
        $st->execute([$id]);
        $c = $st->fetch(PDO::FETCH_ASSOC);
        if ($c) {
            // anche la conferma: una condivisione sospesa (sospesa()) torna a funzionare, con lo stesso gettone
            $pdo->prepare('UPDATE condivisioni SET didascalia = ?, con_didascalia = ?, confermata = max(confermata, ?) WHERE id = ?')
                ->execute([$testo_d, $con, $confermata, $c['id']]);
            $c['didascalia'] = $testo_d;
            $c['con_didascalia'] = $con;
        } else {
            $gettone = rtrim(strtr(base64_encode(random_bytes(32)), '+/', '-_'), '=');
            $pdo->prepare('INSERT INTO condivisioni (schermata, gettone, didascalia, con_didascalia, creata, confermata) VALUES (?,?,?,?,?,?)')
                ->execute([$id, $gettone, $testo_d, $con, $adesso, $confermata]);
            $c = ['id' => (int)$pdo->lastInsertId(), 'schermata' => $id, 'gettone' => $gettone, 'didascalia' => $testo_d,
                'con_didascalia' => $con, 'creata' => $adesso];
        }
        $pdo->exec('COMMIT');
    } catch (PDOException $e) {
        appunti_guasti('appunti momentaneamente non scrivibili: riprovate fra poco', $e);
    }
    rispondi(200, voce_condivisione($c));

// revoca: {id} della condivisione. Il collegamento smette subito di funzionare (condivisa.php risponde 404)
case 'revoca':
    $in = corpo();
    $id = id_valido($in['id'] ?? null, 'id');
    try {
        $st = db()->prepare('UPDATE condivisioni SET revocata = ? WHERE id = ? AND revocata IS NULL');
        $st->execute([$adesso, $id]);
    } catch (PDOException $e) {
        appunti_guasti('appunti momentaneamente non scrivibili: riprovate fra poco', $e);
    }
    rispondi(200, ['revocate' => $st->rowCount()]);

// salvataggi: la galleria dei salvataggi, da privato/salvataggi/indice.json (lo scrive salvataggi.py indicizza: i
// salvataggi di ScummVM). Senza l'indice, una galleria vuota. I percorsi sul disco
// non servono alla pagina e non escono di qui
case 'salvataggi':
    $vuota = ['aggiornato' => null, 'salvataggi' => [], 'indice' => false];
    if (!is_file(INDICE_SALVATAGGI)) {
        rispondi(200, $vuota);
    }
    $grezzo = filesize(INDICE_SALVATAGGI) <= 8 * 1024 * 1024 ? @file_get_contents(INDICE_SALVATAGGI) : false;
    $indice = is_string($grezzo) ? json_decode($grezzo, true) : null;
    if (!is_array($indice) || !is_array($indice['salvataggi'] ?? null)) {
        // una scrittura a meta' (salvataggi.py riscrive l'indice) o un indice guasto: la pagina riprova
        rispondi(503, ['errore' => 'indice dei salvataggi momentaneamente illeggibile', 'riprova' => true]);
    }
    $voci = [];
    foreach ($indice['salvataggi'] as $sv) {
        // solo i salvataggi di ScummVM, che si caricano dal gioco
        if (!is_array($sv) || !isset($sv['id']) || ($sv['motore'] ?? 'ScummVM') !== 'ScummVM') {
            continue;
        }
        unset($sv['percorso'], $sv['motore'], $sv['ripristinabile']);
        $sv['compagnia'] = array_values(array_filter(is_array($sv['compagnia'] ?? null) ? $sv['compagnia'] : [], 'is_array'));
        $voci[] = $sv;
    }
    rispondi(200, ['aggiornato' => is_string($indice['aggiornato'] ?? null) ? $indice['aggiornato'] : null,
        'salvataggi' => $voci, 'indice' => true]);

// ------------------------------------------------------------------ conversazioni (F5.6B, proposta 21; sola lettura)
// conversazioni&partita=N[&npc=M][&q=TESTO][&pagina=P]: le conversazioni della partita (la viva e quelle unite in lei;
// 0 la carriera, senza partita quella giocata per ultima), dalla piu' recente, CONV_PER_PAGINA per pagina. npc le
// restringe a un PNG; q cerca nel testo che il giocatore ha visto e nelle parole chieste (minuscole e accenti non
// contano; ogni parola di q deve esserci, nel testo o nel nome del PNG): allora ogni voce porta 'trovate', le prime
// CONV_TROVATE righe che combaciano ({i, chi, testo}). La ricerca usa la colonna 'cerca' del cronista (il testo piano,
// registro.per_cercare(), uguale a piano()); senza, legge le righe. Ogni voce: id, partita (la viva), sessione, npc
// (l'interlocutore, sql_interlocutore(): 202 per ogni guardia, 201 per ogni fuoco fatuo, e npc filtra su quello),
// attore (l'attore del gioco, anche temporaneo), nome, reale_inizio, reale_fine, gioco_inizio, gioco_fine
// ('M-GG-AAAA HH:MM'), x, y, z, luogo (il nome del luogo vicino o null), abbandonata (in un ramo che un caricamento ha
// lasciato), interrotta (il motore chiuso o un caricamento a meta'), troncata (oltre i limiti del motore), domande, righe
// (quante), chieste (le parole chieste). 'per_png' riassume tutte le conversazioni della partita per interlocutore (anche
// con npc): {npc, nome, conversazioni, domande, prima, ultima}. 'tabella' false: la cronaca non ha ancora il registro
// delle conversazioni
case 'conversazioni':
    $vuota = ['partita' => 0, 'tabella' => false, 'npc' => null, 'q' => '', 'pagina' => 1, 'pagine' => 0,
        'per_pagina' => CONV_PER_PAGINA, 'totale' => 0, 'conversazioni' => [], 'per_png' => []];
    $npc = isset($_GET['npc']) && $_GET['npc'] !== '' ? intero($_GET['npc'], 1, 255) : null;
    $q = testo($_GET['q'] ?? null, CONV_LUNGO_Q, 'q');
    $pagina = isset($_GET['pagina']) ? intero($_GET['pagina'], 1, 100000) : 1;
    try {
        $cr = cronaca();
        [$partita, $ids] = ambito($cr, partita_chiesta($cr));
        $vuota['partita'] = $partita;
        $sel = $cr ? campi_conversazioni($cr) : null;
        if (!$cr || !$sel || !$ids) {
            rispondi(200, ['npc' => $npc, 'q' => $q, 'pagina' => $pagina, 'tabella' => (bool)$sel] + $vuota);
        }
        $dove = 'partita IN (' . segnaposti($ids) . ')';
        $chi = sql_interlocutore($cr);     // le guardie per script (202), non per attore temporaneo
        $per_png = [];
        $st = $cr->prepare("SELECT $chi AS chi, COUNT(*) AS n, SUM(COALESCE(domande, 0)) AS d, MIN(reale_inizio) AS prima,
            MAX(reale_inizio) AS ultima FROM conversazioni WHERE $dove GROUP BY $chi ORDER BY MAX(reale_inizio) DESC");
        $st->execute($ids);
        foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
            $per_png[] = ['npc' => (int)$r['chi'], 'nome' => nome_png((int)$r['chi']), 'conversazioni' => (int)$r['n'],
                'domande' => (int)$r['d'], 'prima' => $r['prima'], 'ultima' => $r['ultima']];
        }
        $par = $ids;
        if ($npc !== null) {
            $dove .= " AND $chi = CAST(? AS INTEGER)";   // un'espressione non ha affinita': '202' non e' 202
            $par[] = $npc;
        }
        // le parole di q, piane; ognuna puo' essere anche nel nome del PNG (i PNG il cui nome la contiene)
        $parole = $q === '' ? [] : array_values(array_filter(preg_split('/\s+/u', piano($q)) ?: [], fn($p) => $p !== ''));
        $nomi = [];
        foreach ($parole as $p) {
            $nomi[$p] = array_keys(array_filter(nomi_png(), fn($n) => str_contains(piano($n), $p)));
        }
        $luoghi = luoghi_con_posto();
        $vive = [];
        $viva = function (mixed $p) use ($cr, &$vive): ?int {
            return $p === null ? null : ($vive[(int)$p] ??= gruppo($cr, (int)$p)[0]);
        };
        // una voce della pagina (con le righe che combaciano, se si cerca)
        $voce = function (array $r) use ($luoghi, $viva, $parole): array {
            $c = righe_conversazione($r['righe']);
            $v = ['partita' => $viva($r['partita'])] + voce_conversazione($r, $luoghi)
                + ['righe' => count($c['righe']), 'chieste' => liste_conversazione($r, $c)[0]];
            if ($parole) {
                $v['trovate'] = [];
                foreach (testo_cercabile($c['righe']) as $i => $t) {
                    if (array_filter($parole, fn($p) => str_contains($t, $p))) {
                        $v['trovate'][] = ['i' => $i, 'chi' => $c['righe'][$i]['chi'], 'testo' => $c['righe'][$i]['testo']];
                        if (count($v['trovate']) >= CONV_TROVATE) {
                            break;
                        }
                    }
                }
            }
            return $v;
        };
        $voci = [];
        $cerca_sql = in_array('cerca', colonne($cr, 'conversazioni'), true);
        if (!$parole || $cerca_sql) {
            foreach ($parole as $p) {
                $dove .= ' AND (instr(cerca, ?) > 0' . ($nomi[$p] ? " OR $chi IN (" . implode(',', array_map('intval', $nomi[$p])) . ')' : '') . ')';
                $par[] = $p;
            }
            $st = $cr->prepare("SELECT COUNT(*) FROM conversazioni WHERE $dove");
            $st->execute($par);
            $totale = (int)$st->fetchColumn();
            $st = $cr->prepare("SELECT $sel FROM conversazioni WHERE $dove ORDER BY reale_inizio DESC, id DESC LIMIT "
                . CONV_PER_PAGINA . ' OFFSET ' . (($pagina - 1) * CONV_PER_PAGINA));
            $st->execute($par);
            foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
                $voci[] = $voce($r);
            }
        } else {
            // una cronaca senza la colonna 'cerca': si leggono le righe, al piu' CONV_SCANSIONE conversazioni
            $st = $cr->prepare("SELECT $sel FROM conversazioni WHERE $dove ORDER BY reale_inizio DESC, id DESC LIMIT " . CONV_SCANSIONE);
            $st->execute($par);
            $totale = 0;
            $da = ($pagina - 1) * CONV_PER_PAGINA;
            while (($r = $st->fetch(PDO::FETCH_ASSOC)) !== false) {
                $tutto = implode("\n", testo_cercabile(righe_conversazione($r['righe'])['righe']));
                foreach ($parole as $p) {
                    if (!str_contains($tutto, $p) && !in_array(interlocutore($r), $nomi[$p], true)) {
                        continue 2;
                    }
                }
                $totale++;
                if ($totale > $da && count($voci) < CONV_PER_PAGINA) {
                    $voci[] = $voce($r);
                }
            }
        }
        rispondi(200, ['partita' => $partita, 'tabella' => true, 'npc' => $npc, 'q' => $q, 'pagina' => $pagina,
            'pagine' => (int)ceil($totale / CONV_PER_PAGINA), 'per_pagina' => CONV_PER_PAGINA, 'totale' => $totale,
            'conversazioni' => $voci, 'per_png' => $per_png]);
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }

// conversazione&id=N: una conversazione intera, la voce di 'conversazioni' con le righe ({chi: png|avatar|narratore,
// testo, parola se e' una domanda, evidenziate: le parole chiave evidenziate in quella riga}), le parole chieste e
// quelle evidenziate e non chieste. 404 se non c'e'
case 'conversazione':
    $id = intero($_GET['id'] ?? null, 1, PHP_INT_MAX);
    try {
        $cr = cronaca();
        $sel = $cr ? campi_conversazioni($cr) : null;
        if (!$sel) {
            rispondi(404, ['errore' => 'conversazione non trovata']);
        }
        $st = $cr->prepare("SELECT $sel FROM conversazioni WHERE id = ?");
        $st->execute([$id]);
        $r = $st->fetch(PDO::FETCH_ASSOC);
        if (!$r) {
            rispondi(404, ['errore' => 'conversazione non trovata']);
        }
        $c = righe_conversazione($r['righe']);
        [$chieste, $non_chieste] = liste_conversazione($r, $c);
        $v = voce_conversazione($r, luoghi_con_posto());
        if ($v['partita'] !== null) {
            $v['partita'] = gruppo($cr, $v['partita'])[0];
        }
        rispondi(200, ['conversazione' => $v + ['righe' => $c['righe'], 'chieste' => $chieste,
            'evidenziate_non_chieste' => $non_chieste]]);
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }

// parole&partita=N&npc=M: le parole di un PNG nella partita (la viva e quelle unite; dalla tabella parole_png del
// cronista; il PNG e' l'interlocutore, sql_interlocutore(): 202 tutte le guardie, 201 i fuochi fatui): 'chieste' (chieste almeno una volta), 'viste' (lette evidenziate almeno una volta) e 'mai_chieste' (viste e
// mai chieste), ognuna [{parola, chiesta, vista, prima_reale}] in ordine alfabetico; chiesta e vista sono i numeri della
// tabella (0 = no). Senza npc, 'per_png': per ogni PNG quante sono le chieste, le viste e le mai chieste. Una cronaca
// senza parole_png ma col registro le ricava dalle conversazioni ('origine' 'conversazioni' invece di 'parole_png'), con
// la prima regola di TELEMETRIA.md §8.3 (le prime quattro lettere)
case 'parole':
    $npc = isset($_GET['npc']) && $_GET['npc'] !== '' ? intero($_GET['npc'], 1, 255) : null;
    $vuota = ['partita' => 0, 'npc' => $npc, 'tabella' => false, 'origine' => null];
    $vuota += $npc === null ? ['per_png' => []] : ['chieste' => [], 'viste' => [], 'mai_chieste' => []];
    try {
        $cr = cronaca();
        [$partita, $ids] = ambito($cr, partita_chiesta($cr));
        $vuota['partita'] = $partita;
        if (!$cr || !$ids) {
            rispondi(200, $vuota);
        }
        // parola => [chiesta, vista, prima_reale] per ogni PNG; la stessa parola in due partite del gruppo si somma
        $tutte = [];
        $origine = null;
        $par = $ids;
        if ($npc !== null) {
            $par[] = $npc;
        }
        // parole_png ha in npc l'interlocutore (registro.py: le guardie sotto 202); le conversazioni lo calcolano
        if (campi($cr, 'parole_png', ['parola'], ['partita', 'npc', 'parola', 'chiesta', 'vista'])) {
            $filtro = $npc !== null ? ' AND npc = ?' : '';
            $origine = 'parole_png';
            $pr = in_array('prima_reale', colonne($cr, 'parole_png'), true) ? 'prima_reale' : 'NULL AS prima_reale';
            $st = $cr->prepare("SELECT npc, parola, chiesta, vista, $pr FROM parole_png WHERE partita IN (" . segnaposti($ids) . ")$filtro");
            $st->execute($par);
            foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
                if (!is_string($r['parola']) || trim($r['parola']) === '') {
                    continue;
                }
                $t = &$tutte[(int)$r['npc']][$r['parola']];
                $t ??= [0, 0, null];
                $t[0] += max(0, (int)$r['chiesta']);
                $t[1] += max(0, (int)$r['vista']);
                if ($r['prima_reale'] !== null && ($t[2] === null || strcmp((string)$r['prima_reale'], (string)$t[2]) < 0)) {
                    $t[2] = (string)$r['prima_reale'];
                }
                unset($t);
            }
        } elseif (campi_conversazioni($cr)) {
            // senza la tabella delle parole: dalle conversazioni (nell'ordine), confrontando senza maiuscole e accenti
            $origine = 'conversazioni';
            $chi = sql_interlocutore($cr);
            $filtro = $npc !== null ? " AND $chi = CAST(? AS INTEGER)" : '';
            $st = $cr->prepare("SELECT $chi AS npc, reale_inizio, righe FROM conversazioni WHERE partita IN (" . segnaposti($ids) . ")$filtro"
                . ' ORDER BY reale_inizio, id LIMIT ' . CONV_SCANSIONE);
            $st->execute($par);
            $forma = [];
            while (($r = $st->fetch(PDO::FETCH_ASSOC)) !== false) {
                $c = righe_conversazione($r['righe']);
                $k = (int)$r['npc'];
                $segna = function (string $p, int $i) use (&$tutte, &$forma, $k, $r): void {
                    $chiave = piano($p);
                    $forma[$k][$chiave] ??= $p;
                    $t = &$tutte[$k][$forma[$k][$chiave]];
                    $t ??= [0, 0, $r['reale_inizio']];
                    $t[$i]++;
                    unset($t);
                };
                foreach ($c['righe'] as $riga) {
                    foreach ($riga['evidenziate'] ?? [] as $p) {
                        $segna($p, 1);
                    }
                }
                foreach ($c['chieste'] as $p) {
                    $segna($p, 0);
                }
            }
            // la regola del gioco (TELEMETRIA.md §8.3, 1): una parola vista e' chiesta se una domanda allo stesso PNG
            // comincia con le sue prime quattro lettere (senza accenti)
            foreach ($tutte as $k => &$parole) {
                $domande = array_map(fn($p) => piano((string)$p), array_keys(array_filter($parole, fn($t) => $t[0] > 0)));
                foreach ($parole as $p => &$t) {
                    $chiave = mb_substr(piano((string)$p), 0, 4);
                    if ($t[0] === 0 && $t[1] > 0 && array_filter($domande, fn($d) => str_starts_with($d, $chiave))) {
                        $t[0] = 1;
                    }
                }
                unset($t);
            }
            unset($parole);
        }
        if ($origine === null) {
            rispondi(200, $vuota);
        }
        $voce = fn(string $p, array $t): array => ['parola' => $p, 'chiesta' => $t[0], 'vista' => $t[1], 'prima_reale' => $t[2]];
        if ($npc === null) {
            $per_png = [];
            foreach ($tutte as $k => $parole) {
                $per_png[] = ['npc' => $k, 'nome' => nome_png($k),
                    'chieste' => count(array_filter($parole, fn($t) => $t[0] > 0)),
                    'viste' => count(array_filter($parole, fn($t) => $t[1] > 0)),
                    'mai_chieste' => count(array_filter($parole, fn($t) => $t[1] > 0 && $t[0] === 0))];
            }
            usort($per_png, fn($a, $b) => $a['npc'] <=> $b['npc']);
            rispondi(200, ['partita' => $partita, 'npc' => null, 'tabella' => true, 'origine' => $origine, 'per_png' => $per_png]);
        }
        $parole = $tutte[$npc] ?? [];
        uksort($parole, fn($a, $b) => strcmp(piano((string)$a), piano((string)$b)) ?: strcmp((string)$a, (string)$b));
        $chieste = $viste = $mai = [];
        foreach ($parole as $p => $t) {
            $v = $voce((string)$p, $t);
            if ($t[0] > 0) {
                $chieste[] = $v;
            }
            if ($t[1] > 0) {
                $viste[] = $v;
                if ($t[0] === 0) {
                    $mai[] = $v;
                }
            }
        }
        rispondi(200, ['partita' => $partita, 'npc' => $npc, 'nome' => nome_png($npc), 'tabella' => true, 'origine' => $origine,
            'chieste' => $chieste, 'viste' => $viste, 'mai_chieste' => $mai]);
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }

// resoconto&sessione=S: il resoconto della sessione che il cronista scrive alla chiusura (tabella resoconti: testo e
// dati JSON, coi bollettini delle battaglie): {resoconto: {sessione, partita (la viva), testo, dati} o null, tabella}.
// Con sessioni=1,2,3 (al piu' MAX_RESOCONTI) piu' resoconti in una volta: {resoconti: {S: {...}}, tabella}, solo quelli
// che ci sono (per le carte del Diario)
case 'resoconto':
    $chieste = [];
    if (isset($_GET['sessioni'])) {
        nessuno($_GET, 'sessione');
        foreach (explode(',', (string)$_GET['sessioni'], MAX_RESOCONTI + 1) as $s) {
            $chieste[] = id_valido(trim($s), 'sessioni');
        }
        if (count($chieste) > MAX_RESOCONTI) {
            rispondi(400, ['errore' => 'troppe sessioni (al più ' . MAX_RESOCONTI . ')']);
        }
        $chieste = array_values(array_unique($chieste));
    } else {
        $chieste = [id_valido($_GET['sessione'] ?? null, 'sessione')];
    }
    $molti = isset($_GET['sessioni']);
    try {
        $cr = cronaca();
        if (!$cr || !campi($cr, 'resoconti', ['sessione'], ['sessione', 'testo'])) {
            rispondi(200, ($molti ? ['resoconti' => (object)[]] : ['resoconto' => null]) + ['tabella' => false]);
        }
        $ci = colonne($cr, 'resoconti');
        $st = $cr->prepare('SELECT sessione, ' . (in_array('partita', $ci, true) ? 'partita' : 'NULL AS partita') . ', testo, '
            . (in_array('dati', $ci, true) ? 'dati' : 'NULL AS dati') . ' FROM resoconti WHERE sessione IN (' . segnaposti($chieste) . ')');
        $st->execute($chieste);
        $trovati = [];
        foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
            $dati = is_string($r['dati']) ? json_decode($r['dati'], true) : null;
            $trovati[(string)$r['sessione']] = ['sessione' => (int)$r['sessione'],
                'partita' => $r['partita'] === null ? null : gruppo($cr, (int)$r['partita'])[0],
                'testo' => (string)$r['testo'], 'dati' => is_array($dati) ? $dati : null];
        }
        rispondi(200, ($molti ? ['resoconti' => (object)$trovati] : ['resoconto' => $trovati[(string)$chieste[0]] ?? null]) + ['tabella' => true]);
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }

// ------------------------------------------------------------------ salute (sola lettura)
// salute: che cosa funziona e che cosa no, per le pagine che ricevono un errore che non passa e per chi installa il sito:
// moduli di PHP, cartelle, i due database (grandezza, tabelle, versione dello schema), l'eta' dello stato dal vivo, il
// cronista (il battito privato/cronista.stato che scrive cronista.py: formato in LEGGIMI.md, «Il cronista e' vivo?»).
// 'problemi' li elenca in parole; vuoto se va tutto bene. Nessun percorso del disco esce di qui
case 'salute':
    $problemi = [];
    $moduli = [];
    foreach (['pdo_sqlite', 'mbstring', 'gd', 'intl', 'zlib'] as $m) {
        $moduli[$m] = extension_loaded($m);
    }
    if (!$moduli['gd']) {
        $problemi[] = 'manca il modulo PHP gd: i ritratti personali non si caricano';
    }
    $cartelle = ['privato' => is_dir(DIR_PRIVATA), 'appunti' => is_dir(dirname(DB_APPUNTI)),
        'appunti_scrivibile' => is_dir(dirname(DB_APPUNTI)) && is_writable(dirname(DB_APPUNTI)), 'schermate' => is_dir(DIR_SCHERMATE)];
    if (!$cartelle['privato']) {
        $problemi[] = 'manca la cartella privato/ (la crea mappa/pubblica.sh)';
    } elseif (!$cartelle['appunti']) {
        $problemi[] = 'manca la cartella privato/appunti (la crea mappa/pubblica.sh): niente appunti';
    } elseif (!$cartelle['appunti_scrivibile']) {
        $problemi[] = 'il server non può scrivere in privato/appunti: gli appunti non si salvano';
    }
    // la cronaca: aperta qui con un'attesa breve, per non restare appesi a un cronista che scrive
    clearstatcache();
    $cronaca = ['c_e' => is_file(DB_CRONACA), 'byte' => is_file(DB_CRONACA) ? filesize(DB_CRONACA) : 0, 'leggibile' => false,
        'tabelle' => 0, 'schema' => null, 'partite' => 0, 'errore' => null];
    if ($cronaca['c_e'] && $cronaca['byte'] > 0) {
        try {
            $cr = new PDO('sqlite:' . DB_CRONACA, null, null,
                [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY]);
            $cr->exec('PRAGMA busy_timeout = 500');
            $cronaca['tabelle'] = (int)$cr->query("SELECT COUNT(*) FROM sqlite_master WHERE type = 'table'")->fetchColumn();
            $cronaca['schema'] = (int)$cr->query('PRAGMA user_version')->fetchColumn();
            $cronaca['partite'] = colonne($cr, 'partite') ? (int)$cr->query('SELECT COUNT(*) FROM partite')->fetchColumn() : 0;
            $cronaca['leggibile'] = true;
        } catch (PDOException $e) {
            $cronaca['errore'] = guasto_passeggero($e) ? 'occupata o momentaneamente illeggibile' : motivo_guasto($e);
            if (!guasto_passeggero($e)) {
                $problemi[] = 'la cronaca non si legge: ' . $cronaca['errore'];
            }
        }
    }
    $appunti = ['c_e' => is_file(DB_APPUNTI), 'byte' => is_file(DB_APPUNTI) ? filesize(DB_APPUNTI) : 0, 'schema' => null,
        'schema_atteso' => SCHEMA_APPUNTI, 'errore' => null];
    if ($appunti['c_e']) {
        try {
            $ap = new PDO('sqlite:' . DB_APPUNTI, null, null,
                [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY]);
            $ap->exec('PRAGMA busy_timeout = 500');
            $appunti['schema'] = (int)$ap->query('PRAGMA user_version')->fetchColumn();
        } catch (PDOException $e) {
            $appunti['errore'] = guasto_passeggero($e) ? 'occupati o momentaneamente illeggibili' : motivo_guasto($e);
            if (!guasto_passeggero($e)) {
                $problemi[] = 'gli appunti non si leggono: ' . $appunti['errore'];
            }
        }
    }
    $vivo = ['c_e' => is_file(STATO_VIVO), 'eta' => is_file(STATO_VIVO) ? time() - (int)filemtime(STATO_VIVO) : null];
    // il cronista: il suo battito (vivo se recente e non chiuso), o almeno il lucchetto
    $battito_file = DIR_PRIVATA . '/cronista.stato';
    $b = is_file($battito_file) && filesize($battito_file) <= 65536 ? json_decode((string)@file_get_contents($battito_file), true) : null;
    $cronista = ['battito' => is_array($b), 'vivo' => null, 'stato' => null, 'eta_battito' => null, 'errore' => null,
        'errori_di_fila' => null, 'fine' => null, 'motivo' => null, 'lucchetto' => is_file(DIR_PRIVATA . '/cronista.lock')];
    if (is_array($b)) {
        $ogni = is_int($b['battito_ogni'] ?? null) && $b['battito_ogni'] > 0 ? $b['battito_ogni'] : 5;
        $cronista['stato'] = is_string($b['stato'] ?? null) ? $b['stato'] : null;
        $cronista['eta_battito'] = is_int($b['battito'] ?? null) ? time() - $b['battito'] : null;
        $cronista['vivo'] = in_array($cronista['stato'], ['avvio', 'al lavoro', 'in chiusura'], true)
            && $cronista['eta_battito'] !== null && $cronista['eta_battito'] <= 3 * $ogni + 5;
        $cronista['errore'] = is_array($b['errore'] ?? null) && is_string($b['errore']['testo'] ?? null)
            ? ['quando' => is_int($b['errore']['quando'] ?? null) ? gmdate('Y-m-d\TH:i:s\Z', $b['errore']['quando']) : null,
                'testo' => mb_substr($b['errore']['testo'], 0, 500)] : null;
        $cronista['errori_di_fila'] = is_int($b['errori_di_fila'] ?? null) ? $b['errori_di_fila'] : null;
        $cronista['fine'] = is_int($b['fine'] ?? null) ? gmdate('Y-m-d\TH:i:s\Z', $b['fine']) : null;
        $cronista['motivo'] = is_string($b['motivo'] ?? null) ? mb_substr($b['motivo'], 0, 200) : null;
        if ($cronista['stato'] === 'fermo') {
            $problemi[] = 'il cronista si è fermato' . ($cronista['motivo'] ? ' (' . $cronista['motivo'] . ')' : '');
        } elseif (!$cronista['vivo'] && $cronista['stato'] !== 'chiuso') {
            $problemi[] = 'il cronista non dà segni di vita da ' . ($cronista['eta_battito'] ?? '?') . ' secondi';
        } elseif ($cronista['vivo'] && ($cronista['errori_di_fila'] ?? 0) > 0) {
            $problemi[] = 'il cronista è vivo ma sbaglia (' . $cronista['errori_di_fila'] . ' errori di fila)';
        }
    }
    rispondi(200, ['php' => ['versione' => PHP_VERSION, 'server' => PHP_SAPI, 'moduli' => $moduli], 'cartelle' => $cartelle,
        'cronaca' => $cronaca, 'appunti' => $appunti, 'vivo' => $vivo, 'cronista' => $cronista, 'problemi' => $problemi]);

// ------------------------------------------------------------------ Personaggi e ritratti (F5.3, altri file)
// le azioni della pagina Personaggi e dei ritratti sostitutivi stanno in inc/ (negata all'accesso diretto): qui solo
// l'inoltro, nello stesso ambito (funzioni, $azione e $adesso di questo file). Senza il file l'azione non c'e' ancora
case 'personaggi':
case 'ritratti':
case 'ritratto_carica':
case 'ritratto_elimina':
case 'ritratto_attiva':
    $inoltro = __DIR__ . '/inc/' . ($azione === 'personaggi' ? 'api_personaggi.php' : 'api_ritratti.php');
    if (!is_file($inoltro)) {
        rispondi(404, ['errore' => 'azione non ancora disponibile']);
    }
    require $inoltro;
    rispondi(500, ['errore' => 'azione senza risposta']);

// onda 2 (audit del 15/12/2026): il cammino delle virtu' e l'epilogo «Che ne e' stato di Britannia» (inc/api_epilogo.php)
case 'epilogo':
    if (!is_file(__DIR__ . '/inc/api_epilogo.php')) {
        rispondi(404, ['errore' => 'azione non ancora disponibile']);
    }
    require __DIR__ . '/inc/api_epilogo.php';
    rispondi(500, ['errore' => 'azione senza risposta']);

// onda 2: la Biblioteca dell'Avatar (testi letti, taccuino dei mantra, canzoniere; inc/api_biblioteca.php)
case 'biblioteca':
    if (!is_file(__DIR__ . '/inc/api_biblioteca.php')) {
        rispondi(404, ['errore' => 'azione non ancora disponibile']);
    }
    require __DIR__ . '/inc/api_biblioteca.php';
    rispondi(500, ['errore' => 'azione senza risposta']);

// onda 2, Mappa viva: l'oro passato di mano nei dialoghi, per i segni sulla curva dell'oro (inc/api_mappa.php); onda 4: gli
// oggetti gia' raccolti, che cosa si sa dei passaggi («Come ci arrivo») e «Quando vi perdete» (guida.php)
case 'oro_eventi':
case 'oggetti_presi':
case 'strada_stato':
case 'smarriti':
    if (!is_file(__DIR__ . '/inc/api_mappa.php')) {
        rispondi(404, ['errore' => 'azione non ancora disponibile']);
    }
    require __DIR__ . '/inc/api_mappa.php';
    rispondi(500, ['errore' => 'azione senza risposta']);

// onda 2, DIARIO: voci di taverna, quasi fatti, missioni ferme e parole mai chieste (inc/api_diario.php)
case 'diario_extra':
    if (!is_file(__DIR__ . '/inc/api_diario.php')) {
        rispondi(404, ['errore' => 'azione non ancora disponibile']);
    }
    require __DIR__ . '/inc/api_diario.php';
    rispondi(500, ['errore' => 'azione senza risposta']);

// onda 4: il leggio, tutto cio' che mostra la pagina per il telefono in una risposta sola (inc/api_leggio.php)
case 'leggio':
    if (!is_file(__DIR__ . '/inc/api_leggio.php')) {
        rispondi(404, ['errore' => 'azione non ancora disponibile']);
    }
    require __DIR__ . '/inc/api_leggio.php';
    rispondi(500, ['errore' => 'azione senza risposta']);

default:
    rispondi(404, ['errore' => 'azione sconosciuta']);
}
