<?php
/**
 * L'azione 'epilogo' di api.php, che la inoltra con require (questo file sta in inc/, negato all'accesso diretto):
 * cio' che serve alla pagina delle Virtu' (virtu.php, assets/virtu.js) e alla «Cronaca dell'Avatar» (assets/epilogo.js)
 * per il cammino delle virtu' e per l'epilogo «Che ne e' stato di Britannia» (onda 2 dell'audit del 15/12/2026).
 * Sola lettura della cronaca (con le funzioni di api.php: rispondi, cronaca, colonne, ambito, memorie...) e del livello
 * di spoiler degli appunti. Non scrive niente e non chiede niente al cronista: legge cio' che scrive gia'.
 *
 * GET api.php?azione=epilogo[&partita=N][&anteprima=1] (senza partita: quella giocata per ultima; una partita unita si
 * legge nella viva in cui e' confluita, che torna come 'partita'):
 *   partite   le partite vive, la piu' recente prima: {id, avatar, inizio, ultimo}
 *   partita   la viva scelta (0 senza cronaca o senza partite)
 *   avatar    il nome dell'Avatar della partita, o null
 *   spoiler   il livello di spoiler salvato (0, 1, 2; di serie 1), letto qui: decide se l'epilogo si manda
 *   finale    {visto, reale, gioco}: la riga del finale nel diario (tipo 'finale', come ha_finale() del cronista)
 *   aperto    l'epilogo e' nella risposta: a finale visto, o con 'anteprima=1' e lo spoiler «Tutto». Altrimenti i testi
 *             non partono dal server: la pagina dice solo che si apre a finale visto
 *   anteprima vero se l'epilogo c'e' solo come anteprima (finale non ancora visto)
 *   cammino   i fatti della partita che il cammino delle virtu' accende (tutti gia' accaduti, quindi senza spoiler):
 *             passi {"quest/passo": 0 compiuto, 1 escluso}, traguardi [id], oggetti [obj chiave posseduti almeno una
 *             volta], meditati [192-199], karma (l'ultimo), karma_cause {causa: {n, somma}} e karma_png {png: somma}
 *             (il cubo, metrica 'karma', nella storia), cadute (compagni caduti), furti, registro (vero se il cubo c'e')
 *   epilogo   se aperto: {numeri, schede}. numeri: karma (al finale, o l'ultimo), fascia, gargoyle (abbattuti dalla
 *             compagnia: n, stima), gargoyle_nomi (i gargoyle con un nome uccisi), caduti [{n, nome, volte, ora}] (i
 *             compagni caduti e se lo sono ancora alla fine), morti (le cadute dell'Avatar). schede: le schede di
 *             dati/epiloghi.json la cui condizione 'mostra' e' vera (o tutte, con lo spoiler «Tutto», le altre con
 *             esito 'mai'), ciascuna con la prima variante vera: {id, titolo, luogo, ritratto, scena, esito, testo}
 *
 * Le condizioni di epiloghi.json (epi_vero()): flag {npc, bit} (i flag dei dialoghi allo stato del finale o, senza, dell'
 * ultimo), passo e escluso
 * {id: "quest/passo"}, traguardo {id}, compagno {npc} (stato nella compagnia almeno una volta), compagnia {npc} (nella
 * compagnia all'ultimo stato), caduto {npc} (caduto in battaglia almeno una volta), morto {npc} (caduto e mai rialzato),
 * conosciuto {npc}, posseduto {obj}, reazione {id}, karma_min/karma_max {valore}, gargoyle_min {valore}, caduti_min
 * {valore}, morti_min {valore}, gargoyle_con_nome (la compagnia ha ucciso un gargoyle con un nome), ancora_morti (un compagno
 * caduto non e' stato rialzato), tutte/una {di: [...]}, non {di: {...}}. Un tipo sconosciuto e' falso.
 */
declare(strict_types=1);

