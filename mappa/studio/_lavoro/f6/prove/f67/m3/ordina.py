#!/usr/bin/env python3
"""ordina.py SAVEGAME N1 N2 ...: riscrive l'elenco della compagnia in OBJLIST in quell'ordine (gli stessi membri,
l'Avatar primo), coi nomi che hanno. Per canto_ordine.json (F6.7, lavoro motore 3): Gwenno prima di Iolo.
Usa la classe Salvataggio del banco (f6/prove/banco/banco.py); scrive solo OBJLIST della cartella data."""
import os
import sys
sys.path.insert(0, '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/banco')
import banco

cartella, ordine = sys.argv[1], [int(x) for x in sys.argv[2:]]
s = banco.Salvataggio(cartella)
el = s.elenco()
nomi = {a: s.nome_membro(i) for i, a in enumerate(el)}
if sorted(ordine) != sorted(el) or ordine[0] != el[0]:
    sys.exit('ordine %s: la compagnia e\' %s' % (ordine, el))
s.scrivi_elenco(ordine, [nomi[a] for a in ordine])
open(os.path.join(cartella, 'OBJLIST'), 'wb').write(bytes(s.ol))
print('compagnia %s -> %s (%s)' % (el, s.elenco(), ', '.join(s.nome_membro(i) for i in range(len(ordine)))))
