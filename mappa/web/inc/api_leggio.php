<?php
/**
 * L'azione 'leggio' di api.php, che la inoltra con require (questo file sta in inc/, negato all'accesso diretto): tutto
 * cio' che mostra leggio.php, la pagina per il telefono o il tablet accanto allo schermo (onda 4), in una risposta sola.
 *
 * E' l'unica azione che dalla rete di casa si puo' chiedere (mappa/rete.py, inc/sicurezza.php), quindi, a differenza
 * delle altre pagine, qui il livello di spoiler si applica SUL SERVER: in questa risposta c'e' soltanto cio' che la pagina
 * puo' mostrare, mai i JSON dei dati ne' il motivo per cui qualcosa manca. Vale per la risposta, non per le immagini: i
 * quadri della carta (tessere/) e i ritratti del gioco si possono chiedere tutti, a ogni livello, e con «Nessuno» il velo
 * sulla carta lo disegna la pagina. Non escono appunti, disegni, tag, schermate,
 * ritratti caricati, percorsi di file: delle spunte a mano resta solo che il passo e' fatto. Sola lettura, anche per
 * appunti.sqlite (aperto in sola lettura, senza db() di api.php, che lo creerebbe o ne aggiornerebbe lo schema); se il
 * livello di spoiler non si legge la risposta e' 503, non il livello di serie.
 *
 * GET api.php?azione=leggio (nessun altro parametro):
 *   attivo     il gioco e' acceso (vivo.json ha meno di 20 s); eta i secondi dall'ultimo stato
 *   spoiler    0 Nessuno, 1 Prudente, 2 Tutto
 *   stato      null se il gioco non ha mai scritto uno stato; se no {nome, ritratto, data, ora, x, y, z, luogo, dove, karma,
 *              fascia, eclissi, veicolo}; dove e' la frase («a Cove», «a 40 passi da Britain, verso nord»)
 *   compagnia  [{n, nome, pf, pfmax, liv, veleno, critica, figura}] nell'ordine del gioco
 *   carta      {figure: [{chi: avatar|compagno|vicino, n, nome, x, y, figura}], luoghi: [{nome, x, y}], velo: null, o con
 *              lo spoiler «Nessuno» le zone 8x8 gia' viste [[cx, cy]...]: il resto la pagina lo copre}
 *   fare       [{id, titolo, principale, conto, pieno, testo, indizi, qui, passi}] le missioni aperte come «Cosa fare
 *              adesso» del Diario; qui e passi se il posto e' vicino
 *   vicini     {noti: [{n, nome, ritratto, lavoro, passi, dir, parole}], ignoti: quanti}, come il rotolo «Vicini» della Mappa
 *   parlando   null, o {n, nome, noto, ritratto, parole}: la persona con cui si parla adesso e le parole che ha gia'
 *              nominato (nelle conversazioni finite) e che non avete mai chiesto
 *   novita     [{id, tipo: traguardo|passo, testo, gioco}] le ultime, dalla piu' recente
 * Una figura e' un elenco di pezzi [foglio, x, y, dx, dy]: foglio 0 sprite.png, 1 icone.png (assets/u6/), x e y in pixel,
 * dx e dy in caselle da quella della figura.
 */
declare(strict_types=1);

if (!function_exists('rispondi')) {
    http_response_code(404);
    exit;
}

const LEGGIO_VICINO = 32;           // come «Vicini» della Mappa e «Adesso» del Diario
const LEGGIO_PIU_VICINI = 12;
const LEGGIO_CARTA = 44;            // caselle intorno all'Avatar di cui mandare nomi e figure
const LEGGIO_PAROLE = 24;
const LEGGIO_NOVITA = 8;
const LEGGIO_DORME = 0x91;
const LEGGIO_CASTELLO = ['nome' => 'Castello di Lord British', 'arrivo' => 'nel Castello di Lord British', 'en' => ''];
const LEGGIO_FASCE = ["Via dell'ombra", 'Cammino incerto', 'Viandante onesto', 'Sentiero della Virtù', 'Esemplare di Virtù'];
const LEGGIO_LIVELLI = ['Superficie', 'Sotterranei, livello 1', 'Sotterranei, livello 2',
    'Sotterranei, livello 3', 'Sotterranei, livello 4', 'Terra dei Gargoyle'];
