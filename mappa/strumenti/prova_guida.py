#!/usr/bin/env python3
"""Le prove della guida del pellegrino e delle tre API della Mappa (onda 4): guida.php, index.php?guida=, e in
inc/api_mappa.php le azioni oggetti_presi, strada_stato e smarriti.

    python3 mappa/strumenti/prova_guida.py [--racconta]     esce con 0 solo se passano tutte; una decina di secondi

Il sito e' una copia temporanea con una partita finta, servita da servi.sh sul loopback (porta fra 8440 e 8449). Gli
eventi del registro sono scritti come li scrive il motore: quelli del castello (porta, leva, argano, libro raccolto)
vengono da una partita vera del 23 dicembre 2026. Senza PHP le prove non si possono fare, ed e' un errore.
"""
import json
import os
import re
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

MAPPA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(MAPPA, 'web')
sys.path.insert(0, MAPPA)
import cronista   # noqa: E402
import registro   # noqa: E402

RACCONTA = '--racconta' in sys.argv
fatte, fallite = 0, []


def prova(vero, che, altro=''):
    global fatte
    fatte += 1
    if not vero:
        fallite.append(che)
    if RACCONTA or not vero:
        print('  %s %s%s' % ('ok ' if vero else 'NO ', che, '' if vero else ': %s' % (altro,)))


# (tipo, dati, x, y, z, annullato)
CASTELLO = [
    ('raccolta', dict(a=1, obj=57, q=0, fr=0, qta=1, px=300, py=367, pz=0), 299, 366, 0, 0),
    ('porta', dict(obj=300, a=1, azione='sbloccata', q=1), 304, 381, 0, 0),
    ('leva', dict(obj=268, a=1, azione='leva', q=1, esito=1), 304, 383, 0, 0),
    ('leva', dict(obj=288, a=1, azione='argano', aperto=1), 304, 383, 0, 0),
]
FORZIERE = dict(px=298, py=367, pz=0)
FINTI = [
    ('raccolta', dict(a=4, obj=90, q=0, fr=0, qta=4, dentro=98, **FORZIERE), 299, 366, 0, 0),
    ('posa', dict(a=4, obj=90, q=0, fr=0, qta=1, dentro=98, **FORZIERE), 299, 366, 0, 0),
    ('raccolta', dict(a=1, obj=122, q=0, fr=0, qta=1, px=301, py=367, pz=0), 300, 366, 0, 0),
    ('posa', dict(a=1, obj=122, q=0, fr=0, qta=1, px=301, py=367, pz=0), 300, 366, 0, 0),
    ('raccolta', dict(a=1, obj=123, q=0, fr=0, qta=1, px=301, py=363, pz=0, temp=1), 300, 364, 0, 0),
    ('raccolta', dict(a=1, obj=88, q=0, fr=0, qta=9, px=297, py=363, pz=0, dentro=339), 298, 364, 0, 0),
    ('raccolta', dict(a=1, obj=188, q=0, fr=0, qta=1, px=297, py=367, pz=0), 298, 366, 0, 1),     # in un ramo annullato
    # l'armadietto di 122,188 (revisione, 17): una pozione nera (fotogramma 6); una torcia presa spenta e rimessa accesa
    ('raccolta', dict(a=1, obj=275, q=0, fr=6, qta=1, px=122, py=188, pz=0, dentro=192), 122, 189, 0, 0),
    ('raccolta', dict(a=1, obj=275, q=0, fr=3, qta=1, px=122, py=188, pz=0, dentro=192), 122, 189, 0, 0),
    ('posa', dict(a=1, obj=275, q=0, fr=3, qta=1, px=122, py=188, pz=0, dentro=192), 122, 189, 0, 0),
    ('raccolta', dict(a=1, obj=90, q=0, fr=0, qta=1, px=310, py=350, pz=0), 309, 350, 0, 0),
    ('posa', dict(a=1, obj=90, q=0, fr=1, qta=1, px=310, py=350, pz=0), 309, 350, 0, 0),
    ('porta', dict(obj=300, a=1, azione='chiusa_a_chiave', q=9), 231, 181, 0, 0),                 # provata, non aperta
    ('porta', dict(obj=334, a=1, azione='scoperta', segreta=1), 218, 163, 0, 0),
    ('chiave', dict(a=1, azione='sbloccata', q=5, su=98), 330, 330, 0, 0),                        # un forziere, non una porta
    ('leva', dict(obj=268, a=1, azione='leva', q=7, esito=0), 200, 100, 1, 0),                    # non ha mosso niente
]


