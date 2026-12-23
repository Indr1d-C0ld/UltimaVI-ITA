<?php
// Diario automatico (PROGETTO_F5.md 5.5, "la finestra dei messaggi e il libro"): la cronaca degli eventi di gioco
// nel rotolo, le missioni nei cartigli con l'avanzamento, le statistiche come la scheda del personaggio, il pannello
// delle partite. Il disegno e' in assets/css/pagine/diario.css, il comportamento in assets/diario.js.
// Il titolo ha tabindex -1: ci arriva il fuoco dopo «Apri nel diario» (il pulsante sparisce dal pannello).
// F5.6: nella colonna di destra, sopra le missioni, «Cosa fare adesso» (proposta 18: il prossimo passo di ogni missione
// aperta con l'indizio al livello di spoiler, da dati/indizi.json, e in cima cio' che si puo' fare adesso secondo lo
// stato dal vivo); nella cronaca le righe 'resoconto' sono carte con il resoconto della sessione e i bollettini delle
// battaglie (api.php?azione=resoconto). Sul telefono la colonna di destra si scioglie e «Cosa fare adesso» va in cima.
// Onda 2 (audit del 15/12/2026, assets/diario_extra.js): in cima la voce di taverna di oggi, i traguardi quasi fatti e
// le missioni ferme (api.php?azione=diario_extra); la cronaca in capitoli (per sessione, per giorno di Britannia o senza);
// nelle missioni i passi chiusi da un'altra strada, barrati col loro ricordo.
// Onda 4: «La storia», i capitoli della trama che il cronista ha chiuso (mappa/storia.py, dati/capitoli.json), ciascuno con
// un'epigrafe dal gioco e il racconto di com'e' andata; la cronaca si divide anche per capitoli della storia.
require __DIR__ . '/inc/comune.php';
testata('diario');
?>
<div class="pagina" role="main">
  <div class="pagina-interna">
    <div class="riga-titolo">
      <h1 id="titolo-diario" tabindex="-1">Diario di viaggio</h1>
      <label id="scelta-partita" class="scelta-partita" hidden><span class="etichetta-campo">Partita</span> <select id="partita"></select></label>
    </div>
    <p id="sottotitolo" class="nota-grigia sottotitolo"></p>
    <!-- onda 1, D9: senza nessuna partita, al posto degli otto zeri il cartiglio «Il primo viaggio» (U6.primoViaggio) -->
    <section id="primo-viaggio" class="primo-viaggio cartiglio" aria-labelledby="titolo-primo-viaggio" hidden></section>
    <dl id="statistiche" class="statistiche vellum"></dl>

    <!-- onda 2: lo scrive diario_extra.js; resta nascosto finche' non c'e' niente da dire -->
    <section id="in-cima" class="in-cima" aria-label="Le notizie del giorno" hidden>
      <article class="cartiglio riquadro-cima voce-taverna" aria-labelledby="t-voce">
        <h2 id="t-voce"><?= tessera_html(402) ?> Voce di taverna</h2>
        <div id="voce-taverna"></div>
      </article>
      <article class="cartiglio riquadro-cima quasi-fatti" aria-labelledby="t-quasi">
        <h2 id="t-quasi"><?= tessera_html(527) ?> Quasi fatti</h2>
        <div id="quasi-fatti"></div>
      </article>
      <article class="cartiglio riquadro-cima missioni-ferme" aria-labelledby="t-ferme">
        <h2 id="t-ferme"><?= tessera_html(691) ?> Missioni ferme</h2>
        <div id="missioni-ferme"></div>
      </article>
    </section>

    <!-- onda 4: la storia, dall'ultimo capitolo chiuso; di quelli che mancano la pagina dice solo cio' che il livello di
         spoiler concede (i titoli non partono nemmeno dal server). Nascosta senza una partita o senza dati/capitoli.json -->
    <section id="la-storia" class="la-storia vellum" aria-labelledby="t-storia" hidden>
      <h2 id="t-storia"><?= tessera_html(568) ?> La storia</h2>
      <div id="capitoli-storia"></div>
    </section>

    <details id="pannello-partite" class="scheda pannello-partite">
      <summary><span class="pulsante" data-famiglia="grigio"><?= tessera_html(409) ?></span><span class="titolo-pannello">Partite</span>
        <small id="riassunto-partite" class="riassunto-partite"></small></summary>
      <p class="nota-grigia">Il cronista riconosce una partita dal nome dell'Avatar, dal ritratto e dalle persone che ha
        conosciuto; caratteristiche e primo giorno di gioco li registra soltanto. Se sbaglia, correggetelo da qui: le
        richieste le applica il cronista mentre gira, cioè a gioco aperto, oppure subito con il comando
        <code>python3 mappa/cronista.py --richieste</code>.</p>
      <ul id="elenco-partite" class="elenco-partite"></ul>
      <h3 class="titolo-richieste">Richieste</h3>
      <ol id="richieste-partite" class="richieste-partite"></ol>
    </details>

    <div class="colonne-diario">
      <section class="sezione-cronaca" aria-labelledby="t-cronaca">
        <h2 id="t-cronaca">Cronaca</h2>
        <div id="filtro-eventi" class="filtri" role="group" aria-label="Tipi di evento da mostrare"></div>
        <!-- onda 2: come dividere la cronaca in capitoli (diario_extra.js) -->
        <p id="scelta-capitoli" class="scelta-capitoli nota-grigia" role="group" aria-label="Capitoli della cronaca"></p>
        <!-- onda 3: le righe di un tratto annullato da un caricamento (grigie, o nascoste da qui); c'e' solo se ce ne sono -->
        <p id="scelta-annullate" class="scelta-annullate" hidden></p>
        <!-- la finestra dei messaggi del gioco: pergamena e inchiostro 48. In alto, accanto agli eventi piu' recenti,
             il prompt ">" con l'ankh che gira, che e' la ricerca: si scrive dopo il ">" e l'ankh segue il testo -->
        <div class="rotolo finestra-messaggi">
          <label class="prompt prompt-cerca"><span class="segno-prompt" aria-hidden="true">&gt;</span><input id="cerca-eventi" type="search"
            placeholder="Cerca nella cronaca…" aria-label="Cerca nella cronaca" autocomplete="off" spellcheck="false"><span
            class="ankh-gira" aria-hidden="true"></span></label>
          <!-- onda 1, D18: quanti eventi rispondono alla ricerca, detto quando la scrittura si ferma -->
          <p id="conta-ricerca" class="nascosto" role="status" aria-live="polite"></p>
          <ol id="cronaca" class="cronaca">
            <li class="caricamento"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</li>
          </ol>
        </div>
        <!-- onda 4: cio' che il viaggio ha fatto leggere e sentire sta nella Biblioteca -->
        <p class="nota-grigia alla-biblioteca">Ciò che avete letto e sentito in viaggio sta nella Biblioteca:
          <a href="biblioteca.php#testi">i testi e le collezioni</a>, <a href="biblioteca.php#taccuino">i mantra</a>,
          <a href="biblioteca.php#canzoniere">le canzoni</a>, <a href="biblioteca.php#cronologia">la Cronologia di Britannia</a>.</p>
      </section>

      <div class="colonna-destra">
        <section class="sezione-adesso" aria-labelledby="t-adesso">
          <h2 id="t-adesso">Cosa fare adesso</h2>
          <!-- il livello di spoiler globale (D19, scelto nelle Preferenze) al posto dell'interruttore «Mostra anche i
               passi non ancora compiuti»: diario.js scrive che cosa mostra delle missioni e degli indizi; il pulsante
               resta lo stesso (chiuse le Preferenze, il fuoco torna li') -->
          <p class="nota-grigia livello-spoiler"><span id="livello-spoiler"></span>
            <button type="button" class="come-link" data-apri-preferenze aria-haspopup="dialog">Si cambia nelle Preferenze</button></p>
          <!-- lo scrive diario.js: «Adesso» dallo stato dal vivo (chi e' al suo posto a quest'ora, i luoghi vicini),
               poi il prossimo passo di ogni missione aperta con l'indizio -->
          <div id="adesso" class="vellum pannello-adesso">
            <p class="caricamento"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>
          </div>
        </section>

        <section class="sezione-missioni" aria-labelledby="t-missioni">
          <h2 id="t-missioni">Missioni</h2>
          <div id="missioni" class="missioni"></div>
        </section>
      </div>
    </div>
  </div>
</div>

<dialog id="modulo-partita" aria-labelledby="titolo-modulo-partita">
  <form method="dialog" id="form-partita">
    <h2 id="titolo-modulo-partita"></h2>
    <div id="spiega-modulo-partita" class="spiega-modulo"></div>
    <label id="campo-destinazione" hidden>Unisci alla partita <select name="destinazione"></select></label>
    <p id="errore-partita" class="errore-modulo" role="alert" hidden></p>
    <!-- la conferma e' l'unico pulsante d'invio: Invio conferma, Esc annulla -->
    <p class="pulsanti">
      <button type="button" value="annulla">Annulla</button>
      <button value="conferma" class="primario" id="conferma-partita"></button>
    </p>
  </form>
</dialog>
<div id="avvisi" class="avvisi" aria-live="polite"></div>
<?php piede(['assets/diario_extra.js', 'assets/diario.js']);
