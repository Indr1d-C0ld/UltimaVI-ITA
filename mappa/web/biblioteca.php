<?php
// Biblioteca dell'Avatar (onda 2 dell'audit del 15/12/2026, RAPPORTO.md «Profondita'» 9; contenuti.md proposte 5, 10,
// 13): quattro libri sullo scaffale, come nel Manuale. «I testi letti»: i libri, le pergamene, le insegne, le lapidi e i
// quadri del gioco, leggibili qui solo dopo averli letti in gioco; «Taccuino dei mantra»: i mantra delle virtu', le
// sillabe dei tre principi e le parole gargoyle, solo quelli sentiti o letti; «Canzoniere»: le canzoni dei
// personaggi, gli strumenti suonati, le strofe del bardo al bivacco; «Cronologia di Britannia» (onda 4): le ere del
// mondo, coi libri che le raccontano e le voci di chi se le ricorda, solo dopo averli letti o sentite.
// I dati fissi sono in dati/biblioteca.json e dati/cronologia.json (strumenti/genera_biblioteca.py), quelli della
// partita in api.php?azione=biblioteca (inc/api_biblioteca.php, che compone la Cronologia al livello di spoiler
// salvato); il testo lo scrive assets/biblioteca.js, che applica il livello di spoiler al resto.
require __DIR__ . '/inc/comune.php';

// i libri: documento => titolo sul dorso, tessera dell'etichetta, pelle della rilegatura (i colori in biblioteca.css)
const LIBRI_BIBLIOTECA = [
    'testi' => ['I testi letti', 690, 'bruno'],          // il libro
    'taccuino' => ['Taccuino dei mantra', 878, 'blu'],    // la Runa della Spiritualita', che le somma tutte
    'canzoniere' => ['Canzoniere', 697, 'rosso'],          // il liuto
    'cronologia' => ['Cronologia di Britannia', 861, 'verde'],   // la meridiana
];

testata('biblioteca');
?>
<div class="pagina pagina-biblioteca">
  <aside id="indice-biblioteca" aria-label="Indice della biblioteca">
    <h2 class="nascosto" id="titolo-libri">I libri</h2>
    <div id="scelta-libro" class="libri" role="tablist" aria-labelledby="titolo-libri" aria-orientation="vertical">
<?php foreach (LIBRI_BIBLIOTECA as $doc => [$titolo, $tessera, $pelle]): $primo = $doc === array_key_first(LIBRI_BIBLIOTECA); // biblioteca.js sceglie quello ricordato ?>
      <button type="button" role="tab" class="dorso" id="dorso-<?= $doc ?>" data-doc="<?= $doc ?>" data-pelle="<?= $pelle ?>"
        aria-selected="<?= $primo ? 'true' : 'false' ?>" aria-controls="testo-biblioteca" tabindex="<?= $primo ? '0' : '-1' ?>"><span class="etichetta-dorso"><?= tessera_html($tessera) ?></span><span
        class="titolo-dorso"><?= htmlspecialchars($titolo) ?></span></button>
<?php endforeach ?>
    </div>
    <input id="cerca-biblioteca" type="search" placeholder="Cerca nei testi letti..." aria-label="Cerca nella biblioteca" autocomplete="off">
    <fieldset class="ordine-testi" id="ordine-testi">
      <legend class="nota-grigia">Sullo scaffale</legend>
      <label class="interruttore nota-grigia"><input type="radio" name="ordine" value="luogo" checked> per luogo</label>
      <label class="interruttore nota-grigia"><input type="radio" name="ordine" value="tipo"> per tipo</label>
    </fieldset>
    <h2 class="titolo-indice" id="titolo-indice">Indice</h2>
    <button type="button" id="apri-indice" class="apri-indice" aria-expanded="false" aria-controls="voci-indice">Indice</button>
    <ol id="voci-indice" aria-labelledby="titolo-indice"></ol>
  </aside>
  <main id="testo-biblioteca" tabindex="-1" aria-busy="true"><p class="nota-grigia">Si apre la biblioteca…</p></main>
</div>
<?php piede(['assets/biblioteca.js']);
