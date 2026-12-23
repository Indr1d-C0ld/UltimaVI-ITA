#!/usr/bin/env python3
"""Interprete dei listati di conversazione di Ultima VI (.u6s): li esegue in mondi finti.

Un listato di `src/converse/` (o la sua versione modificata in `mod/converse/`, che prevale) viene
letto con `u6conv.py` ed eseguito con le regole dell'interprete di Nuvie
(`scummvm-it/engines/ultima/nuvie/core/converse_interpret.cpp`, d'ora in poi `CI`), in un mondo
finto: compagnia, oro, oggetti (anche dentro una borsa), bit dei personaggi, karma, lavoro del
personaggio (o l'ora, che lo ricava dall'agenda), feriti, avvelenati... Dice che cosa fa il dialogo
senza accendere il gioco: oro pagato e ricevuto, oggetti presi e dati, bit accesi e spenti, karma,
servizi (cure, letto, cavallo), chi entra o esce dalla compagnia, e le righe che nessuna risposta
raggiunge.

Uso dalla riga di comando (dalla radice del progetto):

    python3 tools/u6interp.py B054_Shubin                     # tutti i mondi di prova: il rapporto
    python3 tools/u6interp.py Shubin --mondo base --oggetti 2:417 --risposte drag,y,drag,y   # una conversazione
    python3 tools/u6interp.py A025_Cullen --mondo solo --oro 65 --risposte buy,1,25,n
    python3 tools/u6interp.py A041_Penumbra --karma 10 --bit 41:3 --risposte aura,y
    python3 tools/u6interp.py A015_Anya --originale --oro 1:500,2:0 --borsa 2:88x30 --risposte ale,2,y
    python3 tools/u6interp.py B079_Mole --mondo base --oggetti 1:104 --risposte shov,y,bye --salva-mondo m.json
    python3 tools/u6interp.py B047_Glen --mondo m.json --risposte bye      # la conversazione dopo
    python3 tools/u6interp.py A061_Pridgarm --originale --oggetti 2:64.13,2:64.11 --bit 61:2 --risposte y
    python3 tools/u6interp.py Tiberius --mondo colletta_corpo --risposte y   # il corpo di Shamino con 65 monete
    python3 tools/u6interp.py Tiberius --compagnia 1,2,4 --borsa 2:339.3 --nel-corpo 2:88x400 --risposte y
    python3 tools/u6interp.py --verifica                       # auto-verifica (anche: cd tools; python3 test_u6interp.py)

Il listato si indica col nome del file (`B054_Shubin`, `B054_Shubin.u6s`), con un pezzo del nome
(`Shubin`), col numero del personaggio (`153`) o con un percorso; `--originale` prende quello di
`src/converse/` anche se c'e' la modifica. `--help` elenca tutte le opzioni.

Che cosa e' verificato e che cosa no
------------------------------------
Le regole sono quelle della nostra ScummVM (il motore Nuvie con le nostre correzioni), con i numeri di
riga di `CI` accanto al codice che le riproduce (vedi anche `mappa/manuale/scummvm.json`):
  - parole chiave: la chiave intera dev'essere l'inizio della parola scritta, senza maiuscole
    (`CI:1270-1300`); INDEXOF riduce ogni voce della tabella alle prime quattro lettere (`CI:1434-1473`);
  - GIVE toglie l'oggetto a chi lo da', anche da una borsa, e lo crea comunque per chi riceve
    (`CI:703-720`);
  - NEW di 0 pezzi di un oggetto che si impila non crea nulla, come nel gioco originale (la colletta di
    Fentrissa che non basta rende 0 monete a Shamino, che resta a 0): e' la correzione della F6.8
    (`scummvm-it/.../core/converse_interpret.cpp:526-530` alla F6.8, «fan fix (F6.8)»). Nuvie v2.9.0 ne
    creava uno (`Actor::inventory_new_object` da' a una pila almeno 1: `actors/actor.cpp:835`). Un oggetto
    che non si impila, con 0, ne crea uno;
  - DELETE, OBJINPARTY e GIVE confrontano la qualita' quando non e' 0, come nel gioco originale: e' la
    correzione della D52 (a), dalla F6.5 (`CI:699`, `712`, `1076-1082` e
    `ConverseInterpret::match_quality`, `CI:1639-1656`; `actors/actor.cpp:841-846`). Con 0 trovano
    qualunque qualita' (Tiberius trova col 339/0 il corpo di Shamino, che ha qualita' 3). HASOBJ la
    guardava gia', quando non e' 0 (`CI:991-996`). Per gli oggetti che si impilano non si confronta mai:
    la loro «qualita'» e' il byte alto della quantita' (`core/obj_manager.cpp:1535-1538`), e DELETE con
    qualita' 0 prende anche le 400 monete che hanno quel byte a 1. Fino alla F6.4 ScummVM prendeva il
    primo oggetto di quel numero, di qualunque qualita': un binario di prima della F6.5 non va come
    l'interprete;
  - OBJINPARTY e HASOBJ trovano anche un oggetto dentro una borsa (`actors/actor.cpp:746-764`); OBJCOUNT
    conta e DELETE toglie dalle borse, anche annidate, l'oro e gli oggetti che non si impilano; OBJCOUNT
    conta anche l'oro dentro il corpo che si porta;
  - DELETE prende le pile nell'ordine dell'inventario, e il corpo raccolto sta in testa: l'oro dentro il
    corpo si paga per primo;
  - RESURRECT toglie il corpo anche da una borsa; il contenuto del corpo torna al risorto, che rientra in
    fondo alla compagnia (`actors/actor.cpp:1589-1613`); con la compagnia piena resta fuori.
Il rapporto segnala come avviso i passi in cui il motore fa qualcosa che un listato di solito non vuole:
GIVE di un oggetto che chi lo da' non ha, o ha solo con un'altra qualita' (ScummVM lo crea lo stesso); un
numero d'attore oltre 255, che Nuvie tronca (32769, «nessuno» di OBJINPARTY, diventa 1, l'Avatar); una
variabile chiesta con INPUT e letta dopo un'altra domanda, che Nuvie riscrive con la risposta nuova
(assign_input, `CI:1305-1312`); CANCARRY d3:235; HASOBJ, DELETE, GIVE o OBJINPARTY che chiedono una
qualita' a un pezzo della scorta del PNG di cui la qualita' non si sa (IGNOTA); DELETE che prende l'oro
dentro un corpo (paga il morto, D53); RESURRECT senza un corpo o con la compagnia piena. Altri avvisi
segnalano errori probabili del listato: un DELETE che toglie meno di quanto chiede (l'uovo di Shubin, la
colletta di Peer e Trebor negli originali), un IF dentro un IF (regola 6 della F6; Beh Lem), un ciclo di
oltre 20000 passi senza domande, l'esecuzione che entra in una tabella DATA.
L'aritmetica e' quella di Nuvie, interi senza segno a 32 bit (`converse_value`, `core/converse.h:54`);
il karma si ferma a 99 quando si salva il mondo dopo una conversazione (`core/player.cpp:240-248`).

Il mondo finto
--------------
- Gli scambi cambiano davvero gli inventari della conversazione (oro che cala, pane che arriva,
  portata che si riduce); i pesi sono quelli di `ul6/TILEFLAG` (0x1000), con oro e reagenti a un
  decimo come in Nuvie (`core/obj_manager.cpp:859-872`). La portata (`--portata`) e' il valore che
  `CANCARRY` restituisce all'inizio: (peso massimo - peso portato) x 10.
- Il karma letto dal dialogo (variabile 20) e' quello d'inizio: ADDKARMA cambia il karma del
  giocatore, non la variabile (`core/converse.cpp:235-255`), come nel gioco.
- `NPCNEARBY` dice «nessuno vicino» se non si indicano i vicini (`--vicini`).
- Un personaggio che dorme (lavoro 0x91) nel gioco non parla («No response», `core/events.cpp:603-609`):
  l'interprete lo avvisa ma esegue lo stesso.
- L'ordine dell'inventario, che decide quale pila o quale copia prende DELETE: prima il contenuto del
  corpo, se il corpo sta nell'inventario principale (raccolto per ultimo, quindi in testa:
  `core/obj_manager.cpp:1897-1924`); poi l'inventario principale; poi le borse (e il contenuto di un corpo
  che sta solo in una borsa). A parita' di posto vale l'ordine in cui il mondo li elenca (`--oggetti
  2:64.13,2:64.11`: prima la 13). Nel gioco una pila sciolta puo' stare anche dopo la borsa:
  qui no. Gli oggetti creati vanno in fondo (in ScummVM vanno in testa).
- La scorta del PNG (cio' che porta lui) viene dal salvataggio del pacchetto, `ul6/SAVEGAME` (gli stessi blocchi
  di LZOBJBLK e LZDNGBLK, da cui viene «porta» di personaggi.json): ogni pezzo con la sua qualita' e la sua
  quantita', nell'ordine dell'inventario, il contenuto delle borse come borsa, senza l'oro (scorta_png). Cosi'
  HASOBJ, DELETE e GIVE con una qualita' trovano il pezzo giusto: Peer vende la 149/130 e poi la 149/131, non due
  volte la 130 (provato nel gioco, `mappa/studio/_lavoro/f6/prove/f62/col-motore/esiti/peer_tre_scialuppe_dopo_1`).
  Se il salvataggio non si legge, o se una scorta e' data come numeri, la qualita' e' IGNOTA: risponde a ogni
  qualita' chiesta, con un avviso. Con `--salva-mondo` la scorta che resta passa al mondo dopo, se si parla con lo
  stesso PNG.
- Il corpo (339) ha per qualita' il numero del morto (`--oggetti 2:339.3`, il corpo di Shamino).
  `--nel-corpo 2:88x65` mette 65 monete dentro il corpo che porta Dupre (se non ne porta uno, glielo da'
  nell'inventario principale). RESURRECT toglie il corpo (o il topo di Sherry) a chi lo porta, borse
  comprese (`CI:744-770`); il contenuto va al morto, che rientra in fondo alla compagnia se e' fuori e se
  c'e' posto. Con la qualita' 0 il morto non e' indicato: il contenuto esce e la compagnia non cambia.
  Il contenuto e' di un corpo solo: con due corpi va col primo che si toglie.

La visita
---------
Senza `--risposte` l'interprete prova in ampiezza tutte le risposte: le parole chiave del listato,
le cifre 0-10 per i menu, per le domande libere alcune somme (0-500) e i numeri confrontati nel listato
con la variabile chiesta, i tasti di ASKC; i RAND si provano con ogni esito (con gli estremi se sono
piu' di quattro). Gli stati gia' visti non si rifanno. Le somme oltre 50 si provano solo la prima volta
che si arriva a una domanda (comprare 500 reagenti uno alla volta costa migliaia di passi), e una domanda
numerica visitata piu' di otto volte riceve solo 0, 1 e i suoi numeri (le offerte in serie di Penumbra
moltiplicherebbero gli stati). I mondi di prova sono quelli della ricerca sulle botteghe piu' «compagno»
(gli oggetti li porta solo Dupre), per ogni lavoro che il dialogo nomina, piu' un mondo per ogni bit
(proprio o di un altro personaggio) che il dialogo legge, acceso da solo, uno per lato di ogni soglia del
karma (secondo il confronto: «karma > 40» con 40 e 41, «karma >= 40» con 39 e 40), i mondi con tutti gli
oggetti ma senza il corpo se il dialogo guarda chi porta un cadavere, e quelli per le variabili 16, 21 e 26
e per il PNG nella compagnia se il dialogo le legge (mondi_di_prova). Poi i mondi «dopo» (rapporto,
--passate): ogni insieme di bit letti dal dialogo che un percorso lascia diventa un mondo, la conversazione
successiva, da solo e (se sono bit del solo PNG) unito a ciascun bit altrui letto; cosi' si raggiungono i
premi delle missioni a piu' passi (Quenton: i suoi bit 6 e 7 e il bit 5 di Michael). Per
ogni karma dato si rifa' la visita coi bit accesi in quel percorso: se il karma si raggiunge ancora, il
rapporto dice che si ripete (regola 4 della F6); gli ADDKARMA che nessun mondo raggiunge sono elencati a
parte. Le righe «mai eseguite» sono quelle che nessun percorso
raggiunge in quei mondi, entro i limiti (`--profondita`, `--domande`): vanno lette, non sono per forza
un difetto (un ramo che chiede un personaggio vicino, un cavallo, un mondo non provato).

Compatibilita' con la ricerca sulle botteghe
--------------------------------------------
I nomi `Listing`, `World`, `explore`, `GOLD`, `check_keywords` restano quelli del prototipo
(`mappa/studio/_lavoro/f6/prove/botteghe/interp.py`), con gli stessi eventi, cosi' `estrai.py` e
`misura.py` girano sopra questo modulo (vedi `mappa/studio/_lavoro/f6/prove/interprete/`). `World`
crea un mondo con le convenzioni della ricerca: inventari che non cambiano, pesi finti (`WEIGHT` =
quantita'), `$Y` scritto `[mN]`.
"""
import argparse
import json
import os
import random
import re
import sys
import time
from collections import deque, defaultdict

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)
import u6conv  # noqa: E402

RADICE = os.path.dirname(QUI)
SRC = os.path.join(RADICE, 'src', 'converse')
MOD = os.path.join(RADICE, 'mod', 'converse')
DATI = os.path.join(RADICE, 'mappa', 'web', 'dati')
TILEFLAG = os.path.join(RADICE, 'ul6', 'TILEFLAG')
SAVEGAME_PACCHETTO = os.path.join(RADICE, 'ul6', 'SAVEGAME')     # letto e mai scritto: inventari_pacchetto

OP = u6conv.OPCODES
VALOPS = u6conv.VALOPS
M32 = 0xFFFFFFFF

# oggetti con un significato per il motore (core/u6_objects.h)
ORO = GOLD = 88
CORPO = DEAD_BODY = 339
TOPO = MOUSE = 354
LEGGERI = {88, 65, 66, 67, 68, 69, 70, 71, 72}   # has_reduced_weight, core/obj_manager.cpp:859-872
# is_stackable, core/obj_manager.cpp:562-604 (come W:dati/impilabili.json; la torcia accesa no, qui conta come le altre):
# per questi la «qualita'» e' il byte alto della quantita' (core/obj_manager.cpp:1535-1538) e non si confronta mai
IMPILABILI = frozenset({55, 56, 63, 65, 66, 67, 68, 69, 70, 71, 72, 77, 83, 88, 89, 90, 91, 92, 128, 129, 337})
# dove sta un oggetto: il quarto elemento delle chiavi degli inventari (False e True valgono 0 e 1)
PRINCIPALE, BORSA, NEL_CORPO = 0, 1, 2
IGNOTA = -1      # una qualita' che non si sa (la scorta del PNG senza ul6/SAVEGAME, o data come numeri): vale per
                 # qualunque qualita' chiesta, con un avviso (Run.avvisa_ignota)

PARLANTE = 0xeb          # d3:235, il personaggio che parla (CI:1262-1264)
NESSUNO = 0x8001         # OBJINPARTY senza portatore (CI:1080)
VAR_ULTIMA = 0x25        # U6TALK_VAR__LAST_, core/converse.h:75
VAR_INPUT = 0x23         # $Z
VAR_YSTRING = 0x22       # $Y
COMPAGNIA_MAX = 8

LAVORI = {0x86: 'cammina verso il posto', 0x87: 'guarda a nord', 0x88: 'guarda a est', 0x89: 'guarda a sud',
          0x8a: 'guarda a ovest', 0x8b: 'cammina nord-sud', 0x8c: 'cammina est-ovest', 0x8f: 'gironzola',
          0x90: 'lavora', 0x91: 'dorme', 0x95: 'suona il liuto', 0x96: 'mendica', 0x9b: 'attacca la compagnia'}
DORME = 0x91

SERVIZI = ('heal', 'cure', 'resurrect', 'sleep', 'horse')


def is_print(b):
    return u6conv.is_print(b)


# --- dati del gioco e del sito (letti una volta) ---------------------------------------------------------

_cache = {}


def _carica(chiave, f):
    if chiave not in _cache:
        try:
            _cache[chiave] = f()
        except (OSError, ValueError):
            _cache[chiave] = None
    return _cache[chiave]


def pesi():
    """Peso «grezzo» di ogni oggetto (ul6/TILEFLAG a 0x1000, come ObjManager::load_weight_table)."""
    return _carica('pesi', lambda: open(TILEFLAG, 'rb').read()[0x1000:0x1400])


def nomi_oggetti():
    return _carica('oggetti', lambda: json.load(open(os.path.join(DATI, 'nomi_oggetti.json'), encoding='utf-8'))) or {}


def nome_oggetto(obj, qual=None):
    n = nomi_oggetti().get(str(obj))
    s = n[0] if n else 'oggetto'
    if obj == 58 and qual is not None:
        s = 'incantesimo'
    return '%s (%d%s)' % (s, obj, '' if not qual or qual < 0 else '.%d' % qual)


def nomi_attori():
    """Numero d'attore -> nome, dagli SIDENT dei listati (mod prevale)."""
    def leggi():
        out = {}
        for cart in (SRC, MOD):
            if not os.path.isdir(cart):
                continue
            for f in sorted(os.listdir(cart)):
                if f.endswith('.u6s'):
                    with open(os.path.join(cart, f), encoding='latin-1') as fh:
                        for riga in fh:
                            m = re.match(r'\s+SIDENT (\d+) "(.*)"', riga)
                            if m:
                                out[int(m.group(1))] = m.group(2)
                                break
        return out
    return _carica('attori', leggi) or {}


def nome_attore(n, giocatore='Avatar'):
    if n == 1:
        return giocatore
    return nomi_attori().get(n, 'attore %d' % n)


def agende():
    def leggi():
        return {p['id']: p.get('agenda', []) for p in json.load(open(os.path.join(DATI, 'personaggi.json'), encoding='utf-8'))}
    return _carica('agende', leggi) or {}


def inventari_pacchetto():
    """Gli inventari degli attori nel salvataggio del pacchetto (ul6/SAVEGAME, i blocchi OBJBLK; sono identici a
    LZOBJBLK e LZDNGBLK decompressi, da cui viene «porta» di personaggi.json): {attore: [(oggetto, qualita',
    quantita', dove)]} nell'ordine del file, che e' l'ordine dell'inventario (ObjManager::load_super_chunk,
    core/obj_manager.cpp:153-171, accoda con U6LList::add, misc/u6_list.cpp:60-78). Il record e' quello di loadObj
    (core/obj_manager.cpp:1496-1538); stato & 0x18 (core/obj.h:44-47) = 0x10 nell'inventario, 0x18 impugnato, 0x08
    dentro un contenitore (il padre e' l'indice nel blocco, x + i 6 bit alti di y << 10), e allora l'oggetto e' in
    una borsa del portatore della radice. Per chi si impila la quantita' e' qty + (qualita' << 8) e la qualita' qui
    vale 0, come l'oro del mondo (non si confronta mai: qualita_confrontata); per gli altri la quantita' e' qty, 1 se
    e' 0 (Obj::get_total_qty, core/obj.cpp:278-288). None se il salvataggio non si legge."""
    def leggi():
        out = defaultdict(list)
        nomi = sorted(f for f in os.listdir(SAVEGAME_PACCHETTO) if re.fullmatch(r'OBJBLK[A-H][A-I]', f))
        if len(nomi) != 69:
            raise ValueError('%s: %d blocchi OBJBLK invece di 69' % (SAVEGAME_PACCHETTO, len(nomi)))
        for f in nomi:
            d = open(os.path.join(SAVEGAME_PACCHETTO, f), 'rb').read()
            n = d[0] | d[1] << 8
            radice = []                                      # per ogni oggetto del blocco: (attore, dove) o None
            for i in range(n):
                st, b0, b1, b2, o1, o2, qty, qual = d[2 + 8 * i:10 + 8 * i]
                x = b0 | (b1 & 3) << 8
                obj = o1 | (o2 & 3) << 8
                loc = st & 0x18
                if loc in (0x10, 0x18):
                    radice.append((x, PRINCIPALE))
                elif loc == 0x08:
                    p = x | (b1 >> 2) << 10
                    a = radice[p] if p < i else None
                    radice.append((a[0], BORSA) if a else None)
                else:
                    radice.append(None)
                if radice[-1] is None:
                    continue
                if obj in IMPILABILI:
                    q, quanti = 0, max(qty | qual << 8, 1)
                else:
                    q, quanti = qual, max(qty, 1)
                out[radice[-1][0]].append((obj, q, quanti, radice[-1][1]))
        return dict(out)
    return _carica('inventari_pacchetto', leggi)


def scorta_png(npc):
    """Gli oggetti che il PNG porta nel salvataggio del pacchetto, con la loro qualita': [(oggetto, qualita',
    quantita', dove)], dove PRINCIPALE o BORSA, nell'ordine dell'inventario (inventari_pacchetto). Senza l'oro, che
    il mondo non da' al PNG. Se ul6/SAVEGAME non si legge: «porta» di personaggi.json, che non ha la qualita' (il suo
    campo 'q' e' la quantita' degli oggetti che si impilano), quindi IGNOTA (e un avviso quando un dialogo la
    chiede)."""
    inv = inventari_pacchetto()
    if inv is not None:
        return [v for v in inv.get(npc, []) if v[0] != ORO]

    def leggi():
        return {p['id']: [(o['o'], IGNOTA, o.get('q') or 1, PRINCIPALE) for o in p.get('porta', [])]
                for p in json.load(open(os.path.join(DATI, 'personaggi.json'), encoding='utf-8'))}
    return [v for v in (_carica('scorte', leggi) or {}).get(npc, []) if v[0] != ORO]


def lavoro_da_agenda(npc, ora, giorno=None):
    """Il lavoro del personaggio all'ora data, dall'agenda di personaggi.json ([ora, giorno, lavoro, x, y, z]).

    Senza giorno vale la regola di Nuvie: l'ultima voce con ora <= ora, girando oltre la mezzanotte, senza
    guardare il giorno (actors/actor.cpp:1270-1288). Col giorno (1-7) vale quella del gioco originale, che la
    nostra ScummVM segue dalla F6.7 (D40a, Actor::getScheduleDayPos; PROGETTO_F6.md §3.8): a ogni cambio d'ora contano le voci di quell'ora con giorno 0 o di quel giorno;
    se non ce n'e' nessuna il personaggio tiene il lavoro che aveva. Si cammina all'indietro fino a trovarne una.
    Non conta il tempo del tragitto (0x86 finche' non arriva). Restituisce (lavoro, voce) o (None, None).
    """
    ag = agende().get(npc) or []
    if not ag:
        return None, None
    if giorno is None:
        voci = sorted(ag, key=lambda a: a[0])
        scelta = None
        for v in voci:
            if v[0] <= ora:
                scelta = v
        if scelta is None:
            scelta = voci[-1]
        return scelta[2], scelta
    h, g = ora, giorno
    for _ in range(7 * 24 + 1):
        voci = [a for a in ag if a[0] == h and a[1] in (0, g)]
        if voci:
            return voci[-1][2], voci[-1]
        h -= 1
        if h < 0:
            h = 23
            g = 7 if g == 1 else g - 1
    return None, None


# --- il listato -------------------------------------------------------------------------------------------

def trova_listato(nome, originale=False):
    """Percorso del listato: file esistente, nome (con o senza .u6s), pezzo del nome o numero del PNG."""
    if os.path.isfile(nome):
        return nome
    base = nome[:-4] if nome.endswith('.u6s') else nome
    cartelle = [SRC] if originale else [MOD, SRC]
    for c in cartelle:
        p = os.path.join(c, base + '.u6s')
        if os.path.isfile(p):
            return p
    tutti = sorted(f[:-4] for f in os.listdir(SRC) if f.endswith('.u6s'))
    if base.isdigit():
        n = int(base)
        trovati = []
        for f in tutti:
            with open(os.path.join(SRC, f + '.u6s'), encoding='latin-1') as fh:
                for riga in fh:
                    m = re.match(r'\s+SIDENT (\d+) ', riga)
                    if m:
                        if int(m.group(1)) == n:
                            trovati.append(f)
                        break
    else:
        trovati = [f for f in tutti if base.lower() in f.lower()]
    if len(trovati) != 1:
        raise SystemExit('listato %r: %s' % (nome, 'nessuno' if not trovati else 'ambiguo: ' + ', '.join(trovati)))
    return trova_listato(trovati[0], originale)


