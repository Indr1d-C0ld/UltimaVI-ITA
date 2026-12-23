<?php
/**
 * Parti comuni delle pagine del sito: testa HTML, testata con la barra dei comandi (le sezioni come i pulsanti
 * del gioco, la riga di data e il cielo dal vivo), piede con la barra del telefono, il pannello delle preferenze
 * e gli script con la versione (data di modifica) per la cache.
 *
 * Il sistema grafico e' in assets/css/base.css; ogni sezione ha il suo foglio in assets/css/pagine/<chiave>.css.
 * La guida dei componenti per chi scrive le pagine e' in mappa/studio/COMPONENTI.md.
 */
declare(strict_types=1);

// l'Host ammesso (DNS rebinding) e le intestazioni di sicurezza (CSP...), con qualunque server: inc/sicurezza.php
require_once __DIR__ . '/sicurezza.php';
u6_controlla_host();
u6_intestazioni(U6_CSP_PAGINE);
u6_controlla_rete();                  // dalla rete di casa si apre solo il leggio (mappa/rete.py)

/*
 * Le sezioni in tre gruppi, come le famiglie dei pulsanti del gioco (PROGETTO_F5.md 5.4).
 * 'tessera' e' il numero della tessera (tessere.png, e nel foglio ridotto icone.png), 'famiglia' il colore del
 * pulsante. Le sezioni con 'pronta' => false si mostrano solo se il loro file c'e'.
 * 'stato' (onda 3, sito.md proposta 1): che cosa c'e' nella sezione, in poche parole; la riga di stato della testata lo
 * scrive accanto al nome quando il puntatore o il fuoco passano sul pulsante (comune.js aggiunge un fatto vivo, dove c'e').
 */
