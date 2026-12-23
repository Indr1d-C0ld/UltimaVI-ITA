<?php
/**
 * L'azione 'biblioteca' di api.php, che la inoltra con require (questo file sta in inc/, negato all'accesso diretto):
 * cio' che la pagina Biblioteca (biblioteca.php, assets/biblioteca.js; onda 2 dell'audit del 15/12/2026, sessione
 * BIBLIOTECA) sa della partita. Sola lettura della cronaca, con le funzioni di api.php (rispondi, cronaca, ambito,
 * cubo, scorri_grezzi, righe_conversazione, memorie...). I dati fissi (i testi, le voci del taccuino e le canzoni,
 * con il modo di riconoscerle) sono in dati/biblioteca.json, che scrive strumenti/genera_biblioteca.py.
 *
 * Tutto quello che si rende e' gia' stato visto dal giocatore: i testi che ha letto, le righe delle conversazioni
 * che ha avuto, le strofe del bardo. Il livello di spoiler lo applica la pagina sulle voci che qui mancano.
 * Le letture valgono nel 'vissuto' (anche in un ramo poi abbandonato con un caricamento: il libro lo si e' letto),
 * e cosi' le conversazioni (anche le abbandonate).
 *
 * GET api.php?azione=biblioteca[&partita=N] (senza partita: quella giocata per ultima; una partita unita si legge
 * nella viva in cui e' confluita; 0 la carriera, tutte le partite):
 *   partita     la viva scelta (0 senza cronaca o senza partite)
 *   tabelle     {cubo, telemetria, conversazioni, eventi}: le fonti che la cronaca ha (false: la pagina lo dice)
 *   letture     testo => {n, prima: {reale, gioco, luogo} | null}: i testi letti (la chiave di libri.json); n dal
 *               cubo 'letture' (vissuto) o, senza, dagli eventi grezzi; prima dall'evento 'lettura' piu' vecchio
 *   sentite     id della voce (taccuino o canzone di biblioteca.json) => {volte, prima: {reale, gioco, luogo, npc,
 *               nome, conversazione}, righe: [testo]}: le conversazioni in cui il personaggio l'ha detta; righe sono
 *               quelle della prima volta (per una canzone dall'inizio alla fine, al piu' BIB_RIGHE_CANZONE)
 *   meditati    gli altari (192-199) dove si e' meditato (memoria 'meditati' delle partite del gruppo)
 *   campi       le rune (0-7) con cui si e' dissolto il campo di un santuario (cubo 'usi', campo_runa)
 *   singolarita vero se il passo 'sacra_missione/mantra' e' compiuto (il Mantra della Singolarita' pronunciato)
 *   strumenti   [{obj, n}] gli strumenti suonati (cubo 'usi', strumento), note: le note suonate, pietre: le volte
 *               che «Pietre» e' stata suonata fino in fondo (METRICHE.md)
 *   strofe      [{reale, gioco, luogo, cantore, versi}] le strofe del bardo al bivacco (righe 'canto' del diario,
 *               «Al bivacco Iolo canta: «v1 / v2 / v3»»), dalla piu' recente, al piu' BIB_STROFE
 *   cronologia  onda 4 (analisi del 22/12/2026): la Cronologia di Britannia (dati/cronologia.json, che la pagina non
 *               scarica), gia' passata per lo spoiler salvato negli appunti:
 *               {spoiler, ere: [{id, titolo, testi: [k], note_testi: {k: nota}, nota, voci: [{id, npc, nome, luogo,
 *               volte, prima, righe, nota}], mancano}], nascoste: {ere, voci}}.
 *               Con «Nessuno» e «Prudente» solo le ere di cui si e' letto un testo o sentita una voce, e di quelle solo
 *               i testi letti e le voci sentite; mancano (quante cose restano in quell'era) solo da «Prudente». Con
 *               «Tutto» ogni era, e le voci non sentite senza la battuta (volte 0, righe vuote).
 *               nota e' {gioco, anno, testo}, il legame con gli altri Ultima: null con «Nessuno» (nascoste.note: true
 *               se per questo se ne sono taciute)
 */
