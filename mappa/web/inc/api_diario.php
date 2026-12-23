<?php
/**
 * L'azione 'diario_extra' di api.php, che la inoltra con require (questo file sta in inc/, negato all'accesso diretto):
 * cio' che il Diario (diario.php, assets/diario_extra.js) mostra in cima e nei capitoli, dall'onda 2 dell'audit del
 * 15/12/2026 (RAPPORTO.md, «Profondità» 4, 5 e 6; il cronista lo prepara in mappa/diario_extra.py). Sola lettura della
 * cronaca, con le funzioni di api.php (rispondi, cronaca, colonne, gruppo, memorie, avanzamenti...). Il livello di
 * spoiler lo applica la pagina, come per i traguardi e le missioni: qui ci sono i campi che servono a deciderlo.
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

$risposta = ['partita' => 0, 'oggi' => null, 'voci' => [], 'quasi' => [], 'ultimi' => (object)[], 'parole' => (object)[],
    'parlato' => []];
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
    $m = memorie($cr, array_values(array_unique([0, ...$ids])), ['prec', 'voci', 'avanzamento']);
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
} catch (PDOException $e) {
    guasto_cronaca($e);
}
rispondi(200, $risposta);
