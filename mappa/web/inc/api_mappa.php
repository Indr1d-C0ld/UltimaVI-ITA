<?php
/**
 * Le azioni dell'onda 2 «Mappa viva» (audit del 15/12/2026, cronista.md proposta 6), che api.php inoltra qui con
 * require (questo file sta in inc/, negato all'accesso diretto). Sola lettura della cronaca, con le funzioni di api.php
 * (rispondi, cronaca, ambito, partita_chiesta, lettura_chiesta, scorri_grezzi, memorie, lista_interi, numero,
 * gioco_da_minuti, segnaposti, guasto_cronaca).
 *
 * GET api.php?azione=oro_eventi[&partita=N][&lettura=storia|vissuto]
 *   L'oro passato di mano nei dialoghi, per i segni sulla curva «L'oro nel tempo» degli Annali: gli eventi 'scambio'
 *   del registro con le monete (obj 88), letti con le regole di METRICHE.md §3.3 (da che parte va uno scambio: un
 *   'tolto' da chi non e' il PNG esce dalla compagnia, un 'nuovo' a chi non e' il PNG entra, un 'passato' entra se
 *   viene dal PNG ed esce se va a lui; le monete che il PNG si mette in tasca non contano). Gli scambi con chi e' stato
 *   nella compagnia (memoria 'compagni', e l'Avatar) non contano: e' l'oro che resta in casa (Iolo che raccoglie e
 *   divide). Gli scambi con lo stesso PNG nella stessa sessione del motore a meno di RAGGRUPPA secondi l'uno
 *   dall'altro fanno un segno solo, col saldo, e con le cose che nello stesso tempo sono entrate nella compagnia da
 *   quel PNG (gli acquisti) e ne sono uscite verso di lui (le vendite).
 *   Risposta: partita, lettura, tabella (false senza il registro), eventi [{reale, gioco, x, y, z, d (il saldo, col
 *   segno), png, entrati [obj], usciti [obj], abbandonato, diario (la riga del diario di quel momento, come per il
 *   karma)}] dal piu' vecchio, gli ultimi MAPPA_MAX_ORO; altri (vero se ce n'erano di piu'). Senza partita (la
 *   carriera) eventi vuoti: una curva dell'oro c'e' solo per una partita.
 */
declare(strict_types=1);

if (!function_exists('rispondi')) {
    // non e' passato da api.php (il .htaccess di inc/ nega gia' l'accesso diretto)
    http_response_code(404);
    exit;
}

const MAPPA_ORO = 88;
const MAPPA_RAGGRUPPA = 60;     // secondi reali fra due scambi con lo stesso PNG che fanno lo stesso segno
const MAPPA_MAX_ORO = 600;      // segni sulla curva dell'oro

/** Il verso di uno scambio per la compagnia: +1 entra, -1 esce, 0 non conta (le cose del PNG). */
function mappa_verso(array $d): int
{
    $png = numero($d['png'] ?? null);
    $a = numero($d['a'] ?? null);
    $op = (string)($d['op'] ?? '');
    if ($png === null || $a === null) {
        return 0;
    }
    if ($op === 'passato') {
        $da = numero($d['da'] ?? null);
        return $da === $png ? 1 : ($a === $png ? -1 : 0);
    }
    if ($a === $png) {
        return 0;
    }
    return $op === 'nuovo' ? 1 : ($op === 'tolto' ? -1 : 0);
}