declare(strict_types=1);

if (!function_exists('rispondi')) {
    // non e' passato da api.php (il .htaccess di inc/ nega gia' l'accesso diretto)
    http_response_code(404);
    exit;
}

const BIB_RIGHE_CANZONE = 40;     // righe al piu' di una canzone (le piu' lunghe, Sionnach e Lazeena, ne hanno 14)
const BIB_STROFE = 500;
const BIB_GREZZI = 100000;        // eventi 'lettura' letti al piu' per le prime volte
const BIB_SCANSIONE = 20000;      // conversazioni lette al piu' (come CONV_SCANSIONE)

/** dati/biblioteca.json (vuoto se manca: la pagina lo dice). */
function bib_dati(): array
{
    return dati_json(__DIR__ . '/../dati/biblioteca.json');
}

/** Il testo di una riga ridotto a parole: piano, ogni segno che non e' lettera o cifra uno spazio, spazi ai lati. */
function bib_parole(string $s): string
{
    return ' ' . trim(preg_replace('/[^a-z0-9]+/', ' ', piano($s)) ?? '') . ' ';
}

/** Una riga (gia' piana e in parole) e' riconosciuta dalla fonte {cerca | regex}? */
function bib_riconosce(array $fonte, string $piana, string $parole): bool
{
    if (is_string($fonte['cerca'] ?? null) && $fonte['cerca'] !== '' && str_contains($parole, bib_parole($fonte['cerca']))) {
        return true;
    }
    if (is_string($fonte['regex'] ?? null) && $fonte['regex'] !== '') {
        return (bool)@preg_match('~' . str_replace('~', '\~', $fonte['regex']) . '~u', $piana);
    }
    return false;
}

/** La data di gioco di un evento o di una conversazione (minuti), o null. */
function bib_gioco(mixed $gm): ?string
{
    return gioco_da_minuti(numero($gm));
}

/** Il luogo di un punto, o null. */
function bib_luogo(mixed $x, mixed $y, mixed $z): ?string
{
    static $luoghi = null;
    $luoghi ??= luoghi_con_posto();
    $x = numero($x);
    $y = numero($y);
    $z = numero($z);
    return is_int($x) && is_int($y) && is_int($z) ? luogo_vicino($x, $y, $z, $luoghi) : null;
}

/** Il livello di spoiler salvato negli appunti (come l'azione 'impostazioni' di api.php). */
function bib_spoiler(): int
{
    $v = leggi_appunti(fn(PDO $pdo): mixed => $pdo->query("SELECT valore FROM impostazioni WHERE chiave = 'spoiler'")->fetchColumn(), null);
    return in_array($v, ['0', '1', '2'], true) ? (int)$v : SPOILER_DI_SERIE;
}

/** Le ere di dati/cronologia.json, nell'ordine della storia (vuoto se manca il file). */
function bib_ere(): array
{
    $d = dati_json(__DIR__ . '/../dati/cronologia.json');
    return is_array($d['ere'] ?? null) ? $d['ere'] : [];
}

