#!/usr/bin/env python3
"""Controlla il cammino delle virtu' e l'epilogo «Che ne e' stato di Britannia» (onda 2 dell'audit del 15/12/2026):
web/dati/virtu.json, web/dati/epiloghi.json e l'azione 'epilogo' di api.php (web/inc/api_epilogo.php).

I dati, senza server:
  - virtu.json: missioni, passi e traguardi che esistono nel catalogo e nei traguardi; principi di ogni virtu' fra quelli
    del suo cerchio, e ogni insieme di principi (le sette parti e l'anello) usato una volta sola; colori, rune (242-249,
    tessere 872-879), santuari 0-7 tutti diversi; le condizioni 'svela' coi tipi che assets/virtu.js conosce;
    il karma dei dialoghi: ogni PNG il cui listato lo cambia sta in una virtu' e una sola, e nessun altro;
  - epiloghi.json: id unici; condizioni coi tipi e i campi di api_epilogo.php (flag con npc 0-255 e bit 0-7, passi e
    traguardi e reazioni che esistono...); esiti noti; l'ultima variante senza condizione (cosi' una scheda mostrata ha
    sempre un testo) salvo le schede di una variante sola; segnaposto noti; ogni 'voce' citata davvero, parola per
    parola, in traduzione/dialoghi.po o narrazione.po (senza le @ delle parole chiave), alla riga della 'fonte'; i file
    citati nelle fonti che esistono; niente «tu» nei testi (il sito da' del voi).
  - reazioni.json: ogni 'battuta' e' quella di dialoghi.po, parola per parola;
  - catalogo.json e indizi.json: le citazioni di dialoghi.po e di u6_usecode.cpp (riallinea_citazioni.controlla).
L'API, con un server vero (mappa/servi.sh su una porta libera) su un sito usa e getta con una cronaca finta: la partita
senza finale non manda l'epilogo (nemmeno con anteprima=1 sotto «Tutto»); con «Tutto» e anteprima=1 lo manda, con le
strade non prese; a finale visto le varianti attese di ogni scheda (la bugia ad Ariana, la promessa di Homer tradita,
Quenton a meta', il karma letto alla riga del finale e non dopo, i caduti ancora a terra, i gargoyle col nome); una
cronaca senza la colonna passi.escluso. Con --senza-server salta questa parte.
Esce con 1 se qualcosa non torna. Uso: controlla_virtu.py [--senza-server]
"""
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import riallinea_citazioni  # noqa: E402  (le citazioni «file:riga», qui accanto)

QUI = os.path.dirname(os.path.abspath(__file__))
MAPPA = os.path.dirname(QUI)
WEB = os.path.join(MAPPA, 'web')
RADICE = os.path.dirname(MAPPA)
TIPI_EPI = {'flag': ('npc', 'bit'), 'passo': ('id',), 'escluso': ('id',), 'traguardo': ('id',), 'compagno': ('npc',),
            'compagnia': ('npc',), 'caduto': ('npc',), 'morto': ('npc',), 'conosciuto': ('npc',), 'posseduto': ('obj',),
            'reazione': ('id',), 'karma_min': ('valore',), 'karma_max': ('valore',), 'gargoyle_min': ('valore',),
            'caduti_min': ('valore',), 'morti_min': ('valore',), 'gargoyle_con_nome': (), 'ancora_morti': (),
            'tutte': ('di',), 'una': ('di',), 'non': ('di',)}
TIPI_SVELA = {'passo', 'una', 'tutte'}
ESITI = {'chiuso', 'lasciato', 'amaro'}
SEGNAPOSTO = {'avatar', 'karma', 'fascia', 'gargoyle', 'gargoyle_nomi', 'caduti', 'caduti_n', 'morti_ora', 'morti'}
IOLO = 4             # il suo karma e' quello del menu dei bari (mod/converse/A004_Iolo.u6s): in nessuna virtu'
ERRORI = []


def errore(msg):
    ERRORI.append(msg)
    print('ERRORE  ' + msg)


def carica(nome):
    with open(os.path.join(WEB, 'dati', nome), encoding='utf-8') as f:
        return json.load(f)


