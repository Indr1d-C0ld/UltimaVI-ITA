<?php
// Archivio (PROGETTO_F5.md 5 bis.2 e 6.2, proposte 16 e 27): le schermate scattate giocando (Alt+S),
// che il cronista archivia con archivio.py, e la galleria dei salvataggi (salvataggi.py).
// Schermate: la ricerca e i filtri, la galleria a pellicola per partita e giorno, il visore con la schermata a scala
// intera, la scheda (dove e quando, la Mappa, la compagnia, il diario di quel minuto), l'annotazione con i tag (un
// appunto di tipo 'schermata', come nel Quaderno) e la condivisione con un collegamento pubblico revocabile
// (condivisa.php). Salvataggi: le carte dei salvataggi e il confronto fra due. Il disegno e' in assets/css/pagine/archivio.css, il comportamento in
// assets/archivio.js; tutto viene da api.php (schermate, schermata, immagine, condividi, revoca, salvataggi).
require __DIR__ . '/inc/comune.php';

// i livelli della mappa, come nel Quaderno e nella Mappa
const LIVELLI_ARCHIVIO = ['Superficie', 'Sotterranei 1', 'Sotterranei 2', 'Sotterranei 3', 'Sotterranei 4', 'Terra dei Gargoyle'];
// "Guarda" (403): si cerca come si guarda nel gioco, come nel Quaderno
const TESSERA_CERCA = 403;

testata('archivio');
?>
<div class="pagina" role="main">
  <div class="pagina-interna">
    <h1>Archivio</h1>
    <div class="schede schede-archivio" role="tablist" aria-label="Archivio">
      <button type="button" role="tab" id="scheda-schermate" aria-controls="pannello-schermate" aria-selected="true">Schermate</button>
      <button type="button" role="tab" id="scheda-salvataggi" aria-controls="pannello-salvataggi" aria-selected="false" tabindex="-1">Salvataggi</button>
    </div>

    <section id="pannello-schermate" class="pannello" role="tabpanel" aria-labelledby="scheda-schermate">
      <form id="filtri" class="filtri scheda" role="search" aria-label="Cerca fra le schermate" autocomplete="off">
        <div class="cerca">
          <label for="cerca-schermate" class="pulsante" data-famiglia="salmone" title="Cerca"><?= tessera_html(TESSERA_CERCA) ?></label>
          <input id="cerca-schermate" name="q" type="search" placeholder="Cerca nelle annotazioni, #tag, luoghi…" aria-label="Cerca nelle schermate">
        </div>
        <details id="piu-filtri" class="piu-filtri" open>
        <summary>Filtri</summary>
        <div class="campi-filtri">
          <label class="campo-filtro"><span class="etichetta-campo">Partita</span> <select name="partita"><option value="">Tutte</option></select></label>
          <label class="campo-filtro"><span class="etichetta-campo">Luogo</span> <select name="luogo"><option value="">Ovunque</option></select></label>
          <label class="campo-filtro"><span class="etichetta-campo">Livello</span> <select name="z"><option value="">Tutti</option>
<?php foreach (LIVELLI_ARCHIVIO as $z => $nome): ?>
            <option value="<?= $z ?>" hidden><?= htmlspecialchars($nome) ?></option>
