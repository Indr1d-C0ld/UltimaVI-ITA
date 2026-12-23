#!/usr/bin/env python3
"""Il bestiario del sito (web/dati/bestiario.json, F5.6; PROGETTO_F5.md 3.4, riquadro 11): una voce per ogni specie
che si puo' incontrare e abbattere, dai dati veri del gioco.

  genera_bestiario.py [--web DIR]               controlla e scrive DIR/dati/bestiario.json (di serie ../web)
  genera_bestiario.py --controlla [--web DIR]   solo il controllo: rifa' il bestiario in memoria e lo confronta
                                                byte per byte con quello scritto (esce con 1 se non torna)
  genera_bestiario.py --anteprima PNG [--web DIR]   in piu' un foglio con tutte le figure, ingrandite 3 volte, per
                                                il controllo a occhio (non va sul sito)

Il file e' un elenco JSON in ordine di nome, una voce per riga. Campi di ogni voce:
  obj               numero d'oggetto della specie (core/u6_objects.h): la chiave 'as' di uccisione e danno, 'obj' di
                    comparsa, k1 delle metriche uccisioni e comparse
  nome, nome_plurale   in italiano, senza articolo. Il singolare e' quello di dati/nomi_oggetti.json (cioe' di
                    LOOK.LZD e traduzione/oggetti.po, il nome che il diario scrive), tranne quattro specie che il gioco
                    chiama come un'altra (NOMI_PROPRI, con la fonte). Il plurale non e' nei dati del gioco (LOOK.LZD
                    non lo porta per le creature): e' scritto qui, nella forma che usa la traduzione dove c'e'
                    («fuochi fatui», «gargoyle alati», «draghi»), invariabile dove lo e' la parola
  tessera           la tessera (numero di tessere.png, 64 per riga) della figura rivolta in basso al secondo passo,
                    con la regola di genera_dati.tessera_di(): la stessa di dati/sprite.json per le specie che la
                    Mappa disegna. Molte specie NON sono nel foglio ridotto sprite.png (nascono dalle uova, non sono
                    sulla carta della partita nuova): il sito le prende da tessere.png. Tre eccezioni: melma e
                    baccello col primo fotogramma (PRIMA_TESSERA), corpser e fuoco fatuo col fotogramma piu' pieno
                    della loro animazione a quattro, perche' quello della regola e' quasi vuoto (QUASI_VUOTA)
  pezzi             solo per le figure di piu' tessere: [[tessera, dx, dy], ...] nell'ordine in cui disegnarle, (0, 0)
                    la casella dell'attore, dx verso est e dy verso sud, come «pezzi» di dati/sprite.json
                    (genera_dati.figura(): tessere doppie, divisi, drago). In piu' l'idra, che il foglio degli sprite
                    non compone: il corpo e' l'attore 374, le otto teste sono l'oggetto 425 nelle otto caselle
                    intorno, coi fotogrammi 0, 4, ... 28 da nord in senso orario (U6Actor::init_hydra,
                    actors/u6_actor.cpp). Il serpente d'argento resta la sola testa: il motore gli disegna un corpo
                    di lunghezza a caso (init_new_silver_serpent)
  valori            {forza, destrezza, intelligenza, pf, danno, esperienza} dalla tabella actor_tbl del Lua di ScummVM
                    (scripts/u6/actor.lua: {for, des, int, pf, danno, allineamento, ..., esp_base} per numero
                    d'oggetto). esperienza e' quella che da' l'uccisione, floor((for+des+int+pf+danno+esp_base)/4)
                    (actor_hit, «exp_gained», actor.lua:1077 prima delle aggiunte del registro), solo se la vittima e'
                    malvagia o caotica in quel momento; i pf e la forza di un esemplare variano un poco
                    (actor_randomise_stat), l'esperienza no
  allineamento      quello della tabella: 'neutrale', 'malvagio', 'buono', 'caotico'. Quello vero di un esemplare
                    nato da un uovo e' dell'uovo (qualita' % 10, se non e' 0: EggManager::spawn_egg,
                    core/egg_manager.cpp; actor_init, actor.lua), e un attore neutrale senza agenda che la compagnia
                    colpisce diventa caotico (actor_yell_for_help, actor.lua)
  compendio         la posizione della creatura nell'elenco «creature» di dati/incantesimi.json (la sua ancora
                    «b<n>» nel documento Bestiario della pagina Manuale, assets/manuale.js), o null: le persone. Le
                    due forme del gargoyle e il rampicante col suo baccello rimandano alla stessa voce
  uovo              1 se qualche uovo della partita nuova la fa nascere (LZOBJBLK e LZDNGBLK: oggetti 335 e il loro
                    contenuto, come genera_dati.py; nasce un attore dove il contenuto e' >= 342, un forziere 98, o ha
                    qualita' non nulla: EggManager::spawn_egg); 0 se no
  persona           1 per i dodici tipi umani (376-387: guerriero ... donna), 0 per le creature: la pagina puo'
                    tenerli a parte

Quali specie: tutti i tipi di actor_tbl tranne quelli che non si combattono come specie (ESCLUSI: l'Avatar, Lord
British, la nave, la scialuppa, la zattera, la mongolfiera, il compagno a cavallo 431, Sinjen alla gogna 263). Sono
56: le 50 delle uova (41 ostili per la tabella, come conta critica_traguardi.md; 46 se si conta anche l'allineamento
dell'uovo), il rampicante 366 che nasce dal suo baccello, e i cinque tipi umani che stanno solo nelle citta'
(mercante, giullare, agricoltore, musicista, donna).

Il secondo testimone, il gioco originale: le stesse tabelle stanno nell'eseguibile ul6/GAME.EXE, che e' compresso con
EXEPACK (Microsoft). Lo strumento lo scompatta in memoria (spacchetta(); il file non si tocca), cerca la tabella dei
numeri d'oggetto (64 parole, nello stesso ordine di actor_tbl, che quindi viene dall'eseguibile) e legge dopo di
essa, a passi di 64 byte, forza, destrezza, intelligenza, esperienza base, danno, pf e un byte di bandiere con
l'allineamento nei bit 5-6 (codificato come lo stato degli attori di OBJLIST, actor_manager.cpp: ((b >> 5) & 3) + 1).
Le 64 righe tornano con il Lua tranne la forza della guardia: 30 nell'originale, 9 in ScummVM (quindi esperienza 44
nell'originale contro 39).

Controllo automatico (sempre, prima di scrivere; con --controlla anche il confronto col file):
  - actor_tbl: 64 righe di 26 campi, la riga di commento che dice l'ordine dei campi invariata;
  - GAME.EXE: firma EXEPACK, tabella degli oggetti trovata una volta sola, allineamento uguale per tutte le 64
    righe, differenze nei numeri solo quelle note (DIFFERENZE_ORIGINALE): una nuova ferma lo strumento;
  - specie: ogni specie delle uova e' nel bestiario (50), ogni esclusa e' davvero in actor_tbl;
  - nomi: il singolare uguale a nomi_oggetti.json (tranne NOMI_PROPRI), un plurale per tutti, nomi unici;
  - Compendio: le 42 creature di incantesimi.json hanno tutte almeno una specie, ogni rimando esiste;
  - tessere: tutte dell'oggetto giusto (le teste dell'idra del 425), uguali a sprite.json dove la' ci sono
    (tessera e pezzi), mai vuote in tessere.png, nessuna animata (ANIMDATA);
  - la regola dell'idra (componi()) rifatta sul drago da' gli stessi pezzi di genera_dati.figura();
  - esperienza: il campione del 2.6 (drago 73, ratto gigante 9, scheletro 14, mimic 22, gargoyle alato 35,
    serpente marino 36) torna.
Riscontro nel gioco (6/10/2026, ScummVM compilata su un display finto, salvataggio dell'inizio, codice alt 214 per
spostarsi e i trucchi del motore; registro degli eventi: le uccisioni portano 'esp', le comparse 'obj' e 'al'):
drago 73, ratto gigante 9, scheletro 14, mimic 22, gargoyle alato 35, serpente marino 36, e in piu' gargoyle
senz'ali 26, fantasma 13, draghetto 30, tutti uguali a «valori»; il mimic si chiama «forziere aperto» e si vede
come la tessera 619; l'idra e' il corpo con le otto teste intorno. La regola del caotico: due cavalli nati
neutrali da un uovo (al 1), colpiti senza morire dall'Avatar, poi uccisi da Iolo, hanno dato 18 ciascuno.
Due esecuzioni danno file identici byte per byte.
"""
import argparse
import io
import json
import os
import re
import struct
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
MAPPA = os.path.dirname(QUI)
RADICE = os.path.dirname(MAPPA)                    # la cartella del progetto
WEB = os.path.join(MAPPA, 'web')
LUA = os.path.join(RADICE, 'scummvm-it', 'devtools', 'create_ultima', 'files', 'ultima6', 'scripts', 'u6',
                   'actor.lua')