const GRUPPI = ['viaggio' => 'Il viaggio', 'compagnia' => 'La compagnia', 'biblioteca' => 'La biblioteca'];
const SEZIONI = [
    'mappa' => ['file' => 'index.php', 'nome' => 'Mappa', 'tessera' => 693, 'famiglia' => 'salmone', 'gruppo' => 'viaggio',
        'stato' => 'Britannia e la compagnia, dal vivo'],
    'diario' => ['file' => 'diario.php', 'nome' => 'Diario', 'tessera' => 691, 'famiglia' => 'salmone', 'gruppo' => 'viaggio',
        'stato' => 'la cronaca del viaggio e le missioni'],
    'quaderno' => ['file' => 'quaderno.php', 'nome' => 'Quaderno', 'tessera' => 689, 'famiglia' => 'salmone', 'gruppo' => 'viaggio',
        'stato' => 'i vostri appunti e i disegni'],
    // onda 4: il leggio, una pagina sola per il telefono o il tablet accanto allo schermo (leggio.php; dalla rete di casa
    // con ./avvia.sh --rete, mappa/rete.py). La tessera e' il leggio del gioco
    'leggio' => ['file' => 'leggio.php', 'nome' => 'Leggio', 'tessera' => 1192, 'famiglia' => 'salmone', 'gruppo' => 'viaggio',
        'pronta' => false, 'stato' => 'sul telefono, accanto al gioco'],
    'personaggi' => ['file' => 'personaggi.php', 'nome' => 'Personaggi', 'tessera' => 385, 'famiglia' => 'magenta',
        'gruppo' => 'compagnia', 'stato' => 'chi avete incontrato in Britannia'],
    'traguardi' => ['file' => 'traguardi.php', 'nome' => 'Traguardi', 'tessera' => 592, 'famiglia' => 'magenta', 'gruppo' => 'compagnia',
        'stato' => 'le imprese del viaggio'],
    'statistiche' => ['file' => 'statistiche.php', 'nome' => 'Annali', 'tessera' => 861, 'famiglia' => 'magenta',
        'gruppo' => 'compagnia', 'pronta' => false, 'stato' => 'i numeri del viaggio'],
    // onda 2 (audit del 15/12/2026): il cammino delle virtu' e l'epilogo «Che ne e' stato di Britannia»; la tessera e' la
    // Runa della Spiritualita', la virtu' che li somma tutti (virtu.php)
    'virtu' => ['file' => 'virtu.php', 'nome' => 'Virtù', 'tessera' => 878, 'famiglia' => 'magenta', 'gruppo' => 'compagnia',
        'pronta' => false, 'stato' => 'il cammino delle virtù e l\'epilogo'],
    // onda 4: la guida del pellegrino, il primo giorno a Britannia e «Quando vi perdete» (guida.php); la tessera e' il sestante
    'guida' => ['file' => 'guida.php', 'nome' => 'Guida', 'tessera' => 614, 'famiglia' => 'blu', 'gruppo' => 'biblioteca',
        'pronta' => false, 'stato' => 'il primo giorno, e quando vi perdete'],
    'manuale' => ['file' => 'manuale.php', 'nome' => 'Manuale', 'tessera' => 570, 'famiglia' => 'blu', 'gruppo' => 'biblioteca',
        'stato' => 'il Compendio e i comandi del gioco'],
    'incantesimi' => ['file' => 'incantesimi.php', 'nome' => 'Incantesimi', 'tessera' => 568, 'famiglia' => 'blu', 'gruppo' => 'biblioteca',
        'stato' => 'gli otto cerchi e i loro reagenti'],
    // onda 2: la Biblioteca dell'Avatar, i testi letti, il taccuino dei mantra e il canzoniere (biblioteca.php)
    'biblioteca' => ['file' => 'biblioteca.php', 'nome' => 'Biblioteca', 'tessera' => 690, 'famiglia' => 'blu', 'gruppo' => 'biblioteca',
        'pronta' => false, 'stato' => 'i testi letti, i mantra e i canti'],
    'archivio' => ['file' => 'archivio.php', 'nome' => 'Archivio', 'tessera' => 678, 'famiglia' => 'blu', 'gruppo' => 'biblioteca',
        'stato' => 'le partite, i salvataggi e le schermate'],
];
// sul telefono: tre pulsanti fissi in basso piu' "altro", tutti col nome sotto (onda 3, sito.md difetto 1); il terzo e'
// Personaggi quando c'e', se no Traguardi (D11). Il Quaderno e' nel rotolo "altro": con cinque voci i nomi non entrano
// in 390 px (comune.js, se anche quattro non entrano, lascia il nome della sola sezione aperta)
const TELEFONO = ['mappa', 'diario', ['personaggi', 'traguardi']];
// pagine con la testata compatta: niente fascia nera, etichette solo per i lettori di schermo e nel suggerimento
const COMPATTE = ['mappa'];
// pagine che mettono la riga di data e il cielo dal vivo nel proprio contenuto (la Mappa, nella colonna delle viste,
// F5.4): la testata non li scrive, cielo.js li trova per id dove la pagina li mette
const CIELO_NELLA_PAGINA = ['mappa'];
// il pulsante delle preferenze: la tessera 403, "Guarda" del gioco (come si guarda il portale)
const TESSERA_PREFERENZE = 403;
// "altro" sul telefono: la freccia magenta 388 del gioco
const TESSERA_ALTRO = 388;
/*
 * Le immagini dell'interfaccia che estrai_grafica.py puo' rifare: il .htaccess da' ai PNG trenta giorni di cache,
 * quindi si chiamano con la versione (la data di modifica) come i fogli e gli script, e una pubblicazione nuova
 * arriva subito. testata() le scrive come variabili CSS (--img-<nome>, che base.css usa al posto degli url()) e come
 * dati per comune.js (U6.immagine(nome)). Percorsi relativi a web/.
 */
