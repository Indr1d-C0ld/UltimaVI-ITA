<?php
// Traguardi: la sala delle medaglie (PROGETTO_F5.md 5.5). Gli achievement li sblocca il cronista mentre si gioca;
// la pagina li disegna con assets/traguardi.js (catalogo in dati/: catalogo.json, traguardi_generali.json e i nuovi
// della F5 in traguardi_nuovi.json, dalla F5.6 tutti e cinque i gruppi; sblocchi, avanzamento delle barre «n/soglia»,
// traguardi di carriera e aiuti della partita, per il segno «con aiuti», da api.php?azione=cronaca_sintesi).
require __DIR__ . '/inc/comune.php';

// le otto rune delle virtu' (oggetti 242-249, tessere 872-879): si accendono quando la runa e' stata nello zaino
// almeno una volta (D15; la memoria 'oggetti' del cronista, che traguardi.js legge da cronaca_sintesi)
const RUNE_VIRTU = [
    242 => [872, 'Runa dell\'Onestà'], 243 => [873, 'Runa della Compassione'], 244 => [874, 'Runa del Valore'],
    245 => [875, 'Runa della Giustizia'], 246 => [876, 'Runa del Sacrificio'], 247 => [877, 'Runa dell\'Onore'],
    248 => [878, 'Runa della Spiritualità'], 249 => [879, 'Runa dell\'Umiltà'],
];

testata('traguardi');
?>
<div class="pagina" role="main">
  <div class="pagina-interna">
    <h1>Traguardi</h1>
    <div class="sala">
      <figure class="avatar-di-pietra">
        <img src="assets/u6/scene/gypsy-199.png" width="320" height="200"
             alt="L'Avatar di pietra, con l'ankh in una mano e il libro nell'altra, si specchia nel lago">
      </figure>
      <div class="sala-riepilogo">
        <div id="riepilogo" class="riepilogo-traguardi"></div>
        <section class="rune-virtu" aria-labelledby="titolo-rune">
          <h2 id="titolo-rune">Le rune delle virtù <span id="conto-rune" class="numero spento"></span></h2>
          <ul id="rune" class="rune">
<?php foreach (RUNE_VIRTU as $obj => [$n, $nome]): ?>
            <li class="runa" data-obj="<?= $obj ?>" data-nome="<?= htmlspecialchars($nome) ?>" title="<?= htmlspecialchars($nome) ?>: non ancora trovata"><?= tessera_html($n) ?><span class="nascosto"><?= htmlspecialchars($nome) ?>: non ancora trovata</span></li>
<?php endforeach; ?>
          </ul>
        </section>
      </div>
    </div>

    <!-- onda 2: «Quasi fatti», i traguardi da sbloccare piu' vicini alla soglia (traguardi.js, quasiFatti) -->
    <section id="quasi-fatti" class="quasi-fatti" aria-labelledby="titolo-quasi" hidden>
      <h2 id="titolo-quasi">Quasi fatti</h2>
      <ol id="lista-quasi" class="lista-quasi"></ol>
    </section>

    <!-- filtri e medaglie: le loro colonne si contano sulla larghezza di questo contenitore (traguardi.css) -->
    <div class="elenco-traguardi">
      <h2 class="nascosto">Elenco dei traguardi</h2>
      <div class="filtri-traguardi">
        <div id="filtro-categorie" class="categorie-traguardi" role="group" aria-label="Categoria"></div>
        <p id="categoria-scelta" class="categoria-scelta" aria-hidden="true"></p>
        <div class="filtri-riga">
          <div id="filtro-stato" class="scelte" role="group" aria-label="Stato">
            <button type="button" data-stato="" class="attivo" aria-pressed="true">Tutti</button>
            <button type="button" data-stato="si" aria-pressed="false">Sbloccati</button>
            <button type="button" data-stato="no" aria-pressed="false">Da sbloccare</button>
          </div>
          <!-- onda 2: la ricerca nel titolo e nella descrizione che si vedono (non in quelle coperte dallo spoiler) -->
          <p class="cerca-traguardi"><label for="cerca-traguardi">Cerca</label>
            <input id="cerca-traguardi" type="search" autocomplete="off" spellcheck="false" placeholder="titolo o descrizione"
              aria-describedby="conta-ricerca"></p>
          <p id="conta-ricerca" class="nota-grigia conta-ricerca" role="status"></p>
        </div>
        <!-- il livello di spoiler globale (D19, scelto nelle Preferenze) al posto dell'interruttore «Rivela i segreti»:
             traguardi.js scrive che cosa nasconde; il pulsante resta lo stesso (chiuse le Preferenze, il fuoco torna li') -->
        <p class="nota-grigia livello-spoiler"><span id="livello-spoiler"></span>
          <button type="button" class="come-link" data-apri-preferenze aria-haspopup="dialog">Si cambia nelle Preferenze</button></p>
      </div>

      <div id="griglia" class="griglia-traguardi">
        <p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>
      </div>
      <!-- quante carte della scelta il livello di spoiler tiene fuori dalla griglia -->
      <p id="celati" class="nota-grigia celati" hidden></p>
    </div>
  </div>
</div>
<div id="avvisi" class="avvisi" aria-live="polite"></div>
<?php piede(['assets/traguardi.js']);
