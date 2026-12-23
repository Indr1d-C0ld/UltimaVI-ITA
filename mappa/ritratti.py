#!/usr/bin/env python3
"""Ritratti personali di Ultima VI (F5.3, decisione D17a): i ritratti caricati dal sito al posto di quelli del
gioco, sempre reversibili.

Uso:
  ritratti.py applica    [--sito CARTELLA_WEB] [--gioco CARTELLA] [--originali CARTELLA]
  ritratti.py ripristina [--sito CARTELLA_WEB] [--gioco CARTELLA] [--originali CARTELLA]
  ritratti.py valida     [--sito CARTELLA_WEB] [--originali CARTELLA] [FILE.png ...]
  ritratti.py storico    [--sito CARTELLA_WEB] [--istante ISO|SECONDI]

  --sito       la cartella del sito, come il cronista (di serie $U6_SITO o sito/ del progetto)
  --gioco      la cartella da cui si gioca (di serie build/ul6 del progetto)
  --originali  il gioco originale, mai scritto (di serie ul6/ del progetto)

Dove stanno i ritratti. PORTRAIT.A (voci 0-97), PORTRAIT.B (voci 0-95) e PORTRAIT.Z (le 12 facce dell'Avatar)
sono librerie con offset a 32 bit; ogni voce e' l'LZW di Origin di 56x64 byte, un indice della tavolozza per pixel
(N:portraits/portrait_u6.cpp:127-155, misure in portrait.h). ScummVM li apre dalla cartella del gioco
(config_get_path, portrait_u6.cpp:57-71: il --path di gioca.sh, cioe' build/ul6): riscrivendo quei tre file cambiano
i ritratti nel gioco, senza toccare il motore.
ScummVM apre le tre librerie all'avvio e le tiene aperte (U6Lib_n::open, files/u6_lib_n.cpp:41-65): qui si
sostituiscono con un file nuovo e un rename, quindi un gioco gia' acceso continuerebbe a leggere i vecchi; per
questo, con un gioco acceso, 'applica' non cambia niente (punto 0) e il cambio vale dall'avvio dopo.

Le chiavi (le stesse della tabella ritratti di appunti.sqlite e dei nomi dei file):
  png-NNN   NNN a tre cifre, 002-255: la voce NNN-1 di PORTRAIT.A seguita da PORTRAIT.B (A se NNN-1 < 98, se no la
            voce NNN-99 di B), cioe' lo stesso numero di web/assets/u6/ritratti/NNN.png. Per quasi tutti i PNG e'
            il numero dell'attore; le eccezioni sono in PortraitU6::get_portrait_num (portrait_u6.cpp:89-125):
            Exodus (attore 188) usa la 191, le guardie la 193, il fuoco fatuo la 192, i gargoyle senza nome la
            194; gli altari (192-200) non ne hanno. Il gioco ha 194 voci: png-195..255 si rifiutano.
  avatar-K  K 0-11: la voce K di PORTRAIT.Z, web/assets/u6/ritratti/avatar-K.png. Quale usa l'Avatar lo dice il
            byte 0x1c72 di OBJLIST (1-12; 0 vale 1: PortraitU6::load, portrait_u6.cpp:78-86).

I colori ammessi. La tavolozza U6PAL convertita come nel sito (v*4 + v//16, web/assets/u6/tavolozza.json), meno gli
indici che il motore fa ruotare, e0-ef sempre e f0-fb a giri alterni (GamePalette::rotatePalette,
screen/game_palette.cpp:144-156: il ritratto lampeggerebbe come un braciere), e meno ff, che la vista del dialogo
disegna trasparente (PortraitView::Display, views/portrait_view.cpp:126, blit con trans; Screen::blit16 salta 0xff).
Un colore che la tavolozza ha anche a un indice ammesso vale (il nero di fc e fd e' lo 00, il bianco di ff lo 0f):
ogni colore diventa l'indice ammesso piu' basso che lo porta. I ritratti originali non usano mai f0-ff.
Le stesse regole stanno in inc/api_ritratti.php (il controllo al caricamento) e in assets/ritratti.js (la riduzione
nel browser): chi ne cambia una cambia le altre.

Il percorso. Il sito (inc/api_ritratti.php) salva il PNG in privato/appunti/ritratti/<chiave>.png e una riga nella
tabella ritratti (chiave, caricato, attivo) di privato/appunti/appunti.sqlite. 'applica', che il lanciatore chiama
prima di avviare il gioco:
  0. se un gioco sta usando i ritratti di quella cartella (un processo tiene aperto un PORTRAIT.*, anche gia'
     sostituito: ScummVM li tiene per tutta la partita) non tocca niente: un
     secondo lanciatore gioca con i ritratti del primo, e i cambiamenti valgono dall'avvio dopo;
  1. legge la tabella da una copia di appunti.sqlite presa senza mai aprirla come database: il file si apre con
     O_NOFOLLOW (un link simbolico si rifiuta), si controlla che sia un file regolare, si prende il lucchetto
     condiviso di SQLite (gli stessi byte della VFS unix: mentre si legge nessuno puo' scriverlo) e lo si copia in
     memoria (sqlite3 deserialize). Cosi' nessun giornale, -wal o -shm nella cartella di Apache viene aperto o
     creato. Una scrittura in corso o interrotta (il -journal c'e') si aspetta per qualche secondo. Lo SCHEMA non e'
     fidato (il file e' di Apache): 'ritratti' deve essere una tabella con lo schema del sito (SQL_RITRATTI), letta
     in sola lettura, senza indici, senza ORDER BY, con un LIMIT, un tempo massimo, nessun file temporaneo e valori
     brevi (tabella_ritratti); una VIEW, una tabella virtuale o altro valgono «appunti illeggibili»;
  2. convalida ogni ritratto attivo: aperto con O_NOFOLLOW relativo alla cartella gia' aperta (anche
     privato/appunti/ritratti si apre cosi'), file regolare, al piu' 64 KB, PNG 56x64 senza trasparenze, solo colori
     ammessi; diventa una fila di 3584 indici;
  3. ricostruisce PORTRAIT.A, .B e .Z partendo SEMPRE dagli originali di ul6/ e sostituendo solo le voci dei
     ritratti validi e attivi (tools/u6lib.py, tools/u6lzw.py: una libreria senza sostituzioni esce identica byte
     per byte all'originale); in build/ul6 scrive solo i file che cambiano, con un file temporaneo e un rename,
     tenendo i permessi di quello che c'era;
  4. copia i ritratti applicati in privato/ritratti/<chiave>.png (PNG a 8 bit indicizzato con la tavolozza U6PAL
     convertita come nel sito) e toglie gli altri: privato/ritratti/ contiene esattamente i ritratti che il gioco ha
     adesso;
  5. aggiorna lo storico (sotto): una voce aperta per ogni ritratto nuovo PRIMA di scrivere i file del gioco, e
     chiuse quelle dei ritratti tolti DOPO; se lo storico non si puo' aggiornare, i file del gioco non si toccano.
     Se dopo la scrittura un processo tiene aperto un PORTRAIT.* sostituito (un gioco partito proprio fra il punto 0
     e la scrittura, che mostra ancora quelli di prima) le voci vecchie restano aperte fino al prossimo 'applica';
  6. scrive privato/ritratti/stato.json.
Se appunti.sqlite non si legge (occupato oltre l'attesa, una scrittura interrotta, rovinato, un link simbolico, uno
schema inatteso), si rimettono i ritratti dell'ultima volta, quelli di privato/ritratti/, riconvalidati: una build
che ha ricopiato build/ul6 dagli originali (tools/u6it.py) li ritrova comunque. Senza appunti.sqlite non c'e' nessun
ritratto personale, e tornano gli originali.

'ripristina' riscrive i tre file dagli originali (identici byte per byte, e lo si controlla), toglie i ritratti da
privato/ritratti/ e chiude le voci aperte dello storico; con un gioco acceso si rifiuta. Il lanciatore dopo li
rimette: per togliere un ritratto per sempre lo si spegne o lo si elimina dal sito. 'valida' controlla senza
scrivere niente: i file dati, oppure i caricati della tabella. 'storico' mostra lo storico, o con --istante i
ritratti che erano nel gioco a quell'istante.

LO STORICO (i ritratti nel tempo: una schermata va confrontata con i ritratti che il gioco aveva quando e' stata
scattata, non con quelli di quando la si archivia, che possono essere cambiati o spenti nel frattempo).
privato/ritratti/storico.json = [{"chiave", "sha256", "file": "storico/<sha256>.png", "da": ISO UTC, "a": ISO UTC o
null}], una voce per ogni ritratto personale applicato e il periodo in cui e' stato nei file del gioco: da =
applicazione, a = sostituzione, spegnimento, eliminazione o ripristino (null: c'e' ancora). Gli estremi si
arrotondano al secondo verso l'esterno e valgono compresi: un periodo puo' essere un po' piu' largo del vero, mai
piu' stretto. La copia privato/ritratti/storico/<sha256>.png (sha256 dei byte del file; 8 bit indicizzato come
privato/ritratti/<chiave>.png, piu' un blocco tEXt 'u6-chiave') non si cancella mai: qualche schermata, anche una
ancora nella cartella d'arrivo, puo' riferirsi a lei; sono pochi KB l'una. Lo stesso ritratto spento e riacceso ha
due voci e una sola copia. Il campo in piu' "ricostruita": true c'e' solo nelle voci di una ricostruzione. Se
storico.json manca (il primo 'applica' dopo la versione senza storico) i ritratti di privato/ritratti/ entrano con
'da' l'ora in cui la loro copia e' stata scritta; se non si legge lo si mette da parte (storico.json.guasto-ISTANTE)
e lo si ricostruisce dalle copie, ognuna attiva dalla sua data fino ad adesso. L'Archivio (archivio.py) decide
ritratto_personale con i ritratti attivi all'istante dello scatto (attivi_allora qui sotto); se lo storico manca o
non si legge, per prudenza, ritratto_personale = 1 appena esiste un ritratto personale.

privato/ritratti/stato.json (lo legge l'API, azione 'ritratti'):
  {"aggiornato": ISO, "comando": "applica"|"ripristina", "esito": "ok"|"errore", "errore": testo|null,
   "appunti": "letti"|"assenti"|"illeggibili: ...", "gioco": cartella,
   "file": {"PORTRAIT.A": "originale"|"sostituito", ...}, "applicati": [chiave, ...],
   "chiavi": {chiave: {"esito": "applicato"|"spento"|"rifiutato"|"conservato", "motivo": testo|null,
                       "caricato": ISO|null, "impronta": sha256 del file caricato|null}},
   "storico": "letto"|"nuovo"|"ricostruito ..."|null}
  "conservato" e' un ritratto rimesso dall'ultima volta perche' gli appunti non si leggevano; l'impronta e' quella
  del file caricato che era stato convalidato (il sito la confronta col file di adesso).

Uscita: 0 fatto (anche con ritratti rifiutati: stanno in stato.json), 1 errore, 2 uso sbagliato. Un errore non deve
impedire di giocare: il lanciatore prosegue comunque.

Permessi. Gira come chi gioca, con umask 027 (file nuovi 640; il gruppo viene dal setgid di privato/, cosi'
il sito legge stato.json). Non scrive mai in privato/appunti/ (e' di Apache) e non vi segue link simbolici: ogni
componente si apre con O_NOFOLLOW relativo al descrittore della cartella che lo contiene, e non si fida dello
schema di appunti.sqlite (punto 1). Un lucchetto (flock sulla cartella privato/ritratti) tiene fuori un secondo
'applica' lanciato insieme; lo storico lo scrive solo chi lo tiene.

Per il cronista (Archivio, ritratto_personale): attivi_allora(privato, istante) da' {sha256: {chiave, file, indici}}
dei ritratti nei file del gioco a quell'istante secondo lo storico (None se manca o non si legge: prudenza);
leggi_storico(privato) le voci; personali(privato) {chiave: 3584 indici} dei ritratti applicati adesso;
tavolozza_motore(originali, motore) i 256 colori con cui ogni motore li mostra: ScummVM converte U6PAL con v<<2
(GamePalette::loadPaletteIntoBuffer, screen/game_palette.cpp:132-134: il bianco e' fcfcfc), il sito con v*4 + v//16.
Nel collaudo F5.3 (ScummVM di scummvm-it su Xvfb, impostazioni grafiche di serie) la schermata di Alt+S e' la finestra
640x480, cioe' 2x in orizzontale e 2,4x in verticale (correzione d'aspetto), e i colori passano per RGB565: v<<2
ridotto a 5-6-5 bit e riallargato ripetendo i bit alti ('ScummVM-565'). Con questa tavolozza, campionando il centro
di ogni pixel di gioco, il ritratto personale dell'Avatar si ritrovava esatto (3584 pixel su 3584, in 176,16 della
scheda del personaggio). Con un'altra grafica (OpenGL a 32 bit) i colori possono essere quelli di 'ScummVM'.
"""
import argparse
import datetime
import errno
import fcntl
import hashlib
import io
import json
import math
import os
import re
import sqlite3
import stat
import sys
import time