def lista(x):
    return x if isinstance(x, list) else (x or {}).get('traguardi', [])


catalogo = carica('catalogo.json')
MISSIONI = {q['id']: q for q in catalogo['quest']}
PASSI = {q['id'] + '/' + p['id'] for q in catalogo['quest'] for p in q['passi']}
TRAGUARDI = {t['id'] for t in catalogo['traguardi'] + lista(carica('traguardi_generali.json')) + lista(carica('traguardi_nuovi.json'))}
_r = carica('reazioni.json')
REAZIONI = {x['id'] for x in (_r.get('reazioni', _r) if isinstance(_r, dict) else _r)}


def controlla_virtu():
    v = carica('virtu.json')
    rune, santuari = set(), set()
    for ce in v['cerchi']:
        principi = {p['id'] for p in ce['principi']}
        if len(principi) != 3:
            errore('virtu.json %s: i principi devono essere tre' % ce['id'])
        insiemi = set()
        voci = ce['principi'] + ce['virtu'] + [dict(ce['centro'], id=ce['id'] + '/centro')]
        for x in voci:
            dove = 'virtu.json %s/%s' % (ce['id'], x.get('id'))
            for m in x.get('missioni', []):
                if m not in MISSIONI:
                    errore('%s: missione sconosciuta %s' % (dove, m))
            for p in x.get('passi', []):
                if p not in PASSI:
                    errore('%s: passo sconosciuto %s' % (dove, p))
            for t in x.get('traguardi', []) + x.get('ombre', []):
                if t not in TRAGUARDI:
                    errore('%s: traguardo sconosciuto %s' % (dove, t))
            if 'colore' in x and not re.fullmatch(r'#[0-9a-f]{6}', x['colore']):
                errore('%s: colore non valido %r' % (dove, x['colore']))
        for x in ce['virtu']:
            dove = 'virtu.json %s/%s' % (ce['id'], x['id'])
            if not set(x['principi']) <= principi:
                errore('%s: principi fuori dal cerchio %s' % (dove, x['principi']))
            k = frozenset(x['principi'])
            if k in insiemi:
                errore('%s: due virtu\' con gli stessi principi' % dove)
            insiemi.add(k)
            if 'runa' in x:
                rune.add(x['runa'])
                if x.get('tessera') != x['runa'] + 630:
                    errore('%s: la tessera della runa %s non e\' %s' % (dove, x['runa'], x['runa'] + 630))
            if 'santuario' in x:
                santuari.add(x['santuario'])
        if len(insiemi) != 8:
            errore('virtu.json %s: le virtu\' devono essere otto, una per parte' % ce['id'])

        def svela(c):
            if not isinstance(c, dict) or c.get('tipo') not in TIPI_SVELA:
                errore('virtu.json %s: condizione svela con un tipo che virtu.js non conosce: %r' % (ce['id'], c))
                return
            if c['tipo'] == 'passo' and c.get('id') not in PASSI:
                errore('virtu.json %s: svela, passo sconosciuto %s' % (ce['id'], c.get('id')))
            for d in c.get('di', []):
                svela(d)
        if 'svela' in ce:
            svela(ce['svela'])
    if rune != set(range(242, 250)) or santuari != set(range(8)):
        errore('virtu.json: le rune devono essere 242-249 e i santuari 0-7, ognuno una volta')


