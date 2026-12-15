<?php
/**
 * Una schermata condivisa (F5.3, D18a): l'unica pagina del sito fuori dalla Basic Auth (vedi .htaccess; la
 * connessione cifrata resta obbligatoria). condivisa.php?g=GETTONE mostra solo l'immagine e, se chi l'ha condivisa
 * l'ha scelto, la didascalia; condivisa.php?g=GETTONE&img=1 e' l'immagine (per il BBCode del forum). Niente
 * navigazione, niente fogli o script del sito (stanno dietro la password), niente date, luoghi o nomi di file.
 *
 * Il gettone (32 byte casuali in base64url, 43 caratteri) sta nella tabella condivisioni di appunti.sqlite, che scrive
 * api.php (azioni condividi e revoca); qui appunti e cronaca si aprono in sola lettura. Gettone sbagliato,
 * sconosciuto o revocato, schermata o file spariti: la stessa risposta 404 per tutti, cosi' da fuori non si capisce
 * che cosa c'era. Le immagini si leggono da privato/schermate/ con il controllo del percorso vero, come in api.php;
 * i ritratti personali (privato/ritratti/, privato/appunti/ritratti/) non passano mai di qui. Una schermata che chiede
 * la conferma esplicita (un ritratto personale, anche solo possibile, o una schermata che il cronista non ha potuto
 * controllare: serve_conferma() di api.php) si mostra solo se la condivisione l'ha avuta (colonna confermata): una
 * condivisione nata prima che la schermata fosse segnata e' sospesa, e risponde 404 come le altre.
 */
declare(strict_types=1);

const DIR_PRIVATA = __DIR__ . '/privato';
const DB_APPUNTI = DIR_PRIVATA . '/appunti/appunti.sqlite';
const DB_CRONACA = DIR_PRIVATA . '/cronaca.sqlite';
const DIR_SCHERMATE = DIR_PRIVATA . '/schermate';

// l'Host ammesso e le intestazioni di sicurezza (inc/sicurezza.php); qui la CSP piu' stretta: la pagina ha solo
// l'immagine (dal sito) e il suo stile in linea, nessuno script
require_once __DIR__ . '/inc/sicurezza.php';
u6_controlla_host();
u6_intestazioni("default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'", 'no-referrer');
header('X-Robots-Tag: noindex, nofollow, noarchive, noimageindex');

/** La risposta di ogni collegamento che non porta a niente: sempre la stessa. */
function niente(): never
{
    http_response_code(404);
    header('Content-Type: text/html; charset=utf-8');
    header('Cache-Control: no-store');
    echo "<!DOCTYPE html>\n<html lang=\"it\"><head><meta charset=\"utf-8\"><meta name=\"robots\" content=\"noindex, nofollow\">",
        "<title>Non trovata</title></head><body><p>Qui non c'è niente.</p></body></html>\n";
    exit;
}

/** Un database del sito in sola lettura (null se manca o non si apre). */
function sola_lettura(string $file): ?PDO
{
    if (!is_file($file) || !is_readable($file)) {
        return null;
    }
    try {
        $pdo = new PDO('sqlite:' . $file, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY]);
        $pdo->exec('PRAGMA busy_timeout = 2000');
        return $pdo;
    } catch (Throwable $e) {     // anche Error: senza pdo_sqlite le costanti PDO::SQLITE_* non esistono
        return null;
    }
}

