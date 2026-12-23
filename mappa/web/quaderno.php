<?php
// Quaderno: pagine bianche e catalogo di tutti gli appunti (note sulla mappa, disegni, annotazioni al diario).
// L'aspetto (PROGETTO_F5.md 5.5): il foglio nel rotolo, i tag come sigilli di ceralacca, l'elenco scritto come le
// righe della cronaca con la tessera del tipo, ricerca e filtri come i pulsanti del gioco.
// F5.6 (proposta 13): in fondo al catalogo le tre esportazioni, Markdown, JSON (copia di sicurezza) e GeoJSON.
require __DIR__ . '/inc/comune.php';

// i tipi di appunto con la loro tessera: i filtri qui sotto, e le righe del catalogo (quaderno.js li legge dai
// pulsanti, data-tessera). '' sono tutti: il libro 690; il quaderno e' il calamaio della sezione, la mappa il
// cannocchiale e il diario la pergamena, come nella barra dei comandi; il disegno un quadro (678)
const TIPI_QUADERNO = [
    '' => ['Tutti', 690],
    'quaderno' => ['Quaderno', 689],
    'mappa' => ['Mappa', 693],
    'diario' => ['Diario', 691],
    'disegno' => ['Disegni', 678],
];
// "Guarda" (403): si cerca come si guarda nel gioco
const TESSERA_CERCA = 403;

testata('quaderno');
?>
<div class="pagina pagina-quaderno">
  <aside id="catalogo" class="catalogo" aria-label="Catalogo degli appunti">
    <div class="testa-catalogo">
      <h1 class="nascosto">Quaderno</h1>
      <button id="nuova-pagina" type="button" class="comando in-riga" title="Nuova pagina"><span class="pulsante" data-famiglia="salmone"><?= tessera_html(689) ?></span><span class="etichetta">Nuova pagina</span></button>
    </div>
    <div id="non-salvati" class="scheda non-salvati" role="alert" hidden></div>
    <div class="cerca">
      <label for="cerca-appunti" class="pulsante" data-famiglia="salmone" title="Cerca"><?= tessera_html(TESSERA_CERCA) ?></label>
      <input id="cerca-appunti" type="search" placeholder="Cerca parole, #tag..." aria-label="Cerca negli appunti" autocomplete="off">
    </div>
    <div id="filtro-tipi" class="filtro-tipi" role="group" aria-label="Tipo di appunto">
<?php foreach (TIPI_QUADERNO as $tipo => [$nome, $tessera]): ?>
      <button type="button" class="comando" data-tipo="<?= $tipo ?>" data-tessera="<?= $tessera ?>" title="<?= htmlspecialchars($nome) ?>" aria-pressed="<?= $tipo === '' ? 'true' : 'false' ?>"<?= $tipo === '' ? ' data-scelto' : '' ?>><span class="pulsante" data-famiglia="salmone"><?= tessera_html($tessera) ?></span><span class="etichetta"><?= htmlspecialchars($nome) ?></span></button>
<?php endforeach; ?>
    </div>
    <h2 id="t-tag">Tag</h2>
    <div id="nuvola-tag" class="nuvola-tag" role="group" aria-labelledby="t-tag"></div>
    <h2 id="t-appunti" class="nascosto">Appunti</h2>
    <p class="conteggio"><span id="conteggio" aria-live="polite"></span> <span id="tipo-scelto" class="tipo-scelto"><?= htmlspecialchars(TIPI_QUADERNO[''][0]) ?></span></p>
    <ol id="elenco-appunti" class="elenco-appunti" aria-labelledby="t-appunti"></ol>
    <!-- le esportazioni (PROGETTO_F5.md 6.2, proposta 13): tutto in Markdown da leggere, la copia di sicurezza in JSON
         (appunti, disegni sulla mappa, spunte fatte a mano) e le note della mappa in GeoJSON; quaderno.js le scrive nel
         browser e le scarica, senza passare da un file sul server -->
    <h2 id="t-esporta" class="titolo-esporta">Esporta</h2>
    <p class="pulsanti esporta" role="group" aria-labelledby="t-esporta">
      <button id="esporta" type="button" class="salva" title="Tutti gli appunti in un file Markdown, da leggere o stampare">In Markdown</button>
      <button id="esporta-json" type="button" class="salva" title="Appunti, disegni sulla mappa e spunte fatte a mano in un file JSON: la copia di sicurezza">Copia in JSON</button>
      <button id="esporta-geojson" type="button" class="salva" title="Le note e i disegni della mappa in un file GeoJSON, con le caselle del gioco come coordinate">Mappa in GeoJSON</button>
    </p>
    <p id="esito-esporta" class="nota-grigia esito-esporta" role="status"></p>
  </aside>

  <main id="foglio-area" class="foglio-area">
    <div id="foglio-vuoto" class="foglio-vuoto">
      <img class="illustrazione" src="assets/u6/scene/intro_3-06.png" width="114" height="134" alt="">
      <div class="cartiglio">
        <p>Scegliete un appunto dal catalogo o aprite una <strong>nuova pagina</strong>.</p>
        <p class="nota-grigia">Nel testo: <code># titolo</code>, <code>**grassetto**</code>, <code>*corsivo*</code>,
          <code>- elenco</code>, <code>#tag</code> e <code>[[Titolo di un altro appunto]]</code> per collegarli.</p>
      </div>
    </div>
    <form id="foglio" class="rotolo foglio" hidden autocomplete="off">
      <input name="titolo" class="titolo-foglio" maxlength="120" placeholder="Titolo" aria-label="Titolo">
      <p id="titolo-stampa" class="titolo-stampa"></p>
      <div class="riga-foglio">
        <input name="tag" class="tag-foglio" maxlength="300" placeholder="Tag, separati da virgole" aria-label="Tag" list="tag-noti">
        <select name="colore" class="colore-foglio" aria-label="Colore"></select>
      </div>
      <div class="riga-modo">
        <p id="info-appunto" class="nota-grigia info-appunto"></p>
        <div class="scelte modo" role="group" aria-label="Modo">
          <button type="button" data-modo="scrivi" class="attivo" aria-pressed="true">Scrivi</button>
          <button type="button" data-modo="leggi" aria-pressed="false">Leggi</button>
        </div>
      </div>
      <textarea name="testo" class="testo-foglio" maxlength="50000" aria-label="Testo" placeholder="Scrivete qui…"></textarea>
      <div id="anteprima" class="anteprima" hidden></div>
      <p class="pulsanti piede-foglio">
        <span id="stato-salvataggio" class="stato-salvataggio"></span>
        <button type="button" id="elimina-appunto" class="pericolo">Elimina</button>
      </p>
    </form>
  </main>
</div>
<datalist id="tag-noti"></datalist>
<?php piede(['assets/quaderno.js']);