EXE = os.path.join(RADICE, 'ul6', 'GAME.EXE')
sys.path.insert(0, QUI)
sys.path.insert(0, os.path.join(RADICE, 'tools'))
sys.dont_write_bytecode = True                     # niente __pycache__ accanto agli strumenti e al cronista

import genera_album   # noqa: E402
import genera_dati    # noqa: E402
import u6lzw          # noqa: E402

UOVO, FORZIERE, RATTO_GIGANTE = 335, 98, 342       # OBJ_U6_EGG, OBJ_U6_CHEST, OBJ_U6_GIANT_RAT
IDRA, CORPO_IDRA, SERPENTE_ARGENTO, DRAGO = 374, 425, 413, 411
# i tipi di actor_tbl che non sono specie da combattere: Lord British (i PF tornano a 255), l'Avatar, i mezzi della
# compagnia (la nave perduta e' 'nave_perduta'; scialuppa e zattera girano il colpo a un membro), il compagno a
# cavallo, Sinjen (il PNG alla gogna, un oggetto)
ESCLUSI = {409, 410, 412, 414, 415, 423, 431, 263}
PERSONE = set(range(376, 388))                     # guerriero ... donna (core/u6_objects.h)
ALLINEAMENTI = {'ALIGNMENT_NEUTRAL': 1, 'ALIGNMENT_EVIL': 2, 'ALIGNMENT_GOOD': 3, 'ALIGNMENT_CHAOTIC': 4}
PAROLE_ALLINEAMENTO = {1: 'neutrale', 2: 'malvagio', 3: 'buono', 4: 'caotico'}
OSTILI = {2, 4}                                    # alignment_is_evil (scripts/u6/init.lua): malvagio o caotico
AGENDA = 0x80                                      # worktype >= 0x80: un PNG con l'agenda (actor_yell_for_help)
# la riga di commento di actor_tbl che dice l'ordine dei campi: se cambia, va riletto il Lua
ORDINE_LUA = ('--[objnum] = {str,dex,int,hp,dmg,alignment,can talk,drops blood,?,?,?,lives in water,flies-immune to '
              'tremor,repel undead,poisonous,strength_based,double dmg from fire,immune to magic (fire only),immune '
              'to poison,undead and immune to death spells,immune to sleep spell,{spell table},{weapon table},'
              '{armor table},{treasure table},exp_related see actor_hit()}')