if (!function_exists('rispondi')) {
    // non e' passato da api.php (il .htaccess di inc/ nega gia' l'accesso diretto)
    http_response_code(404);
    exit;
}

const EPI_DATI = __DIR__ . '/../dati/epiloghi.json';
// le cinque fasce del karma, come FASCE del cronista e della barra del gioco
const EPI_FASCE = ["Via dell'ombra", 'Cammino incerto', 'Viandante onesto', 'Sentiero della Virtù', 'Esemplare di Virtù'];
// come T_CADUTO del cronista: la riga di diario di un compagno che cade in battaglia (rif: il suo numero)
const EPI_CADUTO = ' cade in battaglia.';
// le specie dei gargoyle (bestiario.json: gargoyle alato, gargoyle senz'ali)
const EPI_GARGOYLE = ['362', '363'];

/** Il livello di spoiler salvato negli appunti, in sola lettura (come impostazioni_salvate() di comune.php). */
function epi_spoiler(): int
{
    if (!is_file(DB_APPUNTI)) {
        return SPOILER_DI_SERIE;
    }
    try {
        $pdo = new PDO('sqlite:' . DB_APPUNTI, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY, PDO::ATTR_TIMEOUT => 1]);
        $v = $pdo->query("SELECT valore FROM impostazioni WHERE chiave = 'spoiler'")->fetchColumn();
    } catch (Throwable $e) {
        // senza la tabella nessuno ha scelto; un altro guasto: quello di serie, che non apre niente in piu'
        return SPOILER_DI_SERIE;
    }
    $n = $v === false ? SPOILER_DI_SERIE : filter_var(trim((string)$v, "\" \t\n"), FILTER_VALIDATE_INT);
    return in_array($n, [0, 1, 2], true) ? $n : SPOILER_DI_SERIE;
}

/** I 256 byte dei flag dell'ultimo stato (come pers_flag() di api_personaggi.php), o null. */
function epi_flag(mixed $prec): ?array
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

/** I nomi dei PNG e chi e' un gargoyle (dati/personaggi.json): [numero => nome], [numero => true]. */
function epi_personaggi(): array
{
    static $p = null;
    if ($p === null) {
        $nomi = $garg = [];
        foreach (dati_json(DATI_PERSONAGGI) as $x) {
            if (is_array($x) && is_int($x['id'] ?? null)) {
                $nomi[$x['id']] = is_string($x['nome'] ?? null) ? $x['nome'] : null;
                if (($x['tipo'] ?? null) === 'gargoyle') {
                    $garg[$x['id']] = true;
                }
            }
        }
        $p = [$nomi, $garg];
    }
    return $p;
}