from PIL import Image, PngImagePlugin

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, '..', 'tools'))
import u6lib    # noqa: E402
import u6lzw    # noqa: E402
sys.path.insert(0, QUI)
from archivio import attivo_fra    # noqa: E402  (la stessa regola dell'Archivio per i ritratti di uno scatto)

GIOCO = os.path.join(QUI, '..', 'build', 'ul6')
ORIGINALI = os.path.join(QUI, '..', 'ul6')
LARGO, ALTO = 56, 64
LIBRERIE = ('PORTRAIT.A', 'PORTRAIT.B', 'PORTRAIT.Z')
VOCI_A = 98                       # PORTRAIT.A: le voci 0-97; da 98 in poi PORTRAIT.B (portrait_u6.cpp:140-145)
# \Z e non $: in Python $ accetta anche un a-capo finale ('png-004\n')
CHIAVE = re.compile(r'^(?:png-(?:00[2-9]|0[1-9][0-9]|1[0-9][0-9]|2[0-4][0-9]|25[0-5])|avatar-(?:[0-9]|1[01]))\Z')
MASSIMO_PNG = 65536               # come RITRATTI_MASSIMO di inc/api_ritratti.php
MASSIMO_APPUNTI = 64 << 20        # oltre, appunti.sqlite non e' quello del sito
ATTESA_APPUNTI = 3.0              # secondi, come il busy_timeout di api.php
ATTESA_LUCCHETTO = 30.0
# i byte che la VFS unix di SQLite blocca (os_unix.c): PENDING_BYTE, e da PENDING_BYTE+2 i 510 byte del lucchetto
# condiviso. Chi legge li blocca in lettura; chi scrive, per portare le pagine nel file, in scrittura
SQLITE_PENDING = 0x40000000
SQLITE_CONDIVISO, SQLITE_CONDIVISO_LUNGO = SQLITE_PENDING + 2, 510
PNG_FIRMA = b'\x89PNG\r\n\x1a\n'
# lo schema della tabella ritratti come lo crea il sito (inc/api_ritratti.php e db() di api.php), confrontato a meno
# di spazi e maiuscole: chi cambia la tabella la' la cambia anche qui (se no gli appunti valgono illeggibili)
SQL_RITRATTI = ('CREATE TABLE ritratti (chiave TEXT PRIMARY KEY, caricato TEXT NOT NULL, '
                'attivo INTEGER NOT NULL DEFAULT 1)')
