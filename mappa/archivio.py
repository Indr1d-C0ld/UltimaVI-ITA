#!/usr/bin/env python3
"""Archivio delle schermate di Britannia (F5.3; PROGETTO_F5.md 5 bis.2): dalla cartella d'arrivo alla cronaca.

Le schermate arrivano in privato/schermate/arrivo/: ScummVM le scrive li' con Alt+S (gioca.sh gli passa
--screenshotpath). Il cronista, a ogni giro, chiama Archivio.giro(): per ogni PNG nuovo e fermo (stessa misura e
data per due giri, e scritto da almeno un secondo)
  1. lo legge senza seguire link simbolici (O_NOFOLLOW, file regolare, al piu' MAX_FILE byte e MAX_PIXEL pixel).
     Quando il lanciatore ferma il cronista, a gioco chiuso, un ultimo giro prende subito quelle rimaste;
  2. lo normalizza (normalizza()): ScummVM salva la FINESTRA, non lo schermo del gioco. Con l'ingrandimento senza
     filtro (lo scaler «normal» o OpenGL senza filtro, con o senza la correzione delle proporzioni, anche con le
     bande nere intorno) ogni pixel dello schermo e' la copia di un pixel del gioco: lo si riporta a 320x200 esatti,
     e se i colori sono quelli della tavolozza del gioco (anche passati per i 16 bit di ScummVM) diventa un PNG a
     tavolozza. Con un filtro (hq, interpolazione, OpenGL con il filtro) la si tiene com'e', byte per byte;
  3. la scrive in privato/schermate/AAAA/AAAAMMGG-HHMMSS-NN.png (data e ora locali dello scatto, NN per gli scatti
     dello stesso secondo) e la miniatura 160x100 al piu', nei colori della tavolozza, in
     privato/schermate/miniature/AAAA/ (Pillow);
  4. la aggancia allo stato del gioco di quel momento (stato_al()): quello dal vivo se il gioco gira, altrimenti la
     sessione della cronaca che comprendeva lo scatto e il punto della via percorsa piu' vicino; partita, sessione,
     data e ora di gioco, coordinate, luogo (il nome 'en' della zona, come il diario), compagnia (i numeri d'attore),
     motore (dal nome del file: scummvm-* e' ScummVM; un PNG messo li' a mano non ne ha);
  5. guarda se ci compare uno dei ritratti personali che erano nei file del gioco ALLO SCATTO (ritratto_personale;
     Archivio.ritratti_al(): li dice privato/ritratti/storico.json di ritratti.py, con le copie in
     privato/ritratti/storico/, non i ritratti di adesso, che possono essere cambiati prima che la schermata arrivi
     qui). Confronto esatto dei pixel sulla schermata normalizzata, con i colori ridotti alla precisione dei 16 bit
     di ScummVM; tollera qualche pixel coperto dal puntatore. Una schermata non normalizzata non si puo'
     controllare: se allo scatto c'era anche un solo ritratto personale vale 1. Se non si puo' sapere quali c'erano
     (lo storico manca o non si legge) vale 1 appena esiste un ritratto personale qualunque. Con 1 il sito chiede
     conferma prima di condividerla, e la chiede anche per ogni schermata non normalizzata;
  6. registra la riga in 'schermate' e, se si sa la partita, la riga di diario «Schermata: Britain, 4 luglio 161,
     ore 10:00» (tipo 'schermata', rif 'schermata:ID'); poi toglie il file dall'arrivo. Tutto nella stessa
     transazione: se qualcosa va storto i file scritti si cancellano e il PNG resta nell'arrivo per il giro dopo.
     Una riga con la stessa origine (il nome nell'arrivo) e lo stesso istante vuol dire che il giro prima e' morto
     dopo la registrazione: si toglie solo il file.

La tabella 'schermate' (SCHEMA) sta in cronaca.sqlite, scritta solo dal cronista; file e miniatura sono relativi a
privato/schermate/. La tabellina 'archivio_meta' tiene i segni delle conversioni fatte una volta sola:
'ritratti_nel_tempo' (prudenza_vecchie(): le schermate archiviate prima dello storico dei ritratti prendono
ritratto_personale = 1 se c'e' o c'e' stato un ritratto personale). Unendo o dividendo le partite (telemetria.unisci(),
dividi()) le schermate seguono la loro riga di diario, e quelle senza riga l'istante dello scatto. Il sito legge la
tabella (api.php, azioni schermate, schermata, immagine) e scrive le annotazioni e le condivisioni in appunti.sqlite.

Permessi: privato/ e' di chi gioca, col gruppo del server web se c'e' (2750): le cartelle nuove ereditano il gruppo (setgid) e nascono
2750, i file 640 (umask 027 del cronista), cosi' Apache li legge e non li scrive. Nessuna di queste cartelle e'
scrivibile da Apache; si controlla comunque che siano cartelle vere dentro privato/ (realpath), e i file si aprono
con O_NOFOLLOW e si creano con O_EXCL.

uso (diagnosi, senza cronaca): archivio.py normalizza FILE [USCITA.png] [--sito CARTELLA_WEB]
"""
import argparse
import datetime
import hashlib
import io
import json
import os
import re
import stat
import sys
import time
import traceback

try:
    from PIL import Image
except ImportError:          # senza Pillow l'archivio aspetta: le schermate restano nell'arrivo
    Image = None
try:
    import numpy as np
except ImportError:          # senza numpy si archivia com'e', senza normalizzare ne' cercare ritratti
    np = None

SCHEMA = """
CREATE TABLE IF NOT EXISTS schermate (id INTEGER PRIMARY KEY AUTOINCREMENT, partita INTEGER, sessione INTEGER,
    file TEXT NOT NULL UNIQUE, miniatura TEXT NOT NULL, larghezza INTEGER, altezza INTEGER,
    normalizzata INTEGER NOT NULL DEFAULT 0, motore TEXT, reale TEXT NOT NULL, gioco TEXT, x INTEGER, y INTEGER,
    z INTEGER, luogo TEXT, compagnia TEXT NOT NULL DEFAULT '[]', ritratto_personale INTEGER NOT NULL DEFAULT 0,
    origine TEXT, origine_sha256 TEXT);
CREATE INDEX IF NOT EXISTS schermate_partita ON schermate (partita, reale);
CREATE TABLE IF NOT EXISTS archivio_meta (chiave TEXT PRIMARY KEY, valore TEXT NOT NULL);
"""

