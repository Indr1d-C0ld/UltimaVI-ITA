<?php
/**
 * API dei ritratti personali (F5.3, decisione D17a): la parte del sito. Si include da api.php, che inoltra qui le
 * azioni 'ritratti', 'ritratto_carica', 'ritratto_elimina' e 'ritratto_attiva' dopo i suoi controlli (Basic Auth,
 * X-Richiesta: u6mappa per ogni POST) e usa rispondi(), db(), corpo(), leggi_appunti(), appunti_guasti(),
 * DIR_PRIVATA, $azione e $adesso di api.php. inc/ nega l'accesso diretto (inc/.htaccess).
 *
 * Che cosa tiene il sito (appunti.sqlite e privato/appunti/, l'unica cartella in cui scrive Apache):
 *   tabella ritratti (chiave TEXT PRIMARY KEY, caricato TEXT NOT NULL, attivo INTEGER NOT NULL DEFAULT 1);
 *   il file caricato in privato/appunti/ritratti/<chiave>.png, riscritto da GD (niente blocchi del client).
 * Le chiavi: 'png-NNN' (NNN a tre cifre, 002-255: la voce NNN-1 di PORTRAIT.A e .B, lo stesso numero di
 * assets/u6/ritratti/NNN.png) e 'avatar-K' (K 0-11, PORTRAIT.Z; assets/u6/ritratti/avatar-K.png). Il nome del file
 * viene solo dalla chiave convalidata con RITRATTI_CHIAVE, mai da cio' che manda il client.
 * Il gioco lo cambia mappa/ritratti.py ('applica', dai lanciatori prima di avviare il gioco): convalida di nuovo i
 * caricati attivi, riscrive PORTRAIT.A/B/Z di build/ul6 e lascia l'esito in privato/ritratti/stato.json, che qui si
 * legge soltanto. Un ritratto caricato o acceso entra nel gioco al prossimo avvio; uno spento o eliminato ne esce
 * al prossimo avvio (con un gioco gia' acceso 'applica' non cambia niente: vale l'avvio dopo ancora).
 * ritratti.py non si fida di cio' che il sito scrive: rilegge la tabella senza fidarsi dello schema (una VIEW o una
 * tabella diversa al posto di questa valgono «appunti illeggibili»; lo schema che si aspetta e' SQL_RITRATTI di
 * ritratti.py, uguale a ritratti_tabella() qui e a db() di api.php: chi lo cambia qui lo cambia anche la').
 * Lo storico: ritratti.py tiene in privato/ritratti/storico.json i periodi in cui ogni ritratto personale e' stato nel
 * gioco, con una copia in privato/ritratti/storico/ che resta anche dopo l'eliminazione qui (l'Archivio la usa per
 * chiedere conferma prima di condividere una schermata scattata quando quel ritratto c'era). Il sito non li scrive.
 *
 * I colori ammessi (gli stessi di ritratti.py e di assets/ritratti.js: chi ne cambia uno cambia gli altri): quelli
 * di assets/u6/tavolozza.json (U6PAL, v*4 + v//16) meno gli indici e0-fb, che il motore fa ruotare, e ff, che il
 * dialogo disegna trasparente; un colore che c'e' anche a un indice ammesso vale (il nero, il bianco...).
 *
 * Le azioni:
 *   GET  ritratti            {ritratti: [{chiave, caricato, attivo, stato, motivo, immagine, originale}],
 *                             in_gioco: [chiavi applicate all'ultimo avvio], applicazione: {aggiornato, comando,
 *                             esito, errore, appunti, storico} | null}
 *        stato: 'applicato' (nel gioco), 'in_attesa' (entra al prossimo avvio), 'rifiutato' (ritratti.py l'ha
 *        scartato: motivo), 'da_togliere' (spento, esce al prossimo avvio), 'spento'. Il confronto con stato.json
 *        e' sull'impronta (sha256) del file caricato: un ricaricamento torna 'in_attesa'.
 *   GET  ritratti&immagine=CHIAVE   il PNG caricato (image/png); 404 se non c'e'. In 'immagine' dell'elenco
 *        l'indirizzo porta la versione (&v=caricato), quindi si puo' tenere in cache.
 *   POST ritratto_carica&chiave=CHIAVE   corpo: il PNG (Content-Type image/png), al piu' RITRATTI_MASSIMO byte,
 *        56x64, ogni pixel opaco e di un colore ammesso (controllo con GD). Lo accende. -> {chiave, caricato,
 *        attivo: true, immagine}
 *   POST ritratto_elimina {chiave}            toglie la riga e il file -> {chiave, eliminati}
 *   POST ritratto_attiva  {chiave, attivo}    attivo true/false (anche 1/0) -> {chiave, attivo}; 404 se non c'e'
 *
 * Privacy: un ritratto personale non esce mai dal sito protetto (condivisa.php non lo serve); l'Archivio avvisa se
 * una schermata da condividere ne contiene uno, anche uno cambiato o tolto dopo lo scatto (lo storico).
 * 'ritratto_elimina' toglie la riga e il caricato; la copia nello storico resta (e' di chi gioca, non di Apache).
 */