/** La Cronologia al livello di spoiler dato: $letture testo => ..., $sentite id della voce => {volte, prima, righe}. */
function bib_cronologia(array $letture, array $sentite, int $livello): array
{
    $r = ['spoiler' => $livello, 'ere' => [], 'nascoste' => ['ere' => 0, 'voci' => 0, 'note' => false]];
    foreach (bib_ere() as $e) {
        $testi = array_map('intval', $e['testi'] ?? []);
        $letti = array_values(array_filter($testi, fn($k) => isset($letture[(string)$k])));
        $voci = [];
        $dette = 0;
        foreach ($e['voci'] ?? [] as $v) {
            $s = $sentite[$v['id']] ?? null;
            $dette += $s ? 1 : 0;
            if ($s || $livello === 2) {
                $voci[] = ['id' => $v['id'], 'npc' => (int)$v['npc'], 'nome' => $v['nome'] ?? nome_png((int)$v['npc']), 'luogo' => $v['luogo'] ?? null,
                    'volte' => $s['volte'] ?? 0, 'prima' => $s['prima'] ?? null, 'righe' => $s['righe'] ?? [], 'nota' => $v['nota'] ?? null];
            }
        }
        if (!$letti && !$dette && $livello < 2) {
            $r['nascoste']['ere']++;
            continue;
        }
        $mancano = count($testi) - count($letti) + count($e['voci'] ?? []) - $dette;
        $mostrati = $livello === 2 ? $testi : $letti;
        $note = array_intersect_key($e['note_testi'] ?? [], array_flip($mostrati));
        $nota = $e['nota'] ?? null;
        if ($livello === 0) {
            $r['nascoste']['voci'] += $mancano;
            $r['nascoste']['note'] = $r['nascoste']['note'] || $nota || $note || array_filter(array_column($voci, 'nota'));
            $nota = null;
            $note = [];
            $voci = array_map(fn($v) => ['nota' => null] + $v, $voci);
        }
        $r['ere'][] = ['id' => $e['id'], 'titolo' => $e['titolo'], 'testi' => $mostrati, 'note_testi' => (object)$note,
            'nota' => $nota, 'voci' => $voci, 'mancano' => $livello === 0 ? null : $mancano];
    }
    return $r;
}

$vuota = ['partita' => 0, 'tabelle' => ['cubo' => false, 'telemetria' => false, 'conversazioni' => false, 'eventi' => false],
    'letture' => (object)[], 'sentite' => (object)[], 'meditati' => [], 'campi' => [], 'singolarita' => false,
    'strumenti' => [], 'note' => 0, 'pietre' => 0, 'strofe' => [], 'cronologia' => null];