const LEGGIO_DIREZIONI = ['est', 'sud-est', 'sud', 'sud-ovest', 'ovest', 'nord-ovest', 'nord', 'nord-est'];
// i lavori delle agende, come LAVORI di assets/app.js (prova_rete.py controlla che restino uguali)
const LEGGIO_LAVORI = [
    0 => 'è immobile', 12 => 'pascola', 14 => 'è immobile', 15 => 'fa la guardia', 16 => 'fa la guardia', 17 => 'sta di vedetta',
    0x86 => 'è in cammino', 0x87 => 'sta in piedi', 0x88 => 'sta in piedi', 0x89 => 'sta in piedi', 0x8a => 'sta in piedi',
    0x8b => 'fa la ronda', 0x8c => 'fa la ronda', 0x8d => 'va avanti e indietro', 0x8e => 'va avanti e indietro',
    0x8f => 'gironzola', 0x90 => 'lavora', 0x91 => 'dorme', 0x92 => 'siede', 0x93 => 'mangia', 0x94 => 'lavora nei campi',
    0x95 => 'suona', 0x96 => 'chiacchiera', 0x98 => 'suona la campana', 0x99 => 'attacca briga', 0x9a => 'dà la caccia ai topi',
    0x9b => 'attacca la compagnia'];

/** @return array i dati fissi di dati/NOME.json */
function leggio_dati(string $nome): array
{
    return dati_json(__DIR__ . '/../dati/' . $nome . '.json');
}

/** [livello di spoiler, passi spuntati a mano {chiave: true}] da appunti.sqlite in sola lettura; 503 se non si legge. */
function leggio_appunti(array $ids): array
{
    if (!is_file(DB_APPUNTI)) {
        return [SPOILER_DI_SERIE, []];                      // nessuno ha mai scelto
    }
    try {
        $pdo = new PDO('sqlite:' . DB_APPUNTI, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY, PDO::ATTR_TIMEOUT => 2]);
        $tabelle = $pdo->query("SELECT name FROM sqlite_master WHERE type = 'table'")->fetchAll(PDO::FETCH_COLUMN);
        $v = in_array('impostazioni', $tabelle, true)
            ? $pdo->query("SELECT valore FROM impostazioni WHERE chiave = 'spoiler'")->fetchColumn() : false;
        $n = $v === false ? SPOILER_DI_SERIE : filter_var(trim((string)$v, "\" \t\n"), FILTER_VALIDATE_INT);
        $spunte = [];
        if ($ids && in_array('spunte', $tabelle, true)) {
            $st = $pdo->prepare("SELECT DISTINCT chiave FROM spunte WHERE tipo = 'passo' AND partita IN (" . segnaposti($ids) . ')');
            $st->execute($ids);
            $spunte = array_fill_keys(array_map('strval', $st->fetchAll(PDO::FETCH_COLUMN)), true);
        }
        return [in_array($n, [0, 1, 2], true) ? $n : SPOILER_DI_SERIE, $spunte];
    } catch (PDOException $e) {
        error_log('api.php: leggio: ' . $e->getMessage());
        rispondi(503, ['errore' => 'riprovate fra poco', 'riprova' => true]);
    }
}

// ------------------------------------------------------------------ luoghi e distanze

/** Il luogo nella cui zona cade la casella (il castello prima, poi 80 caselle per le citta' e 20 per gli altri), o null. */
function leggio_zona(int $x, int $y, int $z): ?array
{
    if ($z === 0 && $x >= 281 && $x <= 333 && $y >= 336 && $y <= 391) {
        return LEGGIO_CASTELLO;
    }
    $migliore = null;
    $d = INF;
    foreach (luoghi_con_posto() as $l) {
        if ((int)$l['z'] !== $z) {
            continue;
        }
        $e = hypot((float)$l['x'] - $x, (float)$l['y'] - $y) / (in_array($l['en'], CITTA, true) ? 80 : 20);
        if ($e <= 1 && $e < $d) {
            $migliore = $l;
            $d = $e;
        }
    }
    return $migliore;
}

function leggio_passi(int $dx, int $dy): int
{
    return max(abs($dx), abs($dy));
}

/** La direzione sulla carta (y cresce verso sud), a otto punte; '' se e' lo stesso punto. */
function leggio_direzione(int $dx, int $dy): string
{
    return $dx || $dy ? LEGGIO_DIREZIONI[((int)round(atan2($dy, $dx) / (M_PI / 4)) + 8) % 8] : '';
}

/** «proprio qui», «a 12 passi verso sud-est». */
function leggio_distanza(int $passi, string $dir): string
{
    return $passi <= 1 || $dir === '' ? 'proprio qui' : "a $passi passi verso $dir";
}