class Listato:
    """Un listato: token di u6conv, riga di ogni token, byte assemblati (per le tabelle DATA) e indirizzi."""

    def __init__(self, path=None, testo=None):
        if testo is None:
            with open(path, encoding='latin-1') as f:
                testo = f.read()
        self.path = path or '<testo>'
        self.mod = bool(path) and os.path.abspath(path).startswith(os.path.abspath(MOD) + os.sep)
        self.script = u6conv.from_listing(testo)
        self.toks = self.script.toks
        # riga di ogni token: from_listing ne crea uno per riga non vuota, non commento, non etichetta
        self.line = []
        for ln, riga in enumerate(testo.splitlines(), 1):
            s = riga.strip()
            if not s or s.startswith(';') or (s.endswith(':') and ' ' not in s):
                continue
            self.line.append(ln)
        assert len(self.line) == len(self.toks), self.path
        self.bytes = u6conv.assemble(self.script)
        addr, p = [], 0
        for t in self.toks:
            addr.append(p)
            p += u6conv._tok_size(t)
        addr.append(p)
        self.addr = addr
        self.npc, self.name = self.script.npc
        # parole chiave candidate (tutte le chiavi delle KEYWORDS) e stringhe delle tabelle (per INDEXOF)
        kws = []
        for t in self.toks:
            if t.kind == 'textstmt' and t.op == OP['KEYWORDS']:
                for k in t.data.decode('latin-1').split(','):
                    if k and k != '*' and k not in kws:
                        kws.append(k)
        self.keywords = kws
        tabs = []
        for t in self.toks:
            if t.kind == 'data':
                for s in t.data.split(b'\x00'):
                    s = s.rstrip(b'\xb8')
                    if len(s) >= 2 and all(is_print(c) for c in s):
                        w = s.decode('latin-1')
                        if w not in tabs and w not in kws:
                            tabs.append(w)
        usa_indexof = any(t.kind == 'stmt' and any(v.kind == 'raw' and v.value == OP['INDEXOF'] for v in t.vals)
                          for t in self.toks)
        self.table_strings = tabs if usa_indexof else []
        # costanti confrontate con la variabile 32 (il lavoro del PNG), e con le altre variabili
        self.work_consts = set()
        numeri = {}
        soglie = {}          # variabile -> i valori ai due lati di ogni confronto con una costante
        confronti = {OP[x] for x in ('GT', 'GE', 'LT', 'LE', 'EQ', 'NE')}
        # «VAR OP c» con OP girato per «c VAR OP» (c > v e' v < c); i lati: v > c cambia fra c e c+1, v >= c fra c-1 e c
        girato = {OP['GT']: OP['LT'], OP['GE']: OP['LE'], OP['LT']: OP['GT'], OP['LE']: OP['GE'],
                  OP['EQ']: OP['EQ'], OP['NE']: OP['NE']}
        lati = {OP['GT']: (0, 1), OP['LE']: (0, 1), OP['GE']: (-1, 0), OP['LT']: (-1, 0),
                OP['EQ']: (-1, 0, 1), OP['NE']: (-1, 0, 1)}
        for t in self.toks:
            if t.kind != 'stmt':
                continue
            vals = t.vals
            for i in range(len(vals) - 2):
                if (vals[i].kind == 'raw' and vals[i].value == 32 and vals[i + 1].kind == 'raw'
                        and vals[i + 1].value == OP['VAR'] and vals[i + 2].kind in ('d3', 'd4')):
                    self.work_consts.add(vals[i + 2].value)
            # «n VAR c CMP» e «c n VAR CMP»: i numeri attorno a c sono le risposte interessanti per la variabile n
            for i in range(1, len(vals) - 3):
                a, b, c, d = vals[i:i + 4]
                if not (d.kind == 'raw' and d.value in confronti):
                    continue
                if a.kind == 'raw' and b.kind == 'raw' and b.value == OP['VAR'] and c.kind in ('d3', 'd4') and c.loc is None:
                    n, k, cmp = a.value, c.value, d.value
                elif a.kind in ('d3', 'd4') and a.loc is None and b.kind == 'raw' and c.kind == 'raw' and c.value == OP['VAR']:
                    n, k, cmp = b.value, a.value, girato[d.value]
                else:
                    continue
                numeri.setdefault(n, set()).update((max(k - 1, 0), k, k + 1))
                soglie.setdefault(n, set()).update(k + x for x in lati[cmp])
        self.numeri_var = numeri
        self.numeri = sorted(set().union(*numeri.values())) if numeri else []
        self.legge_karma = any(t.kind == 'stmt' and _usa_var(t, 20) for t in self.toks)
        # il karma ai due lati di ogni soglia, secondo il confronto: «karma > 40» si prova con 40 e 41, «karma >= 40»
        # con 39 e 40, «karma == 40» con 39, 40 e 41
        self.soglie_karma = sorted(v for v in soglie.get(20, ()) if 0 <= v <= 99)
        self.bit_propri_letti = set()
        self.bit_altrui_letti = set()       # (attore, bit) di altri personaggi letti con FLAG
        self.flag_dinamici = False          # un FLAG con attore o bit calcolati (Iolo, righe 187 e 200)
        for t in self.toks:
            if t.kind != 'stmt':
                continue
            vals = t.vals
            for i in range(1, len(vals)):
                if not (vals[i].kind == 'raw' and vals[i].value == OP['FLAG']):
                    continue
                a, b = (vals[i - 2], vals[i - 1]) if i >= 3 else (None, None)
                if a is not None and a.kind in ('d3', 'd4') and b.kind in ('d3', 'd4', 'raw') and b.value <= 7:
                    if a.value in (PARLANTE, self.npc):
                        self.bit_propri_letti.add(b.value)
                    else:
                        self.bit_altrui_letti.add((a.value, b.value))
                else:
                    self.flag_dinamici = True
        self.legge = {n for n in (0x10, 0x15, 0x1a) if any(t.kind == 'stmt' and _usa_var(t, n) for t in self.toks)}
        self.chiede_se_in_compagnia = any(
            t.kind == 'stmt' and any(t.vals[i].kind in ('d3', 'd4') and t.vals[i].value in (PARLANTE, self.npc)
                                     and t.vals[i + 1].kind == 'raw' and t.vals[i + 1].value == OP['INPARTY']
                                     for i in range(1, len(t.vals) - 1)) for t in self.toks)
        self.guarda_corpo = any(t.kind == 'stmt' and any(v.kind in ('d3', 'd4') and v.value == CORPO for v in t.vals)
                                for t in self.toks)
        self.usa_cancarry = any(t.kind == 'stmt' and any(v.kind == 'raw' and v.value == OP['CANCARRY'] for v in t.vals)
                                for t in self.toks)
        # per ogni token, il primo da li' in poi che apre, chiude o capovolge una cornice (IF ELSE ENDIF KEYWORDS
        # ENDANSWER): in una cornice che non gira tutto il resto non ha effetto (CI:254-268)
        cornici = {OP['IF'], OP['ENDIF'], OP['ELSE'], OP['KEYWORDS'], OP['ENDANSWER']}
        self.salto = [0] * len(self.toks)
        prossimo = len(self.toks)
        for k in range(len(self.toks) - 1, -1, -1):
            t = self.toks[k]
            if t.kind in ('stmt', 'textstmt') and t.op in cornici:
                prossimo = k
            self.salto[k] = prossimo

    @property
    def nome_file(self):
        return os.path.basename(self.path)[:-4] if self.path.endswith('.u6s') else self.path

    def riga(self, k):
        return self.line[min(k, len(self.line) - 1)] if self.line else 0

    # tabelle DATA lette sui byte, come Nuvie (anche quando l'indice va oltre la tabella)
    def db_integer(self, loc, i):           # CI:1391-1408
        p = loc + 2 * i
        if p + 1 >= len(self.bytes):
            return 0
        return self.bytes[p] | (self.bytes[p + 1] << 8)

    def db_string(self, loc, i):            # CI:1360-1385
        b = self.bytes
        p, e = loc, 0
        while e < i:
            e += 1
            if p >= len(b) or b[p] == 0xb8:
                return None
            while p < len(b) and is_print(b[p]):
                p += 1
            p += 1
        if p >= len(b):
            return None
        out = bytearray([b[p]])
        p += 1
        while p < len(b) and is_print(b[p]):
            out.append(b[p])
            p += 1
        return out.decode('latin-1')

    def find_db_string(self, loc, s):   # CI:1434-1473: ogni voce ridotta a 4 lettere
        b = self.bytes
        p, i = loc, 0
        while p < len(b) and b[p] != 0xb8:
            if is_print(b[p]):
                q = p
                while q < len(b) and is_print(b[q]):
                    q += 1
                item = b[p:q].decode('latin-1')[:4]
                p = q + 1
                if check_keywords(item, s):
                    return i
            else:
                p += 1
            i += 1
        return i


Listing = Listato


def _usa_var(t, n):
    vals = t.vals
    return any(vals[i].kind == 'raw' and vals[i].value == n and vals[i + 1].kind == 'raw'
               and vals[i + 1].value == OP['VAR'] for i in range(1, len(vals) - 1))


def check_keywords(keystr, instr):
    """Una lista di chiavi separate da virgole contro quello che ha scritto il giocatore (CI:1270-1300): la chiave
    intera dev'essere l'inizio della parola, senza maiuscole."""
    if keystr == '*':
        return True
    low = instr.lower()
    for k in keystr.split(','):
        k = k.lower()
        if k == low[:len(k)]:
            return True
    return False


# --- il mondo finto ---------------------------------------------------------------------------------------

class Mondo:
    """Il mondo in cui gira una conversazione. Quello che la conversazione cambia sta nello Stato.

    compagnia   numeri d'attore, l'Avatar (1) per primo
    oro         monete nell'inventario principale: un numero per tutti o {attore: monete}
    oggetti     [(attore, oggetto, qualita', quantita')] nell'inventario principale, in quest'ordine
    borse       come oggetti, ma dentro una borsa (o uno zaino)
    nel_corpo   come oggetti, ma dentro il corpo (339) che l'attore porta; se non ne porta uno, il mondo gliene
                da' uno, con qualita' 0, nell'inventario principale
    tutto       ogni membro ha 50 pezzi di ogni oggetto, di ogni qualita' (per vendere, per la ricerca)
    tranne      oggetti esclusi da «tutto» (il corpo e il topo: con un corpo Glen e Mole parlano d'altro)
    chi_tutto   chi ha «tutto»: se None tutta la compagnia, altrimenti questi attori (un compagno che porta)
    scorta      oggetti portati dal PNG: [(oggetto, qualita', quantita'[, dove])], come li da' scorta_png (dal
                salvataggio del pacchetto); un numero solo vale un pezzo di qualita' IGNOTA (la ricerca sulle botteghe).
                L'oro resta fuori
    bit         {attore: byte dei bit di dialogo}; se manca un attore valgono bit_propri (il PNG) o bit_altri
    karma, missione (variabile 26, 0 = «non sei in missione»), sesso (0 uomo, 1 donna), gargoyle (0/1), pf
    lavoro      variabile 32; se None si ricava da ora (e giorno) con l'agenda, altrimenti 144 (lavora)
    portata     valore iniziale di CANCARRY per tutti o {attore: valore}
    feriti, avvelenati   True (tutti), False (nessuno) o un insieme di attori
    a_cavallo, vicini    insiemi di attori (HORSED, NPCNEARBY)
    muta        se False gli scambi si registrano ma non cambiano inventari e compagnia (stati finiti)
    pesi_veri   se False WEIGHT vale la quantita' (il peso finto della ricerca)
    """

    def __init__(self, npc=None, compagnia=(1, 2), oro=5000, oggetti=(), borse=(), tutto=False, tranne=(), chi_tutto=None,
                 scorta=(), nel_corpo=(),
                 bit=None, bit_propri=0, bit_altri=0, karma=75, lavoro=None, ora=None, giorno=None, missione=1,
                 portata=250, feriti=True, avvelenati=True, a_cavallo=(), vicini=(), gargoyle=0, sesso=0, pf=30,
                 giocatore='Avatar', muta=True, pesi_veri=True, nome=None, ricerca=False):
        self.npc = npc
        self.compagnia = tuple(compagnia)
        self.oro = dict(oro) if isinstance(oro, dict) else {a: oro for a in self.compagnia}
        self.tutto = tutto
        self.tranne = frozenset(tranne)
        self.chi_tutto = None if chi_tutto is None else frozenset(chi_tutto)
        base = defaultdict(int)
        for a, n in self.oro.items():
            if n:
                base[(a, ORO, 0, False)] += n
        for borsa, elenco in ((False, oggetti), (True, borse)):
            for a, o, q, n in elenco:
                base[(a, o, q, borsa)] += n
        for a, o, q, n in nel_corpo:
            ha_corpo = (any(k[0] == a and k[1] == CORPO and k[3] != NEL_CORPO and v > 0 for k, v in base.items())
                        or (tutto and CORPO not in self.tranne and a in self.compagnia
                            and (self.chi_tutto is None or a in self.chi_tutto)))
            if not ha_corpo:
                base[(a, CORPO, 0, PRINCIPALE)] += 1
            base[(a, o, q, NEL_CORPO)] += n
        # la scorta del PNG: {(png, oggetto, qualita', dove): quantita'}, nell'ordine dato (quello dell'inventario)
        self.scorta = {}
        for v in scorta:
            t = (v,) if isinstance(v, int) else tuple(v)
            t = t + (IGNOTA, 1, PRINCIPALE)[len(t) - 1:]
            o, q, n, b = t[:4]
            if o != ORO and n > 0:
                k = (npc, o, q, b)
                self.scorta[k] = self.scorta.get(k, 0) + n
        self.base = dict(base)
        self.bit = dict(bit or {})
        self.bit_propri = bit_propri
        self.bit_altri = bit_altri
        self.karma = karma
        self.ora, self.giorno = ora, giorno
        self.voce_agenda = None
        if lavoro is None and ora is not None and npc is not None:
            lavoro, self.voce_agenda = lavoro_da_agenda(npc, ora, giorno)
        self.lavoro = 144 if lavoro is None else lavoro
        self.missione = missione
        self.portata = dict(portata) if isinstance(portata, dict) else portata
        self.feriti = feriti
        self.avvelenati = avvelenati
        self.a_cavallo = set(a_cavallo)
        self.vicini = set(vicini)
        self.gargoyle = gargoyle
        self.sesso = sesso
        self.pf = pf
        self.giocatore = giocatore
        self.muta = muta
        self.pesi_veri = pesi_veri and pesi() is not None
        self.nome = nome or 'mondo'
        self.ricerca = ricerca

    # compatibilita' con il prototipo
    @property
    def party(self):
        return list(self.compagnia)

    @property
    def gold(self):
        return self.oro

    @property
    def worktype(self):
        return self.lavoro

    def label(self):
        return self.descrivi()

    def bit_di(self, attore):
        if attore in self.bit:
            return self.bit[attore]
        return self.bit_propri if attore == self.npc else self.bit_altri

    def portata_di(self, attore):
        if isinstance(self.portata, dict):
            return self.portata.get(attore, 250)
        return self.portata

    def ferito(self, attore):
        return self.feriti if isinstance(self.feriti, bool) else attore in self.feriti

    def avvelenato(self, attore):
        return self.avvelenati if isinstance(self.avvelenati, bool) else attore in self.avvelenati

    def descrivi(self):
        p = ['compagnia %s' % ','.join(map(str, self.compagnia))]
        oro = sorted(set(self.oro.values()))
        p.append('oro %s' % '/'.join(map(str, oro)) if len(oro) == 1 else
                 'oro ' + ','.join('%d:%d' % kv for kv in sorted(self.oro.items())))
        if self.tutto:
            p.append('tutti gli oggetti' + (' tranne ' + ','.join(map(str, sorted(self.tranne))) if self.tranne else '')
                     + (' solo a ' + ','.join(map(str, sorted(self.chi_tutto))) if self.chi_tutto is not None else ''))
        extra = [k for k in self.base if k[1] != ORO or k[3]]          # nell'ordine del mondo, che conta (_voci)
        if extra:
            p.append('oggetti ' + ','.join('%d:%d%s%s%s' % (a, o, '.%d' % q if q else '',
                                                             'x%d' % self.base[(a, o, q, b)] if self.base[(a, o, q, b)] != 1 else '',
                                                             {BORSA: ' in borsa', NEL_CORPO: ' nel corpo'}.get(b, ''))
                                           for a, o, q, b in extra))
        if self.bit:
            p.append('bit ' + ','.join('%d:%s' % (a, _bits(v)) for a, v in sorted(self.bit.items())))
        if self.bit_propri:
            p.append('bit propri %02x' % self.bit_propri)
        if self.bit_altri:
            p.append('bit altri %02x' % self.bit_altri)
        p.append('karma %d' % self.karma)
        p.append('lavoro %d%s' % (self.lavoro, ' (%s)' % LAVORI[self.lavoro] if self.lavoro in LAVORI else ''))
        if self.ora is not None:
            p.append('ore %d%s' % (self.ora, ' del giorno %d' % self.giorno if self.giorno else ''))
        if self.portata != 250:
            p.append('portata %s' % self.portata)
        if self.vicini:
            p.append('vicini %s' % ','.join(map(str, sorted(self.vicini))))
        return ', '.join(p)


def _bits(v):
    return '+'.join(str(b) for b in range(8) if v >> b & 1) or 'nessuno'


# --- lo stato di una conversazione ------------------------------------------------------------------------

class State:
    __slots__ = ('pc', 'frames', 'answer_mode', 'vars', 'svars', 'flags', 'decl', 'lvar', 'ystr', 'db', 'input',
                 'path', 'asks', 'ended', 'inv', 'party', 'carico', 'guariti', 'curati', 'cavallo', 'karma',
                 'riscritte')

    def __init__(self):
        self.pc = 0
        self.frames = []           # [run, break_c, start_c] (CI:211-249)
        self.answer_mode = 0       # 0 NO, 1 YES, 2 DONE
        self.vars = {}
        self.svars = {}
        self.flags = {}            # attore -> byte, solo quelli toccati
        self.decl = (0, 0)         # decl_v, decl_t (let(), converse_interpret.h:171-176)
        self.lvar = None           # (loc, indice) dopo un DECL su una tabella (CI:608-634)
        self.ystr = ''
        self.db = {}               # scritture nelle tabelle (set_db_integer, CI:1410-1429)
        self.input = ''
        self.path = ()             # risposte date finora
        self.asks = 0              # quante risposte a ASK nel percorso
        self.ended = False
        self.inv = {}              # (attore, oggetto, qualita', dove) -> differenza rispetto al mondo (dove: PRINCIPALE...)
        self.party = None          # la compagnia, se la conversazione l'ha cambiata
        self.carico = {}           # attore -> peso preso (in unita' di WEIGHT)
        self.guariti = frozenset()
        self.curati = frozenset()
        self.cavallo = frozenset()
        self.karma = 0             # karma dato (netto)
        self.riscritte = frozenset()   # (variabile, tipo) riscritte dalla risposta a ASK/ASKC (give_input)

    def copy(self):
        s = State.__new__(State)
        s.pc = self.pc
        s.frames = [f[:] for f in self.frames]
        s.answer_mode = self.answer_mode
        s.vars = dict(self.vars)
        s.svars = dict(self.svars)
        s.flags = dict(self.flags)
        s.decl = self.decl
        s.lvar = self.lvar
        s.ystr = self.ystr
        s.db = dict(self.db)
        s.input = self.input
        s.path = self.path
        s.asks = self.asks
        s.ended = self.ended
        s.inv = dict(self.inv)
        s.party = self.party
        s.carico = dict(self.carico)
        s.guariti = self.guariti
        s.curati = self.curati
        s.cavallo = self.cavallo
        s.karma = self.karma
        s.riscritte = self.riscritte
        return s

    def key(self):
        # l'input, $Z (svar 0x23) e la variabile dichiarata non contano: la prossima risposta li riscrive prima
        # che si leggano (give_input)
        dv, dt = self.decl
        morta_v = dv if dt == 0xb2 else None
        morta_s = dv if dt == 0xb3 else None
        return (self.pc, tuple(tuple(f) for f in self.frames), self.answer_mode,
                tuple(sorted((k, v) for k, v in self.vars.items() if k != morta_v)),
                tuple(sorted((k, v) for k, v in self.svars.items() if k != VAR_INPUT and k != morta_s)),
                tuple(sorted(self.flags.items())), self.decl, self.lvar, self.ystr, tuple(sorted(self.db.items())),
                tuple(sorted((k, v) for k, v in self.inv.items() if v)), self.party,
                tuple(sorted((k, round(v, 3)) for k, v in self.carico.items() if v)),
                self.guariti, self.curati, self.cavallo)


class NeedInput(Exception):
    def __init__(self, kind, allowed=None):
        self.kind = kind
        self.allowed = allowed


class Branch(Exception):
    """RAND con piu' esiti: si rifa' il tratto con ciascun valore."""

    def __init__(self, choices):
        self.choices = choices


RAMI_RAND = 3     # nella visita, i primi tre RAND di un tratto si provano con ogni esito, i seguenti a turno


# --- l'esecuzione -----------------------------------------------------------------------------------------