# i nomi che il gioco da' uguali a un'altra specie, con la fonte del nome scelto
NOMI_PROPRI = {
    FORZIERE: ('mimic', 'mimic'),                             # il Compendio (incantesimi.json); per il gioco e' un forziere
    362: ('gargoyle alato', 'gargoyle alati'),                # traduzione/dialoghi.po («un gargoyle alato», «i gargoyle alati»)
    363: ("gargoyle senz'ali", "gargoyle senz'ali"),          # il Compendio («servitori più piccoli e senz'ali»), dialoghi.po
    365: ('baccello del rampicante', 'baccelli del rampicante'),   # il Compendio: «un baccello fiorito centrale»
}
# i plurali (il singolare e' quello di nomi_oggetti.json): invariabili insetti, vermi putridi, corpser, gremlin,
# senzatesta, troll, mongbat e i gargoyle (traduzione/glossario.md: «gargoyle», invariabile); «rampicanti groviglio»
# come «pesci spada»
PLURALI = {
    342: 'ratti giganti', 343: 'insetti', 344: 'pipistrelli giganti', 345: 'calamari giganti', 346: 'serpenti marini',
    347: 'mietitori', 348: 'pecore', 349: 'cani', 350: 'cervi', 351: 'lupi', 352: 'fantasmi', 353: 'gremlin',
    354: 'topi', 355: 'osservatori', 356: 'uccelli', 357: 'corpser', 358: 'serpenti', 359: 'conigli',
    360: 'vermi putridi', 361: 'ragni giganti', 364: 'lumache acide', 366: 'rampicanti groviglio', 367: 'demoni',
    368: 'scheletri', 369: 'draghetti', 370: 'senzatesta', 371: 'troll', 372: 'mongbat', 373: 'fuochi fatui',
    374: 'idre', 375: 'melme', 376: 'guerrieri', 377: 'spadaccini', 378: 'maghi', 379: 'paesani', 380: 'mercanti',
    381: 'bambini', 382: 'guardie', 383: 'giullari', 384: 'contadini', 385: 'agricoltori', 386: 'musicisti',
    387: 'donne', 388: 'gatti', 411: 'draghi', 413: "serpenti d'argento", 424: 'ciclopi', 426: 'scorpioni giganti',
    427: 'formiche giganti', 428: 'mucche', 429: 'alligatori', 430: 'cavalli',
}
# specie -> la creatura del Compendio, per il suo nome inglese (incantesimi.json, «nome_en»: la chiave con cui
# genera_manuale.py toglie i doppioni)
COMPENDIO = {
    342: 'Rat, giant', 343: 'Insects', 344: 'Bat, giant', 345: 'Squid, giant', 346: 'Sea Serpent', 347: 'Reaper',
    348: 'Sheep', 349: 'Dog', 350: 'Deer', 351: 'Wolf', 352: 'Ghost', 353: 'Gremlin', 354: 'Mouse', 355: 'Gazer',
    356: 'Bird', 357: 'Corpser', 358: 'Snake', 359: 'Rabbit', 360: 'Rotworms', 361: 'Spider, giant',
    362: 'Gargoyles', 363: 'Gargoyles', 364: 'Acid Slug', 365: 'Tangle Vine', 366: 'Tangle Vine', 367: 'Daemon',
    368: 'Skeleton', 369: 'Drake', 370: 'Headless', 371: 'Troll', 372: 'Mongbat', 373: 'Wisp', 374: 'Hydra',
    375: 'Slime', 388: 'Cat', 411: 'Dragon', 413: 'Silver Serpent', 424: 'Cyclops', 426: 'Scorpion, giant',
    427: 'Ant, giant', 428: 'Cow', 429: 'Alligator', 430: 'Horse', FORZIERE: 'Mimic',
}
# le specie che il motore disegna col primo fotogramma, dove la regola di genera_dati.tessera_di() cadrebbe sulle
# tessere di un altro oggetto: la melma, il cui fotogramma dice quali melme ha accanto (slime_update_frames,
# actor.lua; U6Actor::set_direction non lo cambia), da sola lo 0; il baccello del rampicante, che nasce immobile
# (worktype 0xe, U6Actor::is_immobile: set_direction non lo tocca) e resta al fotogramma 0 di create_temp_actor
PRIMA_TESSERA = {375, 365}
# sotto tanti pixel opachi (su 256) una figura a quattro fotogrammi non si riconosce: si prende il piu' pieno
QUASI_VUOTA = 16
# le differenze note fra GAME.EXE e actor_tbl: (oggetto, campo) -> (originale, Lua). Una nuova ferma lo strumento
DIFFERENZE_ORIGINALE = {(382, 'forza'): (30, 9)}
CAMPI_VALORI = ('forza', 'destrezza', 'intelligenza', 'pf', 'danno')
# il campione del controllo a mano (PROGETTO_F5.md 2.6): specie -> esperienza
CAMPIONE = {DRAGO: 73, RATTO_GIGANTE: 9, 368: 14, FORZIERE: 22, 362: 35, 346: 36}


