#!/usr/bin/env python3
"""F6.4, dialoghi prima meta' (la colomba di Cove, «Troppo tardi?», l'obolo a Heftimus): ogni lettura e scrittura
dei bit di dialogo dei PNG che parlano nei tre fili, e dei bit di altri PNG che i fili leggono (le tre statue).

Nato da f6/prove/f63/dialoghi/bit_f63.py (che nasceva da bit_f62.py e bit_f61.py). Cerca FLAG, SETF e CLEARF (con
d3:235 risolto nel SIDENT del listato) in tutti i listati di src/converse e mod/converse; le condizioni "flag" dei
JSON del sito (catalogo, traguardi nuovi e generali, indizi, reazioni) e i bit di album.json; le chiamate ai talk
flag nel Lua di Ultima VI e nel C++ di Nuvie. Segnala ogni accesso con il numero del PNG in una variabile. Alla
fine dice, per ogni bit prenotato (PROGETTO_F6.md par. 2.3: Lazeena 1, Artegal 0 e 1, Fabbricante 1, Heftimus 1),
se fuori dai listati di questo lavoro qualcuno lo usa.

    python3 bit_f64a.py            tutto
    python3 bit_f64a.py --breve    solo l'esito dei bit prenotati
"""
import glob
import json
import os
import re
import sys

R = '/data/claude/ultima6'
NPC = {19: 'Lazeena', 123: 'Artegal', 126: 'Sasha', 172: 'Fabbricante (Goodscrafter)', 173: 'Guaritore (Healer)',
       174: 'Armaiolo (Weaponsmith)', 175: 'Cuoco (Foodmaker)', 47: 'Heftimus',
       189: 'statua di Mondain', 190: 'statua di Minax', 191: 'statua di Exodus'}
# i bit nuovi di questo lavoro (PROGETTO_F6.md par. 2.3): PNG -> bit
PRENOTATI = {19: [1], 123: [0, 1], 172: [1], 47: [1]}
# i listati di questo lavoro: chi puo' usare i bit prenotati
MIEI = ('A019_Lazeena', 'B024_Artegal', 'B027_Sasha', 'B073_Goodscrafter', 'B074_Healer', 'B075_Weaponsmith',
        'B076_Foodmaker', 'A047_Heftimus')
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
    for jf in ('catalogo.json', 'traguardi_nuovi.json', 'traguardi_generali.json', 'indizi.json', 'reazioni.json'):
        p = os.path.join(R, 'mappa/web/dati', jf)
        if not os.path.exists(p):
            continue
        out.clear()
        giro(json.load(open(p)), jf)
        per = {}
        for dove, n, b in out:
            per.setdefault((n, b), set()).add(dove.split('/')[0] + ':' + '/'.join(dove.split('/')[1:4]))
            trovati.append((jf, n, b))
        if stampa:
            print('%s:' % jf)
            for (n, b) in sorted(per):
                print('   %s bit %s <- %s' % (NPC[n], b, '; '.join(sorted(per[(n, b)]))[:300]))
    # reazioni.json non usa il formato «flag»: i bit «gia' detto» stanno nei campi npc/bit
    rz = json.load(open(os.path.join(R, 'mappa/web/dati/reazioni.json')))
    voci = rz if isinstance(rz, list) else rz.get('reazioni', [])
    for v in voci:
        if isinstance(v, dict) and v.get('npc') in NPC:
            trovati.append(('reazioni.json', v['npc'], v.get('bit')))
            if stampa:
                print('reazioni.json: %s bit %s (%s)' % (NPC[v['npc']], v.get('bit'), v.get('id')))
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
    print('\n=== i bit prenotati da questo lavoro: chi altro li usa (fuori dai listati %s)' % ', '.join(MIEI))
    tutto_libero = True
    for n, bits in PRENOTATI.items():
        for b in bits:
            altri = [u for u in uso[n].get(b, []) if not any(m in u for m in MIEI)]
            nei_miei = [u for u in uso[n].get(b, []) if any(m in u for m in MIEI)]
            jj = [x for x in js if x[1] == n and x[2] == b]
            aa = b in (alb.get(n) or [])
            esito = 'LIBERO' if not (altri or jj or aa) else 'USATO'
            if esito != 'LIBERO':
                tutto_libero = False
            print('  %-28s bit %d: %s%s%s%s   (nei listati di questo lavoro: %d accessi%s)' % (
                NPC[n], b, esito, ' listati: ' + '; '.join(altri) if altri else '',
                ' json: %s' % jj if jj else '', ' album' if aa else '', len(nei_miei),
                (': ' + '; '.join(nei_miei)) if nei_miei else ''))
    print('Lua/C++ che toccano talk flag (vanno letti a mano): %d righe' % len(mot))
    print('ESITO:', 'tutti liberi' if tutto_libero else 'qualche bit e\' gia\' usato (vedi sopra: i json e l\'album '
          'possono essere i traguardi e le missioni che il SITO aggiunge per questi fili)')


if __name__ == '__main__':
    main()
