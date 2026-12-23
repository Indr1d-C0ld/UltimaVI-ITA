#!/usr/bin/env python3
"""Dati dell'Album dei personaggi (web/dati/album.json), dai dialoghi tradotti.

Per ogni PNG con un dialogo: nome e aspetto italiani, come si presenta (la risposta alla
parola chiave "job", in italiano, come nella partita nuova), il luogo dove vive (con la stessa regola delle zone del
cronista, sotto), il ritratto originale, se puo' unirsi alla compagnia (opcode JOIN), la
tessera del suo sprite rivolto in basso e i bit di dialogo che i listati gli accendono.
I dialoghi modificati in mod/converse/ prevalgono su src/converse/, come nella build.

Campi di ogni voce (la pagina Personaggi, assets/personaggi.js; le Statistiche leggono id e ritratto):
  id, nome, aspetto, lavoro, dialogo, livello (z della casa), compagno
  citta        il luogo della zona dove vive (nome italiano di luoghi.json), il castello di Lord British,
               'Terra dei Gargoyle', 'Sotterranei', oppure null (fuori da ogni zona in superficie)
  grande_citta vero per le dodici citta' (CITTA del cronista)
  dintorni     solo con citta null: il luogo piu' vicino in proporzione, senza limite ("fuori citta', verso ...")
  ritratto     vero se il gioco gli mostra un ritratto; ritratto_n il numero del file assets/u6/ritratti/NNN.png
               (di solito l'id; il fuoco fatuo e la guardia usano i ritratti 192 e 193, portrait_u6.cpp)
  sprite       la tessera (numero di tessere.png) dello sprite rivolto in basso, o null
  bit          i bit del suo byte dei flag di dialogo che qualche listato accende (SETF), in ordine (vuoto per la
               guardia, che parla da attore temporaneo: vedi bit_accesi), senza i contatori di Penumbra e, dalla F6.2, senza
               i bit «già detto» delle reazioni (web/dati/reazioni.json): non sono cose che si sanno del personaggio, e
               quelli del karma si spengono e si riaccendono (PROGETTO_F6.md §2.2 regola 16, §3.3). La pagina Personaggi
               le mostra a parte, in «Ti ha parlato di…»
"""
import glob
import json
import math
import os
import re
import struct
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.join(QUI, '..', '..')
sys.path.insert(0, os.path.join(RADICE, 'tools'))
import u6po    # noqa: E402

WEB = os.path.join(QUI, '..', 'web')
NUVIE = os.path.join(RADICE, 'scummvm-it', 'engines', 'ultima', 'nuvie')
# come CITTA, ZONA_CITTA e ZONA_LUOGO di cronista.py (valori 'en' di luoghi.json): la zona di un luogo e' un disco
# di 80 caselle per le citta' e di 20 per il resto, e fra piu' zone vince quella di cui si e' piu' vicini al centro
# in proporzione alla sua ampiezza (Cronista.zona()). Cosi' l'album dice il luogo che il diario scrive all'incontro.
CITTA = {'Britain', 'Trinsic', 'Yew', 'Minoc', 'Moonglow', 'Jhelom', 'Skara Brae', 'New Magincia',
         "Buc's Den", 'Cove', 'Paws', "Serpent's Hold"}
