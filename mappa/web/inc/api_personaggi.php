<?php
/**
 * L'azione 'personaggi' di api.php, che la inoltra con require (questo file sta in inc/, negato all'accesso diretto):
 * cio' che la pagina Personaggi (personaggi.php, assets/personaggi.js; PROGETTO_F5.md 5 bis.1) sa della partita.
 * Sola lettura della cronaca e degli appunti, con le funzioni di api.php (rispondi, cronaca, colonne, gruppo,
 * memorie, leggi_appunti...). I dati del gioco (album, agende, catalogo) la pagina li legge da dati/.
 *
 * GET api.php?azione=personaggi[&partita=N] (senza partita: quella giocata per ultima; una partita unita si legge
 * nella viva in cui e' confluita, che torna come 'partita'):
 *   partite     le partite vive, la piu' recente prima: {id, avatar, inizio, ultimo}
 *   partita     la viva scelta (0 senza cronaca o senza partite)
 *   avatar      {nome, ritratto}: il nome della partita e il ritratto dell'Avatar (0-11) dell'ultimo stato, o null
 *   conosciuti  gli abitanti conosciuti (memoria 'conosciuti': bit 0 dei flag, anche da un caricamento)
 *   compagni    chi e' stato nella compagnia almeno una volta (memoria 'compagni', Avatar escluso)
 *   meditati    gli altari (192-199) dove si e' meditato (memoria 'meditati': l'ottavo altare spegne i bit)
 *   flag        i 256 byte dei flag di dialogo dell'ultimo stato (memoria 'prec', chiave _flag), o null
 *   stato       {data, ora, x, y, z} dell'ultimo stato, o null
 *   incontri    il primo evento 'incontro' di ogni PNG nelle partite del gruppo: {n, reale, gioco, x, y, z, luogo,
 *               arrivo}; luogo e arrivo sono quelli della zona in cui stava l'Avatar (come zona() del cronista),
 *               ma prima il recinto del castello di Lord British, come l'album (genera_album.py) e la pagina
 *   caricati    chi un caricamento ha portato in memoria senza riga di diario (memoria 'senza_riga'): {n, reale,
 *               gioco}, la data dell'ultima riga scritta prima (quando il diario ha visto il salvataggio)
 *   passi       i passi di missione compiuti nel gruppo: {quest, passo, reale, escluso} (escluso 1: chiuso da un'altra
 *               strada, non compiuto)
 *   uccisi      (onda 3) i PNG uccisi in questa storia e non riportati in vita, dal registro; [] senza
 *   spunte      i passi spuntati a mano (appunti.sqlite, tipo 'passo') nel gruppo: {chiave, reale}
 *   schermate   le schermate del gruppo (tabella schermate della F5.3, la scrive il cronista): {id, reale, gioco, x, y,
 *               z, compagnia}, le 2000 piu' recenti; null se la cronaca non ha ancora la tabella
 */
declare(strict_types=1);

if (!function_exists('rispondi')) {
    // non e' passato da api.php (il .htaccess di inc/ nega gia' l'accesso diretto)
    http_response_code(404);
    exit;
}

// come CITTA, ZONA_CITTA e ZONA_LUOGO del cronista (valori 'en' di dati/luoghi.json)
const PERS_CITTA = ['Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia',
    "Buc's Den", 'Cove', 'Paws', "Serpent's Hold"];
const PERS_ZONA_CITTA = 80;
const PERS_ZONA_LUOGO = 20;
// il recinto del fossato del castello di Lord British (genera_album.py, CASTELLO; personaggi.js, RECINTO): per il
// cronista sta nella zona di Britain, per l'album e' un luogo suo e vale prima delle zone
const PERS_CASTELLO = ['nome' => 'Castello di Lord British', 'arrivo' => 'nel Castello di Lord British',
    'x0' => 281, 'y0' => 336, 'x1' => 333, 'y1' => 391, 'z' => 0];
const PERS_SCHERMATE = 2000;

/** I luoghi di dati/luoghi.json (nome, en, x, y, z, arrivo); vuoto se il file non si legge. */
function pers_luoghi(): array
{
    static $luoghi = null;
    if ($luoghi === null) {
        $j = json_decode((string)@file_get_contents(__DIR__ . '/../dati/luoghi.json'), true);
        $luoghi = array_values(array_filter(is_array($j) ? $j : [], fn($l) => is_array($l)
            && isset($l['nome'], $l['en'], $l['x'], $l['y'], $l['z'])));
    }
    return $luoghi;
}

