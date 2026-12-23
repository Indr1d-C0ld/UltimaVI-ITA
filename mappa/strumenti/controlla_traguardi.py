#!/usr/bin/env python3
"""Controlla i dati dei traguardi nuovi della F5 e delle botteghe della F6.6 (web/dati/traguardi_nuovi.json,
ingressi.json, impilabili.json).

Riscontra il file con il contratto F5.2 (punti A e B) e con studio/traguardi_verificati.md, da cui viene:
  - forma di ogni voce: i dodici campi, i loro tipi, categorie della pagina (PROGETTO_F5.md 4.2), gruppi,
    spoiler, fonte;
  - id unici e diversi da quelli di catalogo.json (traguardi e missioni) e di traguardi_generali.json; titoli unici,
    anche rispetto ai titoli dei traguardi esistenti e delle missioni del catalogo (senza badare alle maiuscole);
  - condizioni: tipi e campi esatti (tipi di vero() e tipi nuovi), statistiche note, riferimenti a traguardi e a
    ingressi che esistono, profondita' non oltre il fondo dell'ingresso, traversate fra ingressi della stessa rete,
    «sito» e «carriera» solo nei traguardi di carriera, la chiave dei «punti» uguale all'id;
  - gruppi (traguardi_verificati.md 12.4): conteggio solo nel gruppo 5, cavalca solo nel 4, nel gruppo 1 solo tipi e
    statistiche che il cronista aveva gia'; conteggi per gruppo 96 + 67 + 5 + 2 + 85, per categoria dello studio e
    segreti (12.1), nessun sospeso, dodici di carriera, 56 segreti, 255 traguardi (i 246 della F5 e i 9 delle
    botteghe della F6.6, traguardi_verificati.md 7.1);
  - testi: titolo, descrizione, segreto, esito sospeso e ambito uguali al documento, riga per riga;
  - tessere: numero di tessere.png non vuota, e presente nel foglio ridotto icone.png (icone.json);
  - ingressi.json: campi, arrivi uguali alla traduzione del motore, reti simmetriche, arrivi di ingressi diversi
    lontani fra loro (il riconoscimento non e' ambiguo) e, se ci sono i file del gioco, aperture vere in ul6/, con
    la scala in salita dell'arrivo che riporta proprio sull'apertura (e' la risalita delle traversate);
  - impilabili.json: la lista di ObjManager::is_stackable, che comprende quella di genera_dati.stackable();
  - onda 3 (22/12/2026): il campo spoiler (0, 1 o 2) anche su ogni traguardo del catalogo e dei generali, e la voce:
    nessun tu rivolto al giocatore fuori dalle citazioni nei dati del sito (voce.py controlla); il campo da_fare
    su ogni passo, e strati della sintesi che nominano passi del catalogo.
Esce con 1 se qualcosa non torna. Uso: controlla_traguardi.py [cartella del sito, di serie mappa/web]
"""
import collections
import json
import math
import os
import re
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voce  # noqa: E402  (la voce del «voi», qui accanto)

QUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(QUI, '..', 'web')
DOC = os.path.join(QUI, '..', 'studio', 'traguardi_verificati.md')
GIOCO = os.path.join(QUI, '..', '..', 'ul6')

CAMPI = ['id', 'titolo', 'descrizione', 'condizione', 'segreto', 'spoiler', 'categoria', 'tessera',
         'gruppo', 'sospeso', 'carriera', 'fonte']
CATEGORIE = ['missioni', 'viaggi', 'sotterranei', 'incontri', 'virtu', 'crescita', 'combattimento', 'magia',
             'economia', 'vita', 'curiosita', 'segreti', 'sfide', 'carriera']
GRUPPI = {1: 96, 2: 67, 3: 5, 4: 2, 5: 85}           # F6.6: +2 nel gruppo 1, +1 nel 2, +6 nel 5; 15/12/2026: socio_della_gilda dal 1 al 5
SOSPESI = set()      # i quattro sospesi della F5 sono sbloccati il 1/12/2026 (traguardi_verificati.md 12.1)
TOTALE = 255         # i 246 della F5.2 e i 9 delle botteghe (F6.6): le righe del file
SEGRETI = 56         # 55 della F5.2 e mercante_di_lana (F6.6)
# 12.1: categorie dello studio (sezioni del documento), con quanti traguardi e quanti segreti; economia con i nove delle
# botteghe della F6.6 (7.1, uno segreto)
STUDIO = {'esplorazione': (48, 6), 'bestiario': (33, 3), 'magia': (27, 4), 'incontri': (28, 5), 'virtù': (13, 11),
          'economia': (21, 1), 'vita': (21, 1), 'curiosita': (21, 6), 'segreti': (10, 10), 'sfide': (13, 6),
          'crescita': (4, 2), 'meta': (16, 1)}
SEZIONE_STUDIO = {'2': 'esplorazione', '3': 'bestiario', '4': 'magia', '5': 'incontri', '6': 'virtù',
                  '7': 'economia', '8': 'vita', '11': 'meta'}