ZONA_CITTA, ZONA_LUOGO = 80, 20
# il castello di Lord British non e' in luoghi.json e per il cronista sta nella zona di Britain (a 71 caselle dal
# centro). L'album lo tiene a parte: il recinto del fossato, misurato sulla mappa (tessere di superficie), vale
# prima della regola delle zone
CASTELLO = {'nome': 'Castello di Lord British', 'x0': 281, 'y0': 336, 'x1': 333, 'y1': 391, 'z': 0}
GARGOYLE, SOTTERRANEI = 'Terra dei Gargoyle', 'Sotterranei'
# le figure speciali, che nella partita nuova non sono attori (OBJLIST vuoto da 188 in su): l'oggetto con cui si
# parla (u6_objects.h: le statue 397-399) o, per fuoco fatuo e guardia, il tipo d'attore con cui
# Converse::get_script_num() sceglie il loro dialogo (373 e 382). Gli altari dei santuari parlano da un oggetto
# invisibile (OBJ_U6_SHRINE 393, tessera vuota) e la Singolarita' non ha una forma sua: per loro una tessera
# che li dice, la runa della virtu' (872-879, nell'ordine degli altari 192-199) e l'ankh (592)
OGGETTI_SPECIALI = {189: 397, 190: 398, 191: 399, 201: 373, 202: 382}
TESSERE_SPECIALI = {**{n: 872 + n - 192 for n in range(192, 200)}, 200: 592}
# i ritratti (PortraitU6::get_portrait_num): uno per attore fino al 194, ma 192-200 (altari e Singolarita')
# non ne hanno e i numeri 192-194 sono quelli del fuoco fatuo, della guardia e del gargoyle
RITRATTI_SPECIALI = {201: 192, 202: 193}
SENZA_RITRATTO = set(range(192, 201))
NUVIE_DIR_S = 2      # core/nuvie_defs.h
TESTO = re.compile(r'^\s*TEXT "((?:[^"\\]|\\.)*)"\s*$')
# SETF <attore> EVAL <bit> EVAL, con numeri scritti "d3:N" o "N"; d3:235 (0xeb) e' il PNG del dialogo
SETF = re.compile(r'^\s*SETF (?:d3:)?(\d+) EVAL (?:d3:)?(\d+) EVAL\s*$')
SE_STESSO = 235
# un IF che prova soltanto un bit del PNG del dialogo: «IF d3:235 d3:1 FLAG EVAL» (non quelli con altre condizioni,
# ne' «... FLAG d3:0 EQ», il bit spento, che nella partita nuova e' vero)
SE_STESSO_IF = re.compile(r'^\s*IF (?:d3:)?235 (?:d3:)?\d+ FLAG EVAL\s*$')
# altri IF che nella partita nuova sono falsi (audit del 15/12/2026, contenuti.md rilievo 6): il PNG nella compagnia
# (Julia), il PNG senza piu' un oggetto che all'inizio ha (Peer e Trebor senza atti di proprieta': «ma le avete
# comprate tutte voi!»), il PNG all'osteria (variabile 32 = 138: Arty, che al lavoro e' il costruttore di navi)
FALSO_IF = [re.compile(r'^\s*IF (?:d3:)?235 INPARTY EVAL\s*$'),
            re.compile(r'^\s*IF (?:d3:)?235 (?:d[34]:)?\d+ (?:d3:)?0 HASOBJ (?:d3:)?0 EQ EVAL\s*$'),
            re.compile(r'^\s*IF (?:d3:)?235 (?:d3:)?149 .*HASOBJ (?:LOR )?(?:d3:)?0 EQ EVAL\s*$'),
            re.compile(r'^\s*IF 32 VAR (?:d3:)?138 EQ EVAL\s*$')]
# IF presi per veri senza fermarsi al loro ELSE: gli atti di proprieta' (149) che Peer e Trebor hanno all'inizio, e la
# variabile che quel ramo accende («IF 1 VAR EVAL»: navi «e» scialuppe)
PRIMO_RAMO_IF = re.compile(r'^\s*IF ((?:d3:)?235 (?:d3:)?149 .*HASOBJ .*LOR|1 VAR) EVAL\s*$')
# e una variabile che il saluto mette a 1 solo col PNG nella compagnia (Gorn: «IF d3:235 INPARTY EVAL», poi
# «DECL 0 VAR» e «ASSIGN d3:1 EVAL»): il suo «IF 0 VAR EVAL» e' falso come l'INPARTY


def falsi_del_listato(righe):
    """Le righe IF che nella partita nuova sono false: FALSO_IF e gli «IF n VAR EVAL» delle variabili accese solo dentro
    un IF d3:235 INPARTY."""
    falsi, dentro, decl = set(), False, None
    for r in righe:
        if FALSO_IF[0].match(r):
            dentro, decl = True, None
            continue
        if dentro:
            m = re.match(r'\s*DECL (\d+) VAR\s*$', r)
            if m:
                decl = m.group(1)
            elif decl is not None and re.match(r'\s*ASSIGN (?:d3:)?1 EVAL\s*$', r):
                falsi.add('IF %s VAR EVAL' % decl)
            elif re.match(r'\s*(ENDIF|ELSE)\b', r):
                dentro = False
    return falsi