LARGO, ALTO = 320, 200            # lo schermo del gioco
MINIATURA = (160, 100)            # la miniatura: meta' schermo, come le miniature dei salvataggi di ScummVM
MAX_FILE = 64 * 1024 * 1024       # una finestra 4K a 24 bit, compressa, sta molto sotto
MAX_PIXEL = 40_000_000
FERMO = 1.0                       # secondi dall'ultima scrittura prima di prendere un file
VECCHIO = 5.0                     # un file fermo da tanto si prende anche al primo giro (--una-volta)
DAL_VIVO = 30                     # secondi fra lo scatto e l'ultimo stato visto perche' valga lo stato dal vivo
VICINO_TRACCIA = 90               # secondi fra lo scatto e il punto della via percorsa da cui si prende la posizione
PER_GIRO = 4                      # schermate archiviate al piu' in un giro: tante in arrivo non fermano il diario
RITRATTO = (56, 64)               # i ritratti del gioco (portrait.h)
QUOTA_RITRATTO = 0.9              # pixel uguali perche' un ritratto «compaia» (il puntatore puo' coprirne un pezzo)
NOME_RITRATTO = re.compile(r'^(png-\d{3}|avatar-\d{1,2})\.png\Z')
CHIAVE_RITRATTO = re.compile(r'^(png-\d{3}|avatar-\d{1,2})\Z')
SHA256 = re.compile(r'^[0-9a-f]{64}\Z')
STORICO = 'storico.json'          # i ritratti personali nel tempo (ritratti.py): vedi Archivio.ritratti_al()
MAX_STORICO = 4 << 20
MAX_RITRATTO = 1 << 20            # un ritratto 56x64 a tavolozza fa un paio di KB
MARGINE_RITRATTI = 5              # secondi di tolleranza fra lo scatto e gli istanti dello storico
FINE_SCATTI = 30                  # secondi al piu' per l'ultimo giro (a gioco chiuso), e schermate al piu'
ULTIMO_GIRO = 100
RIPROVA = (10, 30, 60, 120, 300)  # secondi d'attesa prima di riprovare un file che non si e' potuto scrivere, crescenti
NOME_ARRIVO = re.compile(r'^[\w.+-]{1,120}\.png$', re.IGNORECASE)
MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre',
        'ottobre', 'novembre', 'dicembre']
LIVELLI = ['in superficie', 'nei sotterranei (livello 1)', 'nei sotterranei (livello 2)',
           'nei sotterranei (livello 3)', 'nei sotterranei (livello 4)', 'nella Terra dei Gargoyle']


def migra(db):
    """La tabella delle schermate (una cronaca di prima non ce l'ha), con la colonna origine_sha256 (l'impronta del file
    arrivato, per riconoscere un doppione dal contenuto: Archivio.archivia())."""
    db.executescript(SCHEMA)
    if 'origine_sha256' not in {r[1] for r in db.execute('PRAGMA table_info(schermate)')}:
        db.execute('ALTER TABLE schermate ADD COLUMN origine_sha256 TEXT')
    db.commit()


def istante(t):
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def secondi_di(reale):
    try:
        return datetime.datetime.strptime(reale, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).timestamp()
    except (TypeError, ValueError):
        return None


def data_gioco_it(gioco):
    """'7-04-0161 10:00' -> '4 luglio 161, ore 10:00' (come U6.dataGioco del sito); None se illeggibile."""
    m = re.match(r'^(\d+)-(\d+)-(\d+)(?: (\d\d?):(\d\d))?$', gioco or '')
    if not m or not 1 <= int(m.group(1)) <= 12:
        return None
    testo = '%d %s %d' % (int(m.group(2)), MESI[int(m.group(1)) - 1], int(m.group(3)))
    if m.group(4) is not None:
        testo += ', ore %d:%s' % (int(m.group(4)), m.group(5))
    return testo


def testo_diario(luogo_nome, z, gioco):
    """La riga del diario: «Schermata: Britain, 4 luglio 161, ore 10:00». Fuori da ogni zona si dice il livello
    (sotto terra e nella Terra dei Gargoyle); senza stato, «Schermata.»"""
    parti = []
    if luogo_nome:
        parti.append(luogo_nome)
    elif isinstance(z, int) and 0 < z < len(LIVELLI):
        parti.append(LIVELLI[z])
    d = data_gioco_it(gioco)
    if d:
        parti.append(d)
    return 'Schermata: %s.' % ', '.join(parti) if parti else 'Schermata.'


# ----- normalizzazione ------------------------------------------------------------------------------------------
def leggi_tavolozza(sito):
    """I 256 colori del gioco (web/assets/u6/tavolozza.json, conversione v*4 + v//16), o None."""
    try:
        with open(os.path.join(sito, 'assets', 'u6', 'tavolozza.json'), encoding='utf-8') as f:
            colori = json.load(f)['colori']
        return [tuple(int(colori['%02x' % i][k:k + 2], 16) for k in (1, 3, 5)) for i in range(256)]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def chiave565(a):
    """I colori alla precisione dei 16 bit (5, 6 e 5 bit) con cui ScummVM disegna i giochi a 8 bit fuori da OpenGL:
    un colore della tavolozza e la sua copia passata per i 16 bit hanno la stessa chiave, qualunque sia la
    conversione da 6 a 8 bit (v*4, v*4 + v//16, v*255//63). a: array (..., 3) di uint8 -> array di interi."""
    a = a.astype(np.int32)
    return ((a[..., 0] >> 3) << 11) | ((a[..., 1] >> 2) << 5) | (a[..., 2] >> 3)