/** Dove siete, a parole: [nome, frase]. Fuori dai luoghi, in superficie la citta' piu' vicina; sotto, il livello. */
function leggio_dove(int $x, int $y, int $z): array
{
    $l = leggio_zona($x, $y, $z);
    if ($l) {
        return [(string)$l['nome'], (string)($l['arrivo'] ?? 'a ' . $l['nome'])];
    }
    if ($z === 0) {
        $citta = array_filter(luoghi_con_posto(), fn($l) => (int)$l['z'] === 0 && in_array($l['en'], CITTA, true));
        $da = fn($l) => leggio_passi($x - (int)$l['x'], $y - (int)$l['y']);
        usort($citta, fn($a, $b) => $da($a) <=> $da($b));
        if ($citta) {
            return ['In viaggio', 'a ' . $da($citta[0]) . ' passi da ' . $citta[0]['nome'] . ', verso '
                . leggio_direzione($x - (int)$citta[0]['x'], $y - (int)$citta[0]['y'])];
        }
    }
    return [LEGGIO_LIVELLI[$z] ?? 'livello ' . $z, ''];
}

// ------------------------------------------------------------------ le agende (U6.Agenda di assets/comune.js, in PHP)

/** Il giorno della settimana (1-7) di una data 'M-GG-AAAA'; senza, il 4º della partita nuova. */
function leggio_settimana(string $data): int
{
    return preg_match('/^\s*\d{1,2}-(\d{1,2})-\d+/', $data, $m) && $m[1] >= 1 && $m[1] <= 28 ? ((int)$m[1] - 1) % 7 + 1 : 4;
}

/** La voce dell'agenda che vale all'ora e nel giorno dati: l'ultima che valeva, andando indietro al piu' una settimana. */
function leggio_voce(mixed $agenda, int $ora, int $settimana): ?array
{
    $voci = array_values(array_filter(is_array($agenda) ? $agenda : [], fn($v) => is_array($v) && count($v) >= 6 && $v[0] >= 0 && $v[0] < 24));
    for ($n = 0, $h = $ora, $g = $settimana; $voci && $n < 168; $n++) {
        $scelta = null;
        foreach ($voci as $v) {
            if ((int)$v[0] === $h && (!$v[1] || (int)$v[1] === $g)) {
                $scelta = $v;
            }
        }
        if ($scelta) {
            return $scelta;
        }
        if (--$h < 0) {
            $h = 23;
            $g = $g === 1 ? 7 : $g - 1;
        }
    }
    return null;
}

/** Dove sta un personaggio adesso: [x, y, z, lavoro o null]. Senza l'ora, o senza agenda, dove lo mette il file. */
function leggio_posto(array $p, ?int $ora, int $settimana): array
{
    $v = $ora === null ? null : leggio_voce($p['agenda'] ?? null, $ora, $settimana);
    return $v ? [(int)$v[3], (int)$v[4], (int)$v[5], (int)$v[2]] : [(int)$p['x'], (int)$p['y'], (int)$p['z'], null];
}

// ------------------------------------------------------------------ le figure (figuraOggetto e figuraPng di assets/app.js)

/** Dove sta una tessera: [foglio, x, y] o null. */
function leggio_tessera(int $t): ?array
{
    $s = leggio_dati('sprite');
    if (isset($s['foglio'][$t])) {
        return [0, (int)$s['foglio'][$t][0] * 16, (int)$s['foglio'][$t][1] * 16];
    }
    $i = dati_json(__DIR__ . '/../assets/u6/icone.json')['tessere'][$t] ?? null;
    return is_array($i) ? [1, (int)$i[0], (int)$i[1]] : null;
}

/** I pezzi [foglio, x, y, dx, dy] di un elenco di [tessera, dx, dy]: tutti, o null se ne manca uno. */
function leggio_pezzi(array $parti): ?array
{
    $f = [];
    foreach ($parti as $p) {
        $t = leggio_tessera((int)$p[0]);
        if (!$t) {
            return null;
        }
        $f[] = [...$t, (int)$p[1], (int)$p[2]];
    }
    return $f;
}

/** La figura di una tessera, composta con le vicine se e' doppia. */
function leggio_figura_tessera(int $t): ?array
{
    $s = leggio_dati('sprite');
    $larga = in_array($t, $s['larghe'] ?? [], true);
    $alta = in_array($t, $s['alte'] ?? [], true);
    $parti = [];
    if ($larga && $alta) {
        $parti[] = [$t - 3, -1, -1];
    }
    if ($alta) {
        $parti[] = [$t - ($larga ? 2 : 1), 0, -1];
    }
    if ($larga) {
        $parti[] = [$t - 1, -1, 0];
    }
    $parti[] = [$t, 0, 0];
    return leggio_pezzi($parti) ?? leggio_pezzi([[$t, 0, 0]]);
}