class Run:
    """Esegue un tratto di conversazione fino alla prossima domanda, registrando gli eventi.

    Eventi (tuple, come nel prototipo della ricerca): ('text', riga, testo), ('flag', riga, attore, bit, acceso),
    ('del', riga, attore, oggetto, qualita', quantita', posseduti_prima), ('new', riga, attore, oggetto, qualita',
    quantita'), ('give', riga, oggetto, qualita', da, a), ('karma', riga, +-n), ('heal'|'cure'|'resurrect'|'horse',
    riga, attore), ('sleep', riga), ('worktype', riga, attore, lavoro), ('attr', riga, opcode, attore, aggiunta),
    ('dstr', riga, stringa), ('dint', riga, loc, indice, valore), ('errore', riga, testo), ('ignoto', riga, nome),
    ('troppi_passi', riga). In piu': ('tolti', riga, attore, oggetto, quantita', dalla_borsa, dal_corpo, qualita') dopo
    DELETE, GIVE e RESURRECT (dal_corpo: quanti pezzi venivano da dentro un corpo; qualita': quelle tolte, per chi non
    si impila: ev_tolti), ('creati', riga, attore, oggetto,
    quantita') dopo GIVE, ('ripresi', riga, attore, oggetto, quantita') per il contenuto del corpo che torna al
    risorto, ('risorto', riga, attore, rientra) se il risorto e' noto, ('join'|'leave', riga, attore, esito),
    ('look', riga, testo), ('ritratto', riga, attore), ('rand', riga, min, max, valore), ('avviso', riga, testo),
    ('dati', riga) se l'esecuzione entra in una tabella, ('bye', riga), ('eof', riga).
    """

    def __init__(self, lst, world, st, events, rand_pick=None, visti=None, scelte=()):
        self.l = lst
        self.w = world
        self.st = st
        self.events = events
        self.rand_pick = rand_pick      # None: un ramo per esito (scelte), un numero, o un random.Random
        self.scelte = scelte            # esiti gia' scelti per i RAND di questo tratto, in ordine
        self.nrand = 0
        self.visti = visti
        self.rstr = []
        self.steps = 0

    def riga(self):
        return self.l.riga(self.st.pc)

    def avviso(self, testo):
        self.events.append(('avviso', self.riga(), testo))

    # --- variabili e mondo -----------------------------------------------------------------------------
    def party(self):
        p = self.st.party
        return self.w.compagnia if p is None else p

    def get_var(self, n):
        n &= 0xff
        if n > VAR_ULTIMA:
            return 0
        st, w = self.st, self.w
        if st.riscritte and (n, 0xb2) in st.riscritte:
            self._riscritta(n, 'variabile')
        if n in st.vars:
            return st.vars[n]
        # init_variables, core/converse.cpp:235-255 (la compagnia e' quella d'inizio)
        return {0x10: w.sesso, 0x14: w.karma, 0x15: w.gargoyle, 0x17: len(w.compagnia) - 1,
                0x18: len(w.compagnia) - 1, 0x19: w.pf, 0x1a: w.missione, 0x20: w.lavoro}.get(n, 0)

    def set_var(self, n, v):
        n &= 0xff
        if n <= VAR_ULTIMA:
            self.st.vars[n] = v & M32

    def get_svar(self, n):
        n &= 0xff
        st = self.st
        if st.riscritte and (n, 0xb3) in st.riscritte:
            self._riscritta(n, 'stringa')
        if n in st.svars:
            return st.svars[n]
        if n > VAR_ULTIMA:
            return ''
        if n == 0x17:
            return self.l.name or ''
        if n == 0x19:
            return self.w.giocatore
        return ''

    def set_svar(self, n, s):
        n &= 0xff
        if n <= VAR_ULTIMA:
            self.st.svars[n] = s

    def _riscritta(self, n, tipo):
        if not self.w.ricerca:
            self.avviso('la %s %d, chiesta prima con INPUT, qui vale la risposta all\'ultima domanda (%r): '
                        'Nuvie la riscrive a ogni risposta finche\' non si fa un altro DECL o ASSIGN '
                        '(assign_input, CI:1305-1312)' % (tipo, n, self.st.input))

    def npc_num(self, n):
        """CI:1262-1264: 235 e' chi parla; il risultato e' un uint8, quindi 32769 (nessuno) diventa 1."""
        if n == PARLANTE:
            return self.w.npc
        if n > 0xff:
            if not self.w.ricerca:
                self.avviso('attore %d troncato a %d da Nuvie (uint8)%s'
                            % (n, n & 0xff, ': OBJINPARTY non ha trovato nessuno' if n == NESSUNO else ''))
            return n & 0xff
        return n

    def flag(self, actor, bit):
        f = self.st.flags.get(actor)
        if f is None:
            f = self.w.bit_di(actor)
        return (f >> bit) & 1

    def set_flag(self, actor, bit, on):
        f = self.st.flags.get(actor)
        if f is None:
            f = self.w.bit_di(actor)
        if bit <= 7:
            f = (f | (1 << bit)) if on else (f & ~(1 << bit))
        self.st.flags[actor] = f
        self.events.append(('flag', self.riga(), actor, bit, on))

    # --- inventari --------------------------------------------------------------------------------------
    def _voci(self, actor, obj, qual=None):
        """Le voci (chiave, quantita') di un oggetto nell'inventario di un attore, nell'ordine in cui DELETE le prende:
        il contenuto del corpo se il corpo sta nell'inventario principale (raccolto per
        ultimo, in testa), poi l'inventario principale, poi le borse (e il contenuto di un corpo che sta solo in una
        borsa); a parita' di posto, nell'ordine del mondo: per il PNG prima la sua scorta, nell'ordine
        dell'inventario del salvataggio del pacchetto, poi cio' che riceve. qual None: qualunque qualita'; una voce
        di qualita' IGNOTA risponde a ogni qualita' (avvisa_ignota)."""
        w, st = self.w, self.st
        out = {}
        for k, n in w.base.items():
            if k[0] == actor and k[1] == obj and (qual is None or k[2] == qual):
                out[k] = n
        if actor == w.npc:
            # la scorta del PNG, con la qualita' di ogni pezzo (scorta_png); IGNOTA risponde a ogni qualita'
            for k, n in w.scorta.items():
                if k[1] == obj and (qual is None or k[2] == qual or k[2] == IGNOTA):
                    out[k] = out.get(k, 0) + n
        for k, n in st.inv.items():
            if k[0] == actor and k[1] == obj and (qual is None or k[2] == qual or k[2] == IGNOTA):
                out[k] = out.get(k, 0) + n
        if (obj != ORO and w.tutto and obj not in w.tranne and actor in self.party()
                and (w.chi_tutto is None or actor in w.chi_tutto)):
            k = (actor, obj, qual or 0, False)      # la differenza di questa voce e' gia' contata sopra
            out[k] = out.get(k, 0) + 50
        voci = [(k, n) for k, n in out.items() if n > 0]
        if any(k[3] == NEL_CORPO for k, _ in voci):
            testa = obj != CORPO and self.count(actor, CORPO, borse=False) > 0
            return sorted(voci, key=lambda kv: (-1 if testa else 2) if kv[0][3] == NEL_CORPO else int(kv[0][3]))
        return sorted(voci, key=lambda kv: int(kv[0][3]))      # sorted e' stabile: a parita' di posto, l'ordine del mondo

    def count(self, actor, obj, qual=None, borse=True):
        """Quanti ne ha (OBJCOUNT e il resto): con borse=False solo l'inventario principale, senza borse ne' corpo."""
        return sum(n for k, n in self._voci(actor, obj, qual) if borse or k[3] == PRINCIPALE)

    def peso(self, obj, qty):
        """WEIGHT (CI:975-983): peso grezzo x quantita', un decimo per oro e reagenti; finto nella ricerca."""
        if not self.w.pesi_veri:
            return qty
        p = pesi()[obj & 0x3ff] * qty
        if obj in LEGGERI:
            p /= 10
        return p

    def _presa(self, actor, obj, qty, qual=None):
        """Che cosa toglierebbe (actors/actor.cpp:841-858, una voce dopo l'altra nell'ordine dell'inventario): una lista
        di (chiave, quantita'), senza toccare lo stato. qual None: qualunque qualita' (match_quality false a
        actors/actor.cpp:846: la qualita' 0 o un oggetto che si impila, qualita_confrontata)."""
        presa, tolti = [], 0
        for k, n in self._voci(actor, obj, qual):
            if tolti >= qty:
                break
            x = min(n, qty - tolti)
            tolti += x
            presa.append((k, x))
        return presa

    def togli(self, actor, obj, qty, qual=None, dettagli=None):
        """Toglie fino a qty pezzi, nell'ordine dell'inventario, anche dalle borse e dal corpo; qual None: di qualunque
        qualita'. Restituisce (tolti, da_borsa); in dettagli, se e' una lista, le voci tolte (chiave, quantita')."""
        presa = self._presa(actor, obj, qty, qual)
        tolti = sum(x for _, x in presa)
        if self.w.muta:
            for k, x in presa:
                self.st.inv[k] = self.st.inv.get(k, 0) - x
            if tolti and self.w.pesi_veri:
                self.st.carico[actor] = self.st.carico.get(actor, 0) - self.peso(obj, tolti)
        if dettagli is not None:
            dettagli.extend(presa)
        return tolti, any(k[3] == BORSA for k, _ in presa)

    def ev_tolti(self, line, actor, obj, presi):
        """L'evento dopo DELETE, GIVE e RESURRECT: ('tolti', riga, attore, oggetto, quantita', dalla_borsa, dal_corpo,
        qualita'), con le qualita' tolte (solo per gli oggetti che non si impilano) nell'ordine in cui sono uscite."""
        qualita = () if (obj & 0x3ff) in IMPILABILI else tuple(dict.fromkeys(max(k[2], 0) for k, _ in presi))
        return ('tolti', line, actor, obj, sum(x for _, x in presi), any(k[3] == BORSA for k, _ in presi),
                sum(x for k, x in presi if k[3] == NEL_CORPO), qualita)

    def chi_ha(self, obj, qual=None):
        """Il primo della compagnia che porta l'oggetto (anche in una borsa o in un corpo), o 32769. Senza corpi si
        resuscita il topo di Sherry: OBJINPARTY 339 trova anche chi porta il topo (CI:1076-1083)."""
        p = self.party()
        who = [a for a in p if self.count(a, obj, qual) > 0]
        if not who and obj == CORPO:
            who = [a for a in p if self.count(a, TOPO, qual) > 0]
        return who[0] if who else NESSUNO

    def ignota(self, cosa, actor, obj, q):
        """Il testo dell'avviso (o None) quando un'istruzione che chiede una qualita' (q, non None) trova una voce di
        qualita' IGNOTA: la scorta del PNG senza ul6/SAVEGAME, o data come numeri. L'interprete la da' per buona, il
        gioco forse no. Si calcola prima dell'istruzione e si scrive dopo i suoi eventi (riassumi vuole 'tolti' subito
        dopo 'del')."""
        if q is None or self.w.ricerca or actor is None:
            return None
        if any(k[2] == IGNOTA for k, _ in self._voci(actor, obj, q)):
            return ('%s chiede %s a %s, ma la qualita\' dei suoi pezzi non si sa (scorta senza ul6/SAVEGAME, o data '
                    'come numeri): l\'interprete la da\' per buona, nel gioco conta la qualita\' vera'
                    % (cosa, nome_oggetto(obj, q), nome_attore(actor, self.w.giocatore)))
        return None

    def avvisa_ignota(self, testo):
        if testo:
            self.avviso(testo)

    def qualita_confrontata(self, obj, qual):
        """La qualita' che DELETE, GIVE e OBJINPARTY confrontano: None (qualunque) se e' 0 o se l'oggetto si
        impila. Come nel gioco originale; in ScummVM dalla F6.5, con la correzione della D52 (a):
        ConverseInterpret::match_quality, CI:1639-1656."""
        return qual if (qual & 0xff) and (obj & 0x3ff) not in IMPILABILI else None

    def crea(self, actor, obj, qual, qty):
        if self.w.muta:
            k = (actor, obj, qual, False)
            self.st.inv[k] = self.st.inv.get(k, 0) + qty
            if self.w.pesi_veri:
                self.st.carico[actor] = self.st.carico.get(actor, 0) + self.peso(obj, qty)

    # --- testo ------------------------------------------------------------------------------------------
    def render(self, s):
        if self.w.ricerca:
            return self._render_ricerca(s)
        return self.formatta(s)

    def _render_ricerca(self, s):
        """Il testo come lo scriveva il prototipo della ricerca: solo #n, $n, $Y ([mN]) e $N."""
        def rep(m):
            c, d = m.group(1), m.group(2)
            if c == '#':
                return str(self.get_var(int(d)))
            if d.isdigit():
                return self.get_svar(int(d))
            if d == 'Y':
                return '[%s]' % self.st.ystr
            if d == 'N':
                return self.l.name or ''
            return m.group(0)
        return re.sub(r'([#$])([0-9A-Z])', rep, s)

    def formatta(self, s):
        """get_formatted_text (CI:280-377): $G $N $P $T $Y $Z $n #n, /x e \\x per singolare e plurale."""
        w = self.w
        out = []
        i, n = 0, len(s)
        ultimo = 0
        while i < n:
            c = s[i]
            if c in '$#':
                sym = s[i:i + 2]
                if sym == '$G':
                    out.append('milady' if w.sesso else 'milord')
                elif sym == '$N':
                    out.append(self.l.name or '')
                elif sym == '$P':
                    out.append(w.giocatore)
                elif sym == '$T':
                    h = w.ora if w.ora is not None else 9
                    out.append('morning' if h < 12 else 'afternoon' if h <= 18 else 'evening')
                elif sym == '$Y':
                    out.append(self.st.ystr)
                elif sym == '$Z':
                    out.append(self.st.svars.get(VAR_INPUT, ''))
                elif c == '$' and len(sym) == 2 and sym[1].isdigit():
                    out.append(self.get_svar(int(sym[1])))
                elif c == '#' and len(sym) == 2 and sym[1].isdigit():
                    ultimo = self.get_var(int(sym[1]))
                    out.append(str(ultimo))
                else:
                    out.append(sym)
                i += 2
            elif c in '/\\':
                show = (ultimo == 1 and c == '/') or (ultimo != 1 and c == '\\')
                i += 1
                k = 0
                while i + k < n and 'a' <= s[i + k] <= 'z':
                    k += 1
                if show:
                    out.append(s[i:i + k])
                i += k
            elif c == '~':
                if i + 3 <= n:
                    i += 2
                    while i < n and s[i].isdigit():
                        i += 1
                else:
                    i += 1
            elif c == '+':      # parole chiave dell'FM-Towns, saltate nell'interfaccia originale
                if i + 3 <= n:
                    i += 1
                    while i < n and s[i] != '+':
                        i += 1
                    i += 1
                else:
                    out.append(c)
                    i += 1
            else:
                out.append(c)
                i += 1
        return ''.join(out)

    def add_rstr(self, s):
        self.rstr.append(s if s is not None else '')
        return len(self.rstr) - 1

    def get_rstr(self, i):
        return self.rstr[i] if 0 <= i < len(self.rstr) else ''

    # --- espressioni (evop, CI:885-1198) ---------------------------------------------------------------
    def evop(self, stk):
        op = stk.pop()[0]
        out = [0, 'var']

        def pop():
            return stk.pop()[0] if stk else 0

        def popt():
            return stk.pop() if stk else (0, 'var')
        w, st = self.w, self.st
        if op in (0x81, 0x82, 0x83, 0x84):
            v1, v0 = pop(), pop()
            out[0] = int({0x81: v0 > v1, 0x82: v0 >= v1, 0x83: v0 < v1, 0x84: v0 <= v1}[op])
        elif op == 0x85:
            out[0] = int(pop() != pop())
        elif op == 0x86:                                  # evop_eq, CI:1200-1214
            o1, o2 = popt(), popt()
            if o1[1] == 'var':
                out[0] = int(o1[0] == o2[0])
            else:
                out[0] = int(self.get_rstr(o1[0]).lower() == self.get_rstr(o2[0]).lower())
        elif op == 0x90:
            out[0] = (pop() + pop()) & M32
        elif op == 0x91:
            v1, v0 = pop(), pop()
            out[0] = (v0 - v1) & M32
        elif op == 0x92:
            out[0] = (pop() * pop()) & M32
        elif op == 0x93:
            v1, v0 = pop(), pop()
            if v1 == 0:
                raise StopIteration('divisione per zero')   # CI:950-953: la conversazione si ferma
            out[0] = v0 // v1
        elif op == 0x94:
            v1, v0 = pop(), pop()
            out[0] = int(bool(v0 or v1))
        elif op == 0x95:
            v1, v0 = pop(), pop()
            out[0] = int(bool(v0 and v1))
        elif op == 0x9a:                                  # CANCARRY: get_actor senza npc_num
            a = pop() & 0xff
            if a == PARLANTE and a != w.npc and not w.ricerca:
                self.avviso('CANCARRY d3:235 guarda l\'attore 235, non chi parla (missioni.md §1.3)')
            if w.ricerca:
                out[0] = w.portata_di(a)
            else:
                out[0] = max(0, int(w.portata_di(a) - st.carico.get(a, 0))) & M32
        elif op == 0x9b:                                  # WEIGHT (oggetto, quantita')
            v1, v0 = pop(), pop()
            out[0] = int(self.peso(v0, v1)) & M32
        elif op == 0x9d:                                  # HORSED
            a = self.npc_num(pop())
            out[0] = int(a in w.a_cavallo or a in st.cavallo)
        elif op == 0x9f:                                  # HASOBJ (png, oggetto, qualita'): qualita' 0 = qualunque
            v2, v1, v0 = pop(), pop(), pop()
            a = self.npc_num(v0)
            q = v2 if v2 else None
            out[0] = int(self.count(a, v1, q) > 0)
            self.avvisa_ignota(self.ignota('HASOBJ', a, v1, q))
        elif op == 0xa0:                                  # RAND
            v1, v0 = pop(), pop()
            out[0] = v0 if v0 >= v1 else self.caso(v0, v1)
        elif op == 0xab:                                  # FLAG (png, bit)
            v1, v0 = pop(), pop()
            out[0] = self.flag(self.npc_num(v0), v1) if v1 <= 7 else 0
        elif op == 0xb2:                                  # VAR
            out[0] = self.get_var(pop())
        elif op == 0xb3:                                  # SVAR
            out[0] = self.add_rstr(self.get_svar(pop()))
            out[1] = 'svar'
        elif op == 0xb4:                                  # DATA (loc, indice): stringa se si dichiara una SVAR
            v1, v0 = pop(), pop()
            if st.decl[1] == 0xb3:
                s = self.l.db_string(v0, v1)
                out[0] = self.add_rstr(s or '')
                out[1] = 'svar'
                self.events.append(('dstr', self.riga(), s))
            else:
                out[0] = st.db.get((v0, v1), self.l.db_integer(v0, v1))
                self.events.append(('dint', self.riga(), v0, v1, out[0]))
        elif op == 0xb7:                                  # INDEXOF (loc, svar)
            v1, v0 = pop(), pop()
            out[0] = self.l.find_db_string(v0, self.get_svar(v1))
        elif op == 0xbb:                                  # OBJCOUNT (png, oggetto), borse comprese
            v1, v0 = pop(), pop()
            out[0] = self.count(self.npc_num(v0), v1)
        elif op == 0xc6:                                  # INPARTY
            out[0] = int(self.npc_num(pop()) in self.party())
        elif op == 0xc7:                                  # OBJINPARTY (oggetto, qualita'), CI:1073-1087
            v1, v0 = pop(), pop()
            # la qualita' quando non e' 0 (dalla F6.5, D52 a: CI:1076-1082)
            out[0] = self.chi_ha(v0, self.qualita_confrontata(v0, v1))
            if out[0] != NESSUNO:
                self.avvisa_ignota(self.ignota('OBJINPARTY', out[0], v0, self.qualita_confrontata(v0, v1)))
        elif op == 0xca:                                  # JOIN (CI:1088-1102)
            a = self.npc_num(pop())
            out[0] = self.join(a)
        elif op == 0xcc:                                  # LEAVE (CI:1103-1114)
            a = self.npc_num(pop())
            out[0] = self.leave(a)
        elif op == 0xd7:                                  # NPCNEARBY
            out[0] = int(self.npc_num(pop()) in w.vicini)
        elif op == 0xda:                                  # WOUNDED
            a = self.npc_num(pop())
            out[0] = int(w.ferito(a) and a not in st.guariti)
        elif op == 0xdc:                                  # POISONED
            a = self.npc_num(pop())
            out[0] = int(w.avvelenato(a) and a not in st.curati)
        elif op == 0xdd:                                  # NPC (indice nella compagnia, ?)
            v1, v0 = pop(), pop()
            p = self.party()
            out[0] = p[v0] if 0 <= v0 < len(p) else 0
        elif op in (0xe0, 0xe1, 0xe2, 0xe3, 0xe4):       # EXP LVL STR INT DEX: valore + aggiunta
            v1, v0 = pop(), pop()
            base = {0xe0: 500, 0xe1: 4, 0xe2: 20, 0xe3: 20, 0xe4: 20}[op]
            out[0] = (base + v1) & M32
            if v1:
                self.events.append(('attr', self.riga(), op, self.npc_num(v0), v1))
        else:
            raise StopIteration('evop sconosciuto %x' % op)
        stk.append(tuple(out))

    def caso(self, lo, hi):
        """L'esito di un RAND fra lo e hi: fisso, dal generatore, o (nella visita) uno per ramo."""
        k = self.nrand
        self.nrand += 1
        r = self.rand_pick
        if isinstance(r, random.Random):
            v = r.randint(lo, hi)
        elif r is not None:
            v = min(max(r, lo), hi)
        else:
            ch = list(range(lo, hi + 1)) if hi - lo <= 3 else [lo, hi]
            if k < len(self.scelte):
                v = min(max(self.scelte[k], lo), hi)
            elif k < RAMI_RAND:
                raise Branch(ch)
            else:                                       # un ciclo «ritira finche' non cambia» deve finire
                v = lo + (k - RAMI_RAND) % (hi - lo + 1)
        self.events.append(('rand', self.riga(), lo, hi, v))
        return v

    def join(self, a):
        p = self.party()
        if not self.w.muta:
            esito = 2                                     # la compagnia non cambia: «troppo grande»
        elif a in p:
            esito = 3
        elif len(p) >= COMPAGNIA_MAX:
            esito = 2
        else:
            esito = 0
            self.st.party = tuple(p) + (a,)
        self.events.append(('join', self.riga(), a, esito))
        return esito

    def leave(self, a):
        p = self.party()
        if not self.w.muta:
            esito = 2                                     # la compagnia non cambia: «non e' nella compagnia»
        elif a not in p:
            esito = 2
        else:
            esito = 0
            self.st.party = tuple(x for x in p if x != a)
        self.events.append(('leave', self.riga(), a, esito))
        return esito

    def eval_from(self, vals, vi):
        """CI:1220-1257: valuta i valori da vi in poi e li sostituisce coi risultati (il tipo si perde)."""
        stk = []
        for v, ds in vals[vi:]:
            stk.append((v, 'var'))
            if v in VALOPS and not ds:
                self.evop(stk)
        del vals[vi:]
        if not stk:
            vals.append((0, 0))
        else:
            for v in stk:
                vals.append((v[0], 0))

    def collect(self, t):
        """collect_input (CI:101-137) per un'istruzione che si esegue: i letterali e le EVAL in ordine."""
        vals = []
        arg = 1
        for v in t.vals:
            if v.kind == 'eval':
                self.eval_from(vals, arg)
                arg += 1
            elif v.loc is not None:
                vals.append((self.l.addr[v.loc], 1))
            else:
                vals.append((v.value, 0 if v.kind == 'raw' else 1))
        return [x[0] for x in vals]

    # --- cornici (CI:194-249) ---------------------------------------------------------------------------
    def top(self):
        return self.st.frames[-1] if self.st.frames else None

    def enter(self, c):
        top = self.top()
        self.st.frames.append([top[0] if top else True, 0, c])

    def leave_frame(self):
        if self.st.frames:
            self.st.frames.pop()

    def do_frame(self, c):
        if c == 0xa1:                    # IF
            top = self.top()
            if top and top[2] == 0xa1 and not self.w.ricerca:
                self.avviso('IF dentro un IF: la regola 6 della F6 (PROGETTO_F6.md §2.2) li vieta, da un IF si esce '
                            'con un JUMP')
            self.enter(c)
        elif c == 0xa2:                  # ENDIF
            self.leave_frame()
        elif c == 0xef:                  # KEYWORDS: una sola cornice per gruppo
            top = self.top()
            if not top or top[2] != 0xef:
                self.enter(c)
        elif c == 0xee:                  # ENDANSWER
            self.leave_frame()
        top = self.top()
        if c != 0 and top and c == top[1]:
            top[0] = not top[0]

    def running(self):
        top = self.top()
        return not top or top[0]

    def set_break(self, c):
        if self.top():
            self.top()[1] = c

    def set_run(self, r):
        if self.top():
            self.top()[0] = r

    # --- esecuzione -------------------------------------------------------------------------------------
    def step_until_input(self, max_steps=20000):
        """Esegue finche' serve una risposta (NeedInput) o la conversazione finisce."""
        st, toks = self.st, self.l.toks
        visti = self.visti
        salto = self.l.salto
        n = len(toks)
        while True:
            self.steps += 1
            if self.steps > max_steps:
                st.ended = True
                self.events.append(('troppi_passi', self.l.riga(st.pc)))
                return None
            # in una cornice che non gira contano solo i token delle cornici: gli altri si saltano in blocco (ma si
            # contano lo stesso fra i passi, come se si leggessero uno per uno: il limite resta quello di prima)
            fr = st.frames
            if fr and not fr[-1][0] and st.pc < n:
                j = salto[st.pc]
                self.steps += j - st.pc
                st.pc = j
                if self.steps > max_steps:
                    st.ended = True
                    self.events.append(('troppi_passi', self.l.riga(st.pc)))
                    return None
            if st.pc >= n:
                st.ended = True
                self.events.append(('eof', self.l.riga(n - 1)))
                return None
            t = toks[st.pc]
            self.rstr = []
            kind = t.kind
            if kind == 'text' or kind == 'junk':
                self.do_frame(0)
                if kind == 'text' and self.running():
                    if visti is not None:
                        visti.add(st.pc)
                    self.events.append(('text', self.l.line[st.pc], self.render(t.data.decode('latin-1'))))
                st.pc += 1
                continue
            if kind == 'data':
                if self.running():
                    st.ended = True
                    self.events.append(('dati', self.l.line[st.pc]))
                    return None
                st.pc += 1
                continue
            if kind == 'jump':
                self.do_frame(OP['JUMP'])
                if self.running():
                    if visti is not None:
                        visti.add(st.pc)
                    st.pc = t.target
                    st.frames = []                       # leave_all, CI:669-670
                    continue
                st.pc += 1
                continue
            if kind == 'ident':
                if visti is not None:
                    visti.add(st.pc)
                st.pc += 1
                continue
            if kind == 'textstmt':
                op = t.op
                self.do_frame(op)
                if self.running():
                    if visti is not None:
                        visti.add(st.pc)
                    if op == 0xef:                       # KEYWORDS, CI:804-818
                        if st.answer_mode != 2:
                            st.answer_mode = 0
                            if check_keywords(t.data.decode('latin-1'), st.input):
                                st.answer_mode = 1
                    elif op == 0xf8:                     # ASKC, CI:851-855
                        st.answer_mode = 0
                        st.pc += 1
                        raise NeedInput('askc', t.data.decode('latin-1'))
                    elif op == 0xf1:                     # SLOOK, CI:827-832
                        self.events.append(('look', self.l.line[st.pc], self.render(t.data.decode('latin-1'))))
                st.pc += 1
                continue
            # istruzione: la cornice si apre o si chiude prima di valutare (CI:254-268)
            op = t.op
            self.do_frame(op)
            if not self.running():
                st.pc += 1
                continue
            if visti is not None:
                visti.add(st.pc)
            try:
                vals = self.collect(t)
            except StopIteration as e:
                self.events.append(('errore', self.l.line[st.pc], str(e)))
                st.ended = True
                return None
            r = self.do_ctrl(op, vals[1:])
            if r == 'bye':
                st.ended = True
                return None
            st.pc += 1
            if r is not None:
                raise r

    def do_ctrl(self, op, a):
        """op() (CI:552-879) per un'istruzione gia' valutata; a = argomenti."""
        st, w = self.st, self.w
        line = self.l.line[st.pc]

        def arg(i):
            return a[i] if i < len(a) else 0
        name = u6conv.OPNAMES.get(op, 'OP%02X' % op)
        if name == 'IF':
            self.set_break(OP['ELSE'])
            self.set_run(bool(arg(0)))
        elif name in ('ENDIF', 'ELSE', 'ENDANSWER', 'SCONVERSE', 'SPREFIX', 'WAIT', 'INVENTORY'):
            pass
        elif name == 'PORTRAIT':
            self.events.append(('ritratto', line, self.npc_num(arg(0))))
        elif name == 'SETF':
            self.set_flag(self.npc_num(arg(0)), arg(1), True)
        elif name == 'CLEARF':
            self.set_flag(self.npc_num(arg(0)), arg(1), False)
        elif name == 'DECL':                             # CI:608-634
            v0, v1 = arg(0), arg(1)
            st.lvar = None
            rest = a[2:]
            if rest and rest[0] == 0xb2:                 # TABELLA[#n] = ...
                st.lvar = (v0, self.get_var(v1))
            elif rest and rest[0] == 0xb4:               # TABELLA[n] = ...
                st.lvar = (v0, v1)
            st.decl = (v0 & 0xff, v1 & 0xff)
        elif name == 'ASSIGN':                           # CI:635-662
            v0 = arg(0)
            if st.lvar is not None:
                st.db[st.lvar] = v0 & 0xffff
                self.events.append(('dbset', line, st.lvar[0], st.lvar[1], v0))
            elif st.decl[0] <= VAR_ULTIMA:
                if st.decl in st.riscritte:
                    st.riscritte = st.riscritte - {st.decl}
                if st.decl[1] == 0xb3:
                    self.set_svar(st.decl[0], self.get_rstr(v0))
                elif st.decl[1] == 0xb2:
                    self.set_var(st.decl[0], v0)
            else:
                self.avviso('variabile %d oltre l\'ultima (0x25): «[Illegal variable]»' % st.decl[0])
            st.decl = (0, 0)
        elif name == 'SETNAME':                          # CI:653-661: $Y = nome del membro o del PNG
            n = self.npc_num(arg(0))
            if w.ricerca:
                st.ystr = 'm%d' % n
            else:
                st.ystr = nome_attore(n, w.giocatore)
            st.svars[VAR_YSTRING] = st.ystr
            st.decl = (0, 0)
        elif name == 'JUMP':
            pass
        elif name == 'DPRINT':
            s = self.l.db_string(arg(0), arg(1))
            self.events.append(('text', line, self.render(s) if s and not w.ricerca else (s or '')))
        elif name == 'BYE':
            self.events.append(('bye', line))
            return 'bye'
        elif name == 'NEW':                              # CI:502-526
            actor = self.npc_num(arg(0))
            obj, qual, qty = arg(1), arg(2), arg(3)
            # 0 pezzi di un oggetto che si impila: niente, come nel gioco originale, e allora non c'e' nemmeno l'evento
            # (la colletta di Fentrissa che non basta: Shamino, che non aveva monete, resta a 0); dalla F6.8 la nostra
            # ScummVM non scrive lo scambio nel registro (core/converse_interpret.cpp:526-530 alla F6.8). Nuvie v2.9.0
            # ne creava uno (Actor::inventory_new_object da' a una pila almeno 1, actors/actor.cpp:835). Uno che non
            # si impila, con 0, ne crea uno
            if not (qty == 0 and (obj & 0x3ff) in IMPILABILI):
                self.events.append(('new', line, actor, obj, qual, qty))
                self.crea(actor, obj & 0x3ff, qual & 0xff, max(qty, 1))
        elif name == 'DELETE':                           # CI:690-702
            # dalle borse e dai contenitori annidati, oro e oggetti che non si impilano; nell'ordine dell'inventario,
            # corpo in testa; la qualita' quando non e' 0 (dalla F6.5, D52 a: CI:699)
            actor = self.npc_num(arg(0))
            obj, qual, qty = arg(1), arg(2), arg(3)
            q = self.qualita_confrontata(obj, qual)
            have = self.count(actor, obj, q)
            self.events.append(('del', line, actor, obj, qual, qty, have))
            ignota = self.ignota('DELETE', actor, obj, q)
            presi = []
            tolti, _ = self.togli(actor, obj, qty, qual=q, dettagli=presi)
            if not w.ricerca:
                dal_corpo = sum(x for k, x in presi if k[3] == NEL_CORPO)
                self.events.append(self.ev_tolti(line, actor, obj, presi))
                self.avvisa_ignota(ignota)
                if tolti < qty and actor != w.npc:            # con 0 Nuvie non toglie nulla (actors/actor.cpp:846-847)
                    self.avviso('DELETE chiede %d %s a %s e ne toglie %d%s' % (
                        qty, nome_oggetto(obj), nome_attore(actor, w.giocatore), tolti,
                        ': lo porta qualcun altro della compagnia' if any(self.count(a, obj, q) for a in self.party()) else ''))
                if dal_corpo:
                    self.avviso('DELETE prende %s anche da dentro il corpo che porta %s: paga il morto (DELETE segue '
                                'l\'ordine dell\'inventario, e il corpo raccolto sta in testa; D53)'
                                % (nome_oggetto(obj), nome_attore(actor, w.giocatore)))
        elif name == 'GIVE':                             # CI:703-720
            obj, qual, frm, to = arg(0), arg(1), self.npc_num(arg(2)), self.npc_num(arg(3))
            self.events.append(('give', line, obj, qual, frm, to))
            if not w.ricerca:
                self.give(line, obj, qual, frm, to)
        elif name == 'ADDKARMA':
            st.karma += arg(0)
            self.events.append(('karma', line, arg(0)))
        elif name == 'SUBKARMA':
            st.karma -= arg(0)
            self.events.append(('karma', line, -arg(0)))
        elif name in ('HEAL', 'CURE', 'RESURRECT', 'HORSE'):
            n = self.npc_num(arg(0))
            self.events.append((name.lower(), line, n))
            if w.muta and not w.ricerca:
                if name == 'HEAL':
                    st.guariti = st.guariti | {n}
                elif name == 'CURE':
                    st.curati = st.curati | {n}
                elif name == 'HORSE':
                    st.cavallo = st.cavallo | {n}
                else:
                    self.resuscita(line, n)
        elif name == 'SLEEP':
            self.events.append(('sleep', line))
        elif name == 'WORKTYPE':
            self.events.append(('worktype', line, self.npc_num(arg(0)), arg(1)))
        elif name == 'KEYWORDS':
            pass
        elif name == 'ANSWER':                           # CI:837-844
            self.set_break(OP['KEYWORDS'])
            if st.answer_mode == 1:
                self.set_run(True)
                st.answer_mode = 2
            else:
                self.set_run(False)
        elif name == 'ASK':                              # CI:845-850
            st.answer_mode = 0
            return NeedInput('ask')
        elif name in ('INPUTSTR', 'INPUT'):              # CI:856-865
            if name == 'INPUTSTR':
                st.answer_mode = 0
            st.decl = (arg(0) & 0xff, arg(1) & 0xff)
            return NeedInput('inputstr' if name == 'INPUTSTR' else 'input')
        elif name == 'INPUTNUM':                         # CI:866-872
            st.decl = (arg(0) & 0xff, arg(1) & 0xff)
            return NeedInput('inputnum')
        else:
            self.events.append(('ignoto', line, name))
        return None

    def resuscita(self, line, n):
        """RESURRECT (CI:744-770): toglie il corpo (o il topo di Sherry) a chi lo porta, borse comprese
        (inventory_get_object, actors/actor.cpp:746-764). Con 0 il portatore e' il primo della compagnia che ha un corpo (CI:753-754); con un
        attore, il corpo o il topo di quell'attore (CI:756-762). Il corpo si cancella dopo resurrect_actor
        (CI:766-768), che riesce sempre (actors/actor_manager.cpp:735-744). Senza questo un guaritore che chiede
        «un altro compagno caduto?» ritroverebbe lo stesso corpo all'infinito. Il contenuto del corpo torna al morto
        (la qualita' del corpo), che rientra nella compagnia: _risorto."""
        if n == 0:
            portatore = next((a for a in self.party() if self.count(a, CORPO)), None)
            if portatore is None:
                # CI:754 restituisce nullptr e CI:758 lo usa: in Nuvie non si arriva al topo di CI:760-762
                self.avviso('RESURRECT 0 senza un corpo nella compagnia: Nuvie usa un puntatore nullo '
                            '(CI:754-758)')
                return
            obj = CORPO
        else:
            portatore = n
            obj = CORPO if self.count(n, CORPO) else TOPO if self.count(n, TOPO) else None
            if obj is None:
                self.avviso('RESURRECT: %s non porta ne\' un corpo ne\' il topo, Nuvie non fa nulla (CI:764)'
                            % nome_attore(n, self.w.giocatore))
                return
        presi = []
        tolti, _ = self.togli(portatore, obj, 1, dettagli=presi)
        self.events.append(self.ev_tolti(line, portatore, obj, presi))
        if tolti and obj == CORPO:
            self._risorto(line, portatore, presi[0][0][2])

    def _risorto(self, line, portatore, morto):
        """Actor::resurrect (actors/actor.cpp:1550-1625): il morto (la qualita' del corpo, actors/actor_manager.cpp:735-
        744) rientra in fondo alla compagnia se ne fa parte e c'e' posto, e riprende cio' che stava nel corpo
        (Shamino torna in fondo all'elenco con i suoi oggetti e con le monete che erano nel corpo). Con la compagnia
        piena il gioco originale faceva un nono membro e andava in crash, ScummVM lo lascia fuori
        (traduzione/bug_originali.md:121). Il contenuto e' di un corpo solo: esce col primo corpo tolto."""
        st, w = self.st, self.w
        dentro = defaultdict(int)
        for k, n in list(w.base.items()) + list(st.inv.items()):
            if k[0] == portatore and k[3] == NEL_CORPO:
                dentro[k] += n
        noto = 0 < morto <= 0xff
        p = self.party()
        rientra = noto and morto not in p and len(p) < COMPAGNIA_MAX
        for k, n in dentro.items():
            if n <= 0:
                continue
            st.inv[k] = st.inv.get(k, 0) - n
            if w.pesi_veri:
                st.carico[portatore] = st.carico.get(portatore, 0) - self.peso(k[1], n)
            if noto:
                self.crea(morto, k[1], k[2], n)
                self.events.append(('ripresi', line, morto, k[1], n))
        if not noto:
            if any(n > 0 for n in dentro.values()):
                self.avviso('RESURRECT: il corpo ha qualita\' 0 e non dice chi e\' il morto (--oggetti 2:339.3 e\' il corpo di '
                            'Shamino): il suo contenuto esce dal mondo e la compagnia non cambia')
            return
        if morto in p:
            self.events.append(('risorto', line, morto, False))
            return
        if rientra:
            st.party = tuple(p) + (morto,)
        else:
            self.avviso('RESURRECT: compagnia piena, %s non rientra. Nel gioco originale diventava il nono membro e il '
                        'gioco andava in crash; la nostra ScummVM lo lascia fuori (traduzione/bug_originali.md:121, '
                        'actors/actor.cpp:1589-1602)' % nome_attore(morto, w.giocatore))
        self.events.append(('risorto', line, morto, rientra))

    def give(self, line, obj, qual, frm, to):
        """GIVE (CI:703-720). Si toglie a chi da' un oggetto con la qualita' del listato, se non e' 0 (due chiavi 64
        nell'inventario di Dupre, 13 e 11, nei due ordini, e il listato di Pridgarm: resta sempre la 13; dalla F6.5,
        D52 a: CI:712 e actors/actor.cpp:841-846). ScummVM lo toglie anche da una borsa e lo crea comunque per chi
        riceve."""
        w = self.w
        q = self.qualita_confrontata(obj, qual)
        ignota = self.ignota('GIVE', frm, obj, q)
        presi = []
        tolti, _ = self.togli(frm, obj, 1, qual=q, dettagli=presi)
        self.crea(to, obj & 0x3ff, qual & 0xff, 1)
        self.events.append(self.ev_tolti(line, frm, obj, presi))
        self.events.append(('creati', line, to, obj, 1))
        self.avvisa_ignota(ignota)
        if not tolti and self.count(frm, obj):
            self.avviso('GIVE: %s ha %s solo con un\'altra qualita\' (non %d): ScummVM non toglie nulla e crea lo '
                        'stesso l\'oggetto per %s (D52 a)' % (nome_attore(frm, w.giocatore), nome_oggetto(obj), qual,
                                                           nome_attore(to, w.giocatore)))
        elif not tolti:
            self.avviso('GIVE: %s non ha %s, e ScummVM lo crea lo stesso per %s'
                        % (nome_attore(frm, w.giocatore), nome_oggetto(obj), nome_attore(to, w.giocatore)))