# i listati di chi parla da attore temporaneo (core/converse.cpp, get_script_num: fuoco fatuo e guardia)
ATTORI_TEMPORANEI = {201, 202}
# bit che non sono scoperte ma un numero: Penumbra tiene nei bit 1-3 la fascia di karma dell'ultima lettura + 1
# (mod/converse/A041_Penumbra.u6s, F5.7), quindi si accendono e si spengono e non dicono che cosa si sa di lei
BIT_CONTATORE = {41: {1, 2, 3}}
# F6.2: i bit «già detto» delle reazioni (il mondo si accorge di te), letti da web/dati/reazioni.json, che scrive
# mappa/studio/_lavoro/f6/prove/f62/sito/dati_f62.py dai listati: si rifa' prima quello, poi l'album
REAZIONI = os.path.join(WEB, 'dati', 'reazioni.json')


def bit_delle_reazioni():
    """PNG -> i bit «già detto» delle reazioni di reazioni.json (vuoto se il file non c'e')."""
    if not os.path.exists(REAZIONI):
        return {}
    fuori = {}
    for r in json.load(open(REAZIONI, encoding='utf-8')).get('reazioni', []):
        fuori.setdefault(int(r['npc']), set()).add(int(r['bit']))
    return fuori


def pulisci(t):
    """Testo di dialogo leggibile fuori dal gioco."""
    t = t.replace('$P', 'Avatar').replace('@', '')
    t = re.sub(r'\*\s*', ' ', t)          # interruzioni di pagina
    # $G e' il titolo che il motore mette al posto del genere dell'Avatar (milord/milady anche nella traduzione,
    # Player::get_gender_title; traduzione/glossario.md): fuori dal gioco non c'e' un genere, e nemmeno una forma
    # neutra, quindi il vocativo si toglie con la sua virgola. «Sono un sarto, $G.» -> «Sono un sarto.»;
    # «$G, sono...» -> «Sono...»; «Salute $G!» -> «Salute!». Il ` davanti (la maiuscola) va via con lui
    t = re.sub(r'\s*,\s*`?\$G\b', '', t)
    t = re.sub(r'(^|["“(]\s*|[.!?]\s+)`?\$G\b\s*,?\s*(\w)', lambda m: m.group(1) + m.group(2).upper(), t)
    t = re.sub(r'\s*`?\$G\b', '', t)
    # le altre variabili di testo ($Z la risposta di prima, $0-$9 le stringhe del listato) non si sanno: vanno via,
    # con la virgola se chiudono la frase («Cosa volete dire, $Z?» -> «Cosa volete dire?»)
    t = re.sub(r'\s*,\s*`?\$[A-Z0-9](?=\s*(?:[.,;:!?"]|$))', '', t)
    t = re.sub(r'`?\$[A-Z0-9]', '', t)
    t = re.sub(r'\s+', ' ', t)
    t = re.sub(r' ([,.;:!?])', r'\1', t)     # uno spazio rimasto davanti alla punteggiatura
    return t.strip()


def presentazione(righe, ctx, po):
    """Il primo blocco di risposta alla parola chiave "job", tradotto, come nella partita nuova: un IF che prova solo un
    bit del PNG stesso (IF d3:235 N FLAG EVAL: le varianti di dopo un filo o una reazione, F6.2-F6.4) nella partita
    nuova e' falso, e il suo ramo si salta fino al suo ELSE o al suo ENDIF. Cosi' la scheda dei Personaggi non anticipa
    come finisce una missione (il Fabbricante gargoyle della F6.4, mod/converse/B073_Goodscrafter.u6s, risposta «job»:
    collaudo del 9/10/2026). Allo stesso modo si saltano gli IF di falsi_del_listato() (audit del 15/12/2026)."""
    falsi = falsi_del_listato(righe)
    for i, r in enumerate(righe):
        m = re.match(r'\s*KEYWORDS "(.*)"', r)
        if not m or 'job' not in m.group(1).split(','):
            continue
        pezzi = []
        salta = 0           # dentro il ramo di un IF sul bit del PNG stesso: la profondita' degli IF annidati
        aperti = 0          # IF presi per veri (il primo ramo) ancora aperti: il loro ELSE si salta fino all'ENDIF
        oltre = 0           # dentro un ELSE da saltare: la profondita'
        for r2 in righe[i + 1:]:
            if oltre:
                if re.match(r'\s*IF\b', r2):
                    oltre += 1
                elif re.match(r'\s*ENDIF\b', r2):
                    oltre -= 1
                continue
            if salta:
                if re.match(r'\s*IF\b', r2):
                    salta += 1
                elif re.match(r'\s*ENDIF\b', r2):
                    salta -= 1
                elif salta == 1 and re.match(r'\s*ELSE\b', r2):
                    salta = 0           # il ramo ELSE, che nella partita nuova vale
                continue
            if SE_STESSO_IF.match(r2) or any(f.match(r2) for f in FALSO_IF) or r2.strip() in falsi:
                salta = 1
                continue
            # un IF da prendere per vero, con un ELSE e il testo che segue il suo ENDIF (Peer: «Vendo navi e scialuppe.»)
            if re.match(r'\s*IF\b', r2) and PRIMO_RAMO_IF.match(r2):
                aperti += 1
                continue
            if aperti and re.match(r'\s*ELSE\b', r2):
                aperti, oltre = aperti - 1, 1
                continue
            if aperti and re.match(r'\s*ENDIF\b', r2):
                aperti -= 1
                continue
            # si prende il primo ramo: ci si ferma all'ELSE di una condizione o alla risposta successiva
            if re.match(r'\s*(KEYWORDS|JUMP|BYE|ENDANSWER|ASK|ELSE|L\d+:)', r2):
                break
            t = TESTO.match(r2)
            if t:
                en = t.group(1).encode('latin-1').decode('unicode_escape')
                e = po.get((ctx, en))
                pezzi.append(e.msgstr if e and e.msgstr else en)
        testo = pulisci(' '.join(pezzi))
        if testo:
            return testo
    return ''