RIGHE_MASSIME = 1000              # le chiavi valide sono 266: oltre, la tabella non e' quella del sito
TEMPO_LETTURA = 2.0               # secondi per tutte le istruzioni SQLite sulla copia (progress handler)
VALORE_MASSIMO = 65536            # byte di un valore o di una riga (SQLITE_LIMIT_LENGTH), e di un'istruzione
# lo storico dei ritratti applicati (vedi in testa)
STORICO = 'storico.json'
CARTELLA_STORICO = 'storico'
STORICO_MASSIMO = 4 << 20         # come MAX_STORICO di archivio.py (oltre: illeggibile, e si ricostruisce dalle copie)
TESTO_CHIAVE = 'u6-chiave'        # il blocco tEXt delle copie dello storico: la chiave, per ricostruirlo
ISTANTE = re.compile(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\Z')
IMPRONTA = re.compile(r'^[0-9a-f]{64}\Z')
COPIA_STORICO = re.compile(r'^([0-9a-f]{64})\.png\Z')


def esclusi(i):
    """Gli indici che un ritratto non puo' usare: quelli che ruotano (e0-fb) e il trasparente dei dialoghi (ff)."""
    return 0xe0 <= i <= 0xfb or i == 0xff


class Rifiuto(Exception):
    """Un ritratto caricato che non si puo' applicare: il motivo va in stato.json."""


class AppuntiIlleggibili(Exception):
    pass


def perche(e):
    """Il motivo di un errore del sistema, in italiano per i casi che contano qui."""
    return {errno.ELOOP: 'e\' un collegamento simbolico', errno.ENOTDIR: 'non e\' una cartella (o e\' un collegamento)',
            errno.EACCES: 'permesso negato', errno.ENOENT: 'non esiste'}.get(e.errno, e.strerror or str(e))


def adesso():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def iso(t, su=False):
    """Un istante (secondi dal 1970) in ISO UTC al secondo: per difetto, o per eccesso con su=True (gli estremi dei
    periodi dello storico si arrotondano verso l'esterno)."""
    s = math.ceil(t) if su else math.floor(t)
    return datetime.datetime.fromtimestamp(s, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def secondi(testo):
    """Da ISO UTC ('AAAA-MM-GGTHH:MM:SSZ') a secondi dal 1970."""
    return datetime.datetime.strptime(testo, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).timestamp()


# ------------------------------------------------------------------ tavolozza
def leggi_tavolozza(originali):
    d = open(os.path.join(originali, 'U6PAL'), 'rb').read()
    if len(d) < 768:
        raise ValueError('U6PAL troppo corta')
    return d[:768]


def tavolozza_motore(originali, motore='sito'):
    """I 256 colori (r, g, b) con cui si vede U6PAL: 'ScummVM' v<<2; 'ScummVM-565' lo stesso passato per uno
    schermo RGB565 (le schermate del collaudo, vedi in testa); 'sito' (e i PNG di qui) v*4 + v//16."""
    d = leggi_tavolozza(originali)
    if motore in ('ScummVM', 'ScummVM-565'):
        pal = [(d[i] << 2, d[i + 1] << 2, d[i + 2] << 2) for i in range(0, 768, 3)]
        if motore == 'ScummVM':
            return pal
        a5 = lambda v: ((v >> 3) << 3) | (v >> 5)        # noqa: E731
        a6 = lambda v: ((v >> 2) << 2) | (v >> 6)        # noqa: E731
        return [(a5(r), a6(g), a5(b)) for r, g, b in pal]
    return [tuple(v * 4 + v // 16 for v in d[i:i + 3]) for i in range(0, 768, 3)]


def ammessi(pal):
    """(r, g, b) -> l'indice ammesso piu' basso con quel colore."""
    m = {}
    for i, c in enumerate(pal):
        if not esclusi(i) and c not in m:
            m[c] = i
    return m


def tavolozza_piatta(pal):
    return [v for c in pal for v in c]


# ------------------------------------------------------------------ aperture senza seguire link
def apri_cartella(nome, dir_fd=None, crea=False):
    """Una cartella aperta senza seguire un link simbolico nell'ultimo componente (relativa a dir_fd)."""
    try:
        return os.open(nome, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=dir_fd)
    except FileNotFoundError:
        if not crea:
            raise
    os.mkdir(nome, 0o750, dir_fd=dir_fd)       # il gruppo viene dal setgid della cartella sopra
    return os.open(nome, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=dir_fd)


def leggi_file(nome, dir_fd, massimo):
    """Il contenuto di un file regolare, aperto con O_NOFOLLOW (e O_NONBLOCK: una FIFO non blocca), al piu' massimo
    byte. Rifiuto se e' un link, non e' un file regolare o e' troppo grande; FileNotFoundError se manca."""
    try:
        fd = os.open(nome, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=dir_fd)
    except OSError as e:
        if e.errno == errno.ELOOP:
            raise Rifiuto('%s e\' un collegamento simbolico' % nome)
        raise
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise Rifiuto('%s non e\' un file regolare' % nome)
        if st.st_size > massimo:
            raise Rifiuto('%s e\' troppo grande (%d byte, al piu\' %d)' % (nome, st.st_size, massimo))
        pezzi, letti = [], 0
        while True:
            b = os.read(fd, 65536)
            if not b:
                break
            letti += len(b)
            if letti > massimo:
                raise Rifiuto('%s e\' troppo grande (al piu\' %d byte)' % (nome, massimo))
            pezzi.append(b)
        return b''.join(pezzi)
    finally:
        os.close(fd)


def scrivi_atomico(dir_fd, nome, dati, modo=0o640):
    """Scrive nome (nella cartella dir_fd) con un file temporaneo e un rename: chi legge vede il vecchio o il nuovo."""
    tmp = '.%s.%d.tmp' % (nome, os.getpid())
    try:
        os.unlink(tmp, dir_fd=dir_fd)             # un avanzo di un'esecuzione interrotta (unlink non segue link)
    except FileNotFoundError:
        pass
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, modo, dir_fd=dir_fd)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(dati)
            f.flush()
            os.fchmod(f.fileno(), modo)
            os.fsync(f.fileno())
        os.replace(tmp, nome, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
    except BaseException:
        try:
            os.unlink(tmp, dir_fd=dir_fd)
        except OSError:
            pass
        raise


# ------------------------------------------------------------------ appunti.sqlite, in sola lettura e senza SQLite
def _lucchetto_condiviso(fd):
    """Il lucchetto SHARED di SQLite (unixLock): PENDING in lettura, poi i byte condivisi, poi via PENDING.
    False se uno scrittore ha PENDING o EXCLUSIVE (si riprova)."""
    try:
        fcntl.lockf(fd, fcntl.LOCK_SH | fcntl.LOCK_NB, 1, SQLITE_PENDING)
    except OSError:
        return False
    try:
        fcntl.lockf(fd, fcntl.LOCK_SH | fcntl.LOCK_NB, SQLITE_CONDIVISO_LUNGO, SQLITE_CONDIVISO)
        return True
    except OSError:
        return False
    finally:
        fcntl.lockf(fd, fcntl.LOCK_UN, 1, SQLITE_PENDING)


def _giornale_presente(dir_fd):
    """Un -journal non vuoto: una scrittura in corso (o interrotta, e la sistemera' il prossimo accesso del sito)."""
    try:
        st = os.stat('appunti.sqlite-journal', dir_fd=dir_fd, follow_symlinks=False)
    except FileNotFoundError:
        return False
    return not stat.S_ISREG(st.st_mode) or st.st_size > 0


def copia_appunti(appunti_fd):
    """I byte di appunti.sqlite, presi in modo coerente (vedi il punto 1 in testa). None se il file non c'e'."""
    try:
        fd = os.open('appunti.sqlite', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=appunti_fd)
    except FileNotFoundError:
        return None
    except OSError as e:
        raise AppuntiIlleggibili('appunti.sqlite non si apre (%s)' % perche(e))
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise AppuntiIlleggibili('appunti.sqlite non e\' un file regolare')
        fine = time.monotonic() + ATTESA_APPUNTI
        while True:
            if _lucchetto_condiviso(fd):
                try:
                    if not _giornale_presente(appunti_fd):
                        pezzi, letti, pos = [], 0, 0
                        while True:
                            b = os.pread(fd, 1 << 20, pos)
                            if not b:
                                break
                            pos += len(b)
                            letti += len(b)
                            if letti > MASSIMO_APPUNTI:
                                raise AppuntiIlleggibili('appunti.sqlite troppo grande')
                            pezzi.append(b)
                        return b''.join(pezzi)
                finally:
                    fcntl.lockf(fd, fcntl.LOCK_UN, SQLITE_CONDIVISO_LUNGO, SQLITE_CONDIVISO)
            if time.monotonic() > fine:
                raise AppuntiIlleggibili('appunti.sqlite occupato o con una scrittura interrotta')
            time.sleep(0.05)
    finally:
        os.close(fd)


def righe_ritratti(appunti_fd):
    """Le righe (chiave, caricato, attivo) della tabella ritratti; None se appunti.sqlite non c'e'."""
    dati = copia_appunti(appunti_fd)
    if dati is None:
        return None
    if not dati:
        return []                                 # un file vuoto: nessuna tabella
    if len(dati) < 100 or dati[:16] != b'SQLite format 3\x00':
        raise AppuntiIlleggibili('appunti.sqlite non e\' un database SQLite')
    if dati[18] == 2 or dati[19] == 2:
        raise AppuntiIlleggibili('appunti.sqlite e\' in modalita\' WAL: la copia del solo file non basta')
    return tabella_ritratti(dati)


def _sql_normale(sql):
    """Un CREATE a meno di spazi e maiuscole (niente spazi attorno a parentesi e virgole)."""
    return re.sub(r'\s*([(),])\s*', r'\1', re.sub(r'\s+', ' ', sql.strip())).lower()


def tabella_ritratti(dati):
    """Le righe della tabella ritratti di una copia di appunti.sqlite, SENZA fidarsi dello schema: il file e' di
    Apache, e chi lo controlla potrebbe mettere al posto della tabella una VIEW ricorsiva (una SELECT senza fine che
    riempie la cartella temporanea), una tabella virtuale, colonne calcolate, indici con espressioni, valori enormi.
    Quindi: la copia si apre in memoria, in sola lettura (query_only), con trusted_schema spento, temp_store in
    memoria (nessun file temporaneo), un tetto alla lunghezza di valori, righe e istruzioni (la memoria resta
    quella della copia, al piu' MASSIMO_APPUNTI) e al tempo di tutte le istruzioni (progress handler: oltre
    TEMPO_LETTURA si interrompe). 'ritratti' deve essere in
    sqlite_master una sola voce di tipo 'table' con lo schema SQL_RITRATTI; la si legge per intero senza indici
    (NOT INDEXED), senza ORDER BY (si ordina qui) e con un LIMIT. I trigger non contano: una SELECT non li scatena, e
    la copia non si scrive. Le righe con una chiave non valida si saltano; caricato e' un testo breve o None; attivo
    vale solo l'intero 1. AppuntiIlleggibili per tutto il resto (si ripiega sui ritratti dell'ultima volta)."""
    fine = time.monotonic() + TEMPO_LETTURA
    db = sqlite3.connect(':memory:', isolation_level=None)
    try:
        db.set_progress_handler(lambda: 1 if time.monotonic() > fine else 0, 1000)
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, VALORE_MASSIMO)
        db.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, VALORE_MASSIMO)
        db.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 0)
        for p in ('temp_store = MEMORY', 'trusted_schema = OFF', 'cell_size_check = ON'):
            db.execute('PRAGMA ' + p).fetchall()
        db.deserialize(dati)
        db.execute('PRAGMA query_only = ON').fetchall()
        voci = db.execute("SELECT type, sql FROM main.sqlite_master WHERE name = 'ritratti' COLLATE NOCASE "
                          'LIMIT 3').fetchall()
        if not voci:
            return []                             # nessun ritratto caricato
        if len(voci) != 1 or voci[0][0] != 'table':
            raise AppuntiIlleggibili("'ritratti' negli appunti non e' una tabella (%s)"
                                     % ', '.join(sorted({str(v[0]) for v in voci})))
        if not isinstance(voci[0][1], str) or _sql_normale(voci[0][1]) != _sql_normale(SQL_RITRATTI):
            raise AppuntiIlleggibili('la tabella ritratti degli appunti ha uno schema inatteso')
        righe = db.execute('SELECT chiave, caricato, attivo FROM main.ritratti NOT INDEXED LIMIT %d'
                           % (RIGHE_MASSIME + 1)).fetchall()
    except sqlite3.OperationalError as e:
        if time.monotonic() > fine or 'interrupt' in str(e):
            raise AppuntiIlleggibili('lettura degli appunti interrotta dopo %g s' % TEMPO_LETTURA)
        raise AppuntiIlleggibili('appunti.sqlite rovinato (%s)' % e)
    except (sqlite3.DatabaseError, MemoryError, OverflowError) as e:
        raise AppuntiIlleggibili('appunti.sqlite rovinato (%s)' % (e or type(e).__name__))
    finally:
        db.close()
    if len(righe) > RIGHE_MASSIME:
        raise AppuntiIlleggibili('la tabella ritratti ha piu\' di %d righe' % RIGHE_MASSIME)
    visti, fuori = set(), []
    for chiave, caricato, attivo in righe:
        if not isinstance(chiave, str) or not CHIAVE.match(chiave):
            continue                              # il sito non la scrive: la si ignora
        if chiave in visti:
            raise AppuntiIlleggibili('la chiave %s compare due volte nella tabella ritratti' % chiave)
        visti.add(chiave)
        fuori.append((chiave, caricato if isinstance(caricato, str) and len(caricato) <= 40 else None,
                      1 if type(attivo) is int and attivo == 1 else 0))
    return sorted(fuori)


# ------------------------------------------------------------------ convalida
def indici_da_png(dati, mappa):
    """Da un PNG 56x64 (RGB, RGBA opaco o a tavolozza) ai 3584 indici; Rifiuto con il motivo."""
    if not dati.startswith(PNG_FIRMA):
        raise Rifiuto('non e\' un PNG')
    if len(dati) < 24 or dati[12:16] != b'IHDR':
        raise Rifiuto('PNG senza intestazione')
    larghezza, altezza = int.from_bytes(dati[16:20], 'big'), int.from_bytes(dati[20:24], 'big')
    if (larghezza, altezza) != (LARGO, ALTO):            # prima di decomprimere: niente bombe
        raise Rifiuto('misura %dx%d, serve %dx%d' % (larghezza, altezza, LARGO, ALTO))
    try:
        with Image.open(io.BytesIO(dati), formats=['PNG']) as im:
            if im.size != (LARGO, ALTO):
                raise Rifiuto('misura %dx%d, serve %dx%d' % (im.size + (LARGO, ALTO)))
            rgba = im.convert('RGBA')
    except Rifiuto:
        raise
    except Exception as e:                                # Pillow: PNG rovinato o troncato
        raise Rifiuto('PNG illeggibile (%s)' % e)
    px = rgba.tobytes()
    indici = bytearray(LARGO * ALTO)
    for k in range(LARGO * ALTO):
        r, g, b, a = px[k * 4:k * 4 + 4]
        if a != 255:
            raise Rifiuto('pixel trasparente in %d,%d' % (k % LARGO, k // LARGO))
        i = mappa.get((r, g, b))
        if i is None:
            raise Rifiuto('colore #%02x%02x%02x fuori dalla tavolozza ammessa in %d,%d' % (r, g, b, k % LARGO, k // LARGO))
        indici[k] = i
    return bytes(indici)


def posto(chiave):
    """(libreria, voce) di una chiave valida."""
    tipo, n = chiave.split('-')
    if tipo == 'avatar':
        return 'PORTRAIT.Z', int(n)
    v = int(n) - 1
    return ('PORTRAIT.A', v) if v < VOCI_A else ('PORTRAIT.B', v - VOCI_A)


def png_indicizzato(indici, pal):
    im = Image.frombytes('P', (LARGO, ALTO), indici)
    im.putpalette(tavolozza_piatta(pal))
    out = io.BytesIO()
    im.save(out, 'PNG')
    return out.getvalue()


def personali(privato):
    """{chiave: 3584 indici} dei ritratti applicati adesso (privato/ritratti/), per il cronista. I file sono quelli
    scritti da 'applica'; uno illeggibile si salta."""
    try:
        pfd = apri_cartella(privato)
    except OSError:
        return {}
    try:
        try:
            rfd = apri_cartella('ritratti', pfd)
        except OSError:
            return {}
        try:
            r = {}
            for nome in os.listdir(rfd):
                chiave = nome[:-4]
                if not nome.endswith('.png') or not CHIAVE.match(chiave):
                    continue
                try:
                    with Image.open(io.BytesIO(leggi_file(nome, rfd, MASSIMO_PNG)), formats=['PNG']) as im:
                        if im.mode == 'P' and im.size == (LARGO, ALTO):
                            r[chiave] = im.tobytes()
                except (OSError, Rifiuto, ValueError):
                    continue
            return r
        finally:
            os.close(rfd)
    finally:
        os.close(pfd)


# ------------------------------------------------------------------ lo storico (vedi in testa)
def png_storico(chiave, indici, pal):
    """La copia di un ritratto per lo storico: come quelle di privato/ritratti/ (8 bit indicizzato con la tavolozza
    del sito) piu' un blocco tEXt con la chiave, che serve solo a ricostruire lo storico se storico.json si perde."""
    im = Image.frombytes('P', (LARGO, ALTO), indici)
    im.putpalette(tavolozza_piatta(pal))
    info = PngImagePlugin.PngInfo()
    info.add_text(TESTO_CHIAVE, chiave)
    out = io.BytesIO()
    im.save(out, 'PNG', pnginfo=info)
    return out.getvalue()


def leggi_copia(dati):
    """(chiave del blocco tEXt o None, 3584 indici) di una copia a 8 bit 56x64 (dello storico o di privato/ritratti/);
    ValueError se non lo e'."""
    try:
        with Image.open(io.BytesIO(dati), formats=['PNG']) as im:
            if im.mode != 'P' or im.size != (LARGO, ALTO):
                raise ValueError('non e\' un ritratto a 8 bit %dx%d' % (LARGO, ALTO))
            indici = im.tobytes()
            chiave = getattr(im, 'text', {}).get(TESTO_CHIAVE)
    except ValueError:
        raise
    except Exception as e:                                # Pillow: PNG rovinato o troncato
        raise ValueError('PNG illeggibile (%s)' % e)
    return (chiave if isinstance(chiave, str) and CHIAVE.match(chiave) else None), indici


def convalida_storico(voci):
    """Le voci di storico.json se hanno la forma giusta; ValueError se no."""
    if not isinstance(voci, list):
        raise ValueError('non e\' una lista')
    for n, v in enumerate(voci):
        if not isinstance(v, dict):
            raise ValueError('voce %d: non e\' un oggetto' % n)
        chiave, sha, file, da, a = (v.get(k) for k in ('chiave', 'sha256', 'file', 'da', 'a'))
        if not isinstance(chiave, str) or not CHIAVE.match(chiave):
            raise ValueError('voce %d: chiave non valida' % n)
        if not isinstance(sha, str) or not IMPRONTA.match(sha) or file != '%s/%s.png' % (CARTELLA_STORICO, sha):
            raise ValueError('voce %d: impronta o file non validi' % n)
        if not isinstance(da, str) or not ISTANTE.match(da) or \
                not (a is None or isinstance(a, str) and ISTANTE.match(a)):
            raise ValueError('voce %d: istanti non validi' % n)
        inizio = secondi(da)                      # strptime: ValueError anche per una data impossibile
        if a is not None and secondi(a) < inizio:
            raise ValueError('voce %d: finisce prima di cominciare' % n)
    return voci


def _cartelle_storico(privato):
    """(privato, privato/ritratti, privato/ritratti/storico) aperte senza seguire link; None dove mancano."""
    fds = []
    try:
        fds.append(apri_cartella(privato))
        fds.append(apri_cartella('ritratti', fds[-1]))
        fds.append(apri_cartella(CARTELLA_STORICO, fds[-1]))
    except OSError:
        pass
    return fds + [None] * (3 - len(fds))


def leggi_storico(privato):
    """Lo storico dei ritratti personali (privato/ritratti/storico.json) convalidato, per l'Archivio: la lista delle
    voci, oppure None se manca o non si legge. Con None la regola e' la prudenza: una schermata vale «potrebbe
    mostrare un ritratto personale» ogni volta che un ritratto personale esiste (privato/ritratti/*.png o una copia
    in privato/ritratti/storico/)."""
    fds = _cartelle_storico(privato)
    try:
        if fds[1] is None:
            return None
        return convalida_storico(json.loads(leggi_file(STORICO, fds[1], STORICO_MASSIMO)))
    except (OSError, Rifiuto, ValueError, RecursionError):
        return None
    finally:
        for fd in fds:
            if fd is not None:
                os.close(fd)


def attivi_allora(privato, istante, inizio=None):
    """I ritratti personali che potevano essere nei file del gioco all'istante dato (secondi dal 1970: l'mtime del file
    d'arrivo di una schermata, o l'istante registrato), secondo lo storico, con la regola dell'Archivio
    (archivio.attivo_fra(): dall'inizio della sessione di gioco, se si sa, allo scatto, con qualche secondo di margine):
    {sha256: {'chiave', 'file' (percorso assoluto della copia), 'indici' (3584 byte, o None se la copia manca o non
    torna con la sua impronta: chi confronta non la puo' escludere, e per prudenza la conta come presente)}}.
    None se lo storico manca o non si legge (vedi leggi_storico)."""
    voci = leggi_storico(privato)
    if voci is None:
        return None
    fds = _cartelle_storico(privato)
    try:
        r = {}
        for v in voci:
            if v['sha256'] in r or not attivo_fra(secondi(v['da']), None if v['a'] is None else secondi(v['a']),
                                                  istante, inizio):
                continue
            indici = None
            if fds[2] is not None:
                try:
                    dati = leggi_file(v['sha256'] + '.png', fds[2], MASSIMO_PNG)
                    if hashlib.sha256(dati).hexdigest() == v['sha256']:
                        indici = leggi_copia(dati)[1]
                except (OSError, Rifiuto, ValueError):
                    pass
            r[v['sha256']] = {'chiave': v['chiave'], 'indici': indici,
                              'file': os.path.join(os.path.abspath(privato), 'ritratti', v['file'])}
        return r
    finally:
        for fd in fds:
            if fd is not None:
                os.close(fd)


def giochi_accesi(gioco, vecchi=False):
    """I processi che stanno usando adesso i ritratti di questa cartella del gioco, come righe da mostrare: chi tiene
    aperto uno dei PORTRAIT.* (anche gia' sostituito, «(deleted)»: ScummVM li apre all'avvio e li tiene per tutta la
    partita). Con vecchi=True solo chi tiene aperto un PORTRAIT.* gia' sostituito: un gioco
    partito fra il controllo e la scrittura, che mostra ancora i ritratti di prima. Si vedono i processi che /proc
    lascia guardare, cioe' quelli di chi gioca."""
    vero = os.path.realpath(gioco)
    bersagli = {os.path.join(vero, n) for n in LIBRERIE}
    trovati = []
    try:
        pids = [p for p in os.listdir('/proc') if p.isdigit() and int(p) != os.getpid()]
    except OSError:
        return trovati
    for pid in pids:
        base = '/proc/' + pid
        try:
            with open(base + '/comm', 'rb') as f:
                nome = f.read().decode('utf-8', 'replace').strip()
        except OSError:
            continue
        motivo = None
        try:
            for fd in os.listdir(base + '/fd'):
                try:
                    dest = os.readlink(base + '/fd/' + fd)
                except OSError:
                    continue
                if dest.endswith(' (deleted)'):
                    dest = dest[:-len(' (deleted)')]
                elif vecchi:
                    continue
                if dest in bersagli:
                    motivo = 'tiene aperto %s' % os.path.basename(dest)
                    break
        except OSError:
            pass                                  # un processo di un altro utente, o finito nel frattempo
        if motivo:
            trovati.append('%s (pid %s) %s' % (nome, pid, motivo))
    return trovati


# ------------------------------------------------------------------ le librerie
def voci_originali(originali):
    """{libreria: (byte, [voci])} dagli originali di ul6/."""
    r = {}
    for nome in LIBRERIE:
        dati = open(os.path.join(originali, nome), 'rb').read()
        r[nome] = (dati, u6lib.read(dati, 4))
    return r


def ricostruisci(orig, scelti):
    """{libreria: byte}: ogni libreria dagli originali, con le voci dei ritratti scelti ({chiave: indici}) al posto
    delle loro. Una libreria senza sostituzioni resta l'originale, byte per byte."""
    nuove = {}
    for nome in LIBRERIE:
        dati, voci = orig[nome]
        voci = list(voci)
        cambiate = False
        for chiave, indici in scelti.items():
            lib, v = posto(chiave)
            if lib != nome:
                continue
            compresso = u6lzw.compress(indici)
            if u6lzw.decompress(compresso) != indici:
                raise RuntimeError('LZW: %s non torna uguale' % chiave)
            voci[v] = compresso
            cambiate = True
        nuove[nome] = u6lib.write(voci, 4) if cambiate else dati
    return nuove


def scrivi_librerie(gioco, nuove):
    """Scrive in gioco/ le librerie che cambiano (file temporaneo + rename, con i permessi di prima) e le rilegge.
    Restituisce i nomi riscritti."""
    gfd = os.open(gioco, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        scritti = []
        for nome, dati in nuove.items():
            try:
                with open(os.path.join(gioco, nome), 'rb') as f:
                    if f.read() == dati:
                        continue
                modo = stat.S_IMODE(os.stat(nome, dir_fd=gfd).st_mode)
            except FileNotFoundError:
                modo = 0o640
            scrivi_atomico(gfd, nome, dati, modo)
            with open(os.path.join(gioco, nome), 'rb') as f:
                if f.read() != dati:
                    raise RuntimeError('%s: la rilettura non corrisponde' % nome)
            scritti.append(nome)
        return scritti
    finally:
        os.close(gfd)


TMP_LASCIATO = re.compile(r'^\.(.+)\.(\d{1,10})\.tmp\Z')


def pulisci_avanzi(cartella_fd):
    """Toglie dalla cartella le scritture a meta' (scrivi_atomico(): '.NOME.PID.tmp') lasciate da un ritratti.py
    interrotto (il timeout di gioca.sh, un SIGKILL): quelle il cui processo non c'e' piu' (rilievo 18 dell'audit del
    15/12/2026). Restituisce quante ne ha tolte."""
    tolti = 0
    for nome in os.listdir(cartella_fd):
        m = TMP_LASCIATO.match(nome)
        if not m or int(m.group(2)) == os.getpid():
            continue
        try:
            os.kill(int(m.group(2)), 0)
            continue                              # il processo c'e' ancora: la scrittura e' sua
        except ProcessLookupError:
            pass
        except (PermissionError, OverflowError):
            continue
        try:
            if stat.S_ISREG(os.lstat(nome, dir_fd=cartella_fd).st_mode):
                os.unlink(nome, dir_fd=cartella_fd)
                tolti += 1
        except OSError:
            pass
    return tolti


class Pulito:
    """L'uscita (stdout, stderr) senza i byte di controllo: i messaggi possono portare testo degli appunti, scritti dal
    sito (un nome di tabella con ESC che cambia il titolo del terminale e lo pulisce: rilievo 17 dell'audit del
    15/12/2026). Restano a capo e tabulazione; il resto diventa \\xNN."""

    def __init__(self, f):
        self.f = f

    def write(self, t):
        return self.f.write(''.join(c if c in '\n\t' or not (ord(c) < 0x20 or 0x7f <= ord(c) < 0xa0)
                                    else '\\x%02x' % ord(c) for c in t))

    def flush(self):
        self.f.flush()

    def __getattr__(self, nome):
        return getattr(self.f, nome)


# ------------------------------------------------------------------ i comandi
class Lavoro:
    """Le cartelle aperte (privato/, privato/ritratti/ col lucchetto, privato/ritratti/storico/), la tavolozza e lo
    storico."""

    def __init__(self, a):
        self.a = a
        self.pal = tavolozza_motore(a.originali)
        self.mappa = ammessi(self.pal)
        self.privato = os.path.join(a.sito, 'privato')
        self.pfd = apri_cartella(self.privato)
        self.rfd = None
        self.sfd = None
        self.storico = []             # le voci di storico.json
        self.cambiato = False         # lo storico va riscritto
        self.stato_storico = None     # com'era, per stato.json
        self.copie = {}               # sha256 -> indici della copia nello storico (None: manca o non torna)

    def blocca(self):
        self.rfd = apri_cartella('ritratti', self.pfd, crea=True)
        fine = time.monotonic() + ATTESA_LUCCHETTO
        while True:
            try:
                fcntl.flock(self.rfd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return
            except OSError:
                if time.monotonic() > fine:
                    raise RuntimeError('un altro ritratti.py tiene il lucchetto')
                time.sleep(0.2)

    def chiudi(self):
        for fd in (self.sfd, self.rfd, self.pfd):
            if fd is not None:
                os.close(fd)

    def stato_prima(self):
        try:
            s = json.loads(leggi_file('stato.json', self.rfd, 1 << 20))
            return s if isinstance(s, dict) else {}
        except (OSError, Rifiuto, ValueError, RecursionError):
            return {}

    # --- lo storico ------------------------------------------------------------------------------------------------
    def apri_storico(self, ora):
        """Legge storico.json; se manca o non si legge lo ricostruisce dalle copie di storico/ (un file illeggibile
        resta accanto, storico.json.guasto-ISTANTE, mai cancellato). Poi lo riconcilia con privato/ritratti/."""
        self.sfd = apri_cartella(CARTELLA_STORICO, self.rfd, crea=True)
        guasto = None
        try:
            self.storico = convalida_storico(json.loads(leggi_file(STORICO, self.rfd, STORICO_MASSIMO)))
            self.stato_storico = 'letto'
        except FileNotFoundError:
            self.storico = None
        except (OSError, Rifiuto, ValueError, RecursionError) as e:
            self.storico, guasto = None, str(e) or type(e).__name__
        if self.storico is None:
            if guasto is not None:
                accanto = '%s.guasto-%s' % (STORICO, iso(ora).replace('-', '').replace(':', ''))
                os.rename(STORICO, accanto, src_dir_fd=self.rfd, dst_dir_fd=self.rfd)
            self.storico = self.ricostruisci_storico(ora)
            self.cambiato = True
            if guasto is not None:
                self.stato_storico = 'ricostruito (%s illeggibile: %s; il file e\' ora %s)' % (STORICO, guasto, accanto)
            else:
                self.stato_storico = 'ricostruito dalle copie' if self.storico else 'nuovo'
        self.riconcilia()

    def ricostruisci_storico(self, ora):
        """Senza storico.json: una voce per ogni copia di storico/ che torna con la sua impronta e porta la chiave,
        attiva dall'ora in cui la copia e' stata scritta (la prima volta che quel ritratto e' entrato nel gioco) fino
        ad adesso. Non si sa quando e' stata tolta: il periodo e' il piu' largo possibile."""
        voci = []
        for nome in sorted(os.listdir(self.sfd)):
            m = COPIA_STORICO.match(nome)
            if not m:
                continue
            try:
                dati = leggi_file(nome, self.sfd, MASSIMO_PNG)
                if hashlib.sha256(dati).hexdigest() != m.group(1):
                    continue
                chiave, indici = leggi_copia(dati)
                quando = os.stat(nome, dir_fd=self.sfd, follow_symlinks=False).st_mtime
            except (OSError, Rifiuto, ValueError):
                continue
            if chiave is None:
                continue
            self.copie[m.group(1)] = indici
            voci.append({'chiave': chiave, 'sha256': m.group(1), 'file': '%s/%s' % (CARTELLA_STORICO, nome),
                         'da': iso(min(quando, ora)), 'a': iso(ora, su=True), 'ricostruita': True})
        return sorted(voci, key=lambda v: (v['da'], v['chiave'], v['sha256']))

    def riconcilia(self):
        """Ogni ritratto di privato/ritratti/ (nei file del gioco dall'ultima volta) deve avere una voce aperta: se
        manca (lo storico e' nuovo, per esempio al primo 'applica' dopo una versione senza storico, o ricostruito), la
        si apre dall'ora in cui quella copia e' stata scritta, cioe' da quando il ritratto e' nel gioco."""
        for nome in sorted(os.listdir(self.rfd)):
            chiave = nome[:-4]
            if not nome.endswith('.png') or not CHIAVE.match(chiave):
                continue
            try:
                indici = leggi_copia(leggi_file(nome, self.rfd, MASSIMO_PNG))[1]
                quando = os.stat(nome, dir_fd=self.rfd, follow_symlinks=False).st_mtime
            except (OSError, Rifiuto, ValueError):
                continue
            if self.aperta(chiave, indici) is None:
                self.apri_voce(chiave, indici, min(quando, time.time()))

    def indici_copia(self, sha):
        """Gli indici della copia storico/<sha>.png, o None se manca o non torna con l'impronta."""
        if sha not in self.copie:
            try:
                dati = leggi_file(sha + '.png', self.sfd, MASSIMO_PNG)
                self.copie[sha] = leggi_copia(dati)[1] if hashlib.sha256(dati).hexdigest() == sha else None
            except (OSError, Rifiuto, ValueError):
                self.copie[sha] = None
        return self.copie[sha]

    def aperta(self, chiave, indici):
        """La prima voce aperta di questa chiave con questo ritratto, o None."""
        for v in self.storico:
            if v['a'] is None and v['chiave'] == chiave and self.indici_copia(v['sha256']) == indici:
                return v
        return None

    def apri_voce(self, chiave, indici, quando):
        """Una voce aperta da 'quando' (arrotondato per difetto), con la sua copia scritta prima."""
        dati = png_storico(chiave, indici, self.pal)
        sha = hashlib.sha256(dati).hexdigest()
        try:
            uguale = leggi_file(sha + '.png', self.sfd, MASSIMO_PNG) == dati
        except (OSError, Rifiuto):
            uguale = False
        if not uguale:                            # manca, o e' rovinata: la si riscrive
            scrivi_atomico(self.sfd, sha + '.png', dati)
        self.copie[sha] = indici
        v = {'chiave': chiave, 'sha256': sha, 'file': '%s/%s.png' % (CARTELLA_STORICO, sha), 'da': iso(quando),
             'a': None}
        self.storico.append(v)
        self.cambiato = True
        return v

    def storico_prima(self, scelti, quando):
        """Prima di riscrivere i file del gioco: una voce aperta per ogni ritratto scelto che non ce l'ha, e lo storico
        salvato. Da qui fino a storico_dopo lo storico dice piu' ritratti di quelli nel gioco, mai meno."""
        for chiave in sorted(scelti):
            if self.aperta(chiave, scelti[chiave]) is None:
                self.apri_voce(chiave, scelti[chiave], quando)
        self.salva_storico()

    def storico_dopo(self, scelti, quando):
        """Dopo aver scritto i file del gioco (che ora hanno esattamente i ritratti scelti): si chiudono le voci
        aperte dei ritratti che non ci sono piu' (sostituiti, spenti, eliminati, ripristinati) e gli eventuali
        doppioni."""
        tenute = set()
        for v in self.storico:
            if v['a'] is not None:
                continue
            chiave = v['chiave']
            if chiave in scelti and chiave not in tenute and self.indici_copia(v['sha256']) == scelti[chiave]:
                tenute.add(chiave)
                continue
            v['a'] = max(iso(quando, su=True), v['da'])
            self.cambiato = True
        self.salva_storico()

    def salva_storico(self):
        if self.cambiato:
            dati = json.dumps(self.storico, ensure_ascii=False, indent=1).encode('utf-8') + b'\n'
            scrivi_atomico(self.rfd, STORICO, dati)
            self.cambiato = False

    def caricati(self):
        """(righe, cartella dei caricati o None, stato degli appunti). righe None = appunti illeggibili."""
        try:
            afd = apri_cartella('appunti', self.pfd)
        except FileNotFoundError:
            return [], None, 'assenti'
        except OSError as e:
            return None, None, 'illeggibili: privato/appunti non si apre (%s)' % perche(e)
        try:
            righe = righe_ritratti(afd)
        except AppuntiIlleggibili as e:
            os.close(afd)
            return None, None, 'illeggibili: %s' % e
        try:
            cfd = apri_cartella('ritratti', afd)
        except FileNotFoundError:
            cfd = None
        except OSError as e:
            cfd = None
            if righe:
                os.close(afd)
                return None, None, 'illeggibili: privato/appunti/ritratti non si apre (%s)' % perche(e)
        os.close(afd)
        return ([] if righe is None else righe), cfd, 'letti' if righe is not None else 'assenti'

    def convalida_caricato(self, cfd, chiave, voce):
        """Gli indici del caricato di una chiave, o Rifiuto. L'impronta del file va in voce anche se si rifiuta: il
        sito la confronta con il file di adesso (un ritratto ricaricato torna in attesa)."""
        if cfd is None:
            raise Rifiuto('manca la cartella dei ritratti caricati')
        try:
            dati = leggi_file(chiave + '.png', cfd, MASSIMO_PNG)
        except FileNotFoundError:
            raise Rifiuto('manca il file caricato')
        voce['impronta'] = hashlib.sha256(dati).hexdigest()
        self.controlla_voce(chiave)
        return indici_da_png(dati, self.mappa)

    def scegli(self):
        """({chiave: indici} da applicare, {chiave: voce di stato}, stato degli appunti)."""
        righe, cfd, appunti = self.caricati()
        scelti, chiavi = {}, {}
        if righe is None:
            # appunti illeggibili: i ritratti dell'ultima volta, riconvalidati
            prima = self.stato_prima().get('chiavi') or {}
            for nome in sorted(os.listdir(self.rfd)):
                chiave = nome[:-4]
                if not nome.endswith('.png') or not CHIAVE.match(chiave):
                    continue
                voce = prima.get(chiave) if isinstance(prima.get(chiave), dict) else {}
                try:
                    indici = indici_da_png(leggi_file(nome, self.rfd, MASSIMO_PNG), self.mappa)
                    self.controlla_voce(chiave)
                    scelti[chiave] = indici
                    chiavi[chiave] = {'esito': 'conservato', 'motivo': 'appunti ' + appunti,
                                      'caricato': voce.get('caricato'), 'impronta': voce.get('impronta')}
                except (Rifiuto, OSError) as e:
                    chiavi[chiave] = {'esito': 'rifiutato', 'motivo': str(e), 'caricato': voce.get('caricato'),
                                      'impronta': voce.get('impronta')}
            return scelti, chiavi, appunti
        try:
            for chiave, caricato, attivo in righe:
                if not CHIAVE.match(chiave):
                    continue                      # il sito non la scrive: la si ignora
                voce = {'esito': 'spento', 'motivo': None, 'caricato': caricato, 'impronta': None}
                chiavi[chiave] = voce
                if attivo != 1:
                    continue
                try:
                    scelti[chiave] = self.convalida_caricato(cfd, chiave, voce)
                    voce['esito'] = 'applicato'
                except (Rifiuto, OSError) as e:
                    voce['esito'], voce['motivo'] = 'rifiutato', str(e)
        finally:
            if cfd is not None:
                os.close(cfd)
        return scelti, chiavi, appunti

    def controlla_voce(self, chiave):
        lib, v = posto(chiave)
        voci = self.orig[lib][1]
        if v >= len(voci) or not voci[v]:
            raise Rifiuto('il gioco non ha il ritratto %s' % chiave)

    def allinea_privati(self, scelti):
        """privato/ritratti/ con esattamente i ritratti applicati."""
        for chiave, indici in scelti.items():
            dati = png_indicizzato(indici, self.pal)
            try:
                if leggi_file(chiave + '.png', self.rfd, MASSIMO_PNG) == dati:
                    continue
            except (OSError, Rifiuto):
                pass
            scrivi_atomico(self.rfd, chiave + '.png', dati)
        for nome in os.listdir(self.rfd):
            if nome.endswith('.png') and nome[:-4] not in scelti:
                os.unlink(nome, dir_fd=self.rfd)

    def scrivi_stato(self, comando, esito, errore, appunti, file, applicati, chiavi):
        stato = {'aggiornato': adesso(), 'comando': comando, 'esito': esito, 'errore': errore, 'appunti': appunti,
                 'gioco': os.path.abspath(self.a.gioco), 'file': file, 'applicati': sorted(applicati),
                 'chiavi': chiavi, 'storico': self.stato_storico}
        scrivi_atomico(self.rfd, 'stato.json', json.dumps(stato, ensure_ascii=False, indent=1).encode('utf-8') + b'\n')


def applica(a):
    lav = Lavoro(a)
    try:
        lav.blocca()
        accesi = giochi_accesi(a.gioco)
        if accesi:
            # un gioco gia' acceso continuerebbe a mostrare i ritratti di prima (ScummVM tiene aperti i vecchi file):
            # i file non si toccano, cosi' i due giochi e lo storico dicono la stessa cosa
            print('ritratti: il gioco e\' gia\' acceso (%s): restano quelli di adesso, i cambiamenti al prossimo avvio'
                  % '; '.join(accesi))
            return 0
        lav.orig = voci_originali(a.originali)
        scelti, chiavi, appunti = {}, {}, 'non letti'
        file = {n: 'originale' for n in LIBRERIE}
        scritte = False
        for cartella in (a.gioco, None):
            fd = os.open(a.gioco, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC) if cartella else lav.rfd
            try:
                pulisci_avanzi(fd)
            except OSError:
                pass
            finally:
                if cartella:
                    os.close(fd)
        try:
            # prima lo storico: se non si aggiorna, i file del gioco restano come sono (e lo storico li descrive)
            lav.apri_storico(time.time())
            scelti, chiavi, appunti = lav.scegli()
            lav.storico_prima(scelti, time.time())
            nuove = ricostruisci(lav.orig, scelti)
            scritti = scrivi_librerie(a.gioco, nuove)
            scritte = True
            for n in LIBRERIE:
                file[n] = 'originale' if nuove[n] == lav.orig[n][0] else 'sostituito'
            lav.allinea_privati(scelti)
            # un gioco partito proprio fra il controllo e la scrittura mostra ancora i ritratti di prima: le loro voci
            # restano aperte (lo storico dice di piu', mai di meno) e le chiude il prossimo 'applica'
            vecchi = giochi_accesi(a.gioco, vecchi=True) if scritti else []
            if not vecchi:
                lav.storico_dopo(scelti, time.time())
        except Exception as e:
            # stato.json dice com'e' davvero il gioco: dopo la scrittura delle librerie i ritratti scelti; prima, quelli
            # di adesso (i file del gioco confrontati con gli originali, e privato/ritratti/), non «nessuno applicato»
            applicati = list(scelti) if scritte else []
            if not scritte:
                for n in LIBRERIE:
                    try:
                        with open(os.path.join(a.gioco, n), 'rb') as f:
                            file[n] = 'originale' if f.read() == lav.orig[n][0] else 'sostituito'
                    except OSError:
                        file[n] = 'illeggibile'
                try:
                    applicati = [x[:-4] for x in os.listdir(lav.rfd) if x.endswith('.png') and CHIAVE.match(x[:-4])]
                except OSError:
                    pass
            lav.scrivi_stato('applica', 'errore', str(e), appunti, file, applicati, chiavi)
            raise
        lav.scrivi_stato('applica', 'ok', None, appunti, file, list(scelti), chiavi)
        rifiutati = sorted(k for k, v in chiavi.items() if v['esito'] == 'rifiutato')
        righe = ['ritratti: %s' % ('%d personali (%s)' % (len(scelti), ', '.join(sorted(scelti))) if scelti
                                   else 'gli originali')]
        if scritti:
            righe.append('riscritti %s' % ', '.join(scritti))
        if rifiutati:
            righe.append('rifiutati %s (motivo in privato/ritratti/stato.json)' % ', '.join(rifiutati))
        if appunti.startswith('illeggibili'):
            righe.append('appunti %s: tenuti quelli di prima' % appunti)
        if lav.stato_storico not in ('letto', 'nuovo'):
            righe.append('storico %s' % lav.stato_storico)
        if vecchi:
            righe.append('un gioco tiene ancora i ritratti di prima (%s): nello storico restano aperti'
                         % '; '.join(vecchi))
        print('; '.join(righe))
        return 0
    finally:
        lav.chiudi()


def ripristina(a):
    lav = Lavoro(a)
    try:
        lav.blocca()
        accesi = giochi_accesi(a.gioco)
        if accesi:
            raise RuntimeError('il gioco e\' acceso (%s): chiudilo prima di ripristinare' % '; '.join(accesi))
        orig = voci_originali(a.originali)
        lav.apri_storico(time.time())
        scritti = scrivi_librerie(a.gioco, {n: orig[n][0] for n in LIBRERIE})
        for n in LIBRERIE:
            with open(os.path.join(a.gioco, n), 'rb') as f:
                if f.read() != orig[n][0]:
                    raise RuntimeError('%s non e\' identico all\'originale' % n)
        lav.allinea_privati({})
        if not (scritti and giochi_accesi(a.gioco, vecchi=True)):
            lav.storico_dopo({}, time.time())
        lav.scrivi_stato('ripristina', 'ok', None, 'non letti', {n: 'originale' for n in LIBRERIE}, [], {})
        print('ritratti: originali%s' % (' (riscritti %s)' % ', '.join(scritti) if scritti else ''))
        return 0
    finally:
        lav.chiudi()


def mostra_storico(a):
    """Lo storico per chi guarda: tutto, o i ritratti attivi a un istante (--istante ISO o secondi)."""
    privato = os.path.join(a.sito, 'privato')
    if a.istante is None:
        voci = leggi_storico(privato)
        if voci is None:
            print('storico assente o illeggibile: l\'Archivio tratta come «personale» ogni schermata finche\' '
                  'esiste un ritratto personale')
            return 1
        print(json.dumps(voci, ensure_ascii=False, indent=1))
        return 0
    try:
        t = float(a.istante) if re.match(r'^\d+(\.\d+)?\Z', a.istante) else secondi(a.istante)
    except ValueError:
        print('istante non valido: %r (AAAA-MM-GGTHH:MM:SSZ o secondi dal 1970)' % a.istante, file=sys.stderr)
        return 2
    try:
        t0 = None if a.inizio is None else float(a.inizio) if re.match(r'^\d+(\.\d+)?\Z', a.inizio) else secondi(a.inizio)
    except ValueError:
        print('inizio non valido: %r (AAAA-MM-GGTHH:MM:SSZ o secondi dal 1970)' % a.inizio, file=sys.stderr)
        return 2
    attivi = attivi_allora(privato, t, t0)
    if attivi is None:
        print('storico assente o illeggibile')
        return 1
    fuori = [{'chiave': v['chiave'], 'sha256': k, 'file': v['file'], 'copia': v['indici'] is not None}
             for k, v in sorted(attivi.items(), key=lambda kv: kv[1]['chiave'])]
    print(json.dumps(fuori, ensure_ascii=False, indent=1))
    return 0


def valida(a):
    pal = tavolozza_motore(a.originali)
    mappa = ammessi(pal)
    tutti = True
    if a.file:
        for p in a.file:
            try:
                dfd = os.open(os.path.dirname(os.path.abspath(p)), os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
                try:
                    indici_da_png(leggi_file(os.path.basename(p), dfd, MASSIMO_PNG), mappa)
                finally:
                    os.close(dfd)
                print('%s: valido' % p)
            except (Rifiuto, OSError) as e:
                tutti = False
                print('%s: rifiutato: %s' % (p, e))
        return 0 if tutti else 1
    lav = Lavoro(a)
    try:
        lav.rfd = None
        lav.orig = voci_originali(a.originali)
        righe, cfd, appunti = lav.caricati()
        if righe is None:
            print('appunti %s' % appunti)
            return 1
        try:
            if not righe:
                print('nessun ritratto caricato (appunti %s)' % appunti)
            for chiave, caricato, attivo in righe:
                if not CHIAVE.match(chiave):
                    tutti = False
                    print('%r: chiave non valida' % chiave)
                    continue
                try:
                    lav.convalida_caricato(cfd, chiave, {})
                    print('%s: valido%s' % (chiave, '' if attivo == 1 else ' (spento)'))
                except (Rifiuto, OSError) as e:
                    tutti = False
                    print('%s: rifiutato: %s' % (chiave, e))
        finally:
            if cfd is not None:
                os.close(cfd)
        return 0 if tutti else 1
    finally:
        lav.chiudi()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('comando', choices=('applica', 'ripristina', 'valida', 'storico'))
    ap.add_argument('file', nargs='*', help='solo per valida: i PNG da controllare')
    ap.add_argument('--sito', default=os.environ.get('U6_SITO') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sito'))
    ap.add_argument('--gioco', default=GIOCO)
    ap.add_argument('--originali', default=ORIGINALI)
    ap.add_argument('--istante', help='solo per storico: i ritratti attivi a quell\'istante (ISO UTC o secondi)')
    ap.add_argument('--inizio', help='solo per storico --istante: l\'inizio della sessione di gioco dello scatto, come '
                                     'lo usa l\'Archivio (ISO UTC o secondi)')
    a = ap.parse_args()
    if a.file and a.comando != 'valida':
        ap.error('i file si danno solo a valida')
    if a.istante is not None and a.comando != 'storico':
        ap.error('--istante si da\' solo a storico')
    os.umask(0o027)
    sys.stdout, sys.stderr = Pulito(sys.stdout), Pulito(sys.stderr)
    try:
        return {'applica': applica, 'ripristina': ripristina, 'valida': valida,
                'storico': mostra_storico}[a.comando](a)
    except Exception as e:                        # un errore non deve impedire di giocare: il lanciatore prosegue
        print('ritratti.py %s: %s' % (a.comando, e), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