def give_input(st, kind, value):
    """La risposta del giocatore: Converse::continue_script (core/converse.cpp:586-616).

    La variabile dichiarata (INPUT, INPUTSTR, INPUTNUM, o un DECL senza ASSIGN) riceve la risposta a ogni
    domanda finche' qualcuno non la azzera (assign_input, CI:1305-1312): anche dopo un ASKC."""
    if value == '':
        value = 'bye'                     # override_input, core/converse.cpp:550-551
    st.input = value
    v, t = st.decl
    if t == 0xb2:
        try:
            n = int(re.match(r'\s*[-+]?\d*', value).group(0) or 0)
        except ValueError:
            n = 0
        if v <= VAR_ULTIMA:
            st.vars[v] = n & M32
    elif t == 0xb3:
        if v <= VAR_ULTIMA:
            st.svars[v] = value
    if t in (0xb2, 0xb3) and v <= VAR_ULTIMA:
        if kind in ('ask', 'askc'):
            st.riscritte = st.riscritte | {(v, t)}
        elif (v, t) in st.riscritte:
            st.riscritte = st.riscritte - {(v, t)}
    st.svars[VAR_INPUT] = value
    st.path = st.path + (value,)
    if kind == 'ask':
        st.asks += 1


NUMS_MENU = [str(i) for i in range(0, 11)]
NUMS_FREE = ['0', '1', '2', '3', '5', '10', '20', '50', '100', '200', '500']
LIMITE_SITO = 8           # dopo otto visite una domanda numerica riceve solo 0, 1 e i suoi numeri fino a 50


def candidates(lst, kind, allowed, numeri=False, var=None, ridotti=False, visita=1):
    """Le risposte da provare a una domanda.

    Con numeri=True (la visita di questo modulo; la ricerca usava solo NUMS_FREE) le domande libere ricevono anche
    i numeri confrontati nel listato con la variabile che si chiede (c-1, c, c+1). I numeri oltre 50 si provano
    solo alla prima visita di una domanda (visita=1): una compera da 500 pezzi, uno alla volta, costa migliaia
    di passi, e basta vederla una volta; «non ne hai abbastanza» lo provano i mondi poveri. Con ridotti=True,
    per una domanda gia' visitata molte volte (le offerte in serie di Penumbra), solo 0, 1 e quei numeri."""
    if kind == 'askc':
        return list(allowed)
    if kind == 'inputnum':
        return NUMS_MENU[:3] if ridotti else NUMS_MENU
    liberi = NUMS_FREE
    if numeri:
        propri = set(str(n) for n in lst.numeri_var.get(var, ()))
        base = {'0', '1'} if ridotti else set(NUMS_FREE)
        liberi = sorted((x for x in base | propri if visita == 1 or int(x) <= 50), key=int)
    if kind == 'input':
        return liberi
    if kind == 'inputstr':
        return liberi + lst.keywords[:40]
    # ask: parole chiave del listato e voci delle tabelle ('bye' compresa: Elad fa la sua domanda al congedo)
    return list(lst.keywords) + lst.table_strings


# --- la visita ---------------------------------------------------------------------------------------------

class Segmento:
    """Un tratto di conversazione: le risposte date fin li', gli eventi fino alla domanda dopo, lo stato."""
    __slots__ = ('path', 'events', 'stato', 'attesa')

    def __init__(self, path, events, stato, attesa):
        self.path, self.events, self.stato, self.attesa = path, events, stato, attesa


def esplora(lst, mondo, max_input=6, max_stati=40000, max_passi=4000000, max_domande=2, pota_dopo_oro=False,
            numeri=True, visti=None):
    """Visita in ampiezza di tutte le risposte. Restituisce (segmenti, info).

    visti, se e' un insieme, raccoglie i token eseguiti (per le righe mai eseguite)."""
    segments = []
    seen = set()
    q = deque([(State(), None, None)])
    total_steps = 0
    nstates = 0
    truncated = limite = False
    usati = {}
    while q:
        st, kind, value = q.popleft()
        st = st.copy()
        if kind is not None:
            give_input(st, kind, value)
        pending = [(st, ())]
        while pending:
            s, scelte = pending.pop()
            events = []
            snap = s.copy()
            r = Run(lst, mondo, s, events, visti=visti, scelte=scelte)
            need = None
            try:
                r.step_until_input()
            except NeedInput as ni:
                need = ni
            except Branch as b:
                for c in reversed(b.choices):
                    pending.append((snap.copy(), scelte + (c,)))
                continue
            total_steps += r.steps
            segments.append(Segmento(s.path, events, s, need))
            if need is None or s.ended:
                continue
            # dopo un pagamento non si va avanti: gli acquisti seguenti si raggiungono anche dall'inizio
            if pota_dopo_oro and s.asks >= 1 and any(
                    (e[0] in ('del', 'new') and e[3] == ORO) or (e[0] == 'give' and e[2] == ORO) for e in events):
                continue
            if len(s.path) >= max_input:
                truncated = True
                continue
            k = s.key()
            if k in seen:
                continue
            seen.add(k)
            nstates += 1
            if nstates > max_stati or total_steps > max_passi:
                truncated = limite = True
                q.clear()
                break
            if need.kind == 'ask' and s.asks >= max_domande:
                truncated = True
                continue
            ridotti, visita = False, 1
            if numeri and need.kind in ('input', 'inputstr', 'inputnum'):
                sito = (s.pc, need.kind)
                visita = usati[sito] = usati.get(sito, 0) + 1
                ridotti = visita > LIMITE_SITO
            for c in candidates(lst, need.kind, need.allowed, numeri, s.decl[0], ridotti, visita):
                q.append((s, need.kind, c))
    info = {'stati': nstates, 'passi': total_steps, 'troncato': truncated}
    if limite:
        info['limite'] = True          # la visita si e' fermata al limite di stati o passi: non e' completa
    return segments, info


def explore(lst, world, max_inputs=6, max_states=40000, max_steps_total=4000000, max_ask=2, prune_after_gold=True):
    """La visita del prototipo della ricerca: segmenti (percorso, eventi), come li legge estrai.py."""
    segs, info = esplora(lst, world, max_input=max_inputs, max_stati=max_states, max_passi=max_steps_total,
                         max_domande=max_ask, pota_dopo_oro=prune_after_gold, numeri=False)
    return [(s.path, s.events) for s in segs], info


def World(npc, party=(1, 2, 3, 4), gold=5000, items_all=False, npc_stock=(), flags_self=0, flags_other=0, karma=75,
          worktype=144, questf=1, carry=1000, wounded=True, poisoned=True, gargish=0, sex=0):
    """Il mondo finto del prototipo della ricerca sulle botteghe (stessi argomenti e stesse convenzioni)."""
    return Mondo(npc=npc, compagnia=party, oro=gold, tutto=items_all, scorta=npc_stock, bit_propri=flags_self,
                 bit_altri=flags_other, karma=karma, lavoro=worktype, missione=questf, portata=carry * 10,
                 feriti=wounded, avvelenati=poisoned, gargoyle=gargish, sesso=sex, muta=False, pesi_veri=False,
                 ricerca=True)


# --- una conversazione con risposte date -------------------------------------------------------------------

def conversa(lst, mondo, risposte, caso='0', max_passi=200000):
    """Esegue una conversazione con le risposte date. Restituisce (voci, stato, attesa).

    voci: lista di ('evento', tupla) e ('risposta', tipo, valore); attesa: la domanda rimasta senza risposta
    (NeedInput) o None se la conversazione e' finita. caso: 'min' o 'max' (ogni RAND al minimo o al massimo)
    oppure il seme del generatore casuale."""
    st = State()
    voci = []
    risposte = list(risposte)
    passi = 0
    if caso in ('min', 'max'):
        pick = 0 if caso == 'min' else M32
    else:
        pick = random.Random(int(caso))
    while True:
        events = []
        r = Run(lst, mondo, st, events, rand_pick=pick)
        need = None
        try:
            r.step_until_input(max_steps=max_passi - passi)
        except NeedInput as ni:
            need = ni
        passi += r.steps
        voci.extend(('evento', e) for e in events)
        if need is None or st.ended:
            return voci, st, None
        if not risposte:
            return voci, st, need
        x = risposte.pop(0)
        if need.kind == 'askc' and x and x[:1].lower() not in need.allowed.lower():
            voci.append(('nota', 'il gioco accetta solo uno di «%s»: «%s» non arriverebbe' % (need.allowed, x)))
        if need.kind == 'askc':
            x = x[:1]
        voci.append(('risposta', need.kind, x))
        give_input(st, need.kind, x)


# --- il rapporto ----------------------------------------------------------------------------------------------