def controlla_karma():
    """Il karma dei dialoghi: ogni personaggio il cui listato (mod/ sopra src/) cambia il karma sta in una virtu' e una
    sola, e nessuno che non lo cambia: la sua voce varrebbe sempre 0."""
    listati = {}
    for d in ('src', 'mod'):
        cartella = os.path.join(RADICE, d, 'converse')
        for f in os.listdir(cartella) if os.path.isdir(cartella) else ():
            if f.endswith('.u6s'):
                listati[f] = os.path.join(cartella, f)
    if not os.path.isdir(os.path.join(RADICE, 'src', 'converse')):
        print('controlla_virtu.py: senza src/converse il karma dei dialoghi non si controlla')
        return
    cambiano = {}
    for f, p in listati.items():
        with open(p, encoding='latin-1') as fh:
            t = fh.read()
        if re.search(r'^\s*(?:ADD|SUB)KARMA\b', t, re.M):
            cambiano[int(re.search(r'SIDENT (\d+)', t).group(1))] = f
    cambiano.pop(IOLO, None)
    visti = {}
    for ce in carica('virtu.json')['cerchi']:
        for x in ce['virtu'] + ce['principi'] + [ce['centro']]:
            for n in (x.get('karma') or {}).get('png', []):
                dove = '%s/%s' % (ce['id'], x.get('id', 'centro'))
                if n in visti:
                    errore('virtu.json: il karma del PNG %d sta in due virtu\' (%s e %s)' % (n, visti[n], dove))
                visti[n] = dove
                if n not in cambiano:
                    errore('virtu.json %s: il PNG %d non cambia mai il karma nei dialoghi' % (dove, n))
    for n in sorted(set(cambiano) - set(visti)):
        errore('virtu.json: %s cambia il karma (PNG %d) e non sta in nessuna virtu\'' % (cambiano[n], n))


def controlla_battute():
    """Le 'battuta' di reazioni.json sono quelle di dialoghi.po, parola per parola: il testo senza @, *, a capo e
    vocativo ($G), con Avatar per $P. Sono composte da una o piu' voci dello script del personaggio, nell'ordine."""
    def nudo(t):
        t = t.replace('\\n', ' ').replace('\\"', '"').replace('@', '').replace('*', ' ').replace(', $G', '').replace('$P', 'Avatar')
        return re.sub(r'\s+', ' ', t).strip()
    per_script, ctx = {}, None
    with open(os.path.join(RADICE, 'traduzione', 'dialoghi.po'), encoding='utf-8') as f:
        for r in f:
            if r.startswith('msgctxt "'):
                ctx = r[9:].rstrip('\n')[:-1]
            elif r.startswith('msgstr "') and ctx and '|' not in ctx:
                per_script.setdefault(ctx, []).append(nudo(r[8:].rstrip('\n')[:-1]))
    for x in (_r['reazioni'] if isinstance(_r, dict) else _r):
        sid = re.search(r'converse/(\w+)\.u6s', x['fonte']).group(1)
        resta = nudo(x['battuta'])
        voci = sorted((v for v in per_script.get(sid, []) if len(v) > 3), key=len, reverse=True)
        while resta:
            v = next((v for v in voci if resta.startswith(v)), None)
            if v is None:
                errore('reazioni.json %s: battuta diversa da dialoghi.po (%s): %r' % (x['id'], sid, resta[:90]))
                break
            resta = resta[len(v):].strip()


def testo_po():
    righe = []
    for nome in ('dialoghi.po', 'narrazione.po'):
        with open(os.path.join(RADICE, 'traduzione', nome), encoding='utf-8') as f:
            for i, r in enumerate(f, 1):
                righe.append((nome, i, r.replace('@', '').replace('\\"', '"').replace('\\n', ' ')))
    return righe


def controlla_condizione(c, dove):
    if not isinstance(c, dict) or c.get('tipo') not in TIPI_EPI:
        errore('%s: condizione sconosciuta %r' % (dove, c))
        return
    campi = TIPI_EPI[c['tipo']]
    if set(c) != {'tipo', *campi}:
        errore('%s: campi di %s: %s invece di %s' % (dove, c['tipo'], sorted(set(c) - {'tipo'}), list(campi)))
    t = c['tipo']
    if t == 'flag' and not (isinstance(c.get('npc'), int) and 0 <= c['npc'] <= 255 and isinstance(c.get('bit'), int) and 0 <= c['bit'] <= 7):
        errore('%s: flag fuori misura %r' % (dove, c))
    if t in ('passo', 'escluso') and c.get('id') not in PASSI:
        errore('%s: passo sconosciuto %s' % (dove, c.get('id')))
    if t == 'escluso' and c.get('id') in PASSI:
        q, p = c['id'].split('/')
        if not any(x['id'] == p and 'escluso_se' in x for x in MISSIONI[q]['passi']):
            errore('%s: il passo %s non ha escluso_se nel catalogo: non sara\' mai escluso' % (dove, c['id']))
    if t == 'traguardo' and c.get('id') not in TRAGUARDI:
        errore('%s: traguardo sconosciuto %s' % (dove, c.get('id')))
    if t == 'reazione' and c.get('id') not in REAZIONI:
        errore('%s: reazione sconosciuta %s' % (dove, c.get('id')))
    if t in ('tutte', 'una'):
        if not isinstance(c.get('di'), list) or not c['di']:
            errore('%s: %s senza elenco' % (dove, t))
        for d in c.get('di') or []:
            controlla_condizione(d, dove)
    if t == 'non':
        controlla_condizione(c.get('di'), dove)


