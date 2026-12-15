<?php
// La «Cronaca dell'Avatar» (PROGETTO_F5.md 6, proposta 13): la pagina stampabile di una partita, o della carriera
// (?partita=0), dagli stessi dati degli Annali (api.php: statistiche, conteggi, record, battaglie, cronaca). La scrive
// assets/cronaca_avatar.js, in un file suo perche' la CSP del sito non ammette script nella pagina; lo stile e' quello
// degli Annali (pagine/statistiche.css, che testata('statistiche') carica), con le regole di stampa di base.css. Come
// negli Annali, una partita giocata prima del registro degli eventi ha le stime e i contatori della F5.2,
// e il piede della pagina dice da dove vengono i numeri.
require __DIR__ . '/inc/comune.php';

// onda 2: le schede dell'epilogo «Che ne e' stato di Britannia» (assets/epilogo.js, assets/css/epilogo.css)
testata('statistiche', '', [con_versione('assets/css/epilogo.css')]);
?>
<div class="pagina" role="main">
  <div class="pagina-interna cronaca-avatar">
    <p class="comandi-cronaca"><a href="statistiche.php">Torna agli Annali</a>
      <button type="button" id="stampa" class="primario">Stampa</button></p>
    <article id="cronaca" class="cronaca-stampa" aria-busy="true" aria-labelledby="titolo-cronaca">
      <h1 id="titolo-cronaca">Cronaca dell'Avatar</h1>
      <p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>
    </article>
  </div>
</div>
<?php piede(['assets/epilogo.js', 'assets/cronaca_avatar.js']);