/** La figura di un oggetto (o di un attore), o null. */
function leggio_figura(?int $obj): ?array
{
    $s = leggio_dati('sprite');
    if ($obj === null) {
        return null;
    }
    $pezzi = array_filter($s['pezzi'][$obj] ?? [], fn($p) => is_array($p) && leggio_tessera((int)$p[0]));
    if ($pezzi) {
        return leggio_pezzi($pezzi);
    }
    return isset($s['tessera'][$obj]) ? leggio_figura_tessera((int)$s['tessera'][$obj]) : null;
}

// ------------------------------------------------------------------ lo stato
clearstatcache(true, STATO_VIVO);
$info = is_readable(STATO_VIVO) ? @stat(STATO_VIVO) : false;
$eta = $info ? time() - (int)$info['mtime'] : null;
$vivo = null;
if ($info) {
    $grezzo = (string)@file_get_contents(STATO_VIVO);
    $vivo = json_decode($grezzo, true);
    if (!is_array($vivo) && $grezzo !== '' && !mb_check_encoding($grezzo, 'UTF-8')) {
        $vivo = json_decode(mb_convert_encoding($grezzo, 'UTF-8', 'ISO-8859-1'), true);
    }
    if (!is_array($vivo)) {
        rispondi(503, ['errore' => 'riprovate fra poco', 'riprova' => true]);     // una scrittura a meta'
    }
}
$x = intero_vivo($vivo['x'] ?? null);
$y = intero_vivo($vivo['y'] ?? null);
$z = intero_vivo($vivo['z'] ?? null);
if ($x === null || $y === null || $z === null || $z < 0 || $z > 5) {
    $vivo = null;
}