const IMMAGINI = [
    'icone' => 'assets/u6/icone.png',
    'cornice' => 'assets/u6/cornice.png',
    'rotolo' => 'assets/u6/rotolo.png',
    'cartiglio' => 'assets/u6/cartiglio.png',
    'vellum' => 'assets/u6/vellum.png',
    'puntatore' => 'assets/u6/puntatori/00-2x.png',
    'mirino' => 'assets/u6/puntatori/01-2x.png',
    'rune' => 'assets/rune.png',
    'mondo' => 'assets/u6/mondo.png',
    // il foglio degli sprite della Mappa (F5.4: PNG, Avatar, veicoli, bersaglio, oggetti non in icone.png), con
    // dati/sprite.json; lo genera mappa/strumenti (contratto F5.4)
    'sprite' => 'assets/u6/sprite.png',
    'coperture' => 'assets/u6/coperture.png',   // la carta senza gli oggetti raccolti (genera_coperture.py, onda 4)
];
// il livello di spoiler di serie (D19): 0 Nessuno, 1 Prudente, 2 Tutto
const SPOILER_DI_SERIE = 1;

function versione(string $file): string
{
    return (string)@filemtime(__DIR__ . '/../' . $file);
}

/** La sezione della pagina: la fissa testata(), la legge piede(). */
function sezione_attiva(?string $imposta = null): string
{
    static $attiva = '';
    if ($imposta !== null) {
        $attiva = $imposta;
    }
    return $attiva;
}

/** URL di un file del sito con la versione per la cache. */
function con_versione(string $file): string
{
    $v = versione($file);
    return $file . ($v !== '' ? '?v=' . $v : '');
}

/**
 * Il percorso del sito dalla radice del server ('/u6mappa'; '' con php -S). Gli url() delle variabili CSS partono
 * da qui: un url relativo dentro una variabile si risolverebbe rispetto al foglio che la dichiara (qui la pagina) o
 * a quello che la usa (base.css), secondo il browser.
 */
function radice_sito(): string
{
    return rtrim(str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'] ?? '/')), '/.');
}

/** @return array<string, string> nome => url con la versione, dalla radice del server */
function immagini(): array
{
    $radice = radice_sito();
    return array_map(fn($f) => $radice . '/' . con_versione($f), IMMAGINI);
}

/**
 * Le immagini come variabili CSS (--img-icone...), per lo <style> della testa (la CSP lo consente). Dentro <style>
 * le entita' HTML non valgono: i percorsi sono quelli di IMMAGINI, senza virgolette ne' caratteri speciali.
 */
function variabili_immagini(): string
{
    $v = [];
    foreach (immagini() as $nome => $url) {
        $v[] = '--img-' . $nome . ': url("' . $url . '");';
    }
    return ':root { ' . implode(' ', $v) . ' }';
}

/**
 * Le impostazioni del sito salvate sul server, per ora il solo livello di spoiler (D19): tabella impostazioni di
 * appunti.sqlite, che scrive api.php (azione impostazioni). La pagina le porta con se' (#u6-impostazioni), cosi'
 * comune.js conosce il livello prima di disegnare. Letta in sola lettura. Senza il database o senza la tabella
 * nessuno ha mai scelto: vale quello di serie. Con un altro errore (il database occupato oltre il secondo, rovinato)
 * null: allora comune.js lo chiede ad api.php, e se anche li' non c'e' vale quello di serie.
 * @return array{spoiler:int}|null
 */
function impostazioni_salvate(): ?array
{
    $file = __DIR__ . '/../privato/appunti/appunti.sqlite';
    $valore = false;
    if (is_file($file)) {
        try {
            $pdo = new PDO('sqlite:' . $file, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY, PDO::ATTR_TIMEOUT => 1]);
            $st = $pdo->prepare('SELECT valore FROM impostazioni WHERE chiave = ?');
            $st->execute(['spoiler']);
            $valore = $st->fetchColumn();
        } catch (Throwable $e) {     // anche Error: senza pdo_sqlite le costanti PDO::SQLITE_* non esistono
            if (!($e instanceof PDOException) || !str_contains($e->getMessage(), 'no such table')) {
                return null;
            }
        }
    }
    // il valore e' testo: "1" (o, scritto in JSON, 1 o "1")
    $n = $valore === false ? SPOILER_DI_SERIE : filter_var(trim((string)$valore, "\" \t\n"), FILTER_VALIDATE_INT);
    return ['spoiler' => in_array($n, [0, 1, 2], true) ? $n : SPOILER_DI_SERIE];
}