PRESET = {
    'base': dict(compagnia=(1, 2), oro=5000),
    'ricco': dict(compagnia=(1, 2), oro=5000, tutto=True),
    'solo': dict(compagnia=(1,), oro=5000),
    'colletta': dict(compagnia=(1, 2, 3, 4), oro={1: 5, 2: 200, 3: 200, 4: 200}, tutto=True),
    'compagno': dict(compagnia=(1, 2), oro=5000, tutto=True, chi_tutto=(2,)),
    'povero': dict(compagnia=(1, 2), oro=0, tutto=True),
    'karma_basso': dict(compagnia=(1, 2), oro=0, karma=10),
    'bit_propri': dict(compagnia=(1, 2), oro=5000, tutto=True, bit_propri=0xff),
    'bit_altri': dict(compagnia=(1, 2), oro=5000, tutto=True, bit_altri=0xff),
    'poco_peso': dict(compagnia=(1, 2), oro=5000, portata=10),
    # il compagno caduto vero ha il suo oro nel corpo: solo se il dialogo guarda un corpo
    'corpo_oro': dict(compagnia=(1, 2), oro={1: 400, 2: 30}, oggetti=((1, CORPO, 3, 1),), nel_corpo=((1, ORO, 0, 65),)),
    'colletta_corpo': dict(compagnia=(1, 2, 4), oro={1: 60, 2: 150, 4: 450}, oggetti=((2, CORPO, 3, 1),),
                           nel_corpo=((2, ORO, 0, 65),)),
}
PRESET_CORPO = ('corpo_oro', 'colletta_corpo')
SINONIMI = {'oggetti': 'ricco', 'povero_karma10': 'karma_basso', 'flag_propri': 'bit_propri',
            'flag_altri': 'bit_altri'}
DESCRIZIONE_PRESET = {
    'base': 'Avatar e Dupre, 5000 monete a testa, niente oggetti',
    'ricco': 'come base, e ogni oggetto addosso (per vendere al PNG, per i libri e i corpi)',
    'solo': 'l\'Avatar da solo (i prezzi a persona)',
    'colletta': 'quattro membri, l\'Avatar con 5 monete e gli altri con 200 (la colletta)',
    'compagno': 'come ricco, ma gli oggetti li porta solo Dupre (OBJINPARTY trova lui: si toglie a chi porta?)',
    'povero': 'nessuna moneta, ogni oggetto (le cure gratis)',
    'karma_basso': 'nessuna moneta e karma 10 (se il dialogo legge il karma)',
    'bit_propri': 'tutti i bit del PNG accesi (le cose «una volta sola»)',
    'bit_altri': 'tutti i bit degli altri PNG accesi (le cose dopo un\'impresa)',
    'poco_peso': 'portata 10, tre pagnotte (i rami «non puoi portarlo»)',
    'corpo_oro': 'l\'Avatar con 400 monete e in testa il corpo di Shamino (339.3) con le sue 65, Dupre 30 '
                 '(chi paga prima?)',
    'colletta_corpo': 'Avatar 60, Dupre 150 e il corpo di Shamino con 65 monete, Iolo 450 (la colletta)',
}


def mondi_di_prova(lst, nomi=None, **varianti):
    """I mondi di prova per un listato.

    Senza nomi: quelli della ricerca sulle botteghe (karma_basso se il dialogo legge il karma, poco_peso se usa
    CANCARRY), per ogni lavoro che il dialogo confronta con la variabile 32 (piu' 144 e «un altro», 0); poi, una
    volta sola, «ricco» con ogni bit proprio letto dal dialogo acceso da solo (bit_N), con ogni bit di un altro
    personaggio letto dal dialogo acceso da solo (bit_A_N, se sono al piu' dodici), con il karma ai due lati
    di ogni soglia confrontata (karma_K), e, se il dialogo li guarda, con l'Avatar donna (variabile 16), che sa
    il gargoyle (21), senza missione (26), con il PNG nella compagnia (INPARTY su di se'). Se il dialogo guarda
    il corpo (339), i mondi con «tutto» si rifanno anche senza corpo e senza topo (_senza_corpo), e ci sono i due
    mondi col corpo di Shamino e il suo oro dentro (corpo_oro, colletta_corpo)."""
    tutti = not nomi
    nomi = nomi or [n for n in PRESET if (n != 'karma_basso' or lst.legge_karma) and (n != 'poco_peso' or lst.usa_cancarry)
                    and (n not in PRESET_CORPO or lst.guarda_corpo)]
    if 'lavoro' in varianti or 'ora' in varianti:
        wts = [None]
    else:
        wts = sorted(lst.work_consts | {144}) if lst.work_consts else [144]
        if lst.work_consts:
            wts.append(0)
    out = []

    def aggiungi(nome, preset, wt, **extra):
        kw = dict(PRESET[preset])
        kw['scorta'] = scorta_png(lst.npc)
        kw.update(varianti)
        kw.update(extra)
        if wt is not None:
            kw['lavoro'] = wt
        out.append(Mondo(npc=lst.npc, nome=nome + ('' if len(wts) == 1 else '/%d' % wt), **kw))
    for wt in wts:
        for n in nomi:
            n = SINONIMI.get(n, n)
            aggiungi(n, n, wt)
            # chi guarda se la compagnia porta un corpo (Glen, Mole, i guaritori) parla d'altro nei mondi con tutto:
            # gli stessi mondi senza corpo e senza topo
            if tutti and lst.guarda_corpo and PRESET[n].get('tutto'):
                aggiungi(n + '_senza_corpo', n, wt, tranne=(CORPO, TOPO))
    if tutti:
        wt = 144 if 144 in wts else wts[0]
        bit0 = varianti.get('bit', {})
        for b in sorted(lst.bit_propri_letti):
            bb = dict(bit0)
            bb[lst.npc] = bb.get(lst.npc, 0) | (1 << b)
            aggiungi('bit_%d' % b, 'ricco', wt, bit=bb)
        # i bit di altri personaggi, uno alla volta (le missioni a passi, come Glen e Mole), se non sono troppi
        if len(lst.bit_altrui_letti) <= 12:
            senza = dict(tranne=(CORPO, TOPO)) if lst.guarda_corpo else {}
            for a, b in sorted(lst.bit_altrui_letti):
                bb = dict(bit0)
                bb[a] = bb.get(a, 0) | (1 << b)
                aggiungi('bit_%d_%d' % (a, b), 'ricco', wt, bit=bb, **senza)
        if 'karma' not in varianti:
            for k in lst.soglie_karma:
                aggiungi('karma_%d' % k, 'ricco', wt, karma=k)
        if 0x10 in lst.legge and 'sesso' not in varianti:
            aggiungi('donna', 'ricco', wt, sesso=1)
        if 0x15 in lst.legge and 'gargoyle' not in varianti:
            aggiungi('gargoyle', 'ricco', wt, gargoyle=1)
        if 0x1a in lst.legge and 'missione' not in varianti:
            aggiungi('senza_missione', 'ricco', wt, missione=0)
        if lst.chiede_se_in_compagnia and 'compagnia' not in varianti:
            aggiungi('in_compagnia', 'ricco', wt, compagnia=(1, 2, lst.npc) if lst.npc not in (1, 2) else (1, 2))
    return out


MAX_DOPO = 24        # mondi «dopo» al piu' in un rapporto, in tutte le passate


def bit_dopo(lst, m, flags):
    """I bit che il dialogo legge nel mondo m dopo una conversazione che ha lasciato flags (State.flags): del PNG
    e degli altri personaggi, solo quelli che il dialogo legge con FLAG (gli altri non cambiano la conversazione
    dopo), tutti se un FLAG ha attore o bit calcolati. Solo gli attori con qualche bit acceso."""
    attori = {lst.npc} | {a for a, _ in lst.bit_altrui_letti} | set(m.bit) | set(flags)
    out = {a: m.bit_di(a) for a in attori}
    out.update(flags)
    if not lst.flag_dinamici:
        maschera = defaultdict(int)
        for b in lst.bit_propri_letti:
            maschera[lst.npc] |= 1 << b
        for a, b in lst.bit_altrui_letti:
            maschera[a] |= 1 << b
        out = {a: v & maschera[a] for a, v in out.items()}
    return {a: v for a, v in out.items() if v}


def _chiave_bit(bit):
    return tuple(sorted(bit.items()))


def _resto(m):
    """Il mondo senza i bit e il nome: due mondi con lo stesso resto e gli stessi bit sono lo stesso mondo."""
    return {k: v for k, v in m.__dict__.items() if k not in ('bit', 'bit_propri', 'bit_altri', 'nome')}


def mondo_con_bit(m, bit, nome):
    """Una copia del mondo m con questi bit (e nessun bit «di serie»: bit_propri e bit_altri a 0)."""
    m2 = Mondo.__new__(Mondo)
    m2.__dict__.update(m.__dict__)
    m2.bit = dict(bit)
    m2.bit_propri = m2.bit_altri = 0
    m2.nome = nome
    return m2


def rapporto(lst, mondi, max_input=6, max_domande=3, max_stati=30000, controlla_karma=True, passate=3):
    """Fa girare il listato in ogni mondo e riassume. Restituisce un dizionario (anche per --json).

    Con passate > 1, dopo la prima visita ogni insieme di bit diverso lasciato da un percorso (contano i bit che il
    dialogo legge) diventa un mondo «dopo»: lo stesso mondo con quei bit, cioe' la conversazione successiva. Se
    sono bit del solo PNG, anche uniti a ciascun bit di un altro personaggio letto dal dialogo. E cosi' via per
    passate - 1 volte, al piu' MAX_DOPO mondi in tutto. Servono per le missioni a piu' passi (Quenton: i suoi
    bit 6 e 7, lasciati da una conversazione, e il bit 5 di Michael)."""
    t0 = time.time()
    visti = set()
    siti = {}            # (tipo, riga, chiave) -> voce
    avvisi = {}
    info_mondi = []
    karma_da_provare = {}
    mondi = list(mondi)

    def sito(tipo, riga, chiave, mondo, path, **dati):
        k = (tipo, riga, chiave)
        v = siti.get(k)
        if v is None:
            v = siti[k] = dict(tipo=tipo, riga=riga, mondi=[], esempio=list(path), **dati)
            v['_valori'] = set()
        if mondo.nome not in v['mondi']:
            v['mondi'].append(mondo.nome)
        if len(path) < len(v['esempio']):
            v['esempio'] = list(path)
        return v

    def visita(m, origine=None):
        t1 = time.time()
        segs, info = esplora(lst, m, max_input=max_input, max_domande=max_domande, max_stati=max_stati, visti=visti)
        info.update(mondo=m.nome, descrizione=m.descrivi(), secondi=round(time.time() - t1, 2))
        if origine:
            info['origine'] = origine
        info_mondi.append(info)
        riassumi(m, segs)
        return segs

    def riassumi(m, segs):
        party = set(m.compagnia)
        for sg in segs:
            path = sg.path
            ev = sg.events
            for i, e in enumerate(ev):
                k = e[0]
                if k == 'del':
                    _, riga, actor, obj, qual, qty, have = e
                    tolti = next((x[4] for x in ev[i + 1:i + 2] if x[0] == 'tolti'), min(qty, have))
                    dove = 'compagnia' if actor in party else ('png' if actor == m.npc else 'altri')
                    v = sito('preso', riga, (obj, dove), m, path, oggetto=obj, chi=dove)
                    v['_valori'].add((actor, tolti, qty))
                elif k == 'new':
                    _, riga, actor, obj, qual, qty = e
                    dove = 'compagnia' if actor in party else ('png' if actor == m.npc else 'altri')
                    v = sito('dato', riga, (obj, dove), m, path, oggetto=obj, chi=dove)
                    v['_valori'].add((actor, max(qty, 1), qual))
                elif k == 'give':
                    _, riga, obj, qual, frm, to = e
                    # gli esiti per tipo, non per posizione: fra 'give' e i suoi esiti puo' esserci un avviso
                    esito = {}
                    for x in ev[i + 1:]:
                        if x[0] == 'give':
                            break
                        if x[0] in ('tolti', 'creati'):
                            esito.setdefault(x[0], x[4])
                    tolti, creati = esito.get('tolti', 1), esito.get('creati', 1)
                    v = sito('passa', riga, obj, m, path, oggetto=obj)
                    v['_valori'].add((frm, to, tolti, creati))
                elif k == 'flag':
                    _, riga, actor, bit, on = e
                    v = sito('bit', riga, (actor, bit, on), m, path, attore=actor, bit=bit, acceso=on)
                elif k == 'karma':
                    v = sito('karma', e[1], e[2], m, path, karma=e[2])
                    if e[2] > 0 and (e[1], e[2]) not in karma_da_provare:
                        karma_da_provare[(e[1], e[2])] = (m, dict(sg.stato.flags), path)
                elif k in SERVIZI:
                    v = sito('servizio', e[1], k, m, path, servizio=k)
                    if len(e) > 2:
                        v['_valori'].add(e[2])
                elif k in ('join', 'leave'):
                    v = sito('compagnia', e[1], (k, e[2]), m, path, azione=k, attore=e[2])
                    v['_valori'].add(e[3])
                elif k == 'risorto':                        # esito come JOIN: 0 rientra, 2 no
                    v = sito('compagnia', e[1], ('rientra', e[2]), m, path, azione='rientra', attore=e[2])
                    v['_valori'].add(0 if e[3] else 2)
                elif k == 'attr':
                    v = sito('attributo', e[1], (e[2], e[3]), m, path, attributo=u6conv.OPNAMES.get(e[2]), attore=e[3])
                    v['_valori'].add(e[4])
                elif k == 'worktype':
                    v = sito('lavoro', e[1], (e[2], e[3]), m, path, attore=e[2], lavoro=e[3])
                elif k in ('avviso', 'errore', 'ignoto', 'troppi_passi', 'dati'):
                    testo = {'avviso': lambda: e[2], 'errore': lambda: 'errore: %s' % e[2],
                             'ignoto': lambda: 'istruzione sconosciuta %s' % e[2],
                             'troppi_passi': lambda: 'oltre 20000 passi senza una domanda (un ciclo?)',
                             'dati': lambda: 'l\'esecuzione entra in una tabella DATA'}[k]()
                    a = avvisi.setdefault((e[1], testo), dict(riga=e[1], testo=testo, mondi=[], esempio=list(path)))
                    if m.nome not in a['mondi']:
                        a['mondi'].append(m.nome)
                    if len(path) < len(a['esempio']):
                        a['esempio'] = list(path)
    # la prima visita, poi i mondi «dopo»: i bit lasciati da ogni percorso, da soli e con un bit altrui in piu'.
    # Contano solo i bit che il dialogo legge (bit_dopo). Un insieme di bit si prova una volta sola: prima quelli
    # lasciati nel mondo «modello» (ricco, senza corpo se il dialogo lo guarda: come i mondi bit_A_N) e nei mondi
    # come lui, poi quelli degli altri mondi, ciascuno nel suo mondo.
    tranne_modello = frozenset((CORPO, TOPO)) if lst.guarda_corpo else frozenset()   # come i mondi bit_A_N

    def simile(m):
        return m.tutto and m.chi_tutto is None
    modello = next((m for m in mondi if simile(m) and m.tranne == tranne_modello and m.lavoro == 144), None) or \
        next((m for m in mondi if simile(m) and m.lavoro == 144), None) or \
        next((m for m in mondi if simile(m)), None) or (mondi[0] if mondi else None)
    resto_modello = _resto(modello) if modello else None
    fatti = [(m, visita(m)) for m in mondi]
    provati = {_chiave_bit(bit_dopo(lst, m, {})) for m in mondi if _resto(m) == resto_modello}
    altrui = sorted(lst.bit_altrui_letti) if len(lst.bit_altrui_letti) <= 12 else []
    dopo_fatti = dopo_saltati = 0
    for _ in range(passate - 1):
        candidati = []               # (preferenza, ordine, chiave, mondo, bit, origine)
        for m, segs in fatti:
            pref = 0 if _resto(m) == resto_modello else 1
            for sg in segs:
                if sg.stato.flags:
                    bit = bit_dopo(lst, m, sg.stato.flags)
                    candidati.append((pref, len(candidati), _chiave_bit(bit), m, bit,
                                      'i bit di %s dopo --risposte %s' % (m.nome, _esempio(sg.path))))
        candidati.sort(key=lambda c: c[:2])
        scelti, uniti = [], []
        for _p, _o, k, m, bit, orig in candidati:
            if k in provati:
                continue
            provati.add(k)
            scelti.append((m, bit, orig))
            # bit propri lasciati da una conversazione x un bit di un altro (Quenton e Michael); se il mondo ha gia'
            # bit di altri non se ne aggiungono (le coppie di bit altrui moltiplicherebbero i mondi)
            if any(a != lst.npc for a in bit):
                continue
            for a, b in altrui:
                if not bit.get(a, 0) >> b & 1:
                    bb = dict(bit)
                    bb[a] = bb.get(a, 0) | (1 << b)
                    uniti.append((m, bb, orig + ', piu\' il bit %d di %s (%d)' % (b, nome_attore(a), a)))
        for m, bit, orig in uniti:
            k = _chiave_bit(bit)
            if k not in provati:
                provati.add(k)
                scelti.append((m, bit, orig))
        fatti = []
        for m, bit, orig in scelti:
            if dopo_fatti >= MAX_DOPO:
                dopo_saltati += 1
                continue
            dopo_fatti += 1
            m2 = mondo_con_bit(m, bit, 'dopo%d' % dopo_fatti)
            fatti.append((m2, visita(m2, orig)))
        if not fatti:
            break
    # karma una volta sola: con i bit accesi in quel percorso, il karma si raggiunge ancora?
    karma_check = []
    if controlla_karma:
        for (riga, n), (m, flags, path) in sorted(karma_da_provare.items()):
            bit = {a: v for a, v in flags.items()}
            if not bit:
                karma_check.append(dict(riga=riga, karma=n, bit={}, ancora=True, esempio=list(path)))
                continue
            m2 = Mondo.__new__(Mondo)
            m2.__dict__.update(m.__dict__)
            b = dict(m.bit)
            b.update(bit)
            m2.bit = b
            segs, _ = esplora(lst, m2, max_input=max_input, max_domande=max_domande, max_stati=max_stati)
            ancora = next((s.path for s in segs for e in s.events if e[0] == 'karma' and e[1] == riga), None)
            karma_check.append(dict(riga=riga, karma=n, bit={a: _bits(v) for a, v in bit.items()},
                                    ancora=ancora is not None, esempio=list(ancora or path)))
    # righe mai eseguite
    mai = []
    corrente = None
    strutturali = {OP['ENDIF'], OP['ELSE'], OP['ENDANSWER']}
    for k, t in enumerate(lst.toks + [None]):
        codice = t is not None and t.kind in ('text', 'stmt', 'textstmt', 'jump')
        if not codice or k in visti:
            if corrente and corrente['sostanza']:
                mai.append(corrente)
            corrente = None
            continue
        if corrente is None:
            corrente = dict(da=lst.line[k], a=lst.line[k], testo='', sostanza=False)
        corrente['a'] = lst.line[k]
        # un ENDANSWER dopo un JUMP, o un JUMP dopo un BYE, non e' un ramo perso
        if t.kind in ('text', 'textstmt') or (t.kind == 'stmt' and t.op not in strutturali):
            corrente['sostanza'] = True
        if not corrente['testo'] and t.kind == 'text' and t.data.strip():
            corrente['testo'] = ' '.join(t.data.decode('latin-1').split())[:70]
        elif not corrente.get('primo') and t.kind == 'textstmt' and t.op == OP['KEYWORDS']:
            corrente['primo'] = 'KEYWORDS "%s"' % t.data.decode('latin-1')
        elif not corrente.get('primo') and t.kind == 'stmt' and t.op not in strutturali:
            corrente['primo'] = u6conv.OPNAMES.get(t.op, 'OP%02X' % t.op)
    for m in mai:
        del m['sostanza']
        primo = m.pop('primo', '')
        m['testo'] = m['testo'] or primo
    # gli ADDKARMA che nessun percorso raggiunge, in nessun mondo (nemmeno in quelli «dopo»)
    karma_mai = []
    for k, t in enumerate(lst.toks):
        if t.kind == 'stmt' and t.op == OP['ADDKARMA'] and k not in visti:
            v = t.vals
            n = v[1].value if len(v) == 3 and v[1].kind in ('d3', 'd4') and v[1].loc is None else None
            karma_mai.append(dict(riga=lst.line[k], karma=n))
    voci = []
    for v in sorted(siti.values(), key=lambda v: (v['riga'], v['tipo'])):
        v['valori'] = sorted(v.pop('_valori'), key=str)
        voci.append(v)
    return dict(listato=os.path.relpath(lst.path, RADICE) if lst.path.startswith(RADICE) else lst.path,
                png=lst.npc, nome=lst.name, mod=lst.mod, byte=len(lst.bytes), mondi=info_mondi, voci=voci,
                karma_una_volta=karma_check, karma_mai=karma_mai,
                avvisi=sorted(avvisi.values(), key=lambda a: a['riga']),
                mai_eseguite=mai, limite=any(i.get('limite') for i in info_mondi),
                profondita=max_input, domande=max_domande, passate=passate, dopo_saltati=dopo_saltati,
                secondi=round(time.time() - t0, 1))


def _esempio(path):
    return ','.join(p if p else "''" for p in path) if path else '(subito)'


def _mondi_brevi(nomi, tutti):
    if len(nomi) == len(tutti):
        return 'tutti i mondi'
    fuori = [m for m in tutti if m not in nomi]
    if len(nomi) > 6 and len(fuori) < len(nomi):
        return 'tutti i mondi tranne ' + ', '.join(fuori)
    return ', '.join(nomi)


def stampa_rapporto(r, mondi, out=None):
    out = out or sys.stdout          # quello di adesso (redirect_stdout), non quello all'import
    giocatore = 'Avatar'
    w = out.write
    w('%s: %s (PNG %s)%s, %d byte di listato\n' % (r['listato'], r['nome'], r['png'], ' - modificato' if r['mod'] else '',
                                                   r['byte']))
    tutti = [i['mondo'] for i in r['mondi']]
    w('mondi provati (%d, %.1f s):\n' % (len(tutti), r['secondi']))
    for i in r['mondi']:
        w('  %-14s %s%s; %d stati%s\n' % (i['mondo'], 'con %s: ' % i['origine'] if i.get('origine') else '',
                                         i['descrizione'], i['stati'],
                                         ', VISITA INTERROTTA al limite degli stati' if i.get('limite') else ''))
    if r.get('dopo_saltati'):
        w('  (altri %d mondi «dopo» non provati: al piu\' %d per rapporto)\n' % (r['dopo_saltati'], MAX_DOPO))
    titoli = [('preso', 'Oggetti e oro tolti'), ('dato', 'Oggetti e oro dati'), ('passa', 'GIVE (da chi a chi)'),
              ('servizio', 'Servizi'), ('bit', 'Bit di dialogo'), ('karma', 'Karma'), ('compagnia', 'Compagnia'),
              ('attributo', 'Attributi'), ('lavoro', 'Lavoro cambiato')]
    for tipo, titolo in titoli:
        voci = [v for v in r['voci'] if v['tipo'] == tipo]
        if not voci:
            continue
        w('\n%s\n' % titolo)
        for v in voci:
            if tipo in ('preso', 'dato'):
                attori = sorted(set(x[0] for x in v['valori']))
                qta = sorted(set(x[1] for x in v['valori']))
                chi = ', '.join(nome_attore(a, giocatore) for a in attori)
                verbo = 'da' if tipo == 'preso' else 'a'
                desc = '%s x %s %s %s' % (nome_oggetto(v['oggetto']), '/'.join(map(str, qta[:8])) + ('...' if len(qta) > 8 else ''),
                                          verbo, chi)
                if v['chi'] == 'png':
                    desc += ' (il PNG)'
            elif tipo == 'passa':
                desc = '%s: %s' % (nome_oggetto(v['oggetto']), '; '.join(
                    '%s -> %s%s' % (nome_attore(a, giocatore), nome_attore(b, giocatore),
                                    '' if (t, c) == (1, 1) else ' (tolti %d, creati %d)' % (t, c)) for a, b, t, c in v['valori']))
            elif tipo == 'servizio':
                desc = '%s %s' % (v['servizio'].upper(), ', '.join(nome_attore(a, giocatore) for a in v['valori']))
            elif tipo == 'bit':
                desc = '%s %s (%d) bit %d' % ('SETF' if v['acceso'] else 'CLEARF', nome_attore(v['attore'], giocatore),
                                              v['attore'], v['bit'])
            elif tipo == 'karma':
                desc = '%+d' % v['karma']
            elif tipo == 'compagnia':
                desc = '%s %s: esito %s' % (v['azione'].upper(), nome_attore(v['attore'], giocatore),
                                            '/'.join(map(str, v['valori'])))
            elif tipo == 'attributo':
                desc = '%s %s +%s' % (v['attributo'], nome_attore(v['attore'], giocatore), '/'.join(map(str, v['valori'])))
            else:
                desc = 'WORKTYPE %s -> %d' % (nome_attore(v['attore'], giocatore), v['lavoro'])
            w('  riga %4d  %s\n             %s; es. --risposte %s\n' % (v['riga'], desc, _mondi_brevi(v['mondi'], tutti),
                                                                       _esempio(v['esempio'])))
    if r['karma_una_volta'] or r.get('karma_mai'):
        w('\nKarma una volta sola? (si rifa\' la visita con i bit del percorso gia\' accesi)\n')
        for k in r['karma_una_volta']:
            if not k['bit']:
                w('  riga %4d  %+d: il percorso non accende nessun bit: si ripete a ogni conversazione\n' % (k['riga'], k['karma']))
            elif k['ancora']:
                w('  riga %4d  %+d: con i bit %s ancora raggiungibile (--risposte %s): si ripete\n'
                  % (k['riga'], k['karma'], _bitdesc(k['bit']), _esempio(k['esempio'])))
            else:
                w('  riga %4d  %+d: con i bit %s non si raggiunge piu\': una volta sola\n' % (k['riga'], k['karma'], _bitdesc(k['bit'])))
        for k in r.get('karma_mai', []):
            w('  riga %4d  ADDKARMA %s: mai raggiunto in nessun mondo, nemmeno in quelli «dopo»: non verificato\n'
              % (k['riga'], '%+d' % k['karma'] if k['karma'] is not None else '(espressione)'))
    if r['avvisi']:
        w('\nAvvisi\n')
        for a in r['avvisi']:
            w('  riga %4d  %s\n             %s; es. --risposte %s\n' % (a['riga'], a['testo'], _mondi_brevi(a['mondi'], tutti),
                                                                       _esempio(a['esempio'])))
    w('\nRighe mai eseguite in nessun mondo, entro %d risposte e %d parole chiave per percorso%s\n'
      % (r['profondita'], r['domande'], ' (e una visita interrotta: allargare --stati)' if r['limite'] else ''))
    if not r['mai_eseguite']:
        w('  nessuna\n')
    for m in r['mai_eseguite']:
        w('  righe %d-%d%s\n' % (m['da'], m['a'], '  ' + m['testo'] if m['testo'] else ''))


