<?php
// Personaggi: l'album dei PNG incontrati (PROGETTO_F5.md 5 bis.1). Ogni figurina e' la vista del ritratto del gioco
// (portrait_view.cpp: il ritratto 56x64 centrato nei 136x96 della vista e il nome sotto, a y 80) sulla pergamena con lo
// smusso grigio; chi non si e' ancora incontrato e' lo sprite rivolto in basso spento in grigio, col nome «???» e la
// citta' in chiaro (con lo spoiler «Tutto» si vede ogni cosa). In cima il bosco e il carro della zingara (WOODS.SHP,
// le due forme affiancate come nell'introduzione) e le barre di completamento. La scheda di un personaggio (agenda,
// primo incontro, missioni, bit di dialogo, appunti, schermate, ritratto personale) e' un dialogo.
// Dati: dati/album.json (strumenti/genera_album.py), dati/personaggi.json, dati/catalogo.json, dati/luoghi.json, e la
// partita da api.php?azione=personaggi (inc/api_personaggi.php). Il comportamento e' in assets/personaggi.js.
// Il dialogo dei ritratti personali e' in assets/ritratti.js (U6.Ritratti): se manca, la pagina fa senza.
// F5.6B: in cima la compagnia di adesso (dallo stato dal vivo), che apre la scheda della compagnia (U6.Compagno, in
// assets/personaggi.js, proposta 19); sotto le barre la scelta fra l'album e la vista «Conversazioni» (il registro
// delle conversazioni, proposta 21: api.php?azione=conversazioni, conversazione, parole).
require __DIR__ . '/inc/comune.php';

// l'Archivio (F5.3) c'e': le schermate si possono mostrare (le miniature le manda api.php?azione=immagine)
$conArchivio = is_file(__DIR__ . '/archivio.php');
$conRitratti = is_file(__DIR__ . '/assets/ritratti.js');

