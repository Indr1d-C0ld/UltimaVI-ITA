#!/usr/bin/env python3
"""F6.2, lotto R1: ogni lettura e scrittura dei bit di dialogo dei PNG che parlano nelle reazioni delle imprese,
e dei bit di altri PNG che le reazioni leggono.

Nato da f6/prove/f61/dialoghi/bit_f61.py. Cerca FLAG, SETF e CLEARF (con d3:235 risolto nel SIDENT del listato)
in tutti i listati di src/converse e mod/converse; le condizioni "flag" dei JSON del sito (catalogo, traguardi
nuovi e generali, indizi) e i bit di album.json; le chiamate ai talk flag nel Lua di Ultima VI e nel C++ di Nuvie.
Segnala ogni accesso con il numero del PNG in una variabile. Alla fine dice, per ogni bit prenotato dal lotto R1
(PROGETTO_F6.md par. 2.3), se fuori dai listati del lotto qualcuno lo usa.

    python3 bit_f62.py            tutto
    python3 bit_f62.py --breve    solo l'esito dei bit prenotati
"""
import glob
import json
import os
import re
import sys

R = '/data/claude/ultima6'
# chi parla nel lotto R1, e i PNG di cui le reazioni leggono un bit
NPC = {5: 'Lord British', 6: 'Nystul', 7: 'Geoffrey', 15: 'Anya', 25: 'Cullen', 33: 'Mariah', 39: 'Aganar',
       44: 'Nomaan', 59: 'Lenora', 60: 'Boskin', 66: 'Gwenno', 89: 'Marney', 94: 'Conor', 124: 'Gertan',
       13: 'Ariana', 64: 'Selganor', 76: 'Whitsaber', 193: 'altare della Compassione'}
# i bit «gia' detto» del lotto R1 (PROGETTO_F6.md par. 2.3): PNG -> bit
PRENOTATI = {5: [1, 2, 3], 6: [1], 7: [1, 2, 3], 15: [6], 25: [1], 33: [1], 39: [1], 44: [1], 59: [2],
             60: [2], 66: [1], 89: [1], 94: [1], 124: [1]}
LISTATO = {5: 'A005_Lord_British', 6: 'A006_Nystul', 7: 'A007_Geoffrey', 15: 'A015_Anya', 25: 'A025_Cullen',
           33: 'A033_Mariah', 39: 'A039_Aganar', 44: 'A044_Nomaan', 59: 'A059_Lenora', 60: 'A060_Boskin',
           66: 'A066_Gwenno', 89: 'A089_Marney', 94: 'A094_Conor', 124: 'B025_Gertan'}
N = r'(?:d[34]:)?(\d+)'
P_FLAG = re.compile(r'(?<![\w:])' + N + r'\s+' + N + r'\s+FLAG\b')
P_SET = re.compile(r'\b(SETF|CLEARF)\s+' + N + r'\s+EVAL\s+' + N + r'\s+EVAL')
P_VAR = re.compile(r'\d+\s+S?VAR\s+(?:d[34]:)?\d+\s+FLAG|(?:SETF|CLEARF)\s+\d+\s+S?VAR')


def listati():
    uso = {n: {} for n in NPC}
    var = []
    for cart in ('src', 'mod'):
        for f in sorted(glob.glob(os.path.join(R, cart, 'converse', '*.u6s'))):
            rel = os.path.relpath(f, R)
            sid = None
            for ln, riga in enumerate(open(f, encoding='latin-1'), 1):
                if riga.lstrip().startswith(';'):
                    continue
                m = re.search(r'SIDENT\s+(\d+)', riga)
                if m:
                    sid = int(m.group(1))
                for m in P_FLAG.finditer(riga):
                    n, b = int(m.group(1)), int(m.group(2))
                    n = sid if n == 235 else n
                    if n in NPC:
                        uso[n].setdefault(b, []).append('%s:%d FLAG' % (rel, ln))
                for m in P_SET.finditer(riga):
                    n, b = int(m.group(2)), int(m.group(3))
                    n = sid if n == 235 else n
                    if n in NPC:
                        uso[n].setdefault(b, []).append('%s:%d %s' % (rel, ln, m.group(1)))
                if P_VAR.search(riga):
                    var.append('%s:%d %s' % (rel, ln, riga.strip()[:90]))
    return uso, var


