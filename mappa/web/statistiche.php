<?php
// Statistiche: gli «Annali del viandante» (PROGETTO_F5.md 3). La testata col ritratto dell'Avatar, i tredici riquadri,
// il confronto fra partite con la carriera (3.6) e l'esportazione li scrive assets/statistiche.js, con i grafici di
// assets/grafici.js (U6.Grafici), dai dati del cronista (api.php: statistiche, sessioni, serie, calore, record e, dalla
// F5.6, conteggi, battaglie, bestiario, karma_eventi, confronto, esporta) e da quelli del sito (dati/). Ogni riquadro e'
// un <details> che si disegna quando lo si apre. In cima tre scelte che valgono per tutta la pagina e che il browser
// ricorda: la partita (o la carriera), il periodo (tutto o una sessione) e la lettura (D2a: «la storia», cio' che resta
// dopo i caricamenti, o «tutto il vissuto», anche i tentativi annullati; di serie la storia per uccisioni, oro e
// incantesimi e tutto il vissuto per il tempo e la presenza). I conteggi del registro degli eventi valgono per partita,
// da quando il registro c'e' (api.php registro_di(): la nota in cima lo dice); una partita giocata prima si legge coi
// contatori e le stime della F5.2, e una sessione senza registro, scelta come periodo, non e' misurata («—»). La
// «Cronaca dell'Avatar» stampabile e' cronaca_avatar.php.
require __DIR__ . '/inc/comune.php';

// i tredici riquadri (3.4) e il confronto (3.6): chiave, titolo, tessera, aperto di serie, numero
const RIQUADRI = [
    'occhio' => ['Colpo d\'occhio', 861, true],
    'compagnia' => ['La compagnia', 384, false],
    'tempo' => ['Il tempo', 890, true],
    'viaggi' => ['Viaggi', 614, false],
    'battaglie' => ['Battaglie', 554, false],
    'magia' => ['Magia', 568, false],
    'economia' => ['Economia', 608, false],
    'sapere' => ['Sapere', 402, false],
    'vita' => ['Vita', 656, false],
    'karma' => ['Karma', 592, false],
    'bestiario' => ['Bestiario personale', 694, false],
    'record' => ['Albo dei record', 571, false],
    'codex' => ['Codex del completista', 570, false],
    'confronto' => ['Confronto fra partite e carriera', 409, false],
];
// le tre letture della pagina (D2a): «di serie» sceglie per ogni dato quella di D2a
const LETTURE_PAGINA = ['serie' => 'Di serie', 'storia' => 'La storia', 'vissuto' => 'Tutto il vissuto'];

testata('statistiche');
?>
<div class="pagina" role="main">
  <div class="pagina-interna">
    <h1>Annali del viandante</h1>
    <div class="comandi-annali">
      <div class="scelta-partita">
        <label class="etichetta-partita" for="partita">Partita</label>
        <select id="partita" disabled>
          <option value="">Un momento…</option>
        </select>
      </div>
      <div class="scelta-periodo">
        <label class="etichetta-partita" for="periodo">Periodo</label>
        <select id="periodo" disabled>
          <option value="">Tutto</option>
        </select>
      </div>
      <div class="scelta-lettura">
        <span class="etichetta-partita" id="etichetta-lettura">Lettura</span>
        <div id="lettura" class="scelte" role="group" aria-labelledby="etichetta-lettura">
<?php foreach (LETTURE_PAGINA as $k => $nome): ?>
          <button type="button" data-lettura="<?= $k ?>" aria-pressed="<?= $k === 'serie' ? 'true' : 'false' ?>"<?= $k === 'serie' ? ' class="attivo"' : '' ?>><?= htmlspecialchars($nome) ?></button>
<?php endforeach; ?>
        </div>
      </div>
    </div>
    <p id="spiega-lettura" class="nota-grigia spiega-lettura"></p>
    <p id="stato-annali" class="nota-grigia stato-annali" role="status" aria-live="polite"></p>

    <section id="viandante" class="viandante vellum" aria-labelledby="nome-viandante" aria-busy="true">
      <p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>
    </section>

    <div id="riquadri" class="riquadri">
<?php $n = 0; foreach (RIQUADRI as $k => [$titolo, $tessera, $aperto]): $n++; ?>
      <details class="riquadro scheda<?= $k === 'confronto' ? ' riquadro-confronto' : '' ?>" id="riquadro-<?= $k ?>" data-riquadro="<?= $k ?>"<?= $aperto ? ' open' : '' ?>>
        <summary><span class="riquadro-numero numero" aria-hidden="true"><?= $k === 'confronto' ? '' : $n ?></span><?= tessera_html($tessera) ?><h2><?= htmlspecialchars($titolo) ?></h2></summary>
        <div class="riquadro-corpo"></div>
      </details>
<?php endforeach; ?>
    </div>

    <!-- l'esportazione (PROGETTO_F5.md 6, proposta 13): i numeri della partita scelta (o della carriera) come file, e la
         pagina stampabile; gli indirizzi li completa statistiche.js con la partita -->
    <section class="esporta scheda" id="esporta" aria-labelledby="titolo-esporta">
      <h2 id="titolo-esporta"><?= tessera_html(409) ?> Esporta gli annali</h2>
      <p class="nota-grigia">I numeri della partita scelta in cima (o della carriera), da tenere o da aprire in un foglio di
        calcolo, e la «Cronaca dell'Avatar», da stampare.</p>
      <ul class="voci-esporta">
        <li><a id="esporta-csv" href="api.php?azione=esporta&amp;formato=csv" download>I numeri in CSV</a>
          <span class="nota-grigia">statistiche e conteggi, con le intestazioni in italiano</span></li>
        <li><a id="esporta-json" href="api.php?azione=esporta&amp;formato=json" download>Tutto in JSON</a>
          <span class="nota-grigia">anche sessioni, battaglie, primati, traguardi e passi delle missioni</span></li>
        <li><a id="esporta-cronaca" href="cronaca_avatar.php">La Cronaca dell'Avatar</a>
          <span class="nota-grigia">una pagina da stampare</span></li>
      </ul>
    </section>
  </div>
</div>
<?php piede(['assets/grafici.js', 'assets/statistiche.js']);
