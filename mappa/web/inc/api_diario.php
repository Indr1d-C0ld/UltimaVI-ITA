<?php
/**
 * L'azione 'diario_extra' di api.php, che la inoltra con require (questo file sta in inc/, negato all'accesso diretto):
 * cio' che il Diario (diario.php, assets/diario_extra.js) mostra in cima e nei capitoli, dall'onda 2 dell'audit del
 * 15/12/2026 (RAPPORTO.md, «Profondità» 4, 5 e 6; il cronista lo prepara in mappa/diario_extra.py). Sola lettura della
 * cronaca, con le funzioni di api.php (rispondi, cronaca, colonne, gruppo, memorie, avanzamenti...). Il livello di
 * spoiler lo applica la pagina, come per i traguardi e le missioni: qui ci sono i campi che servono a deciderlo. Salvo
 * che per 'storia' (onda 4): di un capitolo ancora aperto il titolo e che cosa lo chiude partono solo con «Tutto».
 *
 * GET api.php?azione=diario_extra[&partita=N] (senza partita: quella giocata per ultima; una partita unita si legge
 * nella viva in cui e' confluita, che torna come 'partita'):
 *   partita   la viva scelta (0 senza cronaca o senza partite)
 *   oggi      la data di gioco dell'ultimo stato ('M-GG-AAAA'), o dell'ultima riga del diario; null se non c'e'
 *   voci      le voci di taverna (memoria 'voci', una per giorno di gioco, dalla piu' vecchia): {giorno, voci: [tre voci,
 *             una per livello di spoiler: {tipo, testo, npc?, parola?, quest?, chiesta_poi?}]}; chiesta_poi e' vero
 *             se la parola di quella voce poi l'avete chiesta
 *   quasi     i traguardi a soglia non ancora sbloccati, dal piu' avanzato (al piu' QUASI_API): {id, titolo, n,
 *             soglia, segreto, spoiler, carriera}
 *   ultimi    {missione: {gioco, reale}} dell'ultimo passo di ogni missione (righe 'quest' del diario, rif missione/passo)
 *   parole    {npc: [parole]} delle parole evidenziate viste e mai chieste (tabella parole_png del cronista)
 *   parlato   i numeri delle persone con cui avete parlato (conversazioni o parole registrate)
 *   storia    i capitoli della storia (dati/capitoli.json, chiusi dal cronista: mappa/storia.py), null senza i dati, o finche' il
 *             cronista non ha guardato i capitoli di questa partita (memoria 'valutati'):
 *             {spoiler (il livello salvato, con cui la risposta e' fatta), chiusi: [{id, titolo, epigrafe: {testo, chi, npc?, libro?}, racconto, evento, gioco, reale, gia, traguardo?:
 *             {id, titolo}}] nell'ordine in cui si sono chiusi (il numero di un capitolo e' il suo posto), continua (ne
 *             restano), restano (quanti; null con «Nessuno»), aperti: [{titolo, da_fare}] (solo con «Tutto»)}. Di un
 *             capitolo gia' chiuso prima che il diario lo raccontasse (gia) gioco e reale sono quelli dell'ultimo dei suoi
 *             passi, se il diario l'ha visto compiere, se no null
 */
declare(strict_types=1);

if (!function_exists('rispondi')) {
    http_response_code(404);
    exit;
}

const QUASI_API = 24;

/** {id: {titolo, segreto, spoiler, carriera}} dai tre file dei traguardi (catalogo, generali, nuovi). */
function diario_traguardi(): array
{
    $t = [];
    $cat = dati_json(__DIR__ . '/../dati/catalogo.json');
    $liste = [is_array($cat['traguardi'] ?? null) ? $cat['traguardi'] : [], dati_json(__DIR__ . '/../dati/traguardi_generali.json'),
        dati_json(__DIR__ . '/../dati/traguardi_nuovi.json')];
    foreach ($liste as $lista) {
        foreach (is_array($lista) ? $lista : [] as $x) {
            if (is_array($x) && is_string($x['id'] ?? null) && is_string($x['titolo'] ?? null) && !isset($t[$x['id']])) {
                // onda 3: della condizione quanto serve a scrivere il conto come i Traguardi (in ore, U6.misuraConto)
                $c = is_array($x['condizione'] ?? null) ? $x['condizione'] : [];
                $t[$x['id']] = ['titolo' => $x['titolo'], 'segreto' => !empty($x['segreto']),
                    'spoiler' => is_int($x['spoiler'] ?? null) ? $x['spoiler'] : 0, 'carriera' => !empty($x['carriera']),
                    'condizione' => array_intersect_key($c, array_flip(['tipo', 'nome', 'fatto', 'min']))];
            }
        }
    }
    return $t;
}

