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
 *             esito 'mai'), ciascuna con la prima variante vera: {id, titolo, luogo, ritratto, scena, esito, testo, voce,
 *             chi}. La scheda con le 'battute' (la compagnia al Codex, onda 4) porta anche compagnia: {presenti [{n,
 *             nome, voce}], mancavano [nomi], caduti [nomi]}: chi era con l'Avatar nello stato del finale, con una sua
 *             battuta, e chi ha viaggiato con lui e non c'era, o e' caduto e non si e' rialzato
 *
 * Le condizioni di epiloghi.json (epi_vero()): flag {npc, bit} (i flag dei dialoghi allo stato del finale o, senza, dell'
 * ultimo), passo e escluso
 * {id: "quest/passo"}, traguardo {id}, compagno {npc} (stato nella compagnia almeno una volta), compagnia {npc} (nella
 * compagnia all'ultimo stato), caduto {npc} (caduto in battaglia almeno una volta), morto {npc} (caduto e mai rialzato),
 * conosciuto {npc}, posseduto {obj}, reazione {id}, karma_min/karma_max {valore}, gargoyle_min {valore}, caduti_min
 * {valore}, morti_min {valore}, gargoyle_con_nome (la compagnia ha ucciso un gargoyle con un nome), ancora_morti (un compagno
 * caduto non e' stato rialzato), tutte/una {di: [...]}, non {di: {...}}. Un tipo sconosciuto e' falso. Onda 4 (22/12/2026):
 * compagnia_nota (si sa chi era nella compagnia: senza, le tre che seguono sono false), da_soli (nella compagnia c'era solo
 * l'Avatar), mancanti (qualcuno che ha viaggiato con l'Avatar non c'era), mancanti_caduti (e almeno uno di loro e' caduto e
 * non si e' rialzato), ucciso {npc} (la compagnia ha ucciso quel personaggio: il cubo, png_uccisi), gargoyle_nessuno (nessun
 * gargoyle ucciso dalla compagnia, e si puo' dire: il registro ha seguito tutta la partita, registro_di() 'completo', non e'
 * mai stato spento, e al diario non manca del tempo di gioco; o il traguardo la_mano_tesa, che il cronista da' solo se ne e'
 * sicuro. Senza questa certezza e' falsa), caduti_incerti (di un compagno caduto non si sa se al finale fosse di nuovo in
 * piedi: un finale visto da un cronista di prima, che non ne ha tenuto la fotografia).
 * Chi un testo da' per vivo (revisione dell'onda 4): la variante lo dice in 'vivi' ([npc], anche vuoto), e se fino al finale
 * uno di loro e' stato ucciso al suo posto vale 'ucciso' (della variante o della scheda), con esito amaro, senza voce, e con
 * {perdita}: chi e' morto e per mano di chi (epi_perdita()). Il testo 'mai' vale solo se sono vivi tutti quelli nominati dalle
 * varianti e dal 'vivi' della scheda.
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
// il numero dell'Avatar nella compagnia
const EPI_AVATAR = 1;
// come il cronista: la riga di diario di chi entra nella compagnia (rif: il suo numero)
const EPI_ENTRA = ' si unisce alla compagnia.';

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
        case 'caduti_incerti':
            return $f['caduti_incerti'] !== [];
        case 'morti_min':
            return $n('valore') !== null && $f['morti'] >= $n('valore');
        case 'compagnia_nota':
            return $f['membri'] !== [];
        case 'da_soli':
            // un elenco vuoto e' una compagnia che non si conosce, non un cammino solitario
            return $f['membri'] !== [] && array_diff($f['membri'], [EPI_AVATAR]) === [];
        case 'mancanti':
            return $f['membri'] !== [] && $f['mancanti'] !== [];
        case 'mancanti_caduti':
            return $f['membri'] !== [] && array_intersect($f['mancanti'], $f['morti_ora']) !== [];
        case 'ucciso':
            return isset($f['uccisi'][(int)$n('npc')]);
        case 'gargoyle_nessuno':
            return $f['gargoyle_nessuno'];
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

/**
 * Si puo' dire che nessun gargoyle e' stato ucciso, e non solo che il diario non ne ha visti? Il registro ha seguito tutta la
 * partita ($reg: la memoria 'registro'), il tempo di gioco e' tutto noto ($nonVisto: la memoria 'tempo_non_visto', che un
 * cronista di prima non scrive: allora non si sa), e la compagnia non ne ha uccisi. Le stesse cautele che il cronista ha per il
 * traguardo la_mano_tesa (incerta()).
 */
function epi_gargoyle_nessuno(PDO $cr, array $ids, int $garg, array $nomi, mixed $reg, mixed $nonVisto): bool
{
    return $garg === 0 && $nomi === [] && $nonVisto === [] && is_array($reg) && empty($reg['spento'])
        && registro_di($cr, $ids)['stato'] === 'completo';
}

/**
 * Chi ha viaggiato con l'Avatar e nello stato del finale non era nella compagnia: i numeri. Chi si e' unito solo dopo il
 * finale (si puo' tornare a giocare un salvataggio di prima) non mancava: la sua prima riga di diario e' un ingresso, dopo.
 */
function epi_mancanti(PDO $cr, array $ids, array $compagni, array $membri, ?string $finale): array
{
    $m = array_values(array_diff($compagni, $membri, [EPI_AVATAR]));
    if (!$m || $finale === null) {
        return $m;
    }
    $st = $cr->prepare('SELECT rif, testo, reale FROM eventi WHERE partita IN (' . segnaposti($ids) . ") AND tipo = 'compagnia'"
        . ' AND rif IS NOT NULL ORDER BY reale, id');
    $st->execute($ids);
    $primo = [];
    foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
        $primo[(string)$r['rif']] ??= str_ends_with((string)$r['testo'], EPI_ENTRA) && (string)$r['reale'] > $finale;
    }
    return array_values(array_filter($m, fn(int $n): bool => empty($primo[(string)$n])));
}