def controlla_epiloghi():
    e = carica('epiloghi.json')
    po = testo_po()
    visti = set()
    for nome in ('apertura', 'chiusura'):
        controlla_testo(e.get(nome, ''), 'epiloghi.json ' + nome)
    for s in e['schede']:
        dove = 'epiloghi.json %s' % s.get('id')
        if s['id'] in visti:
            errore('%s: id doppio' % dove)
        visti.add(s['id'])
        for k in ('titolo', 'luogo', 'fonte'):
            if not isinstance(s.get(k), str) or not s[k]:
                errore('%s: manca %s' % (dove, k))
        if 'mostra' in s:
            controlla_condizione(s['mostra'], dove + ' mostra')
        if 'mai' in s:
            controlla_testo(s['mai'], dove + ' mai')
        # i numeri di riga interi (non come sottostringhe: 366 non e' 3662), e solo quelli di dialoghi.po
        citate = set()
        for m in re.finditer(r'dialoghi\.po:(' + riallinea_citazioni.RIGHE + ')', s.get('fonte', '')):
            citate |= riallinea_citazioni.numeri(m.group(1))
        var = s.get('varianti') or []
        dette = {r for v in var if v.get('voce') for n, r, t in po if n == 'dialoghi.po' and v['voce'] in t}
        for r in sorted(citate - dette):
            errore('%s: la fonte cita dialoghi.po:%d, che non e\' la riga di nessuna voce della scheda' % (dove, r))
        if not var:
            errore('%s: nessuna variante' % dove)
        for i, v in enumerate(var):
            d = '%s variante %d' % (dove, i + 1)
            if v.get('esito') not in ESITI:
                errore('%s: esito %r' % (d, v.get('esito')))
            if 'se' in v:
                controlla_condizione(v['se'], d)
            elif i != len(var) - 1:
                errore('%s: senza condizione ma non e\' l\'ultima: quelle dopo non valgono mai' % d)
            controlla_testo(v.get('testo', ''), d)
            if v.get('voce'):
                if not v.get('chi'):
                    errore('%s: voce senza chi la dice' % d)
                righe = [(n, r) for n, r, t in po if v['voce'] in t]
                if not righe:
                    errore('%s: la voce non e\' nei cataloghi: %r' % (d, v['voce']))
                elif not any(n == 'narrazione.po' or r in citate for n, r in righe):
                    errore('%s: la riga della voce (dialoghi.po:%s) non e\' nella fonte' % (d, righe[0][1]))
        if var and 'se' in var[-1] and len(var) > 1:
            errore('%s: l\'ultima variante ha una condizione: la scheda puo\' restare senza testo' % dove)
        for pezzo in re.findall(r'(?:src|mod)/converse/[A-Za-z0-9_]+\.u6s', s.get('fonte', '')):
            if not os.path.exists(os.path.join(RADICE, pezzo)):
                errore('%s: la fonte %s non c\'e\'' % (dove, pezzo))


def controlla_testo(t, dove):
    for nome in re.findall(r'\{([a-z_]+)\}', t):
        if nome not in SEGNAPOSTO:
            errore('%s: segnaposto sconosciuto {%s}' % (dove, nome))
    if re.search(r"\b(tu|tuo|tua|tuoi|tue|hai|sei)\b", t, re.I):
        errore('%s: il sito da\' del voi, non del tu: %r' % (dove, t[:80]))