/** Il luogo nella cui zona sta il punto, come Cronista.zona() col castello prima: [nome, arrivo] o [null, null]. */
function pers_zona(mixed $x, mixed $y, mixed $z): array
{
    if (!is_int($x) || !is_int($y) || !is_int($z)) {
        return [null, null];
    }
    $c = PERS_CASTELLO;
    if ($z === $c['z'] && $x >= $c['x0'] && $x <= $c['x1'] && $y >= $c['y0'] && $y <= $c['y1']) {
        return [$c['nome'], $c['arrivo']];
    }
    $migliore = null;
    $dist = INF;
    foreach (pers_luoghi() as $l) {
        if ((int)$l['z'] !== $z) {
            continue;
        }
        $d = hypot((int)$l['x'] - $x, (int)$l['y'] - $y) / (in_array($l['en'], PERS_CITTA, true) ? PERS_ZONA_CITTA : PERS_ZONA_LUOGO);
        if ($d <= 1 && $d < $dist) {
            $migliore = $l;
            $dist = $d;
        }
    }
    return $migliore ? [(string)$migliore['nome'], (string)($migliore['arrivo'] ?? 'a ' . $migliore['nome'])] : [null, null];
}

/** Un intero della cronaca (le colonne x, y, z, rif possono essere testo o NULL). */
function pers_intero(mixed $v): ?int
{
    if (is_int($v)) {
        return $v;
    }
    return is_string($v) && preg_match('/^-?[0-9]{1,9}$/', $v) ? (int)$v : null;
}

/** I 256 byte dei flag dell'ultimo stato: la lista _flag, o il testo esadecimale 'flag' come lo scrive il gioco. */
function pers_flag(mixed $prec): ?array
{
    if (!is_array($prec)) {
        return null;
    }
    $f = $prec['_flag'] ?? null;
    if (!is_array($f) && is_string($prec['flag'] ?? null) && preg_match('/^(?:[0-9a-fA-F]{2}){1,256}$/', $prec['flag'])) {
        $f = array_values(unpack('C*', (string)hex2bin($prec['flag'])));
    }
    if (!is_array($f) || !$f || count($f) > 256 || !array_is_list($f)) {
        return null;
    }
    foreach ($f as $b) {
        if (!is_int($b) || $b < 0 || $b > 255) {
            return null;
        }
    }
    return $f;
}

$risposta = ['partite' => [], 'partita' => 0, 'avatar' => null, 'conosciuti' => [], 'compagni' => [], 'meditati' => [],
    'flag' => null, 'stato' => null, 'incontri' => [], 'caricati' => [], 'passi' => [], 'uccisi' => [], 'spunte' => [], 'schermate' => null];