// ------------------------------------------------------------------ la cronaca della partita che si gioca
$ids = [];
$passi = $conosciuti = $uccisi = $parole = $novita = [];
$viste = null;
try {
    $cr = cronaca();
    if ($cr && colonne($cr, 'partite')) {
        // la partita della sessione aperta, se no quella giocata per ultima (come gli avvisi: cronaca_per_avvisi())
        $partita = campi($cr, 'sessioni', ['id'], ['partita', 'inizio', 'fine'])
            ? (int)$cr->query('SELECT partita FROM sessioni WHERE fine IS NULL ORDER BY inizio DESC, id DESC LIMIT 1')->fetchColumn() : 0;
        $partita = $partita ?: (int)$cr->query('SELECT id FROM partite' . (con_unite($cr) ? ' WHERE unita_in IS NULL' : '')
            . ' ORDER BY ultimo DESC, id DESC LIMIT 1')->fetchColumn();
        if ($partita) {
            [$viva, $ids] = gruppo($cr, $partita);
            $in = segnaposti($ids);
            $m = memorie($cr, [$viva], ['conosciuti', 'compagni', 'meditati'])[$viva] ?? [];
            foreach (['conosciuti', 'compagni', 'meditati'] as $k) {
                $conosciuti += array_fill_keys(lista_interi($m[$k] ?? null), true);
            }
            if (colonne($cr, 'passi')) {
                $st = $cr->prepare('SELECT quest, passo, ' . (in_array('escluso', colonne($cr, 'passi'), true) ? 'MIN(escluso)' : '0')
                    . " FROM passi WHERE partita IN ($in) GROUP BY quest, passo");
                $st->execute($ids);
                foreach ($st->fetchAll(PDO::FETCH_NUM) as [$q, $p, $escluso]) {
                    $passi[$q . '/' . $p] = (int)$escluso ? 'escluso' : 'fatto';
                }
            }
            // chi e' morto in questa storia e non e' tornato in vita (come api_personaggi.php)
            if (con_cubo($cr)) {
                $st = $cr->prepare("SELECT metrica, k1, k2, SUM(n) FROM conteggi WHERE partita IN ($in) AND ambito = 'partita'"
                    . " AND lettura = 'storia' AND metrica IN ('png_uccisi', 'resurrezioni') GROUP BY metrica, k1, k2");
                $st->execute($ids);
                foreach ($st->fetchAll(PDO::FETCH_NUM) as [$metrica, $k1, $k2, $n]) {
                    $chi = $metrica === 'png_uccisi' ? $k1 : $k2;
                    $uccisi[$chi] = ($uccisi[$chi] ?? 0) + ($metrica === 'png_uccisi' ? 1 : -1) * (int)$n;
                }
            }
            // le parole evidenziate viste nelle conversazioni e mai chieste, per persona
            if (campi($cr, 'parole_png', ['npc'], ['partita', 'npc', 'parola', 'chiesta', 'vista'])) {
                $st = $cr->prepare("SELECT npc, parola FROM parole_png WHERE partita IN ($in) AND npc > 1"
                    . ' GROUP BY npc, parola HAVING MAX(chiesta) = 0 AND MAX(vista) > 0 ORDER BY npc, MIN(rowid)');
                $st->execute($ids);
                foreach ($st->fetchAll(PDO::FETCH_NUM) as [$n, $parola]) {
                    $parole[(int)$n][] = (string)$parola;
                }
            }
            if (campi($cr, 'eventi', ['id'], ['partita', 'tipo', 'testo', 'rif'])) {
                $st = $cr->prepare("SELECT id, tipo, testo, rif, gioco FROM eventi WHERE partita IN ($in) AND tipo IN ('traguardo', 'quest')"
                    . senza_annullate($cr) . ' ORDER BY id DESC LIMIT ' . 3 * LEGGIO_NOVITA);
                $st->execute($ids);
                foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $e) {
                    // un passo chiuso da un'altra strada non e' una novita'
                    if (count($novita) < LEGGIO_NOVITA && ($e['tipo'] !== 'quest' || ($passi[$e['rif']] ?? '') !== 'escluso')) {
                        $novita[] = ['id' => (int)$e['id'], 'tipo' => $e['tipo'] === 'quest' ? 'passo' : 'traguardo',
                            'testo' => (string)$e['testo'], 'gioco' => $e['gioco']];
                    }
                }
            }
        }
    }
    [$livello, $spunte] = leggio_appunti($ids);
    // «Nessuno»: le zone 8x8 in cui la partita e' passata (assets/esplorata.js), intorno all'Avatar; il resto resta velato
    if ($livello === 0 && $vivo) {
        $viste = [[intdiv($x, 8), intdiv($y, 8)]];
        if ($cr && $ids && campi($cr, 'calore', ['cx'], ['partita', 'z', 'cx', 'cy', 'metrica', 'valore'])) {
            $r = intdiv(LEGGIO_CARTA, 8) + 2;
            $st = $cr->prepare('SELECT DISTINCT cx, cy FROM calore WHERE partita IN (' . segnaposti($ids) . ") AND z = ? AND metrica = 'presenza'"
                . ' AND valore > 0 AND cx BETWEEN ? AND ? AND cy BETWEEN ? AND ?');
            $st->execute([...$ids, $z, intdiv($x, 8) - $r, intdiv($x, 8) + $r, intdiv($y, 8) - $r, intdiv($y, 8) + $r]);
            foreach ($st->fetchAll(PDO::FETCH_NUM) as [$cx, $cy]) {
                $viste[] = [(int)$cx, (int)$cy];
            }
        }
    }
} catch (PDOException $e) {
    error_log('api.php: leggio: ' . $e->getMessage());
    rispondi(503, ['errore' => 'riprovate fra poco', 'riprova' => true]);
}
foreach ($spunte as $k => $_) {
    $passi[$k] ??= 'fatto';
}

$risposta = ['attivo' => $eta !== null && $eta < 20, 'eta' => $eta, 'spoiler' => $livello, 'stato' => null, 'compagnia' => [],
    'carta' => null, 'fare' => [], 'vicini' => ['noti' => [], 'ignoti' => 0], 'parlando' => null, 'novita' => $novita];
$persone = [];
foreach (leggio_dati('personaggi') as $p) {
    if (is_array($p) && is_int($p['id'] ?? null)) {
        $persone[$p['id']] = $p;
    }
}
$ritratti = [];
foreach (leggio_dati('album') as $a) {
    if (is_array($a) && !empty($a['ritratto']) && is_int($a['ritratto_n'] ?? null)) {
        $ritratti[(int)$a['id']] = $a['ritratto_n'];
    }
}
$aspetti = array_column(leggio_dati('album'), 'aspetto', 'id');