/** Il file di una schermata (relativo a privato/schermate/): dentro la cartella, file regolare, PNG; se no null. */
function file_schermata(string $relativo): ?string
{
    $base = realpath(DIR_SCHERMATE);
    if ($base === false || !preg_match('~^[A-Za-z0-9_./-]{1,200}$~', $relativo) || str_contains($relativo, '..')) {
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

$gettone = $_GET['g'] ?? '';
if (!is_string($gettone) || !preg_match('/^[A-Za-z0-9_-]{43}$/', $gettone)) {
    niente();
}
try {
    $ap = sola_lettura(DB_APPUNTI);
    // 'confermata' la aggiunge api.php (db()) la prima volta che apre gli appunti: senza, nessuna conferma data
    $conferma = $ap && in_array('confermata', array_column($ap->query('PRAGMA table_info(condivisioni)')->fetchAll(PDO::FETCH_ASSOC),
        'name'), true) ? 'confermata' : '0 AS confermata';
    $st = $ap?->prepare("SELECT schermata, didascalia, con_didascalia, $conferma FROM condivisioni WHERE gettone = ? AND revocata IS NULL");
    $st?->execute([$gettone]);
    $c = $st ? $st->fetch(PDO::FETCH_ASSOC) : false;
    if (!$c) {
        niente();
    }
    $cr = sola_lettura(DB_CRONACA);
    $st = $cr?->prepare('SELECT file, larghezza, altezza, normalizzata, ritratto_personale FROM schermate WHERE id = ?');
    $st?->execute([(int)$c['schermata']]);
    $s = $st ? $st->fetch(PDO::FETCH_ASSOC) : false;
} catch (Throwable $e) {
    niente();
}
// la conferma che la schermata chiede (come serve_conferma() di api.php), se la condivisione non l'ha avuta: sospesa
if ($s && ((int)$s['ritratto_personale'] !== 0 || (int)$s['normalizzata'] !== 1) && !(int)$c['confermata']) {
    niente();
}
$vero = $s ? file_schermata((string)$s['file']) : null;
if ($vero === null) {
    niente();
}

if (($_GET['img'] ?? '') === '1') {
    header('Content-Type: image/png');
    header('Content-Length: ' . filesize($vero));
    // pochi minuti: una revoca vale presto anche per le copie che il browser o il forum tengono
    header('Cache-Control: public, max-age=300');
    header('Content-Disposition: inline; filename="britannia.png"');
    readfile($vero);
    exit;
}

$largo = max(1, (int)$s['larghezza']);
$alto = max(1, (int)$s['altezza']);
$didascalia = (int)$c['con_didascalia'] ? trim((string)$c['didascalia']) : '';
$img = 'condivisa.php?g=' . $gettone . '&img=1';
$e = fn(string $t): string => htmlspecialchars($t, ENT_QUOTES | ENT_SUBSTITUTE | ENT_HTML5, 'UTF-8');
header('Content-Type: text/html; charset=utf-8');
header('Cache-Control: no-cache');
// lo schermo del gioco (320x200) si ingrandisce di 3, 2 o 1 volte, a pixel netti, secondo la larghezza della finestra;
// un'immagine tenuta com'era si mostra alla sua misura, ridotta solo se non entra. I colori sono quelli del gioco:
// nero 00, pergamena 31 (#fff7c3), inchiostro 48 (#820000) di assets/u6/tavolozza.json
$normale = (int)$s['normalizzata'] === 1 && $largo === 320 && $alto === 200;
?>
<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive, noimageindex">
<meta name="referrer" content="no-referrer">
<title><?= $didascalia !== '' ? $e(mb_substr($didascalia, 0, 80)) : 'Una schermata da Britannia' ?></title>
<style>
  html { background: #000000; }  /* 00 */
  body { margin: 0; min-height: 100vh; background: #000000; color: #fff7c3;
    font: 17px/1.6 Georgia, 'Bookman Old Style', serif; }
  figure { margin: 0; padding: 16px; }
  img { display: block; max-width: 100%; height: auto; image-rendering: pixelated; }
  img.gioco { width: 320px; }
  figcaption { max-width: 60em; margin-top: 12px; padding: 8px 12px; background: #fff7c3 /* 31 */; color: #820000 /* 48 */;
    white-space: pre-wrap; overflow-wrap: anywhere; box-sizing: border-box; }
  .gioco + figcaption { max-width: 320px; }
  @media (min-width: 688px) { img.gioco { width: 640px; } .gioco + figcaption { max-width: 640px; } }
  @media (min-width: 1008px) { img.gioco { width: 960px; } .gioco + figcaption { max-width: 960px; } }
</style>
</head>
<body>
<figure>
  <img<?= $normale ? ' class="gioco"' : '' ?> src="<?= $e($img) ?>" width="<?= $largo ?>" height="<?= $alto ?>" alt="<?= $e($didascalia !== '' ? $didascalia : 'Una schermata di Ultima VI') ?>">
<?php if ($didascalia !== ''): ?>
  <figcaption><?= $e($didascalia) ?></figcaption>
<?php endif; ?>
</figure>
</body>
</html>
