<?php
/**
 * L'instradatore del server integrato di PHP (mappa/servi.sh: php -S 127.0.0.1:PORTA -t SITO SITO/inc/instrada.php):
 * fa le veci dei .htaccess, che php -S non legge. Per ogni richiesta:
 * - Host non ammesso (DNS rebinding): 421 (inc/sicurezza.php);
 * - dalla rete di casa (il portiere mappa/rete.py, con X-U6-Rete) solo cio' che serve al leggio: 403 al resto;
 * - le intestazioni di sicurezza (CSP, nosniff, Referrer-Policy) su tutto, file statici compresi; api.php e
 *   condivisa.php poi mettono le loro;
 * - privato/ e inc/ (in qualunque modo scritti: maiuscole, %70rivato, privato%2f, a/../privato, un collegamento
 *   simbolico che ci porta) e i file e le cartelle nascosti (.htaccess, .htaccess.locale...): 403;
 * - un indirizzo che non e' un file ne' una cartella con la sua pagina: 404 (php -S darebbe index.php con 200);
 * - il resto lo serve php -S com'e' (return false); testi, pagine e api.php compressi con gzip se il browser lo accetta.
 * Le cartelle che sono collegamenti simbolici fuori dal sito (le tessere, per esempio) restano servite: il controllo e'
 * sul percorso chiesto, e sul percorso vero solo per non arrivare a privato/ o inc/ per un'altra strada.
 * Con Apache non serve: valgono i .htaccess (e questo file sta in inc/, negata).
 */
declare(strict_types=1);

require_once __DIR__ . '/sicurezza.php';

u6_controlla_host();
u6_intestazioni();
u6_controlla_rete();                  // dalla rete di casa (mappa/rete.py) solo il leggio, e solo in lettura

/** Risposta breve in testo semplice, ed esce. */
function u6_rifiuta(int $codice, string $testo): bool
{
    http_response_code($codice);
    header('Content-Type: text/plain; charset=utf-8');
    header('Cache-Control: no-store');
    echo $testo, "\n";
    return true;
}

/** Il browser legge le risposte compresse con gzip, e PHP le sa fare? */
function u6_gzip(): bool
{
    return function_exists('gzencode') && preg_match('/(?:^|,)\s*gzip\s*(?:;\s*q=(?!0(?:\.0*)?\s*(?:,|$))[0-9.]+)?\s*(?:,|$)/i',
        (string)($_SERVER['HTTP_ACCEPT_ENCODING'] ?? '')) === 1;
}