/** Il livello di spoiler salvato negli appunti (di serie 1), come bib_spoiler() di api_biblioteca.php. */
function diario_spoiler(): int
{
    $v = leggi_appunti(fn(PDO $pdo): mixed => $pdo->query("SELECT valore FROM impostazioni WHERE chiave = 'spoiler'")->fetchColumn(), null);
    return in_array($v, ['0', '1', '2'], true) ? (int)$v : SPOILER_DI_SERIE;
}

/** Gli id dei passi ("missione/passo") che una condizione di capitoli.json guarda; una missione vale tutti i suoi passi. */
function diario_passi_di(mixed $c, array $missioni): array
{
    if (!is_array($c)) {
        return [];
    }
    if (($c['tipo'] ?? null) === 'passo' && is_string($c['id'] ?? null)) {
        return [$c['id']];
    }
    if (($c['tipo'] ?? null) === 'missione' && is_string($c['id'] ?? null)) {
        return $missioni[$c['id']] ?? [];
    }
    $r = [];
    foreach (is_array($c['di'] ?? null) ? (array_is_list($c['di']) ? $c['di'] : [$c['di']]) : [] as $x) {
        $r = [...$r, ...diario_passi_di($x, $missioni)];
    }
    return $r;
}

/** I capitoli della storia della partita (vedi 'storia' nell'intestazione). */
function diario_storia(PDO $cr, array $ids, int $livello): ?array
{
    $capitoli = [];
    foreach (dati_json(__DIR__ . '/../dati/capitoli.json')['capitoli'] ?? [] as $c) {
        if (is_array($c) && is_string($c['id'] ?? null) && is_string($c['titolo'] ?? null)) {
            $capitoli[$c['id']] = $c;
        }
    }
    if (!$capitoli) {
        return null;
    }
    $gia = '(già compiuto prima del diario)';      // GIA del cronista
    $in = segnaposti($ids);
    $valide = senza_annullate($cr);
    $presi = [];
    if (colonne($cr, 'traguardi')) {
        $st = $cr->prepare("SELECT traguardo FROM traguardi WHERE partita IN ($in)");
        $st->execute($ids);
        $presi = array_flip($st->fetchAll(PDO::FETCH_COLUMN));
    }
    $titoli = diario_traguardi();
    $missioni = null;
    $chiusi = [];
    $st = $cr->prepare("SELECT id, rif, testo, gioco, reale FROM eventi WHERE partita IN ($in) AND tipo = 'capitolo'$valide ORDER BY id");
    $st->execute($ids);
    foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
        [$id, $strade] = array_pad(explode('/', (string)$r['rif'], 2), 2, '');
        if (!isset($capitoli[$id]) || isset($chiusi[$id])) {
            continue;
        }
        $c = $capitoli[$id];
        $prese = array_flip(explode(',', $strade));
        $racconto = [];
        foreach (is_array($c['racconto'] ?? null) ? $c['racconto'] : [] as $pezzo) {
            if (is_string($pezzo)) {
                $racconto[] = $pezzo;
                continue;
            }
            foreach (is_array($pezzo) ? $pezzo : [] as $v) {
                if (is_array($v) && is_string($v['testo'] ?? null) && is_string($v['id'] ?? null) && isset($prese[$v['id']])) {
                    $racconto[] = $v['testo'];
                    break;
                }
            }
        }
        $gioco = $r['gioco'];
        $reale = $r['reale'];
        $prima = str_contains((string)$r['testo'], $gia);
        if ($prima) {
            if ($missioni === null) {
                $missioni = [];
                foreach (dati_json(__DIR__ . '/../dati/catalogo.json')['quest'] ?? [] as $q) {
                    foreach (is_array($q['passi'] ?? null) ? $q['passi'] : [] as $p) {
                        $missioni[$q['id']][] = $q['id'] . '/' . $p['id'];
                    }
                }
            }
            $gioco = $reale = null;
            if ($passi = diario_passi_di($c['chiude'] ?? null, $missioni)) {
                $ult = $cr->prepare("SELECT testo, gioco, reale FROM eventi WHERE partita IN ($in) AND tipo = 'quest' AND rif IN ("
                    . segnaposti($passi) . ")$valide ORDER BY id DESC LIMIT 1");
                $ult->execute([...$ids, ...$passi]);
                $u = $ult->fetch(PDO::FETCH_ASSOC);
                if ($u && !str_contains((string)$u['testo'], $gia)) {
                    [$gioco, $reale] = [$u['gioco'], $u['reale']];
                }
            }
        }
        $e = is_array($c['epigrafe'] ?? null) ? $c['epigrafe'] : [];
        $voce = ['id' => $id, 'titolo' => $c['titolo'], 'epigrafe' => array_intersect_key($e, array_flip(['testo', 'chi', 'npc', 'libro'])),
            'racconto' => implode(' ', $racconto), 'evento' => (int)$r['id'], 'gioco' => $gioco, 'reale' => $reale, 'gia' => $prima];
        $t = $c['traguardo'] ?? null;
        if (is_string($t) && isset($presi[$t], $titoli[$t])) {
            $voce['traguardo'] = ['id' => $t, 'titolo' => $titoli[$t]['titolo']];
        }
        $chiusi[$id] = $voce;
    }
    $aperti = array_values(array_diff_key($capitoli, $chiusi));
    return ['spoiler' => $livello, 'chiusi' => array_values($chiusi), 'continua' => (bool)$aperti, 'restano' => $livello > 0 ? count($aperti) : null,
        'aperti' => $livello === 2 ? array_map(fn($c) => ['titolo' => $c['titolo'], 'da_fare' => (string)($c['da_fare'] ?? '')], $aperti) : []];
}

