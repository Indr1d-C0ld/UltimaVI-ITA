#!/usr/bin/env python3
"""F6.6, correzione del generatore dopo il collaudo: le pagine col listino rigenerato, ai tre livelli di spoiler, sul
banco di cv.py (copia del sito in scratch, php -S 8996, chromium senza testa 9596; stato: ScummVM, 10:00 del
7-04-0161, flag {15, 26, 55, 110}: Dr Cat incontrato, Gherick e Michelle no).

    python3 cv.py avvia; python3 cv.py stato ScummVM 10:00 7-04-0161 Thomas
    python3 verifica_pagine.py            # esce con 1 se un controllo non torna
    python3 cv.py chiudi

Rifa' le prove dei collaudatori (il title del cartiglio di Gherick, #n152, e di Michelle, #n68, ai livelli 0 e 1;
il gergo «F6.4»/«F6.5» nel testo) e guarda le voci corrette: le cure gratis (Tiberius, #n26), il gioco delle perle e
la sua nota di «Tutto» (Dr Cat, #n110), il carro (Wanda #n140, Andreas #n139), la ciotola (Kador #n135), il difetto
di Fentrissa (#n121 e l'elenco dei difetti).
Ripresa del 14/10/2026: il gioco delle perle non nomina piu' il libro di Snilwit (voce di spoiler 1) e dice la regola
delle poste; la seconda strada («gioca») sta nella nota del libro; niente «bit» nel testo (Budo #n115, Xiao #n36).
"""
import asyncio
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import cv  # noqa: E402

JS = r"""(function(){
 function q(s){return document.querySelector(s);}
 function t(s){var e=q(s);return e?e.innerText:null;}
 function ti(s){var e=q(s);return e?e.getAttribute('title'):null;}
 var testo=(document.getElementById('testo-manuale')||document.body).innerText;
 var att=[];document.querySelectorAll('#testo-manuale *').forEach(function(e){var x=e.getAttribute('title');if(x)att.push(x);});
 return {n152_h3:t('#n152 h3'), n152_title:ti('#n152 .dove-bottega'), n68_title:ti('#n68 .dove-bottega'),
   n68:t('#n68'), n26:t('#n26'), n110:t('#n110'), n140:t('#n140'), n139:t('#n139'), n135:t('#n135'), n121:t('#n121'),
   n47:t('#n47'), n115:t('#n115'), n36:t('#n36'), difetti:t('#n-difetti'), testo:testo, titoli:att.join('\n')};})()"""


def main():
    esito = 0
    risultati = {}
    for l in (0, 1, 2):
        cv.banco().imposta_spoiler(l)
        r = asyncio.run(cv.vai('manuale.php#n15', attendi="document.querySelector('.testata-botteghe')", js=JS, pausa=1.5))
        d = r.get('js') or {}
        risultati[l] = d
        tutto = (d.get('testo') or '') + '\n' + (d.get('titoli') or '')
        controlli = [
            ('nessun «Gherick» nei title', 'Gherick' not in (d.get('titoli') or '')),
            ('nessuna «navicella» nei title', 'navicella' not in (d.get('titoli') or '')),
            ('title dell\'armaiolo generico', d.get('n152_title') in (None, 'armi e armature; le ricomprano a metà prezzo o meno')),
            ('title della cestaia generico', d.get('n68_title') in (None, 'cesti e alveari')),
            ('niente «F6.» nel testo', 'F6.' not in tutto),
            ('niente «bug_originali» e «botteghe.md»', 'bug_originali' not in tutto and 'botteghe.md' not in tutto),
            ('niente «una volta sola» per il carro', not any('una volta sola' in (d.get(k) or '') for k in ('n140', 'n139'))),
            ('niente «bit» nel testo', not re.search(r'\bbit\b', tutto)),
        ]
        if d.get('n26'):
            controlli.append(('Tiberius: gratis sotto il prezzo', 'meno di 30 monete' in d['n26'] and 'chi non ha monete' not in d['n26']))
        if d.get('n110'):
            controlli.append(('Dr Cat: niente «dopo avergli venduto il libro» come condizione',
                              'dopo avergli venduto il libro di Snilwit (il suo bit 2)' not in d['n110']))
            controlli.append(('Dr Cat: la nota della posta libera solo con «Tutto»', ('vince sempre' in d['n110']) == (l == 2)))
            controlli.append(('Dr Cat: la regola delle poste', 'finché non lo si è battuto due volte, l\'ultima con una posta' in d['n110']))
            controlli.append(('Dr Cat: il gioco si chiede con «sfida»', 'Lo si chiede con «sfida».' in d['n110']))
            # il libro di Snilwit e' una voce di spoiler 1 (passo libro_snilwit/libro non compiuto in questo stato): con
            # «Nessuno» non si vede, con «Prudente» se ne vede il solo nome, la vendita solo con «Tutto»
            controlli.append(('Dr Cat: il libro di Snilwit non nominato con «Nessuno»', l > 0 or 'Snilwit' not in d['n110']))
            controlli.append(('Dr Cat: la vendita del libro solo con «Tutto»', ('venduto il libro' in d['n110'].lower()) == (l == 2)))
            controlli.append(('Dr Cat: «gioca» nella nota del libro solo con «Tutto»', ('anche «gioca»' in d['n110']) == (l == 2)))
        if l == 2:
            controlli.append(('difetti: Fentrissa nell\'elenco', 'tranne all\'ultimo della compagnia' in (d.get('difetti') or '')))
            controlli.append(('difetti: Fentrissa nel suo cartiglio', 'tranne all\'ultimo' in (d.get('n121') or '')))
            controlli.append(('difetti: «corretto nella versione italiana»', 'corretto nella versione italiana' in (d.get('difetti') or '')))
            controlli.append(('Wanda: una volta per conversazione', 'una volta per conversazione' in (d.get('n140') or '')))
            controlli.append(('Kador: 5 di karma', '5 di karma' in (d.get('n135') or '')))
            controlli.append(('Fentrissa: la moneta di ScummVM', 'In ScummVM, inoltre' in (d.get('difetti') or '')))
            controlli.append(('Budo: lo sconto dei soci senza bit', 'fa lo sconto' in (d.get('n115') or '')))
            controlli.append(('Xiao: l\'ottavo cerchio senza bit', '«campione di informazione»; e serve' in (d.get('n36') or '')))
        print('== livello %d' % l)
        for k in ('n152_h3', 'n152_title', 'n68_title'):
            print('   %s: %r' % (k, d.get(k)))
        for nome, ok in controlli:
            print('   %s %s' % ('ok ' if ok else 'NO ', nome))
            if not ok:
                esito = 1
        if r.get('console'):
            print('   console:', r['console'][:5])
    json.dump({str(k): {kk: vv for kk, vv in v.items() if kk not in ('testo', 'titoli')} for k, v in risultati.items()},
              open(os.path.join(QUI, 'esiti_pagine.json'), 'w'), ensure_ascii=False, indent=1)
    print('esito:', 'tutto torna' if not esito else 'qualcosa non torna')
    return esito


if __name__ == '__main__':
    sys.exit(main())