class Errore(Exception):
    pass


# --- actor_tbl del Lua -------------------------------------------------------------------------------------------

def campi_lua(corpo):
    """'5, 5, 2, {}, {17,128}' -> ['5', '5', '2', '{}', '{17,128}']: le virgole del primo livello."""
    campi, profondita, attuale = [], 0, ''
    for c in corpo:
        if c == '{':
            profondita += 1
        elif c == '}':
            profondita -= 1
        if c == ',' and profondita == 0:
            campi.append(attuale.strip())
            attuale = ''
        else:
            attuale += c
    campi.append(attuale.strip())
    return campi


def tabella_lua(percorso=LUA):
    """[(obj, nome inglese del commento, [for, des, int, pf, danno], allineamento 1-4, esp_base)] nell'ordine del
    file, che e' quello delle tabelle di GAME.EXE."""
    testo = open(percorso, encoding='latin-1').read()
    if ORDINE_LUA not in testo:
        raise Errore('actor.lua: la riga che descrive i campi di actor_tbl e\' cambiata: rileggere il Lua')
    inizio = testo.index('actor_tbl = {')
    testo = testo[inizio:testo.index('\n}\n', inizio)]
    righe, commento = [], None
    for riga in testo.split('\n')[1:]:
        m = re.match(r'\s*-+\s*(.*?)\s*$', riga)
        if m:
            commento = m.group(1)
            continue
        m = re.match(r'\s*\[(\d+)\]\s*=\s*\{(.*)\}\s*,?\s*$', riga)
        if not m:
            if riga.strip():
                raise Errore('actor.lua: riga di actor_tbl non riconosciuta: %r' % riga)
            continue
        campi = campi_lua(m.group(2))
        if len(campi) != 26 or campi[5] not in ALLINEAMENTI:
            raise Errore('actor.lua: la riga dell\'oggetto %s ha %d campi o un allineamento ignoto' % (m.group(1), len(campi)))
        righe.append((int(m.group(1)), commento, [int(v) for v in campi[:5]], ALLINEAMENTI[campi[5]], int(campi[25])))
    if len(righe) != 64 or len({r[0] for r in righe}) != 64:
        raise Errore('actor.lua: actor_tbl ha %d righe (attese 64 diverse)' % len(righe))
    return righe


def esperienza(valori, base):
    """L'esperienza di un'uccisione (actor_hit): floor((for + des + int + pf + danno + esp_base) / 4)."""
    return (sum(valori) + base) // 4


# --- le stesse tabelle nell'eseguibile originale --------------------------------------------------------------------

def spacchetta(dati):
    """L'immagine di un eseguibile compresso con EXEPACK, scompattata. L'intestazione EXEPACK sta a CS:0 del
    programma caricato (IP reale, CS reale, -, dimensione, SP, SS, paragrafi di destinazione, paragrafi da saltare,
    'RB'); i dati compressi vanno dall'inizio dell'immagine a CS*16 meno (salto - 1) paragrafi, e si leggono
    all'indietro: dopo i byte 0xff di riempimento, comandi di un byte con la lunghezza su due (0xb0 riempi con il
    byte che segue, 0xb2 copia tanti byte), fino al comando col bit 0 acceso. Le rilocazioni non servono."""
    if dati[:2] != b'MZ':
        raise Errore('GAME.EXE: non e\' un eseguibile MZ')
    _, ultima, pagine, _, paragrafi, _, _, _, _, _, ip, cs = struct.unpack_from('<12H', dati)
    fine = (pagine - 1) * 512 + ultima if ultima else pagine * 512
    immagine = dati[paragrafi * 16:fine]
    if ip not in (16, 18) or immagine[cs * 16 + ip - 2:cs * 16 + ip] != b'RB':
        raise Errore('GAME.EXE: firma EXEPACK non trovata')
    destinazione, salto = struct.unpack_from('<2H', immagine, cs * 16 + 12)
    if ip == 16:
        salto = 1
    lunghezza = cs * 16 - (salto - 1) * 16
    buf = bytearray(max(destinazione * 16, lunghezza))
    buf[:lunghezza] = immagine[:lunghezza]
    src, dst = lunghezza, destinazione * 16
    while src > 0 and buf[src - 1] == 0xff:
        src -= 1
    while True:
        cmd, n = buf[src - 1], buf[src - 2] << 8 | buf[src - 3]
        src -= 3
        if cmd & 0xfe == 0xb0:
            buf[dst - n:dst] = bytes([buf[src - 1]]) * n
            src -= 1
        elif cmd & 0xfe == 0xb2:
            buf[dst - n:dst] = bytes(buf[src - n:src])
            src -= n
        else:
            raise Errore('GAME.EXE: comando EXEPACK ignoto 0x%02x' % cmd)
        dst -= n
        if cmd & 1:
            break
    return bytes(buf[:destinazione * 16])