declare(strict_types=1);

if (!function_exists('rispondi')) {       // solo da api.php
    http_response_code(404);
    exit;
}

const RITRATTI_CARTELLA = DIR_PRIVATA . '/appunti/ritratti';
const RITRATTI_STATO = DIR_PRIVATA . '/ritratti/stato.json';
const RITRATTI_TAVOLOZZA = __DIR__ . '/../assets/u6/tavolozza.json';
const RITRATTI_MASSIMO = 65536;          // un PNG 56x64 RGBA ne pesa al piu' 15 KB; come MASSIMO_PNG di ritratti.py
const RITRATTI_LARGO = 56;
const RITRATTI_ALTO = 64;
const RITRATTI_CHIAVE = '/^(?:png-(?:00[2-9]|0[1-9][0-9]|1[0-9][0-9]|2[0-4][0-9]|25[0-5])|avatar-(?:[0-9]|1[01]))$/D';

/** La chiave convalidata (stringa esatta, niente spazi o zeri in piu'), o 400. */
function ritratti_chiave(mixed $v): string
{
    if (!is_string($v) || !preg_match(RITRATTI_CHIAVE, $v)) {
        rispondi(400, ['errore' => $v === null ? 'manca la chiave del ritratto' : 'chiave del ritratto non valida']);
    }
    return $v;
}

function ritratti_tabella(PDO $pdo): PDO
{
    $pdo->exec('CREATE TABLE IF NOT EXISTS ritratti (chiave TEXT PRIMARY KEY, caricato TEXT NOT NULL,
        attivo INTEGER NOT NULL DEFAULT 1)');
    return $pdo;
}

/** Il file caricato di una chiave gia' convalidata. */
function ritratti_file(string $chiave): string
{
    return RITRATTI_CARTELLA . '/' . $chiave . '.png';
}

/** L'immagine originale del gioco, per la pagina. */
function ritratti_originale(string $chiave): string
{
    return str_starts_with($chiave, 'avatar-') ? "assets/u6/ritratti/$chiave.png"
        : 'assets/u6/ritratti/' . substr($chiave, 4) . '.png';
}

function ritratti_url(string $chiave, string $caricato): string
{
    return 'api.php?azione=ritratti&immagine=' . $chiave . '&v=' . rawurlencode($caricato);
}

/**
 * Il percorso vero di un file caricato, se e' un file regolare dentro la cartella dei ritratti (niente link
 * simbolici, niente percorsi che escono): null altrimenti.
 */
function ritratti_file_sicuro(string $chiave): ?string
{
    $f = ritratti_file($chiave);
    if (is_link(RITRATTI_CARTELLA) || is_link($f) || !is_file($f)) {
        return null;
    }
    $cartella = realpath(RITRATTI_CARTELLA);
    $vero = realpath($f);
    return $cartella !== false && $vero !== false && dirname($vero) === $cartella ? $vero : null;
}