# statistiche che il cronista contava prima della F5.2 (cronista.py, stat()) e quelle nuove (traguardi_verificati.md
# 1.2, «Statistiche nuove»; contratto F5.2, punto B)
STAT_VECCHIE = {'passi', 'esperienza_guadagnata', 'secondi_di_gioco', 'sessioni', 'morti', 'resurrezioni', 'riposi',
                'portali_rossi', 'portali_lunari', 'compagni_caduti', 'caricamenti', 'luoghi_visitati',
                'citta_visitate', 'dungeon_visitati', 'livelli_visti', 'png_conosciuti', 'giorni', 'finale',
                'compagni_max', 'livello_max', 'karma_max'} | {'livelli_%d' % z for z in range(6)}
STAT_NUOVE = {'miglia_mare', 'miglia_cielo', 'minuti_sotto', 'minuti_notte', 'portali_rossi_distinti',
              'portali_blu_distinti', 'bordo_mondo', 'karma_perso', 'karma_calo_max', 'meditazioni',
              'compagni_diversi', 'discese_con_shamino', 'naufragi', 'quasi_morto', 'sessione_max', 'notti_reali',
              'secondi_totali', 'specie_abbattute', 'giro_mondo', 'uccisioni_stimate'}
TIPI_VECCHI = {'flag', 'oggetto', 'oggetti', 'luogo', 'karma_min', 'karma_max', 'compagnia', 'livello', 'veicolo',
               'gargoyle', 'quest', 'livello_personaggio', 'pietra_raccolta', 'pietra_posata', 'timer', 'alcol',
               'stat', 'non', 'tutte', 'una'}
# «eventi» (il diario, in cronaca.sqlite) e' la tabella di «Il cronista instancabile» (sito eventi, 11)
TABELLE_SITO = {'quaderno', 'note_mappa', 'disegni', 'annotazioni', 'spunte', 'eventi'}
FATTI_CARRIERA = {'finali', 'partite', 'ore'}
VEICOLI = {412, 414, 415, 423}
IMPILABILI_MOTORE = {55, 56, 63, 65, 66, 67, 68, 69, 70, 71, 72, 77, 83, 88, 89, 90, 91, 92, 128, 129, 337}

errori = []


def errore(msg):
    errori.append(msg)


def intero(v, a=None, b=None):
    return isinstance(v, int) and not isinstance(v, bool) and (a is None or v >= a) and (b is None or v <= b)


def carica(percorso):
    with open(percorso, encoding='utf-8') as f:
        return json.load(f)


# --- condizioni --------------------------------------------------------------------------------------------------

# campi obbligatori e facoltativi di ogni tipo di condizione (i valori li guarda controlla_condizione())
FORME = {
    'flag': ({'npc', 'bit'}, set()),
    'oggetto': ({'obj'}, {'qual'}),
    'oggetti': ({'obj', 'min'}, set()),
    'luogo': ({'x', 'y', 'z', 'r'}, set()),
    'karma_min': ({'valore'}, set()),
    'karma_max': ({'valore'}, set()),
    'compagnia': ({'npc'}, set()),
    'livello': ({'z'}, set()),
    'veicolo': ({'obj'}, set()),
    'gargoyle': (set(), set()),
    'quest': (set(), {'valore'}),
    'livello_personaggio': ({'min'}, {'npc'}),
    'pietra_raccolta': ({'i'}, set()),
    'pietra_posata': ({'i'}, set()),
    'timer': ({'i', 'min'}, set()),
    'alcol': ({'min'}, set()),
    'stat': ({'nome', 'min'}, set()),
    'non': ({'di'}, set()),
    'tutte': ({'di'}, set()),
    'una': ({'di'}, set()),
    'profondita': ({'ingresso', 'min'}, set()),
    'traversata': ({'da', 'a', 'anche_inverso'}, set()),
    'punti': ({'chiave', 'punti', 'min'}, set()),
    'quantita': ({'obj', 'min'}, set()),
    'collezione': ({'obj', 'qual', 'min'}, set()),
    'posseduti': ({'min'}, {'obj', 'coppie'}),
    'traguardo': ({'id'}, set()),
    'traguardi': ({'min'}, set()),
    'sito': ({'tabella', 'min'}, set()),
    'carriera': ({'fatto', 'min'}, set()),
    'conteggio': ({'min'}, {'metrica', 'metriche', 'k1', 'k2', 'distinte'}),
    'cavalca': ({'min'}, set()),
    'chiesto': ({'npc', 'chiavi'}, set()),
    'detto': ({'npc', 'testo'}, set()),
}


def foglie(c):
    if isinstance(c, dict) and c.get('tipo') in ('tutte', 'una') and isinstance(c.get('di'), list):
        for d in c['di']:
            yield from foglie(d)
    elif isinstance(c, dict) and c.get('tipo') == 'non' and isinstance(c.get('di'), dict):
        yield from foglie(c['di'])
    else:
        yield c