/** La sezione si mostra se e' pronta o se il suo file c'e' gia'. */
function sezione_visibile(array $s): bool
{
    return ($s['pronta'] ?? true) || is_file(__DIR__ . '/../' . $s['file']);
}

/** @return array<string, array> le sezioni da mostrare, nell'ordine dei gruppi */
function sezioni_visibili(): array
{
    return array_filter(SEZIONI, 'sezione_visibile');
}

/**
 * Posizioni delle tessere nel foglio ridotto (assets/u6/icone.json): numero => [x, y] in pixel a 1x.
 * @return array<int, array{0:int, 1:int}>
 */
function icone(): array
{
    static $icone = null;
    if ($icone === null) {
        $j = json_decode((string)@file_get_contents(__DIR__ . '/../assets/u6/icone.json'), true);
        $icone = [];
        foreach (($j['tessere'] ?? []) as $n => $xy) {
            $icone[(int)$n] = [(int)$xy[0], (int)$xy[1]];
        }
    }
    return $icone;
}

/**
 * Una tessera del gioco usata come icona (vedi .tessera in base.css e U6.tessera in comune.js).
 * Decorativa se $titolo e' vuoto. Le tessere 384-415 sono gia' pulsanti nel gioco: dentro un .pulsante se ne
 * mostra solo la faccia (classe gia-pulsante).
 */
function tessera_html(int $n, string $titolo = '', string $classi = ''): string
{
    $pos = icone()[$n] ?? null;
    $c = 'tessera' . ($n >= 384 && $n <= 415 ? ' gia-pulsante' : '') . ($pos ? '' : ' mancante') . ($classi !== '' ? ' ' . $classi : '');
    $stile = $pos ? ' style="--x:' . $pos[0] . ';--y:' . $pos[1] . '"' : '';
    $aria = $titolo !== '' ? ' role="img" aria-label="' . htmlspecialchars($titolo) . '"' : ' aria-hidden="true"';
    return '<span class="' . $c . '" data-tessera="' . $n . '"' . $stile . $aria . ($pos ? '' : ' title="tessera ' . $n . ' non disponibile"') . '></span>';
}

/** Un pulsante della barra dei comandi: il quadrato con la tessera e sotto l'etichetta; data-stato per la riga di stato. */
function comando_html(string $chiave, array $s, string $attiva): string
{
    $scelta = $chiave === $attiva;
    return '<a class="comando" href="' . $s['file'] . '"' . ($scelta ? ' aria-current="page"' : '') . ' title="'
        . htmlspecialchars($s['nome']) . '" data-sezione="' . $chiave . '"'
        . (isset($s['stato']) ? ' data-stato="' . htmlspecialchars($s['stato']) . '"' : '')
        . '><span class="pulsante" data-famiglia="' . $s['famiglia'] . '">'
        . tessera_html($s['tessera']) . '</span><span class="etichetta">' . htmlspecialchars($s['nome']) . '</span></a>';
}

/** Le sezioni nei tre gruppi, come elenchi. */
function gruppi_html(string $attiva, string $classe): string
{
    $html = '';
    foreach (GRUPPI as $g => $nome) {
        $voci = array_filter(sezioni_visibili(), fn($s) => $s['gruppo'] === $g);
        if (!$voci) {
            continue;
        }
        // data-nome: il nome della famiglia scritto sopra i suoi pulsanti (base.css, onda 3)
        $html .= '<ul class="' . $classe . '" aria-label="' . htmlspecialchars($nome) . '" data-nome="' . htmlspecialchars($nome) . '">';
        foreach ($voci as $chiave => $s) {
            $html .= '<li>' . comando_html($chiave, $s, $attiva) . '</li>';
        }
        $html .= '</ul>';
    }
    return $html;
}

/**
 * Apre la pagina. $prima e $dopo sono HTML gia' sicuro da mettere nella barra dei comandi prima e dopo i
 * pulsanti delle sezioni (i controlli propri della pagina: oggi li usa solo la Mappa). $css sono fogli in piu',
 * caricati prima di base.css (per esempio quello di Leaflet); il foglio della pagina, se c'e', viene dopo.
 */