# --- l'API, con un server vero ---------------------------------------------------------------------------------------
SCHEMA = """
CREATE TABLE partite (id INTEGER PRIMARY KEY, avatar TEXT, inizio TEXT, ultimo TEXT, impronta TEXT, unita_in INTEGER);
CREATE TABLE eventi (id INTEGER PRIMARY KEY, partita INTEGER, reale TEXT, gioco TEXT, tipo TEXT, testo TEXT, x INTEGER, y INTEGER,
    z INTEGER, rif TEXT);
CREATE TABLE passi (partita INTEGER NOT NULL, quest TEXT NOT NULL, passo TEXT NOT NULL, reale TEXT NOT NULL, gioco TEXT%s,
    PRIMARY KEY (partita, quest, passo));
CREATE TABLE traguardi (partita INTEGER NOT NULL, traguardo TEXT NOT NULL, reale TEXT NOT NULL, gioco TEXT, aiuti INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (partita, traguardo));
CREATE TABLE memoria (partita INTEGER NOT NULL, chiave TEXT NOT NULL, valore TEXT NOT NULL, PRIMARY KEY (partita, chiave));
CREATE TABLE serie (partita INTEGER NOT NULL, sessione INTEGER, reale TEXT NOT NULL, gioco TEXT, metrica TEXT NOT NULL,
    chiave TEXT NOT NULL DEFAULT '', valore INTEGER NOT NULL);
CREATE TABLE conteggi (partita INTEGER NOT NULL, ambito TEXT NOT NULL, sessione INTEGER NOT NULL DEFAULT 0, lettura TEXT NOT NULL,
    metrica TEXT NOT NULL, k1 TEXT NOT NULL DEFAULT '', k2 TEXT NOT NULL DEFAULT '', n INTEGER NOT NULL, somma REAL NOT NULL DEFAULT 0,
    massimo REAL, stima INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (partita, ambito, sessione, lettura, metrica, k1, k2));
"""


def cronaca_finta(percorso, finale, escluso=True):
    if os.path.exists(percorso):
        os.remove(percorso)
    db = sqlite3.connect(percorso)
    db.executescript(SCHEMA % (', escluso INTEGER NOT NULL DEFAULT 0' if escluso else ''))
    db.execute("INSERT INTO partite VALUES (1, 'Prova', '2026-12-15T10:00:00Z', '2026-12-15T12:00:00Z', '{}', NULL)")
    flag = [0] * 256
    for npc, b in [(15, 1), (13, 7), (13, 6), (116, 6), (116, 5), (112, 7), (112, 6), (91, 0), (91, 7), (91, 6), (172, 0)]:
        flag[npc] |= 1 << b
    mem = {'prec': {'karma': 30, 'flag': None, '_flag': flag, '_membri': [1, 2]},
           'oggetti': [242, 243, 389], 'compagni': [2, 4, 164], 'conosciuti': [13, 15, 116, 112, 91, 164, 172],
           'caduti': [4], 'meditati': [192], 'stat': {'morti': 2}, 'reazioni': ['R10']}
    for k, v in mem.items():
        db.execute('INSERT INTO memoria VALUES (1, ?, ?)', (k, json.dumps(v)))
    for k in ['runa_compassione/chiede_runa', 'runa_compassione/runa', 'mappa_strappata/homer', 'mappa_strappata/promessa',
              'mappa_strappata/tesoro', 'mantra_elad/risposta', 'mantra_elad/mantra_vero', 'fantasma_quenton/fantasma',
              'fantasma_quenton/verita', 'silenzio_matt/promessa', 'troppo_tardi/artigiano']:
        q, p = k.split('/')
        db.execute('INSERT INTO passi (partita, quest, passo, reale) VALUES (1, ?, ?, ?)', (q, p, '2026-12-15T11:00:00Z'))
    if escluso:
        db.execute("INSERT INTO passi VALUES (1, 'runa_compassione', 'permesso', '2026-12-15T11:00:00Z', NULL, 1)")
    db.execute("INSERT INTO traguardi VALUES (1, 'bugia_ariana', '2026-12-15T11:00:00Z', NULL, 0)")
    # il mantello rifiutato una volta e poi promesso: Homer rifa' la domanda (mod/converse/B017_Homer.u6s, L006)
    db.execute("INSERT INTO traguardi VALUES (1, 'parola_non_data', '2026-12-15T11:00:00Z', NULL, 0)")
    ev = 'INSERT INTO eventi (partita, reale, gioco, tipo, testo, rif) VALUES (1, ?, ?, ?, ?, ?)'
    db.execute(ev, ('2026-12-15T11:10:00Z', None, 'morte', 'Iolo cade in battaglia.', '4'))
    db.execute(ev, ('2026-12-15T11:20:00Z', None, 'morte', 'Beh Lem cade in battaglia.', '164'))
    db.execute(ev, ('2026-12-15T11:25:00Z', None, 'morte', 'Cade l\'Avatar.', None))
    # il karma: 70 fino al finale, poi un caricamento lo porta a 30 (l'epilogo vuole quello del finale)
    db.execute("INSERT INTO serie VALUES (1, NULL, '2026-12-15T11:30:00Z', NULL, 'karma', '', 70)")
    if finale:
        db.execute(ev, ('2026-12-15T11:40:00Z', '7-04-0161 13:00', 'finale', 'Il Codex torna nel Vortice.', None))
        db.execute(ev, ('2026-12-15T11:50:00Z', None, 'morte', 'Shamino cade in battaglia.', '3'))
    db.execute("INSERT INTO serie VALUES (1, NULL, '2026-12-15T11:55:00Z', NULL, 'karma', '', 30)")
    cu = "INSERT INTO conteggi VALUES (1, 'partita', 0, 'storia', ?, ?, ?, ?, ?, NULL, 0)"
    for r in [('uccisioni', '362', '1', 15, 0), ('uccisioni', '363', '2', 6, 0), ('uccisioni', '362', 'x', 50, 0),
              ('png_uccisi', '174', '1', 1, 0), ('karma', 'furto', '', 2, -2)]:
        db.execute(cu, r)
    db.commit()
    db.close()