/** La compagnia al Codex: chi c'era, ognuno con la sua battuta ($battute, di epiloghi.json), e chi mancava. */
function epi_compagnia(array $battute, array $f, array $nomi): array
{
    $voci = [];
    foreach ($battute as $b) {
        if (is_array($b) && is_int($b['npc'] ?? null) && is_string($b['voce'] ?? null)) {
            $voci[$b['npc']] = $b['voce'];
        }
    }
    $nome = fn(int $n): string => $nomi[$n] ?? ('n. ' . $n);
    return [
        'presenti' => array_map(fn(int $n): array => ['n' => $n, 'nome' => $nome($n), 'voce' => $voci[$n] ?? null],
            array_values(array_diff($f['membri'], [EPI_AVATAR]))),
        'mancavano' => array_map($nome, array_values(array_diff($f['mancanti'], $f['morti_ora']))),
        'caduti' => array_map($nome, array_values(array_intersect($f['mancanti'], $f['morti_ora']))),
    ];
}

/** Un elenco di nomi in italiano: «a», «a e b», «a, b e c». */
function epi_elenco(array $nomi): string
{
    $nomi = array_values($nomi);
    $u = array_pop($nomi);
    return $nomi ? implode(', ', $nomi) . ' e ' . $u : (string)$u;
}

/**
 * Chi e' morto fra quelli che un testo dava per vivi ($vivi), in una frase o due: «La vostra compagnia ha ucciso A e B.»,
 * «C non ha visto la fine del viaggio.» per chi e' stato ucciso da altri. '' se nessuno.
 */