function testata(string $attiva, string $dopo = '', array $css = [], string $prima = ''): void
{
    sezione_attiva($attiva);
    $compatta = in_array($attiva, COMPATTE, true);
    $titolo = (SEZIONI[$attiva]['nome'] ?? $attiva) . ' · Britannia';
    echo "<!DOCTYPE html>\n<html lang=\"it\" class=\"", $compatta ? 'testata-compatta' : 'testata-piena', "\">\n<head>\n",
        "<meta charset=\"utf-8\">\n",
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n",
        "<meta name=\"theme-color\" content=\"#000000\">\n",
        '<link rel="icon" href="', con_versione('assets/icona.png'), "\" type=\"image/png\" sizes=\"32x32\">\n",
        '<title>', htmlspecialchars($titolo), "</title>\n";
    // i due caratteri della testata: scaricati subito, cosi' la barra non cambia misura quando arrivano
    foreach (['u6-pergamena', 'u6-narrativa'] as $f) {
        echo '<link rel="preload" href="assets/u6/font/', $f, '.woff2" as="font" type="font/woff2" crossorigin>', "\n";
    }
    foreach ($css as $c) {
        echo '<link rel="stylesheet" href="', htmlspecialchars($c), "\">\n";
    }
    echo '<link rel="stylesheet" href="', con_versione('assets/css/base.css'), "\">\n";
    $foglio = 'assets/css/pagine/' . $attiva . '.css';
    if (is_file(__DIR__ . '/../' . $foglio)) {
        echo '<link rel="stylesheet" href="', con_versione($foglio), "\">\n";
    }
    // le immagini dell'interfaccia con la versione (IMMAGINI): variabili per base.css, dati per comune.js
    echo '<style>', variabili_immagini(), "</style>\n",
        '<script type="application/json" id="u6-immagini">', json_encode(immagini(), JSON_HEX_TAG | JSON_UNESCAPED_SLASHES), "</script>\n";
    // il livello di spoiler salvato sul server: prima di comune.js, che lo legge subito
    $impostazioni = impostazioni_salvate();
    if ($impostazioni !== null) {
        echo '<script type="application/json" id="u6-impostazioni">', json_encode($impostazioni, JSON_HEX_TAG), "</script>\n";
    }
    // comune.js sta nella testa: applica le preferenze (tema, scala dei pixel, testo leggibile) prima del disegno
    echo '<script src="', con_versione('assets/comune.js'), "\"></script>\n";
    // le posizioni delle tessere per U6.tessera: dati, non codice (la CSP non li esegue)
    $icone = [];
    foreach (icone() as $n => $xy) {
        $icone[$n] = $xy;
    }
    echo '<script type="application/json" id="u6-icone">', json_encode($icone, JSON_HEX_TAG), "</script>\n",
        "</head>\n<body class=\"sezione-", htmlspecialchars($attiva), "\">\n",
        "<a class=\"salta\" href=\"#contenuto\">Vai al contenuto</a>\n",
        "<header id=\"testata\" class=\"testata\">\n";
    if (!$compatta) {
        echo "  <div class=\"fascia\">\n",
            "    <a class=\"logo\" href=\"index.php\" title=\"Britannia · compagno di viaggio\" aria-label=\"Ultima VI, Britannia: la Mappa\">",
            // il logo del titolo (TITLES.SHP 0): la sua tavolozza e' U6PAL, quindi sta in forme/ e non in scene/
            '<img src="', con_versione('assets/u6/forme/titles-00.png'), "\" width=\"283\" height=\"52\" alt=\"Ultima VI\"></a>\n",
            "    <p class=\"motto\"><span>Britannia</span> <small>compagno di viaggio</small></p>\n",
            "  </div>\n";
    }
    echo "  <div class=\"barra-comandi\">\n";
    if ($prima !== '') {
        echo '    <div class="testata-prima">', $prima, "</div>\n";
    }
    // la riga di data del gioco (" 7-04-0161", command_bar.cpp): la scrive cielo.js dallo stato dal vivo; le pagine
    // di CIELO_NELLA_PAGINA la mettono loro, col cielo. Onda 3 (sito.md proposta 1): sopra il cielo, a destra, come nel
    // gioco; sopra i pulsanti ci sono i nomi delle famiglie, e al passaggio la riga di stato (comune.js) col nome della
    // sezione e che cosa contiene
    $cieloQui = !in_array($attiva, CIELO_NELLA_PAGINA, true);
    if ($cieloQui) {
        echo "    <p class=\"riga-data\" id=\"riga-data\" hidden></p>\n";
    }
    if (!$compatta) {
        echo "    <p class=\"riga-stato\" id=\"riga-stato\" aria-hidden=\"true\"></p>\n";
    }
    echo "    <nav id=\"sezioni\" class=\"sezioni\" aria-label=\"Sezioni\">", gruppi_html($attiva, 'gruppo'), "</nav>\n";
    if ($dopo !== '') {
        echo '    <div class="testata-dopo">', $dopo, "</div>\n";
    }
    if ($cieloQui) {
        echo "    <canvas id=\"cielo\" class=\"cielo\" width=\"144\" height=\"20\" role=\"img\" aria-label=\"Il cielo di Britannia\" hidden></canvas>\n";
    }
    echo '    <button type="button" class="comando comando-preferenze" data-apri-preferenze aria-haspopup="dialog" title="Preferenze"',
        ' data-stato="lo spoiler, il fondo, la scala dei pixel, gli avvisi">',
        '<span class="pulsante" data-famiglia="salmone">', tessera_html(TESSERA_PREFERENZE), '</span>',
        "<span class=\"etichetta\">Preferenze</span></button>\n",
        "  </div>\n</header>\n";
    if (!$compatta) {
        echo "<div class=\"schermo\" aria-hidden=\"true\"></div>\n";
    }
}

