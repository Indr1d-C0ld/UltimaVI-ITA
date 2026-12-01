#!/usr/bin/env python3
"""F6.5 (dialoghi-b): l'oro della compagnia in un SAVEGAME dell'originale (o del banco), membro per membro, diviso in
sciolto, nelle borse e dentro un corpo; dove sta il corpo di Shamino e chi e' nella compagnia. Con due cartelle
dice anche la differenza.

    python3 oro.py SAVEGAME_PRIMA [SAVEGAME_DOPO]
"""
import sys
sys.path.insert(0, '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/banco')
import banco  # noqa: E402


def oro(cartella):
    s = banco.Salvataggio(cartella)
    el = s.elenco()
    ol = s.ol
    caduti = [a for a in range(1, 256) if ol[banco.O_STATO + a] & banco.IN_COMPAGNIA and ol[banco.O_STATO + a] & banco.MORTO
              and a not in el]
    righe = {}
    for a in list(dict.fromkeys(el + caduti)):
        sciolto = borsa = corpo = 0
        b, radici = s.radici_inventario(a)

        def giu(n, dentro_borsa, dentro_corpo):
            nonlocal sciolto, borsa, corpo
            if n.obj == banco.ORO:
                if dentro_corpo:
                    corpo += n.quantita
                elif dentro_borsa:
                    borsa += n.quantita
                else:
                    sciolto += n.quantita
            for f in n.figli:
                giu(f, dentro_borsa or n.obj != banco.CORPO, dentro_corpo or n.obj == banco.CORPO)
        for n in radici:
            giu(n, False, False)
        righe[a] = (sciolto, borsa, corpo)
    corpi = ['%d: %s, %s' % (n.qualita, 'portato da %s' % chi if chi else 'sulla mappa',
                             'dentro %d' % p.obj if p else 'nello zaino')
             for b, n, p, chi in s.trova(banco.CORPO) if n.qualita]
    return el, caduti, righe, corpi


def stampa(titolo, dati):
    el, caduti, righe, corpi = dati
    tot = sum(sum(v) for v in righe.values())
    print('%s: compagnia %s, caduti %s, corpi %s; oro in tutto %d' % (titolo, el, caduti, corpi or 'nessuno', tot))
    for a, (sc, bo, co) in righe.items():
        print('   %3d  sciolto %4d  borse %4d  nel corpo %4d  = %4d' % (a, sc, bo, co, sc + bo + co))
    return tot


if __name__ == '__main__':
    t0 = stampa('prima', oro(sys.argv[1]))
    if len(sys.argv) > 2:
        t1 = stampa('dopo ', oro(sys.argv[2]))
        print('differenza: %+d monete' % (t1 - t0))
