<?php
// Manuale: il Compendio (PROGETTO_F5.md 5.5). I documenti sono libri sullo scaffale, visti di dorso: il Compendio
// tradotto pagina per pagina con la scansione dell'originale, il manuale d'uso, il bestiario, le domande del
// Compendio (il quiz anti-copia), le differenze fra i motori e (F6.6, PROGETTO_F6.md §3.8, D35 a) le botteghe: chi
// vende e chi compra, a che prezzo e a che ore, da dati/botteghe.json. Il testo lo scrive assets/manuale.js.
require __DIR__ . '/inc/comune.php';

// i libri: documento => titolo sul dorso, tessera dell'etichetta, pelle della rilegatura (i colori in manuale.css)
const LIBRI = [
    'compendio' => ['Compendio', 570, 'bruno'],            // il Codex aperto
    'uso' => ["Manuale d'uso", 690, 'rosso'],              // il libro rosso
    'bestiario' => ['Bestiario', 554, 'verde'],            // la spada
    'quiz' => ['Domande del Compendio', 402, 'blu'],       // "Parla": le domande si fanno parlando
    'motori' => ['Differenze fra i motori', 409, 'grigio'], // il dischetto del salvataggio
    'botteghe' => ['Botteghe', 608, 'viola'],              // le monete d'oro
];

testata('manuale');
?>
<div class="pagina pagina-manuale">
  <aside id="indice-manuale" aria-label="Indice del manuale">
    <h2 class="nascosto" id="titolo-libri">I libri</h2>
    <div id="scelta-documento" class="libri" role="tablist" aria-labelledby="titolo-libri" aria-orientation="vertical">
<?php foreach (LIBRI as $doc => [$titolo, $tessera, $pelle]): $primo = $doc === array_key_first(LIBRI); // manuale.js sceglie quello ricordato ?>
      <button type="button" role="tab" class="dorso" id="dorso-<?= $doc ?>" data-doc="<?= $doc ?>" data-pelle="<?= $pelle ?>"
        aria-selected="<?= $primo ? 'true' : 'false' ?>" aria-controls="testo-manuale" tabindex="<?= $primo ? '0' : '-1' ?>"><span class="etichetta-dorso"><?= tessera_html($tessera) ?></span><span
        class="titolo-dorso"><?= htmlspecialchars($titolo) ?></span></button>
<?php endforeach ?>
    </div>
    <input id="cerca-manuale" type="search" placeholder="Cerca nel testo..." aria-label="Cerca nel manuale" autocomplete="off">
    <div class="opzioni-manuale">
      <label class="interruttore nota-grigia"><input type="checkbox" id="mostra-inglese"> Testo inglese a fronte</label>
      <label class="interruttore nota-grigia"><input type="checkbox" id="mostra-scansione" checked> Scansione della pagina</label>
    </div>
    <h2 class="titolo-indice" id="titolo-indice">Indice</h2>
    <button type="button" id="apri-indice" class="apri-indice" aria-expanded="false" aria-controls="voci-indice">Indice</button>
    <ol id="voci-indice" aria-labelledby="titolo-indice"></ol>
  </aside>
  <main id="testo-manuale" tabindex="-1"></main>
</div>
<?php piede(['assets/manuale.js']);