/** La barra del telefono: quattro pulsanti e "altro", che apre un rotolo con tutte le sezioni. */
function barra_telefono(string $attiva): string
{
    $vis = sezioni_visibili();
    $html = '';
    $fissi = [];
    foreach (TELEFONO as $voce) {
        foreach ((array)$voce as $chiave) {
            if (isset($vis[$chiave])) {
                $fissi[] = $chiave;
                $html .= '<li>' . comando_html($chiave, $vis[$chiave], $attiva) . '</li>';
                break;
            }
        }
    }
    $inAltro = !in_array($attiva, $fissi, true);
    // --voci: quante colonne ha la barra (base.css le fa di un numero intero di pixel di gioco)
    return "<nav class=\"barra-telefono\" aria-label=\"Sezioni\">\n  <ul class=\"gruppo\" style=\"--voci:" . (count($fissi) + 1) . "\">" . $html
        . '<li><button type="button" class="comando comando-altro" id="apri-altro" aria-expanded="false" aria-controls="altro"'
        . ($inAltro ? ' data-scelto' : '') . ' title="Altre sezioni"><span class="pulsante" data-famiglia="magenta">'
        . tessera_html(TESSERA_ALTRO) . '</span><span class="etichetta">Altro</span></button></li></ul>' . "\n"
        . "  <div id=\"altro\" class=\"altro rotolo\" hidden>\n    <h2 class=\"nascosto\">Tutte le sezioni</h2>\n    "
        . gruppi_html($attiva, 'gruppo gruppo-altro')
        . "\n    <p class=\"pulsanti\"><button type=\"button\" data-apri-preferenze aria-haspopup=\"dialog\">Preferenze</button></p>\n  </div>\n</nav>\n";
}