def _bitdesc(bit):
    return ', '.join('%s (%s) %s' % (nome_attore(int(a)), a, b) for a, b in sorted(bit.items(), key=lambda x: int(x[0])))


def _comprimi(righe):
    """Blocchi di 1-4 righe ripetuti di seguito diventano uno, con «(N volte)»: i cicli delle botteghe."""
    out = []
    i = 0
    while i < len(righe):
        fatto = False
        for k in (1, 2, 3, 4):
            blocco = righe[i:i + k]
            if len(blocco) < k or any(r.startswith('>') for r in blocco):
                break
            n = 1
            while righe[i + n * k:i + (n + 1) * k] == blocco:
                n += 1
            if n >= 3:
                out.extend(blocco)
                out.append('       (le %s sopra %d volte di seguito)' % ('righe' if k > 1 else 'riga', n) if k > 1
                           else '       (%d volte di seguito)' % n)
                i += n * k
                fatto = True
                break
        if not fatto:
            out.append(righe[i])
            i += 1
    return out


def stampa_conversazione(lst, mondo, voci, st, attesa, out=None):
    out = out or sys.stdout
    g = mondo.giocatore
    righe = []
    testo = []          # testo da unire: (riga del primo pezzo, testo)

    def scarica():
        if not testo:
            return
        t = ''.join(x for _, x in testo).strip('\n')
        if t.strip():
            parti = t.split('\n')
            righe.append('%5d  %s' % (testo[0][0], parti[0]))
            righe.extend('       %s' % x for x in parti[1:])
        del testo[:]

    def r(riga, s):
        scarica()
        righe.append('%5d    %s' % (riga, s))
    for v in voci:
        if v[0] == 'risposta':
            scarica()
            righe.append('')
            righe.append('> %s' % v[2])
            continue
        if v[0] == 'nota':
            scarica()
            righe.append('  !! %s' % v[1])
            continue
        e = v[1]
        k = e[0]
        if k == 'text':
            testo.append((e[1], e[2]))
        elif k == 'look':
            r(e[1], '[Vedete: %s]' % e[2].strip('\n*'))
        elif k == 'del':
            pass
        elif k == 'tolti':
            _, riga, actor, obj, n, borsa = e[:6]
            dal_corpo = e[6] if len(e) > 6 else 0
            qq = e[7] if len(e) > 7 else ()
            r(riga, '- %s perde %d %s%s%s' % (nome_attore(actor, g), n,
                                              nome_oggetto(obj, qq[0]) if len(qq) == 1 else
                                              '%s, qualita\' %s' % (nome_oggetto(obj), '/'.join(map(str, qq))) if qq else
                                              nome_oggetto(obj),
                                              ' (%d dal corpo che porta)' % dal_corpo if dal_corpo else '',
                                              ' (da una borsa)' if borsa else ''))
        elif k == 'ripresi':
            _, riga, actor, obj, n = e
            r(riga, '+ %s riprende dal corpo %d %s' % (nome_attore(actor, g), n, nome_oggetto(obj)))
        elif k == 'risorto':
            r(e[1], '%s %s' % (nome_attore(e[2], g), 'torna in fondo alla compagnia' if e[3] else 'non rientra nella compagnia'))
        elif k == 'new':
            _, riga, actor, obj, qual, qty = e
            r(riga, '+ %s riceve %d %s' % (nome_attore(actor, g), max(qty, 1), nome_oggetto(obj, qual)))
        elif k == 'give':
            _, riga, obj, qual, frm, to = e
            r(riga, 'GIVE %s da %s a %s' % (nome_oggetto(obj, qual), nome_attore(frm, g), nome_attore(to, g)))
        elif k == 'flag':
            _, riga, actor, bit, on = e
            r(riga, '%s %s (%d) bit %d' % ('SETF' if on else 'CLEARF', nome_attore(actor, g), actor, bit))
        elif k == 'karma':
            r(e[1], 'karma %+d' % e[2])
        elif k in SERVIZI:
            r(e[1], '%s %s' % (k.upper(), nome_attore(e[2], g) if len(e) > 2 else ''))
        elif k in ('join', 'leave'):
            r(e[1], '%s %s: esito %d%s' % (k.upper(), nome_attore(e[2], g), e[3],
                                           {0: ' (fatto)', 1: ' (non sulla terraferma)', 2: ' (compagnia piena)' if k == 'join'
                                            else ' (non e\' nella compagnia)', 3: ' (gia\' nella compagnia)'}.get(e[3], '')))
        elif k == 'attr':
            r(e[1], '%s %s %+d' % (u6conv.OPNAMES.get(e[2]), nome_attore(e[3], g), e[4]))
        elif k == 'worktype':
            r(e[1], 'WORKTYPE %s -> %d' % (nome_attore(e[2], g), e[3]))
        elif k == 'ritratto':
            r(e[1], '[ritratto: %s]' % nome_attore(e[2], g))
        elif k == 'rand':
            r(e[1], 'RAND %d..%d -> %d' % e[2:])
        elif k == 'avviso':
            r(e[1], '!! %s' % e[2])
        elif k in ('errore', 'ignoto'):
            r(e[1], '!! %s %s' % (k, e[2]))
        elif k == 'troppi_passi':
            r(e[1], '!! oltre 20000 passi senza una domanda')
        elif k == 'dati':
            r(e[1], '!! l\'esecuzione entra in una tabella DATA')
        elif k == 'bye':
            r(e[1], '[BYE]')
        elif k == 'eof':
            r(e[1], '[fine del listato]')
    scarica()
    w = out.write
    w('%s: %s (PNG %s)\n%s\n\n' % (os.path.relpath(lst.path, RADICE) if lst.path.startswith(RADICE) else lst.path,
                                  lst.name, lst.npc, mondo.descrivi()))
    if mondo.lavoro == DORME:
        w('(il PNG dorme: nel gioco non risponde, «No response»)\n\n')
    for x in _comprimi(righe):
        w(x + '\n')
    if attesa is not None:
        tipo = {'ask': 'una parola', 'askc': 'un tasto fra «%s»' % attesa.allowed, 'input': 'un numero',
                'inputnum': 'una cifra', 'inputstr': 'una parola o un numero'}[attesa.kind]
        w('\n(in attesa di %s)\n' % tipo)
    w('\nIn tutto: karma %+d' % st.karma)
    if st.flags:
        w('; bit ' + ', '.join('%s (%d) %s' % (nome_attore(a, g), a, _bits(v)) for a, v in sorted(st.flags.items())))
    diff = defaultdict(int)
    for (a, o, q, b), n in st.inv.items():
        if n:
            diff[(a, o, 0 if o in IMPILABILI else q)] += n      # la qualita' conta solo per chi non si impila
    diff = {k: n for k, n in diff.items() if n}
    if diff:
        w('\ninventari: ' + '; '.join('%s %+d %s' % (nome_attore(a, g), n, nome_oggetto(o, q))
                                      for (a, o, q), n in sorted(diff.items())))
    if st.party is not None:
        w('\ncompagnia: ' + ', '.join(nome_attore(a, g) for a in st.party))
    w('\n')


def mondo_dopo(mondo, st):
    """Il mondo dopo una conversazione, in JSON: bit, inventari, compagnia, karma (per la conversazione dopo). La
    scorta del PNG, con quello che ha venduto o dato, va in 'scorta' ({'png', 'voci'}): vale se la conversazione dopo
    e' con lo stesso PNG (kw_da_json), altrimenti ogni PNG riparte dal salvataggio del pacchetto."""
    bit = dict(mondo.bit)
    bit.update(st.flags)
    oggetti = defaultdict(int)
    for k, n in mondo.base.items():
        oggetti[k] += n
    for k, n in st.inv.items():
        oggetti[k] += n
    # una voce della scorta ha una differenza in st.inv (_voci la somma a quella del mondo, se il PNG e' nella
    # compagnia e ha anche oggetti del mondo con la stessa chiave): cio' che manca si toglie prima al mondo
    scorta = {}
    for k, n in mondo.scorta.items():
        tot = oggetti.pop(k, 0) + n
        scorta[k] = max(0, min(n, tot))
        if tot > scorta[k]:
            oggetti[k] = tot - scorta[k]
    karma = max(0, min(99, mondo.karma + st.karma))       # Nuvie si ferma a 99 (core/player.cpp:240-248)
    # in ordine di comparsa, non ordinati: l'ordine dell'inventario decide quale copia prende DELETE (_voci)
    extra = {}
    if mondo.scorta:
        extra['scorta'] = dict(png=mondo.npc, voci=[[o, q, n, int(b)] for (a, o, q, b), n in scorta.items() if n > 0])
    return dict(compagnia=list(st.party or mondo.compagnia), tutto=mondo.tutto,
                oggetti=[[a, o, q, n] for (a, o, q, b), n in oggetti.items() if n > 0 and b == PRINCIPALE],
                borse=[[a, o, q, n] for (a, o, q, b), n in oggetti.items() if n > 0 and b == BORSA],
                nel_corpo=[[a, o, q, n] for (a, o, q, b), n in oggetti.items() if n > 0 and b == NEL_CORPO],
                bit={str(a): v for a, v in sorted(bit.items())}, bit_altri=mondo.bit_altri, karma=karma,
                missione=mondo.missione, portata=mondo.portata if not isinstance(mondo.portata, dict) else
                {str(a): v for a, v in mondo.portata.items()},
                feriti=mondo.feriti if isinstance(mondo.feriti, bool) else sorted(mondo.feriti),
                avvelenati=mondo.avvelenati if isinstance(mondo.avvelenati, bool) else sorted(mondo.avvelenati),
                sesso=mondo.sesso, gargoyle=mondo.gargoyle,
                nota='scritto da u6interp.py dopo %s' % ','.join(st.path), **extra)


def kw_da_json(path, npc):
    """Gli argomenti di Mondo per un file scritto da --salva-mondo (per sovrapporre le opzioni prima di crearlo)."""
    d = json.load(open(path, encoding='utf-8'))
    oggetti = [tuple(x) for x in d.get('oggetti', [])]
    oro = {}
    for a, o, q, n in oggetti:
        if o == ORO:
            oro[a] = oro.get(a, 0) + n
    kw = dict(compagnia=tuple(d.get('compagnia', (1, 2))), oro=oro, tutto=d.get('tutto', False),
              oggetti=[x for x in oggetti if x[1] != ORO], borse=[tuple(x) for x in d.get('borse', [])],
              nel_corpo=[tuple(x) for x in d.get('nel_corpo', [])],
              bit={int(a): v for a, v in d.get('bit', {}).items()}, bit_altri=d.get('bit_altri', 0),
              karma=d.get('karma', 75), missione=d.get('missione', 1), sesso=d.get('sesso', 0),
              gargoyle=d.get('gargoyle', 0), nome=os.path.basename(path),
              scorta=scorta_png(npc))
    sc = d.get('scorta')
    if isinstance(sc, dict) and sc.get('png') == npc:      # lo stesso PNG: la scorta che gli e' rimasta
        kw['scorta'] = [tuple(x) for x in sc.get('voci', [])]
    p = d.get('portata', 250)
    kw['portata'] = {int(a): v for a, v in p.items()} if isinstance(p, dict) else p
    for k in ('feriti', 'avvelenati'):
        v = d.get(k, True)
        kw[k] = v if isinstance(v, bool) else set(v)
    # il proprietario dei bit del PNG: quelli del file valgono anche per lui (bit_propri non si usa)
    return kw


def mondo_da_json(path, npc, **varianti):
    """Il mondo di un file scritto da --salva-mondo, con le varianti della riga di comando sopra: --oro si fonde
    con l'oro del file (un numero vale per ogni membro della compagnia), --oggetti, --borsa e --nel-corpo si aggiungono
    agli oggetti del file, le altre sostituiscono. Il mondo si crea dopo, cosi' inventari e lavoro (--ora) si
    ricalcolano."""
    kw = kw_da_json(path, npc)
    for k, v in varianti.items():
        if k in ('oggetti', 'borse', 'nel_corpo'):
            kw[k] = list(kw[k]) + list(v)
        elif k != 'oro':
            kw[k] = v
    if 'oro' in varianti:
        v = varianti['oro']
        oro = dict(kw['oro'])
        oro.update(v if isinstance(v, dict) else {x: v for x in kw['compagnia']})
        kw['oro'] = oro
    return Mondo(npc=npc, **kw)


# --- riga di comando -------------------------------------------------------------------------------------------

def _elenco_oggetti(testo):
    """'2:417,1:88x30,3:58.12' -> [(attore, oggetto, qualita', quantita')]."""
    out = []
    for x in filter(None, (s.strip() for s in testo.split(','))):
        m = re.fullmatch(r'(\d+):(\d+)(?:\.(\d+))?(?:x(\d+))?', x)
        if not m:
            raise SystemExit('oggetto %r: si scrive ATTORE:OGGETTO[.QUALITA][xQUANTITA], per esempio 2:417 o 1:88x30' % x)
        out.append((int(m.group(1)), int(m.group(2)), int(m.group(3) or 0), int(m.group(4) or 1)))
    return out


def _attori(testo):
    if testo in ('tutti', 'si', 'sì'):
        return True
    if testo in ('nessuno', 'no'):
        return False
    return set(int(x) for x in testo.split(',') if x)


def _per_attore(testo):
    if ':' not in testo:
        return int(testo)
    return {int(a): int(n) for a, n in (x.split(':') for x in testo.split(',') if x)}


def main(argv=None):
    ap = argparse.ArgumentParser(
        description='Esegue un listato di conversazione (.u6s) in mondi finti. Senza --risposte prova tutte le '
                    'risposte e fa il rapporto (oro, oggetti, bit, karma, righe mai eseguite).',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='mondi: ' + '; '.join('%s = %s' % kv for kv in DESCRIZIONE_PRESET.items()) +
               '; oppure un file .json scritto da --salva-mondo.')
    ap.add_argument('listato', nargs='?', help='nome, pezzo del nome, numero del PNG o percorso')
    ap.add_argument('--originale', action='store_true', help='usa src/converse anche se c\'e\' la modifica in mod/')
    ap.add_argument('--mondo', help='uno o piu\' mondi separati da virgole (senza: tutti), o un file .json scritto da '
                                    '--salva-mondo (le altre opzioni lo cambiano: --oro, --oggetti, --borsa e '
                                    '--nel-corpo si aggiungono)')
    ap.add_argument('--risposte', help='risposte separate da virgole: una conversazione sola, stampata per intero')
    ap.add_argument('--compagnia', help='attori della compagnia, per esempio 1,2,3')
    ap.add_argument('--oro', help='monete a testa, o ATTORE:N,... (per esempio 1:65,2:0)')
    ap.add_argument('--oggetti', help='ATTORE:OGGETTO[.QUALITA][xN],... nell\'inventario principale, in quest\'ordine '
                                      '(conta: DELETE prende la prima copia che trova); 2:339.3 e\' il corpo di Shamino')
    ap.add_argument('--borsa', help='come --oggetti, ma dentro una borsa')
    ap.add_argument('--nel-corpo', help='come --oggetti, ma dentro il corpo (339) che l\'attore porta, in testa '
                                        'all\'inventario se sta nel principale; con --oggetti 2:339.3 il corpo e\' di '
                                        'Shamino (3), che RESURRECT rimette nella compagnia')
    ap.add_argument('--bit', help='ATTORE:BIT,... accesi (si aggiungono al mondo); 41:3 accende il bit 3 di Penumbra')
    ap.add_argument('--karma', type=int)
    ap.add_argument('--lavoro', type=int, help='variabile 32, il lavoro del PNG (144 lavora, 145 dorme...)')
    ap.add_argument('--ora', type=int, help='ricava il lavoro dall\'agenda del PNG a quest\'ora')
    ap.add_argument('--giorno', type=int, help='giorno della settimana 1-7 per --ora (la regola del gioco originale, che la nostra '
                                               'ScummVM segue dalla F6.7)')
    ap.add_argument('--portata', help='valore iniziale di CANCARRY, a testa o ATTORE:N,...')
    ap.add_argument('--feriti', help='tutti, nessuno o un elenco di attori')
    ap.add_argument('--avvelenati', help='tutti, nessuno o un elenco di attori')
    ap.add_argument('--vicini', help='attori vicini al PNG (NPCNEARBY)')
    ap.add_argument('--a-cavallo', help='attori a cavallo (HORSED)')
    ap.add_argument('--missione', type=int, help='variabile 26 (0: «non sei in missione»)')
    ap.add_argument('--sesso', choices=('m', 'f'))
    ap.add_argument('--gargoyle', action='store_true', help='l\'Avatar sa il gargoyle (variabile 21)')
    ap.add_argument('--caso', default='0', help='RAND con --risposte: min, max, o il seme del generatore (0)')
    ap.add_argument('--profondita', type=int, default=6, help='risposte al piu\' per percorso (6)')
    ap.add_argument('--domande', type=int, default=3, help='parole chiave al piu\' per percorso (3)')
    ap.add_argument('--stati', type=int, default=30000, help='stati al piu\' per mondo (30000)')
    ap.add_argument('--passate', type=int, default=3,
                    help='rapporto: la prima visita e poi i mondi «dopo», coi bit lasciati da una conversazione (3; '
                         '1 = solo la prima)')
    ap.add_argument('--json', action='store_true', help='rapporto o conversazione in JSON (un documento solo: con '
                                                        'piu\' mondi e --risposte, una lista)')
    ap.add_argument('--salva-mondo', help='con --risposte: scrive il mondo dopo la conversazione (JSON)')
    ap.add_argument('--verifica', action='store_true', help='auto-verifica dell\'interprete')
    a = ap.parse_args(argv)
    if a.verifica:
        return 0 if verifica() else 1
    if not a.listato:
        ap.error('manca il listato')
    lst = Listato(trova_listato(a.listato, a.originale))
    varianti = {}
    if a.compagnia:
        varianti['compagnia'] = tuple(int(x) for x in a.compagnia.split(','))
    if a.oro is not None:
        varianti['oro'] = _per_attore(a.oro)
    if a.oggetti:
        varianti['oggetti'] = _elenco_oggetti(a.oggetti)
    if a.borsa:
        varianti['borse'] = _elenco_oggetti(a.borsa)
    if a.nel_corpo:
        varianti['nel_corpo'] = _elenco_oggetti(a.nel_corpo)
    for k in ('karma', 'lavoro', 'ora', 'giorno', 'missione'):
        if getattr(a, k) is not None:
            varianti[k] = getattr(a, k)
    if a.portata:
        varianti['portata'] = _per_attore(a.portata)
    for k in ('feriti', 'avvelenati'):
        if getattr(a, k):
            varianti[k] = _attori(getattr(a, k))
    if a.vicini:
        varianti['vicini'] = _attori(a.vicini)
    if a.a_cavallo:
        varianti['a_cavallo'] = _attori(a.a_cavallo)
    if a.sesso:
        varianti['sesso'] = 1 if a.sesso == 'f' else 0
    if a.gargoyle:
        varianti['gargoyle'] = 1
    bit_extra = {}
    if a.bit:
        for x in a.bit.split(','):
            att, b = x.split(':')
            bit_extra[int(att)] = bit_extra.get(int(att), 0) | (1 << int(b))
    if a.mondo and a.mondo.endswith('.json'):
        mondi = [mondo_da_json(a.mondo, lst.npc, **varianti)]
    else:
        if 'oggetti' in varianti or 'borse' in varianti or 'nel_corpo' in varianti:
            varianti.setdefault('tutto', False)       # gli oggetti dati sono tutti quelli che ci sono
        nomi = a.mondo.split(',') if a.mondo else None
        if a.risposte is not None:
            nomi = nomi or ['ricco']
            if 'lavoro' not in varianti and 'ora' not in varianti:
                varianti['lavoro'] = 144          # una conversazione sola: il PNG al lavoro
        for n in nomi or []:
            if SINONIMI.get(n, n) not in PRESET:
                ap.error('mondo sconosciuto %r (ci sono: %s)' % (n, ', '.join(PRESET)))
        mondi = mondi_di_prova(lst, nomi, **varianti)
    for m in mondi:
        for att, v in bit_extra.items():
            m.bit[att] = m.bit_di(att) | v
    if a.risposte is not None:
        if a.salva_mondo and len(mondi) > 1:
            ap.error('--salva-mondo vuole un mondo solo (ne sono stati dati %d)' % len(mondi))
        risposte = [x.strip() for x in a.risposte.split(',')] if a.risposte else []
        uscita = []
        for m in mondi:
            voci, st, attesa = conversa(lst, m, risposte, a.caso)
            if a.json:
                uscita.append(dict(mondo=m.nome, eventi=[list(v[1]) if v[0] == 'evento' else list(v) for v in voci],
                                   karma=st.karma, bit={x: v for x, v in st.flags.items()},
                                   in_attesa=attesa.kind if attesa else None))
            else:
                stampa_conversazione(lst, m, voci, st, attesa)
            if a.salva_mondo:
                with open(a.salva_mondo, 'w', encoding='utf-8') as f:
                    json.dump(mondo_dopo(m, st), f, ensure_ascii=False, indent=1)
                # con --json lo stdout e' solo JSON
                print('mondo dopo la conversazione scritto in %s' % a.salva_mondo, file=sys.stderr if a.json else sys.stdout)
        if a.json:
            # un documento solo: l'oggetto della conversazione, o la lista se i mondi sono piu' d'uno
            print(json.dumps(uscita[0] if len(uscita) == 1 else uscita, ensure_ascii=False, indent=1))
        return 0
    r = rapporto(lst, mondi, max_input=a.profondita, max_domande=a.domande, max_stati=a.stati, passate=a.passate)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1, default=str))
    else:
        stampa_rapporto(r, mondi)
    return 0


