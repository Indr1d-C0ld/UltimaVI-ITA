<?php
// Mappa di Britannia: l'accesso e' protetto dal .htaccess.
// F5.4 (PROGETTO_F5.md 5.5, «Mappa: lo schermo di gioco», con le decisioni del 30 settembre): la carta a sinistra e a
// destra la colonna delle viste come nel gioco. Dall'alto il cielo, la compagnia (party_view.cpp: al piu' cinque righe,
// con le frecce), la riga di data e il nome della fascia del karma, i comandi della mappa come pulsanti del gioco (solo
// tessera: il nome sotto, e per i lettori di schermo), la tavolozza del disegno mentre si disegna, e il rotolo con le
// ultime righe della cronaca, largo 17 colonne come quello del gioco, col prompt che e' anche la ricerca. La barra del
// karma sta verticale nella striscia fra la carta e le viste. Sotto circa 1024 px e sui tablet in verticale la colonna
// e' un cassetto in basso: chiuso ne resta il prompt. Il disegno e' in assets/css/pagine/mappa.css, il comportamento
// in assets/app.js e assets/disegno.js; i moduli delle proposte della F5.4 (lune, sfera, sestante, mappa esplorata,
// provviste) sono file a se', caricati prima di app.js se ci sono. F5.6B: un clic sul nome di un membro della compagnia
// apre la scheda della compagnia (proposta 19), che sta in assets/personaggi.js (U6.Compagno) col suo foglio
// assets/css/pagine/personaggi.css: la Mappa li carica tutti e due, se ci sono.
require __DIR__ . '/inc/comune.php';

/** il foglio degli sprite della Mappa (dati/sprite.json, contratto F5.4): { tessera, foglio, lato } */
function foglio_sprite(): array
{
    static $f = null;
    if ($f === null) {
        $j = json_decode((string)@file_get_contents(__DIR__ . '/dati/sprite.json'), true);
        $f = ['foglio' => is_array($j['foglio'] ?? null) ? $j['foglio'] : [], 'lato' => (int)($j['lato'] ?? 16) ?: 16, 'largo' => 0];
        $png = __DIR__ . '/assets/u6/sprite.png';
        $misura = is_file($png) ? @getimagesize($png) : false;
        $f['largo'] = $misura ? (int)$misura[0] : 0;
        if (!$f['largo']) {   // senza l'immagine (o senza leggerla): dalla colonna piu' a destra
            foreach ($f['foglio'] as $cr) {
                $f['largo'] = max($f['largo'], ((int)($cr[0] ?? 0) + 1) * $f['lato']);
            }
        }
    }
    return $f;
}

/**
 * Una tessera per la Mappa: la prima dei numeri che sta nel foglio ridotto (icone.png) o, se no, nel foglio degli
 * sprite (sprite.png, classe dal-foglio-sprite di mappa.css); se nessuna c'e', la prima come tessera mancante.
 */
function tessera_mappa(array $numeri, string $classi = ''): string
{
    foreach ($numeri as $n) {
        if (isset(icone()[$n])) {
            return tessera_html($n, '', $classi);
        }
    }
    $f = foglio_sprite();
    foreach ($numeri as $n) {
        $cr = $f['foglio'][(string)$n] ?? null;
        if (is_array($cr) && $f['largo'] > 0) {
            return '<span class="tessera dal-foglio-sprite' . ($classi !== '' ? ' ' . $classi : '') . '" data-tessera="' . $n
                . '" style="--x:' . ((int)$cr[0] * $f['lato']) . ';--y:' . ((int)$cr[1] * $f['lato']) . ';--largo-foglio:' . $f['largo']
                . '" aria-hidden="true"></span>';
        }
    }
    return tessera_html($numeri[0], '', $classi);
}