def tabella_originale(lua, percorso=EXE):
    """obj -> {'valori': [for, des, int, pf, danno], 'allineamento': 1-4, 'esp_base': n} da GAME.EXE. La tabella dei
    numeri d'oggetto si cerca con quelli di actor_tbl nello stesso ordine; dopo di essa (e due byte a zero) un
    vettore di 64 byte per campo: forza, destrezza, intelligenza, esperienza base, danno, pf, bandiere."""
    immagine = spacchetta(open(percorso, 'rb').read())
    oggetti = b''.join(struct.pack('<H', r[0]) for r in lua)
    trovati = [m.start() for m in re.finditer(re.escape(oggetti), immagine)]
    if len(trovati) != 1:
        raise Errore('GAME.EXE: la tabella dei numeri d\'oggetto di actor_tbl si trova %d volte' % len(trovati))
    n = len(lua)
    inizio = trovati[0] + 2 * n + 2

    def vettore(k):
        return immagine[inizio + k * n:inizio + (k + 1) * n]
    forza, destrezza, intelligenza, esp_base, danno, pf, bandiere = (vettore(k) for k in range(7))
    return {r[0]: {'valori': [forza[i], destrezza[i], intelligenza[i], pf[i], danno[i]],
                   'allineamento': ((bandiere[i] >> 5) & 3) + 1, 'esp_base': esp_base[i]}
            for i, r in enumerate(lua)}


def confronta_originale(lua, originale):
    """Le differenze fra le due tabelle: {(obj, campo): (originale, Lua)}. L'allineamento deve tornare per tutte le righe
    (e' anche la prova che i vettori sono stati letti al posto giusto)."""
    diverse = {}
    for obj, _, valori, allineamento, base in lua:
        d = originale[obj]
        if d['allineamento'] != allineamento:
            raise Errore('GAME.EXE: allineamento dell\'oggetto %d %d nell\'originale, %d nel Lua: tabelle lette male?'
                         % (obj, d['allineamento'], allineamento))
        for campo, a, b in zip(CAMPI_VALORI + ('esp_base',), d['valori'] + [d['esp_base']], valori + [base]):
            if a != b:
                diverse[(obj, campo)] = (a, b)
    if len(diverse) > 8:
        raise Errore('GAME.EXE: %d differenze col Lua: tabelle lette male?' % len(diverse))
    return diverse


# --- uova e attori della partita nuova ------------------------------------------------------------------------------

def blocchi_oggetti():
    """I 64 blocchi di superficie e i 5 dei sotterranei, come genera_dati.main(); poi OBJLIST di LZDNGBLK."""
    superficie = u6lzw.decompress(genera_dati.rd('LZOBJBLK'))
    sotto = u6lzw.decompress(genera_dati.rd('LZDNGBLK'))
    blocchi, pos = [], 0
    for _ in range(64):
        objs, pos = genera_dati.leggi_oggetti(superficie, pos)
        blocchi.append(objs)
    pos = 0
    for _ in range(5):
        objs, pos = genera_dati.leggi_oggetti(sotto, pos)
        blocchi.append(objs)
    return blocchi, sotto[pos:]


def uova(blocchi, allineamento_tabella):
    """specie -> {'uova': n, 'ostili': n, 'neutrali': n}: per ogni uovo sulla carta, le creature che contiene
    (oggetti nel contenitore, indice del padre come genera_dati.main()). Nasce un attore se il contenuto e' >= 342,
    un forziere (il mimic) o ha qualita' non nulla (il suo worktype); l'allineamento e' quello dell'uovo (qualita'
    % 10), quello della tabella se e' 0."""
    specie = {}
    for objs in blocchi:
        for i, o in enumerate(objs):
            if o['obj'] != UOVO or o['st'] != 0:
                continue
            al_uovo = o['qual'] % 10
            for c in objs:
                if c['st'] != 0x08 or ((c['y'] & 0x3f) << 10) + c['x'] != i:
                    continue
                if not (c['obj'] >= RATTO_GIGANTE or c['obj'] == FORZIERE or c['qual'] != 0):
                    continue                              # reagenti, oro...: oggetti, non attori
                al = al_uovo or allineamento_tabella.get(c['obj'], 0)
                s = specie.setdefault(c['obj'], {'uova': 0, 'ostili': 0, 'neutrali': 0, 'agenda': 0})
                s['uova'] += 1
                s['ostili' if al in OSTILI else 'neutrali'] += 1
                if c['qual'] >= AGENDA:
                    s['agenda'] += 1
    return specie


def attori_partita_nuova(objlist):
    """[(id, obj, allineamento, worktype)] dei 255 attori di OBJLIST (actor_manager.cpp: oggetto a 0x400, stato a
    0x800 con l'allineamento nei bit 5-6, worktype a 0x11f1)."""
    attori = []
    for i in range(1, 256):
        o1, o2 = objlist[0x400 + 2 * i:0x400 + 2 * i + 2]
        obj = o1 + ((o2 & 3) << 8)
        if obj:
            attori.append((i, obj, ((objlist[0x800 + i] & 0x60) >> 5) + 1, objlist[0x11f1 + i]))
    return attori


# --- tessere ---------------------------------------------------------------------------------------------------------