# --- dove vive -------------------------------------------------------------------------------------------------

def zona(luoghi, x, y, z):
    """Il luogo nella cui zona sta il punto (Cronista.zona()), o None."""
    migliore, dist = None, 1e9
    for l in luoghi:
        if l['z'] != z:
            continue
        d = math.hypot(l['x'] - x, l['y'] - y) / (ZONA_CITTA if l['en'] in CITTA else ZONA_LUOGO)
        if d <= 1 and d < dist:
            migliore, dist = l, d
    return migliore


def piu_vicino(luoghi, x, y, z):
    """Il luogo piu' vicino in proporzione alla sua zona, anche fuori da ogni zona (None se al livello non ce n'e')."""
    voci = [(math.hypot(l['x'] - x, l['y'] - y) / (ZONA_CITTA if l['en'] in CITTA else ZONA_LUOGO), i, l)
            for i, l in enumerate(luoghi) if l['z'] == z]
    return min(voci)[2] if voci else None


def nel_castello(x, y, z):
    return z == CASTELLO['z'] and CASTELLO['x0'] <= x <= CASTELLO['x1'] and CASTELLO['y0'] <= y <= CASTELLO['y1']


def punti_di_casa(p):
    """I punti da cui si cerca dove vive un PNG: la prima voce dell'agenda (il primo orario del giorno: di solito
    il letto), poi le altre dalla piu' lunga (le ore fino alla voce seguente, girando la mezzanotte), poi la
    posizione della partita nuova."""
    agenda = p.get('agenda') or []
    punti = [tuple(agenda[0][3:6])] if agenda else []
    n = len(agenda)
    durate = sorted(((((agenda[(i + 1) % n][0] - v[0]) % 24) or 24, -i, tuple(v[3:6])) for i, v in enumerate(agenda)),
                    reverse=True)
    punti += [d[2] for d in durate]
    if p.get('x') is not None:
        punti.append((p['x'], p['y'], p['z']))
    visti = []
    for q in punti:
        if q not in visti:
            visti.append(q)
    return visti


def dove_vive(p, luoghi):
    """(citta, grande_citta, dintorni, z) di un PNG di personaggi.json."""
    punti = punti_di_casa(p)
    for x, y, z in punti:
        if nel_castello(x, y, z):
            return CASTELLO['nome'], False, None, z
        l = zona(luoghi, x, y, z)
        if l:
            return l['nome'], l['en'] in CITTA, None, z
    if not punti:
        return None, False, None, None
    x, y, z = punti[0]
    if z == 5:
        return GARGOYLE, False, None, z
    if z != 0:
        # nei sotterranei i luoghi di luoghi.json sono gli ingressi in superficie: non si dice quale sotterraneo
        return SOTTERRANEI, False, None, z
    vicino = piu_vicino(luoghi, x, y, z)
    return None, False, (vicino['nome'] if vicino else None), z


# --- sprite ----------------------------------------------------------------------------------------------------

