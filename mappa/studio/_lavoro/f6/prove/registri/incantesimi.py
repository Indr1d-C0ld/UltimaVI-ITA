#!/usr/bin/env python3
"""Quali incantesimi vendono i maghi (F6.0, lavoro «registri», 8/10/2026).

Legge le tabelle dei listati che creano l'oggetto 58 (un incantesimo nel libro) con NEW e una
tabella di dati: Xiao, Nicodemus, Horance, Rudyom. Ogni tabella ha 8 righe (i cerchi) di 10 voci
a 16 bit; la qualita' dell'incantesimo e' 16 * (cerchio - 1) + indice (cosi' in magic.lua di
ScummVM: Help e' il cerchio 1, indice 8, cioe' 7; Armageddon il cerchio 8, indice 1, cioe' 112).
Le voci vuote sono 0 (o 0xff per Rudyom); lo 0 vale «Crea cibo» solo in testa alla tabella di
Rudyom, che lo vende. Si lancia dalla radice del progetto: python3 <questo file>.
"""
import ast, os, re

RADICE = os.path.abspath(os.path.join(os.path.dirname(__file__), *['..'] * 6))
MAGHI = {'A036_Xiao': 'L025', 'A058_Nicodemus': 'L026', 'A088_Horance': 'L023', 'B029_Rudyom': 'L023'}


def tabella(nome, etichetta):
    righe = open(os.path.join(RADICE, 'src/converse', nome + '.u6s'), encoding='latin-1').read().split('\n')
    d = righe[righe.index(etichetta + ':') + 1].strip()
    assert d.startswith('DATA "')
    b = ast.literal_eval(d[5:]).encode('latin-1')
    return [b[j] | (b[j + 1] << 8) for j in range(0, len(b), 2)]


tutti = set()
for nome, et in MAGHI.items():
    v = tabella(nome, et)
    venduti = set()
    for c in range(len(v) // 10):
        for j, x in enumerate(v[c * 10:(c + 1) * 10]):
            if x == 0xff or (x == 0 and not (j == 0 and nome == 'B029_Rudyom')):
                continue
            venduti.add(x)
    tutti |= venduti
    print('%-16s %2d incantesimi: %s' % (nome, len(venduti), sorted(venduti)))
ottanta = {16 * c + j for c in range(8) for j in range(10)}
print('venduti da almeno un mago: %d su %d' % (len(tutti), len(ottanta)))
print('mai venduti:', sorted(ottanta - tutti), '(7 = Aiuto, 112 = Armageddon)')
# chi altro crea l'oggetto 58: il fuoco fatuo, che regala Armageddon (B102_Wisp.u6s:56)
for f in sorted(os.listdir(os.path.join(RADICE, 'src/converse'))):
    for n, l in enumerate(open(os.path.join(RADICE, 'src/converse', f), encoding='latin-1'), 1):
        if re.search(r'NEW .*d3:58 EVAL d3:\d+ EVAL', l):
            print('dono fisso:', f, n, l.strip())