# le conversazioni: (npc, evidenziate, chieste, liste di parole chiave che hanno risposto, abbandonata)
PARLATO = [
    (7, ['nome'], [], [], 0),
    (195, ['mantra'], [], [], 0),                                                  # un santuario: non e' una persona
    (5, ['Mariah', 'pietra', '«Moonglow»', 'nome', 'virtù', 'tombe'], ['nome', 'virt'], ['nome,name', 'tomb,pare,mura'], 0),
    (4, ['storia'], [], [], 0),
    (163, ['travestito', 'popolino'], ['nome', 'voro'], ['nome,chi,sosp'], 0),     # un tipo che non ha detto chi e'
    (22, ['olio', 'gemme'], [], [], 1),                                            # Efram, solo nel tratto abbandonato
    (5, [], ['pietra'], ['piet'], 1),                                              # chiesta solo li': torna in sospeso
]


def sito(radice, eventi=True):
    os.makedirs(os.path.join(radice, 'privato', 'appunti'))
    for nome in os.listdir(WEB):
        if nome == 'privato':
            continue
        da, a = os.path.join(WEB, nome), os.path.join(radice, nome)
        if nome in ('tessere', 'manuale'):
            os.symlink(da, a)
        elif os.path.isdir(da):
            shutil.copytree(da, a)
        else:
            shutil.copy2(da, a)
    if not eventi:
        return
    ora = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    db = sqlite3.connect(os.path.join(radice, 'privato', 'cronaca.sqlite'))
    for schema in (cronista.SCHEMA, registro.SCHEMA, registro.SCHEMA_CONV):
        db.executescript(schema)
    db.execute("INSERT INTO partite (avatar, motore, inizio, ultimo) VALUES ('Prova', 'ScummVM', ?, ?)", (ora, ora))
    for n, (tipo, dati, x, y, z, annullato) in enumerate(CASTELLO + FINTI):
        db.execute('INSERT INTO telemetria (partita, sessione, s, n, ms, gm, x, y, z, ramo, tipo, dati, reale, abbandonato) VALUES (1, 1, ?, ?, ?, 78145000, ?, ?, ?, 1, ?, ?, ?, ?)',
                   ('S-PROVA', n + 1, n * 100, x, y, z, tipo, json.dumps(dati), ora, annullato))
    db.execute("INSERT INTO passi (partita, quest, passo, reale) VALUES (1, 'prime_piste', 'lord_british', ?)", (ora,))
    for n, (npc, evidenziate, chieste, chiavi, abbandonata) in enumerate(PARLATO):
        db.execute("INSERT INTO conversazioni (partita, s, n, npc, reale_inizio, abbandonata, righe, evidenziate, chieste, chiavi) VALUES (1, 'S-PROVA', ?, ?, ?, ?, '[]', ?, ?, ?)",
                   (1000 + n, npc, ora, abbandonata, *map(json.dumps, (evidenziate, chieste, chiavi))))
    registro.ricostruisci_parole(db, 1)
    db.execute("INSERT INTO memoria (partita, chiave, valore) VALUES (1, 'conosciuti', '[5, 22]')")
    db.commit()
    db.close()
    with open(os.path.join(radice, 'privato', 'vivo.json'), 'w', encoding='utf-8') as f:
        json.dump({'motore': 'ScummVM', 'nome': 'Prova', 'x': 299, 'y': 366, 'z': 0, 'ora': '09:00', 'data': '7-04-0161',
                   'compagnia': [{'n': 1, 'nome': 'Prova'}, {'n': 4, 'nome': 'Iolo'}],
                   'inventario': [[64, 1, 1], [64, 0, 1], [90, 0, 6]]}, f)