$ora = $vivo && preg_match('/^\s*(\d{1,2}):\d{2}/', (string)($vivo['ora'] ?? ''), $m) && $m[1] < 24 ? (int)$m[1] : null;
$settimana = leggio_settimana((string)($vivo['data'] ?? ''));
// chi conoscete: come la pagina Personaggi (Dupre, Shamino, Iolo, la guardia, la memoria della cronaca, il bit 0 dei flag)
$conosciuti += [1 => true, 2 => true, 3 => true, 4 => true, 202 => true];
if (is_string($vivo['flag'] ?? null) && preg_match('/^(?:[0-9a-fA-F]{2}){1,256}$/D', $vivo['flag'])) {
    foreach (array_values(unpack('C*', (string)hex2bin($vivo['flag']))) as $n => $b) {
        if ($b & 1) {
            $conosciuti[$n] = true;
        }
    }
}
$noto = fn(int $n): bool => $livello === 2 || isset($conosciuti[$n]);
$parole_di = fn(int $n): array => array_slice($parole[$n] ?? [], 0, LEGGIO_PAROLE);

if ($vivo) {
    [$luogo, $dove] = leggio_dove($x, $y, $z);
    $karma = intero_vivo($vivo['karma'] ?? null);
    $veicolo = intero_vivo($vivo['veicolo'] ?? null) ?: null;
    $rit = intero_vivo($vivo['ritratto'] ?? null);
    $testo = fn(mixed $v): ?string => is_string($v) && $v !== '' ? mb_substr($v, 0, 40) : null;
    $membri = array_values(array_filter(is_array($vivo['compagnia'] ?? null) ? $vivo['compagnia'] : [], 'is_array'));
    $risposta['stato'] = ['nome' => $testo($membri[0]['nome'] ?? null) ?? 'Avatar', 'ritratto' => $rit !== null && $rit >= 0 && $rit < 12 ? $rit : null,
        'data' => $testo($vivo['data'] ?? null), 'ora' => $testo($vivo['ora'] ?? null), 'x' => $x, 'y' => $y, 'z' => $z,
        'luogo' => $luogo, 'dove' => $dove, 'livello' => LEGGIO_LIVELLI[$z], 'karma' => $karma,
        'fascia' => $karma !== null && $karma >= 0 ? LEGGIO_FASCE[min(4, intdiv($karma, 20))] : null,
        'eclissi' => (int)(is_array($vivo['timer'] ?? null) ? $vivo['timer'][15] ?? 0 : 0) > 0, 'veicolo' => $veicolo !== null];

    // la compagnia e le figure sulla carta (i compagni sotto, l'Avatar o il suo veicolo sopra)
    $figure = [];
    $insieme = [1 => true];
    foreach ($membri as $i => $c) {
        $n = intero_vivo($c['n'] ?? null);
        $insieme[(int)$n] = true;
        $pf = intero_vivo($c['pf'] ?? null) ?? 0;
        $figura = leggio_figura(intero_vivo($c['obj'] ?? null) ?? (int)($persone[$n]['o'] ?? 410)) ?? leggio_figura(410);
        $risposta['compagnia'][] = ['n' => $n, 'nome' => $testo($c['nome'] ?? null) ?? '?', 'pf' => $pf, 'pfmax' => intero_vivo($c['pfmax'] ?? null),
            'liv' => intero_vivo($c['liv'] ?? null), 'veleno' => is_int($c['stato'] ?? null) && ($c['stato'] & 1) === 1, 'critica' => $pf < 10,
            'figura' => $figura];
        $cx = intero_vivo($c['x'] ?? null);
        $cy = intero_vivo($c['y'] ?? null);
        if ($i > 0 && $cx !== null && $cy !== null && intero_vivo($c['z'] ?? null) === $z && !($veicolo && $cx === $x && $cy === $y)) {
            $figure[] = ['chi' => 'compagno', 'n' => $n, 'nome' => $risposta['compagnia'][$i]['nome'], 'x' => $cx, 'y' => $cy, 'figura' => $figura];
        }
    }
    $figure[] = ['chi' => 'avatar', 'n' => 1, 'nome' => $risposta['stato']['nome'], 'x' => $x, 'y' => $y,
        'figura' => leggio_figura($veicolo) ?? $risposta['compagnia'][0]['figura'] ?? leggio_figura(410)];

    // chi e' vicino, secondo le agende: solo chi ha un nome; chi non si conosce si conta soltanto (salvo con «Tutto»)
    $noti = [];
    foreach ($persone as $n => $p) {
        if (empty($p['nome']) || isset($insieme[$n]) || ($uccisi[$n] ?? 0) > 0) {
            continue;
        }
        [$px, $py, $pz, $lavoro] = leggio_posto($p, $ora, $settimana);
        $passi_png = leggio_passi($px - $x, $py - $y);
        if ($pz !== $z || $passi_png > LEGGIO_VICINO) {
            continue;
        }
        if (!$noto($n)) {
            $risposta['vicini']['ignoti']++;
            continue;
        }
        $tessera = leggio_dati('sprite')['png'][$n] ?? null;
        $noti[] = ['n' => $n, 'nome' => (string)$p['nome'], 'ritratto' => $ritratti[$n] ?? null, 'lavoro' => LEGGIO_LAVORI[$lavoro ?? -1] ?? null,
            'passi' => $passi_png, 'dir' => leggio_direzione($px - $x, $py - $y), 'parole' => $parole_di($n)];
        array_unshift($figure, ['chi' => 'vicino', 'n' => $n, 'nome' => (string)$p['nome'], 'x' => $px, 'y' => $py,
            'figura' => $tessera !== null ? leggio_figura_tessera((int)$tessera) : leggio_figura((int)$p['o'])]);
    }
    usort($noti, fn($a, $b) => $a['passi'] <=> $b['passi'] ?: strcmp($a['nome'], $b['nome']));
    $risposta['vicini']['noti'] = array_slice($noti, 0, LEGGIO_PIU_VICINI);

    // con «Nessuno» i nomi delle zone mai viste restano coperti come sulla Mappa
    $coperta = function (int $px, int $py) use ($viste): bool {
        foreach ($viste ?? [] as [$cx, $cy]) {
            if ($px >= $cx * 8 && $px < $cx * 8 + 8 && $py >= $cy * 8 && $py < $cy * 8 + 8) {
                return false;
            }
        }
        return $viste !== null;
    };
    $nomi = [];
    foreach (luoghi_con_posto() as $l) {
        if ((int)$l['z'] === $z && leggio_passi((int)$l['x'] - $x, (int)$l['y'] - $y) <= LEGGIO_CARTA && !$coperta((int)$l['x'], (int)$l['y'])) {
            $nomi[] = ['nome' => (string)$l['nome'], 'x' => (int)$l['x'], 'y' => (int)$l['y']];
        }
    }
    $figure = array_values(array_filter($figure, fn($f) => $f['figura'] && ($f['chi'] !== 'vicino' || !$coperta($f['x'], $f['y']))));
    $risposta['carta'] = ['figure' => $figure, 'luoghi' => $nomi, 'velo' => $viste];

    // con chi state parlando (il campo dialogo dello stato): il ritratto e' gia' sullo schermo del gioco; il nome solo se
    // lo conoscete, se no l'aspetto che il gioco racconta salutando
    $chi = intero_vivo($vivo['dialogo'] ?? null);
    if ($risposta['attivo'] && $chi !== null && $chi > 1 && isset($persone[$chi])) {
        $conosciuto = $noto($chi) && !empty($persone[$chi]['nome']);
        $aspetto = is_string($aspetti[$chi] ?? null) ? rtrim($aspetti[$chi], '. ') : '';
        $risposta['parlando'] = ['n' => $chi, 'nome' => $conosciuto ? (string)$persone[$chi]['nome'] : ($aspetto !== '' ? $aspetto : 'qualcuno'),
            'noto' => $conosciuto, 'ritratto' => $ritratti[$chi] ?? null, 'parole' => $parole_di($chi)];
    }
}