testata('personaggi');
?>
<div class="pagina" role="main">
  <div class="pagina-interna" id="pagina-personaggi"<?= $conArchivio ? ' data-archivio="1"' : '' ?>>
    <!-- onda 3 (sito.md difetto 5): il titolo prima della scena, come nelle altre pagine: a 960x540 la prima schermata era
         tutta bosco -->
    <div class="riga-titolo">
      <h1 id="titolo-personaggi">Personaggi</h1>
      <label id="scelta-partita" class="scelta-partita" hidden><span class="etichetta-campo">Partita</span> <select id="partita"></select></label>
    </div>
    <p id="stato-album" class="nota-grigia stato-album" role="status" aria-live="polite"></p>

    <figure class="bosco">
      <div class="bosco-scena"><img src="assets/u6/scene/woods-00.png" width="320" height="200" alt=""><img
        src="assets/u6/scene/woods-01.png" width="191" height="200" alt=""></div>
      <figcaption class="nascosto">Un sentiero nel bosco, d'estate, porta al carro dai colori vivaci della zingara.</figcaption>
    </figure>

    <!-- la compagnia di adesso (lo stato dal vivo, cielo.js): un clic apre la scheda della compagnia -->
    <section id="compagnia-adesso" class="compagnia-adesso" aria-labelledby="titolo-compagnia-adesso" hidden>
      <h2 id="titolo-compagnia-adesso">La compagnia</h2>
      <ul id="membri-adesso" class="membri-adesso"></ul>
      <p id="nota-compagnia" class="nota-grigia"></p>
    </section>

    <section id="barre" class="barre-album" aria-labelledby="titolo-barre" aria-busy="true">
      <h2 id="titolo-barre">Chi avete conosciuto</h2>
      <p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>
    </section>

    <div id="scelta-vista" class="scelte scelta-vista" role="group" aria-label="Che cosa mostrare">
      <button type="button" data-vista="album" aria-pressed="true" class="attivo">L'album</button>
      <button type="button" data-vista="conversazioni" aria-pressed="false">Conversazioni</button>
    </div>

    <section id="vista-album" class="elenco-album" aria-labelledby="titolo-album">
      <h2 id="titolo-album">L'album</h2>
      <div class="comandi-album">
        <div class="gruppo-comandi"><span class="etichetta-comandi" id="etichetta-ordine">Ordina per</span>
          <div id="scelta-ordine" class="scelte" role="group" aria-labelledby="etichetta-ordine">
            <button type="button" data-ordine="citta" aria-pressed="true" class="attivo">Città</button>
            <button type="button" data-ordine="incontro" aria-pressed="false">Incontro</button>
            <button type="button" data-ordine="nome" aria-pressed="false">Nome</button>
          </div></div>
        <div class="gruppo-comandi"><span class="etichetta-comandi" id="etichetta-mostra">Mostra</span>
          <div id="scelta-mostra" class="scelte" role="group" aria-labelledby="etichetta-mostra">
            <button type="button" data-mostra="tutti" aria-pressed="true" class="attivo">Tutti</button>
            <button type="button" data-mostra="noti" aria-pressed="false">Conosciuti</button>
            <button type="button" data-mostra="ignoti" aria-pressed="false">Da conoscere</button>
          </div></div>
        <!-- compare quando c'e' almeno un ritratto personale acceso (assets/ritratti.js e api.php?azione=ritratti) -->
        <div class="gruppo-comandi" id="gruppo-ritratti" hidden><span class="etichetta-comandi" id="etichetta-ritratti">Ritratti</span>
          <div id="scelta-ritratti" class="scelte" role="group" aria-labelledby="etichetta-ritratti">
            <button type="button" data-ritratti="originali" aria-pressed="true" class="attivo">Originali</button>
            <button type="button" data-ritratti="personali" aria-pressed="false">Personali</button>
          </div></div>
      </div>
      <div class="comandi-album">
        <div class="scelte-in-riga filtri-album">
          <label class="interruttore"><input type="checkbox" id="solo-compagni"> Solo i compagni</label>
          <label class="interruttore" id="riga-da-dirti"><input type="checkbox" id="da-dirti"> Solo chi ha qualcosa da dirvi</label>
          <!-- compare quando il registro delle conversazioni ha almeno una parola letta e mai chiesta -->
          <label class="interruttore" id="riga-mai-chieste" hidden><input type="checkbox" id="mai-chieste"> Solo chi ha parole mai chieste</label>
        </div>
        <label class="cerca-album"><span class="nascosto">Cerca un personaggio</span><input id="cerca-personaggio" type="search"
          placeholder="Cerca un nome o un luogo…" autocomplete="off" spellcheck="false"></label>
      </div>
      <!-- il livello di spoiler globale (D19, scelto nelle Preferenze): personaggi.js scrive che cosa mostra -->
      <p class="nota-grigia livello-spoiler"><span id="livello-spoiler"></span>
        <button type="button" class="come-link" data-apri-preferenze aria-haspopup="dialog">Si cambia nelle Preferenze</button></p>
      <div id="album" class="album" aria-busy="true">
        <p class="caricamento" role="status"><span class="ankh-gira" aria-hidden="true"></span> Un momento…</p>
      </div>
    </section>

    <!-- la vista «Conversazioni»: ogni dialogo della partita come lo si e' letto nel gioco, dal piu' recente, cercabile -->
    <section id="vista-conversazioni" class="registro-conv" aria-labelledby="titolo-conv" hidden>
      <h2 id="titolo-conv">Conversazioni</h2>
      <p class="nota-grigia spiega-conv">Ogni dialogo come l'avete letto nel gioco, dal più recente: un clic sulla riga apre il
        testo. Le parole chiave sono evidenziate; quelle con la sottolineatura doppia non le avete mai chieste a chi ve le ha
        dette.</p>
      <div class="comandi-album">
        <label class="cerca-album"><span class="nascosto">Cerca nelle conversazioni</span><input id="cerca-conv" type="search"
          placeholder="Cerca parole nei dialoghi…" autocomplete="off" spellcheck="false"></label>
        <label class="scelta-partita scelta-png-conv"><span class="etichetta-campo">Con</span> <select id="png-conv"><option value="">tutti</option></select></label>
      </div>
      <p id="stato-conv" class="nota-grigia" role="status" aria-live="polite"></p>
      <ol id="elenco-conv" class="elenco-conv elenco-conv-partita" aria-busy="false"></ol>
      <p class="pulsanti pulsanti-conv"><button type="button" id="altre-conv" hidden>Altre conversazioni</button></p>
    </section>
  </div>
</div>

<dialog id="scheda" class="scheda-personaggio" aria-labelledby="scheda-nome">
  <form method="dialog">
    <div id="scheda-corpo" class="scheda-corpo"></div>
    <p class="pulsanti"><button value="chiudi">Chiudi</button></p>
  </form>
</dialog>
<?php piede(array_merge($conRitratti ? ['assets/ritratti.js'] : [], ['assets/personaggi.js']));