function epi_perdita(array $vivi, array $f, array $nomi): string
{
    $chi = fn(array $di): array => array_values(array_map(fn(int $n): string => $nomi[$n] ?? ('n. ' . $n),
        array_filter($vivi, fn(mixed $n): bool => is_int($n) && isset($di[$n]))));
    $nostri = $chi($f['uccisi']);
    $altri = $chi(array_diff_key($f['uccisi_da_altri'], $f['uccisi']));
    $r = [];
    if ($nostri) {
        $r[] = 'La vostra compagnia ha ucciso ' . epi_elenco($nostri) . '.';
    }
    if ($altri) {
        $e = epi_elenco($altri);
        $r[] = mb_strtoupper(mb_substr($e, 0, 1)) . mb_substr($e, 1) . (count($altri) === 1 ? ' non ha visto' : ' non hanno visto') . ' la fine del viaggio.';
    }
    return implode(' ', $r);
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
        'uccisioni_stimate', 'finale_stato', 'registro', 'tempo_non_visto'])[$viva] ?? [];
    // lo stato da cui leggere i flag, i membri e il karma: a finale visto quello di allora (onda 3: 'finale_stato', che
    // il cronista scrive con la riga del finale; contenuti.md 11), non l'ultimo, perche' dopo il finale si puo' tornare a
    // giocare un salvataggio di prima. Le partite finite prima dell'onda 3 non l'hanno: per i flag resta 'prec', ma chi ci
    // fosse al finale non si sa, e la compagnia resta senza nomi (revisione dell'onda 4)
    $prec = is_array($m['prec'] ?? null) ? $m['prec'] : null;
    $al_finale = $fin && is_array($m['finale_stato'] ?? null) ? $m['finale_stato'] : null;
    if ($al_finale) {
        $prec = ['flag' => $al_finale['flag'] ?? null, '_membri' => $al_finale['membri'] ?? null, 'karma' => $al_finale['karma'] ?? null];
    }
    $membri = is_array($prec['_membri'] ?? null) && (!$fin || $al_finale) ? lista_interi($prec['_membri']) : [];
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
    $pngUccisi = $pngAltri = [];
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
                    if (preg_match('/^[0-9]+$/', (string)$r['k1'])) {
                        if ($compagnia) {
                            $pngUccisi[(int)$r['k1']] = true;
                        } else {
                            $pngAltri[(int)$r['k1']] = true;
                        }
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

    // i compagni caduti: le righe del diario «X cade in battaglia.» (rif il numero) e chi lo e' ancora alla fine, cioe' nella
    // fotografia del finale (che i caduti li ha dalla 0.11.0) o, senza finale, adesso
    [$nomi, $sonoGargoyle] = epi_personaggi();
    $caduti = $aTerra = [];
    $st = $cr->prepare("SELECT tipo, rif, testo FROM eventi WHERE partita IN ($in) AND tipo IN ('morte', 'compagnia') AND rif IS NOT NULL"
        . senza_annullate($cr) . ($fin ? ' AND reale <= ?' : '') . ' ORDER BY reale, id');
    $st->execute($fin ? [...$ids, $fin['reale']] : $ids);
    foreach ($st->fetchAll(PDO::FETCH_ASSOC) as $r) {
        if (!preg_match('/^[0-9]+$/', (string)$r['rif'])) {
            continue;
        }
        $n = (int)$r['rif'];
        if ($r['tipo'] === 'compagnia') {
            unset($aTerra[$n]);     // torna in vita, o si unisce, o se ne va: non e' piu' a terra
        } elseif (str_ends_with((string)$r['testo'], EPI_CADUTO)) {
            $caduti[$n] = ($caduti[$n] ?? 0) + 1;
            $aTerra[$n] = true;
        }
    }
    $incerti = [];
    if (!$fin || is_array($al_finale['caduti'] ?? null)) {
        $morti = lista_interi($fin ? $al_finale['caduti'] : ($m['caduti'] ?? null));
        foreach ($morti as $n) {
            $caduti[$n] ??= 1;      // a terra senza la sua riga: era gia' caduto quando il diario e' cominciato
        }
    } else {
        // un finale di prima della 0.11.0: a terra resta chi la sua ultima riga lascia a terra e nella compagnia del finale non
        // c'e'. Senza nemmeno la compagnia si dice solo di chi a terra lo e' anche adesso; degli altri non si sa
        $aTerra = array_diff(array_keys($aTerra), $membri);
        $morti = $membri ? array_values($aTerra) : array_values(array_intersect($aTerra, lista_interi($m['caduti'] ?? null)));
        $incerti = array_values(array_diff($aTerra, $morti));
    }
    $compagni = lista_interi($al_finale['compagni'] ?? $m['compagni'] ?? null);
    $gargNomi = array_values(array_map(fn(int $n): string => $nomi[$n] ?? ('n. ' . $n),
        array_filter(array_keys($pngUccisi), fn(int $n): bool => isset($sonoGargoyle[$n]))));
    $fatti = [
        'avatar' => $risposta['avatar'],
        'flag' => epi_flag($prec),
        'passi' => $passi,
        'traguardi' => $traguardi,
        'compagni' => $compagni,
        'membri' => $membri,
        'mancanti' => $membri ? epi_mancanti($cr, $ids, $compagni, $membri, $fin ? (string)$fin['reale'] : null) : [],
        'caduti' => $caduti,
        'morti_ora' => $morti,
        'caduti_incerti' => $incerti,
        'conosciuti' => lista_interi($m['conosciuti'] ?? null),
        'oggetti' => lista_interi($m['oggetti'] ?? null),
        'reazioni' => lista_testi($m['reazioni'] ?? null),
        'karma' => $karma,
        'gargoyle' => $garg,
        'gargoyle_nomi' => $gargNomi,
        'gargoyle_nessuno' => isset($traguardi['la_mano_tesa']) || epi_gargoyle_nessuno($cr, $ids, $garg, $gargNomi,
            $m['registro'] ?? null, $m['tempo_non_visto'] ?? null),
        'uccisi' => $pngUccisi,
        'uccisi_da_altri' => $pngAltri,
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
        // come si chiama chi e' morto dentro una frase («il barone de Hugh»)
        $detti = (is_array($catalogo['nomi'] ?? null) ? array_filter($catalogo['nomi'], 'is_string') : []) + $nomi;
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
                // un filo mai preso in mano: solo con «Tutto», e la pagina lo mette fra le strade non prese. Non se chi ne tiene
                // il capo e' morto: il testo lo dice al presente
                $tutti = array_merge([], ...array_map(fn(mixed $v): array => is_array($v['vivi'] ?? null) ? $v['vivi'] : [], [$s, ...$s['varianti']]));
                $voce = epi_perdita($tutti, $fatti, $detti) === '' ? ['esito' => 'mai', 'testo' => $s['mai']] : null;
            }
            if ($voce === null) {
                continue;
            }
            // il testo da' per vivo qualcuno che non lo e' piu': vale quello che lo dice (revisione dell'onda 4)
            $perdita = is_array($voce['vivi'] ?? null) ? epi_perdita($voce['vivi'], $fatti, $detti) : '';
            if ($perdita !== '') {
                $t = $voce['ucciso'] ?? $s['ucciso'] ?? null;
                if (!is_string($t)) {
                    continue;
                }
                $voce = ['esito' => 'amaro', 'testo' => str_replace('{perdita}', $perdita, $t)];
            }
            $scheda = ['id' => $s['id'], 'titolo' => (string)($s['titolo'] ?? $s['id']), 'luogo' => $s['luogo'] ?? null,
                'ritratto' => is_int($s['ritratto'] ?? null) ? $s['ritratto'] : null, 'scena' => $s['scena'] ?? null,
                'esito' => (string)($voce['esito'] ?? 'chiuso'), 'testo' => epi_testo($voce['testo'], $fatti, $num),
                'voce' => is_string($voce['voce'] ?? null) ? $voce['voce'] : null,
                'chi' => is_string($voce['chi'] ?? null) ? $voce['chi'] : null];
            if ($mostra && is_array($s['battute'] ?? null)) {
                $scheda['compagnia'] = epi_compagnia($s['battute'], $fatti, $nomi);
            }
            $schede[] = $scheda;
        }
        $risposta['epilogo'] = ['numeri' => $num, 'schede' => $schede,
            'apertura' => is_string($catalogo['apertura'] ?? null) ? epi_testo($catalogo['apertura'], $fatti, $num) : null,
            'chiusura' => is_string($catalogo['chiusura'] ?? null) ? epi_testo($catalogo['chiusura'], $fatti, $num) : null];
    }
} catch (PDOException $e) {
    guasto_cronaca($e);
}
rispondi(200, $risposta);
