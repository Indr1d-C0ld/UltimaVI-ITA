# Brief: catalogo di quest, eventi e traguardi di Ultima VI

Stiamo costruendo, accanto alla mappa web di Ultima VI in italiano, un **diario automatico**
(eventi di gioco con data reale e data di gioco, avanzamento della quest principale e delle
secondarie con barre di completamento) e una pagina di **traguardi (achievement)**. Un programma
("cronista") legge ogni secondo lo stato del gioco e deve riconoscere da solo quando un passo
di quest e' compiuto o un traguardo e' sbloccato. Serve quindi un catalogo in cui **ogni passo e
ogni traguardo ha una condizione verificabile sullo stato**, con la fonte precisa.

L'utente vuole una lettura **ESAUSTIVA** delle fonti: leggi per intero ogni file che ti e'
assegnato, dall'inizio alla fine, non a campione. Meglio segnalare un'incertezza che inventare.

## Stato che il cronista vede (solo questo si puo' usare nelle condizioni)

- `flag`: gli 8 bit di flag di dialogo di ogni PNG (0-255). **Bit 0 = "gia' conosciuto"**
  (il motore mostra il nome del PNG se e' acceso). Gli altri bit li usano i dialoghi.
- `oggetto`: oggetti nell'inventario della compagnia (numero oggetto, qualita', quantita').
- `luogo`: posizione dell'Avatar (x, y, z; z = 0 superficie, 1-4 sotterranei, 5 terra dei Gargoyle).
- `karma` (0-99), `compagnia` (numeri attore dei membri), livello/esperienza/PF dei membri,
  `quest_flag` (byte OBJLIST 0x1bf1), `gargoyle` (lingua gargoyle imparata, OBJLIST 0x1c5f),
  ora e data di gioco, veicolo (nave, zattera, mongolfiera).

## Formato dei listati dei dialoghi (`*.u6s`)

Bytecode di CONVERSE.A/B disassemblato. Espressioni in notazione polacca inversa chiuse da `EVAL`;
`d3:N` / `d4:N` sono costanti, `N VAR` una variabile.

- `SIDENT n "Nome"`: numero e nome del PNG che parla. **`d3:235` significa "questo PNG".**
- `SETF npc bit` / `CLEARF npc bit`: accende/spegne il bit di flag `bit` del PNG `npc`.
  Esempio: `SETF d3:235 EVAL d3:6 EVAL` = accende il bit 6 del PNG stesso.
- `npc bit FLAG`: vero se il bit e' acceso. `IF d3:90 d3:5 FLAG EVAL` = se il bit 5 del PNG 90.
- `NEW npc obj qual qty`: crea l'oggetto nell'inventario di `npc` (1 = Avatar).
- `GIVE obj qual da a`: sposta un oggetto da un attore a un altro.
- `DELETE npc obj qual qty`: toglie un oggetto. `obj qual OBJINPARTY` = chi della compagnia lo ha
  (32769 = nessuno). `HASOBJ`, `OBJCOUNT`: controlli sul possesso.
- `ADDKARMA n` / `SUBKARMA n`, `JOIN npc` / `LEAVE npc` (entra/esce dalla compagnia),
  `WORKTYPE npc t` (153 = ostile), `HEAL`, `CURE`, `RESURRECT`.
- `KEYWORDS "a,b"` + `ANSWER` ... `ENDANSWER`: risposte alle parole chiave (contano 4 lettere).
- `TEXT "..."`: testo; `@parola` = parola chiave evidenziata, `$P` = nome del giocatore.

I numeri degli oggetti sono in `scummvm-it/engines/ultima/nuvie/core/u6_objects.h`
(es. rune 242-249, pietra lunare 73, Codex 59, cubo del Vortice 62, sfera delle lune 87).
I PNG (numero, nome, posizione) sono in `mappa/web/dati/personaggi.json`, i luoghi in
`mappa/web/dati/luoghi.json`. Nomi e termini italiani: `traduzione/glossario.md`; le frasi
italiane dei dialoghi sono in `traduzione/dialoghi.po` (per titoli e descrizioni coerenti).

**Dialoghi modificati da noi (F3):** se esiste `mod/converse/<stesso nome>.u6s`, e' quello il
dialogo in gioco: leggi quello (e confrontalo con `src/converse/`, il commento in testa spiega
la modifica). Oggi: A011 Kenneth, A035 Ephemerides, A056 Andrea, A075 Sandy, A090 Michael,
A091 Quenton, B004 Arbeth, B037 Taynith, B055 Amanda, B069 Naxatilor.
Tutti i percorsi sono relativi alla cartella del progetto.

## Cosa produrre

Un file JSON (percorso indicato nel tuo compito), UTF-8, con questa forma:

```json
{
  "fonti_lette": ["A004_Iolo.u6s", "..."],
  "quest": [
    {
      "id": "runa_compassione",
      "titolo": "La Runa della Compassione",
      "tipo": "principale | secondaria",
      "luogo": "Britain",
      "png": [13, 16],
      "sintesi": "una o due frasi in italiano, per chi ha gia' iniziato la quest",
      "passi": [
        {
          "id": "chiede_runa",
          "testo": "frase breve in italiano, da mostrare quando il passo e' compiuto",
          "condizione": {"tipo": "flag", "npc": 13, "bit": 2},
          "fonte": "src/converse/A013_Ariana.u6s:88",
          "certezza": "alta | media | bassa",
          "nota": "facoltativa: dubbi, alternative"
        }
      ]
    }
  ],
  "incontri": [
    {"npc": 13, "nome": "Ariana", "bit_conosciuto": 0, "altri_bit": {"2": "ha chiesto della runa"},
     "fonte": "..."}
  ],
  "traguardi": [
    {"id": "...", "titolo": "...", "descrizione": "...", "segreto": false,
     "condizione": {"tipo": "flag", "npc": 4, "bit": 3}, "fonte": "...", "certezza": "alta"}
  ],
  "dubbi": ["cose non chiare che il revisore deve guardare"]
}
```

Tipi di condizione ammessi:
`{"tipo":"flag","npc":N,"bit":B}`, `{"tipo":"oggetto","obj":N,"qual":Q}` (qual facoltativa),
`{"tipo":"luogo","x":X,"y":Y,"z":Z,"r":R}`, `{"tipo":"karma_min","valore":V}`,
`{"tipo":"compagnia","npc":N}`, `{"tipo":"tutte","di":[...]}`, `{"tipo":"una","di":[...]}`,
`{"tipo":"altro","descrizione":"..."}` (solo se non esprimibile: spiega cosa servirebbe).

Regole:
- **Ogni condizione deve avere la fonte `file:riga`** del punto che la rende vera (il `SETF`,
  il `NEW`/`GIVE`, il `JOIN`...). Niente condizioni dedotte da memoria o da guide esterne.
- Una quest = una catena di passi con un inizio riconoscibile. Includi anche le piccole
  (consegne, favori, indovinelli, prove) se hanno almeno un passo verificabile.
- I traguardi devono essere **tanti e vari** ma veri: incontri notevoli, segreti, battute
  nascoste, scelte morali, curiosita' (es. il menu segreto di Iolo). `segreto: true` per quelli
  da non rivelare prima dello sblocco.
- Testi in italiano naturale, coerenti con il glossario; niente spoiler nel `titolo` delle quest.
- Scrivi SOLO il tuo file JSON (e, se vuoi, un .md accanto con le note). Non toccare altri file.
- Alla fine rispondi con un riassunto breve: quante quest, passi, traguardi, e i dubbi principali.