// ------------------------------------------------------------------ che cosa fare (assets/diario.js, «Cosa fare adesso»)
$catalogo = array_values(array_filter(leggio_dati('catalogo')['quest'] ?? [], fn($q) => is_array($q) && !empty($q['passi'])));
usort($catalogo, fn($a, $b) => (($a['tipo'] ?? '') === 'principale' ? 0 : 1) <=> (($b['tipo'] ?? '') === 'principale' ? 0 : 1)
    ?: ($a['ordine'] ?? 999) <=> ($b['ordine'] ?? 999));
$indizi = leggio_dati('indizi');
$per_en = array_column(luoghi_con_posto(), null, 'en');

/** Il posto di un passo rispetto all'Avatar: [passi, frase] se e' vicino, o null. Coi nomi solo con «Tutto». */
$qui = function (array $dove) use ($vivo, $x, $y, $z, $persone, $per_en, $ora, $settimana, $livello): ?array {
    if (!$vivo || $livello === 0) {
        return null;
    }
    $vicino = function (int $px, int $py, int $pz) use ($x, $y, $z): ?array {
        $n = leggio_passi($px - $x, $py - $y);
        return $pz === $z && $n <= LEGGIO_VICINO ? [$n, leggio_distanza($n, leggio_direzione($px - $x, $py - $y))] : null;
    };
    $nomi = $livello === 2;
    $p = is_int($dove['png'] ?? null) ? $persone[$dove['png']] ?? null : null;
    if ($p) {
        [$px, $py, $pz, $lavoro] = leggio_posto($p, $ora, $settimana);
        if ($v = $vicino($px, $py, $pz)) {
            $zona = leggio_zona($px, $py, $pz);
            return [$v[0], ($nomi ? (string)($p['nome'] ?? $p['tipo'] ?? 'Qualcuno') . ' è qui vicino, ' . $v[1] . ($zona ? ' (' . $zona['arrivo'] . ')' : '')
                : 'Chi cercate è qui vicino') . ($lavoro === LEGGIO_DORME ? ', ma a quest\'ora dorme.' : '.')];
        }
    }
    $luogo = $per_en[$dove['luogo'] ?? ''] ?? null;
    if (is_int($dove['x'] ?? null) && is_int($dove['y'] ?? null)) {
        if ($v = $vicino($dove['x'], $dove['y'], (int)($dove['z'] ?? 0))) {
            return [$v[0], $nomi ? 'Il posto è ' . $v[1] . '.' : 'Siete vicini al posto giusto.'];
        }
    } elseif ($luogo && !$p) {
        $dentro = (leggio_zona($x, $y, $z)['en'] ?? null) === $luogo['en'];
        $v = $vicino((int)$luogo['x'], (int)$luogo['y'], (int)$luogo['z']);
        if ($dentro || $v) {
            return [$v[0] ?? LEGGIO_VICINO, $dentro ? 'Siete nel posto giusto.' : ($nomi ? $luogo['nome'] . ' è ' . $v[1] . '.' : 'Siete vicini al posto giusto.')];
        }
    }
    return null;
};
$prima = true;                                              // la missione dell'Avatar e' aperta dall'inizio
foreach ($catalogo as $q) {
    $fatti = $esclusi = 0;
    $prossimo = null;
    foreach ($q['passi'] as $p) {
        $f = $passi[$q['id'] . '/' . $p['id']] ?? null;
        $fatti += $f === 'fatto' ? 1 : 0;
        $esclusi += $f === 'escluso' ? 1 : 0;
        $prossimo ??= $f === null ? $p : null;
    }
    $aperta = $fatti > 0 || ($prima && ($q['tipo'] ?? '') === 'principale');
    $prima = $prima && ($q['tipo'] ?? '') !== 'principale';
    if (!$prossimo || (!$aperta && $livello < 2)) {
        continue;
    }
    $i = $indizi[$q['id'] . '/' . $prossimo['id']] ?? [];
    $testi = array_values(array_filter(array_map(fn($t) => is_string($t) ? trim($t) : '', is_array($i['indizi'] ?? null) ? $i['indizi'] : [])));
    $vicino = $qui(is_array($i['dove'] ?? null) ? $i['dove'] : []);
    if (!$aperta && !$vicino) {
        continue;                                           // con «Tutto» delle non cominciate solo cio' che e' qui vicino
    }
    $di = count($q['passi']) - $esclusi;
    $da_fare = is_string($prossimo['da_fare'] ?? null) ? $prossimo['da_fare'] : '';
    $risposta['fare'][] = ['id' => (string)$q['id'], 'titolo' => (string)$q['titolo'], 'principale' => ($q['tipo'] ?? '') === 'principale',
        'conto' => $fatti ? "$fatti su $di" : 'da cominciare', 'pieno' => $di ? min(99, (int)round(100 * $fatti / $di)) : 0,
        'testo' => match ($livello) {
            0 => 'C\'è ancora qualcosa da fare.',
            1 => $testi[0] ?? 'Per questo passo non c\'è ancora un indizio.',
            2 => $da_fare !== '' ? $da_fare : ($testi[0] ?? ''),
        },
        'indizi' => $livello === 2 ? array_slice($testi, $da_fare !== '' ? 0 : 1, 3) : [],
        'qui' => $vicino[1] ?? null, 'passi' => $vicino[0] ?? null];
}
// prima cio' che e' vicino, dal piu' vicino; poi le principali e le altre nell'ordine del Diario
$ordine = array_flip(array_column($risposta['fare'], 'id'));
usort($risposta['fare'], fn($a, $b) => ($a['passi'] ?? 9999) <=> ($b['passi'] ?? 9999) ?: $ordine[$a['id']] <=> $ordine[$b['id']]);

header('Cache-Control: no-store');
rispondi(200, $risposta);