/** Colore 0xRRGGBB -> true, per i colori ammessi. */
function ritratti_ammessi(): array
{
    $t = json_decode((string)@file_get_contents(RITRATTI_TAVOLOZZA), true);
    if (!is_array($t) || !is_array($t['colori'] ?? null) || count($t['colori']) !== 256) {
        error_log('api_ritratti.php: tavolozza illeggibile (' . RITRATTI_TAVOLOZZA . ')');
        rispondi(500, ['errore' => 'manca la tavolozza del gioco (assets/u6/tavolozza.json)']);
    }
    $ammessi = [];
    foreach ($t['colori'] as $hex => $colore) {
        $i = hexdec((string)$hex);
        if (($i >= 0xe0 && $i <= 0xfb) || $i === 0xff) {
            continue;
        }
        if (is_string($colore) && preg_match('/^#[0-9a-f]{6}$/i', $colore)) {
            $ammessi[hexdec(substr($colore, 1))] = true;
        }
    }
    return $ammessi;
}

/**
 * Convalida il PNG ricevuto e lo riscrive con GD: 56x64, ogni pixel opaco e di un colore ammesso. Restituisce i
 * byte da salvare (solo i pixel: nessun blocco di testo o di metadati del client arriva sul disco).
 */
function ritratti_convalida(string $png): string
{
    if (!str_starts_with($png, "\x89PNG\r\n\x1a\n") || strlen($png) < 33 || substr($png, 12, 4) !== 'IHDR') {
        rispondi(400, ['errore' => 'serve un\'immagine PNG']);
    }
    [, $largo, $alto] = unpack('N2', substr($png, 16, 8));
    if ($largo !== RITRATTI_LARGO || $alto !== RITRATTI_ALTO) {     // prima di decomprimere
        rispondi(400, ['errore' => "il ritratto dev'essere di " . RITRATTI_LARGO . 'x' . RITRATTI_ALTO
            . " pixel (arrivato: {$largo}x{$alto})"]);
    }
    $im = @imagecreatefromstring($png);
    if (!$im instanceof GdImage || imagesx($im) !== RITRATTI_LARGO || imagesy($im) !== RITRATTI_ALTO) {
        rispondi(400, ['errore' => 'PNG illeggibile']);
    }
    $ammessi = ritratti_ammessi();
    $vero = imageistruecolor($im);
    for ($y = 0; $y < RITRATTI_ALTO; $y++) {
        for ($x = 0; $x < RITRATTI_LARGO; $x++) {
            $c = imagecolorat($im, $x, $y);
            if ($vero) {
                $alfa = ($c >> 24) & 0x7f;
                $rgb = $c & 0xffffff;
            } else {
                $k = imagecolorsforindex($im, $c);
                $alfa = $k['alpha'];
                $rgb = ($k['red'] << 16) | ($k['green'] << 8) | $k['blue'];
            }
            if ($alfa !== 0) {
                rispondi(400, ['errore' => "il ritratto non può avere parti trasparenti (pixel $x,$y)"]);
            }
            if (!isset($ammessi[$rgb])) {
                rispondi(400, ['errore' => sprintf('colore #%06x fuori dalla tavolozza del gioco (pixel %d,%d)', $rgb, $x, $y)]);
            }
        }
    }
    imagesavealpha($im, false);
    ob_start();
    $ok = imagepng($im, null, 9);
    $out = (string)ob_get_clean();
    if (!$ok || $out === '') {
        rispondi(500, ['errore' => 'il ritratto non si riscrive']);
    }
    return $out;
}

/** Crea la cartella dei caricati (www-data, il gruppo per chi gioca viene dal setgid di privato/appunti). */
function ritratti_cartella(): void
{
    if (!is_dir(dirname(RITRATTI_CARTELLA))) {
        appunti_guasti();                 // manca privato/appunti: la crea pubblica.sh
    }
    if (is_link(RITRATTI_CARTELLA) || (file_exists(RITRATTI_CARTELLA) && !is_dir(RITRATTI_CARTELLA))) {
        error_log('api_ritratti.php: ' . RITRATTI_CARTELLA . ' non e\' una cartella');
        rispondi(500, ['errore' => 'la cartella dei ritratti non è una cartella']);
    }
    if (!is_dir(RITRATTI_CARTELLA) && !@mkdir(RITRATTI_CARTELLA, 0750) && !is_dir(RITRATTI_CARTELLA)) {
        rispondi(503, ['errore' => 'la cartella dei ritratti non si crea', 'riprova' => true]);
    }
}