# --- auto-verifica ----------------------------------------------------------------------------------------------

def _prova(corpo):
    return Listato(testo='    SIDENT 7 "Prova"\n' + corpo)


def _testi(voci):
    return [v[1][2] for v in voci if v[0] == 'evento' and v[1][0] == 'text']


def _eventi(voci, tipo):
    return [v[1] for v in voci if v[0] == 'evento' and v[1][0] == tipo]


def verifica(tutti=True):
    """Collaudo dell'interprete: regole del motore su listati finti, poi i listati veri della F5.7 e della F6."""
    esiti = []

    def ok(nome, cond, dettaglio=''):
        esiti.append(bool(cond))
        print('%s %s%s' % ('ok ' if cond else 'NO ', nome, '' if cond else '  <- %s' % (dettaglio,)))

    base = dict(compagnia=(1, 2), oro=5000, nome='prova')
    # parole chiave: vince la prima; una risposta senza JUMP salta le altre fino a ENDANSWER; prefisso
    kw = _prova('L000:\n    ASK\n    KEYWORDS "name"\n    ANSWER\n    TEXT "nome"\n    KEYWORDS "thank"\n    ANSWER\n'
                '    TEXT "grazie"\n    KEYWORDS "name,job"\n    ANSWER\n    TEXT "mai"\n    ENDANSWER\n    TEXT "dopo"\n'
                '    JUMP L000\n')
    m = Mondo(npc=7, **base)
    ok('KEYWORDS: vince la prima, poi si salta a ENDANSWER e si prosegue', _testi(conversa(kw, m, ['name'])[0]) == ['nome', 'dopo'])
    ok('KEYWORDS: la chiave e\' l\'inizio della parola, senza maiuscole', _testi(conversa(kw, m, ['NAMES'])[0]) == ['nome', 'dopo'])
    ok('KEYWORDS: «nam» non risponde a «name»', _testi(conversa(kw, m, ['nam'])[0]) == ['dopo'])
    ok('KEYWORDS: «than» non risponde a «thank»', _testi(conversa(kw, m, ['than'])[0]) == ['dopo'])
    ok('risposta vuota = bye', conversa(kw, m, [''])[1].input == 'bye')
    # IF/ELSE/ENDIF e aritmetica senza segno a 32 bit
    ar = _prova('    DECL 1 VAR\n    ASSIGN d3:0 d3:1 SUB EVAL\n    IF 1 VAR d3:5 GT EVAL\n    TEXT "grande"\n    ELSE\n'
                '    TEXT "piccolo"\n    ENDIF\n    TEXT "#1"\n')
    ok('0 - 1 vale 4294967295 (converse_value a 32 bit)', _testi(conversa(ar, m, [])[0]) == ['grande', '4294967295'])
    # OBJINPARTY: il portatore o 32769; 32769 come attore diventa 1
    oi = _prova('    DECL 0 VAR\n    ASSIGN d4:417 d3:0 OBJINPARTY EVAL\n    TEXT "#0"\n'
                '    DELETE 0 VAR EVAL d4:417 EVAL d3:0 EVAL d3:1 EVAL\n')
    v, st, _ = conversa(oi, Mondo(npc=7, oggetti=[(2, 417, 0, 1)], **base), [])
    ok('OBJINPARTY restituisce chi porta l\'oggetto (Dupre, 2)', _testi(v) == ['2'])
    ok('DELETE dal portatore', _eventi(v, 'tolti') == [('tolti', 5, 2, 417, 1, False, 0, (0,))], _eventi(v, 'tolti'))
    v, st, _ = conversa(oi, Mondo(npc=7, **base), [])
    ok('OBJINPARTY senza portatore: 32769', _testi(v) == ['32769'])
    ok('32769 come attore: Nuvie lo tronca a 1 (avviso)', any('troncato a 1' in e[2] for e in _eventi(v, 'avviso')))
    # GIVE da una borsa: lo prende anche da li'
    gv = _prova('    GIVE d4:242 EVAL d3:0 EVAL d3:2 EVAL d3:235 EVAL\n    IF d3:235 d4:242 d3:0 HASOBJ EVAL\n'
                '    TEXT "arrivato"\n    ELSE\n    TEXT "non arrivato"\n    ENDIF\n')
    v, _, _ = conversa(gv, Mondo(npc=7, borse=[(2, 242, 0, 1)], **base), [])
    ok('GIVE da una borsa: l\'oggetto arriva, senza avvisi', _testi(v) == ['arrivato'] and not _eventi(v, 'avviso'))
    v, _, _ = conversa(gv, Mondo(npc=7, **base), [])
    ok('GIVE senza l\'oggetto: Nuvie lo crea lo stesso (avviso)', _testi(v) == ['arrivato'] and _eventi(v, 'avviso'))
    # NEW di 0 pezzi: di un oggetto che si impila niente, come nel gioco originale (dalla F6.8:
    # core/converse_interpret.cpp:526-530); di uno che non si impila (la chiave 64/5) uno, perche'
    # Actor::inventory_new_object lo crea (actors/actor.cpp:835-840)
    nz = _prova('    NEW d3:1 EVAL d3:88 EVAL d3:0 EVAL d3:0 EVAL\n    NEW d3:1 EVAL d3:64 EVAL d3:5 EVAL d3:0 EVAL\n')
    v, st, _ = conversa(nz, Mondo(npc=7, **base), [])
    ris = ({k: n for k, n in st.inv.items() if n}, [e[3:6] for e in _eventi(v, 'new')])
    ok('NEW di 0 monete: niente (nemmeno l\'evento); la chiave 64/5 con 0: una',
       ris == ({(1, 64, 5, False): 1}, [(64, 5, 0)]), ris)
    # la colletta di Fentrissa per un atto, che non basta, col listato originale (nave da 350; Avatar 100, Dupre 100,
    # Shamino 0, Iolo 50): Iolo perde le sue 50 monete e Shamino resta a 0, come nel gioco originale (col binario
    # della F6.7, come Nuvie, se ne ritrovava una: mappa/studio/_lavoro/f6/prove/f66/fix-generatore/esiti/
    # fx_fentrissa_2226_1)
    fe = Listato(trova_listato('B022_Fentrissa', True))
    v, st, _ = conversa(fe, Mondo(npc=121, compagnia=(1, 2, 3, 4), oro={1: 100, 2: 100, 3: 0, 4: 50},
                                  scorta=scorta_png(121), nome='fentrissa'), ['ship', '1', 'y', 'bye'])
    oro = defaultdict(int)
    for (a, o, q, b), n in st.inv.items():
        if o == ORO:
            oro[a] += n
    ris = ({a: n for a, n in oro.items() if n}, any('hasn\'t enough money' in t for t in _testi(v)))
    ok('Fentrissa, la colletta che non basta: Iolo -50 e Shamino a 0', ris == ({4: -50}, True), ris)
    # tabelle DATA (interi e stringhe) e INDEXOF
    db = _prova('    ASK\n    DECL 1 SVAR\n    ASSIGN d2@L001 d3:2 DATA EVAL\n    DECL 2 VAR\n    ASSIGN d2@L000 d3:1 DATA EVAL\n'
                '    DECL 3 VAR\n    ASSIGN d2@L001 d3:35 INDEXOF EVAL\n    TEXT "$1 #2 #3"\n    BYE\nL000:\n'
                '    DATA "\\x04\\x00\\x03\\x00\\x06\\x00"\nL001:\n    DATA "Mead\\x00Ale\\x00Wine\\x00\\xb8"\n')
    ok('DATA: stringa, intero, e INDEXOF sulle prime 4 lettere', _testi(conversa(db, m, ['ales'])[0]) == ['Wine 3 1'],
       _testi(conversa(db, m, ['ales'])[0]))
    # la variabile chiesta con INPUT la riscrive la risposta dopo (assign_input)
    ip = _prova('    INPUT 4 VAR\n    TEXT "#4"\n    ASKC "yn"\n    TEXT "#4"\n')
    v, _, _ = conversa(ip, m, ['12', 'y'])
    ok('INPUT, poi ASKC: Nuvie riscrive la variabile (avviso)', _testi(v) == ['12', '0'] and _eventi(v, 'avviso'))
    # RAND: la visita prova tutti gli esiti, e un ciclo «finche' cambia» finisce
    rd = _prova('    IF d3:1 d3:2 RAND d3:1 EQ EVAL\n    TEXT "uno"\n    ELSE\n    TEXT "due"\n    ENDIF\n    DECL 1 VAR\n'
                '    ASSIGN d3:1 d3:10 RAND EVAL\nL000:\n    DECL 2 VAR\n    ASSIGN d3:1 d3:10 RAND EVAL\n'
                '    IF 2 VAR 1 VAR EQ EVAL\n    JUMP L000\n    ENDIF\n    TEXT "fine"\n')
    segs, _ = esplora(rd, m)
    testi = set(e[2] for sg in segs for e in sg.events if e[0] == 'text')
    ok('RAND: la visita prova ogni esito; il ciclo «ritira finche\' cambia» finisce', testi == {'uno', 'due', 'fine'}, testi)
    # i pesi veri: oro a un decimo, CANCARRY che cala
    pz = _prova('    TEXT "#1"\n    DECL 1 VAR\n    ASSIGN d3:88 d3:30 WEIGHT d3:128 d3:2 WEIGHT ADD EVAL\n    TEXT "#1"\n'
                '    NEW d3:1 EVAL d3:128 EVAL d3:0 EVAL d3:3 EVAL\n    DECL 1 VAR\n    ASSIGN d3:1 CANCARRY EVAL\n    TEXT "#1"\n')
    ok('WEIGHT (30 monete = 3, 2 pagnotte = 6) e CANCARRY dopo 3 pagnotte', _testi(conversa(pz, Mondo(npc=7, portata=100, **base), [])[0])
       == ['0', '9', '91'], _testi(conversa(pz, Mondo(npc=7, portata=100, **base), [])[0]))
    # il rapporto legge gli esiti di un GIVE per tipo: da una borsa, uno tolto e uno creato
    r = rapporto(gv, [Mondo(npc=7, borse=[(2, 242, 0, 1)], **base)], passate=1)
    passa = [v['valori'] for v in r['voci'] if v['tipo'] == 'passa']
    ok('rapporto, GIVE da una borsa: tolti 1, creati 1', passa == [[(2, 7, 1, 1)]], passa)
    # le soglie del karma secondo il confronto
    sk = {}
    for nome, cond in (('GT', '20 VAR d3:40 GT'), ('GE', '20 VAR d3:40 GE'), ('LT girato', 'd3:40 20 VAR LT'),
                       ('EQ', '20 VAR d3:40 EQ'), ('LE', '20 VAR d3:40 LE')):
        sk[nome] = _prova('    IF %s EVAL\n    TEXT "si"\n    ENDIF\n' % cond).soglie_karma
    ok('soglie del karma: > e <= fra 40 e 41, >= fra 39 e 40, == 39/40/41, «40 < karma» come «karma > 40»',
       sk == {'GT': [40, 41], 'GE': [39, 40], 'LT girato': [40, 41], 'EQ': [39, 40, 41], 'LE': [40, 41]}, sk)
    # RESURRECT toglie il corpo (o il topo) a chi lo porta
    rs = _prova('    DECL 0 VAR\n    ASSIGN d4:339 d3:0 OBJINPARTY EVAL\n    RESURRECT 0 VAR EVAL\n'
                '    IF d4:339 d3:0 OBJINPARTY d4:32769 EQ EVAL\n    TEXT "nessun corpo"\n    ENDIF\n')
    v, _, _ = conversa(rs, Mondo(npc=7, borse=[(2, 339, 0, 1)], **base), [])
    ok('RESURRECT: il corpo nella borsa di Dupre si cancella', _testi(v) == ['nessun corpo']
       and [e[2:5] for e in _eventi(v, 'tolti')] == [(2, 339, 1)], _eventi(v, 'tolti'))
    v, _, _ = conversa(rs, Mondo(npc=7, oggetti=[(1, 354, 0, 1)], **base), [])
    ok('RESURRECT: senza corpo si cancella il topo di chi lo porta', [e[2:5] for e in _eventi(v, 'tolti')] == [(1, 354, 1)],
       _eventi(v, 'tolti'))

    # --- borse, qualita', ordine dell'inventario, corpi ---
    def avvisi(v, pezzo=''):
        return [e[2] for e in _eventi(v, 'avviso') if pezzo in e[2]]
    # DELETE di un oggetto che non si impila da una borsa
    rb = _prova('    DELETE d3:2 EVAL d4:243 EVAL d3:0 EVAL d3:1 EVAL\n')
    v, st, _ = conversa(rb, Mondo(npc=7, borse=[(2, 243, 0, 1)], **base), [])
    ris = ([e[4:6] for e in _eventi(v, 'tolti')], st.inv.get((2, 243, 0, True)), avvisi(v))
    ok('DELETE di una runa dalla borsa di Dupre: tolta, senza avvisi', ris == ([(1, True)], -1, []), ris)
    # la qualita': due chiavi 64 nella borsa di Dupre, 13 e poi 11 o 11 e poi 13; dalla F6.5 (D52 a) ScummVM
    # confronta la qualita' come il gioco originale
    qd = _prova('    DELETE d3:2 EVAL d3:64 EVAL d3:11 EVAL d3:1 EVAL\n    DECL 0 VAR\n'
                '    ASSIGN d3:64 d3:11 OBJINPARTY EVAL\n    DECL 1 VAR\n    ASSIGN d3:64 d3:13 OBJINPARTY EVAL\n'
                '    TEXT "#0 #1"\n')
    chiavi = [(2, 64, 13, 1), (2, 64, 11, 1)]
    ris = []
    for ordine in (chiavi, chiavi[::-1]):
        v, st, _ = conversa(qd, Mondo(npc=7, borse=ordine, **base), [])
        ris.append((_testi(v), st.inv.get((2, 64, 11, True)), st.inv.get((2, 64, 13, True)), avvisi(v)))
    ok('qualita\' (dalla F6.5): DELETE 64/11 toglie la 11 in tutti e due gli ordini; '
       'poi OBJINPARTY(64,11) = 32769, (64,13) = Dupre; senza avvisi', ris == [(['32769 2'], -1, None, [])] * 2, ris)
    gq = _prova('    GIVE d3:64 EVAL d3:11 EVAL d3:2 EVAL d3:235 EVAL\n')
    ris = []
    for ordine in (chiavi, chiavi[::-1]):
        v, st, _ = conversa(gq, Mondo(npc=7, **dict(base, oggetti=ordine)), [])
        ris.append((st.inv.get((2, 64, 11, False)), st.inv.get((2, 64, 13, False)), st.inv.get((7, 64, 11, False)),
                    avvisi(v)))
    ok('GIVE 64/11 (dalla F6.5): Dupre da\' la 11 e tiene la 13, nei due ordini',
       ris == [(-1, None, 1, [])] * 2, ris)
    v, st, _ = conversa(gq, Mondo(npc=7, **dict(base, oggetti=[(2, 64, 13, 1)])), [])
    ok('GIVE 64/11 con la sola 64/13: Dupre la tiene, la 64/11 arriva lo stesso, e l\'avviso lo dice',
       st.inv.get((7, 64, 11, False)) == 1 and not st.inv.get((2, 64, 13, False))
       and avvisi(v, 'solo con un\'altra qualita\''), (st.inv, avvisi(v)))
    # la qualita' 0 trova ogni qualita' (il corpo 339/3 di Shamino col 339/0)
    q0 = _prova('    DECL 0 VAR\n    ASSIGN d3:64 d3:0 OBJINPARTY EVAL\n    DELETE 0 VAR EVAL d3:64 EVAL d3:0 EVAL d3:1 EVAL\n'
                '    TEXT "#0"\n')
    v, st, _ = conversa(q0, Mondo(npc=7, borse=chiavi, **base), [])
    ris = (_testi(v), st.inv.get((2, 64, 13, True)), st.inv.get((2, 64, 11, True)))
    ok('qualita\' 0: OBJINPARTY e DELETE prendono la prima chiave, la 13', ris == (['2'], -1, None), ris)
    im = _prova('    DELETE d3:1 EVAL d3:88 EVAL d3:1 EVAL d4:400 EVAL\n    DECL 0 VAR\n'
                '    ASSIGN d3:88 d3:1 OBJINPARTY EVAL\n    TEXT "#0"\n')
    v, st, _ = conversa(im, Mondo(npc=7, compagnia=(1,), oro=465, nome='prova'), [])
    ris = (st.inv.get((1, ORO, 0, False)), _testi(v)[-1:], avvisi(v))
    ok('oggetti che si impilano: la qualita\' non si confronta (DELETE di 400 monete con qualita\' 1; OBJINPARTY 88/1 '
       'trova l\'Avatar)', ris == (-400, ['1'], []), ris)
    # l'ordine: il corpo raccolto sta in testa, DELETE prende prima l'oro che ha dentro; in borsa no
    oc = _prova('    DECL 0 VAR\n    ASSIGN d4:339 d3:0 OBJINPARTY EVAL\n    DECL 1 VAR\n    ASSIGN 0 VAR d3:88 OBJCOUNT EVAL\n'
                '    DELETE 0 VAR EVAL d3:88 EVAL d3:0 EVAL d4:400 EVAL\n    DECL 2 VAR\n    ASSIGN 0 VAR d3:88 OBJCOUNT EVAL\n'
                '    TEXT "#0 #1 #2"\n')
    v, st, _ = conversa(oc, Mondo(npc=7, compagnia=(1, 2), oro={1: 400, 2: 30}, oggetti=[(1, CORPO, 3, 1)],
                                  nel_corpo=[(1, ORO, 0, 65)], nome='corpo in testa'), [])
    ris = (_testi(v), st.inv.get((1, ORO, 0, NEL_CORPO)), st.inv.get((1, ORO, 0, False)), len(avvisi(v, 'paga il morto')))
    ok('il corpo in testa: DELETE di 400 monete prende prima le 65 del corpo; OBJCOUNT 465 e poi 65; avviso',
       ris == (['1 465 65'], -65, -335, 1), ris)
    v, st, _ = conversa(oc, Mondo(npc=7, compagnia=(1, 2), oro={1: 0, 2: 400}, borse=[(2, CORPO, 3, 1)],
                                  nel_corpo=[(2, ORO, 0, 65)], nome='corpo in borsa'), [])
    ok('col corpo in una borsa e l\'oro sciolto prima, DELETE prende la pila sciolta; le 65 restano nel corpo',
       _testi(v) == ['2 465 65'] and st.inv.get((2, ORO, 0, False)) == -400 and not st.inv.get((2, ORO, 0, NEL_CORPO))
       and not avvisi(v), (_testi(v), st.inv))
    # RESURRECT: il corpo esce anche da una borsa; il morto rientra in fondo con cio' che c'era nel corpo
    rz = _prova('    RESURRECT d3:0 EVAL\n')
    v, st, _ = conversa(rz, Mondo(npc=7, compagnia=(1, 2, 4), oro={1: 0, 2: 0, 4: 15}, borse=[(2, CORPO, 3, 1), (2, ORO, 0, 30)],
                                  nel_corpo=[(2, ORO, 0, 400)], nome='risorto'), [])
    ok('RESURRECT: il corpo di Shamino esce dalla borsa di Dupre senza avvisi; Shamino torna in fondo alla '
       'compagnia con le 400 monete che erano nel corpo', st.party == (1, 2, 4, 3) and st.inv.get((3, ORO, 0, False)) == 400
       and st.inv.get((2, ORO, 0, NEL_CORPO)) == -400 and st.inv.get((2, CORPO, 3, True)) == -1 and not avvisi(v),
       (st.party, st.inv, avvisi(v)))
    v, st, _ = conversa(rz, Mondo(npc=7, compagnia=(1, 2, 4, 5, 6, 8, 9, 10), oggetti=[(2, CORPO, 3, 1)], nome='piena'), [])
    ok('RESURRECT con la compagnia piena: Shamino non rientra, e l\'avviso lo dice',
       st.party is None and avvisi(v, 'compagnia piena'), (st.party, avvisi(v)))

    # --- i listati veri ---
    try:
        sh = Listato(trova_listato('B054_Shubin'))
        sh0 = Listato(trova_listato('B054_Shubin', originale=True))
    except SystemExit as e:
        ok('listati di Shubin', False, e)
        return False
    if sh.mod:
        v, st, _ = conversa(sh, Mondo(npc=153, oggetti=[(2, 417, 0, 1)], **base), ['drag', 'y', 'drag', 'y'])
        ok('Shubin (F6): l\'uovo lo da\' Dupre, karma +5 una volta, bit 1', st.karma == 5 and st.flags.get(153, 0) & 2
           and [e[2] for e in _eventi(v, 'tolti')] == [2], (st.karma, st.flags))
        r = rapporto(sh, mondi_di_prova(sh), max_input=4, max_domande=2)
        ok('Shubin (F6): il rapporto dice karma una volta sola', r['karma_una_volta'] and not any(k['ancora'] for k in r['karma_una_volta']))
    v, st, _ = conversa(sh0, Mondo(npc=153, oggetti=[(2, 417, 0, 1)], **base), ['drag', 'y', 'drag', 'y'])
    ok('Shubin originale: uovo di Dupre, karma +5 a ogni consegna e l\'avviso sul DELETE (il difetto della F5.7)',
       st.karma == 10 and any('DELETE chiede 1' in e[2] for e in _eventi(v, 'avviso')))
    cu = Listato(trova_listato('A025_Cullen'))
    cu0 = Listato(trova_listato('A025_Cullen', originale=True))
    solo65 = dict(compagnia=(1,), oro=65, nome='solo')

    def pane(l, risposte, **kw):
        v, st, _ = conversa(l, Mondo(npc=25, **dict(solo65, **kw)), risposte)
        return sum(n for (a, o, q, b), n in st.inv.items() if o == 128)
    if cu.mod:
        ok('Cullen (F5.7): 65 monete, 25 pagnotte chieste: 21 e una in regalo', pane(cu, ['buy', '1', '25', 'n']) == 22)
        ok('Cullen (F5.7): 5 chieste, 5 date', pane(cu, ['buy', '1', '5', 'n']) == 5)
    ok('Cullen originale: 65 monete, 11 pagnotte; 5 chieste, 4 date', pane(cu0, ['buy', '1', '25', 'n']) == 11
       and pane(cu0, ['buy', '1', '5', 'n']) == 4)
    pe = Listato(trova_listato('A041_Penumbra'))
    if pe.mod:
        v, st, _ = conversa(pe, Mondo(npc=41, **base), ['aura', 'y'])
        ok('Penumbra (F5.7): 5 monete, karma 75 = quarta fascia, bit 3', st.flags.get(41, 0) == 0b1001
           and [e[4] for e in _eventi(v, 'tolti')] == [5], st.flags)
    mo, gl = Listato(trova_listato('B079_Mole')), Listato(trova_listato('B047_Glen'))
    mo0, gl0 = Listato(trova_listato('B079_Mole', True)), Listato(trova_listato('B047_Glen', True))

    def premio(mole, glen):
        _, st, _ = conversa(mole, Mondo(npc=178, oggetti=[(1, 104, 0, 1)], **base), ['shov', 'y', 'bye'])
        bit = dict(st.flags)
        v, _, _ = conversa(glen, Mondo(npc=146, bit=bit, **base), ['bye'])
        return any('reward' in t for t in _testi(v))
    if mo.mod and gl.mod:
        ok('Mole e Glen (F5.7): dopo la pala Glen parla della ricompensa', premio(mo, gl))
    ok('Mole e Glen originali: dopo la pala la ricompensa non si sente piu\'', not premio(mo0, gl0))
    bl, bl0 = Listato(trova_listato('B065_Beh_Lem')), Listato(trova_listato('B065_Beh_Lem', True))
    piena = dict(compagnia=(1, 2, 3, 4, 10, 11, 12, 13), oro=5000, gargoyle=1, nome='piena')
    v0, _, _ = conversa(bl0, Mondo(npc=164, **piena), ['join'])
    ok('Beh Lem originale: l\'IF annidato (bug_originali.md) e\' segnalato', any('IF dentro un IF' in e[2] for e in _eventi(v0, 'avviso')))
    if bl.mod:
        v, st, _ = conversa(bl, Mondo(npc=164, **piena), ['join'])
        ok('Beh Lem (F5.7): con la compagnia piena l\'ultimo compagno esce e Beh Lem entra',
           not _eventi(v, 'avviso') and st.party == (1, 2, 3, 4, 10, 11, 12, 164), st.party)
    # Tara: una resurrezione per corpo, poi «nessuno e' morto» (il corpo non resta in compagnia)
    ta = Listato(trova_listato('A065_Tara'))
    tara = dict(compagnia=(1, 2), oro={1: 1000}, nome='prova')
    v, st, _ = conversa(ta, Mondo(npc=65, oggetti=[(2, 339, 0, 1)], **tara), ['y', 'y'])
    v2, _, _ = conversa(ta, Mondo(npc=65, oggetti=[(2, 339, 0, 1)], **tara), ['y', 'n', 'resu'])
    ok('Tara: un corpo, una resurrezione e 400 monete; poi «none of your party is dead»',
       len(_eventi(v, 'resurrect')) == 1 and not any('another slain' in t for t in _testi(v))
       and sum(n for (a, o, q, b), n in st.inv.items() if o == ORO) == -400
       and any('none of your party is dead' in t for t in _testi(v2)), (_eventi(v, 'resurrect'), st.inv))
    v, st, _ = conversa(ta, Mondo(npc=65, oggetti=[(2, 339, 0, 2)], **tara), ['y', 'y', 'y'])
    ok('Tara: due corpi, due resurrezioni e 800 monete', len(_eventi(v, 'resurrect')) == 2
       and sum(n for (a, o, q, b), n in st.inv.items() if o == ORO) == -800, st.inv)
    # Tiberius col listato vero. Il listato e' quello originale: la F6.5 (D32 a, D53 a) fa pagare le 400 monete in mod/
    ti = Listato(trova_listato('A026_Tiberius', True))

    def tiberius(**kw):
        v, st, _ = conversa(ti, Mondo(npc=26, lavoro=144, nome='tiberius', **kw), ['y'])
        oro = defaultdict(int)
        for (a, o, q, b), n in st.inv.items():
            if o == ORO and n:
                oro[a] += n
        return (dict(oro), st.party, len(_eventi(v, 'resurrect')), avvisi(v), _testi(v))
    morto = dict(compagnia=(1, 2, 4), borse=[(2, CORPO, 3, 1), (2, ORO, 0, 30)])
    r = tiberius(oro={1: 0, 2: 400, 4: 0}, **morto)
    ok('Tiberius: Dupre con 430 monete e il corpo in borsa, resurrezione gratis, Shamino in fondo alla compagnia',
       r[:4] == ({}, (1, 2, 4, 3), 1, []), r[:4])
    r = tiberius(oro={1: 0, 2: 0, 4: 15}, nel_corpo=[(2, ORO, 0, 400)], **morto)
    ok('Tiberius: le 400 monete nel corpo bastano, e tornano a Shamino',
       r[:4] == ({2: -400, 3: 400}, (1, 2, 4, 3), 1, []), r[:4])
    r = tiberius(oro={1: 100, 2: 0, 4: 300}, **morto)
    ok('Tiberius: la colletta toglie 400 monete esatte, anche dalla borsa di Dupre',
       r[:3] == ({1: -100, 2: -30, 4: -270}, (1, 2, 4, 3), 1), r[:3])
    r = tiberius(oro={1: 0, 2: 0, 4: 15}, **morto)
    ok('Tiberius: con 45 monete in tutto «355 gold pieces short», niente cambia',
       r[:3] == ({}, None, 0) and any('355' in t for t in r[4]), r[:3])
    d3 = dict(compagnia=(1, 2, 4), oro={1: 60, 2: 150, 4: 450}, oggetti=[(2, CORPO, 3, 1)])
    r = tiberius(nel_corpo=[(2, ORO, 0, 65)], **d3)
    ok('Tiberius: la colletta prende anche le 65 monete del corpo, Iolo resta con 325; l\'avviso dice che paga il morto',
       r[0] == {1: -60, 2: -215, 4: -125} and any('paga il morto' in a for a in r[3]), r[:4])
    r = tiberius(**d3)
    ok('Tiberius: senza oro nel corpo la colletta prende 400 monete della compagnia, Iolo resta con 260',
       r[0] == {1: -60, 2: -150, 4: -190} and not r[3], r[:4])
    # Pridgarm: la chiave della cella 64/11
    pr = Listato(trova_listato('A061_Pridgarm', True))
    g1 = dict(compagnia=(1, 2), oro=5000, oggetti=[(2, 64, 13, 1), (2, 64, 11, 1)], bit={61: 4}, nome='chiavi')
    v, st, _ = conversa(pr, Mondo(npc=61, **g1), ['y'])
    ok('Pridgarm: riprende la 64/11 e Dupre tiene la 13; karma +7, bit 2 spento', st.karma == 7
       and st.inv.get((2, 64, 11, False)) == -1 and not st.inv.get((2, 64, 13, False)) and not st.flags.get(61, 0) & 4,
       (st.karma, st.inv))
    ris = []
    for ordine in (g1['oggetti'], g1['oggetti'][::-1]):
        v, st, _ = conversa(pr, Mondo(npc=61, **dict(g1, oggetti=ordine)), ['y'])
        ris.append((st.karma, st.inv.get((2, 64, 11, False)), st.inv.get((2, 64, 13, False)), avvisi(v)))
    ok('Pridgarm (dalla F6.5, D52 a): riprende la 64/11 nei due ordini, Dupre tiene la 13, senza avvisi',
       ris == [(7, -1, None, [])] * 2, ris)
    porta = dict(g1, oggetti=[(2, 64, 13, 1)])
    v, st, _ = conversa(pr, Mondo(npc=61, **porta), ['y'])
    ris = (st.karma, any('where is it' in t for t in _testi(v)), st.inv.get((2, 64, 13, False)))
    ok('Pridgarm con una chiave di porta sola: «Well, where is it?», niente karma e la chiave resta (dalla F6.5)',
       ris == (0, True, None), ris)
    v, st, _ = conversa(pr, Mondo(npc=61, **dict(g1, oggetti=[], borse=[(2, 64, 11, 1)])), ['y'])
    ok('Pridgarm con la chiave in borsa: la chiave esce dalla borsa, karma +7, senza avvisi',
       st.karma == 7 and st.inv.get((2, 64, 11, True)) == -1 and not avvisi(v), (st.karma, st.inv, avvisi(v)))
    # gli altri dialoghi che passano una qualita' (D52 a, PROGETTO_F6.md §4.2)
    def parla(listato, risposte, **kw):
        v, st, _ = conversa(listato, Mondo(**kw), risposte)
        return v, st
    def ha_testo(v, pezzo):
        return any(pezzo in t for t in _testi(v))
    # la lettera di permesso (152/121): un'altra pergamena non basta; con le due, esce la 121
    lettera = dict(npc=61, compagnia=(1, 2), oro=5000, scorta=scorta_png(61), nome='lettera')
    v, st = parla(pr, ['perm', 'y', 'bye'], **dict(lettera, oggetti=[(1, 152, 7, 1)]))
    ok('Pridgarm, la lettera 152/121: con la sola pergamena 152/7 «Gotta have a letter», niente chiave',
       ha_testo(v, 'Gotta have a letter') and not st.inv.get((1, 152, 7, False)) and not st.inv.get((1, 64, 11, False)),
       (_testi(v), st.inv))
    v, st = parla(pr, ['perm', 'y', 'bye'], **dict(lettera, oggetti=[(1, 152, 7, 1), (1, 152, 121, 1)]))
    ok('Pridgarm, la lettera: con 152/7 e poi 152/121 toglie la 121, l\'Avatar tiene la 7 e riceve la 64/11, karma -5',
       st.inv.get((1, 152, 121, False)) == -1 and not st.inv.get((1, 152, 7, False))
       and st.inv.get((1, 64, 11, False)) == 1 and st.karma == -5, (st.inv, st.karma))
    # Lord British: la chiave del castello 64/1 (L007, col bit 7) e il libro 151/75, Il mago di Oz (L010)
    lb = Listato(trova_listato('A005_Lord_British'))
    lbm = dict(npc=5, compagnia=(1, 2), oro=5000, bit={5: 0x80}, portata=500, nome='lb')
    v, st = parla(lb, ['bye'], **dict(lbm, oggetti=[(1, 64, 13, 1)]))
    ok('Lord British: con la sola chiave 64/13 «misplaced thy key», e la 64/1 nuova',
       ha_testo(v, 'misplaced thy key') and st.inv.get((1, 64, 1, False)) == 1, (_testi(v)[:2], st.inv))
    v, st = parla(lb, ['bye'], **dict(lbm, oggetti=[(1, 64, 13, 1), (2, 64, 1, 1)]))
    ok('Lord British: con la 64/1 di Dupre niente chiave nuova', not ha_testo(v, 'misplaced'), _testi(v)[:2])
    v, st = parla(lb, ['wiza', 'y', 'bye'], **dict(lbm, oggetti=[(1, 64, 1, 1), (1, 151, 70, 1)]))
    ok('Lord British: col solo libro 151/70 «run across it», nessun libro tolto',
       ha_testo(v, 'run across it') and not st.inv.get((1, 151, 70, False)), (_testi(v), st.inv))
    v, st = parla(lb, ['wiza', 'y', 'bye'], **dict(lbm, oggetti=[(1, 64, 1, 1), (1, 151, 70, 1), (1, 151, 75, 1)]))
    ok('Lord British: con 151/70 e poi 151/75 «found a copy», toglie la 75 e lascia la 70',
       ha_testo(v, 'found a copy') and st.inv.get((1, 151, 75, False)) == -1 and not st.inv.get((1, 151, 70, False)),
       st.inv)
    # Dr Cat: il libro di Snilwit 151/70 (L036), al bar (lavoro 144)
    dc = Listato(trova_listato('B011_Dr__Cat'))
    dcm = dict(npc=110, lavoro=144, compagnia=(1, 2), oro=5000, portata=500, nome='drcat')
    v, st = parla(dc, ['snil', 'y', 'bye'], **dict(dcm, oggetti=[(1, 151, 75, 1)]))
    ok('Dr Cat: col solo libro 151/75 «You must be mistaken», niente oro',
       ha_testo(v, 'must be mistaken') and not st.inv.get((1, 151, 75, False)), _testi(v))
    v, st = parla(dc, ['snil', 'y', 'bye'], **dict(dcm, oggetti=[(1, 151, 75, 1), (1, 151, 70, 1)]))
    ok('Dr Cat: con 151/75 e poi 151/70 compra la 70 e lascia la 75',
       st.inv.get((1, 151, 70, False)) == -1 and not st.inv.get((1, 151, 75, False)), st.inv)
    # il fuoco fatuo (201): col bit 7 e il Libro dei Mantra Perduti 151/77 propone lo scambio; un altro libro no
    wi = Listato(trova_listato('B102_Wisp'))
    wim = dict(npc=201, compagnia=(1, 2), oro=5000, bit={201: 0x80}, nome='wisp')
    v, st = parla(wi, ['bye'], **dict(wim, oggetti=[(1, 151, 75, 1)]))
    ok('fuoco fatuo: col bit 7 e il solo libro 151/75 niente scambio (il saluto)',
       not ha_testo(v, 'Lost Mantras') and ha_testo(v, 'Xorinite'), _testi(v)[:1])
    v, st = parla(wi, ['n', 'bye'], **dict(wim, oggetti=[(1, 151, 75, 1), (2, 151, 77, 1)]))
    ok('fuoco fatuo: col 151/77 di Dupre propone lo scambio', ha_testo(v, 'Lost Mantras'), _testi(v)[:1])
    # Quenton (F3): Seance e' l'incantesimo 58/72; un altro incantesimo non basta
    qu = Listato(trova_listato('A091_Quenton'))
    if qu.mod:
        reag = [(1, o, 0, 1) for o in (66, 69, 70, 71, 72)]
        v, st = parla(qu, ['sean', 'bye'], npc=91, compagnia=(1, 2), oro=5000, borse=[(1, 58, 1, 1)], oggetti=reag, nome='q')
        ok('Quenton: con l\'incantesimo 58/1 «You know no spell», i reagenti restano',
           ha_testo(v, 'know no spell') and not any(st.inv.get((1, o, 0, False)) for o in (66, 69, 70, 71, 72)),
           (_testi(v)[-2:], st.inv))
        v, st = parla(qu, ['sean', 'bye'], npc=91, compagnia=(1, 2), oro=5000, borse=[(1, 58, 1, 1), (1, 58, 72, 1)],
                      oggetti=reag, nome='q')
        ok('Quenton: con 58/1 e 58/72 «Kal Mani Corp», i cinque reagenti tolti, bit 7',
           ha_testo(v, 'Kal Mani Corp') and all(st.inv.get((1, o, 0, False)) == -1 for o in (66, 69, 70, 71, 72))
           and st.flags.get(91, 0) & 0x80, (_testi(v)[-2:], st.inv))
    # Shubin e Papa' (F5.7 e F6): l'uovo e il pesce nella borsa di Dupre, senza avvisi
    v, st, _ = conversa(sh, Mondo(npc=153, borse=[(2, 417, 0, 1)], **base), ['drag', 'y', 'drag', 'y'])
    ris = (st.karma, st.inv.get((2, 417, 0, True)), any('tease' in t for t in _testi(v)), avvisi(v))
    ok('Shubin: l\'uovo esce dalla borsa di Dupre, +5 una volta, poi «do not tease», senza avvisi',
       not sh.mod or ris == (5, -1, True, []), ris)
    pa = Listato(trova_listato('B044_Papa'))
    v, st, _ = conversa(pa, Mondo(npc=143, borse=[(2, 265, 0, 1)], bit={143: 1}, scorta=scorta_png(143), **base), ['y'])
    ris = (st.inv.get((2, 265, 0, True)), st.inv.get((1, 64, 13, False)), st.inv.get((143, 64, 13, False)), avvisi(v))
    ok('Papa\' (F5.7): il pesce esce dalla borsa di Dupre, la chiave 64/13 di Papa\' (quella del salvataggio del '
       'pacchetto) arriva all\'Avatar, senza avvisi', ris == (-1, 1, -1, []), ris)
    # la scorta del PNG con le qualita' vere (correzione «motore» della F6.5): i maestri d'ascia vendono gli atti
    # 149 per qualita' (Peer: 3 e 4 le navi, 130 e 131 le scialuppe). Nel gioco, col binario della F6.5, «skif» tre
    # volte: la 149/130, la 149/131, poi «Sorry, I sold you my last skiff.»; Peer tiene la 3 e la 4
    # (mappa/studio/_lavoro/f6/prove/f62/col-motore/esiti/peer_tre_scialuppe_dopo_1)
    ok('scorta del PNG dal salvataggio del pacchetto: Peer porta gli atti 149/3, 149/4, 149/130, 149/131',
       scorta_png(53) == [(149, 3, 1, PRINCIPALE), (149, 4, 1, PRINCIPALE), (149, 130, 1, PRINCIPALE),
                          (149, 131, 1, PRINCIPALE)], scorta_png(53))
    tre = ['skif', 'y', 'skif', 'y', 'skif', 'y', 'bye']
    for orig in (False, True):
        pe = Listato(trova_listato('A053_Peer', orig))
        v, st, _ = conversa(pe, Mondo(npc=53, compagnia=(1,), scorta=scorta_png(53), nome='peer'), tre)
        ris = ([e[7] for e in _eventi(v, 'tolti') if e[2] == 53], sum('sold you my last skiff' in t for t in _testi(v)),
               sorted((k[2], n) for k, n in st.inv.items() if k[0] == 53 and n), avvisi(v))
        ok('Peer%s, «skif» tre volte: la 149/130, poi la 149/131, poi «Sorry, I sold you my last skiff.»; tiene la 3 '
           'e la 4; senza avvisi' % (' originale' if orig else ''),
           ris == ([(130,), (131,)], 1, [(130, -1), (131, -1)], []), ris)
    # una scorta senza qualita' (numeri, o senza ul6/SAVEGAME): IGNOTA risponde a ogni qualita', con l'avviso
    v, st, _ = conversa(pe, Mondo(npc=53, compagnia=(1,), scorta=[149] * 4, nome='peer'), tre)
    ris = ([e[3] for e in _eventi(v, 'give')], sorted({e[2].split(' ')[0] for e in _eventi(v, 'avviso')
                                                       if 'non si sa' in e[2]}))
    ok('scorta senza qualita\': Peer vende tre volte la 149/130, e l\'avviso lo dice per HASOBJ e GIVE',
       ris == ([130, 130, 130], ['GIVE', 'HASOBJ']), ris)
    # Quenton (F3): il karma vuole i suoi bit 6 e 7, lasciati da una conversazione, e il bit 5 di Michael
    qu = Listato(trova_listato('A091_Quenton'))
    if qu.mod:
        r = rapporto(qu, mondi_di_prova(qu), max_input=4, max_domande=2)
        kk = [k for k in r['karma_una_volta'] if k['riga'] == 126]
        ok('Quenton (F3): i mondi «dopo» raggiungono il karma +10 (riga 126), una volta sola',
           kk and not kk[0]['ancora'] and not r['karma_mai'] and not any(m['da'] <= 126 <= m['a'] for m in r['mai_eseguite']),
           (r['karma_una_volta'], r['karma_mai'], r['mai_eseguite']))
        r1 = rapporto(qu, mondi_di_prova(qu), max_input=4, max_domande=2, passate=1)
        ok('Quenton (F3): senza i mondi «dopo» l\'ADDKARMA della riga 126 e\' fra quelli mai raggiunti',
           [k['riga'] for k in r1['karma_mai']] == [126], r1['karma_mai'])
    an = Listato(trova_listato('A015_Anya', True))
    v, _, _ = conversa(an, Mondo(npc=15, compagnia=(1, 2), oro={1: 5000}, borse=[(2, 88, 0, 30)]), ['ale', '2', 'y'])
    ok('Anya: Dupre paga la birra con l\'oro della borsa (riga 226)', [(e[1], e[4], e[5]) for e in _eventi(v, 'tolti')] == [(226, 3, True)])
    # riga di comando: --mondo file.json con le opzioni sopra, e --json che da' un documento solo
    import contextlib
    import io
    import tempfile
    cartella = tempfile.mkdtemp(prefix='u6interp-')
    try:
        mj = os.path.join(cartella, 'm.json')
        with contextlib.redirect_stdout(io.StringIO()):
            main(['B079_Mole', '--mondo', 'base', '--oggetti', '1:104', '--risposte', 'shov,y,bye', '--salva-mondo', mj])

        def testa(argv):          # la seconda riga della conversazione stampata: il mondo
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                main(argv)
            return buf.getvalue().split('\n')[1]
        d = testa(['B047_Glen', '--mondo', mj, '--risposte', 'bye'])
        dj = json.load(open(mj, encoding='utf-8'))
        dj['motore'] = 'scummvm'          # un file scritto da una versione di prima: la voce si ignora
        json.dump(dj, open(mj, 'w', encoding='utf-8'))
        ok('--salva-mondo e --mondo file.json: un file con la vecchia voce «motore» da\' lo stesso mondo',
           'motore' not in d and testa(['B047_Glen', '--mondo', mj, '--risposte', 'bye']) == d, d)
        d = testa(['B047_Glen', '--mondo', mj, '--oro', '1:7', '--oggetti', '1:339', '--risposte', 'bye'])
        ok('--mondo file.json con --oro e --oggetti: valgono', 'oro 1:7,2:5000' in d and 'oggetti 1:339' in d, d)
        with contextlib.redirect_stdout(io.StringIO()):
            main(['A026_Tiberius', '--originale', '--compagnia', '1,2,4', '--oro', '1:0,2:0,4:15', '--borsa',
                  '2:339.3,2:88x30', '--nel-corpo', '2:88x400', '--risposte', 'y', '--salva-mondo', mj])
        dj = json.load(open(mj, encoding='utf-8'))
        ok('--nel-corpo e --salva-mondo: dopo la resurrezione Shamino e\' nella compagnia con le 400 monete del corpo',
           dj['compagnia'] == [1, 2, 4, 3] and [3, ORO, 0, 400] in dj['oggetti'] and not dj['nel_corpo']
           and [2, ORO, 0, 30] in dj['borse'], dj)
        # la scorta che resta al PNG passa al mondo dopo: Peer non rivende la scialuppa gia' venduta
        with contextlib.redirect_stdout(io.StringIO()):
            main(['A053_Peer', '--mondo', 'base', '--compagnia', '1', '--risposte', 'skif,y,bye', '--salva-mondo', mj])
        dj = json.load(open(mj, encoding='utf-8'))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            main(['A053_Peer', '--mondo', mj, '--risposte', 'skif,y,skif,y,bye'])
        t = buf.getvalue()
        ok('--salva-mondo con la scorta del PNG: dopo la 149/130 Peer vende la 149/131, poi «sold you my last skiff»',
           dj.get('scorta') == {'png': 53, 'voci': [[149, 3, 1, 0], [149, 4, 1, 0], [149, 131, 1, 0]]}
           and [1, 149, 130, 1] in dj['oggetti'] and 'GIVE atto di propriet\xe0 navale (149.131)' in t
           and '(149.130) da Peer' not in t and 'sold you my last skiff' in t, (dj.get('scorta'), t[-600:]))
        for argv in (['A091_Quenton', '--mondo', 'base,ricco', '--risposte', 'sean,bye', '--json'],
                     ['B079_Mole', '--mondo', 'base', '--oggetti', '1:104', '--risposte', 'shov,y,bye', '--json',
                      '--salva-mondo', mj]):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                main(argv)
            try:
                json.loads(buf.getvalue())
                valido = True
            except ValueError as e:
                valido = e
            ok('--json %s: un documento JSON valido' % ' '.join(argv[1:5]), valido is True, valido)
    finally:
        for f in os.listdir(cartella):
            os.remove(os.path.join(cartella, f))
        os.rmdir(cartella)
    # compatibilita' con la ricerca
    segs, info = explore(an, World(npc=15, party=(1, 2)), max_inputs=3, max_states=500)
    ok('compatibilita\': explore() da\' (percorso, eventi) e i DELETE hanno 7 campi',
       segs and all(isinstance(p, tuple) for p, _ in segs) and all(len(e) == 7 for _, ev in segs for e in ev if e[0] == 'del')
       and set(info) >= {'stati', 'passi', 'troncato'})
    if tutti:
        errori = []
        n = 0
        for f in sorted(os.listdir(SRC)):
            if not f.endswith('.u6s'):
                continue
            for p in sorted({os.path.join(SRC, f), trova_listato(f)}):
                n += 1
                try:
                    l = Listato(p)
                    segs, _ = esplora(l, Mondo(npc=l.npc, tutto=True, scorta=scorta_png(l.npc), **base), max_input=3,
                                      max_domande=1, max_stati=400)
                except Exception as e:      # noqa: BLE001 - si vuole sapere quale listato rompe l'interprete
                    errori.append('%s: %s' % (f, e))
                    continue
                for sg in segs:
                    for e in sg.events:
                        if e[0] in ('errore', 'ignoto', 'dati'):
                            errori.append('%s riga %s: %s' % (os.path.relpath(p, RADICE), e[1], e))
        ok('tutti i %d listati (src e mod) girano senza errori, istruzioni ignote o tabelle eseguite' % n, not errori,
           '; '.join(sorted(set(errori))[:5]))
    print('%d prove, %d fallite' % (len(esiti), esiti.count(False)))
    return all(esiti)


if __name__ == '__main__':
    sys.exit(main())
