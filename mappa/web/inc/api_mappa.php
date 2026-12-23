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
 *
 * Onda 4, «Guida» (analisi-2026-12-22/onda4/guida.md):
 *
 * GET api.php?azione=oggetti_presi[&partita=N]
 *   Gli oggetti della carta che la compagnia ha gia' raccolto, per toglierli dalla Mappa: gli eventi 'raccolta' e 'posa'
 *   del registro (TELEMETRIA.md §3) della storia vera, senza quelli annullati da un caricamento. Non contano gli oggetti
 *   temporanei (temp) e quelli presi da un cadavere: non sono mai stati sulla carta. Risposta: partita, tabella (false
 *   senza il registro), presi [[obj, x, y, z, quanti, dentro, fotogramma]]: il saldo (raccolti meno rimessi) per tipo e
 *   casella; dentro e' l'obj_n del contenitore, 0 se stava a terra; il fotogramma distingue le pozioni per colore. La Mappa li
 *   toglie dagli oggetti (togliPresi() di app.js) e ne copre il disegno (dati/coperture.json, genera_coperture.py).
 *
 * GET api.php?azione=strada_stato[&partita=N]
 *   Che cosa sa chi gioca dei passaggi, per «Come ci arrivo» (assets/strade_calcolo.js, sapere()): partita, chiavi [q]
 *   (le chiavi nello zaino della compagnia, da vivo.json), aperte [[x, y, z, q, segreta]] (dov'era chi ha aperto o
 *   scoperto una porta), leve [[q, z, volte]], argani [[x, y, z, calato]] (l'ultimo uso di ognuno). Solo cose gia' fatte:
 *   niente da coprire.
 *
 * GET api.php?azione=smarriti[&partita=N][&passo=MISSIONE/PASSO]
 *   «Quando vi perdete» (guida.php) e «Il passo del momento» della Mappa, col livello di spoiler salvato:
 *   senza passo: partita, spoiler, domande [{npc, nome, noto, compagno (viaggia con voi), parole}] (le persone con cui si
 *     e' parlato, dall'ultima, e le parole che il gioco ha messo in evidenza e che nessuno ha ancora chiesto: solo cose gia'
 *     viste, a ogni livello, senza i tratti abbandonati da un caricamento; chi non ha ancora detto il suo nome ha noto
 *     falso e al posto del nome l'aspetto, tranne che con «Tutto»), passi [{chiave,
 *     titolo, conto, indizio, strada}] (il prossimo passo di ogni missione aperta, dall'ultima toccata; vuoto con
 *     «Nessuno»; strada: il passo ha un posto dove andare);
 *   con passo, che dev'essere fra quelli (con «Tutto» uno qualunque): quel passo, con chiaro (il secondo indizio), fare
 *     (che cosa fare: solo con «Tutto») e dove {nome, x, y, z, png, ore} o null. Con «Nessuno» risponde coperto: true.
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

const MAPPA_CADAVERI = [339, 341];        // i corpi, umani e gargoyle (core/u6_objects.h): cio' che portano non era sulla carta
const MAPPA_CHIAVE = 64;
const MAPPA_DOMANDE = 4;                  // persone con parole mai chieste, in «Quando vi perdete»
const MAPPA_PAROLE = 4;                   // parole per persona
const MAPPA_PASSI = 6;                    // missioni aperte in «Quando vi perdete»

/** Chi e' stato ucciso in questa storia e non riportato in vita, dal cubo dei conteggi (come api_personaggi.php): [npc => true]. */
function mappa_morti(PDO $cr, array $ids): array
{
    if (!con_cubo($cr)) {
        return [];
    }
    $st = $cr->prepare('SELECT metrica, k1, k2, SUM(n) FROM conteggi WHERE partita IN (' . segnaposti($ids) . ") AND ambito = 'partita'"
        . " AND lettura = 'storia' AND metrica IN ('png_uccisi', 'resurrezioni') GROUP BY metrica, k1, k2");
    $st->execute($ids);
    $volte = [];
    foreach ($st->fetchAll(PDO::FETCH_NUM) as [$metrica, $k1, $k2, $n]) {
        $chi = (int)($metrica === 'png_uccisi' ? $k1 : $k2);
        $volte[$chi] = ($volte[$chi] ?? 0) + ($metrica === 'png_uccisi' ? 1 : -1) * (int)$n;
    }
    return array_fill_keys(array_keys(array_filter($volte, fn(int $v): bool => $v > 0)), true);
}

/** I nomi propri di persone e luoghi, [minuscolo => Maiuscolo]: la parola chiave «mariah» si scrive «Mariah», come nel
 *  taccuino e nel diario J (nomi_propri() di mappa/diario_extra.py). */
