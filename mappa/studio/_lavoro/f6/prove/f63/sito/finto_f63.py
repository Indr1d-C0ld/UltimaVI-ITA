#!/usr/bin/env python3
"""F6.3, sito delle reazioni: listati FINTI dei lotti R2 e R3 per provare il generatore (f6/prove/f62/sito/dati_f62.py)
e il banco del cronista prima che l'agente dei dialoghi abbia scritto i suoi (9/10/2026).

In una cartella usa e getta (di solito in scratch) prepara:
  mod/          copia di mod/converse di oggi, piu' le bozze dei listati delle reazioni (f6/prove/reazioni/listati/:
                Dupre, Shamino, Iolo, Chuckles, Trenton, Gideon, Stivius, Marta, Yorl) con la soglia di
                rispegnimento della revisione (D14 a: 50 e 30 invece di 40 e 20), e Marney di oggi con R18 subito
                dopo R17 (R17 la salta, come dice il commento di mod/converse/A089_Marney.u6s:4-5);
  dialoghi.po   traduzione/dialoghi.po di oggi con le voci delle bozze (f6/prove/reazioni/reazioni.json, «en» e «it»);
  elenco.json   un elenco come quello dell'agente dei dialoghi, con le 14 reazioni dei lotti R2 e R3;
  web/dati/     copia di mappa/web/dati.

Poi: python3 dati_f62.py --mod DIR/mod --po DIR/dialoghi.po --web DIR/web --elenco <f62>/dialoghi/elenco.json
DIR/elenco.json [--scrivi]. Non tocca nulla fuori dalla cartella. Le battute sono quelle delle bozze, non quelle
corrette dalla revisione (servono solo a far girare il generatore): i dati veri si scrivono dai listati veri.

Uso: python3 finto_f63.py DIR
"""
import json
import os
import re
import shutil
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
PROGETTO = os.path.abspath(os.path.join(QUI, *['..'] * 7))
sys.path.insert(0, os.path.join(PROGETTO, 'tools'))
import u6po            # noqa: E402

BOZZE = os.path.join(PROGETTO, 'mappa', 'studio', '_lavoro', 'f6', 'prove', 'reazioni')
LOTTI = {'R18': 'A089_Marney', 'R19': 'A085_Marta', 'R20': 'A083_Gideon', 'R21': 'A086_Yorl', 'R22': 'A082_Trenton',
         'R23': 'A084_Stivius', 'R24': 'A002_Dupre', 'R25': 'A004_Iolo', 'R26': 'A003_Shamino', 'R27': 'A002_Dupre',
         'R28': 'A004_Iolo', 'R29': 'A003_Shamino', 'R30': 'A010_Chuckles', 'R33': 'A010_Chuckles'}
NPC = {'A089_Marney': 89, 'A085_Marta': 85, 'A083_Gideon': 83, 'A086_Yorl': 86, 'A082_Trenton': 82,
       'A084_Stivius': 84, 'A002_Dupre': 2, 'A004_Iolo': 4, 'A003_Shamino': 3, 'A010_Chuckles': 10}


def u6s(testo):
    """Un testo come sta fra le virgolette di TEXT in un listato."""
    return testo.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def main():
    d = os.path.abspath(sys.argv[1])
    if os.path.exists(d):
        shutil.rmtree(d)
    mod = os.path.join(d, 'mod')
    shutil.copytree(os.path.join(PROGETTO, 'mod', 'converse'), mod)
    bozza = json.load(open(os.path.join(BOZZE, 'reazioni.json'), encoding='utf-8'))
    for sid in sorted(set(LOTTI.values()) - {'A089_Marney'}):
        t = open(os.path.join(BOZZE, 'listati', sid + '.u6s'), encoding='latin-1').read()
        t = t.replace('IF 20 VAR d3:40 GE EVAL', 'IF 20 VAR d3:50 GE EVAL').replace('IF 20 VAR d3:20 GE EVAL',
                                                                                 'IF 20 VAR d3:30 GE EVAL')
        open(os.path.join(mod, sid + '.u6s'), 'w', encoding='latin-1').write(t)
    # Marney: R18 dopo R17, che la salta (una per conversazione)
    p = os.path.join(mod, 'A089_Marney.u6s')
    t = open(p, encoding='latin-1').read()
    r17 = '    SETF d3:235 EVAL d3:1 EVAL\n    ENDIF\n'
    assert t.count(r17) == 1, 'Marney: il blocco di R17 non e\' quello della F6.2'
    t = t.replace(r17, '    SETF d3:235 EVAL d3:1 EVAL\n    JUMP L900\n    ENDIF\n'
                  '    IF d3:91 d3:5 FLAG d3:235 d3:2 FLAG d3:0 EQ LAND EVAL\n'
                  '    TEXT "%s"\n    SETF d3:235 EVAL d3:2 EVAL\n    ENDIF\nL900:\n' % u6s(bozza['R18']['en']))
    open(p, 'w', encoding='latin-1').write(t)
    # il .po con le voci delle bozze
    po_src = open(os.path.join(PROGETTO, 'traduzione', 'dialoghi.po'), encoding='utf-8').read()
    nuove = []
    for rid, sid in LOTTI.items():
        b = bozza[rid]
        nuove.append('msgctxt "%s"\nmsgid %s\nmsgstr %s\n' % (sid, u6po._q(b['en']), u6po._q(b['it'])))
    open(os.path.join(d, 'dialoghi.po'), 'w', encoding='utf-8').write(po_src.rstrip('\n') + '\n\n' + '\n'.join(nuove))
    # l'elenco, nella forma di f6/prove/f62/dialoghi/elenco.json
    el = {'descrizione': 'elenco FINTO (finto_f63.py) dei lotti R2 e R3, dalle bozze', 'reazioni': [
        {'id': rid, 'npc': NPC[sid], 'listato': 'mod/converse/%s.u6s' % sid, 'lotto': 'R2' if int(rid[1:]) <= 23 else 'R3',
         'bit_gia_detto': {'npc': NPC[sid], 'bit': bozza[rid]['bit']}, 'en': bozza[rid]['en'], 'it': bozza[rid]['it']}
        for rid, sid in LOTTI.items()]}
    json.dump(el, open(os.path.join(d, 'elenco.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    shutil.copytree(os.path.join(PROGETTO, 'mappa', 'web', 'dati'), os.path.join(d, 'web', 'dati'))
    print('pronto in %s: %d listati in mod/, %d voci nuove nel .po, %d reazioni nell\'elenco' % (
        d, len(os.listdir(mod)), len(nuove), len(el['reazioni'])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