$radice = realpath((string)($_SERVER['DOCUMENT_ROOT'] ?? ''));
if ($radice === false) {
    return u6_rifiuta(500, 'Radice del sito non trovata');
}
$uri = (string)($_SERVER['REQUEST_URI'] ?? '/');
$percorso = rawurldecode(explode('?', $uri, 2)[0]);
if (str_contains($percorso, "\0")) {
    return u6_rifiuta(400, 'Richiesta non valida');
}
// il percorso chiesto, normalizzato come lo risolve il server ('.' e '..' tolti; '..' non esce dalla radice)
$pezzi = [];
foreach (preg_split('~[/\\\\]+~', $percorso) ?: [] as $x) {
    if ($x === '' || $x === '.') {
        continue;
    }
    if ($x === '..') {
        array_pop($pezzi);
        continue;
    }
    $pezzi[] = $x;
}
$negata = $pezzi && in_array(strtolower($pezzi[0]), ['privato', 'inc'], true);
foreach ($pezzi as $x) {
    $negata = $negata || $x[0] === '.';
}
$file = $radice . ($pezzi ? '/' . implode('/', $pezzi) : '');
$vero = realpath($file);
if (!$negata && $vero !== false) {
    // un collegamento simbolico (o un nome con altre maiuscole) che porta comunque dentro privato/ o inc/
    foreach (['privato', 'inc'] as $d) {
        $dentro = realpath($radice . '/' . $d);
        if ($dentro !== false && ($vero === $dentro || str_starts_with($vero, $dentro . '/'))) {
            $negata = true;
        }
    }
}
if ($negata) {
    return u6_rifiuta(403, 'Accesso negato');
}
if ($vero === false) {
    return u6_rifiuta(404, 'Non trovato');
}
if (is_dir($vero)) {
    // una cartella: la sua pagina la serve php -S; senza pagina niente elenco
    return is_file($vero . '/index.php') ? false : u6_rifiuta(404, 'Non trovato');
}
if (strtolower(pathinfo($vero, PATHINFO_EXTENSION)) === 'php') {
    if (u6_gzip()) {
        ini_set('zlib.output_compression', '1');          // anche le pagine e api.php; le immagini le mandano gia' compresse
    }
    return false;                                         // lo esegue php -S, con le intestazioni gia' messe
}
// un file statico: lo si manda da qui, perche' php -S, servendolo da se', perderebbe le intestazioni messe sopra
const U6_TIPI = ['css' => 'text/css; charset=utf-8', 'js' => 'text/javascript; charset=utf-8',
    'json' => 'application/json; charset=utf-8', 'txt' => 'text/plain; charset=utf-8', 'png' => 'image/png',
    'jpg' => 'image/jpeg', 'jpeg' => 'image/jpeg', 'gif' => 'image/gif', 'webp' => 'image/webp', 'ico' => 'image/x-icon',
    'svg' => 'image/svg+xml', 'woff2' => 'font/woff2', 'woff' => 'font/woff', 'html' => 'text/html; charset=utf-8',
    'md' => 'text/plain; charset=utf-8', 'pdf' => 'application/pdf'];
$metodo = (string)($_SERVER['REQUEST_METHOD'] ?? 'GET');
if ($metodo !== 'GET' && $metodo !== 'HEAD') {
    header('Allow: GET, HEAD');
    return u6_rifiuta(405, 'Metodo non ammesso');
}
if (!is_readable($vero)) {
    return u6_rifiuta(403, 'Accesso negato');
}
$estensione = strtolower(pathinfo($vero, PATHINFO_EXTENSION));
$quando = (int)filemtime($vero);
header('Content-Type: ' . (U6_TIPI[$estensione] ?? 'application/octet-stream'));
header('Last-Modified: ' . gmdate('D, d M Y H:i:s', $quando) . ' GMT');
// come il .htaccess: le PNG (tessere e immagini con la versione) trenta giorni; il resto si ricontrolla (304)
header('Cache-Control: ' . ($estensione === 'png' ? 'max-age=2592000' : 'no-cache'));
$se = $_SERVER['HTTP_IF_MODIFIED_SINCE'] ?? null;
if (is_string($se) && ($t = strtotime($se)) !== false && $t >= $quando) {
    http_response_code(304);
    return true;
}
// onda 3 (sito.md proposta 20): i testi (JS, CSS, JSON...) compressi se il browser li sa leggere: la Mappa alla prima
// visita passa da 2 MB a circa 0,5, e in rete locale sul telefono si sente. Si comprime a ogni richiesta: sono decine di
// millisecondi, e dalla seconda visita risponde il 304 qui sopra. PNG, JPEG e WOFF2 sono gia' compressi
if (u6_gzip() && in_array($estensione, ['css', 'js', 'json', 'svg', 'txt', 'md', 'html'], true) && filesize($vero) > 1024) {
    $corpo = gzencode((string)file_get_contents($vero), 6);
    if ($corpo !== false) {
        header('Content-Encoding: gzip');
        header('Vary: Accept-Encoding');
        header('Content-Length: ' . strlen($corpo));
        if ($metodo === 'GET') {
            echo $corpo;
        }
        return true;
    }
}
header('Content-Length: ' . filesize($vero));
if ($metodo === 'GET') {
    readfile($vero);
}
return true;