def copioni():
    """{numero del PNG: (parole chiave italiane, battute italiane)} da traduzione/dialoghi.po, per 'chiesto' e 'detto'."""
    radice = os.path.join(QUI, '..', '..')
    sys.path.insert(0, os.path.join(radice, 'tools'))
    import u6po
    numero = {}
    for d in ('src', 'mod'):
        cartella = os.path.join(radice, d, 'converse')
        for f in os.listdir(cartella) if os.path.isdir(cartella) else ():
            if f.endswith('.u6s'):
                with open(os.path.join(cartella, f), encoding='latin-1') as fh:
                    m = re.search(r'SIDENT (\d+)', fh.read())
                numero[f[:-4]] = int(m.group(1))
    out = {}
    for (ctx, _), e in u6po.read(os.path.join(radice, 'traduzione', 'dialoghi.po')).items():
        sid, _, tipo = ctx.partition('|')
        if sid in numero and tipo in ('', 'parole'):
            parole, battute = out.setdefault(numero[sid], (set(), []))
            if tipo:
                parole.update((e.msgstr or e.msgid).lower().split(','))
            else:
                battute += (e.msgstr or e.msgid).replace('@', '').replace('*', '\n').lower().split('\n')
    return out


def controlla_conversazioni(traguardi):
    """Le condizioni 'chiesto' e 'detto' (onda 3): la parola chiave e la battuta sono davvero nel copione italiano di quel
    personaggio, la battuta tutta in una riga; se la traduzione cambia, il traguardo non scatterebbe piu'."""
    usate = [(t['id'], c) for t in traguardi for c in foglie(t['condizione']) if c.get('tipo') in ('chiesto', 'detto')]
    if not usate:
        return
    copione = copioni()
    if not copione:
        print('senza src/converse le parole di chiesto e detto non si controllano')
        return
    for i, c in usate:
        parole, battute = copione.get(c.get('npc'), (set(), []))
        if c['tipo'] == 'chiesto':
            for k in c['chiavi'] if isinstance(c['chiavi'], list) else [c['chiavi']]:
                if k.lower() not in parole:
                    errore('%s: «%s» non e\' una parola chiave del PNG %s' % (i, k, c.get('npc')))
        elif not any(c['testo'].lower() in b for b in battute):
            errore('%s: il PNG %s non dice «%s» in una riga sola' % (i, c.get('npc'), c['testo']))