<?php endforeach; ?>
          </select></label>
          <label class="campo-filtro" title="Un compagno che era nella compagnia"><span class="etichetta-campo">Compagno</span> <select name="compagno"><option value="">Chiunque</option></select></label>
          <!-- onda 3 (sito.md difetto 13): campi di testo in stile gioco (giorno/mese/anno), non il calendario del browser -->
          <label class="campo-filtro" title="Giorno/mese/anno della vita reale"><span class="etichetta-campo">Dal giorno</span> <input name="da" inputmode="numeric" placeholder="22/12/2026" maxlength="10"></label>
          <label class="campo-filtro" title="Giorno/mese/anno della vita reale"><span class="etichetta-campo">Al giorno</span> <input name="a" inputmode="numeric" placeholder="22/12/2026" maxlength="10"></label>
          <!-- il periodo di gioco, nella forma della riga di data del gioco (mese-giorno-anno) -->
          <label class="campo-filtro" title="Mese-giorno-anno, come la data del gioco: 7-04-0161 è il 4 luglio 161"><span class="etichetta-campo">In gioco dal</span>
            <input name="gioco_da" inputmode="numeric" placeholder="7-04-0161" pattern="\d{1,2}-\d{1,2}-\d{1,4}" maxlength="10"></label>
          <label class="campo-filtro" title="Mese-giorno-anno, come la data del gioco"><span class="etichetta-campo">In gioco al</span>
            <input name="gioco_a" inputmode="numeric" placeholder="7-09-0161" pattern="\d{1,2}-\d{1,2}-\d{1,4}" maxlength="10"></label>
        </div>
        </details>
        <div id="nuvola-tag" class="nuvola-tag" role="group" aria-label="Tag delle annotazioni" hidden></div>
        <p class="riga-filtri"><span id="conteggio" class="conteggio numero" aria-live="polite"></span>
          <button type="button" id="azzera" class="come-link" hidden>togli i filtri</button></p>
      </form>

      <section id="visore" class="visore" aria-labelledby="titolo-visore" hidden>
        <div class="visore-testa">
          <h2 id="titolo-visore" tabindex="-1"></h2>
          <div class="visore-comandi">
            <button type="button" class="pulsante" data-famiglia="blu" id="precedente" aria-label="Schermata precedente" title="Precedente (freccia a sinistra)"><?= tessera_html(412) ?></button>
            <button type="button" class="pulsante" data-famiglia="blu" id="successiva" aria-label="Schermata successiva" title="Successiva (freccia a destra)"><?= tessera_html(413) ?></button>
            <button type="button" id="chiudi-visore">Chiudi</button>
          </div>
        </div>
        <div class="visore-corpo">
          <!-- il monitor: la schermata a scala intera (archivio.js sceglie il multiplo piu' grande che entra nella
               colonna #monitor; il nero intorno e' largo quanto l'immagine) -->
          <div id="monitor" class="monitor">
            <div class="cornice-monitor">
              <img id="immagine" alt="" decoding="async">
              <p id="scala" class="scala numero"></p>
            </div>
          </div>
          <div class="scheda-schermata vellum">
            <dl id="dati-schermata" class="dati-schermata"></dl>
            <p id="sulla-mappa" class="sulla-mappa" hidden></p>
            <h3>La compagnia</h3>
            <ul id="compagnia" class="compagnia"></ul>
            <h3>Nel diario, in quel minuto</h3>
            <ol id="diario-minuto" class="diario-minuto"></ol>
          </div>
          <!-- sotto il monitor: annotazione e condivisione (un contenitore: affiancate se c'e' posto) -->
          <div class="visore-sotto"><div class="dentro-sotto">
          <section class="annotazione scheda" aria-labelledby="t-annotazione">
            <h3 id="t-annotazione">Annotazione</h3>
            <label class="nascosto" for="nota-testo">Testo dell'annotazione</label>
            <textarea id="nota-testo" rows="4" maxlength="50000" placeholder="Che cosa succede qui? Scrivete pure #tag nel testo."></textarea>
            <label class="campo-riga"><span class="etichetta-campo">Tag</span>
              <input id="nota-tag" maxlength="300" placeholder="separati da virgole" list="tag-noti"></label>
            <p class="piede-nota"><span id="stato-nota" class="stato-nota nota-grigia" role="status"></span>
              <a id="nel-quaderno" href="quaderno.php" hidden>apri nel Quaderno</a></p>
          </section>

          <section class="condividi scheda" aria-labelledby="t-condividi">
            <h3 id="t-condividi">Condividere</h3>
            <div id="avviso-ritratto" class="avviso-ritratto" hidden>
              <p><?= tessera_html(385) ?> <strong id="titolo-ritratto">Qui c'è un vostro ritratto personale.</strong>
                <span id="spiega-ritratto"></span> Condividendola, chiunque abbia il collegamento lo vedrà.</p>
            </div>
            <div id="senza-collegamento">
              <p class="nota-grigia">Un collegamento pubblico mostra solo questa immagine e, se volete, la didascalia: niente
                mappa, niente diario, niente date. Lo potete revocare quando volete.</p>
              <label class="campo-riga"><span class="etichetta-campo">Didascalia</span>
                <input id="didascalia" maxlength="200" placeholder="facoltativa"></label>
              <label class="interruttore"><input type="checkbox" id="con-didascalia"> Mostra la didascalia sotto l'immagine</label>
              <label class="interruttore conferma-ritratto" id="riga-conferma" hidden><input type="checkbox" id="conferma-ritratto">
                <span id="testo-conferma">Lo so: contiene un mio ritratto personale e voglio condividerla lo stesso</span></label>
              <p class="pulsanti"><button type="button" id="crea-collegamento" class="primario">Crea il collegamento</button></p>
            </div>
            <div id="con-collegamento" hidden>
              <label class="campo-riga"><span class="etichetta-campo">Collegamento pubblico</span>
                <input id="collegamento" readonly></label>
              <p class="pulsanti pulsanti-condividi">
                <button type="button" id="copia-collegamento">Copia il collegamento</button>
                <button type="button" id="copia-forum">Copia per il forum</button>
                <button type="button" id="revoca" class="pericolo">Revoca</button>
              </p>
              <details class="cambia-didascalia">
                <summary>Cambia la didascalia</summary>
                <label class="campo-riga"><span class="etichetta-campo">Didascalia</span>
                  <input id="didascalia-attiva" maxlength="200"></label>
                <label class="interruttore"><input type="checkbox" id="con-didascalia-attiva"> Mostra la didascalia sotto l'immagine</label>
                <p class="pulsanti"><button type="button" id="aggiorna-didascalia">Aggiorna</button></p>
              </details>
            </div>
            <p id="stato-condivisione" class="nota-grigia stato-condivisione" role="status"></p>
            <p class="pulsanti pulsanti-scarica"><button type="button" id="scarica" class="salva">Scarica</button></p>
          </section>
          </div></div>
        </div>
      </section>

      <div id="galleria" class="galleria" aria-busy="true">
        <p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>
      </div>
      <nav id="pagine" class="pagine" aria-label="Pagine dell'archivio" hidden></nav>
    </section>

    <section id="pannello-salvataggi" class="pannello" role="tabpanel" aria-labelledby="scheda-salvataggi" hidden>
      <p class="nota-grigia spiega-salvataggi">I salvataggi di ScummVM, che si caricano dal gioco. Scegliete due carte per
        confrontarle.</p>
      <p id="stato-salvataggi" class="nota-grigia" role="status"></p>
      <section id="confronto" class="confronto cartiglio" aria-labelledby="t-confronto" hidden>
        <h2 id="t-confronto">Confronto</h2>
        <div id="tabella-confronto"></div>
        <p class="pulsanti"><button type="button" id="chiudi-confronto">Chiudi il confronto</button></p>
      </section>
      <div id="salvataggi" class="salvataggi" aria-busy="true"></div>
    </section>
  </div>
</div>
<datalist id="tag-noti"></datalist>
<div id="avvisi" class="avvisi" aria-live="polite"></div>
<?php piede(['assets/archivio.js']);