/** un comando della colonna: il pulsante del gioco con la tessera; il nome e' per i lettori di schermo e sotto la riga */
function comando_mappa(string $id, string $nome, array $tessere, string $spiega, string $attributi = '', string $famiglia = ''): string
{
    return '<button type="button" class="comando comando-mappa" id="' . $id . '" data-nome="' . htmlspecialchars($nome) . '" title="'
        . htmlspecialchars($spiega) . '"' . $attributi . '><span class="pulsante"' . ($famiglia !== '' ? ' data-famiglia="' . $famiglia . '"' : '')
        . '>' . tessera_mappa($tessere) . '</span><span class="etichetta">' . htmlspecialchars($nome) . '</span></button>';
}

/** un interruttore della colonna (Dal vivo, Segui): una casella nascosta nel pulsante, che resta premuto se accesa */
function interruttore_mappa(string $id, string $nome, array $tessere, string $spiega): string
{
    return '<label class="comando comando-mappa interruttore-gioco" data-nome="' . htmlspecialchars($nome) . '" title="' . htmlspecialchars($spiega)
        . '"><input type="checkbox" id="' . $id . '" class="nascosto"><span class="pulsante" data-famiglia="magenta">'
        . tessera_mappa($tessere) . '</span><span class="etichetta">' . htmlspecialchars($nome) . '</span></label>';
}

// nella testata restano il livello e il pulsante delle viste (la tessera 384, la vista della compagnia del gioco), a
// destra accanto alle Preferenze, cioe' sopra la colonna che apre e chiude; aria-expanded lo tiene aggiornato app.js.
// La ricerca e' il prompt del rotolo (5.5, decisione 1)
$dopo = <<<'HTML'
  <label class="scelta-livello">
    <span class="nascosto">Livello</span>
    <select id="livello">
      <option value="0">Superficie</option>
      <option value="1">Sotterranei, livello 1</option>
      <option value="2">Sotterranei, livello 2</option>
      <option value="3">Sotterranei, livello 3</option>
      <option value="4">Sotterranei, livello 4</option>
      <option value="5">Terra dei Gargoyle</option>
    </select>
  </label>

HTML;
$dopo .= '  <button id="apri-pannello" type="button" class="comando" aria-controls="pannello" aria-expanded="true"'
    . ' title="Mostra o nascondi le viste (cielo, compagnia, comandi, cronaca e ricerca)"><span class="pulsante" data-famiglia="magenta">'
    . tessera_html(384) . '</span><span class="etichetta">Viste</span></button>' . "\n";
// i sei colori di note e disegni: il valore e' il nome salvato (api.php, COLORI), il testo il nome da mostrare
// (U6.NOMI_NOTE in comune.js: il "bianco" si vede argento, il grigio 17)
$colori = '';
foreach (['oro' => 'oro', 'rosso' => 'rosso', 'verde' => 'verde', 'blu' => 'blu', 'viola' => 'viola', 'bianco' => 'argento'] as $v => $n) {
    $colori .= '<option value="' . $v . '">' . $n . '</option>';
}
// i moduli delle proposte della F5.4 (U6.Lune, U6.Sfera, U6.Sestante, U6.Esplorata, U6.Provviste): file a se', di
// altri; la Mappa li usa se ci sono (app.js controlla typeof U6.Lune === 'object'...). Vanno prima di app.js
$moduli = array_values(array_filter(['assets/lune.js', 'assets/sfera.js', 'assets/sestante.js', 'assets/esplorata.js',
    'assets/provviste.js', 'assets/strade.js'], fn($f) => is_file(__DIR__ . '/' . $f)));
// la scheda della compagnia (F5.6B): il modulo e il foglio della pagina Personaggi, se ci sono
$conCompagno = is_file(__DIR__ . '/assets/personaggi.js') && is_file(__DIR__ . '/assets/css/pagine/personaggi.css');
testata('mappa', $dopo, array_merge(['assets/leaflet/leaflet.css'], $conCompagno ? [con_versione('assets/css/pagine/personaggi.css')] : []));
?>
<main id="mappa" aria-label="Mappa di Britannia"></main>
<!-- le coordinate del punto sotto il puntatore, come il sestante; un clic copia quelle da scrivere nella sfera di
     cristallo (proposta 7) -->
