<?php
// Incantesimi: il libro di magia del gioco (un Cerchio per pagina, PROGETTO_F5.md 5.5) e il ricettario a elenco
// con la ricerca e i filtri; sotto, le sillabe della lingua magica e i reagenti. Il contenuto lo scrive
// assets/incantesimi.js da dati/incantesimi.json.
// F5.6 (proposta 23): la terza vista, «Reagenti», e' il calcolatore: quante volte si puo' lanciare ogni incantesimo
// con i reagenti della compagnia e con quelli del solo incantatore (dallo stato dal vivo: la scheda della compagnia di
// api.php?azione=vivo, che per ogni membro conta i reagenti che porta) e la lista della spesa per N lanci. Nel libro, a destra di ogni
// incantesimo, il numero di lanci dell'incantatore, come nel libro del gioco.
require __DIR__ . '/inc/comune.php';
testata('incantesimi');
?>
<div class="pagina" role="main">
  <div class="pagina-interna">
    <h1>Il ricettario degli incantesimi</h1>
    <p class="nota-grigia">Dal Compendio, con i nomi della versione italiana. Per lanciare un incantesimo servono il libro di magia,
      i reagenti nello zaino e punti magia pari almeno al Cerchio.</p>

    <div class="schede viste" role="tablist" aria-label="Vista">
      <button type="button" role="tab" id="scheda-libro" aria-controls="vista-libro" aria-selected="true">Libro</button>
      <button type="button" role="tab" id="scheda-elenco" aria-controls="vista-elenco" aria-selected="false" tabindex="-1">Elenco</button>
      <button type="button" role="tab" id="scheda-reagenti" aria-controls="vista-reagenti" aria-selected="false" tabindex="-1">Reagenti</button>
    </div>

    <section id="vista-libro" class="vista" role="tabpanel" aria-labelledby="scheda-libro">
      <p class="nota-grigia">Il libro del gioco, un Cerchio per pagina, con i nomi brevi del gioco: il nome intero compare al
        passaggio del puntatore e nella scheda. Si sfoglia con le frecce blu o con i tasti freccia.</p>
      <div class="libro-aperto">
        <div class="libro-colonna">
          <div class="libro rotolo">
            <ol id="libro-righe" class="libro-righe" role="listbox" tabindex="0" aria-label="Incantesimi"></ol>
          </div>
          <div class="libro-piede">
            <p class="libro-frecce">
              <button type="button" id="libro-prec" class="pulsante" data-famiglia="blu" aria-label="Cerchio precedente"
                title="Cerchio precedente"><?= tessera_html(412) ?></button>
              <button type="button" id="libro-succ" class="pulsante" data-famiglia="blu" aria-label="Cerchio seguente"
                title="Cerchio seguente"><?= tessera_html(413) ?></button>
            </p>
            <p id="libro-cerchio" class="libro-cerchio" aria-live="polite"></p>
          </div>
        </div>
        <section id="libro-scheda" class="libro-scheda" aria-label="L'incantesimo scelto"></section>
      </div>
    </section>

    <section id="vista-elenco" class="vista fuori" role="tabpanel" aria-labelledby="scheda-elenco">
      <div class="filtri-incantesimi">
        <input id="cerca-incantesimi" type="search" placeholder="Nome, formula, effetto..." aria-label="Cerca un incantesimo" autocomplete="off">
        <div class="filtro">
          <span id="etichetta-cerchi" class="etichetta-filtro">Cerchio</span>
          <div id="filtro-cerchi" class="scelte" role="group" aria-labelledby="etichetta-cerchi"></div>
        </div>
        <div class="filtro">
          <span id="etichetta-reagenti" class="etichetta-filtro">Reagente</span>
          <div id="filtro-reagenti" class="scelte" role="group" aria-labelledby="etichetta-reagenti"></div>
        </div>
      </div>
      <div id="elenco-incantesimi"></div>
    </section>

    <section id="vista-reagenti" class="vista fuori" role="tabpanel" aria-labelledby="scheda-reagenti">
      <p class="nota-grigia">Quante volte potete lanciare ogni incantesimo con i reagenti che portate: ogni lancio consuma
        uno di ciascun reagente della formula, e il gioco li cerca nello zaino (borse comprese) di chi lancia. È il
        numero che il libro del gioco scrive accanto a ogni incantesimo.</p>
      <div class="comandi-reagenti">
        <div class="filtro">
          <span id="etichetta-fonte" class="etichetta-filtro">Reagenti</span>
          <div id="scelta-fonte" class="scelte" role="group" aria-labelledby="etichetta-fonte">
            <button type="button" data-fonte="vivo" aria-pressed="true">Dal gioco</button><button type="button" data-fonte="mano" aria-pressed="false">A mano</button>
          </div>
        </div>
        <div class="filtro" id="riga-incantatore">
          <label for="incantatore" class="etichetta-filtro">Incantatore</label>
          <select id="incantatore"></select>
        </div>
      </div>
      <p id="stato-reagenti" class="nota-grigia stato-reagenti" role="status"></p>

      <h3 class="titolo-calcolo">La scorta</h3>
      <div class="scorre"><table id="scorta" class="tabella-scheda scorta"></table></div>

      <h3 class="titolo-calcolo">Quante volte</h3>
      <label class="interruttore solo-libro"><input type="checkbox" id="solo-libro"> Solo gli incantesimi che avete nel libro</label>
      <div id="lanci" class="lanci"></div>

      <h2>La lista della spesa</h2>
      <p class="nota-grigia">Scegliete gli incantesimi e quante volte volete lanciarli: la lista dice quanti reagenti
        servono, quanti ne avete e quanti ne mancano.</p>
      <form id="form-spesa" class="form-spesa" autocomplete="off">
        <label class="campo-spesa campo-incantesimo"><span class="etichetta-filtro">Incantesimo</span>
          <select id="spesa-incantesimo" required></select></label>
        <label class="campo-spesa campo-lanci"><span class="etichetta-filtro">Lanci</span>
          <input id="spesa-lanci" type="number" min="1" max="999" step="1" value="10" inputmode="numeric" required></label>
        <button type="submit" class="aggiungi-spesa">Aggiungi</button>
      </form>
      <ul id="lista-spesa" class="lista-spesa"></ul>
      <div class="filtro contro-chi">
        <span id="etichetta-contro" class="etichetta-filtro">«Avete» conta</span>
        <div id="scelta-contro" class="scelte" role="group" aria-labelledby="etichetta-contro">
          <button type="button" data-contro="compagnia" aria-pressed="true">la compagnia</button><button type="button" data-contro="incantatore" aria-pressed="false">chi lancia</button>
        </div>
      </div>
      <div class="scorre"><table id="conto-spesa" class="tabella-scheda conto-spesa"></table></div>
      <p id="punti-spesa" class="nota-grigia punti-spesa"></p>
    </section>

    <h2>Le ventisei sillabe</h2>
    <p class="nota-grigia">Ogni formula è composta da sillabe della lingua magica; conoscerne il senso aiuta a ricordarle.</p>
    <div id="sillabe" class="griglia-sillabe"></div>

    <h2>I reagenti</h2>
    <div id="reagenti" class="griglia-reagenti"></div>
  </div>
</div>
<?php piede(['assets/incantesimi.js']);
