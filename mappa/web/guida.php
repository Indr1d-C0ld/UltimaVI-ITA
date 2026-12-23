<?php
// La guida del pellegrino (onda 4; campo.md 13-16, contenuti.md 19 e proposta 11): «Il primo giorno a Britannia», le cose
// che servono nella prima ora e che il gioco non dice, senza spoiler, e «Quando vi perdete», tre gradini da salire solo
// finche' servono. Le voci sono in dati/guida.json (ognuna con la sua fonte; genera_strade.py --controlla ne ricontrolla
// oggetti e orari) e le scrive il server: si leggono anche senza JavaScript. «Mostratemelo» apre la Mappa sul punto
// (index.php?guida=<id>), «Come ci arrivo» la strada dalla compagnia (index.php?strada=guida:<id>). I tre gradini li riempie
// assets/guida.js da api.php?azione=smarriti (inc/api_mappa.php), secondo il livello di spoiler.
require __DIR__ . '/inc/comune.php';

$guida = json_decode((string)@file_get_contents(__DIR__ . '/dati/guida.json'), true);
$voci = is_array($guida['voci'] ?? null) ? $guida['voci'] : [];

/** Un capoverso della guida: [U] e' un tasto, {nome} una parola da scrivere nei dialoghi. */
function capoverso(string $t): string
{
    $t = htmlspecialchars($t);
    $t = preg_replace('/\[([A-Za-z0-9]{1,4})\]/', '<kbd>$1</kbd>', $t);
    return preg_replace('/\{([^{}<>]{1,30})\}/u', '<span class="parola-chiave">$1</span>', $t);
}

testata('guida');
?>
<div class="pagina" role="main">
  <div class="pagina-interna">
    <h1>La guida del pellegrino</h1>
<?php if (!empty($guida['epigrafe']['testo'])): ?>
    <blockquote class="epigrafe-guida">«<?= htmlspecialchars($guida['epigrafe']['testo']) ?>»<cite><?= htmlspecialchars($guida['epigrafe']['chi'] ?? '') ?></cite></blockquote>
<?php endif ?>
    <p class="salto-perdete"><a href="#perdete">Siete già in viaggio e non sapete più che cosa fare? Andate a «Quando vi perdete».</a></p>

    <section aria-labelledby="titolo-primo-giorno">
      <h2 id="titolo-primo-giorno">Il primo giorno a Britannia</h2>
      <p class="nota-grigia">Quello che serve nella prima ora, nell'ordine in cui serve. Nessuna voce svela che cosa vi aspetta.</p>
<?php if (!$voci): ?>
      <p class="vuoto">La guida non si è potuta leggere (<code>dati/guida.json</code>).</p>
<?php endif ?>
      <ol class="voci-guida">
<?php foreach ($voci as $i => $v): $id = htmlspecialchars((string)$v['id']); ?>
        <li class="voce-guida" id="<?= $id ?>">
          <span class="segno-guida" aria-hidden="true"><?= tessera_html((int)$v['tessera']) ?></span>
          <div class="corpo-guida">
            <h3><span class="numero-guida"><?= $i + 1 ?>.</span> <?= htmlspecialchars((string)$v['titolo']) ?></h3>
<?php foreach ((array)$v['testo'] as $t): ?>
            <p><?= capoverso((string)$t) ?></p>
<?php endforeach ?>
            <p class="azioni-guida"><a class="mostratemelo" href="index.php?guida=<?= $id ?>" aria-label="Mostratemelo sulla Mappa: <?= htmlspecialchars((string)$v['punto']['nome']) ?>">Mostratemelo</a><?php
    if (!empty($v['meta'])): ?> <a href="index.php?strada=guida:<?= $id ?>" aria-label="Come ci arrivo: <?= htmlspecialchars((string)$v['punto']['nome']) ?>">Come ci arrivo</a><?php endif;
    foreach ((array)($v['rimandi'] ?? []) as $r): ?> <a href="<?= htmlspecialchars((string)$r['href']) ?>"><?= htmlspecialchars((string)$r['testo']) ?></a><?php endforeach ?></p>
          </div>
        </li>
<?php endforeach ?>
      </ol>
    </section>

    <section id="perdete" class="perdete" aria-labelledby="titolo-perdete" tabindex="-1">
      <h2 id="titolo-perdete">Quando vi perdete</h2>
      <p>Tre gradini. Salite solo finché serve: il primo non vi dice niente che non abbiate già sentito.</p>
      <ol class="gradini">
        <li class="gradino">
          <h3>Una domanda</h3>
          <div id="gradino-domanda" aria-busy="true"><p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p></div>
        </li>
        <li class="gradino">
          <h3>Un indizio</h3>
          <div id="gradino-indizio"></div>
        </li>
        <li class="gradino">
          <h3>La strada</h3>
          <div id="gradino-strada"></div>
        </li>
      </ol>
      <noscript><p class="vuoto">Per i tre gradini serve JavaScript: il Diario e i Personaggi dicono le stesse cose.</p></noscript>
    </section>
  </div>
</div>
<?php piede(['assets/guida.js']);