def controlla_condizione(t, c, dove, ctx):
    """Controlla una condizione (e le sue parti) del traguardo t; dove dice dove sta, per i messaggi."""
    if not isinstance(c, dict) or c.get('tipo') not in FORME:
        errore('%s: condizione senza un tipo noto: %r' % (dove, c))
        return
    tipo = c['tipo']
    obbl, fac = FORME[tipo]
    chiavi = set(c) - {'tipo'}
    if obbl - chiavi or chiavi - obbl - fac:
        errore('%s: %s con i campi %s (servono %s%s)' % (dove, tipo, sorted(chiavi), sorted(obbl),
                                                      ', facoltativi %s' % sorted(fac) if fac else ''))
        return

    def male(msg):
        errore('%s: %s %s' % (dove, tipo, msg))

    if 'min' in c and not intero(c['min'], 1):
        male('con min non intero positivo: %r' % c['min'])
    if tipo == 'flag':
        if not intero(c['npc'], 0, 255) or not intero(c['bit'], 0, 7):
            male('fuori misura: %r' % c)
    elif tipo in ('oggetto', 'quantita', 'veicolo'):
        if not intero(c['obj'], 1, 1023):
            male('con obj non valido: %r' % c['obj'])
        if tipo == 'oggetto' and 'qual' in c and not intero(c['qual'], 0, 255):
            male('con qualita\' non valida: %r' % c['qual'])
        if tipo == 'veicolo' and c['obj'] not in VEICOLI:
            male('con un obj che non e\' un veicolo: %r' % c['obj'])
    elif tipo == 'oggetti':
        if not (isinstance(c['obj'], list) and c['obj'] and all(intero(o, 1, 1023) for o in c['obj'])
                and len(set(c['obj'])) == len(c['obj'])):
            male('con un elenco di obj non valido')
        elif intero(c['min']) and c['min'] > len(c['obj']):
            male('con min oltre gli oggetti dell\'elenco')
    elif tipo == 'luogo':
        z = c['z']
        lato = 1024 if z == 0 else 256
        if not (intero(z, 0, 5) and intero(c['x'], 0, lato - 1) and intero(c['y'], 0, lato - 1)
                and isinstance(c['r'], (int, float)) and not isinstance(c['r'], bool) and c['r'] > 0):
            male('fuori mappa: %r' % c)
    elif tipo in ('karma_min', 'karma_max'):
        if not intero(c['valore'], 0, 99):
            male('fuori misura: %r' % c['valore'])
    elif tipo == 'compagnia':
        if not intero(c['npc'], 1, 255):
            male('con npc non valido: %r' % c['npc'])
    elif tipo == 'livello':
        if not intero(c['z'], 0, 5):
            male('con z non valido: %r' % c['z'])
    elif tipo == 'livello_personaggio':
        if 'npc' in c and not intero(c['npc'], 1, 255) or not intero(c['min'], 1, 8):
            male('fuori misura: %r' % c)
    elif tipo == 'timer':
        if not intero(c['i'], 0, 15):
            male('con un timer che non c\'e\': %r' % c['i'])
    elif tipo == 'stat':
        if c['nome'] not in STAT_VECCHIE | STAT_NUOVE:
            male('di una statistica che il cronista non conta: %r' % c['nome'])
    elif tipo in ('non',):
        controlla_condizione(t, c['di'], dove + ' > non', ctx)
    elif tipo in ('tutte', 'una'):
        if not isinstance(c['di'], list) or len(c['di']) < 2:
            male('con meno di due parti')
        else:
            for k, d in enumerate(c['di']):
                controlla_condizione(t, d, '%s > %s[%d]' % (dove, tipo, k), ctx)
    elif tipo == 'profondita':
        ing = ctx['ingressi'].get(c['ingresso'])
        if ing is None:
            male('di un ingresso che non c\'e\': %r' % c['ingresso'])
        elif intero(c['min']) and not (c['min'] <= ing['fondo'] and (ing['z'] != 5 or c['min'] == 4)):
            male('oltre il fondo di %s (%d): %r' % (c['ingresso'], ing['fondo'], c['min']))
    elif tipo == 'traversata':
        da, a = ctx['ingressi'].get(c['da']), ctx['ingressi'].get(c['a'])
        if da is None or a is None:
            male('fra ingressi che non ci sono: %r' % c)
        elif c['da'] == c['a'] or da['z'] != 0 or a['z'] != 0:
            male('non fra due ingressi di superficie diversi: %r' % c)
        elif c['a'] not in da['rete']:
            male('fra reti diverse: %s non si raggiunge da %s' % (c['a'], c['da']))
        if not isinstance(c['anche_inverso'], bool):
            male('con anche_inverso non booleano')
    elif tipo == 'punti':
        if c['chiave'] != t['id']:
            male('con la chiave %r invece dell\'id del traguardo' % c['chiave'])
        p = c['punti']
        if not (isinstance(p, list) and p and all(isinstance(q, dict) and set(q) == {'x', 'y', 'z', 'r'} for q in p)):
            male('con punti malformati')
        else:
            for q in p:
                controlla_condizione(t, dict(q, tipo='luogo'), dove + ' > punto', ctx)
            if intero(c['min']) and c['min'] > len(p):
                male('con min oltre i punti')
    elif tipo == 'collezione':
        if not intero(c['obj'], 1, 1023) or not (isinstance(c['qual'], list) and c['qual']
                                                 and all(intero(q, 0, 255) for q in c['qual'])):
            male('malformata: %r' % c)
        elif intero(c['min']) and c['min'] > len(c['qual']):
            male('con min oltre le qualita\'')
    elif tipo == 'posseduti':
        if ('obj' in c) == ('coppie' in c):
            male('con obj e coppie insieme, o senza nessuno dei due')
        elif 'obj' in c:
            v = c['obj']
            if not (isinstance(v, list) and v and all(intero(o, 1, 1023) for o in v) and len(set(v)) == len(v)):
                male('con un elenco di obj non valido')
            elif intero(c['min']) and c['min'] > len(v):
                male('con min oltre l\'elenco')
        else:
            v = c['coppie']
            if not (isinstance(v, list) and v and all(isinstance(p, list) and len(p) == 2 and intero(p[0], 1, 1023)
                                                     and intero(p[1], 0, 255) for p in v)
                    and len({tuple(p) for p in v}) == len(v)):
                male('con coppie non valide')
            elif intero(c['min']) and c['min'] > len(v):
                male('con min oltre le coppie')
    elif tipo == 'traguardo':
        if c['id'] == t['id'] or c['id'] not in ctx['tutti_gli_id']:
            male('di un traguardo che non c\'e\' (o di se stesso): %r' % c['id'])
    elif tipo == 'traguardi':
        if intero(c['min']) and c['min'] > ctx['quanti']:
            male('oltre i traguardi esistenti: %r' % c['min'])
    elif tipo == 'sito':
        if c['tabella'] not in TABELLE_SITO:
            male('di una tabella sconosciuta: %r' % c['tabella'])
        if not t.get('carriera'):
            male('in un traguardo che non e\' di carriera (le tabelle del sito non hanno la partita)')
    elif tipo == 'carriera':
        if c['fatto'] not in FATTI_CARRIERA:
            male('di un fatto sconosciuto: %r' % c['fatto'])
        if not t.get('carriera'):
            male('in un traguardo che non e\' di carriera')
    elif tipo == 'conteggio':
        if ('metrica' in c) == ('metriche' in c):
            male('con metrica e metriche insieme, o senza nessuna delle due')
        elif 'metrica' in c and not (isinstance(c['metrica'], str) and re.fullmatch(r'[a-z_]+', c['metrica'])):
            male('con una metrica non valida: %r' % c['metrica'])
        elif 'metriche' in c and not (isinstance(c['metriche'], list) and len(c['metriche']) >= 2 and all(
                isinstance(m, str) and re.fullmatch(r'[a-z_]+', m) for m in c['metriche'])):
            male('con metriche non valide: %r' % c['metriche'])
        for campo in ('k1', 'k2'):
            if campo in c:
                k = c[campo] if isinstance(c[campo], list) else [c[campo]]
                if not k or not all(intero(x, 0) or (isinstance(x, str) and re.fullmatch(r'[a-z_]+', x)) for x in k):
                    male('con %s non valida: %r' % (campo, c[campo]))
        if 'distinte' in c and c['distinte'] is not True:
            male('con distinte diverso da true')
    elif tipo == 'cavalca':
        if intero(c['min']) and c['min'] > 8:
            male('oltre gli otto membri della compagnia')
    elif tipo in ('pietra_raccolta', 'pietra_posata'):
        if not intero(c['i'], 0, 7):
            male('con i non valido')