def componi(radice, attorno, flag2, flag3):
    """I pezzi di una figura con gli oggetti che la circondano [(t, dx, dy)], nell'ordine di genera_dati.figura()
    (MapWindow::drawObjs): prima gli oggetti col flag 0x4 di TILEFLAG, poi gli altri, dal basso a destra, coi soli
    pezzi non «sopra»; poi l'attore (prima i pezzi normali, poi quelli «sopra»); poi i pezzi «sopra» degli oggetti."""
    attorno = sorted(attorno, key=lambda p: (-p[2], -p[1]))

    def sopra(p):
        return bool(flag2[p[0]] & 0x10)
    pezzi = []
    for prima in (True, False):
        for t, x, y in attorno:
            if bool(flag3[t] & 0x4) == prima:
                pezzi += [p for p in genera_dati.doppia(t, x, y, flag2) if not sopra(p)]
    pezzi += [p for p in genera_dati.doppia(radice, 0, 0, flag2) if not sopra(p)]
    pezzi += [p for p in genera_dati.doppia(radice, 0, 0, flag2) if sopra(p)]
    for t, x, y in attorno:
        pezzi += [p for p in genera_dati.doppia(t, x, y, flag2) if sopra(p)]
    return pezzi


def teste_idra(base):
    """Le otto teste dell'idra intorno al corpo: (tessera, dx, dy), da nord in senso orario (U6Actor::init_hydra)."""
    caselle = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
    return [(base[CORPO_IDRA] + 4 * k, dx, dy) for k, (dx, dy) in enumerate(caselle)]


def figura(obj, base, tipi, flag2, flag3, opachi):
    """(tessera, pezzi): la tessera di genera_dati.tessera_di() (la prima, per PRIMA_TESSERA; per una figura quasi
    vuota il fotogramma piu' pieno, sotto) e i pezzi della figura intera ([] se e' una). opachi(t): i pixel opachi
    della tessera t in tessere.png."""
    t = base[obj] if obj in PRIMA_TESSERA else genera_dati.tessera_di(obj, base, tipi)[0]
    fotogrammi, per_direzione, per_fotogramma, primo = tipi.get(obj, (None,) * 4)
    if (fotogrammi, per_direzione, per_fotogramma) == (0, 0, 1) and opachi(t) < QUASI_VUOTA:
        # i tipi a quattro fotogrammi senza direzione (U6Actor::set_direction: frames_per_direction 0 vale 4, e
        # il fotogramma e' walk_frame): il corpser che spunta (7 pixel), il fuoco fatuo piu' piccolo (12)
        animazione = [base[obj] + primo + k for k in range(4)]
        t = max(animazione, key=lambda f: (opachi(f), -f))
    if obj == IDRA:
        pezzi = componi(t, teste_idra(base), flag2, flag3)
    elif obj in genera_dati.NON_COMPOSTI:
        pezzi = genera_dati.doppia(t, 0, 0, flag2)      # il serpente d'argento: la testa (sopra)
    else:
        pezzi = genera_dati.figura(obj, t, flag2, flag3)
    return t, ([list(p) for p in pezzi] if len(pezzi) > 1 else [])


# --- il bestiario -----------------------------------------------------------------------------------------------------

def chiave_nome(nome):
    return re.sub(r"[^a-z ]", '', nome.lower().replace('à', 'a').replace('è', 'e').replace('ì', 'i')
                  .replace('ò', 'o').replace('ù', 'u'))