def mappe(n, lato):
    """Le mappe «pixel della finestra -> pixel del gioco» con cui un ingrandimento senza filtro di n pixel del
    gioco su 'lato' pixel puo' essere stato fatto, ciascuna con i pixel ambigui (o None): il centro del pixel
    (OpenGL, GL_NEAREST), la divisione intera (gli scaler di ScummVM) e, per le 240 righe ogni 200 della correzione
    delle proporzioni, aspect2Real() di graphics/scaler/aspect.h applicata alle righe gia' ingrandite. Il centro del
    pixel cade proprio sul confine fra due pixel del gioco quando (2x + 1) * n / (2 * lato) e' intero (1000 pixel
    per 320: x = 12, 37...): la scheda grafica lo manda all'uno o all'altro, non sempre dalla stessa parte, e quei
    pixel si decidono guardandoli (risolvi())."""
    x = np.arange(lato, dtype=np.int64)
    doppio = (2 * x + 1) * n
    ambigui = doppio % (2 * lato) == 0
    fatte = [(doppio // (2 * lato), ambigui if ambigui.any() else None), ((x * n) // lato, None)]
    if n == ALTO and lato % 240 == 0:
        fatte.append((((x * 5 + 4) // 6) // (lato // 240), None))
    uniche = []
    for m, amb in fatte:
        if m[-1] == n - 1 and np.all(np.diff(m) >= 0) and len(np.unique(m)) == n and \
                not any(np.array_equal(m, u) and amb is None for u, _ in uniche):
            uniche.append((m, amb))
    return uniche


def centri(m, n, amb=None):
    """Per ogni pixel del gioco il pixel della finestra piu' centrale fra quelli che lo mostrano, lasciando fuori,
    se si puo', quelli ambigui."""
    fuori = np.empty(n, dtype=np.int64)
    sicuri = m if amb is None else np.where(amb, -1, m)
    for k in range(n):
        dove = np.nonzero(sicuri == k)[0]
        if not len(dove):
            dove = np.nonzero(m == k)[0]
        fuori[k] = dove[len(dove) // 2]
    return fuori


def risolvi(m, amb, cen, uguale):
    """Decide i pixel ambigui della mappa m: il pixel x della finestra mostra il pixel del gioco m[x] o quello prima,
    secondo quale dei due gli e' uguale (uguale(x, centro)). Una copia della mappa, o None se nessuno dei due."""
    if amb is None:
        return m
    m = m.copy()
    for x in np.nonzero(amb)[0]:
        k = int(m[x])
        if uguale(x, cen[k]):
            continue
        if k > 0 and uguale(x, cen[k - 1]):
            m[x] = k - 1
        else:
            return None
    return m if np.all(np.diff(m) >= 0) else None


def rettangoli(largo, alto, riquadro):
    """I riquadri (x0, y0, w, h) dove puo' stare lo schermo del gioco in una finestra largo x alto, dal piu'
    probabile: ingrandimenti interi (anche diversi fra x e y), con la correzione delle proporzioni (240 righe
    ogni 200), adattati alla finestra conservando le proporzioni (OpenGL), e il riquadro dei pixel non neri; ogni
    misura centrata (per difetto e per eccesso) o appoggiata al riquadro dei pixel non neri."""
    bx0, by0, bx1, by1 = riquadro
    misure = []
    for sx in range(1, largo // LARGO + 1):
        for sy in range(1, alto // ALTO + 1):
            misure.append((LARGO * sx, ALTO * sy))
        if 240 * sx <= alto:
            misure.append((LARGO * sx, 240 * sx))
    for rx, ry in ((LARGO, ALTO), (4, 3)):
        for w, h in ((largo, largo * ry / rx), (alto * rx / ry, alto)):
            for w2 in {int(w), int(w + .5)}:
                for h2 in {int(h), int(h + .5)}:
                    misure.append((w2, h2))
    misure.append((bx1 - bx0, by1 - by0))
    visti, fuori = set(), []
    for w, h in misure:
        if not (LARGO <= w <= largo and ALTO <= h <= alto) or w < bx1 - bx0 or h < by1 - by0:
            continue
        for x0 in sorted({(largo - w) // 2, (largo - w + 1) // 2, bx0, bx1 - w, 0}, key=lambda v: abs(v - (largo - w) / 2)):
            for y0 in sorted({(alto - h) // 2, (alto - h + 1) // 2, by0, by1 - h, 0}, key=lambda v: abs(v - (alto - h) / 2)):
                if 0 <= x0 <= largo - w and 0 <= y0 <= alto - h and x0 <= bx0 and y0 <= by0 \
                        and x0 + w >= bx1 and y0 + h >= by1 and (x0, y0, w, h) not in visti:
                    visti.add((x0, y0, w, h))
                    fuori.append((x0, y0, w, h))
    return fuori


def normalizza(a):
    """a: array alto x largo x 3 (uint8) della finestra salvata. Restituisce (schermo 200x320x3, (x0, y0, w, h)) se
    la finestra e' lo schermo del gioco ingrandito senza filtro (ogni pixel dentro il riquadro e' la copia di un
    pixel del gioco, e intorno e' tutto nero), altrimenti (None, None)."""
    alto, largo = a.shape[:2]
    if largo < LARGO or alto < ALTO:
        return None, None
    acceso = a.any(axis=2)
    if not acceso.any():
        return None, None
    righe, colonne = np.nonzero(acceso.any(axis=1))[0], np.nonzero(acceso.any(axis=0))[0]
    riquadro = (int(colonne[0]), int(righe[0]), int(colonne[-1]) + 1, int(righe[-1]) + 1)
    # dal riquadro piu' grande: il primo che torna e' il piu' grande che torna. Il riquadro 320x200 a scala 1 in una
    # finestra almeno doppia torna sempre (la mappa identita'), anche per una schermata 2x senza la cornice accesa (il
    # finale, l'introduzione, la carta W): non prova niente e non si prende, si tiene l'originale (rilievo 9 dell'audit
    # del 15/12/2026)
    for x0, y0, w, h in sorted(rettangoli(largo, alto, riquadro), key=lambda r: -r[2] * r[3]):
        if (w, h) == (LARGO, ALTO) and (largo, alto) != (LARGO, ALTO) and (largo >= 2 * LARGO or alto >= 2 * ALTO):
            continue
        dentro = a[y0:y0 + h, x0:x0 + w]
        for mr, amb_r in mappe(ALTO, h):
            cr = centri(mr, ALTO, amb_r)
            mr = risolvi(mr, amb_r, cr, lambda y, c: np.array_equal(dentro[y], dentro[c]))
            # prova rapida sulle righe: ogni riga della finestra uguale a quella centrale del suo pixel del gioco
            if mr is None or not np.array_equal(dentro, dentro[cr[mr]]):
                continue
            righe = dentro[cr]
            for mc, amb_c in mappe(LARGO, w):
                cc = centri(mc, LARGO, amb_c)
                mc = risolvi(mc, amb_c, cc, lambda x, c: np.array_equal(righe[:, x], righe[:, c]))
                if mc is None:
                    continue
                piccolo = righe[:, cc]
                if np.array_equal(dentro, piccolo[mr][:, mc]):
                    return np.ascontiguousarray(piccolo), (x0, y0, w, h)
    return None, None


def a_tavolozza(piccolo, tavolozza):
    """Lo schermo normalizzato come immagine a tavolozza (modo P con i 256 colori del gioco), se ogni suo colore e' un
    colore della tavolozza, uguale o passato per i 16 bit (chiave565()); altrimenti None (un effetto del motore che
    mescola i colori: resta a 24 bit)."""
    if tavolozza is None:
        return None
    pal = np.array(tavolozza, dtype=np.uint8)
    esatti = {tuple(c): i for i, c in reversed(list(enumerate(tavolozza)))}
    per_chiave = {}
    for i, k in reversed(list(enumerate(chiave565(pal).tolist()))):
        per_chiave[k] = i
    colori, inverso = np.unique(piccolo.reshape(-1, 3), axis=0, return_inverse=True)
    indici = []
    for c, k in zip(colori.tolist(), chiave565(colori).tolist()):
        i = esatti.get(tuple(c), per_chiave.get(k))
        if i is None:
            return None
        indici.append(i)
    im = Image.fromarray(np.array(indici, dtype=np.uint8)[inverso.reshape(-1)].reshape(ALTO, LARGO), 'P')
    im.putpalette([v for c in tavolozza for v in c])
    return im


def a_colori_del_gioco(im, tavolozza):
    """Un'immagine RGB ridotta ai colori della tavolozza, col colore piu' vicino (senza retino): per le miniature."""
    if tavolozza is None:
        return im
    campione = Image.new('P', (1, 1))
    campione.putpalette([v for c in tavolozza for v in c])
    return im.quantize(palette=campione, dither=Image.Dither.NONE)


def miniatura_di(im, normalizzata, tavolozza):
    """La miniatura: lo schermo a meta' (media di 2x2 pixel); una finestra non normalizzata senza le bande nere,
    ridotta per stare in MINIATURA. Sempre nei colori del gioco."""
    im = im.convert('RGB')
    if normalizzata:
        piccola = im.reduce(2)
    else:
        riq = im.getbbox()
        if riq and (riq[2] - riq[0]) * 2 >= im.width and (riq[3] - riq[1]) * 2 >= im.height:
            im = im.crop(riq)
        f = min(MINIATURA[0] / im.width, MINIATURA[1] / im.height, 1)
        piccola = im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.BOX)
    return a_colori_del_gioco(piccola, tavolozza)


# ----- ritratti personali ---------------------------------------------------------------------------------------
def cerca_ritratti(schermo, ritratti):
    """Compare uno dei ritratti (array 64x56 di chiavi 565) nello schermo normalizzato (200x320x3)? Si provano solo
    le posizioni dove combaciano quasi tutti i pixel di prova, poi si contano quelli uguali di tutto il ritratto."""
    if not ritratti:
        return False
    s = chiave565(schermo)
    H, W = s.shape
    rh, rw = RITRATTO[1], RITRATTO[0]
    if H < rh or W < rw:
        return False
    for r in ritratti:
        punti = [(y, x) for y in range(4, rh, 8) for x in range(3, rw, 7)]
        quanti = np.zeros((H - rh + 1, W - rw + 1), dtype=np.int32)
        for y, x in punti:
            quanti += s[y:y + H - rh + 1, x:x + W - rw + 1] == r[y, x]
        for y0, x0 in zip(*np.nonzero(quanti >= len(punti) * QUOTA_RITRATTO)):
            if np.count_nonzero(s[y0:y0 + rh, x0:x0 + rw] == r) >= rh * rw * QUOTA_RITRATTO:
                return True
    return False


def attivo_fra(da, a, t, inizio=None):
    """La regola unica (Archivio.ritratti_al() e ritratti.attivi_allora(), quindi anche «ritratti.py storico --istante»)
    per dire se un ritratto personale applicato da 'da' ad 'a' (secondi; a None: c'e' ancora) poteva essere nel gioco
    allo scatto t: attivo in un momento qualunque fra l'inizio della sessione di gioco dello scatto ('inizio', se si
    sa: il gioco legge i ritratti quando parte) e lo scatto, con MARGINE_RITRATTI secondi di tolleranza (rilievo 21
    dell'audit del 15/12/2026)."""
    da_quando = min(t, inizio) if isinstance(inizio, (int, float)) else t
    return not (da > t + MARGINE_RITRATTI or (a is not None and a < da_quando - MARGINE_RITRATTI))


class StoricoIlleggibile(Exception):
    """privato/ritratti/storico.json c'e' ma non si puo' usare: il motivo."""


def secondi_iso(v):
    """Un istante ISO in UTC ('2026-09-30T10:29:31Z', anche con i decimali o con +00:00) in secondi; ValueError se
    non lo e'. Senza fuso vale UTC."""
    if not isinstance(v, str) or len(v) > 40:
        raise ValueError(v)
    d = datetime.datetime.fromisoformat(v[:-1] + '+00:00' if v.endswith('Z') else v)
    if d.tzinfo is None:
        d = d.replace(tzinfo=datetime.timezone.utc)
    return d.timestamp()


def leggi_storico(cartella):
    """Le voci di privato/ritratti/storico.json (lo tiene ritratti.py): [(chiave, sha256, da, a)], con da e a in
    secondi (a None: il ritratto e' ancora nei file del gioco). None se il file non c'e'. StoricoIlleggibile se non e'
    un file regolare, e' troppo grande, non e' JSON o una voce non e' come il contratto
    ({"chiave", "sha256", "file": "storico/<sha256>.png", "da": ISO UTC, "a": ISO UTC o null})."""
    try:
        fd = os.open(os.path.join(cartella, STORICO), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    except FileNotFoundError:
        return None
    except OSError as e:
        raise StoricoIlleggibile('%s non si apre (%s)' % (STORICO, e.strerror or e))
    with os.fdopen(fd, 'rb') as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_STORICO:
            raise StoricoIlleggibile('%s non e\' un file regolare o supera %d MB' % (STORICO, MAX_STORICO >> 20))
        dati = f.read(MAX_STORICO + 1)
    try:
        voci = json.loads(dati.decode('utf-8'))
    except ValueError:
        raise StoricoIlleggibile('%s non e\' JSON' % STORICO)
    if not isinstance(voci, list):
        raise StoricoIlleggibile('%s non e\' un elenco' % STORICO)
    fuori = []
    for v in voci:
        try:
            chiave, sha = v['chiave'], v['sha256']
            if not (isinstance(chiave, str) and CHIAVE_RITRATTO.match(chiave) and isinstance(sha, str)
                    and SHA256.match(sha) and v['file'] == 'storico/%s.png' % sha):
                raise ValueError(chiave)
            da = secondi_iso(v['da'])
            a = None if v.get('a') is None else secondi_iso(v['a'])
            if a is not None and a < da:
                raise ValueError(v['a'])
        except (KeyError, TypeError, ValueError, OverflowError):
            raise StoricoIlleggibile('una voce di %s non e\' come il contratto: %.100s' % (STORICO, json.dumps(v)))
        fuori.append((chiave, sha, da, a))
    return fuori


def leggi_ritratto(percorso):
    """Un ritratto 56x64 (PNG di privato/ritratti/) come chiavi 565, senza seguire link; None se non si legge."""
    dati = leggi_file(percorso, MAX_RITRATTO)
    if dati is None:
        return None
    try:
        im = Image.open(io.BytesIO(dati))
        if im.format != 'PNG' or im.size != RITRATTO:
            return None
        return chiave565(np.asarray(im.convert('RGB')))
    except Exception:
        return None


# ----- file -----------------------------------------------------------------------------------------------------
def leggi_file(percorso, massimo=MAX_FILE):
    """I byte di un file regolare, senza seguire link simbolici; None se non e' un file regolare o e' troppo grande."""
    try:
        fd = os.open(percorso, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    except OSError:
        return None
    with os.fdopen(fd, 'rb') as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_size > massimo:
            return None
        dati = f.read(massimo + 1)
        return dati if len(dati) <= massimo else None


def scrivi_nuovo(percorso, dati):
    """Scrive un file che non deve esistere (O_EXCL, O_NOFOLLOW, 640): prima un nome provvisorio, poi il link al nome
    vero, che non sovrascrive niente. False se il nome e' gia' preso."""
    provv = os.path.join(os.path.dirname(percorso), '.%d-%s' % (os.getpid(), os.path.basename(percorso)))
    fd = os.open(provv, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o640)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(dati)
        try:
            os.link(provv, percorso)
        except FileExistsError:
            return False
        return True
    finally:
        os.unlink(provv)


def png_di(im):
    b = io.BytesIO()
    im.save(b, 'PNG', optimize=True)
    return b.getvalue()


class Archivio:
    """Le schermate per il cronista 'cr' (Cronista di cronista.py: db, partita, sessione, stato, zona(), evento())."""

    def __init__(self, cr):
        self.cr = cr
        self.privato = os.path.realpath(os.path.join(cr.sito, 'privato'))
        self.radice = os.path.join(self.privato, 'schermate')
        self.arrivo = os.path.join(self.radice, 'arrivo')
        self.cartella_ritratti = os.path.join(self.privato, 'ritratti')
        self.tavolozza = leggi_tavolozza(cr.sito)
        self.visti = {}          # nome nell'arrivo -> (misura, data) vista al giro prima
        self.scartati = {}       # nome -> (misura, data) di un file che non si e' potuto archiviare (detto una volta)
        # nome -> (firma, quando riprovare, tentativi) di un file che non si e' potuto scrivere (disco pieno, cartella
        # non scrivibile): si riprova con un'attesa crescente (RIPROVA), e la traccia si stampa una volta per motivo
        self.rinvii = {}
        self.motivi_detti = set()
        self.storico, self.firma_storico = None, None    # storico.json letto (voci o l'errore) e la sua firma
        self.copie = {}          # sha256 -> chiavi 565 della copia in privato/ritratti/storico/, lette una volta
        self.avviso_storico = None   # l'ultimo motivo per cui lo storico non si usava (detto una volta)
        self.avvio = time.time()
        self.avvisato = False
        try:
            os.makedirs(self.arrivo, 0o750, exist_ok=True)
        except OSError:
            pass                 # privato/ non scrivibile: lo si dira' al primo giro che trova qualcosa
        self.prudenza_vecchie()

    def cartella(self, relativa):
        """Una cartella dentro privato/schermate/, creata se manca: None se non e' una cartella vera li' dentro."""
        p = os.path.join(self.radice, relativa)
        os.makedirs(p, 0o750, exist_ok=True)
        vero = os.path.realpath(p)
        if vero != os.path.normpath(p) or not vero.startswith(self.privato + os.sep) or not os.path.isdir(vero):
            return None
        return vero

    def giro(self, ultimo=False):
        """Archivia le schermate ferme nell'arrivo. Non solleva eccezioni: un errore si stampa, si annulla cio' che
        il giro aveva scritto e il file resta nell'arrivo per il giro dopo. ultimo: il giro con cui il cronista si
        ferma, a gioco chiuso (lo ferma il lanciatore quando il gioco e' uscito): le schermate si prendono subito,
        senza aspettare di vederle ferme, fino a ULTIMO_GIRO schermate e FINE_SCATTI secondi. Un file ancora a meta'
        (il gioco chiuso a forza mentre scriveva) non si legge come PNG e resta nell'arrivo."""
        if Image is None:
            if not self.avvisato:
                print('archivio: manca Pillow (python3-pil): le schermate restano in %s' % self.arrivo, file=sys.stderr)
                self.avvisato = True
            return 0
        try:
            voci = [e for e in os.scandir(self.arrivo) if NOME_ARRIVO.match(e.name) and e.is_file(follow_symlinks=False)]
        except OSError:
            return 0
        ora, fatte, visti = time.time(), 0, {}
        limite, scadenza = (ULTIMO_GIRO if ultimo else PER_GIRO), time.monotonic() + FINE_SCATTI
        for e in sorted(voci, key=lambda e: e.name):
            try:
                st = e.stat(follow_symlinks=False)
            except OSError:
                continue
            firma = (st.st_size, st.st_mtime_ns)
            visti[e.name] = firma
            if self.scartati.get(e.name) == firma:
                continue
            rinvio = self.rinvii.get(e.name)
            if rinvio and rinvio[0] == firma and time.monotonic() < rinvio[1] and not ultimo:
                continue
            fermo = ultimo or (ora - st.st_mtime >= FERMO and (self.visti.get(e.name) == firma or ora - st.st_mtime >= VECCHIO))
            if not fermo or fatte >= limite or (ultimo and time.monotonic() > scadenza):
                continue
            try:
                if self.archivia(e.name, st):
                    fatte += 1
                self.rinvii.pop(e.name, None)
            except Exception as err:
                self.cr.db.rollback()
                occupata = 'locked' in str(err) or 'busy' in str(err)
                motivo = '%s: %s' % (type(err).__name__, err)
                if not occupata and motivo not in self.motivi_detti:
                    traceback.print_exc()
                    self.motivi_detti.add(motivo)
                if not isinstance(err, OSError) and not occupata:
                    self.scartati[e.name] = firma
                elif isinstance(err, OSError):
                    # un errore che si ripete (rilievo 16 dell'audit del 15/12/2026): non a ogni giro, ma con un'attesa
                    # crescente, e detto una volta per file
                    n = self.rinvii[e.name][2] + 1 if e.name in self.rinvii and self.rinvii[e.name][0] == firma else 0
                    attesa = RIPROVA[min(n, len(RIPROVA) - 1)]
                    self.rinvii[e.name] = (firma, time.monotonic() + attesa, n)
                    if n == 0:
                        print('archivio: %s resta in arrivo (%s): riprovo fra %d secondi, poi a intervalli piu\' lunghi'
                              % (e.name, motivo, attesa), file=sys.stderr)
        self.visti = visti
        self.rinvii = {k: v for k, v in self.rinvii.items() if k in visti}
        return fatte

    def archivia(self, nome, st):
        """Una schermata dall'arrivo all'archivio (vedi l'intestazione). True se e' stata registrata."""
        percorso = os.path.join(self.arrivo, nome)
        reale = istante(st.st_mtime)
        db = self.cr.db
        dati = leggi_file(percorso)
        if dati is None or len(dati) > MAX_FILE:
            return self.scarta(nome, st, 'non e\' un file regolare o supera %d MB' % (MAX_FILE >> 20))
        impronta = hashlib.sha256(dati).hexdigest()
        # gia' registrata da un giro morto prima di togliere il file: lo stesso nome, lo stesso secondo e lo stesso
        # contenuto (ScummVM riusa il nome appena l'arrivo si svuota: due schermate diverse nello stesso secondo non sono
        # un doppione; rilievo 19 dell'audit del 15/12/2026). Una riga di prima, senza impronta, vale come oggi
        for (gia,) in db.execute('SELECT origine_sha256 FROM schermate WHERE origine=? AND reale=?', (nome, reale)):
            if gia is None or gia == impronta:
                os.unlink(percorso)
                return False
        try:
            im = Image.open(io.BytesIO(dati))
            if im.format != 'PNG' or im.width * im.height > MAX_PIXEL:
                return self.scarta(nome, st, 'non e\' un PNG o e\' troppo grande')
            im.load()
        except Exception:
            return self.scarta(nome, st, 'PNG illeggibile')
        rgb = im.convert('RGB')
        piccolo = None
        if np is not None:
            piccolo, _ = normalizza(np.asarray(rgb))
        normalizzata = piccolo is not None
        if normalizzata:
            finale = a_tavolozza(piccolo, self.tavolozza) or Image.fromarray(piccolo, 'RGB')
            byte_finali = png_di(finale)
        else:
            finale, byte_finali = rgb, dati      # tenuta com'e', byte per byte
        mini = png_di(miniatura_di(finale, normalizzata, self.tavolozza))
        stato, partita, sessione, inizio = self.stato_al(st.st_mtime)
        ritratto = self.con_ritratto(piccolo, normalizzata, st.st_mtime, inizio)

        locale = time.localtime(st.st_mtime)
        anno = time.strftime('%Y', locale)
        dir_file, dir_mini = self.cartella(anno), self.cartella(os.path.join('miniature', anno))
        if dir_file is None or dir_mini is None:
            return self.scarta(nome, st, 'le cartelle di privato/schermate non sono cartelle vere')
        base = time.strftime('%Y%m%d-%H%M%S', locale)
        scritti = []
        try:
            for nn in range(100):
                file_nome = '%s-%02d.png' % (base, nn)
                if os.path.lexists(os.path.join(dir_mini, file_nome)):
                    continue
                if scrivi_nuovo(os.path.join(dir_file, file_nome), byte_finali):
                    scritti.append(os.path.join(dir_file, file_nome))
                    break
            else:
                return self.scarta(nome, st, 'cento schermate nello stesso secondo')
            if not scrivi_nuovo(os.path.join(dir_mini, file_nome), mini):
                raise OSError('miniatura gia\' presente: %s' % file_nome)
            scritti.append(os.path.join(dir_mini, file_nome))
            luogo = self.cr.zona(stato) if stato else None
            compagnia = [m['n'] for m in (stato or {}).get('compagnia') or [] if isinstance(m, dict)
                         and isinstance(m.get('n'), int)]
            motore = 'ScummVM' if nome.lower().startswith('scummvm') else None
            gioco = ('%s %s' % (stato.get('data', ''), stato.get('ora', ''))).strip() if stato and stato.get('data') else None
            pos = stato if stato and all(isinstance(stato.get(k), int) for k in ('x', 'y', 'z')) else None
            sid = db.execute('INSERT INTO schermate (partita, sessione, file, miniatura, larghezza, altezza, normalizzata, '
                             'motore, reale, gioco, x, y, z, luogo, compagnia, ritratto_personale, origine, origine_sha256) '
                             'VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                             (partita, sessione, '%s/%s' % (anno, file_nome), 'miniature/%s/%s' % (anno, file_nome),
                              finale.width, finale.height, int(normalizzata), motore, reale, gioco,
                              pos['x'] if pos else None, pos['y'] if pos else None, pos['z'] if pos else None,
                              luogo['en'] if luogo else None, json.dumps(compagnia), int(ritratto), nome, impronta)).lastrowid
            if partita is not None:
                self.cr.evento(pos or stato, 'schermata', testo_diario(luogo['nome'] if luogo else None,
                                                                      pos['z'] if pos else None, gioco),
                               rif='schermata:%d' % sid, pos=pos is not None, reale=reale, partita=partita)
            db.commit()
        except BaseException:
            db.rollback()
            for p in scritti:
                try:
                    os.unlink(p)
                except OSError:
                    pass
            raise
        try:
            os.unlink(percorso)
        except OSError:
            pass                             # la riga c'e': al giro dopo la si riconosce dall'origine
        print('archivio: %s -> %s/%s (%s%s)' % (nome, anno, file_nome, 'normalizzata' if normalizzata else 'com\'era',
                                                ', ritratto personale' if ritratto else ''), file=sys.stderr)
        return True

    def scarta(self, nome, st, perche):
        """Un file che non si archivia: resta nell'arrivo e lo si dice una volta sola (finche' non cambia)."""
        self.scartati[nome] = (st.st_size, st.st_mtime_ns)
        print('archivio: %s resta in arrivo: %s' % (nome, perche), file=sys.stderr)
        return False

    def stato_al(self, t):
        """(stato, partita, sessione, inizio) al momento t dello scatto; inizio e' l'inizio in secondi della sessione di
        gioco che comprendeva t (None se non si sa). Lo stato dal vivo se il gioco l'ha scritto a meno di DAL_VIVO
        secondi dallo scatto; altrimenti la sessione della cronaca che comprendeva t e il punto della via percorsa piu'
        vicino (data, ora e posizione, senza compagnia) o, se la sessione e' quella ancora aperta e non c'e' un punto
        vicino, l'ultimo stato visto; se non c'e' una sessione, niente."""
        cr = self.cr
        if cr.partita is not None and cr.prec and cr.in_sessione and abs(t - cr.ultimo_segnale) <= DAL_VIVO:
            return cr.prec, cr.partita, cr.sessione_id, cr.inizio_sessione or None
        reale = istante(t)
        r = cr.db.execute('SELECT id, partita, inizio FROM sessioni WHERE inizio<=? AND (fine IS NULL OR fine>=?) '
                          'ORDER BY inizio DESC, id DESC LIMIT 1', (reale, reale)).fetchone()
        if not r:
            return None, None, None, None
        sid, pid, inizio = r
        punto = cr.db.execute('SELECT x, y, z, gioco, reale FROM tracce WHERE partita=? AND sessione=? '
                              'ORDER BY abs(julianday(reale) - julianday(?)) LIMIT 1', (pid, sid, reale)).fetchone()
        stato = None
        if punto and abs((secondi_di(punto[4]) or 0) - t) <= VICINO_TRACCIA:
            stato = {'x': punto[0], 'y': punto[1], 'z': punto[2]}
            data, _, ora = (punto[3] or '').partition(' ')
            if data and ora:
                stato.update(data=data, ora=ora)
        elif cr.in_sessione and sid == cr.sessione_id and pid == cr.partita and cr.prec:
            stato = cr.prec
        return stato, pid, sid, secondi_di(inizio)

    # ----- ritratti personali -------------------------------------------------------------------------------------
    def con_ritratto(self, piccolo, normalizzata, t, inizio=None):
        """ritratto_personale di una schermata scattata all'istante t (vedi ritratti_al()): i ritratti che potevano
        essere nel gioco allo scatto, cercati pixel per pixel nella schermata normalizzata; su una schermata tenuta
        com'era non si puo' guardare, e basta che ce ne fosse uno. Quando non si puo' sapere quali erano (lo storico
        manca o non si legge), per prudenza 1 se esiste qualunque ritratto personale."""
        try:
            ritratti, certo = self.ritratti_al(t, inizio)
        except StoricoIlleggibile as e:
            if str(e) != self.avviso_storico:
                print('archivio: %s: le schermate si segnano per prudenza' % e, file=sys.stderr)
                self.avviso_storico = str(e)
            ritratti, certo = [], False
        except Exception:
            traceback.print_exc()
            ritratti, certo = [], False
        if not certo:
            return self.qualche_ritratto()
        if not ritratti:
            return False
        if not normalizzata or np is None:
            return True
        return cerca_ritratti(piccolo, ritratti)

    def leggi_storico(self):
        """Le voci di storico.json, rilette quando il file cambia; StoricoIlleggibile (anche ricordata) o None."""
        try:
            st = os.lstat(os.path.join(self.cartella_ritratti, STORICO))
            firma = (st.st_ino, st.st_size, st.st_mtime_ns, st.st_mode)
        except FileNotFoundError:
            firma = None
        except OSError as e:
            raise StoricoIlleggibile('%s non si legge (%s)' % (STORICO, e.strerror or e))
        if firma is None or firma != self.firma_storico:
            try:
                self.storico = leggi_storico(self.cartella_ritratti) if firma is not None else None
            except StoricoIlleggibile as e:
                self.storico = e
            self.firma_storico = firma
        if isinstance(self.storico, StoricoIlleggibile):
            raise self.storico
        return self.storico

    def attuali(self):
        """Le chiavi dei ritratti applicati adesso (privato/ritratti/<chiave>.png, che ritratti.py tiene)."""
        try:
            return {e.name[:-4] for e in os.scandir(self.cartella_ritratti)
                    if NOME_RITRATTO.match(e.name) and e.is_file(follow_symlinks=False)}
        except FileNotFoundError:
            return set()

    def ritratti_al(self, t, inizio=None):
        """I ritratti personali che potevano essere nei file del gioco allo scatto t (secondi): ([chiavi 565 di
        ciascuno], certo). Lo dice privato/ritratti/storico.json, che tiene ritratti.py: una voce per ogni ritratto
        personale applicato, col periodo in cui e' stato nei file del gioco (da: applicato; a: sostituito, spento,
        tolto o ripristinato; null se c'e' ancora), e la copia in privato/ritratti/storico/<sha256>.png. Non contano
        i ritratti di adesso: una schermata puo' arrivare all'archivio dopo che sono cambiati (scattata appena prima
        di uscire, con U6_SENZA_MAPPA, a cronista fermo). Conta ogni voce attiva in un momento qualunque fra
        l'inizio della sessione di gioco dello scatto ('inizio', se si sa: il gioco legge i ritratti quando parte, e
        un 'applica' a gioco acceso non cambia quelli che mostra) e lo scatto, con MARGINE_RITRATTI di tolleranza.
        certo e' False quando non si puo' sapere: lo storico manca o non si legge, non torna con i ritratti applicati
        adesso (un privato/ritratti/<chiave>.png senza la sua voce attiva: uno storico nato dopo), o la copia di un
        ritratto che conta non si legge."""
        voci = self.leggi_storico()
        if voci is None:
            return [], False
        attive = {v[0] for v in voci if v[3] is None}
        try:
            if not self.attuali() <= attive:
                return [], False
        except OSError:
            return [], False
        ritratti = []
        for chiave, sha, da, a in voci:
            if not attivo_fra(da, a, t, inizio):
                continue
            copia = self.copie.get(sha)
            if copia is None and np is not None:
                copia = leggi_ritratto(os.path.join(self.cartella_ritratti, 'storico', sha + '.png'))
                if copia is not None:
                    self.copie[sha] = copia      # la copia di un'impronta non cambia mai: si legge una volta
            if copia is None:
                return [], False
            ritratti.append(copia)
        return ritratti, True

    def qualche_ritratto(self, largo=False):
        """C'e' (o c'e' stato) qualche ritratto personale? Uno applicato adesso, una copia o una voce dello storico;
        con largo anche una chiave nello stato.json di ritratti.py (caricata anche se mai applicata o spenta). Una
        cartella che c'e' ma non si legge vale si'."""
        try:
            if self.attuali():
                return True
        except OSError:
            return True
        try:
            if any(e.name.endswith('.png') for e in os.scandir(os.path.join(self.cartella_ritratti, 'storico'))):
                return True
        except FileNotFoundError:
            pass
        except OSError:
            return True
        try:
            if self.leggi_storico():
                return True
        except StoricoIlleggibile:
            return True
        if largo:
            dati = leggi_file(os.path.join(self.cartella_ritratti, 'stato.json'), MAX_STORICO)
            if dati is not None:
                try:
                    stato = json.loads(dati.decode('utf-8'))
                    return bool(stato.get('chiavi') or stato.get('applicati'))
                except (ValueError, AttributeError):
                    return True
        return False

    def prudenza_vecchie(self):
        """Una volta sola (segno 'ritratti_nel_tempo' in archivio_meta): le schermate archiviate prima dello storico
        dei ritratti si erano confrontate con i ritratti del momento dell'archiviazione, non dello scatto. Se c'e' o
        c'e' stato qualche ritratto personale, quelle senza il segno lo prendono (il sito chiedera' conferma prima di
        condividerle); il segno non si toglie mai."""
        db = self.cr.db
        try:
            if db.execute("SELECT 1 FROM archivio_meta WHERE chiave='ritratti_nel_tempo'").fetchone():
                return
            n = 0
            if db.execute('SELECT 1 FROM schermate WHERE ritratto_personale=0 LIMIT 1').fetchone() and \
                    self.qualche_ritratto(largo=True):
                n = db.execute('UPDATE schermate SET ritratto_personale=1 WHERE ritratto_personale=0').rowcount
            db.execute("INSERT INTO archivio_meta (chiave, valore) VALUES ('ritratti_nel_tempo', ?)", (istante(time.time()),))
            db.commit()
            if n:
                print('archivio: %d schermate di prima dello storico dei ritratti segnate «potrebbe esserci un ritratto '
                      'personale»' % n, file=sys.stderr)
        except Exception:
            traceback.print_exc()
            db.rollback()


def main():
    ap = argparse.ArgumentParser(description='Archivio delle schermate: prova della normalizzazione, senza cronaca.')
    ap.add_argument('comando', choices=['normalizza'])
    ap.add_argument('file')
    ap.add_argument('uscita', nargs='?')
    ap.add_argument('--sito', default=os.environ.get('U6_SITO') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sito'))
    a = ap.parse_args()
    if Image is None or np is None:
        print('servono Pillow e numpy (python3-pil, python3-numpy)', file=sys.stderr)
        return 1
    im = Image.open(a.file)
    piccolo, riq = normalizza(np.asarray(im.convert('RGB')))
    if piccolo is None:
        print('%s: %dx%d, non normalizzabile (filtro, o non e\' lo schermo del gioco): si terrebbe com\'e\'' % (a.file, *im.size))
        return 0
    tav = leggi_tavolozza(a.sito)
    finale = a_tavolozza(piccolo, tav)
    print('%s: %dx%d, schermo del gioco in %dx%d a %d,%d -> 320x200 %s' % (
        a.file, im.width, im.height, riq[2], riq[3], riq[0], riq[1],
        'a tavolozza' if finale is not None else 'a 24 bit (colori fuori dalla tavolozza)'))
    if a.uscita:
        umask = os.umask(0o027)
        (finale or Image.fromarray(piccolo, 'RGB')).save(a.uscita)
        os.umask(umask)
    return 0


if __name__ == '__main__':
    sys.exit(main())