function mappa_nomi_propri(array $persone): array
{
    $v = [];
    foreach ($persone as $p) {
        foreach (preg_split('/\s+/u', (string)($p['nome'] ?? ''), -1, PREG_SPLIT_NO_EMPTY) as $w) {
            $v[mb_strtolower($w)] ??= $w;
        }
    }
    foreach (dati_json(__DIR__ . '/../dati/luoghi.json') as $l) {
        foreach (['nome', 'en'] as $k) {
            if (is_string($l[$k] ?? null) && !str_contains($l[$k], ' ')) {
                $v[mb_strtolower($l[$k])] ??= $l[$k];
            }
        }
    }
    return $v;
}

/** Una parola come la conta il cronista (forma_parola() di mappa/registro.py), null se non vale: numeri e lettere sole. */
function mappa_forma(string $w): ?string
{
    $w = preg_replace('/^[\s.,;:!?"\'«»()\[\]<>*@#]+|[\s.,;:!?"\'«»()\[\]<>*@#]+$/u', '', mb_strtolower($w)) ?? '';
    $w = preg_replace('/\s+/u', ' ', $w) ?? '';
    return mb_strlen($w) < 2 || mb_strlen($w) > 40 || ctype_digit($w) ? null : $w;
}

/** Le parole che il gioco ha messo in evidenza e che nessuno ha ancora chiesto, [npc => [parola]], dall'ultima persona con cui
 *  si e' parlato e dalla parola piu' nuova: come il taccuino (Taccuino di mappa/storia.py, parole_contate() e chiede() di
 *  mappa/registro.py) si contano dalle conversazioni della storia vera, senza i tratti abbandonati da un caricamento, che
 *  parole_png non distingue. Gli altari (192-200) non sono persone. */
function mappa_in_sospeso(PDO $cr, int $viva): array
{
    if (array_diff(['partita', 'npc', 'reale_inizio', 'abbandonata', 'chieste', 'evidenziate', 'chiavi'], colonne($cr, 'conversazioni'))) {
        return [];
    }
    $st = $cr->prepare('SELECT ' . sql_interlocutore($cr) . ' AS chi, reale_inizio, chieste, evidenziate, chiavi FROM conversazioni'
        . ' WHERE partita = ? AND abbandonata = 0 ORDER BY id DESC');
    $st->execute([$viva]);
    $lista = fn(mixed $v): array => array_filter(is_array($v = json_decode((string)$v, true)) ? $v : [], 'is_string');
    $viste = $chieste = $chiavi = [];
    foreach ($st->fetchAll(PDO::FETCH_NUM) as [$n, $reale, $ch, $ev, $kk]) {
        if ($n === null || (int)$n === 1 || ((int)$n >= 192 && (int)$n <= 200)) {
            continue;
        }
        $viste[(int)$n] ??= [];
        foreach ($lista($ev) as $w) {
            if (($w = mappa_forma($w)) !== null) {
                $viste[(int)$n][$w] = min($viste[(int)$n][$w] ?? (string)$reale, (string)$reale);
            }
        }
        foreach ($lista($ch) as $w) {
            if (($w = mappa_forma($w)) !== null) {
                $chieste[(int)$n][] = piano($w);
            }
        }
        foreach ($lista($kk) as $parole) {
            foreach (explode(',', $parole) as $k) {
                if (($k = piano(trim($k))) !== '' && $k !== '*') {
                    $chiavi[(int)$n][] = $k;
                }
            }
        }
    }
    foreach ($viste as $n => &$parole) {
        uksort($parole, fn($a, $b): int => strcmp($parole[$b], $parole[$a]) ?: strcmp((string)$a, (string)$b));
        $parole = array_values(array_filter(array_map('strval', array_keys($parole)), function (string $w) use ($n, $chieste, $chiavi): bool {
            $p = piano($w);
            $inizio = mb_substr($p, 0, 4);
            return !in_array($w, ['nome', 'lavoro', 'addio'], true)     // si dicono a tutti: non sono domande in sospeso
                && !array_filter($chieste[$n] ?? [], fn(string $c): bool => str_starts_with($c, $inizio))
                && !array_filter($chiavi[$n] ?? [], fn(string $k): bool => str_starts_with($p, $k));
        }));
    }
    unset($parole);
    return array_filter($viste);
}

/** Chi ha detto il suo nome in questa storia, [npc => true]: come la pagina Personaggi e il leggio (Dupre, Shamino, Iolo, la
 *  guardia, la memoria della cronaca, il bit 0 dei flag). */