def json_flag(stampa):
    trovati = []
    out = []

    def giro(o, dove):
        if isinstance(o, dict):
            if o.get('tipo') == 'flag' and o.get('npc') in NPC:
                out.append((dove, o['npc'], o.get('bit')))
            for k, v in o.items():
                giro(v, dove + '/' + str(o.get('id', k)) if isinstance(v, (list, dict)) else dove)
        elif isinstance(o, list):
            for x in o:
                giro(x, dove)
    for jf in ('catalogo.json', 'traguardi_nuovi.json', 'traguardi_generali.json', 'indizi.json'):
        out.clear()
        giro(json.load(open(os.path.join(R, 'mappa/web/dati', jf))), jf)
        per = {}
        for dove, n, b in out:
            per.setdefault((n, b), set()).add(dove.split('/')[0] + ':' + '/'.join(dove.split('/')[1:4]))
            trovati.append((jf, n, b))
        if stampa:
            print('%s:' % jf)
            for (n, b) in sorted(per):
                print('   %s bit %s <- %s' % (NPC[n], b, '; '.join(sorted(per[(n, b)]))[:300]))
    album = json.load(open(os.path.join(R, 'mappa/web/dati/album.json')))
    alb = {a['id']: a.get('bit') for a in album if a['id'] in NPC}
    if stampa:
        print('album.json:', {NPC[k]: v for k, v in alb.items()})
    return trovati, alb


def motore(stampa):
    righe = []
    lua = glob.glob(os.path.join(R, 'scummvm-it/devtools/create_ultima/files/ultima6/scripts/u6/**/*.lua'), recursive=True)
    lua += glob.glob(os.path.join(R, 'scummvm-it/devtools/create_ultima/files/ultima6/scripts/common/*.lua'))
    for f in sorted(lua):
        for ln, riga in enumerate(open(f, encoding='latin-1'), 1):
            if 'talk_flag' in riga:
                righe.append('   Lua %s:%d %s' % (os.path.relpath(f, R), ln, riga.strip()[:100]))
    for f in sorted(glob.glob(os.path.join(R, 'scummvm-it/engines/ultima/nuvie/**/*.cpp'), recursive=True)):
        for ln, riga in enumerate(open(f, encoding='latin-1'), 1):
            if re.search(r'talk_flags|get_flag\(|set_flag\(|clear_flag\(', riga) and 'tile' not in riga.lower():
                righe.append('   C++ %s:%d %s' % (os.path.relpath(f, R), ln, riga.strip()[:100]))
    if stampa:
        print('motore:')
        for r in righe:
            print(r)
    return righe


def main():
    breve = '--breve' in sys.argv
    uso, var = listati()
    if not breve:
        for n in NPC:
            print('%d %s' % (n, NPC[n]))
            for b in sorted(uso[n]):
                print('   bit %d <- %s' % (b, '; '.join(uso[n][b])))
        print('accessi con il PNG in una variabile:')
        for v in var:
            print('  ', v)
    js, alb = json_flag(not breve)
    mot = motore(not breve)
    print('\n=== i bit prenotati dal lotto R1: chi altro li usa (fuori dal listato del lotto)')
    tutto_libero = True
    for n, bits in PRENOTATI.items():
        for b in bits:
            altri = [u for u in uso[n].get(b, []) if LISTATO[n] not in u]
            nel_lotto = [u for u in uso[n].get(b, []) if LISTATO[n] in u]
            jj = [x for x in js if x[1] == n and x[2] == b]
            aa = b in (alb.get(n) or [])
            esito = 'LIBERO' if not (altri or jj or aa) else 'USATO'
            if esito != 'LIBERO':
                tutto_libero = False
            print('  %-13s bit %d: %s%s%s%s   (nel listato del lotto: %d accessi)' % (
                NPC[n], b, esito, ' listati: ' + '; '.join(altri) if altri else '',
                ' json: %s' % jj if jj else '', ' album' if aa else '', len(nel_lotto)))
    print('Lua/C++ che toccano talk flag (vanno letti a mano): %d righe' % len(mot))
    print('ESITO:', 'tutti liberi' if tutto_libero else 'qualche bit e\' gia\' usato')


if __name__ == '__main__':
    main()