def cicli(nuovi):
    """I traguardi che dipendono da se stessi attraverso il tipo «traguardo»."""
    dip = {t['id']: {f['id'] for f in foglie(t['condizione']) if isinstance(f, dict) and f.get('tipo') == 'traguardo'}
           for t in nuovi if isinstance(t, dict) and 'id' in t and 'condizione' in t}
    cattivi = set()
    for i in dip:
        visti, coda = set(), list(dip[i])
        while coda:
            j = coda.pop()
            if j == i:
                cattivi.add(i)
                break
            if j not in visti:
                visti.add(j)
                coda.extend(dip.get(j, ()))
    return sorted(cattivi)


# --- il documento ------------------------------------------------------------------------------------------------

def leggi_doc():
    voci, sez, cols = [], None, None
    for r in open(DOC, encoding='utf-8').read().split('\n'):
        m = re.match(r'^###? (\d+(?:\.\d+)?)\.? ', r)
        if m:
            sez, cols = m.group(1), None
            continue
        if r.startswith('| id |'):
            cols = [c.strip() for c in r.strip().strip('|').split('|')]
            continue
        if cols and r.startswith('| ') and not r.startswith('|---'):
            celle = [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', r.strip()[1:-1])]
            v = dict(zip(cols, celle))
            v['sez'] = sez
            voci.append(v)
        elif cols and not r.startswith('|'):
            cols = None
    return voci


def riscontra_doc(nuovi):
    if not os.path.exists(DOC):
        print('documento assente (%s): riscontro dei testi saltato' % DOC)
        return
    doc = leggi_doc()
    per_id = {t.get('id'): t for t in nuovi if isinstance(t, dict)}
    if len(doc) != TOTALE:
        errore('il documento ha %d righe di traguardi del sito, non %d' % (len(doc), TOTALE))
    studio = collections.Counter()
    segreti = collections.Counter()
    for v in doc:
        i = v['id']
        t = per_id.get(i)
        if t is None:
            errore('%s: nel documento (§%s) ma non nel file' % (i, v['sez']))
            continue
        for campo in ('titolo', 'descrizione'):
            if t.get(campo) != v[campo]:
                errore('%s: %s diverso dal documento: %r / %r' % (i, campo, t.get(campo), v[campo]))
        if t.get('segreto') != {'sì': True, 'no': False}.get(v['segr.']):
            errore('%s: segreto diverso dal documento' % i)

        if t.get('sospeso') != ('sospeso' in v['esito']):
            errore('%s: sospeso diverso dal documento' % i)
        if t.get('carriera') != (v.get('ambito') == 'C'):
            errore('%s: carriera diverso dall\'ambito del documento' % i)
        if t.get('fonte') != 'traguardi_verificati.md §%s' % v['sez']:
            errore('%s: fonte %r, la voce sta al §%s' % (i, t.get('fonte'), v['sez']))
        cat = v.get('cat.') or SEZIONE_STUDIO[v['sez'].split('.')[0]]
        studio[cat] += 1
        segreti[cat] += t.get('segreto') is True
    for i in set(per_id) - {v['id'] for v in doc}:
        errore('%s: nel file ma non nel documento' % i)
    for cat, (n, s) in STUDIO.items():
        if (studio[cat], segreti[cat]) != (n, s):
            errore('categoria dello studio %s: %d traguardi e %d segreti, il 12.1 dice %d e %d'
                   % (cat, studio[cat], segreti[cat], n, s))
    return studio, segreti


# --- ingressi e impilabili ---------------------------------------------------------------------------------------

def arrivo_atteso(x, y, z):
    if z == 0:
        return (x & 7) | (x >> 2 & 0xF8), (y & 7) | (y >> 2 & 0xF8), 1
    return x, y, 4


def controlla_ingressi(dati):
    if not (isinstance(dati, dict) and isinstance(dati.get('_nota'), str) and isinstance(dati.get('ingressi'), list)):
        errore('ingressi.json: serve un oggetto con «_nota» (testo) e «ingressi» (lista)')
        return {}
    voci = {}
    for v in dati['ingressi']:
        if not (isinstance(v, dict) and set(v) == {'id', 'nome', 'x', 'y', 'z', 'sotterraneo', 'qualita', 'fondo',
                                                     'rete', 'passaggi'}):
            errore('ingressi.json: voce malformata: %r' % v)
            continue
        i = v['id']
        if i in voci:
            errore('ingressi.json: id doppio %s' % i)
        voci[i] = v
        if not (isinstance(i, str) and re.fullmatch(r'[a-z0-9_]+', i) and isinstance(v['nome'], str) and v['nome']
                and isinstance(v['sotterraneo'], bool) and intero(v['qualita'], 0, 255)
                and intero(v['fondo'], 1, 4) and v['z'] in (0, 5)):
            errore('ingressi.json: %s: campi non validi' % i)
        p = v['passaggi']
        if not (isinstance(p, list) and p and all(isinstance(q, dict) and set(q) == {'x', 'y', 'z', 'obj', 'ax', 'ay',
                                                                                      'az'} for q in p)):
            errore('ingressi.json: %s: passaggi malformati' % i)
            continue
        if (p[0]['x'], p[0]['y'], p[0]['z']) != (v['x'], v['y'], v['z']):
            errore('ingressi.json: %s: x, y, z non sono quelli della prima apertura' % i)
        for q in p:
            if q['obj'] not in (305, 308, 326) or q['z'] != v['z']:
                errore('ingressi.json: %s: apertura non valida %r' % (i, q))
            if (q['ax'], q['ay'], q['az']) != arrivo_atteso(q['x'], q['y'], q['z']):
                errore('ingressi.json: %s: l\'arrivo di %r non e\' la traduzione del motore' % (i, q))
    for i, v in voci.items():
        rete = v['rete']
        if not (isinstance(rete, list) and i in rete and all(r in voci for r in rete)):
            errore('ingressi.json: %s: rete non valida %r' % (i, rete))
            continue
        for r in rete:
            if i not in voci[r]['rete']:
                errore('ingressi.json: rete non simmetrica fra %s e %s' % (i, r))
    grandi = sorted(i for i, v in voci.items() if v['sotterraneo'] is True)
    if len(grandi) != 7:
        errore('ingressi.json: %d sotterranei grandi invece di sette: %s' % (len(grandi), grandi))
    # arrivi di ingressi diversi abbastanza lontani da non confondersi (riconoscimento entro 2 caselle)
    arrivi = [(i, q['ax'], q['ay'], q['az']) for i, v in voci.items() for q in v['passaggi'] if isinstance(q, dict)]
    for k, a in enumerate(arrivi):
        for b in arrivi[k + 1:]:
            if a[0] != b[0] and a[3] == b[3] and math.hypot(a[1] - b[1], a[2] - b[2]) <= 4:
                errore('ingressi.json: arrivi troppo vicini fra %s e %s' % (a[0], b[0]))
    aperture_vere(voci)
    return voci


def aperture_vere(voci):
    """Se ci sono i file del gioco, ogni apertura dev'essere un oggetto vero, in discesa, nella posizione scritta; e
    per quelle di superficie, sull'arrivo dev'esserci la scala in salita che riporta proprio sull'apertura (e' cosi'
    che il cronista riconosce la risalita di una traversata: use_ladder, u6_usecode.cpp:494-498)."""
    if not os.path.exists(os.path.join(GIOCO, 'LZOBJBLK')):
        print('file del gioco assenti (%s): aperture non riscontrate' % GIOCO)
        return
    sys.path.insert(0, os.path.join(QUI, '..', '..', 'tools'))
    sys.path.insert(0, QUI)
    import u6lzw
    import genera_dati
    trovati, salite = {}, {}
    for nome, blocchi in (('LZOBJBLK', 64), ('LZDNGBLK', 5)):
        buf, pos = u6lzw.decompress(open(os.path.join(GIOCO, nome), 'rb').read()), 0
        for _ in range(blocchi):
            objs, pos = genera_dati.leggi_oggetti(buf, pos)
            for o in objs:
                if o['st'] == 0 and o['obj'] in (305, 308, 326):
                    trovati[(o['x'], o['y'], o['z'])] = o
                    if o['obj'] == 305 and o['frame'] != 0 and o['z'] == 1:
                        x, y, q = o['x'], o['y'], o['qual']
                        salite[(x, y)] = (x // 8 * 32 + (q & 3) * 8 + x % 8, y // 8 * 32 + (q >> 2 & 3) * 8 + y % 8)
    for i, v in voci.items():
        for q in v['passaggi']:
            o = trovati.get((q['x'], q['y'], q['z']))
            if o is None or o['obj'] != q['obj'] or (o['obj'] == 305 and o['frame'] != 0):
                errore('ingressi.json: %s: a %d,%d,%d non c\'e\' un\'apertura in discesa di obj %d'
                       % (i, q['x'], q['y'], q['z'], q['obj']))
            elif q['obj'] != 305 and v['qualita'] and o['qual'] != v['qualita']:
                errore('ingressi.json: %s: qualita\' %d, nel gioco %d' % (i, v['qualita'], o['qual']))
            if q['z'] == 0 and salite.get((q['ax'], q['ay'])) != (q['x'], q['y']):
                errore('ingressi.json: %s: la scala in salita di %d,%d,1 non riporta a %d,%d'
                       % (i, q['ax'], q['ay'], q['x'], q['y']))


def controlla_impilabili(dati):
    if not (isinstance(dati, dict) and isinstance(dati.get('_nota'), str) and isinstance(dati.get('impilabili'), list)):
        errore('impilabili.json: serve un oggetto con «_nota» (testo) e «impilabili» (lista)')
        return set()
    lista = dati['impilabili']
    if not all(intero(o, 1, 1023) for o in lista) or lista != sorted(set(lista)):
        errore('impilabili.json: la lista dev\'essere di obj, in ordine e senza doppi')
    if set(lista) != IMPILABILI_MOTORE:
        errore('impilabili.json: diversa da ObjManager::is_stackable: %s' % sorted(set(lista) ^ IMPILABILI_MOTORE))
    try:
        sys.path.insert(0, QUI)
        import genera_dati
        di_genera = {o for o in range(1024) if genera_dati.stackable(o)}
        if di_genera - set(lista):
            errore('impilabili.json: mancano impilabili di genera_dati.stackable(): %s' % sorted(di_genera - set(lista)))
    except ImportError:
        pass
    return set(lista)


# --- tessere -----------------------------------------------------------------------------------------------------

def tessere_piene(web):
    foglio = Image.open(os.path.join(web, 'assets', 'u6', 'tessere.png')).convert('RGBA')
    alfa = foglio.getchannel('A')
    piene = set()
    for n in range(2048):
        x, y = (n % 64) * 16, (n // 64) * 16
        if alfa.crop((x, y, x + 16, y + 16)).getbbox():
            piene.add(n)
    return piene


# --- tutto ---------------------------------------------------------------------------------------------------------

def main():
    web = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else WEB)
    dati = os.path.join(web, 'dati')
    nuovi = carica(os.path.join(dati, 'traguardi_nuovi.json'))
    catalogo = carica(os.path.join(dati, 'catalogo.json'))
    generali = carica(os.path.join(dati, 'traguardi_generali.json'))
    ingressi = controlla_ingressi(carica(os.path.join(dati, 'ingressi.json')))
    controlla_impilabili(carica(os.path.join(dati, 'impilabili.json')))
    if not isinstance(nuovi, list):
        errore('traguardi_nuovi.json: dev\'essere una lista')
        nuovi = []
    # onda 3: anche le carte del catalogo e i generali dicono quanto anticipano (traguardi_verificati.md 12.3; senza il
    # campo la pagina le leggerebbe come 0 e con «Nessuno» mostrerebbe la Terra dei Gargoyle o la resa a Draxinusom)
    for nome, lista in (('catalogo.json', catalogo.get('traguardi', [])), ('traguardi_generali.json', generali)):
        for t in lista:
            if not intero(t.get('spoiler'), 0, 2):
                errore('%s %s: spoiler %r (serve 0, 1 o 2)' % (nome, t.get('id'), t.get('spoiler')))
    controlla_conversazioni(catalogo.get('traguardi', []) + generali + nuovi)
    # onda 3: ogni passo dice che cosa fare, e gli strati della sintesi nominano passi che esistono
    rif = {'%s/%s' % (q['id'], p['id']) for q in catalogo['quest'] for p in q['passi']}
    for q in catalogo['quest']:
        for p in q['passi']:
            if not isinstance(p.get('da_fare'), str) or not re.fullmatch(r'[A-Z].{8,110}\.', p['da_fare']):
                errore('catalogo.json %s/%s: da_fare %r (una frase breve, col punto)' % (q['id'], p['id'], p.get('da_fare')))
        for st in q.get('strati', []):
            if st.get('dopo') not in rif or not set(st) <= {'dopo', 'sintesi', 'luogo'} or len(st) < 2:
                errore('catalogo.json %s: strato non valido %r' % (q['id'], st))
    # onda 3: a chi gioca si da' del voi (voce.py); il tu resta solo nelle citazioni
    for nome, chiave, forme, testo in voce.controlla(web, stampa=False):
        errore('%s %s: tu rivolto al giocatore (%s): %s' % (nome, chiave, ', '.join(forme), testo))

    vecchi = catalogo['traguardi'] + generali
    id_vecchi = {t['id'] for t in vecchi} | {q['id'] for q in catalogo['quest']}
    titoli_vecchi = {t['titolo'].casefold() for t in vecchi} | {q['titolo'].casefold() for q in catalogo['quest']}
    ids = [t.get('id') for t in nuovi if isinstance(t, dict)]
    ctx = {'ingressi': ingressi, 'tutti_gli_id': set(ids) | {t['id'] for t in vecchi},
           'quanti': len(ids) + len(vecchi)}
    piene = tessere_piene(web)
    try:
        in_icone = set(carica(os.path.join(web, 'assets', 'u6', 'icone.json'))['tessere'])
    except (OSError, ValueError, KeyError):
        in_icone = set()
        errore('icone.json assente o malformato')

    visti_id, visti_titoli = set(), set()
    for k, t in enumerate(nuovi):
        if not isinstance(t, dict) or list(t) != CAMPI:
            errore('voce %d: servono i campi %s, nell\'ordine; ha %s' % (k, CAMPI, list(t) if isinstance(t, dict) else t))
            if not isinstance(t, dict) or set(CAMPI) - set(t):
                continue
        i = t['id']
        if not (isinstance(i, str) and re.fullmatch(r'[a-z][a-z0-9_]*', i)):
            errore('voce %d: id non valido %r' % (k, i))
        if i in visti_id:
            errore('%s: id doppio' % i)
        if i in id_vecchi:
            errore('%s: id gia\' usato dal catalogo o dai traguardi generali' % i)
        visti_id.add(i)
        for campo in ('titolo', 'descrizione'):
            if not (isinstance(t[campo], str) and t[campo].strip() == t[campo] and t[campo]):
                errore('%s: %s vuoto o con spazi ai lati' % (i, campo))
        tit = t['titolo'].casefold() if isinstance(t['titolo'], str) else ''
        if tit in visti_titoli:
            errore('%s: titolo doppio %r' % (i, t['titolo']))
        if tit in titoli_vecchi:
            errore('%s: titolo gia\' usato da un traguardo o da una missione: %r' % (i, t['titolo']))
        visti_titoli.add(tit)
        for campo in ('segreto', 'sospeso', 'carriera'):
            if not isinstance(t[campo], bool):
                errore('%s: %s non booleano' % (i, campo))
        if t['spoiler'] not in (0, 1, 2) or isinstance(t['spoiler'], bool):
            errore('%s: spoiler non valido %r' % (i, t['spoiler']))
        if t['categoria'] not in CATEGORIE:
            errore('%s: categoria non valida %r' % (i, t['categoria']))

        if t['gruppo'] not in GRUPPI or isinstance(t['gruppo'], bool):
            errore('%s: gruppo non valido %r' % (i, t['gruppo']))
        if not (isinstance(t['fonte'], str) and re.fullmatch(r'traguardi_verificati\.md §\d+(\.\d+)?', t['fonte'])):
            errore('%s: fonte non valida %r' % (i, t['fonte']))
        if not intero(t['tessera'], 0, 2047) or t['tessera'] not in piene:
            errore('%s: tessera %r vuota o fuori da tessere.png' % (i, t['tessera']))
        elif str(t['tessera']) not in in_icone:
            errore('%s: tessera %d assente da icone.png (rigenera con estrai_grafica.py)' % (i, t['tessera']))
        controlla_condizione(t, t['condizione'], i, ctx)
        # gruppi (12.4)
        f = [x for x in foglie(t['condizione']) if isinstance(x, dict)]
        tipi = {x.get('tipo') for x in f}
        stat = {x.get('nome') for x in f if x.get('tipo') == 'stat'}
        g = t['gruppo']
        if ('conteggio' in tipi) != (g == 5):
            errore('%s: gruppo %r, ma il tipo conteggio sta solo (e sempre) nel gruppo 5' % (i, g))
        if g != 5 and ('cavalca' in tipi) != (g == 4):
            errore('%s: gruppo %r, ma il tipo cavalca sta solo (e sempre) nel gruppo 4' % (i, g))
        nuovo = bool(tipi - TIPI_VECCHI or stat - STAT_VECCHIE)
        if g == 1 and nuovo:
            errore('%s: gruppo 1 con tipi o statistiche nuove: %s' % (i, sorted((tipi - TIPI_VECCHI) | (stat - STAT_VECCHIE))))
        if g in (2, 3) and not nuovo:
            errore('%s: gruppo %d senza nulla di nuovo: andrebbe nel gruppo 1' % (i, g))
    for i in cicli(nuovi):
        errore('%s: dipende da se stesso (tipo traguardo)' % i)

    # conteggi (12.1, 12.4)
    buoni = [t for t in nuovi if isinstance(t, dict) and set(CAMPI) <= set(t)]
    if len(buoni) != TOTALE:
        errore('%d traguardi invece di %d' % (len(buoni), TOTALE))
    per_gruppo = collections.Counter(t['gruppo'] for t in buoni)

    per_cat = collections.Counter(t['categoria'] for t in buoni)
    if dict(per_gruppo) != GRUPPI:
        errore('gruppi %s, il 12.4 dice %s' % (dict(sorted(per_gruppo.items())), GRUPPI))

    sospesi = {t['id'] for t in buoni if t['sospeso']}
    if sospesi != SOSPESI:
        errore('sospesi %s invece di %s' % (sorted(sospesi), sorted(SOSPESI)))
    carriera = [t['id'] for t in buoni if t['carriera']]
    if len(carriera) != 12:
        errore('%d traguardi di carriera invece di 12 (ambito C del §11)' % len(carriera))
    segreti = sum(t['segreto'] for t in buoni)
    if segreti != SEGRETI:
        errore('%d segreti invece di %d' % (segreti, SEGRETI))
    riscontra_doc(buoni)

    attivi = [t for t in buoni if t['gruppo'] <= 3 and not t['sospeso']]
    print('traguardi_nuovi.json: %d traguardi, %d segreti, %d di carriera, %d sospesi; %d attivi in F5.2 (gruppi 1-3 '
          'non sospesi)' % (len(buoni), segreti, len(carriera), len(sospesi), len(attivi)))
    print('  per gruppo:   ' + ', '.join('%d: %d' % kv for kv in sorted(per_gruppo.items())))

    print('  per categoria:' + ', '.join(' %s %d' % (c, per_cat[c]) for c in CATEGORIE if per_cat[c]))
    print('  spoiler 1:    ' + ', '.join(t['id'] for t in buoni if t['spoiler'] == 1))
    print('  tessere:      %d diverse' % len({t['tessera'] for t in buoni}))
    print('ingressi.json: %d ingressi, %d aperture' % (len(ingressi), sum(len(v['passaggi']) for v in ingressi.values())))
    if errori:
        print('\n%d ERRORI:' % len(errori))
        for e in errori:
            print('  ' + e)
        return 1
    print('tutto torna')
    return 0


if __name__ == '__main__':
    sys.exit(main())