/** Scrive il file con un nome temporaneo nuovo (creazione esclusiva) e un rename: chi legge vede il vecchio o il nuovo. */
function ritratti_scrivi(string $chiave, string $dati): void
{
    ritratti_cartella();
    $tmp = RITRATTI_CARTELLA . '/.carica-' . bin2hex(random_bytes(8)) . '.tmp';
    $f = @fopen($tmp, 'xb');
    if ($f === false) {
        rispondi(503, ['errore' => 'il ritratto non si salva', 'riprova' => true]);
    }
    @chmod($tmp, 0640);
    $scritti = fwrite($f, $dati);
    fclose($f);
    if ($scritti !== strlen($dati) || !@rename($tmp, ritratti_file($chiave))) {
        @unlink($tmp);
        rispondi(503, ['errore' => 'il ritratto non si salva', 'riprova' => true]);
    }
}

/** privato/ritratti/stato.json, scritto da ritratti.py (vuoto se non c'e' ancora o non si legge). */
function ritratti_stato(): array
{
    if (!is_file(RITRATTI_STATO)) {
        return [];
    }
    $s = json_decode((string)@file_get_contents(RITRATTI_STATO), true);
    return is_array($s) ? $s : [];
}

switch ($azione) {
case 'ritratti':
    if (isset($_GET['immagine'])) {
        $chiave = ritratti_chiave($_GET['immagine']);
        $f = ritratti_file_sicuro($chiave);
        if ($f === null) {
            rispondi(404, ['errore' => 'nessun ritratto personale per questa chiave']);
        }
        $dati = @file_get_contents($f, false, null, 0, RITRATTI_MASSIMO + 1);
        if (!is_string($dati) || $dati === '' || strlen($dati) > RITRATTI_MASSIMO) {
            rispondi(404, ['errore' => 'nessun ritratto personale per questa chiave']);
        }
        header('Content-Type: image/png');
        header('Cache-Control: private, max-age=604800');
        header('Content-Length: ' . strlen($dati));
        echo $dati;
        exit;
    }
    $righe = leggi_appunti(function (PDO $pdo): array {
        return ritratti_tabella($pdo)->query('SELECT chiave, caricato, attivo FROM ritratti ORDER BY chiave')
            ->fetchAll(PDO::FETCH_ASSOC);
    }, []);
    $stato = ritratti_stato();
    $esiti = is_array($stato['chiavi'] ?? null) ? $stato['chiavi'] : [];
    $in_gioco = array_values(array_filter(is_array($stato['applicati'] ?? null) ? $stato['applicati'] : [],
        fn($k): bool => is_string($k) && preg_match(RITRATTI_CHIAVE, $k) === 1));
    $elenco = [];
    foreach ($righe as $r) {
        $chiave = (string)$r['chiave'];
        if (!preg_match(RITRATTI_CHIAVE, $chiave)) {
            continue;
        }
        $attivo = (int)$r['attivo'] === 1;
        $f = ritratti_file_sicuro($chiave);
        $impronta = $f !== null ? hash_file('sha256', $f) : null;
        $e = is_array($esiti[$chiave] ?? null) ? $esiti[$chiave] : [];
        $stesso = $impronta !== null && ($e['impronta'] ?? null) === $impronta;
        $motivo = null;
        if (!$attivo) {
            $voce = in_array($chiave, $in_gioco, true) ? 'da_togliere' : 'spento';
        } elseif ($f === null) {
            [$voce, $motivo] = ['rifiutato', 'manca il file caricato'];
        } elseif ($stesso && in_array($e['esito'] ?? null, ['applicato', 'conservato'], true) && in_array($chiave, $in_gioco, true)) {
            $voce = 'applicato';
        } elseif ($stesso && ($e['esito'] ?? null) === 'rifiutato') {
            [$voce, $motivo] = ['rifiutato', is_string($e['motivo'] ?? null) ? $e['motivo'] : null];
        } else {
            $voce = 'in_attesa';
        }
        $elenco[] = ['chiave' => $chiave, 'caricato' => $r['caricato'], 'attivo' => $attivo, 'stato' => $voce,
            'motivo' => $motivo, 'immagine' => $f !== null ? ritratti_url($chiave, (string)$r['caricato']) : null,
            'originale' => ritratti_originale($chiave)];
    }
    $applicazione = null;
    if ($stato) {
        $applicazione = [];
        foreach (['aggiornato', 'comando', 'esito', 'errore', 'appunti', 'storico'] as $k) {
            $applicazione[$k] = is_string($stato[$k] ?? null) ? $stato[$k] : null;
        }
    }
    rispondi(200, ['ritratti' => $elenco, 'in_gioco' => $in_gioco, 'applicazione' => $applicazione]);

case 'ritratto_carica':
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
        rispondi(405, ['errore' => 'serve POST']);
    }
    $chiave = ritratti_chiave($_GET['chiave'] ?? null);
    if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0) > RITRATTI_MASSIMO) {
        rispondi(413, ['errore' => 'immagine troppo grande (al massimo ' . intdiv(RITRATTI_MASSIMO, 1024) . ' KB)']);
    }
    $png = file_get_contents('php://input', false, null, 0, RITRATTI_MASSIMO + 1);
    if (!is_string($png) || $png === '') {
        rispondi(400, ['errore' => 'manca l\'immagine']);
    }
    if (strlen($png) > RITRATTI_MASSIMO) {
        rispondi(413, ['errore' => 'immagine troppo grande (al massimo ' . intdiv(RITRATTI_MASSIMO, 1024) . ' KB)']);
    }
    $dati = ritratti_convalida($png);
    ritratti_scrivi($chiave, $dati);
    try {
        $st = ritratti_tabella(db())->prepare('INSERT INTO ritratti (chiave, caricato, attivo) VALUES (?, ?, 1)
            ON CONFLICT(chiave) DO UPDATE SET caricato = excluded.caricato, attivo = 1');
        $st->execute([$chiave, $adesso]);
    } catch (PDOException $e) {
        appunti_guasti('appunti momentaneamente non scrivibili: riprovate fra poco', $e);
    }
    rispondi(200, ['chiave' => $chiave, 'caricato' => $adesso, 'attivo' => true,
        'immagine' => ritratti_url($chiave, $adesso)]);

case 'ritratto_elimina':
    $in = corpo();
    $chiave = ritratti_chiave($in['chiave'] ?? null);
    try {
        $st = ritratti_tabella(db())->prepare('DELETE FROM ritratti WHERE chiave = ?');
        $st->execute([$chiave]);
    } catch (PDOException $e) {
        appunti_guasti('appunti momentaneamente non scrivibili: riprovate fra poco', $e);
    }
    // il file dopo la riga: senza riga ritratti.py non lo guarda. unlink toglie anche un link, senza seguirlo
    $f = ritratti_file($chiave);
    if (is_file($f) || is_link($f)) {
        @unlink($f);
    }
    rispondi(200, ['chiave' => $chiave, 'eliminati' => $st->rowCount()]);

case 'ritratto_attiva':
    $in = corpo();
    $chiave = ritratti_chiave($in['chiave'] ?? null);
    $v = $in['attivo'] ?? null;
    if (!in_array($v, [true, false, 0, 1], true)) {
        rispondi(400, ['errore' => 'attivo dev\'essere vero o falso']);
    }
    $attivo = $v === true || $v === 1;
    try {
        $st = ritratti_tabella(db())->prepare('UPDATE ritratti SET attivo = ? WHERE chiave = ?');
        $st->execute([$attivo ? 1 : 0, $chiave]);
    } catch (PDOException $e) {
        appunti_guasti('appunti momentaneamente non scrivibili: riprovate fra poco', $e);
    }
    if ($st->rowCount() === 0) {
        rispondi(404, ['errore' => 'nessun ritratto personale per questa chiave']);
    }
    rispondi(200, ['chiave' => $chiave, 'attivo' => $attivo]);
}

rispondi(404, ['errore' => 'azione sconosciuta']);