/** Il pannello delle preferenze del visitatore (PROGETTO_F5.md 5.6), guidato da comune.js. */
function pannello_preferenze(): string
{
    $scale = ['auto' => 'Automatica', '1' => '1×', '2' => '2×', '3' => '3×'];
    $voci = '';
    foreach ($scale as $v => $n) {
        $voci .= '<label class="interruttore"><input type="radio" name="scala" value="' . $v . '"> ' . $n . '</label>';
    }
    // i tre livelli di spoiler (D19; che cosa mostra ogni pagina a ogni livello: COMPONENTI.md §5, "Livello di spoiler")
    $livelli = [
        0 => ['Nessuno', 'niente passi ancora da compiere, niente segreti, nessun traguardo che anticipi luoghi o fatti'],
        1 => ['Prudente', 'di serie: i passi ancora da compiere restano coperti e si scoprono uno alla volta; dei traguardi che anticipano un luogo o un fatto si vede solo il titolo'],
        2 => ['Tutto', 'ogni passo, ogni segreto, ogni descrizione'],
    ];
    $spoiler = '';
    foreach ($livelli as $v => [$nome, $spiega]) {
        $spoiler .= '<label class="interruttore"><input type="radio" name="spoiler" value="' . $v . '"> <span><strong>' . $nome
            . '</strong>' . ($v === 1 ? ', ' : ': ') . $spiega . '</span></label>';
    }
    // F5.6B: gli avvisi (proposta 25, assets/avvisi.js, che guida questa voce): i tipi, la meta dei portali lunari (le
    // otto voci le scrive avvisi.js secondo lo spoiler) e il pulsante che chiede il permesso delle notifiche. data-lune:
    // lune.js con la versione, che avvisi.js carica solo se c'e' una meta (le pagine senza la Mappa non l'hanno)
    $tipi = [
        'trono' => 'Lord British sul trono, mentre siete al castello',
        'portale' => 'i portali lunari portano alla meta scelta qui sotto',
        'riposo' => 'il riposo torna a curare',
        'salute' => 'veleno o salute bassa nella compagnia',
        'salvataggio' => 'mezz\'ora dall\'ultimo salvataggio',
        'sessione' => 'due ore di gioco, poi ogni ora in più',
        // onda 3 (sito.md proposta 2)
        'traguardi' => 'un traguardo sbloccato o un passo di missione compiuto',
    ];
    $voci_avvisi = '';
    foreach ($tipi as $v => $nome) {
        $voci_avvisi .= '<label class="interruttore"><input type="checkbox" name="avvisi-tipo" value="' . $v . '"> ' . $nome . '</label>';
    }
    $versione = versione_html();
    $versione = $versione !== '' ? '<p class="nota-grigia">Britannia, compagno di viaggio · ' . $versione . '</p>' : '';
    $lune = is_file(__DIR__ . '/../assets/lune.js') ? ' data-lune="' . htmlspecialchars(con_versione('assets/lune.js')) . '"' : '';
    return <<<HTML
<dialog id="preferenze" class="preferenze" aria-labelledby="titolo-preferenze">
  <form method="dialog">
    <h2 id="titolo-preferenze">Preferenze</h2>
    <p class="nota-grigia">Si applicano subito. Fondo, scala e testo valgono per questo browser; lo spoiler vale ovunque
      apriate il sito.</p>
    <!-- lo spoiler per primo (onda 1, D19): e' la scelta che cambia di piu' il sito, e sul telefono finiva sotto la piega -->
    <fieldset>
      <legend>Spoiler</legend>
      {$spoiler}
      <p class="nota-grigia">Quanto il sito anticipa di ciò che non avete ancora visto: nel Diario, nei Traguardi e
        nelle altre sezioni. Si salva sul server, quindi vale su ogni dispositivo.</p>
      <p class="nota-grigia esito-spoiler" id="esito-spoiler" role="status"></p>
    </fieldset>
    <fieldset>
      <legend>Fondo</legend>
      <label class="interruttore"><input type="radio" name="tema" value="pergamena"> Pergamena, come nel gioco</label>
      <label class="interruttore"><input type="radio" name="tema" value="candela"> A lume di candela: fondo scuro, per la sera</label>
    </fieldset>
    <fieldset>
      <legend>Scala dei pixel</legend>
      <div class="scelte-in-riga">{$voci}</div>
      <p class="nota-grigia">Quanto è grande un pixel del gioco, in pixel della pagina. «Automatica» lo fa di un numero
        intero di pixel dello schermo, vicino a 2×, così i caratteri del gioco restano nitidi anche con lo zoom del
        browser e sugli schermi al 125% o al 150%.</p>
    </fieldset>
    <fieldset>
      <legend>Testo</legend>
      <label class="interruttore"><input type="checkbox" name="leggibile"> Testo leggibile: i messaggi nel carattere di
        lettura invece che nei caratteri a 8 pixel del gioco</label>
    </fieldset>
    <fieldset id="preferenze-avvisi"{$lune}>
      <legend>Avvisi</legend>
      <label class="interruttore"><input type="checkbox" name="avvisi-pagina"> Avvisi nella pagina quando, a gioco acceso,
        cambia qualcosa che conta:</label>
      <div class="voci-avvisi" style="padding-left: calc(12 * var(--px))">{$voci_avvisi}</div>
      <label>Meta dei portali lunari <select name="avvisi-meta"><option value="">nessuna</option></select></label>
      <p class="pulsanti"><button type="button" id="avvisi-notifiche">Anche come notifiche del browser…</button></p>
      <p class="nota-grigia" id="esito-avvisi" role="status"></p>
      <p class="nota-grigia">Un avviso arriva solo quando qualcosa cambia mentre il sito è aperto, mai all'apertura; per le
        eclissi nessuno. Valgono per questo browser; le notifiche le concede il browser, una volta.</p>
    </fieldset>
    {$versione}
    <p class="pulsanti"><button value="chiudi">Chiudi</button></p>
  </form>
</dialog>

HTML;
}