$risposta = ['partita' => 0, 'oggi' => null, 'voci' => [], 'quasi' => [], 'ultimi' => (object)[], 'parole' => (object)[],
    'parlato' => [], 'storia' => null];
try {
    $cr = cronaca();
    if (!$cr || !colonne($cr, 'partite') || !colonne($cr, 'eventi')) {
        rispondi(200, $risposta);
    }
    $chiesta = isset($_GET['partita']) ? intero($_GET['partita'], 1, PHP_INT_MAX) : 0;
    if ($chiesta === 0) {
        $chiesta = (int)($cr->query('SELECT id FROM partite' . (con_unite($cr) ? ' WHERE unita_in IS NULL' : '')
            . ' ORDER BY ultimo DESC, id DESC LIMIT 1')->fetchColumn() ?: 0);
    }
    if ($chiesta === 0) {
        rispondi(200, $risposta);
    }
    [$viva, $ids] = gruppo($cr, $chiesta);
    $risposta['partita'] = $viva;
    $in = segnaposti($ids);

    // oggi: la data dell'ultimo stato (memoria 'prec'), se no quella dell'ultima riga
    $m = memorie($cr, array_values(array_unique([0, ...$ids])), ['prec', 'voci', 'avanzamento', 'valutati']);
    $data = $m[$viva]['prec']['data'] ?? null;
    if (!is_string($data) || !preg_match('/^\d{1,2}-\d{1,2}-\d{1,4}$/', $data)) {
        $st = $cr->prepare("SELECT gioco FROM eventi WHERE partita IN ($in) AND gioco IS NOT NULL ORDER BY id DESC LIMIT 1");
        $st->execute($ids);
        $g = $st->fetchColumn();
        $data = is_string($g) && preg_match('/^(\d{1,2}-\d{1,2}-\d{1,4})\b/', $g, $x) ? $x[1] : null;
    }
    $risposta['oggi'] = $data;

    // le parole mai chieste e le persone con cui si e' parlato (le tabelle ci sono dalla F5.6b)
    $chieste = [];
    if (colonne($cr, 'parole_png')) {
        $st = $cr->prepare('SELECT npc, parola, chiesta, vista FROM parole_png WHERE partita = ? ORDER BY prima_reale, npc, parola');
        $st->execute([$viva]);
        $parole = [];
        $parlato = [];
        foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
            $n = (int)$r['npc'];
            $parlato[$n] = true;
            if ((int)$r['chiesta']) {
                $chieste[$n . '/' . $r['parola']] = true;
            } elseif ((int)$r['vista'] > 0 && $n !== 1) {
                $parole[(string)$n][] = (string)$r['parola'];
            }
        }
        $risposta['parole'] = (object)$parole;
        if (colonne($cr, 'conversazioni')) {
            $st = $cr->prepare("SELECT DISTINCT COALESCE(script, npc) FROM conversazioni WHERE partita IN ($in) AND npc IS NOT NULL");
            $st->execute($ids);
            foreach ($st->fetchAll(PDO::FETCH_COLUMN) as $n) {
                $parlato[(int)$n] = true;
            }
        }
        $risposta['parlato'] = array_map('intval', array_keys($parlato));
    }

    // le voci: della viva e delle partite unite in lei, una per giorno (vale quella della viva)
    $voci = [];
    foreach ([$viva, ...array_diff($ids, [$viva])] as $p) {
        foreach (is_array($m[$p]['voci'] ?? null) ? $m[$p]['voci'] : [] as $v) {
            if (!is_array($v) || !is_string($v['giorno'] ?? null) || isset($voci[$v['giorno']])
                || !is_array($v['voci'] ?? null) || count($v['voci']) !== 3) {
                continue;
            }
            $tre = [];
            foreach ($v['voci'] as $x) {
                $x = is_array($x) && is_string($x['testo'] ?? null) ? $x : ['tipo' => 'generica', 'testo' => ''];
                $y = ['tipo' => is_string($x['tipo'] ?? null) ? $x['tipo'] : 'generica', 'testo' => $x['testo']];
                foreach (['npc', 'parola', 'quest'] as $k) {
                    if (isset($x[$k]) && (is_int($x[$k]) || is_string($x[$k]))) {
                        $y[$k] = $x[$k];
                    }
                }
                if (isset($y['npc'], $y['parola'])) {
                    $y['chiesta_poi'] = isset($chieste[$y['npc'] . '/' . $y['parola']]);
                }
                $tre[] = $y;
            }
            $voci[$v['giorno']] = ['giorno' => $v['giorno'], 'voci' => $tre];
        }
    }
    // dalla piu' vecchia: l'ordine dei giorni di gioco (mesi di 28 giorni, 12 mesi)
    $ordine = function (string $g): int {
        [$me, $gi, $an] = array_map('intval', explode('-', $g)) + [0, 0, 0];
        return ($an * 12 + $me - 1) * 28 + $gi - 1;
    };
    uasort($voci, fn($a, $b) => $ordine($a['giorno']) <=> $ordine($b['giorno']));
    $risposta['voci'] = array_values($voci);

    // quasi fatti: l'avanzamento della viva e della carriera, coi dati del traguardo per decidere lo spoiler
    $tr = diario_traguardi();
    $quasi = [];
    foreach ([avanzamenti($m[$viva]['avanzamento'] ?? null), avanzamenti($m[0]['avanzamento'] ?? null)] as $i => $av) {
        foreach ($av as $id => [$n, $s]) {
            if (!isset($tr[$id]) || isset($quasi[$id]) || $s <= 1 || $n <= 0 || $n >= $s) {
                continue;
            }
            $quasi[$id] = ['id' => $id, 'n' => $n, 'soglia' => $s] + $tr[$id] + ['carriera' => $i === 1];
        }
    }
    // dal piu' vicino alla soglia; a pari merito la soglia piu' piccola, poi il titolo: la regola di «Quasi fatti» della
    // pagina Traguardi (traguardi.js), concordata con la sessione MAPPA VIVA
    uasort($quasi, fn($a, $b) => [$b['n'] / $b['soglia'], $a['soglia'], $a['titolo']] <=> [$a['n'] / $a['soglia'], $b['soglia'], $b['titolo']]);
    $risposta['quasi'] = array_slice(array_values($quasi), 0, QUASI_API);

    // l'ultimo passo di ogni missione: l'ultima riga 'quest' scritta
    // onda 3: non le righe annullate da un caricamento (il futuro abbandonato), come ultimi_passi() del cronista
    $st = $cr->prepare("SELECT rif, gioco, reale FROM eventi WHERE partita IN ($in) AND tipo = 'quest' AND rif IS NOT NULL"
        . (in_array('annullata', colonne($cr, 'eventi'), true) ? ' AND annullata = 0' : '') . ' ORDER BY id');
    $st->execute($ids);
    $ultimi = [];
    foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
        if (is_string($r['rif']) && preg_match('/^([a-z0-9_]+)\/[a-z0-9_]+$/', $r['rif'], $x)) {
            $ultimi[$x[1]] = ['gioco' => $r['gioco'], 'reale' => $r['reale']];
        }
    }
    $risposta['ultimi'] = (object)$ultimi;
    // una partita i cui capitoli il cronista non ha ancora guardato (e' di prima della 0.11.0, e il cronista nuovo non e' ancora
    // partito) non ha la storia «tutta da scrivere»: non si sa, e non si dice
    if (!empty($m[$viva]['valutati']['capitoli'])) {
        $risposta['storia'] = diario_storia($cr, $ids, diario_spoiler());
    }
} catch (PDOException $e) {
    guasto_cronaca($e);
}
rispondi(200, $risposta);
