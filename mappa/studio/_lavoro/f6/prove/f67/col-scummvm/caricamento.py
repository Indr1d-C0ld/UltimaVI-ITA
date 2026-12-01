#!/usr/bin/env python3
"""caricamento.py: la regola dell'originale al caricamento (D40, F6.7, lavoro motore 1). Il salvataggio del pacchetto (i PNG
dove li lascia il 4 luglio alle 8: zingari a Yew, Mandrake a letto a Paws, Thindle a 406,604) con la data e l'ora
cambiate dal banco, e nient'altro: ScummVM, caricando, ricostruisce dall'agenda la voce in vigore
(ActorManager::load -> updateSchedules -> getScheduleDayPos) e manda ognuno alla sua meta (lontano dalla compagnia, di
colpo). Si legge la traccia (dat_traccia.py) al primo minuto dopo il caricamento e si confronta con la voce in vigore
secondo la regola dell'originale; accanto, la voce della regola di prima. Esito in caricamento.txt."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sette_giorni as SG  # noqa: E402

CASI = [  # (giorno di luglio, ora, minuto)
    (13, 15, 0),   # 6º giorno, pomeriggio: zingari a Britain, Mandrake a Trinsic
    (12, 22, 0),   # 5º giorno, sera: zingari a Trinsic, Taynith a Paws ([20, 5]), Mandrake a Paws
    (8, 3, 0),     # 1º giorno, notte: tutti alle voci del 6º (Taynith a Britain, non a Paws)
    (11, 12, 30),  # 4º giorno dopo mezzogiorno: zingari a Trinsic, Mandrake a Paws (le posizioni della P-B1)
]


def main():
    out = []
    tot = ok = diversi = 0
    for g, h, m in CASI:
        d = SG.sett(g)
        nome = 'car_%d_%02d' % (g, h)
        sc = {'descrizione': 'F6.7, caricamento: %d luglio %02d:%02d, i PNG come nel salvataggio del pacchetto' % (g, h, m),
              'ora': '%02d:%02d' % (h, m), 'giorno': g, 'mese': 7}
        f = os.path.join(SG.S, 'scenari', nome + '.json')
        os.makedirs(os.path.dirname(f), exist_ok=True)
        import json
        json.dump(sc, open(f, 'w'), ensure_ascii=False, indent=1)
        r = SG.svm('prepara', nome, f)
        if r.returncode:
            out.append('ERRORE prepara %s' % nome)
            continue
        SG.svm('avvia', nome, env={'DATI': SG.DATI_TRACCIA})
        SG.time.sleep(7)
        for _ in range(3):
            SG.svm('k', 'space')
        SG.time.sleep(2.5)
        SG.svm('ferma', nome)
        tr = SG.leggi_traccia(nome)
        riga1 = tr.get((g, '%02d:%02d' % (h, m + 1)))
        out.append('== %d luglio %02d:%02d (giorno della settimana %d), traccia del minuto dopo il caricamento' % (g, h, m, d))
        for a in SG.PNG:
            i = SG.voce_dos(a, h, d)
            v = SG.voce_vecchia(a, h)
            atteso = SG.pos(a, i)
            p = riga1[a][:3] if riga1 else None
            tot += 1
            ok += p == atteso
            s = '   %3d %-9s originale: voce %d %s %s; ScummVM %s %s' % (a, SG.NOME[a], i, SG.AGENDA[a][i][:2], atteso, p,
                                                                  'OK' if p == atteso else 'DIVERSO')
            if v != i:
                diversi += 1
                s += ' (regola di prima: voce %d %s %s)' % (v, SG.AGENDA[a][v][:2], SG.pos(a, v))
            out.append(s)
    out.append('')
    out.append('ESITO: %d PNG su %d alla voce dell'originale subito dopo il caricamento; la regola di prima ne cambiava %d'
               % (ok, tot, diversi))
    testo = '\n'.join(out) + '\n'
    open(os.path.join(SG.QUI, os.environ.get('USCITA') or 'caricamento.txt'), 'w').write(testo)
    print(testo)


if __name__ == '__main__':
    main()
