#!/usr/bin/env python3
"""F6.4, dialoghi seconda meta' (i fili di Manrel, Sylaina, de Hugh e Koranada, le due sorelle; i rami di Boskin e
Lenora): ogni lettura e scrittura dei bit di dialogo dei PNG toccati e dei bit di altri PNG che i listati leggono.

Nato da f6/prove/f63/dialoghi/bit_f63.py (che nasceva da bit_f62.py e bit_f61.py). Cerca FLAG, SETF e CLEARF (con d3:235 risolto nel SIDENT del listato)
in tutti i listati di src/converse e mod/converse; le condizioni "flag" dei JSON del sito (catalogo, traguardi
nuovi e generali, indizi) e i bit di album.json; le chiamate ai talk flag nel Lua di Ultima VI e nel C++ di Nuvie.
Segnala ogni accesso con il numero del PNG in una variabile. Alla fine dice, per ogni bit prenotato dai lotti R2
e R3 (PROGETTO_F6.md par. 2.3), se fuori dai listati del lotto qualcuno lo usa.

    python3 bit_f64b.py            tutto
    python3 bit_f64b.py --breve    solo l'esito dei bit prenotati
"""
import glob
import json
import os
import re
import sys

R = '/data/claude/ultima6'
# chi parla nei fili della seconda meta' della F6.4, e i PNG di cui i listati leggono un bit
NPC = {40: 'Manrel', 41: 'Penumbra', 134: 'Karina', 147: 'Sylaina', 157: 'de Hugh', 159: 'Koranada',
       141: "Sin'Vraal", 116: 'Homer', 59: 'Lenora', 60: 'Boskin'}
# i bit nuovi (PROGETTO_F6.md par. 2.3; f6/fili.md par. 9): PNG -> bit
PRENOTATI = {40: [1], 41: [4], 134: [1], 147: [1], 157: [1]}
# i listati di questo lavoro che usano il bit: chi lo accende e chi lo legge apposta (Karina il 4 di Penumbra,
# Koranada l'1 di de Hugh)
LISTATO = {40: ('A040_Manrel',), 41: ('A041_Penumbra', 'B035_Karina'), 134: ('B035_Karina',),
           147: ('B048_Sylaina',), 157: ('B058_de_Hugh', 'B060_Koranada')}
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
    print('\n=== i bit nuovi della F6.4 (seconda meta): chi altro li usa (fuori dal listato del lotto)')
    tutto_libero = True
    for n, bits in PRENOTATI.items():
        for b in bits:
            altri = [u for u in uso[n].get(b, []) if not any(x in u for x in LISTATO[n])]
            nel_lotto = [u for u in uso[n].get(b, []) if any(x in u for x in LISTATO[n])]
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