def costruisci(web):
    """(bestiario, resoconto): le voci e cio' che il controllo ha visto. Solleva Errore se qualcosa non torna."""
    lua = tabella_lua()
    diverse = confronta_originale(lua, tabella_originale(lua))
    nuove = {k: v for k, v in diverse.items()
             if k not in DIFFERENZE_ORIGINALE or DIFFERENZE_ORIGINALE[k] != v}
    if nuove or set(DIFFERENZE_ORIGINALE) - set(diverse):
        raise Errore('GAME.EXE e actor_tbl: differenze cambiate. Ora: %s; note: %s' % (diverse, DIFFERENZE_ORIGINALE))
    tabella = {r[0]: r for r in lua}
    mancano = ESCLUSI - set(tabella)
    if mancano:
        raise Errore('esclusi che non sono in actor_tbl: %s' % sorted(mancano))
    specie = sorted(set(tabella) - ESCLUSI)

    with open(os.path.join(web, 'dati', 'nomi_oggetti.json'), encoding='utf-8') as f:
        nomi_oggetti = json.load(f)
    with open(os.path.join(web, 'dati', 'incantesimi.json'), encoding='utf-8') as f:
        creature = json.load(f)['creature']
    with open(os.path.join(web, 'dati', 'sprite.json'), encoding='utf-8') as f:
        sprite = json.load(f)
    indice_compendio = {c['nome_en']: i for i, c in enumerate(creature)}
    if len(indice_compendio) != len(creature):
        raise Errore('incantesimi.json: nomi inglesi delle creature ripetuti')

    blocchi, objlist = blocchi_oggetti()
    nate = uova(blocchi, {o: r[3] for o, r in tabella.items()})
    fuori = sorted(set(nate) - set(specie))
    if fuori:
        raise Errore('specie delle uova che non sono nel bestiario: %s' % fuori)
    con_agenda = sorted(o for o, s in nate.items() if s['agenda'])
    if con_agenda:
        raise Errore('uova con creature che hanno un\'agenda (worktype >= 0x80): %s; la regola del caotico non '
                     'vale per loro' % con_agenda)

    esp_lua = {o: esperienza(tabella[o][2], tabella[o][4]) for o in specie}

    base = genera_dati.basetile()
    tipi = genera_album.tipi_attore()
    flag2, flag3 = genera_dati.flag_tessere()
    animate = genera_dati.animazioni()
    opachi = pixel_opachi(web)
    # la regola dell'idra, rifatta sul drago, deve dare gli stessi pezzi della figura di genera_dati
    t_drago = genera_dati.tessera_di(DRAGO, base, tipi)[0]
    attorno_drago = [(t_drago + 8, 0, 1), (t_drago + 16, 0, -1), (t_drago + 24, 1, 0), (t_drago + 32, -1, 0)]
    if componi(t_drago, attorno_drago, flag2, flag3) != genera_dati.figura(DRAGO, t_drago, flag2, flag3):
        raise Errore('componi() non ricompone il drago come genera_dati.figura()')

    voci = []
    for o in specie:
        singolare = nomi_oggetti[str(o)][0]
        if o in NOMI_PROPRI:
            singolare, plurale = NOMI_PROPRI[o]
        else:
            plurale = PLURALI.get(o)
        if not singolare or not plurale:
            raise Errore('specie %d senza nome o senza plurale' % o)
        tessera, pezzi = figura(o, base, tipi, flag2, flag3, opachi)
        proprie = set(genera_dati.tessere_proprie(o, base))
        if o == IDRA:
            proprie |= set(genera_dati.tessere_proprie(CORPO_IDRA, base))
        estranee = sorted({p[0] for p in pezzi} - proprie) + ([tessera] if tessera not in proprie else [])
        if estranee:
            raise Errore('la figura della specie %d usa tessere di altri oggetti: %s' % (o, estranee))
        if str(o) in sprite['tessera'] and sprite['tessera'][str(o)] != tessera:
            raise Errore('specie %d: tessera %d, ma sprite.json dice %d' % (o, tessera, sprite['tessera'][str(o)]))
        if str(o) in sprite['pezzi'] and sprite['pezzi'][str(o)] != pezzi:
            raise Errore('specie %d: pezzi diversi da sprite.json' % o)
        if ({tessera} | {p[0] for p in pezzi}) & set(animate):
            raise Errore('specie %d: tessera animata (ANIMDATA), da trattare come in genera_dati' % o)
        lua_o = tabella[o]
        valori = dict(zip(CAMPI_VALORI, lua_o[2]), esperienza=esp_lua[o])
        voce = {'obj': o, 'nome': singolare, 'nome_plurale': plurale, 'tessera': tessera}
        if pezzi:
            voce['pezzi'] = pezzi
        voce['valori'] = valori
        voce['allineamento'] = PAROLE_ALLINEAMENTO[lua_o[3]]
        voce['compendio'] = indice_compendio[COMPENDIO[o]] if o in COMPENDIO else None
        voce['uovo'] = 1 if o in nate else 0
        voce['persona'] = 1 if o in PERSONE else 0
        voci.append(voce)

    # nomi, Compendio, tessere
    for o in NOMI_PROPRI:
        if o not in specie:
            raise Errore('NOMI_PROPRI: %d non e\' una specie' % o)
    sbagliati = sorted(set(PLURALI) - set(specie)) + sorted(set(COMPENDIO) - set(specie))
    if sbagliati:
        raise Errore('PLURALI o COMPENDIO per oggetti che non sono specie: %s' % sbagliati)
    ignoti = sorted(set(COMPENDIO.values()) - set(indice_compendio))
    senza = sorted(set(indice_compendio) - set(COMPENDIO.values()))
    if ignoti or senza:
        raise Errore('Compendio: rimandi a creature che non ci sono %s; creature senza specie %s' % (ignoti, senza))
    if PERSONE & set(COMPENDIO) or not PERSONE <= set(specie):
        raise Errore('le persone non sono nel Compendio e sono tutte specie del bestiario')
    nomi = [v['nome'] for v in voci]
    if len(set(nomi)) != len(nomi):
        raise Errore('nomi ripetuti nel bestiario: %s' % sorted({n for n in nomi if nomi.count(n) > 1}))
    vuote = tessere_vuote(voci, opachi)
    if vuote:
        raise Errore('tessere vuote in tessere.png: %s' % vuote)

    # il campione del 2.6
    per_obj = {v['obj']: v for v in voci}
    for o, valore in sorted(CAMPIONE.items()):
        if per_obj[o]['valori']['esperienza'] != valore:
            raise Errore('campione: la specie %d da\' %d (atteso %d)' % (o, per_obj[o]['valori']['esperienza'], valore))

    voci.sort(key=lambda v: (chiave_nome(v['nome']), v['obj']))
    resoconto = {
        'specie': len(voci), 'uova': len(nate),
        'ostili_dalle_uova': sum(1 for s in nate.values() if s['ostili']),
        'ostili_per_tabella': sum(1 for o in nate if tabella[o][3] in OSTILI),
        'persone': sum(v['persona'] for v in voci), 'compendio': len({v['compendio'] for v in voci} - {None}),
        'composte': sum(1 for v in voci if 'pezzi' in v), 'nel_foglio': sum(1 for v in voci if str(v['obj']) in sprite['tessera']),
        'differenze_originale': diverse, 'nomi': {v['obj']: v['nome'] for v in voci},
        'attori_ostili_partita_nuova': [a for a in attori_partita_nuova(objlist) if a[2] in OSTILI],
    }
    return voci, resoconto