$livello = bib_spoiler();
$vuota['cronologia'] = bib_cronologia([], [], $livello);
try {
    $cr = cronaca();
    [$partita, $ids] = ambito($cr, partita_chiesta($cr));
    $vuota['partita'] = $partita;
    if (!$cr || !$ids) {
        rispondi(200, $vuota);
    }
    $dati = bib_dati();
    $r = $vuota;
    $r['tabelle'] = ['cubo' => con_cubo($cr), 'telemetria' => con_telemetria($cr), 'conversazioni' => (bool)campi_conversazioni($cr),
        'eventi' => (bool)campi($cr, 'eventi', ['id'], ['partita', 'tipo', 'testo'])];

    // --- letture e usi dal cubo (vissuto) ------------------------------------------------------------------------
    $letture = [];
    $campi_runa = [];
    $strumenti = [];
    foreach (cubo($cr, $ids, 'vissuto', ['letture', 'usi']) as $metrica => $righe) {
        foreach ($righe as $x) {
            if ($metrica === 'letture') {
                if (ctype_digit($x['k2'])) {
                    $letture[$x['k2']]['n'] = ($letture[$x['k2']]['n'] ?? 0) + $x['n'];
                }
            } elseif ($x['k1'] === 'campo_runa' && ctype_digit($x['k2']) && (int)$x['k2'] <= 7) {
                $campi_runa[(int)$x['k2']] = true;
            } elseif ($x['k1'] === 'strumento' && ctype_digit($x['k2'])) {
                $strumenti[(int)$x['k2']] = ($strumenti[(int)$x['k2']] ?? 0) + $x['n'];
            } elseif ($x['k1'] === 'nota') {
                $r['note'] += $x['n'];
            } elseif ($x['k1'] === 'pietre') {
                $r['pietre'] += $x['n'];
            }
        }
    }
    // la prima lettura di ogni testo (e il conto, se il cubo non c'e'), dagli eventi grezzi
    $grezze = [];
    scorri_grezzi($cr, $ids, ['lettura'], 'vissuto', function (array $e) use (&$grezze): void {
        $t = $e['dati']['testo'] ?? null;
        if (!is_int($t) && !(is_string($t) && ctype_digit($t))) {
            return;
        }
        $k = (string)(int)$t;
        $g = &$grezze[$k];
        $g ??= ['n' => 0, 'prima' => null];
        $g['n']++;
        if ($g['prima'] === null || strcmp((string)$e['reale'], (string)$g['prima']['reale']) < 0) {
            $g['prima'] = ['reale' => $e['reale'], 'gioco' => bib_gioco($e['gm'] ?? null), 'luogo' => bib_luogo($e['x'] ?? null, $e['y'] ?? null, $e['z'] ?? null)];
        }
        unset($g);
    }, BIB_GREZZI);
    foreach ($grezze as $k => $g) {
        $letture[$k]['n'] = max($letture[$k]['n'] ?? 0, $g['n']);
        $letture[$k]['prima'] = $g['prima'];
    }
    $testi = is_array($dati['testi'] ?? null) ? $dati['testi'] : [];
    foreach ($letture as $k => &$l) {
        $l += ['n' => 0, 'prima' => null];
        if (!isset($testi[$k]) && $testi) {
            unset($letture[$k]);   // un testo che biblioteca.json non conosce
        }
    }
    unset($l);
    ksort($letture, SORT_NUMERIC);
    $r['letture'] = (object)$letture;
    $r['campi'] = array_keys($campi_runa);
    sort($r['campi']);
    foreach ($strumenti as $obj => $n) {
        $r['strumenti'][] = ['obj' => $obj, 'n' => $n];
    }
    usort($r['strumenti'], fn($a, $b) => $b['n'] <=> $a['n'] ?: $a['obj'] <=> $b['obj']);

    // --- memoria e passi ------------------------------------------------------------------------------------------
    $meditati = [];
    foreach (memorie($cr, $ids, ['meditati']) as $m) {
        foreach (lista_interi($m['meditati'] ?? null) as $a) {
            if ($a >= 192 && $a <= 199) {
                $meditati[$a] = true;
            }
        }
    }
    $r['meditati'] = array_keys($meditati);
    sort($r['meditati']);
    $passo = $dati['taccuino']['singolarita']['passo'] ?? null;
    if (is_array($passo) && count($passo) === 2 && campi($cr, 'passi', ['quest'], ['partita', 'quest', 'passo'])) {
        $esc = in_array('escluso', colonne($cr, 'passi'), true) ? ' AND escluso = 0' : '';
        $st = $cr->prepare('SELECT 1 FROM passi WHERE partita IN (' . segnaposti($ids) . ") AND quest = ? AND passo = ?$esc LIMIT 1");
        $st->execute([...$ids, (string)$passo[0], (string)$passo[1]]);
        $r['singolarita'] = (bool)$st->fetchColumn();
    }

    // --- le conversazioni: mantra, sillabe, parole, burle e canzoni ----------------------------------------------
    $voci = [];   // npc => [[id, tipo 'fonte'|'canzone', voce]]
    foreach (['mantra', 'sillabe', 'parole', 'burle'] as $gruppo) {
        foreach ($dati['taccuino'][$gruppo] ?? [] as $v) {
            foreach (is_array($v['fonti'] ?? null) ? $v['fonti'] : [] as $f) {
                if (isset($v['id'], $f['npc'])) {
                    $voci[(int)$f['npc']][] = [(string)$v['id'], 'fonte', $f];
                }
            }
        }
    }
    foreach ($dati['canzoni'] ?? [] as $c) {
        if (isset($c['id'], $c['npc'], $c['inizio'])) {
            $voci[(int)$c['npc']][] = [(string)$c['id'], 'canzone', $c];
        }
    }
    $delle_ere = [];   // le voci della Cronologia: si riconoscono come le canzoni, ma vanno in 'cronologia'
    foreach (bib_ere() as $e) {
        foreach ($e['voci'] ?? [] as $v) {
            $voci[(int)$v['npc']][] = [(string)$v['id'], 'canzone', $v];
            $delle_ere[$v['id']] = true;
        }
    }
    $sel = campi_conversazioni($cr);
    $sentite = [];
    if ($sel && $voci) {
        $chi = sql_interlocutore($cr);
        $npc = array_map('intval', array_keys($voci));
        $st = $cr->prepare("SELECT $sel FROM conversazioni WHERE partita IN (" . segnaposti($ids) . ") AND $chi IN ("
            . implode(',', $npc) . ') ORDER BY reale_inizio, id LIMIT ' . BIB_SCANSIONE);
        $st->execute($ids);
        while (($c = $st->fetch(PDO::FETCH_ASSOC)) !== false) {
            $int = interlocutore($c);
            $righe = righe_conversazione($c['righe'])['righe'];
            $piane = array_map(fn($x) => piano($x['testo']), $righe);
            $parole = array_map(fn($x) => bib_parole($x['testo']), $righe);
            $trovate = [];   // id => righe di questa conversazione
            foreach ($voci[$int] ?? [] as [$id, $tipo, $v]) {
                foreach ($righe as $i => $riga) {
                    if ($riga['chi'] === 'avatar') {
                        continue;
                    }
                    if ($tipo === 'fonte' && bib_riconosce($v, $piane[$i], $parole[$i])) {
                        $trovate[$id] ??= ['righe' => [$riga['testo']], 'nota' => is_string($v['nota'] ?? null) ? $v['nota'] : null];
                        break;
                    }
                    if ($tipo === 'canzone' && bib_riconosce(['cerca' => $v['inizio']], $piane[$i], $parole[$i])) {
                        // fino alla riga 'fine' (con 'ultima': l'ultima che la ripete, come il ritornello di
                        // Culham) o alla prossima domanda dell'Avatar
                        $canto = [];
                        $ultima = null;
                        for ($j = $i; $j < count($righe) && count($canto) < BIB_RIGHE_CANZONE; $j++) {
                            if ($righe[$j]['chi'] === 'avatar') {
                                break;
                            }
                            $canto[] = $righe[$j]['testo'];
                            if (isset($v['fine']) && bib_riconosce(['cerca' => $v['fine']], $piane[$j], $parole[$j])) {
                                $ultima = count($canto);
                                if (empty($v['ultima'])) {
                                    break;
                                }
                            }
                        }
                        if ($ultima !== null) {
                            $canto = array_slice($canto, 0, $ultima);
                        }
                        $trovate[$id] ??= ['righe' => $canto, 'nota' => null];
                        break;
                    }
                }
            }
            foreach ($trovate as $id => $t) {
                $s = &$sentite[$id];
                $s ??= ['volte' => 0, 'prima' => null, 'righe' => [], 'nota' => null];
                $s['volte']++;
                if ($s['prima'] === null) {
                    $s['prima'] = ['reale' => $c['reale_inizio'], 'gioco' => bib_gioco($c['gm_inizio'] ?? null),
                        'luogo' => bib_luogo($c['x'] ?? null, $c['y'] ?? null, $c['z'] ?? null), 'npc' => $int,
                        'nome' => nome_png($int), 'conversazione' => (int)$c['id']];
                    $s['righe'] = $t['righe'];
                    $s['nota'] = $t['nota'];
                }
                unset($s);
            }
        }
    }
    $r['sentite'] = (object)array_diff_key($sentite, $delle_ere);
    $r['cronologia'] = bib_cronologia($letture, array_intersect_key($sentite, $delle_ere), $livello);

    // --- le strofe del bardo ---------------------------------------------------------------------------------
    if ($r['tabelle']['eventi']) {
        $cg = campi($cr, 'eventi', ['reale', 'gioco', 'testo', 'x', 'y', 'z', 'rif'], ['partita', 'tipo', 'testo']);
        $st = $cr->prepare("SELECT $cg FROM eventi WHERE partita IN (" . segnaposti($ids) . ") AND tipo = 'canto' ORDER BY id DESC LIMIT " . BIB_STROFE);
        $st->execute($ids);
        foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $e) {
            if (!preg_match('/^Al bivacco (.+?) canta: «(.*)»$/us', (string)$e['testo'], $m)) {
                continue;
            }
            $r['strofe'][] = ['reale' => $e['reale'], 'gioco' => $e['gioco'], 'luogo' => bib_luogo($e['x'], $e['y'], $e['z']),
                'cantore' => $m[1], 'versi' => array_values(array_filter(array_map('trim', explode(' / ', $m[2])), fn($v) => $v !== ''))];
        }
    }
    rispondi(200, $r);
} catch (PDOException $e) {
    guasto_cronaca($e);
}