/** Una condizione di epiloghi.json sui fatti della partita ($f, vedi in fondo). */
function epi_vero(mixed $c, array $f): bool
{
    if (!is_array($c)) {
        return false;
    }
    $n = fn(string $k): ?int => is_int($c[$k] ?? null) ? $c[$k] : null;
    switch ($c['tipo'] ?? '') {
        case 'flag':
            $npc = $n('npc');
            $bit = $n('bit');
            return $f['flag'] !== null && $npc !== null && $bit !== null && $bit >= 0 && $bit < 8
                && isset($f['flag'][$npc]) && ($f['flag'][$npc] >> $bit & 1) === 1;
        case 'passo':
            return ($f['passi'][(string)($c['id'] ?? '')] ?? null) === 0;
        case 'escluso':
            return ($f['passi'][(string)($c['id'] ?? '')] ?? null) === 1;
        case 'traguardo':
            return isset($f['traguardi'][(string)($c['id'] ?? '')]);
        case 'compagno':
            return in_array($n('npc'), $f['compagni'], true);
        case 'compagnia':
            return in_array($n('npc'), $f['membri'], true);
        case 'caduto':
            return isset($f['caduti'][(int)$n('npc')]);
        case 'morto':
            return in_array($n('npc'), $f['morti_ora'], true);
        case 'conosciuto':
            return in_array($n('npc'), $f['conosciuti'], true);
        case 'posseduto':
            return in_array($n('obj'), $f['oggetti'], true);
        case 'reazione':
            return in_array((string)($c['id'] ?? ''), $f['reazioni'], true);
        case 'karma_min':
            return $f['karma'] !== null && $n('valore') !== null && $f['karma'] >= $n('valore');
        case 'karma_max':
            return $f['karma'] !== null && $n('valore') !== null && $f['karma'] <= $n('valore');
        case 'gargoyle_min':
            return $n('valore') !== null && $f['gargoyle'] >= $n('valore');
        case 'caduti_min':
            return $n('valore') !== null && count($f['caduti']) >= $n('valore');
        case 'gargoyle_con_nome':
            return $f['gargoyle_nomi'] !== [];
        case 'ancora_morti':
            return $f['morti_ora'] !== [];
        case 'morti_min':
            return $n('valore') !== null && $f['morti'] >= $n('valore');
        case 'tutte':
        case 'una':
            $di = $c['di'] ?? null;
            if (!is_array($di) || !$di) {
                return false;
            }
            foreach ($di as $d) {
                $v = epi_vero($d, $f);
                if ($c['tipo'] === 'una' && $v) {
                    return true;
                }
                if ($c['tipo'] === 'tutte' && !$v) {
                    return false;
                }
            }
            return $c['tipo'] === 'tutte';
        case 'non':
            return !epi_vero($c['di'] ?? null, $f);
    }
    return false;
}

/** Un elenco di nomi in italiano: «a», «a e b», «a, b e c». */
function epi_elenco(array $nomi): string
{
    $nomi = array_values($nomi);
    $u = array_pop($nomi);
    return $nomi ? implode(', ', $nomi) . ' e ' . $u : (string)$u;
}

/** Il testo di una variante con i segnaposto riempiti ({avatar}, {karma}, {fascia}, {gargoyle}, {caduti}...). */
function epi_testo(string $t, array $f, array $num): string
{
    $caduti = array_map(fn(array $c): string => $c['nome'], $num['caduti']);
    $morti = array_map(fn(array $c): string => $c['nome'], array_filter($num['caduti'], fn(array $c): bool => $c['ora']));
    $sost = [
        '{avatar}' => $f['avatar'] ?? 'l\'Avatar',
        '{karma}' => $num['karma'] === null ? '?' : (string)$num['karma'],
        '{fascia}' => $num['fascia'] ?? '',
        '{gargoyle}' => (string)$num['gargoyle'],
        '{gargoyle_nomi}' => epi_elenco($num['gargoyle_nomi']),
        '{caduti}' => epi_elenco($caduti),
        '{caduti_n}' => (string)count($caduti),
        '{morti_ora}' => epi_elenco($morti),
        '{morti}' => (string)$num['morti'],
    ];
    return strtr($t, $sost);
}

$risposta = ['partite' => [], 'partita' => 0, 'avatar' => null, 'spoiler' => epi_spoiler(),
    'finale' => ['visto' => false, 'reale' => null, 'gioco' => null], 'aperto' => false, 'anteprima' => false,
    'cammino' => ['passi' => (object)[], 'traguardi' => [], 'oggetti' => [], 'meditati' => [], 'karma' => null,
        'karma_cause' => (object)[], 'karma_png' => (object)[], 'cadute' => 0, 'furti' => 0, 'registro' => false],
    'epilogo' => null];