def tipi_attore():
    """base_obj_n -> (frames_per_direction, tiles_per_direction, tiles_per_frame, tile_start_offset), dalla
    tabella u6ActorTypes di Nuvie (actors/u6_actor_types.h, con i numeri di core/u6_objects.h)."""
    costanti = {m.group(1): int(m.group(2), 0) for m in re.finditer(
        r'#define\s+(OBJ_U6_\w+)\s+(\w+)', open(os.path.join(NUVIE, 'core', 'u6_objects.h'), encoding='latin-1').read())}
    testo = open(os.path.join(NUVIE, 'actors', 'u6_actor_types.h'), encoding='latin-1').read()
    testo = testo[testo.index('u6ActorTypes[]'):]
    testo = testo[:testo.index('};')]
    tipi = {}
    for m in re.finditer(r'\{\s*(OBJ_U6_\w+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,', testo):
        obj = costanti[m.group(1)]
        if obj and obj not in tipi:         # l'ultima riga (OBJ_U6_NOTHING) chiude la tabella
            tipi[obj] = tuple(int(m.group(k)) for k in range(2, 6))
    if len(tipi) < 60:
        sys.exit('album: tabella degli attori di Nuvie non riconosciuta (%d tipi)' % len(tipi))
    return tipi


def sprite(obj, basetile, tipi):
    """La tessera rivolta in basso, come U6Actor::get_downward_facing_tile_num() (actors/u6_actor.cpp). Per un
    oggetto che non e' un tipo d'attore la sua prima tessera: le statue, e i PNG che la partita nuova mette come
    oggetto (le quattro persone che dormono, 146, e Sinjen alla gogna, 263), dove Nuvie ricadrebbe sull'ultima riga
    della tabella (OBJ_U6_NOTHING) e darebbe una tessera a caso."""
    if not obj or obj >= len(basetile):
        return None
    t = tipi.get(obj)
    if t is None:
        return basetile[obj]
    fotogrammi, per_direzione, per_fotogramma, primo = t
    spostamento = 1 if fotogrammi > 1 else 0          # il secondo fotogramma, per quasi tutti i tipi
    return basetile[obj] + primo + (NUVIE_DIR_S * per_direzione + per_fotogramma - 1) + spostamento


# --- bit di dialogo --------------------------------------------------------------------------------------------

