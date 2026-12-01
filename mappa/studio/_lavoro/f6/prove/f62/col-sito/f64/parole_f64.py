#!/usr/bin/env python3
"""Verificatore del sito dei fili (F6.4): per ogni parola «...» degli indizi espliciti delle sei missioni, la prima riga
KEYWORDS del listato (mod/converse se c'e') che la prende con la regola di Nuvie (l'input tagliato alla lunghezza della
chiave, converse_interpret.cpp check_keywords) e le chiavi italiane del .po; segnala le parole che nessuna chiave
prende. Si guarda solo l'ordine delle righe KEYWORDS nel file, non il ramo: e' una sonda, non l'interprete."""
import json, os, re, sys
R = '/data/claude/ultima6'
sys.path.insert(0, R + '/tools')
import u6po
po = u6po.read(R + '/traduzione/dialoghi.po')
ind = json.load(open(R + '/mappa/web/dati/indizi.json', encoding='utf-8'))
PERSONA = {'colomba_di_cove/lazeena': 'A019_Lazeena', 'colomba_di_cove/artegal': 'B024_Artegal',
           'colomba_di_cove/sollievo': 'A019_Lazeena', 'troppo_tardi/artigiano': 'B073_Goodscrafter',
           'troppo_tardi/al_lavoro': 'B073_Goodscrafter', 'troppo_tardi/statue': 'B075_Weaponsmith',
           'fiori_per_beyvin/fiori': 'A040_Manrel', 'fiori_per_beyvin/grazie': 'A040_Manrel',
           'carta_di_nathaniel/sylaina': 'B048_Sylaina', 'carta_di_nathaniel/verita': 'B048_Sylaina',
           'demone_del_deserto/de_hugh': 'B058_de_Hugh', 'demone_del_deserto/sin_vraal': 'B042_Sin_Vraal',
           'demone_del_deserto/rinuncia': 'B058_de_Hugh', 'due_sorelle/karina': 'B035_Karina',
           'due_sorelle/penumbra': 'A041_Penumbra', 'due_sorelle/saluto': 'B035_Karina'}
ALTRI = {'Sasha': 'B027_Sasha', 'Koranada': 'B060_Koranada'}


def listato(nome):
    for d in ('mod', 'src'):
        p = '%s/%s/converse/%s.u6s' % (R, d, nome)
        if os.path.exists(p):
            return p


def chiavi(nome):
    out = []
    for i, r in enumerate(open(listato(nome), encoding='latin-1').read().split('\n'), 1):
        m = re.match(r'\s*KEYWORDS "(.*)"', r)
        if m and m.group(1) not in ('y', 'n', '*'):
            e = po.get((nome + '|parole', m.group(1)))
            it = e.msgstr if e and e.msgstr else m.group(1)
            out.append((i, m.group(1), it))
    return out


def prende(parola, ch):
    w = parola.lower().replace('«', '').replace('»', '')
    for k in ch.split(','):
        k = k.strip().lower()
        if k and w[:len(k)] == k:
            return True
    return False


male = 0
for k, nome in PERSONA.items():
    t = ind[k]['indizi'][2]
    parole = re.findall(r'«([^»]+)»', t)
    ch = chiavi(nome)
    for w in parole:
        if ' ' in w:
            continue
        chi = nome
        if w in ('Lazeena',) and 'Sasha' in t and k.endswith('artegal') and False:
            pass
        primo = next(((i, en, it) for i, en, it in ch if prende(w, it)), None)
        print('%-30s %-10s %-18s -> %s' % (k, w, nome, primo))
        if not primo:
            male += 1
# le parole dette per altri PNG nell'esplicito
for k, w, nome in (('colomba_di_cove/artegal', 'Lazeena', 'B027_Sasha'), ('demone_del_deserto/rinuncia', 'coraggio', 'B060_Koranada'),
                   ('troppo_tardi/statue', 'artigiano', 'B075_Weaponsmith')):
    primo = next(((i, en, it) for i, en, it in chiavi(nome) if prende(w, it)), None)
    print('%-30s %-10s %-18s -> %s' % (k, w, nome, primo))
print('parole senza chiave:', male)