try {
    $cr = cronaca();
    if (!$cr || !colonne($cr, 'partite') || !colonne($cr, 'eventi')) {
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
    [$viva, $ids] = ambito($cr, $chiesta);
    $risposta['partita'] = $viva;
    foreach ($vive as $p) {
        if ($p['id'] === $viva) {
            $risposta['avatar'] = $p['avatar'];
        }
    }
    $in = segnaposti($ids);

    // il finale: la prima riga 'finale' del diario del gruppo
    $st = $cr->prepare("SELECT reale, gioco FROM eventi WHERE partita IN ($in) AND tipo = 'finale' ORDER BY reale, id LIMIT 1");
    $st->execute($ids);
    $fin = $st->fetch(PDO::FETCH_ASSOC);
    if ($fin) {
        $risposta['finale'] = ['visto' => true, 'reale' => $fin['reale'], 'gioco' => $fin['gioco']];
    }

    // i passi, con «escluso» dove la cronaca lo sa (onda 1); compiuto in una partita del gruppo vince su escluso
    $passi = [];
    $conEscluso = in_array('escluso', colonne($cr, 'passi'), true);
    if (colonne($cr, 'passi')) {
        $st = $cr->prepare('SELECT quest, passo, ' . ($conEscluso ? 'escluso' : '0') . " FROM passi WHERE partita IN ($in)");
        $st->execute($ids);
        foreach ($st->fetchAll(PDO::FETCH_NUM) as [$q, $pa, $e]) {
            $k = $q . '/' . $pa;
            $passi[$k] = isset($passi[$k]) ? min($passi[$k], (int)$e) : (int)$e;
        }
    }
    $traguardi = [];
    if (colonne($cr, 'traguardi')) {
        // anche quelli di carriera (partita 0), che valgono per ogni partita
        $st = $cr->prepare("SELECT DISTINCT traguardo FROM traguardi WHERE partita IN ($in) OR partita = 0");
        $st->execute($ids);
        $traguardi = array_fill_keys($st->fetchAll(PDO::FETCH_COLUMN), true);
    }

    $m = memorie($cr, [$viva], ['oggetti', 'meditati', 'compagni', 'conosciuti', 'reazioni', 'prec', 'caduti', 'stat',
        'uccisioni_stimate', 'finale_stato'])[$viva] ?? [];
    // lo stato da cui leggere i flag, i membri e il karma: a finale visto quello di allora (onda 3: 'finale_stato', che
    // il cronista scrive con la riga del finale; contenuti.md 11), non l'ultimo, perche' dopo il finale si puo' tornare a
    // giocare un salvataggio di prima. Le partite finite prima dell'onda 3 non l'hanno: resta 'prec'
    $prec = is_array($m['prec'] ?? null) ? $m['prec'] : null;
    $al_finale = $fin && is_array($m['finale_stato'] ?? null) ? $m['finale_stato'] : null;
    if ($al_finale) {
        $prec = ['flag' => $al_finale['flag'] ?? null, '_membri' => $al_finale['membri'] ?? null, 'karma' => $al_finale['karma'] ?? null];
    }
    $stat = mappa_numeri($m['stat'] ?? null);

    // il karma: al finale l'ultimo della serie fino alla riga del finale, se no l'ultimo; senza serie, l'ultimo stato
    $karma = $al_finale && is_int($prec['karma']) ? $prec['karma'] : null;
    if ($karma === null && $ids && campi($cr, 'serie', ['valore'], ['partita', 'metrica', 'valore', 'reale'])) {
        $st = $cr->prepare("SELECT valore FROM serie WHERE partita IN ($in) AND metrica = 'karma'"
            . ($fin ? ' AND reale <= ?' : '') . ' ORDER BY reale DESC, rowid DESC LIMIT 1');
        $st->execute($fin ? [...$ids, $fin['reale']] : $ids);
        $v = $st->fetchColumn();
        $karma = $v === false ? null : (int)$v;
    }
    if ($karma === null && $prec && is_int($prec['karma'] ?? null)) {
        $karma = $prec['karma'];
    }

    // il cubo: le cause del karma, i gargoyle abbattuti dalla compagnia, i PNG uccisi, le cadute, i furti (la storia)
    $cause = $perPng = [];
    $garg = 0;
    $gargStima = false;
    $pngUccisi = [];
    $cadute = $furti = 0;
    $conCubo = con_cubo($cr);
    if ($conCubo) {
        $sel = campi($cr, 'conteggi', ['metrica', 'k1', 'k2', 'n', 'somma', 'stima']);
        $st = $cr->prepare("SELECT $sel FROM conteggi WHERE partita IN ($in) AND ambito = 'partita'"
            . " AND lettura = 'storia' AND metrica IN ('karma', 'uccisioni', 'png_uccisi', 'cadute', 'furti')");
        $st->execute($ids);
        foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
            $compagnia = preg_match('/^[0-9]+$/', (string)$r['k2']) === 1;
            switch ($r['metrica']) {
                case 'karma':
                    $c = $r['k1'] !== '' ? $r['k1'] : 'altro';
                    $cause[$c]['n'] = ($cause[$c]['n'] ?? 0) + (int)$r['n'];
                    $cause[$c]['somma'] = ($cause[$c]['somma'] ?? 0) + (int)round((float)$r['somma']);
                    if ($c === 'dialogo' && preg_match('/^[0-9]+$/', (string)$r['k2'])) {
                        $perPng[$r['k2']] = ($perPng[$r['k2']] ?? 0) + (int)round((float)$r['somma']);
                    }
                    break;
                case 'uccisioni':
                    if ($compagnia && in_array((string)$r['k1'], EPI_GARGOYLE, true)) {
                        $garg += (int)$r['n'];
                        $gargStima = $gargStima || (int)$r['stima'] === 1;
                    }
                    break;
                case 'png_uccisi':
                    if ($compagnia && preg_match('/^[0-9]+$/', (string)$r['k1'])) {
                        $pngUccisi[(int)$r['k1']] = true;
                    }
                    break;
                case 'cadute':
                    $cadute += (int)$r['n'];
                    break;
                case 'furti':
                    $furti += (int)$r['n'];
                    break;
            }
        }
    }
    if (!$conCubo || !$cause && !$garg) {
        // senza registro: i gargoyle stimati dall'esperienza (memoria del cronista, F5.2)
        $us = mappa_numeri($m['uccisioni_stimate'] ?? null);
        $g = (int)($us['362'] ?? 0) + (int)($us['363'] ?? 0);
        if ($g > $garg) {
            $garg = $g;
            $gargStima = true;
        }
    }

    // i compagni caduti: le righe del diario «X cade in battaglia.» (rif il numero) e chi lo e' ancora alla fine
    [$nomi, $sonoGargoyle] = epi_personaggi();
    $caduti = [];
    $st = $cr->prepare("SELECT rif, testo FROM eventi WHERE partita IN ($in) AND tipo = 'morte' AND rif IS NOT NULL"
        . senza_annullate($cr) . ($fin ? ' AND reale <= ?' : '') . ' ORDER BY id');
    $st->execute($fin ? [...$ids, $fin['reale']] : $ids);
    foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
        if (!preg_match('/^[0-9]+$/', (string)$r['rif']) || !str_ends_with((string)$r['testo'], EPI_CADUTO)) {
            continue;
        }
        $n = (int)$r['rif'];
        $caduti[$n] = ($caduti[$n] ?? 0) + 1;
    }
    $morti = lista_interi($m['caduti'] ?? null);
    $membri = $prec && is_array($prec['_membri'] ?? null) ? lista_interi($prec['_membri']) : [];
    $fatti = [
        'avatar' => $risposta['avatar'],
        'flag' => epi_flag($prec),
        'passi' => $passi,
        'traguardi' => $traguardi,
        'compagni' => lista_interi($m['compagni'] ?? null),
        'membri' => $membri,
        'caduti' => $caduti,
        'morti_ora' => $morti,
        'conosciuti' => lista_interi($m['conosciuti'] ?? null),
        'oggetti' => lista_interi($m['oggetti'] ?? null),
        'reazioni' => lista_testi($m['reazioni'] ?? null),
        'karma' => $karma,
        'gargoyle' => $garg,
        'gargoyle_nomi' => array_values(array_map(fn(int $n): string => $nomi[$n] ?? ('n. ' . $n),
            array_filter(array_keys($pngUccisi), fn(int $n): bool => isset($sonoGargoyle[$n])))),
        'morti' => (int)($stat['morti'] ?? 0),
    ];

    $risposta['cammino'] = ['passi' => (object)$passi, 'traguardi' => array_keys($traguardi), 'oggetti' => $fatti['oggetti'],
        'meditati' => lista_interi($m['meditati'] ?? null), 'karma' => $karma, 'karma_cause' => (object)$cause,
        'karma_png' => (object)$perPng, 'cadute' => $cadute ?: array_sum($caduti), 'furti' => $furti, 'registro' => $conCubo];

    // l'epilogo: a finale visto, o in anteprima chiesta con lo spoiler «Tutto»
    $anteprima = !$fin && !empty($_GET['anteprima']) && $risposta['spoiler'] === 2;
    if ($fin || $anteprima) {
        $risposta['aperto'] = true;
        $risposta['anteprima'] = $anteprima;
        $num = [
            'karma' => $karma,
            'fascia' => $karma === null ? null : EPI_FASCE[max(0, min(4, intdiv($karma, 20)))],
            'gargoyle' => $garg,
            'gargoyle_stima' => $gargStima,
            'gargoyle_nomi' => $fatti['gargoyle_nomi'],
            'caduti' => array_values(array_map(fn(int $n, int $volte): array => ['n' => $n, 'nome' => $nomi[$n] ?? ('n. ' . $n),
                'volte' => $volte, 'ora' => in_array($n, $morti, true)], array_keys($caduti), $caduti)),
            'morti' => $fatti['morti'],
        ];
        $schede = [];
        $catalogo = dati_json(EPI_DATI);
        foreach (is_array($catalogo['schede'] ?? null) ? $catalogo['schede'] : [] as $s) {
            if (!is_array($s) || !is_string($s['id'] ?? null) || !is_array($s['varianti'] ?? null)) {
                continue;
            }
            $mostra = !isset($s['mostra']) || epi_vero($s['mostra'], $fatti);
            $voce = null;
            if ($mostra) {
                foreach ($s['varianti'] as $v) {
                    if (is_array($v) && is_string($v['testo'] ?? null) && (!isset($v['se']) || epi_vero($v['se'], $fatti))) {
                        $voce = $v;
                        break;
                    }
                }
            } elseif ($risposta['spoiler'] === 2 && is_string($s['mai'] ?? null)) {
                // un filo mai preso in mano: solo con «Tutto», e la pagina lo mette fra le strade non prese
                $voce = ['esito' => 'mai', 'testo' => $s['mai']];
            }
            if ($voce === null) {
                continue;
            }
            $schede[] = ['id' => $s['id'], 'titolo' => (string)($s['titolo'] ?? $s['id']), 'luogo' => $s['luogo'] ?? null,
                'ritratto' => is_int($s['ritratto'] ?? null) ? $s['ritratto'] : null, 'scena' => $s['scena'] ?? null,
                'esito' => (string)($voce['esito'] ?? 'chiuso'), 'testo' => epi_testo($voce['testo'], $fatti, $num),
                'voce' => is_string($voce['voce'] ?? null) ? $voce['voce'] : null,
                'chi' => is_string($voce['chi'] ?? null) ? $voce['chi'] : null];
        }
        $risposta['epilogo'] = ['numeri' => $num, 'schede' => $schede,
            'apertura' => is_string($catalogo['apertura'] ?? null) ? epi_testo($catalogo['apertura'], $fatti, $num) : null,
            'chiusura' => is_string($catalogo['chiusura'] ?? null) ? epi_testo($catalogo['chiusura'], $fatti, $num) : null];
    }
} catch (PDOException $e) {
    guasto_cronaca($e);
}
rispondi(200, $risposta);