def pixel_opachi(web):
    """t -> pixel opachi della tessera t in tessere.png (64 per riga, 16x16), con la memoria dei conti fatti."""
    from PIL import Image
    foglio = Image.open(os.path.join(web, 'assets', 'u6', 'tessere.png')).convert('RGBA')
    conti = {}

    def opachi(t):
        if t not in conti:
            pezzo = foglio.crop(((t % 64) * 16, (t // 64) * 16, (t % 64) * 16 + 16, (t // 64) * 16 + 16))
            conti[t] = sum(1 for *_, a in pezzo.getdata() if a)
        return conti[t]
    return opachi


def tessere_vuote(voci, opachi):
    """Le tessere delle figure che in tessere.png non hanno nemmeno un pixel opaco."""
    return sorted({(v['obj'], t) for v in voci for t in [v['tessera']] + [p[0] for p in v.get('pezzi', [])]
                   if not opachi(t)})


def testo_json(voci):
    """Una voce per riga, come la leggono i diff; compatto dentro la riga."""
    return '[\n' + ',\n'.join(json.dumps(v, ensure_ascii=False, separators=(',', ':')) for v in voci) + '\n]\n'


def anteprima(web, voci, percorso, scala=3):
    """Un foglio PNG con ogni figura composta come la disegnerebbe la pagina, il numero e il nome."""
    from PIL import Image, ImageDraw
    foglio = Image.open(os.path.join(web, 'assets', 'u6', 'tessere.png')).convert('RGBA')
    cella, colonne = 4 * 16, 8
    righe = (len(voci) + colonne - 1) // colonne
    img = Image.new('RGBA', (colonne * cella * scala, righe * (cella + 12) * scala), (40, 40, 40, 255))
    disegno = ImageDraw.Draw(img)
    for i, v in enumerate(voci):
        x0, y0 = (i % colonne) * cella, (i // colonne) * (cella + 12)
        figura_img = Image.new('RGBA', (cella, cella), (90, 90, 90, 255))
        for t, dx, dy in v.get('pezzi') or [[v['tessera'], 0, 0]]:
            pezzo = foglio.crop(((t % 64) * 16, (t // 64) * 16, (t % 64) * 16 + 16, (t // 64) * 16 + 16))
            figura_img.alpha_composite(pezzo, (24 + dx * 16, 24 + dy * 16))
        img.paste(figura_img.resize((cella * scala, cella * scala), Image.NEAREST), (x0 * scala, y0 * scala))
        disegno.text((x0 * scala + 4, (y0 + cella) * scala + 2), '%d %s' % (v['obj'], v['nome']), fill=(255, 255, 255, 255))
    img.save(percorso)


def main():
    p = argparse.ArgumentParser(description='Il bestiario del sito: web/dati/bestiario.json (vedi l\'intestazione).')
    p.add_argument('--web', default=WEB, help='la cartella del sito (di serie mappa/web)')
    p.add_argument('--controlla', action='store_true', help='solo il controllo, e il confronto col file scritto')
    p.add_argument('--anteprima', metavar='PNG', help='scrive anche un foglio con tutte le figure')
    a = p.parse_args()
    web = os.path.abspath(a.web)
    try:
        voci, r = costruisci(web)
    except Errore as e:
        sys.exit('genera_bestiario: %s' % e)
    testo = testo_json(voci)
    destinazione = os.path.join(web, 'dati', 'bestiario.json')
    nome = r['nomi']
    print('bestiario: %d specie (%d persone), %d dalle uova (%d ostili per la tabella, %d con l\'uovo), %d creature del '
          'Compendio, %d figure composte, %d nel foglio della Mappa'
          % (r['specie'], r['persone'], r['uova'], r['ostili_per_tabella'], r['ostili_dalle_uova'], r['compendio'],
             r['composte'], r['nel_foglio']))
    print('  GAME.EXE come actor_tbl, tranne: %s' % '; '.join(
        '%s di %s %d nell\'originale, %d in ScummVM' % (campo, nome[o], d, l) for (o, campo), (d, l) in sorted(r['differenze_originale'].items())))
    if r['attori_ostili_partita_nuova']:
        print('  attori ostili nella partita nuova: %s' % r['attori_ostili_partita_nuova'])
    if a.anteprima:
        anteprima(web, voci, a.anteprima)
        print('  anteprima: %s' % a.anteprima)
    if a.controlla:
        try:
            scritto = open(destinazione, encoding='utf-8').read()
        except OSError as e:
            sys.exit('genera_bestiario: %s non letto (%s)' % (destinazione, e))
        if scritto != testo:
            sys.exit('genera_bestiario: %s non e\' quello che i dati danno oggi: rigenerarlo' % destinazione)
        print('  %s: uguale ai dati' % destinazione)
        return
    provvisorio = destinazione + '.nuovo'
    with io.open(provvisorio, 'w', encoding='utf-8', newline='\n') as f:
        f.write(testo)
    os.replace(provvisorio, destinazione)
    print('  scritto %s (%d byte)' % (destinazione, len(testo.encode('utf-8'))))


if __name__ == '__main__':
    main()
