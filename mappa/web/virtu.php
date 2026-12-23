<?php
// Virtu': il cammino delle virtu' e l'epilogo «Che ne e' stato di Britannia» (onda 2 dell'audit del 15/12/2026,
// RAPPORTO.md «Profondita'» 2 e 7). In cima i due cerchi delle virtu', quello di Britannia (Verita', Amore, Coraggio e le
// otto virtu') e quello dei gargoyle (Controllo, Passione, Diligenza, dal Libro dei Cerchi), che si accendono con cio'
// che la partita ha fatto: missioni, passi, rune, santuari, traguardi e karma di ogni virtu' (dati/virtu.json). Sotto,
// l'epilogo, una scheda per ogni filo della storia chiuso o lasciato (dati/epiloghi.json): si apre solo a finale visto, o
// con lo spoiler «Tutto» come anteprima chiesta. Tutto lo scrive assets/virtu.js (l'epilogo con assets/epilogo.js, che
// usa anche la «Cronaca dell'Avatar») dai dati di api.php?azione=epilogo (inc/api_epilogo.php), sempre secondo il
// livello di spoiler.
require __DIR__ . '/inc/comune.php';

testata('virtu', '', [con_versione('assets/css/epilogo.css')]);
?>
<div class="pagina" role="main">
  <div class="pagina-interna">
    <h1>Il cammino delle virtù</h1>
    <div class="comandi-virtu">
      <div class="scelta-partita" id="scelta-partita" hidden>
        <label class="etichetta-partita" for="partita">Partita</label>
        <select id="partita"></select>
      </div>
      <p class="nota-grigia livello-spoiler"><span id="livello-spoiler"></span>
        <button type="button" class="come-link" data-apri-preferenze aria-haspopup="dialog">Si cambia nelle Preferenze</button></p>
    </div>
    <p id="invito-epilogo" class="invito-epilogo" hidden></p>

    <section class="cammino" aria-labelledby="titolo-cammino" aria-busy="true" id="cammino">
      <h2 id="titolo-cammino" class="nascosto">I cerchi delle virtù</h2>
      <p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>
    </section>

    <section id="epilogo" class="epilogo" aria-labelledby="titolo-epilogo">
      <h2 id="titolo-epilogo">Che ne è stato di Britannia</h2>
      <div id="corpo-epilogo" aria-live="polite"></div>
    </section>
  </div>
</div>
<?php piede(['assets/epilogo.js', 'assets/virtu.js']);