$ids = [];
try {
    $cr = cronaca();
    if (!$cr || !colonne($cr, 'partite')) {
        rispondi(200, $risposta);
    }
    $vive = [];
    foreach ($cr->query('SELECT id, avatar, inizio, ultimo FROM partite' . (con_unite($cr) ? ' WHERE unita_in IS NULL' : '')
        . ' ORDER BY ultimo DESC, id DESC')->fetchAll(PDO::FETCH_ASSOC) as $p) {
        $p['id'] = (int)$p['id'];
        $vive[] = $p;
    }
    $risposta['partite'] = $vive;
    $chiesta = isset($_GET['partita']) ? intero($_GET['partita'], 1, PHP_INT_MAX) : (int)($vive[0]['id'] ?? 0);
    if ($chiesta === 0) {
        rispondi(200, $risposta);
    }
    [$viva, $ids] = gruppo($cr, $chiesta);
    $risposta['partita'] = $viva;
    foreach ($vive as $p) {
        if ($p['id'] === $viva) {
            $risposta['avatar'] = ['nome' => $p['avatar'], 'ritratto' => null];
        }
    }

    // la memoria della viva: il cronista, unendo, fonde le memorie in lei
    $m = memorie($cr, [$viva], ['conosciuti', 'compagni', 'meditati', 'prec', 'senza_riga'])[$viva] ?? [];
    $risposta['conosciuti'] = lista_interi($m['conosciuti'] ?? null);
    $risposta['compagni'] = lista_interi($m['compagni'] ?? null);
    $risposta['meditati'] = array_values(array_filter(lista_interi($m['meditati'] ?? null), fn($n) => $n >= 192 && $n <= 199));
    $prec = is_array($m['prec'] ?? null) ? $m['prec'] : null;
    $risposta['flag'] = pers_flag($prec);
    if ($prec) {
        $testo = fn($v) => is_string($v) && mb_strlen($v) <= 40 ? $v : null;
        $risposta['stato'] = ['data' => $testo($prec['data'] ?? null), 'ora' => $testo($prec['ora'] ?? null),
            'x' => pers_intero($prec['x'] ?? null),
            'y' => pers_intero($prec['y'] ?? null), 'z' => pers_intero($prec['z'] ?? null)];
        $r = pers_intero($prec['ritratto'] ?? null);
        if ($risposta['avatar'] && $r !== null && $r >= 0 && $r < 12) {
            $risposta['avatar']['ritratto'] = $r;
        }
    }

    // il primo incontro di ogni PNG: il rif dell'evento e' il suo numero
    $in = segnaposti($ids);
    $st = $cr->prepare("SELECT rif, reale, gioco, x, y, z FROM eventi WHERE partita IN ($in) AND tipo = 'incontro' AND rif IS NOT NULL"
        . senza_annullate($cr) . ' ORDER BY id');
    $st->execute($ids);
    $visti = [];
    foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $e) {
        $n = pers_intero($e['rif']);
        if ($n === null || $n < 1 || $n > 255 || isset($visti[$n])) {
            continue;
        }
        $visti[$n] = true;
        $x = pers_intero($e['x']);
        $y = pers_intero($e['y']);
        $z = pers_intero($e['z']);
        [$luogo, $arrivo] = pers_zona($x, $y, $z);
        $risposta['incontri'][] = ['n' => $n, 'reale' => $e['reale'], 'gioco' => $e['gioco'], 'x' => $x, 'y' => $y, 'z' => $z,
            'luogo' => $luogo, 'arrivo' => $arrivo];
    }

    // chi un caricamento ha portato in memoria senza riga: ['incontro', n, id dell'ultima riga scritta prima]
    $caricati = [];
    foreach (is_array($m['senza_riga'] ?? null) ? $m['senza_riga'] : [] as $v) {
        if (is_array($v) && ($v[0] ?? null) === 'incontro' && is_int($v[1] ?? null) && !isset($visti[$v[1]]) && !isset($caricati[$v[1]])) {
            $caricati[$v[1]] = is_int($v[2] ?? null) ? $v[2] : 0;
        }
    }
    if ($caricati) {
        $quando = [];
        $righe = array_values(array_unique(array_filter($caricati)));
        if ($righe) {
            $st = $cr->prepare('SELECT id, reale, gioco FROM eventi WHERE id IN (' . segnaposti($righe) . ')');
            $st->execute($righe);
            foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $e) {
                $quando[(int)$e['id']] = $e;
            }
        }
        foreach ($caricati as $n => $riga) {
            $risposta['caricati'][] = ['n' => $n, 'reale' => $quando[$riga]['reale'] ?? null, 'gioco' => $quando[$riga]['gioco'] ?? null];
        }
    }

    $st = $cr->prepare("SELECT quest, passo, MIN(reale) AS reale, "
        . (in_array('escluso', colonne($cr, 'passi'), true) ? 'MIN(escluso)' : '0') . " AS escluso FROM passi WHERE partita IN ($in) GROUP BY quest, passo");
    $st->execute($ids);
    $risposta['passi'] = $st->fetchAll(PDO::FETCH_ASSOC);

    // onda 3 (campo.md 15): chi e' stato ucciso in questa storia (il cubo, png_uccisi, da chiunque) e non e' stato
    // riportato in vita: la Mappa non lo disegna piu'
    if (con_cubo($cr)) {
        $st = $cr->prepare("SELECT metrica, k1, k2, SUM(n) AS n FROM conteggi WHERE partita IN ($in) AND ambito = 'partita' AND lettura = 'storia'"
            . " AND metrica IN ('png_uccisi', 'resurrezioni') GROUP BY metrica, k1, k2");
        $st->execute($ids);
        $volte = [];
        foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
            $uccisione = $r['metrica'] === 'png_uccisi';
            $n = (string)$r[$uccisione ? 'k1' : 'k2'];
            if (preg_match('/^[0-9]+$/D', $n)) {
                $volte[$n] = ($volte[$n] ?? 0) + ($uccisione ? 1 : -1) * (int)$r['n'];
            }
        }
        $risposta['uccisi'] = array_map('intval', array_keys(array_filter($volte, fn(int $v): bool => $v > 0)));
    }

    // le schermate (F5.3): le colonne che servono a dire chi c'e' (dove e quando, e la compagnia)
    $campi = campi($cr, 'schermate', ['id', 'reale', 'gioco', 'x', 'y', 'z', 'compagnia'], ['id', 'partita', 'x', 'y', 'z', 'gioco']);
    if ($campi !== null) {
        $st = $cr->prepare("SELECT $campi FROM schermate WHERE partita IN ($in) ORDER BY id DESC LIMIT " . PERS_SCHERMATE);
        $st->execute($ids);
        $risposta['schermate'] = array_map(function (array $s): array {
            $c = is_string($s['compagnia']) ? json_decode($s['compagnia'], true) : null;
            return ['id' => (int)$s['id'], 'reale' => $s['reale'], 'gioco' => $s['gioco'], 'x' => pers_intero($s['x']),
                'y' => pers_intero($s['y']), 'z' => pers_intero($s['z']),
                'compagnia' => is_array($c) ? array_values(array_filter($c, 'is_int')) : []];
        }, $st->fetchAll(PDO::FETCH_ASSOC));
    }
} catch (PDOException $e) {
    guasto_cronaca($e);
}

// i passi spuntati a mano (come l'azione spunte, solo i passi): la stessa spunta in due partite unite vale una volta
if ($ids) {
    $risposta['spunte'] = leggi_appunti(function (PDO $pdo) use ($ids): array {
        $st = $pdo->prepare("SELECT chiave, MIN(reale) AS reale FROM spunte WHERE tipo = 'passo' AND partita IN ("
            . segnaposti($ids) . ') GROUP BY chiave ORDER BY chiave');
        $st->execute($ids);
        return $st->fetchAll(PDO::FETCH_ASSOC);
    }, []);
}
rispondi(200, $risposta);
