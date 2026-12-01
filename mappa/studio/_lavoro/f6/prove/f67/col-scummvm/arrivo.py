#!/usr/bin/env python3
"""arrivo.py [CASO...]: la regola d'arrivo dell'originale in ScummVM (D40, F6.7, lavoro motore 1), sugli stessi casi misurati
nell'originale con ../../agende/dos_arrivo.py (serie 1-7): Taynith (136) e la sua voce [20, 5] a 405,587 (Paws), il 5º giorno
(12 luglio) dalle 19:50, la compagnia a Paws. Un salvataggio del banco per caso, ScummVM con la traccia (dat_traccia.py),
40 turni con la barra spaziatrice; righe della traccia in cui Taynith, Thindle, Dr Cat o l'Avatar si spostano.
Casi (come nell'originale):
  trinsic   compagnia a 403,584 (meta nella finestra di 11x11), Taynith alla sua voce di prima [12, 4], 428,740
            (DOS, dos_arrivo_serie5.txt: compare a 396,604 alle 20:11, arriva alle 20:22);
  e5, n5    compagnia a cinque caselle dalla meta, a est (410,587) o a sud (405,592): la meta e' ancora nella finestra,
            Taynith fa la strada (DOS, meta_e5 e meta_n5 di dos_arrivo_serie2.txt, partita da Yew: non arriva);
  e6, n6    compagnia a sei caselle, a est (411,587) o a sud (405,593): la meta e' fuori dalla finestra, Taynith ci va
            di colpo (DOS, meta_e6 e meta_n6 di dos_arrivo_serie1.txt: alle 20:12).
I casi dell'originale con Taynith messa altrove (p_x392, p_britain, la T2 da Yew) qui non si possono rifare: caricando,
ScummVM ricostruisce la voce in vigore alle 19:50 del 5º giorno, [12, 4], e la manda subito a Trinsic (l'originale invece
tiene l'indice salvato in OBJLIST 0x10f1 e la lascia dov'e'). Da lontano la strada si cerca comunque all'indietro dalla
meta (Actor::walk_in_to_schedule), quindi la partenza non cambia il punto d'ingresso.
Esito in arrivo.txt."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sette_giorni as SG  # noqa: E402

CASI = {
    'trinsic': ([403, 584, 0], None),
    'e5': ([410, 587, 0], None),
    'n5': ([405, 592, 0], None),
    'e6': ([411, 587, 0], None),
    'n6': ([405, 593, 0], None),
}
ATT = ['1', '136', '100', '110']


def main():
    scelti = sys.argv[1:] or list(CASI)
    out = []
    for nome in scelti:
        comp, tay = CASI[nome]
        sc = {'descrizione': 'F6.7, arrivo (%s): 12 luglio 19:50, compagnia a %s, Taynith %s' % (nome, comp, tay or 'alla voce in vigore'),
              'ora': '19:50', 'giorno': 12, 'mese': 7,
              'compagnia': {'pos': comp, 'formazione': [[0, 0], [1, 0], [2, 0], [3, 0]]},
              'png': [{'attore': 'Taynith', 'pos': tay} if tay else {'attore': 'Taynith'},
                      {'attore': 'Thindle'}, {'attore': 110}]}
        f = os.path.join(SG.S, 'scenari', 'arr_%s.json' % nome)
        os.makedirs(os.path.dirname(f), exist_ok=True)
        json.dump(sc, open(f, 'w'), ensure_ascii=False, indent=1)
        n = 'arr_' + nome
        r = SG.svm('prepara', n, f)
        if r.returncode:
            out.append('ERRORE prepara %s: %s' % (nome, r.stdout[-300:]))
            continue
        SG.svm('avvia', n, env={'DATI': SG.DATI_TRACCIA})
        SG.time.sleep(7)
        for _ in range(42):
            SG.svm('k', 'space')
        SG.time.sleep(2.5)
        SG.svm('ferma', n)
        r = SG.subprocess.run([sys.executable, os.path.join(SG.QUI, 'traccia.py'),
                               os.path.join(SG.S, 'sito_%s/privato/telemetria' % n)] + ATT + ['--cambi'],
                              capture_output=True, text=True)
        out.append('== %s: compagnia a %s, Taynith %s (1 Avatar, 136 Taynith, 100 Thindle, 110 Dr Cat)'
                   % (nome, comp, tay or 'alla voce in vigore'))
        out.extend('   ' + x for x in r.stdout.splitlines())
    testo = '\n'.join(out) + '\n'
    with open(os.path.join(SG.QUI, 'arrivo.txt'), 'a' if len(sys.argv) > 1 else 'w') as fo:
        fo.write(testo)
    print(testo)


if __name__ == '__main__':
    main()