/**
 * La versione del progetto (onda 3): dati/versione.json, che mappa/pubblica.sh scrive nel sito pubblicato, dal file
 * VERSIONE del progetto: {versione, commit, pubblicato}. Senza (mappa/web servita com'e') o rovinata: null, e niente numero.
 * @return array{versione:string, commit:?string}|null
 */
function versione_progetto(): ?array
{
    $j = json_decode((string)@file_get_contents(__DIR__ . '/../dati/versione.json'), true);
    $v = is_array($j) && is_string($j['versione'] ?? null) ? $j['versione'] : '';
    if (!preg_match('/^\d+(?:\.\d+){1,3}$/D', $v)) {
        return null;
    }
    $c = $j['commit'] ?? null;
    return ['versione' => $v, 'commit' => is_string($c) && preg_match('/^[0-9a-f]{7,40}$/D', $c) ? $c : null];
}

/** Il numero di versione come HTML, col commit nel suggerimento; '' se non si sa. */
function versione_html(): string
{
    $v = versione_progetto();
    return $v === null ? '' : '<span' . ($v['commit'] !== null ? ' title="commit ' . $v['commit'] . '"' : '') . '>versione ' . $v['versione'] . '</span>';
}

/** Chiude la pagina caricando gli script indicati (percorsi relativi a web/). */
function piede(array $script = []): void
{
    // il piede: comune.js lo sposta in fondo alle pagine che scorrono; la versione e' anche in fondo alle Preferenze
    $versione = versione_html();
    echo '<footer id="piede-sito" class="piede-sito" hidden>Britannia, compagno di viaggio', $versione !== '' ? ' · ' . $versione : '', "</footer>\n";
    echo barra_telefono(sezione_attiva()), pannello_preferenze();
    // comune.js e' gia' nella testa; il cielo della testata e gli avvisi (F5.6B, proposta 25, che ascoltano il cielo)
    // sono di tutte le pagine
    $script = array_values(array_filter($script, fn($s) => !in_array($s, ['assets/comune.js', 'assets/cielo.js', 'assets/avvisi.js'], true)));
    array_unshift($script, 'assets/cielo.js', ...(is_file(__DIR__ . '/../assets/avvisi.js') ? ['assets/avvisi.js'] : []));
    foreach ($script as $s) {
        echo '<script src="', htmlspecialchars(con_versione($s)), "\"></script>\n";
    }
    echo "</body>\n</html>\n";
}
