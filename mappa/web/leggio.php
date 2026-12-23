<?php
// Il leggio (onda 4; sito.md difetto 17 e proposta 7): il compagno di viaggio sul telefono o sul tablet, appoggiato
// accanto allo schermo mentre si gioca. Una pagina sola, pensata per 540x960 in verticale e per il tablet in orizzontale,
// che resta accesa e si aggiorna da se': in alto dove siete, l'ora e il cielo; la carta intorno alla compagnia; i punti
// vita; sotto, i pannelli da scorrere col pollice (che cosa fare, chi e' vicino, le parole da chiedere, le novita', il
// leggio stesso). Si legge soltanto: nessun comando scrive sul server.
// Sul computer si apre come le altre pagine; dal telefono, sulla rete di casa, con ./avvia.sh --rete, attraverso il
// portiere mappa/rete.py, che di tutto il sito lascia passare solo questa pagina, la sua richiesta (api.php?azione=leggio,
// inc/api_leggio.php) e i file che le servono: chi ne aggiunge uno aggiorna STATICI in rete.py e u6_rete_ammesso() in
// inc/sicurezza.php. Per questo la pagina si scrive la testa da se', senza la barra delle sezioni di testata().
require __DIR__ . '/inc/comune.php';

$rete = u6_da_rete();
// i pannelli: chiave => titolo, voce della barra, tessera, colore del pulsante
const PANNELLI = [
    'fare' => ['Che cosa fare', 'Da fare', 691, 'salmone'],
    'vicini' => ['Chi è vicino', 'Vicino', 385, 'magenta'],
    'parole' => ['Le parole da chiedere', 'Parole', 402, 'salmone'],
    'novita' => ['Le novità', 'Novità', 592, 'magenta'],
    'leggio' => ['Il leggio', 'Leggio', 1192, 'blu'],
];
?>
<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#000000">
<meta name="robots" content="noindex">
<link rel="icon" href="<?= con_versione('assets/icona.png') ?>" type="image/png" sizes="32x32">
<title>Leggio · Britannia</title>
<link rel="preload" href="assets/u6/font/u6-pergamena.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/u6/font/u6-narrativa.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="<?= con_versione('assets/css/base.css') ?>">
<link rel="stylesheet" href="<?= con_versione('assets/css/pagine/leggio.css') ?>">
<style><?= variabili_immagini() ?></style>
<script type="application/json" id="u6-immagini"><?= json_encode(immagini(), JSON_HEX_TAG | JSON_UNESCAPED_SLASHES) ?></script>
<?php if (($impostazioni = impostazioni_salvate()) !== null): ?>
<script type="application/json" id="u6-impostazioni"><?= json_encode($impostazioni, JSON_HEX_TAG) ?></script>
<?php endif ?>
<script src="<?= con_versione('assets/comune.js') ?>"></script>
<script type="application/json" id="u6-icone"><?= json_encode((object)icone(), JSON_HEX_TAG) ?></script>
</head>
<body class="leggio" data-stato="attesa">
<h1 class="nascosto">Il leggio</h1>
<header class="testa-leggio" aria-label="Dove siete">
  <p class="luogo" id="luogo">Britannia</p>
  <p class="ora" id="ora"></p>
  <p class="dove" id="dove">Si cerca la compagnia…</p>
  <div class="astri" id="astri" hidden>
    <canvas id="volta" class="volta" width="144" height="20" role="img" aria-label="Il cielo di Britannia"></canvas>
    <span class="due-lune" id="lune"></span>
  </div>
</header>
<section class="carta-leggio" aria-label="La carta intorno a voi">
  <canvas id="carta" role="img" aria-label="La carta intorno a voi"></canvas>
  <div class="nomi-carta" id="nomi-carta" aria-hidden="true"></div>
  <p class="fermo" id="fermo" role="status" hidden></p>
  <div class="ingrandimento">
    <button type="button" class="comando" id="piu" aria-label="Ingrandite la carta"><span class="pulsante segno-piu" data-famiglia="salmone"></span></button>
    <button type="button" class="comando" id="meno" aria-label="Rimpicciolite la carta"><span class="pulsante segno-meno" data-famiglia="salmone"></span></button>
  </div>
</section>
<section class="compagnia-leggio" aria-label="La compagnia"><ul id="compagnia"></ul></section>
<div class="pannelli" id="pannelli">
<?php foreach (PANNELLI as $k => [$titolo]): ?>
  <section class="pannello" id="pannello-<?= $k ?>" data-pannello="<?= $k ?>" aria-labelledby="titolo-<?= $k ?>" tabindex="0">
    <h2 id="titolo-<?= $k ?>"><?= htmlspecialchars($titolo) ?></h2>
<?php if ($k !== 'leggio'): ?>
    <div class="corpo" id="corpo-<?= $k ?>"><p class="vuoto">Un momento…</p></div>
<?php else: ?>
    <div class="corpo">
      <button type="button" class="comando in-riga scelta" id="veglia" aria-pressed="false"><span class="pulsante" data-famiglia="salmone"><?= tessera_html(647) ?></span><span
        class="etichetta">Schermo sempre acceso</span></button>
      <p class="nota-grigia" id="veglia-stato"></p>
      <button type="button" class="comando in-riga scelta" id="lume" aria-pressed="false"><span class="pulsante" data-famiglia="salmone"><?= tessera_html(674) ?></span><span
        class="etichetta">A lume di candela</span></button>
      <button type="button" class="comando in-riga scelta" id="grande" aria-pressed="false"><span class="pulsante" data-famiglia="salmone"><?= tessera_html(403) ?></span><span
        class="etichetta">Più grande</span></button>
      <button type="button" class="comando in-riga scelta" id="intero" aria-pressed="false" hidden><span class="pulsante" data-famiglia="salmone"><?= tessera_html(678) ?></span><span
        class="etichetta">A tutto schermo</span></button>
      <p class="nota-spoiler" id="nota-spoiler"></p>
<?php if ($rete): ?>
      <p class="nota-grigia">Da qui si legge soltanto. Il collegamento è in chiaro: usatelo sulla rete di casa vostra. Per il
        resto del compagno di viaggio c'è il computer.</p>
<?php else: ?>
      <p class="nota-grigia">Per averlo sul telefono o sul tablet, accanto allo schermo, chiudete il gioco e riaprite tutto con
        <code>./avvia.sh --rete</code>: il terminale vi mostra un codice da inquadrare.</p>
      <p><a href="index.php">Tornate alla Mappa</a></p>
<?php endif ?>
    </div>
<?php endif ?>
  </section>
<?php endforeach ?>
</div>
<nav class="voci-leggio" id="voci" aria-label="I pannelli del leggio">
<?php foreach (PANNELLI as $k => [$titolo, $voce, $tessera, $famiglia]): ?>
  <button type="button" class="comando" data-vai="<?= $k ?>" aria-controls="pannello-<?= $k ?>" aria-label="<?= htmlspecialchars($titolo) ?>"><span
    class="pulsante" data-famiglia="<?= $famiglia ?>"><?= tessera_html($tessera) ?></span><span class="etichetta"><?= $voce ?></span><span class="conto" hidden></span></button>
<?php endforeach ?>
</nav>
<button type="button" class="come-link annuncio" id="annuncio" hidden></button>
<p class="nascosto" id="detto" role="status"></p>
<script src="<?= con_versione('assets/cielo.js') ?>"></script>
<script src="<?= con_versione('assets/lune.js') ?>"></script>
<script src="<?= con_versione('assets/leggio.js') ?>"></script>
</body>
</html>