def porta_libera():
    for p in range(8440, 8450):
        with socket.socket() as s:
            if s.connect_ex(('127.0.0.1', p)):
                return p
    sys.exit('prova_guida: le porte 8440-8449 sono tutte occupate')


class Sito:
    """Il sito di prova acceso con servi.sh, in un gruppo di processi suo: spegnerlo non tocca nessun altro."""

    def __init__(self, radice):
        self.porta = porta_libera()
        self.p = subprocess.Popen([os.path.join(MAPPA, 'servi.sh'), str(self.porta)], env=dict(os.environ, U6_SITO=radice),
                                  stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

    def __enter__(self):
        for _ in range(150):
            if self.p.poll() is not None:
                break
            with socket.socket() as s:
                if not s.connect_ex(('127.0.0.1', self.porta)):
                    return self
            time.sleep(0.1)
        self.__exit__()
        sys.exit('prova_guida: il sito di prova non si accende (mappa/servi.sh %d)' % self.porta)

    def __exit__(self, *_):
        try:
            os.killpg(self.p.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        self.p.wait(timeout=10)

    def chiedi(self, dove, corpo=None):
        o = 'http://127.0.0.1:%d' % self.porta
        r = urllib.request.Request(o + '/' + dove, None if corpo is None else json.dumps(corpo).encode(),
                                   {'Content-Type': 'application/json', 'X-Richiesta': 'u6mappa', 'Origin': o} if corpo is not None else {})
        try:
            with urllib.request.urlopen(r, timeout=20) as x:
                return x.status, x.read().decode('utf-8')
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode('utf-8', 'replace')

    def api(self, azione):
        s, t = self.chiedi('api.php?azione=' + azione)
        return s, json.loads(t)

    def spoiler(self, livello):
        prova(self.chiedi('api.php?azione=impostazioni', {'spoiler': livello})[0] == 200, 'lo spoiler si salva (%d)' % livello)


def con_la_partita(s):
    st, r = s.api('oggetti_presi')
    presi = {tuple(p) for p in r.get('presi', [])}
    prova(st == 200 and r['tabella'] and r['partita'] == 1, 'oggetti_presi risponde', r)
    prova((57, 300, 367, 0, 1, 0, 0) in presi, 'il libro raccolto nella partita vera', presi)
    prova((90, 298, 367, 0, 3, 98, 0) in presi, 'quattro torce prese dal forziere e una rimessa: ne mancano tre', presi)
    prova((275, 122, 188, 0, 1, 192, 6) in presi, 'la pozione nera, col suo fotogramma; la verde e\' stata rimessa', presi)
    prova(len(presi) == 3, 'niente altro: rimessi (anche accesi), temporanei, dai cadaveri e annullati non contano', presi)
    st, r = s.api('strada_stato')
    prova(r['chiavi'] == [1], 'strada_stato: la chiave del re e\' nello zaino', r['chiavi'])
    prova(sorted(map(tuple, r['aperte'])) == [(218, 163, 0, 0, 1), (304, 381, 0, 1, 0)], 'strada_stato: solo le porte aperte o scoperte', r['aperte'])
    prova([tuple(v) for v in r['leve']] == [(1, 0, 1)] and [tuple(v) for v in r['argani']] == [(304, 383, 0, 1)], 'strada_stato: la leva e l\'argano', r)

    s.spoiler(1)
    st, r = s.api('smarriti')
    chi = {d['npc']: d for d in r['domande']}
    prova([d['npc'] for d in r['domande']] == [163, 4, 5], 'smarriti: dall\'ultima persona, senza chi si e\' visto solo in un tratto abbandonato e senza i santuari', r['domande'])
    prova(chi[163]['nome'] == "un tipo dall'aria furba, vestito di stracci" and not chi[163]['noto'] and chi[5]['noto'], 'smarriti: chi non ha detto il suo nome non lo si nomina', r['domande'])
    prova(chi[5]['parole'] == ['Mariah', 'Moonglow', 'pietra'], 'smarriti: solo le parole viste e mai chieste (la pietra lo e\' stata solo in un tratto abbandonato), coi nomi propri maiuscoli', r['domande'])
    prova(chi[4]['compagno'] and not chi[5]['compagno'], 'smarriti: chi viaggia con voi', r['domande'])
    passi = {p['chiave']: p for p in r['passi']}
    prova(passi and all(p['indizio'] for p in passi.values()), 'smarriti: ogni missione aperta ha il suo indizio', r['passi'])
    prova(not any(k in p for p in passi.values() for k in ('dove', 'fare', 'chiaro')), 'smarriti: nell\'elenco la strada non c\'e\'', r['passi'])
    con = next(k for k, p in passi.items() if p['strada'])
    st, p = s.api('smarriti&passo=' + con)
    prova(st == 200 and isinstance(p.get('dove'), dict) and p.get('titolo'), 'smarriti: la strada di un passo, a chi la chiede', p)
    prova(s.api('smarriti&passo=../x')[0] == 400, 'smarriti: un passo scritto male si rifiuta')
    futuro = next(q['id'] + '/' + q['passi'][-1]['id'] for q in json.load(open(os.path.join(WEB, 'dati', 'catalogo.json'), encoding='utf-8'))['quest']
                  if len(q['passi']) > 3 and q['id'] + '/' + q['passi'][-1]['id'] not in passi)
    st, p = s.api('smarriti&passo=' + futuro)
    prova('dove' not in p or p['dove'] is None, 'smarriti: con «Prudente» un passo lontano non si dice', p)
    s.spoiler(0)
    st, r = s.api('smarriti')
    prova(r['passi'] == [] and len(r['domande']) == 3 and 'Finn' not in json.dumps(r), 'con «Nessuno» restano solo le domande, e nessun nome di troppo', r)
    st, p = s.api('smarriti&passo=' + con)
    prova(p == {'chiave': con, 'spoiler': 0, 'coperto': True}, 'con «Nessuno» la strada di un passo e\' coperta', p)
    s.spoiler(2)
    prova({d['npc']: d['nome'] for d in s.api('smarriti')[1]['domande']}.get(163) == 'Finn', 'con «Tutto» il nome si dice')
    st, p = s.api('smarriti&passo=' + futuro)
    prova(st == 200 and not p.get('coperto'), 'con «Tutto» si chiede un passo qualunque', p)
    # il Diario offre la strada a ogni passo che ha un posto, anche se il posto e' solo una persona (Sherry gira per il castello)
    indizi = json.load(open(os.path.join(WEB, 'dati', 'indizi.json'), encoding='utf-8'))
    posti = [k for k, v in indizi.items() if isinstance(v, dict) and any((v.get('dove') or {}).get(c) is not None for c in ('luogo', 'x', 'png'))]
    senza = [k for k in posti if not isinstance((s.api('smarriti&passo=' + k)[1] or {}).get('dove'), dict)]
    prova(len(posti) > 150 and not senza, 'smarriti: con «Tutto» ogni passo che ha un posto ha la strada', senza)


# i tasti che la guida nomina e che cosa fanno nel gioco (provati uno per uno il 23/12/2026), coi nomi della tabella del motore
TASTI = {'T': 'TALK', 'L': 'LOOK', 'G': 'GET', 'U': 'USE', 'M': 'MOVE', 'D': 'DROP', 'A': 'ATTACK', 'C': 'CAST', 'R': 'REST', 'B': 'TOGGLE_COMBAT', 'S': 'SAVE_MENU',
         'H': 'SHOW_KEYS', 'J': 'JOURNAL', 'W': 'WORLD_MAP', 'Tab': 'TOGGLE_CURSOR', 'F1': 'INVENTORY_1', 'F2': 'INVENTORY_2', 'F10': 'PARTY_VIEW',
         'F11': 'QUICK_SAVE', 'F12': 'QUICK_LOAD', 'Esc': 'GAME_MENU_DIALOG'}


def i_tasti():
    guida = json.load(open(os.path.join(WEB, 'dati', 'guida.json'), encoding='utf-8'))
    nominati = {k for v in guida['voci'] for c in v['testo'] for k in re.findall(r'\[([A-Z][A-Za-z0-9]*)\]', c)}
    prova(nominati == set(TASTI), 'la guida nomina i tasti del gioco, e solo quelli provati', nominati ^ set(TASTI))
    motore = os.path.join(os.path.dirname(MAPPA), 'scummvm-it', 'engines', 'ultima', 'nuvie', 'metaengine.cpp')
    if os.path.exists(motore):               # solo dove c'e' il sorgente di ScummVM (tools/prepara.sh)
        righe = re.findall(r'\{ "([A-Z0-9_]+)",[^\n]*', open(motore, encoding='utf-8').read())
        tabella = open(motore, encoding='utf-8').read()
        senza = [k for k, azione in TASTI.items() if azione not in righe or not re.search(r'\{ "%s",[^\n]*"%s' % (azione, k), tabella, re.I)]
        prova(not senza, 'ogni tasto della guida fa nel motore cio\' che la guida dice', senza)


def le_pagine(s):
    guida = json.load(open(os.path.join(WEB, 'dati', 'guida.json'), encoding='utf-8'))
    st, pagina = s.chiedi('guida.php')
    prova(st == 200 and 'Warning' not in pagina and 'Notice' not in pagina, 'guida.php si apre')
    prova(not re.search(r'\[(?:Tab|Esc|F\d+|[A-Z])\]', pagina), 'ogni tasto e\' disegnato come un tasto')
    senza = [v['id'] for v in guida['voci'] if 'id="%s"' % v['id'] not in pagina or 'index.php?guida=%s"' % v['id'] not in pagina]
    prova(not senza, 'ogni voce ha la sua ancora e il suo «Mostratemelo»', senza)
    prova('_fonte' not in pagina and '_cose' not in pagina and not re.search(r'>[^<]*[\[{](?:[A-Z]|F\d+|[a-z]+)[\]}]', pagina), 'le note di lavoro e i segni non arrivano al lettore')
    strade = re.findall(r'index\.php\?strada=([^"]*)"', pagina)
    prova(strade == ['guida:' + v['id'] for v in guida['voci'] if v.get('meta')], '«Come ci arrivo» chiede la meta della voce', strade)
    prova(len(strade) >= 6 and not any((v.get('meta') or '').startswith('png:') for v in guida['voci']), 'nessuna meta e\' una persona che non si conosce ancora')
    for v in guida['voci']:
        st, p = s.chiedi('index.php?guida=' + v['id'])
        t = re.search(r'<script type="application/json" id="voce-guida">(.*?)</script>', p, re.S)
        prova(st == 200 and t and json.loads(t.group(1))['punto']['x'] == v['punto']['x'], 'la Mappa si apre su «%s»' % v['id'])
    for male in ('non_c_e', '%3Cscript%3E', 'uscita%22%3E'):
        prova('id="voce-guida"' not in s.chiedi('index.php?guida=' + male)[1], 'una voce che non esiste non apre niente (%s)' % male)


def senza_partita(s):
    for azione, vuoti in (('oggetti_presi', ['presi']), ('strada_stato', ['chiavi', 'aperte', 'leve', 'argani']), ('smarriti', ['domande'])):
        st, r = s.api(azione)
        prova(st == 200 and all(r[k] == [] for k in vuoti), 'senza partita %s e\' vuoto' % azione, r)


def main():
    if not shutil.which('php'):
        sys.exit('prova_guida: manca PHP')
    i_tasti()
    with tempfile.TemporaryDirectory(prefix='u6guida-') as t:
        for nome, eventi, prove in (('pieno', True, (con_la_partita, le_pagine)), ('vuoto', False, (senza_partita,))):
            radice = os.path.join(t, nome)
            sito(radice, eventi)
            with Sito(radice) as s:
                for f in prove:
                    f(s)
    print('guida: %d prove su %d' % (fatte - len(fallite), fatte))
    return 1 if fallite else 0


if __name__ == '__main__':
    sys.exit(main())