if ($azione === 'oro_eventi') {
    $lettura = lettura_chiesta();
    $risposta = ['partita' => 0, 'lettura' => $lettura, 'tabella' => false, 'eventi' => [], 'altri' => false];
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $risposta['partita'] = $viva;
        if ($cr && $ids && $viva !== 0 && (con_telemetria($cr) || colonne($cr, 'archivi_telemetria'))) {
            $risposta['tabella'] = true;
            // chi e' stato nella compagnia (e l'Avatar): con loro l'oro resta in casa
            $casa = [1 => true];
            foreach (memorie($cr, $ids, ['compagni']) as $m) {
                foreach (lista_interi($m['compagni'] ?? null) as $n) {
                    $casa[$n] = true;
                }
            }
            $scambi = [];
            scorri_grezzi($cr, $ids, ['scambio'], $lettura, function (array $e) use (&$scambi, $casa): void {
                $d = $e['dati'];
                $png = numero($d['png'] ?? null);
                $verso = mappa_verso($d);
                if ($png === null || $verso === 0 || isset($casa[(int)$png])) {
                    return;
                }
                $scambi[] = ['e' => $e, 'png' => (int)$png, 'verso' => $verso, 'obj' => numero($d['obj'] ?? null),
                    'qta' => max(0, (int)(numero($d['qta'] ?? null) ?? 0))];
            }, 200000);
            usort($scambi, fn(array $a, array $b): int => strcmp((string)$a['e']['reale'], (string)$b['e']['reale'])
                ?: (($a['e']['n'] ?? 0) <=> ($b['e']['n'] ?? 0)));
            // i gruppi: stesso PNG, stessa sessione del motore, a meno di MAPPA_RAGGRUPPA secondi dall'ultimo scambio
            $gruppi = [];
            $aperto = null;
            foreach ($scambi as $x) {
                $t = strtotime((string)$x['e']['reale']) ?: 0;
                $s = (string)($x['e']['s'] ?? '');
                if ($aperto === null || $gruppi[$aperto]['png'] !== $x['png'] || $gruppi[$aperto]['s'] !== $s
                    || $t - $gruppi[$aperto]['t'] > MAPPA_RAGGRUPPA) {
                    $gruppi[] = ['png' => $x['png'], 's' => $s, 't' => $t, 'e' => $x['e'], 'ultimo' => $x['e'], 'd' => 0,
                        'entrati' => [], 'usciti' => [], 'abbandonato' => 1];
                    $aperto = count($gruppi) - 1;
                }
                $g = &$gruppi[$aperto];
                $g['t'] = $t;
                $g['ultimo'] = $x['e'];
                if (!(int)($x['e']['abbandonato'] ?? 0)) {
                    $g['abbandonato'] = 0;
                }
                if ($x['obj'] === MAPPA_ORO) {
                    $g['d'] += $x['verso'] * $x['qta'];
                } elseif ($x['obj'] !== null) {
                    $g[$x['verso'] > 0 ? 'entrati' : 'usciti'][] = (int)$x['obj'];
                }
                unset($g);
            }
            // solo i gruppi in cui l'oro si e' mosso
            $gruppi = array_values(array_filter($gruppi, fn(array $g): bool => $g['d'] !== 0));
            $risposta['altri'] = count($gruppi) > MAPPA_MAX_ORO;
            $gruppi = array_slice($gruppi, -MAPPA_MAX_ORO);
            // la riga del diario di ogni segno: la prima della partita dall'istante dell'ultimo scambio del gruppo (come
            // per i segni del karma: le righe in ordine, una ricerca per bisezione)
            $reali = $righe = [];
            if ($gruppi) {
                $st = $cr->prepare('SELECT reale, id FROM eventi WHERE partita = ? AND reale IS NOT NULL ORDER BY reale, id');
                $st->execute([$viva]);
                while (($r = $st->fetch(PDO::FETCH_NUM)) !== false) {
                    $reali[] = (string)$r[0];
                    $righe[] = (int)$r[1];
                }
            }
            $quante = count($reali);
            foreach ($gruppi as $g) {
                $istante = (string)$g['ultimo']['reale'];
                $basso = 0;
                $alto = $quante;
                while ($basso < $alto) {
                    $mezzo = intdiv($basso + $alto, 2);
                    if (strcmp($reali[$mezzo], $istante) < 0) {
                        $basso = $mezzo + 1;
                    } else {
                        $alto = $mezzo;
                    }
                }
                $id = $basso < $quante ? $righe[$basso] : ($quante ? $righe[$quante - 1] : null);
                $e = $g['e'];
                $risposta['eventi'][] = ['reale' => $g['ultimo']['reale'], 'gioco' => gioco_da_minuti(numero($g['ultimo']['gm'] ?? null)),
                    'x' => numero($e['x'] ?? null), 'y' => numero($e['y'] ?? null), 'z' => numero($e['z'] ?? null),
                    'd' => $g['d'], 'png' => $g['png'], 'entrati' => array_values(array_unique($g['entrati'])),
                    'usciti' => array_values(array_unique($g['usciti'])), 'abbandonato' => $g['abbandonato'], 'diario' => $id];
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);
}