def bit_accesi(listati):
    """PNG -> bit del suo byte dei flag che qualche listato accende. I SETF con attore e bit variabili (uno solo,
    in A004_Iolo) non si possono leggere e restano fuori; quelli sul byte di un altro PNG (Mole accende i bit 2-5
    di Glen, 146, e il 6 nell'originale) valgono per quel PNG. Nella F5 i listati accendevano 291 coppie
    (studio/traguardi.md, par. 0), e una non tocca un byte fisso: fuoco fatuo e guardia parlano da attori temporanei
    (numero oltre 200, e Converse::get_script_num sceglie il listato 201 o 202 dal loro oggetto), e d3:235 e' l'attore
    che parla (converse_interpret.cpp, val_n: converse->npc_num), quindi il SETF 235 della guardia accende il bit 0
    della guardia di quel momento, non del byte 202. Il fuoco fatuo scrive d3:201 e i suoi bit restano. Per la guardia
    la pagina non mostra una barra che non puo' salire. Coppie sui byte fissi: 290 nella F5, 291 dalla F6 (il bit 1 di
    Shubin), 300 dopo la F6.1 (Matt e rune), 310 dopo la F6.4 (i fili; rifatto il 9/10/2026). I bit di BIT_CONTATORE (Penumbra) non contano, e
    dalla F6.2 nemmeno i bit «già detto» delle reazioni (bit_delle_reazioni())."""
    coppie = {}
    for percorso in listati.values():
        righe = open(percorso, encoding='latin-1').read().split('\n')
        sident = next((re.match(r'\s*SIDENT (\d+) "', r) for r in righe if 'SIDENT' in r), None)
        if not sident:
            continue
        n = int(sident.group(1))
        for r in righe:
            m = SETF.match(r)
            if m:
                chi, b = int(m.group(1)), int(m.group(2))
                if chi == SE_STESSO and n in ATTORI_TEMPORANEI:
                    continue
                coppie.setdefault(n if chi == SE_STESSO else chi, set()).add(b)
    reazioni = bit_delle_reazioni()
    return {n: sorted(b - BIT_CONTATORE.get(n, set()) - reazioni.get(n, set())) for n, b in coppie.items()}


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--uscita', default=os.path.join(WEB, 'dati', 'album.json'),
                    help='dove scrivere (di serie web/dati/album.json; un altro file per confrontare senza toccare il sito)')
    a = ap.parse_args()
    po = u6po.read(os.path.join(RADICE, 'traduzione', 'dialoghi.po'))
    luoghi = json.load(open(os.path.join(WEB, 'dati', 'luoghi.json'), encoding='utf-8'))
    png = {p['id']: p for p in json.load(open(os.path.join(WEB, 'dati', 'personaggi.json'), encoding='utf-8'))}
    listati = {os.path.basename(f): f for f in glob.glob(os.path.join(RADICE, 'src', 'converse', '*.u6s'))}
    listati.update({os.path.basename(f): f for f in glob.glob(os.path.join(RADICE, 'mod', 'converse', '*.u6s'))})
    dati = open(os.path.join(RADICE, 'ul6', 'BASETILE'), 'rb').read()
    basetile = [struct.unpack_from('<H', dati, 2 * i)[0] for i in range(len(dati) // 2)]
    tipi = tipi_attore()
    bit = bit_accesi(listati)

    album = []
    for nome_file, percorso in sorted(listati.items()):
        righe = open(percorso, encoding='latin-1').read().split('\n')
        sident = next((re.match(r'\s*SIDENT (\d+) "(.*)"', r) for r in righe if 'SIDENT' in r), None)
        if not sident:
            continue
        n, nome_en = int(sident.group(1)), sident.group(2)
        ctx = nome_file[:-4]
        nome = po.get((ctx + '|nome', nome_en))
        aspetto_en = next((m.group(1).encode('latin-1').decode('unicode_escape') for r in righe
                           for m in [re.match(r'\s*SLOOK "((?:[^"\\]|\\.)*)"', r)] if m), '')
        aspetto = po.get((ctx + '|aspetto', aspetto_en))
        p = png.get(n, {})
        citta, grande, dintorni, z = dove_vive(p, luoghi) if p else (None, False, None, None)
        n_ritratto = RITRATTI_SPECIALI.get(n, None if n in SENZA_RITRATTO else n)
        ha_ritratto = n_ritratto is not None and os.path.exists(
            os.path.join(WEB, 'assets', 'u6', 'ritratti', '%03d.png' % n_ritratto))
        voce = {
            'id': n,
            'nome': (nome.msgstr if nome and nome.msgstr else nome_en),
            'aspetto': pulisci(aspetto.msgstr if aspetto and aspetto.msgstr else aspetto_en),
            'lavoro': presentazione(righe, ctx, po),
            'citta': citta,
            'grande_citta': grande,
            'livello': z,
            'ritratto': ha_ritratto,
            # compagno: chi usa gli opcode JOIN/LEAVE, piu' Dupre, Shamino e Iolo (attori 2-4), che sono
            # nel gruppo dall'inizio e non lo lasciano mai (la parola "join" da sola non basta: vale anche
            # per le gilde)
            'compagno': n in (2, 3, 4) or any(re.search(r'\b(JOIN|LEAVE)\b', r) for r in righe),
            'dialogo': ctx,
            'sprite': TESSERE_SPECIALI[n] if n in TESSERE_SPECIALI else
            sprite(p.get('o') if p else OGGETTI_SPECIALI.get(n), basetile, tipi),
            'bit': bit.get(n, []),
        }
        if ha_ritratto:
            voce['ritratto_n'] = n_ritratto
        if dintorni:
            voce['dintorni'] = dintorni
        album.append(voce)
    with open(a.uscita, 'w', encoding='utf-8') as f:
        json.dump(album, f, ensure_ascii=False, separators=(',', ':'))
    abitanti = [a for a in album if 2 <= a['id'] <= 187]
    print('%d personaggi, %d con ritratto, %d con presentazione, %d possibili compagni, %d con sprite' % (
        len(album), sum(a['ritratto'] for a in album), sum(bool(a['lavoro']) for a in album),
        sum(a['compagno'] for a in album), sum(a['sprite'] is not None for a in album)))
    print('abitanti: %d, senza luogo %d (%s); coppie PNG/bit sui byte fissi: %d' % (
        len(abitanti), sum(not a['citta'] for a in abitanti),
        ', '.join('%s verso %s' % (a['nome'], a.get('dintorni')) for a in abitanti if not a['citta']),
        sum(len(v) for v in bit.values())))


if __name__ == '__main__':
    main()