def porta_libera():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def controlla_api():
    tmp = tempfile.mkdtemp(prefix='controlla_virtu-')
    server = None
    try:
        sito = os.path.join(tmp, 'sito')
        os.makedirs(os.path.join(sito, 'dati'))
        os.makedirs(os.path.join(sito, 'privato', 'appunti'))
        shutil.copy(os.path.join(WEB, 'api.php'), sito)
        shutil.copytree(os.path.join(WEB, 'inc'), os.path.join(sito, 'inc'))
        for n in ('epiloghi.json', 'personaggi.json', 'luoghi.json'):
            shutil.copy(os.path.join(WEB, 'dati', n), os.path.join(sito, 'dati'))
        cronaca = os.path.join(sito, 'privato', 'cronaca.sqlite')
        porta = porta_libera()
        server = subprocess.Popen([os.path.join(MAPPA, 'servi.sh'), str(porta)], env=dict(os.environ, U6_SITO=sito),
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        base = 'http://127.0.0.1:%d/api.php?azione=' % porta

        def chiedi(q, corpo=None):
            req = urllib.request.Request(base + q, data=json.dumps(corpo).encode() if corpo is not None else None,
                                         headers={'X-Richiesta': 'u6mappa', 'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=10) as r:
                return json.load(r)
        for _ in range(100):
            try:
                chiedi('epilogo')
                break
            except OSError:
                time.sleep(.1)
        else:
            errore('API: il server di prova non risponde (mappa/servi.sh)')
            return

        def verifica(cosa, vero):
            if not vero:
                errore('API: ' + cosa)

        # 1. senza finale: niente epilogo, anche con l'anteprima chiesta sotto «Tutto»
        cronaca_finta(cronaca, finale=False)
        r = chiedi('epilogo&anteprima=1')
        verifica('senza finale e con «Prudente» l\'epilogo non deve partire', not r['aperto'] and r['epilogo'] is None)
        verifica('il cammino ha i passi esclusi', r['cammino']['passi'].get('runa_compassione/permesso') == 1)
        verifica('il karma del cammino e\' l\'ultimo (30)', r['cammino']['karma'] == 30)
        chiedi('impostazioni', {'spoiler': 2})
        r = chiedi('epilogo')
        verifica('con «Tutto» senza anteprima l\'epilogo non deve partire', not r['aperto'])
        r = chiedi('epilogo&anteprima=1')
        verifica('con «Tutto» e anteprima=1 l\'epilogo deve partire', r['aperto'] and r['anteprima'] and r['epilogo'])
        mai = {s['id'] for s in (r['epilogo'] or {}).get('schede', []) if s['esito'] == 'mai'}
        verifica('con «Tutto» le strade non prese (Lazeena) ci sono', 'lazeena' in mai and 'matt' not in mai)
        # 2. a finale visto, con «Prudente»: niente strade non prese, le varianti attese
        chiedi('impostazioni', {'spoiler': 1})
        cronaca_finta(cronaca, finale=True)
        r = chiedi('epilogo')
        verifica('a finale visto l\'epilogo parte', r['aperto'] and not r['anteprima'] and r['finale']['visto'])
        schede = {s['id']: s for s in (r['epilogo'] or {}).get('schede', [])}
        attese = {'codex': 'chiuso', 'matt': 'lasciato', 'runa_ariana': 'amaro', 'homer': 'amaro', 'elad': 'chiuso',
                  'quenton': 'lasciato', 'artigiano': 'lasciato', 'beh_lem': 'chiuso', 'gargoyle': 'amaro',
                  'gargoyle_con_nome': 'amaro', 'karma': 'chiuso', 'caduti': 'amaro'}
        for k, esito in attese.items():
            verifica('la scheda %s doveva essere %s, e\' %s' % (k, esito, schede.get(k, {}).get('esito')), schede.get(k, {}).get('esito') == esito)
        verifica('chi rifiuta il mantello e poi lo promette non e\' «chi non ha voluto promettere»',
                 'Avevate promesso a Homer' in schede['homer']['testo'])
        verifica('Anya sa della bugia (R10 sentita)', 'Anya l\'ha saputo' in schede['runa_ariana']['testo'])
        verifica('con «Prudente» niente strade non prese', not any(s['esito'] == 'mai' for s in schede.values()))
        verifica('i fili mai presi (Lazeena) non ci sono', 'lazeena' not in schede)
        verifica('il karma dell\'epilogo e\' quello del finale (70)', r['epilogo']['numeri']['karma'] == 70 and '70' in schede['karma']['testo'])
        verifica('i gargoyle sono quelli della compagnia (21)', r['epilogo']['numeri']['gargoyle'] == 21)
        verifica('i caduti dopo il finale non contano', [c['n'] for c in r['epilogo']['numeri']['caduti']] == [4, 164])
        verifica('Iolo e\' ancora a terra', 'Iolo' in schede['caduti']['testo'])
        verifica('il gargoyle col nome (Armaiolo)', 'Armaiolo' in schede['gargoyle_con_nome']['testo'])
        verifica('nessun segnaposto rimasto', not any('{' in s['testo'] for s in schede.values()))
        # 3. una cronaca senza passi.escluso: la bugia la dicono il traguardo e la reazione
        cronaca_finta(cronaca, finale=True, escluso=False)
        r = chiedi('epilogo')
        schede = {s['id']: s for s in (r['epilogo'] or {}).get('schede', [])}
        verifica('senza passi.escluso la bugia ad Ariana resta amara', schede.get('runa_ariana', {}).get('esito') == 'amaro')
        verifica('senza passi.escluso Elad resta chiuso', schede.get('elad', {}).get('esito') == 'chiuso')
    finally:
        if server:
            try:
                os.killpg(server.pid, 15)
            except ProcessLookupError:
                pass
            server.wait(timeout=10)
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    controlla_virtu()
    controlla_karma()
    controlla_epiloghi()
    controlla_battute()
    riallinea_citazioni.controlla(errore)
    if '--senza-server' not in sys.argv[1:]:
        controlla_api()
    if ERRORI:
        print('controlla_virtu.py: %d errori' % len(ERRORI))
        sys.exit(1)
    print('controlla_virtu.py: virtu.json, epiloghi.json e l\'azione epilogo: tutto torna')


if __name__ == '__main__':
    main()
