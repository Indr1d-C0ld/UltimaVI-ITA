# I generatori delle fasi

Le missioni, gli indizi, i traguardi e le reazioni aggiunti nelle fasi F6.1-F6.5 e nelle onde 2 e 4 citano nel campo
`fonte` le righe dei listati (`mod/converse/`, `src/converse/`) e di `traduzione/dialoghi.po` da cui vengono; le
reazioni portano anche la `battuta` in italiano. Basta ritoccare un dialogo e le righe si spostano. Questi script le
cercano nei file di oggi e le rimettono a posto in `mappa/web/dati/` (`catalogo.json`, `indizi.json`,
`reazioni.json`).

    python3 mappa/strumenti/fasi/tutti.py            # controlla: esce con 1 se una citazione è vecchia
    python3 mappa/strumenti/fasi/tutti.py --scrivi   # le aggiorna
    python3 mappa/strumenti/fasi/prova_fasi.py       # le prove dei generatori, su una copia usa e getta dei dati

Vogliono i listati dell'originale: su un clone nuovo prima `python3 tools/u6it.py extract`, col gioco in `ul6/`.
`tools/collauda.sh` lancia il controllo e le prove; dopo un ritocco ai dialoghi va lanciato `--scrivi`.

**I testi non li toccano.** Titoli, passi, indizi, riassunti, condizioni e livelli di spoiler si correggono a mano nei
JSON: quelli scritti dentro gli script sono la prima stesura e non tornano nel sito. Se una condizione del sito non è
più quella che si legge nei listati gli script avvisano; se una loro voce manca dal sito si fermano senza scrivere.
Una nota «; esclusione: …» in fondo a una fonte resta dov'è. La regola è in `comune.py`.

| Script | Voci |
|---|---|
| `dati_f61.py` | il silenzio di Matt, le rune restituite |
| `dati_f62.py` | le 33 reazioni dei lotti R1-R3 e i loro quattro traguardi |
| `dati_f64.py` | le sei missioni dei fili sciolti, «Fili ricuciti», «Un cuore grande» |
| `dati_f65.py` | le consegne corrette: le fonti di 25 voci |
| `dati_r4.py` | le 15 reazioni del lotto R4 (seconda metà del gioco) |
| `dati_r5.py` | le 9 reazioni del lotto R5 (onda 4: i cinque compagni ai loro santuari, il Cubo, le lenti, l'amuleto, la mongolfiera) |

In `ingressi/` ci sono gli elenchi delle reazioni e dei fili scritti nei dialoghi, con cui gli script si confrontano, e
le cinque voci com'erano prima della F6.1.
