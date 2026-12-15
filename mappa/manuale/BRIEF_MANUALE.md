# Brief: traduzione italiana del Compendium e del manuale di Ultima VI

Il sito privato che accompagna la nostra traduzione italiana di Ultima VI avra' una sezione
**Manuale** (testo italiano accanto alla scansione originale) e una sezione **Incantesimi**
(il ricettario: cerchio, formula, reagenti, effetto). Tutti i percorsi sono relativi alla
cartella del progetto.

## Le fonti

- `mappa/manuale/scansioni/p-01.png` ... `p-29.png`: il **Compendium** allegato al gioco,
  scansione a 200 dpi (lettera di Lord British, storia, gargoyle, citta', cittadini, mestieri,
  gilde, bardo e mago, compagnia, viaggi, magia, reagenti, le 26 sillabe, armi e armature,
  bestiario, incantesimi degli otto cerchi, garanzia).
- `mappa/manuale/ocr/p-NN.txt`: una prima lettura OCR, **inaffidabile** (colonne mescolate,
  parole sbagliate, righe perse). Serve solo da aiuto: **il testo vero e' l'immagine**. Guarda
  ogni pagina (lo strumento Read mostra le PNG; se una zona e' piccola ritaglia e ingrandisci con
  PIL in una cartella temporanea tua) e trascrivi fedelmente, riga per riga, senza saltare nulla.
- `src/manuale_ultima6.txt`: il manuale d'uso (menu, schermo, icone dei comandi, tasti),
  estratto da un .doc: le prime righe e le ultime contengono spazzatura del formato Word,
  da ignorare.

## Coerenza con il gioco tradotto (obbligatoria)

- `traduzione/glossario.md`: termini, **nomi italiani degli incantesimi** (tabella), reagenti,
  virtu', luoghi, la parlata dei gargoyle. Usa sempre quei nomi.
- `traduzione/oggetti.po`: nomi italiani di oggetti e **creature** come appaiono in gioco
  (il bestiario deve usare gli stessi: troll, senzatesta, idra, verme putrido...).
- `traduzione/narrazione.po` e `traduzione/scummvm.po` (con `scummvm_extra.po`): scene, comandi, menu e messaggi
  dell'interfaccia italiana (all'epoca di questo brief erano un solo catalogo, `eseguibili.po`)
  (serve soprattutto per il manuale d'uso: nomi delle icone, voci del menu principale).
- `mappa/manuale/quiz_compendio.md`: **le domande della protezione anti-copia** (Lord British)
  e del test di Mariah, con i prefissi italiani che il gioco accetta come risposta. Nel punto
  del Compendium che contiene la risposta, la traduzione DEVE usare una parola che inizi con uno
  di quei prefissi (es. i troll mancano di "resistenza": prefisso `resi`). Segnala nel campo
  `quiz` di quella sezione quale domanda risolve.
- Le formule magiche (An Nox, Vas Flam...) e le sillabe restano in lingua runica originale.

Registro: italiano curato e scorrevole, di sapore antico ma leggibile, coerente con i dialoghi
tradotti (Lord British dà del "voi" all'Avatar... controlla in `traduzione/dialoghi.po` come
parla davvero). Non abbreviare, non riassumere: traduzione completa.

## Cosa produrre

Il file JSON indicato nel tuo compito, UTF-8:

```json
{
  "pagine": [
    {
      "pagina": 7,
      "sezioni": [
        {"titolo_en": "Britain, founded on Compassion", "titolo": "Britain, fondata sulla Compassione",
         "testo_en": "trascrizione inglese fedele, paragrafi separati da una riga vuota",
         "testo": "traduzione italiana, stessi paragrafi",
         "quiz": "facoltativo: quale domanda del quiz trova qui la risposta"}
      ],
      "illustrazioni": "breve descrizione italiana delle figure della pagina, se ci sono"
    }
  ],
  "incantesimi": [
    {"cerchio": 1, "nome_en": "Create Food", "nome": "Crea cibo", "formula": "In Mani Ylem",
     "reagenti_en": ["Garlic", "Ginseng", "Mandrake Root"], "reagenti": ["aglio", "ginseng", "radice di mandragora"],
     "effetto_en": "...", "effetto": "...", "pagina": 23}
  ],
  "sillabe": [{"sillaba": "An", "en": "Negate/Dispel", "it": "Negare/Dissolvere"}],
  "reagenti": [{"nome_en": "Black Pearl", "nome": "perla nera", "testo_en": "...", "testo": "..."}],
  "creature": [{"nome_en": "Troll", "nome": "troll", "testo_en": "...", "testo": "...", "pagina": 28}],
  "dubbi": ["parole illeggibili, scelte di traduzione da verificare"]
}
```

Riempi solo le chiavi che riguardano le tue pagine (le liste strutturate `incantesimi`,
`sillabe`, `reagenti`, `creature` vanno riempite **oltre** al testo delle pagine, non al posto).
Scrivi SOLO il tuo file; non toccare altri file. Alla fine rispondi con un riassunto breve
(pagine fatte, parole illeggibili, dubbi).