<div id="coordinate" class="coordinate" aria-live="off"></div>
<!-- la sola regione aria-live della Mappa: la riga nuova del rotolo, i risultati, «Copiato: …». Sta fuori dalla colonna,
     cosi' si sente anche con le viste chiuse (la colonna e' display: none) -->
<p id="annuncio" class="nascosto" aria-live="polite"></p>

<!-- onda 1, D9: il cartiglio della prima visita, quando non c'e' ancora nessuna partita (app.js lo mostra, U6.primoViaggio
     lo riempie); chiuso, non torna in questo browser -->
<section id="primo-viaggio" class="primo-viaggio cartiglio" aria-labelledby="titolo-primo-viaggio" hidden>
  <div id="primo-viaggio-testo"></div>
  <p class="pulsanti"><button type="button" id="chiudi-primo-viaggio">Ho capito</button></p>
</section>

<!-- la colonna delle viste (id "pannello": il pulsante della testata e app.js la chiamano cosi') -->
<aside id="pannello" class="colonna" aria-label="Le viste del gioco">
  <!-- la barra del karma del gioco (karma_bar.cpp): verticale, cinque segmenti accesi dal basso fino alla fascia, nella
       striscia di carta fra la mappa e le viste; il nome della fascia e' scritto sotto la compagnia -->
  <div id="karma" class="striscia-karma" role="img" aria-label="Karma: non ancora noto">
    <span data-fascia="4"></span><span data-fascia="3"></span><span data-fascia="2"></span><span data-fascia="1"></span><span data-fascia="0"></span>
  </div>

  <div class="viste">
    <!-- il cielo del gioco (cielo.js lo disegna dallo stato dal vivo, come nella testata delle altre pagine); con il
         modulo delle lune un clic apre «Lune» -->
    <canvas id="cielo" class="cielo" width="144" height="20" role="img" aria-label="Il cielo di Britannia" hidden></canvas>

    <!-- la vista della compagnia (party_view.cpp): al piu' cinque righe, con le frecce del gioco sopra e sotto; lo sprite
         rivolto in basso, il nome nella meta' bassa, la salute nella meta' alta -->
    <section class="vista-compagnia" aria-labelledby="titolo-compagnia">
      <h2 id="titolo-compagnia" class="nascosto">La compagnia</h2>
      <div class="righe-compagnia" id="righe-compagnia">
        <button type="button" id="compagni-su" class="freccia-compagnia su" aria-label="Compagni precedenti" hidden><span aria-hidden="true">&#x2191;</span></button>
        <ol id="membri" class="membri"></ol>
        <button type="button" id="compagni-giu" class="freccia-compagnia giu" aria-label="Compagni successivi" hidden><span aria-hidden="true">&#x2193;</span></button>
      </div>
      <p class="sotto-compagnia"><span class="riga-data" id="riga-data" hidden></span><span id="vivo-stato" class="stato-vivo">nessuno stato</span></p>
      <p id="karma-nome" class="karma-nome" hidden></p>
    </section>

    <!-- i comandi della mappa, come la barra dei comandi del gioco: solo la tessera; il nome del comando sotto il
         puntatore o col fuoco si legge nella riga sotto (e nel suggerimento, e dai lettori di schermo). Lune, Sfera e
         Provviste compaiono con i loro moduli (Sfera solo quando la si puo' usare) -->
    <div class="comandi-mappa" role="group" aria-label="Comandi della mappa">
      <div class="fila-comandi">
        <?= interruttore_mappa('vivo', 'Dal vivo', [614], 'Dal vivo: la compagnia sulla carta, e i personaggi all\'ora del gioco') ?>
        <?= interruttore_mappa('segui', 'Segui', [1785], 'Segui: la carta segue l\'Avatar') ?>
        <?= comando_mappa('apri-mostra', 'Mostra', [595, 694], 'Mostra: che cosa c\'è sulla carta, e gli strati della cronaca', ' aria-expanded="false" aria-controls="pannello-mostra"') ?>
        <?= comando_mappa('apri-ora', 'Ora', [698, 861], 'Ora: a che ora guardare i personaggi', ' aria-expanded="false" aria-controls="pannello-ora"') ?>
        <?= comando_mappa('apri-vicini', 'Vicini', [402], 'Vicini: chi sta vicino alla compagnia adesso, secondo le agende', ' aria-expanded="false" aria-controls="pannello-vicini"', 'salmone') ?>
        <?= comando_mappa('apri-strada', 'Strada', [538], 'Strada: come ci arrivate, dalla compagnia a un luogo, una bottega o una persona', ' aria-expanded="false" aria-controls="pannello-strada" hidden') ?>
        <?= comando_mappa('nuova-nota', 'Nota', [689], 'Nota: posate una nota sulla carta', ' aria-pressed="false"') ?>
        <?= comando_mappa('apri-lune', 'Lune', [605], 'Lune: le fasi e dove portano i portali lunari', ' aria-expanded="false" aria-controls="pannello-lune" hidden') ?>
        <?= comando_mappa('disegna', 'Disegna', [678], 'Disegna: tracciate sulla carta (la tavolozza si apre qui sotto)', ' aria-pressed="false" aria-controls="tavolozza-disegno"') ?>
        <?= comando_mappa('apri-sfera', 'Sfera', [607, 603], 'Sfera: dove porta la Sfera delle Lune da qui', ' aria-expanded="false" aria-controls="pannello-sfera" hidden') ?>
        <?= comando_mappa('apri-provviste', 'Provviste', [656], 'Provviste: razioni, riposo e sbornia', ' aria-expanded="false" aria-controls="pannello-provviste" hidden') ?>
      </div>
      <p id="didascalia-comandi" class="didascalia-comandi" aria-hidden="true"></p>
    </div>

    <!-- la tavolozza del disegno (disegno.js la riempie): c'e' solo mentre si disegna, come chiede la decisione 3 -->
    <div id="tavolozza-disegno" class="tavolozza-disegno" role="toolbar" aria-label="Strumenti di disegno" hidden></div>

    <!-- il rotolo: il prompt, che e' anche la ricerca (nell'ordine della pagina viene prima delle righe, sullo schermo
         in fondo come nel gioco), i risultati quando si cerca (la voce migliore accanto al prompt), le ultime righe
         della cronaca. Un solo punto di tabulazione per le righe (le frecce passano da una parola chiave all'altra);
         aria-live solo sulla riga nuova (#annuncio, dopo le coordinate). Il segnaposto «cerca» non ha lo spazio davanti:
         la cella dell'ankh e' un rientro del campo vuoto (mappa.css), largo quanto lei anche col testo leggibile -->
    <section id="rotolo" class="rotolo rotolo-mappa" aria-labelledby="titolo-rotolo">
      <h2 id="titolo-rotolo" class="nascosto">Cronaca e ricerca</h2>
      <p class="prompt prompt-cerca"><label for="cerca" class="segno-prompt">&gt;<span class="nascosto">Cerca luoghi, personaggi, oggetti, scritte</span></label><input id="cerca" type="search" autocomplete="off" spellcheck="false" placeholder="cerca"
        role="combobox" aria-controls="risultati" aria-expanded="false" aria-autocomplete="list"
        aria-describedby="aiuto-cerca"><span id="cursore-ankh" class="ankh-gira" aria-hidden="true"></span></p>
      <p id="aiuto-cerca" class="nascosto">Scrivete almeno due lettere; freccia su per entrare nell'elenco (la voce migliore è la più vicina), Invio per andarci, Esc per tornare alla cronaca. Il tasto barra (/) porta qui da ogni punto della pagina.</p>
      <div id="scorrimento" class="scorrimento">
        <ol id="risultati" class="messaggi risultati" role="listbox" aria-label="Risultati della ricerca" hidden></ol>
        <ol id="messaggi" class="messaggi righe-cronaca" aria-label="Le ultime righe della cronaca"></ol>
      </div>
    </section>
  </div>
</aside>

<!-- «Mostra»: la legenda con le tessere e gli strati; si apre accanto alla colonna -->
<section id="pannello-mostra" class="rotolo pannello-strumento" aria-labelledby="titolo-mostra" hidden>
  <div class="dentro-strumento">
    <h2 id="titolo-mostra">Mostra</h2>
    <button type="button" class="chiudi-strumento come-link" data-chiudi="pannello-mostra">chiudi</button>
    <div id="strati" class="legenda"></div>
    <p class="nota-grigia">Da lontano i personaggi sono un pallino e gli oggetti non si vedono; avvicinandosi i personaggi
      diventano il loro sprite e gli oggetti la loro tessera; da vicino la carta ha già disegnato gli oggetti, e una
      cornice del colore della categoria dice che cosa sono. Passateci sopra per il nome, fate clic per la scheda.</p>
    <!-- gli strati dalla cronaca della partita piu' recente, o di quella scelta negli Annali (tabelle calore e tracce
         del cronista, PROGETTO_F5.md 3.7): il comportamento e' in app.js ("strati dalla cronaca"), le opzioni si
         vedono solo a strato acceso; la prima riga compare solo con una partita arrivata dagli Annali. «Mappa
         esplorata» (proposta 4) c'e' col suo modulo -->
    <div class="strati-cronaca">
      <h3>Dalla cronaca</h3>
      <p id="strati-annali" class="nota-grigia" hidden><span id="strati-annali-testo" aria-live="polite"></span>
        <button type="button" id="strati-annali-recente">Torna alla più recente</button></p>
      <div id="voce-esplorata" hidden>
        <label class="interruttore"><input type="checkbox" id="strato-esplorata" aria-controls="opzioni-esplorata" aria-describedby="esplorata-perche"><span class="pallino" data-colore="esplorata" aria-hidden="true"></span>Mappa esplorata</label>
        <div id="opzioni-esplorata" class="opzioni-strato">
          <p id="esplorata-perche" class="nota-grigia"><span id="esplorata-perche-testo"></span> <button type="button" class="come-link" data-apri-preferenze>Si cambia nelle Preferenze</button></p>
          <p id="esplorata-stato" class="nota-grigia" aria-live="polite"></p>
        </div>
      </div>
      <label class="interruttore"><input type="checkbox" id="strato-calore" aria-controls="opzioni-calore"><span class="pallino" data-colore="calore" aria-hidden="true"></span>Calore</label>
      <div id="opzioni-calore" class="opzioni-strato" hidden>
        <label class="campo-strato">Che cosa
          <select id="calore-metrica">
            <option value="presenza">Presenza</option>
            <option value="cadute">Cadute</option>
            <option value="mare">Per mare</option>
            <option value="cielo">In mongolfiera</option>
          </select>
        </label>
        <p id="calore-conta" class="nota-grigia"></p>
        <label class="campo-strato">Opacità <span id="calore-velatura-testo" class="spento"></span>
          <input type="range" id="calore-velatura" min="1" max="4" step="1" value="2">
        </label>
        <div class="rampa"><span>poco</span><span id="calore-rampa" class="rampa-passi" aria-hidden="true"></span><span>molto</span></div>
        <p id="calore-stato" class="nota-grigia" aria-live="polite"></p>
      </div>
      <!-- onda 2: i traguardi della partita appuntati sulla carta, dove li si e' sbloccati (gli eventi del diario) -->
      <label class="interruttore"><input type="checkbox" id="strato-traguardi" aria-describedby="traguardi-stato"><span class="chiave-legenda"><span class="segno-evento-via segno-traguardo"><?= tessera_html(592, '', 'mezza') ?></span></span>Traguardi sbloccati</label>
      <p id="traguardi-stato" class="nota-grigia opzioni-strato" aria-live="polite"></p>
      <label class="interruttore"><input type="checkbox" id="strato-via" aria-controls="opzioni-via"><span class="pallino" data-colore="via" aria-hidden="true"></span>La via percorsa</label>
      <div id="opzioni-via" class="opzioni-strato" hidden>
        <label class="campo-strato">Sessione <select id="via-sessione"></select></label>
        <ul class="legenda-via">
          <li><span class="chiave-legenda"><span class="tratto-via" data-via="piedi"></span></span>a piedi</li>
          <li><span class="chiave-legenda"><span class="tratto-via" data-via="mare"></span></span>per mare</li>
          <li><span class="chiave-legenda"><span class="tratto-via" data-via="cielo"></span></span>in mongolfiera</li>
          <li><span class="chiave-legenda"><span class="pallino" data-colore="inizio"></span></span>inizio della sessione</li>
          <li><span class="chiave-legenda"><span class="pallino" data-colore="fine"></span></span>fine, o l'ultimo punto</li>
          <li><span class="chiave-legenda"><span class="pallino" data-colore="ripresa"></span></span>ripresa dopo un caricamento o un portale: la linea si interrompe</li>
          <li><span class="chiave-legenda"><span class="segno-evento-via"><?= tessera_html(614, '', 'mezza') ?></span></span>eventi del diario, con la tessera del loro tipo</li>
        </ul>
        <p id="via-stato" class="nota-grigia" aria-live="polite"></p>
        <button type="button" id="via-centra" hidden>Mostra tutta la via</button>
      </div>
    </div>
  </div>
</section>

<!-- «Ora»: l'ora delle agende (anche di notte), con il suo cielo; con «Dal vivo» segue l'ora del gioco finche' non si
     sposta il cursore (decisione 10) -->
<section id="pannello-ora" class="rotolo pannello-strumento" aria-labelledby="titolo-ora" hidden>
  <div class="dentro-strumento">
    <h2 id="titolo-ora">Ora</h2>
    <button type="button" class="chiudi-strumento come-link" data-chiudi="pannello-ora">chiudi</button>
    <canvas id="cielo-scelto" class="cielo cielo-scelto" width="144" height="20" role="img" aria-label="Il cielo all'ora scelta"></canvas>
    <input type="range" id="ora" min="0" max="23" value="12" aria-label="Ora del giorno" aria-describedby="ora-testo">
    <p id="ora-testo" class="nota-grigia"></p>
    <p><button type="button" id="ora-del-gioco" hidden>L'ora del gioco</button></p>
  </div>
</section>

<!-- onda 2, «Chi è vicino adesso»: le persone che, secondo le loro agende all'ora del gioco, stanno vicino alla
     compagnia (app.js, «chi e' vicino»); solo chi si e' gia' incontrato, salvo con lo spoiler «Tutto» -->
<section id="pannello-vicini" class="rotolo pannello-strumento" aria-labelledby="titolo-vicini" hidden>
  <div class="dentro-strumento">
    <h2 id="titolo-vicini">Chi è vicino</h2>
    <button type="button" class="chiudi-strumento come-link" data-chiudi="pannello-vicini">chiudi</button>
    <div id="vicini-contenuto" class="contenuto-modulo" aria-live="polite"></div>
  </div>
</section>

<!-- onda 4, «Come ci arrivo» (assets/strade.js): la strada dalla compagnia a una meta, disegnata sulla carta e raccontata
     tappa per tappa; il conto lo fa un Web Worker (data-calcolo), che parte alla prima strada chiesta -->
<section id="pannello-strada" class="rotolo pannello-strumento" aria-labelledby="titolo-strada" data-calcolo="<?= con_versione('assets/strade_calcolo.js') ?>" hidden>
  <div class="dentro-strumento">
    <h2 id="titolo-strada">Come ci arrivo</h2>
    <button type="button" class="chiudi-strumento come-link" data-chiudi="pannello-strada">chiudi</button>
    <p id="strada-da" class="nota-grigia"></p>
    <div id="strada-scelta">
      <label class="campo-strato" for="strada-cerca">Dove volete andare?</label>
      <input id="strada-cerca" type="search" autocomplete="off" spellcheck="false" placeholder="un luogo, una bottega, una persona" aria-controls="strada-scelte">
      <div id="strada-scelte" class="scelte-strada"></div>
    </div>
    <div id="strada-esito" class="contenuto-modulo" tabindex="-1"></div>
  </div>
</section>

<?php
// onda 4: «Mostratemelo» della guida del pellegrino (guida.php): index.php?guida=<id> apre la carta sul punto della voce
foreach (is_string($_GET['guida'] ?? null) ? (json_decode((string)@file_get_contents(__DIR__ . '/dati/guida.json'), true)['voci'] ?? []) : [] as $v) {
    if ($v['id'] === $_GET['guida']) {
        echo '<script type="application/json" id="voce-guida">', json_encode(['id' => $v['id'], 'titolo' => $v['titolo'], 'punto' => $v['punto']], JSON_HEX_TAG | JSON_UNESCAPED_UNICODE), "</script>\n";
    }
}
?>
<!-- i rotoli dei moduli della F5.4: li riempiono U6.Lune.pannello, U6.Sfera.griglia e U6.Provviste.pannello -->
<section id="pannello-lune" class="rotolo pannello-strumento" aria-labelledby="titolo-lune" hidden>
  <div class="dentro-strumento">
    <h2 id="titolo-lune">Lune e portali</h2>
    <button type="button" class="chiudi-strumento come-link" data-chiudi="pannello-lune">chiudi</button>
    <div id="lune-contenuto" class="contenuto-modulo"></div>
  </div>
</section>
<section id="pannello-sfera" class="rotolo pannello-strumento" aria-labelledby="titolo-sfera" hidden>
  <div class="dentro-strumento">
    <h2 id="titolo-sfera">La Sfera delle Lune</h2>
    <button type="button" class="chiudi-strumento come-link" data-chiudi="pannello-sfera">chiudi</button>
    <div id="sfera-contenuto" class="contenuto-modulo"></div>
  </div>
</section>
<section id="pannello-provviste" class="rotolo pannello-strumento" aria-labelledby="titolo-provviste" hidden>
  <div class="dentro-strumento">
    <h2 id="titolo-provviste">Provviste</h2>
    <button type="button" class="chiudi-strumento come-link" data-chiudi="pannello-provviste">chiudi</button>
    <div id="provviste-contenuto" class="contenuto-modulo"></div>
  </div>
</section>

<dialog id="modulo-nota" aria-labelledby="modulo-titolo">
  <form method="dialog" id="form-nota">
    <h2 id="modulo-titolo">Nuova nota</h2>
    <label>Titolo <input name="titolo" maxlength="120" required></label>
    <label>Testo <textarea name="testo" rows="5" maxlength="4000"></textarea></label>
    <label>Tag <input name="tag" maxlength="300" placeholder="separati da virgole: quest, moonglow" list="tag-noti"></label>
    <label>Colore <select name="colore"><?= $colori ?></select></label>
    <p id="errore-nota" class="errore-modulo" role="alert" hidden></p>
    <!-- Salva e' l'unico pulsante d'invio: Invio in un campo salva, non annulla -->
    <p class="pulsanti">
      <button type="button" value="annulla">Annulla</button>
      <button value="salva" class="salva" id="salva-nota">Salva</button>
    </p>
  </form>
</dialog>

<dialog id="modulo-disegno" aria-labelledby="modulo-disegno-titolo">
  <form method="dialog" id="form-disegno">
    <h2 id="modulo-disegno-titolo">Disegno</h2>
    <label id="campo-scritta" hidden>Scritta <input name="testo" maxlength="200"></label>
    <label>Titolo <input name="titolo" maxlength="120" placeholder="facoltativo: con un titolo o un tag finisce nel Quaderno"></label>
    <label>Tag <input name="tag" maxlength="300" placeholder="separati da virgole" list="tag-noti"></label>
    <label>Colore <select name="colore"><?= $colori ?></select></label>
    <!-- come sopra: Invio preme Salva, mai Elimina -->
    <p class="pulsanti">
      <button type="button" value="elimina" class="pericolo">Elimina</button>
      <button type="button" value="annulla">Annulla</button>
      <button value="salva" class="salva">Salva</button>
    </p>
  </form>
</dialog>
<datalist id="tag-noti"></datalist>

<script src="assets/leaflet/leaflet.js"></script>
<?php piede(array_merge($moduli, $conCompagno ? ['assets/personaggi.js'] : [], ['assets/disegno.js', 'assets/app.js']));