function mappa_conosciuti(PDO $cr, int $viva, mixed $vivo): array
{
    $c = [1 => true, 2 => true, 3 => true, 4 => true, 202 => true];
    $m = memorie($cr, [$viva], ['conosciuti', 'compagni'])[$viva] ?? [];
    foreach (['conosciuti', 'compagni'] as $k) {
        $c += array_fill_keys(lista_interi($m[$k] ?? null), true);
    }
    if (is_string($vivo['flag'] ?? null) && preg_match('/^(?:[0-9a-fA-F]{2}){1,256}$/D', $vivo['flag'])) {
        foreach (array_values(unpack('C*', (string)hex2bin($vivo['flag']))) as $n => $b) {
            if ($b & 1) {
                $c[$n] = true;
            }
        }
    }
    return $c;
}

if ($azione === 'oggetti_presi') {
    $risposta = ['partita' => 0, 'tabella' => false, 'presi' => []];
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $risposta['partita'] = $viva;
        if ($cr && $ids && $viva !== 0 && (con_telemetria($cr) || colonne($cr, 'archivi_telemetria'))) {
            $risposta['tabella'] = true;
            $saldo = [];
            scorri_grezzi($cr, $ids, ['raccolta', 'posa'], 'storia', function (array $e) use (&$saldo): void {
                $d = $e['dati'];
                $dentro = (int)(numero($d['dentro'] ?? null) ?? 0);
                $casella = array_map(fn(string $k) => numero($d[$k] ?? null), ['obj', 'px', 'py', 'pz']);
                if (!empty($d['temp']) || in_array($dentro, MAPPA_CADAVERI, true) || in_array(null, $casella, true)) {
                    return;
                }
                $k = implode(',', $casella) . ',' . $dentro;
                $fr = (int)(numero($d['fr'] ?? null) ?? 0);
                $saldo[$k][$fr] = ($saldo[$k][$fr] ?? 0) + ($e['tipo'] === 'raccolta' ? 1 : -1) * max(1, (int)(numero($d['qta'] ?? null) ?? 1));
            });
            foreach ($saldo as $k => $per) {
                [$obj, $x, $y, $z, $dentro] = array_map('intval', explode(',', $k));
                // una torcia presa spenta e rimessa accesa ha un altro fotogramma: cio' che si e' rimesso in piu' copre gli altri
                $rimessi = -array_sum(array_filter($per, fn(int $n): bool => $n < 0));
                foreach ($per as $fr => $n) {
                    if ($n > 0) {
                        $via = min($n, $rimessi);
                        $rimessi -= $via;
                        if ($n > $via) {
                            $risposta['presi'][] = [$obj, $x, $y, $z, $n - $via, $dentro, $fr];
                        }
                    }
                }
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);
}

if ($azione === 'strada_stato') {
    $risposta = ['partita' => 0, 'chiavi' => [], 'aperte' => [], 'leve' => [], 'argani' => []];
    $vivo = json_decode((string)@file_get_contents(STATO_VIVO), true);
    foreach (is_array($vivo['inventario'] ?? null) ? $vivo['inventario'] : [] as $o) {
        if (is_array($o) && (int)($o[0] ?? -1) === MAPPA_CHIAVE && (int)($o[1] ?? 0) > 0) {
            $risposta['chiavi'][(int)$o[1]] = (int)$o[1];
        }
    }
    $risposta['chiavi'] = array_values($risposta['chiavi']);
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $risposta['partita'] = $viva;
        if ($cr && $ids && $viva !== 0) {
            $aperte = $leve = $argani = [];
            scorri_grezzi($cr, $ids, ['porta', 'chiave', 'leva'], 'storia', function (array $e) use (&$aperte, &$leve, &$argani): void {
                $d = $e['dati'];
                $p = [numero($e['x'] ?? null), numero($e['y'] ?? null), numero($e['z'] ?? null)];
                $q = (int)(numero($d['q'] ?? null) ?? 0);
                $come = (string)($d['azione'] ?? '');
                if (in_array(null, $p, true)) {
                    return;
                }
                if ($e['tipo'] === 'leva') {
                    if ($come === 'argano') {
                        $argani[implode(',', $p)] = [...$p, empty($d['aperto']) ? 0 : 1];
                    } elseif (!empty($d['esito'])) {
                        $leve["$q,$p[2]"] = [$q, $p[2], ($leve["$q,$p[2]"][2] ?? 0) + 1];
                    }
                } elseif (in_array($come, ['aperta', 'sbloccata', 'scoperta'], true)) {
                    // una chiave puo' aver aperto un forziere: conta solo se ha aperto una porta (297-300)
                    if ($e['tipo'] === 'chiave' && !in_array((int)($d['su'] ?? 0), [297, 298, 299, 300], true)) {
                        return;
                    }
                    $s = empty($d['segreta']) ? 0 : 1;
                    $aperte[implode(',', $p) . ",$q,$s"] = [...$p, $q, $s];
                }
            });
            $risposta['aperte'] = array_values($aperte);
            $risposta['leve'] = array_values($leve);
            $risposta['argani'] = array_values($argani);
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    rispondi(200, $risposta);
}

if ($azione === 'smarriti') {
    $salvato = leggi_appunti(fn(PDO $pdo): mixed => $pdo->query("SELECT valore FROM impostazioni WHERE chiave = 'spoiler'")->fetchColumn(), null);
    $livello = in_array($salvato, ['0', '1', '2'], true) ? (int)$salvato : SPOILER_DI_SERIE;
    $chiesto = is_string($_GET['passo'] ?? null) ? $_GET['passo'] : '';
    if ($chiesto !== '' && !preg_match('#^[a-z0-9_]{1,64}/[a-z0-9_]{1,64}$#D', $chiesto)) {
        rispondi(400, ['errore' => 'passo non valido']);
    }
    $risposta = ['partita' => 0, 'spoiler' => $livello, 'domande' => [], 'passi' => []];
    $persone = array_column(dati_json(__DIR__ . '/../dati/personaggi.json'), null, 'id');
    $propri = $chiesto === '' ? mappa_nomi_propri($persone) : [];
    $stato = [];                                    // missione/passo => 'fatto' o 'escluso'
    $toccata = [];                                  // missione => l'istante del suo ultimo passo
    try {
        $cr = cronaca();
        [$viva, $ids] = ambito($cr, partita_chiesta($cr));
        $risposta['partita'] = $viva;
        if ($cr && $ids && $viva !== 0) {
            $escluso = in_array('escluso', colonne($cr, 'passi'), true) ? 'escluso' : '0';
            $st = $cr->prepare("SELECT quest, passo, reale, $escluso FROM passi WHERE partita = ?");
            $st->execute([$viva]);
            foreach ($st->fetchAll(PDO::FETCH_NUM) as [$q, $p, $reale, $e]) {
                $stato["$q/$p"] = (int)$e ? 'escluso' : 'fatto';
                if (!(int)$e) {
                    $toccata[$q] = max($toccata[$q] ?? '', (string)$reale);
                }
            }
            if ($chiesto === '') {
                $morti = mappa_morti($cr, $ids);
                $vivo = json_decode((string)@file_get_contents(STATO_VIVO), true);
                $insieme = array_column(is_array($vivo['compagnia'] ?? null) ? $vivo['compagnia'] : [], null, 'n');
                $noti = mappa_conosciuti($cr, $viva, $vivo);
                $aspetti = array_column(dati_json(__DIR__ . '/../dati/album.json'), 'aspetto', 'id');
                foreach (mappa_in_sospeso($cr, $viva) as $n => $parole) {
                    if (empty($persone[$n]['nome']) || isset($morti[$n])) {
                        continue;
                    }
                    $noto = $livello === 2 || isset($noti[$n]) || isset($insieme[$n]);
                    $risposta['domande'][] = ['npc' => $n, 'noto' => $noto, 'compagno' => isset($insieme[$n]),
                        'nome' => $noto ? (string)$persone[$n]['nome'] : (rtrim((string)($aspetti[$n] ?? ''), '. ') ?: 'qualcuno'),
                        'parole' => array_map(fn(string $w): string => $propri[$w] ?? $w, array_slice($parole, 0, MAPPA_PAROLE))];
                }
                $risposta['domande'] = array_slice($risposta['domande'], 0, MAPPA_DOMANDE);
            }
        }
    } catch (PDOException $e) {
        guasto_cronaca($e);
    }
    if ($livello === 0) {
        rispondi(200, $chiesto === '' ? $risposta : ['chiave' => $chiesto, 'spoiler' => 0, 'coperto' => true]);
    }
    // il prossimo passo di ogni missione aperta, con la regola del Diario (la prima missione principale e' aperta da subito)
    $catalogo = array_values(array_filter(dati_json(__DIR__ . '/../dati/catalogo.json')['quest'] ?? [], fn($q) => is_array($q) && !empty($q['passi'])));
    usort($catalogo, fn($a, $b) => (($a['tipo'] ?? '') === 'principale' ? 0 : 1) <=> (($b['tipo'] ?? '') === 'principale' ? 0 : 1)
        ?: ($a['ordine'] ?? 999) <=> ($b['ordine'] ?? 999));
    $indizi = dati_json(__DIR__ . '/../dati/indizi.json');
    $luoghi = array_column(dati_json(__DIR__ . '/../dati/luoghi.json'), null, 'en');
    $prima = true;
    $aperti = [];
    foreach ($catalogo as $q) {
        $prossimo = null;
        $fatti = $esclusi = 0;
        foreach ($q['passi'] as $p) {
            $s = $stato[$q['id'] . '/' . $p['id']] ?? null;
            $fatti += $s === 'fatto' ? 1 : 0;
            $esclusi += $s === 'escluso' ? 1 : 0;
            $prossimo ??= $s === null ? $p : null;
            if ($livello === 2 && $chiesto === $q['id'] . '/' . $p['id']) {
                $prossimo = $p;                     // con «Tutto» si puo' chiedere un passo qualunque
                break;
            }
        }
        $principale = ($q['tipo'] ?? '') === 'principale';
        $aperta = $fatti > 0 || ($prima && $principale) || ($livello === 2 && str_starts_with($chiesto, $q['id'] . '/'));
        $prima = $prima && !$principale;
        if (!$prossimo || !$aperta) {
            continue;
        }
        $chiave = $q['id'] . '/' . $prossimo['id'];
        $i = is_array($indizi[$chiave] ?? null) ? $indizi[$chiave] : [];
        $testi = array_map(fn($x) => is_string($x) ? trim($x) : '', is_array($i['indizi'] ?? null) ? $i['indizi'] : []);
        $d = is_array($i['dove'] ?? null) ? $i['dove'] : [];
        $l = is_string($d['luogo'] ?? null) ? $luoghi[$d['luogo']] ?? null : null;
        $png = is_int($d['png'] ?? null) && isset($persone[$d['png']]) ? $d['png'] : null;
        $x = is_int($d['x'] ?? null) ? $d['x'] : ($l['x'] ?? null);
        $y = is_int($d['y'] ?? null) ? $d['y'] : ($l['y'] ?? null);
        $z = is_int($d['z'] ?? null) ? $d['z'] : ($l['z'] ?? 0);
        if (($x === null || $y === null) && $png !== null) {
            // il posto e' solo una persona (Sherry gira per il castello): la sua casella d'inizio; la Mappa la segue con l'agenda
            [$x, $y, $z] = [$persone[$png]['x'] ?? null, $persone[$png]['y'] ?? null, $persone[$png]['z'] ?? 0];
        }
        $aperti[] = ['chiave' => $chiave, 'titolo' => (string)$q['titolo'], 'conto' => $fatti ? $fatti . ' su ' . (count($q['passi']) - $esclusi) : 'da cominciare',
            'indizio' => $testi[0] ?? '', 'strada' => $x !== null && $y !== null, '_t' => $toccata[$q['id']] ?? '',
            '_chiaro' => $testi[1] ?? '', '_fare' => is_string($prossimo['da_fare'] ?? null) ? $prossimo['da_fare'] : ($testi[2] ?? ''),
            '_dove' => $x === null || $y === null ? null : ['nome' => $png !== null ? (string)($persone[$png]['nome'] ?? '') : ($l['nome'] ?? null),
                'x' => $x, 'y' => $y, 'z' => $z, 'png' => $png, 'ore' => is_string($d['ore'] ?? null) ? $d['ore'] : null]];
    }
    // dall'ultima missione a cui si e' lavorato; quelle da cominciare restano nell'ordine del Diario, in fondo
    $ordine = array_flip(array_column($aperti, 'chiave'));
    usort($aperti, fn($a, $b) => strcmp($b['_t'], $a['_t']) ?: $ordine[$a['chiave']] <=> $ordine[$b['chiave']]);
    if ($chiesto !== '') {
        foreach ($aperti as $a) {
            if ($a['chiave'] === $chiesto) {
                rispondi(200, ['chiave' => $chiesto, 'spoiler' => $livello, 'titolo' => $a['titolo'], 'indizio' => $a['indizio'], 'chiaro' => $a['_chiaro'],
                    'fare' => $livello === 2 ? $a['_fare'] : null, 'dove' => $a['_dove']]);
            }
        }
        rispondi(404, ['errore' => 'questo passo non è fra quelli aperti']);
    }
    $risposta['passi'] = array_map(fn($a) => array_filter($a, fn($k) => $k[0] !== '_', ARRAY_FILTER_USE_KEY), array_slice($aperti, 0, MAPPA_PASSI));
    rispondi(200, $risposta);
}
